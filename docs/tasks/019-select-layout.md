# 019 — Sửa bố cục ô chọn ở Statement và kiểm hình học

Trạng thái: hoàn tất
Người viết: Claude, ngày: 2026-12-31
Nhánh: `agent/Kilosection`. Commit cục bộ, không push.

## Mục tiêu
Mũi tên nằm cùng dòng với chữ; các ô lọc ở Statement cao 40px và thẳng hàng.

## Nguyên nhân (đã đo ở f568b8d, Chromium 159)
`<select class="field select block w-full">`: utility `block` đè `display: inline-flex` của `base-select`, nên mũi tên rơi xuống dòng dưới. Ô cao 57px thay vì 40px, và `items-end` đẩy ô ngày xuống 17px. Bỏ `block` thì ở 1093 và 1920px cả ô ngày, ô chọn, nút xuất đều cao 40px, cùng đỉnh.

## Ngoài phạm vi
- Đổi `sm:items-end`, đổi cỡ chữ nhãn, sửa CSS của `.select`.

## Quy tắc
- Bỏ class `block` trên mọi `<select class="... select ...">`:
  `documents/statement.html`, `documents/partials/statement_table.html`, `documents/partials/statement_batch_select.html`.
- Nhãn ba ô lọc dùng component `field-label mb-1 block` trong `docs/design-system.md`; cỡ chữ lấy từ token, không đặt utility cỡ chữ trực tiếp trong form.

## Ca kiểm (test trình duyệt, 1093 và 1920px)
- `#statement-date`, `#statement-sort`, nút xuất: cao 40px (sai số 1px), cùng đỉnh.
- Lặp lại sau khi đổi sắp xếp (HTMX thay ô bằng bản trong `statement_table.html`).
- Có dữ liệu nhiều đợt nhập: `#statement-batch` cũng cao 40px, cùng đỉnh, kể cả tên file dài.
- Test phải đỏ khi thêm lại `block`.
- Test quét template: `select.select` không mang class `block`.

## File dự kiến sửa
- 3 template trên, `core/tests_components.py`, `core/tests_verify_ui.py`, `docs/handoff.md`

## Điều kiện xong
- `npm run assets:build`, `.\check.ps1` qua.
- Ảnh 1093px của Statement, có dữ liệu; báo cáo ghi đã nhìn ảnh và kiểm điểm nào.
- Tên file dài làm ô cao hơn 40px thì dừng và báo, không tự sửa CSS.

## Kết quả thực hiện
- Đã thêm test hình học riêng; fixture lỗi phát hiện select bị `display: block` và controls cùng hàng lệch đỉnh. `verify-ui` chỉ kiểm giao diện/accessibility, không chạy phép đo hình học.
- Chromium đo trang thật có tên file dài 125 ký tự ở 911/1093/1366/1536/1920px: date, sort, batch và nút Export all sheets đều cao 40px, cùng đỉnh; nhãn cùng đỉnh; picker nằm cùng dòng, canh phải. Sau HTMX đổi sort vẫn đạt.
- Đã mở ảnh `docs/screenshots/statement/019-select-layout-1093-final.png`: kiểm tra các ô lọc và nút xuất cùng hàng, tên tệp dài được cắt gọn, mũi tên nằm bên phải cùng dòng, và bảng có dữ liệu không làm trang tràn ngang.
- Lệch phạm vi dự kiến: chuyển nút `Export this sheet` cạnh tên sheet trong kết quả để nhóm hai nút không làm nút xuất chính bị kéo lên hàng trên; URL và hành vi xuất được giữ nguyên.
- `npm run assets:build` và `.\check.ps1` qua; golden được skip vì chưa có ca. Không có mục chờ xác nhận.

## Bổ sung: căn dấu check trong danh sách select
- Thêm `order: 1` vào `.select option::checkmark`; cùng `margin-inline-start: auto`, chữ nằm bên trái và dấu check ở cuối dòng.
- Mở batch picker thật trên Chromium, xác nhận `:open` và computed `order: 1`; ảnh lúc danh sách đang mở: `docs/screenshots/statement/019-select-option-checkmark-open.png`. Đã xem ảnh, dấu check nằm cuối dòng của lựa chọn đang chọn.
- `npm run assets:build`, `.\check.ps1` và `verify-ui` ở 911/1093/1366/1536/1920px qua; golden được skip vì chưa có ca.

---

## Rule bổ sung đã duyệt cho AGENTS.md

Đã thêm đúng hai rule đã duyệt vào `AGENTS.md`: cấm utility display trên `.btn`, `.select`, `.checkbox` (cho phép `hidden`), và yêu cầu test hình học riêng cùng việc mở ảnh 1093px kiểm tra.
