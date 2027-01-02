# Bàn giao phiên

## Phiếu 025 (2027-01-03)
- Sắp xếp lại Print Documents thành thanh lọc/tùy chọn/tóm tắt/tab dính và partial riêng; lọc/tabs chỉ đổi vùng xem. Quận luôn hiện, PO cell copy suffix/tooltip, nút tải không bị khóa khi không khớp PO.
- Tách controller kết quả sang `static/js/po-print-results.js`; BB detail chỉ có Delivery, file BB không nhận ra bị loại khỏi `BBReport.rows`. Giữ nguyên logic ghép PDF.
- Cập nhật spec PO/BB, D-028/D-029, dịch và test. Không có thay đổi schema/dependency.
- `npm run assets:build`, `.\check.ps1` và `verify-ui` tại 911/1093/1366/1536/1920 px đều qua; golden skip vì chưa có ca. Không cuộn ngang.
- Playwright với dữ liệu giả: tìm Street, tab trạng thái, nhóm quận/cột Quận, copy/tooltip, menu 3 tùy chọn, tải PDF và ẩn BB không nhận ra. Ở 1093 px bảng `777/777`; ảnh populated đã mở xem tại `docs/screenshots/print-documents/1093-025-data.png`.
- Ảnh 1093 px trạng thái form rỗng tại `docs/screenshots/print-po/1093-025.png`. GNU `msgfmt` thiếu; Babel xác thực catalog `.po` thành công (279 messages).
- Hoàn tất bước i18n sau commit: dùng Babel trong `.venv` (`pofile.read_po` + `mofile.write_mo`) biên dịch `django.po` sang `django.mo` (282 messages), không thêm dependency. Bổ sung các msgid blocktrans đúng cho số dòng và tooltip số trang; dịch nhãn còn tiếng Anh sang tiếng Việt.
- Mở trang có dữ liệu giả ở tiếng Việt: ảnh `docs/screenshots/print-documents/1093-025-data.png` đã chụp đè và xem lại, đúng 1093 px; trang 1093/1093, hai bảng 755/755, không cuộn ngang. Nội dung UI hiển thị tiếng Việt.
- Xóa ảnh rỗng bị đặt nhầm thư mục `docs/screenshots/print-po/1093-025.png`.
- Không có mặc định chờ xác nhận mới; không lệch phiếu. Commit cục bộ trên `agent/Kilosection`, không push.

## Phiếu 024 (2027-01-02)
- Chỉnh bảng Print Documents: bỏ cột PO riêng, đưa thao tác copy PO vào ô gốc; thêm lọc trạng thái/tìm kiếm chỉ ảnh hưởng phần xem, thanh lọc/tải dính, gom theo quận, tự điền lựa chọn file phù hợp và đánh dấu quận đã tải.
- Sửa tìm PO lấy `data-po-raw` từ ô dữ liệu; sửa nhãn “Downloaded” đọc mẫu dịch từ data attribute. Thêm `.btn` cho các nút và cho thẻ thống kê tự giãn/ngắt dòng theo bản dịch.
- `documents.tests_po_print` pass (45 tests); `.\check.ps1` pass lint/format/check/makemigrations/test/deploy (231 tests), golden skip vì chưa có ca. `verify-ui` pass tại 911/1093/1366/1536/1920 px.
- Playwright đo trực tiếp khung bảng: scrollWidth/clientWidth ở 911/1093/1366/1536/1920 px lần lượt: English BB bật `598/598, 745/745, 1018/1018, 1188/1188, 1572/1572`; English BB tắt `639/639, 747/747, 1018/1018, 1188/1188, 1572/1572`; tiếng Việt BB bật/tắt `639/639, 747/747, 1018/1018, 1188/1188, 1572/1572`. Mép phải Status cách mép khung 1 px ở mọi phép đo.
- Đã kiểm đủ 4 tổ hợp ngôn ngữ/BB, lọc và số liệu PDF, copy bằng bàn phím, điền lựa chọn file, tải PDF và marker quận. Đã mở xem cả ba ảnh 1093 px: `1093-po-table-bb-on-024.png`, `1093-po-table-bb-off-024.png`, `1093-po-table-grouped-024.png`; Status hiện trọn.
- Không dùng mặc định cho mục “chờ xác nhận” mới; không lệch phạm vi phiếu. Commit cục bộ trên `agent/Kilosection`, không push.
- Tiếp tục từ `ba764ba`: tăng cột District lên 16%, Status lên 18% khi BB bật (29% khi tắt), lấy chỗ từ Customer/Street và giữ nguyên cỡ chữ District. Ở 1093 px, Playwright đo từng ô District `119/119`, nhãn “Needs selection” `114/114`, khung bảng `745/745`; cả BB bật/tắt đều đạt.
- Chỉ hiển thị nội dung phản hồi tải lỗi khi `Content-Type` là `text/plain` (có hỗ trợ charset); JSON và loại khác dùng câu lỗi chung đã dịch. Đã kiểm bằng Playwright: JSON không lộ body và plain text hiện body.
- Chụp và mở xem lại ảnh `1093-po-table-bb-on-024.png` và `1093-po-table-bb-off-024.png`; “BINH CHANH” và “Needs selection” hiện trọn. `npm run assets:build`, `.\check.ps1` và `verify-ui` tại 911/1093/1366/1536/1920 px đều qua; golden skip vì chưa có ca.

