# 018 — Áp component vào mọi trang và chặn lệch (đợt 3/3)

Trạng thái: nháp
Người viết: Claude, ngày: 2026-12-31
Làm sau khi 017 được duyệt.

## Mục tiêu
Mọi trang dùng chung component; trang mới không tự chế kiểu riêng.

## Ngoài phạm vi
- Đổi bố cục, responsive, hành vi nghiệp vụ.

## Quy tắc
- Thay chuỗi class viết tay bằng `.btn*`, `.field`, `.select`, `.checkbox`; chỉ giữ class bố cục.
- "Tải PDF đã gộp" là `.btn-primary`. Khi đã có kết quả thì "Tìm PO và BB" là `.btn-secondary`.
- Nút chọn tệp giữ xanh, dùng `.btn .btn-primary`.
- Nút đăng nhập về cỡ 40px chuẩn.
- Ngoại lệ, giữ class riêng: sidebar, nút sáng/tối, menu ngôn ngữ, nút icon xóa trong ô.
- Không đổi name, id, `data-*`, `hx-*`.

## Chặn lệch
- Thay mọi `<svg>` viết thẳng trong template bằng icon Lucide gần nghĩa nhất qua include; cờ ngôn ngữ và logo giữ nguyên. Liệt kê bảng thay thế trong báo cáo.
- Test quét: không còn `<svg>` viết thẳng ngoài `templates/components/icons/` và cờ ngôn ngữ.
- Test quét `templates/` và `documents/templates/`: mỗi `button`, `select`, checkbox phải có class component,
  trừ danh sách ngoại lệ ghi ngay trong test.
- `AGENTS.md`: trang mới dùng component có sẵn; thiếu thì thêm vào `/dev/components/` trước.
- `docs/design-system.md`: thay các chuỗi class dài bằng tên component.

## File dự kiến sửa
- Template các trang, test mới, `AGENTS.md`, `docs/design-system.md`, `docs/decisions.md`, `docs/handoff.md`
- Vượt 8 file: commit hai lần (template, rồi test và tài liệu).

## Điều kiện xong
- `.\check.ps1` qua, `verify-ui` qua ở 1093 và 1920, ảnh 1093px các màn đã đổi.
