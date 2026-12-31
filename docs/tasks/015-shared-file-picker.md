# 015 — Partial chọn tệp dùng chung

Trạng thái: blocked
Người viết: Chủ dự án, ngày: 2026-12-31

## Mục tiêu
Tạo một partial chọn tệp dùng chung cho trang Nhập và In chứng từ, có hiển thị tên tệp và hoạt động ổn định sau form reset/HTMX swap.

## Ngoài phạm vi
- Không đổi `type`, `name`, `id`, `accept` hoặc thuộc tính `hx-*` hiện có của input/form.
- Không đổi xử lý nghiệp vụ phía server hay quy tắc workbook.
- Không chạy `verify-ui` hoặc commit theo yêu cầu của chủ dự án.

## Quy tắc nghiệp vụ
- Không áp dụng.

## Luồng người dùng
1. Nhấn nút Chọn tệp và chọn workbook.
2. Xem tên tệp trong khung kế bên; trang Nhập tự gửi theo HTMX, trang In chứng từ gửi khi nhấn Find PO and BB.

## Trạng thái giao diện bắt buộc
- Trống và đã chọn tệp; khi form reset, tên quay về thông báo trống.
- Nút file có tên truy cập và focus ring.

## Ca kiểm
- `npm run assets:build`
- `python manage.py test documents`
- Chọn tệp và gửi form trên cả hai trang bằng test database cô lập; xác nhận reset và sự kiện sau thay DOM.
- Chưa hoàn tất: Playwright từ chối truy cập tệp kiểm tra bên ngoài các allowed roots; không thử di chuyển hoặc đóng gói lại tệp để lách hạn chế.

## File dự kiến sửa
- `assets/css/input.css`
- `documents/templates/documents/import.html`
- `documents/templates/documents/print_po.html`
- `documents/templates/documents/partials/file_picker.html`
- `static/js/file-picker.js`
- `locale/vi/LC_MESSAGES/django.po` và `.mo`
- `docs/design-system.md`
- `documents/tests_views_import.py`
- `documents/tests_po_print.py`
- `docs/handoff.md`

## Chờ xác nhận (dùng mặc định)
- Msgid cho nút và trạng thái trống → `Choose file`, `No file selected`.

## Điều kiện xong
- Asset build và test documents qua.
- Chọn tệp, reset, và gửi form được kiểm tra trên cả hai trang.
- Cập nhật `docs/handoff.md`; không commit.
