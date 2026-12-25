"""Free anime worker for Kaggle (2x T4), 25 Dec 2026. Open models only, no paid API:
  image  FLUX.2 klein 4B (Apache 2.0): character sheets, and keyframes painted from up to 4 reference images
  video  Wan 2.2 TI2V-5B, few-step distilled (Apache 2.0): a painted keyframe -> a 24 fps clip
  music  ACE-Step 1.5 XL turbo (MIT): instrumental score

Job params: {"items": [...], "hours": 3}. Each item needs a unique "id" and "kind":
  image  prompt, refs: [item id | repo path | https url], w, h, seeds: [..]   -> <id>_s<seed>.png  (refs to an item use its first seed)
  video  prompt, image: (same as a ref), frames (4k+1), w, h, steps, seeds, model: "turbo" (default; "fast" shifted the art style in the 25 Dec test)  -> <id>_s<seed>.mp4
  music  prompt, seconds, bpm, seeds                                          -> <id>_s<seed>.wav
Each item is isolated: one failure is logged in run_log.json and the rest still run. Images run first, then music, then video.

T4 notes (from zimage_photos.py): the models stay in bf16, attention is computed in fp16 (the only memory-efficient
kernel a T4 has) with a chunked fp32 fallback. GPU 1 holds the text encoder, then the video decoder."""
import gc
import json
import os
import subprocess
import sys
import time
import traceback
import urllib.request

os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")
os.environ.setdefault("HF_HOME", "/tmp/hf")
P = json.loads(globals().get("JOB_PARAMS", "{}"))
OUT = "/kaggle/working"
RAW = "https://raw.githubusercontent.com/SHUBHZZGUPTA/media-engine/main/"
os.makedirs(OUT, exist_ok=True)
t0 = time.time()
LIMIT = float(P.get("hours", 3)) * 3600
log = {"stages": {}, "items": {}}


def save():
    log["total_s"] = round(time.time() - t0, 1)
    json.dump(log, open(f"{OUT}/run_log.json", "w"), indent=1)


def stamp(name):
    log["stages"][name] = round(time.time() - t0, 1)
    print(f"[{log['stages'][name]:>7}s] {name}", flush=True)
    save()


subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-U", "diffusers", "transformers", "accelerate", "ftfy",
                "soundfile", "imageio-ffmpeg"], check=True)
import diffusers  # noqa: E402
import numpy as np  # noqa: E402
import torch  # noqa: E402
from PIL import Image  # noqa: E402

_sdpa = torch.nn.functional.scaled_dot_product_attention


def _attention_t4(query, key, value, attn_mask=None, dropout_p=0.0, is_causal=False, scale=None, enable_gqa=False):
    if query.dtype != torch.bfloat16 or not query.is_cuda:
        return _sdpa(query, key, value, attn_mask=attn_mask, dropout_p=dropout_p, is_causal=is_causal, scale=scale,
                     enable_gqa=enable_gqa)
    if attn_mask is not None and attn_mask.is_floating_point():
        attn_mask = attn_mask.half()
    with torch.nn.attention.sdpa_kernel([torch.nn.attention.SDPBackend.EFFICIENT_ATTENTION,
                                         torch.nn.attention.SDPBackend.MATH]):
        out = _sdpa(query.half(), key.half(), value.half(), attn_mask=attn_mask, dropout_p=dropout_p,
                    is_causal=is_causal, scale=scale, enable_gqa=enable_gqa)
    if torch.isfinite(out).all():
        return out.to(torch.bfloat16)
    log["fp32_fallbacks"] = log.get("fp32_fallbacks", 0) + 1
    k, v, chunks = key.float(), value.float(), []
    for i in range(0, query.shape[-2], 1024):
        m = attn_mask
        if m is not None and m.dim() >= 2 and m.shape[-2] > 1:
            m = m[..., i:i + 1024, :]
        if m is not None and m.is_floating_point():
            m = m.float()
        chunks.append(_sdpa(query[..., i:i + 1024, :].float(), k, v, attn_mask=m, is_causal=is_causal, scale=scale))
    return torch.cat(chunks, dim=-2).to(torch.bfloat16)


torch.nn.functional.scaled_dot_product_attention = _attention_t4
torch.set_grad_enabled(False)
log["diffusers"], log["torch"] = diffusers.__version__, torch.__version__
log["gpus"] = [torch.cuda.get_device_name(i) for i in range(torch.cuda.device_count())]
G0, G1 = "cuda:0", "cuda:1" if torch.cuda.device_count() > 1 else "cuda:0"
stamp("imports ready")
made = {}   # item id -> path of its first seed


def free():
    gc.collect()
    for i in range(torch.cuda.device_count()):
        with torch.cuda.device(i):
            torch.cuda.empty_cache()


