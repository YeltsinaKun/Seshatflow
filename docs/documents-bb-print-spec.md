# Spec: In biên bản giao nhận (BB)

Trạng thái: bản nháp. Các mục đánh dấu **(chờ xác nhận)** dùng mặc định bên dưới cho đến khi người nghiệp vụ xác nhận.

## 1. Mục tiêu
Với mọi Delivery **nền vàng** trong đơn chuẩn đã tô màu (gồm cả chữ đỏ nền vàng), giúp người dùng lấy đủ BB và xuất một file PDF theo đúng thứ tự từ trên xuống của file đơn, mỗi BB **3 bản**, để in 1 mặt.

## 2. Giới hạn bắt buộc
- App **không tự tra cổng e-invoice** (`einvoice.coca-cola.com.vn`). Cổng có captcha, nên chưa tự động tra trong phiên này; `AGENTS.md` cấm đưa thông tin đăng nhập vào repo.
- Người dùng tự tra cứu, nhập mã bảo mật và tải BB về folder `BB`. App chỉ **đọc** folder này, không đổi tên, không di chuyển, không ghi.

## 3. Đầu vào
| Đầu vào | Mô tả |
|---|---|
| Đơn chuẩn đã tô màu (.xlsx) | Như spec In PO. Delivery cần BB là ô Delivery có **nền vàng** `#FFFF00` (kể cả khi chữ đỏ) |
| Folder BB | Người dùng nhập đường dẫn. Chỉ đọc file `.pdf` ở cấp trực tiếp (mặc định), không đệ quy **(chờ xác nhận)** |

## 4. Nhận ra Delivery của một file BB
Mẫu thật: `168185_1_K26TGA_BBGH.pdf`, một trang A4, tạo bởi HiQPdf, **có text** (không phải ảnh quét), tiêu đề "BIÊN BẢN GIAO NHẬN HÀNG".
- **Tên file không chứa Delivery** (`168185` là số hóa đơn, `1K26TGA` là ký hiệu), nên không dò theo tên file.
- Trong text có dòng `Cho hóa đơn số: 168185   Ký hiệu: 1K26TGA   Số giao nhận: 1226257683`. **`Số giao nhận` chính là Delivery** (10 chữ số). Regex gợi ý: `Số giao nhận:\s*(\d{10})`.
- Các trường khác có thể dùng để đối chiếu: `Số Shipment: 0005328972` (đệm số 0 phía trước, tức shipment 5328972), `Số xe`, và `Thông tin đơn hàng` (số PO của Vin bị ngắt xuống dòng sau `NOTIEN-2003817-`).
- Đối chiếu thực tế: Delivery `1226257683` khớp dòng 284 sheet HCM của đơn 21.12: VINMART+, shipment 5328972, PO `NOTIEN-2003817-4204587044`, chữ đỏ nền vàng.
- Một BB có thể nhiều trang (chân trang `Trang x/N`). Gắn cả file vào Delivery tìm được ở trang 1.
- File không đọc được text hoặc không có `Số giao nhận` không được xem là một Delivery và không hiện thành dòng riêng trong BB detail.

## 5. Màn hình
1. Chọn file đơn chuẩn, nhập đường dẫn folder BB.
2. Bảng theo thứ tự đơn, mỗi Delivery nền vàng một dòng: STT, sheet, Delivery, khách, **nút Copy số Delivery**, trạng thái, tên file BB.
3. Trạng thái trên từng Delivery: **Đã có**, **Thiếu**. Cảnh báo **Trùng** (hai file cùng Delivery); file BB thừa hoặc không nhận ra không tạo dòng trong BB detail.
4. Nút **Quét lại** (người dùng tải thêm BB rồi bấm), nút "Copy Delivery thiếu kế tiếp", thanh tiến độ `đã có / cần`.
5. Nút tải PDF `BB_dd.mm.pdf` (bật khi không còn Thiếu, hoặc cho phép xuất phần đã có kèm cảnh báo **(chờ xác nhận)**).
- Copy dùng Clipboard API; chạy trên `localhost` nên hợp lệ. Có phương án dự phòng chọn sẵn văn bản.
- Giao diện theo `ui-spec.md`.

## 6. Xuất PDF
- Thứ tự theo đơn, mỗi BB **3 bản liền nhau**, in **1 mặt**: không chèn trang trắng.
- BB nhiều trang: mỗi bản gồm đủ các trang của BB đó, 3 bản nối tiếp nhau. **(chờ xác nhận)**
- Số bản mặc định 3, chỉnh được trên màn hình.
- Delivery Thiếu: bỏ qua, không chèn trang, và nêu trong báo cáo.

## 7. Ngoài phạm vi
- Tự tra cổng, tự tải BB, đổi tên hoặc di chuyển file BB.
- OCR cho BB quét ảnh.
- **Làm sau:** xuất PDF BB 3 bản. Chưa làm trong phiên này.

## 8. Kiểm thử tối thiểu (PDF tạo trong test case, không dùng BB thật)
- PDF giả có dòng `Số giao nhận: <10 số>`: nhận đúng Delivery dù tên file chứa số khác.
- Thiếu, trùng, thừa, không nhận ra đều hiện đúng trạng thái.
- Xuất đúng thứ tự đơn, đúng 3 bản mỗi BB; BB 2 trang cho ra 6 trang.
- Delivery đỏ nền vàng và chỉ nền vàng đều vào danh sách; chỉ đỏ thì không.
- Đường dẫn chứa `..` bị từ chối; file không phải PDF bị bỏ qua.
