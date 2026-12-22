# Hành trình người học và phác thảo trải nghiệm (UX) — StepWise

**Việc:** 3.1 — Nghiên cứu và thiết kế trải nghiệm người dùng (UX)
**Đối tượng:** sinh viên năm nhất mới học lập trình Python

---

## 1. Phương pháp và phạm vi

Tài liệu này dựa trên việc **dùng thử trực tiếp** bản chạy tại `learn-code-step-by-step.vercel.app` trong vai một sinh viên năm nhất.

- Bài thử: *Đổi độ C sang độ F* (chủ đề Biến & Biểu thức, độ khó Dễ).
- Đã thử: đọc đề, chạy code sai, chạy code đúng, xin gợi ý Mức 1, xin đáp án trực tiếp, câu hỏi kiểm tra nhanh.
- Thiết bị: trình duyệt máy tính (Chrome).

**Chưa kiểm chứng (cần bổ sung):**

- Giao diện trên điện thoại (liên quan việc 3.2).
- Gợi ý Mức 2, 3, 4 và cơ chế chờ 15 giây.
- Phản ứng của sinh viên thật. Các nhận xét cảm xúc bên dưới là của người dùng thử, sẽ được đối chiếu ở đợt dùng thử 10–15 sinh viên (việc 4.4).

---

## 2. Sơ đồ hành trình

Thang cảm xúc: 5 = thoải mái, 1 = dễ nản.

```mermaid
journey
    title Hành trình người học StepWise
    section Chọn bài
      Đọc đề và ví dụ mẫu: 4: Sinh viên
      Nhập mã sinh viên: 3: Sinh viên
    section Viết mã
      Thấy code khung có sẵn: 4: Sinh viên
      Sửa code và chạy thử: 4: Sinh viên
      Gặp lỗi phiên hết hạn: 1: Sinh viên
    section Xem lỗi
      Thấy sáu thẻ đỏ liên tiếp: 2: Sinh viên
      Đọc kỳ vọng và kết quả thật: 3: Sinh viên
    section Xin gợi ý
      Mở gợi ý Mức 1: 4: Sinh viên
      Bị từ chối khi xin đáp án: 3: Sinh viên
    section Hiểu bài
      Báo xanh đạt 6 trên 6: 5: Sinh viên
      Gặp câu hỏi kiểm tra nhanh: 3: Sinh viên
```

---

## 3. Chi tiết từng chặng

### Chặng 1 — Chọn bài

| | |
|---|---|
| Người học làm gì | Nhập mã SV, chọn bài, đọc đề và 3 ví dụ mẫu |
| Điểm tốt (giữ) | Có thẻ chủ đề và độ khó; ví dụ mẫu thu gọn được; thanh tiến độ "0 / 18 bài" |
| Dễ gây nản | Ô Mã SV chỉ hiện "202xxxxxx", không rõ phải nhập mã thật hay gõ gì cũng được; nút "Đưa đề lên" chưa rõ nghĩa (tải đề của mình hay nộp bài?) |
| Đề xuất | Thêm dòng chú thích dưới ô Mã SV; đổi tên nút thành "Tự thêm đề của bạn" hoặc tương tự; đề xuất "Bài nên làm tiếp" |

### Chặng 2 — Viết mã và chạy thử

| | |
|---|---|
| Người học làm gì | Sửa code trong khung, bấm Chạy kiểm thử (hoặc Ctrl+Enter) |
| Điểm tốt (giữ) | Code khung có sẵn kèm comment chỉ hướng sửa; dòng đang chọn được tô sáng; có A-/A+, Sao chép, Lịch sử chạy; dòng phím tắt rõ ràng; nút Chạy kiểm thử, Nộp bài, Đặt lại code mẫu dễ thấy |
| Dễ gây nản | Gặp thông báo **"Phiên thực hành không tồn tại"** khi chạy lần đầu; mỗi lần bấm lại sinh thêm một thẻ lỗi giống nhau, chồng lên nhau |
| Đề xuất | Viết lại thông báo thành hướng dẫn ("Phiên làm bài đã hết hạn. Bấm Tải lại để tiếp tục") kèm nút Thử lại; chỉ hiện một thẻ lỗi duy nhất |

### Chặng 3 — Xem lỗi

