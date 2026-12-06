# Sơ Đồ Kiến Trúc, Tuần Tự & Luồng Thực Thi — StepWise

> Bộ sơ đồ trực quan dạng SVG giúp sinh viên năm nhất và Ban Giám Khảo dễ dàng nắm bắt cấu trúc hệ thống, luồng dữ liệu, cơ chế sandbox và bộ bảo vệ Socratic của StepWise.  
> Tất cả sơ đồ phản ánh đúng mã nguồn hiện tại trong `app/` (`main.py`, `models.py`, `checker/`, `tutor/`).

---

## 1. Kiến Trúc Tổng Thể Hệ Thống (`System Architecture`)

- **Tầng Trình duyệt (Client)**: Tách biệt hoàn toàn Workspace làm bài cho sinh viên (`/`) và Dashboard theo dõi cho giảng viên (`/dashboard`); tuyệt đối không chứa API key hay test ẩn.
- **Tầng FastAPI (`app/main.py`, `config.py`)**: Gắn các header bảo mật HTTP (`X-Frame-Options: DENY`, `nosniff`) và điều phối yêu cầu tới đúng dịch vụ.
- **3 nhánh dịch vụ cốt lõi**: **Bộ kiểm chứng** (`AST Guard` + `Sandbox` + `Tracer`), **Gia sư Socratic** (`State Machine` + `Guardrail` + `LLM Router`), và **Thống kê & Xuất CSV** an toàn.
- **Tầng Dữ liệu & AI**: Lưu phiên và log bằng `SQLModel` (`SQLite` local hoặc `Supabase PostgreSQL`), gọi AI theo chuỗi `Gemini → Groq → Bộ gợi ý Offline (0đ)`.

![Kiến trúc tổng thể hệ thống StepWise](../../assets/diagrams/system-architecture.svg)

<details>
<summary>Mã Mermaid (tham khảo)</summary>

```mermaid
flowchart TB
    subgraph Client["Client Tier (Browser)"]
        WS["Workspace IDE (/ - 2 Columns, Line Numbers, Error Highlight, Paste Telemetry)"]
        DASH["Instructor Dashboard (/dashboard - KPIs, Student/Problem Tables, CSV Export)"]
    end

    subgraph WebAPI["FastAPI Application & Middleware (app/main.py)"]
        SEC["Security Headers Middleware (X-Frame-Options, nosniff, Referrer-Policy)"]
        API["REST & SSR Routes (/health, /api/problems, /api/sessions/*, /api/code/run, /api/hints/request, /api/dashboard/*)"]
        CFG["Settings Loader (app/config.py - Env Secrets & Limits)"]
    end

    subgraph Checker["Deterministic Verification Engine (app/checker/)"]
        AST["AST Guard (ast_guard.py - Blocked Modules, Dunder/Frame, Alias, DoS Check, Normalized Hash)"]
        SBX["Isolated Subprocess Sandbox (sandbox.py - python -I, Timeout 2s, RLIMIT_AS/CPU)"]
        TRC["Execution Tracer & Comparator (values_equal, sys.settrace Top-20 Steps)"]
    end

    subgraph Tutor["Socratic AI Tutor & Guardrails (app/tutor/)"]
        SM["4-Level State Machine (state_machine.py - Rate Limits, Effort Gate, 15s Cooldown)"]
        ING["Input Injection Guard (guardrail.py - 29+ VN/EN Patterns)"]
        RTR["LLM Router (llm_router.py - Lean Context & Cached Client)"]
        OUT["Output Anti-Leak Filter (guardrail.py - Code Block, def/return/lambda, Similarity)"]
    end

    subgraph External["Persistence & AI Providers"]
        DB[("SQLModel DB (SQLite Dev / Supabase PostgreSQL Prod)")]
        GEM["Google Gemini API (google-genai Interactions API)"]
        GRQ["GroqCloud API (Fallback 1)"]
        DET["Deterministic Socratic Engine (Offline Fallback 2)"]
    end

    WS -->|HTTP JSON| SEC
    DASH -->|HTTP JSON / CSV| SEC
    SEC --> API
    CFG --> API
    API -->|POST /api/code/run| AST
    AST -->|Safe AST| SBX
    SBX --> TRC
    API -->|POST /api/hints/request| SM
    SM --> ING
    ING -->|Clean Question| RTR
    RTR -->|Primary| GEM
    RTR -->|Fallback 1| GRQ
    RTR -->|Fallback 2| DET
    GEM --> OUT
    GRQ --> OUT
    DET --> OUT
    API <--> DB
    SM <--> DB
```

