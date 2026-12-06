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
        "io",
        "codecs",
        "inspect",
        "gc",
        "types",
        "code",
        "codeop",
        "runpy",
        "pkgutil",
        "zipimport",
        "webbrowser",
        "ftplib",
        "smtplib",
        "ssl",
        "sqlite3",
        "fcntl",
        "mmap",
        "posix",
        "nt",
        "winreg",
        "string",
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
        "gi_frame",
        "gi_code",
        "gi_yieldfrom",
        "cr_frame",
        "cr_code",
        "cr_await",
        "ag_frame",
        "ag_code",
        "f_globals",
        "f_locals",
        "f_builtins",
        "f_back",
        "f_code",
        "tb_frame",
        "tb_next",
        "func_globals",
        "func_code",
        "func_closure",
        "im_func",
        "im_self",
        "im_class",
        "format",
        "format_map",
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


_PURE_BUILTINS = frozenset(
    {
        "abs", "all", "any", "bin", "bool", "chr", "dict", "divmod",
        "enumerate", "filter", "float", "hex", "int", "isinstance",
        "len", "list", "map", "max", "min", "oct", "ord", "pow",
        "range", "repr", "reversed", "round", "set", "slice", "sorted",
        "str", "sum", "tuple", "zip",
    }
)


def _is_pure_expr(expr: ast.AST) -> bool:
    return not any(
        isinstance(node, ast.Call)
        and not (isinstance(node.func, ast.Name) and node.func.id in _PURE_BUILTINS)
        for node in ast.walk(expr)
    )


def _is_noop_augassign(stmt: ast.AugAssign) -> bool:
    if not isinstance(stmt.value, ast.Constant):
        return False
    val = stmt.value.value
    if isinstance(stmt.op, (ast.Add, ast.Sub, ast.BitOr, ast.BitXor, ast.LShift, ast.RShift)):
        return (type(val) is int and val == 0) or (type(val) is float and val == 0.0) or val == ""
    if isinstance(stmt.op, (ast.Mult, ast.FloorDiv, ast.TrueDiv, ast.Pow)):
        return (type(val) is int and val == 1) or (type(val) is float and val == 1.0)
    return False


def _const_truthiness(expr: ast.AST) -> bool | None:
    if isinstance(expr, ast.Constant):
        return bool(expr.value)
    if isinstance(expr, (ast.List, ast.Tuple, ast.Set)) and len(expr.elts) == 0:
        return False
    if isinstance(expr, ast.Dict) and len(expr.keys) == 0:
        return False
    return None


