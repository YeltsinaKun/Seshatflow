<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/seshatflow-banner-A-readme-dem.png">
  <img alt="Seshatflow" src="docs/images/seshatflow-banner-B-readme-sang.png">
</picture>
# Seshatflow

Seshatflow là công cụ nội bộ hỗ trợ nhân viên chứng từ kho vận xử lý file đơn Excel, chứng từ PO/BB và bảng kê giao hàng. Ứng dụng chạy local trên Windows, dùng Django, SQLite, HTMX và Tailwind CSS.

## Chức năng hiện tại

- Đăng nhập và đăng xuất; mọi trang yêu cầu đăng nhập. Không có đăng ký công khai.
- Import file đơn Excel đã sơ lý: hỗ trợ alias cột, bỏ dòng Total và đọc nhiều sheet.
- Tô màu PO/BB theo quy tắc khách hàng.
- In PO theo Delivery được tô đỏ.
- Lập bảng kê giao hàng theo từng sheet.
- Hiển thị checklist để nhân viên tự kiểm tra; ứng dụng không tự thực hiện các bước trong checklist.
- Giao diện có tiếng Anh và tiếng Việt, cùng các chế độ giao diện System, Light và Dark.

Việc phân tuyến HCM/MK và chuẩn bị sheet đầu vào vẫn làm thủ công; ứng dụng chưa tự phân tuyến.

## Yêu cầu

- Python 3.13.
- Node.js 22+ và npm để build CSS Tailwind.

Không cần Docker hoặc cài riêng database server.

## Cài đặt và chạy trên Windows

Mở PowerShell tại thư mục dự án, chạy:

~~~powershell
py -3.13 -m venv .venv
Copy-Item .env.example .env
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
npm install
npm run assets:build
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py createsuperuser
.\.venv\Scripts\python.exe manage.py runserver
~~~

Tạo tài khoản ở bước `createsuperuser`. Khi server báo đang chạy, mở http://127.0.0.1:8000 và đăng nhập. Database SQLite được tạo trong thư mục dự án.

Để chạy lại lần sau:

~~~powershell
.\.venv\Scripts\python.exe manage.py runserver
~~~

## Kiểm tra

Chạy đầy đủ lint, format, test và kiểm tra cấu hình:

~~~powershell
.\check.ps1
~~~

Chạy test cho app Documents:

~~~powershell
.\.venv\Scripts\python.exe manage.py test documents
~~~

Kiểm giao diện một màn ở 1093 px (cần cài dependencies trong `requirements-dev.txt` và Chromium cho Playwright):

~~~powershell
.\.venv\Scripts\python.exe scripts\verify_ui.py /documents/shipment/statement/
~~~

## Build lại CSS

Sau khi đổi CSS hoặc thêm utility class vào template:

~~~powershell
npm run assets:build
~~~

HTMX được đóng gói local; app không cần tải HTMX từ CDN khi chạy.

## Tài liệu

- `docs/documents-spec.md`: phạm vi và luồng xử lý.
- `docs/documents-import-spec.md`: import file đơn.
- `docs/documents-po-bb-spec.md`: tô màu PO/BB.
- `docs/documents-po-print-spec.md`: in PO.
- `docs/documents-statement-spec.md`: bảng kê giao hàng.
- `docs/documents-manual-checklist.md`: checklist thủ công.
- `docs/ui-spec.md` và `docs/design-system.md`: quy tắc giao diện và thiết kế.