## Cập nhật lần cuối
2027-01-03.

## Phiếu 023 (2027-01-02)
- Chuyển hai banner PNG README sang `docs/images/`; chuyển các file banner còn lại, gồm đủ các định dạng A/B và bản C, sang `docs/brand/`; thư mục `static/images/Seshatflow-banner/` đã được xoá.
- README vốn đã trỏ tới hai đường dẫn mới; xác minh cả hai file đều tồn tại, không cần sửa README.
- Chuyển logo Light/Dark ở base và login sang SVG; SVG vector hoá từ PNG gốc vì SVG banner có hình học khác. Màu, tỉ lệ nội tại 2048×442, class và kích thước hiển thị giữ nguyên; xoá hai PNG logo.
- `.\check.ps1` qua lint/format/check/makemigrations/test/deploy; golden skip vì chưa có ca. Không đổi favicon, sidebar icon hoặc bố cục.
- Không có mục chờ xác nhận; không lệch phạm vi phiếu.

## Phiếu 022 (2027-01-01)
- Trang Print Documents đọc District/Quận, chuẩn hóa theo hoa thường/khoảng trắng và nhóm giá trị thiếu thành Chưa rõ quận. Thêm bộ lọc District/Sheet chạy tại trình duyệt, cập nhật thống kê/trang in tức thời và giữ lựa chọn file.
- PDF tải chỉ gồm Delivery đang lọc; server lọc mã không biết, tự xếp theo file đơn hoặc gom theo thứ tự quận của workbook, chèn trang ngăn tùy chọn và tính tên file theo bộ lọc quận. BB detail không đổi.
- Chuyển duplex và trang đánh dấu thiếu PO sang khung Xuất PDF; giữ mặc định in hai mặt bật, marker và trang ngăn tắt, thứ tự theo file đơn. Lựa chọn được nhớ trong phiên.
- Thêm test District/ordering/pages/naming/download filtering; `documents.tests_po_print` pass (44 tests). Playwright kiểm keyboard/Esc, filter counts, trạng thái rỗng/lỗi, giữ lựa chọn, trang in và không tràn ngang tại 911/1093/1366/1536/1920 px. `verify-ui` pass ở cùng năm cỡ.
- Ảnh 1093 px đã mở xem: bộ lọc District mở ở `docs/screenshots/print-documents/1093-district-filter-open-022.png`, bảng đã lọc/gom quận ở `docs/screenshots/print-documents/1093-grouped-filtered-022.png`.
- Dùng mặc định hiện hành cho mục chờ xác nhận về in hai mặt; không đổi quy tắc nghiệp vụ ngoài phiếu. Thêm `print_po.html` tuy file này thiếu trong danh sách ban đầu, vì cần chuyển các checkbox khỏi form tìm kiếm.
- Bổ sung theo phản hồi: trang ngăn đứng trước cả trang THIẾU PO; quận chỉ có marker vẫn có trang ngăn với số Delivery có PO bằng 0. Test dòng đầu quận thứ hai là manual/THIẾU PO xác nhận PDF, `po_page_count` và Pages to print cùng bằng 8 khi in hai mặt; nút tải hiện đúng `Download PDF (N Delivery)`.
- Bảng PO bỏ cột Sheet nhưng giữ bộ lọc, chỉ hiện BB khi bật dò, Street cắt dấu ba chấm. Playwright với dòng `choose` và tên file dài đo `scrollWidth == clientWidth` cho table và wrapper ở 911/1093/1366/1536/1920 px khi BB bật và tắt; Status và ô chọn file nằm trọn trong bảng. Hai ảnh 1093 px đã mở xem: `docs/screenshots/print-documents/1093-district-table-bb-on-022.png`, `docs/screenshots/print-documents/1093-district-table-bb-off-022.png`.
- Kiểm cuối: `documents.tests_po_print` pass (45 tests); `.\check.ps1` qua lint/format/check/makemigrations/test/deploy, golden skip vì chưa có ca; `verify-ui` pass ở cả năm cỡ.

