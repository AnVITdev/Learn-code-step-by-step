# StepWise (`Learn code step by step`) — AGENTS.md

Đọc `SPEC.md` và `ARCHITECTURE.md` trước khi sửa code để giữ đúng phạm vi MVP.
Stack: Python 3.11+, FastAPI, SQLModel (SQLite dev / Supabase PostgreSQL prod), Jinja2 + HTML/JS nhẹ, `google-genai` (>= 3.5.0), `uv`.

## Lệnh
- Cài/đồng bộ gói: `uv sync`
- Chạy dev server: `uv run fastapi dev app/main.py`
- Chạy test (bắt buộc pass trước khi báo xong): `uv run pytest`
- Lint & format check: `uv run ruff check .`

## Quy ước
- Tách rõ tầng:
  - `app/db.py`, `app/models.py`: SQLModel & kết nối DB qua `DATABASE_URL`
  - `app/checker/`: AST safety validator, sandbox runner, error localizer
  - `app/tutor/`: state machine 4 mức, LLM router (Gemini/Groq/fallback), anti-leak guardrail
  - `app/data/problems.py`: ngân hàng 18 bài tập Python chuẩn hóa (6 chủ đề)
- API key (`GEMINI_API_KEY`, `GROQ_API_KEY`) chỉ đọc ở Backend qua biến môi trường.
- Mọi endpoint API giữ chuẩn JSON để sẵn sàng nối Next.js nếu mở rộng.

## Không được
- Tuyệt đối KHÔNG gửi `reference_solution`, `hidden_tests`, hoặc API key xuống HTML/JS frontend hay log.
- Tuyệt đối KHÔNG commit file `.env` hoặc file `.db` thật lên Git.
- Không dùng SDK/model Gemini cũ (`google-generativeai`, `gemini-1.5/2.0/2.5`); dùng `google-genai` (`client.interactions.create`, `gemini-3.5-flash-lite` / `gemini-4-hydrogen`).
- Không tự ý làm các tính năng thuộc mục "Không làm" trong `SPEC.md`.

## Bẫy đã gặp (chi tiết xem `PITFALLS.md`)
- PowerShell 5.1: dùng here-string `@' ... '@ | python -` thay vì `python -c "..."` có escape ngoặc kép.
- Render Free ephemeral disk: luôn cấu hình `DATABASE_URL` qua env để lên production dùng Supabase Postgres thay cho SQLite cục bộ.
- Judge0 RapidAPI Free chỉ ~50 req/day: dùng Python AST + isolated subprocess sandbox nội bộ để demo & test mượt, $0.
- Luôn kiểm tra code sinh viên bằng AST trước khi chạy subprocess và khóa timeout ngắn (<= 2s).
