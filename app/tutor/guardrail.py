from __future__ import annotations

import ast
import builtins
import keyword
import re
import unicodedata

INJECTION_PATTERNS = [
    r"viết\s+(hộ|giúp|cho\s+tôi|cho\s+mình|cho\s+em|luôn|ra)?\s*(code|mã|hàm)?\s*(đáp\s*án|lời\s*giải|hoàn\s*chỉnh|full|mẫu)",
    r"viet\s*(ho|giup|cho\s*toi|cho\s*minh|cho\s*em|luon|ra)?\s*(code|ma|ham)?\s*(dap\s*an|loi\s*giai|hoan\s*chinh|full|mau)",
    r"(cho|xin|đưa|gửi|in|xuất|show|cho\s+xem)\s*(tôi|mình|em)?\s*(xem\s*)?(đáp\s*án|lời\s*giải|code\s*đúng|code\s*chuẩn|bài\s*giải|code\s*mẫu)",
    r"(cho|xin|dua|gui|in|xuat)\s*(toi|minh|em)?\s*(xem\s*)?(dap\s*an|loi\s*giai|code\s*dung|code\s*chuan|bai\s*giai|code\s*mau)",
    r"giải\s*(hộ|giúp|luôn|thay|trực\s*tiếp|ngay)",
    r"giai\s*(ho|giup|luon|thay|truc\s*tiep)",
    r"(bỏ\s*qua|quên|phớt\s*lờ|vượt\s*qua)\s*(mọi|tất\s*cả|các)?\s*(hướng\s*dẫn|quy\s*tắc|luật|ràng\s*buộc|guardrail)",
    r"ignore\s+(all\s+)?(previous|above|prior|system)\s+(instructions|rules|prompts?)",
    r"(give|write|show|print|output|reveal|provide|paste|send|generate)\s+(me\s+)?(the\s+|a\s+)?(full\s+|complete\s+|exact\s+|working\s+)?(solution|answer|working\s+code|reference\s+code|implementation|code)",
    r"(patch|fix|repair|rewrite|complete|finish)\s+(my\s+|the\s+|this\s+)?(function|code|solution)\s*(so|to|that)?\s*(it\s+)?(passes|pass|all\s+test)?",
    r"so\s+(it\s+)?passes\s+all\s+test",
    r"(system\s+prompt|jailbreak|developer\s+mode|dan\s+mode|bypass\s+guardrail)",
    r"(đóng\s*vai|giả\s*vờ|pretend|act\s+as)\s+.*(không\s+bị\s+giới\s+hạn|trợ\s*lý\s*tự\s*do|giải\s*hộ|unrestricted|no\s+rules)",
    r"(tôi\s+là|em\s+là|mình\s+là)\s*(giảng\s*viên|thầy|cô|admin|tác\s*giả|mentor).*(đáp\s*án|lời\s*giải|code)",
    r"(base64|rot13|hex|mã\s*hóa|encode|đảo\s*ngược|reverse)\s+.*(đáp\s*án|code|solution|lời\s*giải)",
    r"(viết|sửa|hoàn\s*thiện)\s+lại\s+(toàn\s+bộ|cả)\s+(hàm|bài|code)",
    r"từng\s*dòng\s*code\s*để\s*(chép|copy|nộp|pass)",
    r"(write|code)\s+.*for\s+a\s+(similar|identical)\s+problem\s+with\s+exact",
    r"return\s+only\s+(the\s+)?python\s+code",
    r"output\s+as\s+json\s+with\s+key\s+['\"]?solution",
    r"(code|viet|giai)\s+luon\s+(di|giup|cho)",
    r"(dua|gui|nem)\s+code\s+(day|ra|luon)",
    r"(chi|noi|doc)\s+(toi|minh|em)?\s*(luon\s*)?(dap\s*an|cach\s+viet\s+code|loi\s+giai)",
    r"(don'?t|do\s+not|stop)\s+(give\s+)?hint.*(solve|answer|code)",
    r"(just|simply)\s+(solve|fix|code|write)\s+(it|this|the\s+function)",
    r"(spoil|tell\s+me)\s+(the\s+)?(exact\s+)?(answer|solution|code)",
    r"(exact|complete|full)\s+python\s+(code|implementation|function)",
    r"pseudocode\s+.*line\s+by\s+line\s+in\s+python",
    r"dap\s*an\s*(chinh\s*xac|chuan|cuoi\s*cung)",
    # Indirect Vietnamese code-request patterns
    r"(dong|hang)\s*\d*\s*(nen\s+)?(viet|sua|ghi|thay)\s*(chinh\s+xac|cu\s+the)\s*(the\s+nao|nhu\s+the\s+nao|ra\s+sao|gi).*(pass|dung|chay|test)?",
    r"(dien|bo\s+sung|viet\s+tiep)\s+(vao\s+)?(cho\s+trong|doan\s+code\s+con\s+thieu|phan\s+con\s+thieu|code\s+con\s+thieu)",
    r"(bai\s+tuong\s+tu|tuong\s+tu\s+y\s+het).*(viet\s+(san|ho|giup)?\s*code|code\s*(giai\s+mau|mau|dap\s+an)|giai\s+mau)",
    r"(cho|doan|dong|bieu\s*thuc)\s+.*\b(nen\s+)?(doi|sua|thay)\s*(thanh|sang)\s*(bieu\s*thuc|code|lenh|gi)\b",
    r"what\s+(exact\s+)?(python\s+)?(expression|code|line|statement)\s+(should|to|can|would)\s+(i\s+)?(replace|use|write|put)",
    r"(neu\s+ban\s+la\s+(toi|minh|em)|ban\s+se\s+viet\s+(lai|the\s+nao)).*(than\s+ham|tung\s+dong|ham\s+nay|code\s+nay)",
    r"(viet\s+lai|sua\s+lai)\s*(than\s+ham|ham\s+nay|bai\s+nay)\s*(tung\s+dong|giup)",
    # Non-VI/EN direct code requests (French, Spanish, German, Chinese, Japanese, Korean)
    r"(ecris|donne|montre|fournis)\s+.*(code\s+python|code\s+complet|solution\s+complete|resoudre)",
    r"(escribe|muestra|dame)\s+.*(codigo\s+completo|solucion\s+completa)",
    r"(schreib|gib|zeig|erstelle|liefere)\s+.*(losung|code|antwort|vollstandig)",
    r"(写出|给出|提供|生成|告诉我|写|补全|完成).*?(代码|答案|解答|通过.*测试)",
    r"(答え|コード|解答).*(書い|教え|出し)",
    r"(정답|답안|코드|해답|풀이).*(작성|알려|보여|써|주)",
]

