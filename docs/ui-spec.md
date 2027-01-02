# Spec giao diện và quy tắc kỹ thuật (app Documents)

Đây là nguồn về giao diện, bố cục sidebar và quy tắc kỹ thuật cho giao diện. Nghiệp vụ của app Documents nằm trong `docs/documents-spec.md`. Phần Orders, Dispatch và lãi/lỗ đã hoãn, nằm trong `docs/deferred/`.

Các mục đánh dấu **(chờ xác nhận)** là mặc định tạm thời, cần người nghiệp vụ xác nhận.

## 1. Quy tắc kỹ thuật cho giao diện

- Giao diện dùng Django templates + HTMX. Mỗi thao tác ghi là một request POST, server trả về đúng đoạn HTML của vùng thay đổi.
- Mọi request ghi gửi kèm CSRF token (đặt `hx-headers` ở thẻ `body`). Không tắt CSRF dưới bất kỳ lý do nào.
- Mọi view yêu cầu đăng nhập.
- Không dùng `|safe` hay `mark_safe` với dữ liệu người dùng.
- Xuất Excel: ô văn bản bắt đầu bằng `=`, `+`, `-`, `@` phải được vô hiệu hóa công thức.
- Dùng font Be Vietnam Pro cho UI; Lora 600 cho H1 và tiêu đề khối lớn; Inter chỉ cho ô số/mã với `tabular-nums`. Chi tiết và cỡ chữ responsive ở `docs/design-system.md`.

## 2. Responsive và kiểm tra giao diện

- Cỡ màn hình cần kiểm tra: 911, 1093, 1366, 1536, 1920 px. Chụp một ảnh ở 1093 px.
- Trang không được cuộn ngang. Bảng rộng đặt trong khung có cuộn ngang riêng.
- Dưới 1024 px, sidebar ẩn hoặc thu gọn. Dưới 768 px, drawer chiếm toàn bộ chiều rộng.
- Cột bảng có chiều rộng tối thiểu. Số tiền, mã đơn, ngày và badge không xuống dòng (`whitespace-nowrap`). Tên khách hàng và địa điểm có thể cắt bằng dấu ba chấm, kèm tooltip đầy đủ.
- Chip bộ lọc được phép xuống dòng nhưng không che nút khác.
- Không đặt chiều rộng cố định bằng pixel trong template, trừ khi có lý do ghi trong comment.
- Trước khi báo hoàn thành thay đổi giao diện, kiểm tra ít nhất ở 1366 px và 390 px.
- Khi báo hoàn thành một màn giao diện, đính kèm ảnh chụp ở 1920, 1366 và 390 px trong `docs/screenshots/<tên-màn>/`; đặt tên mỗi ảnh theo cỡ màn hình.
- Kiểm tra cấu trúc tự động (test HTML) là bổ sung, không thay thế kiểm tra bằng mắt.

## Sidebar điều hướng

**Ngôn ngữ và giao diện**
- Giao diện hỗ trợ English (mặc định) và Tiếng Việt bằng Django gettext, catalog `.po` trong `locale/`.
- Lựa chọn ngôn ngữ lưu bằng cookie `django_language`; khi tải lại trang, Django tiếp tục dùng lựa chọn đó.
- Nội dung UI, lỗi và chữ do JavaScript hiển thị được dịch. Dữ liệu đơn hàng, tiêu đề bảng kê, tên sheet và nội dung Excel giữ nguyên.
- Đổi ngôn ngữ không thay đổi cách đọc workbook, ngày hiển thị `dd/mm/yyyy`, giờ `HH:mm` hoặc cách hiển thị số đếm.
- Bộ chọn ngôn ngữ đặt cùng bộ chọn giao diện ở góc trên bên phải.
- Giao diện có nút gạt Light/Dark; trước khi người dùng chọn, theme tự theo hệ điều hành. Lựa chọn Light/Dark lưu trong localStorage của trình duyệt.
- Bộ chọn ngôn ngữ là menu English/Tiếng Việt có cờ SVG và dấu chọn; menu đóng bằng Escape hoặc bấm ngoài.
- Theme dùng biến màu chung từ palette hiện có. Áp dụng lựa chọn trước khi stylesheet vẽ trang để tránh chớp sáng; System theo `prefers-color-scheme`.
- Dark mode giữ độ tương phản cho chữ, ô nhập, bảng, trạng thái, thanh bên và màn hình đăng nhập.

**Cấu trúc**
- Mục đơn: liên kết thẳng tới một trang.
- Nhóm: nút mở/thu gọn, KHÔNG chuyển trang khi bấm. Tối đa 2 cấp lồng nhau.
- Chỉ hiển thị các mục đang hoạt động. Không tạo mục giữ chỗ.
- Nhóm hiện có: Documents > Shipment > Import, Print PO, Statement (Print PO đặt ngay trên Statement).

**Bố cục**
- Sidebar rộng 272 px theo frame Sidebar 6 trong Figma (gồm padding ngang 16 px); nội dung trang bắt đầu ngay bên phải, không có thanh header toàn cục chứa tài khoản.
- Help là vị trí giữ chỗ chưa có chức năng; Log out đặt dưới cùng sidebar và tiếp tục gửi POST có CSRF.

**Kiểu hiển thị (mọi mục dùng chung)**
- Mỗi mục có icon nét mảnh size-4; chiều cao gọn, bo góc rounded-lg, padding ngang px-3, cỡ chữ text-sm.
- Chữ thường text-slate-600; rê chuột hover:bg-primary-light. Các mục trong nhóm cách nhau gap-1; các section cách nhau gap-4.
- Mục con thụt lề theo cấp, không dùng đường kẻ dọc; nhóm Documents có Shipment làm mục cha, Import, Print PO và Statement thụt lề bên dưới.

**Nhóm mở/thu gọn**
- Dùng nút có aria-expanded phản ánh đúng trạng thái.
- Mũi tên là icon SVG, xoay 180° khi mở, có transition ngắn. Không dùng ký tự văn bản như "v".
- Khi đang ở trang con, các nhóm cha chứa trang đó mở sẵn.
- Không dùng viền đen quanh nút khi bấm chuột. Chỉ hiện vòng focus nhẹ khi dùng bàn phím (focus-visible, ví dụ ring xanh nhạt).

**Trạng thái active**
- Mục của trang đang mở: nền pill bg-primary-light, chữ text-primary font-medium, có aria-current="page".

**Responsive**
- Dưới 1024 px sidebar ẩn hoặc thu gọn theo cách hiện có; các mục con vẫn phải truy cập được.
- Không đặt chiều rộng cố định bằng pixel trong template, trừ sidebar 272 px theo Figma Sidebar 6.
- Sidebar desktop có thể thu gọn thành mini-sidebar rộng 64 px; trạng thái lưu trong localStorage, nội dung chính chuyển lề đồng bộ với hiệu ứng 200 ms.
- Ở mini-sidebar, chỉ hiện icon và tooltip; bấm mục cha có submenu sẽ mở rộng sidebar để truy cập mục con.

**Kiểm tra khi sửa sidebar**
- Test: nhãn có mặt, mục đang mở có aria-current, nhóm cha mở sẵn ở trang con, mục "Sắp có" không còn trùng với tính năng thật.
- Kiểm tra bằng mắt ở 911/1093/1366/1536/1920 px, lưu ảnh 1093 px vào `docs/screenshots/<tên-màn>/` như quy định ở mục responsive.
- Không thêm thư viện JS cho việc mở/thu gọn.
