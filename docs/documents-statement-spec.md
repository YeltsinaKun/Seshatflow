# Spec bảng kê giao hàng

## Nguyên tắc
- Bảng kê tính theo từng sheet nguồn. Một sheet ra một bảng kê.
- Logic khớp với file Excel `BANG_KE_TU_DONG.xlsx` mà đội đang dùng.

## Cách tính cho mỗi Shipment
| Cột | Cách tính |
|---|---|
| Truck | Phần trước dấu `_` của cột Truck. Không lặp lại khi cùng xe với dòng trên |
| SHIPMENT | Mã shipment, sắp xếp tăng dần hoặc giảm dần theo lựa chọn (mặc định tăng dần) |
| HÓA ĐƠN | Số `Delivery` duy nhất trong các dòng không phải mã 514 |
| KÉT NHỰA | Tổng PC của mã 1030HDC |
| PALLET | Tổng PC của mã 514 |
| CO2 | Tổng PC của mã 0720F |
| KHÁCH HÀNG | Tên khách duy nhất trong các dòng không phải mã 514, nối bằng `, ` |

- Ô bằng 0 hiển thị trống.
- Mã 514 là pallet trả hàng, không tính vào số HĐ.

## Nhãn tuyến (B3)
- Mục tiêu: nhãn lấy theo tên sheet nguồn (`HCM` hoặc `MK`).
- Trạng thái hiện tại: code ghi cứng `HCM`. **Chưa sửa**, chờ quyết định.

## Ngày
- Chỉ có một ngày gốc: `ImportBatch.statement_date` (ngày đang chọn ở ô "Statement date", mặc định hôm nay khi import). Không dùng `ImportBatch.imported_at` để tính ngày.
- Ô `E3` trên mỗi sheet (cả trên web lẫn trong file Excel) định dạng `NGÀY: dd/mm/yyyy`, ghi đúng `statement_date` (không cộng ngày).
- Ngày đặt tên file/sheet = `statement_date + 1` ngày theo lịch thật (ví dụ `2026-12-31` thành `01.01`).
- Tên file xuất: `BANG_KE_dd.mm.xlsx`, với `dd.mm` là `statement_date + 1`.

## Tên sheet khi xuất
- Dựa vào tên sheet nguồn (không phân biệt hoa thường), kiểm tra `hcm` trước `mk`, với `dd.mm = statement_date + 1`:
  - Chứa `hcm`: `dd.mm` (ví dụ `2026-12-20` → `21.12`).
  - Chứa `mk`: `dd.mmMK` (ví dụ `2026-12-20` → `21.12MK`).
  - Không chứa cả hai: giữ nguyên tên sheet nguồn.
- Vẫn qua `_unique_sheet_title` để khử ký tự cấm và trùng tên.
- Áp dụng cho cả xuất tất cả sheet lẫn xuất một sheet.

## Kho xuất
- Database lưu mã xe gốc (`ShipmentLine.truck_code`, giữ nguyên đuôi dạng `_NN ...`, chỉ bỏ khoảng trắng đầu/cuối, tối đa 32 ký tự). Mọi chỗ hiển thị mã xe cho người dùng (xem trước Import, trang Statement, cảnh báo, cột `A` Excel) chỉ hiển thị phần trước dấu `_`.
- Xác định theo `ShipmentLine.truck_code` gốc (chuẩn hóa khoảng trắng trước khi xét, không phân biệt hoa thường):
  - Có `_` theo sau là `NN` (cho phép khoảng trắng giữa `_` và `NN`, regex `_\s*NN\b`), ví dụ `"50H 76984_NN 8PL"`, `"51C 41360_NN 22PL"`, `"51D 05289_ NN 16PL"`: xe Long An (`LONG_AN`).
  - Không có đoạn trên, ví dụ `"50H 75556"`: xe Thủ Đức (`THU_DUC`).
- Hiển thị trên file Excel:
  - Cột `A` vẫn hiển thị phần mã xe trước dấu `_`, chỉ hiện ở dòng đầu của mỗi nhóm `(mã xe hiển thị, kho)` (không gộp hai xe liên tiếp cùng số nhưng khác kho).
  - Cột `B` cùng dòng với ô xe: ghi `"Thủ Đức"` nếu là xe Thủ Đức; để trống nếu là xe Long An hoặc dòng lặp xe. Căn trái, font Times New Roman 15 đậm, ghi dạng văn bản.
- **(chờ xác nhận)** Nếu các dòng trong cùng một shipment có kho khác nhau, mặc định lấy kho của dòng đầu.

## Xuất file
- Xuất nhiều sheet thành một workbook, mỗi sheet một bảng kê, theo đúng thứ tự sheet nguồn.
- Xuất một sheet thì ra một workbook.
