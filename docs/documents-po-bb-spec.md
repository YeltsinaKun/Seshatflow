# Spec: Tô màu PO/BB cho file đơn hàng

Trạng thái: bản nháp. Các mục đánh dấu **(chờ xác nhận)** dùng mặc định bên dưới cho đến khi người nghiệp vụ xác nhận.

## 1. Nguồn sự thật
- File: `QUY_TRÌNH_KẸP_PO_VÀ_THU_CHỨNG_TỪ_đầy_đủ.xlsx`, sheet **ĐH CẦN PO**.
- Cột quyết định: **CHỨNG TỪ MANG ĐI** (ví dụ `2HĐ 3BB 1PO`).
- Module 3 của quy trình (ma trận kẹp chứng từ) **không dùng** cho việc tô màu vì đã lệch so với file này (ví dụ BHX, Big C, Co.op, AEON trong Module 3 có BB, nhưng file này chỉ có PO).

## 2. Quy tắc xác định màu
Đọc cột CHỨNG TỪ MANG ĐI, tìm các cụm `số + loại` (HĐ, BB, PO, PGH, mail). Chỉ cần sự có mặt của loại chứng từ, không cần số lượng:

| Mang đi có | Tô màu |
|---|---|
| PO và BB | Chữ đỏ `#FF0000` trên nền vàng `#FFFF00` |
| Chỉ PO | Chữ đỏ `#FF0000` |
| Chỉ BB | Nền vàng `#FFFF00` |
| Không có PO, không có BB (chỉ HĐ, PGH, ...) | Không tô |

## 3. Khớp tên khách
- Chuẩn hóa tên trong đơn và alias (bỏ dấu, viết hoa, dấu câu thành khoảng trắng, gộp khoảng trắng).
- Tên trong file có nhiều biến thể cách nhau bằng dấu `=`, ví dụ `MESA=TXC=TEXAS`, `BIG C = EB = GO = MINIGO`. Mỗi biến thể là một alias.
- Tên trong đơn khớp một khách khi chứa trọn một alias theo từ; khách có `match: substring` thì chứa chuỗi con. Nhiều khách khớp thì lấy alias dài nhất; hòa nhau thì báo mơ hồ. Khách có `exclude_if_contains` bị loại khi tên chứa từ đó. Lý do: tên trong đơn là thương hiệu cộng chi nhánh (HACHIBAN AEON, BIG C AN LẠC).
- Bảng alias bổ sung đã chuyển vào `rules/customers.yml`.

## 4. Tô theo Delivery
- Mỗi mã Delivery chỉ tô một ô đầu tiên xuất hiện; các dòng trùng mã bên dưới không tô.
- Tô màu được áp dụng ở cột Delivery.

## 5. Quyết định và mục chờ xác nhận
- **Hachiban** (cùng nhóm Mesa / TXC / Texas): mang đi 1 HĐ + 2 BB, không PO. **Tô chỉ BB (nền vàng).**
- **Mega** (`Mega`, `Mega đơn hàng KM`): mang đi 2 HĐ + 3 PGH, không PO, không BB. **Tô chữ đỏ như PO (theo ghi chú cuối sheet quy tắc).** Đơn thường kèm 1 mail đặt hàng và dán tem xanh; đơn KM thu về 1 HĐ + 1 PGH có mộc mẫu. Số PO của Mega lấy từ mail để đánh PGH.
- **Khách không có trong file**: không tô, liệt kê trong báo cáo để người dùng xem.

## 6. Báo cáo sau khi tô
- Danh sách khách trong file không khớp dòng nào, kèm số Delivery.
- Danh sách Delivery không có tên khách, cần xử lý tay.
- Danh sách khách khớp nhiều dòng trong file, kèm kết quả đã chọn.

## 7. Ngoài phạm vi lần này
- Phân tuyến HCM/MK.
- Số lượng chứng từ cần in (chỉ dùng cờ có/không).
- Kiểm tra chữ ký và mộc.

## 8. Kiểm thử tối thiểu
- Các mẫu: VINMART LA (PO+BB), COOP MART (PO), GOLDEN GATE (không tô), MESA (BB), HACHIBAN (BB), CTY HACHIBAN trong đơn 12.12 (BB), SATRA (PO), SATRA CỦ CHI (PO, dòng riêng), MEGA (chữ đỏ).
- Một Delivery xuất hiện hai lần chỉ tô ở dòng đầu.
- Tên có khoảng trắng và viết hoa khác nhau vẫn khớp.
