**English** | [Tiếng Việt](README.vi.md)

# StepWise — Learn Code Step by Step

[![CI](https://github.com/AnVITdev/Learn-code-step-by-step/actions/workflows/ci.yml/badge.svg)](https://github.com/AnVITdev/Learn-code-step-by-step/actions/workflows/ci.yml)
[![CodeQL Security](https://github.com/AnVITdev/Learn-code-step-by-step/actions/workflows/security.yml/badge.svg)](https://github.com/AnVITdev/Learn-code-step-by-step/actions/workflows/security.yml)
[![Version](https://img.shields.io/github/v/tag/AnVITdev/Learn-code-step-by-step?label=version&color=1d4ed8)](https://github.com/AnVITdev/Learn-code-step-by-step/tags)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115%2B-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![License](https://img.shields.io/github/license/AnVITdev/Learn-code-step-by-step)](LICENSE)

![StepWise Banner](assets/banner.svg)

An interactive Python learning workspace powered by **deterministic AST verification**, an **isolated execution sandbox with live variable tracing**, a **4-level Socratic hint state machine**, a **multi-layer anti-leak guardrail**, **post-pass comprehension checks**, and an **instructor analytics dashboard**.

> Built by **Team StepWise** for **SoDiTEC Hackathon 2026** (Track 3: Step-by-Step Guided Practice).

![Architecture Flow](assets/diagrams/system-architecture.svg)

## Why StepWise Surpasses Raw AI Chatbots (ChatGPT / Gemini Web)
1. **Zero-Hallucination Error Localization**: Validates Python AST and executes public + hidden tests in an isolated subprocess (`python -I`, 2s timeout) to pinpoint the exact failing line and produce a step-by-step **Execution Trace**.
2. **Backend-Enforced 4-Level Hint Locking**: Unlocks hints sequentially — Level 1 (Socratic Question) → Level 2 (Region Pinpointing) → Level 3 (Concept Explanation) → Level 4 (Near-Solution Guidance) — with an **AST-hashed Effort Gate** that blocks whitespace-only gaming.
3. **Multi-Layer Anti-Leak Guardrail**: Blocks Vietnamese/English prompt-injection attempts and filters LLM outputs (code blocks, `def`, single-line `return`/comprehensions, or reference-solution similarity).
4. **True Comprehension Check & Telemetry**: Passing all tests triggers a problem-specific **Mini Verification Question**, while paste telemetry and guardrail blocks surface on the Instructor Dashboard (`/dashboard`).
5. **$0 Operating Cost**: Deterministic pre-checking cuts LLM tokens by 60–70%, running smoothly on Gemini Free Tier (`google-genai`), Groq fallback, or an offline Deterministic Socratic Engine.

## Quickstart (Run Locally — Python 3.11+)

### Option 1: Using `uv` (Recommended)
```bash
# 1. Clone and enter the project folder
git clone https://github.com/AnVITdev/Learn-code-step-by-step.git
cd Learn-code-step-by-step

# 2. Install uv (skip if already installed)
# Windows PowerShell: powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
# macOS/Linux:        curl -LsSf https://astral.sh/uv/install.sh | sh

# 3. Install dependencies and start the server
uv sync --locked
uv run uvicorn app.main:app --reload
```
*(Optional: copy `.env.example` to `.env` to add `GEMINI_API_KEY` / `GROQ_API_KEY`. Without API keys, the app runs offline using its Deterministic Socratic Engine.)*

### Option 2: Using standard `pip` (no activation script needed)

**Windows (PowerShell / CMD):**
```powershell
git clone https://github.com/AnVITdev/Learn-code-step-by-step.git
cd Learn-code-step-by-step
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m uvicorn app.main:app --reload
```

**macOS / Linux:**
```bash
git clone https://github.com/AnVITdev/Learn-code-step-by-step.git
cd Learn-code-step-by-step
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m uvicorn app.main:app --reload
```

Open in your browser:
- **Student Workspace**: `http://127.0.0.1:8000`
- **Instructor Dashboard**: `http://127.0.0.1:8000/dashboard`

**Class access** — Guests can practice immediately. To submit, use a nine-digit student ID beginning with 202 and an instructor-assigned password. Instructors sign in at `/dashboard` as `teacher` using `TEACHER_PASSWORD` from `.env`, then select **Mật khẩu sinh viên**. [Deployment notes in Vietnamese](docs/vi/CLASSROOM.md).

## Deploy to Vercel (Free Tier)
This repo includes `vercel.json` and `requirements.txt` ready for Vercel:
1. Import `AnVITdev/Learn-code-step-by-step` on [vercel.com](https://vercel.com/new).
2. In **Environment Variables**, add:
   - `TEACHER_PASSWORD` — A unique password of at least 8 characters.
   - `SESSION_SECRET` — A separate random signing secret of at least 24 characters.
   - `DATABASE_URL`: Your **Supabase PostgreSQL** connection string (`postgresql://...`) — *required on Vercel since serverless disk is read-only/ephemeral*.
   - `GEMINI_API_KEY`: Your Google AI Studio Free key (optional).
   - `GROQ_API_KEY`: Your GroqCloud Free key (optional).
3. Click **Deploy** (Vercel automatically serves `app/main.py`).

## Tests & Lint
```bash
uv run ruff check .
uv run pytest -v
```

## Documentation
- **Specifications**: [SPEC.md](SPEC.md)
- **Architecture & Diagrams**: [Architecture](docs/vi/ARCHITECTURE.md) · [Visual System Diagrams (SVG)](docs/vi/SYSTEM_DIAGRAMS.md)

## Interactive Features (`v2.1.0`)
- **Student Workspace (`/`)**: Slide-over Problem Explorer (18 problems across 6 topics), Dark/Light theme, Public Test Case preview, Attempt History restore, **Time-Travel Execution Trace Stepper** with live line & variable-diff highlighting, live Effort/Cooldown countdown, and 1-click Guardrail demo.
- **Instructor Dashboard (`/dashboard`)**: Clickable 6-topic analytics bar chart, Class Health & Guardrail breakdown, search/filter/sortable tables, live 10s auto-refresh, and **Student Drill-Down Modal**.

## Community & Security
- **Contributing**: [CONTRIBUTING.md](CONTRIBUTING.md)
- **Security Policy**: [SECURITY.md](SECURITY.md) (report vulnerabilities privately via Security Advisories)
- **Code of Conduct**: [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- **Changelog**: [CHANGELOG.md](CHANGELOG.md)
