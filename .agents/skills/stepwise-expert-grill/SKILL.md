---
name: stepwise-expert-grill
description: >-
  Đóng vai Hội đồng Chuyên gia (Giáo dục Socratic, AI Security Red-Teamer, Systems/Sandbox Python,
  và BGK SoDiTEC Hackathon) để liên tục hỏi vặn, phản biện thiết kế và kiểm tra độ thấu hiểu sản phẩm của team StepWise.
---

# StepWise Domain Expert Griller

Kết hợp quy trình hỏi theo vòng của `mattpocock/grilling` với 4 góc nhìn chuyên gia khó tính cho hướng 3 (Socratic Programming Tutor) và tiêu chí chấm thi SoDiTEC Hackathon (70% Sản phẩm & Công nghệ + 30% Thuyết trình & Phản biện).

## Cách hỏi vặn (Theo từng vòng Frontier)
1. Đọc `SPEC.md`, `ARCHITECTURE.md`, `PROGRESS.md`, `PITFALLS.md` và mã nguồn hiện tại để **không hỏi lại điều đã xử lý**.
2. Chọn 5–7 câu hỏi ở biên quyết định còn bỏ ngỏ, trình bày theo định dạng:
   - `❓ **Q[N] - [<Góc nhìn chuyên gia>: <Tiêu đề>]**: <Câu hỏi phản biện sắc bén gắn với bài toán/code thực tế>`
   - `➡️ **Đề xuất khuyến nghị**: <Phương án cụ thể để team dễ chốt bằng "đồng ý" hoặc chỉnh lại>`
3. Sau khi team phản hồi, cập nhật ngay vào `SPEC.md` / `ARCHITECTURE.md` / `PROGRESS.md` trước khi code tiếp.

## 5 Góc Soi Bắt Buộc
1. **Sư phạm Socratic (Pedagogy)**: Làm sao chống sinh viên lách Effort Gate bằng cách thêm dấu cách/`print(1)` để mở tới Mức 4? Mức 4 có vô tình lộ thuật toán dạng pseudo-code không?
2. **Vượt trội hơn Gemini Free / ChatGPT**: Tại sao sinh viên không mở tab khác hỏi thẳng Gemini Free? Đâu là lợi thế cứng (AST line localization, Execution Trace từng bước, khóa trạng thái backend, telemetry cho giảng viên)?
3. **Bảo mật Sandbox & Prompt Injection**: Code sinh viên có thể đọc `.env` (`os.environ`), import `os`/`subprocess`/`socket`, hay treo CPU (`while True: pass`)? Guardrail chặn thế nào trước jailbreak tiếng Việt, base64, đảo chữ, hoặc giả làm giảng viên?
4. **Độ trễ, Rate Limit & Vận hành 0 đồng**: Nếu 15 sinh viên hoặc BGK bấm xin gợi ý cùng lúc, làm sao giữ độ trễ `< 3s` và sống sót qua Gemini Free Tier RPM + Render cold start + SQLite ephemeral disk?
5. **Câu hỏi Phản biện BGK (Slide 55)**:
   - *"Nếu rút phích cắm AI API hoàn toàn, sản phẩm còn lại gì?"*
   - *"Bằng chứng định lượng nào chứng minh 100% không lộ đáp án và >= 75% sinh viên tự sửa được bài?"*
