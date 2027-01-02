# 021 — Xóa từng đợt nhập

Trạng thái: hoàn thành
Người viết: Claude, ngày: 2027-01-01
Nhánh: `agent/Kilosection`. Commit cục bộ, không push.

## Mục tiêu
Xóa được từng đợt nhập trong bảng "Recent imports", không phải xóa toàn bộ.

## Ngoài phạm vi
- Đổi schema, khôi phục đợt cũ, hoàn tác, chọn nhiều dòng, phân trang lịch sử (bảng vẫn hiện 10 đợt mới nhất).

## Quy tắc
- Mỗi dòng (Active và Replaced) có một nút icon xóa (Lucide `trash-2`, `.btn .btn-danger .btn-sm`, có `aria-label` chứa tên file).
- Dòng Active có thêm liên kết bảng kê dạng nút icon Lucide `file-text` (`.btn .btn-secondary .btn-sm`) với `title` và `aria-label`; Replaced không có liên kết này. Nút xóa của cả hai loại dòng thẳng cột.
- Cột thao tác vừa đủ cho hai nút; phần chiều rộng còn lại ưu tiên cho tên file, vẫn truncate bằng ellipsis và giữ `title` đầy đủ.
- Hỏi xác nhận (`hx-confirm`), nêu tên file, ngày giao, giờ nhập và việc không hoàn tác được.
- Xóa trong một transaction: dòng hàng, shipment, sheet, rồi đợt nhập. Dùng chung hàm với "Delete all imports".
- Chỉ POST, có CSRF, yêu cầu đăng nhập. Đợt của người khác hoặc không tồn tại: trả 404, không xóa gì.
- Xóa đợt Active thì đợt Replaced trước đó **vẫn là Replaced**.
- Xóa xong, thay `#recent-imports` tại chỗ. Không có HTMX thì chuyển về trang nhập.
- Đợt đã bị xóa ở tab khác: bảng phải báo hoặc tải lại, không im lặng.
- Chuỗi mới phải dịch đủ các ngôn ngữ đang có.

## Ca kiểm
- Xóa một đợt: chỉ dữ liệu của đợt đó mất, đợt khác còn nguyên.
- Đợt của người khác: 404, còn nguyên. GET: 405. Chưa đăng nhập: chuyển về login.
- Xóa đợt Active: đợt Replaced vẫn `is_active=False`; Statement ngày đó không lỗi.
- Xóa đợt cuối cùng: hiện "No imports yet", nút "Delete all imports" bị khóa.
- Lỗi giữa chừng: không xóa dở dang.

## File dự kiến sửa
- `documents/urls.py`, `documents/import_views.py`, `documents/templates/documents/partials/recent_imports.html`
- `templates/components/icons/trash-2.html`, file dịch, `documents/tests_recent_imports.py`
- `docs/documents-import-spec.md` (được phép), `docs/decisions.md`, `docs/handoff.md`

## Điều kiện xong
- `.\check.ps1` qua.
- `verify-ui` qua ở 911/1093/1366/1536/1920px; ảnh 1093px trang Create Statement có ít nhất hai đợt, đã mở xem.
- Chụp và xem ảnh 1093px tiếng Anh và tiếng Việt với một dòng Active và một dòng Replaced có tên file chỉ khác phần cuối.
