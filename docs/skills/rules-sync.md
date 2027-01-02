# Skill: rules-sync (Claude dùng, trong chat)

Chuyển file quy tắc khách mới thành `rules/customers.yml`. File quy tắc là luật khi dùng; chủ dự án duyệt rồi mới commit.

## Đầu vào
File Excel quy tắc mà chủ dự án tải lên chat (hiện là `QUY_TRÌNH_KẸP_PO_VÀ_THU_CHỨNG_TỪ_đầy_đủ.xlsx`, sheet **ĐH CẦN PO**, cột quyết định **CHỨNG TỪ MANG ĐI**). Nếu bố cục khác (sheet, cột đổi tên) thì dừng và hỏi.

## Cách làm
1. Xem cấu trúc trước (tên sheet, tiêu đề, ô gộp). Chỉ đọc đủ để hiểu.
2. Với mỗi dòng khách: tách tên thành alias theo dấu `=` (ví dụ `MESA=TXC=TEXAS`). Từ cột CHỨNG TỪ MANG ĐI chỉ lấy **có hay không** PO và BB, không lấy số lượng.
3. Ghi `rules/customers.yml` theo định dạng trong `rules/README.md`. Tên đầu tiên là tên chuẩn; các tên còn lại là alias.
4. Giữ các alias bổ sung đã chốt trong `documents-po-bb-spec.md` §3 và các quyết định đặc biệt §5 (Hachiban chỉ BB, Mega tô chữ đỏ như PO: `color_as: po`).
5. Không đoán. Dòng nào không hiểu thì **không đưa vào YAML**, liệt kê ở mục "Dòng không hiểu".
6. So với `rules/customers.yml` hiện có (nếu có) để ra thay đổi.

## Bản tóm tắt phải trả cho chủ dự án
Luôn có đủ các mục, dù rỗng:
- **Đọc được:** số khách, số alias.
- **Thêm mới:** danh sách.
- **Đổi:** khách nào đổi từ gì sang gì (PO/BB hoặc alias).
- **Xóa:** khách nào có trong bản cũ mà không còn.
- **Dòng không hiểu:** số dòng, nguyên văn, lý do. Đây là chỗ dễ đoán bừa nhất nên phải liệt kê.
- **Trùng alias:** một alias trỏ tới hai khách.
- **Mâu thuẫn với spec:** nếu có.

## Sau khi duyệt
Chủ dự án lưu YAML vào repo, commit. Phiếu việc sau đó có thể yêu cầu app đọc file này. App không gọi AI lúc xử lý.
