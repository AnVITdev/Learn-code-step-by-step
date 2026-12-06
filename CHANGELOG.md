# Changelog

All notable changes to **StepWise** are documented in this file.

## [v2.1.0] - 2026-12-06

### Added
- **Interactive Student Workspace** (`app/templates/workspace.html`):
  - Slide-over **Problem Explorer Drawer** (`#problemDrawer`) with search, 6-topic filter pills, status filter, and `✓` / `★` progress badges.
  - Header progress bar, quick **Prev / Next** navigation, Light/Dark theme toggle, and `localStorage` persistence.
  - Collapsible **Public Test Case Examples** (`#publicExamplesBox`).
  - Enhanced code editor toolbar (cursor line/col indicator, font size `A-`/`A+`, copy button, 2-step reset confirmation, `Shift+Tab`, `Ctrl+/` line comment toggle).
  - **Attempt History Panel** (`#attemptHistoryPanel`) backed by `GET /api/sessions/{session_id}/attempts` to inspect and restore past runs.
  - **Time-Travel Execution Trace Stepper** (`#traceStepper`) with `First`/`Prev`/`Play`/`Next` controls, range scrubber, live editor line highlighting, and changed-variable diff badges.
  - **Live Effort Gate & Cooldown Countdown**, context-aware quick prompt chips (including a 1-click Guardrail demo button), safe inline backtick rendering, and confetti celebration banner on pass.
- **Interactive Instructor Dashboard** (`app/templates/dashboard.html`):
  - Clickable **6-Topic Analytics Bar Chart** (`#topicChart`) & **Class Health / Guardrail Summary** (`#healthCard`).
  - Search, attention/guardrail/paste filters, sortable table headers, and **Live Auto-Refresh (10s)**.
  - **Student Drill-Down Modal** (`#studentModal`) backed by `GET /api/dashboard/students/{student_code}`.
- **GitHub Engineering & Security Standards**:
  - Added GitHub Actions CI (`ruff` + `pytest`), CodeQL Python security scanning, Dependabot config, Issue/PR templates, `SECURITY.md`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, and `CHANGELOG.md`.

## [v2-breakthrough] - 2026
- Added AST-hashed Effort Gate, reflection Cooldown Gate, Mini Comprehension Verification (`COMPREHENSION_CHECKS`), paste telemetry, red-team regression tests, and Vercel `/tmp` DB fallback.

## [3-feature] / [2-skeleton] / [1-init] / [0-spec]
- Initial Hackathon MVP: 18 standardized Python problems (6 topics), AST Guard, isolated subprocess sandbox, 4-level Socratic tutor + anti-leak guardrail, and Instructor Dashboard.
