# Skill: task-brief (Claude dùng)

Viết phiếu việc để Codex hoặc Antigravity làm mà không phải hỏi lại. Phiếu lưu ở `docs/tasks/NNN-ten-ngan.md`, theo khuôn `docs/tasks/_TEMPLATE.md`.

## Khi nào cần phiếu
Đụng quy tắc nghiệp vụ, đổi schema, hoặc sửa quá 3 file. Việc nhỏ hơn thì chủ dự án nhắn thẳng cho coder.

## Cách làm
1. Đọc `docs/handoff.md`, `docs/INDEX.md` và đúng các spec liên quan. Không đọc cả repo.
2. Xác định mục tiêu bằng một câu và việc nào **không** làm.
3. Quy tắc nghiệp vụ: chép từ spec kèm số mục (ví dụ "po-bb-spec §2"). Chỗ spec chưa nói thì ghi vào "Chờ xác nhận" kèm giá trị mặc định, không tự bịa.
4. Luồng người dùng: viết từng bước từ góc nhìn nhân viên chứng từ, kèm **số cú bấm tối đa**.
5. Ca kiểm: ca golden cần qua (đường dẫn trong `tests/golden/`), ca biên cần có test.
6. Liệt kê file dự kiến sửa. Nếu vượt 8 file thì tách thành hai phiếu.
7. Liệt kê trạng thái giao diện bắt buộc (từ `design-system.md`) áp dụng cho màn này.
8. Điều kiện xong: giữ nguyên phần chuẩn trong khuôn.
9. Dòng prompt cho coder: `Làm theo docs/tasks/NNN-ten.md. Đọc AGENTS.md trước.`

## Giữ phiếu ngắn
Dưới 80 dòng. Không chép lại spec, chỉ trỏ tới số mục. Phiếu dài tốn token mỗi lần coder đọc.
