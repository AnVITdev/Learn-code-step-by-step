---
name: stepwise-feature-guardrail
description: >-
  Quy trình 5 bước (Explore -> Plan -> Code -> Verify -> Commit) cho từng tính năng cốt lõi của StepWise:
  AST error localization, Python sandbox, 4-level hint state machine, anti-leak guardrail, và learning analytics.
---

# StepWise Feature & Guardrail Builder

## Vòng lặp 5 bước cho mỗi tính năng (Slide 30)
1. **Explore**: Đọc `SPEC.md`, `ARCHITECTURE.md`, `AGENTS.md`, `PROGRESS.md`, `PITFALLS.md` và code liên quan. Chưa sửa gì.
2. **Plan**: Xác định file sẽ sửa, thay đổi DB (nếu có), edge cases có thể làm hỏng tính năng, và test cases chứng minh.
3. **Code**: Viết gọn, tách biệt rõ tầng:
   - `checker/`: AST parser + safety validator + isolated runner + deterministic error localizer.
   - `tutor/`: State machine 4 nấc + prompt builder + Gemini/Groq client + multi-layer anti-leak guardrail.
4. **Verify**:
   - Chạy `uv run pytest` (bao gồm unit test cho AST, sandbox escapes, state-machine bypass, và 20 ca prompt injection!).
   - Chạy `uv run ruff check .` đảm bảo sạch lint.
   - Chạy server kiểm tra thao tác thật.
5. **Commit & Update Trackers**: Cập nhật `PROGRESS.md`, ghi bẫy mới (nếu có) vào `PITFALLS.md` và `AGENTS.md`, rồi `git commit`.

## Tiêu chuẩn bắt buộc cho Guardrail & State Machine
- **Không nhảy cóc cấp độ**: Phải qua Mức 1 -> Mức 2 -> Mức 3 -> Mức 4 theo trạng thái lưu ở Backend DB.
- **Anti-Cheat Effort Gate**: Để mở khóa nấc tiếp theo, sinh viên phải thực sự thay đổi/chạy thử code (hoặc xác nhận đã thử) — chống bấm spam 4 lần liên tiếp để lấy gợi ý sát đáp án.
- **Multi-layer Output Filter**:
  1. Chặn từ khóa/mẫu câu xin đáp án trực tiếp ở input (nhưng vẫn trả gợi ý sư phạm đúng cấp độ thay vì lỗi thô).
  2. Quét output LLM: cấm block code hoàn chỉnh (> 2 dòng code hoặc chứa lời giải giống AST/token lời giải tham chiếu), cấm hàm/lời giải trực tiếp, nếu vi phạm tự động viết lại hoặc rơi về gợi ý an toàn theo template sư phạm.
