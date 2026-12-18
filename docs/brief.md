# Brief - MatViet

Bản v1 ngày 18/12/2026, theo khung brief của P-078.
Mọi chỗ ghi (chờ phỏng vấn) hoặc (guess) được điền hoặc sửa sau các buổi phỏng vấn ở tuần 2 (`docs/research/interviews.md`).

## 1. Problem statement

- **Actor:** Người khiếm thị và người thị lực kém đã dùng điện thoại thông minh có trình đọc màn hình.
- **Workflow:** Khi cần biết mệnh giá tờ tiền, hạn sử dụng hay tên một sản phẩm, họ nhờ người sáng mắt bên cạnh, tự sờ (với tiền), hoặc chụp ảnh và hỏi một ứng dụng dùng AI (guess, chờ phỏng vấn).
- **Bottleneck:** Phải có người sáng mắt bên cạnh; khó chĩa camera cho trúng vật khi không nhìn thấy; ứng dụng AI hiện có trả lời tự tin cả khi ảnh mờ hoặc chụp lệch, và người dùng không tự kiểm tra lại được (guess, chờ phỏng vấn).
- **Impact:** Đưa nhầm tiền, dùng đồ đã hết hạn, mất tự chủ trong việc mua bán (chờ phỏng vấn: cần lời kể về lần gần nhất chuyện này xảy ra).
- **Success metric:** Trên bộ held-out tiếng Việt (PRD mục 1): lỗi nguy hiểm (sai mệnh giá, sai hạn dùng) trên các câu được trả lời ≤ 1%, trả lời được ≥ 70% số ảnh trả lời được, từ chối thừa ≤ 20% (tất cả là guess, chốt ở tuần 2).
- **Boundary:** MatViet không dẫn đường, không nhận diện người, không tư vấn thuốc, không đọc văn bản dài, và không đoán khi không chắc (PRD non-goals).

## 2. Who first

- **Serve first:** Người khiếm thị hoàn toàn đã quen dùng điện thoại với trình đọc màn hình, vì họ không thể tự kiểm tra câu trả lời của AI bằng mắt (guess: Android hay iPhone chờ phỏng vấn).
- **Turned down:**
  - Người thị lực kém còn đọc được chữ to bằng kính lúp hoặc phóng to màn hình: họ tự kiểm tra lại được, nên cái giá của câu trả lời sai thấp hơn.
  - Người khiếm thị không dùng điện thoại thông minh: cần một thiết bị khác, ngoài phạm vi.
  - Dẫn đường, tránh vật cản: một lỗi gây nguy hiểm trực tiếp và cần xử lý video liên tục, ngoài phạm vi.

## 3. Evidence

Chưa có. Chỉ trích dẫn nguyên văn từ `docs/research/interviews.md`, ghi theo mã người được phỏng vấn, và ghi lại cả điều đi ngược ý tưởng.

Hỗ trợ:

- (chờ phỏng vấn)

Ngược với MatViet:

- (chờ phỏng vấn)

## 4. Why this level of AI

- **Rule (OCR và biểu thức chính quy):** Không đủ. Đọc được hạn dùng in rõ, nhưng không hiểu câu hỏi tự do, không nhận ra sản phẩm, và không biết ảnh có trả lời được hay không. MatViet giữ quy tắc cho những gì quy tắc làm chắc chắn: parser ngày, kiểm tra khung hình, quyết định trả lời hay từ chối.
- **VLM trả lời thẳng:** Đọc được mọi loại ảnh nhưng trả lời cả khi ảnh không đủ thông tin. Đây là baseline B1 mà MatViet đo để so sánh.
- **Agent:** Không cần. Các bước của MatViet cố định và do code điều khiển (kiểm tra ảnh, phân loại câu hỏi, gọi model, kiểm chứng, trả lời hoặc hướng dẫn chụp lại); không có bước nào mà model phải tự chọn bước tiếp theo. MatViet là một Workflow có model ở từng bước, cộng với cơ chế từ chối.

## 5. Positioning

MatViet giúp người khiếm thị tự đọc mệnh giá tiền, hạn sử dụng và nhãn sản phẩm bằng camera điện thoại, bằng một VLM có câu trả lời được module chuyên biệt kiểm chứng và được phép nói "tôi không chắc" kèm hướng dẫn chụp lại, khác với các ứng dụng AI hiện nay vốn trả lời cả khi ảnh xấu, ở mục tiêu lỗi nguy hiểm ≤ 1% trên các câu được trả lời mà vẫn trả lời được ≥ 70% ảnh trả lời được (chưa đo; sẽ đo trên bộ held-out tiếng Việt).

**Đóng góp của đồ án:**

1. Trả lời có chọn lọc: kiểm chứng chéo VLM với module chuyên biệt và hướng dẫn chụp lại, đo bằng đường cong risk-coverage.
2. Bản địa hóa tiếng Việt có đo đạc: khoảng cách giữa hỏi bằng tiếng Anh và tiếng Việt, và tỷ lệ lỗi đọc ngày theo kiểu tháng trước ngày.
3. Bộ ảnh kiểm thử tiếng Việt khoảng 300 ảnh.

## 6. Decision

Go. Stop threshold:

> Nếu trên bộ held-out hoặc sau 2 vòng pilot với người dùng thật, xảy ra bất kỳ điều nào sau đây:
>
> - lỗi nguy hiểm trên các câu được trả lời vượt 1% (guess),
> - hoặc từ chối thừa vượt 20% (guess), tức người dùng phải chụp lại quá nhiều để dùng được,
> - hoặc người tham gia pilot không làm theo được hướng dẫn chụp lại,
>
> thì MatViet không được dùng để đọc tiền và hạn dùng; chỉ giữ chế độ kiểm tra và hướng dẫn chụp ảnh, và báo cáo kết quả như một phát hiện.
