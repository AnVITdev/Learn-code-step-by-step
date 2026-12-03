---
name: stepwise-skeleton-builder
description: >-
  Quy trình dựng và kiểm chứng bản Walking Skeleton (chạy thông luồng chính, mốc 2-skeleton)
  cho StepWise. Dùng khi xây dựng luồng đầu-cuối tối giản trước khi thêm tính năng phụ.
---

# StepWise Walking Skeleton Builder

## Mục tiêu
Nối thông toàn bộ đường ống kiến trúc với giao diện và tính năng tối thiểu nhưng **chạy thật từ đầu đến cuối**:
`Chọn bài -> Gõ & chạy code Python -> AST + Sandbox Test Checker -> Định vị dòng lỗi -> Mở gợi ý theo State Machine 4 mức -> Bộ lọc chống lộ đáp án -> Lưu DB -> Sửa đúng & Pass`.

## Quy tắc thực thi
1. **Giữ Diff Tối Thiểu (theo tinh thần `ponytail`)**: Chỉ dựng đúng 1 bài tập hoặc bộ seed gọn, 1 giao diện sạch đủ bấm thử toàn luồng, không thêm chức năng nằm trong mục "Không làm" của `SPEC.md`.
2. **Bảo mật từ ngày đầu**:
   - API keys (`GEMINI_API_KEY`, `GROQ_API_KEY`) chỉ đọc từ biến môi trường (`.env` trong `.gitignore`), tuyệt đối không gửi xuống client/HTML/JS.
   - Code sinh viên chạy trong **sandbox tách tiến trình (subprocess)** có timeout ngắn, giới hạn bộ nhớ/output, chặn module nguy hiểm (`os`, `subprocess`, `sys`, `socket`, `open`, `__import__`, `eval`, `exec`) bằng kiểm tra AST trước khi thực thi.
3. **Chạy được cả khi chưa có API Key (Graceful Offline Fallback)**:
   - Nếu `GEMINI_API_KEY` chưa cấu hình hoặc chạm rate limit, hệ thống tự chuyển sang Groq (nếu có) hoặc **Deterministic Pedagogical Hint Engine** dựa trên kết quả phân tích AST & lỗi sai để luồng chính luôn thông suốt 100% khi chấm bài/demo.
4. **Kiểm chứng thật (`verification-before-completion`)**:
   - Chạy `uv run pytest` pass 100%.
   - Khởi động server thật và kiểm tra luồng HTTP/UI end-to-end trước khi gắn tag `2-skeleton`.
