# 024 — Chỉnh bảng Print Documents và tiện ích

Trạng thái: chờ làm
Người viết: Claude, ngày: 2027-01-02
Nhánh: `agent/Kilosection`, làm tiếp trên `81307c6`. Commit cục bộ, không push.

## Mục tiêu
Bảng gọn, không bị cắt ở 1093px, lọc và tải nhanh hơn.

## Lỗi phải sửa trước
Ảnh `1093-district-table-bb-on-022.png` và `...-bb-off-022.png`: cột Status bị khuất ở mép phải, District cắt còn "DISTRI…". Trang không cuộn ngang nhưng khung bảng (`overflow-x-auto`) thì cuộn.
Đo trên **khung bảng**: `wrapper.scrollWidth <= wrapper.clientWidth`, không chỉ đo trên trang.

## Thay đổi
1. **Bỏ cột PO.** Cột Status chứa nhãn trạng thái; bên dưới là ô chọn file (Cần chọn), lý do lỗi (Xử lý tay) và cảnh báo nếu có. Dòng Found: rê chuột hoặc focus vào nhãn thấy tên file và số trang.
2. **Ô PO gốc:** là nút, bấm thì copy cụm chữ số cuối cùng trong ô, hiện "Đã copy" khoảng 2 giây. Ô không có chữ số thì để chữ thường.
3. **Street:** cột hẹp, chữ nhỏ, cắt "…", rê chuột thấy đủ.
4. **Thẻ thống kê lọc theo trạng thái:** bấm Found, Needs selection, Manual review để lọc; bấm lại hoặc bấm Red deliveries để bỏ lọc.
5. **Ô tìm:** theo Delivery hoặc cụm số cuối của PO.
6. **Thanh dính đầu trang:** gồm bộ lọc, ô tìm và nút tải. Khung Xuất PDF không dính.
7. **Dòng tiêu đề quận** (chỉ khi "Gom theo quận"): tên quận và số Delivery đang hiện. Ở kiểu này ẩn cột District. Ở "Theo file đơn" giữ cột District, đủ rộng để đọc được tên quận thường gặp (ví dụ `BINH CHANH`).
8. **Chọn file một lần:** chọn ở một dòng thì các dòng có cùng danh sách file và chưa chọn được điền theo. Không ghi đè lựa chọn đã có.
9. **Đánh dấu quận đã tải:** sau khi tải PDF chứa toàn bộ Delivery in được của một quận, đánh dấu quận đó kèm giờ, ở bộ lọc District và dòng tiêu đề. Lưu trong `sessionStorage` theo folder PO (bọc try/catch).

## Quy tắc lọc
- Quận và Sheet quyết định nội dung PDF (như hiện tại).
- Thẻ trạng thái và ô tìm **chỉ đổi phần đang xem**, không đổi PDF, số trên nút, số thẻ hay tên file. Khi đang bật, hiện dòng "Đang xem X/Y Delivery; PDF vẫn gồm Y".
- Khi tải mà có dòng Cần chọn chưa chọn file đang bị ẩn do thẻ hoặc ô tìm: bỏ hai bộ lọc xem đó và báo lỗi như hiện tại.
- "Xóa lọc" xóa cả bốn.

## Ngoài phạm vi
Cách dò PO/BB, schema, thư viện mới, bảng BB detail, thứ tự trang PDF.

## Kiểm
- `.\check.ps1` qua; `verify-ui` qua ở 911/1093/1366/1536/1920px.
- Playwright: đo khung bảng ở năm cỡ, BB bật và tắt, cả tiếng Anh và tiếng Việt, có dòng `choose` tên file dài.
- Playwright: copy PO; lọc theo thẻ không đổi số trên nút; điền file theo nhóm; đánh dấu quận sau khi tải.
- Ảnh 1093px trong `docs/screenshots/print-documents/`: BB bật, BB tắt, gom theo quận. **Mở ảnh ra xem**, cột Status phải thấy trọn.
- Chuỗi mới dịch đủ ngôn ngữ đang có. Dùng được bằng bàn phím.

## File được sửa
Template, JS, test, file dịch của Print Documents; `docs/documents-po-print-spec.md` §8 (được phép); `docs/decisions.md` thêm D-027 (thẻ và ô tìm chỉ đổi phần xem); `docs/handoff.md`.

## Báo cáo
`git show --stat HEAD`, `git status --short`, kết quả `check.ps1`, số đo khung bảng, đường dẫn ảnh, chỗ lệch phiếu.
