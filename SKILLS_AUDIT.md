# Báo Cáo Tìm Kiếm & Kiểm Tra Bảo Mật Skills (`/find-skills`)

> Thực hiện theo hướng dẫn `find-skills` + Cảnh báo bảo mật Slide 37 ("Đọc `SKILL.md` và mọi script trước khi cài — 157/98.380 skill cộng đồng chứa mã độc").

## 1. Các Skills Uy Tín Đã Chọn & Audit (Trong `.agents/skills/`)

| Skill | Nguồn GitHub | Độ uy tín (Stars / License) | Kết quả kiểm tra bảo mật | Vai trò trong dự án |
|---|---|---|---|---|
| `fastapi` | `fastapi/fastapi` | 105.2K stars · MIT (Chính chủ) | Chỉ có `SKILL.md` + `references/*.md`. Không script, không lệnh nguy hiểm. | Viết API FastAPI hiện đại (`Annotated`, Pydantic v2, responses) |
| `sqlmodel` | `fastapi/sqlmodel` | 18.7K stars · MIT (Chính chủ) | Chỉ có `SKILL.md`. Không script (regex `exec(` là hàm `session.exec()` của SQLModel). | Thiết kế DB SQLite/Supabase Postgres (`UTCDateTime`, `session.exec`) |
| `modern-python` | `trailofbits/skills` | 8.6K stars · CC-BY-SA-4.0 (Trail of Bits) | **Audit sâu**: Repo gốc có `hooks/*.sh` cho Unix -> **đã loại bỏ `hooks/`**, chỉ lấy `skills/modern-python/` thuần Markdown/YAML templates. | Quản lý `uv`, `pyproject.toml`, `ruff`, `pytest` |
| `security-best-practices` | `openai/skills` | 29.3K stars (OpenAI chính chủ) | Thuần Markdown. Chỉ copy 2 reference đúng stack (`python-fastapi-web-server-security.md`, `javascript-general-web-frontend-security.md`) để tránh bloat context. | Bảo mật FastAPI, chống lộ secrets, CORS, input validation |
| `ai-prompt-engineering-safety-review` | `github/awesome-copilot` | 41.8K stars · MIT (GitHub chính chủ) | Thuần Markdown (`SKILL.md`). Không script. | Rà soát prompt gia sư 4 mức & chống prompt injection |
| `frontend-design` | `anthropics/skills` | 203.9K stars (Anthropic chính chủ) | Thuần Markdown + `LICENSE.txt`. | Thiết kế giao diện Workspace 2 cột có bản sắc, không template nhàm |
| `verification-before-completion` | `obra/superpowers` | 332.1K stars · MIT (Tác giả gốc) | Thuần Markdown (`SKILL.md`). | Ép kiểm chứng bằng `pytest` + chạy thật trước khi báo xong |
| `ponytail` | `dietrichgebert/ponytail` | MIT · nhắc tại Slide 38 | Thuần Markdown (`SKILL.md`, 3.5KB). | Giữ diff code tối thiểu, tránh over-engineering |
| `grilling` | `mattpocock/skills` | 338.4K stars · MIT (nhắc tại Slide 22) | Thuần Markdown (`SKILL.md`). | Phỏng vấn thiết kế theo cây quyết định từng vòng |
| `spec-driven-development` | `addyosmani/agent-skills` | 122.4K stars · MIT | Thuần Markdown (`SKILL.md`). | Viết `SPEC.md` và rà soát boundary trước khi code |

*Kết hợp thêm skill đã cài sẵn trên máy*: `gemini-api-dev` (từ `google-gemini/gemini-skills`, 5K stars, Apache-2.0) — giúp phát hiện kịp thời quy tắc dùng `google-genai` mới (`client.interactions.create`, `gemini-3.5-flash-lite` / `gemini-4-hydrogen`) thay cho SDK cũ đã deprecated.

## 2. Các Skill / Repo Đã Loại Bỏ Khi Kiểm Tra
- **`101-skills/superpowers`, `magentosh/superpowers`, `skills-shell/superpowers`, `qu-skills/superpowers`, `bankai-skills/superpowers`...**: Phát hiện sao chép hàng loạt repo `obra/superpowers` và thổi phồng lượt cài ảo cho các skill không liên quan (`ai-video-generation`, `twitter-automation`). **Đã loại bỏ hoàn toàn**, chỉ dùng repo gốc `obra/superpowers`.

## 3. Bộ 4 Custom Skills Tự Tạo Cho Dự Án StepWise
Để duy trì nhiều skill làm từng mảng riêng biệt hiệu quả nhất mà không gây loãng context:
1. `.agents/skills/stepwise-spec-architect` — Chuẩn hóa `SPEC.md` (4 mục, nhấn mạnh "Không làm") & `ARCHITECTURE.md`.
2. `.agents/skills/stepwise-skeleton-builder` — Dựng bản Walking Skeleton chạy thông luồng chính từ đầu đến cuối (`2-skeleton`).
3. `.agents/skills/stepwise-feature-guardrail` — Quy trình 5 bước mỗi tính năng (`Explore → Plan → Code → Verify → Commit`) cho AST Checker, Sandbox, State Machine 4 mức & Anti-Leak Guardrail.
4. `.agents/skills/stepwise-expert-grill` — Chuyên gia EdTech Socratic + AI Security + Systems + BGK SoDiTEC liên tục hỏi vặn phản biện qua từng mốc.
