# Spec: In PO theo Delivery tô đỏ

Trạng thái: bản nháp v2. Các mục đánh dấu **(chờ xác nhận)** dùng mặc định bên dưới cho đến khi người nghiệp vụ xác nhận.

## 1. Mục tiêu
Từ file đơn hàng chuẩn đã tô màu (xem `documents-po-bb-spec.md`), tìm và ghép PO của mọi Delivery **chữ đỏ** thành một file PDF theo đúng thứ tự từ trên xuống của file đơn, để in và kẹp cùng BB mà không phải dò lại.

Delivery không tô đỏ (kể cả chỉ tô vàng) **không thuộc phạm vi** của trang này.

## 2. Vị trí trong app
- Sidebar: Documents > Shipment > **Print PO**, đặt ngay trên Statement. Nhãn sidebar bằng tiếng Anh theo `ui-spec.md`.
- Luồng: làm sạch đơn và tô màu, rồi In PO và In BB, rồi Statement.

## 3. Đầu vào
| Đầu vào | Mô tả |
|---|---|
| Đơn chuẩn đã tô màu (.xlsx) | Mọi sheet đang hiển thị có cột Delivery, header ở dòng 1. Cột dùng: Delivery, Name ship, PO, Shipment. Dòng `<số> Total` bỏ qua |
| Folder PO của ngày | Người dùng nhập đường dẫn. App đọc **đệ quy** mọi thư mục con, chỉ đọc, không ghi |

