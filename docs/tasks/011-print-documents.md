# 011 — Trang In chứng từ: danh sách PO và BB

Trạng thái: nháp
Người viết: Claude, ngày: 2026-12-29

Chủ dự án giao phiếu này là đã duyệt các thay đổi quy tắc ở đây so với `documents-po-print-spec.md` và `documents-bb-print-spec.md`. Phiếu khác spec thì theo phiếu, ghi một mục vào `docs/decisions.md`. Coder không sửa hai spec đó.

## Mục tiêu
Đổi trang Print PO thành trang In chứng từ: upload file đơn đã tô màu một lần, thấy danh sách theo thứ tự đơn gồm PO và BB của từng Delivery.

## Ngoài phạm vi
- Tự tô màu, hoặc lấy file từ bước Import (làm sau).
- Xuất PDF ghép BB 3 bản.
- Mọi thao tác với cổng e-invoice ngoài việc mở link. Không sửa extension, không đụng captcha.
- Gửi tin Zalo. OCR PDF quét ảnh. Tạo PGH Mega.
- Đổi schema, thêm thư viện (dùng `pypdf` đang có).

## Quy tắc nghiệp vụ

### Đầu vào
- File đơn `.xlsx` đã tô màu, sheet `HCM` và `MK`. Cột: Delivery, Name ship, Street, PO, Shipment. Bỏ dòng Total.
- Chữ đỏ ở ô Delivery: cần PO. Nền vàng: cần BB (`documents-po-bb-spec.md` §2). Đọc màu, không tính lại theo tên khách.
- File không có Delivery nào đỏ hoặc vàng: từ chối, báo "File chưa tô màu".
- Mỗi mã Delivery một dòng, lấy ô được tô đầu tiên. Thứ tự: theo sheet trong file, từ trên xuống.
- Folder PO (đọc đệ quy) và folder BB (chỉ cấp trực tiếp). Chỉ đọc.

### Danh sách
Cột: STT, sheet, Delivery, khách, địa chỉ (Street), số PO (nguyên văn ô PO), PO, BB.
- Delivery là link `https://einvoice.coca-cola.com.vn/tra-cuu-hoa-don/#delivery=<số>`, mở tab mới (`rel="noopener noreferrer"`). Bấm link thì đồng thời copy số Delivery. Giữ dấu `/` trước `#`.
- Dòng chỉ cần BB: cột PO hiện "—". Dòng chỉ cần PO: cột BB hiện "—".

### BB
- Nhận file theo `Số giao nhận:\s*(\d{10})` trong nội dung PDF, không theo tên file.
- Có: hiện tên file. Chưa có: để trống.
- Hai file cùng Delivery: hiện cả hai và cảnh báo "Trùng". File không đọc được hoặc không có số giao nhận: liệt kê riêng.

### PO
- Mega (chữ đỏ): ghi "PGH", không dò PO.
- Vin: giữ nguyên cách dò hiện tại (10 số cuối, thư mục `WIN+`/`WINMART`).
- AEON: tìm trong nội dung từng trang PDF, không dựa vào tên file.
- Khách khác: dò tên file như hiện tại (4 số cuối). Không ra thì tìm trong nội dung PDF.
- Tìm trong nội dung:
  - Mã là cụm số cuối cùng có từ 4 chữ số trở lên trong ô PO, dùng **cả cụm**, không cắt 4 số.
  - So với trọn một cụm số trong text, không khớp một phần của số khác. Bỏ số 0 đứng đầu ở cả hai bên khi so.
  - Một file khớp: lấy. Nhiều file: "Cần chọn".
- Không tìm thấy: với Vin, JMart, Pizza 4P's, San Hà ghi **"Xin sale"**. Khách khác ghi "Xử lý tay".
- Ô PO không có số: "Xử lý tay". Riêng JMart, Pizza 4P's, San Hà ghi "Xin sale".

### Giữ nguyên
- Tải PDF PO ghép theo thứ tự đơn, in 2 mặt, trang giữ chỗ, chọn khi nhiều ứng viên. Dòng "Xin sale" được tính như thiếu PO.

## Luồng người dùng
1. Chọn file đơn đã tô màu, nhập folder PO và folder BB, bấm quét.
2. Xem danh sách. Thanh tóm tắt: cần PO / đã có / xin sale / xử lý tay; cần BB / đã có.
3. Bấm Delivery để mở trang tra cứu, dán số, tải BB, rồi bấm "Quét lại".
4. Tải PDF PO.

Số cú bấm tối đa để ra danh sách (sau khi đã chọn file và nhập folder): 1. Đường dẫn hai folder được nhớ cho lần sau.

## Trạng thái giao diện bắt buộc
Trống, đang xử lý (quét nội dung PDF lần đầu có thể lâu), lỗi (file chưa tô màu, sai folder, thiếu cột), thành công, dữ liệu dài (trên 150 dòng).

- Sidebar và tiêu đề: "Print Documents", tiếng Việt "In chứng từ" (cập nhật `.po` và `.mo`). Giữ URL cũ.

## Hiệu năng
Text mỗi PDF chỉ đọc một lần, cache theo (đường dẫn, thời điểm sửa file), dùng chung cho Vin, AEON, tìm dự phòng và BB.

## Ca kiểm (dữ liệu tạo trong test case)
- Delivery đỏ, vàng, đỏ nền vàng ra đúng cột PO/BB. File không màu bị từ chối.
- BB nhận đúng dù tên file chứa số khác; thiếu thì trống; trùng thì cảnh báo.
- AEON: file tên không có số, mã nằm ở trang 2, tìm ra.
- Mã `0182461` không khớp `90182461` hay `01824610`, khớp `182461`.
- Vin, JMart, Pizza 4P's, San Hà không có PO ra "Xin sale"; khách khác ra "Xử lý tay".
- Mega ra "PGH". Link đúng số Delivery.
- Các test Print PO hiện có vẫn qua, trừ chỗ phiếu này đổi.

## File dự kiến sửa
- `documents/services/po_print.py`, thêm module đọc text PDF và quét BB trong `documents/services/`
- `documents/po_print_views.py`, `documents/urls.py`
- Template trang Print PO, partial kết quả, sidebar
- Catalog ngôn ngữ, `documents/tests_po_print.py`, test mới cho BB

## Chờ xác nhận (dùng mặc định)
- AEON, file nhiều trang mà chỉ một số trang chứa mã → lấy các trang khớp và cảnh báo để kiểm lại.
- Nhận diện tên khách → theo từ, không dấu, không phân biệt hoa thường: `vinmart`, `winmart`, `bong sen`, `jmart`, `jmmart`, `pizza 4p`, `san ha`, `aeon` (tên có `cgv` không tính là AEON).

## Điều kiện xong
- `.\check.ps1` qua, golden qua (khi đã có).
- `verify-ui` qua, một ảnh ở 1093 px.
- Cập nhật `docs/handoff.md` và `docs/decisions.md`.
- Báo cáo cuối: chỗ nào lệch phiếu, mục "chờ xác nhận" nào đã dùng mặc định.

## Prompt cho coder
`Làm theo docs/tasks/011-print-documents.md. Đọc AGENTS.md trước.`
