# Contributing to StepWise

Cảm ơn bạn đã quan tâm đóng góp cho **StepWise (`Learn code step by step`)**!

## 1. Thiết lập môi trường phát triển (Local Dev)

Yêu cầu: Python `3.11+` và [`uv`](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/AnVITdev/Learn-code-step-by-step.git
cd Learn-code-step-by-step
uv sync
uv run uvicorn app.main:app --reload
```

Mở trình duyệt:
- Workspace Sinh viên: `http://127.0.0.1:8000`
- Dashboard Giảng viên: `http://127.0.0.1:8000/dashboard`

## 2. Quy chuẩn kiến trúc & Bảo mật

Đọc kỹ [SPEC.md](SPEC.md) và [AGENTS.md](AGENTS.md) trước khi sửa code:
- **Phân tầng rõ ràng**:
  - `app/db.py`, `app/models.py`: SQLModel & kết nối DB (`DATABASE_URL`).
  - `app/checker/`: AST safety validator, isolated sandbox runner, execution tracer.
  - `app/tutor/`: State Machine 4 mức, Effort/Cooldown Gate, LLM router (`google-genai` / Groq / Deterministic fallback), Anti-Leak Guardrail.
  - `app/data/problems.py`: Ngân hàng bài tập & câu hỏi kiểm tra hiểu thật.
- **Bảo mật bắt buộc**:
  - Tuyệt đối KHÔNG gửi `reference_solution`, `hidden_tests`, hoặc API key xuống Frontend HTML/JS hay log.
  - Tuyệt đối KHÔNG commit `.env` hoặc `.db`.
  - Mọi text động hiển thị trên UI phải dùng `textContent` / tạo DOM an toàn (không dùng `innerHTML` với dữ liệu từ API/LLM).

## 3. Kiểm tra chất lượng trước khi tạo Pull Request

```bash
uv run ruff check .
uv run pytest -q
```

Cả 2 lệnh phải pass 100% trước khi mở Pull Request về nhánh `main`.
