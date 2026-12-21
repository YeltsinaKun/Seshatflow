# NNN — Tên việc

Trạng thái: nháp | đang làm | xong
Người viết: Claude, ngày: YYYY-MM-DD

## Mục tiêu
Một câu.

## Ngoài phạm vi
- Việc không làm trong phiếu này.

## Quy tắc nghiệp vụ
- Chép từ spec kèm số mục. Ví dụ: `documents-po-bb-spec.md §2`.

## Luồng người dùng
1. Bước 1 từ góc nhìn nhân viên chứng từ.
2. …
Số cú bấm tối đa cho việc chính: N.

## Trạng thái giao diện bắt buộc
Chọn trong: trống, đang xử lý, lỗi, thành công, dữ liệu dài. Ghi rõ cái nào áp dụng.

## Ca kiểm
- Golden: `tests/golden/<ca>/`
- Test cần viết: …

## File dự kiến sửa
- …

## Chờ xác nhận (dùng mặc định)
- Câu hỏi → giá trị mặc định.

## Điều kiện xong
- `.\check.ps1` qua, golden qua.
- Đổi giao diện: `verify-ui` qua.
- Cập nhật `docs/handoff.md`; có quyết định mới thì thêm `docs/decisions.md`.
- Báo cáo cuối: chỗ nào lệch phiếu, mục "chờ xác nhận" nào đã dùng mặc định.

## Prompt cho coder
`Làm theo docs/tasks/NNN-ten.md. Đọc AGENTS.md trước.`
