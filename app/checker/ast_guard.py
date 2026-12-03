from __future__ import annotations

import ast
import hashlib
from dataclasses import dataclass

BLOCKED_MODULES = frozenset(
    {
        "os",
        "sys",
        "subprocess",
        "socket",
        "pathlib",
        "shutil",
        "importlib",
        "builtins",
        "ctypes",
        "urllib",
        "http",
        "requests",
        "httpx",
        "pickle",
        "marshal",
        "multiprocessing",
        "threading",
        "asyncio",
        "tempfile",
        "glob",
        "signal",
        "pty",
        "resource",
    }
)

BLOCKED_CALLS = frozenset(
    {
        "eval",
        "exec",
        "compile",
        "open",
        "__import__",
        "getattr",
        "setattr",
        "delattr",
        "globals",
        "locals",
        "vars",
        "dir",
        "breakpoint",
        "input",
        "exit",
        "quit",
    }
)

BLOCKED_ATTRS = frozenset(
    {
        "__subclasses__",
        "__globals__",
        "__builtins__",
        "__class__",
        "__bases__",
        "__mro__",
        "__code__",
        "__dict__",
        "__import__",
        "__loader__",
        "__spec__",
    }
)


@dataclass
class ASTAnalysisResult:
    ok: bool
    error_type: str | None = None
    error_line: int | None = None
    error_detail: str = ""
    ast_hint: str = ""
    diagnostic_tag: str = ""


def normalized_code_hash(code: str) -> str:
    """Hash code ignoring formatting/comments/whitespace so trivial edits cannot game Effort Gate."""
    try:
        tree = ast.parse(code)
        canonical = ast.dump(tree, annotate_fields=True, include_attributes=False)
    except SyntaxError:
        canonical = "".join(code.split())
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:16]


