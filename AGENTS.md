# Quy ước dự án Docs Hub

Docs Hub là tool nội bộ cho nhân viên chứng từ kho vận: import file đơn Excel, tô màu PO/BB, lập bảng kê giao hàng. Chạy local trên Windows. Người dùng hiện tại: chủ dự án.

## Đọc gì trước
- Bắt đầu ở `docs/INDEX.md`. Chỉ mở file nó chỉ tới cho việc đang làm.
- Đầu phiên đọc `docs/handoff.md`. Trước khi đổi một hướng đã chốt, đọc `docs/decisions.md`.
- Việc có phiếu: đọc `docs/tasks/NNN-*.md` và làm đúng phiếu. Cần phiếu khi đụng quy tắc nghiệp vụ, đổi schema, hoặc sửa quá 3 file. Việc nhỏ hơn làm thẳng.

## Nguồn sự thật (theo thứ tự)
1. `rules/customers.yml` (khi đã có): dữ liệu theo khách (ai mang PO, BB, alias tên). Nó là luật khi dùng.
2. Spec trong `docs/`: logic xử lý (cách tô, cách tính, báo cáo gì).
3. Hai bên mâu thuẫn, hoặc file quy tắc không đọc được: **dừng và báo, không đoán**.
4. Đáp án golden `tests/golden/**/expected*` do chủ dự án làm tay. **Không bao giờ sửa.** Test lệch đáp án thì sửa code.
- `rules/customers.yml` đã có (bản đầu 2026-12-21) nhưng app chưa đọc nó. Cho tới khi có phiếu cho app đọc file này, bảng alias trong `docs/documents-po-bb-spec.md` §3 vẫn là hiện hành. Mục nào trong YAML ghi `CHỜ QUYẾT ĐỊNH` hoặc `CẦN TÁCH`: dừng và hỏi, không tự chọn.

## Quyền của agent
- **Tự làm:** sửa code app, viết test, chạy check và script đọc file, cập nhật `docs/handoff.md` và `docs/decisions.md`.
- **Hỏi trước:** thêm thư viện, đổi schema hay tạo migration, sửa `rules/customers.yml` hoặc quy tắc nghiệp vụ trong spec, xóa file, sửa `AGENTS.md`.
- **Không bao giờ:** đọc hay sửa `.env`, `db.sqlite3`, file Excel thật ngoài `tests/golden/`; `git push` hoặc `--force`; đưa secret vào bất kỳ file nào.
- Git: commit cục bộ trên nhánh `agent/<tên-việc>`. Không push. Chủ dự án xem diff rồi tự push và merge.

## Xong nghĩa là
1. `.\check.ps1` qua. Báo kết quả, không báo xong khi chưa qua.
2. Golden test qua (khi đã có).
3. Đổi giao diện: chạy `verify-ui` (kiểm 911, 1093, 1366, 1536, 1920 px) và chụp một ảnh ở 1093 px vào `docs/screenshots/<tên-màn>/`. Giao diện phải tự thích ứng theo chiều rộng, không làm riêng cho một cỡ.
   - `verify-ui` không đo căn hàng. Đổi form thì có test đo chiều cao và đỉnh các ô cùng hàng; mở ảnh 1093px ra xem và ghi trong báo cáo đã kiểm điểm nào.
4. Cập nhật `docs/handoff.md`; có quyết định mới thì thêm vào `docs/decisions.md`.
5. Báo cáo cuối, ngắn: đã làm gì, mục "chờ xác nhận" nào đã dùng mặc định, chỗ nào code lệch phiếu.