## Phiếu 021 (2027-01-01)
- Thêm thao tác xóa từng đợt Active/Replaced từ Recent imports, có xác nhận tên file/ngày giao/giờ nhập, CSRF, đăng nhập, giới hạn theo chủ sở hữu và cập nhật qua HTMX; dùng chung hàm xóa với Delete all imports.
- Xóa Active không kích hoạt lại Replaced (D-025); trường hợp tab khác đã xóa thì trả 404 kèm `HX-Refresh`. Thêm test transaction rollback và giữ nguyên draft.
- Sửa tên module test trong phiếu từ `documents/tests_views_import.py` sang `documents/tests_recent_imports.py`; phần kiểm thử đang ở module Recent imports này.
- `npm run assets:build` và `.\check.ps1` qua; golden skip vì chưa có ca. `verify-ui` qua tại 911/1093/1366/1536/1920 px.
- Bản tinh chỉnh: liên kết bảng kê là nút icon file-text có title/aria-label, xóa vẫn thẳng cột; cột thao tác vừa hai nút, chỗ rộng hơn chuyển cho File với ellipsis và title đầy đủ.
- Ảnh tiếng Anh và tiếng Việt ở 1093 px lưu lần lượt tại `docs/screenshots/create-statement/1093-021-delete-single-import-en.png` và `docs/screenshots/create-statement/1093-021-delete-single-import-vi.png`; xác nhận hai tên file cùng tiền tố nhưng hậu tố khác nhau còn phân biệt được trên ảnh.

## Phiên 2026-12-31 (bổ sung phiếu 019: dấu check của select)
- Thêm `order: 1` vào `.select option::checkmark`; chữ option căn trái, dấu check nằm cuối dòng.
- Build asset qua. Chromium mở batch picker thật, `:open` là true và computed `order` là `1`; đã chụp và mở xem ảnh `docs/screenshots/statement/019-select-option-checkmark-open.png`. Lựa chọn đang dùng có checkmark sát mép phải sau tên file.
- `verify-ui` qua ở 911/1093/1366/1536/1920px; `.\check.ps1` qua toàn bộ, golden skip vì chưa có ca.