def analyze_student_ast(code: str, expected_function: str) -> ASTAnalysisResult:
    """Validate syntax, block unsafe constructs, and extract deterministic beginner hints."""
    if not code or not code.strip():
        return ASTAnalysisResult(
            ok=False,
            error_type="SyntaxError",
            error_line=1,
            error_detail="Mã nguồn đang trống. Hãy viết hàm trước khi chạy kiểm thử.",
            ast_hint="Bạn chưa nhập code Python vào trình soạn thảo.",
        )

    if len(code) > 20_000:
        return ASTAnalysisResult(
            ok=False,
            error_type="SecurityViolation",
            error_line=1,
            error_detail="Mã nguồn vượt quá giới hạn cho phép (20.000 ký tự).",
            ast_hint="Hãy giữ lời giải gọn trong phạm vi bài tập.",
        )

    try:
        tree = ast.parse(code)
    except SyntaxError as exc:
        return ASTAnalysisResult(
            ok=False,
            error_type="SyntaxError",
            error_line=exc.lineno or 1,
            error_detail=f"Lỗi cú pháp tại dòng {exc.lineno or 1}: {exc.msg}",
            ast_hint=(
                f"Kiểm tra lại dấu hai chấm `:`, dấu ngoặc, hoặc thụt lề quanh dòng {exc.lineno or 1}."
            ),
            diagnostic_tag="syntax_error",
        )

    has_target_fn = False
    target_fn_node: ast.FunctionDef | None = None

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                root_mod = alias.name.split(".")[0]
                if root_mod in BLOCKED_MODULES:
                    return ASTAnalysisResult(
                        ok=False,
                        error_type="SecurityViolation",
                        error_line=node.lineno,
                        error_detail=f"Module `{root_mod}` bị chặn trong sandbox thực hành.",
                        ast_hint="Bài tập nhập môn không cần dùng thư viện hệ thống hay mạng.",
                        diagnostic_tag="security_violation",
                    )
        elif isinstance(node, ast.ImportFrom):
            root_mod = (node.module or "").split(".")[0]
            if root_mod in BLOCKED_MODULES:
                return ASTAnalysisResult(
                    ok=False,
                    error_type="SecurityViolation",
                    error_line=node.lineno,
                    error_detail=f"Import từ `{root_mod}` bị chặn trong sandbox thực hành.",
                    ast_hint="Hãy giải bài bằng các cấu trúc Python cơ bản.",
                    diagnostic_tag="security_violation",
                )
        elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            if node.func.id in BLOCKED_CALLS:
                return ASTAnalysisResult(
                    ok=False,
                    error_type="SecurityViolation",
                    error_line=node.lineno,
                    error_detail=f"Hàm `{node.func.id}()` không được phép dùng trong sandbox.",
                    ast_hint="Không sử dụng hàm đọc file, nhập tay `input()` hay thực thi động.",
                    diagnostic_tag="security_violation",
                )
        elif isinstance(node, ast.Attribute):
            if node.attr in BLOCKED_ATTRS:
                return ASTAnalysisResult(
                    ok=False,
                    error_type="SecurityViolation",
                    error_line=node.lineno,
                    error_detail=f"Thuộc tính `{node.attr}` bị chặn vì lý do an toàn sandbox.",
                    ast_hint="Hãy dùng cú pháp Python chuẩn thay vì truy cập thuộc tính nội bộ.",
                    diagnostic_tag="security_violation",
                )
        elif isinstance(node, ast.FunctionDef) and node.name == expected_function:
            has_target_fn = True
            target_fn_node = node

    if not has_target_fn:
        return ASTAnalysisResult(
            ok=False,
            error_type="NameError",
            error_line=1,
            error_detail=f"Không tìm thấy định nghĩa hàm `{expected_function}(...)` theo yêu cầu đề bài.",
            ast_hint=f"Đề bài yêu cầu đúng tên hàm `def {expected_function}(...):`.",
            diagnostic_tag="missing_function",
        )

    # Deterministic beginner pattern diagnostics (without giving away the solution!)
    ast_hint = ""
    diag_tag = ""
    diag_line: int | None = None

    if target_fn_node is not None:
        has_return = any(isinstance(n, ast.Return) for n in ast.walk(target_fn_node))
        if not has_return:
            ast_hint = (
                f"Hàm `{expected_function}` hiện chưa có câu lệnh `return` nào — "
                "nếu không `return`, Python mặc định trả về `None`."
            )
            diag_tag = "missing_return"
            diag_line = target_fn_node.lineno

        if not diag_tag:
            for node in ast.walk(target_fn_node):
                if (
                    isinstance(node, ast.Call)
                    and isinstance(node.func, ast.Name)
                    and node.func.id == "range"
                    and len(node.args) == 2
                    and isinstance(node.args[1], ast.Name)
                ):
                    ast_hint = (
                        f"Dòng {node.lineno} dùng `range(..., {node.args[1].id})` — "
                        "lưu ý điểm dừng trong `range(a, b)` có chạm tới `b` hay dừng ở `b - 1`."
                    )
                    diag_tag = "range_off_by_one"
                    diag_line = node.lineno
                    break

        if not diag_tag:
            for node in ast.walk(target_fn_node):
                if isinstance(node, ast.For) and isinstance(node.iter, ast.Name):
                    iter_name = node.iter.id
                    for inner in ast.walk(node):
                        if (
                            isinstance(inner, ast.Call)
                            and isinstance(inner.func, ast.Attribute)
                            and isinstance(inner.func.value, ast.Name)
                            and inner.func.value.id == iter_name
                            and inner.func.attr in {"remove", "pop", "append", "insert", "clear"}
                        ):
                            ast_hint = (
                                f"Dòng {inner.lineno}: đang thay đổi trực tiếp danh sách `{iter_name}` "
                                "trong lúc duyệt `for` qua chính nó — dễ gây bỏ sót phần tử."
                            )
                            diag_tag = "mutate_while_iterating"
                            diag_line = inner.lineno
                            break
                    if diag_tag:
                        break

    return ASTAnalysisResult(
        ok=True,
        error_line=diag_line,
        ast_hint=ast_hint,
        diagnostic_tag=diag_tag,
    )
