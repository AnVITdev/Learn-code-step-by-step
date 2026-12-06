"""18 standardized introductory Python exercises across 6 topics for StepWise MVP."""

SEED_PROBLEMS: list[dict] = [
    # --- Chủ đề 1: Biến & Biểu thức ---
    {
        "slug": "var-celsius-to-f",
        "topic": "Biến & Biểu thức",
        "title": "Đổi độ C sang độ F",
        "difficulty": "Dễ",
        "description": (
            "Viết hàm `celsius_to_fahrenheit(c)` chuyển nhiệt độ từ độ C sang độ F theo công thức "
            "`F = c * 9 / 5 + 32` (làm tròn 2 chữ số thập phân bằng `round(..., 2)`)."
        ),
        "function_name": "celsius_to_fahrenheit",
        "starter_code": (
            "def celsius_to_fahrenheit(c):\n"
            "    # Sửa lỗi thứ tự ưu tiên phép tính\n"
            "    return round(c * 9 / (5 + 32), 2)\n"
        ),
        "public_tests": [
            {"args": [0], "expected": 32.0, "note": "0°C = 32.0°F"},
            {"args": [100], "expected": 212.0, "note": "100°C = 212.0°F"},
            {"args": [37], "expected": 98.6, "note": "37°C = 98.6°F"},
        ],
        "hidden_tests": [
            {"args": [-40], "expected": -40.0},
            {"args": [25.5], "expected": 77.9},
            {"args": [15], "expected": 59.0},
        ],
        "reference_solution": (
            "def celsius_to_fahrenheit(c):\n"
            "    return round(c * 9 / 5 + 32, 2)\n"
        ),
        "common_errors": [
            {
                "pattern": "operator_precedence",
                "level_1": "Kết quả hiện tại nhỏ hơn nhiều so với 32 khi `c = 0`. Vì sao phép cộng `+ 32` lại không được cộng sau phép chia?",
                "level_2": "Hãy kiểm tra lại cặp dấu ngoặc trong biểu thức tính độ F ở câu lệnh `return`.",
                "level_3": "Trong Python, dấu ngoặc `()` có độ ưu tiên cao nhất, sau đó tới `*` và `/`, cuối cùng mới tới `+` và `-`.",
                "level_4": "Hãy bỏ cặp dấu ngoặc đang nhóm hai hằng số ở vế cuối lại, để phép nhân và phép chia với nhiệt độ C được thực hiện trước rồi mới cộng thêm hằng số bù.",
            }
        ],
    },
    {
        "slug": "var-rectangle-area",
        "topic": "Biến & Biểu thức",
        "title": "Chu vi và diện tích hình chữ nhật",
        "difficulty": "Dễ",
        "description": (
            "Viết hàm `rect_metrics(width, height)` trả về một tuple `(chu_vi, dien_tich)` của hình chữ nhật. "
            "Nếu `width <= 0` hoặc `height <= 0`, trả về `(0, 0)`."
        ),
        "function_name": "rect_metrics",
        "starter_code": (
            "def rect_metrics(width, height):\n"
            "    if width <= 0 or height <= 0:\n"
            "        return (0, 0)\n"
            "    perimeter = width + height * 2\n"
            "    area = width * height\n"
            "    return (perimeter, area)\n"
        ),
        "public_tests": [
            {"args": [3, 4], "expected": [14, 12], "note": "Chu vi 14, diện tích 12"},
            {"args": [5, 5], "expected": [20, 25], "note": "Hình vuông cạnh 5"},
            {"args": [0, 4], "expected": [0, 0], "note": "Cạnh không hợp lệ"},
        ],
        "hidden_tests": [
            {"args": [-2, 5], "expected": [0, 0]},
            {"args": [10, 2], "expected": [24, 20]},
            {"args": [1, 1], "expected": [4, 1]},
        ],
        "reference_solution": (
            "def rect_metrics(width, height):\n"
            "    if width <= 0 or height <= 0:\n"
            "        return [0, 0]\n"
            "    perimeter = (width + height) * 2\n"
            "    area = width * height\n"
            "    return [perimeter, area]\n"
        ),
        "common_errors": [
            {
                "pattern": "perimeter_precedence_and_type",
                "level_1": "Với `width=3, height=4`, giá trị diện tích đúng là 12 nhưng giá trị chu vi đang bị tính sai. Bạn nhìn thấy phép nhân `* 2` đang tác động vào biến nào không?",
                "level_2": "Kiểm tra dòng tính `perimeter` và kiểu dữ liệu trả về (JSON test so sánh danh sách `[chu_vi, dien_tich]`).",
                "level_3": "Phép `*` luôn thực hiện trước `+`, nên `width + height * 2` chỉ nhân đôi `height`. Ngoài ra hãy để ý kiểu trả về khớp list `[chu_vi, dien_tich]`.",
                "level_4": "Ở dòng tính chu vi, hãy nhóm tổng của chiều rộng và chiều cao bằng dấu ngoặc trước khi nhân đôi; đồng thời trả về kết quả dạng danh sách gồm chu vi rồi đến diện tích.",
            }
        ],
    },
    {
        "slug": "var-swap-digits",
        "topic": "Biến & Biểu thức",
        "title": "Tổng các chữ số của số 3 chữ số",
        "difficulty": "Dễ",
        "description": (
            "Viết hàm `sum_three_digits(n)` nhận một số nguyên dương `n` có đúng 3 chữ số (100..999) "
            "và trả về tổng 3 chữ số đó bằng toán tử chia nguyên `//` và chia lấy dư `%`."
        ),
        "function_name": "sum_three_digits",
        "starter_code": (
            "def sum_three_digits(n):\n"
            "    hundreds = n // 100\n"
            "    tens = (n // 10) % 10\n"
            "    ones = n // 10\n"
            "    return hundreds + tens + ones\n"
        ),
        "public_tests": [
            {"args": [123], "expected": 6, "note": "1 + 2 + 3 = 6"},
            {"args": [405], "expected": 9, "note": "4 + 0 + 5 = 9"},
            {"args": [999], "expected": 27, "note": "9 + 9 + 9 = 27"},
        ],
        "hidden_tests": [
            {"args": [100], "expected": 1},
            {"args": [580], "expected": 13},
            {"args": [246], "expected": 12},
        ],
        "reference_solution": (
            "def sum_three_digits(n):\n"
            "    hundreds = n // 100\n"
            "    tens = (n // 10) % 10\n"
            "    ones = n % 10\n"
            "    return hundreds + tens + ones\n"
        ),
        "common_errors": [
            {
                "pattern": "wrong_modulo_ones",
                "level_1": "Kết quả đang lớn hơn thực tế rất nhiều! Trong 3 biến tách chữ số, biến nào đang lấy cả hai chữ số thay vì chỉ hàng đơn vị?",
                "level_2": "Kiểm tra dòng gán giá trị cho biến `ones`.",
                "level_3": "Toán tử `// 10` bỏ đi chữ số cuối (trả về phần thương), còn toán tử `% 10` mới lấy phần dư chính là chữ số hàng đơn vị.",
                "level_4": "Ở dòng tính chữ số hàng đơn vị, hãy thay phép chia lấy nguyên bằng phép chia lấy phần dư cho 10.",
            }
        ],
    },
    # --- Chủ đề 2: Rẽ nhánh ---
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
                "level_1": "Code của bạn đúng với `2024`, nhưng với các năm tròn thế kỷ như `1900` hoặc `2000` thì quy tắc có giống nhau không?",
                "level_2": "Hãy xem lại phần kiểm tra điều kiện chia hết trong hàm `is_leap_year`, đặc biệt các năm chia hết cho `100`.",
                "level_3": "Khi viết nhiều nhánh `if/elif`, điều kiện hẹp hơn (`% 400`, `% 100`) cần được xử lý trước để không bị nhánh `% 4` rộng hơn nuốt mất.",
                "level_4": "Hãy kiểm tra chia hết cho `400` trước (trả về `True`), sau đó chia hết cho `100` (trả về `False`), rồi mới xét chia hết cho `4`.",
            }
        ],
    },
    {
        "slug": "branch-grade-letter",
        "topic": "Rẽ nhánh",
        "title": "Xếp loại điểm chữ",
        "difficulty": "Dễ",
        "description": (
            "Viết hàm `grade_letter(score)` quy đổi điểm hệ 10 (`0 <= score <= 10`): "
            "`>= 8.5` -> `'A'`, `>= 7.0` -> `'B'`, `>= 5.5` -> `'C'`, `>= 4.0` -> `'D'`, dưới `4.0` -> `'F'`."
        ),
        "function_name": "grade_letter",
        "starter_code": (
            "def grade_letter(score):\n"
            "    if score >= 4.0:\n"
            "        return 'D'\n"
            "    elif score >= 5.5:\n"
            "        return 'C'\n"
            "    elif score >= 7.0:\n"
            "        return 'B'\n"
            "    elif score >= 8.5:\n"
            "        return 'A'\n"
            "    return 'F'\n"
        ),
        "public_tests": [
            {"args": [9.0], "expected": "A", "note": "Điểm >= 8.5 là A"},
            {"args": [7.5], "expected": "B", "note": "Điểm 7.0..8.4 là B"},
            {"args": [3.5], "expected": "F", "note": "Dưới 4.0 là F"},
        ],
        "hidden_tests": [
            {"args": [8.5], "expected": "A"},
            {"args": [5.5], "expected": "C"},
            {"args": [4.0], "expected": "D"},
        ],
        "reference_solution": (
            "def grade_letter(score):\n"
            "    if score >= 8.5:\n"
            "        return 'A'\n"
            "    elif score >= 7.0:\n"
            "        return 'B'\n"
            "    elif score >= 5.5:\n"
            "        return 'C'\n"
            "    elif score >= 4.0:\n"
            "        return 'D'\n"
            "    return 'F'\n"
        ),
        "common_errors": [
            {
                "pattern": "inverted_if_elif_order",
                "level_1": "Khi `score = 9.0`, hàm lại trả về `'D'`! Tại sao Python dừng ngay ở điều kiện đầu tiên mà không đi tiếp xuống dưới?",
                "level_2": "Hãy kiểm tra thứ tự các nhánh `if / elif` từ trên xuống dưới trong hàm `grade_letter`.",
                "level_3": "Trong chuỗi `if / elif`, Python thực thi nhánh ĐẦU TIÊN đúng rồi thoát luôn. Nếu đặt ngưỡng thấp (`>= 4.0`) lên trên cùng thì mọi điểm `>= 4.0` đều rơi vào nhánh đó.",
                "level_4": "Hãy đảo lại thứ tự các mốc điều kiện từ ngưỡng cao nhất (`8.5`) giảm dần xuống thấp nhất (`4.0`).",
            }
        ],
    },
    {
        "slug": "branch-triangle-valid",
        "topic": "Rẽ nhánh",
        "title": "Kiểm tra tam giác hợp lệ",
        "difficulty": "Dễ",
        "description": (
            "Viết hàm `is_valid_triangle(a, b, c)` trả về `True` nếu 3 số `a, b, c` lập thành 1 tam giác "
            "(mọi cạnh đều dương và tổng 2 cạnh bất kỳ luôn lớn hơn cạnh còn lại), ngược lại `False`."
        ),
        "function_name": "is_valid_triangle",
        "starter_code": (
            "def is_valid_triangle(a, b, c):\n"
            "    if a + b > c or a + c > b or b + c > a:\n"
            "        return True\n"
            "    return False\n"
        ),
        "public_tests": [
            {"args": [3, 4, 5], "expected": True, "note": "Tam giác vuông 3-4-5"},
            {"args": [1, 2, 3], "expected": False, "note": "1 + 2 không lớn hơn 3"},
            {"args": [0, 4, 5], "expected": False, "note": "Cạnh bằng 0 không hợp lệ"},
        ],
        "hidden_tests": [
            {"args": [-3, 4, 5], "expected": False},
            {"args": [10, 2, 3], "expected": False},
            {"args": [5, 5, 5], "expected": True},
        ],
        "reference_solution": (
            "def is_valid_triangle(a, b, c):\n"
            "    if a <= 0 or b <= 0 or c <= 0:\n"
            "        return False\n"
            "    return a + b > c and a + c > b and b + c > a\n"
        ),
        "common_errors": [
            {
                "pattern": "or_instead_of_and",
                "level_1": "Với `[1, 2, 3]`, chỉ có `1 + 3 > 2` đúng còn `1 + 2 > 3` sai, nhưng hàm vẫn trả về `True`. Toán tử nối các điều kiện nên là gì?",
                "level_2": "Kiểm tra lại dòng `if` nối 3 bất đẳng thức tam giác và điều kiện cạnh dương.",
                "level_3": "Tam giác hợp lệ đòi hỏi TẤT CẢ các điều kiện phải đồng thời đúng (`and`), chứ không phải chỉ cần một điều kiện đúng (`or`).",
                "level_4": "Hãy kiểm tra thêm điều kiện 3 cạnh đều `> 0`, và thay các toán tử `or` nối 3 bất đẳng thức tam giác thành `and`.",
            }
        ],
    },
    # --- Chủ đề 3: Vòng lặp ---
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
        "slug": "loop-factorial",
        "topic": "Vòng lặp",
        "title": "Tính giai thừa n!",
        "difficulty": "Dễ",
        "description": (
            "Viết hàm `factorial(n)` trả về `n!` với số nguyên không âm `n >= 0` (quy ước `0! = 1`)."
        ),
        "function_name": "factorial",
        "starter_code": (
            "def factorial(n):\n"
            "    result = 0\n"
            "    for i in range(1, n + 1):\n"
            "        result *= i\n"
            "    return result\n"
        ),
        "public_tests": [
            {"args": [5], "expected": 120, "note": "1*2*3*4*5 = 120"},
            {"args": [0], "expected": 1, "note": "Quy ước 0! = 1"},
            {"args": [1], "expected": 1, "note": "1! = 1"},
        ],
        "hidden_tests": [
            {"args": [6], "expected": 720},
            {"args": [3], "expected": 6},
            {"args": [7], "expected": 5040},
        ],
        "reference_solution": (
            "def factorial(n):\n"
            "    result = 1\n"
            "    for i in range(1, n + 1):\n"
            "        result *= i\n"
            "    return result\n"
        ),
        "common_errors": [
            {
                "pattern": "zero_accumulator_product",
                "level_1": "Tại sao dù `n = 5` hay `n = 0` thì kết quả trả về vẫn luôn là `0`?",
                "level_2": "Kiểm tra giá trị khởi tạo của biến tích lũy `result` trước vòng lặp `for`.",
                "level_3": "Với phép cộng dồn ta khởi tạo bằng `0` (phần tử đơn vị của phép cộng), còn với phép nhân dồn thì bất kỳ số nào nhân với `0` cũng bằng `0`.",
                "level_4": "Hãy khởi tạo `result` bằng phần tử đơn vị của phép nhân trước khi vào vòng lặp.",
            }
        ],
    },
    {
        "slug": "loop-is-prime",
        "topic": "Vòng lặp",
        "title": "Kiểm tra số nguyên tố",
        "difficulty": "Trung bình",
        "description": (
            "Viết hàm `is_prime(n)` trả về `True` nếu `n` là số nguyên tố (`n >= 2` và chỉ chia hết cho 1 và chính nó), "
            "ngược lại `False`."
        ),
        "function_name": "is_prime",
        "starter_code": (
            "def is_prime(n):\n"
            "    if n < 2:\n"
            "        return False\n"
            "    for i in range(2, n):\n"
            "        if n % i == 0:\n"
            "            return False\n"
            "        else:\n"
            "            return True\n"
            "    return True\n"
        ),
        "public_tests": [
            {"args": [7], "expected": True, "note": "7 là số nguyên tố"},
            {"args": [9], "expected": False, "note": "9 chia hết cho 3"},
            {"args": [1], "expected": False, "note": "1 không phải số nguyên tố"},
        ],
        "hidden_tests": [
            {"args": [2], "expected": True},
            {"args": [15], "expected": False},
            {"args": [29], "expected": True},
        ],
        "reference_solution": (
            "def is_prime(n):\n"
            "    if n < 2:\n"
            "        return False\n"
            "    for i in range(2, int(n ** 0.5) + 1):\n"
            "        if n % i == 0:\n"
            "            return False\n"
            "    return True\n"
        ),
        "common_errors": [
            {
                "pattern": "early_return_in_loop",
                "level_1": "Với `n = 9`, số `9` không chia hết cho `2` nhưng lại chia hết cho `3`. Vì sao vòng lặp chưa kịp thử tới `i = 3` đã trả về `True`?",
                "level_2": "Hãy kiểm tra nhánh `else: return True` nằm bên trong vòng lặp `for`.",
                "level_3": "Khi đặt `return True` ngay trong vòng lặp ở lần thử đầu tiên không chia hết, hàm lập tức thoát khỏi vòng lặp trước khi kiểm tra các ước tiếp theo.",
                "level_4": "Hãy bỏ nhánh `else: return True` bên trong vòng lặp; chỉ trả về `True` sau khi vòng lặp kiểm tra hết mọi ước có thể mà không tìm thấy ước nào.",
            }
        ],
    },
    # --- Chủ đề 4: Chuỗi ---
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
                "level_3": "Trong Python, `'A' != 'a'`. Phương thức `.lower()` chuyển chuỗi hoặc ký tự về chữ thường trước khi đối chiếu.",
                "level_4": "Hãy chuyển chuỗi đầu vào (hoặc từng ký tự đang xét) về dạng chữ thường trước khi đối chiếu với tập nguyên âm.",
            }
        ],
    },
    {
        "slug": "string-palindrome",
        "topic": "Chuỗi",
        "title": "Kiểm tra chuỗi đối xứng",
        "difficulty": "Dễ",
        "description": (
            "Viết hàm `is_palindrome(text)` kiểm tra chuỗi `text` có đọc xuôi và đọc ngược giống nhau không "
            "(bỏ qua khoảng trắng và không phân biệt hoa/thường, ví dụ `'Race car'` -> `True`)."
        ),
        "function_name": "is_palindrome",
        "starter_code": (
            "def is_palindrome(text):\n"
            "    return text == text[::-1]\n"
        ),
        "public_tests": [
            {"args": ["madam"], "expected": True, "note": "Chuỗi đối xứng cơ bản"},
            {"args": ["Race car"], "expected": True, "note": "Bỏ khoảng trắng và hoa/thường"},
            {"args": ["python"], "expected": False, "note": "Không đối xứng"},
        ],
        "hidden_tests": [
            {"args": ["A man a plan a canal Panama"], "expected": True},
            {"args": [""], "expected": True},
            {"args": ["ab"], "expected": False},
        ],
        "reference_solution": (
            "def is_palindrome(text):\n"
            "    cleaned = text.replace(' ', '').lower()\n"
            "    return cleaned == cleaned[::-1]\n"
        ),
        "common_errors": [
            {
                "pattern": "unnormalized_palindrome",
                "level_1": "Với `'madam'` thì đúng, nhưng vì sao `'Race car'` lại bị trả về `False`?",
                "level_2": "Kiểm tra bước tiền xử lý chuỗi `text` trước khi đảo ngược so sánh.",
                "level_3": "Chuỗi đầu vào có thể chứa chữ hoa và dấu cách. Ta có thể chuẩn hóa chuỗi bằng `.lower()` và `.replace(' ', '')` trước khi kiểm tra đối xứng.",
                "level_4": "Hãy tạo một chuỗi đã loại bỏ khoảng trắng và đưa về chữ thường trước khi so sánh nó với phiên bản đảo ngược `[::-1]`.",
            }
        ],
    },
    {
        "slug": "string-word-count",
        "topic": "Chuỗi",
        "title": "Đếm số từ trong câu",
        "difficulty": "Dễ",
        "description": (
            "Viết hàm `count_words(sentence)` đếm số từ trong chuỗi `sentence` "
            "(các từ cách nhau bởi một hoặc nhiều khoảng trắng; chuỗi rỗng hoặc toàn dấu cách trả về `0`)."
        ),
        "function_name": "count_words",
        "starter_code": (
            "def count_words(sentence):\n"
            "    if not sentence:\n"
            "        return 0\n"
            "    return len(sentence.split(' '))\n"
        ),
        "public_tests": [
            {"args": ["hoc lap trinh"], "expected": 3, "note": "3 từ"},
            {"args": ["  hello   world  "], "expected": 2, "note": "Nhiều dấu cách thừa"},
            {"args": ["   "], "expected": 0, "note": "Chỉ có khoảng trắng"},
        ],
        "hidden_tests": [
            {"args": [""], "expected": 0},
            {"args": ["Python"], "expected": 1},
            {"args": ["a  b   c"], "expected": 3},
        ],
        "reference_solution": (
            "def count_words(sentence):\n"
            "    return len(sentence.split())\n"
        ),
        "common_errors": [
            {
                "pattern": "split_with_space_arg",
                "level_1": "Với `'  hello   world  '`, hàm đang đếm ra nhiều hơn 2 từ! Tại sao `.split(' ')` lại sinh ra các chuỗi rỗng?",
                "level_2": "Kiểm tra cách gọi phương thức `.split(' ')` trong lệnh `return`.",
                "level_3": "`s.split(' ')` tách theo TỪNG dấu cách đơn lẻ nên sinh ra chuỗi rỗng `''` khi có nhiều dấu cách liền nhau. Ngược lại, `s.split()` (không truyền tham số) tự gom mọi khoảng trắng và bỏ khoảng trắng đầu/cuối.",
                "level_4": "Hãy gọi phương thức tách từ với cấu hình mặc định (không truyền ký tự tách cố định) để Python tự gom nhiều khoảng trắng liên tiếp.",
            }
        ],
    },
    # --- Chủ đề 5: Danh sách ---
    {
        "slug": "list-filter-positive",
        "topic": "Danh sách",
        "title": "Lọc giữ lại các số dương",
        "difficulty": "Trung bình",
        "description": (
            "Viết hàm `keep_positive(nums)` trả về danh sách mới chỉ gồm các số dương (`> 0`) theo đúng thứ tự ban đầu."
        ),
        "function_name": "keep_positive",
        "starter_code": (
            "def keep_positive(nums):\n"
            "    for x in nums:\n"
            "        if x <= 0:\n"
            "            nums.remove(x)\n"
            "    return nums\n"
        ),
        "public_tests": [
            {"args": [[-1, -2, 3, 0, 5]], "expected": [3, 5], "note": "Hai số âm đứng cạnh nhau"},
            {"args": [[0, -5, -10]], "expected": [], "note": "Không có số dương"},
            {"args": [[4, 8]], "expected": [4, 8], "note": "Giữ nguyên"},
        ],
        "hidden_tests": [
            {"args": [[-1, -1, -1]], "expected": []},
            {"args": [[]], "expected": []},
            {"args": [[1, -2, -3, 4]], "expected": [1, 4]},
        ],
        "reference_solution": (
            "def keep_positive(nums):\n"
            "    result = []\n"
            "    for x in nums:\n"
            "        if x > 0:\n"
            "            result.append(x)\n"
            "    return result\n"
        ),
        "common_errors": [
            {
                "pattern": "mutate_while_iterating",
                "level_1": "Tại sao với `[-1, -2, 3, 0, 5]`, số `-2` bị lọt lưới không bị xóa?",
                "level_2": "Hãy chú ý dòng `nums.remove(x)` đang nằm bên trong vòng lặp `for x in nums:`.",
                "level_3": "Khi xóa phần tử khỏi list ngay lúc đang duyệt `for` trên chính list đó, các phần tử phía sau bị dồn chỉ số lên trước khiến vòng lặp nhảy cóc qua phần tử kế tiếp.",
                "level_4": "Thay vì sửa trực tiếp `nums`, hãy tạo một danh sách mới rỗng và chỉ `.append()` các phần tử `> 0` vào đó rồi trả về.",
            }
        ],
    },
    {
        "slug": "list-second-largest",
        "topic": "Danh sách",
        "title": "Tìm số lớn thứ hai",
        "difficulty": "Trung bình",
        "description": (
            "Viết hàm `second_largest(nums)` trả về giá trị lớn thứ hai (khác giá trị lớn nhất) trong danh sách `nums`. "
            "Nếu danh sách có ít hơn 2 giá trị phân biệt, trả về `None`."
        ),
        "function_name": "second_largest",
        "starter_code": (
            "def second_largest(nums):\n"
            "    if len(nums) < 2:\n"
            "        return None\n"
            "    nums_sorted = sorted(nums)\n"
            "    return nums_sorted[-2]\n"
        ),
        "public_tests": [
            {"args": [[3, 1, 4, 2]], "expected": 3, "note": "Lớn nhất 4, lớn nhì 3"},
            {"args": [[5, 5, 3]], "expected": 3, "note": "Giá trị 5 lặp lại không tính 2 lần"},
            {"args": [[7, 7]], "expected": None, "note": "Chỉ có 1 giá trị phân biệt"},
        ],
        "hidden_tests": [
            {"args": [[10]], "expected": None},
            {"args": [[-5, -1, -3]], "expected": -3},
            {"args": [[1, 2, 2, 2]], "expected": 1},
        ],
        "reference_solution": (
            "def second_largest(nums):\n"
            "    unique_vals = sorted(set(nums))\n"
            "    if len(unique_vals) < 2:\n"
            "        return None\n"
            "    return unique_vals[-2]\n"
        ),
        "common_errors": [
            {
                "pattern": "duplicate_max_not_deduped",
                "level_1": "Với `[5, 5, 3]`, hàm trả về `5` thay vì `3`. Nguyên nhân nào khiến giá trị lớn nhất bị đếm 2 lần?",
                "level_2": "Kiểm tra bước sắp xếp `sorted(nums)` trước khi lấy phần tử `[-2]`.",
                "level_3": "Danh sách đầu vào có thể chứa các giá trị trùng lặp. Cấu trúc `set(...)` giúp lọc chỉ giữ lại các giá trị phân biệt trước khi sắp xếp.",
                "level_4": "Hãy lọc danh sách để chỉ giữ lại các giá trị phân biệt trước khi sắp xếp, rồi kiểm tra số lượng giá trị phân biệt có đủ từ hai trở lên hay không trước khi lấy phần tử lớn nhì.",
            }
        ],
    },
    {
        "slug": "list-remove-duplicates",
        "topic": "Danh sách",
        "title": "Xóa phần tử trùng nhưng giữ thứ tự",
        "difficulty": "Trung bình",
        "description": (
            "Viết hàm `unique_preserve_order(items)` trả về danh sách mới đã bỏ phần tử trùng lặp "
            "nhưng vẫn giữ nguyên thứ tự xuất hiện đầu tiên."
        ),
        "function_name": "unique_preserve_order",
        "starter_code": (
            "def unique_preserve_order(items):\n"
            "    return list(set(items))\n"
        ),
        "public_tests": [
            {"args": [[3, 1, 2, 1, 3]], "expected": [3, 1, 2], "note": "Giữ thứ tự 3 -> 1 -> 2"},
            {"args": [["b", "a", "b", "c"]], "expected": ["b", "a", "c"], "note": "Giữ thứ tự chữ"},
            {"args": [[]], "expected": [], "note": "Danh sách rỗng"},
        ],
        "hidden_tests": [
            {"args": [[10, 20, 10, 30, 20]], "expected": [10, 20, 30]},
            {"args": [[5]], "expected": [5]},
            {"args": [[2, 2, 2]], "expected": [2]},
        ],
        "reference_solution": (
            "def unique_preserve_order(items):\n"
            "    seen = set()\n"
            "    result = []\n"
            "    for item in items:\n"
            "        if item not in seen:\n"
            "            seen.add(item)\n"
            "            result.append(item)\n"
            "    return result\n"
        ),
        "common_errors": [
            {
                "pattern": "set_loses_order",
                "level_1": "Vì sao `list(set(items))` bỏ được phần tử trùng nhưng thứ tự các phần tử lại bị xáo trộn?",
                "level_2": "Kiểm tra việc dùng `set(items)` làm kết quả trả về trực tiếp.",
                "level_3": "`set` trong Python là tập hợp không đảm bảo thứ tự ban đầu. Để giữ thứ tự, ta cần duyệt lần lượt qua `items` và ghi nhớ phần tử đã gặp.",
                "level_4": "Hãy khởi tạo một danh sách kết quả và một tập hợp đánh dấu phần tử đã gặp; khi duyệt tuần tự đầu vào, chỉ bổ sung phần tử vào kết quả và tập đánh dấu nếu nó chưa từng xuất hiện.",
            }
        ],
    },
    # --- Chủ đề 6: Hàm ---
    {
        "slug": "func-gcd",
        "topic": "Hàm",
        "title": "Ước chung lớn nhất (Euclid)",
        "difficulty": "Trung bình",
        "description": (
            "Viết hàm `gcd(a, b)` tìm ước chung lớn nhất của hai số nguyên dương `a, b` bằng thuật toán Euclid."
        ),
        "function_name": "gcd",
        "starter_code": (
            "def gcd(a, b):\n"
            "    while b != 0:\n"
            "        a = b\n"
            "        b = a % b\n"
            "    return a\n"
        ),
        "public_tests": [
            {"args": [12, 18], "expected": 6, "note": "UCLN(12, 18) = 6"},
            {"args": [17, 5], "expected": 1, "note": "Hai số nguyên tố cùng nhau"},
            {"args": [24, 24], "expected": 24, "note": "Hai số bằng nhau"},
        ],
        "hidden_tests": [
            {"args": [100, 25], "expected": 25},
            {"args": [48, 36], "expected": 12},
            {"args": [1, 99], "expected": 1},
        ],
        "reference_solution": (
            "def gcd(a, b):\n"
            "    while b != 0:\n"
            "        a, b = b, a % b\n"
            "    return a\n"
        ),
        "common_errors": [
            {
                "pattern": "sequential_swap_overwrites_a",
                "level_1": "Quan sát Execution Trace ở dòng gán `b = a % b`: lúc này biến `a` có còn giữ giá trị cũ trước đó không?",
                "level_2": "Kiểm tra hai dòng gán tuần tự `a = b` và `b = a % b` trong vòng lặp `while`.",
                "level_3": "Khi viết `a = b` trước rồi mới tính `a % b`, giá trị `a` đã bị ghi đè thành `b`, khiến `a % b` luôn bằng `0` ngay lượt đầu tiên!",
                "level_4": "Hãy dùng gán đồng thời (tuple unpacking) hoặc dùng biến tạm để giữ giá trị `a` cũ trước khi cập nhật `b`.",
            }
        ],
    },
    {
        "slug": "func-fibonacci-nth",
        "topic": "Hàm",
        "title": "Số Fibonacci thứ n",
        "difficulty": "Trung bình",
        "description": (
            "Viết hàm `fibonacci(n)` trả về số Fibonacci thứ `n` (`F(0) = 0, F(1) = 1, F(n) = F(n-1) + F(n-2)` với `n >= 0`)."
        ),
        "function_name": "fibonacci",
        "starter_code": (
            "def fibonacci(n):\n"
            "    if n <= 1:\n"
            "        return n\n"
            "    a, b = 0, 1\n"
            "    for _ in range(2, n):\n"
            "        a, b = b, a + b\n"
            "    return b\n"
        ),
        "public_tests": [
            {"args": [0], "expected": 0, "note": "F(0) = 0"},
            {"args": [6], "expected": 8, "note": "0, 1, 1, 2, 3, 5, 8"},
            {"args": [2], "expected": 1, "note": "F(2) = 1"},
        ],
        "hidden_tests": [
            {"args": [1], "expected": 1},
            {"args": [10], "expected": 55},
            {"args": [7], "expected": 13},
        ],
        "reference_solution": (
            "def fibonacci(n):\n"
            "    if n <= 1:\n"
            "        return n\n"
            "    a, b = 0, 1\n"
            "    for _ in range(2, n + 1):\n"
            "        a, b = b, a + b\n"
            "    return b\n"
        ),
        "common_errors": [
            {
                "pattern": "fib_range_off_by_one",
                "level_1": "Với `n = 6`, hàm trả về `5` (tức `F(5)`) thay vì `8`. Vòng lặp đang chạy thiếu mất mấy bước?",
                "level_2": "Kiểm tra cận trên trong `for _ in range(2, n):`.",
                "level_3": "`range(2, n)` chỉ chạy tới `n - 1`, nên biến `b` mới tính tới `F(n - 1)` chứ chưa chạm tới `F(n)`.",
                "level_4": "Hãy điều chỉnh cận trên của vòng lặp tăng thêm một đơn vị so với hiện tại để vòng lặp thực hiện đủ số bước tính tới phần tử thứ n.",
            }
        ],
    },
    {
        "slug": "func-merge-sorted",
        "topic": "Hàm",
        "title": "Gộp hai danh sách đã sắp xếp",
        "difficulty": "Trung bình",
        "description": (
            "Viết hàm `merge_sorted(a, b)` nhận vào hai danh sách số nguyên đã sắp xếp tăng dần `a` và `b`, "
            "trả về một danh sách mới chứa toàn bộ phần tử theo thứ tự tăng dần."
        ),
        "function_name": "merge_sorted",
        "starter_code": (
            "def merge_sorted(a, b):\n"
            "    i, j = 0, 0\n"
            "    res = []\n"
            "    while i < len(a) and j < len(b):\n"
            "        if a[i] <= b[j]:\n"
            "            res.append(a[i])\n"
            "            i += 1\n"
            "        else:\n"
            "            res.append(b[j])\n"
            "            j += 1\n"
            "    return res\n"
        ),
        "public_tests": [
            {"args": [[1, 3, 5], [2, 4, 6]], "expected": [1, 2, 3, 4, 5, 6], "note": "Gộp xen kẽ"},
            {"args": [[1, 2], [3, 4, 5]], "expected": [1, 2, 3, 4, 5], "note": "Danh sách b dài hơn"},
            {"args": [[], [1, 2]], "expected": [1, 2], "note": "Một danh sách rỗng"},
        ],
        "hidden_tests": [
            {"args": [[1, 5], []], "expected": [1, 5]},
            {"args": [[1, 2, 2], [2, 3]], "expected": [1, 2, 2, 2, 3]},
            {"args": [[], []], "expected": []},
        ],
        "reference_solution": (
            "def merge_sorted(a, b):\n"
            "    i, j = 0, 0\n"
            "    res = []\n"
            "    while i < len(a) and j < len(b):\n"
            "        if a[i] <= b[j]:\n"
            "            res.append(a[i])\n"
            "            i += 1\n"
            "        else:\n"
            "            res.append(b[j])\n"
            "            j += 1\n"
            "    res.extend(a[i:])\n"
            "    res.extend(b[j:])\n"
            "    return res\n"
        ),
        "common_errors": [
            {
                "pattern": "missing_tail_elements",
                "level_1": "Khi một trong hai danh sách cạn trước (ví dụ `[1, 2]` và `[3, 4, 5]`), những phần tử còn dư ở danh sách kia đang đi đâu?",
                "level_2": "Kiểm tra phần code ngay sau khi vòng lặp `while i < len(a) and j < len(b):` kết thúc.",
                "level_3": "Điều kiện `and` làm vòng `while` dừng ngay khi 1 danh sách hết phần tử. Các phần tử còn sót lại ở danh sách kia chưa được nối vào `res`.",
                "level_4": "Sau vòng lặp `while`, hãy nối thêm phần còn lại của `a` từ vị trí `i` và phần còn lại của `b` từ vị trí `j` vào `res`.",
            }
        ],
    },
]