- Delivery đỏ nhận diện bằng **màu chữ ô Delivery** (`#FF0000`), không tính lại bằng quy tắc, vì người dùng có thể sửa tay file sau khi tô. Mỗi Delivery chỉ có một ô được tô (dòng đầu tiên); dòng trùng mã bên dưới bỏ qua.
- Thứ tự duyệt: mọi sheet đang hiển thị có cột Delivery, theo thứ tự trong file, trong sheet từ trên xuống. **(chờ xác nhận)**
- Cấu trúc folder PO thực tế (mẫu ngày 19.12) gồm nhiều thư mục con từ các đợt tải mail, nên **không giả định tên thư mục**:
  - `19.12\19.12\` tên file dạng `<số PO>_<ngày>_<giờ>_<mã>.pdf` (có cả PO Mega)
  - `19.12 (1)\` tên file chứa số PO và tên cửa hàng (Satra...)
  - `19.12 (2)\19.12\WIN+\` và `...\WINMART\` chứa PO của Vin, kèm file `.xlsx`
  - `19.1255\` Big C, GO, AEON, Coop (tên file dạng `..._0350007_<số PO dài>.pdf` hoặc tên cửa hàng)
  - `po\` BHX, Lotte, ...
  - Có `.xlsx` và `.zip` lẫn trong folder: bỏ qua; không liệt kê `.zip` trên trang.

## 4. Khóa dò (từ cột PO)
| Nhóm | Điều kiện nhận diện | Khóa | Ví dụ |
|---|---|---|---|
| Vin | Name ship chứa `VINMART` (alias Winmart, Bông Sen) | **Cả 10 chữ số cuối** của ô PO | `NOTIEN-2003817-4204586846` → `4204586846` |
| Khác | Mọi khách đỏ còn lại | **4 chữ số cuối của cụm số cuối cùng** trong ô PO, cụm phải có ít nhất 4 số | Satra `...P-005665005` → `5005`; Big C `NOTIEN-2651061133764-ANLAC` → `3764`; BHX `NOTIEN07000PO2612260895   B.TRETET` → `0895` |

- Không lấy được khóa (ví dụ ô PO chỉ ghi `notien`) thì dòng chuyển sang trạng thái **Xử lý tay**, không đoán.
- Ô PO của Vin phải khớp `\d{10}$`, nếu không thì **Xử lý tay**.
- Delivery của **Mega** không dò PO trong bước này. Ghi nhãn "PGH", làm ở tính năng riêng, không đưa vào PDF. **(chờ xác nhận)**

## 5. Dò PO của Vin
- Tập file: **mọi file PDF nằm trong thư mục có tên `WIN+` hoặc `WINMART`** (không phân biệt hoa thường, ở bất kỳ cấp nào). Không giới hạn ở tên có `PO LA`: file Vin theo kho (`PO LA 17.12`, `PO MKD 17.12`, `PO SP 18.12`, `PO KHO LA`, `PO KHO HCM`, `WM+ ...`) và số PO chỉ nằm ở một file, nên dò trên toàn bộ tập.
- Đọc text từng trang, dựng chỉ mục `số PO → (file, danh sách trang)`. Lưu cache theo (đường dẫn, thời điểm sửa file) để lần sau không đọc lại.
- Trang đầu của PO có `Số đơn hàng (PO No.)` kèm số PO và `Trang 1 / N`. PO có N > 1 trang: các trang tiếp theo có `Trang k / N` và lặp lại **cùng số PO** ở đầu trang (không có nhãn PO No.). Gắn các trang đó vào PO bằng số lặp lại, không bằng vị trí. Không giả định tối đa 2 trang.
- Số PO có trong nhiều file: lấy file có tên chứa `PO LA` hoặc `KHO LA` trước, rồi cảnh báo. **(chờ xác nhận)**
- Không tìm thấy, hoặc thiếu trang sau: **Xử lý tay**, nêu rõ lý do.
- PDF không có text (quét ảnh): báo lỗi rõ ràng. OCR ngoài phạm vi.

## 6. Dò PO của khách khác
- Bước 1, theo tên file: file PDF có một **cụm số liên tiếp kết thúc bằng khóa**. Không khớp chuỗi con tùy ý. Lý do: tên như `12367150_20261219_070021_105616.pdf` chứa nhiều chuỗi 4 số của ngày giờ (`2026`, `1219`, `0700`...) và khớp chuỗi con sẽ nhận nhầm.
- Loại các cụm số là ngày giờ trong tên file (dạng `20261219`, `070021`, `19_12_2026`) khỏi ứng viên.
- 1 ứng viên: dùng. 0: **Xử lý tay**. Nhiều: **Cần chọn** và hiện danh sách.
- 33 trên 96 file PDF của ngày mẫu có tên không chứa số nào (AEON, Coop, Lotte, `mnt`, `CK`, `GO ...`). Với các khách này bước 1 không dò được. Bước 2: đọc nội dung từng trang PDF, tìm cụm số đầy đủ trong ô PO (AEON: tìm trong nội dung từng trang, không dựa vào tên file).
- File PDF thì ghép vào PDF xuất. File khác PDF: chỉ liệt kê.
- Đường dẫn folder phải chuẩn hóa, chỉ đọc trong folder đó (chống path traversal).

## 7. Số bản và thứ tự
- Mỗi Delivery đỏ cho **một bản PO tại vị trí của nó** trong thứ tự đơn. Nhiều Delivery dùng chung một PO thì PO đó xuất hiện nhiều lần, mỗi lần ở vị trí của Delivery tương ứng. Ví dụ Big C An Lạc `1226258389` và `1226258388` cùng PO `...3764` cho ra 2 bản.
- In 2 mặt: sau PO có số trang lẻ chèn **một trang trắng**, để PO kế tiếp bắt đầu ở tờ mới. Mặc định bật, tắt được. **(chờ xác nhận)**
- Trang đánh dấu "THIẾU PO - <Delivery>" cho Delivery không dò được: tùy chọn, mặc định tắt. PO luôn về đủ, nên thiếu nghĩa là lỗi dữ liệu và nằm trong danh sách Xử lý tay.

## 8. Màn hình
1. Chọn file đơn chuẩn và nhập đường dẫn folder PO.
2. Bảng theo thứ tự đơn, mỗi Delivery đỏ một dòng: STT, sheet, Delivery, khách, ô PO gốc, khóa dò, nguồn (tên file hoặc "file, trang"), số trang, trạng thái (Tìm thấy, Cần chọn, Xử lý tay).
3. Thanh tóm tắt: tổng Delivery đỏ, đã tìm thấy, cần chọn, xử lý tay, số trang sẽ in.
4. Nút tải **một file PDF** ghép theo thứ tự đơn: `PO_dd.mm.pdf`. Chỉ xuất PDF ghép PO, không xuất PDF ghép BB.
5. Mục "Xử lý tay" liệt kê riêng, kèm lý do.
- Giao diện theo `ui-spec.md` (HTMX, không cuộn ngang, kiểm tra 911/1093/1366/1536/1920 px).

## 9. Ngoài phạm vi
- PGH của Mega (tính năng riêng, làm sau).
- OCR cho PDF quét ảnh.
- Các khách có tên file không chứa số (Coop, Lotte, `mnt`, `CK`, `GO ...`), cho tới khi có mẫu.
- Biên bản BB: xem `documents-bb-print-spec.md`.

## 10. Kiểm thử tối thiểu (dữ liệu tạo trong test case, không dùng file thật)
- Đơn mẫu 21.12 có 169 Delivery, trong đó **95 đỏ**: 83 Vin (PO+BB), 12 khác (BHX Bến Tre ×4, Big C An Lạc ×3, KICHI-KICHI ×1, Mega ×1, Satra ×2, GO Cai Lậy ×1). KICHI-KICHI (ô PO `notien`) phải ra **Xử lý tay**, Mega ra "PGH".
- Khóa: Vin 10 số; Satra `5005` và `9709`; Big C `3764` và `4070`; GO `2986`; BHX `0895` và `7789`.
- Khớp tên file: `12367150_20261219_070021_105616.pdf` khớp khóa `7150`, **không** khớp khóa `1219` hay `0700`. `102_ANLAC_O00_0350007_2651061133764.pdf` khớp `3764`.
- PDF Vin giả: PO 1 trang, PO 2 trang (trang 2 chỉ lặp số PO), PO thiếu trang 2, số PO nằm ở file thứ hai trong thư mục `WINMART`.
- Hai Delivery cùng một PO ra 2 bản; PO 1 trang chèn trang trắng khi bật in 2 mặt.
- Delivery xuất hiện hai lần chỉ tính một dòng; dòng Total và Delivery không đỏ bị bỏ qua.
- Đường dẫn folder chứa `..` bị từ chối.
