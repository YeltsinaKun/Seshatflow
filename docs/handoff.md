# Bàn giao phiên

Ghi đè file này cuối mỗi phiên (xem `skills/session-handoff.md`). Giữ dưới 40 dòng.

## Cập nhật lần cuối
2026-12-21, sau phiên thiết kế harness với Claude.

## Trạng thái app (theo `documents-spec.md`)
- Import (bỏ Total, alias cột, nhiều sheet): đã có.
- Bảng kê theo sheet: đã có, trừ nhãn tuyến B3. Code đang ghi cứng `HCM`, chờ quyết định lấy theo tên sheet.
- Tô màu PO/BB: chưa làm, đã có spec.
- Checklist thủ công: chưa làm.
- Phân tuyến tự động: hoãn.

## Việc đang làm dở
Chưa có. Bộ harness v1 đã soạn, chưa áp dụng vào repo.

## Bước tiếp theo
1. Áp dụng bộ harness (xem `APPLY.md` đi kèm bộ file).
2. Làm theo thứ tự phiếu: `tasks/001-verify-ui-script.md`, `tasks/002-extract-base-assets.md`, `tasks/003-check-compact-output.md`.
3. Thu thập vài cặp file thô và bản làm tay đã ẩn danh cho `tests/golden/`.
4. Có file quy tắc khách mới nhất thì chạy `skills/rules-sync.md` để tạo `rules/customers.yml`, sau đó viết phiếu cho tính năng tô màu PO/BB đọc từ file này.

## Đang chờ chủ dự án
- Xác nhận thiết bị người dùng (mặc định D-007: máy Windows, kiểm ở 1093 px).
- `docs/ui-spec.md` ghi mục active của sidebar là `bg-blue-50 text-blue-600`, còn code (`templates/base.html`) dùng màu primary cam `#DF601B`. Spec cần sửa theo code hoặc ngược lại.
- `ui-spec.md` nói dùng font Inter nhưng chưa thấy khai báo font trong `assets/css/input.css` hay `base.html`.
- Điền nghĩa còn dấu "?" trong `glossary.md`.

## Lưu ý kỹ thuật
- `templates/base.html` chứa khoảng 250 dòng CSS và JS viết thẳng trong file. Đọc nó tốn nhiều token. Xem `tasks/002`.
