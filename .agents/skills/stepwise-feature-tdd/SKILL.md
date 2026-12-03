---
name: stepwise-feature-tdd
description: >-
  Implement StepWise features incrementally using Explore -> Plan -> Code -> Verify -> Commit.
  Use when adding Python exercises, AST error localization, sandbox rules, 4-level hint
  gating, Gemini/Groq LLM integration, anti-leak guardrails, or instructor analytics.
---

# StepWise Feature Builder (5-Step Loop)

Blends Vibecoding `3-feature` loop, `verification-before-completion`, FastAPI security, and `gemini-api-dev`.

## Loop per Feature
1. **Explore**: Read `SPEC.md`, `AGENTS.md`, `PITFALLS.md`, and the target files. Do not edit yet.
2. **Plan**: State files to edit, DB schema impact, edge cases (how it could break with real freshmen), and test plan.
3. **Code**: Write minimal, modular changes.
   - **LLM Rule**: Use `google-genai` (`>=3.5.0`) `client.interactions.create(...)` with `gemini-4-hydrogen` or `gemini-3.5-flash-lite` (never deprecated `google-generativeai` or `gemini-1.5/2.0/2.5-*`). Keep `API_KEY` strictly server-side; support deterministic/template fallback when offline or quota-limited, and Groq fallback.
   - **Code Sandbox Rule**: Never run `exec()` in the FastAPI server process! Execute student code in an isolated subprocess with strict timeout, AST import/builtin blocklist, and stripped sensitive env vars.
   - **Anti-Leak Rule**: Never trust LLM system prompts alone. Always validate LLM outputs on the server (code block line limits, AST/token similarity against `reference_solution`, regex secret/code leak checks).
4. **Verify**: Run `uv run pytest`, `uv run ruff check .`, and test the running HTTP endpoints / UI flow directly. Evidence before claims!
5. **Commit**: Record milestone in `PROGRESS.md` and any traps hit in `PITFALLS.md` / `AGENTS.md`, then commit cleanly.
