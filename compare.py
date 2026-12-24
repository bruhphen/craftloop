#!/usr/bin/env python3
"""Score how alike two screenshots are. No API key, no account.

Supports PPM/PGM natively (standard library only). PNG/JPEG/WebP work
too when Pillow is installed (`pip install Pillow`); without it the
tool tells you exactly that instead of guessing.

Usage:
    python3 compare.py original.ppm rebuild.ppm
    python3 compare.py original.png rebuild.png --json
    python3 compare.py original.png rebuild.png --html report.html

The score is a plain pixel-similarity percentage: 100 means identical
pixels, 0 means every pixel is as different as it can be. It is a
guide for the Study -> Build -> Check -> Refine loop, not proof that
two screens behave the same. Always click through both yourself.
"""
from __future__ import annotations

import argparse
import base64
import html
import json
import mimetypes
import sys
from pathlib import Path


def _read_pnm(path: Path):
    """Read a PPM/PGM file (P2/P3 ASCII or P5/P6 binary) as RGB bytes."""
    data = path.read_bytes()
    tokens, i, n = [], 0, len(data)
    while len(tokens) < 4:
        while i < n and chr(data[i]) in " \t\r\n":
            i += 1
        if i < n and data[i:i + 1] == b"#":  # comment line
            while i < n and data[i] not in (10, 13):
                i += 1
            continue
        start = i
        while i < n and chr(data[i]) not in " \t\r\n":
            i += 1
        tokens.append(data[start:i].decode("ascii"))
    magic, width, height, maxval = tokens[0], int(tokens[1]), int(tokens[2]), int(tokens[3])
    if magic not in ("P2", "P3", "P5", "P6"):
        raise ValueError(f"{path}: not a PPM/PGM file (magic {magic!r})")
    if maxval <= 0 or maxval > 65535:
        raise ValueError(f"{path}: bad maxval {maxval}")
    channels = 3 if magic in ("P3", "P6") else 1
    count = width * height * channels
    if magic in ("P2", "P3"):
        values = [int(v) for v in data[i:].split()[:count]]
        if len(values) < count:
            raise ValueError(f"{path}: truncated pixel data")
    else:
        i += 1  # single whitespace after maxval
        step = 2 if maxval > 255 else 1
        raw = data[i:i + count * step]
        if len(raw) < count * step:
            raise ValueError(f"{path}: truncated pixel data")
        if step == 1:
            values = list(raw)
        else:
            values = [(raw[j] << 8) | raw[j + 1] for j in range(0, len(raw), 2)]
    scale = 255.0 / maxval
    rgb = bytearray(width * height * 3)
    for p in range(width * height):
        if channels == 3:
            r, g, b = values[p * 3:p * 3 + 3]
        else:
            r = g = b = values[p]
        rgb[p * 3] = round(r * scale)
        rgb[p * 3 + 1] = round(g * scale)
        rgb[p * 3 + 2] = round(b * scale)
    return width, height, bytes(rgb)


def load_image(path: Path):
    """Return (width, height, rgb_bytes) for an image file."""
    if path.suffix.lower() in (".ppm", ".pgm", ".pnm"):
        return _read_pnm(path)
    try:
        from PIL import Image
    except ImportError:
        raise SystemExit(
            f"{path.name}: PNG/JPEG needs Pillow. Install it with "
            "`pip install Pillow`, or convert the screenshots to .ppm "
            "and this tool works with zero installs."
        )
    with Image.open(path) as img:
        rgb = img.convert("RGB")
        return rgb.width, rgb.height, rgb.tobytes()


