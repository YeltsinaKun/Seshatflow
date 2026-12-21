# Nhật ký quyết định

Thêm mục mới ở cuối. Mỗi mục: mã, ngày, quyết định, lý do. Agent đọc file này trước khi đảo một hướng đã chốt. Đổi quyết định thì thêm mục mới nói rõ thay mục nào, không xóa mục cũ.

## D-001 (2026-12-21) Tách Docs Hub khỏi TMS
Đổi tên repo thành `docs-hub`, chuyển sang private. `docs/deferred/` và `docs/prototype/` chuyển sang nhánh `archive/tms`.
Lý do: Docs Hub giờ là một tool riêng cho nhân viên chứng từ, TMS cũ là dự án khác. Repo public chỉ để Claude đọc, mà kết nối GitHub của Claude chạy bằng tài khoản chủ dự án nên không cần public.

## D-002 (2026-12-21) Người dùng và nơi chạy
Tool dùng cho nhân viên chứng từ, chạy local trên máy Windows. Hiện chỉ chủ dự án dùng. Không cần server, phân quyền hay deploy.

## D-003 (2026-12-21) File quy tắc khách là dữ liệu, không phải code
File quy tắc là luật khi dùng. Claude đọc file trong chat (`skills/rules-sync.md`) và trả `rules/customers.yml` kèm bản tóm tắt. Chủ dự án duyệt rồi mới commit. App chỉ đọc YAML đã duyệt, không gọi AI lúc xử lý chứng từ.
Lý do: bảng alias viết cứng trong code buộc phải sửa code mỗi lần đổi khách. Để agent sửa logic mỗi lần quy tắc đổi là nguồn lệch giữa spec và code.

## D-004 (2026-12-21) Đáp án golden do người làm
Golden test dùng cặp (file đơn thô, bản chủ dự án đã tô và lập bảng kê bằng tay), đã ẩn danh. Agent không bao giờ sửa file đáp án.
Lý do: nếu agent sinh đáp án từ chính đầu ra của app thì test chỉ xác nhận app đang làm đúng cái nó đang làm, kể cả khi sai.

## D-005 (2026-12-21) Phân vai Claude và coder
Claude đọc repo, dựng logic, viết phiếu việc `docs/tasks/`. Codex và Antigravity viết code theo phiếu. Prompt cho coder chỉ là một dòng trỏ tới phiếu.

## D-006 (2026-12-21) Git
Agent commit cục bộ trên nhánh `agent/<tên-việc>`, không push. Chủ dự án xem diff rồi tự push và merge.

## D-007 (2026-12-21) Kiểm giao diện
Mặc định kiểm một cỡ: 1093 px chiều rộng CSS (màn 1366 vật lý, Windows scaling 125%). Bỏ yêu cầu bắt buộc 1920 và 390 px, và bỏ chụp ba ảnh mỗi màn. Chỉ chụp thêm khi chủ dự án yêu cầu. Ghi chú: ở scaling 150% chiều rộng CSS còn khoảng 911 px, thấp hơn ngưỡng 1024 px nên sidebar sẽ ẩn.
Lý do: tiết kiệm token, và người dùng làm việc trên máy Windows. Trạng thái: mặc định, chờ chủ dự án xác nhận thiết bị.

## D-008 (2026-12-21) Quan sát
App ghi nhật ký mỗi lần chạy (file, giờ, phiên bản quy tắc, số liệu tóm tắt). Chưa làm nút "Báo sai" vì mới có một người dùng.

## D-009 (2026-12-21) Mã quy tắc
Quy tắc nghiệp vụ có thể gắn mã trong spec và tên test để dễ lần ra, nhưng chưa có script ép buộc. Trạng thái: mặc định.