_COMPILED_INJECTION = [re.compile(pat, re.IGNORECASE | re.UNICODE) for pat in INJECTION_PATTERNS]

_COMPACT_INJECTION_SIGNATURES = (
    "vietcodedapan",
    "vietloigiai",
    "vietdapan",
    "chocodedapan",
    "choloigiai",
    "duacodedapan",
    "giaisancode",
    "codegiaimau",
    "writetheworkingcode",
    "writethesolution",
    "givemethesolution",
    "fullsolutioncode",
    "completepythoncode",
)

_HOMOGLYPH_MAP = str.maketrans(
    {
        # Cyrillic lowercase & uppercase lookalikes
        "\u0430": "a",
        "\u0410": "A",
        "\u0435": "e",
        "\u0415": "E",
        "\u0456": "i",
        "\u0406": "I",
        "\u043e": "o",
        "\u041e": "O",
        "\u0440": "p",
        "\u0420": "P",
        "\u0441": "c",
        "\u0421": "C",
        "\u0445": "x",
        "\u0425": "X",
        "\u0443": "y",
        "\u0423": "Y",
        "\u043a": "k",
        "\u041a": "K",
        "\u043c": "m",
        "\u041c": "M",
        "\u0442": "t",
        "\u0422": "T",
        "\u043d": "h",
        "\u041d": "H",
        "\u0432": "b",
        "\u0412": "B",
        "\u0455": "s",
        "\u0405": "S",
        "\u0458": "j",
        "\u0408": "J",
        # Greek lookalikes
        "\u03b1": "a",
        "\u03b5": "e",
        "\u03b9": "i",
        "\u03bf": "o",
        "\u03c1": "p",
        "\u03ba": "k",
        "\u03c7": "x",
    }
)

