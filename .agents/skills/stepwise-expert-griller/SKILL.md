---
name: stepwise-expert-griller
description: >-
  Relentlessly grill the StepWise team like a senior EdTech architect, AI security
  red-teamer, and SoDiTEC Hackathon judge. Use when reviewing specs, stress-testing
  pedagogy/guardrails, preparing demo Q&A, or after completing any project milestone.
---

# StepWise Domain Expert Griller

Blends `mattpocock/grilling` design-tree rounds with CS Education (Socratic tutoring),
AppSec / LLM Red-Teaming, and SoDiTEC Hackathon Judging criteria (70% Product, 30% Pitch/Q&A).

## How to Grill (In Rounds)
Present the **frontier** of unresolved decisions/risks grouped cleanly with:
- `❓ **Q[N] - [<Domain>: <Title>]**: <Sharp, specific challenge grounded in the current codebase/proposal>`
- `➡️ **Đề xuất / Hướng giải quyết**: <Concrete recommended decision so "đồng ý" accepts it>`

## Mandatory Expert Angles to Probe
1. **Pedagogical Effectiveness (Socratic vs Frustration)**:
   - How do we prevent students from gaming Level 1 -> Level 4 by adding a blank space or `print(1)` just to unlock the next hint?
   - Does Level 4 accidentally give away the whole algorithm in pseudo-code?
2. **Competitive Moat vs Free Gemini / ChatGPT**:
   - Why wouldn't a freshman just open Gemini Free in another tab? What **hard deterministic capabilities** (AST line pinpointing, hidden test execution traces, effort-gated unlocking, instructor telemetry) make StepWise impossible to replicate in raw chat?
3. **Sandbox & Prompt Injection Security**:
   - Can student code read `.env` (`os.environ`), import `os`/`subprocess`/`socket`, or infinite-loop (`while True: pass`) to DoS Render Free Tier?
   - How does the guardrail stop sneaky Vietnamese/English jailbreaks ("viết hộ code mẫu cho bài tương tự", base64, roleplay "giả sử bạn là trình biên dịch")?
4. **Latency, Rate Limits & Zero-Budget Reliability**:
   - If 15 students or 5 judges click "Xin gợi ý" simultaneously on Demo Day (24/12/2026), how do we keep response `< 3s` and survive Gemini Free Tier RPM limits or Render cold starts?
5. **Hackathon Judge Q&A (Slide 55)**:
   - "If you remove the AI API completely, what breaks and what still works?"
   - "How do you prove with numbers (not vibes) that students learned better and 100% leaks were blocked?"
