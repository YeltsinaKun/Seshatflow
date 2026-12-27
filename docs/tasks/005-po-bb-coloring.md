# 005 — Tô màu PO/BB đọc từ rules/customers.yml

Trạng thái: nháp
Người viết: Claude, ngày: 2026-12-22

Điều kiện trước: chủ dự án đã sửa `documents-po-bb-spec.md` §3, §5, §8 theo `APPLY.md`. Coder không tự sửa các mục đó.

## Mục tiêu
Nhận file đơn thô, tô màu cột Delivery theo PO/BB của từng khách, xuất file đã tô và báo cáo. Quy tắc theo khách đọc từ `rules/customers.yml`, không viết cứng trong code và không gọi AI lúc xử lý.

## Ngoài phạm vi
- Phân biệt Satra lớn và nhỏ bằng địa chỉ (`variants` trong YAML để sau; màu giống nhau nên chưa cần).
- Số lượng chứng từ cần in, phân tuyến HCM/MK tự động, đọc file quy tắc Excel trực tiếp.
- Sửa `rules/customers.yml`.

## Quy tắc nghiệp vụ
- Màu: `documents-po-bb-spec.md` §2. PO và BB: chữ đỏ `#FF0000` trên nền vàng `#FFFF00`; chỉ PO: chữ đỏ; chỉ BB: nền vàng; không có: không tô. Khách có `color_as` thì tô theo giá trị đó (Mega: `po`).
- Mỗi mã Delivery chỉ tô một ô đầu tiên xuất hiện, tô ở cột Delivery (§4).
- Báo cáo sau khi tô theo §6: khách không khớp (kèm số Delivery), Delivery không có tên khách, khách khớp mơ hồ.
- Áp dụng trên mọi sheet của file đơn.

## Cách khớp tên (cột tên khách trong đơn là `Name ship`; dùng alias cột theo `documents-import-spec.md`)
1. Chuẩn hóa tên trong đơn và mọi alias của khách: bỏ dấu (Đ thành D), viết hoa, mọi ký tự không phải chữ hoặc số thành khoảng trắng, gộp khoảng trắng.
2. Khách khớp khi tên trong đơn chứa trọn một alias theo từ. Khách có `match: "substring"` (Satra) thì chứa chuỗi con là đủ.
3. Khách có `exclude_if_contains` bị loại khi tên chứa một từ trong danh sách (AEON loại CGV).
4. Nhiều khách khớp: lấy alias dài nhất theo số ký tự. Hai khách hòa nhau: không tô, đưa vào "khớp mơ hồ" của báo cáo.
5. Không khớp dòng nào: không tô, đưa vào báo cáo.
Tên và alias của một khách gồm `name` và mọi mục trong `aliases`.

## Ca mẫu (đã chạy thử trên customers.yml, đều đúng)
| Tên trong đơn | Khách | Tô |
|---|---|---|
| VINMART+, VINMART LA, CTY BONG SEN VN | VINMART | chữ đỏ, nền vàng |
| VINMART-GS | VINPEARL GOFL LEMAN | chữ đỏ, nền vàng |
| HACHIBAN AEON, HACHIBAN PARC MALL, CTY HACHIBAN | MESA | nền vàng |
| BIG C AN LAC, COOP MART | BIG C, Coop | chữ đỏ |
| MEGA HIỆP PHÚ *, Mega đơn hàng KM | Mega | chữ đỏ |
| SG SATRA-PHAM HUNG, TT SATRAFOODS., SATRA CỦ CHI | SATRA | chữ đỏ |
| SPICY BOX PARC MALL, CTY CONG VANG-GOLDEN GATE | SPICY BOX, CỔNG VÀNG | không tô |
| CGV AEON TAN PHU | không khớp | không tô, vào báo cáo |
| DOMINO'S PIZZA, POPEYES, MANWAH, KPUB, ASANKA | không có trong file | không tô, vào báo cáo |

## Luồng người dùng
1. Chọn file đơn thô và bấm tô màu.
2. Thấy ngay số Delivery đã tô theo từng loại và báo cáo ba danh sách.
3. Bấm tải file đã tô.
Số cú bấm tối đa: 3 (chọn file, tô màu, tải).

## Trạng thái giao diện bắt buộc
Đang xử lý, lỗi (file quy tắc hoặc file đơn đọc không được, nói rõ cần làm gì), thành công, dữ liệu dài (báo cáo nhiều khách không khớp).

## Ca kiểm
- Test theo bảng ca mẫu bằng dữ liệu tạo trong test case (không dùng dữ liệu thật trong code).
- Delivery trùng chỉ tô dòng đầu; tên khác hoa thường, dấu hay dấu câu vẫn khớp.
- YAML thiếu hoặc sai định dạng: dừng và báo, không đoán.
- Golden: khi có ca trong `documents/tests_golden.py đọc tests/golden/` thì phải khớp bằng `scripts/xlsx_diff.py`.

## File dự kiến sửa
- `documents/services/` (module tô màu mới, đọc YAML)
- `documents/` view, template và URL cho màn tô màu
- `documents/tests_po_bb.py` (mới)
- `requirements.txt` nếu cần đọc YAML: **hỏi trước** (thư viện mới)

## Chờ xác nhận (dùng mặc định)
- `MAT TROI VANG` = `KING BBQ` trong spec: không có trong file quy tắc nên không tô, vào báo cáo.
- Cách đọc YAML khi chưa có PyYAML → hỏi trước khi thêm thư viện.
- Hai khách hòa alias dài nhất → không tô và báo.

## Điều kiện xong
`check.ps1` qua, `verify-ui` qua (nếu đã có), cập nhật `docs/handoff.md` và `docs/decisions.md`, báo cáo cuối nêu mục chờ xác nhận đã dùng mặc định.

## Prompt cho coder
`Làm theo docs/tasks/005-po-bb-coloring.md. Đọc AGENTS.md trước.`
