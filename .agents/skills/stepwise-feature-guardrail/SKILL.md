---
name: stepwise-feature-guardrail
description: >-
  Quy trình 5 bước (Explore -> Plan -> Code -> Verify -> Commit) cho từng tính năng cốt lõi của StepWise:
  AST error localization, isolated Python sandbox, 4-level hint state machine, anti-leak guardrail, và instructor analytics.
---

# StepWise Feature & Guardrail Builder

Kết hợp vòng lặp `3-feature` (Slide 30), `verification-before-completion`, chuẩn bảo mật FastAPI, và `gemini-api-dev`.

## Vòng lặp 5 bước cho mỗi tính năng
1. **Explore**: Đọc `SPEC.md`, `ARCHITECTURE.md`, `AGENTS.md`, `PROGRESS.md`, `PITFALLS.md` và code liên quan. Chưa sửa gì.
2. **Plan**: Xác định file sẽ sửa, tác động DB, edge cases khi sinh viên năm nhất dùng thật, và kịch bản kiểm chứng.
3. **Code**: Viết gọn, tối thiểu, tách tầng rõ ràng:
   - **Sandbox Rule**: Tuyệt đối không chạy `exec()` code sinh viên trong tiến trình FastAPI! Phải validate bằng `ast` (chặn import/builtin/dunder nguy hiểm) rồi chạy trong subprocess cô lập, timeout ngắn (`<= 2s`), lọc sạch biến môi trường nhạy cảm.
   - **LLM Rule**: Dùng `google-genai >= 3.5.0` (`client.interactions.create`) với `gemini-3.5-flash-lite` / `gemini-4-hydrogen` (cấm SDK/model deprecated `google-generativeai`, `gemini-1.5/2.0/2.5-*`). Giữ API key ở backend `.env`; hỗ trợ Groq fallback và Deterministic Socratic Fallback khi offline/chạm quota.
   - **State Machine & Effort Gate**: Khóa cứng thứ tự Mức `1 -> 2 -> 3 -> 4` ở backend DB; muốn mở nấc tiếp theo phải có lần chạy code khác (hash AST/code khác trước) sau lần nhận gợi ý gần nhất.
   - **Anti-Leak Output Guardrail**: Không tin prompt LLM đơn thuần. Luôn hậu kiểm đầu ra ở server (cấm block code dài > 2 dòng, kiểm tra độ tương đồng AST/token với `reference_solution`, phát hiện và chặn câu lệnh xin đáp án / jailbreak).
4. **Verify**: Chạy `uv run pytest` (bao gồm 20 ca prompt injection & sandbox escape), chạy `uv run ruff check .`, và test HTTP endpoint / giao diện thật.
5. **Commit & Track**: Cập nhật `PROGRESS.md`, ghi lỗi/bẫy mới (nếu có) vào `PITFALLS.md` & `AGENTS.md`, rồi `git commit`.
