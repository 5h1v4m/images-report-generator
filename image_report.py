#!/usr/bin/env python3
"""
image_report.py

Scan a folder (non-recursive) for image files and generate:
  1) image_report.txt                -> "<name> - <WxH> - <size> bytes"
  2) image_report.html               -> visual gallery with thumbnails & details
     - Non-square images are highlighted with a light red card background.

Thumbnails are saved under: image_report_assets/thumbs/

Usage:
    python image_report.py "C:\\absolute\\path\\to\\folder"
    python image_report.py /absolute/path/to/folder
"""

import argparse
import sys
from pathlib import Path
from datetime import datetime
from typing import List, Tuple, Optional

# Pillow for reading image dimensions and making thumbnails
try:
    from PIL import Image, UnidentifiedImageError
except ImportError:
    print("Error: Pillow is required. Install it with:\n  pip install Pillow", file=sys.stderr)
    sys.exit(1)

# Optional: better HEIC/HEIF support if available
try:
    import pillow_heif  # type: ignore
    pillow_heif.register_heif_opener()
except Exception:
    pass

SUPPORTED_EXTS = {
    ".jpg", ".jpeg", ".png", ".bmp", ".gif", ".tif", ".tiff",
    ".webp", ".jfif", ".heic", ".heif"
}

THUMB_MAX = 240  # max width/height of thumbnail (px)
ASSETS_DIRNAME = "image_report_assets"
THUMBS_DIRNAME = "thumbs"


def is_image_file(path: Path) -> bool:
    return path.is_file() and path.suffix.lower() in SUPPORTED_EXTS


def human_commas(n: int) -> str:
    return f"{n:,}"


def get_image_info_and_thumb(src: Path, thumbs_dir: Path) -> Optional[Tuple[str, int, int, int, str, bool]]:
    """
    Returns (stem, width, height, size_bytes, thumb_rel_path, is_square)
    or None if it couldn't be processed.
    """
    try:
        size_bytes = src.stat().st_size
    except OSError:
        return None

    try:
        with Image.open(src) as im:
            width, height = im.size

            # Make thumbnail
            im_copy = im.copy()
            im_copy.thumbnail((THUMB_MAX, THUMB_MAX))
            thumbs_dir.mkdir(parents=True, exist_ok=True)
            thumb_name = f"{src.stem}_thumb.png"
            thumb_path = thumbs_dir / thumb_name
            im_copy.save(thumb_path, format="PNG")

            thumb_rel_path = f"{ASSETS_DIRNAME}/{THUMBS_DIRNAME}/{thumb_name}"
        return (src.stem, width, height, size_bytes, thumb_rel_path, (width == height))
    except (UnidentifiedImageError, OSError, ValueError):
        return None


def write_text_report(lines: List[str], skipped: List[Tuple[str, str]], out_path: Path) -> None:
    with out_path.open("w", encoding="utf-8") as f:
        for line in lines:
            f.write(line + "\n")
        if skipped:
            f.write("\n# Skipped files (not included above):\n")
            for name, reason in skipped:
                f.write(f"# {name} - {reason}\n")


