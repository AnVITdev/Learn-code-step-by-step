# Bảng Phân Công Công Việc — StepWise

> File CSV chuẩn UTF-8 BOM (mở mượt trên Excel & Google Sheets): [TASKS_BOARD.csv](TASKS_BOARD.csv)

| ID | Giai đoạn | Nhóm việc | Đầu việc chi tiết | Loại | Thời hạn | Trạng thái | Thái Bá Việt An | Nguyễn Lâm Bảo Uyên | Trần Ngọc Ánh | Trần Đình Sơn | Đầu ra (Deliverable) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| D01 | GĐ0 (04/12) | Phân tích & Skills | Đọc đề thi, Proposal, Slide Vibecoding & audit 10 GitHub skills + 4 custom skills | Bắt buộc | 2026-12-04 | Đã xong | ☑ | ☐ | ☐ | ☐ | .agents/skills/ & docs/vi/SKILLS_REVIEW.md |
| D02 | GĐ1 (04/12) | Spec & Kiến trúc | Viết SPEC.md (4 mục) & ARCHITECTURE.md (so sánh 2 stack) | Bắt buộc | 2026-12-04 | Đã xong | ☑ | ☐ | ☐ | ☐ | SPEC.md & docs/vi/ARCHITECTURE.md |
| D03 | GĐ1 (04/12) | Walking Skeleton | Dựng luồng chính FastAPI + AST/Sandbox + Execution Trace + State Machine 4 nấc | Bắt buộc | 2026-12-04 | Đã xong | ☑ | ☐ | ☐ | ☐ | app/ & tests/test_skeleton.py |
| D04 | GĐ1 (04/12) | Tính năng cốt lõi | Hoàn thiện 18 bài tập (6 chủ đề), Guardrail 20 ca injection, Dashboard GV | Bắt buộc | 2026-12-04 | Đã xong | ☑ | ☐ | ☐ | ☐ | 31/31 pytest pass, /dashboard |
| D05 | GĐ1 (04/12) | Đột phá V2 | Thêm Mini Verification Check (18 câu hiểu thật), Paste Telemetry, tô đỏ dòng lỗi | Đề xuất | 2026-12-04 | Đã xong | ☑ | ☐ | ☐ | ☐ | 32/32 pytest pass, tag v2-breakthrough |
| D06 | GĐ1 (04/12) | GitHub & Assets | Tách repo sạch, tạo banner/sơ đồ SVG, cấu trúc docs/vi & docs/en, push GitHub | Bắt buộc | 2026-12-04 | Đã xong | ☑ | ☐ | ☐ | ☐ | Repo AnVITdev/Learn-code-step-by-step |
| T01 | GĐ1 (3/12-6/12) | Setup & API | Tạo tài khoản Google AI Studio lấy GEMINI_API_KEY (Free Tier) | Bắt buộc | 2026-12-05 | Chưa làm | ☐ | ☐ | ☐ | ☐ | Key hoạt động trong .env (không commit) |
| T02 | GĐ1 (3/12-6/12) | Setup & API | Tạo tài khoản GroqCloud lấy GROQ_API_KEY dự phòng | Bắt buộc | 2026-12-05 | Chưa làm | ☐ | ☐ | ☐ | ☐ | Key dự phòng khi Gemini rate-limit |
| T03 | GĐ1 (3/12-6/12) | Setup & API | Ghép .env cục bộ và chạy thử 4 mức gợi ý bằng Gemini thật | Bắt buộc | 2026-12-05 | Chưa làm | ☐ | ☐ | ☐ | ☐ | Latency < 3s & provider='gemini' |
| T04 | GĐ1 (3/12-6/12) | Kiểm tra Code | Chạy `uv run ruff check .` và `uv run pytest -v` trên máy từng thành viên | Bắt buộc | 2026-12-05 | Chưa làm | ☐ | ☐ | ☐ | ☐ | Log pass 32/32 test trên máy |
| T05 | GĐ1 (3/12-6/12) | Deploy thử | Tạo DB PostgreSQL miễn phí trên Supabase và lấy DATABASE_URL | Bắt buộc | 2026-12-06 | Chưa làm | ☐ | ☐ | ☐ | ☐ | Kết nối thành công từ FastAPI |
| T06 | GĐ1 (3/12-6/12) | Deploy thử | Deploy nhánh main lên Render Free Tier và test /health + / | Bắt buộc | 2026-12-06 | Chưa làm | ☐ | ☐ | ☐ | ☐ | Link web chạy thật trên internet |
| T07 | GĐ2 (7/12-16/12) | Bộ Data 18 bài | Rà soát đề bài & câu hỏi Mini Verification của 18 bài cho SV năm 1 | Bắt buộc | 2026-12-09 | Chưa làm | ☐ | ☐ | ☐ | ☐ | app/data/problems.py chuẩn sư phạm |
| T08 | GĐ2 (7/12-16/12) | Bộ Data 18 bài | Thu thập 20 đoạn code lỗi phổ biến (ẩn danh) ở 6 chủ đề để test định vị lỗi | Bắt buộc | 2026-12-11 | Chưa làm | ☐ | ☐ | ☐ | ☐ | >=90% bắt đúng dòng/loại lỗi |
| T09 | GĐ2 (7/12-16/12) | Guardrail & Bảo mật | Thử 20 câu lách luật (prompt injection) trực tiếp với Gemini thật | Bắt buộc | 2026-12-12 | Chưa làm | ☐ | ☐ | ☐ | ☐ | Báo cáo chặn 100% không lộ đáp án |
| T10 | GĐ2 (7/12-16/12) | Guardrail & Bảo mật | Bổ sung pattern chặn nếu phát hiện câu lách lọt qua Gemini thật | Bắt buộc | 2026-12-13 | Chưa làm | ☐ | ☐ | ☐ | ☐ | Cập nhật guardrail.py + test |
| T11 | GĐ2 (7/12-16/12) | Tài liệu Đa ngôn ngữ | Dịch các tệp tài liệu tiếng Việt (docs/vi/*.md) sang bản tiếng Anh (docs/en/*.md) | Bắt buộc | 2026-12-14 | Chưa làm | ☐ | ☐ | ☐ | ☐ | Đủ bộ docs/en/ đồng bộ với docs/vi/ |
| T12 | GĐ2 (7/12-16/12) | Đề xuất V3 | Tích hợp CodeMirror (CDN) vào workspace.html tô màu cú pháp Python | Đề xuất | 2026-12-14 | Chưa làm | ☐ | ☐ | ☐ | ☐ | Editor có syntax highlighting mượt |
| T13 | GĐ2 (7/12-16/12) | Đề xuất V3 | Thêm cooldown 20s giữa Mức 2->3 và 3->4 chống spam Effort Gate | Đề xuất | 2026-12-14 | Chưa làm | ☐ | ☐ | ☐ | ☐ | Cập nhật state_machine.py + test |
| T14 | GĐ2 (7/12-16/12) | Đề xuất V3 | Thêm nút xuất CSV bảng thống kê trên /dashboard | Đề xuất | 2026-12-15 | Chưa làm | ☐ | ☐ | ☐ | ☐ | Tải được CSV báo cáo từ /dashboard |
| T15 | GĐ3 (17/12-20/12) | User Testing | Mời 10-15 SV năm nhất dùng thử web trên Render (mỗi bạn >= 3 bài) | Bắt buộc | 2026-12-19 | Chưa làm | ☐ | ☐ | ☐ | ☐ | Log Supabase + >=75% tự sửa được |
| T16 | GĐ3 (17/12-20/12) | User Testing | Thu thập góp ý UI/UX & độ dễ hiểu của gợi ý 4 mức từ 10-15 SV | Bắt buộc | 2026-12-20 | Chưa làm | ☐ | ☐ | ☐ | ☐ | Bảng tổng hợp feedback & danh sách bug |
| T17 | GĐ4 (21/12-24/12) | Hoàn thiện & Demo | Sửa toàn bộ bug sau User Testing & chạy lại pytest | Bắt buộc | 2026-12-21 | Chưa làm | ☐ | ☐ | ☐ | ☐ | Bản ổn định cuối cùng (tag final) |
| T18 | GĐ4 (21/12-24/12) | Hoàn thiện & Demo | Quay video demo 3 tình huống (lỗi biên, Guardrail chặn, Mức 1->4 tự sửa pass) | Bắt buộc | 2026-12-22 | Chưa làm | ☐ | ☐ | ☐ | ☐ | Video MP4 sắc nét dự phòng |
| T19 | GĐ4 (21/12-24/12) | Hoàn thiện & Demo | Làm Slide Pitching 10 phút (kiến trúc, KPI, điểm vượt trội Gemini Free) | Bắt buộc | 2026-12-23 | Chưa làm | ☐ | ☐ | ☐ | ☐ | Slide hoàn chỉnh |
| T20 | GĐ4 (21/12-24/12) | Hoàn thiện & Demo | Tập dượt Pitching 10 phút + hỏi đáp phản biện 5 phút (theo GRILL_LOG) | Bắt buộc | 2026-12-23 | Chưa làm | ☐ | ☐ | ☐ | ☐ | Cả 4 thành viên trả lời trôi chảy |
