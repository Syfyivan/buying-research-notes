#!/usr/bin/env python3
"""
Search and download clean, watermark-free real product photos for a specific brand + model.

Usage:
  # Search & download top candidates for visual inspection:
  python scripts/fetch-product-image.py search "Dyson V12 Detect Slim studio" --out notes/09-vacuum-cleaner/_candidates/m5 --count 4

  # Or download a specific verified image URL directly and normalize to clean JPEG/PNG:
  python scripts/fetch-product-image.py download "https://..." --out notes/09-vacuum-cleaner/images/products/model-5.jpg
"""

from __future__ import annotations

import argparse
import io
import re
import ssl
import struct
import sys
import urllib.parse
import urllib.request
from pathlib import Path

BAD_DOMAINS = (
    "zdmimg.com",
    "smzdm.com",
    "duitang.com",
    "nipic.com",
    "vcg.com",
    "58pic.com",
    "veer.com",
    "shutterstock",
    "istockphoto",
    "alamy.com",
    "gettyimages",
    "123rf.com",
    "dreamstime",
    "huaban.com",
    "zhimg.com",
    "baidupcs.com",
    "twimg.com",
    "fbcdn.net",
)

UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)


def detect_image_info(data: bytes) -> tuple[str, int, int] | None:
    """Return (ext, width, height) for PNG, JPEG, or WebP, else None."""
    if len(data) < 24:
        return None

    # PNG
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        w, h = struct.unpack(">II", data[16:24])
        return ("png", w, h)

    # JPEG
    if data[:2] == b"\xff\xd8":
        i = 2
        n = len(data)
        while i + 9 < n:
            if data[i] != 0xFF:
                i += 1
                continue
            while i < n and data[i] == 0xFF:
                i += 1
            if i >= n:
                break
            marker = data[i]
            i += 1
            if marker in (0xD8, 0xD9, 0x01) or (0xD0 <= marker <= 0xD7):
                continue
            if i + 2 > n:
                break
            seg_len = struct.unpack(">H", data[i : i + 2])[0]
            if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                if i + 7 <= n:
                    h, w = struct.unpack(">HH", data[i + 3 : i + 7])
                    return ("jpg", w, h)
            i += seg_len
        return None

    # WebP
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        chunk = data[12:16]
        if chunk == b"VP8 " and len(data) >= 30:
            w, h = struct.unpack("<HH", data[26:30])
            return ("webp", w & 0x3FFF, h & 0x3FFF)
        if chunk == b"VP8L" and len(data) >= 25:
            b0, b1, b2, b3 = data[21:25]
            w = 1 + (((b1 & 0x3F) << 8) | b0)
            h = 1 + (((b3 & 0x0F) << 10) | (b2 << 2) | ((b1 & 0xC0) >> 6))
            return ("webp", w, h)
        if chunk == b"VP8X" and len(data) >= 30:
            w = 1 + int.from_bytes(data[24:27], "little")
            h = 1 + int.from_bytes(data[27:30], "little")
            return ("webp", w, h)
        return ("webp", 600, 600)

    return None


def fetch_bytes(url: str, timeout: int = 12) -> bytes:
    # Strip JD !q80.dpg suffix to get standard jpg/png
    clean_url = re.sub(r"!q\d+\.dpg$", "", url)
    clean_url = re.sub(r"\.avif$", "", clean_url)
    req = urllib.request.Request(
        clean_url,
        headers={
            "User-Agent": UA,
            "Accept": "image/jpeg,image/png,image/webp,*/*;q=0.8",
        },
    )
    ctx = ssl.create_default_context()
    with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
        return resp.read()


def search_bing_async(query: str, max_urls: int = 30) -> list[str]:
    url = (
        "https://www.bing.com/images/async?q="
        + urllib.parse.quote(query)
        + "&first=1&count=35&mmasync=1"
    )
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": UA,
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
        },
    )
    with urllib.request.urlopen(req, timeout=15) as r:
        html = r.read().decode("utf-8", errors="ignore")
    murls = re.findall(r"murl&quot;:&quot;(https?://[^&]+?)&quot;", html)
    seen: set[str] = set()
    out: list[str] = []
    for u in murls:
        low = u.lower()
        if any(b in low for b in BAD_DOMAINS):
            continue
        if low.endswith((".svg", ".gif", ".ico")):
            continue
        if u not in seen:
            seen.add(u)
            out.append(u)
    return out[:max_urls]


def cmd_search(args: argparse.Namespace) -> int:
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    urls = search_bing_async(args.query, max_urls=30)
    if not urls:
        print(f"NO_RESULTS for query: {args.query}", file=sys.stderr)
        return 1

    saved = 0
    for idx, url in enumerate(urls, start=1):
        if saved >= args.count:
            break
        try:
            data = fetch_bytes(url, timeout=10)
            info = detect_image_info(data)
            if not info:
                continue
            ext, w, h = info
            if w < args.min_dim or h < args.min_dim:
                continue
            if ext == "webp":
                # Prefer native jpg/png so GitHub Markdown and all editors render reliably
                continue
            if len(data) > 4_000_000:
                continue
            saved += 1
            dest = out_dir / f"cand-{saved}.{ext}"
            dest.write_bytes(data)
            print(f"SAVED {dest} ({w}x{h}, {len(data)}B) <- {url}")
        except Exception:
            continue

    if saved == 0:
        print(f"FAILED_TO_DOWNLOAD_CLEAN_IMAGE for query: {args.query}", file=sys.stderr)
        return 1
    return 0


def cmd_download(args: argparse.Namespace) -> int:
    dest = Path(args.out)
    dest.parent.mkdir(parents=True, exist_ok=True)
    data = fetch_bytes(args.url, timeout=15)
    info = detect_image_info(data)
    if not info:
        print("ERROR: Downloaded bytes are not a valid PNG/JPEG/WebP image.", file=sys.stderr)
        return 1
    ext, w, h = info
    # Adjust suffix if mismatched
    if dest.suffix.lower().lstrip(".") != ext and ext in ("jpg", "png"):
        dest = dest.with_suffix(f".{ext}")
    dest.write_bytes(data)
    print(f"DOWNLOADED {dest} ({w}x{h}, {len(data)}B)")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Fetch clean real product photos.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_search = sub.add_parser("search", help="Search and save clean candidate photos")
    p_search.add_argument("query", help="Search query (include exact brand + model + product/studio)")
    p_search.add_argument("--out", required=True, help="Output directory for candidates")
    p_search.add_argument("--count", type=int, default=4, help="Number of candidates to download")
    p_search.add_argument("--min-dim", type=int, default=320, help="Minimum width/height in pixels")
    p_search.set_defaults(func=cmd_search)

    p_dl = sub.add_parser("download", help="Download a single verified URL")
    p_dl.add_argument("url", help="Image URL")
    p_dl.add_argument("--out", required=True, help="Output file path")
    p_dl.set_defaults(func=cmd_download)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
