# Skill: verify-ui (coder dùng)

Kiểm giao diện bằng script, in gọn. Máy bắt lỗi khách quan, người duyệt cái máy không đo được (đẹp, dễ dùng).

## Chạy
Chưa có script: nó là `docs/tasks/001-verify-ui-script.md`. Khi đã có:
`.\.venv\Scripts\python.exe scripts\verify_ui.py <đường-dẫn-màn> [--state <tên>]`

## Script phải kiểm (nhiều cỡ: 911, 1093, 1366, 1536, 1920 px chiều rộng CSS)
Giao diện tự thích ứng nên kiểm ở mọi cỡ trong danh sách, nhưng chỉ chụp một ảnh ở 1093 px. Kiểm bằng script thì gần như không tốn token.
- Ở mọi cỡ còn cách đi tới các mục điều hướng (sidebar, mini-sidebar hoặc nút mở drawer).
- Trang không cuộn ngang.
- Không lỗi console, không request lỗi.
- Không chữ tràn khỏi ô; ô số, mã, ngày không xuống dòng.
- Mọi ô nhập có nhãn; nút có tên truy cập; tương phản đạt (dùng axe-core).
- Màn có đủ các trạng thái liệt kê trong phiếu (mở từng trạng thái bằng `--state`).
- Không có class màu hoặc kích thước tự đặt dạng `[#...]` hay `w-[...px]` trong template vừa sửa.

## Đầu ra
Pass: một dòng `UI OK`. Fail: mỗi lỗi một dòng (`selector — vấn đề`), tối đa 20 dòng. Chụp một ảnh vào `docs/screenshots/<tên-màn>/1093.png`.

## Việc người làm
Xem ảnh một lần, đối chiếu ảnh mẫu trong `docs/screenshots/approved/`. Hỏi: việc chính của màn có thấy ngay không? Lỗi có nói cần làm gì không?
