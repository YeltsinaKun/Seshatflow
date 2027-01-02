# Nhật ký quyết định

Thêm mục mới ở cuối. Mỗi mục: mã, ngày, quyết định, lý do. Agent đọc file này trước khi đảo một hướng đã chốt. Đổi quyết định thì thêm mục mới nói rõ thay mục nào, không xóa mục cũ.

## D-001 (2026-12-21) Tách Docs Hub khỏi TMS
Đổi tên repo thành `docs-hub`, chuyển sang private. `docs/deferred/` và `docs/prototype/` chuyển sang nhánh `archive/tms`.
Lý do: Docs Hub giờ là một tool riêng cho nhân viên chứng từ, TMS cũ là dự án khác. Repo public chỉ để Claude đọc, mà kết nối GitHub của Claude chạy bằng tài khoản chủ dự án nên không cần public.

## D-002 (2026-12-21) Người dùng và nơi chạy
Tool dùng cho nhân viên chứng từ, chạy local trên máy Windows. Hiện chỉ chủ dự án dùng. Không cần server, phân quyền hay deploy.

## D-003 (2026-12-21) File quy tắc khách là dữ liệu, không phải code
File quy tắc là luật khi dùng. Claude đọc file trong chat (`skills/rules-sync.md`) và trả `rules/customers.yml` kèm bản tóm tắt. Chủ dự án duyệt rồi mới commit. App chỉ đọc YAML đã duyệt, không gọi AI lúc xử lý chứng từ.
Lý do: bảng alias viết cứng trong code buộc phải sửa code mỗi lần đổi khách. Để agent sửa logic mỗi lần quy tắc đổi là nguồn lệch giữa spec và code.

## D-004 (2026-12-21) Đáp án golden do người làm
Golden test dùng cặp (file đơn thô, bản chủ dự án đã tô và lập bảng kê bằng tay), đã ẩn danh. Agent không bao giờ sửa file đáp án.
Lý do: nếu agent sinh đáp án từ chính đầu ra của app thì test chỉ xác nhận app đang làm đúng cái nó đang làm, kể cả khi sai.

## D-005 (2026-12-21) Phân vai Claude và coder
Claude đọc repo, dựng logic, viết phiếu việc `docs/tasks/`. Codex và Antigravity viết code theo phiếu. Prompt cho coder chỉ là một dòng trỏ tới phiếu.

## D-006 (2026-12-21) Git
Agent commit cục bộ trên nhánh `agent/<tên-việc>`, không push. Chủ dự án xem diff rồi tự push và merge.

## D-007 (2026-12-21) Giao diện tự thích ứng, kiểm nhiều cỡ bằng script
Chủ dự án dùng màn 1366 với scaling 125% (1093 px CSS), nhưng người dùng khác có thể dùng cỡ và scaling khác. Vì vậy giao diện phải tự cân chỉnh theo chiều rộng, không làm riêng cho một cỡ. Script `verify_ui` kiểm các chiều rộng CSS 911 (1366 ở 150%), 1093 (1366 ở 125%), 1366, 1536 (1920 ở 125%) và 1920: không cuộn ngang, không chữ tràn, và ở mọi cỡ vẫn còn cách đi tới các mục điều hướng. Chỉ chụp một ảnh ở 1093 px. Bỏ yêu cầu chụp ba ảnh mỗi màn và bỏ cỡ 390 px bắt buộc.
Lý do: kiểm bằng script ở nhiều cỡ gần như không tốn token, còn xem ảnh thì tốn. Thay cho bản D-007 trước đó chỉ kiểm một cỡ.

## D-008 (2026-12-21) Quan sát
App ghi nhật ký mỗi lần chạy (file, giờ, phiên bản quy tắc, số liệu tóm tắt). Chưa làm nút "Báo sai" vì mới có một người dùng.

## D-009 (2026-12-21) Mã quy tắc
Quy tắc nghiệp vụ có thể gắn mã trong spec và tên test để dễ lần ra, nhưng chưa có script ép buộc. Trạng thái: mặc định.

## D-010 (2026-12-21) Sidebar dùng màu cam
Mục đang mở và hover của sidebar dùng màu cam `primary` (`bg-primary-light text-primary font-medium`), đúng như code hiện tại. `ui-spec.md` ghi màu xanh là sai và phải sửa theo code (xem `APPLY.md`).