## Tiết kiệm token
- Không đọc nguyên file Excel. Xem cấu trúc: `python scripts/xlsx_peek.py <file>`. So kết quả với đáp án: `python scripts/xlsx_diff.py <thực tế> <mong đợi>`.
- Không mở: `package-lock.json`, `static/css/app.css`, `static/vendor/`, `db.sqlite3`, `docs/screenshots/`, `reports/`.
- Khi đang làm, chạy test theo module (`python manage.py test documents.tests_statement`). `check.ps1` đầy đủ chạy một lần lúc cuối.
- Lệnh in dài thì chỉ lấy phần cuối hoặc phần lỗi.
- `.\check.ps1` mặc định in gọn; `-Full` in đầy đủ.
- `-Only <lint|format|check|makemigrations|test|golden|deploy>` chạy một bước khi đang làm; kết quả `PARTIAL` không thay cho `.\check.ps1` đầy đủ trước khi báo xong.

## Stack và lệnh
- Python 3.13, Django 5.2, SQLite (`db.sqlite3`), Django templates, HTMX 2, Tailwind CSS 4 CLI. App chính: `documents`.
- Cài: `python -m pip install -r requirements.txt` và `npm install && npm run assets:build`
- DB: `python manage.py migrate`. Chạy: `python manage.py runserver`. Tài khoản: `python manage.py createsuperuser`
- Test: `python manage.py test`. Lint: `ruff check .`. Format: `ruff format --check .`

## Quy ước kỹ thuật
- Giao diện: Django templates và views; HTMX gửi và nhận HTML fragment. Quy tắc giao diện ở `docs/ui-spec.md` và `docs/design-system.md`.
- Template dùng component chung `.btn` (kèm biến thể), `.field`, `.select`, `.checkbox` và icon Lucide trong `templates/components/icons/`; cờ ngôn ngữ và logo giữ nguyên. Nếu thiếu component hoặc icon, thêm trạng thái mẫu ở `/dev/components/` trước khi dùng.
- Không đặt utility display (`block`, `flex`, `grid`...) lên phần tử `.btn`, `.select`, `.checkbox`; bố cục đặt ở phần tử cha. Ngoại lệ: ẩn/hiện bằng `hidden`.
- Mọi trang và thao tác ghi yêu cầu đăng nhập. Mọi form POST có CSRF token, không tắt CSRF.
- Không dùng `|safe` hay `mark_safe` với dữ liệu người dùng.
- Xuất Excel: ô văn bản bắt đầu bằng `=`, `+`, `-`, `@` phải vô hiệu hóa công thức.
- Đổi schema phải kèm migration.
- Không commit `db.sqlite3`, `.env`, secret, assets build sinh ra, file Excel thật ngoài `tests/golden/`.
- Không dùng dữ liệu mẫu trong code. Dữ liệu test tạo trong test case hoặc lấy từ `tests/golden/`.
- Mục đánh dấu **(chờ xác nhận)** trong spec: dùng mặc định và ghi rõ trong báo cáo cuối. Không tự đổi quy tắc nghiệp vụ.

## Phạm vi hiện tại
- Đăng nhập và đăng xuất, không có đăng ký công khai.
- Import file đơn Excel đã sơ lý (alias cột, bỏ dòng Total, nhiều sheet).
- Tô màu PO/BB theo `docs/documents-po-bb-spec.md`.
- In PO theo Delivery tô đỏ theo `docs/documents-po-print-spec.md`.
- Bảng kê giao hàng theo từng sheet theo `docs/documents-statement-spec.md`.
- Checklist thủ công theo `docs/documents-manual-checklist.md`. App chỉ nhắc, không tự làm.

## Ngoài phạm vi
- Orders, Dispatch, lãi/lỗ, Dashboard, Vehicles, Drivers, Customers, Reports. Phần TMS cũ nằm ở nhánh `archive/tms`.
- Phân tuyến HCM/MK tự động, số lượng chứng từ cần in, tracking, bản đồ, thanh toán, đa người dùng, SPA.

## Agent skills

### Issue tracker

Cong viec quan ly bang `docs/tasks/NNN-*.md`, khong dung GitHub Issues. Xem cac phieu viec trong `docs/tasks/`.

### Domain docs

Layout mot nguon ngu: glossary tai `docs/glossary.md`, quyet dinh tai `docs/decisions.md` (file). Xem `docs/agents/domain.md`.
