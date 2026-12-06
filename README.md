**English** | [Tiếng Việt](README.vi.md)

# StepWise — Learn Code Step by Step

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
uv sync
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

## Deploy to Vercel (Free Tier)
This repo includes `vercel.json` and `requirements.txt` ready for Vercel:
1. Import `AnVITdev/Learn-code-step-by-step` on [vercel.com](https://vercel.com/new).
2. In **Environment Variables**, add:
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
