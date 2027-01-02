# Kế hoạch: Nút giao diện trên hàng tiêu đề trang In chứng từ (chỉ trang print-po)

## Mục tiêu
Trang `/documents/shipment/print-po/` ("Print Documents"): bỏ dải trên cùng (`data-interface-header`) chứa nút sáng/tối và ngôn ngữ; đưa hai nút đó lên cùng hàng với tiêu đề "Print Documents", canh phải, thẳng mép phải của khung nội dung. Các trang khác giữ nguyên. Không chép lại component nút — dùng lại `partials/interface_preferences.html` qua `{% include %}`.

## Quyết định
1. **Block/cờ trong `templates/base.html`**: đoạn header hiện có (`data-interface-header`) được gói trong block `page_interface_header` chứa `{% include "partials/interface_preferences.html" %}`. Trang print-po ghi đè block bằng rỗng → dải biến mất hoàn toàn, không còn div trống thừa. Các trang khác không override → giữ nguyên.
2. **Hàng tiêu đề trong `documents/templates/documents/print_po.html`**: `<header>` hiện có (`flex flex-col gap-1`) bọc thêm wrapper `flex items-center justify-between gap-4`: `<h1>` bên trái, div chứa hai nút qua `{% include "partials/interface_preferences.html" %}` bên phải. Các class Tailwind đều đã có trong `assets/css/input.css` → không thêm CSS mới; `static/css/app.css` là file build, không commit, không sửa.
3. **Menu ngôn ngữ không bị che/tràn**: menu `data-language-menu` là `absolute right-0` trong form `relative` (`data-language-menu-root`); mở sang trái từ mép phải của form, không chạm mép phải màn hình. Các phần tử cha (`header`, `main`, `#app-main`) không đặt `overflow: hidden`. z-index `z-50` giữ nguyên.
4. **Chỉ trang print-po**: block chỉ override ở `print_po.html`; import, statement, login không thay đổi.
5. **Responsive**: kiểm 1366 và 1920 (CSS px), sáng/tối, sidebar mở/thu; ảnh chụp 1093px tại `docs/screenshots/print-po/1093.png`.

## File dự kiến sửa
1. `templates/base.html` — tách block `page_interface_header` quanh include nút giao diện.
2. `documents/templates/documents/print_po.html` — override block (rỗng) + thêm nút vào hàng tiêu đề.
3. `docs/handoff.md` — cập nhật trạng thái.
4. `docs/decisions.md` — bổ sung D-021 (quyết định mới).
5. `docs/tasks/011-print-documents.md` — đánh dấu trạng thái xong (theo chủ dự án).

File KHÔNG đụng: `templates/partials/interface_preferences.html` (dùng lại, không chép), `assets/css/input.css` / `static/css/app.css` (không class mới), `db.sqlite3`, `.env`.

## Rủi ro
- Block rỗng trong Django template: hợp lệ, render bỏ qua.
- Dropdown ngôn ngữ: `right-0` quay về bên trong form; nếu form sát mép phải của `main` thì menu mở rộng sang trái — không tràn phải. Cần kiểm tại 1366/1920 với sidebar mở và thu.
- Dark mode: màu điều khiển qua `data-theme` trên `<html>`; include không đổi markup → palette áp dụng tự động.
- Trang render lại qua HTMX (`hx-post` cùng URL) — block giữ nguyên hành vi.

## Điều kiện xong (theo AGENTS.md)
1. Sửa 2 template trên.
2. `npm run assets:build` — xác nhận Tailwind build qua (không class mới).
3. `.\check.ps1` — lint, format, Django check, makemigrations --check, test. Lưu: test trình duyệt `VerifyUiBrowserTests` đã知 treo trên Chromium trước khi làm phiếu này, nằm ngoài phạm vi; nếu treo thì báo là lỗi cũ, không do thay đổi này.
4. `scripts/verify_ui.py /documents/shipment/print-po/ --width 1366 --no-screenshot` và `--width 1920 --no-screenshot`; rồi width 1093 lưu ảnh `docs/screenshots/print-po/1093.png`. Điều kiện: không cuộn ngang, không chữ tràn, không lỗi console/request, còn đường dẫn tới sidebar.
5. Dark mode + sidebar thu: kiểm thủ công trên server local đang chạy (`http://127.0.0.1:8000`) — bấm nút theme thành dark, thu sidebar, vào trang in chứng từ, đảm bảo hai nút vẫn cùng hàng, menu ngôn ngữ không bị che.
6. Commit cục bộ trên nhánh `agent/print-po-header` (không push); không commit `static/css/app.css`, `db.sqlite3`, `.env`.
7. Báo cáo cuối: đã làm gì, điểm lệch phiếu (nếu có), mục chờ xác nhận đã dùng mặc định (nếu có).

## Câu hỏi chưa resolve
- Không có câu hỏi nghiệp vụ; chưa dùng mặc định chờ xác nhận.
