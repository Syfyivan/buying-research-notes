#!/usr/bin/env python3
"""
Convert a note's wechat.md into a WeChat Official Account ready HTML file (wechat.html)
with 100% inline CSS and GitHub raw image URLs.

Usage:
    python scripts/md-to-wechat-html.py notes/01-pull-up-bar
"""

from __future__ import annotations

import html
import re
import sys
from pathlib import Path

RAW_BASE = "https://raw.githubusercontent.com/Syfyivan/buying-research-notes/main"


def convert_inline(text: str, note_rel_posix: str) -> str:
    # Escape HTML first, then allow safe line breaks (<br> / <br />) used in Markdown tables
    escaped = html.escape(text, quote=False)
    escaped = re.sub(r"&lt;br\s*/?&gt;", "<br />", escaped, flags=re.I)

    # Inline images ![alt](src)
    def repl_img(match: re.Match[str]) -> str:
        alt = match.group(1)
        src = match.group(2).strip()
        if src.startswith("./"):
            src = f"{RAW_BASE}/{note_rel_posix}/{src[2:]}"
        elif not src.startswith(("http://", "https://")):
            src = f"{RAW_BASE}/{note_rel_posix}/{src}"
        return (
            f'<img src="{html.escape(src, quote=True)}" alt="{html.escape(alt, quote=True)}" '
            f'style="display:block;max-width:100%;height:auto;margin:16px auto;border-radius:10px;'
            f'border:1px solid #EAE4DA;" />'
        )

    escaped = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", repl_img, escaped)

    # Links [text](url)
    def repl_link(match: re.Match[str]) -> str:
        label = match.group(1)
        href = match.group(2).strip()
        return (
            f'<a href="{html.escape(href, quote=True)}" '
            f'style="color:#C85A32;text-decoration:underline;word-break:break-all;">{label}</a>'
        )

    escaped = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", repl_link, escaped)

    # Inline code `code`
    escaped = re.sub(
        r"`([^`]+)`",
        r'<code style="background:#F3EFE8;color:#A64221;padding:2px 6px;border-radius:4px;'
        r'font-size:13.5px;font-family:Consolas,Menlo,monospace;">\1</code>',
        escaped,
    )

    # Bold **text**
    escaped = re.sub(
        r"\*\*([^*]+)\*\*",
        r'<strong style="color:#1D1C1A;font-weight:700;">\1</strong>',
        escaped,
    )

    # Italic *text*
    escaped = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", escaped)

    return escaped


def parse_table_row(line: str) -> list[str]:
    stripped = line.strip()
    if stripped.startswith("|"):
        stripped = stripped[1:]
    if stripped.endswith("|"):
        stripped = stripped[:-1]
    return [cell.strip() for cell in stripped.split("|")]


def is_table_separator(line: str) -> bool:
    cells = parse_table_row(line)
    if not cells:
        return False
    return all(bool(re.match(r"^:?-{3,}:?$", c)) for c in cells)


