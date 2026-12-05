# Quy Trình Chuyển Giao Công Việc — Dự Án StepWise

> Tài liệu tóm tắt toàn bộ quy trình từ khởi tạo đến trạng thái hiện tại để **thành viên trong nhóm** hoặc **phiên AI Agent mới** có thể tiếp nhận và làm tiếp ngay lập tức.

---

## 1. Tài Nguyên & Đường Dẫn Chính
- **GitHub Repo (Public)**: https://github.com/AnVITdev/Learn-code-step-by-step *(thư mục cục bộ: `stepwise/`)*
- **Google Sheet Phân Công (`T01` → `T20`)**: https://docs.google.com/spreadsheets/d/1Pkh0kbcL1XyrI54cfFRELFLPp3UG7S2zQQSzos4vqPA/edit?usp=drivesdk
- **Tài liệu gốc (giữ ngoài repo, không push GitHub)**: `Đề thi hackathon.docx`, `PROPOSAL of team StepWise .docx`, `Slide_Vibecoding-101.pptx.pdf`
- **Ghi chú nội bộ (nằm trong `stepwise/internal/`, đã `.gitignore`)**: `PROGRESS.md`, `PITFALLS.md`, `GRILL_LOG.md`

---

## 2. Trạng Thái Đã Hoàn Thành (`D01` → `D06`)
1. **Audit & Cài Skills**: Đã kiểm tra bảo mật 10 skill uy tín từ GitHub + tạo 4 custom skills trong `.agents/skills/` (xem `docs/vi/SKILLS_REVIEW.md`).
2. **Đặc tả & Kiến trúc (`0-spec`, `1-init`)**: Đã chốt `SPEC.md` (4 mục, rõ phần *Không làm*), `docs/vi/ARCHITECTURE.md`, `AGENTS.md`, `README.md` (EN) & `README.vi.md` (VI), `LICENSE` (MIT).
3. **Walking Skeleton & Tính năng cốt lõi (`2-skeleton`, `3-feature`)**:
   - Bộ kiểm chứng AST + Subprocess Sandbox cô lập (`python -I`, timeout 2s, `resource.setrlimit` 128MB trên Linux) + **Execution Trace**.
   - Đủ **18 bài tập Python chuẩn hóa (6 chủ đề)**.
   - **State Machine 4 nấc** + **Effort Gate** (chống sửa khoảng trắng/comment) + **Guardrail** (chặn 20/20 ca prompt injection & hậu kiểm đầu ra).
   - **Dashboard Giảng viên** (`/dashboard`) & **Workspace 2 cột** (`/`).
4. **Đột phá V2 (`v2-breakthrough`) & Vercel Fix (`c6917ef`)**:
   - **Mini Verification Question** (18 câu kiểm tra hiểu thật sau khi pass test).
   - **Paste Telemetry** + tô đỏ dòng lỗi trong editor.
   - Cấu hình `vercel.json`, `requirements.txt`, tự fallback `/tmp/stepwise.db` trên Vercel.
   - Kiểm chứng: `uv run ruff check .` (0 lỗi), `uv run pytest -v` (**32/32 passed**).

---

## 3. Quy Trình Bắt Tay Vào Làm Cho Thành Viên Mới

### Bước 1: Nhận việc trên Google Sheet
1. Mở [Google Sheet Phân Công](https://docs.google.com/spreadsheets/d/1Pkh0kbcL1XyrI54cfFRELFLPp3UG7S2zQQSzos4vqPA/edit?usp=drivesdk).
2. Tích vào cột tên mình (`☐` → `☑`) ở các task `T01` → `T20` còn trống và cập nhật cột **Trạng thái**.

### Bước 2: Cài đặt & Chạy thử trên máy cá nhân
```powershell
git clone https://github.com/AnVITdev/Learn-code-step-by-step.git
cd Learn-code-step-by-step
uv sync
copy .env.example .env   # Điền GEMINI_API_KEY / GROQ_API_KEY nếu làm phần AI
uv run pytest -v         # Phải pass 32/32 trước khi sửa code
uv run fastapi dev app/main.py
```
Mở `http://127.0.0.1:8000` (Workspace) và `http://127.0.0.1:8000/dashboard` (Dashboard).

### Bước 3: Quy trình 5 bước khi làm mỗi tính năng / sửa lỗi
1. **Explore**: Đọc `SPEC.md`, `AGENTS.md` và file liên quan trước.
2. **Plan**: Chốt file cần sửa, không làm tính năng nằm trong mục *"Không làm"* của `SPEC.md`.
3. **Code**: Viết gọn, giữ API key ở `.env` (tuyệt đối không lộ xuống HTML/JS hay commit lên Git).
4. **Verify**: Chạy `uv run ruff check .` và `uv run pytest -v` + bấm thử trực tiếp trên trình duyệt.
5. **Commit & Push**: `git add ...`, `git commit -m "..."`, `git push`.

---

## 4. Lộ Trình Việc Còn Lại Trước Chung Kết (24/12/2026)
- **GĐ1 (đến 06/12)**: Ghép `GEMINI_API_KEY` + `GROQ_API_KEY` (`T01–T03`), tạo DB **Supabase PostgreSQL** gắn `DATABASE_URL` lên Vercel/Render (`T05–T06`).
- **GĐ2 (07/12 – 16/12)**: Rà 18 đề bài (`T07`), thu thập 20 đoạn code lỗi thực tế (`T08`), test 20 câu lách luật trực tiếp với Gemini thật (`T09–T10`), dịch `docs/vi/` sang `docs/en/` (`T11`), nâng cấp V3 nếu kịp (`T12–T14`).
- **GĐ3 (17/12 – 20/12)**: Mời 10–15 sinh viên năm nhất dùng thử trên link deploy thật & thu góp ý (`T15–T16`).
- **GĐ4 (21/12 – 24/12)**: Sửa bug (`T17`), quay video demo 3 tình huống (`T18`), làm Slide Pitching 10 phút & tập dượt Q&A 5 phút theo `internal/GRILL_LOG.md` (`T19–T20`).

---

## 5. Cách Chuyển Giao Cho AI Agent Ở Phiên Mới
Khi mở phiên chat mới để làm tiếp, chỉ cần nhắn:
> *"Đọc `AGENTS.md`, `SPEC.md`, `internal/PROGRESS.md`, `internal/PITFALLS.md`. Chạy `uv run pytest` để xác nhận trạng thái rồi làm tiếp task `[Txx]`."*
