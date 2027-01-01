# 022 — Lọc theo quận và cụm "Xuất PDF"

Trạng thái: hoàn tất, có bổ sung theo phản hồi
Người viết: Claude, ngày: 2027-01-01
Nhánh: `agent/Kilosection`, làm tiếp trên `0b4fb70`. Commit cục bộ, không push.

## Mục tiêu
Trang Print Documents lọc được Delivery theo quận và Sheet, rồi tải PDF PO chỉ gồm các dòng đang lọc, theo thứ tự file đơn hoặc gom theo quận.

## Ngoài phạm vi (để phiếu 023)
- Bỏ cột PO, copy số cuối PO, lọc bằng ô thống kê, thanh dính đầu trang, dòng tiêu đề theo quận.
- Chọn file một lần cho nhiều dòng, đánh dấu quận đã tải, ô tìm kiếm.
- Không đổi cách dò PO/BB, không đổi schema, không thêm thư viện.
- Thẻ "BB files" và bảng "BB detail" giữ nguyên, không lọc.

## Quy tắc
### Quận
- Đọc cột `District` của file đơn (nhận cả `Quận`, không phân biệt hoa thường). Hiện thành cột trong bảng, đứng sau Street.
- Hai giá trị chỉ khác hoa thường hoặc khoảng trắng thừa là một quận. Không đoán thêm (`Q.1` khác `QUAN 1`). Nhãn hiển thị: chữ hoa, theo giá trị gặp đầu tiên.
- Ô trống, hoặc sheet không có cột District: nhóm "Chưa rõ quận". File không có cột District vẫn dùng trang bình thường.

### Lọc (chạy trên trình duyệt)
- Bộ lọc District kiểu Excel: ô tìm quận, "Chọn tất cả" (có trạng thái chọn một phần), mỗi quận một ô tick kèm số Delivery. Tick là lọc ngay.
- Bộ lọc Sheet cùng kiểu, không cần ô tìm.
- Không tick ô nào nghĩa là không lọc (lấy tất cả).
- Kết hợp: quận (trong các quận đã tick) VÀ sheet (trong các sheet đã tick). Số cạnh mỗi quận tính theo bộ lọc Sheet đang chọn.
- Lọc không gửi request, không dò lại folder, giữ file đã chọn ở ô "Needs selection".
- Các thẻ Red deliveries, Found, Needs selection, Manual review, Pages to print tính theo dòng đang lọc.
- Bảng bỏ cột Sheet nhưng vẫn giữ bộ lọc Sheet. Cột BB chỉ hiện khi bật dò BB.
- Ở 911/1093/1366/1536/1920 px, bảng có dữ liệu không cuộn ngang: Street co và cắt bằng dấu ba chấm; cột Status luôn thấy; ô chọn file không bị cắt. Đo `scrollWidth <= clientWidth` với dòng `choose` có tên file dài, khi dò BB bật và tắt.
- Không có dòng nào khớp: hiện một dòng báo trống, nút tải bị khóa.
- Bấm "Find PO and BB" lại thì bộ lọc trở về mặc định.
- Bảng xếp theo đúng thứ tự sẽ in (xem "Thứ tự in"). Cột STT giữ số gốc trong file.

### Bố cục
Từ trên xuống: thẻ thống kê, hàng LỌC (District, Sheet, "Xóa lọc"), khung XUẤT PDF, bảng.
Khung XUẤT PDF gồm: nút chuyển "Thứ tự" (Theo file đơn | Gom theo quận), ô "Trang ngăn giữa các quận", ô "Print double-sided", ô "Insert a MISSING PO marker page", số Delivery thiếu PO và nút tải.
- Chuyển hai ô "Print double-sided" và "Insert a MISSING PO marker page" từ form phía trên xuống khung này. Giữ mặc định hiện tại (in 2 mặt bật, trang đánh dấu tắt) và vẫn nhớ lựa chọn trong phiên.
- Lưu ý: view hiện đọc `duplex` và `include_placeholder` từ form tìm kiếm. Sau khi chuyển, form tìm không còn gửi hai giá trị này, không được để chúng thành tắt một cách âm thầm.
- Đổi hai ô này thì "Pages to print" cập nhật ngay, không dò lại folder.

### PDF
- Chỉ gồm các dòng đang lọc.
- Thứ tự in, chọn một trong hai:
  - **Theo file đơn** (mặc định, như hiện tại).
  - **Gom theo quận**: quận nào xuất hiện trước trong file đơn thì in trước (tính trên toàn bộ danh sách, không đổi theo bộ lọc). "Chưa rõ quận" đứng cuối. Trong quận giữ thứ tự file.
