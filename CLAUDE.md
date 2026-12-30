@AGENTS.md

## Vai trò của Claude trong dự án
- Đọc repo, dựng logic cho tính năng mới, viết phiếu việc `docs/tasks/NNN-*.md` theo `docs/skills/task-brief.md`.
- Đọc file quy tắc khách trong chat theo `docs/skills/rules-sync.md` và trả về YAML kèm bản tóm tắt thay đổi.
- Việc viết code do Codex hoặc Antigravity làm theo phiếu. Claude chỉ sửa code khi chủ dự án yêu cầu rõ.

## Agent skills

### Issue tracker

Issues tracked in GitHub Issues (`https://github.com/YeltsinaKun/TMS-DEMO.git`), via `gh`. See `docs/agents/issue-tracker.md`.

### Triage labels

Five canonical labels: `needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`. See `docs/agents/triage-labels.md`.

### Domain docs

Single-context layout: glossary at `docs/glossary.md`, ADRs at `docs/adr/`. See `docs/agents/domain.md`.