## Phiên 2026-12-31 (phiếu 019, sửa hình học Statement)
- Bỏ utility `block` khỏi select và dùng component `field-label` cho nhãn bộ lọc. Bổ sung audit display utility trên `.btn`, `.select`, `.checkbox` (kể cả utility có breakpoint); `hidden` được phép. Quét toàn bộ template không còn vi phạm.
- Tách phép đo căn hàng khỏi `verify-ui`; test hình học kiểm tra chiều cao/đỉnh control và vị trí picker. Chromium đo trang thật có batch với tên tệp dài 125 ký tự tại 911/1093/1366/1536/1920 px: date/sort/batch/Export all đều 40 px và cùng đỉnh, nhãn cùng đỉnh, picker cùng dòng/canh phải. Sau HTMX đổi sort vẫn đạt.
- Đưa nút `Export this sheet` cạnh tên sheet trong kết quả để nhóm xuất không làm nút xuất chính lệch hàng; giữ nguyên URL và hành vi. Đây là điều chỉnh bố cục ngoài danh sách file dự kiến của phiếu, cần thiết để đạt phép đo.
- Đã mở và kiểm ảnh `docs/screenshots/statement/019-select-layout-1093-final.png`: bốn control cùng hàng, tên dài cắt gọn, mũi tên ở bên phải cùng dòng, bảng có dữ liệu và không tràn ngang.
- `npm run assets:build` và `.\check.ps1` qua; golden được skip vì chưa có ca. `verify-ui` qua ở 911/1093/1366/1536/1920 px; không có mục chờ xác nhận. Đã commit cục bộ trên `agent/Kilosection`, không push.

## Phiên 2026-12-31 (đo hình học form, phiếu 020)
- `verify-ui` đo control cùng hàng, chiều cao/vị trí nhãn, picker icon qua CDP và vùng chữ chọn; thêm fixture bắt lỗi form lệch cùng ca long-value hợp lệ. Test component chặn `.block` trên `.select`.
- Hàng lọc Statement dùng `.field-label` lấy cỡ chữ từ token. Select đợt nhập có `selectedcontent` với ellipsis và title đầy đủ; `name`, `value`, form submit và HTMX giữ nguyên.
- Đo Chromium tại 1093 px với tên file thử 150 ký tự: date/sort/batch/nút xuất đều cao 40 px, cùng top; nhãn cùng top; icon cách mép phải 13 px và chữ chọn cách icon 6.5 px. Sau HTMX đổi sort vẫn đạt. Có/không có batch đều qua tại 911/1093/1366/1536/1920 px.
- Ảnh 1093 px có batch dài: `docs/screenshots/statement/1093-geometry-019-batch-confirm.png`. `npm run assets:build`, `.\check.ps1` và `verify-ui` đều qua.
- Lệch bản nháp `docs/tasks/019-select-layout.md`: bản nháp bảo dừng khi tên dài làm select vượt 40 px; theo yêu cầu UI mới đã sửa riêng select batch để không đẩy icon khỏi ô. Không đổi nghiệp vụ, không quét typography các form khác, không commit/push.

## Phiên 2026-12-31 (phiếu 018)
- Áp `.btn`/biến thể, `.field`, `.select`, `.checkbox` và partial Lucide vào các trang Login, Create Statement, Print PO, Statement; giữ nguyên name/id/data/hx và hành vi nghiệp vụ. "Find PO and BB" đổi sang nút phụ khi đã có kết quả; nút đăng nhập về 40 px.
- Chuyển SVG viết thẳng sang partial Lucide, giữ nguyên bốn SVG cờ ngôn ngữ; logo vẫn là ảnh. Bổ sung test quét component và SVG trên toàn bộ template; cập nhật hướng dẫn `AGENTS.md` và `docs/design-system.md`. Không thêm quyết định nghiệp vụ.
- `npm run assets:build` và `.\check.ps1` qua; golden được skip vì chưa có ca. `verify-ui` qua ở 911/1093/1366/1536/1920/390 px cho Login, Create Statement, Print PO và Statement. Ảnh 1093 px lưu với hậu tố `components-018` để không ghi đè ảnh có sẵn.
- Trên `agent/Kilosection`, thay đổi của 016 (bổ sung icon), 017 và 018 đã commit cục bộ thành các phần triển khai và test/tài liệu; không push theo quy tắc dự án. Các thay đổi ngoài phạm vi được giữ nguyên.

