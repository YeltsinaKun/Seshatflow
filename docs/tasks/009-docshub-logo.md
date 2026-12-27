# 009 — Gắn bộ nhận diện Docs Hub

Trạng thái: đang làm — lint/format/check/makemigrations qua; bước test trong `check.ps1` treo, chưa xác minh xong
Người viết: Codex, ngày: 2026-12-27

## Mục tiêu
Thay các logo và icon cũ bằng bộ Docs Hub, hiển thị đúng Light/Dark/System theo state theme hiện có.

## Ngoài phạm vi
- Không đổi nghiệp vụ, bố cục màn hoặc dependency.
- Không tạo web manifest vì dự án hiện không có manifest.

## Quy tắc
- Dùng logo SVG qua `<img>`; logo ngang bỏ thẻ nền `<rect x="-2000" ...>`.
- Sidebar mở rộng và header dùng logo ngang theo theme; sidebar thu gọn dùng app icon.
- Login dùng logo transparent theo theme; icon iOS là app icon nền vuông.
- Favicon dùng app icon SVG và fallback PNG 16/32/48; in dùng mono black.

## File dự kiến sửa
- `templates/base.html`, `templates/registration/login.html`, `documents/templates/documents/print_po.html`
- `assets/css/base.css`, `docs/handoff.md`
- `static/images/docshub-*`

## Điều kiện xong
- Kiểm tra đường dẫn asset, SVG nền trong suốt và kích thước icon raster.
- Cập nhật `docs/handoff.md`; không thay đổi nghiệp vụ.

