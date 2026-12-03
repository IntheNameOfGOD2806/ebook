#!/usr/bin/env python3
"""Build all (or selected) books in books/<slug>/ into standalone HTML files in dist/
and regenerate the library homepage index.html.

Usage:
  python3 scripts/build.py              # Build all books + index.html
  python3 scripts/build.py homeland     # Build only 'homeland' + index.html
"""

import base64
import html
import json
import mimetypes
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BOOKS_DIR = ROOT / "books"
ASSETS_DIR = ROOT / "assets"
TEMPLATES_DIR = ROOT / "templates"
DIST_DIR = ROOT / "dist"


def strip_html(text: str) -> str:
    return re.sub(r"<[^>]+>", " ", text)


def count_words(html_text: str) -> int:
    return len(re.findall(r"\S+", strip_html(html_text)))


def load_fragment(path: Path) -> str:
    if not path.exists():
        raise FileNotFoundError(f"Missing chapter file: {path}")
    text = path.read_text(encoding="utf-8").strip()
    text = re.sub(r"^```html\s*", "", text)
    text = re.sub(r"\s*```$", "", text)
    return text.strip()


def render_template(template_text: str, replacements: dict[str, str]) -> str:
    out = template_text
    for key, val in replacements.items():
        out = out.replace("{{" + key + "}}", val)
    return out


def build_book(book_dir: Path, book_template: str, inline_css: str, inline_js: str) -> dict:
    meta_path = book_dir / "book.json"
    if not meta_path.exists():
        raise FileNotFoundError(f"Missing book.json in {book_dir}")

    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    slug = meta.get("slug") or book_dir.name
    chapters = meta.get("chapters", [])

    toc_items = []
    sections_html = []
    total_words = 0

    # Load book images as data URIs (works even when opened as a single file in Flatpak browsers)
    src_images_dir = book_dir / "images"
    image_data_uris: dict[str, str] = {}
    if src_images_dir.is_dir():
        for img_file in src_images_dir.iterdir():
            if img_file.is_file():
                mime, _ = mimetypes.guess_type(img_file.name)
                mime = mime or "image/jpeg"
                b64 = base64.b64encode(img_file.read_bytes()).decode("ascii")
                image_data_uris[img_file.name] = f"data:{mime};base64,{b64}"

    def inline_img_src(match: re.Match) -> str:
        fname = match.group(1)
        if fname in image_data_uris:
            return f'src="{image_data_uris[fname]}"'
        return match.group(0)

    for idx, ch in enumerate(chapters):
        content = load_fragment(book_dir / ch["file"])
        if image_data_uris:
            content = re.sub(r'src="images/([^"]+)"', inline_img_src, content)
        words = count_words(content)
        total_words += words
        read_min = max(1, round(words / 220))

        toc_items.append(
            f'''<li>
              <a href="#{ch['id']}" class="toc-link" data-target="{ch['id']}">
                <span class="toc-title">{html.escape(ch['label'])}</span>
                <span class="toc-meta">{read_min} phút</span>
              </a>
            </li>'''
        )

        if idx > 0:
            prev_ch = chapters[idx - 1]
            prev_btn = f'<a class="nav-btn nav-prev" href="#{prev_ch["id"]}">← {html.escape(prev_ch["label"])}</a>'
        else:
            prev_btn = "<span></span>"

        if idx < len(chapters) - 1:
            next_ch = chapters[idx + 1]
            next_btn = f'<a class="nav-btn nav-next" href="#{next_ch["id"]}">{html.escape(next_ch["label"])} →</a>'
        else:
            end_note = meta.get("end_note", "Hết")
            next_btn = f'<span class="nav-end">{html.escape(end_note)}</span>'

        kind = ch.get("kind", "chapter")
        en_label = ch.get("en_label", "")
        meta_line = f"{html.escape(en_label)} · ~{read_min} phút đọc" if en_label else f"~{read_min} phút đọc"

        sections_html.append(f'''
      <article id="{ch['id']}" class="ebook-section kind-{kind}" data-title="{html.escape(ch['label'])}">
        <header class="chapter-header">
          <div class="chapter-eyebrow">{html.escape(ch.get('subtitle', ''))}</div>
          <h2 class="chapter-title">{html.escape(ch['title'])}</h2>
          <div class="chapter-original">{meta_line}</div>
          <div class="chapter-ornament" aria-hidden="true"><span></span>◆<span></span></div>
        </header>
        <div class="chapter-body">
          {content}
        </div>
        <nav class="chapter-footer-nav" aria-label="Điều hướng chương">
          {prev_btn}
          {next_btn}
        </nav>
      </article>
        ''')

    glossary = meta.get("glossary", [])
    if glossary:
        glossary_toc = '''<li>
        <a href="#glossary" class="toc-link" data-target="glossary">
          <span class="toc-title">Phụ Lục: Thuật Ngữ &amp; Nhân Vật</span>
          <span class="toc-meta">Tra cứu</span>
        </a>
      </li>'''
        glossary_items = "\n".join(
            f'<div class="glossary-item"><strong>{html.escape(g["term"])}:</strong> {html.escape(g["desc"])}</div>'
            for g in glossary
        )
        glossary_section = f'''
    <section id="glossary" class="glossary-box">
      <h3>Phụ Lục: Thuật Ngữ &amp; Nhân Vật Chính</h3>
      <div class="glossary-grid">
        {glossary_items}
      </div>
    </section>'''
    else:
        glossary_toc = ""
        glossary_section = ""

    dedication = meta.get("dedication", "").strip()
    dedication_html = f'<p class="dedication">{html.escape(dedication)}</p>' if dedication else ""

    series_en = meta.get("series_en", "").strip()
    series_en_suffix = f" — {html.escape(series_en)}" if series_en else ""

    first_chapter_id = chapters[0]["id"] if chapters else "cover"
    title = meta["title"]
    orig_title = meta.get("original_title", "")
    author = meta.get("author", "")
    page_title = f"{title} ({orig_title}) | {author}" if orig_title else f"{title} | {author}"

    rendered = render_template(
        book_template,
        {
            "LANGUAGE": meta.get("language", "vi"),
            "DEFAULT_THEME": meta.get("default_theme", "underdark"),
            "ACCENT": meta.get("accent", "#a78bfa"),
            "PAGE_TITLE": html.escape(page_title),
            "INLINE_CSS": inline_css,
            "INLINE_JS": inline_js,
            "SLUG": html.escape(slug),
            "TITLE": html.escape(title),
            "TITLE_UPPER": html.escape(title.upper()),
            "ORIGINAL_TITLE": html.escape(orig_title),
            "SERIES": html.escape(meta.get("series", "")),
            "SERIES_EN_SUFFIX": series_en_suffix,
            "AUTHOR_UPPER": html.escape(author.upper()),
            "STATUS": html.escape(meta.get("status", "")),
            "EDITION_NOTE": meta.get("edition_note", ""),
            "DEDICATION_HTML": dedication_html,
            "FIRST_CHAPTER_ID": first_chapter_id,
            "TOC_ITEMS": "\n".join(toc_items),
            "GLOSSARY_TOC_ITEM": glossary_toc,
            "CHAPTER_SECTIONS": "\n".join(sections_html),
            "GLOSSARY_SECTION": glossary_section,
            "TOTAL_WORDS": f"{total_words:,}",
        },
    )

    DIST_DIR.mkdir(parents=True, exist_ok=True)
    out_path = DIST_DIR / f"{slug}.html"
    out_path.write_text(rendered, encoding="utf-8")
    print(f"  [OK] {slug}: {out_path.relative_to(ROOT)} ({len(chapters)} mục, ~{total_words:,} từ)")

    return {
        "slug": slug,
        "title": title,
        "original_title": orig_title,
        "series": meta.get("series", ""),
        "author": author,
        "status": meta.get("status", ""),
        "summary": meta.get("summary", ""),
        "accent": meta.get("accent", "#a78bfa"),
        "chapters_count": len(chapters),
        "total_words": total_words,
        "read_hours": max(1, round(total_words / 220)),
    }


