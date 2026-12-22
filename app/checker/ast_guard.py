from __future__ import annotations

import ast
import hashlib
from dataclasses import dataclass

FORBIDDEN_BUILTINS = {
    "eval",
    "exec",
    "compile",
    "__import__",
    "open",
    "input",
    "breakpoint",
    "memoryview",
    "vars",
    "globals",
    "locals",
    "dir",
    "getattr",
    "setattr",
    "delattr",
    "hasattr",
}

FORBIDDEN_MODULES = {
    "os",
    "sys",
    "subprocess",
    "socket",
    "shutil",
    "pathlib",
    "importlib",
    "builtins",
    "__builtin__",
    "ctypes",
    "pickle",
    "shelve",
    "marshal",
    "tempfile",
    "glob",
    "io",
    "signal",
    "threading",
    "multiprocessing",
    "resource",
    "psutil",
    "urllib",
    "requests",
    "http",
    "ftplib",
    "smtplib",
    "sqlite3",
    "base64",
    "codecs",
    "runpy",
    "pkgutil",
}

ALLOWED_IMPORT_MODULES = {"unicodedata", "csv", "json", "random", "math"}

DANGEROUS_ATTRS = {
    "gi_frame",
    "gi_code",
    "cr_frame",
    "cr_code",
    "ag_frame",
    "ag_code",
    "tb_frame",
    "tb_next",
    "f_globals",
    "f_locals",
    "f_builtins",
    "f_back",
}

MUTATING_METHODS = {"append", "extend", "insert", "remove", "pop", "clear"}
PURE_BUILTINS = {"abs", "len", "min", "max", "sum", "round", "int", "float", "str", "bool"}


@dataclass
class AstCheckResult:
    ok: bool
    error_type: str | None = None
    error_line: int | None = None
    error_detail: str = ""
    ast_hint: str = ""
    diagnostic_tag: str = ""
    has_loop: bool = False
    has_condition: bool = False
    has_function_def: bool = False
    return_count: int = 0


def _is_pure_expr(node: ast.AST) -> bool:
    if isinstance(node, ast.Constant):
        return True
    if isinstance(node, ast.Name):
        return True
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
        return node.func.id in PURE_BUILTINS and all(_is_pure_expr(a) for a in node.args)
    return False


def _has_dunder_format_str(node: ast.AST) -> bool:
    if (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == "format"
        and isinstance(node.func.value, ast.Constant)
        and isinstance(node.func.value.value, str)
        and "__" in node.func.value.value
    ):
        return True
    for sub in ast.walk(node):
        if isinstance(sub, ast.Attribute) and sub.attr.startswith("__"):
            return True
        if (
            isinstance(sub, ast.Constant)
            and isinstance(sub.value, str)
            and ("__" in sub.value and ("{" in sub.value or "}" in sub.value))
        ):
            return True
    return False


def _find_loop_mutation_line(loop_node: ast.AST) -> int | None:
    if not isinstance(loop_node, (ast.For, ast.AsyncFor)):
        return None
    if not isinstance(loop_node.iter, ast.Name):
        return None
    target_seq = loop_node.iter.id
    for sub in ast.walk(ast.Module(body=loop_node.body, type_ignores=[])):
        if (
            isinstance(sub, ast.Call)
            and isinstance(sub.func, ast.Attribute)
            and sub.func.attr in MUTATING_METHODS
            and isinstance(sub.func.value, ast.Name)
            and sub.func.value.id == target_seq
        ):
            return getattr(sub, "lineno", None)
    return None


