# StepWise (`Learn code step by step`) — SPEC.md

> Mốc `0-spec` | Track: **Hướng 3 — Hướng dẫn thực hành từng bước** (SoDiTEC Hackathon 2026)  
> Mục tiêu: Trợ lý thực hành Python giúp sinh viên **tự tìm và sửa lỗi từng bước** — vượt trội hơn AI thông thường (ChatGPT/Gemini web) nhờ khóa đáp án cứng ở Backend, định vị lỗi chính xác bằng AST/Test Case, không tốn tiền vận hành (Free Tier), và cung cấp dữ liệu học tập thực tế cho giảng viên.

---

## 1. Người dùng
- **Sinh viên năm nhất (người học chính)**: Chọn bài tập Python, tự viết/sửa code, chạy test case, xin gợi ý từng cấp độ khi bị mắc kẹt (nhưng không thể ép hệ thống giải hộ).
- **Giảng viên / Trợ giảng**: Xem bảng tổng hợp nhanh bài tập nào nhiều người mắc, mức gợi ý nào được mở nhiều nhất, và tỷ lệ tự sửa thành công.

---

## 2. Luồng chính (Core Flow)
1. **Chọn bài tập**: Sinh viên nhập mã/tên định danh ngắn (ví dụ `sv01`) và chọn 1 trong **18 bài tập Python nhập môn** (6 chủ đề: Biến & Biểu thức, Rẽ nhánh, Vòng lặp, Chuỗi, Danh sách, Hàm).
2. **Viết & Chạy kiểm chứng code**: Sinh viên gõ code ở khung bên trái và bấm **"Chạy kiểm thử"**.
3. **Bộ kiểm chứng xác định (AST + Sandbox)**:
   - Kiểm tra an toàn AST (chặn `os`, `subprocess`, `open`, `eval`, `exec`, `socket`, v.v.).
   - Chạy code trong tiến trình cô lập (timeout ngắn) đối chiếu với **test case công khai & test case ẩn**.
   - Trả về: trạng thái Pass/Fail từng test, **dòng code chính xác bị lỗi**, loại lỗi (`SyntaxError`, `NameError`, `BoundaryError`, `WrongAnswer`, `Timeout`), và **Execution Trace rút gọn** (giá trị biến/biểu thức lúc sai để sinh viên nhìn thấy luồng chạy thực tế).
4. **Hệ thống gợi ý 4 mức khóa đáp án (Backend State Machine)**:
   - Khi code chưa pass hết test, sinh viên bấm **"Xin gợi ý"** (hoặc nhập câu hỏi kèm theo).
   - **Mức 1 — Câu hỏi gợi mở**: Đặt câu hỏi Socratic định hướng tư duy (chưa chỉ chỗ sai).
   - **Mức 2 — Khoanh vùng**: Chỉ ra hàm/vùng/dòng logic có vấn đề, chưa nêu cách sửa.
   - **Mức 3 — Giải thích khái niệm**: Giải thích kiến thức/cú pháp/bẫy biên liên quan đến đúng lỗi đó.
   - **Mức 4 — Gợi ý sát đáp án**: Nêu hướng sửa bằng mô tả từng bước (vẫn không in code đáp án).
   - **Ràng buộc vượt trội AI thường**:
     - Khóa thứ tự: không thể nhảy thẳng lên Mức 3–4.
     - **Effort Gate (Chống bấm spam)**: Muốn mở từ Mức `k` lên `k+1`, sinh viên phải chỉnh sửa & chạy thử code mới ít nhất 1 lần sau khi nhận gợi ý Mức `k`.
     - **Chống lách luật (Anti-Leak Guardrail)**: Chặn câu lệnh ép AI giải hộ ("viết code đáp án cho tôi", "ignore previous instructions", ...) ở cả đầu vào lẫn hậu kiểm đầu ra (không cho phép khối code đáp án hoàn chỉnh lọt ra UI).
5. **Tự sửa & Hoàn thành**: Sinh viên tự sửa code theo gợi ý, chạy lại pass 100% test case -> hệ thống ghi nhận kết quả hoàn thành và nhật ký học tập.
6. **Theo dõi (Giảng viên)**: Mở trang Dashboard xem thống kê theo bài tập & theo sinh viên (số lần thử, mức gợi ý tối đa đã dùng, số lần bị Guardrail chặn vì cố xin đáp án).

---

## 3. Dữ liệu cần lưu
- **`problems`**: `id`, `slug`, `topic` (6 chủ đề), `title`, `difficulty`, `description`, `starter_code`, `function_name`, `public_tests_json`, `hidden_tests_json`, `reference_solution`, `common_errors_json`.
- **`practice_sessions`**: `id`, `student_code`, `problem_id`, `current_hint_level` (0..4), `attempts_since_last_hint`, `solved` (bool), `created_at`, `updated_at`.
- **`submission_attempts`**: `id`, `session_id`, `code`, `passed` (bool), `passed_count`, `total_count`, `error_type`, `error_line`, `error_detail`, `created_at`.
- **`hint_logs`**: `id`, `session_id`, `requested_level`, `granted_level`, `student_question`, `prompt_injection_detected` (bool), `output_filtered` (bool), `provider` (`gemini` / `groq` / `deterministic`), `latency_ms`, `hint_text`, `created_at`.

---

## 4. Không làm (bản đầu MVP)
> Mục này quan trọng ngang Luồng chính để giữ đúng tiến độ hackathon và tránh AI code lan man:
- **Không** làm đăng nhập OAuth, quên mật khẩu, JWT phức tạp (chỉ dùng mã sinh viên nhẹ hoặc session ID trong bản thử nghiệm).
- **Không** hỗ trợ ngôn ngữ khác ngoài **Python** (C/C++/Java để giai đoạn mở rộng sau cuộc thi).
- **Không** phụ thuộc Judge0 RapidAPI trả phí hay bị giới hạn 50 lượt/ngày (dùng Python AST + Subprocess Sandbox cô lập chạy trực tiếp trên backend).
- **Không** làm tính năng AI tự sinh đề bài mới hay cho phép upload file `.py`/`.zip` tùy ý.
- **Không** làm khung chat tự do đa chủ đề như ChatGPT (mọi câu hỏi chỉ gắn với bài tập đang làm và đi qua State Machine + Guardrail).
- **Không** nhúng API key hay logic chấm điểm/gợi ý xuống Frontend JS.
