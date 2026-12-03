# Nhật Ký Phản Biện Chuyên Gia (`stepwise-expert-grill`)

> Liên tục đặt câu hỏi vặn đáp theo tinh thần `/grill-me` (Slide 22) và góc nhìn BGK SoDiTEC (Slide 55). Trả lời xong vòng nào, chốt quyết định vào `SPEC.md` / `ARCHITECTURE.md` trước khi code tiếp.

## Vòng 1 — Các quyết định biên cần đội StepWise chốt (04/12/2026)

1. **❓ Q1 — [Đối thủ Gemini Free]: Làm sao để sinh viên KHÔNG copy đề từ StepWise sang tab Gemini Free bên cạnh?**
   - *Vặn đáp*: Gemini Free trên web hiện rất mạnh và miễn phí. Nếu StepWise chỉ là "khung code + chatbot khóa đáp án", sinh viên lười sẽ copy đề qua tab Gemini để lấy đáp án rồi paste ngược lại!
   - *➡️ Đề xuất*: Kết hợp 3 lớp khác biệt mà tab Gemini rời không làm được: **(a)** Execution Trace trực tiếp từng dòng trên code lỗi của chính sinh viên; **(b)** Chấm điểm quá trình (Process Telemetry) trên Dashboard Giảng viên (ai tự sửa được chỉ qua Mức 1–2 sẽ đạt điểm thực hành cao hơn người nhảy cóc/paste một phát từ 0% lên 100% không qua thử nghiệm); **(c)** Chế độ "Chống Paste / Theo dõi lịch sử gõ" hoặc kiểm tra vấn đáp nhanh 1 câu "Tại sao dòng bạn vừa sửa giúp pass?" ngay sau khi pass (kết hợp nhẹ tinh thần Hướng 5 để nâng tầm Hướng 3!).

2. **❓ Q2 — [Sư phạm & Effort Gate]: Nếu sinh viên lách Effort Gate bằng cách thêm `x = 1` vô nghĩa (code AST thay đổi nhưng không chạm vào chỗ sai) thì sao?**
   - *Vặn đáp*: Hiện tại `normalized_code_hash` đã chặn được trò thêm khoảng trắng/comment, nhưng sinh viên vẫn có thể gõ `dummy = 1` rồi bấm Run để mở khóa Mức 2 -> 3 -> 4!
   - *➡️ Đề xuất*: Đặt thêm **thời gian chờ tối thiểu (cooldown 20–30 giây)** giữa các mức gợi ý cao (Mức 3, 4) HOẶC yêu cầu số lần chạy/thay đổi trên đúng thân hàm mục tiêu trước khi mở Mức 4.

3. **❓ Q3 — [Bảo mật Sandbox trên Linux Cloud vs Windows]: Chặn AST + `SAFE_BUILTINS` đã đủ chống DoS bộ nhớ chưa?**
   - *Vặn đáp*: Trên Render Free (512MB RAM), một sinh viên viết `[0] * (10**9)` hoặc `2 ** (10**8)` vẫn có thể gây OOM crash container dù đã chặn `import os`!
   - *➡️ Đề xuất*: Khi deploy Render (Linux), bổ sung `resource.setrlimit(RLIMIT_AS, ...)` và `RLIMIT_CPU` bên trong tiến trình con `sandbox.py` (có `try/except` vì Windows không có `resource`) để giới hạn cứng RAM <= 128MB/lần chạy!

4. **❓ Q4 — [LLM Guardrail khi gọi Gemini thật]: Nếu Gemini tự nghĩ ra cách viết code khác `reference_solution` (ví dụ dùng list comprehension 1 dòng) thì bộ lọc line-overlap có lọt không?**
   - *Vặn đáp*: Bộ lọc hiện tại chặn code block >= 2 dòng, `def fn_name`, và 2+ dòng logic Python — nhưng nếu Gemini viết `return [x for x in nums if x > 0]` trên đúng 1 dòng không bọc `def`, nó vẫn là đáp án hoàn chỉnh!
   - *➡️ Đề xuất*: Với **Mức 1–4**, cấm luôn từ khóa `return ` đứng đầu biểu thức giải thuật hoặc biểu thức chứa cả `for ... in ...` (list comprehension) trong output, và cấu hình **Gemini Structured Output / Rubric** hoặc kiểm thử 20 câu injection trực tiếp với `GEMINI_API_KEY` thật ở Giai đoạn 2 (`4-user-test`).

5. **❓ Q5 — [Trải nghiệm & Demo Day]: Nhóm có giữ Frontend gọn bằng FastAPI + HTML/JS (deploy 1 phát lên Render Free) hay vẫn muốn tách thêm Next.js lên Vercel?**
   - *Vặn đáp*: Slide 29 & 54 nhấn mạnh "một luồng trọn vẹn chạy mượt tốt hơn giao diện tách phức tạp dễ vỡ". Hiện tại workspace 2 cột + Dashboard chạy 1 lệnh đã rất sạch và đạt 100% luồng chính.
   - *➡️ Đề xuất*: Giữ nguyên FastAPI API-first + UI tích hợp làm bản MVP chủ lực (thêm CodeMirror CDN hoặc highlight cú pháp nhẹ + tự động bôi đỏ dòng lỗi trong editor!), ưu tiên thời gian cho chất lượng bộ test, Gemini API thật, Supabase Postgres và 10–15 sinh viên test thật thay vì tốn 5 ngày cấu hình Next.js + CORS!

6. **❓ Q6 — [Câu hỏi BGK Slide 55]: "Nếu cắt bỏ hoàn toàn Gemini/Groq API đi, sản phẩm của các bạn còn gì?"**
   - *Vặn đáp*: Nếu sản phẩm phụ thuộc 100% vào LLM thì sẽ bị BGK đánh giá là "làm wrapper quanh API".
   - *➡️ Đề xuất câu trả lời chuẩn*: "Bỏ LLM đi, StepWise vẫn giữ nguyên **80% giá trị cốt lõi**: Bộ kiểm chứng AST + Sandbox cô lập, định vị dòng lỗi chính xác 100% không ảo giác, Execution Trace từng bước biến cục bộ, Máy trạng thái khóa đáp án 4 nấc + Effort Gate, Guardrail chặn injection và Dashboard Giảng viên. Gemini Free chỉ đóng vai trò lớp diễn đạt sư phạm tự nhiên theo đúng câu hỏi cá nhân hóa của từng sinh viên — trên nền khung kiểm chứng xác định giúp tiết kiệm 60–70% token!"
