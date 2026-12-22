# Vận hành lớp học StepWise

## Chạy local

Từ thư mục chứa pyproject.toml, mở PowerShell và chạy hai lệnh sau.

```powershell
uv sync --locked
uv run --locked uvicorn app.main:app --host 127.0.0.1 --port 8000
```

- Mở [trang thực hành](http://127.0.0.1:8000/). Chọn **Dùng thử với tư cách khách** để thử 18 bài, kiểm tra code và xin gợi ý. Khách không thể nộp bài. Lịch sử khách có lưu trong DB nhưng không được tính vào thống kê lớp.
- Mở [dashboard](http://127.0.0.1:8000/dashboard) trên trình duyệt riêng của giảng viên. Tên đăng nhập là `teacher`. Mật khẩu nằm ở dòng `TEACHER_PASSWORD` trong file `.env` của máy chạy ứng dụng. Trình duyệt có thể nhớ HTTP Basic. Khi dùng máy chung, hãy dùng cửa sổ riêng tư và đóng toàn bộ cửa sổ riêng tư sau khi dùng.
- Chọn **Mật khẩu sinh viên**, nhập MSSV có 9 chữ số bắt đầu bằng 202 rồi nhập mật khẩu từ 6 đến 64 ký tự hoặc chọn **Tạo ngẫu nhiên**. Bấm **Lưu mật khẩu** và chờ xác nhận đúng MSSV trước khi gửi riêng cho sinh viên. Làm lại để đổi mật khẩu. Mã được cấp theo cách cũ vẫn dùng được tới khi đặt mật khẩu riêng. Đổi mật khẩu không đóng phiên đã đăng nhập.
- Sinh viên nhập MSSV và mật khẩu, bấm **Vào lớp**. Bấm **Thoát** sau buổi học. Cookie có hạn 8 giờ. Lần đăng nhập sau sẽ khôi phục tiến độ đã lưu. Bản nháp chưa chạy có thể mất khi tải lại trang.
- Bản sao mới có thể tạo .env từ .env.example nếu chưa có file. Khi thiếu mật khẩu, local chỉ mở chế độ khách. Chạy lệnh dưới đây hai lần để tạo hai giá trị riêng cho TEACHER_PASSWORD và SESSION_SECRET, lưu vào .env rồi khởi động lại. Tránh ghi đè các biến đang dùng.

```powershell
uv run --locked python -c "import secrets; print(secrets.token_urlsafe(32))"
```

## Trước khi cập nhật Vercel

1. Sao lưu dữ liệu cần giữ bằng công cụ của hệ thống đang dùng. Dữ liệu SQLite ở ổ tạm có thể mất khi đổi phiên chạy. Việc thêm DATABASE_URL không tự sao chép dữ liệu cũ. Kiểm tra riêng các bản ghi mang mã 202, không gán cho cá nhân khi chưa xác định được chủ sở hữu.
2. Tạo PostgreSQL và lấy URI kết nối có TLS. Với Supabase có thể dùng chuỗi kết nối pooler phù hợp môi trường serverless. Nếu dùng transaction pooler, kiểm tra khả năng hỗ trợ prepared statements trước khi đưa vào lớp.
3. Trong Vercel, đặt các biến cho đúng môi trường trước khi triển khai. Dùng DB và mật khẩu riêng cho Preview. Không đưa khóa vào Git, ảnh chụp hoặc biến public.

| Biến | Thiết lập |
| --- | --- |
| DATABASE_URL | Bắt buộc. Ví dụ `postgresql://user:password@host:5432/database?sslmode=require`. Tài khoản cần quyền tạo bảng và cập nhật schema lần đầu. |
| TEACHER_PASSWORD | Bắt buộc. Ít nhất 8 ký tự ASCII. Chỉ dùng mật khẩu đơn giản cho bản demo. |
| SESSION_SECRET | Khóa ngẫu nhiên riêng, ít nhất 24 ký tự. Khi nâng cấp bản cũ, chuyển mật khẩu giảng viên ngẫu nhiên cũ sang đây trước khi đổi mật khẩu để giữ mã sinh viên đã cấp. |
| GEMINI_API_KEY, GROQ_API_KEY | Tùy chọn. Nếu thiếu cả hai, hệ thống dùng gợi ý cục bộ. |
| SECURE_COOKIE | Vercel tự bật. Với dịch vụ HTTPS khác, đặt true. |

4. Triển khai bản thử trước, kiểm tra `/health`, danh sách 18 bài chuẩn, dashboard yêu cầu đăng nhập, hai khách độc lập và luồng nộp bài. Dùng dữ liệu giả cho bài thử. Chạy lại bản thử để xác nhận bài nộp còn trên PostgreSQL. Chỉ chuyển sang Production sau khi các bước này đạt.
5. Với AI thật, dùng bài mẫu không có dữ liệu cá nhân. Chạy code sai và xin gợi ý. Xem log `LLM route done` để xác định provider, độ trễ và lọc đáp án. Kiểm tra từng nhà cung cấp bằng môi trường thử riêng. Giá trị llm_ready chỉ cho biết có khóa cấu hình. Khi bật AI, một phần code và câu hỏi của sinh viên được gửi tới nhà cung cấp.
6. Nếu cần quay lại, chọn bản triển khai trước, kiểm tra khả năng đọc schema và đối chiếu dữ liệu với bản sao lưu. Tránh chuyển lớp đang hoạt động về SQLite tạm.

## Kiểm thử lại trên máy

```powershell
uv run --locked ruff check .
uv run --locked pytest -q
uv run --locked --with playwright python scripts/browser_check.py
```

Lệnh cuối cần Edge và tự dùng DB SQLite tạm. Bộ kiểm thử AI dùng máy chủ HTTP mô phỏng trên loopback. Kiểm tra đồng thời quy mô nhỏ không chứng minh sức tải của lớp đông. Giới hạn tần suất hiện tính theo tiến trình. Cần kiểm tra lại khi chạy nhiều instance.