def picture(ref):
    if ref in made:
        path = made[ref]
    else:
        url = ref if ref.startswith("http") else RAW + urllib.request.quote(ref)
        path = "/tmp/in_" + url.split("/")[-1]
        if not os.path.exists(path):
            urllib.request.urlretrieve(url, path)
    return Image.open(path).convert("RGB")


def cover(im, w, h):
    s = max(w / im.width, h / im.height)
    im = im.resize((max(w, round(im.width * s)), max(h, round(im.height * s))), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


def each(items, fn):
    for it in items:
        for seed in it.get("seeds", [1]):
            name, t = f"{it['id']}_s{seed}", time.time()
            if t - t0 > LIMIT:
                log["items"][name] = {"ok": False, "error": "time limit reached before this item"}
                continue
            try:
                path = fn(it, seed, name)
                made.setdefault(it["id"], path)
                log["items"][name] = {"ok": True, "file": os.path.basename(path), "s": round(time.time() - t, 1)}
            except Exception as e:  # noqa: BLE001
                log["items"][name] = {"ok": False, "error": f"{type(e).__name__}: {e}"[:600],
                                      "trace": traceback.format_exc()[-900:]}
                free()
            print(name, log["items"][name], flush=True)
            save()


def stage(name, items, fn):
    if not items:
        return
    try:
        fn(items)
    except Exception as e:  # noqa: BLE001
        log["stages"][name + " FAILED"] = f"{type(e).__name__}: {e}"[:800]
        log["trace_" + name] = traceback.format_exc()[-1800:]
        print(log["trace_" + name], flush=True)
        save()
    free()


def images(items):
    from diffusers import Flux2KleinPipeline
    pipe = Flux2KleinPipeline.from_pretrained("black-forest-labs/FLUX.2-klein-4B", torch_dtype=torch.bfloat16)
    stamp("image model in RAM")
    pipe.text_encoder.to(G1)
    embeds = {}
    for it in items:
        embeds[it["id"]] = pipe.encode_prompt(it["prompt"], device=G1, max_sequence_length=1024)[0].to(G0)
    pipe.text_encoder = None
    free()
    pipe.transformer.to(G0)
    pipe.vae.to(G0)
    stamp("image prompts encoded")

    def one(it, seed, name):
        w, h = it.get("w", 1344), it.get("h", 768)
        refs = [picture(r) for r in it.get("refs", [])]
        refs = [r.resize((1280, 720) if abs(r.width / r.height - 16 / 9) < .01 else
                         (round(r.width * s) // 16 * 16, round(r.height * s) // 16 * 16), Image.LANCZOS)
                for r in refs for s in [min(1.0, (1024 * 1024 / (r.width * r.height)) ** .5)]]
        im = pipe(image=refs or None, prompt_embeds=embeds[it["id"]], width=w, height=h, guidance_scale=1.0,
                  num_inference_steps=it.get("steps", 4), generator=torch.Generator("cpu").manual_seed(seed)).images[0]
        if np.asarray(im).std() < 3:
            raise RuntimeError("blank image")
        im.save(f"{OUT}/{name}.png")
        return f"{OUT}/{name}.png"
    each(items, one)
    stamp("images done")


def music(items):
    import soundfile as sf
    from diffusers import AceStepPipeline
    pipe = AceStepPipeline.from_pretrained("ACE-Step/acestep-v15-xl-turbo-diffusers", torch_dtype=torch.bfloat16)
    try:
        pipe.to(G0)
    except torch.cuda.OutOfMemoryError:
        pipe.to("cpu"); free(); pipe.enable_model_cpu_offload()
    stamp("music model ready")

    def one(it, seed, name):
        kw = {k: it[k] for k in ("bpm", "keyscale", "timesignature") if it.get(k)}
        a = pipe(prompt=it["prompt"], lyrics=it.get("lyrics", "[Instrumental]"), audio_duration=float(it["seconds"]),
                 num_inference_steps=8, guidance_scale=1.0, generator=torch.Generator(G0).manual_seed(seed), **kw).audios
        a = a[0].float().cpu().numpy()
        if not np.isfinite(a).all() or np.abs(a).max() < 1e-3:
            raise RuntimeError("silent or broken audio")
        sf.write(f"{OUT}/{name}.wav", a.T, 48000)
        return f"{OUT}/{name}.wav"
    each(items, one)
    stamp("music done")


def video(items):
    import imageio_ffmpeg
    from diffusers import AutoencoderKLWan, UniPCMultistepScheduler, WanImageToVideoPipeline, WanTransformer3DModel
    from huggingface_hub import hf_hub_download
    from transformers import AutoTokenizer, UMT5EncoderModel
    repo = "FastVideo/FastWan2.2-TI2V-5B-FullAttn-Diffusers"
    tok = AutoTokenizer.from_pretrained(repo, subfolder="tokenizer")
    te = UMT5EncoderModel.from_pretrained(repo, subfolder="text_encoder", torch_dtype=torch.bfloat16)
    te.to(G1)
    stamp("video text encoder ready")
    sched = UniPCMultistepScheduler.from_pretrained(repo, subfolder="scheduler", flow_shift=5.0)
    pipe = WanImageToVideoPipeline(tokenizer=tok, text_encoder=te, vae=None, scheduler=sched, transformer=None,
                                   expand_timesteps=True)
    embeds = {it["id"]: pipe._get_t5_prompt_embeds(it["prompt"], max_sequence_length=512, device=G1).to(G0) for it in items}
    pipe.text_encoder = None
    del te
    free()
    enc = AutoencoderKLWan.from_pretrained(repo, subfolder="vae", torch_dtype=torch.float32).to(G1)
    enc.enable_tiling()
    pipe = WanImageToVideoPipeline(tokenizer=tok, text_encoder=None, vae=enc, scheduler=sched, transformer=None,
                                   expand_timesteps=True)
    stamp("video prompts encoded")

    dec = AutoencoderKLWan.from_pretrained(repo, subfolder="vae", torch_dtype=torch.float16) if P.get("fast_decode") else None

    def decode(z):
        """fp32 by default. The one clip decoded in fp16 (25 Dec) had small specks on dark walls; it was about 9x quicker per frame, so
        params {"fast_decode": true} keeps it for drafts."""
        ways = [("fp32", enc, False), ("fp32 tiled", enc, True)]
        for how, vae, tiled in ([("fp16", dec.to(G1), False)] if dec is not None else []) + ways:
            vae.enable_tiling() if tiled else vae.disable_tiling()
            try:
                x = vae.decode(z.to(vae.dtype), return_dict=False)[0][0].float()
                if torch.isfinite(x).all():
                    return x, how
            except torch.cuda.OutOfMemoryError:
                pass
            free()
        raise RuntimeError("video decode failed")

    def group(which, its):
        if which == "fast":
            tr = WanTransformer3DModel.from_pretrained(repo, subfolder="transformer", torch_dtype=torch.bfloat16)
        else:
            ck = hf_hub_download("Kijai/WanVideo_comfy", "Wan22-Turbo/Wan2_2-TI2V-5B-Turbo_fp16.safetensors")
            tr = WanTransformer3DModel.from_single_file(ck, config=repo, subfolder="transformer", torch_dtype=torch.bfloat16)
        pipe.register_modules(transformer=tr.to(G0))
        type(pipe)._execution_device = property(lambda self: torch.device(G0))
        stamp(f"video model {which} ready")

        def one(it, seed, name):
            w, h, n = it.get("w", 1280), it.get("h", 704), it.get("frames", 81)
            im, steps = cover(picture(it["image"]), w, h), it.get("steps", 4)
            t = time.time()
            lat = pipe(image=im, prompt_embeds=embeds[it["id"]], height=h, width=w, num_frames=n, guidance_scale=1.0,
                       num_inference_steps=steps, generator=torch.Generator("cpu").manual_seed(seed),
                       output_type="latent").frames
            free()
            t1 = time.time()
            if not torch.isfinite(lat).all():
                raise RuntimeError("model produced NaN")
            lat = lat.to(G1, torch.float32)
            mean = torch.tensor(enc.config.latents_mean).view(1, enc.config.z_dim, 1, 1, 1).to(lat)
            std = torch.tensor(enc.config.latents_std).view(1, enc.config.z_dim, 1, 1, 1).to(lat)
            v, how = decode(lat * std + mean)
            enc.enable_tiling()
            v = ((v.clamp(-1, 1) + 1) * 127.5).round().byte().permute(1, 2, 3, 0).cpu().numpy()
            out = f"{OUT}/{name}.mp4"
            wr = imageio_ffmpeg.write_frames(out, (w, h), fps=24, codec="libx264", macro_block_size=2,
                                             output_params=["-crf", "12", "-preset", "medium"])
            wr.send(None)
            for f in v:
                wr.send(np.ascontiguousarray(f))
            wr.close()
            log.setdefault("video_timing", {})[name] = {"denoise_s": round(t1 - t, 1), "decode_s": round(time.time() - t1, 1), "decode": how,
                                                        "frames": len(v), "size": f"{w}x{h}", "steps": steps}
            free()
            return out
        each(its, one)
        pipe.register_modules(transformer=None)
        del tr
        free()

    for which in ("turbo", "fast"):
        its = [it for it in items if it.get("model", "turbo") == which]
        if its:
            stage("video " + which, its, lambda x, k=which: group(k, x))
    stamp("video done")


kinds = lambda k: [it for it in P["items"] if it["kind"] == k]  # noqa: E731
stage("image", kinds("image"), images)
stage("music", kinds("music"), music)
stage("video", kinds("video"), video)
stamp("finished")
