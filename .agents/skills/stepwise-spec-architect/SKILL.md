---
name: stepwise-spec-architect
description: >-
  Quy trình chuẩn hóa SPEC.md và ARCHITECTURE.md cho dự án StepWise (Learn code step by step)
  theo phương pháp Vibecoding (Slide 21-26). Dùng khi khởi tạo tài liệu đặc tả, rà lại phạm vi MVP,
  hoặc thiết kế/đánh giá kiến trúc trước khi viết code.
---

# StepWise Spec & Architecture Workflow

## Nguyên tắc cốt lõi
1. **Không viết code khi chưa có `SPEC.md` và `ARCHITECTURE.md` được duyệt.**
2. **`SPEC.md` phải ngắn gọn, gồm đúng 4 mục bắt buộc**:
   - **Người dùng**: Ai dùng và làm gì (Sinh viên năm nhất, Giảng viên/Trợ giảng).
   - **Luồng chính**: Từng bước từ đầu đến cuối không đứt gãy.
   - **Dữ liệu cần lưu**: Chỉ các thực thể và trường tối thiểu cần cho MVP.
   - **Không làm (bản đầu)**: Quan trọng ngang Luồng chính để chặn scope creep (không đăng nhập phức tạp, không OAuth, không đa ngôn ngữ C++/Java, không Judge0 cloud trả phí nếu local sandbox đủ, v.v. ở bản đầu).
3. **`ARCHITECTURE.md` phải trả lời đủ 4 ý (Slide 25)**:
   - Sơ đồ luồng dữ liệu dạng text (từ UI -> Backend -> Checker -> State Machine -> LLM/Guardrail -> DB).
   - Danh sách bảng dữ liệu & các cột.
   - Danh sách trang / endpoint cho luồng chính.
   - So sánh ít nhất 2 phương án tech stack (độ dễ học với team, chi phí $0, độ dễ deploy & khả năng mở rộng lên Supabase/Render/Vercel).
4. **Checklist vượt trội AI thường**: Mọi quyết định kiến trúc phải giải thích rõ điểm hơn hẳn ChatGPT/Gemini web (VD: kiểm chứng AST xác định trước khi gọi LLM, khóa cứng 4 tầng ở backend, không tin prompt người dùng, đo tiến bộ học tập).