## D-011 (2026-12-21) Bản đầu của rules/customers.yml
Sinh từ sheet "ĐH CẦN PO" của file quy tắc: 45 khách (48 dòng, BHX, Mega và OSIFOOD mỗi tên xuất hiện hai dòng nên đã gộp), 19 alias. Sheet `SĐT SALE` và `POSM` không dùng. Hai alias `VINMART-GS` và `GOLDEN GATE` lấy từ `documents-po-bb-spec.md` §3 và đánh dấu `alias_from_spec`. Còn ba chỗ chờ quyết định, ghi trong `handoff.md`: Mega, SATRA CỦ CHI, và các tên trong đơn không khớp chính xác tên trong file. Mục "Mega" mâu thuẫn giữa file quy tắc (ghi chú cuối sheet: tô đỏ như PO) và spec §5 (không tô); theo thứ tự nguồn sự thật thì dừng và hỏi, không tự chọn.

## D-012 (2026-12-21) Mega tô chữ đỏ như PO
Theo ghi chú cuối sheet quy tắc: đơn Mega 3 PGH vẫn tô đỏ như PO. File quy tắc thắng spec (D-003), nên `documents-po-bb-spec.md` §5 và §8 phải sửa theo. Trong YAML: `po: false`, `bb: false`, `color_as: "po"`.

## D-013 (2026-12-21) SATRA CỦ CHI và Vinmart lớn nhỏ
Sáu mục trong dòng SATRA CỦ CHI của file quy tắc là **địa chỉ**, không phải tên khách (sửa lại cách hiểu trước đó). Một Satra là Satra lớn khi tên là Satra và cột Street chứa một trong các địa chỉ đó; Satra lớn cần chứng từ mang đi khác Satra nhỏ. Cả hai đều chỉ có PO nên màu tô giống nhau, vì vậy bản đầu của tool chưa dùng điều kiện địa chỉ. Trong YAML dòng này là `variants` của khách SATRA.
Vinmart lớn hay nhỏ thì cách tìm BB và PO giống nhau, chỉ khác chứng từ mang đi; cả hai dòng đều PO+BB. Tên trong đơn trùng tên chính của một khách thì dùng cùng bộ chứng từ mang đi của khách đó.

## D-014 (2026-12-22) Khớp tên theo từ, alias dài nhất thắng
Tên trong đơn (cột `Name ship`) là thương hiệu cộng chi nhánh hoặc trung tâm thương mại (HACHIBAN AEON, BIG C AN LẠC, SG SATRA-PHAM HUNG), nên khớp chính xác ở `documents-po-bb-spec.md` §3 sẽ trượt gần hết. Thay bằng: chuẩn hóa (bỏ dấu, viết hoa, dấu câu thành khoảng trắng), tên chứa trọn một alias theo từ, nhiều khách khớp thì lấy alias dài nhất. Lý do vẫn giữ được ý của spec: tên chứa `SATRA CỦ CHI` không bị gán nhầm sang `SATRA`.
Ngoại lệ do chủ dự án chốt: tên có chữ `SATRA` là Satra, kể cả dính liền như `SATRAFOODS` (`match: substring`). `CGV AEON TAN PHU` không tính là AEON vì CGV chỉ là cửa hàng trong AEON (`exclude_if_contains`). Tên trong cùng dòng quy tắc (ví dụ BÔNG SEN và VINMART) tô giống nhau. Chuỗi 40 tên thử (tên thật chủ dự án gửi và tên mẫu trong spec) đều ra đúng.

## D-015 (2026-12-22) Ngày giao theo giờ Saigon, tên dùng đúng ngày giao
Ngày mặc định khi mở Import tính theo giờ `Asia/Ho_Chi_Minh`: trước 12:00 là ngày lịch hiện tại, từ 12:00 trở đi là ngày kế tiếp. Người dùng vẫn được sửa tay. Sau khi lưu, `statement_date` là ngày giao duy nhất cho web, ô NGÀY, tên sheet và tên file; không cộng ngày thêm khi export. Thay quy tắc ngày đặt tên trong `documents-statement-spec.md` §Ngày.
Lý do: các đơn nhập tối trước ngày giao và sau nửa đêm cùng buổi sáng cần cùng `statement_date`; cộng thêm ngày ở export khiến tên HCM/MK dễ lệch.

