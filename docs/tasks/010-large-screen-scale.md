# 010 — Tỉ lệ giao diện trên màn hình lớn

Trạng thái: đang làm
Người viết: Codex, ngày: 2026-12-27

## Mục tiêu
Tăng tỉ lệ UI mượt từ 16px lên tối đa 18px trên màn rộng, mở rộng vùng nội dung có giới hạn và làm logo sát hình.

## Ngoài phạm vi
- Không đổi màu, bố cục ở 1920px trở xuống (ngoại trừ logo), nghiệp vụ hoặc trang Print PO.
- Không refactor ngoài CSS hiển thị, layout màn rộng và metadata hiển thị cột Description.

## Quy tắc
- `html` dùng `clamp(1rem, 0.625rem + 0.3125vw, 1.125rem)`; in giữ 16px.
- Chuyển kích thước px cố định ảnh hưởng UI sang rem, giữ kích thước tương đương tại root 16px.
- Chỉ mở rộng max-width và ưu tiên cột Description trên 1920px; nội dung đọc/form giữ giới hạn.
- Bảng giữ một dòng dữ liệu, tiếp tục cuộn ngang trong khung trên màn hẹp.
- Logo header/sidebar cao khoảng 2rem; cắt viewBox sát artwork, giữ theme và tỉ lệ.

## Ca kiểm
- Kiểm UI 1366, 1920 và 2560px; đếm cột và hàng bảng thấy được tại 1920 và 2560.
- Print PO giữ nguyên.

## File dự kiến sửa
- `assets/css/base.css`, `assets/css/input.css`
- `templates/base.html`, `documents/templates/documents/import.html`, `documents/templates/documents/statement.html`, `documents/templates/documents/placeholder.html`
- `documents/templates/documents/partials/import_result.html`, `documents/templates/documents/partials/recent_imports.html`, `documents/templates/documents/partials/statement_table.html`
- `documents/services/shipment_import.py`, `documents/services/shipment_import_snapshot.py`, `docs/handoff.md`
- `static/images/docshub-05-transparent-*.svg`, `static/images/docshub-06-ngang-*.svg`

## Điều kiện xong
- CSS build thành công; kiểm UI tại ba chiều rộng và báo rõ nếu trình duyệt không chạy được.
- Cập nhật handoff; không sửa template hoặc output in PO.