def write_html_report(items: List[Tuple[str, int, int, int, str, bool]],
                      skipped: List[Tuple[str, str]],
                      folder: Path,
                      out_path: Path) -> None:
    """
    items: list of (stem, width, height, size_bytes, thumb_rel_path, is_square)
    """
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    rel_folder = str(folder)

    css = """
    :root {
        --card-border: #e5e7eb;
        --card-bg: #ffffff;
        --muted: #777;
        --text: #111;
        --thumb-bg: #fafafa;
        --thumb-border: #eee;
        --warn-bg: #fff1f1;
        --warn-border: #f8d0d0;
        --chip-bg: #ffe0e0;
        --chip-text: #a00;
    }
    body { font-family: system-ui, -apple-system, Segoe UI, Roboto, Arial, sans-serif; margin: 24px; color: var(--text); }
    header { margin-bottom: 16px; }
    .meta { color: #666; font-size: 0.95rem; }
    .grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; }
    @media (min-width: 720px) { .grid { grid-template-columns: 1fr 1fr; } }
    @media (min-width: 1100px) { .grid { grid-template-columns: 1fr 1fr 1fr 1fr; } }
    .card {
        display: flex; gap: 12px; align-items: center;
        border: 1px solid var(--card-border); border-radius: 12px; padding: 12px;
        background: var(--card-bg);
        box-shadow: 0 1px 2px rgba(0,0,0,0.04);
    }
    .card.non-square {
        background: var(--warn-bg);
        border-color: var(--warn-border);
    }
    .thumb {
        width: 120px; height: 120px; object-fit: contain; background: var(--thumb-bg); border: 1px solid var(--thumb-border); border-radius: 8px;
        flex: 0 0 auto;
    }
    .details { line-height: 1.35; overflow: hidden; }
    .name { font-weight: 600; white-space: nowrap; text-overflow: ellipsis; overflow: hidden; }
    .stat { color: #444; }
    .muted { color: var(--muted); font-size: 0.92rem; }
    .chip { display: inline-block; padding: 2px 8px; border-radius: 999px; background: var(--chip-bg); color: var(--chip-text); font-size: 0.8rem; margin-left: 8px; }
    .skipped { margin-top: 20px; color: #a00; }
    """

    rows = []
    non_square_count = 0
    for stem, w, h, size_bytes, thumb_rel, is_square in items:
        card_class = "card" + ("" if is_square else " non-square")
        label = "" if is_square else '<span class="chip" title="Width and height are not equal">not square</span>'
        if not is_square:
            non_square_count += 1
        rows.append(f"""
        <div class="{card_class}">
            <img class="thumb" src="{thumb_rel}" alt="{stem} thumbnail" loading="lazy">
            <div class="details">
                <div class="name" title="{stem}">{stem}{label}</div>
                <div class="stat">{w}×{h} — {human_commas(size_bytes)} bytes</div>
                <div class="muted">{stem} </div>
            </div>
        </div>
        """)

    skipped_html = ""
    if skipped:
        skipped_items = "".join(
            f"<li><code>{name}</code> — {reason}</li>" for name, reason in skipped
        )
        skipped_html = f"""
        <section class="skipped">
            <h3>Skipped files</h3>
            <ul>{skipped_items}</ul>
        </section>
        """

    summary_line = f"{len(items)} image(s) • {non_square_count} not square • Generated: {now} • Folder: <code>{rel_folder}</code>"

    html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Image Report — {folder.name}</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>{css}</style>
</head>
<body>
<header>
  <h1>Image Report</h1>
  <div class="meta">{summary_line}</div>
</header>
<main class="grid">
  {''.join(rows) or '<p>No images found.</p>'}
</main>
{skipped_html}
</body>
</html>"""

    with out_path.open("w", encoding="utf-8") as f:
        f.write(html)


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate image size/resolution report (text + HTML gallery) for a folder.")
    parser.add_argument("folder", help="Absolute path to the folder to scan (non-recursive).")
    args = parser.parse_args()

    folder = Path(args.folder).expanduser()
    try:
        folder = folder.resolve(strict=True)
    except FileNotFoundError:
        print(f"Error: Folder not found: {folder}", file=sys.stderr)
        return 2
    if not folder.is_dir():
        print(f"Error: Path is not a directory: {folder}", file=sys.stderr)
        return 2

    text_report = folder / "image_report.txt"
    html_report = folder / "image_report.html"
    assets_dir = folder / ASSETS_DIRNAME
    thumbs_dir = assets_dir / THUMBS_DIRNAME
    assets_dir.mkdir(exist_ok=True)

    lines: List[str] = []
    items: List[Tuple[str, int, int, int, str, bool]] = []
    skipped: List[Tuple[str, str]] = []

    for entry in sorted(folder.iterdir(), key=lambda p: p.name.lower()):
        if not is_image_file(entry):
            continue

        info = get_image_info_and_thumb(entry, thumbs_dir)
        if info is None:
            try:
                _ = entry.stat().st_size
                reason = "Unsupported or unreadable image format"
            except OSError as e:
                reason = f"stat/open error: {e}"
            skipped.append((entry.name, reason))
            continue

        stem, w, h, size_bytes, thumb_rel, is_square = info
        items.append(info)
        lines.append(f"{stem} - {w}x{h} - {human_commas(size_bytes)} bytes")

    try:
        write_text_report(lines, skipped, text_report)
        write_html_report(items, skipped, folder, html_report)
    except OSError as e:
        print(f"Error writing report(s): {e}", file=sys.stderr)
        return 3

    print(f"Text report: {text_report}")
    print(f"HTML report: {html_report}")
    print(f"Found {len(items)} image(s). Skipped {len(skipped)} file(s).")
    return 0


if __name__ == "__main__":
    import os  # kept local to avoid top-level import if unused
    sys.exit(main())