| | |
|---|---|
| Người học làm gì | Đọc kết quả test, tìm dòng sai |
| Điểm tốt (giữ) | Cho thấy rõ đầu vào, kỳ vọng và kết quả thật; có bộ lọc Tất cả / Đạt / Sai / Test ẩn; test ẩn được giấu đáp án |
| Dễ gây nản | Sáu thẻ "Sai" màu đỏ liên tiếp, ba test ẩn lặp lại cùng một dòng; còn chữ tiếng Anh **WrongAnswer**; thông báo khô ("mong đợi 32.0, nhận được 0.0"); "Dấu vết chạy từng dòng" chưa có giải thích cho người mới |
| Đề xuất | Hiện một dòng tóm tắt "Đạt 0/6" và mở sẵn test sai đầu tiên; gộp test ẩn thành một dòng; đổi WrongAnswer thành "Kết quả chưa đúng"; viết lại câu báo lỗi dạng lời thường ("Với đầu vào 0, kết quả đúng là 32.0 nhưng code của bạn trả về 0.0"); thêm chú thích ngắn cho phần dấu vết chạy |

### Chặng 4 — Xin gợi ý từng bước

| | |
|---|---|
| Người học làm gì | Bấm Xin gợi ý hoặc nút hỏi nhanh, đọc gợi ý Mức 1 |
| Điểm tốt (giữ) | Thanh "Mức 1 / 4" cho biết vị trí; dòng hướng dẫn nói rõ việc cần làm để mở mức tiếp (đã đổi sang màu xanh, thân thiện); khung gợi ý nằm cố định bên phải khi cuộn; câu từ chối xin đáp án lịch sự và chỉ ra việc nên làm tiếp |
| Dễ gây nản | Công thức hiện nguyên mã thô (`$F = c \times 9 / 5 + 32$`); khung từ chối xin đáp án màu đỏ khiến người học nghĩ mình bị phạt; tên mức ("Khoanh vùng", "Khái niệm", "Sát đáp án") chưa nói rõ sẽ nhận được gì |
| Đề xuất | Hiển thị công thức đúng định dạng; đổi khung từ chối sang màu xanh dương nhạt; thêm mô tả một dòng dưới mỗi mức |

### Chặng 5 — Xác nhận hiểu bài

| | |
|---|---|
| Người học làm gì | Sửa đúng, đạt 6/6, trả lời câu hỏi kiểm tra nhanh |
| Điểm tốt (giữ) | Thông báo xanh "Vượt qua toàn bộ 6/6 test" kèm nút **Sang bài tiếp**; câu hỏi chỉ hiện sau khi làm đúng |
| Dễ gây nản | Câu hỏi nằm ở cuối trang, sau 6 thẻ test dài nên dễ bị bỏ sót; không báo trước còn một câu; câu hỏi hiện dấu backtick thô; chưa có lời khen hay giải thích vì sao code đúng |
| Đề xuất | Báo trước "Còn 1 câu nữa là xong" gần thông báo xanh; thu gọn danh sách test khi đã đạt; hiển thị công thức đúng định dạng; thêm một câu giải thích sau khi trả lời |

---

## 4. Danh sách việc ưu tiên

| # | Việc cần sửa | Chặng | Ai xử lý (đề xuất) |
|---|---|---|---|
| 1 | Gộp và thu gọn kết quả test sai | 3 | Giao diện (3.2, 3.3) |
| 2 | Sửa hiển thị công thức (gợi ý và câu hỏi hiểu bài) | 4, 5 | Giao diện (3.3, 3.4) |
| 3 | Đổi khung từ chối xin đáp án sang màu trung tính | 4 | Giao diện (3.2) |
| 4 | Báo trước và đưa câu hỏi hiểu bài lên gần thông báo thành công | 5 | Giao diện (3.4) |
| 5 | Viết lại thông báo "Phiên thực hành không tồn tại", đổi "WrongAnswer" | 2, 3 | Giao diện và hệ thống (3.3, 1.7) |
| 6 | Làm rõ ô Mã SV và nút "Đưa đề lên" | 1 | Giao diện (3.2) |

---

## 5. Ghi chú cho nhóm kỹ thuật

- **Lỗi phiên:** "Phiên thực hành không tồn tại" xuất hiện ở lần chạy đầu và biến mất sau khi tải lại. Cần kiểm tra việc lưu phiên trên Vercel, vì việc 4.6 (cơ sở dữ liệu trực tuyến) chưa làm. Nên xử lý trước đợt dùng thử 4.4.
- **Test ẩn:** khi đạt 6/6, giao diện hiện "thực tế" của các test ẩn (ví dụ -40.0, 77.9, 59.0). Đầu vào vẫn ẩn, nhưng nên kiểm tra xem việc này có trái ý định "giữ bí mật test ẩn" của việc 2.2 hay không.

---

## 6. Bước tiếp theo

1. Kiểm tra giao diện trên điện thoại và Mức 2–4 của gợi ý.
2. Đối chiếu nhận xét với phản hồi của 10–15 sinh viên ở việc 4.4.
3. Dùng danh sách ở mục 4 làm đầu vào cho việc 3.2 (thiết kế giao diện).
