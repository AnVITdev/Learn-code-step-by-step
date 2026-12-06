## Tóm tắt thay đổi (Summary)
<!-- Mô tả ngắn gọn nội dung PR này giải quyết vấn đề gì -->

## Loại thay đổi (Type of Change)
- [ ] Tính năng mới (`feat`)
- [ ] Sửa lỗi (`fix`)
- [ ] Bảo mật / Guardrail / Sandbox (`security`)
- [ ] Tài liệu / CI / Cấu hình (`docs` / `chore`)

## Checklist bắt buộc trước khi Merge
- [ ] Đã đọc `SPEC.md` và `AGENTS.md` để giữ đúng kiến trúc phân tầng.
- [ ] Chạy `uv run ruff check .` không có lỗi lint.
- [ ] Chạy `uv run pytest -q` pass 100% test suite.
- [ ] Tuyệt đối KHÔNG làm lộ `reference_solution`, `hidden_tests`, hoặc API key ra HTML/JS/API response hay log.
- [ ] Không commit file `.env` hoặc file database `.db`.