def _strip_dead_statements(fn_node: ast.AST) -> ast.AST:
    """Remove non-functional edits (docstrings, pass, dead if, no-op augassign, unused pure assigns)."""

    class _PassAndDocCleaner(ast.NodeTransformer):
        def _clean_block(self, stmts: list[ast.stmt]) -> list[ast.stmt]:
            cleaned: list[ast.stmt] = []
            for s in stmts:
                s = self.visit(s)
                if isinstance(s, ast.Pass):
                    continue
                if isinstance(s, ast.Expr) and _is_pure_expr(s.value):
                    continue
                if (
                    isinstance(s, ast.Assign)
                    and len(s.targets) == 1
                    and isinstance(s.targets[0], ast.Name)
                    and isinstance(s.value, ast.Name)
                    and s.targets[0].id == s.value.id
                ):
                    continue
                if isinstance(s, ast.AugAssign) and _is_noop_augassign(s):
                    continue
                if isinstance(s, ast.If):
                    truth = _const_truthiness(s.test)
                    if truth is False:
                        cleaned.extend(s.orelse if not (len(s.orelse) == 1 and isinstance(s.orelse[0], ast.Pass)) else [])
                        continue
                    if truth is True:
                        cleaned.extend(s.body if not (len(s.body) == 1 and isinstance(s.body[0], ast.Pass)) else [])
                        continue
                    if len(s.body) == 1 and isinstance(s.body[0], ast.Pass) and not s.orelse:
                        continue
                if isinstance(s, ast.While) and _const_truthiness(s.test) is False:
                    continue
                cleaned.append(s)
            return cleaned or [ast.Pass()]

        def visit_FunctionDef(self, node: ast.FunctionDef) -> ast.AST:
            node.body = self._clean_block(node.body)
            return node

        def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> ast.AST:
            node.body = self._clean_block(node.body)
            return node

        def visit_If(self, node: ast.If) -> ast.AST:
            node.body = self._clean_block(node.body)
            if node.orelse:
                node.orelse = self._clean_block(node.orelse)
            return node

        def visit_For(self, node: ast.For) -> ast.AST:
            node.body = self._clean_block(node.body)
            if node.orelse:
                node.orelse = self._clean_block(node.orelse)
            return node

        def visit_While(self, node: ast.While) -> ast.AST:
            node.body = self._clean_block(node.body)
            if node.orelse:
                node.orelse = self._clean_block(node.orelse)
            return node

    node = _PassAndDocCleaner().visit(fn_node)

    # Iteratively prune assignments to local variables that are never loaded
    class _DeadAssignPruner(ast.NodeTransformer):
        def __init__(self, loaded_names: set[str]):
            self.loaded = loaded_names
            self.removed_any = False

        def _prune(self, stmts: list[ast.stmt]) -> list[ast.stmt]:
            kept: list[ast.stmt] = []
            for s in stmts:
                s = self.visit(s)
                if (
                    isinstance(s, ast.Assign)
                    and all(isinstance(t, ast.Name) for t in s.targets)
                    and not any(t.id in self.loaded for t in s.targets if isinstance(t, ast.Name))
                    and _is_pure_expr(s.value)
                ):
                    self.removed_any = True
                    continue
                if (
                    isinstance(s, ast.AnnAssign)
                    and isinstance(s.target, ast.Name)
                    and s.target.id not in self.loaded
                    and (s.value is None or _is_pure_expr(s.value))
                ):
                    self.removed_any = True
                    continue
                kept.append(s)
            return kept or [ast.Pass()]

        def visit_FunctionDef(self, fn: ast.FunctionDef) -> ast.AST:
            fn.body = self._prune(fn.body)
            return fn

        def visit_AsyncFunctionDef(self, fn: ast.AsyncFunctionDef) -> ast.AST:
            fn.body = self._prune(fn.body)
            return fn

        def visit_If(self, stmt: ast.If) -> ast.AST:
            stmt.body = self._prune(stmt.body)
            if stmt.orelse:
                stmt.orelse = self._prune(stmt.orelse)
            return stmt

        def visit_For(self, stmt: ast.For) -> ast.AST:
            stmt.body = self._prune(stmt.body)
            if stmt.orelse:
                stmt.orelse = self._prune(stmt.orelse)
            return stmt

        def visit_While(self, stmt: ast.While) -> ast.AST:
            stmt.body = self._prune(stmt.body)
            if stmt.orelse:
                stmt.orelse = self._prune(stmt.orelse)
            return stmt

    for _ in range(5):
        loaded: set[str] = set()
        for n in ast.walk(node):
            if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load):
                loaded.add(n.id)
            elif isinstance(n, (ast.Global, ast.Nonlocal)):
                loaded.update(n.names)

        pruner = _DeadAssignPruner(loaded)
        node = pruner.visit(node)
        if not pruner.removed_any:
            break
    return node


