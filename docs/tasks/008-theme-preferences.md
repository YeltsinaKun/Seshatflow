# 008 — Light, dark và system theme

Trạng thái: đang chỉnh UI control; browser còn treo
Người viết: Codex, ngày: 2026-12-22

## Mục tiêu
Thêm nút gạt Light/Dark; lần đầu theo System, lựa chọn thủ công lưu theo trình duyệt và áp dụng trên toàn UI.

## Ngoài phạm vi
- Không đổi nghiệp vụ, nội dung workbook hoặc dependency.
- Không đặt màu riêng theo từng trang.

## Quy tắc
- Dùng biến màu CSS chung cho palette hiện có.
- Xác định theme trước khi stylesheet render để không chớp sáng.
- Nút gạt ở góc trên bên phải; lựa chọn giữ sau F5.
- Dark theme giữ độ tương phản cho text, input, bảng, trạng thái và sidebar.

## Ca kiểm
- System theo `prefers-color-scheme`; Light/Dark ghi nhớ trong localStorage qua tải lại.
- Kiểm tra Import, Statement, Print PO, login và trạng thái kết quả trong theme tối.
- Chạy `verify-ui` nếu khả dụng.

## File dự kiến sửa
- `templates/base.html`, `assets/css/input.css`, `assets/css/base.css`
- `static/js/theme-preferences.js`
- `docs/ui-spec.md`, `docs/design-system.md`
- test UI/theme

## Chờ xác nhận
- Không có.

## Điều kiện xong
- Lint, format, Django checks và tests pass; giao diện tối đã được kiểm tra.
- Cập nhật `docs/handoff.md`; chưa commit task này.

## Prompt cho coder
`Làm theo docs/tasks/008-theme-preferences.md. Đọc AGENTS.md trước.`
