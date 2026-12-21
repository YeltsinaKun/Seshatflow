# Áp dụng bộ harness v1 vào repo

Mình chỉ có quyền đọc repo, nên các bước dưới đây bạn tự chạy. Làm trên nhánh mới, xem diff rồi mới merge.

## Bộ file này gồm gì
| Đường dẫn | Việc |
|---|---|
| `AGENTS.md` | **Thay** file cũ |
| `CLAUDE.md` | **Thay** file cũ |
| `docs/INDEX.md`, `glossary.md`, `decisions.md`, `handoff.md`, `design-system.md` | Mới |
| `docs/skills/*.md` (6 file) | Mới |
| `docs/tasks/_TEMPLATE.md`, `001`, `002`, `003` | Mới |
| `rules/README.md`, `tests/golden/README.md` | Mới (thư mục chưa có dữ liệu) |
| `scripts/xlsx_peek.py`, `scripts/xlsx_diff.py` | Mới, đã chạy thử |

## Bước 1. Tách TMS cũ ra nhánh archive
Chạy ở nhánh chính của bạn (thay `main` nếu tên khác):
```powershell
git checkout main
git checkout -b archive/tms
git push origin archive/tms
git checkout main
git checkout -b chore/harness-v1
git rm -r docs/deferred docs/prototype
```
Nhánh `archive/tms` giữ nguyên mọi thứ như hiện tại. Cần xóa hẳn thì xóa nhánh đó sau.

## Bước 2. Chép bộ file
Giải nén zip vào thư mục gốc repo, ghi đè `AGENTS.md` và `CLAUDE.md`.

## Bước 3. Thêm vào `.gitignore`
```
*.xlsx
!tests/golden/**/*.xlsx
reports/
```
Dòng đầu chặn mọi file Excel mới trừ bộ golden. File Excel đã được theo dõi từ trước không bị ảnh hưởng; kiểm bằng `git ls-files "*.xlsx"`.

## Bước 4. Chạy kiểm
```powershell
.\check.ps1
```
Bộ file này không đổi code app, nên `check.ps1` phải qua như trước. Nếu không qua thì báo mình.

## Bước 5. Commit
```powershell
git add -A
git commit -m "Harness v1: AGENTS.md, docs index, skills, task briefs, xlsx scripts"
```

## Bước 6. Đổi tên và chuyển private
Trên GitHub: Settings → đổi tên repo thành `docs-hub`; Danger Zone → Change visibility → Private.
Sau đó nhắn mình đọc thử một file. Nếu không đọc được repo private thì cần cấp lại quyền cho kết nối GitHub của Claude. Mình chưa kiểm chứng điều này.

## Bước 7. Kiểm lịch sử có lộ dữ liệu thật không
```powershell
git log --all --name-only --pretty=format: -- "*.xlsx" "*.sqlite3" ".env" | Sort-Object -Unique
```
Có file thật bị commit từ trước thì repo public đã để lộ: đổi mật khẩu liên quan và cân nhắc xóa lịch sử.

## Việc cần bạn xác nhận (mình không tự quyết)
1. **Cỡ kiểm giao diện:** mặc định 1093 px (màn 1366, scaling 125%). Scaling 150% ra khoảng 911 px, thấp hơn 1024 px nên sidebar ẩn. Bạn dùng scaling nào? (D-007)
2. **Màu mục đang mở của sidebar:** `ui-spec.md` ghi `bg-blue-50 text-blue-600`, code thật dùng màu cam `primary`. Sửa spec theo code hay ngược lại?
3. **Font Inter:** `ui-spec.md` nói dùng nhưng code chưa khai báo font.
4. **Thuật ngữ:** điền các chỗ dấu "?" trong `docs/glossary.md` (BB là gì, MK là gì). Phần "xác nhận" là mình đoán.
5. **Thư viện mới:** phiếu 001 cần Playwright và axe-core. Đó là mục "hỏi trước".

## Những thay đổi so với `AGENTS.md` cũ
- Thêm thứ tự nguồn sự thật (file quy tắc, spec, rồi dừng và báo), `rules/`, `tests/golden/`.
- Thêm ba bậc quyền (tự làm, hỏi trước, không bao giờ) và quy tắc git (commit cục bộ trên `agent/*`, không push).
- Quy tắc chụp ảnh: từ ba ảnh (1920, 1366, 390 px) xuống một ảnh ở 1093 px.
- Bỏ dòng cấm đưa thông tin đăng nhập e-invoice và AEON, thay bằng quy tắc chung về secret (cổng e-invoice không cần đăng nhập).
- Thêm mục tiết kiệm token (script đọc Excel, danh sách file không mở, chạy test theo module).
- Cập nhật phạm vi: TMS cũ ở nhánh `archive/tms`.

## Chưa làm
- Script ẩn danh file Excel, script `verify_ui.py` (phiếu 001), `check.ps1` gọn (phiếu 003), tách `base.html` (phiếu 002).
- `rules/customers.yml`: cần file quy tắc mới nhất, chạy `skills/rules-sync.md` trong chat.
- Nhật ký mỗi lần chạy của app (D-008) và việc app đọc `customers.yml`: cần phiếu riêng sau khi có file quy tắc.
- Cấu hình chặn đọc file ở Codex và Antigravity: mình không biết cú pháp của hai công cụ này, bạn tự kiểm. Lớp dùng chung là mục "Tiết kiệm token" trong `AGENTS.md`.