## D-016 (2026-12-29) Trang In chứng từ gộp PO + BB (phiếu 011)
Giữ URL cũ `/documents/shipment/print-po/`. Thêm ô nhập folder BB và nút "Quét lại BB". Bảng hiển thị gộp PO và BB theo từng Delivery (cột STT, sheet, Delivery, khách, Street, số PO, PO, BB) với thanh tóm tắt. Delivery là link e-invoice `https://einvoice.coca-cola.com.vn/tra-cuu-hoa-don/#delivery=<số>`, mở tab mới và copy số. BB hiển thị tên file, thiếu để trống, trùng cảnh báo, liệt kê file không đọc được. Chỉ xuất PDF ghép PO (không xuất PDF ghép BB), không đổi schema, không thêm thư viện, không đụng extension hay captcha. Bỏ số 0 đầu và so trọn cụm số chỉ áp dụng khi tìm trong nội dung PDF, không đổi cách dò tên file. File không có Delivery đỏ hoặc vàng thì từ chối. Giữ chức năng tải PDF PO ghép và chọn khi nhiều ứng viên.
Quy tắc PO: AEON dò nội dung từng trang (chỉ lấy trang khớp + cảnh báo); khách khác dò tên file rồi mới dò nội dung; toàn bộ cụm số, bỏ số 0 đầu, so trọn cụm, không khớp một phần; Vin giữ nguyên; Vin/JMart/Pizza 4P's/San Hà không thấy → "Xin sale"; khác → "Xử lý tay"; Mega → "PGH"; dòng chỉ vàng không dò PO, không vào PDF PO ghép. Dùng chung module đọc text PDF có cache theo (đường dẫn, thời điểm sửa file) tại documents/services/pdf_text.py.

## D-017 (2026-12-30) Đọc Delivery từ mọi sheet visible (phiếu 011)
`read_colored_deliveries` không lọc theo tên sheet HCM/MK nữa. Đọc mọi sheet đang hiện (`sheet_state == "visible"`) có cột Delivery ở dòng 1, theo thứ tự sheet trong file, deduplicate mã Delivery. Tên sheet có thể bất kỳ (ví dụ "29.12", "29.12MK"). Không sheet nào có cột Delivery → báo "Không tìm thấy cột Delivery". Có cột Delivery nhưng không ô nào tô màu đỏ/vàng → báo "File chưa tô màu". Thay cho quy tắc trước chỉ đọc sheet HCM và MK.

## D-018 (2026-12-30) Nút gạt "Đã có BB? Tìm local" mặc định TẮT (phiếu 011)
Thêm checkbox "Đã có BB? Tìm local" trên trang In chứng từ, mặc định tắt, nhớ lựa chọn vào session. Tắt: ẩn ô nhập folder BB, không đọc PDF BB, cột BB để trống ("—"), trạng thái hàng là "Chưa dò". Bật: hiện ô folder BB và quét BB như trước. Chỉ có một trong hai folder PO/BB thì dò phần đó. Thay cho quy tắc trước luôn đọc BB khi có folder BB.

## D-019 (2026-12-30) Bỏ luật ưu tiên cụm từ 7 số khi dò PO
Trong `documents-po-print-spec.md` §6, bỏ luật "ưu tiên ứng viên có cụm khớp dài từ 7 số". Nếu nhiều file cùng khớp khóa PO → status "Cần chọn", hiện danh sách để người dùng chọn.
Lý do: code `match_other_pdf_by_key` trong `documents/services/po_print.py` không có luật ưu tiên cụm từ 7 số, chỉ lấy cluster dài nhất; spec phải khớp code.

## D-020 (2026-12-30) Quản lý công việc bằng docs/tasks/, không dùng GitHub Issues
Công việc cho repo này quản lý bằng `docs/tasks/NNN-*.md`, theo `docs/skills/task-brief.md`. Không dùng GitHub Issues, không dùng nhãn triage. Xem `docs/agents/issue-tracker.md`.

