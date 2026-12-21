# rules/

Chứa dữ liệu quy tắc theo khách. Do Claude sinh từ file quy tắc (xem `docs/skills/rules-sync.md`), chủ dự án duyệt rồi commit. **Agent không tự sửa các file ở đây.** Chưa có `customers.yml`: nó được tạo lần đầu khi chạy `rules-sync`.

## `customers.yml`
```yaml
source:
  file: QUY_TRÌNH_KẸP_PO_VÀ_THU_CHỨNG_TỪ_đầy_đủ.xlsx
  sheet: ĐH CẦN PO
  synced: 2026-12-21        # ngày đồng bộ
customers:
  - name: MESA              # tên chuẩn
    aliases: [TXC, TEXAS]   # tên khác, đã tách theo dấu "="
    po: false               # mang PO đi hay không
    bb: true                # mang BB đi hay không
    carry_raw: "2HĐ 3BB"    # nguyên văn cột CHỨNG TỪ MANG ĐI, để người duyệt đối chiếu
    source_rows: [9]        # dòng trong sheet nguồn (gộp nếu một khách có nhiều dòng)
    note: "..."             # tùy chọn: CHỜ QUYẾT ĐỊNH hoặc CẦN TÁCH nghĩa là chưa chốt
    alias_from_spec: [...]  # tùy chọn: alias lấy từ spec §3, không có trong file quy tắc
    color_as: "po"          # tùy chọn: tô như PO hoặc BB dù cột mang đi không có (hiện chỉ Mega)
```
Nếu có `color_as` thì app tô theo giá trị đó thay vì theo `po` và `bb`. Các trường tùy chọn khác:
- `match: "substring"`: tên trong đơn chứa chuỗi con là đủ, không cần đúng từ (chỉ Satra, vì có tên như SATRAFOODS).
- `exclude_if_contains: [...]`: tên chứa từ này thì không tính là khách này (AEON loại CGV).
- `variants: [...]`: biến thể xác định bằng địa chỉ (Satra lớn); chưa dùng cho tô màu.
App chỉ cần `name`, `aliases`, `po`, `bb`. Các trường còn lại để người đọc.

## Quy tắc đọc
- Khớp tên theo từ, alias dài nhất thắng (D-014); chi tiết trong `docs/tasks/005-po-bb-coloring.md`.
- Một alias chỉ thuộc một khách. Trùng là lỗi.
- Chỉ lưu có hay không PO và BB, không lưu số lượng.
- Mặc định tô theo bảng ở `documents-po-bb-spec.md` §2: cả PO và BB, chữ đỏ trên nền vàng; chỉ PO, chữ đỏ; chỉ BB, nền vàng; không có, không tô.
- File không đọc được hoặc sai định dạng: app dừng và báo rõ, không đoán.
