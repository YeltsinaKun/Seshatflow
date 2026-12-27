# 004 — Sidebar không biến mất ở màn nhỏ

Trạng thái: nháp
Người viết: Claude, ngày: 2026-12-21

## Mục tiêu
Ở chiều rộng dưới 1024 px CSS, sidebar vẫn dùng được thay vì biến mất. Hiện `templates/base.html` có quy tắc `@media (max-width: 1023.98px) { #app-sidebar { display: none; } }` và mình không thấy menu thay thế trong file đó. Màn 1366 ở scaling 150% chỉ rộng khoảng 911 px, nên người dùng ở cỡ này không còn cách đi giữa các trang. `ui-spec.md` §2 đã yêu cầu mục con vẫn truy cập được và drawer dưới 768 px, nhưng code chưa có.

## Ngoài phạm vi
- Đổi màu, bố cục hay nội dung các mục menu.
- Thêm mục mới vào sidebar.

## Quy tắc
- 768 đến 1023 px: hiện mini-sidebar 64 px (chỉ icon và tooltip, kiểu đã có khi thu gọn), bấm mục cha mở rộng sidebar đè lên nội dung (overlay), không đẩy nội dung.
- Dưới 768 px: một nút mở drawer toàn chiều rộng.
- Từ 1024 px trở lên giữ nguyên hành vi hiện tại, kể cả nhớ trạng thái thu gọn trong localStorage.
- Dưới 1024 px luôn ép ở dạng thu gọn, không dùng giá trị nhớ.
- Sidebar vẫn có `aria-current`, `aria-expanded` và dùng được bằng bàn phím.
- Giữ màu cam (D-010). Không thêm thư viện JS.

## Luồng người dùng
1. Mở trang ở 911 px: thấy mini-sidebar bên trái.
2. Bấm icon mục cha: sidebar mở rộng, chọn mục con.
Số cú bấm tối đa để tới một trang khác: 2.

## Trạng thái giao diện bắt buộc
Không áp dụng trạng thái dữ liệu; chỉ cần đủ trạng thái đóng và mở của sidebar ở từng khoảng chiều rộng.

## Ca kiểm
- Chụp một ảnh ở 911 px (sidebar đóng) và một ảnh khi mở. Các cỡ khác dùng `verify-ui` nếu phiếu 001 đã xong, nếu chưa thì dùng Playwright viết nhanh và báo lại.
- Test sidebar hiện có (aria-current, nhóm cha mở sẵn) vẫn qua.

## File dự kiến sửa
- `templates/base.html` (nên làm sau phiếu 002 để file ngắn hơn)
- JS sidebar (nằm trong `base.html` hoặc `static/js/sidebar.js` nếu 002 đã xong)

## Chờ xác nhận (dùng mặc định)
- Ngưỡng 768 và 1024 px → giữ như `ui-spec.md`.
- Mini-sidebar mở rộng dạng overlay → mặc định như trên.

## Điều kiện xong
`check.ps1` qua, ảnh 911 px đóng và mở, cập nhật `docs/handoff.md`. Báo cáo cuối nêu rõ nếu thấy menu thay thế mà mình đã bỏ sót.

## Prompt cho coder
`Làm theo docs/tasks/004-responsive-sidebar.md. Đọc AGENTS.md trước.`
