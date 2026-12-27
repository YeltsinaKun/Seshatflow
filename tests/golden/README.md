# tests/golden/

Bộ ca kiểm thử lấy từ công việc thật, đã ẩn danh. Mỗi ca là một thư mục:

```
tests/golden/<tên-ca>/
  input.xlsx               # file đơn thô (đã ẩn danh)
  expected.xlsx            # bản chủ dự án làm tay, đã tô đúng (đã ẩn danh)
  expected_statement.xlsx  # tùy chọn: bảng kê đúng
  NOTE.md                  # ca này kiểm cái gì
```

## Quy tắc
- **Agent không bao giờ sửa `expected*.xlsx`.** Chỉ chủ dự án thêm hoặc đổi. Test lệch thì sửa code.
- Ẩn danh trước khi commit (xem `docs/skills/add-golden-case.md`).
- Mỗi lần app làm sai một file thật thì thêm file đó thành một ca.

## So sánh
Dùng `python scripts/xlsx_diff.py <kết-quả> <expected.xlsx>`: in các ô khác nhau (giá trị, màu chữ, màu nền). Mã thoát 0 là giống hệt, 1 là có khác biệt.

Chưa có ca nào. Bước tiếp theo: chủ dự án đưa vào 3 đến 5 ca đầu, ưu tiên các ca đã từng làm app sai.

File chạy test: documents/tests_golden.py, đọc các ca từ thư mục này.
