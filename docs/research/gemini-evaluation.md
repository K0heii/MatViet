# Đánh giá thực tế: MatViet so với Gemini

Ngày ghi nhận: 21/12/2026 (giai đoạn G1, trước khi chạy probe tuần 2).
Lưu ý: Các nhận định về hiệu năng mô hình dưới đây là đánh giá kỹ thuật trước thực nghiệm (guess, chưa có số đo trên bộ ảnh held-out của MatViet).

## Kết luận ngắn

Nếu xét như một sản phẩm cho người khiếm thị, **Gemini** (đặc biệt là các bản multimodal mới và Gemini Live) làm tốt hơn stack dự kiến của MatViet ở đa số khía cạnh. Nếu giữ nguyên thiết kế hiện tại trong `docs/prd.md` và `PROJECT_CONTEXT.md`, đồ án đối mặt rủi ro rất cao bị phản biện: *"Tại sao không gọi thẳng Gemini?"*

---

## 1. Những chỗ Gemini vượt trội hơn stack hiện tại của MatViet

- **Đọc ảnh thực tế xấu (chữ cong, in phun mờ, góc nghiêng, ánh sáng yếu):**
  Stack dự kiến của MatViet dựa vào `Qwen2.5-VL` hoặc `Vintern` kết hợp `PaddleOCR` + `VietOCR`. Trên thực tế, OCR truyền thống thường giảm chất lượng mạnh với hạn sử dụng in chấm (dot-matrix) trên vỏ chai nhựa, lon nước, bề mặt bóng hoặc ảnh rung tay (guess). Gemini multimodal xử lý ảnh nhiễu, hiểu ngữ cảnh tiếng Việt và đọc chữ mờ tốt hơn rõ rệt (guess).
- **Trải nghiệm người dùng (Live so với chụp từng tấm):**
  Trong `docs/prd.md`, mục tiêu độ trễ p95 là `<= 5 giây` cho một lượt chụp. Với người khiếm thị, quy trình: *mở app -> nói câu hỏi -> chụp -> chờ 5 giây -> nghe "không chắc, dịch sang trái" -> chụp lại* khá nặng. Gemini Live (hoặc Be My AI / Seeing AI) cho phép giơ camera và hỏi đáp liên tục theo luồng video, tự hướng dẫn chỉnh góc gần như tức thời.
- **Nhãn sản phẩm và câu hỏi mở:**
  Ở tác vụ đọc nhãn sản phẩm (tên, vị, thông tin bao bì), Gemini có lợi thế lớn nhờ kiến thức nền rộng. MatViet không có lợi thế kỹ thuật nào ở mảng này.
- **Độ phức tạp hệ thống:**
  MatViet dự kiến ghép 4 đến 5 thành phần AI (`Jev` qua OpenRouter + `VLM` + `PaddleOCR` + `VietOCR` + `banknote classifier` tự fine-tune). Càng nhiều model nối tiếp/song song thì càng dễ lỗi, khó giữ p95 `<= 5 giây`, và chi phí vận hành/bảo trì cho 1 người làm trong 12 tuần là rất nặng.

---

## 2. Lỗ hổng nội tại trong thiết kế hiện tại của MatViet

1. **Nguy cơ sập coverage vì cơ chế "hai nguồn phải khớp nhau":**
   Quy tắc trong `CLAUDE.md` ép VLM và module chuyên biệt phải khớp nhau mới được đọc kết quả. Trên ảnh hạn sử dụng chụp khi nhắm mắt (mô phỏng người khiếm thị), `PaddleOCR`/`VietOCR` có khả năng miss hoặc đọc lệch nhiều ca mà VLM đọc đúng (guess). Khi đó verifier sẽ trả về `UNSURE` liên tục, kéo tỷ lệ từ chối thừa vượt trần `20%` (chạm stop threshold trong `docs/brief.md`) và làm ứng dụng khó dùng trong thực tế.
2. **Baseline B1 có nguy cơ bị coi là yếu (strawman):**
   Nếu B1 chỉ dùng một VLM nhỏ (như Qwen2.5-VL bản nhỏ hoặc Vintern) rồi chứng minh B3 (MatViet) tốt hơn B1, kết quả sẽ thiếu sức thuyết phục khi bị so với một frontier VLM như Gemini Flash/Pro gọi thẳng.