## D-021 (2026-12-30) Nút giao diện trên hàng tiêu đề trang In chứng từ
Trang In chứng từ (`/documents/shipment/print-po/`) bỏ dải trên cùng `data-interface-header` (nút ngôn ngữ + sáng/tối) và đưa hai nút đó vào cùng hàng với tiêu đề "Print Documents", canh phải thẳng mép khung nội dung. Áp dụng qua block `page_interface_header` trong `templates/base.html`; trang print-po override block bằng rỗng và include `partials/interface_preferences.html` trong hàng tiêu đề. Các trang khác giữ nguyên. Không chép lại component nút. Menu ngôn ngữ (`absolute right-0`) mở sang trái, không bị che hay tràn màn hình.

## D-022 (2026-12-31) Gọn trang In chứng từ, không chiếm diện tích cho cảnh báo đọc file
Bỏ cảnh báo danh sách file PDF đọc lỗi và danh sách `.zip` khỏi trang In chứng từ. Thay phần "liệt kê file không đọc được" của D-016: PDF không đọc được hoặc trang đọc lỗi không tạo cảnh báo/danh sách riêng; phần kết quả và trạng thái dòng vẫn xử lý bình thường. `.zip` trong folder PO/BB bị bỏ qua, không liệt kê để giải nén trên trang.
Lý do: danh sách cảnh báo chiếm diện tích, làm giao diện dài và che khuất các thao tác chính.

## D-023 (2026-12-31) Theme Lapis và Giấy cói thay D-010
Light dùng nền giấy cói và primary Lapis; Dark và System tối dùng bảng màu Lapis tối đã chốt trong phiếu 012. Primary-light làm nền hover/mục đang chọn; focus dùng primary để giữ tương phản. Vàng kim chỉ dành cho viền trang trí mảnh và logo; màu trạng thái nghiệp vụ giữ nguyên. Chữ trên nút primary Dark dùng `#0F1420`.
Lý do: thay nhận diện cam cũ bằng bảng màu đã chốt, đồng thời giữ màu theo vai trò và bảo đảm tương phản cho thao tác.

## D-024 (2026-12-31) Typography tự host và cỡ chữ theo viewport
Be Vietnam Pro dùng cho UI; Lora 600 cho tiêu đề lớn; Inter chỉ cho ô số/mã có `tabular-nums`. Tự host các subset latin, latin-ext, vietnamese. Body/bảng dùng 13 px dưới 2200 px CSS và 14 px từ 2200 px; H1 lần lượt 24/28 px.
Lý do: hiển thị tiếng Việt ổn định, số thẳng hàng, không phụ thuộc CDN và thích ứng với độ rộng CSS.

## D-025 (2027-01-01) Xóa đợt Active không khôi phục đợt Replaced
Khi xóa một đợt Active, các đợt Replaced trước đó vẫn giữ trạng thái Replaced; không tự kích hoạt lại.
Lý do: lịch sử thay thế phản ánh trạng thái tại thời điểm nhập, và việc xóa không phải là thao tác hoàn tác.

## D-026 (2027-01-01) PDF PO có hai thứ tự
PDF PO có hai thứ tự: theo file đơn (mặc định) hoặc gom theo quận. Thứ tự quận được xác định từ file đơn, không đổi theo bộ lọc; quận chưa rõ đứng cuối.
Lý do: nhân viên có thể in theo luồng đơn hiện tại hoặc gom chứng từ theo tuyến quận.

## D-027 (2027-01-02) Lọc trạng thái và tìm kiếm chỉ đổi phần xem
Thẻ trạng thái và ô tìm trong bảng PO chỉ lọc các dòng đang xem; nội dung PDF, số lượng trên nút tải, thống kê và tên file chỉ chịu ảnh hưởng của bộ lọc District/Sheet.
Lý do: cho phép tra nhanh theo trạng thái hoặc mã mà không vô tình thay đổi chứng từ người dùng đang chuẩn bị in.

## D-028 (2027-01-03) Cột Quận luôn hiện khi gom quận
Bảng In chứng từ không ẩn cột District ở chế độ gom theo quận; vẫn giữ dòng tiêu đề quận đậm để phân nhóm.
Lý do: mỗi dòng cần có đủ thông tin quận, còn tiêu đề nhóm vẫn giúp nhận biết ranh giới nhóm.

## D-029 (2027-01-03) BB detail chỉ có Delivery
File BB không nhận ra bị bỏ qua trong bảng BB detail; `BBReport.rows` chỉ chứa Delivery cần BB.
Lý do: bảng chi tiết là danh sách Delivery cần đối chiếu, không phải danh sách file BB không đọc được.