</details>

---

## 2. Cây Thư Mục & Vai Trò Các Module (`app/`)

- **Lõi ứng dụng (`app/`)**: `main.py` nhận request và trả HTML/JSON, `config.py` nạp biến môi trường, `db.py` quản lý kết nối DB và nạp 18 bài tập, `models.py` định nghĩa 4 bảng dữ liệu và schema API.
- **Bộ kiểm chứng (`app/checker/`)**: Tách riêng `ast_guard.py` (quét mã độc, tính hash bỏ qua khoảng trắng) và `sandbox.py` (chạy cô lập `python -I` và ghi vết biến).
- **Gia sư AI (`app/tutor/`)**: Tách riêng `state_machine.py` (khóa 4 mức, Effort/Cooldown Gate), `guardrail.py` (chặn xin đáp án & lọc code rò rỉ) và `llm_router.py` (định tuyến AI & fallback offline).
- **Dữ liệu & Giao diện**: `data/problems.py` lưu 18 bài tập kèm test ẩn và câu hỏi hiểu thật; `templates/` chứa 2 trang HTML cho sinh viên và giảng viên.

![Cây thư mục và vai trò các module trong app](../../assets/diagrams/module-tree.svg)

---

## 3. Luồng Học Tập & Chống Gian Lận End-to-End

- **Chạy trước khi hỏi**: Sinh viên chọn 1 trong 18 bài (giới hạn tạo phiên 15 lượt/phút/IP), chạy thử code (`Ctrl+Enter`, tối đa 30 lượt/phút theo cả `student_code` và `IP`) để sandbox tách biệt `ns_public`/`ns_trace` khỏi `ns_hidden` (bỏ `stdout` khi chạy test ẩn).
- **Chặn xin đáp án ngay cửa vào**: Guardrail chuẩn hóa NFKC, loại ký tự ẩn, giải mã leetspeak để chặn yêu cầu xin đáp án/jailbreak trước khi trừ quota và ghi `HintLog` cho giảng viên xem.
- **Sửa thật & giới hạn hỏi lại**: Để lên Mức 2–4, sinh viên phải sửa logic trong thân hàm mục tiêu (khác AST chuẩn hóa), chờ 15 giây (Mức 3–4), và chỉ được hỏi lại tối đa 2 lần cho mỗi mức đã mở trong một phiên.
- **Pass test chưa phải là xong**: Sau khi đạt 100% test công khai & ẩn, sinh viên trả lời câu hỏi hiểu bản chất lỗi; hệ thống ẩn `explanation` khi sai lần đầu và khóa theo cặp `(IP, bài)` trong 300s nếu sai 2 lần.

![Luồng học tập và chống gian lận end-to-end](../../assets/diagrams/learning-flow.svg)

<details>
<summary>Mã Mermaid (tham khảo)</summary>

