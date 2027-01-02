# 012 — Đổi màu sang Lapis và Giấy cói

Trạng thái: hoàn tất
Người viết: Claude, ngày: 2026-12-31

## Mục tiêu
Thay bảng màu cam bằng Lapis ở Light, Dark và System; giữ nguyên bố cục và hành vi.

## Ngoài phạm vi
- Cấu trúc trang, chiều rộng sidebar (giữ 17rem), font và cỡ chữ (phiếu 013).
- Logo, cờ ngôn ngữ, màu trong Excel xuất ra, logic PO/BB, view Python.

## Token (Light / Dark)
| Vai trò | Light | Dark |
|---|---|---|
| Nền trang | #FBF9F5 | #0F1420 |
| Thẻ, sidebar, header | #FFFFFF | #171E2E |
| Ô nhập, hover trung tính | #F5F2EB | #202A3D |
| Viền | #E7E2D8 | #2A3347 |
| Chữ chính | #181C24 | #ECEFF4 |
| Chữ phụ | #5B6472 | #A3ADBF |
| primary | #1F4E9E | #7FA6E8 |
| primary-hover | #183E7E | #9BBAEE |
| primary-light | #EAF0FA | primary 15% |
| Chữ trên nền primary | #FFFFFF | #0F1420 |
| accent (vàng kim) | #C49A3A | #E0BC63 |

## Quy tắc
- Vàng kim chỉ dùng cho viền mảnh trang trí và logo. Không dùng cho badge, chữ, nút, trạng thái, viền focus.
- Đỏ, vàng nghiệp vụ, xanh lá, nút xóa giữ token hiện có và phải tách rõ với vàng kim.
- Chữ trắng trên #7FA6E8 chỉ đạt 2,46:1: nút primary ở Dark phải dùng chữ #0F1420.
- Dark và System (prefers-color-scheme: dark) trong `input.css` đang khai báo hai nơi: sửa cả hai.
- Đổi `theme-color` trong `base.html`; không để sót #DF601B, #C94D12, #FFF1E8.
- Không thêm hex vào template; chỉ dùng token.

## Trạng thái giao diện bắt buộc
Trống, đang xử lý, lỗi, thành công, dữ liệu dài; kiểm cả hover, focus, disabled, mục đang chọn, login.

## Ca kiểm
- `documents.tests_preferences` và toàn bộ test hiện có.
- Xem Light, Dark, System ở cả ba màn và login.

## File dự kiến sửa
- `assets/css/input.css`, `templates/base.html`
- `docs/design-system.md`, `docs/decisions.md` (quyết định mới thay D-010), `docs/handoff.md`

## Chờ xác nhận (dùng mặc định)
- Các màu viền, chữ phụ, hover, primary-light chủ dự án chưa nêu → theo bảng trên.

## Điều kiện xong
- `.\check.ps1` qua; `npm run assets:build` qua; `verify-ui` qua ở 911, 1093, 1366, 1536, 1920.
- Ảnh 1093 px cho mỗi màn đã đổi.
- Báo cáo cuối ngắn: đã làm gì, lệch phiếu chỗ nào, mặc định nào đã dùng.
