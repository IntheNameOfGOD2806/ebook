# Ebook Reader — Tủ Sách Ebook HTML Tiếng Việt

Kho lưu trữ và trình tạo ebook HTML tiếng Việt đa tác phẩm. Mỗi cuốn sách được biên dịch thành một file `.html` độc lập (mở trực tiếp offline trên máy tính, điện thoại hoặc xuất bản lên GitHub Pages), dùng chung giao diện đọc sách và trang chủ tủ sách.

## Cấu trúc thư mục

```text
ebook-reader/
├── index.html                  # Trang chủ Tủ Sách (tự động tạo bởi scripts/build.py)
├── assets/
│   ├── reader.css              # Giao diện đọc sách dùng chung (3 chế độ màu, responsive, in ấn)
│   └── reader.js               # Mục lục, cỡ chữ, đổi theme, thanh tiến trình, lưu vị trí đọc
├── templates/
│   ├── book.html               # Khung HTML dùng chung cho mỗi tác phẩm
│   └── library.html            # Khung HTML cho trang chủ Tủ Sách
├── scripts/
│   ├── build.py                # Biên dịch toàn bộ tác phẩm -> dist/*.html & index.html
│   └── new_book.py             # Tạo nhanh thư mục khung cho tác phẩm mới
├── books/
│   └── homeland/               # Mỗi tác phẩm nằm trong một thư mục riêng theo slug
│       ├── book.json           # Thông tin sách, danh sách phần/chương, bảng thuật ngữ
│       ├── glossary.md         # Bảng thuật ngữ dịch thuật nhất quán
│       ├── source/             # File gốc (PDF/EPUB/TXT — được ignore khi đẩy Git)
│       └── chapters/
│           └── part-1/         # Các file chương HTML tách lẻ theo từng phần
└── dist/
    └── homeland.html           # Ebook HTML hoàn chỉnh tự chứa CSS/JS
```

## Cách sử dụng

### 1. Biên dịch lại toàn bộ thư viện
```bash
python3 scripts/build.py
```
Lệnh này sẽ sinh tất cả các sách trong `books/` ra `dist/<slug>.html` và cập nhật trang chủ `index.html`.

### 2. Thêm một tác phẩm mới
```bash
python3 scripts/new_book.py exile --title "Lưu Đày" --original "Exile" --author "R.A. Salvatore" --series "Huyền Thoại Drizzt · Quyển II"
```
Sau đó:
1. Đặt file nguồn (PDF/EPUB/TXT) vào `books/<slug>/source/`.
2. Cập nhật bảng thuật ngữ trong `books/<slug>/glossary.md`.
3. Thêm các file chương đã dịch vào `books/<slug>/chapters/part-1/` (hoặc `part-2/`, ...) và khai báo trong `books/<slug>/book.json`.
4. Chạy `python3 scripts/build.py` để tạo bản ebook mới và cập nhật `index.html`.

### 3. Thêm Phần tiếp theo cho tác phẩm có sẵn (ví dụ: Phần Hai của *Homeland*)
1. Tạo thư mục `books/homeland/chapters/part-2/` và đặt các file chương mới vào đó.
2. Thêm các mục chương mới vào mảng `"chapters"` trong `books/homeland/book.json`.
3. Chạy `python3 scripts/build.py`.
