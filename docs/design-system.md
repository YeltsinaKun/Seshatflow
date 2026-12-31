# Design system Docs Hub

Rút từ `assets/css/input.css` và `templates/base.html`. Dòng đánh dấu **(đề xuất)** là mới, chưa có trong code, chủ dự án duyệt rồi mới coi là chuẩn.

## Nguyên tắc
- Công cụ làm việc hằng ngày cho một người: gọn, rõ, nhanh. Không trang trí.
- Việc chính trên mỗi màn phải thấy ngay và làm được trong ít cú bấm nhất. Kết quả hiện ngay sau thao tác. Nút tải file là nút nổi nhất sau khi có kết quả.
- Lỗi nói rõ **cần làm gì** bằng tiếng Việt, không chỉ nói chuyện gì đã xảy ra.
- Nhớ lựa chọn lần trước khi hợp lý (ngày, kiểu sắp xếp).
- Chép công thức bên dưới. Không tự đặt màu hay kích thước mới.
- Cấu trúc (viền, nhãn, số thứ tự, đường kẻ) phải mang thông tin, không để trang trí.
- Nút nói đúng việc sẽ xảy ra; một hành động giữ một tên trong cả luồng.
- Lỗi nói chuyện gì sai và cách sửa. Màn trống chỉ bước tiếp theo.
- Viết từ góc nhìn nhân viên chứng từ, không dùng từ kỹ thuật.
- Luôn thấy focus bàn phím; tôn trọng reduced motion; đủ tương phản.
- Trước khi xong, tự soát và bỏ bớt một chi tiết thừa.

## Màu (token trong `@theme`)
| Token | Giá trị | Dùng cho |
|---|---|---|
| `primary` | Light `#1F4E9E`; Dark `#7FA6E8` | Nút chính, mục đang mở |
| `primary-hover` | Light `#183E7E`; Dark `#9BBAEE` | Hover của nút chính |
| `primary-light` | Light `#EAF0FA`; Dark `primary` 15% | Nền hover và nền mục đang mở |
| `on-primary` | Light `#FFFFFF`; Dark `#0F1420` | Chữ trên nền primary |
| `accent` | Light `#C49A3A`; Dark `#E0BC63` | Viền trang trí mảnh và logo |
| `slate-50` | Light `#F7F8FA` | Nền trang |
| `slate-100` | Light `#EEF0F4` | Ô nhập, hover trung tính |
| `slate-200`, `slate-300` | Light `#E0E3E8` | Viền, đường kẻ |
| `slate-400`, `slate-500`, `slate-600`, `slate-700` | Light `#475063` | Chữ phụ, icon |
| `slate-800`, `slate-900`, `slate-950` | `#181C24` | Chữ chính |
| `emerald-700`, `emerald-800` | `#16A34A` | Thành công |
| `amber-500`, `amber-800` | `#D97706` | Cảnh báo |
| `rose-700`, `rose-800` | `#DC2626` | Lỗi, thao tác nguy hiểm |
| `blue-800` | `#2563EB` | Thông tin, liên kết |

Dark: nền trang `#0F1420`; sidebar, header, card `#171E2E`; ô nhập và hover trung tính `#202A3D`; viền `#2A3347`; chữ chính `#ECEFF4`; chữ phụ `#A3ADBF`.
Chữ trên nút primary Dark là `#0F1420` để đạt tương phản; focus dùng primary. Vàng kim chỉ dùng cho viền trang trí mảnh và logo; không dùng cho badge, chữ, nút, trạng thái hay viền focus. Màu trạng thái nghiệp vụ và nút xóa giữ token riêng, không thay bằng accent.
Cấm: màu hex tự đặt trong template (`bg-[#...]`), gradient, bóng đổ nặng.

## Light, dark và system
- `html[data-theme="light"]` dùng giá trị mặc định trong `@theme`.
- `html[data-theme="dark"]` đổi các token palette chung trong `assets/css/input.css`; template không tự đặt màu theo trang.
- Palette tối: nền trang `#0F1420`, sidebar/header/card `#171E2E`, ô nhập/hover `#202A3D`, viền `#2A3347`, chữ chính `#ECEFF4`, chữ phụ `#A3ADBF`.
- `html[data-theme="system"]` dùng palette sáng hoặc tối theo `prefers-color-scheme` trước khi người dùng chọn Light hoặc Dark.
- Bộ gạt theme chỉ hiện biểu tượng mặt trời và mặt trăng; menu ngôn ngữ dùng cờ SVG cho English/Tiếng Việt.
- `bg-white` là mặt thẻ; input dùng mặt control. `bg-slate-900` vẫn là mặt tối cho nút và tooltip. Chữ trắng trên primary được đổi sang `on-primary` trong Dark.
- Chọn màu token theo vai trò semantic, không dựa vào bậc màu đảo trực tiếp giữa nền và chữ.

## Chữ
- Be Vietnam Pro dùng cho UI, sidebar, nút, form và chữ trong bảng.
- Lora 600 dùng cho H1, tiêu đề khối lớn và chữ thương hiệu dạng text nếu có.
- Inter chỉ dùng cho ô số/mã/ngày giờ với `font-data tabular-nums`; chữ trong cột khác tiếp tục dùng Be Vietnam Pro.
- Ba font tự host bằng WOFF2, subset latin, latin-ext và vietnamese; không tải font qua CDN. License được giữ cùng asset font do bước build tạo.
- Dưới 2200 px CSS: body/bảng 13 px, H1 24 px. Từ 2200 px: body/bảng 14 px, H1 28 px. `text-xs` giữ nguyên; không đổi `clamp` của `html` để spacing vẫn thích ứng. Khi in, cỡ chữ 13 px trở lên.
- Số, mã Delivery, ngày: `whitespace-nowrap`. Tên khách và địa điểm: cắt bằng `truncate` kèm `title`.

