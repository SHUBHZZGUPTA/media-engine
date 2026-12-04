"""Back up videos and their captions to Google Drive, from GitHub Actions.

Usage: python3 tools/drive_backup.py jobs/drivebackup/<id>.json
Job:
  {"id": "...",
   "items": [
     {"folder": ["Youtube", "Bhugol EN", "Shorts", "2026-12-03 Austria-Hungary"],
      "share": true,                      # optional: "anyone with the link" can view the files
      "files": [
        {"name": "video.mp4", "url": "https://..."},      # downloaded by the runner, then uploaded
        {"name": "video.mp4", "path": "q/video.mp4"},     # or a file already on the runner
        {"name": "caption.txt", "text": "..."}            # small text file
      ]}]}

Credentials come only from env (GitHub secrets): GDRIVE_CLIENT_ID, GDRIVE_CLIENT_SECRET, GDRIVE_RT
(a refresh token with the drive.file scope, so this can only see files and folders it created itself).
Writes outputs/drivebackup/<id>.json with folder and file links. Never prints or writes tokens.
A file that already exists with the same name in the same folder is skipped, so re-running a job is safe.
"""
import json, os, sys, tempfile, urllib.error, urllib.parse, urllib.request

API = "https://www.googleapis.com/drive/v3"
UP = "https://www.googleapis.com/upload/drive/v3/files"
FOLDER = "application/vnd.google-apps.folder"


