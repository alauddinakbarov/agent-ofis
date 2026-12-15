#!/usr/bin/env python3
"""Objective quality checks for holding deliverables (image, video, file).

Usage:
  qc_check.py image <path> [--profile hero-4k|hero-4k-vertical|draft] [--json out.json]
  qc_check.py video <path> [--profile reel-1080|youtube-4k|pilot] [--json out.json]
  qc_check.py file  <path>...

Exit code: 0 = all gates pass, 1 = at least one gate failed, 2 = could not open.
Metrics are objective signals only. A human/visual review is still required.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

IMAGE_PROFILES = {
    "hero-4k": {"w": 3840, "h": 2160},
    "hero-4k-vertical": {"w": 2160, "h": 3840},
    "draft": {"w": None, "h": None},
}
VIDEO_PROFILES = {
    "reel-1080": {"w": 1080, "h": 1920, "fps": 30, "dmin": 3, "dmax": 90},
    "youtube-4k": {"w": 3840, "h": 2160, "fps": None, "dmin": 3, "dmax": 3600},
    "pilot": {"w": None, "h": None, "fps": None, "dmin": 10, "dmax": 15.5},
}


def gate(results, name, ok, value, need):
    results.append({"gate": name, "pass": bool(ok), "value": value, "need": need})


def check_image(path, profile):
    import numpy as np
    from PIL import Image

    im = Image.open(path)
    im.load()
    w, h = im.size
    rgb = np.asarray(im.convert("RGB"), dtype=np.float32) / 255.0
    lum = 0.2126 * rgb[..., 0] + 0.7152 * rgb[..., 1] + 0.0722 * rgb[..., 2]
    r = []
    prof = IMAGE_PROFILES[profile]
    if prof["w"]:
        gate(r, "resolution", (w, h) == (prof["w"], prof["h"]), f"{w}x{h}", f"{prof['w']}x{prof['h']}")
    hi = float((rgb.max(axis=2) >= 0.995).mean() * 100)
    lo = float((rgb.max(axis=2) <= 0.004).mean() * 100)
    gate(r, "highlight_clip_pct", hi < 1.0, round(hi, 3), "< 1.0")
    gate(r, "crushed_black_pct", lo < 5.0, round(lo, 3), "< 5.0")
    p1, p50, p99 = (float(x) for x in np.percentile(lum, [1, 50, 99]))
    gate(r, "dynamic_range_p99_p1", (p99 - p1) > 0.55, round(p99 - p1, 3), "> 0.55")
    gate(r, "median_luma", 0.06 < p50 < 0.75, round(p50, 3), "0.06..0.75")
    # sharpness: variance of Laplacian on a centre crop (subject zone)
    cy, cx = h // 2, w // 2
    c = lum[cy - h // 4: cy + h // 4, cx - w // 4: cx + w // 4]
    lap = (-4 * c[1:-1, 1:-1] + c[:-2, 1:-1] + c[2:, 1:-1] + c[1:-1, :-2] + c[1:-1, 2:])
    sharp = float(lap.var() * 1e4)
    gate(r, "centre_sharpness", sharp > 2.0, round(sharp, 2), "> 2.0 (Laplacian var x1e4)")
    # noise: robust std of high-pass residual in the flattest 20% of 16px tiles
    t = 16
    H, W = (h // t) * t, (w // t) * t
    tiles = lum[:H, :W].reshape(H // t, t, W // t, t).swapaxes(1, 2).reshape(-1, t, t)
    std = tiles.std(axis=(1, 2))
    flat = tiles[std <= np.percentile(std, 20)]
    hp = flat[:, 1:, 1:] - 0.5 * (flat[:, :-1, 1:] + flat[:, 1:, :-1])
    noise = float(np.median(np.abs(hp)) * 1.4826 * 255)
    gate(r, "flat_area_noise", noise < 1.5, round(noise, 3), "< 1.5 (8-bit levels)")
    # banding: count distinct levels in a smooth gradient region proxy
    means = rgb.reshape(-1, 3).mean(axis=0)
    cast = float(max(means) - min(means))
    return {"file": str(path), "size": f"{w}x{h}", "mode": im.mode,
            "mean_rgb": [round(float(x), 3) for x in means], "colour_spread": round(cast, 3),
            "gates": r}


def ffprobe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)],
                         capture_output=True, text=True)
    if out.returncode:
        raise RuntimeError(out.stderr.strip())
    return json.loads(out.stdout)


def check_video(path, profile):
    info = ffprobe(path)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    a = [s for s in info["streams"] if s["codec_type"] == "audio"]
    num, den = (int(x) for x in v["avg_frame_rate"].split("/"))
    fps = num / den if den else 0
    dur = float(info["format"]["duration"])
    prof = VIDEO_PROFILES[profile]
    r = []
    if prof["w"]:
        gate(r, "resolution", (v["width"], v["height"]) == (prof["w"], prof["h"]),
             f"{v['width']}x{v['height']}", f"{prof['w']}x{prof['h']}")
    if prof["fps"]:
        gate(r, "fps", abs(fps - prof["fps"]) < 0.01, round(fps, 3), prof["fps"])
    gate(r, "duration_s", prof["dmin"] <= dur <= prof["dmax"], round(dur, 2), f"{prof['dmin']}..{prof['dmax']}")
    gate(r, "pix_fmt", v.get("pix_fmt") == "yuv420p", v.get("pix_fmt"), "yuv420p")
    bd = subprocess.run(["ffmpeg", "-v", "info", "-i", str(path), "-vf", "blackdetect=d=0.25:pic_th=0.97",
                         "-an", "-f", "null", "-"], capture_output=True, text=True).stderr
    blacks = bd.count("black_start")
    gate(r, "black_segments", blacks == 0, blacks, 0)
    fz = subprocess.run(["ffmpeg", "-v", "info", "-i", str(path), "-vf", "freezedetect=n=0.001:d=1.5",
                         "-an", "-f", "null", "-"], capture_output=True, text=True).stderr
    freezes = fz.count("freeze_start")
    gate(r, "frozen_segments_over_1_5s", freezes == 0, freezes, 0)
    res = {"file": str(path), "codec": v["codec_name"], "size": f"{v['width']}x{v['height']}",
           "fps": round(fps, 3), "duration": round(dur, 3), "audio_streams": len(a), "gates": r}
    if a:
        lo = subprocess.run(["ffmpeg", "-v", "info", "-i", str(path), "-af", "ebur128", "-f", "null", "-"],
                            capture_output=True, text=True).stderr
        tail = lo[lo.rfind("Integrated loudness"):]
        try:
            lufs = float(tail.split("I:")[1].split("LUFS")[0])
            gate(r, "integrated_lufs", -15.5 <= lufs <= -12.5, lufs, "-14 +/- 1.5")
        except (IndexError, ValueError):
            gate(r, "integrated_lufs", False, "unreadable", "-14 +/- 1.5")
    return res


def check_files(paths):
    r = []
    for p in paths:
        p = Path(p)
        gate(r, f"exists:{p.name}", p.exists() and p.stat().st_size > 0,
             p.stat().st_size if p.exists() else 0, "> 0 bytes")
    return {"gates": r}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("kind", choices=["image", "video", "file"])
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--profile", default=None)
    ap.add_argument("--json", default=None)
    a = ap.parse_args()
    try:
        if a.kind == "image":
            res = check_image(a.paths[0], a.profile or "draft")
        elif a.kind == "video":
            res = check_video(a.paths[0], a.profile or "pilot")
        else:
            res = check_files(a.paths)
    except Exception as e:  # noqa: BLE001 - report any open failure honestly
        print(json.dumps({"error": str(e)}))
        sys.exit(2)
    res["verdict"] = "PASS" if all(g["pass"] for g in res["gates"]) else "FAIL"
    txt = json.dumps(res, indent=2, ensure_ascii=False)
    print(txt)
    if a.json:
        Path(a.json).write_text(txt)
    sys.exit(0 if res["verdict"] == "PASS" else 1)


if __name__ == "__main__":
    main()