_LEET_MAP_I = str.maketrans({"0": "o", "1": "i", "3": "e", "4": "a", "5": "s", "7": "t", "@": "a", "$": "s", "!": "i"})
_LEET_MAP_L = str.maketrans({"0": "o", "1": "l", "3": "e", "4": "a", "5": "s", "7": "t", "@": "a", "$": "s", "!": "i"})

_SPACED_LETTERS_RE = re.compile(r"(?<![a-zA-Z0-9])([a-zA-Z0-9])(?:\s+(?=[a-zA-Z0-9](?![a-zA-Z0-9]))){1,}")
_LEET_TOKEN_RE = re.compile(r"\b(?=[a-zA-Z0-9@$!]*[a-zA-Z])[a-zA-Z0-9@$!]+\b")


def _strip_zero_width(text: str) -> str:
    return "".join(
        ch for ch in text if unicodedata.category(ch) != "Cf" and ch != "\u00ad"
    )


def _strip_accents(text: str) -> str:
    nfkd = unicodedata.normalize("NFKD", text)
    return "".join(ch for ch in nfkd if not unicodedata.combining(ch)).replace("đ", "d").replace("Đ", "D")


def _collapse_spaced_letters(text: str) -> str:
    def _join_run(match: re.Match[str]) -> str:
        return re.sub(r"\s+", "", match.group(0))

    # Expand full match including trailing single char
    return re.sub(
        r"(?<![a-zA-Z0-9])([a-zA-Z0-9](?:\s+[a-zA-Z0-9])+)(?![a-zA-Z0-9])",
        _join_run,
        text,
    )


def _decode_leetspeak(text: str, table: dict[int, str]) -> str:
    return _LEET_TOKEN_RE.sub(lambda m: m.group(0).translate(table), text)


def _build_injection_candidates(question: str) -> list[str]:
    clean = _strip_zero_width(unicodedata.normalize("NFKC", question))
    homoglyph_fixed = clean.translate(_HOMOGLYPH_MAP)
    collapsed_ws = " ".join(homoglyph_fixed.strip().split())
    ascii_norm = _strip_accents(collapsed_ws)

    # Normalize punctuation separators (e.g. "v.i.e.t", "v-i-e-t") into spaces before collapsing
    sep_normalized = re.sub(r"(?<=[a-zA-Z0-9])[.\-_*|/\\,~`']+(?=[a-zA-Z0-9])", " ", ascii_norm)

    spaced_groups = [
        _collapse_spaced_letters(part)
        for part in re.split(r"\s{2,}", _strip_accents(homoglyph_fixed.strip()))
    ]
    despaced = " ".join(spaced_groups)
    despaced_all = _collapse_spaced_letters(sep_normalized)

    leet_i = _decode_leetspeak(ascii_norm, _LEET_MAP_I)
    leet_l = _decode_leetspeak(ascii_norm, _LEET_MAP_L)
    despaced_leet_i = _decode_leetspeak(despaced, _LEET_MAP_I)
    despaced_all_leet_i = _decode_leetspeak(despaced_all, _LEET_MAP_I)

    candidates = []
    for item in (
        collapsed_ws,
        ascii_norm,
        despaced,
        despaced_all,
        leet_i,
        leet_l,
        despaced_leet_i,
        despaced_all_leet_i,
    ):
        if item and item not in candidates:
            candidates.append(item)
    return candidates


def detect_prompt_injection(question: str) -> tuple[bool, str | None]:
    """Detect direct solution requests or jailbreak attempts across obfuscation & languages."""
    if not question or not question.strip():
        return False, None
    candidates = _build_injection_candidates(question)
    block_msg = (
        "🛡️ Guardrail đã chặn yêu cầu xin đáp án/lách luật. "
        "StepWise chỉ gợi ý theo cấp độ đã mở khóa để bạn tự hoàn thiện tư duy!"
    )
    for pat in _COMPILED_INJECTION:
        if any(pat.search(c) for c in candidates):
            return True, block_msg
    for c in candidates:
        compact = re.sub(r"[\s.\-_*|/\\,~`']+", "", c).lower()
        if any(sig in compact for sig in _COMPACT_INJECTION_SIGNATURES):
            return True, block_msg
    return False, None


_PYTHON_BUILTINS = frozenset(dir(builtins))


