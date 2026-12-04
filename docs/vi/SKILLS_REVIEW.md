# Review Chi Tiết Toàn Bộ Skills Đã Sử Dụng — StepWise

> Tài liệu tổng hợp nội dung bên trong, nguồn gốc, kết quả audit bảo mật và vai trò của từng skill trong dự án **StepWise (`Learn code step by step`)**.

---

## 1. 10 Skills Từ GitHub (`stepwise/.agents/skills/`)

*(Tất cả đều là tài liệu thuần Markdown/YAML, không chứa script chạy ngầm khi cài đặt).*

| # | Tên Skill | Nguồn GitHub | Cấu trúc bên trong | Nội dung & Quy tắc cốt lõi | Vai trò trong StepWise |
|---|---|---|---|---|---|
| 1 | `fastapi` | `fastapi/fastapi` | `SKILL.md` (358 dòng) + 8 file `references/` (`dependencies.md`, `pydantic.md`, `responses.md`, `streaming.md`, `path-operations.md`, `parameter-models.md`, `other-tools.md`, `fastapi-cloud.md`) | Chuẩn hóa `Annotated[..., Depends(...)]`, dùng `response_model` / return type để lọc dữ liệu nhạy cảm khỏi JSON, `fastapi dev`/`run`, Pydantic v2 không dùng `...` hay `RootModel`. | Xây dựng toàn bộ REST API & lifespan trong `app/main.py` |
| 2 | `sqlmodel` | `fastapi/sqlmodel` | `SKILL.md` (205 dòng) | Dùng `SQLModel, table=True`, tách schema API riêng với bảng DB, `datetime.now(UTC)` (`UTCDateTime` cho cả SQLite/Postgres), `session.exec(select(...))` thay `session.query`. | Thiết kế 4 bảng DB & kết nối `DATABASE_URL` (`app/models.py`, `app/db.py`) |
| 3 | `modern-python` | `trailofbits/skills` | `SKILL.md` (333 dòng) + 9 file `references/` + `templates/` *(đã loại bỏ `hooks/*.sh` Unix khi audit)* | Ép dùng `uv add` / `uv sync` / `uv run` (không kích hoạt venv thủ công), dùng `[dependency-groups]` (PEP 735) cho dev tools, cấu hình `ruff` & `pytest`. | Quản lý môi trường `uv`, `pyproject.toml`, lint `ruff`, test `pytest` |
| 4 | `security-best-practices` | `openai/skills` | `SKILL.md` (86 dòng) + 2 file `references/` (`python-fastapi-web-server-security.md` 1.036 dòng, `javascript-general-web-frontend-security.md`) | Chuẩn `MUST/SHOULD` cho FastAPI: tắt `debug=True`/`--reload` khi deploy, không dùng ID tự tăng lộ số lượng (dùng UUID), chống XSS/SSTI, bảo vệ secrets/CORS. | Bảo mật API, UUID cho `session_id`, dùng `textContent` tránh XSS |
| 5 | `ai-prompt-engineering-safety-review` | `github/awesome-copilot` | `SKILL.md` (230 dòng) | Khung đánh giá 8 chiều cho prompt AI: An toàn, Thiên kiến, Chống Prompt Injection & rò rỉ system prompt, Hiệu quả token, Kiểm thử biên. | Thiết kế & rà soát system prompt gia sư Socratic + bộ 20 ca test Guardrail |
| 6 | `frontend-design` | `anthropics/skills` | `SKILL.md` (71 dòng) + `LICENSE.txt` | Nguyên tắc thiết kế có chủ đích: typography rõ, tương phản tốt, tránh mẫu "AI slop", viết copy ngắn gọn theo hành động người dùng. | Giao diện Workspace 2 cột (`workspace.html`) & Dashboard (`dashboard.html`) |
| 7 | `verification-before-completion` | `obra/superpowers` | `SKILL.md` (120 dòng) | "Iron Law": cấm tuyên bố xong/pass nếu chưa chạy lại lệnh kiểm chứng đầy đủ (`pytest`, `ruff`, chạy server thật) trong chính lượt hiện tại. | Ép chạy `ruff` + `pytest` + live Uvicorn smoke test trước mỗi mốc |
| 8 | `ponytail` | `dietrichgebert/ponytail` | `SKILL.md` (52 dòng) | Tư duy "Lazy senior dev": viết diff ngắn nhất giải quyết trọn vẹn bài toán, dùng thư viện chuẩn, không đẻ abstraction thừa, nhưng không cắt bảo mật & test. | Giữ code gọn, tách module vừa đủ, không over-engineer |
| 9 | `grilling` | `mattpocock/skills` | `SKILL.md` (30 dòng) | Hỏi vặn theo cây quyết định từng vòng (`❓ Q[N]` + `➡️ Đề xuất`), tự tìm sự thật trong repo trước, chỉ hỏi người dùng các quyết định chưa chốt. | Làm nền tảng cho vòng hỏi vặn chuyên gia (`GRILL_LOG.md`) |
| 10 | `spec-driven-development` | `addyosmani/agent-skills` | `SKILL.md` (307 dòng) | Quy trình có cổng kiểm duyệt `SPECIFY -> PLAN -> TASKS -> IMPLEMENT`, nêu rõ giả định và ranh giới (`Always do / Ask first / Never do`) trước khi code. | Chuẩn hóa `SPEC.md` & ranh giới không làm trước khi code |

---

## 2. Skill Hệ Thống Đã Kết Hợp
- **`gemini-api-dev`** (từ `google-gemini/gemini-skills`, đã cài sẵn trong plugin `gemini-api`):
  - *Nội dung chính*: Bắt buộc dùng SDK mới `google-genai >= 3.5.0` (`client.interactions.create(...)`) và model hiện hành (`gemini-3.5-flash-lite` / `gemini-4-hydrogen`); cảnh báo `google-generativeai` & `gemini-1.5/2.0/2.5` đã deprecated; lưu ý Gemini 3.6+/4 bỏ qua `temperature`, `top_p`, `top_k` trong `generation_config`.

---

## 3. 4 Custom Skills Thiết Kế Riêng Cho StepWise

| Tên Skill | Đường dẫn | Nhiệm vụ chuyên biệt |
|---|---|---|
| `stepwise-spec-architect` | `.agents/skills/stepwise-spec-architect/SKILL.md` | Chuẩn hóa `SPEC.md` 4 mục (Người dùng, Luồng chính, Dữ liệu cần lưu, Không làm) & `ARCHITECTURE.md` theo Slide 21–26. |
| `stepwise-skeleton-builder` | `.agents/skills/stepwise-skeleton-builder/SKILL.md` | Quy trình dựng bản chạy thông luồng chính `2-skeleton` (Workspace ↔ FastAPI ↔ AST/Sandbox ↔ State Machine ↔ Guardrail ↔ DB) có offline fallback. |
| `stepwise-feature-guardrail` | `.agents/skills/stepwise-feature-guardrail/SKILL.md` | Quy trình 5 bước mỗi tính năng (`Explore → Plan → Code → Verify → Commit`), khóa cứng thứ tự 4 nấc, Effort Gate & chống lộ đáp án. |
| `stepwise-expert-grill` | `.agents/skills/stepwise-expert-grill/SKILL.md` | Đóng vai Hội đồng 4 chuyên gia (Sư phạm Socratic, Red-Team AI Security, Systems Architect, BGK SoDiTEC) liên tục đặt câu hỏi phản biện qua từng mốc. |
