# Ghi Chú Cản Trở, Bẫy & Lỗi Đã Gặp (Pitfalls Log)

> File sống ghi nhận mọi lỗi kỹ thuật, cản trở môi trường, lỗ hổng thiết kế gặp phải trong quá trình làm dự án — kèm nguyên nhân gốc rễ và quy tắc phòng tránh để **không lặp lại**. Các bẫy cốt lõi sẽ được đồng bộ ngắn gọn vào `AGENTS.md`.

---

## 1. Bẫy Môi Trường & Công Cụ (Tooling & Environment)

### [PIT-001] PowerShell 5.1 vỡ chuỗi trích dẫn khi chạy `python -c "..."`
- **Gặp ở bước**: Audit GitHub API bằng Python inline.
- **Hiện tượng**: Lệnh `python -c "... f\"{r}\" ..."` bị PowerShell 5.1 parse nhầm `stars=` thành cmdlet (`CommandNotFoundException`).
- **Nguyên nhân**: Windows PowerShell 5.1 xử lý dấu ngoặc kép và escape `\"` khác hoàn toàn Bash/POSIX.
- **Cách phòng tránh**: Luôn dùng here-string `@' ... '@ | python -` trong PowerShell 5.1, hoặc chạy file script `.py` bằng `uv run python ...`.

### [PIT-002] GitHub REST API Unauthenticated Rate Limit (HTTP 403)
- **Gặp ở bước**: Kiểm tra danh sách tệp của 10 repo skills qua `api.github.com`.
- **Hiện tượng**: Sau vài repo đầu, GitHub trả về `HTTP Error 403: rate limit exceeded` (giới hạn 60 req/giờ cho IP chưa xác thực).
- **Cách phòng tránh**: Dùng `git clone --depth 1 --filter=blob:none --sparse` vào thư mục tạm (`scratch/`) để tải đúng thư mục skill cần kiểm tra bảo mật mà không bị chặn rate limit.

### [PIT-003] Tên file gốc có khoảng trắng và dấu tiếng Việt
- **Gặp ở bước**: Đọc tài liệu khởi tạo (`Đề thi hackathon.docx`, `PROPOSAL of team StepWise .docx` có khoảng trắng trước `.docx`).
- **Rủi ro**: Nếu script hoặc lệnh shell không bọc dấu ngoặc kép sẽ bị tách tham số; dễ tạo nhầm thư mục con hoặc lỗi đường dẫn trên Git/CI.
- **Cách phòng tránh**: Luôn bọc đường dẫn trong `"..."`; các file mã nguồn & tài liệu kỹ thuật mới đặt tên ASCII/snake_case hoặc UPPERCASE chuẩn (`SPEC.md`, `AGENTS.md`, `ARCHITECTURE.md`, `PROGRESS.md`).

### [PIT-008] `uv sync` báo warning hardlink khi cache (ổ C:) khác ổ dự án (ổ E:)
- **Gặp ở bước**: Chạy `uv sync` tại `e:\Project\Learn code step by step`.
- **Hiện tượng**: `warning: Failed to hardlink files; falling back to full copy.`
- **Ảnh hưởng**: Không lỗi, chỉ tốn thêm ít dung lượng/thời gian copy lần đầu. Có thể thêm `--link-mode=copy` hoặc `UV_LINK_MODE=copy` nếu muốn tắt cảnh báo.

---

## 2. Bẫy Bảo Mật & Hệ Sinh Thái Skills

### [PIT-004] Repo clone/spam thổi phồng lượt cài trên `skills.sh`
- **Gặp ở bước**: Chạy `npx skills find superpowers`.
- **Hiện tượng**: Xuất hiện hàng loạt bản sao như `101-skills/superpowers`, `magentosh/superpowers`, `skills-shell/superpowers` với hàng triệu lượt cài ảo cho các skill không liên quan (`ai-video-generation`, `twitter-automation`).
- **Rủi ro**: Cài nhầm skill giả mạo có thể dính script độc hại hoặc prompt injection (như cảnh báo Slide 37: 157/98.380 skill độc hại).
- **Cách phòng tránh**: Chỉ chọn repo chính chủ (`obra/superpowers`, `fastapi/fastapi`, `anthropics/skills`, `openai/skills`, `trailofbits/skills`, v.v.); luôn tải về sandbox kiểm tra toàn bộ cây file & từ khóa nguy hiểm trước khi đưa vào `.agents/skills/`.