## Phiên 2026-12-31 (bổ sung icon, phiếu 016)
- Thêm partial Lucide cho `circle-check`, `triangle-alert`, `circle-x` và `loader-circle` từ `lucide-static@1.98.0`, kèm LICENSE; các SVG giữ `stroke="currentColor"`, `stroke-width="2"`, `aria-hidden="true"` và nhận class tùy chỉnh với mặc định `size-4`. Không thêm dependency.
- Dùng icon trong trạng thái field/select và nút đang xử lý trên trang mẫu; thay spinner giả bằng loader icon có hỗ trợ reduced motion. Hành vi của phiếu 017 không đổi.
- `npm run assets:build`, `core.tests_components` và `.\check.ps1` qua; golden được skip vì chưa có ca. Không chạy verify-ui theo yêu cầu.
- Phần icon bổ sung đã commit cục bộ cùng đợt chuẩn hóa UI; không push.

## Phiên 2026-12-31 (phiếu 017)
- Thêm `.select` cho ô chọn thật. Nâng cấp picker chỉ trong `@supports (appearance: base-select)`; fallback giữ giao diện `.field`. Tùy chỉnh menu ngôn ngữ để dòng hover/focus cùng kiểu, không đổi JS.
- Thêm trạng thái và danh sách dài/tên dài vào trang mẫu; gắn `.select` cho chọn file PO, sắp xếp và đợt nhập mà không đổi thuộc tính form/HTMX.
- `npm run assets:build` và `.\check.ps1` qua; golden được skip vì chưa có ca. Chromium 161 kiểm tra mở chuột/bàn phím, Esc, chọn và gửi `sort=desc`; danh sách dài cuộn và tên dài không gây cuộn ngang ở 390 px. Không chạy verify-ui theo yêu cầu.
- Phiếu 017 đã commit cục bộ cùng đợt chuẩn hóa UI; không push.

## Phiên 2026-12-31 (phiếu 016)
- Thêm `.btn`, `.btn-sm`, các biến thể primary/secondary/danger; hoàn thiện trạng thái `.field` và checkbox theo token.
- Thêm trang mẫu `/dev/components/`, chỉ có route khi `DEBUG`, yêu cầu đăng nhập; test kiểm tra 404 khi tắt DEBUG, đăng nhập và trạng thái/accessibility của component.
- `npm run assets:build` và `.\check.ps1` qua; golden được skip vì chưa có ca. Không chạy verify-ui theo yêu cầu.
- Đã commit cục bộ `f4de8a0` trên `agent/Kilosection`; không push.

## Phiên 2026-12-31 (cập nhật README)
- Cập nhật `README.md` theo phạm vi Seshatflow hiện tại: import file đã sơ lý, xử lý PO/BB, in PO, bảng kê, checklist thủ công, đăng nhập, ngôn ngữ/theme và phân tuyến HCM/MK còn thủ công.
- Cập nhật hướng dẫn cài đặt, kiểm tra và danh sách tài liệu liên quan. Chỉ thay đổi tài liệu, không đổi hành vi ứng dụng.

## Phiên 2026-12-31 (chuẩn hóa field)
- Đã chuẩn hóa ô nhập/chọn bằng `.field` và input file bằng `.field-file`; cập nhật công thức trong `docs/design-system.md`.
- Giữ checkbox, radio và hidden input ngoài phạm vi; không đổi thuộc tính field, HTMX hoặc JavaScript.
- `npm run assets:build` qua; `.venv\Scripts\python.exe manage.py test documents` qua (195 tests). Không chạy verify-ui theo yêu cầu phiên.

## Phiên 2026-12-31 (bổ sung bản dịch)
- Thêm sáu msgid tiếng Anh đúng theo template vào `locale/vi/LC_MESSAGES/django.po`; Babel cài trong `.venv`, không thêm vào `requirements.txt`; catalog biên dịch sang `.mo`.
- `python manage.py test documents` qua (195 tests). Sáu giá trị dịch đã đối chiếu trực tiếp với catalog đã biên dịch.
- Mở trang Nhập, In chứng từ và Bảng kê bằng tiếng Việt trên test database tạm biệt lập; database tạm đã được xóa.
- Còn tiếng Anh thấy được: `Collapse sidebar`; từ `workbook` ở trang Nhập; `local` trong nhãn tìm BB ở trang In chứng từ. `Seshatflow`, `PO`, `BB` và `.xlsx` là tên/viết tắt/đuôi tệp. Hàng `BB file` và `Warning` không hiện ở trạng thái chưa có kết quả.

