# Design system Docs Hub

Rút từ `assets/css/input.css` và `templates/base.html`. Dòng đánh dấu **(đề xuất)** là mới, chưa có trong code, chủ dự án duyệt rồi mới coi là chuẩn.

## Nguyên tắc
- Công cụ làm việc hằng ngày cho một người: gọn, rõ, nhanh. Không trang trí.
- Việc chính trên mỗi màn phải thấy ngay và làm được trong ít cú bấm nhất. Kết quả hiện ngay sau thao tác. Nút tải file là nút nổi nhất sau khi có kết quả.
- Lỗi nói rõ **cần làm gì** bằng tiếng Việt, không chỉ nói chuyện gì đã xảy ra.
- Nhớ lựa chọn lần trước khi hợp lý (ngày, kiểu sắp xếp).
- Chép công thức bên dưới. Không tự đặt màu hay kích thước mới.

## Màu (token trong `@theme`)
| Token | Giá trị | Dùng cho |
|---|---|---|
| `primary` | `#DF601B` | Nút chính, mục đang mở, viền focus |
| `primary-hover` | `#C94D12` | Hover của nút chính |
| `primary-light` | `#FFF1E8` | Nền hover và nền mục đang mở |
| `slate-50` | `#F7F8FA` | Nền trang |
| `slate-200`, `slate-300` | `#E5E7EB` | Viền, đường kẻ |
| `slate-500`, `slate-600`, `slate-700` | `#64748B` | Chữ phụ, icon |
| `slate-800`, `slate-900`, `slate-950` | `#111827` | Chữ chính |
| `emerald-700`, `emerald-800` | `#16A34A` | Thành công |
| `amber-500`, `amber-800` | `#D97706` | Cảnh báo |
| `rose-700`, `rose-800` | `#DC2626` | Lỗi, thao tác nguy hiểm |
| `blue-800` | `#2563EB` | Thông tin, liên kết |

Chú ý: theme ghi đè các bậc slate nên `slate-500`, `600`, `700` cùng một màu, `slate-800/900/950` cùng một màu, `emerald-700` và `emerald-800` cùng một màu. Đừng dựa vào độ đậm khác nhau giữa các bậc này.
Cấm: màu hex tự đặt trong template (`bg-[#...]`), gradient, bóng đổ nặng.

## Light, dark và system
- `html[data-theme="light"]` dùng giá trị mặc định trong `@theme`.
- `html[data-theme="dark"]` đổi các token palette chung trong `assets/css/input.css`; template không tự đặt màu theo trang.
- Palette tối: nền trang `#17181B`, sidebar/header `#1D1F23`, card/bảng `#23262B`, ô nhập/hover `#2C3037`, viền `#363A42`, chữ chính `#E8E9EC`, chữ phụ `#A2A7B0`. Màu cam giữ token `primary`; nền mục sidebar đang chọn dùng `primary` ở 15% opacity.
- `html[data-theme="system"]` dùng palette sáng hoặc tối theo `prefers-color-scheme` trước khi người dùng chọn Light hoặc Dark.
- Bộ gạt theme chỉ hiện biểu tượng mặt trời và mặt trăng; menu ngôn ngữ dùng cờ SVG cho English/Tiếng Việt.
- `bg-white` là mặt thẻ/input trong theme tối; `bg-slate-900` vẫn là mặt tối cho nút và tooltip. Chữ `text-white` giữ tương phản trên các nút đó.
- Chọn màu token theo vai trò semantic, không dựa vào bậc màu đảo trực tiếp giữa nền và chữ.

## Chữ
- `ui-spec.md` nói dùng font Inter nhưng code chưa khai báo font. Đang chờ chủ dự án chốt (xem `handoff.md`). Cho tới lúc đó không thêm font mới.
- Cỡ chữ mặc định `text-sm`. Nhãn nhỏ dùng `text-xs`. Tiêu đề trang `text-xl font-semibold`. **(đề xuất)**
- Số, mã Delivery, ngày: `whitespace-nowrap`. Tên khách và địa điểm: cắt bằng `truncate` kèm `title`.

## Hình khối và khoảng cách
- Bo góc: `rounded-lg` cho nút, ô nhập, mục menu; `rounded-xl` cho thẻ và panel.
- Khoảng cách giữa các khối trong trang: `gap-4` hoặc `gap-6`. Đệm trong thẻ: `p-4` hoặc `p-6`.
- Viền thẻ: `border border-slate-200 bg-white`. Không dùng bóng, trừ tooltip.

## Công thức thành phần **(đề xuất)**
Chép nguyên và chỉ đổi nội dung.

- Nút chính: `inline-flex items-center gap-2 rounded-lg bg-primary px-4 py-2 text-sm font-medium text-white transition hover:bg-primary-hover focus:outline-none focus-visible:ring-2 focus-visible:ring-primary-light disabled:cursor-not-allowed disabled:opacity-50`
- Nút phụ: `inline-flex items-center gap-2 rounded-lg border border-slate-200 bg-white px-4 py-2 text-sm font-medium text-slate-900 transition hover:bg-slate-50 focus:outline-none focus-visible:ring-2 focus-visible:ring-primary-light`
- Nút nguy hiểm: như nút phụ, chữ `text-rose-700`, hover `hover:bg-rose-50`.
- Ô nhập, ô chọn: `w-full rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm text-slate-900 focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary-light`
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
Mục đang mở và hover dùng màu cam: `bg-primary-light`, chữ `text-primary font-medium` cho mục đang mở (D-010). Spec cũ ghi màu xanh là sai.

## Tự thích ứng với cỡ màn hình
Người dùng có màn và scaling khác nhau (màn 1366 ở 125% là 1093 px CSS, ở 150% là 911 px). Giao diện phải co giãn theo chiều rộng:
- Không đặt chiều rộng cố định bằng pixel, trừ sidebar.
- Bảng rộng cuộn ngang trong khung của nó, trang không cuộn ngang.
- Sidebar không được biến mất khiến người dùng mất điều hướng. Phiếu `tasks/004` sửa chỗ này.
- Mọi màn mới phải qua `verify-ui` ở các cỡ 911, 1093, 1366, 1536 và 1920 px.

## Kiểm tra
Script `verify-ui` kiểm nhiều cỡ; chỉ chụp một ảnh ở 1093 px. Chi tiết trong `skills/verify-ui.md`.