```mermaid
sequenceDiagram
    autonumber
    actor Student as Sinh viên
    participant UI as Workspace UI
    participant API as FastAPI Backend
    participant Checker as AST & Sandbox
    participant Tutor as State Machine & Guardrail
    participant LLM as Gemini / Groq / Fallback
    participant DB as SQLModel DB

    Student->>UI: Chọn bài tập & nhập mã SV
    UI->>API: POST /api/sessions/start
    API->>DB: Tạo hoặc khôi phục PracticeSession (L0)
    DB-->>API: SessionStateResponse
    API-->>UI: Starter code / code gần nhất

    Student->>UI: Chạy code còn lỗi (Ctrl + Enter)
    UI->>API: POST /api/code/run (code + pasted_chars)
    API->>Checker: analyze_student_ast + run_in_sandbox (python -I)
    Checker-->>API: FAIL + error_line + ast_hint + trace_steps
    API->>DB: Lưu SubmissionAttempt & cập nhật paste_events_count
    API-->>UI: Tô đỏ dòng lỗi + bảng Execution Trace

    Student->>UI: Thử xin đáp án trực tiếp
    UI->>API: POST /api/hints/request (question="viet code dap an")
    API->>Tutor: detect_prompt_injection(question)
    Tutor-->>API: BLOCKED (prompt_injection_detected=true)
    API->>DB: Ghi HintLog (provider="guardrail_block")
    API-->>UI: Thông báo chặn từ Guardrail

    Student->>UI: Bấm xin gợi ý hợp lệ (Mức 1)
    UI->>API: POST /api/hints/request
    API->>Tutor: Kiểm tra Rate Limit + Effort Gate + Level Lock
    Tutor->>LLM: Gửi ngữ cảnh gọn (error_line, ast_hint, code)
    LLM-->>Tutor: Gợi ý Mức 1 (Socratic)
    Tutor->>Tutor: validate_and_sanitize_hint()
    Tutor->>DB: Lưu HintLog & nâng lên Mức 1
    API-->>UI: Hiển thị gợi ý Mức 1

    Student->>UI: Chưa sửa code nhưng đòi mở Mức 2
    UI->>API: POST /api/hints/request
    API->>Tutor: Kiểm tra normalized_code_hash
    Tutor-->>API: Từ chối (Effort Gate)

    Student->>UI: Tự sửa logic và chạy lại pass 100%
    UI->>API: POST /api/code/run
    API->>Checker: Pass toàn bộ public + hidden tests
    API->>DB: Cập nhật solved=true
    API-->>UI: PASS 100% + Mini Verification Question

    Student->>UI: Chọn câu trả lời kiểm tra hiểu thật
    UI->>API: POST /api/sessions/verify-comprehension
    API->>DB: Xác thực & ghi comprehension_passed=true
    API-->>UI: Hoàn thành bài tập
```

</details>

---

## 4. Hai Đường Ống Xử Lý Cốt Lõi & Quy Trình Kiểm Thử

### 4.1. Đường ống `/api/code/run` & `/api/hints/request`

- **Đường ống A (`/api/code/run` — 7 bước)**: Kiểm tra payload (≤25KB) & giới hạn tạo phiên (15/phút/IP) → rate limit kép (30/phút theo SV & IP) → quét `AST Guard` → sandbox `python -I` (2s, 128MB) chạy `ns_public` → `sys.settrace` (≤20 bước) trên `ns_trace` → chạy `ns_hidden` độc lập (bỏ `stdout`, ép kiểu JSON thuần) → lưu DB.
- **Đường ống B (`/api/hints/request` — 7 bước)**: Chặn IP burst 3x & quét `Injection Guard` (NFKC/leetspeak) → rate limit kép (20/phút theo SV & IP) → kiểm tra đã chạy code, khóa thứ tự 1→4 & giới hạn 2 lần hỏi lại/mức → `Effort Gate` (đổi AST thân hàm) → `Cooldown Gate` (15s cho Mức 3–4) → `LLM Router` → lọc chống lộ code/biểu thức đầu ra & lưu `HintLog`.
- **Các nhánh màu đỏ**: Thể hiện rõ mọi điểm dừng an toàn khi tạo phiên/chạy quá nhanh, vi phạm AST/timeout, cố xin đáp án, hỏi lại quá 2 lần, chưa sửa logic hoặc AI đầu ra rò rỉ đáp án.

![Hai đường ống xử lý chạy code và xin gợi ý](../../assets/diagrams/hint-pipeline.svg)

<details>
<summary>Mã Mermaid (tham khảo)</summary>

```mermaid
flowchart LR
    subgraph RunPipeline["Pipeline A: Code Verification (/api/code/run)"]
        R1["1. Validate Payload (<=25KB)"] --> R2["2. Run Rate Limiter (30/min)"]
        R2 --> R3["3. AST Guard (Modules, Dunder, Alias, DoS)"]
        R3 --> R4["4. Subprocess python -I (2s, 128MB, CPU 2s)"]
        R4 --> R5["5. Public & Hidden Comparator (values_equal)"]
        R5 --> R6["6. sys.settrace Capture (First Public Fail)"]
        R6 --> R7["7. Save Attempt & Effort Hash"]
    end

    subgraph HintPipeline["Pipeline B: Socratic Tutor (/api/hints/request)"]
        H1["1. Hint Rate Limiter (12/min)"] --> H2["2. Input Injection Guard (VN/EN)"]
        H2 --> H3["3. Run Precheck & Sequential Lock"]
        H3 --> H4["4. Effort Gate (AST Hash Diff)"]
        H4 --> H5["5. Cooldown Gate (15s for L3/L4)"]
        H5 --> H6["6. Router (Gemini -> Groq -> Deterministic)"]
        H6 --> H7["7. Output Anti-Leak Filter & HintLog"]
    end
```

