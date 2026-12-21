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
    note: "Hachiban cùng nhóm: chỉ BB"   # tùy chọn
```

## Quy tắc đọc
- So khớp tên **chính xác** sau chuẩn hóa (viết hoa, bỏ khoảng trắng thừa, bỏ dấu), không so khớp chứa chuỗi (`documents-po-bb-spec.md` §3).
- Một alias chỉ thuộc một khách. Trùng là lỗi.
- Chỉ lưu có hay không PO và BB, không lưu số lượng.
- Mặc định tô theo bảng ở `documents-po-bb-spec.md` §2: cả PO và BB, chữ đỏ trên nền vàng; chỉ PO, chữ đỏ; chỉ BB, nền vàng; không có, không tô.
- File không đọc được hoặc sai định dạng: app dừng và báo rõ, không đoán.
