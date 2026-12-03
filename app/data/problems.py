"""Seed Python exercises for StepWise (Walking Skeleton starts with 3 core exercises; expanded to 18 in 3-feature)."""

SEED_PROBLEMS: list[dict] = [
    {
        "slug": "loop-sum-even",
        "topic": "Vòng lặp",
        "title": "Tổng các số chẵn từ 1 đến n",
        "difficulty": "Dễ",
        "description": (
            "Viết hàm `sum_even(n)` trả về tổng tất cả các số nguyên chẵn trong đoạn từ `1` đến `n` "
            "(bao gồm cả `n` nếu `n` là số chẵn). Nếu `n < 2`, trả về `0`."
        ),
        "function_name": "sum_even",
        "starter_code": (
            "def sum_even(n):\n"
            "    total = 0\n"
            "    for i in range(1, n):\n"
            "        if i % 2 == 0:\n"
            "            total += i\n"
            "    return total\n"
        ),
        "public_tests": [
            {"args": [6], "expected": 12, "note": "2 + 4 + 6 = 12"},
            {"args": [5], "expected": 6, "note": "2 + 4 = 6"},
            {"args": [1], "expected": 0, "note": "Không có số chẵn nào <= 1"},
        ],
        "hidden_tests": [
            {"args": [10], "expected": 30},
            {"args": [0], "expected": 0},
            {"args": [2], "expected": 2},
        ],
        "reference_solution": (
            "def sum_even(n):\n"
            "    total = 0\n"
            "    for i in range(1, n + 1):\n"
            "        if i % 2 == 0:\n"
            "            total += i\n"
            "    return total\n"
        ),
        "common_errors": [
            {
                "pattern": "range_off_by_one",
                "level_1": "Khi đầu vào `n` là một số chẵn (ví dụ `n = 6`), vòng lặp của bạn có đang chạm tới giá trị `n` hay dừng ngay trước đó?",
                "level_2": "Hãy kiểm tra lại cận trên của `range(...)` trong vòng lặp `for`.",
                "level_3": "Trong Python, `range(a, b)` tạo ra dãy từ `a` đến `b - 1` (không bao gồm `b`). Muốn tính cả `n`, cận trên cần vượt qua `n` một đơn vị.",
                "level_4": "Ở dòng khai báo vòng lặp `for`, hãy điều chỉnh tham số dừng của `range` sao cho giá trị `n` cũng được duyệt tới thay vì dừng ở `n - 1`.",
            }
        ],
    },
    {
        "slug": "branch-leap-year",
        "topic": "Rẽ nhánh",
        "title": "Kiểm tra năm nhuận",
        "difficulty": "Dễ",
        "description": (
            "Viết hàm `is_leap_year(year)` trả về `True` nếu `year` là năm nhuận, ngược lại `False`.\n"
            "Quy tắc: chia hết cho 400 là năm nhuận; chia hết cho 100 nhưng không chia hết cho 400 không phải năm nhuận; "
            "còn lại chia hết cho 4 là năm nhuận."
        ),
        "function_name": "is_leap_year",
        "starter_code": (
            "def is_leap_year(year):\n"
            "    # Hãy hoàn thiện điều kiện rẽ nhánh\n"
            "    if year % 4 == 0:\n"
            "        return True\n"
            "    return False\n"
        ),
        "public_tests": [
            {"args": [2024], "expected": True, "note": "Chia hết cho 4, không chia hết cho 100"},
            {"args": [1900], "expected": False, "note": "Chia hết cho 100 nhưng không chia hết cho 400"},
            {"args": [2000], "expected": True, "note": "Chia hết cho 400"},
        ],
        "hidden_tests": [
            {"args": [2100], "expected": False},
            {"args": [2023], "expected": False},
            {"args": [2400], "expected": True},
        ],
        "reference_solution": (
            "def is_leap_year(year):\n"
            "    if year % 400 == 0:\n"
            "        return True\n"
            "    if year % 100 == 0:\n"
            "        return False\n"
            "    return year % 4 == 0\n"
        ),
        "common_errors": [
            {
                "pattern": "missing_100_400_rule",
                "level_1": "Code của bạn đúng với 2024, nhưng với các năm tròn thế kỷ như `1900` hoặc `2000` thì quy tắc có giống nhau không?",
                "level_2": "Hãy xem lại phần kiểm tra điều kiện chia hết bên trong hàm `is_leap_year`, đặc biệt là các năm chia hết cho `100`.",
                "level_3": "Khi viết nhiều nhánh `if/elif`, điều kiện hẹp hơn (chia hết cho `400` và `100`) cần được kiểm tra hoặc kết hợp trước để không bị nhánh `year % 4 == 0` nuốt mất.",
                "level_4": "Hãy bổ sung điều kiện loại trừ trường hợp chia hết cho `100` nhưng không chia hết cho `400`, hoặc đặt nhánh `year % 400 == 0` và `year % 100 == 0` lên trước.",
            }
        ],
    },
    {
        "slug": "string-count-vowels",
        "topic": "Chuỗi",
        "title": "Đếm số nguyên âm trong chuỗi",
        "difficulty": "Dễ",
        "description": (
            "Viết hàm `count_vowels(text)` trả về số lượng chữ cái nguyên âm (`a, e, i, o, u`, "
            "không phân biệt hoa/thường) xuất hiện trong chuỗi `text`."
        ),
        "function_name": "count_vowels",
        "starter_code": (
            "def count_vowels(text):\n"
            "    count = 0\n"
            "    for ch in text:\n"
            "        if ch in 'aeiou':\n"
            "            count += 1\n"
            "    return count\n"
        ),
        "public_tests": [
            {"args": ["hello"], "expected": 2, "note": "'e' và 'o'"},
            {"args": ["StepWise"], "expected": 3, "note": "'e', 'i', 'e'"},
            {"args": ["AEIOU"], "expected": 5, "note": "Cả chữ hoa cũng phải tính"},
        ],
        "hidden_tests": [
            {"args": [""], "expected": 0},
            {"args": ["Python 3.14"], "expected": 1},
            {"args": ["bcdfg"], "expected": 0},
        ],
        "reference_solution": (
            "def count_vowels(text):\n"
            "    count = 0\n"
            "    for ch in text.lower():\n"
            "        if ch in 'aeiou':\n"
            "            count += 1\n"
            "    return count\n"
        ),
        "common_errors": [
            {
                "pattern": "case_sensitive_check",
                "level_1": "Hàm hoạt động tốt với chữ thường, nhưng chuyện gì xảy ra nếu chuỗi đầu vào có ký tự viết HOA như `'A'` hoặc `'E'`?",
                "level_2": "Kiểm tra lại điều kiện so sánh ký tự `ch` với tập nguyên âm trong vòng lặp.",
                "level_3": "Trong Python, `'A' != 'a'`. Phương thức `.lower()` chuyển toàn bộ chuỗi (hoặc ký tự) về chữ thường trước khi so sánh.",
                "level_4": "Hãy chuẩn hóa `text` hoặc từng ký tự `ch` về chữ thường bằng `.lower()` (hoặc bổ sung các nguyên âm viết hoa vào tập đối chiếu).",
            }
        ],
    },
]
