"""Back up a just-published video to Google Drive (called from the publish workflow).

Usage (from the main checkout): python3 tools/publish_backup.py <queue dir> <publish result json>
Builds jobs-style input for tools/drive_backup.py and runs it:
  Youtube / <channel folder> / Shorts|Long / <YYYY-MM-DD title>/ video.mp4, caption.txt, info.txt (+ thumbnail if queued)
Bhugol EN Shorts are shared as "anyone with the link" so vidIQ can import them for Instagram.
Writes outputs/drivebackup/pub-<id>.json. Never fails the publish workflow (the step is continue-on-error).
"""
import datetime, json, os, re, subprocess, sys

qdir, result = sys.argv[1], sys.argv[2]
P = json.load(open(os.path.join(qdir, "publish.json")))
R = json.load(open(result)) if os.path.exists(result) else {}
CH = {"YT_RT_BHUGOL_EN": "Bhugol EN", "YT_RT_BHUGOL_HI": "Bhugol Hindi", "YT_RT_MM_EN": "Money Mirage EN",
      "YT_RT_MM_HI": "Money Mirage Hindi", "YT_RT_FSI_EN": "Five Star Intel"}
channel = CH.get(P.get("token_secret"), P.get("token_secret", "Other"))
when = P.get("publishAt")
t = datetime.datetime.fromisoformat(when.replace("Z", "+00:00")) if when else datetime.datetime.now(datetime.timezone.utc)
ist = t + datetime.timedelta(hours=5, minutes=30)
raw = re.sub(r"\bshorts\b", "", re.sub(r"#\w+", "", P.get("title", P["id"])), flags=re.I)
title = re.sub(r"\s+", " ", re.sub(r"[^\w\s\-\?\!\.,&'’():+]", "", raw)).strip()[:80]
caption = P.get("title", "") + "\n\n" + P.get("description", "")
if P.get("tags"):
    caption += "\n\nTags: " + ", ".join(P["tags"])
info = (f"id: {P['id']}\nYouTube: {R.get('url', '(see outputs/publish/' + P['id'] + '.json)')}\nChannel: {channel}\n"
        f"Publish time: {ist:%Y-%m-%d %H:%M} IST\nSource: original file from the publish queue\n")
files = [{"name": "video.mp4", "path": os.path.abspath(os.path.join(qdir, P.get("file", "video.mp4")))},
         {"name": "caption.txt", "text": caption}, {"name": "info.txt", "text": info}]
if P.get("thumbnail") and os.path.exists(os.path.join(qdir, P["thumbnail"])):
    files.append({"name": P["thumbnail"], "path": os.path.abspath(os.path.join(qdir, P["thumbnail"]))})

def kind(video):
    """Shorts = vertical and at most 3 minutes; everything else is Long."""
    try:
        out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                              "stream=width,height:format=duration", "-of", "json", video],
                             capture_output=True, text=True, timeout=60).stdout
        j = json.loads(out); st = j["streams"][0]
        return "Shorts" if st["height"] > st["width"] and float(j["format"]["duration"]) <= 180 else "Long"
    except Exception:  # noqa: BLE001
        return "Long" if P.get("thumbnail") else "Shorts"


k = kind(files[0]["path"])
job = {"id": "pub-" + P["id"], "items": [{"folder": ["Youtube", channel, k, f"{ist:%Y-%m-%d} {title}"],
                                          "share": channel == "Bhugol EN" and k == "Shorts", "files": files}]}
os.makedirs("jobs/drivebackup", exist_ok=True)
path = f"/tmp/pub-{P['id']}.json"
json.dump(job, open(path, "w"), ensure_ascii=False)
sys.exit(subprocess.call([sys.executable, "tools/drive_backup.py", path]))