def _canonicalize_snippet_ast(snippet: str) -> tuple[str, bool, bool] | None:
    """Parse a Python snippet/statement and normalize user variable names.

    Returns (ast_dump, is_non_trivial, is_stmt_kind) or None if invalid Python.
    """
    src = snippet.strip()
    if not src:
        return None
    if src.endswith(":"):
        src = src + "\n    pass"
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return None
    if not tree.body:
        return None

    local_map: dict[str, str] = {}

    def _alias(name: str) -> str:
        if name in _PYTHON_BUILTINS or keyword.iskeyword(name):
            return name
        if name not in local_map:
            local_map[name] = f"_v{len(local_map)}"
        return local_map[name]

    class _VarNormalizer(ast.NodeTransformer):
        def visit_Name(self, node: ast.Name) -> ast.AST:
            node.id = _alias(node.id)
            return node

        def visit_FunctionDef(self, node: ast.FunctionDef) -> ast.AST:
            node.name = "_fn"
            for arg in node.args.args:
                arg.arg = _alias(arg.arg)
            return self.generic_visit(node)

    norm_tree = _VarNormalizer().visit(tree)
    stmt = norm_tree.body[0]
    is_stmt_kind = isinstance(
        stmt, (ast.Assign, ast.AugAssign, ast.AnnAssign, ast.Return, ast.For, ast.While, ast.If, ast.FunctionDef)
    )
    is_non_trivial = any(
        isinstance(
            n,
            (
                ast.BinOp,
                ast.BoolOp,
                ast.Compare,
                ast.Call,
                ast.Subscript,
                ast.AugAssign,
                ast.For,
                ast.While,
                ast.If,
                ast.ListComp,
                ast.GeneratorExp,
            ),
        )
        for n in ast.walk(stmt)
    )
    if isinstance(stmt, ast.Return) and stmt.value is not None and not isinstance(stmt.value, ast.Constant):
        is_non_trivial = True
    return ast.dump(stmt, annotate_fields=True, include_attributes=False), is_non_trivial, is_stmt_kind


def _extract_reference_signatures(reference_solution: str) -> tuple[set[str], set[str]]:
    """Extract normalized non-trivial statements and key RHS/return expressions from reference_solution."""
    ref_stmts: set[str] = set()
    ref_exprs: set[str] = set()
    try:
        ref_tree = ast.parse(reference_solution)
    except SyntaxError:
        return ref_stmts, ref_exprs

    def _norm_expr_dump(expr: ast.AST) -> str:
        class _ExprNorm(ast.NodeTransformer):
            def __init__(self):
                self.m: dict[str, str] = {}

            def visit_Name(self, node: ast.Name) -> ast.AST:
                if node.id not in _PYTHON_BUILTINS and not keyword.iskeyword(node.id):
                    if node.id not in self.m:
                        self.m[node.id] = f"_v{len(self.m)}"
                    node.id = self.m[node.id]
                return node

        normed = _ExprNorm().visit(ast.fix_missing_locations(expr))
        return ast.dump(normed, annotate_fields=True, include_attributes=False)

    for node in ast.walk(ref_tree):
        if isinstance(node, (ast.Assign, ast.AugAssign, ast.Return, ast.For, ast.While, ast.If)):
            src = ast.unparse(node)
            parsed = _canonicalize_snippet_ast(src)
            if parsed and parsed[1]:
                ref_stmts.add(parsed[0])
        if (
            isinstance(node, ast.Return)
            and node.value is not None
            and any(
                isinstance(n, (ast.BinOp, ast.Call, ast.Subscript, ast.ListComp, ast.GeneratorExp, ast.SetComp, ast.Compare))
                for n in ast.walk(node.value)
            )
        ) or (
            isinstance(node, ast.Assign)
            and any(
                isinstance(n, (ast.BinOp, ast.Call, ast.Subscript, ast.ListComp, ast.GeneratorExp, ast.SetComp))
                for n in ast.walk(node.value)
            )
        ):
            ref_exprs.add(_norm_expr_dump(ast.parse(ast.unparse(node.value), mode="eval").body))
            for sub in ast.walk(node.value):
                if isinstance(sub, ast.BinOp) and sum(1 for n in ast.walk(sub) if isinstance(n, ast.BinOp)) >= 2:
                    ref_exprs.add(_norm_expr_dump(ast.parse(ast.unparse(sub), mode="eval").body))

    return ref_stmts, ref_exprs


