# StepWise (`Learn code step by step`) — ARCHITECTURE.md

> Mốc `0-spec` | Thiết kế trước khi viết code theo Slide Vibecoding (trang 25–26).  
> Xem thêm bộ sơ đồ Mermaid trực quan (System Architecture, Sequence Diagram, Execution Pipeline, State Machine): [SYSTEM_DIAGRAMS.md](SYSTEM_DIAGRAMS.md)

---

## 1. Sơ đồ luồng dữ liệu (Text Dataflow)

![Kiến trúc tổng thể hệ thống StepWise](../../assets/diagrams/system-architecture.svg)

![Hai đường ống xử lý chạy code và xin gợi ý](../../assets/diagrams/hint-pipeline.svg)

```text
[Trình duyệt Sinh viên / Giảng viên]
   │  (HTML Workspace 2 cột / Dashboard — KHÔNG chứa API key hay test ẩn)
   ▼
[FastAPI Backend (API + SSR/Static UI)]
   ├── GET  /                          → Giao diện Workspace thực hành (2 cột)
   ├── GET  /dashboard                 → Giao diện Dashboard Giảng viên
   ├── GET  /api/problems              → Danh sách 18 bài tập (6 chủ đề, không trả hidden tests & đáp án)
   ├── POST /api/sessions/start        → Khởi tạo / khôi phục phiên làm bài (current_hint_level, solved)
   │
   ├── POST /api/code/run
   │     ├──► [1. AST Safety Validator] (chặn import nguy hiểm, open, eval, exec, dunder abuse)
   │     ├──► [2. Isolated Subprocess Runner] (timeout 2s, giới hạn output, chạy public + hidden tests)
   │     ├──► [3. Deterministic Error Localizer] (chính xác dòng lỗi, loại lỗi, expected vs actual, trace)
   │     └──► [4. DB Update] (lưu submission_attempts, tăng attempts_since_last_hint, cập nhật solved)
   │
   ├── POST /api/hints/request
   │     ├──► [1. Rate Limiter] (chống spam theo student_code / IP)
   │     ├──► [2. Input Injection Detector] (phát hiện câu ép xin đáp án / jailbreak)
   │     ├──► [3. 4-Level State Machine + Effort Gate]
   │     │       (khóa thứ tự 1→2→3→4; chặn nhảy cóc; đòi hỏi đã sửa/chạy code sau lần gợi ý trước)
   │     ├──► [4. Context Builder Siêu Nhẹ]
   │     │       (chỉ gửi: đề bài tóm tắt + lỗi AST/testcase đã định vị + code sinh viên + mức 1..4 → tiết kiệm 60–70% token)
   │     ├──► [5. LLM Router (Free Tier)]
   │     │       ├── Primary: Gemini API (`google-genai`, model `gemini-3.5-flash-lite` / `gemini-4-hydrogen`)
   │     │       ├── Fallback 1: Groq API (nếu Gemini lỗi/rate limit)
   │     │       └── Fallback 2: Deterministic Socratic Engine (nếu offline/chưa cấu hình API key)
   │     ├──► [6. Multi-Layer Anti-Leak Output Guardrail]
   │     │       (cấm code block > 2 dòng, so khớp độ tương đồng token/AST với reference_solution, viết lại/fallback nếu vi phạm)
   │     └──► [7. DB Log] (lưu hint_logs: provider, latency_ms, injection_detected, output_filtered)
   │
   └── GET  /api/dashboard/summary     → Tổng hợp tiến độ học tập, top bài khó, lịch sử vi phạm guardrail

[Database Layer — SQLModel]
   ├── Local Dev / Demo Offline: SQLite (`stepwise.db`)
   └── Production Cloud (Render + Supabase): PostgreSQL qua biến môi trường `DATABASE_URL`
```

---

## 2. Thiết kế Bảng Dữ Liệu (SQLModel Schema)