def markdown_to_wechat_html(md_text: str, note_rel_posix: str) -> tuple[str, str]:
    lines = md_text.splitlines()
    blocks: list[str] = []
    title = "买前调研笔记"
    i = 0
    n = len(lines)

    while i < n:
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        # Horizontal rule
        if re.match(r"^([-*_])\1{2,}$", stripped):
            blocks.append(
                '<hr style="border:none;border-top:1px solid #E6DFD3;margin:24px 0;" />'
            )
            i += 1
            continue

        # Headings
        m_h = re.match(r"^(#{1,4})\s+(.+)$", stripped)
        if m_h:
            level = len(m_h.group(1))
            raw_text = m_h.group(2).strip()
            inner = convert_inline(raw_text, note_rel_posix)
            if level == 1:
                title = raw_text
                blocks.append(
                    f'<h1 style="font-size:22px;line-height:1.4;font-weight:700;color:#1D1C1A;'
                    f'margin:0 0 18px 0;padding-bottom:12px;border-bottom:2px solid #C85A32;">'
                    f"{inner}</h1>"
                )
            elif level == 2:
                blocks.append(
                    f'<h2 style="font-size:18px;line-height:1.45;font-weight:700;color:#1D1C1A;'
                    f'margin:28px 0 12px 0;padding-left:10px;border-left:4px solid #C85A32;">'
                    f"{inner}</h2>"
                )
            elif level == 3:
                blocks.append(
                    f'<h3 style="font-size:16px;line-height:1.5;font-weight:700;color:#2E2B27;'
                    f'margin:20px 0 8px 0;">{inner}</h3>'
                )
            else:
                blocks.append(
                    f'<h4 style="font-size:15px;line-height:1.5;font-weight:700;color:#4A4640;'
                    f'margin:16px 0 6px 0;">{inner}</h4>'
                )
            i += 1
            continue

        # Standalone image line
        m_img = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)$", stripped)
        if m_img:
            alt = m_img.group(1).strip()
            img_html = convert_inline(stripped, note_rel_posix)
            caption = (
                f'<p style="text-align:center;font-size:12.5px;color:#7A746B;margin:-8px 0 18px 0;">'
                f"{html.escape(alt)}</p>"
                if alt
                else ""
            )
            blocks.append(f'<figure style="margin:18px 0;">{img_html}{caption}</figure>')
            i += 1
            continue

        # Blockquote
        if stripped.startswith(">"):
            quote_lines: list[str] = []
            while i < n and lines[i].strip().startswith(">"):
                quote_lines.append(re.sub(r"^>\s?", "", lines[i].strip()))
                i += 1
            quote_body = "<br />".join(
                convert_inline(ql, note_rel_posix) for ql in quote_lines if ql
            )
            blocks.append(
                f'<blockquote style="margin:16px 0;padding:12px 16px;background:#FAF6F0;'
                f'border-left:3.5px solid #C85A32;border-radius:0 8px 8px 0;'
                f'color:#4A4640;font-size:14.5px;line-height:1.75;">{quote_body}</blockquote>'
            )
            continue

        # Markdown Table
        if "|" in stripped and i + 1 < n and is_table_separator(lines[i + 1]):
            headers = parse_table_row(lines[i])
            i += 2
            rows: list[list[str]] = []
            while i < n and lines[i].strip() and "|" in lines[i]:
                rows.append(parse_table_row(lines[i]))
                i += 1

            th_html = "".join(
                f'<th style="background:#F3EFE8;color:#1D1C1A;font-weight:700;text-align:left;'
                f'padding:9px 10px;border:1px solid #E2DACD;font-size:13.5px;">'
                f"{convert_inline(h, note_rel_posix)}</th>"
                for h in headers
            )
            tr_html_list: list[str] = []
            for idx, r in enumerate(rows):
                bg = "#FFFFFF" if idx % 2 == 0 else "#FCFBF8"
                padded = r + [""] * max(0, len(headers) - len(r))
                tds = "".join(
                    f'<td style="padding:8px 10px;border:1px solid #E8E1D6;color:#3B3732;'
                    f'font-size:13.5px;line-height:1.6;vertical-align:top;background:{bg};">'
                    f"{convert_inline(cell, note_rel_posix)}</td>"
                    for cell in padded[: len(headers)]
                )
                tr_html_list.append(f"<tr>{tds}</tr>")

            blocks.append(
                '<section style="overflow-x:auto;margin:16px 0;">'
                '<table style="width:100%;border-collapse:collapse;table-layout:auto;">'
                f"<thead><tr>{th_html}</tr></thead>"
                f"<tbody>{''.join(tr_html_list)}</tbody>"
                "</table></section>"
            )
            continue

        # Unordered list
        if re.match(r"^[-*+]\s+", stripped):
            items: list[str] = []
            while i < n and re.match(r"^\s*[-*+]\s+", lines[i]):
                item_text = re.sub(r"^\s*[-*+]\s+", "", lines[i]).strip()
                # Handle task checkbox
                item_text = re.sub(r"^\[ \]\s*", "☐ ", item_text)
                item_text = re.sub(r"^\[x\]\s*", "☑ ", item_text, flags=re.I)
                items.append(
                    f'<li style="margin:6px 0;line-height:1.75;color:#2E2B27;font-size:15px;">'
                    f"{convert_inline(item_text, note_rel_posix)}</li>"
                )
                i += 1
            blocks.append(
                f'<ul style="margin:12px 0 16px 0;padding-left:20px;">{"".join(items)}</ul>'
            )
            continue

        # Ordered list
        if re.match(r"^\d+\.\s+", stripped):
            items = []
            while i < n and re.match(r"^\s*\d+\.\s+", lines[i]):
                item_text = re.sub(r"^\s*\d+\.\s+", "", lines[i]).strip()
                items.append(
                    f'<li style="margin:6px 0;line-height:1.75;color:#2E2B27;font-size:15px;">'
                    f"{convert_inline(item_text, note_rel_posix)}</li>"
                )
                i += 1
            blocks.append(
                f'<ol style="margin:12px 0 16px 0;padding-left:22px;">{"".join(items)}</ol>'
            )
            continue

        # Paragraph
        para_lines: list[str] = []
        while (
            i < n
            and lines[i].strip()
            and not re.match(r"^(#{1,4}\s+|[-*+]\s+|\d+\.\s+|>|([-*_])\2{2,}$|!\[)", lines[i].strip())
        ):
            if "|" in lines[i] and i + 1 < n and is_table_separator(lines[i + 1]):
                break
            para_lines.append(lines[i].strip())
            i += 1

        para_text = " ".join(para_lines)
        blocks.append(
            f'<p style="margin:12px 0;font-size:15px;line-height:1.8;color:#2E2B27;'
            f'letter-spacing:0.3px;">{convert_inline(para_text, note_rel_posix)}</p>'
        )

    article_html = "\n".join(blocks)
    full_html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{html.escape(title)}</title>
</head>
<body style="margin:0;padding:24px 16px;background:#FAF8F4;font-family:-apple-system,BlinkMacSystemFont,'PingFang SC','Microsoft YaHei','Noto Sans SC',sans-serif;">
  <section style="max-width:677px;margin:0 auto;padding:28px 24px;background:#FFFFFF;border-radius:12px;border:1px solid #ECE6DC;">
{article_html}
  </section>
</body>
</html>
"""
    return title, full_html


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: python scripts/md-to-wechat-html.py notes/<slug>", file=sys.stderr)
        return 1

    repo_root = Path(__file__).resolve().parent.parent
    note_dir = Path(sys.argv[1])
    if not note_dir.is_absolute():
        note_dir = (repo_root / note_dir).resolve()

    md_path = note_dir / "wechat.md"
    if not md_path.exists():
        print(f"Missing {md_path}", file=sys.stderr)
        return 1

    rel_posix = note_dir.relative_to(repo_root).as_posix()
    md_text = md_path.read_text(encoding="utf-8")
    _, html_out = markdown_to_wechat_html(md_text, rel_posix)

    out_path = note_dir / "wechat.html"
    out_path.write_text(html_out, encoding="utf-8")
    print(f"Generated: {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