### [PIT-005] Skill chứa hook shell Unix khi chạy trên Windows
- **Gặp ở bước**: Audit `trailofbits/skills@modern-python`.
- **Hiện tượng**: Thư mục plugin gốc đi kèm `hooks/setup-shims.sh` và shims cho Unix.
- **Cách phòng tránh**: Chỉ copy phần thuần tài liệu/quy trình (`skills/modern-python/`) vào `.agents/skills/`, không copy thư mục `hooks/` tự động chạy script nền.

---

## 3. Bẫy Kiến Trúc & AI (Từ đọc Proposal & Gemini Skill)

### [PIT-006] Dùng nhầm SDK và Model Gemini đã deprecated
- **Gặp ở bước**: Đối chiếu Proposal ("Gemini API dòng Flash") với skill `gemini-api-dev`.
- **Hiện tượng**: Các thư viện `google-generativeai` và model `gemini-1.5-*`, `gemini-2.0-*`, `gemini-2.5-*` đều đã deprecated.
- **Cách phòng tránh**: Bắt buộc dùng SDK mới `google-genai >= 3.5.0` (`client.interactions.create(...)`) và model hiện hành (`gemini-4-hydrogen` hoặc `gemini-3.5-flash-lite`), đồng thời thiết kế fallback sang Groq / bộ gợi ý cục bộ để app không bao giờ chết khi thiếu key hoặc chạm rate limit.

### [PIT-007] Lưu dữ liệu vào SQLite trên Render Free có thể mất sau khi restart
- **Phát hiện sớm khi thiết kế**: Render Free sử dụng ephemeral filesystem; mỗi lần spin down/redeploy file `.db` cục bộ bị reset.
- **Cách phòng tránh**: Dùng SQLModel tách lớp Database URL qua biến môi trường `DATABASE_URL`: local dev chạy SQLite nhanh gọn, khi deploy Render trỏ thẳng `DATABASE_URL` sang PostgreSQL miễn phí của Supabase.

### [PIT-009] Tham số `temperature` bị bỏ qua / cảnh báo deprecated trên Gemini 3.6+ / Gemini 4
- **Gặp ở bước**: Đọc tài liệu chính thức `gemini-api-guides/text-generation.md` qua Gemini Docs MCP khi code `llm_router.py`.
- **Hiện tượng**: Gemini 4 và Gemini 3.6+ bỏ qua `temperature`, `top_p`, `top_k` và trả warning header nếu truyền vào `generation_config`.
- **Cách phòng tránh**: Chỉ truyền `max_output_tokens` (hoặc `thinking_level`) trong `generation_config` khi gọi `client.interactions.create(...)`.

### [PIT-010] Lỗi `BLE001` (blind `except Exception`) và `PLW1510` (thiếu `check=`) khi chạy Ruff
- **Gặp ở bước**: Chạy `uv run ruff check .` trên mã nguồn `2-skeleton`.
- **Cách phòng tránh**: Bắt rõ lớp ngoại lệ cụ thể (`APIError`, `httpx.HTTPError`, `ValueError`...) kèm `logger.warning`, và luôn ghi rõ `check=False` khi dùng `subprocess.run` trong sandbox.

### [PIT-011] Lỗi so sánh `bool` vs `int` và sai số `float` khi chấm test case Python
- **Phát hiện khi rà code `sandbox.py`**: Trong Python `True == 1` và `False == 0` là `True`; ngoài ra phép tính `float` có sai số dấu phẩy động (`0.1 + 0.2 != 0.3`).
- **Cách phòng tránh**: Kiểm tra chặt `type(actual) is type(expected)` cho `bool` trước khi kiểm tra giá trị, và dùng `math.isclose` cho kết quả kiểu `float`.

### [PIT-012] Hai lệnh `edit_file` chạy song song trên cùng 1 file gây lỗi lock file trên Windows
- **Gặp ở bước**: Sửa đồng thời 2 chỗ trong `tests/test_features.py`.
- **Hiện tượng**: Lỗi `The requested operation cannot be performed on a file with a user-mapped section open`.
- **Cách phòng tránh**: Khi sửa nhiều đoạn trong cùng một file, thực hiện tuần tự hoặc gộp thành 1 lần sửa thay vì gọi song song.

### [PIT-013] Không di chuyển trực tiếp `.venv` khi đổi thư mục repo
- **Gặp ở bước**: Tách repo dự án vào thư mục con `stepwise/`.
- **Nguyên nhân**: Các file `.exe` trong `.venv\Scripts\` nhúng cứng đường dẫn tuyệt đối cũ; di chuyển nguyên `.venv` dễ hỏng lệnh `uv run`.
- **Cách phòng tránh**: Xóa `.venv` cũ và chạy lại `uv sync --link-mode=copy` ngay bên trong `stepwise/`.