## Phiên 2026-12-31 (partial chọn tệp)
- Thay `.field-file` bằng partial `documents/partials/file_picker.html`, cùng CSS và JS delegate; input giữ nguyên `id`, `name`, `accept` và form/HTMX attributes.
- Babel biên dịch nhãn mới; asset build và `python manage.py test documents` qua (195 tests).
- Trang Nhập hiển thị được nút/empty label tiếng Việt. Kiểm tra thực tế chọn tệp và gửi form bị chặn: browser tool từ chối tệp tổng hợp vì nằm ngoài allowed roots; không tìm cách lách. Task `015` còn blocked đến khi có thể thử thao tác đó.

## Verify UI `.field-file` (2026-12-31)
- Trang Nhập và In chứng từ đều `UI OK` tại 911, 1093, 1366, 1536 và 1920 px.
- Ảnh 1093 px lưu với hậu tố `field-file`, không ghi đè ảnh chuẩn đang có.

## Trạng thái app
- Import, bảng kê, Print PO và lựa chọn ngôn ngữ/theme đã có trong UI.
- English mặc định; Vietnamese qua gettext. Ngày/số, parser và nội dung Excel giữ nguyên giữa locale.
- Theme mặc định System; Light/Dark/System lưu ở trình duyệt và áp dụng trước CSS.

## Việc đang làm dở
- Phần bảng kê trước đó đã commit `24670fa` trên `agent/statement-delivery-date`.
- Web statement: cột Truck giữ một dòng; cột khách hàng cắt một dòng bằng dấu ba chấm và title giữ tên đầy đủ. Excel không đổi.
- Statement export date: nguồn sheet có thể đã mang tên ngày cũ (`27.12`, `28.12MK`), nên chỉ map tên có HCM/MK là chưa đủ. Tên dạng ngày giờ được dựng lại từ `statement_date`, giữ hậu tố MK. Batch thật 61 ngày 28/12 đã kiểm trên trang local: nhãn `28.12` và `28.12MK`, tiêu đề cả hai sheet `NGÀY: 28/12/2026`. Test regression dùng đúng tên nguồn này pass. Đã bỏ tiến trình server cũ trùng port; tiến trình local mới đang chạy.
- Theme control là nút pill hai icon; language control là menu cờ SVG có tick. Phiếu 012 đổi palette Light/Dark/System sang Lapis và Giấy cói; chi tiết token ở `docs/design-system.md`.
- Phiếu 012 đã commit cục bộ `d21ff4c` trên `agent/Kilosection`.
- Phiếu 013 hoàn tất: Be Vietnam Pro cho UI, Lora 600 cho tiêu đề lớn, Inter cho số/mã; font WOFF2 và license được copy vào static khi chạy `npm run assets:build`. Body/bảng 13/14 px và H1 24/28 px theo ngưỡng 2200 px CSS. Hai commit cục bộ tách font trước, cột số/mã sau.
- Bộ nhận diện Seshatflow đã được nối vào favicon, header, sidebar mở rộng/thu gọn, login và trang Print PO. Logo theo `data-theme` và `prefers-color-scheme`; app hiện không có web manifest hay loading screen riêng.
- `.\check.ps1` qua toàn bộ bước; golden được skip vì chưa có ca. Verify UI qua 4 màn ở 911/1093/1366/1536/1920/2560 px; font chỉ tải nội bộ, tiếng Việt hiển thị được, `1111111111` và `8888888888` rộng bằng nhau. Ảnh 1093 px phiếu 012 ở `docs/screenshots/theme-lapis-012/`; ảnh phiếu 013 ở từng thư mục màn hình với tên `typography-013-1093.png`.
- Server local tại `http://127.0.0.1:8000/` không chạy khi kiểm tra trong phiên này.

## Bước tiếp theo
1. Chủ dự án xem thay đổi chưa commit trên `agent/Kilosection`.

