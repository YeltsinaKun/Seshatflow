# 020 — Đo hình học hàng ô nhập

Trạng thái: hoàn tất
Người viết: Copilot, ngày: 2026-12-31

## Mục tiêu
Đo và bảo đảm ô nhập, select, nhãn và mũi tên select thẳng hàng trên trình duyệt thật.

## Phạm vi
- Bổ sung kiểm tra geometry vào `verify-ui`: cặp control trên cùng hàng, nhãn, picker icon và vùng chữ chọn.
- Sửa hàng lọc Statement và trạng thái có đợt nhập dài; giữ nguyên dữ liệu submit và HTMX.
- Không quét hay đổi typography của form khác.

## Ngoài phạm vi
- Thay đổi nghiệp vụ, nội dung, hoặc bố cục ngoài hàng bộ lọc bảng kê.
- Quét và đổi typography của các form không thuộc hàng đang sửa.

## Quy tắc giao diện
- Dùng `.field`, `.select` và `.field-label`; không đặt cỡ chữ trực tiếp bằng `text-xs`/`text-sm` cho nhãn của hàng này.
- Các control trên cùng hàng cao bằng nhau; nhãn cùng hàng thẳng mép trên.
- Mũi tên select nằm cùng dòng, canh phải; chữ chọn không chồng lên mũi tên.
- Tên file nhập dài được cắt bằng ellipsis trong nút select, giữ nguyên option value.

## Ca kiểm
- Trình duyệt Chromium đo rect thật của `#statement-date`, `#statement-sort`,
  `#statement-batch`, nút xuất, nhãn và picker icon qua CDP:
  - chênh chiều cao và vị trí control cùng hàng tối đa 1 px;
  - chênh vị trí đầu nhãn tối đa 1 px;
  - icon nằm trong control, tâm dọc lệch tối đa 1 px, cách mép phải 4–16 px;
  - vùng chữ chọn không chồng lên icon.
- Fixture lỗi phải bị bắt khi select cao hơn input và picker icon xuống dòng; fixture
  tên file dài phải qua khi chữ được cắt đúng cách.
- Chạy `verify-ui` ở 911, 1093, 1366, 1536, 1920 px; ảnh 1093 px dùng hậu tố riêng, không ghi đè ảnh cũ.

## File dự kiến sửa
- `assets/css/input.css`
- `scripts/verify_ui.py`, `core/tests_verify_ui.py`, `core/tests_components.py`
- `documents/tests_statement.py`
- `docs/design-system.md`, `docs/handoff.md`
- `documents/templates/documents/statement.html`
- `documents/templates/documents/partials/statement_batch_select.html`
- `documents/templates/documents/partials/statement_table.html`

## Kết quả đo
- Trước: select đợt nhập với tên 150 ký tự cao 57 px, còn mũi tên bị đẩy khỏi control.
- Sau: date, sort, batch và nút xuất đều cao 40 px; nhãn cùng top; picker cách mép
  phải 13 px, chữ chọn kết thúc cách icon 6.5 px.
- Đo lại sau HTMX đổi sort vẫn đạt; kiểm tra Statement có/không có đợt nhập qua tại
  911, 1093, 1366, 1536 và 1920 px.
- `npm run assets:build` và `.\check.ps1` qua; screenshot dữ liệu dài là
  `docs/screenshots/statement/1093-geometry-019-batch-confirm.png`.

## Lệch phiếu 019-select-layout.md
- Phiếu nháp 019 yêu cầu dừng nếu tên file dài làm ô vượt 40 px và không sửa CSS select.
  Quy tắc UI mới yêu cầu không cho chữ chọn/mũi tên tràn nhau; vì vậy thêm slot
  `selectedcontent` có ellipsis, chỉ áp dụng cho select đợt nhập Statement.
- Không đổi nghiệp vụ, value, tên tệp lưu trữ hoặc thứ tự submit.

## Điều kiện xong
- `npm run assets:build`, `.\check.ps1` qua; geometry fixture bắt được lỗi và trang thật qua đo đạc.
- Cập nhật `docs/handoff.md`; không stage, commit hoặc push nếu chưa được duyệt.
