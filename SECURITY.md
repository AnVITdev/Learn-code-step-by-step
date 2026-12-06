# Security Policy — StepWise

## Supported Versions

| Version | Supported |
| ------- | --------- |
| `v2.x` (`main`) | ✅ Supported |
| `< v2.0` | ❌ No longer maintained |

## Security Architecture Highlights

StepWise is built with defense-in-depth for untrusted student code and AI interactions:
1. **AST Guard (`app/checker/ast_guard.py`)**: Rejects forbidden imports (`os`, `subprocess`, `socket`, `ctypes`, `importlib`, etc.), dangerous built-ins (`open`, `eval`, `exec`, `compile`), dunder reflection escapes (`__subclasses__`, `__globals__`, `gi_frame`, `tb_frame`), and resource-exhaustion literals before execution.
2. **Isolated Subprocess Sandbox (`app/checker/sandbox.py`)**: Executes validated student functions in an isolated `python -I` subprocess with strict timeout (`<= 2s`), `SAFE_BUILTINS` allowlist, recursion limit, and hidden test stdout/exception masking.
3. **Anti-Leak Guardrail (`app/tutor/guardrail.py`)**: Blocks Vietnamese/English prompt-injection attempts on input and strips leaked code blocks, function definitions, or high-similarity reference code on output.
4. **Data Isolation & HTTP Headers (`app/main.py`)**: `reference_solution`, `hidden_tests`, and API keys (`GEMINI_API_KEY`, `GROQ_API_KEY`) never leave the backend; security headers (`X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, `Permissions-Policy`) are enforced on every response.

## Reporting a Vulnerability

**Do NOT open a public GitHub issue for security vulnerabilities** (especially sandbox escapes, answer-leak bypasses, or credential exposure).

Instead, please report privately via **GitHub Security Advisories**:
- 👉 [Report a vulnerability privately](https://github.com/AnVITdev/Learn-code-step-by-step/security/advisories/new)

Please include:
- A clear description of the vulnerability and impact.
- Minimal reproduction steps or proof-of-concept payload.
- Environment details (Local / Vercel).

We aim to acknowledge reports within **48 hours** and provide a fix or mitigation plan promptly.
