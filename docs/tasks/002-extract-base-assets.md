# 002 — Tách CSS và JS khỏi base.html

Trạng thái: nháp
Người viết: Claude, ngày: 2026-12-21

## Mục tiêu
`templates/base.html` hiện chứa khoảng 250 dòng CSS và JS viết thẳng trong file nên mỗi lần agent sửa khung chung phải đọc hết. Tách ra file riêng để file này ngắn lại, không đổi hành vi.

## Ngoài phạm vi
- Đổi giao diện, màu, bố cục, hành vi sidebar.
- Đổi logic nhớ trạng thái bảng kê (`tms-statement-return-state`).

## Quy tắc
- Hành vi giữ nguyên hoàn toàn: sidebar thu gọn, nhớ trạng thái trong localStorage, tooltip, nhớ lại bảng kê.
- Đoạn `<script>` nhỏ ở `<head>` (đặt class `sidebar-collapsed` trước khi vẽ để tránh nháy) **phải ở lại inline**.
- CSS tách vào `assets/css/` rồi đưa vào build Tailwind; JS tách vào `static/js/`. Không thêm thư viện.

## Luồng người dùng
Không đổi. Mở trang, thu gọn sidebar, tải lại: trạng thái được nhớ như cũ.

## Trạng thái giao diện bắt buộc
Không áp dụng (không đổi giao diện).

## Ca kiểm
- Chụp ảnh trước và sau ở 1093 px ở trạng thái sidebar mở và thu gọn; hai ảnh phải giống nhau.
- Test hiện có về sidebar (aria-current, nhóm cha mở sẵn) vẫn qua.

## File dự kiến sửa
- `templates/base.html`
- `assets/css/input.css` (hoặc file mới import vào)
- `static/js/sidebar.js`, `static/js/statement-return.js` (mới)
- `package.json` nếu cần bước build thêm

## Chờ xác nhận (dùng mặc định)
- Tên file JS → như trên.

## Điều kiện xong
`check.ps1` qua, ảnh trước sau khớp, cập nhật `docs/handoff.md`. File `static/js/` có thể bị `.gitignore` kiểu build, kiểm tra rồi báo.

## Prompt cho coder
`Làm theo docs/tasks/002-extract-base-assets.md. Đọc AGENTS.md trước.`