</details>

### 4.2. Quy trình kiểm soát chất lượng kỹ thuật (Dev Workflow)

- **Kiểm tra từ đặc tả đến thực thi**: Mọi thay đổi đều đi qua `SPEC.md` → tách task → TDD → kiểm tra tĩnh (`ruff check .`) → bộ test tự động (`pytest -v`) → kiểm tra server thực tế và cập nhật nhật ký.

<details>
<summary>Mã Mermaid (tham khảo)</summary>

```mermaid
flowchart LR
    W1["1. SPEC.md & Boundary Check"] --> W2["2. Plan & Task Breakdown"]
    W2 --> W3["3. TDD / Red-Green Implementation"]
    W3 --> W4["4. Static Gate (ruff check .)"]
    W4 --> W5["5. Automated Suite (pytest -v)"]
    W5 --> W6["6. Live Server Smoke & Security Probe"]
    W6 --> W7["7. Update PROGRESS.md & PITFALLS.md"]
```

</details>

---

## 5. Máy Trạng Thái Gợi Ý 4 Mức & Làm Chủ Kiến Thức

- **Mở khóa tuần tự Mức 0 → 4**: Phiên mới bắt đầu ở Mức 0; chạy code sai mở đường xin Mức 1 (câu hỏi gợi mở), rồi lần lượt lên Mức 2 (khoanh vùng), Mức 3 (khái niệm), Mức 4 (hướng sửa bằng lời).
- **Vòng lặp chặn tại chỗ (màu đỏ)**: Nếu AST chuẩn hóa thân hàm không đổi, vượt quá 2 lần hỏi lại ở cùng một mức, hoặc chưa chờ đủ 15 giây trước Mức 3–4, hệ thống giữ nguyên trạng thái và từ chối mở tiếp.
- **Lối tắt về đích xanh**: Ở bất kỳ mức nào (từ Mức 0 đến Mức 4), hễ sửa đúng và vượt qua 100% test công khai lẫn test ẩn là chuyển ngay sang `Đã giải (Solved)`.
- **Xác nhận hiểu thật hoặc bị khóa**: Từ `Đã giải`, trả lời đúng chuyển sang `Đã hiểu (Verified)`; sai lần 1 ẩn `explanation`, sai đủ 2 lần chuyển sang `Bị khóa hiểu thật` (khóa cặp IP + bài 300s rồi mới hiện giải thích).

![Máy trạng thái gợi ý 4 mức và xác nhận hiểu thật](../../assets/diagrams/hint-state-machine.svg)

<details>
<summary>Mã Mermaid (tham khảo)</summary>

```mermaid
stateDiagram-v2
    [*] --> L0_Unstarted: start_session()
    L0_Unstarted --> L0_Attempted: RunCode (Fail)
    L0_Unstarted --> Solved: RunCode (Pass 100%)
    L0_Attempted --> L1_Socratic: RequestHint L1
    L1_Socratic --> L1_Socratic: Same AST Hash (Effort Gate Blocked)
    L1_Socratic --> L2_Region: Edit Code + Run + RequestHint L2
    L2_Region --> L2_Region: Cooldown < 15s (Cooldown Gate Blocked)
    L2_Region --> L3_Concept: Edit + Run + Wait >= 15s + RequestHint L3
    L3_Concept --> L4_NearSolution: Edit + Run + Wait >= 15s + RequestHint L4
    L0_Attempted --> Solved: RunCode (Pass 100%)
    L1_Socratic --> Solved: RunCode (Pass 100%)
    L2_Region --> Solved: RunCode (Pass 100%)
    L3_Concept --> Solved: RunCode (Pass 100%)
    L4_NearSolution --> Solved: RunCode (Pass 100%)
    Solved --> ComprehensionVerified: verify_comprehension() Pass
    ComprehensionVerified --> [*]
```

</details>
