# StepWise — Learn Code Step by Step

![StepWise Banner](assets/banner.svg)

Nền tảng Web Workspace thực hành lập trình Python tích hợp **Bộ kiểm chứng xác định (AST + Subprocess Sandbox + Execution Trace)**, **Gia sư AI Socratic 4 nấc khóa đáp án**, **Guardrail chống lộ code**, **Mini Verification Check hiểu thật**, và **Dashboard Giảng viên**.

> Dự án đội **StepWise** — Track **Hướng 3 (Hướng dẫn thực hành từng bước)** · SoDiTEC Hackathon 2026.

![Architecture Flow](assets/architecture-flow.svg)

## Điểm khác biệt so với AI thông thường (ChatGPT / Gemini Web)
1. **Định vị lỗi xác định không ảo giác**: Kiểm tra AST & chạy test case công khai + ẩn trong tiến trình cô lập (`python -I`, timeout 2s) để chỉ ra đúng dòng lỗi và **Execution Trace** giá trị biến cục bộ.
2. **Khóa đáp án 4 nấc ở Backend State Machine**: Mở tuần tự Mức 1 (Gợi mở) → Mức 2 (Khoanh vùng) → Mức 3 (Khái niệm) → Mức 4 (Sát đáp án); đi kèm **Effort Gate** (chống sửa khoảng trắng/comment để mở khóa).
3. **Multi-layer Anti-Leak Guardrail**: Chặn câu lệnh lách luật tiếng Việt/Anh và hậu kiểm đầu ra LLM (cấm block code, `def`, `return`, comprehension, hoặc giống lời giải tham chiếu).
4. **Kiểm tra hiểu thật (Mini Verification) & Telemetry**: Sau khi pass test, sinh viên trả lời 1 câu hỏi kiểm chứng hiểu bản chất lỗi vừa sửa; Dashboard Giảng viên theo dõi mức phụ thuộc gợi ý và nghi vấn copy-paste.
5. **Chi phí $0**: Nhờ lọc lỗi xác định trước khi gọi LLM (giảm 60–70% token), chạy mượt trên Gemini Free (`google-genai`), Groq Free fallback, hoặc chế độ Deterministic Socratic offline.

## Chạy nhanh bằng `uv`
```bash
# 1. Đồng bộ môi trường Python 3.11+
uv sync

# 2. (Tùy chọn) Cấu hình Gemini/Groq API key
cp .env.example .env

# 3. Chạy ứng dụng
uv run fastapi dev app/main.py
```
Mở trình duyệt tại `http://127.0.0.1:8000` (Workspace) và `http://127.0.0.1:8000/dashboard` (Dashboard Giảng viên).

## Kiểm thử & Lint
```bash
uv run ruff check .
uv run pytest -v
```

## Cấu trúc thư mục
- `app/checker/`: AST safety validator, isolated subprocess sandbox & execution tracer
- `app/tutor/`: 4-level state machine, Effort Gate, Gemini/Groq/Deterministic router, anti-leak guardrail
- `app/data/problems.py`: 18 bài tập Python chuẩn hóa (6 chủ đề) + 18 câu kiểm tra hiểu thật
- `app/templates/`: Giao diện Workspace 2 cột & Dashboard Giảng viên
- `tests/`: Bộ test luồng chính, bảo mật sandbox, 20 ca prompt injection & V2 comprehension check
- `SPEC.md`, `ARCHITECTURE.md`, `AGENTS.md`: Tài liệu đặc tả, kiến trúc & quy ước phát triển
