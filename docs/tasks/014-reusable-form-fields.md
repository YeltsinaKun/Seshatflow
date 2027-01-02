# 014 — Chuẩn hóa ô nhập và nút chọn tệp

Trạng thái: xong
Người viết: Chủ dự án, ngày: 2026-12-31

## Mục tiêu
Tập trung kiểu dáng ô nhập/chọn và input file vào hai class dùng chung `.field` và `.field-file`.

## Ngoài phạm vi
- Không áp class lên checkbox, radio hoặc hidden input.
- Không đổi `name`, `id`, thuộc tính `hx-*` hoặc JavaScript.
- Không đổi bố cục, palette Dark, hoặc quy tắc nghiệp vụ.

## Quy tắc nghiệp vụ
- Không áp dụng.

## Luồng người dùng
- Dùng các form hiện có; chỉ chuẩn hóa kiểu dáng field.

## Trạng thái giao diện bắt buộc
- Không áp dụng; không đổi luồng hay trạng thái giao diện.

## Ca kiểm
- `npm run assets:build`
- `python manage.py test documents`
- Không chạy `verify-ui` theo yêu cầu trực tiếp của chủ dự án.

## File dự kiến sửa
- `assets/css/input.css`
- `templates/registration/login.html`
- Các template liên quan trong `documents/templates/documents/`
- `docs/design-system.md`
- `docs/handoff.md`

## Chờ xác nhận (dùng mặc định)
- Không có.

## Điều kiện xong
- Hai lệnh trong mục Ca kiểm qua.
- Cập nhật `docs/handoff.md`.
- Không commit; dừng để chủ dự án xem thay đổi.
