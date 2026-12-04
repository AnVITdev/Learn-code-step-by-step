# StepWise — System Architecture (English)

> See also: [Vietnamese Version](../vi/ARCHITECTURE.md)

## 1. End-to-End Dataflow
1. **Workspace UI (`GET /`)**: 2-column web IDE (left: problem picker across 6 topics, code editor with error-line highlighting & paste telemetry, test runner & execution trace; right: 4-level hint ladder & guardrail feedback).
2. **Code Verification (`POST /api/code/run`)**:
   - **AST Safety Validator**: Blocks dangerous imports (`os`, `sys`, `subprocess`, `socket`, etc.), unsafe builtins (`open`, `eval`, `exec`, `__import__`), and dunder escapes (`__subclasses__`).
   - **Isolated Subprocess Sandbox**: Runs student code via `python -I` with scrubbed environment variables, 2s timeout, and 128MB memory limit on Linux.
   - **Deterministic Error Localizer & Tracer**: Captures exact `error_line`, `error_type`, and up to 20 variable-snapshot steps on the first failing public test.
3. **4-Level Socratic Tutor (`POST /api/hints/request`)**:
   - Enforces sliding-window rate limits, input prompt-injection detection, sequential unlocking (`1 → 2 → 3 → 4`), and AST-hashed Effort Gate.
   - Routes lean error context through **Gemini (`google-genai`) → Groq → Deterministic Socratic Fallback**, then validates output with the multi-layer anti-leak filter.
4. **Comprehension Check & Analytics (`POST /api/sessions/verify-comprehension`, `GET /dashboard`)**:
   - Verifies conceptual understanding after passing tests and aggregates struggle/paste/guardrail telemetry for instructors.

## 2. Database Layer (SQLModel)
- **Dev**: SQLite (`stepwise.db`)
- **Production**: PostgreSQL (Supabase Free) via `DATABASE_URL`
- **Tables**: `problem`, `practice_session`, `submission_attempt`, `hint_log`
