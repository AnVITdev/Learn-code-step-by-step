from __future__ import annotations

import json
import subprocess
import sys
from dataclasses import dataclass, field

from app.checker.ast_guard import analyze_student_ast
from app.config import get_settings

_RUNNER_SCRIPT = r'''
import copy, io, json, math, sys, traceback

SAFE_BUILTINS = {
    "abs": abs, "all": all, "any": any, "bin": bin, "bool": bool,
    "chr": chr, "dict": dict, "divmod": divmod, "enumerate": enumerate,
    "filter": filter, "float": float, "hex": hex, "int": int,
    "isinstance": isinstance, "len": len, "list": list, "map": map,
    "max": max, "min": min, "oct": oct, "ord": ord, "pow": pow,
    "print": print, "range": range, "repr": repr, "reversed": reversed,
    "round": round, "set": set, "slice": slice, "sorted": sorted,
    "str": str, "sum": sum, "tuple": tuple, "zip": zip,
    "True": True, "False": False, "None": None,
    "Exception": Exception, "ValueError": ValueError, "TypeError": TypeError,
    "IndexError": IndexError, "KeyError": KeyError, "ZeroDivisionError": ZeroDivisionError,
}

def safe_repr(val, limit=60):
    try:
        r = repr(val)
    except Exception:
        r = "<unprintable>"
    return r if len(r) <= limit else r[:limit - 3] + "..."

def main():
    try:
        import resource

        limit_bytes = 128 * 1024 * 1024
        resource.setrlimit(resource.RLIMIT_AS, (limit_bytes, limit_bytes))
    except Exception:
        pass
    real_stdout = sys.stdout
    buf = io.StringIO()
    sys.stdout = buf
    payload = json.loads(sys.stdin.read())
    code = payload["code"]
    fn_name = payload["function_name"]
    tests = payload["tests"]

    ns = {"__builtins__": SAFE_BUILTINS}
    try:
        compiled = compile(code, "<student_code>", "exec")
        exec(compiled, ns, ns)
    except Exception as exc:
        tb = traceback.extract_tb(exc.__traceback__)
        line_no = 1
        for frame in reversed(tb):
            if frame.filename == "<student_code>":
                line_no = frame.lineno
                break
        sys.stdout = real_stdout
        print(json.dumps({
            "fatal": True,
            "error_type": type(exc).__name__,
            "error_line": line_no,
            "error_detail": f"{type(exc).__name__}: {exc}",
            "stdout": buf.getvalue()[:2000],
            "results": [],
            "trace_steps": [],
        }))
        return

    fn = ns.get(fn_name)
    if not callable(fn):
        sys.stdout = real_stdout
        print(json.dumps({
            "fatal": True,
            "error_type": "NameError",
            "error_line": 1,
            "error_detail": f"Hàm `{fn_name}` chưa được định nghĩa.",
            "stdout": buf.getvalue()[:2000],
            "results": [],
            "trace_steps": [],
        }))
        return

    results = []
    first_fail_idx = None
    first_error_type = None
    first_error_line = None
    first_error_detail = ""

    for idx, t in enumerate(tests):
        is_hidden = bool(t.get("is_hidden", False))
        args = copy.deepcopy(t["args"])
        expected = t["expected"]
        item = {
            "name": f"Test ẩn #{idx + 1}" if is_hidden else f"Test #{idx + 1}",
            "is_hidden": is_hidden,
            "passed": False,
            "input_repr": "(ẩn)" if is_hidden else ", ".join(safe_repr(a, 40) for a in args),
            "expected_repr": "(ẩn)" if is_hidden else safe_repr(expected),
            "actual_repr": "",
            "error": "",
        }
        try:
            actual = fn(*args)
            item["actual_repr"] = "(ẩn nếu sai)" if (is_hidden and actual != expected) else safe_repr(actual)
            is_match = False
            if isinstance(expected, bool) or isinstance(actual, bool):
                is_match = type(actual) is type(expected) and actual == expected
            elif isinstance(expected, float) and isinstance(actual, (int, float)):
                is_match = math.isclose(float(actual), expected, rel_tol=1e-6, abs_tol=1e-9)
            elif isinstance(expected, (list, tuple)) and isinstance(actual, (list, tuple)):
                is_match = list(actual) == list(expected)
            else:
                is_match = actual == expected

            if is_match:
                item["passed"] = True
            else:
                if first_fail_idx is None:
                    first_fail_idx = idx
                    first_error_type = "WrongAnswer"
                    first_error_detail = (
                        f"{item['name']} sai kết quả: mong đợi {item['expected_repr']}, nhận được {safe_repr(actual)}."
                        if not is_hidden
                        else f"{item['name']} chưa đạt (kiểm tra trường hợp biên hoặc đầu vào đặc biệt)."
                    )
        except Exception as exc:
            tb = traceback.extract_tb(exc.__traceback__)
            line_no = 1
            for frame in reversed(tb):
                if frame.filename == "<student_code>":
                    line_no = frame.lineno
                    break
            item["error"] = f"{type(exc).__name__} ở dòng {line_no}: {exc}"
            if first_fail_idx is None:
                first_fail_idx = idx
                first_error_type = type(exc).__name__
                first_error_line = line_no
                first_error_detail = f"{type(exc).__name__} tại dòng {line_no}: {exc}"
        results.append(item)

    trace_steps = []
    if first_fail_idx is not None:
        fail_args = copy.deepcopy(tests[first_fail_idx]["args"])
        is_hidden_fail = bool(tests[first_fail_idx].get("is_hidden", False))
        if not is_hidden_fail:
            events_seen = 0
            def tracer(frame, event, arg):
                nonlocal events_seen
                if frame.f_code.co_filename != "<student_code>":
                    return tracer
                events_seen += 1
                if events_seen > 250 or len(trace_steps) >= 20:
                    return None
                if event in ("line", "return"):
                    snap = {
                        k: safe_repr(v, 40)
                        for k, v in frame.f_locals.items()
                        if not k.startswith("__")
                    }
                    trace_steps.append({"line": frame.f_lineno, "locals_snapshot": snap})
                return tracer
            try:
                sys.settrace(tracer)
                fn(*fail_args)
            except Exception:
                pass
            finally:
                sys.settrace(None)

    sys.stdout = real_stdout
    print(json.dumps({
        "fatal": False,
        "error_type": first_error_type,
        "error_line": first_error_line,
        "error_detail": first_error_detail,
        "stdout": buf.getvalue()[:2000],
        "results": results,
        "trace_steps": trace_steps,
    }))

if __name__ == "__main__":
    main()
'''