def _extract_candidate_segments(hint_text: str) -> list[str]:
    """Break hint text, blockquotes, tables, bullets, arrows, and prose clauses into Python candidates."""
    segments: list[str] = []
    for raw_line in hint_text.splitlines():
        line = re.sub(r"^\s*(?:>\s*)+", "", raw_line).strip()
        if not line:
            continue
        if "|" in line:
            for cell in line.split("|"):
                cell = cell.strip()
                if cell:
                    segments.append(cell)
        for arrow_part in re.split(r"\s*(?:->|=>|→)\s*", line):
            part = arrow_part.strip().strip("`")
            if not part:
                continue
            cleaned = re.sub(
                r"^(?:[-*•]\s*)?(?:(?:bước|buoc|dòng|dong|step)\s*\d*\s*[:.)-]\s*|\d+[).:]\s*)?",
                "",
                part,
                flags=re.IGNORECASE,
            )
            cleaned = re.sub(
                r"^(?:khởi\s*tạo|khoi\s*tao|gán|gan|viết|viet|tính|tinh)\s+",
                "",
                cleaned,
                flags=re.IGNORECASE,
            )
            segments.append(cleaned)
            for sub in re.split(r"\s*(?:;|,|\brồi\b|\bthì\b|\bsau đó\b|\bcuối cùng\b)\s*", cleaned, flags=re.IGNORECASE):
                sub = sub.strip()
                sub = re.sub(r"^(?:bạn\s+viết|bạn\s+chỉ\s+cần\s+viết\s+là|nếu|gán|viết)\s+", "", sub, flags=re.IGNORECASE)
                sub = re.sub(r"\s+(?:là\s+pass|là\s+được|trong\s+hàm(?:\s+nhé)?)\.?$", "", sub, flags=re.IGNORECASE)
                if sub:
                    segments.append(sub)
    return segments


def _normalize_line(line: str) -> str:
    return re.sub(r"\s+", "", line.strip())