def analyze_student_ast(
    code: str,
    function_name: str,
    allow_open: bool = False,
) -> AstCheckResult:
    """Phân tích cú pháp AST, kiểm tra bảo mật tĩnh và chẩn đoán cấu trúc cơ bản."""
    try:
        tree = ast.parse(code)
    except SyntaxError as exc:
        return AstCheckResult(
            ok=False,
            error_type="SyntaxError",
            error_line=exc.lineno or 1,
            error_detail=f"Lỗi cú pháp tại dòng {exc.lineno or 1}: {exc.msg}",
            ast_hint="Kiểm tra dấu hai chấm `:`, thụt lề (indentation), hoặc dấu ngoặc bị thiếu.",
            diagnostic_tag="syntax_error",
        )

    blocked_builtins = set(FORBIDDEN_BUILTINS)
    if allow_open:
        blocked_builtins.discard("open")

    has_loop = False
    has_condition = False
    has_function_def = False
    return_count = 0
    diagnostic_tag = ""
    diag_line: int | None = None

    for node in ast.walk(tree):
        if isinstance(node, (ast.For, ast.While, ast.AsyncFor)):
            has_loop = True
            if not diagnostic_tag:
                mut_line = _find_loop_mutation_line(node)
                if mut_line is not None:
                    diagnostic_tag = "mutate_while_iterating"
                    diag_line = mut_line
        elif isinstance(node, ast.If):
            has_condition = True
        elif isinstance(node, ast.FunctionDef):
            if node.name == function_name:
                has_function_def = True
        elif isinstance(node, ast.Return):
            return_count += 1

        if isinstance(node, ast.Import):
            for alias in node.names:
                root_mod = alias.name.split(".")[0]
                if root_mod in FORBIDDEN_MODULES or root_mod not in ALLOWED_IMPORT_MODULES:
                    return AstCheckResult(
                        ok=False,
                        error_type="SecurityViolation",
                        error_line=node.lineno,
                        error_detail=f"Không được phép import mô-đun `{alias.name}` trong sandbox.",
                        ast_hint="Chỉ sử dụng các phép toán và mô-đun được phép trong phạm vi bài tập.",
                        diagnostic_tag="security_violation",
                    )

        elif isinstance(node, ast.ImportFrom):
            mod = node.module or ""
            root_mod = mod.split(".")[0]
            if root_mod in FORBIDDEN_MODULES or root_mod not in ALLOWED_IMPORT_MODULES:
                return AstCheckResult(
                    ok=False,
                    error_type="SecurityViolation",
                    error_line=node.lineno,
                    error_detail=f"Không được phép import từ mô-đun `{mod}` trong sandbox.",
                    ast_hint="Chỉ sử dụng logic Python thuần túy trong phạm vi bài tập.",
                    diagnostic_tag="security_violation",
                )

        elif isinstance(node, ast.Name) and node.id in blocked_builtins:
            if node.id == "open":
                return AstCheckResult(
                    ok=False,
                    error_type="SecurityViolation",
                    error_line=node.lineno,
                    error_detail="Hàm `open()` không được phép dùng trong sandbox.",
                    ast_hint="Không mở tệp, nhập tay `input()` hay thực thi động.",
                    diagnostic_tag="security_violation",
                )

        elif isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name) and node.func.id in blocked_builtins:
                fname = node.func.id
                if fname == "input":
                    msg = "Không dùng `input()` trong bài làm; hãy xử lý trực tiếp tham số của hàm."
                    hint = "Hàm nhận dữ liệu qua tham số đầu vào và trả về kết quả bằng `return`."
                else:
                    msg = f"Hàm `{fname}()` không được phép sử dụng trong sandbox."
                    hint = "Tránh dùng các hàm thực thi động hoặc truy cập thuộc tính nội bộ."
                return AstCheckResult(
                    ok=False,
                    error_type="SecurityViolation",
                    error_line=node.lineno,
                    error_detail=msg,
                    ast_hint=hint,
                    diagnostic_tag="security_violation",
                )
            if _has_dunder_format_str(node):
                return AstCheckResult(
                    ok=False,
                    error_type="SecurityViolation",
                    error_line=node.lineno,
                    error_detail="Chuỗi định dạng chứa truy cập thuộc tính nội bộ không hợp lệ.",
                    ast_hint="Không truy cập thuộc tính hai dấu gạch dưới trong chuỗi định dạng.",
                    diagnostic_tag="security_violation",
                )

        elif isinstance(node, ast.Attribute):
            if node.attr.startswith("__") or node.attr in DANGEROUS_ATTRS:
                return AstCheckResult(
                    ok=False,
                    error_type="SecurityViolation",
                    error_line=node.lineno,
                    error_detail=f"Không được phép truy cập thuộc tính nội bộ `{node.attr}`.",
                    ast_hint="Chỉ sử dụng các thuộc tính và phương thức chuẩn của kiểu dữ liệu.",
                    diagnostic_tag="security_violation",
                )
            if not allow_open and node.attr == "open":
                return AstCheckResult(
                    ok=False,
                    error_type="SecurityViolation",
                    error_line=node.lineno,
                    error_detail="Không được phép gọi `.open()` trong sandbox.",
                    ast_hint="Không thao tác mở tệp trực tiếp trong bài này.",
                    diagnostic_tag="security_violation",
                )

        elif isinstance(node, ast.BinOp):
            if isinstance(node.op, ast.Pow) and isinstance(node.right, ast.Constant):
                if isinstance(node.right.value, (int, float)) and abs(node.right.value) >= 10000:
                    return AstCheckResult(
                        ok=False,
                        error_type="SecurityViolation",
                        error_line=node.lineno,
                        error_detail="Biểu thức lũy thừa quá lớn có thể gây tràn bộ nhớ hoặc treo sandbox.",
                        ast_hint="Kiểm tra lại số mũ trong phép lũy thừa.",
                        diagnostic_tag="security_violation",
                    )
            elif isinstance(node.op, ast.Mult):
                for side in (node.left, node.right):
                    if (
                        isinstance(side, ast.Constant)
                        and isinstance(side.value, int)
                        and abs(side.value) >= 1000000
                    ):
                        return AstCheckResult(
                            ok=False,
                            error_type="SecurityViolation",
                            error_line=node.lineno,
                            error_detail="Phép nhân lặp kích thước quá lớn có thể gây cạn kiệt bộ nhớ.",
                            ast_hint="Kiểm tra lại hệ số nhân chuỗi hoặc danh sách.",
                            diagnostic_tag="security_violation",
                        )

        elif isinstance(node, (ast.JoinedStr, ast.FormattedValue)) and (
            _has_dunder_format_str(node)
        ):
            return AstCheckResult(
                ok=False,
                error_type="SecurityViolation",
                error_line=node.lineno,
                error_detail="Biểu thức định dạng chuỗi chứa truy cập thuộc tính không hợp lệ.",
                ast_hint="Kiểm tra lại biểu thức trong f-string hoặc `.format()`.",
                diagnostic_tag="security_violation",
            )

    if not diagnostic_tag and has_function_def and return_count == 0:
        diagnostic_tag = "missing_return"

    return AstCheckResult(
        ok=True,
        error_line=diag_line,
        has_loop=has_loop,
        has_condition=has_condition,
        has_function_def=has_function_def,
        return_count=return_count,
        diagnostic_tag=diagnostic_tag,
    )


