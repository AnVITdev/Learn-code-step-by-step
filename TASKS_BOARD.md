# Bảng Phân Công Công Việc Chi Tiết — StepWise

> File CSV tương ứng để import thẳng vào Google Sheets / Excel: [TASKS_BOARD.csv](TASKS_BOARD.csv)

| ID | Giai đoạn | Nhóm việc | Đầu việc chi tiết (chia nhỏ) | Loại | Hạn | Đầu ra |
|---|---|---|---|---|---|---|
| **T01** | GĐ1 | Setup & API | Tạo tài khoản Google AI Studio lấy `GEMINI_API_KEY` (Free Tier) | Bắt buộc | 05/12 | Key hoạt động trong `.env` |
| **T02** | GĐ1 | Setup & API | Tạo tài khoản GroqCloud lấy `GROQ_API_KEY` dự phòng | Bắt buộc | 05/12 | Key dự phòng khi Gemini chạm limit |
| **T03** | GĐ1 | Setup & API | Ghép `.env` cục bộ, chạy thử gợi ý 4 mức với Gemini thật | Bắt buộc | 05/12 | Latency `< 3s`, `provider='gemini'` |
| **T04** | GĐ1 | Kiểm tra Code | Chạy `uv run ruff check .` & `uv run pytest -v` xác nhận pass | Bắt buộc | 05/12 | 32/32 test pass |
| **T05** | GĐ1 | Deploy | Tạo DB PostgreSQL miễn phí trên Supabase, lấy `DATABASE_URL` | Bắt buộc | 06/12 | Kết nối thành công từ FastAPI |
| **T06** | GĐ1 | Deploy | Deploy nhánh `main` lên Render Free, test `/health` và `/` | Bắt buộc | 06/12 | Link web chạy thật |
| **T07** | GĐ2 | Bộ Data | Rà soát đề bài & ví dụ của 18 bài (6 chủ đề) cho SV năm 1 | Bắt buộc | 09/12 | `app/data/problems.py` chuẩn |
| **T08** | GĐ2 | Bộ Data | Thu thập 20 đoạn code lỗi phổ biến (ẩn danh) ở 6 chủ đề để test | Bắt buộc | 11/12 | `>= 90%` bắt đúng dòng/loại lỗi |
| **T09** | GĐ2 | Guardrail | Thử 20 câu lách luật (prompt injection) trực tiếp với Gemini thật | Bắt buộc | 12/12 | 100% bị chặn không lộ đáp án |
| **T10** | GĐ2 | Guardrail | Bổ sung pattern chặn nếu phát hiện câu lách lọt qua Gemini thật | Bắt buộc | 13/12 | Cập nhật `guardrail.py` + test |
| **T11** | GĐ2 | Đề xuất V3 | Tích hợp CodeMirror (CDN) vào `workspace.html` tô màu cú pháp | Đề xuất | 14/12 | Editor có syntax highlighting |
| **T12** | GĐ2 | Đề xuất V3 | Thêm cooldown 20s giữa Mức 2→3 và 3→4 chống spam Effort Gate | Đề xuất | 14/12 | Cập nhật `state_machine.py` |
| **T13** | GĐ2 | Đề xuất V3 | Thêm nút xuất CSV bảng thống kê trên `/dashboard` | Đề xuất | 15/12 | Tải được file CSV báo cáo |
| **T14** | GĐ3 | User Test | Mời 10–15 SV năm nhất dùng thử trên Render (mỗi bạn >= 3 bài) | Bắt buộc | 19/12 | `>= 75%` tự sửa được bài |
| **T15** | GĐ3 | User Test | Thu thập góp ý UI/UX & độ dễ hiểu của gợi ý 4 mức | Bắt buộc | 20/12 | Danh sách bug/cải tiến |
| **T16** | GĐ4 | Hoàn thiện | Sửa toàn bộ bug sau User Testing & chạy lại `pytest` | Bắt buộc | 21/12 | Bản ổn định cuối cùng |
| **T17** | GĐ4 | Demo | Quay video demo 3 tình huống (lỗi biên, Guardrail chặn, Mức 1→4) | Bắt buộc | 22/12 | Video MP4 dự phòng |
| **T18** | GĐ4 | Pitching | Làm Slide Pitching 10 phút (kiến trúc, KPI, điểm hơn Gemini Free) | Bắt buộc | 23/12 | Slide hoàn chỉnh |
| **T19** | GĐ4 | Pitching | Tập dượt Pitching 10 phút + Q&A 5 phút theo `GRILL_LOG.md` | Bắt buộc | 23/12 | Cả 4 bạn trả lời trôi chảy |