## Hình khối và khoảng cách
- Bo góc: `rounded-lg` cho nút, ô nhập, mục menu; `rounded-xl` cho thẻ và panel.
- Khoảng cách giữa các khối trong trang: `gap-4` hoặc `gap-6`. Đệm trong thẻ: `p-4` hoặc `p-6`.
- Viền thẻ: `border border-slate-200 bg-white`. Không dùng bóng, trừ tooltip.

## Công thức thành phần **(đề xuất)**
Chép nguyên và chỉ đổi nội dung.

- Nút chính: `inline-flex items-center gap-2 rounded-lg bg-primary px-4 py-2 text-sm font-medium text-white transition hover:bg-primary-hover focus:outline-none focus-visible:ring-2 focus-visible:ring-primary disabled:cursor-not-allowed disabled:opacity-50`
- Nút phụ: `inline-flex items-center gap-2 rounded-lg border border-slate-200 bg-white px-4 py-2 text-sm font-medium text-slate-900 transition hover:bg-slate-50 focus:outline-none focus-visible:ring-2 focus-visible:ring-primary`
- Nút nguy hiểm: như nút phụ, chữ `text-rose-700`, hover `hover:bg-rose-50`.
- Ô nhập/chọn dạng text, password, date, select hoặc textarea: `field`; thêm lớp bố cục cần thiết như `w-full`, `min-w-0` hoặc `flex-1`. `.field` đặt chiều cao tối thiểu 2.5rem, bo góc, viền, nền, chữ và trạng thái focus theo theme.
- Input file: dùng partial `documents/partials/file_picker.html`. Nút "Choose file" là label của input thật, ẩn bằng `sr-only`; nút primary đứng riêng cạnh khung tên tệp. Khung cao bằng nút, rộng vừa nội dung, viền slate-200, bo góc, đệm ngang 0.75rem; tên dài được cắt và giữ `title`. Hỗ trợ focus-visible ring.
- Nhãn của ô: `mb-1 block text-xs font-medium text-slate-600`
- Thẻ: `rounded-xl border border-slate-200 bg-white p-6`
- Bảng: bọc bằng `overflow-x-auto rounded-xl border border-slate-200 bg-white`. Tiêu đề cột `bg-slate-50 text-xs font-semibold uppercase tracking-wide text-slate-600`. Ô `px-3 py-2 text-sm`. Bảng bảng kê dùng thêm lớp `statement-grid` có sẵn.
- Badge: `inline-flex items-center rounded-full px-2 py-0.5 text-xs font-medium whitespace-nowrap`, thêm `bg-emerald-50 text-emerald-700` (xong), `bg-amber-50 text-amber-800` (cần chú ý), `bg-rose-50 text-rose-700` (lỗi).
- Vùng kéo thả file: `flex flex-col items-center justify-center gap-2 rounded-xl border-2 border-dashed border-slate-300 bg-white px-6 py-10 text-center text-sm text-slate-600 hover:border-primary hover:bg-primary-light`

## Trạng thái bắt buộc cho mỗi màn
Mỗi màn có dữ liệu phải xử lý đủ các trạng thái sau, và phiếu việc liệt kê cái nào áp dụng:
1. **Trống:** nói rõ bước đầu tiên làm gì, có nút làm ngay.
2. **Đang xử lý:** nút bị khóa và hiện chữ "Đang xử lý…". Không để màn hình đứng im.
3. **Lỗi:** khung `rounded-lg border border-rose-200 bg-rose-50 p-4 text-sm text-rose-800`, nói nguyên nhân và việc cần làm.
4. **Thành công:** nói đã làm gì và có bao nhiêu mục; nút tải file hiện ngay.
5. **Dữ liệu dài:** tên khách rất dài bị cắt có tooltip; bảng nhiều dòng cuộn trong khung của nó, trang không cuộn ngang.

## Điều cấm (giao diện "kiểu AI")
Không gradient màu mè, không emoji làm icon, không thẻ lồng thẻ, không banner chào mừng, không chữ quảng cáo. Icon là SVG nét mảnh `size-4` như sidebar hiện có.

## Ảnh mẫu đã duyệt
Mỗi loại màn có một ảnh mẫu trong `docs/screenshots/approved/` do chủ dự án duyệt. Màn mới của cùng loại phải trông cùng họ với ảnh mẫu. Chưa có ảnh nào được duyệt: ảnh đầu tiên đạt yêu cầu sẽ thành ảnh mẫu.

## Sidebar
Mục đang mở và hover dùng Lapis: `bg-primary-light`, chữ `text-primary font-medium` cho mục đang mở (D-023 thay D-010).

## Tự thích ứng với cỡ màn hình
Người dùng có màn và scaling khác nhau (màn 1366 ở 125% là 1093 px CSS, ở 150% là 911 px). Giao diện phải co giãn theo chiều rộng:
- Không đặt chiều rộng cố định bằng pixel, trừ sidebar.
- Bảng rộng cuộn ngang trong khung của nó, trang không cuộn ngang.
- Sidebar không được biến mất khiến người dùng mất điều hướng. Phiếu `tasks/004` sửa chỗ này.
- Mọi màn mới phải qua `verify-ui` ở các cỡ 911, 1093, 1366, 1536 và 1920 px.

## Kiểm tra
Script `verify-ui` kiểm nhiều cỡ; chỉ chụp một ảnh ở 1093 px. Chi tiết trong `skills/verify-ui.md`.