3. **Bước phân loại câu hỏi bằng Jev dư thừa và tốn độ trễ:**
   Trong `docs/prd.md`, để phân loại chỉ 3 đến 4 loại câu hỏi (tiền, hạn dùng, nhãn, ngoài phạm vi), hệ thống dự kiến gọi `Jev` qua mạng tới 2 lần (hai thứ tự lựa chọn). Việc này cộng thêm latency vào quỹ 5 giây mà không giải quyết vấn đề cốt lõi. Với người dùng TalkBack/VoiceOver, chọn trực tiếp 3 chế độ (Đọc tiền / Đọc hạn dùng / Đọc nhãn) có thể nhanh và ít lỗi hơn bắt họ nói câu hỏi.
4. **Phạm vi 12 tuần solo quá tải:**
   Ở tuần 0, repo mới có khung `/health` và tài liệu. Một mình vừa liên hệ/phỏng vấn/pilot người khiếm thị, tự chụp và gán nhãn 300 ảnh, fine-tune classifier tiền, xây pipeline OCR + date parser, ghép VLM + Jev, làm web app camera real-time tự chụp 5 frame liên tiếp thì rất dễ vỡ tiến độ.

---

## 3. Chỗ duy nhất Gemini chưa giải quyết triệt để

Gemini mạnh hơn về khả năng nhìn, nhưng vẫn là mô hình sinh xác suất (probabilistic) và không có cam kết cứng về an toàn:

- **Tiền Việt Nam:** 20.000đ và 500.000đ cùng tông xanh, 10.000đ và 200.000đ dễ lẫn dưới ánh sáng vàng, hoặc tờ tiền bị gấp/cắt mất một chữ số `0`. Gemini vẫn có thể đoán tự tin thay vì từ chối (guess).
- **Hạn sử dụng:** Dễ nhầm `DD/MM/YYYY` với `MM/DD/YYYY` (hàng nhập khẩu so với hàng nội địa), hoặc tự điền chữ số bị mờ theo xác suất (guess).
- **Cắt mép (cropping):** Prompt yêu cầu "bị cắt thì đừng đoán" chỉ là soft guardrail, vẫn có tỷ lệ lọt. Kiểm tra bounding box chạm mép bằng code là hard guardrail.

Tuy nhiên, luận điểm này **chỉ đứng vững nếu đo được trên bộ ảnh khó tiếng Việt rằng Gemini gọi thẳng vẫn mắc lỗi nguy hiểm cao (ví dụ > 1%)**. Nếu đo thử mà Gemini Flash/Pro với prompt tốt đã đạt lỗi gần 0% và coverage cao, phần verifier phức tạp của MatViet sẽ mất lý do tồn tại.

---

## 4. Đề xuất điều chỉnh thực tế (kiểm chứng ở tuần 2)

- **Không định vị MatViet như app "thay thế Gemini" cho người khiếm thị.** Thay vào đó, định vị bài toán là: *Selective Prediction và Verification quanh VLM cho miền rủi ro cao tiếng Việt (tiền VND và hạn sử dụng), nhằm kéo lỗi nguy hiểm xuống <= 1% mà không làm sập coverage.*
- **Đưa Gemini vào probe tuần 2 ngay lập tức:**
  1. Chạy thử Gemini (cả gọi thẳng lẫn prompt yêu cầu từ chối) trên một tập nhỏ 30 đến 50 ảnh tiền bị gấp/cắt/mờ và HSD khó để đo lỗi thực tế.
  2. Bắt buộc đưa Gemini vào bảng baseline (B1/B2), thậm chí cân nhắc dùng chính Gemini làm nhánh VLM trong B3 thay vì chỉ dùng VLM nhỏ.
- **Thu hẹp phạm vi để tránh vỡ tiến độ:**
  1. Cân nhắc bỏ tác vụ nhãn sản phẩm nếu không có cơ chế verifier chặt, dồn toàn lực vào tiền VND và HSD.
  2. Bỏ `Jev` nếu không có lý do bắt buộc; thay bằng phân loại cục bộ nhẹ hoặc nút chọn chế độ trực tiếp.

---

## 5. Đánh giá lại bản kế hoạch v2 (sau ADR-004): Có đủ tầm làm DATN không?

