# 016 — Bộ component cơ bản và trang mẫu (đợt 1/3)

Trạng thái: nháp
Người viết: Claude, ngày: 2026-12-31

## Mục tiêu
Một nguồn duy nhất cho nút, ô nhập, checkbox; có trang mẫu để chủ dự án duyệt hình.

## Ngoài phạm vi
- Ô chọn và menu (017), áp vào các trang (018), responsive, radio, menu tài khoản, JS hiện có.

## Quy tắc
- Đặt trong `@layer components` (tách `assets/css/components.css` nếu gọn hơn). Chỉ dùng token.
- Nút: `.btn` cao 40px, `.btn-sm` 32px; chữ `--text-sm`, đậm 600, bo 8px.
- Loại: `.btn-primary`, `.btn-secondary` (viền, nền thẻ), `.btn-danger` (nền đỏ nhạt, chữ đỏ, như nút xóa hiện tại).
- Trạng thái nút: mặc định, hover, focus-visible, disabled, đang xử lý.
- Ô nhập `.field`: mặc định, hover, focus, disabled, thành công, cảnh báo, lỗi.
- Thông báo dưới ô: icon kèm chữ, gắn bằng `aria-describedby`; lỗi thêm `aria-invalid`.
- Ô bắt buộc: dấu `*` đỏ ở nhãn và thuộc tính `required`.
- `.checkbox`: thẻ input thật; mặc định, hover, chọn, focus, disabled.
- Không dùng vàng kim cho trạng thái. Đúng ở Light, Dark và System.

## Trang mẫu
`/dev/components/`: chỉ đăng ký URL khi `DEBUG`, yêu cầu đăng nhập, không có trong sidebar.
Bày mọi loại nút, ô, checkbox với từng trạng thái; dùng đúng class thật.

## Ca kiểm
- DEBUG tắt: `/dev/components/` trả 404. DEBUG bật: 200.

## File dự kiến sửa
- `assets/css/input.css` (hoặc `components.css`), `config/urls.py`, `core/views.py`
- `templates/dev/components.html`, `core/tests_components.py`

## Điều kiện xong
- `npm run assets:build` và test qua. Không verify-ui nhiều cỡ. Dừng cho chủ dự án xem trang mẫu.

## Icon (bộ Lucide)
- Mỗi icon một file `templates/components/icons/<tên-lucide>.html`, chỉ chứa `<svg>`;
  gọi bằng `{% include %}`, truyền `class` để chỉnh cỡ (mặc định `size-4`).
- `stroke="currentColor"`, stroke-width 2, `aria-hidden="true"`. Nút chỉ có icon phải có `aria-label`.
- Chép đúng file cần dùng từ gói `lucide-static` (cài tạm, không giữ trong `package.json`),
  kèm `templates/components/icons/LICENSE`. Không CDN.
- Đợt này: đưa icon dùng trong component vào và bày trên trang mẫu.
- Không tách lại cấu trúc thư mục dự án; partial mới đặt ở `templates/components/`.
- Nếu vượt 8 file: commit riêng phần icon.
