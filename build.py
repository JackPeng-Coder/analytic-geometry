# -*- coding: utf-8 -*-
"""Assemble the handbook HTML, paginate with Paged.js, and print to PDF."""
from __future__ import annotations

import html
import re
import sys
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import fitz
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
OUT_PDF = ROOT / "高考数学解析几何知识手册.pdf"
PREVIEW_DIR = ROOT / "preview"

FRAGMENTS = [
    "front.html",
    "ch01.html",
    "ch02.html",
    "ch03.html",
    "ch04.html",
    "ch05.html",
    "ch06.html",
    "ch07.html",
    "ch08.html",
    "ch09.html",
    "ch10.html",
    "appendix.html",
]

TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>高考数学解析几何知识手册</title>
<link rel="stylesheet" href="../node_modules/katex/dist/katex.min.css">
<link rel="stylesheet" href="styles.css">
</head>
<body>
{content}
<script src="../node_modules/katex/dist/katex.min.js"></script>
<script src="../node_modules/katex/dist/contrib/auto-render.min.js"></script>
<script>
  renderMathInElement(document.body, {
    delimiters: [
      {left: "$$", right: "$$", display: true},
      {left: "\\\\[", right: "\\\\]", display: true},
      {left: "$", right: "$", display: false},
      {left: "\\\\(", right: "\\\\)", display: false}
    ],
    throwOnError: false,
    strict: false,
    trust: false
  });
