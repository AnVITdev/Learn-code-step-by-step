"""18 standardized introductory Python exercises across 6 topics for StepWise MVP."""

SEED_PROBLEMS: list[dict] = [
    # --- Chủ đề 1: Biến & Biểu thức ---
    {
        "slug": "var-time-to-seconds",
        "topic": "Biến & Biểu thức",
        "title": "Đổi giờ, phút, giây sang tổng số giây",
        "difficulty": "Dễ",
        "description": (
            "Viết hàm `time_to_seconds(gio, phut, giay)` quy đổi một khoảng thời gian cho trước "
            "tính bằng giờ, phút và giây ra tổng số giây tương ứng (1 giờ = 3600 giây, 1 phút = 60 giây)."
        ),
        "function_name": "time_to_seconds",
        "starter_code": (
            "def time_to_seconds(gio, phut, giay):\n"
            "    # Sửa lỗi quy đổi giờ và phút sang giây\n"
            "    tong = gio * 60 + phut * 60 + giay\n"
            "    return tong\n"
        ),
        "public_tests": [
            {"args": [1, 30, 45], "expected": 5445, "note": "1 giờ 30 phút 45 giây"},
            {"args": [0, 0, 0], "expected": 0, "note": "Không có thời gian"},
            {"args": [2, 0, 15], "expected": 7215, "note": "2 giờ 15 giây"},
        ],
        "hidden_tests": [
            {"args": [0, 59, 59], "expected": 3599},
            {"args": [10, 0, 0], "expected": 36000},
            {"args": [0, 1, 0], "expected": 60},
        ],
        "reference_solution": (
            "def time_to_seconds(gio, phut, giay):\n"
            "    tong = gio * 3600 + phut * 60 + giay\n"
            "    return tong\n"
        ),
        "common_errors": [
            {
                "pattern": "wrong_conversion_factor",
                "level_1": "Kết quả hiện tại nhỏ hơn nhiều so với thực tế khi `gio > 0`. Vì sao số giờ chưa được quy đổi đúng sang giây?",
                "level_2": "Hãy kiểm tra hệ số nhân với biến `gio` trong biểu thức tính `tong`.",
                "level_3": "1 giờ có 60 phút và mỗi phút có 60 giây, nên 1 giờ tương ứng `60 * 60 = 3600` giây.",
                "level_4": "Đổi `gio * 60` thành `gio * 3600` trong công thức tính `tong`.",
            }
        ],
    },
    {
        "slug": "var-chia-keo",
        "topic": "Biến & Biểu thức",
        "title": "Chia lấy nguyên và dư trong phân phối đồ vật",
        "difficulty": "Trung bình",
        "description": (
            "Viết hàm `chia_keo(n, k)` nhận vào tổng số lượng kẹo `n` cần phân phối đều cho `k` bạn. "
            "Trả về tuple `(so_keo_moi_ban, so_keo_du)` gồm số kẹo mỗi bạn nhận được và số kẹo còn dư."
        ),
        "function_name": "chia_keo",
        "starter_code": (
            "def chia_keo(n, k):\n"
            "    # Sửa lỗi phép chia để lấy phần nguyên và phần dư\n"
            "    so_keo_moi_ban = n / k\n"
            "    so_keo_du = n % k\n"
            "    return so_keo_moi_ban, so_keo_du\n"
        ),
        "public_tests": [
            {"args": [10, 3], "expected": [3, 1], "note": "10 kẹo chia 3 bạn"},
            {"args": [12, 3], "expected": [4, 0], "note": "Chia hết không dư"},
            {"args": [0, 4], "expected": [0, 0], "note": "Không có kẹo"},
        ],
        "hidden_tests": [
            {"args": [7, 7], "expected": [1, 0]},
            {"args": [5, 10], "expected": [0, 5]},
            {"args": [100, 7], "expected": [14, 2]},
        ],
        "reference_solution": (
            "def chia_keo(n, k):\n"
            "    so_keo_moi_ban = n // k\n"
            "    so_keo_du = n % k\n"
            "    return so_keo_moi_ban, so_keo_du\n"
        ),
        "common_errors": [
            {
                "pattern": "float_division_instead_of_floor",
                "level_1": "Kết quả `so_keo_moi_ban` đang là số thực thay vì số nguyên. Vì sao phép chia không trả về phần nguyên?",
                "level_2": "Hãy kiểm tra toán tử chia ở dòng tính `so_keo_moi_ban`.",
                "level_3": "Trong Python, toán tử `/` luôn trả về `float`, còn toán tử `//` trả về thương nguyên.",
                "level_4": "Thay phép chia lấy số thực ở biến `so_keo_moi_ban` bằng phép chia lấy phần nguyên của số kẹo cho số bạn.",            }
        ],
    },
    {
        "slug": "var-doi-tien-va-tinh-phi",
        "topic": "Biến & Biểu thức",
        "title": "Quy đổi tiền tệ, tính phí giao dịch và thuế VAT",
        "difficulty": "Khó",
        "description": (
            "Viết hàm `doi_tien_va_tinh_phi(so_tien_vnd, ty_gia, phi_co_dinh, phan_tram_phi, phi_toi_thieu=0, vat=0.1)` "
            "quy đổi tiền từ VND sang USD theo tỷ giá cố định. Tổng phí giao dịch gồm: phí phần trăm tính trên số tiền "
            "giao dịch (nhưng không được thấp hơn `phi_toi_thieu`) cộng với phí cố định, sau đó cộng thêm thuế VAT tính "
            "trên toàn bộ khoản phí đó (mặc định 10%). Số tiền thực nhận (VND) = số tiền giao dịch - tổng phí; nếu kết quả "
            "âm thì xem như bằng 0. Hàm trả về bộ `(so_usd, round(tong_phi))` với `so_usd` làm tròn 2 chữ số thập phân."
        ),
        "function_name": "doi_tien_va_tinh_phi",
        "starter_code": (
            "def doi_tien_va_tinh_phi(so_tien_vnd, ty_gia, phi_co_dinh, phan_tram_phi, phi_toi_thieu=0, vat=0.1):\n"
            "    phi_phan_tram = max(so_tien_vnd * phan_tram_phi, phi_toi_thieu)\n"
            "    # Sửa lỗi tính tổng phí có VAT và chặn dưới tiền ròng\n"
            "    tong_phi = phi_phan_tram + phi_co_dinh * (1 + vat)\n"
            "    tien_rong = so_tien_vnd - tong_phi\n"
            "    so_usd = round(tien_rong / ty_gia, 2)\n"
            "    return so_usd, round(tong_phi)\n"
        ),
        "public_tests": [
            {"args": [5000000, 25000, 10000, 0.01], "expected": [197.36, 66000], "note": "Giao dịch cơ bản"},
            {"args": [12000000, 24500, 20000, 0.015], "expected": [480.82, 220000], "note": "Tỷ giá khác"},
            {"args": [1000000, 25000, 5000, 0.0, 0, 0.0], "expected": [39.8, 5000], "note": "Không VAT, không phí %"},
        ],
        "hidden_tests": [
            {"args": [2000000, 25000, 10000, 0.001, 20000], "expected": [78.68, 33000]},
            {"args": [10000, 25000, 10000, 0.01, 5000], "expected": [0.0, 16500]},
            {"args": [250000000, 25400, 50000, 0.002, 100000, 0.08], "expected": [9819.13, 594000]},
        ],
        "reference_solution": (
            "def doi_tien_va_tinh_phi(so_tien_vnd, ty_gia, phi_co_dinh, phan_tram_phi, phi_toi_thieu=0, vat=0.1):\n"
            "    phi_phan_tram = max(so_tien_vnd * phan_tram_phi, phi_toi_thieu)\n"
            "    tong_phi = (phi_phan_tram + phi_co_dinh) * (1 + vat)\n"
            "    tien_rong = max(0, so_tien_vnd - tong_phi)\n"
            "    so_usd = round(tien_rong / ty_gia, 2)\n"
            "    return so_usd, round(tong_phi)\n"
        ),
        "common_errors": [
            {
                "pattern": "vat_precedence_and_negative_net",
                "level_1": "Tổng phí đang chưa tính đủ VAT và tiền ròng có thể bị âm khi phí lớn hơn số tiền giao dịch.",
                "level_2": "Hãy kiểm tra dấu ngoặc ở biểu thức `tong_phi` và điều kiện không âm của `tien_rong`.",
                "level_3": "Thuế VAT tính trên toàn bộ khoản phí `(phi_phan_tram + phi_co_dinh)`. Dùng `max(0, ...)` để chặn dưới tiền ròng.",
                 "level_4": "Cộng cả phí phần trăm và phí cố định rồi mới nhân hệ số VAT, đồng thời chặn không cho tiền ròng nhỏ hơn 0.",}
        ],
    },
    # --- Chủ đề 2: Luồng điều khiển ---
    {
        "slug": "ctrl-kiem-tra-so",
        "topic": "Luồng điều khiển",
        "title": "Kiểm tra tính chất số nguyên",
        "difficulty": "Dễ",
        "description": (
            "Viết hàm `kiem_tra_so(n)` kiểm tra số `n`: nếu chia hết cho 2 và 5 trả về `'Chẵn và chia hết cho 5'`, "
            "chia hết cho 2 trả về `'Chẵn'`, chia hết cho 5 trả về `'Chia hết cho 5'`, ngược lại trả về `'Lẻ'`."
        ),
        "function_name": "kiem_tra_so",
        "starter_code": (
            "def kiem_tra_so(n):\n"
            "    # Sửa lỗi thứ tự điều kiện if/elif\n"
            "    if n % 2 == 0:\n"
            "        return \"Chẵn\"\n"
            "    elif n % 5 == 0:\n"
            "        return \"Chia hết cho 5\"\n"
            "    elif n % 2 == 0 and n % 5 == 0:\n"
            "        return \"Chẵn và chia hết cho 5\"\n"
            "    else:\n"
            "        return \"Lẻ\"\n"
        ),
        "public_tests": [
            {"args": [10], "expected": "Chẵn và chia hết cho 5", "note": "Chia hết cho cả 2 và 5"},
            {"args": [4], "expected": "Chẵn", "note": "Chỉ chia hết cho 2"},
            {"args": [15], "expected": "Chia hết cho 5", "note": "Chỉ chia hết cho 5"},
        ],
        "hidden_tests": [
            {"args": [7], "expected": "Lẻ"},
            {"args": [0], "expected": "Chẵn và chia hết cho 5"},
            {"args": [-5], "expected": "Chia hết cho 5"},
        ],
        "reference_solution": (
            "def kiem_tra_so(n):\n"
            "    if n % 2 == 0 and n % 5 == 0:\n"
            "        return \"Chẵn và chia hết cho 5\"\n"
            "    elif n % 2 == 0:\n"
            "        return \"Chẵn\"\n"
            "    elif n % 5 == 0:\n"
            "        return \"Chia hết cho 5\"\n"
            "    else:\n"
            "        return \"Lẻ\"\n"
        ),
        "common_errors": [
            {
                "pattern": "branch_ordering",
                "level_1": "Với `n = 10` hoặc `n = 0`, hàm đang trả về `'Chẵn'` thay vì `'Chẵn và chia hết cho 5'`.",
                "level_2": "Hãy kiểm tra thứ tự các nhánh `if` và `elif` trong hàm.",
                "level_3": "Điều kiện hẹp nhất (`n % 2 == 0 and n % 5 == 0`) phải được kiểm tra đầu tiên trước các điều kiện đơn lẻ.",
                "level_4": "Đưa trường hợp chia hết cho cả 2 và 5 lên kiểm tra đầu tiên trước khi xét riêng từng điều kiện chia hết cho 2 hoặc 5.",     }   ],
    },
    {
        "slug": "ctrl-tinh-tien-dien",
        "topic": "Luồng điều khiển",
        "title": "Tính tiền điện theo bậc thang",
        "difficulty": "Trung bình",
        "description": (
            "Viết hàm `tinh_tien_dien(kw)` tính tiền điện sinh hoạt theo bậc: 50 kWh đầu giá 1.700đ; "
            "51-100 kWh giá 2.000đ; trên 100 kWh giá 2.500đ. Nếu `kw <= 0` trả về `0`."
        ),
        "function_name": "tinh_tien_dien",
        "starter_code": (
            "def tinh_tien_dien(kw):\n"
            "    if kw <= 0:\n"
            "        return 0\n"
            "    if kw <= 50:\n"
            "        return kw * 1700\n"
            "    elif kw <= 100:\n"
            "        return kw * 2000\n"
            "    else:\n"
            "        return kw * 2500\n"
        ),
        "public_tests": [
            {"args": [40], "expected": 68000, "note": "Bậc 1"},
            {"args": [80], "expected": 145000, "note": "Bậc 2"},
            {"args": [120], "expected": 235000, "note": "Bậc 3"},
        ],
        "hidden_tests": [
            {"args": [0], "expected": 0},
            {"args": [50], "expected": 85000},
            {"args": [101], "expected": 187500},
        ],
        "reference_solution": (
            "def tinh_tien_dien(kw):\n"
            "    if kw <= 0:\n"
            "        return 0\n"
            "    if kw <= 50:\n"
            "        return kw * 1700\n"
            "    elif kw <= 100:\n"
            "        return 50 * 1700 + (kw - 50) * 2000\n"
            "    else:\n"
            "        return 50 * 1700 + 50 * 2000 + (kw - 100) * 2500\n"
        ),
        "common_errors": [
            {
                "pattern": "flat_tier_calculation",
                "level_1": "Với `kw = 80`, tiền điện đang bị tính quá cao so với bậc thang lũy tiến.",
                "level_2": "Mỗi bậc giá chỉ áp dụng cho số kWh nằm trong bậc đó, không áp dụng cho toàn bộ `kw`.",
                "level_3": "Từ 51 đến 100 kWh: 50 kWh đầu tính giá 1700, phần dư `(kw - 50)` tính giá 2000.",
                "level_4": "Tính tiền theo từng bậc lũy tiến rồi cộng dồn thay vì gộp sai công thức.",              }
        ],
    },
    {
        "slug": "ctrl-phan-tich-so-nguyen-to",
        "topic": "Luồng điều khiển",
        "title": "Phân tích số nguyên tố trong đoạn [a, b]",
        "difficulty": "Khó",
        "description": (
            "Viết hàm `phan_tich_so_nguyen_to(a, b)` cho đoạn `[a, b]` (nếu `a > b` thì hoán đổi hai đầu mút). "
            "Tìm tất cả số nguyên tố trong đoạn và trả về bộ giá trị `(danh_sach_snt, tong_snt, cac_cap_sinh_doi, khoang_cach_lon_nhat)`. "
            "Cặp sinh đôi là hai số nguyên tố liên tiếp trong danh sách hơn kém nhau đúng 2 đơn vị, ví dụ `(11, 13)`. "
            "Khoảng cách lớn nhất là hiệu lớn nhất giữa hai số nguyên tố liên tiếp trong danh sách (bằng `0` nếu có ít hơn 2 số nguyên tố)."
        ),
        "function_name": "phan_tich_so_nguyen_to",
        "starter_code": (
            "def phan_tich_so_nguyen_to(a, b):\n"
            "    if a > b:\n"
            "        a, b = b, a\n"
            "    ds_nguyen_to = []\n"
            "    for num in range(max(2, a), b + 1):\n"
            "        la_snt = True\n"
            "        for i in range(2, int(num ** 0.5)):\n"
            "            if num % i == 0:\n"
            "                la_snt = False\n"
            "                break\n"
            "        if la_snt:\n"
            "            ds_nguyen_to.append(num)\n"
            "    cap_sinh_doi = []\n"
            "    khoang_cach_max = 0\n"
            "    for i in range(1, len(ds_nguyen_to)):\n"
            "        kc = ds_nguyen_to[i] - ds_nguyen_to[i - 1]\n"
            "        if kc == 2:\n"
            "            cap_sinh_doi.append((ds_nguyen_to[i - 1], ds_nguyen_to[i]))\n"
            "        if kc > khoang_cach_max:\n"
            "            khoang_cach_max = kc\n"
            "    return ds_nguyen_to, sum(ds_nguyen_to), cap_sinh_doi, khoang_cach_max\n"
        ),
        "public_tests": [
            {"args": [1, 10], "expected": [[2, 3, 5, 7], 17, [[3, 5], [5, 7]], 2], "note": "Đoạn [1, 10]"},
            {"args": [10, 20], "expected": [[11, 13, 17, 19], 60, [[11, 13], [17, 19]], 4], "note": "Đoạn [10, 20]"},
            {"args": [24, 28], "expected": [[], 0, [], 0], "note": "Không có số nguyên tố"},
        ],
        "hidden_tests": [
            {"args": [30, 1], "expected": [[2, 3, 5, 7, 11, 13, 17, 19, 23, 29], 129, [[3, 5], [5, 7], [11, 13], [17, 19]], 6]},
            {"args": [100, 160], "expected": [[101, 103, 107, 109, 113, 127, 131, 137, 139, 149, 151, 157], 1524, [[101, 103], [107, 109], [137, 139], [149, 151]], 14]},
            {"args": [2, 2], "expected": [[2], 2, [], 0]},
        ],
        "reference_solution": (
            "def phan_tich_so_nguyen_to(a, b):\n"
            "    if a > b:\n"
            "        a, b = b, a\n"
            "    ds_nguyen_to = []\n"
            "    for num in range(max(2, a), b + 1):\n"
            "        la_snt = True\n"
            "        for i in range(2, int(num ** 0.5) + 1):\n"
            "            if num % i == 0:\n"
            "                la_snt = False\n"
            "                break\n"
            "        if la_snt:\n"
            "            ds_nguyen_to.append(num)\n"
            "    cap_sinh_doi = []\n"
            "    khoang_cach_max = 0\n"
            "    for i in range(1, len(ds_nguyen_to)):\n"
            "        kc = ds_nguyen_to[i] - ds_nguyen_to[i - 1]\n"
            "        if kc == 2:\n"
            "            cap_sinh_doi.append((ds_nguyen_to[i - 1], ds_nguyen_to[i]))\n"
            "        if kc > khoang_cach_max:\n"
            "            khoang_cach_max = kc\n"
            "    return ds_nguyen_to, sum(ds_nguyen_to), cap_sinh_doi, khoang_cach_max\n"
        ),
        "common_errors": [
            {
                "pattern": "off_by_one_sqrt_bound",
                "level_1": "Một số hợp số chính phương (như 4, 9, 25) đang bị nhận nhầm là số nguyên tố.",
                "level_2": "Hãy kiểm tra cận trên của vòng lặp `for i in range(...)` khi kiểm tra tính nguyên tố.",
                "level_3": "Hàm `range(start, stop)` không bao gồm `stop`, nên phải cộng thêm 1 vào `int(num ** 0.5)`.",
                "level_4": "Sửa `range(2, int(num ** 0.5))` thành `range(2, int(num ** 0.5) + 1)`.",
            }
        ],
    },
    # --- Chủ đề 3: Hàm ---
    {
        "slug": "func-tinh-giai-thua",
        "topic": "Hàm",
        "title": "Tính giai thừa của số nguyên không âm",
        "difficulty": "Dễ",
        "description": (
            "Viết hàm `tinh_giai_thua(n)` tính `n!`. Nếu `n = 0` hoặc `1` trả về `1`. "
            "Nếu `n < 0` trả về `'No'`."
        ),
        "function_name": "tinh_giai_thua",
        "starter_code": (
            "def tinh_giai_thua(n):\n"
            "    if n < 0:\n"
            "        return 'No'\n"
            "    kq = 1\n"
            "    for i in range(1, n):\n"
            "        kq *= i\n"
            "    return kq\n"
        ),
        "public_tests": [
            {"args": [5], "expected": 120, "note": "5! = 120"},
            {"args": [0], "expected": 1, "note": "0! = 1"},
            {"args": [-3], "expected": "No", "note": "Số âm"},
        ],
        "hidden_tests": [
            {"args": [1], "expected": 1},
            {"args": [10], "expected": 3628800},
            {"args": [20], "expected": 2432902008176640000},
        ],
        "reference_solution": (
            "def tinh_giai_thua(n):\n"
            "    if n < 0:\n"
            "        return 'No'\n"
            "    kq = 1\n"
            "    for i in range(1, n + 1):\n"
            "        kq *= i\n"
            "    return kq\n"
        ),
       "common_errors": [
            {
                "pattern": "off_by_one_range",
                "level_1": "Kết quả giai thừa hiện tại đang là `(n-1)!` thay vì `n!`.",
                "level_2": "Hãy kiểm tra giá trị kết thúc của khoảng lặp trong vòng `for`.",
                "level_3": "Khoảng lặp hiện tại đang dừng trước `n` nên thiếu thừa số cuối cùng.",
                "level_4": "Mở rộng cận trên của khoảng lặp thêm 1 đơn vị để vòng lặp nhân đủ tới giá trị mục tiêu.",            }
        ],
    },
    {
        "slug": "func-fibonacci",
        "topic": "Hàm",
        "title": "Tìm số Fibonacci bằng thuật toán đệ quy",
        "difficulty": "Trung bình",
        "description": (
            "Viết hàm `fibonacci(n)` tính số Fibonacci thứ `n` bằng thuật toán đệ quy "
            "(`F(0)=0, F(1)=1, F(n)=F(n-1)+F(n-2)`). Nếu `n < 0` trả về `None`."
        ),
        "function_name": "fibonacci",
        "starter_code": (
            "def fibonacci(n):\n"
            "    if n < 0:\n"
            "        return None\n"
            "    if n == 0:\n"
            "        return 0\n"
            "    # Thiếu điều kiện dừng cho n == 1\n"
            "    return fibonacci(n - 1) + fibonacci(n - 2)\n"
        ),
        "public_tests": [
            {"args": [6], "expected": 8, "note": "F(6) = 8"},
            {"args": [0], "expected": 0, "note": "F(0) = 0"},
            {"args": [10], "expected": 55, "note": "F(10) = 55"},
        ],
        "hidden_tests": [
            {"args": [1], "expected": 1},
            {"args": [15], "expected": 610},
            {"args": [-1], "expected": None},
        ],
        "reference_solution": (
            "def fibonacci(n):\n"
            "    if n < 0:\n"
            "        return None\n"
            "    if n == 0:\n"
            "        return 0\n"
            "    if n == 1:\n"
            "        return 1\n"
            "    return fibonacci(n - 1) + fibonacci(n - 2)\n"
        ),
        "common_errors": [
            {
                "pattern": "missing_base_case",
                "level_1": "Khi `n = 1`, hàm gọi `fibonacci(0) + fibonacci(-1)` gây lỗi cộng với `None`.",
                "level_2": "Hàm đệ quy Fibonacci cần hai trường hợp cơ sở: `n == 0` và `n == 1`.",
                "level_3": "Thêm kiểm tra `if n == 1: return 1` trước lời gọi đệ quy.",
                "level_4": "Bổ sung đầy đủ trường hợp cơ sở cho các giá trị đầu nhỏ trước khi tính tổng các bước tiếp theo.",            }
        ],
    },
    {
        "slug": "func-tinh-diem-trung-binh",
        "topic": "Hàm",
        "title": "Tính điểm trung bình có trọng số, kiểm tra hợp lệ và xếp loại",
        "difficulty": "Khó",
        "description": (
            "Viết hàm `tinh_diem_trung_binh(*args, lam_tron=2, **kwargs)`. Mỗi điểm trong `*args` có trọng số mặc định là 1; "
            "mỗi môn trong `**kwargs` có dạng `ten_mon=(diem, trong_so)`. Hai nhóm này được gộp chung khi tính điểm trung bình có trọng số. "
            "Chỉ tính điểm hợp lệ (`0 <= điểm <= 10`) và trọng số hợp lệ (`trọng số > 0`); dữ liệu không hợp lệ bị bỏ qua. "
            "Điểm trung bình được làm tròn theo `lam_tron` chữ số. Xếp loại dựa trên điểm đã làm tròn: `>= 9` 'Xuất sắc', `>= 8` 'Giỏi', `>= 6.5` 'Khá', `>= 5` 'Trung bình', còn lại 'Yếu'. "
            "Trả về bộ `(điểm trung bình, xếp loại)`; nếu không có dữ liệu hợp lệ nào thì trả về `(0.0, 'Không có dữ liệu')`."
        ),
        "function_name": "tinh_diem_trung_binh",
        "starter_code": (
            "def tinh_diem_trung_binh(*args, lam_tron=2, **kwargs):\n"
            "    def xep_loai(d):\n"
            "        if d >= 9:\n"
            "            return \"Xuất sắc\"\n"
            "        elif d >= 8:\n"
            "            return \"Giỏi\"\n"
            "        elif d >= 6.5:\n"
            "            return \"Khá\"\n"
            "        elif d >= 5:\n"
            "            return \"Trung bình\"\n"
            "        return \"Yếu\"\n"
            "    tong_diem = 0.0\n"
            "    tong_trong_so = 0.0\n"
            "    # Sửa lỗi: dữ liệu không hợp lệ chưa được lọc và chưa chặn chia cho 0\n"
            "    for diem in args:\n"
            "        tong_diem += diem\n"
            "        tong_trong_so += 1\n"
            "    for diem, trong_so in kwargs.values():\n"
            "        tong_diem += diem * trong_so\n"
            "        tong_trong_so += trong_so\n"
            "    diem_tb = round(tong_diem / tong_trong_so, lam_tron)\n"
            "    return diem_tb, xep_loai(diem_tb)\n"
        ),
        "public_tests": [
            {"args": [8.0, 7.5, 9.0], "expected": [8.17, "Giỏi"], "note": "Chỉ có *args"},
            {"args": [], "kwargs": {"toan": [9.0, 2], "van": [7.0, 1], "anh": [8.0, 1]}, "expected": [8.25, "Giỏi"], "note": "Chỉ có **kwargs"},
            {"args": [5.0, 6.0], "kwargs": {"toan": [9.0, 2]}, "expected": [7.25, "Khá"], "note": "Kết hợp *args và **kwargs"},
        ],
        "hidden_tests": [
            {"args": [11, -1, 4.0], "kwargs": {"tin": [12, 3], "ly": [3.5, 2]}, "expected": [3.67, "Yếu"]},
            {"args": [], "kwargs": {"toan": [8.0, 0], "van": [7.0, 0]}, "expected": [0.0, "Không có dữ liệu"]},
            {"args": [9.5, 10.0], "kwargs": {"lam_tron": 1, "ly": [9.0, 2]}, "expected": [9.4, "Xuất sắc"]},
        ],
        "reference_solution": (
            "def tinh_diem_trung_binh(*args, lam_tron=2, **kwargs):\n"
            "    def xep_loai(d):\n"
            "        if d >= 9:\n"
            "            return \"Xuất sắc\"\n"
            "        elif d >= 8:\n"
            "            return \"Giỏi\"\n"
            "        elif d >= 6.5:\n"
            "            return \"Khá\"\n"
            "        elif d >= 5:\n"
            "            return \"Trung bình\"\n"
            "        return \"Yếu\"\n"
            "    tong_diem = 0.0\n"
            "    tong_trong_so = 0.0\n"
            "    for diem in args:\n"
            "        if 0 <= diem <= 10:\n"
            "            tong_diem += diem\n"
            "            tong_trong_so += 1\n"
            "    for diem, trong_so in kwargs.values():\n"
            "        if 0 <= diem <= 10 and trong_so > 0:\n"
            "            tong_diem += diem * trong_so\n"
            "            tong_trong_so += trong_so\n"
            "    if tong_trong_so == 0:\n"
            "        return 0.0, \"Không có dữ liệu\"\n"
            "    diem_tb = round(tong_diem / tong_trong_so, lam_tron)\n"
            "    return diem_tb, xep_loai(diem_tb)\n"
        ),
        "common_errors": [
            {
                "pattern": "invalid_data_not_filtered",
                "level_1": "Nếu truyền điểm ngoài `[0, 10]` hoặc trọng số `<= 0`, kết quả có thể bị sai hoặc chia cho 0.",
                "level_2": "Hãy kiểm tra điều kiện lọc dữ liệu hợp lệ trước khi cộng vào `tong_diem` và `tong_trong_so`.",
                "level_3": "Kiểm tra `0 <= diem <= 10` cho `*args` và `0 <= diem <= 10 and trong_so > 0` cho `**kwargs`.",
                "level_4": "Kiểm tra trường hợp tổng trọng số bằng 0 trước khi thực hiện phép chia để trả về giá trị mặc định và thông báo phù hợp.",            }
        ],
    },
    # --- Chủ đề 4: Chuỗi ký tự ---
    {
        "slug": "str-xuly-chuoi",
        "topic": "Chuỗi ký tự",
        "title": "Đếm từ và đảo ngược văn bản",
        "difficulty": "Dễ",
        "description": (
            "Viết hàm `xuly_chuoi(s)` nhận vào chuỗi `s`, trả về bộ giá trị gồm số lượng từ "
            "và chuỗi đảo ngược nguyên bản."
        ),
        "function_name": "xuly_chuoi",
        "starter_code": (
            "def xuly_chuoi(s):\n"
            "    cac_tu = s.strip().split()\n"
            "    chuoi_dao = s.strip()[::-1]\n"
            "    return len(cac_tu), chuoi_dao\n"
        ),
        "public_tests": [
            {"args": ["Python rat thu vi"], "expected": [4, "iv uht tar nohtyP"], "note": "Chuỗi bình thường"},
            {"args": ["  Xin chao  "], "expected": [2, "  oahc niX  "], "note": "Có khoảng trắng đầu cuối"},
            {"args": ["   "], "expected": [0, "   "], "note": "Chỉ có khoảng trắng"},
        ],
        "hidden_tests": [
            {"args": [""], "expected": [0, ""]},
            {"args": ["Hello"], "expected": [1, "olleH"]},
            {"args": ["a  b   c"], "expected": [3, "c   b  a"]},
        ],
        "reference_solution": (
            "def xuly_chuoi(s):\n"
            "    cac_tu = s.strip().split()\n"
            "    chuoi_dao = s[::-1]\n"
            "    return len(cac_tu), chuoi_dao\n"
        ),
        "common_errors": [
            {
                "pattern": "strip_before_reverse",
                "level_1": "Chuỗi đảo ngược đang bị mất khoảng trắng ở đầu và cuối so với chuỗi gốc.",
                "level_2": "Hãy kiểm tra dòng tạo `chuoi_dao`: đề bài yêu cầu đảo ngược chuỗi nguyên bản.",
                "level_3": "Chỉ dùng `.strip()` khi tách từ để đếm, không dùng khi đảo ngược chuỗi `s`.",
                "level_4": "Đảo ngược trực tiếp chuỗi gốc mà không cắt bỏ khoảng trắng hai đầu trước khi so sánh đối xứng.",
            }
        ],
    },
    {
        "slug": "str-kiem-tra-palindrome",
        "topic": "Chuỗi ký tự",
        "title": "Kiểm tra chuỗi đối xứng (Palindrome)",
        "difficulty": "Trung bình",
        "description": (
            "Viết hàm `kiem_tra_palindrome(s)` kiểm tra chuỗi đối xứng sau khi đã loại bỏ khoảng trắng, "
            "dấu câu và không phân biệt chữ hoa/thường."
        ),
        "function_name": "kiem_tra_palindrome",
        "starter_code": (
            "def kiem_tra_palindrome(s):\n"
            "    # Sửa lỗi chưa lọc ký tự chữ/số và chữ hoa/thường\n"
            "    return s == s[::-1]\n"
        ),
        "public_tests": [
            {"args": ["A man, a plan, a canal: Panama"], "expected": True, "note": "Có dấu câu và hoa thường"},
            {"args": ["Python Programming"], "expected": False, "note": "Không đối xứng"},
            {"args": ["RaceCar"], "expected": True, "note": "Khác hoa thường"},
        ],
        "hidden_tests": [
            {"args": [""], "expected": True},
            {"args": ["Was it a car or a cat I saw?"], "expected": True},
            {"args": ["Hello, World!"], "expected": False},
        ],
        "reference_solution": (
            "def kiem_tra_palindrome(s):\n"
            "    chuoi_sach = \"\".join(c.lower() for c in s if c.isalnum())\n"
            "    return chuoi_sach == chuoi_sach[::-1]\n"
        ),
        "common_errors": [
            {
                "pattern": "missing_normalization",
                "level_1": "Các chuỗi như `'RaceCar'` đang bị trả về `False`.",
                "level_2": "Cần làm sạch chuỗi (chỉ giữ chữ và số, chuyển về chữ thường) trước khi so sánh đảo ngược.",
                "level_3": "Dùng `c.isalnum()` để lọc ký tự và `c.lower()` để đưa về chữ thường.",
                "level_4": "Lọc giữ lại ký tự chữ và số, chuyển về chữ thường rồi so sánh chuỗi đã làm sạch với bản đảo ngược của chính nó.",            }
        ],
    },
    {
        "slug": "str-chuan-hoa-email",
        "topic": "Chuỗi ký tự",
        "title": "Chuẩn hóa họ tên, bỏ dấu tiếng Việt và tạo email sinh viên không trùng",
        "difficulty": "Khó",
        "description": (
            "Viết hàm `chuan_hoa_ho_ten_va_tao_email(ho_ten, mssv, ds_email_da_co=(), ten_mien='sis.hust.edu.vn')` thực hiện lần lượt: "
            "(1) Loại bỏ khoảng trắng thừa và chuẩn hóa họ tên về dạng Title Case (chữ cái đầu mỗi từ viết hoa, các chữ còn lại viết thường). "
            "(2) Tạo email theo cấu trúc: tên + dấu chấm (`.`) + chữ cái đầu của họ và tên đệm + MSSV bỏ 2 ký tự đầu + `@` + tên miền. Phần trước dấu `@` viết thường hoàn toàn và không dấu tiếng Việt (chữ đ chuyển thành d). "
            "(3) Nếu email vừa tạo đã có trong `ds_email_da_co` thì thêm số thứ tự 2, 3, ... vào ngay trước dấu `@` cho đến khi không còn trùng. "
            "Trả về `None` nếu họ tên rỗng, hoặc MSSV không phải toàn chữ số, hoặc MSSV ngắn hơn 6 ký tự. Trường hợp hợp lệ trả về bộ `(ho_ten_chuan, email)`."
        ),
        "function_name": "chuan_hoa_ho_ten_va_tao_email",
        "starter_code": (
            "import unicodedata\n"
            "def bo_dau(s):\n"
            "    s = s.replace(\"đ\", \"d\").replace(\"Đ\", \"D\")\n"
            "    s = unicodedata.normalize(\"NFD\", s)\n"
            "    return \"\".join(c for c in s if unicodedata.category(c) != \"Mn\")\n"
            "def chuan_hoa_ho_ten_va_tao_email(ho_ten, mssv, ds_email_da_co=(), ten_mien=\"sis.hust.edu.vn\"):\n"
            "    cac_tu = ho_ten.strip().split()\n"
            "    mssv = mssv.strip()\n"
            "    if not cac_tu or not mssv.isdigit() or len(mssv) < 6:\n"
            "        return None\n"
            "    ho_ten_chuan = \" \".join(t.capitalize() for t in cac_tu)\n"
            "    ten = bo_dau(cac_tu[-1]).lower()\n"
            "    tiet_tat = \"\".join(bo_dau(t[0]).lower() for t in cac_tu[:-1])\n"
            "    goc = f\"{ten}.{tiet_tat}{mssv[2:]}\"\n"
            "    email = f\"{goc}@{ten_mien}\"\n"
            "    # Xử lý thêm số thứ tự nếu trùng\n"
            "    return ho_ten_chuan, email\n"
        ),
        "public_tests": [
            {"args": ["Trần Minh Chi", "202618568"], "expected": ["Trần Minh Chi", "chi.tm2618568@sis.hust.edu.vn"], "note": "Cơ bản"},
            {"args": ["  nguyễn   văn  ANH ", "202512345"], "expected": ["Nguyễn Văn Anh", "anh.nv2512345@sis.hust.edu.vn"], "note": "Thừa khoảng trắng và hoa thường"},
            {"args": ["ĐẶNG thị hương", "202400123"], "expected": ["Đặng Thị Hương", "huong.dt2400123@sis.hust.edu.vn"], "note": "Có chữ Đ"},
        ],
        "hidden_tests": [
            {"args": ["Lê Văn Nam", "202611111", ["nam.lv2611111@sis.hust.edu.vn"]], "expected": ["Lê Văn Nam", "nam.lv26111112@sis.hust.edu.vn"]},
            {"args": ["Lê Văn Nam", "202611111", ["nam.lv2611111@sis.hust.edu.vn", "nam.lv26111112@sis.hust.edu.vn"]], "expected": ["Lê Văn Nam", "nam.lv26111113@sis.hust.edu.vn"]},
            {"args": ["An Bình", "20A61"], "expected": None},
        ],
        "reference_solution": (
            "import unicodedata\n"
            "def bo_dau(s):\n"
            "    s = s.replace(\"đ\", \"d\").replace(\"Đ\", \"D\")\n"
            "    s = unicodedata.normalize(\"NFD\", s)\n"
            "    return \"\".join(c for c in s if unicodedata.category(c) != \"Mn\")\n"
            "def chuan_hoa_ho_ten_va_tao_email(ho_ten, mssv, ds_email_da_co=(), ten_mien=\"sis.hust.edu.vn\"):\n"
            "    cac_tu = ho_ten.strip().split()\n"
            "    mssv = mssv.strip()\n"
            "    if not cac_tu or not mssv.isdigit() or len(mssv) < 6:\n"
            "        return None\n"
            "    ho_ten_chuan = \" \".join(t.capitalize() for t in cac_tu)\n"
            "    ten = bo_dau(cac_tu[-1]).lower()\n"
            "    tiet_tat = \"\".join(bo_dau(t[0]).lower() for t in cac_tu[:-1])\n"
            "    goc = f\"{ten}.{tiet_tat}{mssv[2:]}\"\n"
            "    email = f\"{goc}@{ten_mien}\"\n"
            "    stt = 1\n"
            "    while email in ds_email_da_co:\n"
            "        stt += 1\n"
            "        email = f\"{goc}{stt}@{ten_mien}\"\n"
            "    return ho_ten_chuan, email\n"
        ),
        "common_errors": [
            {
                "pattern": "missing_duplicate_email_loop",
                "level_1": "Khi email đã có trong `ds_email_da_co`, hàm vẫn trả về email bị trùng.",
                "level_2": "Cần dùng vòng lặp `while email in ds_email_da_co:` để tăng dần số thứ tự.",
                "level_3": "Bắt đầu `stt = 1`, mỗi lần trùng thì tăng `stt += 1` và tạo lại `f\"{goc}{stt}@{ten_mien}\"`.",
                "level_4": "Khi email đã tồn tại, tăng dần hậu tố số rồi kiểm tra lại cho tới khi địa chỉ mới không trùng.",
            }
        ],
    },
    # --- Chủ đề 5: Danh sách, Tập hợp, Từ điển và Bộ giá trị ---
    {
        "slug": "col-loc-duy-nhat",
        "topic": "Danh sách, Tập hợp, Từ điển và Bộ giá trị",
        "title": "Lọc phần tử duy nhất và sắp xếp giảm dần",
        "difficulty": "Dễ",
        "description": (
            "Viết hàm `loc_duy_nhat_va_sap_xep(lst)` lọc các phần tử duy nhất trong danh sách `lst` "
            "và trả về danh sách được sắp xếp giảm dần."
        ),
        "function_name": "loc_duy_nhat_va_sap_xep",
        "starter_code": (
            "def loc_duy_nhat_va_sap_xep(lst):\n"
            "    tap_hop = set(lst)\n"
            "    return sorted(list(tap_hop))\n"
        ),
        "public_tests": [
            {"args": [[5, 2, 8, 2, 5, 1, 9]], "expected": [9, 8, 5, 2, 1], "note": "Có phần tử trùng"},
            {"args": [[3, 3, 3]], "expected": [3], "note": "Tất cả giống nhau"},
            {"args": [[]], "expected": [], "note": "Danh sách rỗng"},
        ],
        "hidden_tests": [
            {"args": [[10, -1, 10, 0, -1]], "expected": [10, 0, -1]},
            {"args": [[1]], "expected": [1]},
            {"args": [[7, 3, 9, 3, 7, 9, 1]], "expected": [9, 7, 3, 1]},
        ],
        "reference_solution": (
            "def loc_duy_nhat_va_sap_xep(lst):\n"
            "    tap_hop = set(lst)\n"
            "    return sorted(list(tap_hop), reverse=True)\n"
        ),
        "common_errors": [
            {
                "pattern": "wrong_sort_order",
                "level_1": "Danh sách trả về đang được sắp xếp tăng dần thay vì giảm dần.",
                "level_2": "Hãy kiểm tra tham số thứ hai của hàm `sorted(...)`.",
                "level_3": "Để sắp xếp giảm dần trong Python, truyền tham số `reverse=True` vào `sorted()`.",
                "level_4": "Sau khi loại phần tử trùng, hãy dùng tùy chọn sắp xếp giảm dần để số lớn nhất đứng đầu.",
            }
        ],
    },
    {
        "slug": "col-dem-tan-suat-tu",
        "topic": "Danh sách, Tập hợp, Từ điển và Bộ giá trị",
        "title": "Thống kê tần suất xuất hiện của từ trong đoạn văn",
        "difficulty": "Trung bình",
        "description": (
            "Viết hàm `dem_tan_suat_tu(van_ban)` loại bỏ dấu câu (`. , ! ? ; :`), đưa văn bản về chữ thường "
            "và trả về từ điển đếm số lần xuất hiện của mỗi từ."
        ),
        "function_name": "dem_tan_suat_tu",
        "starter_code": (
            "def dem_tan_suat_tu(van_ban):\n"
            "    for dau in [\".\", \",\", \"!\", \"?\", \";\", \":\"]:\n"
            "        van_ban = van_ban.replace(dau, \"\")\n"
            "    cac_tu = van_ban.lower().split()\n"
            "    tan_suat = {}\n"
            "    for tu in cac_tu:\n"
            "        tan_suat[tu] = 1\n"
            "    return tan_suat\n"
        ),
        "public_tests": [
            {"args": ["Học, học nữa, học mãi!"], "expected": {"học": 3, "nữa": 1, "mãi": 1}, "note": "Văn bản tiếng Việt"},
            {"args": ["Python is easy. Python is powerful."], "expected": {"python": 2, "is": 2, "easy": 1, "powerful": 1}, "note": "Văn bản tiếng Anh"},
            {"args": ["... , ! ?"], "expected": {}, "note": "Chỉ có dấu câu"},
        ],
        "hidden_tests": [
            {"args": ["Hello hello HELLO"], "expected": {"hello": 3}},
            {"args": ["a b a b a"], "expected": {"a": 3, "b": 2}},
            {"args": ["Xin chào! Xin chào; bạn, bạn?"], "expected": {"xin": 2, "chào": 2, "bạn": 2}},
        ],
        "reference_solution": (
            "def dem_tan_suat_tu(van_ban):\n"
            "    for dau in [\".\", \",\", \"!\", \"?\", \";\", \":\"]:\n"
            "        van_ban = van_ban.replace(dau, \"\")\n"
            "    cac_tu = van_ban.lower().split()\n"
            "    tan_suat = {}\n"
            "    for tu in cac_tu:\n"
            "        tan_suat[tu] = tan_suat.get(tu, 0) + 1\n"
            "    return tan_suat\n"
        ),
        "common_errors": [
            {
                "pattern": "overwrite_instead_of_increment",
                "level_1": "Mọi từ trong từ điển đều có giá trị `1`, không cộng dồn khi từ lặp lại.",
                "level_2": "Hãy kiểm tra dòng cập nhật `tan_suat[tu]` trong vòng lặp `for`.",
                "level_3": "Dùng `tan_suat.get(tu, 0) + 1` để lấy số đếm cũ (mặc định 0) rồi cộng thêm 1.",
                "level_4": "Với mỗi từ, lấy số lần đã ghi nhận, mặc định bằng không nếu từ mới xuất hiện, rồi tăng thêm một.",
            }
        ],
    },
    {
        "slug": "col-thong-ke-sinh-vien",
        "topic": "Danh sách, Tập hợp, Từ điển và Bộ giá trị",
        "title": "Thống kê sinh viên theo lớp, loại trùng và xếp loại học lực",
        "difficulty": "Khó",
        "description": (
            "Viết hàm `thong_ke_sinh_vien(danh_sach_sv)` nhận danh sách sinh viên, mỗi sinh viên là một từ điển dạng `{'ten': ..., 'lop': ..., 'diem': ...}`. Xử lý lần lượt: "
            "(1) Nếu một sinh viên (cùng tên và cùng lớp) xuất hiện nhiều lần thì chỉ giữ lại lần có điểm cao nhất. "
            "(2) Gom sinh viên theo lớp; các lớp được liệt kê theo thứ tự tên lớp tăng dần. "
            "Kết quả mỗi lớp là từ điển gồm 4 khóa: `dssv` (tên sinh viên sắp xếp theo điểm giảm dần, bằng điểm thì xếp tên theo thứ tự tăng dần), `diem_trung_binh` (làm tròn 2 chữ số), "
            "`thu_khoa` (DANH SÁCH tên tất cả sinh viên có điểm cao nhất, sắp xếp tăng dần), `phan_loai` (số sinh viên mỗi loại: 'Giỏi' >= 8, 'Khá' >= 6.5, 'Trung bình' >= 5, 'Yếu' < 5). "
            "Trả về bộ `(ket_qua, lop_dan_dau)`, trong đó `lop_dan_dau` là lớp có điểm trung bình cao nhất (nếu bằng nhau thì lấy lớp đứng trước theo thứ tự tên lớp). Với danh sách rỗng trả về `({}, None)`."
        ),
        "function_name": "thong_ke_sinh_vien",
        "starter_code": (
            "def thong_ke_sinh_vien(danh_sach_sv):\n"
            "    diem_tot_nhat = {}\n"
            "    for sv in danh_sach_sv:\n"
            "        khoa = (sv[\"lop\"], sv[\"ten\"])\n"
            "        diem_tot_nhat[khoa] = sv[\"diem\"]\n"
            "    nhom_lop = {}\n"
            "    for (lop, ten), diem in diem_tot_nhat.items():\n"
            "        nhom_lop.setdefault(lop, []).append((ten, diem))\n"
            "    ket_qua = {}\n"
            "    for lop in sorted(nhom_lop):\n"
            "        ds = sorted(nhom_lop[lop], key=lambda x: (-x[1], x[0]))\n"
            "        diem_cao_nhat = ds[0][1]\n"
            "        phan_loai = {\"Giỏi\": 0, \"Khá\": 0, \"Trung bình\": 0, \"Yếu\": 0}\n"
            "        for _, diem in ds:\n"
            "            if diem >= 8:\n"
            "                phan_loai[\"Giỏi\"] += 1\n"
            "            elif diem >= 6.5:\n"
            "                phan_loai[\"Khá\"] += 1\n"
            "            elif diem >= 5:\n"
            "                phan_loai[\"Trung bình\"] += 1\n"
            "            else:\n"
            "                phan_loai[\"Yếu\"] += 1\n"
            "        ket_qua[lop] = {\n"
            "            \"dssv\": [ten for ten, _ in ds],\n"
            "            \"diem_trung_binh\": round(sum(d for _, d in ds) / len(ds), 2),\n"
            "            \"thu_khoa\": sorted(ten for ten, d in ds if d == diem_cao_nhat),\n"
            "            \"phan_loai\": phan_loai,\n"
            "        }\n"
            "    lop_dan_dau, diem_max = None, -1\n"
            "    for lop, tt in ket_qua.items():\n"
            "        if tt[\"diem_trung_binh\"] > diem_max:\n"
            "            lop_dan_dau, diem_max = lop, tt[\"diem_trung_binh\"]\n"
            "    return ket_qua, lop_dan_dau\n"
        ),
        "public_tests": [
            {
                "args": [[{"ten": "An", "lop": "K65", "diem": 8.5}, {"ten": "Bình", "lop": "K65", "diem": 9.5}]],
                "expected": [{"K65": {"dssv": ["Bình", "An"], "diem_trung_binh": 9.0, "thu_khoa": ["Bình"], "phan_loai": {"Giỏi": 2, "Khá": 0, "Trung bình": 0, "Yếu": 0}}}, "K65"],
                "note": "Một lớp cơ bản",
            },
            {
                "args": [[{"ten": "Lan", "lop": "K67", "diem": 9.5}, {"ten": "Hùng", "lop": "K67", "diem": 9.5}, {"ten": "Mai", "lop": "K67", "diem": 8.0}]],
                "expected": [{"K67": {"dssv": ["Hùng", "Lan", "Mai"], "diem_trung_binh": 9.0, "thu_khoa": ["Hùng", "Lan"], "phan_loai": {"Giỏi": 3, "Khá": 0, "Trung bình": 0, "Yếu": 0}}}, "K67"],
                "note": "Đồng thủ khoa",
            },
            {
                "args": [[]],
                "expected": [{}, None],
                "note": "Danh sách rỗng",
            },
        ],
        "hidden_tests": [
            {
                "args": [[{"ten": "Cường", "lop": "K66", "diem": 4.5}, {"ten": "Dũng", "lop": "K65", "diem": 7.0}, {"ten": "Em", "lop": "K66", "diem": 6.5}, {"ten": "Giang", "lop": "K65", "diem": 5.0}, {"ten": "Hà", "lop": "K66", "diem": 8.0}]],
                "expected": [{"K65": {"dssv": ["Dũng", "Giang"], "diem_trung_binh": 6.0, "thu_khoa": ["Dũng"], "phan_loai": {"Giỏi": 0, "Khá": 1, "Trung bình": 1, "Yếu": 0}}, "K66": {"dssv": ["Hà", "Em", "Cường"], "diem_trung_binh": 6.33, "thu_khoa": ["Hà"], "phan_loai": {"Giỏi": 1, "Khá": 1, "Trung bình": 0, "Yếu": 1}}}, "K66"],
            },
            {
                "args": [[{"ten": "An", "lop": "K65", "diem": 7.5}, {"ten": "Bình", "lop": "K65", "diem": 9.0}, {"ten": "An", "lop": "K65", "diem": 6.0}, {"ten": "An", "lop": "K66", "diem": 5.0}]],
                "expected": [{"K65": {"dssv": ["Bình", "An"], "diem_trung_binh": 8.25, "thu_khoa": ["Bình"], "phan_loai": {"Giỏi": 1, "Khá": 1, "Trung bình": 0, "Yếu": 0}}, "K66": {"dssv": ["An"], "diem_trung_binh": 5.0, "thu_khoa": ["An"], "phan_loai": {"Giỏi": 0, "Khá": 0, "Trung bình": 1, "Yếu": 0}}}, "K65"],
            },
            {
                "args": [[{"ten": "Khoa", "lop": "K68", "diem": 8.0}, {"ten": "Linh", "lop": "K66", "diem": 7.0}, {"ten": "Minh", "lop": "K66", "diem": 9.0}, {"ten": "Nam", "lop": "K68", "diem": 8.0}]],
                "expected": [{"K66": {"dssv": ["Minh", "Linh"], "diem_trung_binh": 8.0, "thu_khoa": ["Minh"], "phan_loai": {"Giỏi": 1, "Khá": 1, "Trung bình": 0, "Yếu": 0}}, "K68": {"dssv": ["Khoa", "Nam"], "diem_trung_binh": 8.0, "thu_khoa": ["Khoa", "Nam"], "phan_loai": {"Giỏi": 2, "Khá": 0, "Trung bình": 0, "Yếu": 0}}}, "K66"],
            },
        ],
        "reference_solution": (
            "def thong_ke_sinh_vien(danh_sach_sv):\n"
            "    diem_tot_nhat = {}\n"
            "    for sv in danh_sach_sv:\n"
            "        khoa = (sv[\"lop\"], sv[\"ten\"])\n"
            "        if khoa not in diem_tot_nhat or sv[\"diem\"] > diem_tot_nhat[khoa]:\n"
            "            diem_tot_nhat[khoa] = sv[\"diem\"]\n"
            "    nhom_lop = {}\n"
            "    for (lop, ten), diem in diem_tot_nhat.items():\n"
            "        nhom_lop.setdefault(lop, []).append((ten, diem))\n"
            "    ket_qua = {}\n"
            "    for lop in sorted(nhom_lop):\n"
            "        ds = sorted(nhom_lop[lop], key=lambda x: (-x[1], x[0]))\n"
            "        diem_cao_nhat = ds[0][1]\n"
            "        phan_loai = {\"Giỏi\": 0, \"Khá\": 0, \"Trung bình\": 0, \"Yếu\": 0}\n"
            "        for _, diem in ds:\n"
            "            if diem >= 8:\n"
            "                phan_loai[\"Giỏi\"] += 1\n"
            "            elif diem >= 6.5:\n"
            "                phan_loai[\"Khá\"] += 1\n"
            "            elif diem >= 5:\n"
            "                phan_loai[\"Trung bình\"] += 1\n"
            "            else:\n"
            "                phan_loai[\"Yếu\"] += 1\n"
            "        ket_qua[lop] = {\n"
            "            \"dssv\": [ten for ten, _ in ds],\n"
            "            \"diem_trung_binh\": round(sum(d for _, d in ds) / len(ds), 2),\n"
            "            \"thu_khoa\": sorted(ten for ten, d in ds if d == diem_cao_nhat),\n"
            "            \"phan_loai\": phan_loai,\n"
            "        }\n"
            "    lop_dan_dau, diem_max = None, -1\n"
            "    for lop, tt in ket_qua.items():\n"
            "        if tt[\"diem_trung_binh\"] > diem_max:\n"
            "            lop_dan_dau, diem_max = lop, tt[\"diem_trung_binh\"]\n"
            "    return ket_qua, lop_dan_dau\n"
        ),
        "common_errors": [
            {
                "pattern": "overwrite_duplicate_student",
                "level_1": "Khi một sinh viên xuất hiện nhiều lần cùng lớp, điểm mới đang ghi đè bất kể cao hơn hay thấp hơn.",
                "level_2": "Cần kiểm tra `if khoa not in diem_tot_nhat or sv[\"diem\"] > diem_tot_nhat[khoa]:` trước khi gán.",
                "level_3": "Chỉ cập nhật `diem_tot_nhat[khoa]` nếu sinh viên chưa có hoặc có điểm cao hơn.",
                "level_4": "Chỉ cập nhật điểm cho cặp tên và lớp khi chưa có bản ghi hoặc điểm mới lớn hơn điểm đã lưu.",}
        ],
    },
    # --- Chủ đề 6: Mô-đun và Tệp tin ---
    {
        "slug": "file-thong-ke-tep",
        "topic": "Mô-đun và Tệp tin",
        "title": "Đọc tệp văn bản và thống kê số dòng, số từ",
        "difficulty": "Dễ",
        "description": (
            "Viết hàm `thong_ke_tep(duong_dan_tep)` đọc tệp văn bản an toàn, trả về `(so_dong, so_tu)`. "
            "Xử lý ngoại lệ `FileNotFoundError` trả về `(0, 0)`."
        ),
        "function_name": "thong_ke_tep",
        "starter_code": (
            "def thong_ke_tep(duong_dan_tep):\n"
            "    with open(duong_dan_tep, 'r', encoding='utf-8') as f:\n"
            "        noi_dung = f.readlines()\n"
            "        so_dong = len(noi_dung)\n"
            "        so_tu = sum(len(line.split()) for line in noi_dung)\n"
            "        return so_dong, so_tu\n"
        ),
        "public_tests": [
            {"args": ["sample.txt"], "files": {"sample.txt": "Xin chao cac ban\nHoc Python vui\n"}, "expected": [2, 7], "note": "Tệp mẫu 2 dòng 7 từ"},
            {"args": ["tep_khong_ton_tai.txt"], "expected": [0, 0], "note": "Tệp không tồn tại"},
            {"args": ["rong.txt"], "files": {"rong.txt": ""}, "expected": [0, 0], "note": "Tệp rỗng"},
        ],
        "hidden_tests": [
            {"args": ["mot_dong.txt"], "files": {"mot_dong.txt": "Xin chao ca lop"}, "expected": [1, 4]},
            {"args": ["nhieu_dong.txt"], "files": {"nhieu_dong.txt": "Dong 1 co ba tu\n\n   Dong   3   co   khoang   trang   \nDong 4\n"}, "expected": [4, 12]},
            {"args": ["Sample.TXT.bak"], "expected": [0, 0]},
        ],
        "reference_solution": (
            "def thong_ke_tep(duong_dan_tep):\n"
            "    try:\n"
            "        with open(duong_dan_tep, 'r', encoding='utf-8') as f:\n"
            "            noi_dung = f.readlines()\n"
            "            so_dong = len(noi_dung)\n"
            "            so_tu = sum(len(line.split()) for line in noi_dung)\n"
            "            return so_dong, so_tu\n"
            "    except FileNotFoundError:\n"
            "        return 0, 0\n"
        ),
        "common_errors": [
            {
                "pattern": "unhandled_file_not_found",
                "level_1": "Khi truyền tên tệp không tồn tại, chương trình bị dừng do lỗi `FileNotFoundError`.",
                "level_2": "Cần bọc khối mở tệp trong cấu trúc `try ... except FileNotFoundError:`.",
                "level_3": "Trong khối `except FileNotFoundError:`, trả về `0, 0`.",
                "level_4": "Bọc thao tác đọc tệp trong khối xử lý ngoại lệ. Nếu không tìm thấy tệp, trả về số dòng và số từ đều bằng không.",
            }
        ],
    },
    {
        "slug": "file-quan-ly-san-pham-csv",
        "topic": "Mô-đun và Tệp tin",
        "title": "Quản lý dữ liệu sản phẩm qua tệp CSV",
        "difficulty": "Trung bình",
        "description": (
            "Viết hai hàm `ghi_danh_sach_san_pham(duong_dan, ds_san_pham)` và "
            "`loc_san_pham_gia_cao(duong_dan, gia_toi_thieu)` để ghi danh sách sản phẩm vào tệp CSV "
            "và đọc lọc ra tên các sản phẩm có giá lớn hơn hoặc bằng `gia_toi_thieu`."
        ),
        "function_name": "loc_san_pham_gia_cao",
        "starter_code": (
            "import csv\n"
            "def ghi_danh_sach_san_pham(duong_dan, ds_san_pham):\n"
            "    with open(duong_dan, 'w', newline='', encoding='utf-8') as f:\n"
            "        writer = csv.writer(f)\n"
            "        writer.writerow([\"ma_sp\", \"ten_sp\", \"gia\"])\n"
            "        for sp in ds_san_pham:\n"
            "            writer.writerow(sp)\n"
            "def loc_san_pham_gia_cao(duong_dan, gia_toi_thieu):\n"
            "    ket_qua = []\n"
            "    with open(duong_dan, 'r', encoding='utf-8') as f:\n"
            "        reader = csv.DictReader(f)\n"
            "        for row in reader:\n"
            "            if row[\"gia\"] >= gia_toi_thieu:\n"
            "                ket_qua.append(row[\"ten_sp\"])\n"
            "    return ket_qua\n"
        ),
        "public_tests": [
            {"args": ["products.csv", 500000], "files": {"products.csv": "ma_sp,ten_sp,gia\nSP01,Laptop,15000000\n"}, "expected": ["Laptop"], "note": "Lọc giá >= 500000"},
            {"args": ["products.csv", 20000000], "files": {"products.csv": "ma_sp,ten_sp,gia\nSP01,Laptop,15000000\nSP02,Chuot,250000\n"}, "expected": [], "note": "Không có sản phẩm đạt ngưỡng"},
            {"args": ["products.csv", 0], "files": {"products.csv": "ma_sp,ten_sp,gia\n"}, "expected": [], "note": "Tệp CSV chỉ có dòng tiêu đề"},
        ],
        "hidden_tests": [
            {"args": ["products.csv", 500000], "files": {"products.csv": "ma_sp,ten_sp,gia\nSP01,Laptop,15000000\nSP02,Chuot,250000\nSP03,Ban phim,500000\n"}, "expected": ["Laptop", "Ban phim"]},
            {"args": ["products.csv", 100000], "files": {"products.csv": "ma_sp,ten_sp,gia\nA,Tai nghe,199000.5\nB,Cap,99000\n"}, "expected": ["Tai nghe"]},
            {"args": ["products.csv", 0], "files": {"products.csv": "ma_sp,ten_sp,gia\nSP01,Laptop,15000000\nSP02,Chuot,250000\nSP03,Ban phim,500000\n"}, "expected": ["Laptop", "Chuot", "Ban phim"]},
        ],
        "reference_solution": (
            "import csv\n"
            "def ghi_danh_sach_san_pham(duong_dan, ds_san_pham):\n"
            "    with open(duong_dan, 'w', newline='', encoding='utf-8') as f:\n"
            "        writer = csv.writer(f)\n"
            "        writer.writerow([\"ma_sp\", \"ten_sp\", \"gia\"])\n"
            "        for sp in ds_san_pham:\n"
            "            writer.writerow(sp)\n"
            "def loc_san_pham_gia_cao(duong_dan, gia_toi_thieu):\n"
            "    ket_qua = []\n"
            "    with open(duong_dan, 'r', encoding='utf-8') as f:\n"
            "        reader = csv.DictReader(f)\n"
            "        for row in reader:\n"
            "            if float(row[\"gia\"]) >= gia_toi_thieu:\n"
            "                ket_qua.append(row[\"ten_sp\"])\n"
            "    return ket_qua\n"
        ),
        "common_errors": [
            {
                "pattern": "missing_float_cast_csv",
                "level_1": "So sánh `row[\"gia\"] >= gia_toi_thieu` gây lỗi `TypeError` vì `csv.DictReader` đọc mọi giá trị là chuỗi.",
                "level_2": "Cần ép kiểu `row[\"gia\"]` sang số thực trước khi so sánh.",
                "level_3": "Dùng `float(row[\"gia\"])` để hỗ trợ cả giá nguyên và giá thập phân.",
                "level_4": "Chuyển giá đọc từ cột CSV thành số trước khi so sánh với ngưỡng giá.",
            }
        ],
    },
    {
        "slug": "file-sim-giao-dich-json",
        "topic": "Mô-đun và Tệp tin",
        "title": "Giả lập giao dịch từ tệp cấu hình JSON với seed, hạn mức và xử lý lỗi",
        "difficulty": "Khó",
        "description": (
            "Viết hàm `sim_giao_dich(tep_config_json, tep_nhat_ky_log)` đọc tệp cấu hình JSON gồm các khóa: `so_luong_giao_dich` (N), `ti_le_thanh_cong` (p), `gia_tri_trung_binh` (mu), `han_muc` và `seed`. "
            "Gọi `random.seed(seed)` để kết quả giả lập luôn lặp lại được. Với mỗi giao dịch `i = 1..N`, lần lượt: gọi `random.random()` để xác định giao dịch có thành công hay không (thành công nếu giá trị `< p`), "
            "sau đó tính giá trị giao dịch = `math.ceil(random.uniform(0.8, 1.2) * mu)`. Phải gọi `random.random()` rồi mới gọi `random.uniform()` trong mỗi vòng lặp. "
            "Ghi log: nếu giá trị giao dịch lớn hơn `han_muc` thì ghi dòng `[REJECTED]` (không tính là thành công, không cộng tiền); ngược lại ghi `[SUCCESS]` (cộng vào tổng tiền) hoặc `[FAILED]` theo kết quả đã xác định ở trên. "
            "Cuối tệp log ghi thêm dòng `TONG KET: x/N thanh cong, y bi tu choi`. "
            "Trả về bộ `(ti_le_thanh_cong làm tròn 2 chữ số, tong_tien_giao_dich_thanh_cong, so_giao_dich_bi_tu_choi)`. "
            "Trả về `None` nếu tệp cấu hình không tồn tại, không phải JSON hợp lệ, thiếu khóa, `N <= 0` hoặc `p` nằm ngoài `[0, 1]`."
        ),
        "function_name": "sim_giao_dich",
        "starter_code": (
            "import json\n"
            "import random\n"
            "import math\n"
            "def sim_giao_dich(tep_config_json, tep_nhat_ky_log):\n"
            "    try:\n"
            "        with open(tep_config_json, 'r', encoding='utf-8') as f:\n"
            "            config = json.load(f)\n"
            "        N = config[\"so_luong_giao_dich\"]\n"
            "        p = config[\"ti_le_thanh_cong\"]\n"
            "        mu = config[\"gia_tri_trung_binh\"]\n"
            "        han_muc = config[\"han_muc\"]\n"
            "        random.seed(config[\"seed\"])\n"
            "    except (FileNotFoundError, json.JSONDecodeError, KeyError):\n"
            "        return None\n"
            "    if N <= 0 or not 0 <= p <= 1:\n"
            "        return None\n"
            "    thanh_cong_cnt = 0\n"
            "    bi_tu_choi = 0\n"
            "    tong_tien = 0\n"
            "    with open(tep_nhat_ky_log, 'w', encoding='utf-8') as log_f:\n"
            "        for i in range(1, N + 1):\n"
            "            gia_tri = math.ceil(random.uniform(0.8, 1.2) * mu)\n"
            "            is_success = random.random() < p\n"
            "            if gia_tri > han_muc:\n"
            "                bi_tu_choi += 1\n"
            "                log_f.write(f\"[REJECTED] Giao dich {i}: {gia_tri} VND vuot han muc\\n\")\n"
            "            elif is_success:\n"
            "                thanh_cong_cnt += 1\n"
            "                tong_tien += gia_tri\n"
            "                log_f.write(f\"[SUCCESS] Giao dich {i}: {gia_tri} VND\\n\")\n"
            "            else:\n"
            "                log_f.write(f\"[FAILED] Giao dich {i}: 0 VND\\n\")\n"
            "        log_f.write(f\"TONG KET: {thanh_cong_cnt}/{N} thanh cong, {bi_tu_choi} bi tu choi\\n\")\n"
            "    return round(thanh_cong_cnt / N, 2), tong_tien, bi_tu_choi\n"
        ),
        "public_tests": [
            {"args": ["config.json", "log.txt"], "files": {"config.json": "{\"so_luong_giao_dich\": 10, \"ti_le_thanh_cong\": 0.8, \"gia_tri_trung_binh\": 100000, \"han_muc\": 105000, \"seed\": 42}"}, "expected": [0.7, 644660, 1], "note": "seed=42, N=10"},
            {"args": ["config.json", "log.txt"], "files": {"config.json": "{\"so_luong_giao_dich\": 100, \"ti_le_thanh_cong\": 0.75, \"gia_tri_trung_binh\": 200000, \"han_muc\": 230000, \"seed\": 2024}"}, "expected": [0.67, 13080561, 14], "note": "seed=2024, N=100 (log có 101 dòng)"},
            {"args": ["config.json", "log.txt"], "files": {"config.json": "{\"so_luong_giao_dich\": 5, \"ti_le_thanh_cong\": 1.0, \"gia_tri_trung_binh\": 50000, \"han_muc\": 1000000, \"seed\": 1}"}, "expected": [1.0, 247383, 0], "note": "p=1.0"},
        ],
        "hidden_tests": [
            {"args": ["config.json", "log.txt"], "files": {"config.json": "{\"so_luong_giao_dich\": 8, \"ti_le_thanh_cong\": 0.0, \"gia_tri_trung_binh\": 70000, \"han_muc\": 1000000, \"seed\": 7}"}, "expected": [0.0, 0, 0]},
            {"args": ["config.json", "log.txt"], "files": {"config.json": "{\"so_luong_giao_dich\": 10, \"ti_le_thanh_cong\": 0.9, \"gia_tri_trung_binh\": 100000, \"seed\": 5}"}, "expected": None, "note": "Thiếu khóa han_muc"},
            {"args": ["khong_co.json", "log.txt"], "expected": None, "note": "Tệp cấu hình không tồn tại"},
        ],
        "reference_solution": (
            "import json\n"
            "import random\n"
            "import math\n"
            "def sim_giao_dich(tep_config_json, tep_nhat_ky_log):\n"
            "    try:\n"
            "        with open(tep_config_json, 'r', encoding='utf-8') as f:\n"
            "            config = json.load(f)\n"
            "        N = config[\"so_luong_giao_dich\"]\n"
            "        p = config[\"ti_le_thanh_cong\"]\n"
            "        mu = config[\"gia_tri_trung_binh\"]\n"
            "        han_muc = config[\"han_muc\"]\n"
            "        random.seed(config[\"seed\"])\n"
            "    except (FileNotFoundError, json.JSONDecodeError, KeyError):\n"
            "        return None\n"
            "    if N <= 0 or not 0 <= p <= 1:\n"
            "        return None\n"
            "    thanh_cong_cnt = 0\n"
            "    bi_tu_choi = 0\n"
            "    tong_tien = 0\n"
            "    with open(tep_nhat_ky_log, 'w', encoding='utf-8') as log_f:\n"
            "        for i in range(1, N + 1):\n"
            "            is_success = random.random() < p\n"
            "            gia_tri = math.ceil(random.uniform(0.8, 1.2) * mu)\n"
            "            if gia_tri > han_muc:\n"
            "                bi_tu_choi += 1\n"
            "                log_f.write(f\"[REJECTED] Giao dich {i}: {gia_tri} VND vuot han muc\\n\")\n"
            "            elif is_success:\n"
            "                thanh_cong_cnt += 1\n"
            "                tong_tien += gia_tri\n"
            "                log_f.write(f\"[SUCCESS] Giao dich {i}: {gia_tri} VND\\n\")\n"
            "            else:\n"
            "                log_f.write(f\"[FAILED] Giao dich {i}: 0 VND\\n\")\n"
            "        log_f.write(f\"TONG KET: {thanh_cong_cnt}/{N} thanh cong, {bi_tu_choi} bi tu choi\\n\")\n"
            "    return round(thanh_cong_cnt / N, 2), tong_tien, bi_tu_choi\n"
        ),
        "common_errors": [
            {
                "pattern": "wrong_random_call_order",
                "level_1": "Dù đã đặt đúng `random.seed(seed)`, kết quả vẫn không khớp với test mẫu.",
                "level_2": "Thứ tự gọi các hàm sinh số ngẫu nhiên sẽ ảnh hưởng trực tiếp đến chuỗi số sinh ra.",
                "level_3": "Phải gọi `random.random()` trước rồi mới gọi `random.uniform(0.8, 1.2)`.",
                "level_4": "Ở mỗi lượt, hãy rút số ngẫu nhiên xác định trạng thái trước rồi mới tạo giá trị giao dịch.",
            }
        ],
    },
]
def _build_comprehension_checks(problems: list[dict]) -> dict[str, dict]:
    distractors = [
        "Bỏ qua toàn bộ điều kiện biên và luôn trả về None.",
        "Chỉ in ra màn hình mà không trả về giá trị từ hàm.",
    ]
    checks: dict[str, dict] = {}
    for i, p in enumerate(problems):
        correct_idx = i % 3
        options = list(distractors)
        options.insert(correct_idx, p["description"])
        checks[p["slug"]] = {
            "question": f"Yêu cầu cốt lõi của bài '{p['title']}' là gì?",
            "options": options,
            "correct_index": correct_idx,
            "explanation": (
                f"Hàm `{p['function_name']}` cần thực hiện đúng mô tả: {p['description']}"
            ),
        }
    return checks


COMPREHENSION_CHECKS: dict[str, dict] = _build_comprehension_checks(SEED_PROBLEMS)