def http(method, url, data=None, headers=None, raw=False):
    req = urllib.request.Request(url, data=data, method=method, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            body = r.read()
            return r.status, r.headers, (body if raw else (json.loads(body) if body else {}))
    except urllib.error.HTTPError as e:
        body = e.read()[:500].decode("utf-8", "replace")
        raise RuntimeError(f"{method} {url.split('?')[0]} -> HTTP {e.code}: {body}") from None


def token():
    data = urllib.parse.urlencode({
        "client_id": os.environ["GDRIVE_CLIENT_ID"], "client_secret": os.environ["GDRIVE_CLIENT_SECRET"],
        "refresh_token": os.environ["GDRIVE_RT"], "grant_type": "refresh_token"}).encode()
    _, _, j = http("POST", "https://oauth2.googleapis.com/token", data)
    return j["access_token"]


class Drive:
    def __init__(self, tok):
        self.h = {"Authorization": "Bearer " + tok}
        self.cache = {}

    def find(self, name, parent, mime=None):
        q = ["name = '%s'" % name.replace("\\", "\\\\").replace("'", "\\'"), "trashed = false",
             "'%s' in parents" % parent]
        if mime:
            q.append("mimeType = '%s'" % mime)
        url = API + "/files?" + urllib.parse.urlencode({"q": " and ".join(q), "fields": "files(id,name,webViewLink)",
                                                       "spaces": "drive"})
        _, _, j = http("GET", url, headers=self.h)
        return (j.get("files") or [None])[0]

    def folder(self, path):
        parent, cur = "root", {"id": "root"}
        for name in path:
            key = (parent, name)
            if key not in self.cache:
                f = self.find(name, parent, FOLDER)
                if not f:
                    _, _, f = http("POST", API + "/files?fields=id,name,webViewLink",
                                   json.dumps({"name": name, "mimeType": FOLDER, "parents": [parent]}).encode(),
                                   {**self.h, "Content-Type": "application/json"})
                self.cache[key] = f
            cur = self.cache[key]
            parent = cur["id"]
        return cur

    def upload(self, parent, name, src, mime):
        meta = json.dumps({"name": name, "parents": [parent]}).encode()
        size = os.path.getsize(src)
        _, hd, _ = http("POST", UP + "?uploadType=resumable&fields=id,name,size,webViewLink", meta,
                        {**self.h, "Content-Type": "application/json; charset=UTF-8",
                         "X-Upload-Content-Type": mime, "X-Upload-Content-Length": str(size)})
        loc = hd["Location"]
        with open(src, "rb") as fh:
            _, _, f = http("PUT", loc, fh.read(), {"Content-Type": mime, "Content-Length": str(size)})
        return f

    def resolve(self, path):
        parent = "root"
        f = {"id": "root"}
        for name in path:
            f = self.find(name, parent)
            if not f:
                return None
            parent = f["id"]
        return f

    def patch(self, fid, body=None, **params):
        url = f"{API}/files/{fid}?" + urllib.parse.urlencode({**params, "fields": "id,name,parents"})
        return http("PATCH", url, json.dumps(body or {}).encode(), {**self.h, "Content-Type": "application/json"})[2]

    def parents(self, fid):
        return http("GET", f"{API}/files/{fid}?fields=parents", headers=self.h)[2].get("parents", [])

    def share(self, fid):
        http("POST", f"{API}/files/{fid}/permissions", json.dumps({"role": "reader", "type": "anyone"}).encode(),
             {**self.h, "Content-Type": "application/json"})


def mime_for(name):
    n = name.lower()
    return ("video/mp4" if n.endswith(".mp4") else "image/png" if n.endswith(".png") else
            "image/jpeg" if n.endswith((".jpg", ".jpeg")) else "text/plain" if n.endswith((".txt", ".md")) else
            "application/json" if n.endswith(".json") else "application/octet-stream")


def main():
    job = json.load(open(sys.argv[1]))
    os.makedirs("outputs/drivebackup", exist_ok=True)
    rep = {"id": job["id"], "items": [], "ops": []}
    d = Drive(token())
    # Optional reorganising ops, run first:
    #   {"op": "rename", "path": [...], "to": "New name"}
    #   {"op": "move",   "path": [...], "to": [...parent folder path, created if missing...]}
    #   {"op": "trash",  "path": [...]}
    for op in job.get("ops", []):
        r = {"op": op["op"], "path": "/".join(op["path"])}
        try:
            f = d.resolve(op["path"])
            if not f:
                r["skipped"] = "not found"
            elif op["op"] == "rename":
                d.patch(f["id"], {"name": op["to"]})
            elif op["op"] == "move":
                tgt = d.folder(op["to"])
                old = ",".join(d.parents(f["id"]))
                if tgt["id"] not in old:
                    d.patch(f["id"], addParents=tgt["id"], removeParents=old)
            elif op["op"] == "trash":
                d.patch(f["id"], {"trashed": True})
            r["ok"] = True
        except Exception as e:  # noqa: BLE001
            r.update(ok=False, error=str(e)[:300])
        rep["ops"].append(r)
    for it in job.get("items", []):
        r = {"folder": "/".join(it["folder"]), "files": []}
        try:
            fol = d.folder(it["folder"])
            r["folder_id"], r["folder_link"] = fol["id"], fol.get("webViewLink")
            for x in it["files"]:
                fr = {"name": x["name"]}
                try:
                    old = d.find(x["name"], fol["id"])
                    if old:
                        f, fr["skipped"] = old, "already in Drive"
                    else:
                        with tempfile.TemporaryDirectory() as tmp:
                            src = os.path.join(tmp, "f")
                            if "text" in x:
                                open(src, "w", encoding="utf-8").write(x["text"])
                            elif "path" in x:
                                src = x["path"]
                            elif "youtube" in x:          # public YouTube video id, fetched with yt-dlp
                                import subprocess
                                src = os.path.join(tmp, "yt.mp4")
                                p = subprocess.run([sys.executable, "-m", "yt_dlp", "-q", "--no-warnings",
                                                    "-f", "bv*[ext=mp4]+ba[ext=m4a]/b[ext=mp4]/b",
                                                    "--merge-output-format", "mp4", "-o", src,
                                                    "https://www.youtube.com/watch?v=" + x["youtube"]],
                                                   capture_output=True, text=True, timeout=1800)
                                if p.returncode or not os.path.exists(src):
                                    raise RuntimeError("yt-dlp: " + (p.stderr or p.stdout)[-300:])
                            else:
                                req = urllib.request.Request(x["url"], headers={"User-Agent": "media-engine/1.0"})
                                with urllib.request.urlopen(req, timeout=600) as resp, open(src, "wb") as out:
                                    while True:
                                        chunk = resp.read(1 << 20)
                                        if not chunk:
                                            break
                                        out.write(chunk)
                            f = d.upload(fol["id"], x["name"], src, mime_for(x["name"]))
                            fr["bytes"] = int(f.get("size") or os.path.getsize(src))
                    if it.get("share"):
                        d.share(f["id"])
                        fr["download_url"] = f"https://drive.google.com/uc?export=download&id={f['id']}"
                    fr.update(ok=True, id=f["id"], link=f.get("webViewLink"))
                except Exception as e:  # noqa: BLE001
                    fr.update(ok=False, error=str(e)[:400])
                r["files"].append(fr)
        except Exception as e:  # noqa: BLE001
            r["error"] = str(e)[:400]
        r["ok"] = "error" not in r and all(f.get("ok") for f in r["files"])
        rep["items"].append(r)
        print(json.dumps({"folder": r["folder"], "ok": r["ok"]}))
    rep["ok"] = all(i["ok"] for i in rep["items"]) and all(o.get("ok") for o in rep["ops"])
    json.dump(rep, open(f"outputs/drivebackup/{job['id']}.json", "w"), indent=1)
    sys.exit(0 if rep["ok"] else 1)


if __name__ == "__main__":
    main()
