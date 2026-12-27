# 003 — check.ps1 in gọn và chạy golden

Trạng thái: nháp
Người viết: Claude, ngày: 2026-12-21

## Mục tiêu
`check.ps1` mặc định chỉ in kết quả gọn để agent tốn ít token: pass thì một dòng, fail thì bước lỗi cùng phần cuối đầu ra. Thêm bước chạy golden test.

## Ngoài phạm vi
- Đổi các bước kiểm hiện có (ruff, format, `manage.py check`, makemigrations, test, `check --deploy`).
- Thay đổi bất kỳ cấu hình môi trường nào.

## Quy tắc
- Mặc định: mỗi bước in một dòng `OK <tên bước>`. Bước lỗi: in `FAIL <tên bước>` rồi 30 dòng cuối đầu ra của nó, thoát với mã lỗi gốc.
- Tham số `-Verbose` (hoặc `-Full`) in đầy đủ như hiện nay.
- Thêm tham số `-Only <bước>` để chạy riêng một bước khi đang làm.
- Bước golden: chạy các test trong `tests/golden/` nếu thư mục tồn tại; chưa có thì bỏ qua và in `SKIP golden (chưa có ca)`.
- Giữ nguyên việc đặt và khôi phục biến môi trường hiện có.

## Luồng người dùng
`.\check.ps1` → thấy vài dòng OK và `All checks passed.`

## Ca kiểm
- Cố ý làm một bước fail (ví dụ lỗi format) và kiểm đầu ra đúng định dạng.
- Chạy `-Full` và so với đầu ra cũ.

## File dự kiến sửa
- `check.ps1`
- `AGENTS.md` (nếu đổi tên tham số, **hỏi trước** vì đây là file cấm tự sửa)

## Điều kiện xong
`check.ps1` qua ở cả hai chế độ, cập nhật `docs/handoff.md`.

## Prompt cho coder
`Làm theo docs/tasks/003-check-compact-output.md. Đọc AGENTS.md trước.`