def build_library(books_info: list[dict], library_template: str):
    cards = []
    total_words = sum(b["total_words"] for b in books_info)
    for b in books_info:
        orig = f"{b['original_title']} · {b['author']}" if b["original_title"] else b["author"]
        cards.append(f'''
      <article class="book-card" style="--card-accent: {html.escape(b['accent'])};">
        <div class="card-series">{html.escape(b['series'] or 'Tác phẩm độc lập')}</div>
        <h2 class="card-title">{html.escape(b['title'])}</h2>
        <div class="card-orig">{html.escape(orig)}</div>
        <p class="card-summary">{html.escape(b['summary'])}</p>
        <div class="card-meta">
          <span class="pill">{html.escape(b['status'] or 'Bản dịch tiếng Việt')}</span>
          <span class="pill">{b['chapters_count']} phần/chương</span>
          <span class="pill">~{b['total_words']:,} từ</span>
        </div>
        <a class="card-action" href="dist/{html.escape(b['slug'])}.html">Đọc ngay →</a>
      </article>
        ''')

    rendered = render_template(
        library_template,
        {
            "BOOK_COUNT": str(len(books_info)),
            "TOTAL_LIBRARY_WORDS": f"{total_words:,}",
            "BOOK_CARDS": "\n".join(cards),
        },
    )
    index_path = ROOT / "index.html"
    index_path.write_text(rendered, encoding="utf-8")
    print(f"  [OK] Library homepage: {index_path.relative_to(ROOT)} ({len(books_info)} tác phẩm)")


def main():
    targets = set(sys.argv[1:])
    book_template = (TEMPLATES_DIR / "book.html").read_text(encoding="utf-8")
    library_template = (TEMPLATES_DIR / "library.html").read_text(encoding="utf-8")
    inline_css = (ASSETS_DIR / "reader.css").read_text(encoding="utf-8")
    inline_js = (ASSETS_DIR / "reader.js").read_text(encoding="utf-8")

    book_dirs = sorted(p for p in BOOKS_DIR.iterdir() if p.is_dir() and (p / "book.json").exists())
    if not book_dirs:
        print("Không tìm thấy tác phẩm nào trong thư mục books/.")
        return

    print("Đang biên dịch ebook...")
    all_info = []
    for bdir in book_dirs:
        if targets and bdir.name not in targets:
            # Still collect info for index.html if already built or from chapters
            info = build_book(bdir, book_template, inline_css, inline_js)
            all_info.append(info)
        else:
            info = build_book(bdir, book_template, inline_css, inline_js)
            all_info.append(info)

    build_library(all_info, library_template)
    print("Hoàn tất!")


if __name__ == "__main__":
    main()