def _strip_dead_or_trivial_nodes(node: ast.AST) -> ast.AST | None:
    """Chuẩn hóa AST bên trong hàm mục tiêu để bỏ qua các chỉnh sửa không làm đổi logic."""

    class _Normalizer(ast.NodeTransformer):
        def visit_Expr(self, expr_node: ast.Expr) -> ast.AST | None:
            if _is_pure_expr(expr_node.value):
                return None
            return self.generic_visit(expr_node)

        def visit_If(self, if_node: ast.If) -> ast.AST | None:
            if isinstance(if_node.test, ast.Constant) and not if_node.test.value:
                return None
            return self.generic_visit(if_node)

        def visit_AugAssign(self, aug_node: ast.AugAssign) -> ast.AST | None:
            if (
                isinstance(aug_node.op, ast.Add)
                and isinstance(aug_node.value, ast.Constant)
                and aug_node.value.value == 0
            ):
                return None
            if (
                isinstance(aug_node.op, ast.Sub)
                and isinstance(aug_node.value, ast.Constant)
                and aug_node.value.value == 0
            ):
                return None
            if (
                isinstance(aug_node.op, ast.Mult)
                and isinstance(aug_node.value, ast.Constant)
                and aug_node.value.value == 1
            ):
                return None
            return self.generic_visit(aug_node)

        def visit_Assign(self, assign_node: ast.Assign) -> ast.AST | None:
            if len(assign_node.targets) == 1 and isinstance(assign_node.targets[0], ast.Name):
                t_name = assign_node.targets[0].id
                if t_name.startswith("_") and _is_pure_expr(assign_node.value):
                    return None
                if isinstance(assign_node.value, ast.Name) and assign_node.value.id == t_name:
                    return None
            return self.generic_visit(assign_node)

        def visit_Name(self, name_node: ast.Name) -> ast.AST:
            if isinstance(name_node.ctx, (ast.Load, ast.Store, ast.Del)) and (
                name_node.id not in FORBIDDEN_BUILTINS and not name_node.id.startswith("__")
            ):
                return ast.copy_location(
                    ast.Name(id="_v", ctx=name_node.ctx),
                    name_node,
                )
            return name_node

    return _Normalizer().visit(node)


def normalized_code_hash(code: str, function_name: str | None = None) -> str:
    """Trả về mã băm SHA-256 chuẩn hóa phần logic thực sự của hàm mục tiêu."""
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return hashlib.sha256(code.encode("utf-8")).hexdigest()

    target_fn = None
    for item in tree.body:
        if isinstance(item, ast.FunctionDef) and (
            function_name is None or item.name == function_name
        ):
            target_fn = item
            break

    if target_fn is None:
        return hashlib.sha256(code.encode("utf-8")).hexdigest()

    normalized_body = []
    for stmt in target_fn.body:
        stripped = _strip_dead_or_trivial_nodes(stmt)
        if stripped is not None:
            normalized_body.append(stripped)

    clean_fn = ast.FunctionDef(
        name=target_fn.name,
        args=target_fn.args,
        body=normalized_body,
        decorator_list=[],
        returns=None,
    )
    ast.fix_missing_locations(clean_fn)
    canonical = ast.dump(clean_fn, include_attributes=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()
