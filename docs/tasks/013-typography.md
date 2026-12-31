# 013 — Font Lora, Be Vietnam Pro và cỡ chữ

Trạng thái: đang làm
Người viết: Claude, ngày: 2026-12-31
Làm sau phiếu 012.

## Mục tiêu
Đổi font và cỡ chữ, cột số và mã thẳng hàng, không đổi cấu trúc trang.

## Ngoài phạm vi
- Màu, logo (chữ trong logo là ảnh, giữ nguyên), nút chọn cỡ chữ mới, font trong Excel.

## Font
- Lora 600: H1, tiêu đề khối lớn, chữ thương hiệu dạng text nếu có.
- Be Vietnam Pro: UI, sidebar, nút, form, chữ trong bảng.
- Inter: CHỈ ô số và mã (STT, Delivery, PO, số lượng, ngày giờ), kèm `tabular-nums`.
  Lý do: bản Be Vietnam Pro trên @fontsource không có tính năng `tnum`, chữ số rộng khác nhau.
- Tự host woff2 (subset latin, latin-ext, vietnamese), không gọi CDN.
- Chủ dự án duyệt thêm devDependency: `@fontsource/lora`, `@fontsource/be-vietnam-pro`, `@fontsource/inter`.

## Cỡ chữ (theo chiều rộng CSS, tự động)
| | Dưới 2200 px | Từ 2200 px |
|---|---|---|
| Body | 13px | 14px |
| Bảng | 13px | 14px |
| H1 | 24px | 28px |
- Đặt bằng px cho token chữ; giữ nguyên `clamp` của `html` để khoảng cách không đổi.
- `text-xs` giữ nguyên. Khi in vẫn đọc được.

## Trạng thái giao diện bắt buộc
Dữ liệu dài: tên khách truncate + title; bảng cuộn trong khung, trang không cuộn ngang.

## Ca kiểm
- Toàn bộ test hiện có.
- Dấu tiếng Việt hiển thị đúng ở cả ba font; các dãy 1111111111 và 8888888888 rộng bằng nhau trong cột số.
- Tab Network không có request font ra ngoài.

## File dự kiến sửa
- `package.json` (và lock), `scripts/copy-htmx.mjs` hoặc script copy font mới
- `assets/css/input.css`, các template có cột số/mã
- `docs/design-system.md`, `docs/ui-spec.md` (bỏ yêu cầu font Inter cho toàn UI), `docs/handoff.md`
- Nếu vượt 8 file: tách thành hai commit (font trước, cột số sau).

## Chờ xác nhận (dùng mặc định)
- Font cho cột số → Inter.
- Ngưỡng 2K → 2200 px CSS (màn 2K để scaling 125% trở lên sẽ dùng cỡ 1080p).

## Điều kiện xong
- `.\check.ps1` qua; `npm run assets:build` qua; `verify-ui` qua, kiểm thêm 2560 px.
- Ảnh 1093 px cho mỗi màn đã đổi.
- Báo cáo cuối ngắn: đã làm gì, lệch phiếu chỗ nào, mặc định nào đã dùng.
