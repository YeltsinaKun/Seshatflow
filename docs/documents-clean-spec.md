# Spec: Làm sạch file đơn hàng từ điều phối (trang Clean)

Trạng thái: bản nháp. Các mục đánh dấu **(chờ xác nhận)** dùng mặc định bên dưới cho đến khi có file mẫu thật và file quy tắc thật.

Spec này thay thế mục 7 "Ngoài phạm vi: Phân tuyến HCM/MK" của `documents-po-bb-spec.md` và thực hiện bước 2 + 3 trong luồng của `documents-spec.md`.

## 1. Mục tiêu
Nhận file đơn thô từ điều phối, trả về file xlsx đã làm sạch gồm hai sheet `HCM` và `MK`, đã tô màu PO/BB. File này được đưa thẳng vào trang Import (`documents-import-spec.md`) mà không phải sửa tay.

## 2. Vị trí trong giao diện
- Sidebar: Documents > Shipment > **Clean** (mục đầu tiên), sau đó Import, Statement.
- Nhãn sidebar bằng tiếng Anh theo `ui-spec.md`; nội dung trang bằng tiếng Việt.
- Cập nhật `ui-spec.md` (cấu trúc nhóm) và `documents-spec.md` (luồng, bảng trạng thái) khi làm.

## 3. Đầu vào
1. **File đơn thô**: xlsx, một sheet (file mẫu thật hiện có một sheet). Tối đa 50.000 dòng dữ liệu.
2. **File quy tắc** (Excel, bạn sẽ gửi khi làm tới):
   - Sheet **ĐH CẦN PO**: cột **CHỨNG TỪ MANG ĐI** và cột tên khách. Quy tắc tô màu theo `documents-po-bb-spec.md` mục 2, 3, 5.
   - Sheet **TUYẾN**: danh sách quận thuộc HCM. **(chờ xác nhận)** tên cột và cách ghi quận (ví dụ `Quận 1`, `Q1`, `TP Thủ Đức`).
- File quy tắc được upload một lần, lưu lại để dùng cho các lần sau; upload file mới thì thay thế bản cũ. Chưa có file quy tắc thì trang Clean báo cần upload và không xử lý.

## 4. Các bước xử lý (theo thứ tự)
1. **Nhận diện cột** theo alias, dùng chung logic với Import (không phân biệt hoa thường, bỏ ký tự không phải chữ và số). Thiếu cột bắt buộc hoặc cột trùng thì từ chối file, báo rõ cột nào.
2. **Xoá cột thừa**: chỉ giữ các cột Import đọc: Truck, Shipment, Delivery, Material, PC, Name ship, Order_no, Ship_to, District, Description. Mọi cột khác bị xoá, và tên các cột đã xoá được ghi vào báo cáo. **(chờ xác nhận)** danh sách cột giữ lại.
3. **Bỏ dòng Total** theo quy tắc của Import. Dòng trống hoàn toàn bị bỏ qua.
4. **Tô màu PO/BB** theo `documents-po-bb-spec.md` mục 2, 3, 4, 5: chữ đỏ + nền vàng (PO và BB), chữ đỏ (chỉ PO), nền vàng (chỉ BB), không tô (không PO, không BB). Tô ở ô Delivery, chỉ ở dòng đầu tiên của mỗi mã Delivery trong sheet.
5. **Khách không có trong file quy tắc** (hoặc dòng không có tên khách): tô **nền vàng cả hàng**, ở mọi dòng của khách đó. **(chờ xác nhận)** tô mọi dòng hay chỉ dòng đầu của mỗi Delivery. Khách này được liệt kê trong báo cáo.
6. **Phân tuyến** theo cột District:
   - Quận có trong sheet TUYẾN: sheet `HCM`.
   - Quận không có trong TUYẾN: sheet `MK`.
   - District trống: sheet `MK` kèm cảnh báo trong báo cáo.
   - So khớp sau khi chuẩn hoá (viết hoa, bỏ khoảng trắng thừa, bỏ dấu), so khớp chính xác, không so khớp chứa chuỗi.
7. **Xuất file**: workbook mới có đúng hai sheet theo thứ tự `HCM`, `MK`; giữ nguyên thứ tự dòng gốc trong mỗi sheet; Shipment, Delivery, PC giữ kiểu số. Sheet không có dòng nào vẫn được tạo, chỉ có tiêu đề.
8. Ô văn bản bắt đầu bằng `=`, `+`, `-`, `@` phải được vô hiệu hoá công thức khi xuất.

## 5. Báo cáo sau khi làm sạch (hiển thị trên trang)
- Số dòng nhận vào, số dòng vào HCM, số dòng vào MK, số dòng Total đã bỏ.
- Danh sách cột đã xoá.
- Khách không có trong file quy tắc, kèm số Delivery.
- Dòng không có tên khách, kèm số Delivery.
- Quận không có trong TUYẾN (đã vào MK) và dòng có District trống.
- Khách khớp nhiều dòng trong file quy tắc, kèm kết quả đã chọn.
- Dòng lỗi báo theo số dòng, không dừng cả file (cùng quy tắc kiểm tra Shipment, Delivery, PC như Import).

## 6. Kỹ thuật
- Service thuần Python trong `documents/services/order_clean.py` (không phụ thuộc request), view mỏng trong `documents/clean_views.py`, template Django + HTMX.
- Dùng lại hàm nhận diện cột và chuẩn hoá tên của Import và PO/BB, không viết lại.
- Trang yêu cầu đăng nhập, mọi POST có CSRF token, không dùng `|safe` với dữ liệu người dùng.
- Không dùng dữ liệu mẫu trong code; dữ liệu test tạo trong test case.
- Mô hình lưu file quy tắc cần migration.

## 7. Kiểm thử tối thiểu
- Xoá đúng cột thừa, giữ đúng cột; thiếu cột bắt buộc thì từ chối.
- Dòng Total bị bỏ.
- Phân tuyến: quận HCM vào `HCM`, quận khác vào `MK`, quận trống vào `MK` kèm cảnh báo; tên quận khác hoa thường, dấu, khoảng trắng vẫn khớp.
- Các mẫu tô màu của `documents-po-bb-spec.md` mục 8.
- Khách lạ: cả hàng nền vàng và có trong báo cáo.
- Một Delivery xuất hiện hai lần chỉ tô ô Delivery ở dòng đầu.
- File sau làm sạch đi qua Import không lỗi.
- Ô bắt đầu bằng `=` không thành công thức trong file xuất.
- Sidebar: nhãn Clean có mặt, đứng đầu nhóm Shipment, `aria-current` khi ở trang Clean, nhóm cha mở sẵn.
- Giao diện kiểm tra ở 911/1093/1366/1536/1920 px, ảnh lưu 1093 px vào `docs/screenshots/clean/`.

## 8. Ngoài phạm vi lần này
- Số lượng chứng từ cần in, kiểm tra chữ ký và mộc.
- Tự động hoá bảng kê và checklist (đã có spec riêng).
