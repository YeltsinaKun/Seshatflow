# 017 — Ô chọn base-select và menu (đợt 2/3)

Trạng thái: nháp
Người viết: Claude, ngày: 2026-12-31
Làm sau khi 016 được duyệt.

## Mục tiêu
Danh sách xổ của `select` và menu ngôn ngữ cùng một kiểu.

## Ngoài phạm vi
- Gõ để tìm, dropdown tự dựng bằng JS, menu tài khoản.

## Quy tắc
- Giữ thẻ `select` thật, thêm class `.select`. Không đổi name, id, `hx-*`, `form=`.
- Mọi style mới nằm trong `@supports (appearance: base-select)`; ngoài khối đó `.select` trông như `.field`.
- Danh sách: bo 8px, viền, nền thẻ, dòng hover nền `primary-light`, dòng đang chọn có dấu ✓.
- Danh sách dài cuộn trong khung; tên file dài không làm tràn màn hình.
- Trạng thái như `.field` ở phiếu 016.
- Menu ngôn ngữ dùng chung kiểu dòng; giữ nguyên hành vi.

## Ca kiểm
- Chrome: mở bằng chuột và bàn phím, Esc đóng, chọn rồi gửi form đúng giá trị.
- Ô chọn file PO trong bảng kết quả không bị khung cuộn của bảng cắt mất.
- Sắp xếp và chọn đợt nhập ở bảng kê vẫn chạy với HTMX.

## File dự kiến sửa
- CSS component, `templates/dev/components.html`, `templates/partials/interface_preferences.html`

## Điều kiện xong
- Build và test qua. Dừng cho chủ dự án xem.