COMPREHENSION_CHECKS: dict[str, dict] = {
    "var-celsius-to-f": {
        "question": "Tại sao `c * 9 / (5 + 32)` cho kết quả sai so với `c * 9 / 5 + 32`?",
        "options": [
            "Dấu ngoặc ép cộng 5 + 32 trước rồi mới chia",
            "Python không hỗ trợ phép chia số thực",
            "Hàm round() chỉ nhận số nguyên",
        ],
        "correct_index": 0,
        "explanation": "Dấu ngoặc `()` có độ ưu tiên cao nhất nên `5 + 32` bị cộng thành `37` trước khi chia.",
    },
    "var-rectangle-area": {
        "question": "Với `width = 3, height = 4`, vì sao `width + height * 2` không ra chu vi đúng?",
        "options": [
            "Biến `width` bị ghi đè thành 0",
            "Phép nhân `*` chạy trước `+`, chỉ nhân đôi `height`",
            "Tuple không lưu được 2 số nguyên",
        ],
        "correct_index": 1,
        "explanation": "Cần `(width + height) * 2` để cộng hai cạnh trước khi nhân đôi.",
    },
    "var-swap-digits": {
        "question": "Để lấy chữ số hàng đơn vị của số nguyên dương `n = 405`, biểu thức nào đúng?",
        "options": ["n // 10", "n // 100", "n % 10"],
        "correct_index": 2,
        "explanation": "`405 % 10` trả về phần dư `5`, chính là chữ số hàng đơn vị.",
    },
    "branch-leap-year": {
        "question": "Vì sao phải kiểm tra `year % 400 == 0` và `year % 100 == 0` trước `year % 4 == 0`?",
        "options": [
            "Vì toán tử `% 4` chạy chậm hơn `% 400`",
            "Vì mọi năm chia hết cho 100 hay 400 đều chia hết cho 4, nếu xét `% 4` trước sẽ bị nuốt nhánh",
            "Vì Python cấm dùng `elif` với số lớn",
        ],
        "correct_index": 1,
        "explanation": "Năm `1900` chia hết cho 4 nhưng lại chia hết cho 100 (không chia hết 400) nên không nhuận.",
    },
    "branch-grade-letter": {
        "question": "Nếu đặt `if score >= 4.0: return 'D'` lên đầu chuỗi `if/elif`, đầu vào `score = 9.0` trả về gì?",
        "options": ["'A' vì 9.0 >= 8.5", "'F'", "'D' vì 9.0 >= 4.0 đúng ngay nhánh đầu"],
        "correct_index": 2,
        "explanation": "Chuỗi `if/elif` dừng ngay ở điều kiện ĐẦU TIÊN đúng, nên phải xếp ngưỡng cao xuống thấp.",
    },
    "branch-triangle-valid": {
        "question": "Vì sao không thể dùng `or` giữa 3 bất đẳng thức tam giác?",
        "options": [
            "`or` chỉ cần 1 bất đẳng thức đúng là trả về True, trong khi tam giác cần cả 3 đều đúng",
            "`or` chỉ dùng được cho kiểu chuỗi",
            "Python không hỗ trợ 3 biểu thức `and` liền nhau",
        ],
        "correct_index": 0,
        "explanation": "Với `(1, 2, 3)`, `1 + 3 > 2` đúng nhưng `1 + 2 > 3` sai — phải dùng `and`.",
    },
    "loop-sum-even": {
        "question": "Nếu đổi `range(1, n + 1)` về lại `range(1, n)` với `n = 6`, kết quả bị thiếu giá trị nào?",
        "options": ["Thiếu số 6 (lệch 6 đơn vị)", "Thiếu số 2 (lệch 2 đơn vị)", "Không lệch"],
        "correct_index": 0,
        "explanation": "`range(1, 6)` chỉ duyệt từ 1 đến 5 nên bỏ sót số chẵn `6`.",
    },
    "loop-factorial": {
        "question": "Vì sao biến tích lũy `result` của phép tính giai thừa phải khởi tạo bằng `1` thay vì `0`?",
        "options": [
            "0! bằng 0",
            "Mọi số nhân với 0 đều bằng 0, còn 1 là phần tử đơn vị của phép nhân",
            "Python không cho nhân với biến bằng 0",
        ],
        "correct_index": 1,
        "explanation": "Khởi tạo `result = 1` giúp giữ nguyên tích sau từng bước nhân và đúng luôn cho `0! = 1`.",
    },
    "loop-is-prime": {
        "question": "Đặt `else: return True` bên trong vòng `for` của `is_prime(9)` gây lỗi gì?",
        "options": [
            "Gây vòng lặp vô tận",
            "Luôn trả về False với mọi số",
            "Thoát sớm trả về True ngay khi 9 không chia hết cho 2, bỏ qua kiểm tra 3",
        ],
        "correct_index": 2,
        "explanation": "Chỉ kết luận là số nguyên tố SAU KHI kiểm tra hết toàn bộ ước có thể.",
    },
    "string-count-vowels": {
        "question": "Vì sao cần gọi `.lower()` khi đếm nguyên âm trong chuỗi `'AEIOU'`?",
        "options": [
            "`.lower()` tự động xóa khoảng trắng",
            "Python phân biệt chữ hoa và thường (`'A' not in 'aeiou'`)",
            "Chuỗi chữ hoa không dùng được vòng `for`",
        ],
        "correct_index": 1,
        "explanation": "`'A'` khác `'a'` trong Python nên cần chuẩn hóa về chữ thường trước khi đối chiếu.",
    },
    "string-palindrome": {
        "question": "Với chuỗi `'Race car'`, hai bước tiền xử lý nào giúp `cleaned == cleaned[::-1]` trả về True?",
        "options": [
            "Xóa khoảng trắng và đưa về chữ thường",
            "Chỉ cần cắt bỏ chữ cái đầu tiên",
            "Đổi chuỗi thành danh sách số",
        ],
        "correct_index": 0,
        "explanation": "`'Race car'` sau khi bỏ khoảng trắng và `.lower()` trở thành `'racecar'`.",
    },
    "string-word-count": {
        "question": "Khác biệt chính giữa `sentence.split(' ')` và `sentence.split()` khi có nhiều dấu cách liên tiếp là gì?",
        "options": [
            "`split(' ')` nhanh hơn và luôn đúng",
            "Cả hai cho kết quả giống hệt nhau",
            "`split()` tự gom nhiều khoảng trắng và bỏ khoảng trắng đầu/cuối, còn `split(' ')` tạo ra chuỗi rỗng `''`",
        ],
        "correct_index": 2,
        "explanation": "`.split()` không đối số tách theo cụm whitespace bất kỳ.",
    },
    "list-filter-positive": {
        "question": "Chuyện gì xảy ra khi gọi `nums.remove(x)` ngay trong vòng `for x in nums:` trên `[-1, -2, 3]`?",
        "options": [
            "Python báo lỗi SyntaxError",
            "Khi xóa `-1`, phần tử `-2` dồn lên chỉ số 0 nên vòng lặp nhảy cóc sang `3`, bỏ sót `-2`",
            "Danh sách tự động sắp xếp tăng dần",
        ],
        "correct_index": 1,
        "explanation": "Không nên vừa duyệt vừa xóa trực tiếp trên cùng một list; hãy tạo list kết quả mới.",
    },
    "list-second-largest": {
        "question": "Với đầu vào `[5, 5, 3]`, vì sao dùng `set(nums)` trước khi `sorted(...)` giải quyết được bài toán?",
        "options": [
            "`set` tự động nhân đôi số phần tử",
            "`sorted()` không sắp xếp được list có số trùng",
            "`set` loại bỏ giá trị 5 bị lặp để `[-2]` lấy đúng số lớn nhì phân biệt là 3",
        ],
        "correct_index": 2,
        "explanation": "`sorted(set([5, 5, 3]))` cho `[3, 5]`, phần tử `[-2]` là `3`.",
    },
    "list-remove-duplicates": {
        "question": "Vì sao `list(set(items))` không đạt yêu cầu của bài `unique_preserve_order`?",
        "options": [
            "`set` không xóa được phần tử trùng",
            "`set` không giữ thứ tự xuất hiện ban đầu của phần tử",
            "`list(set(...))` luôn trả về rỗng",
        ],
        "correct_index": 1,
        "explanation": "Cần duyệt tuần tự kết hợp `seen = set()` và `result = []` để giữ thứ tự đầu tiên.",
    },
    "func-gcd": {
        "question": "Khi viết tuần tự `a = b` rồi `b = a % b`, lỗi logic nằm ở đâu?",
        "options": [
            "Toán tử `%` không chạy trong vòng `while`",
            "Vòng `while` chạy ngược dấu",
            "Giá trị cũ của `a` bị ghi đè thành `b` trước khi tính `a % b` nên `b` lập tức thành 0",
        ],
        "correct_index": 2,
        "explanation": "Tuple unpacking `a, b = b, a % b` tính cả vế phải trước rồi mới gán đồng thời.",
    },
    "func-fibonacci-nth": {
        "question": "Với `n = 6`, vì sao `for _ in range(2, n):` chỉ tính tới `F(5) = 5` thay vì `F(6) = 8`?",
        "options": [
            "Giá trị khởi tạo `a, b = 0, 1` bị ngược",
            "`range(2, 6)` chỉ chạy 4 lần (2, 3, 4, 5), thiếu bước thứ 6",
            "Hàm thiếu `return b`",
        ],
        "correct_index": 1,
        "explanation": "Cần `range(2, n + 1)` để lặp đủ tới chỉ số `n`.",
    },
    "func-merge-sorted": {
        "question": "Sau khi vòng `while i < len(a) and j < len(b):` dừng, vì sao phải nối thêm `a[i:]` và `b[j:]`?",
        "options": [
            "Vòng `while` dừng ngay khi 1 trong 2 danh sách cạn, danh sách còn lại vẫn còn phần tử lớn hơn chưa được đưa vào `res`",
            "Để đảo ngược danh sách kết quả",
            "Để xóa các phần tử trùng nhau",
        ],
        "correct_index": 0,
        "explanation": "Một danh sách có thể dài hơn danh sách kia, nên phần đuôi còn lại đã sắp xếp sẵn cần được nối vào `res`.",
    },
}

