# Thuật ngữ

Cột "Trạng thái": **spec** là lấy nguyên từ spec trong `docs/`. **xác nhận** là nghĩa mình đoán, chủ dự án cần sửa hoặc xác nhận. Không dùng nghĩa "xác nhận" để quyết định logic.

| Thuật ngữ | Nghĩa | Trạng thái |
|---|---|---|
| Chứng từ mang đi | Cột trong file quy trình, ghi loại chứng từ nhân viên giao hàng mang theo cho mỗi khách, ví dụ `2HĐ 3BB 1PO` | spec |
| PO | Đơn đặt hàng của khách (purchase order) | xác nhận |
| BB | Một loại chứng từ giao nhận. Tên đầy đủ: ? | xác nhận |
| HĐ | Hóa đơn | xác nhận |
| PGH | Phiếu giao hàng | xác nhận |
| Delivery | Mã giao hàng. Mỗi mã chỉ tô một ô đầu tiên xuất hiện | spec |
| Shipment | Mã chuyến. Bảng kê tính theo từng shipment | spec |
| Truck | Xe. Lấy phần trước dấu `_` của cột Truck | spec |
| Sheet HCM / MK | Hai sheet tách tuyến thủ công trong file đơn. MK nghĩa là: ? | spec (tên sheet), xác nhận (nghĩa MK) |
| Mã 514 | Pallet trả hàng. Không tính vào số HĐ | spec |
| Mã 1030HDC | Két nhựa. Cột KÉT NHỰA = tổng PC của mã này | spec |
| Mã 0720F | CO2. Cột CO2 = tổng PC của mã này | spec |
| PC | Số lượng trong cột PC của file đơn | spec |
| Điều phối | Người giao file đơn thô cho nhân viên chứng từ | spec |
| Nhân viên chứng từ | Người dùng của tool | spec |
| Kẹp chứng từ | Xếp đúng chứng từ theo từng khách trước khi giao | xác nhận |
| Settle | Quy trình đối soát chứng từ sau giao hàng | xác nhận |
| Total | Dòng tổng trong file đơn, bỏ khi import | spec |
| Alias | Tên khác của cùng một khách, tách bằng dấu `=` trong file quy tắc | spec |
