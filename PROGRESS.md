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
| Xây dựng tính năng cốt lõi & Kiểm thử | `3-feature` | 🔄 Đang làm | Mở rộng đủ 18 bài tập 6 chủ đề, nâng cấp Guardrail + bộ 20 ca Red-Team, Dashboard Giảng viên `/dashboard`, progress bar sinh viên |
| Kiểm thử người dùng thật & Red-team (17/12–20/12) | `4-user-test` | ⏳ Kế hoạch | 20 câu prompt injection, 20 ca lỗi biên, 10–15 sinh viên |
| Rà soát, hoàn thiện & Pitching Day (24/12/2026) | `5-demo` | ⏳ Kế hoạch | Deploy thật + quay video demo 3 tình huống |

## Nhật ký chi tiết theo phiên
- **2026-12-04 01:37**: Hoàn tất đọc đề thi, Proposal StepWise, Slide Vibecoding 101 (58 trang). Tìm kiếm & kiểm tra bảo mật skill qua `npx skills find` + sparse git clone; phát hiện và loại bỏ clone spam; cài 10 skill sạch + tạo 4 skill tùy biến trong `.agents/skills/`. Lập `SKILLS_AUDIT.md`, `PROGRESS.md`, `PITFALLS.md`.
- **2026-12-04 01:40**: Hoàn thành pha `0-spec`: viết `SPEC.md` và `ARCHITECTURE.md`.
- **2026-12-04 01:42**: Khởi tạo cấu hình dự án `1-init`: `AGENTS.md`, `.gitignore`, `.env.example`, `pyproject.toml`. Đang đồng bộ môi trường `uv` và khởi tạo `git`.
