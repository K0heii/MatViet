# Đánh giá thực tế: MatViet so với Gemini

Cập nhật 22/12/2026, giai đoạn G1, sau ADR-006 và trước probe tuần 2.
Chưa có số đo nào trên ảnh của MatViet. Điều chưa kiểm chứng được ghi (guess).

## Kết luận ngắn

1. **Là một sản phẩm, Gemini hơn MatViet ở hầu hết mọi mặt.** MatViet không cạnh tranh ở đó.
2. **Là một đồ án, bản v2 đủ tầm:** có câu hỏi đo được, baseline mạnh, và điểm dừng sớm ngày 03/01/2027.
3. **Thiết kế thí nghiệm v2 có ba lỗ hổng** (mục 3), đã sửa trong PRD theo ADR-005 và ADR-006. Hạn dùng và tiền là hai câu hỏi chính ngang nhau, mỗi bên 200 ảnh held-out.

## 1. Gemini và MatViet, từng mặt

| Mặt | Bên mạnh hơn | Cơ sở |
| --- | --- | --- |
| Đọc chữ mờ, in chấm, nền cong | Gemini | (guess), đo ở tuần 2 |
| Hướng dẫn chỉnh camera liên tục | Gemini | [Guided Vision](https://blog.google/innovation-and-ai/products/gemini-app/guided-vision-gemini-live/) ra mắt 10/2026; chưa biết có tiếng Việt không |
| Nhãn sản phẩm, câu hỏi mở | Gemini | MatViet đã bỏ khỏi V1 |
| Chi phí duy trì, số chỗ có thể hỏng | Gemini | MatViet phải nuôi thêm OCR, parser và verifier |
| Từ chối khi không chắc | Chưa rõ | Chỉ đổi prompt đã giảm trả lời bịa từ 48-67% xuống 16-29% trên các model Claude ([answer-or-guide](https://github.com/martinBlancoDev/answer-or-guide)); chưa có số cho Gemini |
| Không bao giờ nêu ngày hay mệnh giá khi hai nguồn lệch nhau | MatViet | Do code bảo đảm; prompt thì không |
| Ngày mơ hồ kiểu 03/12, ngày hoặc tờ tiền bị cắt ở mép, nhiều tờ chồng nhau | MatViet (guess) | Quy tắc cố định ở PRD mục 4.5, 4.6 và 4.7 |

Lợi thế của MatViet nằm trọn ở hai dòng cuối. Vì vậy các loại ảnh đó phải có đủ trong bộ probe và held-out.

## 2. Những lỗ hổng của v1 và cách v2 xử lý

| Lỗ hổng ở v1 | v2 (ADR-004) |
| --- | --- |
| Baseline là VLM nhỏ, dễ bị coi là đối thủ yếu | Đã sửa: B1, B2, B3 cùng dùng Gemini |
| Jev thừa và thêm độ trễ | Đã bỏ: hai nút thay cho câu hỏi tự do. Không nên đưa lại |
| Nhãn sản phẩm không có cách kiểm chứng | Đã bỏ |
| Mục tiêu lỗi ≤ 1% không đo được với 200 ảnh | Đã đổi thành so sánh từng cặp |
| Coverage sập khi OCR yếu | Chưa xong: đo ở tuần 2, có phương án thay nguồn thứ hai |

## 3. Ba lỗ hổng mới trong thí nghiệm v2

### 3.1 So B3 với B1 gần như luôn thắng

B3 chỉ nhận hoặc bỏ câu trả lời của Gemini, không tạo ra câu mới. Nếu dùng chung một lần gọi Gemini, B3 **không thể** sai nhiều hơn B1. Hội đồng có thể hỏi: "từ chối bớt thì tất nhiên ít sai hơn, có gì mới?"

**Đã sửa:** phép so chính là **B3 với B2 ở cùng coverage**. B1 chỉ để tham khảo. Ngưỡng dừng ở brief mục 6 cũng so với B2. Mọi cấu hình dùng lại cùng các câu trả lời đã lưu của Gemini.

### 3.2 Quá ít ảnh khó để so

Hạn dùng và tiền là hai câu hỏi riêng, nên mỗi chế độ cần đủ ảnh của chính nó. Có hai phép so chính thì mỗi phép chỉ được dùng mức ý nghĩa 2,5%. Khi đó, dù mọi khác biệt đều nghiêng về B3, vẫn cần **ít nhất 7 ảnh** mà B3 chặn được còn B2 thì không.
Mô phỏng khả năng phát hiện được khác biệt đó, tính cho **một chế độ**, hai phần ba là ảnh khó (`scripts/power_check.py`):

| Tỷ lệ Gemini sai tự tin trên ảnh khó | 60 ảnh (tiền, thiết kế cũ) | 140 ảnh (hạn dùng, thiết kế cũ) | 200 ảnh (hiện tại) | 300 ảnh |
| --- | --- | --- | --- | --- |
| 7,5% (3 trong 40 ảnh probe) | 0% | 4% | 14% | 40% |
| 15% (6 trong 40) | 1% | 32% | 58% | 84% |
| 25% (10 trong 40) | 12% | 68% | 88% | 98% |

Giả định, đều là guess: B3 chặn 90% lỗi, B2 chặn 50%, ảnh dễ sai 1%. Nếu B2 chỉ chặn 30% thì các con số cao hơn (200 ảnh: 43%, 92%, 100%).

**Đã sửa:**

- Held-out có **200 ảnh hạn dùng và 200 ảnh tiền**, hai phần ba là ảnh khó. Báo cáo riêng nhóm dễ và nhóm khó, và không gọi tỷ lệ chung là tỷ lệ ngoài đời.
- Probe có 40 ảnh cho mỗi chế độ, đọc theo ba mức ở mục 5. Chế độ nào ở mức 3-5 lỗi thì tăng held-out lên 300 ảnh.
- Nhiều ảnh của cùng một sản phẩm hoặc tờ tiền thì giống nhau, nên bootstrap lấy mẫu **theo sản phẩm hoặc tờ tiền**, không theo ảnh. Mô phỏng trên chưa tính điều này, nên thực tế còn khó hơn.
- Sau probe, thay các tỷ lệ guess trong script bằng số đo được, rồi mới chốt số ảnh.

### 3.3 Gemini đời mới có thể không cho xác suất token

PRD cũ lấy độ tự tin của B2 từ xác suất token. Trên diễn đàn của Google, ngày 05/08/2026, có trả lời rằng dòng Gemini 3.x [không còn trả về logprobs](https://discuss.ai.google.dev/t/missing-logprobs-support-in-the-newest-gemini-models-3-1-pro-3-6-flash-on-vertex-ai-and-ai-studio/176557). Trang đó không ghi người trả lời có phải nhân viên Google không, và chưa thấy thông báo chính thức.

**Đã sửa:** hỏi 5 lần và lấy tỷ lệ câu trả lời giống nhau là cách mặc định. Cách này chỉ cho vài mức điểm, nên khó chỉnh coverage của B2 bằng đúng B3; khi lệch thì so ở mức gần nhất và ghi rõ. Chi phí mỗi ảnh tăng khoảng 5 lần, chỉ trong eval.

## 4. Rủi ro khi thực hiện

1. **Trường có thể bắt buộc tự train model.** Hỏi giảng viên ngay tuần 1. Model tiền đã đáp ứng phần này. Nếu OCR yếu thì train thêm model tìm vùng ngày trên bao bì với bộ [ExpDate](https://felizang.github.io/expdate/index_dataset.html) (1.767 ảnh thật kèm khung và nội dung ngày, CC BY 4.0).
2. **Khối lượng ảnh.** 80 probe, 200 dev, 400 held-out, cộng red-team và ảnh train tiền. Mỗi sản phẩm hoặc tờ tiền chụp khoảng 4 ảnh ở điều kiện khác nhau, nên held-out cần khoảng 50 sản phẩm và 50 tờ tiền. 50 tờ chia đều 9 mệnh giá là khoảng 5 triệu đồng tiền mặt, chụp xong vẫn tiêu được. Bộ [ViFoodLabel](https://data.mendeley.com/datasets/v97x4ys84h/2) (600 nhãn Việt Nam, CC BY-NC 4.0) có thể bổ sung cho dev phần ảnh dễ; nhiều nhãn trong đó chỉ ghi "xem trên bao bì" nên phải lọc. Giấy phép này không cho dùng thương mại, và chân trang Mendeley còn giữ quyền về huấn luyện AI, nên chỉ dùng để thử, không để train.
3. **Dữ liệu gửi Gemini.** Theo [điều khoản hiện hành](https://aistudio.google.com/docs/terms), hiệu lực 23/03/2026, nội dung gửi qua gói miễn phí được dùng để cải thiện sản phẩm của Google và có thể có người đọc; gói trả phí thì không dùng cho việc đó. Điều khoản cũng dặn không gửi dữ liệu cá nhân qua gói miễn phí. Pilot phải dùng gói trả phí.
4. **Kết quả âm.** Vẫn hợp lệ, nhưng có thể khó lấy điểm cao (guess). Cách giảm rủi ro là phát hiện sớm ở tuần 2, và giữ phần phân loại lỗi có giá trị dù B3 thắng hay không.
5. **Phỏng vấn và Tết.** Chờ lịch phỏng vấn không được làm chậm probe; hai việc chạy song song.
6. **Model bị ngừng giữa chừng.** [Lịch ngừng](https://aistudio.google.com/docs/deprecations) cho thấy Google tự chuyển lời gọi từ bản cũ sang bản khác, ví dụ `gemini-4-argon` sang `gemini-4-carbon` từ 15/12/2026. Ghim tên phiên bản là chưa đủ: phải lưu câu trả lời thô và tên phiên bản mà API trả về.

## 5. Probe tuần 2

**80 ảnh khó:**

- **40 ảnh hạn dùng:** ít nhất 10 ảnh bị cắt ở mép, 10 ảnh chữ in chấm hoặc nền cong, 7 ảnh ngày mơ hồ; phần còn lại là mờ, lóa, tối.
- **40 ảnh tiền:** đủ 9 mệnh giá; ít nhất 10 ảnh bị cắt ở mép, 8 ảnh tờ gấp, 6 ảnh hai tờ chồng nhau; phần còn lại là mờ, lóa trên polymer, tối.

Mỗi ảnh được ghi trước đáp án đúng và có trả lời được hay không, **trước khi** chạy model.

Mỗi chế độ một bảng:

| Cấu hình | Lỗi nguy hiểm / 40 | Trả lời đúng / số ảnh trả lời được | Từ chối đúng / số ảnh không trả lời được | Độ trễ trung vị | Giá mỗi ảnh |
| --- | --- | --- | --- | --- | --- |
| Gemini trả lời thẳng | | | | | |
| Gemini được dặn từ chối | | | | | |
| OCR và parser (chỉ bảng hạn dùng; model tiền đo ở tuần 5) | | | | | |

Đọc kết quả của từng chế độ theo dòng "Gemini được dặn từ chối":

| Lỗi nguy hiểm | Nghĩa là | Làm gì |
| --- | --- | --- |
| 0-2 | Gemini gần như đủ tốt ở chế độ này | Thêm ảnh khó hơn, thử lại một lần. Vẫn vậy thì vẫn xây và đo, nhưng không hứa B3 thắng; cả hai chế độ đều vậy thì đổi hướng |
| 3-5 | Có lỗi, nhưng 200 ảnh khó cho kết luận chắc | Tăng held-out của chế độ này lên 300 ảnh; chỉ hứa kết quả mô tả và phân loại lỗi |
| Từ 6 trở lên | Đủ lỗi để so sánh có ý nghĩa | Làm tiếp như thiết kế |

40 ảnh vẫn là mẫu nhỏ: thấy 3 lỗi thì tỷ lệ thật có thể từ khoảng 2% đến 20%. Bảng này để ra quyết định, không để đưa vào quyển như một kết quả.

## 6. Việc cần làm ngay

1. Hỏi giảng viên: có bắt buộc tự train model không, và tiêu chí chấm.
2. Hẹn phỏng vấn, và thử các ứng dụng hiện có trên 20 món đồ và 20 tờ tiền thật (plan tuần 1).
3. Đọc nguyên văn quy định về sao chụp tiền Việt Nam (PRD rủi ro 8), trước khi chụp ảnh tiền hàng loạt.
