# 006 — Ngày giao theo giờ Saigon

Trạng thái: đang làm (code xong; full check dừng ở test browser ngoài phạm vi)
Người viết: Codex, ngày: 2026-12-22

## Mục tiêu
Mặc định ngày giao theo giờ Saigon, cho phép sửa tay, và dùng đúng ngày đó khi xuất tên sheet/file.

## Ngoài phạm vi
- Không đổi parser, dữ liệu shipment hoặc tổng bảng kê.
- Không đổi schema hay thêm migration.

## Quy tắc nghiệp vụ
- `documents-import-spec.md` §Ngày: trước 12:00 dùng ngày hiện tại; từ 12:00 dùng ngày kế tiếp theo `Asia/Ho_Chi_Minh`.
- `documents-statement-spec.md` §Ngày: web, E3, tên sheet và tên file dùng cùng `ImportBatch.statement_date`, không cộng thêm ngày.

## Luồng người dùng
1. Mở Import; ô Ngày giao đã điền theo giờ địa phương.
2. Sửa ngày nếu cần rồi validate/import; ngày đã chọn được lưu.
3. Xem hoặc xuất bảng kê; ngày trên trang và tên file/sheet khớp ngày đã lưu.
Số cú bấm tối đa cho việc chính: 3.

## Trạng thái giao diện bắt buộc
- Trạng thái form sẵn sàng; giữ nguyên ô ngày có thể sửa.

## Ca kiểm
- 26/12 11:59 Asia/Saigon → 26/12.
- 26/12 12:00 và 19:00 → 27/12.
- 27/12 00:30 → 27/12.
- 31/12 19:00 → 01/01 năm sau.
- Hai sheet HCM/MK cùng batch ngày 27/12 → `27.12`, `27.12MK`; file `BANG_KE_27.12.xlsx`.

## File dự kiến sửa
- `documents/services/statement_date.py`
- `documents/import_views.py`
- `documents/services/shipment_statement_export.py`
- `documents/tests_views_import.py`
- `documents/tests_statement_export.py`
- `documents/tests_statement.py`
- `docs/documents-import-spec.md`
- `docs/documents-statement-spec.md`
- `docs/decisions.md`
- `docs/handoff.md`

## Chờ xác nhận (dùng mặc định)
- Không có.

## Điều kiện xong
- Lint, format, Django check, migration check và toàn bộ `documents` tests qua. Full `check.ps1` dừng ở test browser `core.tests_verify_ui.VerifyUiBrowserTests.test_clean_fixture_passes_without_issues`, ngoài phạm vi.
- Đổi giao diện: `verify-ui` qua.
- Cập nhật `docs/handoff.md`; có quyết định mới thì thêm `docs/decisions.md`.
- Báo cáo cuối: chỗ nào lệch phiếu, mục "chờ xác nhận" nào đã dùng mặc định.

## Prompt cho coder
`Làm theo docs/tasks/006-statement-date-noon-cutoff.md. Đọc AGENTS.md trước.`
