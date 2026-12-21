# Bàn giao phiên

Ghi đè file này cuối mỗi phiên (xem `skills/session-handoff.md`). Giữ dưới 40 dòng.

## Cập nhật lần cuối
2026-12-22, sau khi chốt quy tắc khớp tên và viết phiếu tô màu PO/BB.

## Trạng thái app (theo `documents-spec.md`)
- Import (bỏ Total, alias cột, nhiều sheet): đã có.
- Bảng kê theo sheet: đã có, trừ nhãn tuyến B3. Code đang ghi cứng `HCM`, chờ quyết định lấy theo tên sheet.
- Tô màu PO/BB: chưa làm. Đã có `rules/customers.yml` và phiếu `tasks/005`.
- Checklist thủ công: chưa làm. Phân tuyến tự động: hoãn.

## Việc đang làm dở
Chưa có. Bộ harness, `customers.yml` và phiếu 001 đến 005 đã soạn, chưa áp dụng vào repo.

## Bước tiếp theo
1. Áp dụng bộ file (xem `APPLY.md`), rồi sửa spec §3, §5, §8 theo mục "Sửa spec nghiệp vụ" trong đó.
2. Phiếu theo thứ tự: `tasks/003` (check gọn), `002` (tách `base.html`), `004` (sidebar), `001` (script `verify_ui`), `005` (tô màu PO/BB).
3. Thu thập vài cặp file thô và bản làm tay đã ẩn danh cho `tests/golden/`.

## Đang chờ chủ dự án
- `MAT TROI VANG` = `KING BBQ` (spec §3): không có trong file quy tắc nên mặc định không tô. Nếu nó thuộc một khách có PO hay BB thì cho biết.
- Địa chỉ Satra lớn: tên đường của `1239` và `460 Đ 3/2` (chưa dùng cho tô màu, chỉ cần khi sau này tool phải biết bộ chứng từ mang đi).
- Font Inter: `ui-spec.md` nói dùng nhưng code chưa khai báo font.
- Điền nghĩa còn dấu "?" trong `glossary.md`.
- Playwright và axe-core cho phiếu 001, và thư viện đọc YAML cho phiếu 005, là thư viện mới, cần đồng ý.
- Sửa `ui-spec.md` theo D-010 (xem `APPLY.md`).

## Lưu ý kỹ thuật
- `templates/base.html` chứa khoảng 250 dòng CSS và JS viết thẳng trong file. Xem `tasks/002`.
- Dưới 1024 px sidebar bị ẩn hoàn toàn và không thấy menu thay thế trong `base.html`. Xem `tasks/004`.
- Kết nối GitHub của Claude không còn đọc được repo (404 ngày 2026-12-22), nhiều khả năng do đã chuyển private. Cần cấp lại quyền nếu muốn Claude đọc tiếp.
