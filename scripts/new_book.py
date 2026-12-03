#!/usr/bin/env python3
"""Khởi tạo thư mục khung cho một tác phẩm mới trong books/<slug>/.

Cách dùng:
  python3 scripts/new_book.py <slug> --title "Tên Tiếng Việt" --original "Original Title" --author "Tác giả"
"""

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BOOKS_DIR = ROOT / "books"


def main():
    parser = argparse.ArgumentParser(description="Tạo cấu trúc thư mục cho một tác phẩm mới.")
    parser.add_argument("slug", help="Tên thư mục không dấu (vd: exile, dune, neuromancer)")
    parser.add_argument("--title", default="Tên Tác Phẩm", help="Tên tiếng Việt")
    parser.add_argument("--original", default="", help="Tên gốc")
    parser.add_argument("--author", default="Tác Giả", help="Tên tác giả")
    parser.add_argument("--series", default="", help="Tên bộ sách (nếu có)")
    parser.add_argument("--accent", default="#a78bfa", help="Màu nhấn giao diện (hex)")
    args = parser.parse_args()

    book_dir = BOOKS_DIR / args.slug
    if book_dir.exists():
        print(f"Thư mục {book_dir} đã tồn tại!")
        return

    (book_dir / "source").mkdir(parents=True)
    (book_dir / "chapters" / "part-1").mkdir(parents=True)

    sample_chapter = book_dir / "chapters" / "part-1" / "01-ch1.html"
    sample_chapter.write_text(
        "<p>Nội dung chương 1 sẽ được đặt tại đây.</p>\n",
        encoding="utf-8",
    )

    glossary = book_dir / "glossary.md"
    glossary.write_text(
        f"# Bảng Thuật Ngữ Dịch Thuật — {args.title}\n\n"
        "## Nhân vật\n- ...\n\n"
        "## Địa danh & Thuật ngữ\n- ...\n",
        encoding="utf-8",
    )

    meta = {
        "slug": args.slug,
        "title": args.title,
        "original_title": args.original,
        "series": args.series,
        "series_en": "",
        "author": args.author,
        "language": "vi",
        "default_theme": "underdark",
        "accent": args.accent,
        "status": "Đang biên soạn",
        "edition_note": "Bản dịch tiếng Việt",
        "dedication": "",
        "end_note": "Đang tiếp tục cập nhật",
        "summary": "Tóm tắt ngắn về tác phẩm.",
        "chapters": [
            {
                "id": "chapter-1",
                "file": "chapters/part-1/01-ch1.html",
                "label": "Chương 1: Mở Đầu",
                "en_label": "Chapter 1",
                "title": "Mở Đầu",
                "subtitle": "Chương 1",
                "kind": "chapter",
            }
        ],
        "glossary": [],
    }
    (book_dir / "book.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Đã khởi tạo tác phẩm mới tại: books/{args.slug}/")
    print(f"Tiếp theo: đặt file nguồn vào books/{args.slug}/source/, thêm chương vào chapters/, rồi chạy: python3 scripts/build.py")


if __name__ == "__main__":
    main()