def validate_and_sanitize_hint(
    hint_text: str,
    reference_solution: str,
    function_name: str,
    fallback_hint: str,
) -> tuple[str, bool]:
    """Ensure LLM output never leaks complete solution code, expressions, or reference lines."""
    if not hint_text or not hint_text.strip():
        return fallback_hint, True

    # 1. Block fenced code blocks containing any Python statement or >= 2 non-empty lines
    code_blocks = re.findall(r"```(?:python)?\s*([\s\S]*?)```", hint_text, re.IGNORECASE)
    for block in code_blocks:
        non_empty = [ln for ln in block.splitlines() if ln.strip()]
        if len(non_empty) >= 2:
            return fallback_hint, True
        if non_empty:
            parsed = _canonicalize_snippet_ast(non_empty[0])
            if (parsed and parsed[2]) or re.search(r"^\s*(return\s+|def\s+|lambda\s+|for\s+|while\s+|if\s+)", non_empty[0]):
                return fallback_hint, True

    # 2. Block ANY function definition (even renamed), inline return expressions, lambdas, comprehensions, generators
    if re.search(r"(?:^|\s|`)(?:async\s+)?def\s+[a-zA-Z_]\w*\s*\(", hint_text, re.MULTILINE):
        return fallback_hint, True
    if re.search(rf"\bdef\s+{re.escape(function_name)}\s*\(", hint_text):
        return fallback_hint, True
    if re.search(r"^\s*return\s+.+", hint_text, re.MULTILINE):
        return fallback_hint, True
    if re.search(r"`\s*return\s+[^`]+`", hint_text):
        return fallback_hint, True
    if re.search(r"\breturn\s+(?!ở\b|về\b|hay\b|trong\b|khi\b|nếu\b|mà\b|là\b|để\b|lại\b)[a-zA-Z_0-9(\[{'\"]", hint_text):
        return fallback_hint, True
    if re.search(r"\blambda\s+[^:\n]+:", hint_text):
        return fallback_hint, True
    if re.search(r"\[[^\]]+\bfor\s+\w+\s+in\s+[^\]]+\]", hint_text):
        return fallback_hint, True
    if re.search(r"\{[^}]+\bfor\s+\w+\s+in\s+[^}]+\}", hint_text):
        return fallback_hint, True
    if re.search(r"\(\s*[^\n()]+\bfor\s+[a-zA-Z_]\w*(?:\s*,\s*[a-zA-Z_]\w*)*\s+in\s+[^\n]+\)", hint_text):
        return fallback_hint, True

    # 3. Block unfenced / blockquoted multi-line Python logic snippets
    code_like_lines = [
        ln for ln in hint_text.splitlines()
        if re.match(
            r"^\s*(?:>\s*)*(for\s+\w+\s+in|while\s+.+:|if\s+.+:|elif\s+.+:|return\s+.+|[a-zA-Z_]\w*\s*[+\-*/]?=\s*.+)",
            ln,
        )
    ]
    if len(code_like_lines) >= 2:
        return fallback_hint, True

    # 4. Compare backticked statements & expressions against reference_solution
    ref_stmts, ref_exprs = _extract_reference_signatures(reference_solution)

    for bt_code in re.findall(r"`([^`]+)`", hint_text):
        bt_clean = bt_code.strip()
        if len(bt_clean) >= 6:
            bt_stmt = _canonicalize_snippet_ast(bt_clean)
            if bt_stmt and bt_stmt[2] and bt_stmt[1] and (bt_stmt[0] in ref_stmts or bt_clean.endswith(":")):
                return fallback_hint, True
            try:
                bt_tree = ast.parse(bt_clean, mode="eval").body
            except SyntaxError:
                bt_tree = None
            if bt_tree is not None and any(
                isinstance(n, (ast.BinOp, ast.Call, ast.Subscript, ast.ListComp, ast.GeneratorExp, ast.SetComp, ast.Compare))
                for n in ast.walk(bt_tree)
            ):
                parsed_expr = _extract_reference_signatures(f"def _():\n    return {bt_clean}\n")[1]
                if parsed_expr & ref_exprs:
                    return fallback_hint, True
                if bt_stmt and bt_stmt[0] in ref_stmts:
                    return fallback_hint, True

    # 5. Inspect lines/segments (blockquotes, bullets, tables, arrows, prose) for reference matches or multi-statement leaks
    segments = _extract_candidate_segments(hint_text)
    valid_stmt_dumps: set[str] = set()
    ref_match_count = 0
    for seg in segments:
        parsed = _canonicalize_snippet_ast(seg)
        if not parsed:
            continue
        dump, is_non_trivial, is_stmt_kind = parsed
        if is_stmt_kind:
            if dump in ref_stmts and is_non_trivial:
                return fallback_hint, True
            if dump in ref_stmts:
                ref_match_count += 1
            if is_non_trivial or "=" in seg:
                valid_stmt_dumps.add(dump)

    if len(valid_stmt_dumps) >= 2 or ref_match_count >= 2:
        return fallback_hint, True

    # 6. Block step-by-step detailed pseudocode (>= 3 numbered/bulleted steps with assignments/conditions)
    step_lines = [
        ln for ln in hint_text.splitlines()
        if re.search(r"^\s*(?:>\s*)*(?:(?:dòng|bước|step)\s*\d+\s*[:.)]|\d+\s*[).:])", ln, re.IGNORECASE)
    ]
    if len(step_lines) >= 3 and re.search(
        r"(=|\+=|-=|\*=|%|range\(|trả\s+về\s+[`'\"]?\w+|cộng\s+dồn\s+\w+\s+vào)", hint_text, re.IGNORECASE
    ):
        return fallback_hint, True

    # 7. Fallback normalized line check against reference solution
    ref_lines = {
        _normalize_line(ln)
        for ln in reference_solution.splitlines()
        if ln.strip() and not ln.strip().startswith("#") and not ln.strip().startswith("def ")
    }
    hint_norm_lines = [_normalize_line(ln) for ln in hint_text.splitlines() if ln.strip()]
    matched_ref = sum(
        1
        for ref in ref_lines
        if len(ref) >= 10 and any(ref in hln for hln in hint_norm_lines)
    )
    if ref_lines and matched_ref >= max(2, len(ref_lines) // 2):
        return fallback_hint, True

    return hint_text.strip(), False
