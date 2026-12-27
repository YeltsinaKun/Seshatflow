# 007 — Language preferences

Trạng thái: đã triển khai; kiểm tra browser còn treo
Người viết: Codex, ngày: 2026-12-22

## Mục tiêu
Thêm chọn English/Tiếng Việt bằng Django gettext và lưu lựa chọn theo trình duyệt.

## Ngoài phạm vi
- Không dịch dữ liệu nghiệp vụ, tên sheet, nội dung workbook hoặc header bảng kê.
- Không thay đổi parser, cách format ngày/số hoặc logic nghiệp vụ.
- Không thêm thư viện.

## Quy tắc
- English là mặc định; Tiếng Việt lấy từ catalog `.po` Django.
- Dùng `LocaleMiddleware`, built-in `set_language`, Django template gettext và JavaScriptCatalog.
- Dịch toàn bộ UI, thông báo do server và JavaScript hiển thị.
- Ngày, số và kết quả parse workbook phải giống nhau giữa hai ngôn ngữ.

## Ca kiểm
- Chuyển English ↔ Tiếng Việt, tải lại vẫn giữ lựa chọn.
- Kiểm tra chuỗi template, Python và JavaScript đều qua gettext.
- Cùng workbook giả cho cùng ngày hiển thị, số đếm, sheet, shipment và delivery ở hai locale.
- Nội dung workbook xuất không đổi theo locale.

## File dự kiến sửa
- `config/settings.py`, `config/urls.py`
- `templates/base.html`, `templates/registration/login.html`
- `documents/templates/documents/**`
- `documents/import_views.py`, `documents/statement_views.py`, `documents/po_print_views.py`
- `documents/services/shipment_import.py`, `documents/services/po_print.py`
- `static/js/**`, `locale/vi/LC_MESSAGES/django.po`, `locale/vi/LC_MESSAGES/djangojs.po`
- test import, statement, language
- `docs/ui-spec.md`

## Chờ xác nhận
- Không có.

## Điều kiện xong
- Lint, format, Django checks và tests pass; golden pass nếu có.
- Cập nhật `docs/handoff.md`; chưa commit task này.

## Prompt cho coder
`Làm theo docs/tasks/007-language-preferences.md. Đọc AGENTS.md trước.`