## Phần đã làm (phiếu 011 - In chứng từ, 2026-12-29)
- Trang In chứng từ giữ URL cũ `/documents/shipment/print-po/`, thêm ô nhập folder BB, nút "Quét lại BB", bảng gộp PO + BB (cột STT, sheet, Delivery, khách, Street, số PO, PO, BB), Delivery là link e-invoice mở tab mới và copy số, BB hiện tên file/thiếu/trùng/liệt kê file không đọc được, thanh tóm tắt (red/found/needs selection/manual/BB files/pages).
- Nút ngôn ngữ và sáng/tối đã bỏ khỏi dải trên cùng (`data-interface-header`) và nằm cùng hàng với tiêu đề "Print Documents", canh phải thẳng mép khung nội dung, chỉ trên trang In chứng từ; dùng lại component `partials/interface_preferences.html`, không chép bản thứ hai. Các trang khác giữ nguyên.
- Quy tắc PO: AEON dò nội dung từng trang (chỉ lấy trang khớp + cảnh báo); khách khác dò tên file rồi mới dò nội dung; toàn bộ cụm số, bỏ số 0 đầu, so trọn cụm, không khớp một phần; Vin giữ nguyên; Vin/JMart/Pizza 4P's/San Hà không thấy → "Xin sale"; khác → "Xử lý tay"; Mega → "PGH"; dòng chỉ vàng không dò PO, không vào PDF PO ghép.
- Dùng chung module đọc text PDF có cache theo (đường dẫn, thời điểm sửa file) tại documents/services/pdf_text.py.
- i18n: thêm msgid vào locale/vi/LC_MESSAGES/django.po; `.mo` giữ bản cũ (cần `msgfmt`/`manage.py compilemessages` khi cập nhật catalog, `msgfmt` không có trong PATH máy này).
- Test: 194 tests OK (documents). Lint/format pass. `npm run assets:build` pass. verify-ui qua ở 1366, 1920, 1093 (layout không lỗi; chỉ color-contrast chung base template/môi trường, không do trang này). Ảnh 1093px tại docs/screenshots/print-po/1093.png.
- Trạng thái xử lý: icon xoay (animate-spin SVG, 16px) nằm bên trái chữ trong hai nút "Tìm PO và BB" và "Quét lại BB folder" khi request đang chạy (hx-indicator), kèm dòng "Đang đọc PDF, lần đầu có thể lâu…"; hai nút bị khóa (hx-disabled-elt) trong khi chạy và mở khóa khi xong/lỗi. Request lỗi hoặc mất kết nối hiện thông báo cảnh báo (qua sự kiện htmx `htmx:requestFailed` / `htmx:responseError`).

## Đang chờ chủ dự án
- Phiếu 012 dùng mặc định theo bảng token cho viền, chữ phụ, hover và primary-light; không có mục nghiệp vụ hoặc bố cục cần xác nhận.
- Phiếu 013 dùng mặc định Inter cho số/mã và ngưỡng 2200 px CSS; không có mục nghiệp vụ hoặc bố cục cần xác nhận.

## Phiên 2026-12-31 (nhánh agent/Kilosection)
- Folder PO/BB không hợp lệ hiện lỗi ngắn trên trang In chứng từ thay vì nuốt `ValueError`.
- JavaScript HTMX dùng `htmx:sendError` và `htmx:timeout` cho lỗi kết nối.
- D-022 bỏ cảnh báo PDF đọc lỗi và danh sách `.zip` khỏi trang In chứng từ.
- Spec cỡ kiểm UI §8 chuyển sang 911/1093/1366/1536/1920 px.
## Lưu ý kỹ thuật
- `msgfmt` không có trong PATH máy này. Catalog `.po` đã biên dịch thành `.mo` để Django chạy được; `manage.py compilemessages` cần GNU gettext khi cập nhật catalog.

## Công việc chưa làm (từ APPLY.md, đã xóa)

- Script ẩn danh file Excel.
- Nhật ký mỗi lần chạy của app (D-008) và việc app đọc `rules/customers.yml`: cần phiếu riêng sau khi có file quy tắc.
- Cấu hình chặn đọc file ở Codex và Antigravity.
- `static/css/app.css` là file build bị ignore; không commit.
