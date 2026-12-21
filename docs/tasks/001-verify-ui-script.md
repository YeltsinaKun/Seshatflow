# 001 — Script verify_ui.py

Trạng thái: nháp
Người viết: Claude, ngày: 2026-12-21

## Mục tiêu
Một lệnh kiểm giao diện một màn ở 1093 px rộng, in gọn, để coder tự bắt lỗi bố cục và truy cập trước khi báo xong.

## Ngoài phạm vi
- Lighthouse, Chrome DevTools, kiểm hiệu năng.
- Các cỡ màn hình khác (chỉ khi chủ dự án yêu cầu qua tham số `--width`).
- Thay đổi bất kỳ template hay logic app nào.

## Quy tắc
- Kiểm theo `docs/skills/verify-ui.md`.
- Dùng Playwright (Python) và axe-core. Thêm vào `requirements-dev.txt`, không thêm vào `requirements.txt` của app. **Hỏi trước khi thêm thư viện:** đây là mục cần chủ dự án đồng ý.

## Luồng người dùng (người dùng ở đây là coder)
1. `python scripts/verify_ui.py /import/` mở trang bằng Django test server hoặc server đang chạy, đăng nhập bằng tài khoản test.
2. In `UI OK` hoặc danh sách lỗi (tối đa 20 dòng), và chụp `docs/screenshots/<tên-màn>/1093.png`.
Số bước tối đa: một lệnh.

## Ca kiểm
- Viết test cho từng loại kiểm bằng một trang HTML nhỏ cố ý lỗi (cuộn ngang, ô thiếu nhãn, chữ tràn).
- Chạy trên các màn hiện có (Create Statement, Statement) và báo kết quả.

## File dự kiến sửa
- `scripts/verify_ui.py` (mới)
- `requirements-dev.txt` (mới)
- `README.md` (một dòng hướng dẫn)

## Chờ xác nhận (dùng mặc định)
- Cách đăng nhập khi kiểm → tạo user test tạm trong script, xóa sau khi chạy.
- Cỡ kiểm → 1093 px (D-007).

## Điều kiện xong
`check.ps1` qua, cập nhật `docs/handoff.md`, báo cáo cuối.

## Prompt cho coder
`Làm theo docs/tasks/001-verify-ui-script.md. Đọc AGENTS.md trước.`
