# StepWise — Learn Code Step by Step

![StepWise Banner](assets/banner.svg)

Nền tảng Web Workspace thực hành lập trình Python tích hợp **Bộ kiểm chứng xác định (AST + Subprocess Sandbox + Execution Trace)**, **Gia sư AI Socratic 4 nấc khóa đáp án**, **Guardrail chống lộ code**, **Mini Verification Check hiểu thật**, và **Dashboard Giảng viên**.

> Dự án đội **StepWise** — Track **Hướng 3 (Hướng dẫn thực hành từng bước)** · SoDiTEC Hackathon 2026.

![Architecture Flow](assets/diagrams/system-architecture.svg)

## Điểm khác biệt so với AI thông thường (ChatGPT / Gemini Web)
1. **Định vị lỗi xác định không ảo giác**: Kiểm tra AST & chạy test case công khai + ẩn trong tiến trình cô lập (`python -I`, timeout 2s) để chỉ ra đúng dòng lỗi và **Execution Trace** giá trị biến cục bộ.
2. **Khóa đáp án 4 nấc ở Backend State Machine**: Mở tuần tự Mức 1 (Gợi mở) → Mức 2 (Khoanh vùng) → Mức 3 (Khái niệm) → Mức 4 (Sát đáp án); đi kèm **Effort Gate** (chống sửa khoảng trắng/comment để mở khóa).
3. **Multi-layer Anti-Leak Guardrail**: Chặn câu lệnh lách luật tiếng Việt/Anh và hậu kiểm đầu ra LLM (cấm block code, `def`, `return`, comprehension, hoặc giống lời giải tham chiếu).
4. **Kiểm tra hiểu thật (Mini Verification) & Telemetry**: Sau khi pass test, sinh viên trả lời 1 câu hỏi kiểm chứng hiểu bản chất lỗi vừa sửa; Dashboard Giảng viên theo dõi mức phụ thuộc gợi ý và nghi vấn copy-paste.
5. **Chi phí $0**: Nhờ lọc lỗi xác định trước khi gọi LLM (giảm 60–70% token), chạy mượt trên Gemini Free (`google-genai`), Groq Free fallback, hoặc chế độ Deterministic Socratic offline.

## Cách chạy dự án trên máy (Local — Python 3.11+)

### Cách 1: Dùng `uv` (Khuyên dùng — nhanh nhất)
```bash
# 1. Clone repo và vào thư mục dự án
git clone https://github.com/AnVITdev/Learn-code-step-by-step.git
cd Learn-code-step-by-step

# 2. Cài uv (bỏ qua nếu đã có)
# Windows PowerShell: powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
# macOS / Linux:      curl -LsSf https://astral.sh/uv/install.sh | sh

# 3. Cài đặt thư viện và chạy server
uv sync
uv run uvicorn app.main:app --reload
```
*(Tùy chọn: copy `.env.example` thành `.env` để gắn `GEMINI_API_KEY` / `GROQ_API_KEY`. Nếu chưa có key, app vẫn chạy bình thường nhờ bộ gợi ý Socratic cục bộ!)*

### Cách 2: Dùng `pip` truyền thống (không cần chạy script `activate`)

**Windows (PowerShell / CMD):**
```powershell
git clone https://github.com/AnVITdev/Learn-code-step-by-step.git
cd Learn-code-step-by-step
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m uvicorn app.main:app --reload
```

**macOS / Linux:**
```bash
git clone https://github.com/AnVITdev/Learn-code-step-by-step.git
cd Learn-code-step-by-step
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m uvicorn app.main:app --reload
```

Mở trình duyệt tại:
- **Workspace Sinh viên**: `http://127.0.0.1:8000`
- **Dashboard Giảng viên**: `http://127.0.0.1:8000/dashboard`

## Deploy lên Vercel (Miễn phí)
Repo đã cấu hình sẵn `vercel.json` và `requirements.txt` để deploy thẳng lên Vercel:
1. Vào [vercel.com/new](https://vercel.com/new) và chọn repo `AnVITdev/Learn-code-step-by-step`.
2. Trong mục **Environment Variables**, thêm:
   - `DATABASE_URL`: Chuỗi kết nối **Supabase PostgreSQL** (`postgresql://...`) — *bắt buộc trên Vercel vì serverless không lưu được file SQLite cục bộ*.
   - `GEMINI_API_KEY`: Key Google AI Studio Free (tùy chọn).
   - `GROQ_API_KEY`: Key GroqCloud Free dự phòng (tùy chọn).
3. Bấm **Deploy** — Vercel sẽ tự nhận `app/main.py` qua `vercel.json`.

## Kiểm thử & Lint
```bash
uv run ruff check .
uv run pytest -v
```

## Cấu trúc thư mục & Tài liệu
- `app/checker/`: AST safety validator, isolated subprocess sandbox & execution tracer
- `app/tutor/`: 4-level state machine, Effort/Cooldown Gate, Gemini/Groq/Deterministic router, anti-leak guardrail
- `app/data/problems.py`: 18 bài tập Python chuẩn hóa (6 chủ đề) + 18 câu kiểm tra hiểu thật
- `app/templates/`: Giao diện Workspace 2 cột & Dashboard Giảng viên
- `tests/`: Bộ test luồng chính, bảo mật sandbox, prompt injection, audit & red-team regressions
- `docs/vi/`: [Kiến trúc hệ thống](docs/vi/ARCHITECTURE.md) · [Sơ đồ trực quan (SVG)](docs/vi/SYSTEM_DIAGRAMS.md)
- `SPEC.md`: Tài liệu đặc tả sản phẩm & phạm vi MVP
