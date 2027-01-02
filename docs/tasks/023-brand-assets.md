# 023 — Sắp xếp banner và chuyển logo sang SVG

Trạng thái: xong
Người viết: Copilot, ngày: 2027-01-02

## Mục tiêu
Sắp xếp lại banner Seshatflow, xác minh đường dẫn ảnh README và chuyển logo trang chính/đăng nhập sang SVG giữ hình, màu và tỉ lệ của PNG gốc.

## Ngoài phạm vi
- Không đổi màu, bố cục, favicon, sidebar icon hoặc kích thước hiển thị logo.
- Không đổi nội dung README ngoài đường dẫn nếu đường dẫn hiện tại đã đúng.

## Quy tắc nghiệp vụ
- Không áp dụng; chỉ di chuyển tài sản thương hiệu và cập nhật tham chiếu.

## Luồng người dùng
- Không áp dụng; không đổi hành vi giao diện.

## Trạng thái giao diện bắt buộc
- Không áp dụng.

## Ca kiểm
- Xác minh mọi đường dẫn ảnh trong `README.md` tồn tại.
- Chạy `.\check.ps1`.

## File dự kiến sửa
- `README.md` (chỉ nếu đường dẫn hiện tại không trỏ đến file sau khi chuyển).
- `templates/base.html`, `templates/registration/login.html`.
- `static/images/Seshatflow-banner/`, `docs/images/`, `docs/brand/`.
- `static/images/seshatflow-logo-light.png`, `static/images/seshatflow-logo-dark.png`.
- `static/images/seshatflow-logo-light.svg`, `static/images/seshatflow-logo-dark.svg`.
- `docs/handoff.md`.

## Chờ xác nhận (dùng mặc định)
- Không có.

## Điều kiện xong
- Mọi ảnh README trỏ tới file có thật; `.\check.ps1` qua.
- Cập nhật `docs/handoff.md`; không thay đổi ngoài phạm vi.

## Prompt cho coder
`Làm theo docs/tasks/023-brand-assets.md. Đọc AGENTS.md trước.`
