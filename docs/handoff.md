# Bàn giao phiên

## Cập nhật lần cuối
2026-12-31.

## Trạng thái app
- Import, bảng kê, Print PO và lựa chọn ngôn ngữ/theme đã có trong UI.
- English mặc định; Vietnamese qua gettext. Ngày/số, parser và nội dung Excel giữ nguyên giữa locale.
- Theme mặc định System; Light/Dark/System lưu ở trình duyệt và áp dụng trước CSS.

## Việc đang làm dở
- Phần bảng kê trước đó đã commit `24670fa` trên `agent/statement-delivery-date`.
- Web statement: cột Truck giữ một dòng; cột khách hàng cắt một dòng bằng dấu ba chấm và title giữ tên đầy đủ. Excel không đổi.
- Statement export date: nguồn sheet có thể đã mang tên ngày cũ (`27.12`, `28.12MK`), nên chỉ map tên có HCM/MK là chưa đủ. Tên dạng ngày giờ được dựng lại từ `statement_date`, giữ hậu tố MK. Batch thật 61 ngày 28/12 đã kiểm trên trang local: nhãn `28.12` và `28.12MK`, tiêu đề cả hai sheet `NGÀY: 28/12/2026`. Test regression dùng đúng tên nguồn này pass. Đã bỏ tiến trình server cũ trùng port; tiến trình local mới đang chạy.
- i18n/theme đang ở nhánh này đã merge vào main qua PR #3 ngày 27/12. Các mục còn lại (test VerifyUiBrowserTests treo, chờ chủ dự án xem UI) giữ nguyên.. Theme control là nút pill hai icon; language control là menu cờ SVG có tick. Dark/System dùng palette trung tính: trang `#17181B`, sidebar/header `#1D1F23`, card/bảng `#23262B`, control/hover `#2C3037`, viền `#363A42`, chữ `#E8E9EC` / `#A2A7B0`; Light không đổi.
- Bộ nhận diện Docs Hub đã được nối vào favicon, header, sidebar mở rộng/thu gọn, login và trang Print PO. Logo theo `data-theme` và `prefers-color-scheme`; app hiện không có web manifest hay loading screen riêng.
- 165 test không phụ thuộc trình duyệt pass; test preferences mới pass 6/6. CSS build (`npm run assets:build`) pass. `VerifyUiBrowserTests.test_clean_fixture_passes_without_issues` treo khi khởi chạy Chromium.
- Server local đang chạy tại `http://127.0.0.1:8000/` để chủ dự án xem UI.

## Bước tiếp theo
1. `.\check.ps1` đã qua (lint, format, check, makemigrations, test 194 OK). Test trình duyệt `VerifyUiBrowserTests` treo do Chromium, lỗi cũ ngoài phạm vi phiếu này.
2. verify-ui đã qua ở 1366/1920/1093; ảnh 1093px chụp tại docs/screenshots/print-po/1093.png.
3. Chủ dự án xem In chứng từ, rồi báo điểm cần chỉnh.
4. Khi hoàn tất, cập nhật trạng thái phiếu 011 và handoff.

## Phần đã làm (phiếu 011 - In chứng từ, 2026-12-29)
- Trang In chứng từ giữ URL cũ `/documents/shipment/print-po/`, thêm ô nhập folder BB, nút "Quét lại BB", bảng gộp PO + BB (cột STT, sheet, Delivery, khách, Street, số PO, PO, BB), Delivery là link e-invoice mở tab mới và copy số, BB hiện tên file/thiếu/trùng/liệt kê file không đọc được, thanh tóm tắt (red/found/needs selection/manual/BB files/pages).
- Nút ngôn ngữ và sáng/tối đã bỏ khỏi dải trên cùng (`data-interface-header`) và nằm cùng hàng với tiêu đề "Print Documents", canh phải thẳng mép khung nội dung, chỉ trên trang In chứng từ; dùng lại component `partials/interface_preferences.html`, không chép bản thứ hai. Các trang khác giữ nguyên.
- Quy tắc PO: AEON dò nội dung từng trang (chỉ lấy trang khớp + cảnh báo); khách khác dò tên file rồi mới dò nội dung; toàn bộ cụm số, bỏ số 0 đầu, so trọn cụm, không khớp một phần; Vin giữ nguyên; Vin/JMart/Pizza 4P's/San Hà không thấy → "Xin sale"; khác → "Xử lý tay"; Mega → "PGH"; dòng chỉ vàng không dò PO, không vào PDF PO ghép.
- Dùng chung module đọc text PDF có cache theo (đường dẫn, thời điểm sửa file) tại documents/services/pdf_text.py.
- i18n: thêm msgid vào locale/vi/LC_MESSAGES/django.po; `.mo` giữ bản cũ (cần `msgfmt`/`manage.py compilemessages` khi cập nhật catalog, `msgfmt` không có trong PATH máy này).
- Test: 194 tests OK (documents). Lint/format pass. `npm run assets:build` pass. verify-ui qua ở 1366, 1920, 1093 (layout không lỗi; chỉ color-contrast chung base template/môi trường, không do trang này). Ảnh 1093px tại docs/screenshots/print-po/1093.png.
- Trạng thái xử lý: icon xoay (animate-spin SVG, 16px) nằm bên trái chữ trong hai nút "Tìm PO và BB" và "Quét lại BB folder" khi request đang chạy (hx-indicator), kèm dòng "Đang đọc PDF, lần đầu có thể lâu…"; hai nút bị khóa (hx-disabled-elt) trong khi chạy và mở khóa khi xong/lỗi. Request lỗi hoặc mất kết nối hiện thông báo cảnh báo (qua sự kiện htmx `htmx:requestFailed` / `htmx:responseError`).

## Đang chờ chủ dự án
- Không có câu hỏi nghiệp vụ; chưa dùng mặc định chờ xác nhận.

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
