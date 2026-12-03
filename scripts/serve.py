#!/usr/bin/env python3
"""Khởi chạy máy chủ HTTP cục bộ để mở Tủ Sách (index.html) mượt mà trên mọi trình duyệt (kể cả Flatpak).

Cách dùng:
  python3 scripts/serve.py          # Mở tại http://localhost:8000
  python3 scripts/serve.py 8080     # Đổi cổng sang 8080
"""

import http.server
import os
import socketserver
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8000

os.chdir(ROOT)


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


with socketserver.TCPServer(("127.0.0.1", PORT), QuietHandler) as httpd:
    print(f"Tủ Sách đang chạy tại: http://127.0.0.1:{PORT}/")
    print("Nhấn Ctrl+C để dừng.")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nĐã dừng máy chủ.")
