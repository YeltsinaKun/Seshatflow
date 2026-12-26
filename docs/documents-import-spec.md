# Spec import file đơn hàng

## Đầu vào
- File xlsx có một hoặc nhiều sheet. Mỗi sheet là một tuyến (ví dụ `HCM`, `MK`).
- Tất cả sheet được đọc. Tên sheet được lưu cùng từng dòng để bảng kê tách theo sheet.

## Ngày giao
- Khi mở trang Import, ô `Ngày giao` mặc định theo giờ `Asia/Ho_Chi_Minh`: trước 12:00 dùng ngày hiện tại; từ 12:00 trở đi dùng ngày kế tiếp.
- Người dùng được sửa ngày này bằng tay; ngày đã chọn được lưu làm `ImportBatch.statement_date`.
- Tên sheet và file xuất dùng đúng `statement_date`, không cộng thêm ngày.

## Cột
Tên cột được nhận diện theo alias, không phân biệt hoa thường, bỏ ký tự không phải chữ và số:

| Trường | Alias chấp nhận | Bắt buộc |
|---|---|---|
| Truck | Truck | Có |
| Shipment | Shipment | Có |
| Delivery | Delivery, Delivery No. | Có |
| Material | Material | Có |
| PC | PC, QTY.. | Có |
| Name ship | Name ship, Customer Name | Không |
| Order_no | Order_no, Order No | Khuyến nghị |
| Ship_to | Ship_to, Ship-to | Khuyến nghị |
| District | District | Khuyến nghị |
| Description | Description, Material Desc | Khuyến nghị |

- Cột `PALET.` và `Date 70%` không được đọc.
- Thiếu cột bắt buộc, hoặc cột bị trùng, thì file bị từ chối.

## Dòng Total
- Dòng có Shipment dạng `<số> Total` hoặc Shipment là chữ kết thúc bằng ` total` và không có Delivery: tự động bỏ.

## Kiểm tra từng dòng
- Truck: lưu nguyên giá trị gốc (bỏ khoảng trắng đầu/cuối, giữ đuôi dạng `_NN ...` như `"50H 76984_NN 8PL"` để phân biệt kho xuất: có `_\s*NN\b` là Long An, không có là Thủ Đức), tối đa 32 ký tự. Khi hiển thị xem trước và cảnh báo chỉ lấy phần trước dấu `_`.
- Shipment: số nguyên dương.
- Delivery: số nguyên dương, không được trống.
- PC: số nguyên không âm.
- Dòng lỗi được báo theo số dòng, không dừng cả file.
- Dòng trống hoàn toàn: bỏ qua.

## Cảnh báo
- Một shipment xuất hiện với nhiều số xe.
- Hai dòng giống hệt nhau trong cùng sheet.
- Thiếu cột khuyến nghị.

## Giới hạn
- Tối đa 50.000 dòng dữ liệu mỗi sheet.