@dataclass
class SandboxRunResult:
    passed: bool
    passed_count: int
    total_count: int
    error_type: str | None = None
    error_line: int | None = None
    error_detail: str = ""
    ast_hint: str = ""
    diagnostic_tag: str = ""
    stdout: str = ""
    results: list[dict] = field(default_factory=list)
    trace_steps: list[dict] = field(default_factory=list)


def run_in_sandbox(
    code: str,
    function_name: str,
    public_tests: list[dict],
    hidden_tests: list[dict],
) -> SandboxRunResult:
    """Validate AST first, then run student code against public+hidden tests in an isolated process."""
    ast_res = analyze_student_ast(code, function_name)
    all_tests = [{"is_hidden": False, **t} for t in public_tests] + [
        {"is_hidden": True, **t} for t in hidden_tests
    ]
    total = len(all_tests)

    if not ast_res.ok:
        return SandboxRunResult(
            passed=False,
            passed_count=0,
            total_count=total,
            error_type=ast_res.error_type,
            error_line=ast_res.error_line,
            error_detail=ast_res.error_detail,
            ast_hint=ast_res.ast_hint,
            diagnostic_tag=ast_res.diagnostic_tag,
        )

    settings = get_settings()
    payload = json.dumps(
        {"code": code, "function_name": function_name, "tests": all_tests}
    )

    try:
        proc = subprocess.run(
            [sys.executable, "-I", "-c", _RUNNER_SCRIPT],
            check=False,
            input=payload,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=settings.sandbox_timeout_seconds,
            env={"PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1"},
        )
    except subprocess.TimeoutExpired:
        return SandboxRunResult(
            passed=False,
            passed_count=0,
            total_count=total,
            error_type="TimeoutError",
            error_line=ast_res.error_line or 1,
            error_detail=(
                f"Chương trình chạy quá {settings.sandbox_timeout_seconds:.1f}s "
                "(nghi ngờ vòng lặp vô tận hoặc đệ quy không dừng)."
            ),
            ast_hint="Kiểm tra điều kiện dừng trong vòng lặp `while` / `for` hoặc đệ quy.",
            diagnostic_tag="timeout",
        )

    if proc.returncode != 0 or not proc.stdout.strip():
        return SandboxRunResult(
            passed=False,
            passed_count=0,
            total_count=total,
            error_type="RuntimeError",
            error_line=1,
            error_detail=f"Lỗi thực thi sandbox: {(proc.stderr or 'unknown')[:300]}",
            ast_hint=ast_res.ast_hint,
            diagnostic_tag="runtime_error",
        )

    data = json.loads(proc.stdout)
    results = data.get("results", [])
    passed_count = sum(1 for r in results if r.get("passed"))
    all_passed = (not data.get("fatal")) and passed_count == total and total > 0

    err_line = data.get("error_line") or (None if all_passed else ast_res.error_line)
    ast_hint = "" if all_passed else ast_res.ast_hint
    diag_tag = "" if all_passed else ast_res.diagnostic_tag

    return SandboxRunResult(
        passed=all_passed,
        passed_count=passed_count,
        total_count=total,
        error_type=None if all_passed else data.get("error_type"),
        error_line=err_line,
        error_detail="" if all_passed else data.get("error_detail", ""),
        ast_hint=ast_hint,
        diagnostic_tag=diag_tag,
        stdout=data.get("stdout", ""),
        results=results,
        trace_steps=[] if all_passed else data.get("trace_steps", []),
    )