def compare(a_path: Path, b_path: Path) -> dict:
    wa, ha, pa = load_image(a_path)
    wb, hb, pb = load_image(b_path)
    width, height = min(wa, wb), min(ha, hb)
    if width == 0 or height == 0:
        raise ValueError("one of the images is empty")
    total_diff = 0
    changed = 0
    worst = []  # (diff, x, y) for the most-different pixels, capped
    for y in range(height):
        row_a, row_b = y * wa * 3, y * wb * 3
        for x in range(width):
            ia, ib = row_a + x * 3, row_b + x * 3
            d = (abs(pa[ia] - pb[ib]) + abs(pa[ia + 1] - pb[ib + 1])
                 + abs(pa[ia + 2] - pb[ib + 2]))
            total_diff += d
            if d > 30:  # visibly different, not anti-aliasing noise
                changed += 1
                if len(worst) < 5000:
                    worst.append((d, x, y))
    pixels = width * height
    similarity = 100.0 * (1.0 - total_diff / (pixels * 3 * 255))
    size_match = (wa, ha) == (wb, hb)
    if not size_match:
        # Different canvas sizes can never be a full match.
        similarity *= (pixels / max(wa * ha, wb * hb)) ** 0.5
    worst.sort(reverse=True)
    hotspots = []
    for d, x, y in worst[:200]:
        if all(abs(x - hx) > 40 or abs(y - hy) > 40 for hx, hy in hotspots):
            hotspots.append((x, y))
        if len(hotspots) >= 5:
            break
    return {
        "original": str(a_path), "rebuild": str(b_path),
        "original_size": [wa, ha], "rebuild_size": [wb, hb],
        "size_match": size_match,
        "similarity_pct": round(similarity, 2),
        "changed_pixels_pct": round(100.0 * changed / pixels, 2),
        "hotspots": [{"x": x, "y": y} for x, y in hotspots],
        "verdict": verdict(similarity),
    }


def verdict(score: float) -> str:
    if score >= 98:
        return "READY - pixel-near-identical; still click through both"
    if score >= 90:
        return "CLOSE - fix the hotspot areas, then re-check"
    if score >= 75:
        return "REFINE - layout is there, details are not"
    if score >= 50:
        return "REBUILD SECTIONS - big areas still differ"
    return "RETHINK - this does not look like the original yet"


def write_html(result: dict, out: Path) -> None:
    def img_tag(path_str: str, label: str) -> str:
        p = Path(path_str)
        mime = mimetypes.guess_type(p.name)[0] or "image/png"
        if p.suffix.lower() in (".ppm", ".pgm", ".pnm"):
            return f"<p>{html.escape(label)}: {html.escape(p.name)} (PPM - open it in an image viewer)</p>"
        b64 = base64.b64encode(p.read_bytes()).decode()
        return (f"<figure><figcaption>{html.escape(label)}</figcaption>"
                f"<img src='data:{mime};base64,{b64}'></figure>")

    hotspots = "".join(
        f"<li>around x={h['x']}, y={h['y']}</li>" for h in result["hotspots"]
    ) or "<li>none - no visibly different areas</li>"
    out.write_text(f"""<!doctype html><meta charset="utf-8">
<title>CraftLoop check - {result['similarity_pct']}% alike</title>
<style>body{{font-family:system-ui;margin:2rem}}img{{max-width:100%;border:1px solid #999}}
.row{{display:grid;grid-template-columns:1fr 1fr;gap:1rem}}</style>
<h1>{result['similarity_pct']}% alike</h1>
<p><strong>{html.escape(result['verdict'])}</strong><br>
Changed pixels: {result['changed_pixels_pct']}% ·
Sizes: {result['original_size']} vs {result['rebuild_size']}</p>
<h2>Fix these areas first</h2><ul>{hotspots}</ul>
<div class="row">{img_tag(result['original'], 'Original')}{img_tag(result['rebuild'], 'Rebuild')}</div>
""", encoding="utf-8")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("original")
    ap.add_argument("rebuild")
    ap.add_argument("--json", action="store_true", help="print JSON only")
    ap.add_argument("--html", metavar="FILE", help="also write a side-by-side HTML report")
    ap.add_argument("--target", type=float, default=90.0,
                    help="exit 0 only at/above this score (default 90)")
    args = ap.parse_args(argv)
    result = compare(Path(args.original), Path(args.rebuild))
    if args.html:
        write_html(result, Path(args.html))
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"Similarity : {result['similarity_pct']}% alike")
        print(f"Changed    : {result['changed_pixels_pct']}% of pixels visibly differ")
        print(f"Sizes      : {result['original_size']} vs {result['rebuild_size']}"
              + ("" if result["size_match"] else "  (MISMATCH - screenshot both at the same size)"))
        if result["hotspots"]:
            spots = ", ".join(f"({h['x']},{h['y']})" for h in result["hotspots"])
            print(f"Hotspots   : fix around {spots} first")
        print(f"Verdict    : {result['verdict']}")
        if args.html:
            print(f"Report     : {args.html}")
    return 0 if result["similarity_pct"] >= args.target else 1


if __name__ == "__main__":
    sys.exit(main())
