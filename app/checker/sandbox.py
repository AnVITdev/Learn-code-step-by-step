from __future__ import annotations

import json
import signal
import subprocess
import sys
from dataclasses import dataclass, field

from app.checker.ast_guard import analyze_student_ast
from app.config import get_settings

_RUNNER_SCRIPT = r"""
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
    "FileNotFoundError": FileNotFoundError, "OSError": OSError, "PermissionError": PermissionError,
}

def safe_repr(val, limit=60):
    try:
        r = repr(val)
    except Exception:
        r = "<unprintable>"
    return r if len(r) <= limit else r[:limit - 3] + "..."

def is_pure_json_value(val, seen=None, depth=0):
    if depth > 32:
        return False
    t = type(val)
    if t is type(None) or t is bool or t is int or t is str:
        return True
    if t is float:
        return math.isfinite(val)
    if seen is None:
        seen = set()
    if t in (list, tuple):
        obj_id = id(val)
        if obj_id in seen:
            return False
        seen.add(obj_id)
        ok = all(is_pure_json_value(item, seen, depth + 1) for item in val)
        seen.remove(obj_id)
        return ok
    if t is dict:
        obj_id = id(val)
        if obj_id in seen:
            return False
        seen.add(obj_id)
        ok = all(type(k) is str and is_pure_json_value(v, seen, depth + 1) for k, v in val.items())
        seen.remove(obj_id)
        return ok
    return False

def values_equal(actual, expected):
    if isinstance(expected, bool) or isinstance(actual, bool):
        return type(actual) is type(expected) and actual == expected
    if isinstance(expected, float) and isinstance(actual, (int, float)):
        return math.isclose(float(actual), expected, rel_tol=1e-6, abs_tol=1e-9)
    if isinstance(expected, (list, tuple)) and isinstance(actual, (list, tuple)):
        return len(actual) == len(expected) and all(
            values_equal(a, e) for a, e in zip(actual, expected)
        )
    if isinstance(expected, dict) and isinstance(actual, dict):
        return set(actual.keys()) == set(expected.keys()) and all(
            values_equal(actual[k], expected[k]) for k in expected
        )
    return actual == expected

def _make_virtual_open(files_map):
    def _virtual_open(path, mode="r", encoding="utf-8", *args, **kwargs):
        if mode in ("w", "wt"):
            # Output stays inside this test case, including the CSV and JSON exercises.
            class VirtualWriter(io.StringIO):
                def close(self):
                    if not self.closed:
                        files_map[path] = self.getvalue()
                    super().close()
            return VirtualWriter()
        if any(flag in mode for flag in ("w", "a", "x", "+")):
            raise PermissionError("Không cho phép ghi tệp trong sandbox.")
        if path not in files_map:
            raise FileNotFoundError(f"No such file: {path}")
        content = files_map[path]
        if "b" in mode:
            data = content.encode(encoding or "utf-8") if isinstance(content, str) else content
            return io.BytesIO(data)
        text = content.decode(encoding or "utf-8") if isinstance(content, bytes) else content
        return io.StringIO(text)
    return _virtual_open

def main():
    try:
        import resource

        limit_bytes = 128 * 1024 * 1024
        resource.setrlimit(resource.RLIMIT_AS, (limit_bytes, limit_bytes))
        # Distinct soft limit reports SIGXCPU instead of an ambiguous SIGKILL.
        # The parent still enforces its 2-second wall-clock timeout.
        resource.setrlimit(resource.RLIMIT_CPU, (2, 3))
    except Exception:
        pass
    try:
        sys.set_int_max_str_digits(4300)
    except Exception:
        pass

    def _safe_import(name, globals=None, locals=None, fromlist=(), level=0):
        if name in ("unicodedata", "csv", "json", "random", "math"):
            return __import__(name, globals, locals, fromlist, level)
        raise ImportError(f"__import__ not allowed for module '{name}'")

    runner_builtins = dict(SAFE_BUILTINS)
    runner_builtins["__import__"] = _safe_import

    real_stdout = sys.stdout
    buf = io.StringIO()
    sys.stdout = buf
    payload = json.loads(sys.stdin.read())
    code = payload["code"]
    fn_name = payload["function_name"]
    tests = payload["tests"]
    has_virtual_files = any("files" in t for t in tests)

    ns_public = {"__builtins__": runner_builtins}
    try:
        compiled = compile(code, "<student_code>", "exec")
        exec(compiled, ns_public, ns_public)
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

    fn_public = ns_public.get(fn_name)
    if not callable(fn_public):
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
    first_public_fail_args = None
    first_public_fail_kwargs = None
    first_public_fail_files = None

    def _format_inputs(args_list, kwargs_dict):
        parts = [safe_repr(a, 40) for a in args_list]
        parts.extend(f"{k}={safe_repr(v, 40)}" for k, v in kwargs_dict.items())
        return ", ".join(parts)

    def _run_case(idx, t, fn_obj, capture_stdout):
        nonlocal first_fail_idx, first_error_type, first_error_line, first_error_detail
        nonlocal first_public_fail_args, first_public_fail_kwargs, first_public_fail_files
        is_hidden = bool(t.get("is_hidden", False))
        args = copy.deepcopy(t.get("args", []))
        kwargs = copy.deepcopy(t.get("kwargs", {}))
        files_map = copy.deepcopy(t.get("files") or {})
        expected = t["expected"]
        item = {
            "name": f"Test ẩn #{idx + 1}" if is_hidden else f"Test #{idx + 1}",
            "is_hidden": is_hidden,
            "passed": False,
            "input_repr": "(ẩn)" if is_hidden else _format_inputs(args, kwargs),
            "expected_repr": "(ẩn)" if is_hidden else safe_repr(expected),
            "actual_repr": "",
            "error": "",
        }
        prev_open = runner_builtins.get("open")
        try:
            if has_virtual_files:
                runner_builtins["open"] = _make_virtual_open(files_map)
            if not capture_stdout:
                sys.stdout = io.StringIO()
            try:
                actual = fn_obj(*args, **kwargs)
            finally:
                if not capture_stdout:
                    sys.stdout = buf

            if not is_pure_json_value(actual):
                is_match = False
                item["actual_repr"] = (
                    "(ẩn nếu sai)" if is_hidden else f"<Kiểu không hợp lệ: {type(actual).__name__}>"
                )
                if not is_hidden and first_public_fail_args is None:
                    first_public_fail_args = copy.deepcopy(t.get("args", []))
                    first_public_fail_kwargs = copy.deepcopy(t.get("kwargs", {}))
                    first_public_fail_files = copy.deepcopy(t.get("files") or {})
                if first_fail_idx is None:
                    first_fail_idx = idx
                    first_error_type = "TypeError"
                    first_error_detail = (
                        f"{item['name']} chưa đạt (kiểu trả về không hợp lệ)."
                        if is_hidden
                        else f"{item['name']} trả về kiểu `{type(actual).__name__}` không hợp lệ (chỉ chấp nhận kiểu dữ liệu cơ bản)."
                    )
            else:
                is_match = values_equal(actual, expected)
                item["actual_repr"] = (
                    "(ẩn nếu sai)" if (is_hidden and not is_match) else safe_repr(actual)
                )

                if is_match:
                    item["passed"] = True
                else:
                    if not is_hidden and first_public_fail_args is None:
                        first_public_fail_args = copy.deepcopy(t.get("args", []))
                        first_public_fail_kwargs = copy.deepcopy(t.get("kwargs", {}))
                        first_public_fail_files = copy.deepcopy(t.get("files") or {})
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
            if not is_hidden and first_public_fail_args is None:
                first_public_fail_args = copy.deepcopy(t.get("args", []))
                first_public_fail_kwargs = copy.deepcopy(t.get("kwargs", {}))
                first_public_fail_files = copy.deepcopy(t.get("files") or {})
            if is_hidden:
                item["error"] = f"{type(exc).__name__} ở dòng {line_no} (chi tiết được ẩn)"
                if first_fail_idx is None:
                    first_fail_idx = idx
                    first_error_type = type(exc).__name__
                    first_error_line = line_no
                    first_error_detail = (
                        f"{item['name']} phát sinh {type(exc).__name__} tại dòng {line_no} "
                        "(chi tiết được ẩn để bảo mật test ẩn)."
                    )
            else:
                item["error"] = f"{type(exc).__name__} ở dòng {line_no}: {exc}"
                if first_fail_idx is None:
                    first_fail_idx = idx
                    first_error_type = type(exc).__name__
                    first_error_line = line_no
                    first_error_detail = f"{type(exc).__name__} tại dòng {line_no}: {exc}"
        finally:
            if prev_open is not None:
                runner_builtins["open"] = prev_open
            else:
                runner_builtins.pop("open", None)
        results.append(item)

    indexed_public = [(idx, t) for idx, t in enumerate(tests) if not t.get("is_hidden", False)]
    indexed_hidden = [(idx, t) for idx, t in enumerate(tests) if t.get("is_hidden", False)]

    # 1. Run public tests and capture Execution Trace BEFORE any hidden test executes
    for idx, t in indexed_public:
        _run_case(idx, t, fn_public, capture_stdout=True)

    trace_steps = []
    if first_public_fail_args is not None:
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

        prev_trace_open = runner_builtins.get("open")
        try:
            if has_virtual_files:
                runner_builtins["open"] = _make_virtual_open(first_public_fail_files or {})
            sys.stdout = io.StringIO()
            ns_trace = {"__builtins__": runner_builtins}
            exec(compiled, ns_trace, ns_trace)
            fn_trace = ns_trace.get(fn_name)
            if callable(fn_trace):
                sys.settrace(tracer)
                fn_trace(*first_public_fail_args, **(first_public_fail_kwargs or {}))
        except Exception:
            pass
        finally:
            sys.settrace(None)
            sys.stdout = buf
            if prev_trace_open is not None:
                runner_builtins["open"] = prev_trace_open
            else:
                runner_builtins.pop("open", None)

    # 2. Run hidden tests in an isolated fresh namespace with stdout discarded
    if indexed_hidden:
        ns_hidden = {"__builtins__": runner_builtins}
        fn_hidden = None
        try:
            sys.stdout = io.StringIO()
            exec(compiled, ns_hidden, ns_hidden)
            fn_hidden = ns_hidden.get(fn_name)
        except Exception:
            fn_hidden = None
        finally:
            sys.stdout = buf
        for idx, t in indexed_hidden:
            if callable(fn_hidden):
                _run_case(idx, t, fn_hidden, capture_stdout=False)
            else:
                _run_case(idx, t, fn_public, capture_stdout=False)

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
"""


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
    """Kiểm tra AST trước rồi chạy mã của sinh viên trên bộ test công khai và test ẩn."""
    all_tests = [{"is_hidden": False, **t} for t in public_tests] + [
        {"is_hidden": True, **t} for t in hidden_tests
    ]
    total = len(all_tests)
    has_virtual_files = any("files" in t for t in all_tests)

    ast_res = analyze_student_ast(code, function_name, allow_open=has_virtual_files)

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
        proc = None

    if proc is None or (hasattr(signal, "SIGXCPU") and proc.returncode == -signal.SIGXCPU):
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

    try:
        data = json.loads(proc.stdout)
    except json.JSONDecodeError:
        return SandboxRunResult(
            passed=False,
            passed_count=0,
            total_count=total,
            error_type="RuntimeError",
            error_line=1,
            error_detail="Không thể đọc kết quả từ sandbox (output bị cắt hoặc vượt giới hạn).",
            ast_hint=ast_res.ast_hint,
            diagnostic_tag="runtime_error",
        )
    results = data.get("results", [])
    passed_count = sum(1 for r in results if r.get("passed"))
    all_passed = (not data.get("fatal")) and passed_count == total and total > 0

    if not data.get("fatal") and total == 0:
        return SandboxRunResult(
            passed=False,
            passed_count=0,
            total_count=0,
            error_type="CustomReview",
            error_line=ast_res.error_line,
            error_detail=(
                "Chế độ đề tự do (chưa có test case tự động): mã nguồn hợp lệ về cú pháp & AST. "
                "Bạn có thể xin gợi ý 4 mức bên phải để gia sư Socratic phản biện từng bước!"
            ),
            ast_hint=ast_res.ast_hint,
            diagnostic_tag=ast_res.diagnostic_tag,
            stdout=data.get("stdout", ""),
            results=[],
            trace_steps=[],
        )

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