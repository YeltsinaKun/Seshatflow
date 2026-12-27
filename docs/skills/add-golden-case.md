# Skill: add-golden-case

Thêm một ca thật vào bộ golden test. Ca nào làm app sai ngoài đời thì thêm vào đây để lỗi đó không quay lại.

## Cấu trúc
`tests/golden/<tên-ca>/input.xlsx`, `expected.xlsx` (hoặc `expected_statement.xlsx`), `NOTE.md`. Chi tiết ở `tests/golden/README.md`.

## Các bước (chủ dự án làm, vì cần file thật)
1. Chọn file đơn thô và bản bạn đã làm tay đúng.
2. **Ẩn danh cả hai file** trước khi chép vào repo: đổi số PO, mã Delivery, địa chỉ, tên người, số điện thoại. Tên khách không nhạy cảm thì giữ để so khớp alias. Phải đổi cùng một cách ở cả hai file để chúng còn khớp nhau.
3. Mở lại cả hai file, kiểm tra không còn dữ liệu thật. Repo đã private nhưng vẫn giữ kỷ luật này.
4. Viết `NOTE.md` 3 đến 5 dòng: ca này kiểm cái gì, ngày làm, quy tắc nào liên quan.
5. Chạy `python scripts/xlsx_peek.py` trên cả hai file để kiểm cấu trúc.
6. Commit. Test golden tự phát hiện thư mục mới.

## Quy tắc cứng cho agent
- Không sửa `expected*.xlsx`. Chỉ chủ dự án thêm hoặc đổi.
- Không sinh đáp án từ đầu ra của app.
- Test lệch đáp án thì sửa code; nếu nghi đáp án sai thì dừng và báo chủ dự án.
- Chưa có script ẩn danh. Làm tay hoặc yêu cầu một phiếu việc riêng.