</script>
<script src="../node_modules/pagedjs/dist/paged.polyfill.js"></script>
</body>
</html>
"""


def strip_tags(s: str) -> str:
    s = re.sub(r"<[^>]+>", "", s)
    s = html.unescape(s)
    return re.sub(r"\s+", " ", s).strip()


def build_toc(fragments: list[str]) -> str:
    entries: list[str] = ['<div class="toc">']
    for label, href in [("前言", "preface"), ("阅读指南", "guide")]:
        entries.append(
            f'<div class="lvl1"><a href="#{href}">'
            f'<span class="t">{label}</span><span class="dots"></span></a></div>'
        )
    for name in fragments:
        text = (SRC / name).read_text(encoding="utf-8")
        # Part opener
        for m in re.finditer(
            r'<section class="part-opener"[^>]*id="([^"]+)"[^>]*>(.*?)</section>',
            text,
            re.S,
        ):
            pid, body = m.group(1), m.group(2)
            num = re.search(r'<div class="part-number">(.*?)</div>', body, re.S)
            title = re.search(r'<h1 class="part-title">(.*?)</h1>', body, re.S)
            if title:
                label = (strip_tags(num.group(1)) + "　" if num else "") + strip_tags(title.group(1))
                entries.append(
                    f'<div class="toc-part"><a href="#{pid}">'
                    f'<span class="t">{html.escape(label)}</span><span class="dots"></span></a></div>'
                )
        # Chapters and sections
        for m in re.finditer(r'<section class="chapter"[^>]*id="([^"]+)"[^>]*>(.*?)</section>', text, re.S):
            section_id, body = m.group(1), m.group(2)
            h1 = re.search(r'<h1[^>]*id="([^"]+)"[^>]*>(.*?)</h1>', body, re.S)
            if h1:
                cid, ctitle = h1.group(1), strip_tags(h1.group(2))
            else:
                cid = section_id
                h1_any = re.search(r'<h1[^>]*>(.*?)</h1>', body, re.S)
                ctitle = strip_tags(h1_any.group(1)) if h1_any else section_id
            entries.append(
                f'<div class="toc-chapter"><div class="lvl1"><a href="#{cid}">'
                f'<span class="t">{html.escape(ctitle)}</span><span class="dots"></span></a></div>'
            )
            for h in re.finditer(r'<h([23])[^>]*id="([^"]+)"[^>]*>(.*?)</h\1>', body, re.S):
                level, sid, stitle = h.group(1), h.group(2), strip_tags(h.group(3))
                cls = "lvl2" if level == "2" else "lvl3"
                entries.append(
                    f'<div class="{cls}"><a href="#{sid}">'
                    f'<span class="t">{html.escape(stitle)}</span><span class="dots"></span></a></div>'
                )
            entries.append("</div>")
    entries.append("</div>")
    return "\n".join(entries)


def assemble() -> tuple[str, str]:
    used = []
    for name in FRAGMENTS:
        p = SRC / name
        if p.exists():
            used.append(name)
        else:
            print(f"[warn] missing fragment: {name}")

    content_parts = []
    for name in used:
        text = (SRC / name).read_text(encoding="utf-8")
        content_parts.append(text)
    content = "\n\n".join(content_parts)

    toc = build_toc(used)
    if "<!--TOC-->" not in content:
        raise SystemExit("front.html 缺少 <!--TOC--> 占位符")
    content = content.replace("<!--TOC-->", toc)

    page = TEMPLATE.replace("{content}", content)
    (SRC / "index.html").write_text(page, encoding="utf-8")
    return str(SRC / "index.html"), toc


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass


def start_server() -> tuple[ThreadingHTTPServer, int]:
    handler = lambda *a, **kw: QuietHandler(*a, directory=str(ROOT), **kw)
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    return httpd, port


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    index_path, toc_html = assemble()
    httpd, port = start_server()
    url = f"http://127.0.0.1:{port}/src/index.html"
    print(f"[info] serving {url}")

    PREVIEW_DIR.mkdir(exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1200, "height": 1600})
        page.goto(url, wait_until="load", timeout=120000)
        page.wait_for_selector(".pagedjs_page", timeout=120000)

        # Wait until the page count is stable.
        last = -1
        stable = 0
        for _ in range(80):
            n = page.eval_on_selector_all(".pagedjs_page", "els => els.length")
            if n == last and n > 0:
                stable += 1
                if stable >= 2:
                    break
            else:
                stable = 0
                last = n
            page.wait_for_timeout(300)

        page.wait_for_timeout(800)
        n_pages = page.eval_on_selector_all(".pagedjs_page", "els => els.length")
        print(f"[info] paginated pages: {n_pages}")

        # Collect heading -> page number for PDF outline.
        outline = page.evaluate(
            """() => {
              const pages = [...document.querySelectorAll('.pagedjs_page')];
              const pageIndex = new Map(pages.map((p, i) => [p, i + 1]));
              const result = [];
              document.querySelectorAll('.toc a[href^="#"]').forEach(a => {
                const id = a.getAttribute('href').slice(1);
                const target = document.getElementById(id);
                if (!target) return;
                const pg = target.closest('.pagedjs_page');
                if (!pg) return;
                const label = a.querySelector('.t')?.textContent?.trim() || a.textContent.trim();
                const level = (a.closest('.lvl2') || a.closest('.lvl3')) ? 2 : 1;
                result.push({id, label, page: pageIndex.get(pg), level});
              });
              return result;
            }"""
        )

        page.pdf(
            path=str(OUT_PDF),
            format="A4",
            print_background=True,
            prefer_css_page_size=True,
            margin={"top": "0", "bottom": "0", "left": "0", "right": "0"},
            display_header_footer=False,
        )
        browser.close()

    httpd.shutdown()

    # Post-process: metadata, outline, preview images.
    doc = fitz.open(OUT_PDF)
    doc.set_metadata(
        {
            "title": "高考数学解析几何知识手册",
            "author": "知识整理",
            "subject": "直线与圆、圆锥曲线知识、结论与方法",
            "keywords": "高考数学, 解析几何, 直线, 圆, 椭圆, 双曲线, 抛物线",
            "creator": "Paged.js + Chromium",
        }
    )
    toc = []
    for item in outline:
        if item.get("page"):
            toc.append([int(item.get("level", 1)), item["label"], int(item["page"])])
    if toc:
        # Deduplicate consecutive identical labels.
        clean = []
        for row in toc:
            if not clean or clean[-1] != row:
                clean.append(row)
        doc.set_toc(clean)
    doc.saveIncr()
    print(f"[info] PDF pages: {doc.page_count}")
    doc.close()

    # Render a few preview pages for visual QA.
    doc = fitz.open(OUT_PDF)
    for i in range(min(8, doc.page_count)):
        pix = doc[i].get_pixmap(dpi=110)
        pix.save(PREVIEW_DIR / f"page-{i+1:02d}.png")
    doc.close()
    print(f"[done] {OUT_PDF}")


if __name__ == "__main__":
    main()