- Server nhận danh sách Delivery đang lọc và kiểu thứ tự, tự sắp lại, bỏ qua mã không có trong file đơn. Request không có danh sách thì lấy tất cả.
- Chỉ bắt chọn file cho các dòng đang lọc.
- "Trang ngăn giữa các quận": mặc định tắt, chỉ bấm được khi chọn "Gom theo quận"; ở "Theo file đơn" thì mờ và server bỏ qua. Trang ngăn đứng trước trang xuất đầu tiên của mỗi quận, ghi tên quận (không dấu) và số Delivery của quận có PO trong PDF. Quận chỉ có trang THIẾU PO vẫn có trang ngăn với số Delivery có PO bằng 0; quận không tạo trang nào thì không chèn. In 2 mặt thì sau trang ngăn có một trang trắng. Số trang ở thẻ "Pages to print" tính cả trang ngăn, trang trắng và trang THIẾU PO.
- Nút ghi chính xác "Tải PDF (N Delivery)" / "Download PDF (N Delivery)", không có khoảng trắng thừa; N là số Delivery đang lọc có trạng thái Found hoặc Needs selection. Cạnh nút ghi "M Delivery thiếu PO" (trạng thái Manual review) khi M > 0. N = 0 thì khóa nút, trừ khi bật trang đánh dấu thiếu PO và M > 0.

### Tên file
`dd.mm` lấy như hiện tại. Kiểu thứ tự không đổi tên file.
- Không lọc quận, hoặc tick tất cả: `PO_dd.mm.pdf`.
- PDF gồm một quận: `PO_dd.mm_BINH-CHANH.pdf` (không dấu, khoảng trắng thành `-`, chỉ giữ chữ, số, `-`).
- PDF gồm nhiều quận: `PO_dd.mm_3-quan.pdf`.
- Chỉ "Chưa rõ quận": `PO_dd.mm_chua-ro-quan.pdf`.
- Lọc Sheet không đổi tên file.

## Trạng thái giao diện bắt buộc
Trống (lọc không ra dòng nào), lỗi (chưa chọn file cho dòng đang lọc), thành công, dữ liệu dài (hơn 20 quận, danh sách lọc phải cuộn được).
Bộ lọc dùng được bằng bàn phím, đóng bằng Esc hoặc bấm ra ngoài. Dùng `.btn`, `.checkbox`, `.field`. Chuỗi mới phải dịch đủ ngôn ngữ đang có.

## Ca kiểm (test Django, dữ liệu tạo trong test)
- Đọc District; ô trống; thiếu cột; gộp hoa thường và khoảng trắng.
- Thứ tự trang PDF ở cả hai kiểu, với file có quận xen kẽ.
- Tìm PO khi form tìm không có `duplex`: mặc định vẫn là in 2 mặt.
- Danh sách lọc: chỉ có PO của các Delivery gửi lên; mã lạ bị bỏ qua; thứ tự gửi lên không ảnh hưởng.
- Dòng "choose" ngoài bộ lọc không chặn việc tải.
- Trang ngăn: tắt/bật, in 2 mặt bật/tắt, và dòng đầu của quận thứ hai là Delivery thiếu PO; trang ngăn phải đứng trước THIẾU PO, số Delivery trên trang ngăn chỉ đếm Delivery có PO.
- Trang/đếm trang giữa PDF, `po_page_count` và JavaScript khớp khi quận chỉ có THIẾU PO.
- Bảng trên trình duyệt đo `scrollWidth <= clientWidth` ở năm cỡ màn hình, dữ liệu `choose`/tên file dài, BB bật và tắt; chụp hai ảnh 1093 px tương ứng.
- Bốn dạng tên file.

## File dự kiến sửa
- `documents/services/po_print.py`, `documents/po_print_views.py`
- `documents/templates/documents/partials/po_print_results.html`, `static/js/print-documents.js` (JS phải chạy lại đúng sau khi HTMX thay kết quả)
- `documents/templates/documents/print_po.html` (cần để chuyển các checkbox khỏi form tìm; thiếu trong danh sách ban đầu)
- `documents/tests_po_print.py`, file dịch
- `docs/documents-po-print-spec.md` (được phép sửa): §3 thêm cột District, §7 và §8 hai kiểu thứ tự, bố cục, bộ lọc, trang ngăn, tên file
- `docs/decisions.md`: D-026 "PDF PO có hai thứ tự: theo file đơn (mặc định) hoặc gom theo quận"
- `docs/handoff.md`

## Điều kiện xong
- `.\check.ps1` qua (sửa file sau đó thì chạy lại).
- `verify-ui` qua ở 911/1093/1366/1536/1920px, không cuộn ngang.
- Kiểm trên trình duyệt thật (Playwright): tick một quận thì số dòng, thẻ, chữ trên nút đổi đúng; file đã chọn còn nguyên sau khi đổi bộ lọc.
- Hai ảnh 1093px trong `docs/screenshots/print-documents/`: bộ lọc District đang mở, và bảng sau khi lọc ở kiểu "Gom theo quận". Mở ảnh ra xem.
- Bổ sung theo phản hồi: ảnh bảng có dữ liệu với BB bật/tắt tại `1093-district-table-bb-on-022.png` và `1093-district-table-bb-off-022.png`; đo `scrollWidth <= clientWidth` cho dòng `choose`/tên file dài ở năm cỡ màn hình, cả hai trạng thái.
- Báo cáo: `git show --stat HEAD`, `git status --short`, kết quả `check.ps1`, đường dẫn ảnh, chỗ lệch phiếu.
