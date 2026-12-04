# Tiến Độ Dự Án — StepWise (`Learn code step by step`)

> Cập nhật liên tục sau mỗi bước hoàn thành theo quy trình Slide Vibecoding (trang 21) & Lộ trình Proposal Hackathon SoDiTEC (Chung kết: 24/12/2026).

## Tổng quan cột mốc
| Giai đoạn (Slide 21 / Proposal) | Tag / Mốc | Trạng thái | Ghi chú kết quả |
|---|---|---|---|
| Đọc Đề thi, Proposal & Slide Vibecoding | Input Analysis | ✅ Hoàn thành | Chốt Hướng 3: Hướng dẫn thực hành từng bước; mục tiêu vượt trội AI thường & chạy Free Tier |
| Tìm kiếm & Audit bảo mật Skills (`/find-skills`) | Skills & Setup | ✅ Hoàn thành | Đã audit 10 skill uy tín + tạo 4 skill riêng trong `.agents/skills/`; ghi nhận tại `SKILLS_AUDIT.md` |
| Tạo file Tiến độ & Ghi chú Cản trở/Lỗi | Tracking | ✅ Hoàn thành | Duy trì sống `PROGRESS.md` và `PITFALLS.md` |
| Viết `SPEC.md` (4 mục chuẩn) | `0-spec` | ✅ Hoàn thành | Chốt Người dùng, Luồng chính (+ Step Trace & Effort-Gating), Dữ liệu, Không làm |
| Thiết kế Kiến trúc & So sánh 2 Stack (`ARCHITECTURE.md`) | `0-spec` | ✅ Hoàn thành | Sơ đồ text 6 bước, 3 bảng DB, 8 endpoints, so sánh 2 stack chọn FastAPI API-first |
| Khởi tạo Repo, `AGENTS.md`, `uv`, `.gitignore` | `1-init` | ✅ Hoàn thành | Đã tạo `pyproject.toml`, `.gitignore`, `.env.example`, `AGENTS.md`, `uv sync` & `git init` (tag `1-init`) |
| Chạy thông luồng chính (Walking Skeleton) | `2-skeleton` | ✅ Hoàn thành | Đã nối thông Workspace 2 cột ↔ FastAPI ↔ AST/Sandbox/Trace ↔ State Machine 4 nấc + Effort Gate ↔ Gemini/Groq/Fallback + Guardrail ↔ SQLite. `pytest` 1/1 pass, `ruff` sạch, server HTTP 200 OK (tag `2-skeleton`) |
| Xây dựng tính năng cốt lõi & Kiểm thử | `3-feature` | ✅ Hoàn thành | Đủ 18 bài tập 6 chủ đề (`reference_solution` pass 100% sandbox), Guardrail chặn 20/20 ca prompt injection + hậu kiểm đầu ra, Effort Gate chống sửa khoảng trắng, Execution Trace, Dashboard Giảng viên `/dashboard`, 31/31 pytest pass & Ruff sạch (tag `3-feature`) |
| Kiểm thử người dùng thật & Red-team (17/12–20/12) | `4-user-test` | ⏳ Kế hoạch | Test với Gemini Free API key thật, test 10–15 sinh viên, rà deploy Render + Supabase |
| Rà soát, hoàn thiện & Pitching Day (24/12/2026) | `5-demo` | ⏳ Kế hoạch | Deploy thật + quay video demo 3 tình huống + trả lời phản biện BGK (`GRILL_LOG.md`) |

## Nhật ký chi tiết theo phiên
- **2026-12-04 01:37**: Hoàn tất đọc đề thi, Proposal StepWise, Slide Vibecoding 101 (58 trang). Tìm kiếm & kiểm tra bảo mật skill qua `npx skills find` + sparse git clone; phát hiện và loại bỏ clone spam; cài 10 skill sạch + tạo 4 skill tùy biến trong `.agents/skills/`. Lập `SKILLS_AUDIT.md`, `PROGRESS.md`, `PITFALLS.md`.
- **2026-12-04 01:40**: Hoàn thành pha `0-spec`: viết `SPEC.md` và `ARCHITECTURE.md`.
- **2026-12-04 01:42**: Hoàn thành pha `1-init`: `AGENTS.md`, `.gitignore`, `.env.example`, `pyproject.toml`, đồng bộ `uv`, `git init` & tag `1-init`.
- **2026-12-04 01:48**: Hoàn thành pha `2-skeleton`: nối thông Workspace 2 cột, FastAPI, AST/Sandbox/Trace, State Machine 4 nấc + Effort Gate, Gemini/Groq/Deterministic Router, Guardrail chống lộ đáp án, tag `2-skeleton`.
- **2026-12-04 01:52**: Hoàn thành pha `3-feature`: mở rộng 18 bài tập chuẩn 6 chủ đề, nâng cấp Guardrail tiếng Việt không dấu/giả danh/hậu kiểm code, thêm Dashboard Giảng viên `/dashboard` + Progress Bar sinh viên; chạy `pytest` 31/31 pass, `ruff` sạch, smoke-test live Uvicorn server pass 3 kịch bản demo. Khởi tạo `GRILL_LOG.md` với vòng hỏi vặn chuyên gia #1.
- **2026-12-04 10:10**: Hoàn thành **Đột phá V2** (Mini Verification Question cho cả 18 bài, Paste Telemetry, tô đỏ dòng lỗi trong editor, siết Guardrail chặn `return`/comprehension 1 dòng, thêm `resource.setrlimit` cho Linux sandbox) — `32/32` pytest pass & Ruff sạch. Tách riêng toàn bộ repo sạch vào thư mục `stepwise/` để sẵn sàng đẩy lên GitHub.