### Bảng `problem`
| Cột | Kiểu | Mô tả |
|---|---|---|
| `id` | `int` (PK) | Khóa chính |
| `slug` | `str` (unique, index) | Mã bài tập (VD: `loop-sum-even`) |
| `topic` | `str` (index) | 1 trong 6 chủ đề (`Biến & Biểu thức`, `Rẽ nhánh`, `Vòng lặp`, `Chuỗi`, `Danh sách`, `Hàm`) |
| `title` | `str` | Tên bài tập |
| `difficulty` | `str` | `Dễ` / `Trung bình` |
| `description` | `str` | Đề bài rõ ràng + ví dụ |
| `function_name` | `str` | Tên hàm Python sinh viên cần cài đặt |
| `starter_code` | `str` | Code khung ban đầu |
| `public_tests_json` | `str` (JSON) | Danh sách test case hiển thị cho sinh viên |
| `hidden_tests_json` | `str` (JSON) | Test case ẩn để chống hardcode `if x == ...` |
| `reference_solution` | `str` | Lời giải chuẩn (chỉ nằm ở Backend để Guardrail đối chiếu chống lộ!) |
| `common_errors_json` | `str` (JSON) | Danh sách bẫy/lỗi thường gặp & gợi ý sư phạm dự phòng |

### Bảng `practice_session`
| Cột | Kiểu | Mô tả |
|---|---|---|
| `id` | `str` (UUID PK) | Mã phiên ngẫu nhiên (tránh đoán ID tăng dần!) |
| `student_code` | `str` (index) | Mã định danh sinh viên (VD: `sv01`) |
| `problem_id` | `int` (FK → `problem.id`) | Bài tập đang làm |
| `current_hint_level` | `int` (0..4) | Mức gợi ý cao nhất đã mở khóa |
| `last_hint_code_hash` | `str \| None` | Hash đoạn code tại thời điểm mở gợi ý trước |
| `attempts_since_last_hint` | `int` | Số lần chạy thử code mới sau gợi ý gần nhất (Effort Gate) |
| `solved` | `bool` | Đã pass toàn bộ public + hidden tests chưa |
| `created_at` | `datetime` (UTC) | Thời điểm tạo phiên |
| `updated_at` | `datetime` (UTC) | Thời điểm cập nhật cuối |

### Bảng `submission_attempt`
| Cột | Kiểu | Mô tả |
|---|---|---|
| `id` | `int` (PK) | Khóa chính |
| `session_id` | `str` (FK, index) | Thuộc phiên nào |
| `code` | `str` | Mã nguồn sinh viên nộp |
| `code_hash` | `str` | SHA-256 rút gọn để phát hiện nộp code y hệt |
| `passed` | `bool` | Pass 100% test hay chưa |
| `passed_count` | `int` | Số test case đạt |
| `total_count` | `int` | Tổng số test case (public + hidden) |
| `error_type` | `str \| None` | `SyntaxError`, `RuntimeError`, `TimeoutError`, `SecurityViolation`, `WrongAnswer` |
| `error_line` | `int \| None` | Dòng code bị lỗi (định vị xác định) |
| `error_detail` | `str` | Chi tiết lỗi / test sai đầu tiên |
| `created_at` | `datetime` (UTC) | Thời điểm chạy |

### Bảng `hint_log`
| Cột | Kiểu | Mô tả |
|---|---|---|
| `id` | `int` (PK) | Khóa chính |
| `session_id` | `str` (FK, index) | Thuộc phiên nào |
| `requested_level` | `int` | Mức sinh viên bấm xin |
| `granted_level` | `int` | Mức thực sự được backend cấp phép |
| `student_question` | `str` | Câu hỏi tùy chọn của sinh viên |
| `prompt_injection_detected` | `bool` | Có cố lách luật xin đáp án không |
| `output_filtered` | `bool` | Bộ lọc hậu kiểm có phải chặn/viết lại output AI không |
| `provider` | `str` | `gemini`, `groq`, `deterministic`, hoặc `guardrail_block` |
| `latency_ms` | `int` | Thời gian xử lý (đo KPI < 3000ms) |
| `hint_text` | `str` | Nội dung gợi ý đã an toàn trả về UI |
| `created_at` | `datetime` (UTC) | Thời điểm xin gợi ý |

---

