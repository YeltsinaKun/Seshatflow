# 025 — Sắp xếp lại trang In chứng từ

Trạng thái: xong
Người viết: Copilot, ngày: 2027-01-03
Nhánh: `agent/Kilosection`. Commit cục bộ, không push.

## Mục tiêu
Đưa bộ lọc, tùy chọn in, trạng thái và bảng In chứng từ vào một luồng gọn, rõ, thích ứng theo chiều rộng.

## Ngoài phạm vi
- Không đổi cách dò, ghép, sắp trang hoặc xuất PDF PO.
- Không đổi schema hay thêm thư viện.
- Không thay đổi các bộ lọc Quận/Sheet quyết định nội dung PDF.

## Quy tắc nghiệp vụ
- `documents-po-print-spec.md` §7: giữ nguyên thứ tự PDF và các tùy chọn trang.
- `documents-po-print-spec.md` §8 và D-027: Quận/Sheet lọc nội dung PDF; trạng thái và tìm kiếm chỉ lọc phần đang xem.
- `documents-bb-print-spec.md` §4-5: BB detail thể hiện các Delivery cần BB; file BB không nhận ra không phải một Delivery.

## Luồng người dùng
1. Nhập file đơn và folder PO/BB, chọn tìm; hàng kết quả hiển thị bộ lọc, tùy chọn in, tóm tắt và nút tải.
2. Lọc Quận/Sheet hoặc tìm Delivery, PO, tên đường; chọn tab trạng thái để chỉ đổi phần đang xem.
3. Chọn file PO nếu cần, rồi tải PDF; không đổi logic ghép PDF.
Số cú bấm tối đa cho việc chính: 3, không tính chọn tệp và nhập đường dẫn.

## Trạng thái giao diện bắt buộc
- Trống, đang xử lý, lỗi, thành công và dữ liệu dài: giữ hành vi hiện có, không để bố cục mới che nội dung hoặc thao tác.
- Nút tải không bị khóa chỉ vì không khớp PO; lỗi tải được báo rõ.
- Dòng BB detail chỉ dành cho Delivery, không tạo dòng riêng cho file BB không nhận ra.

## Ca kiểm
- Golden: không có ca liên quan.
- Test cần viết/cập nhật: bố cục HTML/partial; tìm theo Delivery, PO và Street; số dòng đang xem; cột Quận luôn hiện kể cả khi gom quận; nút tải vẫn dùng được khi không khớp PO; BBReport.rows không có dòng file BB không nhận ra.
- Chạy `npm run assets:build`, `.\check.ps1` và `verify-ui` ở 911/1093/1366/1536/1920 px; lưu và xem ảnh 1093 px.

## File dự kiến sửa
- `documents/templates/documents/partials/po_print_results.html` và các partial mới cho bộ lọc/tùy chọn, tab, bảng, BB detail.
- `static/js/print-documents.js`, `documents/po_print_views.py`, `documents/services/bb_print.py`.
- `static/js/po-print-results.js`.
- `documents/tests_po_print.py`, `documents/tests_bb_print.py`, `locale/vi/LC_MESSAGES/django.po`.
- `docs/documents-po-print-spec.md`, `docs/documents-bb-print-spec.md`, `docs/decisions.md`, `docs/handoff.md`.

## Chờ xác nhận (dùng mặc định)
- Không có quyết định nghiệp vụ mới cần xác nhận. Giữ mặc định hiện tại: thứ tự theo file đơn, in hai mặt bật, trang ngăn và trang đánh dấu thiếu PO tắt.

## Điều kiện xong
- `npm run assets:build` và `.\check.ps1` qua; golden qua nếu có.
- `verify-ui` qua tại năm chiều rộng trên, không cuộn ngang; ảnh 1093 px được lưu và kiểm tra.
- Cập nhật `docs/handoff.md`; ghi quyết định mới trong `docs/decisions.md`.
- Commit đúng các file của phiếu với thông điệp `feat(print-documents): redesign PO filter and table`; không push.
- Báo cáo: kết quả test, `git show --stat HEAD`, `git status --short`, ảnh 1093 px, mặc định đã dùng và chỗ lệch phiếu.

## Kết quả
- `npm run assets:build` và `.\check.ps1` qua; golden skip vì chưa có ca.
- `verify-ui` qua tại 911/1093/1366/1536/1920 px; ảnh trạng thái có dữ liệu ở 1093 px đã mở xem. Không có cuộn ngang ở trang hoặc bảng.
- Không có mục chờ xác nhận mới; giữ các mặc định đã nêu. Không lệch phạm vi phiếu.
- GNU `msgfmt` không có sẵn để chạy `compilemessages`; dùng Babel xác thực catalog `.po` (279 messages) thành công.

## Prompt cho coder
`Làm theo docs/tasks/025-print-po-layout.md. Đọc AGENTS.md trước.`