def _canonicalize_local_names(fn_node: ast.FunctionDef | ast.AsyncFunctionDef) -> ast.AST:
    """Rename locally bound parameters/variables consistently so renaming cannot game Effort Gate."""
    local_map: dict[str, str] = {}

    def _alias(name: str) -> str:
        if name not in local_map:
            local_map[name] = f"_v{len(local_map)}"
        return local_map[name]

    # Collect parameter names in declaration order
    for arg in (
        list(fn_node.args.posonlyargs)
        + list(fn_node.args.args)
        + ([fn_node.args.vararg] if fn_node.args.vararg else [])
        + list(fn_node.args.kwonlyargs)
        + ([fn_node.args.kwarg] if fn_node.args.kwarg else [])
    ):
        arg.arg = _alias(arg.arg)

    # First pass in AST order to bind local Store/ExceptHandler targets
    for n in ast.walk(fn_node):
        if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store):
            _alias(n.id)
        elif isinstance(n, ast.ExceptHandler) and n.name:
            n.name = _alias(n.name)

    class _Renamer(ast.NodeTransformer):
        def visit_Name(self, n: ast.Name) -> ast.AST:
            if n.id in local_map:
                n.id = local_map[n.id]
            return n

    return _Renamer().visit(fn_node)


def normalized_code_hash(code: str, function_name: str | None = None) -> str:
    """Hash canonical AST of the target function, ignoring formatting, dead vars, and renames."""
    try:
        tree = ast.parse(code)
        target_node: ast.AST = tree
        if function_name:
            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == function_name:
                    target_node = node
                    break
        target_node = _strip_dead_statements(target_node)
        if isinstance(target_node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            target_node = _canonicalize_local_names(target_node)
        canonical = ast.dump(target_node, annotate_fields=True, include_attributes=False)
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
        elif isinstance(node, ast.Name) and node.id in BLOCKED_CALLS:
            return ASTAnalysisResult(
                ok=False,
                error_type="SecurityViolation",
                error_line=node.lineno,
                error_detail=f"Định danh `{node.id}` không được phép sử dụng trong sandbox.",
                ast_hint="Không sử dụng hoặc gán bí danh cho hàm hệ thống như `open`, `eval`, `exec`.",
                diagnostic_tag="security_violation",
            )
        elif isinstance(node, ast.Attribute):
            if node.attr in BLOCKED_ATTRS or (
                node.attr.startswith("__") and node.attr.endswith("__")
            ):
                return ASTAnalysisResult(
                    ok=False,
                    error_type="SecurityViolation",
                    error_line=node.lineno,
                    error_detail=f"Thuộc tính `{node.attr}` bị chặn vì lý do an toàn sandbox.",
                    ast_hint="Hãy dùng cú pháp Python chuẩn thay vì truy cập thuộc tính nội bộ.",
                    diagnostic_tag="security_violation",
                )
        elif isinstance(node, ast.BinOp) and isinstance(node.op, ast.Pow):
            if (
                isinstance(node.right, ast.Constant)
                and isinstance(node.right.value, (int, float))
                and abs(node.right.value) > 10_000
            ):
                return ASTAnalysisResult(
                    ok=False,
                    error_type="SecurityViolation",
                    error_line=node.lineno,
                    error_detail="Phép lũy thừa có số mũ quá lớn (> 10.000) bị chặn để tránh treo sandbox.",
                    ast_hint="Kiểm tra lại toán tử `**` — bài tập nhập môn không cần số mũ khổng lồ.",
                    diagnostic_tag="security_violation",
                )
        elif isinstance(node, ast.BinOp) and isinstance(node.op, ast.Mult):
            left_seq = isinstance(node.left, (ast.List, ast.Tuple)) or (
                isinstance(node.left, ast.Constant) and isinstance(node.left.value, (str, bytes))
            )
            right_seq = isinstance(node.right, (ast.List, ast.Tuple)) or (
                isinstance(node.right, ast.Constant) and isinstance(node.right.value, (str, bytes))
            )
            num_node = node.right if left_seq else (node.left if right_seq else None)
            if (
                isinstance(num_node, ast.Constant)
                and isinstance(num_node.value, int)
                and not isinstance(num_node.value, bool)
                and abs(num_node.value) > 1_000_000
            ):
                return ASTAnalysisResult(
                    ok=False,
                    error_type="SecurityViolation",
                    error_line=node.lineno,
                    error_detail="Phép nhân chuỗi/danh sách vượt quá giới hạn bộ nhớ cho phép.",
                    ast_hint="Giữ kích thước chuỗi hoặc danh sách trong phạm vi hợp lý.",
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