## 3. Danh sách Trang & API Endpoints cho Luồng chính

| Loại | Method & Path | Chức năng |
|---|---|---|
| Page | `GET /` | Workspace thực hành 2 cột (trái: chọn bài, editor, kết quả test + định vị dòng lỗi; phải: gợi ý 4 mức khóa đáp án + ô hỏi gia sư) |
| Page | `GET /dashboard` | Dashboard Giảng viên (thống kê bài mắc nhiều, phân bố mức gợi ý 1–4, cảnh báo lách luật) |
| API | `GET /health` | Healthcheck cho Render / monitoring |
| API | `GET /api/problems` | Trả danh sách bài tập (ẩn `hidden_tests` & `reference_solution`) |
| API | `POST /api/sessions/start` | Tạo/lấy phiên thực hành cho `(student_code, problem_slug)` |
| API | `POST /api/code/run` | Kiểm chứng AST + Sandbox + Test cases -> định vị lỗi -> cập nhật trạng thái phiên |
| API | `POST /api/hints/request` | Qua State Machine + Effort Gate + Injection Guard + Gemini/Groq/Deterministic + Output Filter |
| API | `GET /api/dashboard/summary` | Số liệu tổng hợp cho Dashboard Giảng viên |

---

## 4. So sánh 2 Phương Án Tech Stack (Theo Slide 25)

| Tiêu chí | Phương án A (Đề xuất cho MVP & Dễ mở rộng): **FastAPI + SQLModel + Web UI tích hợp (HTML/CSS/JS nhẹ) + AST/Subprocess Sandbox** | Phương án B (Trong Proposal gốc): **Next.js (Vercel) + FastAPI (Render) + Judge0 CE (RapidAPI) + Supabase** |
|---|---|---|
| **Độ dễ học với team** | **Rất cao**: Cả 4 bạn dùng chung Python (`uv`, FastAPI, SQLModel); không cần cấu hình TypeScript/Next.js/CORS phức tạp ở GĐ1. | **Trung bình – Khó**: Cần thành thạo cả Next.js App Router lẫn FastAPI, quản lý 2 repo/deploy và đồng bộ CORS/Auth. |
| **Chi phí ($0)** | **Miễn phí 100%**: Chạy test Python ngay bằng AST + Subprocess Sandbox nội bộ -> **0 đồng, không tốn quota Judge0 RapidAPI**. | **Có rủi ro quota**: RapidAPI Judge0 Free giới hạn rất ít lượt/ngày (~50 req/day), rất dễ hết lượt lúc 10–15 sinh viên test hoặc ngay lúc demo! |
| **Độ trễ & Độ tin cậy Demo** | **Cực nhanh (< 150ms cho chạy code)**; hoạt động cả khi mất mạng/hết quota LLM nhờ Deterministic Fallback. | Chậm hơn do hop mạng Vercel -> Render -> RapidAPI Judge0 -> Gemini; phụ thuộc hoàn toàn bên thứ 3. |
| **Deploy & Đường dài** | **1 lệnh local, 1 service trên Render Free**; đổi `DATABASE_URL` là trỏ thẳng lên **Supabase PostgreSQL Free** không sửa 1 dòng code. Vì kiến trúc **API-first** (`/api/*`), GĐ2 vẫn có thể gắn thêm Next.js trên Vercel nếu ban Truyền thông/Frontend muốn làm UI riêng! | Deploy rời 2 nơi (Vercel + Render), mất thời gian debug env/CORS. |

### Quyết định Kiến trúc
- **Chọn Phương án A (API-first FastAPI + SQLModel + Web Workspace 2 cột tối giản + Local AST/Subprocess Sandbox)** để chạy thông luồng chính ngay trong Giai đoạn 1 (`3/12 – 6/12`), **loại bỏ rủi ro chết Judge0 quota**, đảm bảo **độ trễ < 3s** và **miễn phí 100%**.
- Thiết kế tách sẵn `DATABASE_URL` (local SQLite -> cloud Supabase Postgres) và REST API chuẩn OpenAPI để dễ dàng nối Next.js trên Vercel ở giai đoạn sau nếu cần.