Ngày cập nhật: 21/12/2026, sau khi rà lại `WORKLOG.md` (ADR-004), `docs/prd.md` v2 và `docs/project/plan.md`.

### Đủ tầm để làm Đồ án Tốt nghiệp (DATN)
Về mặt thiết kế nghiên cứu và kỹ thuật phần mềm, **bản v2 đủ tầm làm một DATN tốt**, chặt chẽ hơn nhiều so với bản v1 nếu thực hiện đúng kế hoạch:
- **Câu hỏi nghiên cứu sắc và đo được:** kiểm chứng chéo bằng nguồn thứ hai có thực sự giảm lỗi nguy hiểm so với Gemini đã được dặn từ chối, ở cùng mức coverage, hay không.
- **Thiết kế thí nghiệm nghiêm túc:** dùng chung cùng một bản Gemini cho B1, B2 và B3; so sánh bắt cặp kèm bootstrap CI; có ablation (B3 bỏ kiểm tra ảnh); viết PREREG trước khi chạy held-out; tách tập dữ liệu theo từng sản phẩm và từng tờ tiền để tránh rò rỉ dữ liệu; có người gán nhãn thứ hai tính kappa.
- **Có cổng dừng sớm ở tuần 2 (03/01/2027):** tự kiểm tra bằng 40 ảnh khó trước khi đầu tư 10 tuần phát triển.

### 4 rủi ro vẫn cần xử lý thẳng
1. **Kỳ vọng của hội đồng về việc tự train model:** Nhiều hội đồng DATN yêu cầu sinh viên phải tự train hoặc fine-tune mô hình thay vì chỉ gọi API và viết quy tắc. Cần hỏi giảng viên ngay tuần 1; nếu bắt buộc tự train thì không được cắt phần fine-tune model tiền (hoặc phải có model tự train cho phần phát hiện vùng hạn dùng).
2. **Rủi ro kết quả âm ở tuần 2:** Nếu probe 40 ảnh khó cho thấy Gemini gọi thẳng gần như không sai, hoặc OCR yếu quá khiến coverage tụt dưới 60%, cần sẵn sàng xoay trục sớm ở tuần 2 vì kết quả "không cải thiện" thường khó lấy điểm cao khi bảo vệ DATN.
3. **Khối lượng tự chụp và gán nhãn dữ liệu lớn cho 1 người:** Tổng cộng gồm 40 ảnh probe, 200 dev, 200 held-out (ít nhất 50 ảnh nhờ người khác bịt mắt chụp), bộ red-team và bộ ảnh train tiền, tất cả phải tách theo từng sản phẩm/tờ tiền khác nhau. Cần kiểm soát chặt tiến độ thu thập ảnh ở tuần 3 đến tuần 5.
4. **Phụ thuộc người ngoài và lịch Tết:** Việc hẹn 5 đến 8 buổi phỏng vấn người khiếm thị trong 2 tuần cuối năm dương lịch có thể chậm hơn dự kiến, và tuần 7, tuần 8 vướng Tết Nguyên Đán. Không để việc chờ lịch phỏng vấn làm tắc bước chạy probe 40 ảnh ở tuần 2.

### Về `Jev`: Không nên đưa lại vào v2
Quyết định bỏ `Jev` trong ADR-004 là đúng và không nên làm lại, kể cả khi đủ khả năng kỹ thuật:
- Bản v2 đã dùng giao diện **2 nút chế độ** (Hạn dùng / Tiền), không còn câu hỏi tự do bằng giọng nói, nên bài toán phân loại câu hỏi không còn tồn tại.
- Thêm `Jev` chỉ cộng thêm độ trễ vào trần 5 giây, tăng thêm điểm lỗi phụ thuộc OpenRouter, và không đóng góp vào câu hỏi nghiên cứu chính.

### Kết luận thực tế cho giai đoạn G1
Kế hoạch v2 đã đủ tốt để đi tiếp (Go cho G1), chưa cần sửa thiết kế thêm. Hai việc ưu tiên cao nhất ngay lúc này:
1. Hỏi giảng viên hướng dẫn về tiêu chí chấm (đặc biệt là yêu cầu tự train model).
2. Chạy xong probe 40 ảnh khó trên Gemini và OCR ở tuần 2 để lấy số đo thật trước khi chốt bước tiếp theo.
