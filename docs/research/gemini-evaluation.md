# Đánh giá thực tế: MatViet so với Gemini

Cập nhật 22/12/2026, giai đoạn G1, sau ADR-008 và trước probe tuần 2.
Chưa có số đo nào trên ảnh của MatViet. Điều chưa kiểm chứng được ghi (guess).

## Kết luận ngắn

1. **Là một sản phẩm, Gemini hơn MatViet ở hầu hết mọi mặt.** MatViet không cạnh tranh ở đó.
2. **Là một đồ án, bản v2 đủ tầm:** có câu hỏi đo được, baseline mạnh, và điểm dừng sớm ngày 03/01/2027.
3. **Thiết kế thí nghiệm v2 có ba lỗ hổng** (mục 3), đã sửa trong PRD theo ADR-005 và ADR-006. Lượt phản biện sau đó (mục 7 và 8) được xử lý trong ADR-007 và ADR-008.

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
| Coverage sập khi OCR yếu | Chưa xong: đo ở tuần 2, có bước train thêm model tìm vùng ngày |

## 3. Ba lỗ hổng mới trong thí nghiệm v2

### 3.1 So B3 với B1 gần như luôn thắng

B3 chỉ nhận hoặc bỏ câu trả lời của Gemini, không tạo ra câu mới. Nếu dùng chung một lần gọi Gemini, B3 **không thể** sai nhiều hơn B1. Hội đồng có thể hỏi: "từ chối bớt thì tất nhiên ít sai hơn, có gì mới?"

**Đã sửa:** phép so chính là **B3 với B2 khi cả hai trả lời cùng số ảnh**, và B2 đi qua cùng bước kiểm tra ảnh và quy tắc code. B1 chỉ để tham khảo. Cổng an toàn ở brief mục 6 cũng so với B2. Mọi cấu hình dùng lại cùng các câu trả lời đã lưu của Gemini.

### 3.2 Quá ít ảnh khó để so

Hạn dùng và tiền là hai câu hỏi riêng, nên mỗi chế độ cần đủ ảnh của chính nó, và mỗi phép so chỉ được dùng mức ý nghĩa 2,5%.
Mô phỏng khả năng phát hiện được khác biệt cho **một chế độ** (`scripts/power_check.py`): mỗi sản phẩm 4 ảnh, hai phần ba là ảnh khó, B2 trả lời cùng số ảnh với B3, kiểm định theo sản phẩm.

| B3 từ chối thừa bao nhiêu câu đúng | Gemini sai tự tin trên ảnh khó | Nguồn thứ hai chặn 90% lỗi | Chặn 75% | Chặn 60% |
| --- | --- | --- | --- | --- |
| 25% | 7,5% | 22% | 7% | 1% |
| 25% | 15% | 72% | 19% | 2% |
| 25% | 25% | 93% | 27% | 2% |
| 60% (OCR yếu) | 7,5% | 11% | 1% | 0% |
| 60% (OCR yếu) | 15% | 28% | 1% | 0% |
| 60% (OCR yếu) | 25% | 42% | 1% | 0% |

Các số trên là cho 300 ảnh (75 sản phẩm hoặc tờ tiền). Giả định khác, đều là guess: 5 câu trả lời khác nhau ở một nửa số lỗi và ở 10% số câu đúng; ảnh dễ sai 1%.
Script cũng kiểm tra chiều ngược lại, khi B3 chỉ từ chối ngẫu nhiên: thắng giả dưới 2,5% khi B3 còn trả lời ít nhất 30% số ảnh, nhưng lên tới 3,8% khi chỉ trả lời 20%. Vì vậy PRD không kết luận thắng thua khi B3 trả lời dưới 30%.

**Điều quan trọng nhất là nguồn thứ hai chặn được bao nhiêu lỗi và có từ chối thừa nhiều không.** Chặn dưới khoảng 75% lỗi thì 300 ảnh vẫn không đủ.
Vì vậy: số ảnh cố định ở 300 mỗi chế độ, còn lời hứa của từng chế độ chốt sau khi đo các tỷ lệ này trên dev (PRD mục 1).

### 3.3 Gemini đời mới có thể không cho xác suất token

PRD cũ lấy độ tự tin của B2 từ xác suất token. Trên diễn đàn của Google, ngày 05/08/2026, có trả lời rằng dòng Gemini 3.x [không còn trả về logprobs](https://discuss.ai.google.dev/t/missing-logprobs-support-in-the-newest-gemini-models-3-1-pro-3-6-flash-on-vertex-ai-and-ai-studio/176557). Trang đó không ghi người trả lời có phải nhân viên Google không, và chưa thấy thông báo chính thức.

**Đã sửa:** hỏi 5 lần và lấy tỷ lệ câu trả lời giống nhau là cách mặc định. Cách này chỉ cho vài mức điểm, nên ở nhóm đồng điểm thì tính số lỗi kỳ vọng để B2 trả lời đúng bằng số ảnh của B3 (PRD mục 1). Chi phí mỗi ảnh tăng khoảng 5 lần (9 lần nếu B2 dùng ảnh biến đổi), chỉ trong eval.

## 4. Rủi ro khi thực hiện

1. **Trường có thể bắt buộc tự train model.** Hỏi giảng viên ngay tuần 1. Model tiền đã đáp ứng phần này. Nếu OCR yếu thì train thêm model tìm vùng ngày trên bao bì với bộ [ExpDate](https://felizang.github.io/expdate/index_dataset.html) (1.767 ảnh thật kèm khung và nội dung ngày, CC BY 4.0).
2. **Khối lượng ảnh.** 80 probe, 200 dev, 600 held-out, cộng red-team và ảnh train tiền. Mỗi sản phẩm hoặc tờ tiền chụp khoảng 4 ảnh ở điều kiện khác nhau, nên held-out cần 75 sản phẩm và 75 tờ tiền. 75 tờ chia đều 9 mệnh giá là khoảng 7,4 triệu đồng tiền mặt, chụp xong vẫn tiêu được. Bộ [ViFoodLabel](https://data.mendeley.com/datasets/v97x4ys84h/2) (600 nhãn Việt Nam, CC BY-NC 4.0) có thể bổ sung cho dev phần ảnh dễ; nhiều nhãn trong đó chỉ ghi "xem trên bao bì" nên phải lọc. Giấy phép này không cho dùng thương mại, và chân trang Mendeley còn giữ quyền về huấn luyện AI, nên chỉ dùng để thử, không để train.
3. **Dữ liệu gửi Gemini.** Theo [điều khoản hiện hành](https://aistudio.google.com/docs/terms), hiệu lực 23/03/2026, nội dung gửi qua gói miễn phí được dùng để cải thiện sản phẩm của Google và có thể có người đọc; gói trả phí thì không dùng cho việc đó. Điều khoản cũng dặn không gửi dữ liệu cá nhân qua gói miễn phí. Vì vậy MatViet gọi Gemini qua OpenRouter, ghim Google Vertex và yêu cầu [không lưu dữ liệu](https://openrouter.ai/docs/guides/features/zdr) (ADR-010); nếu gọi thẳng Gemini API thì pilot phải dùng gói trả phí.
4. **Kết quả âm.** Vẫn hợp lệ, nhưng có thể khó lấy điểm cao (guess). Cách giảm rủi ro là phát hiện sớm ở tuần 2, và giữ phần phân loại lỗi có giá trị dù B3 thắng hay không.
5. **Phỏng vấn và Tết.** Chờ lịch phỏng vấn không được làm chậm probe; hai việc chạy song song.
6. **Model bị ngừng giữa chừng.** [Lịch ngừng](https://aistudio.google.com/docs/deprecations) cho thấy Google tự chuyển lời gọi từ bản cũ sang bản khác, ví dụ `gemini-4-argon` sang `gemini-4-carbon` từ 15/12/2026. Ghim tên phiên bản là chưa đủ: phải lưu câu trả lời thô và tên phiên bản mà API trả về.

## 5. Probe tuần 2

**80 ảnh khó,** cách chụp, số lượng từng loại và cách ghi nhãn ở `docs/research/photo-recipe.md`. Tóm tắt:

- **40 ảnh hạn dùng:** ít nhất 10 ảnh bị cắt ở mép, 10 ảnh chữ in chấm hoặc nền cong, 7 ảnh ngày mơ hồ; phần còn lại là mờ, lóa, tối.
- **40 ảnh tiền:** đủ 9 mệnh giá; ít nhất 10 ảnh bị cắt ở mép, 8 ảnh tờ gấp, 6 ảnh hai tờ chồng nhau; phần còn lại là mờ, lóa trên polymer, tối. Ít nhất 10 ảnh do người bịt mắt cầm tiền trên tay chụp.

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
| 0-2 | Gemini gần như đủ tốt ở chế độ này | Chế độ này không đạt điều kiện B. Vẫn xây và đo, nhưng không hứa B3 thắng; cả hai chế độ đều vậy thì theo bảng quyết định ở brief mục 6 |
| Từ 3 trở lên | Còn lỗi để nguồn thứ hai chặn | Làm tiếp; lời hứa chốt theo bộ dev |

40 ảnh vẫn là mẫu nhỏ: thấy 3 lỗi thì tỷ lệ thật có thể từ khoảng 2% đến 20%. Bảng này để ra quyết định, không để đưa vào quyển như một kết quả.

## 6. Việc cần làm ngay

1. Hỏi giảng viên: có bắt buộc tự train model không, và tiêu chí chấm.
2. Hẹn phỏng vấn, và thử các ứng dụng hiện có trên 20 món đồ và 20 tờ tiền thật (plan tuần 1).
3. Viết và khóa tiêu chí chụp ảnh khó, trước khi chụp probe.

## 7. Phản biện thiết kế trước khi xây (Adversarial review, 22/12/2026)

Các lỗ hổng tìm thấy khi rà PRD v2.1, `scripts/power_check.py` và các thay đổi dự kiến (Part 3), xếp từ nghiêm trọng nhất xuống thấp hơn.

### 7.1 Hai nguồn cùng khớp nhưng vẫn đọc sai nghiêm trọng trên bao bì thực tế ghi `YY/MM/DD` kèm nhãn `HSD`

- **Chỗ sai:** Part 2 (4.5): `Có nhãn tiếng Việt: "HSD", "Hạn sử dụng", "Hạn dùng" | Đọc ngày trước, tháng sau` kết hợp Part 3: `Day-first reading applies only to a date next to a Vietnamese label, not to every date in the photo.` và `Rules are added for 2-digit years, dates without separators, and lot numbers.`
- **Ví dụ cụ thể:** Hôm nay là `22/12/2026`. Một sản phẩm Hàn Quốc, Nhật Bản, Trung Quốc có tem phụ tiếng Việt (hoặc hàng nội địa in phun kiểu `YY.MM.DD` / `YYMMDD`) in `HSD: 25.12.28` hoặc `HSD: 260128` (hết hạn ngày 28/12/2025 hoặc 28/01/2026, đã quá hạn gần một năm). Áp luật ngày trước cộng năm 2 chữ số, cả OCR+parser lẫn Gemini (theo ngữ cảnh tiếng Việt) đều đọc thành `25/12/2028` hoặc `26/01/2028`, khớp cả `raw text`, `date` và `kind` (`expiry`). App nói với người mù: **"Còn hạn đến ngày 25 tháng 12 năm 2028"**.
- **Hậu quả:** Vi phạm trực tiếp Contract #1. Người khiếm thị dùng sản phẩm đã hết hạn dài ngày dù cả hai nguồn đồng thuận tuyệt đối.
- **Cách sửa nhỏ nhất:** Với mọi chuỗi có năm 2 chữ số (`XX/YY/ZZ` hoặc `XXYYZZ`) mà cả số đầu lẫn số cuối đều nằm trong khoảng năm hợp lệ (ví dụ `20` đến `35`, tức có thể hiểu là `YY/MM/DD` lẫn `DD/MM/YY`), parser bắt buộc coi là ngày mơ hồ và từ chối (`UNSURE`), kể cả khi nằm cạnh chữ `HSD`.
- **Độ chắc chắn:** high. Kiểm chứng bằng cách khảo sát 50 sản phẩm tại siêu thị/tạp hóa Việt Nam (đặc biệt mì gói, snack, mỹ phẩm, sữa nhập khẩu có tem phụ tiếng Việt) để đo tỷ lệ in `YY.MM.DD` / `YYMMDD`.

### 7.2 B3 được hưởng loạt rule code tất định mà B2 không có, làm phép so chính bị nhiễu biến (confounded)

- **Chỗ sai:** Part 3: `B2 gets the same image quality check as B3, so the only difference is the second source.` đối chiếu với Part 1: `B2, B1 cộng ngưỡng tự tin: cùng câu trả lời với B1, nhưng từ chối khi tỷ lệ giống nhau trong 5 lần dưới ngưỡng.` và Part 2: `Còn hạn hay hết hạn: code so ngày đã kiểm chứng với hôm nay (src/clock.py).`
- **Ví dụ cụ thể:** Trên bộ held-out có các ảnh `EXP 03/12/2027` không nhãn tiếng Việt, ảnh có ngày không nhãn, ảnh `NSX` không kèm `HSD`, hoặc ảnh cần tính toán lịch `còn hạn/hết hạn`. B2 chỉ dựa vào prompt trên Gemini nên vẫn đoán sai 8 ảnh dù 5/5 lần giống nhau; B3 chặn sạch 8 ảnh đó bằng **code rule áp trên kết quả** (parser từ chối ngày mơ hồ/không nhãn, luật `12 tháng từ NSX`, `src/clock.py`), hoàn toàn không cần đến nguồn thứ hai (OCR hay model tiền).
- **Hậu quả:** Vi phạm Contract #4. Kết quả thí nghiệm sẽ gán nhầm lợi ích của lớp rule tất định (có thể bọc trực tiếp quanh B2 mà không cần model thứ hai) cho OCR hoặc model tiền, dẫn tới kết luận sai lệch.
- **Cách sửa nhỏ nhất:** Cho B1 và B2 xuất cùng schema cấu trúc `(raw_text, date, kind)` và đi qua **cùng bộ post-processing rule bằng code** như B3 (`src/clock.py`, từ chối ngày mơ hồ, ngày không nhãn, định dạng ngoài danh sách, nhiều tờ tiền), để khác biệt duy nhất giữa B2 và B3 thực sự là nguồn thứ hai (và khung chạm mép của nó).
- **Độ chắc chắn:** high. Có thể kiểm chứng ngay bằng cách thêm một nhánh ablation `B2 + code rules` trên dev.

### 7.3 B2 bị đánh tụt sức mạnh do lấy câu trả lời lần 1 và ghép coverage bằng chọn ngẫu nhiên trên nhóm điểm bị trùng

- **Chỗ sai:** Part 1: `B2, B1 cộng ngưỡng tự tin: cùng câu trả lời với B1, nhưng từ chối khi tỷ lệ giống nhau trong 5 lần dưới ngưỡng.` cùng Part 3: `B2's confidence: two options are tried in the probe, 5 calls on the same photo, or 5 slightly shifted or zoomed copies... New Gemini versions no longer accept a temperature setting.` và `Coverage is matched exactly. Inside a group of photos with the same B2 score, the expected errors of a random pick are used. Matching uses all photos, not only answerable ones.`
- **Ví dụ cụ thể:** (a) Với 5 ảnh crop/zoom nhẹ, Gemini trả về `[12/03/2028, 12/03/2027, 12/03/2027, 12/03/2027, 12/03/2027]`. Nếu "tỷ lệ giống nhau" tính theo mode (`4/5`), B2 vẫn giữ câu trả lời sai của lần 1 (`12/03/2028`) thay vì majority vote (`12/03/2027`); còn định nghĩa "tỷ lệ giống nhau" (theo mode hay theo lần 1) chưa được nêu rõ. (b) Khi Gemini không nhận `temperature`, 5 lần trên cùng 1 ảnh có thể cho đồng thuận `5/5` ở 170/200 ảnh; nếu B3 trả lời 100/200 ảnh, B2 buộc phải **rút thăm ngẫu nhiên 100/170 ảnh** trong nhóm `5/5`, biến B2 thành tung đồng xu thay vì ngưỡng tự tin. (c) Tỷ lệ rút thăm `p` phụ thuộc vào `coverage(B3)` tính trên toàn held-out, làm phá vỡ tính độc lập giữa các item trong permutation test; đồng thời việc khớp coverage trên **tất cả ảnh** (gồm cả ảnh không trả lời được) mâu thuẫn với định nghĩa coverage ở Part 1 Metric #2 (`tỷ lệ ảnh trả lời được`).
- **Hậu quả:** B2 bị làm yếu một cách thiếu công bằng (vi phạm Contract #4), và phép kiểm định hoán vị bị sai lệch p-value do ngưỡng khớp coverage được cố định từ toàn bộ tập held-out.
- **Cách sửa nhỏ nhất:** (1) Định nghĩa B2 dùng **majority vote** của 5 lần gọi (hòa thì từ chối), và ghi rõ điểm tự tin là tỷ lệ của phương án đa số. (2) Nếu phương án 5 lần cùng ảnh có tỷ lệ điểm `5/5` cao hơn coverage của B3 trên dev, bắt buộc dùng phương án biến đổi ảnh (shift/zoom/nhiễu nhẹ) để có phân bố điểm tự tin phân giải tốt. (3) Trong permutation test theo item, tính lại điểm khớp coverage (và kỳ vọng tie-breaking) **bên trong từng lần hoán vị**, đồng thời báo cáo rõ phân tách giữa *overall answer rate* (dùng để khớp B2/B3) và *answerable coverage* (Metric #2).
- **Độ chắc chắn:** high cho lỗi thiết kế B2 và tính thống kê; medium cho mức độ dính trần `5/5` (sẽ xác định ngay trong probe tuần 2).

### 7.4 `scripts/power_check.py` mô phỏng sai giả định thống kê, dẫn tới nguy cơ thí nghiệm không đủ lực (underpowered)

- **Chỗ sai:** `scripts/power_check.py`: `B3_CATCHES = 0.9`, `for i in range(photos): ... b3, b2 = random.random() < B3_CATCHES, random.random() < b2_catches`, `sign_test(wins, losses) <= ALPHA` đối chiếu với Part 1: `Mỗi sản phẩm hoặc tờ tiền chụp khoảng 4 ảnh ở điều kiện khác nhau, nên held-out cần khoảng 50 sản phẩm và 50 tờ tiền.` và Part 3: `The main test is a permutation test by item (product or banknote), not by photo.` và `The number of held-out photos is set from dev results: 200 to 300 per mode.`
- **Ví dụ cụ thể:** Held-out có 200 ảnh nhưng chỉ có **50 sản phẩm/tờ tiền** (4 ảnh/item). Nếu 4 ảnh của cùng một lon in chữ chấm mờ đều lỗi cùng kiểu (tương quan nội cụm rho = 0,5), cỡ mẫu hiệu dụng chỉ còn khoảng `200 / (1 + 3 * 0.5) = 80` ảnh. Ngoài ra, `power_check.py` giả định B2 và B3 bắt lỗi **độc lập nhau**, trong khi thực tế các lỗi B2 bắt được (ảnh mờ, nhập nhằng khiến Gemini dao động) trùng phần lớn với các lỗi B3 bắt được, làm số cặp bất đồng `(wins, losses)` giảm mạnh. Cuối cùng, ước lượng cỡ mẫu từ 100 ảnh dev (chỉ ~25 item, lại chính là tập dùng để chỉnh prompt và chọn phương án B2) sẽ bị thiên lệch lạc quan (overfitting bias).
- **Hậu quả:** `power_check.py` thổi phồng statistical power lên quá cao so với thực tế. Thí nghiệm có nguy cơ cao kết thúc ở tuần 8 với khoảng tin cậy rộng chứa 0, không kết luận được gì dù đã chụp 400 đến 600 ảnh.
- **Cách sửa nhỏ nhất:** Viết lại `power_check.py` mô phỏng theo **cụm item** (50 đến 75 item, 4 ảnh/item, kiểm tra độ nhạy với rho trong `{0.3, 0.5, 0.7}`), thêm tham số tương quan dương giữa khả năng bắt lỗi của B2 và B3, chạy đúng **item-level permutation test** bên trong mô phỏng, và hạ `B3_CATCHES` xuống kịch bản thận trọng (`0.6` đến `0.75`). Khi ước lượng từ dev, dùng cận dưới tin cậy hoặc cross-validation trên dev thay vì điểm ước lượng thô.
- **Độ chắc chắn:** high. Sửa trực tiếp `scripts/power_check.py` và chạy lại là kiểm chứng được ngay.

### 7.5 Part 3 yêu cầu cả hai nguồn trả về một bộ đơn `(raw text, date, kind)` và khớp cả `raw text`, phá vỡ bao bì có cả `NSX` lẫn `HSD` và làm hỏng Test 20

- **Chỗ sai:** Part 3: `Both sources return the raw text, the date and its kind (expiry, production, unknown). All must match.` đối chiếu với Part 2 Test 20: `OCR đọc "HAN SU DUNG 05/04/2027", và "Hạn sử dụng 05/04/2027" ở dạng Unicode tách dấu (NFD) -> Cả hai ra cùng ngày 05/04/2027, mã ANSWERED`.
- **Ví dụ cụ thể:** (a) Phần lớn hộp sữa, mì gói, đồ hộp Việt Nam in `NSX: 12/03/2026` và `HSD: 12/03/2027` nằm sát nhau trên cùng một khung tem. Thiết kế không quy định khi ảnh có **từ 2 ngày trở lên** thì từng nguồn chọn ngày nào để trả về, hay xử lý thế nào nếu `NSX` chạm mép ảnh còn `HSD` nằm trọn trong ảnh. (b) Trên Test 20, bao bì in `"Hạn sử dụng: 05/04/2027"`: Gemini thường giữ nguyên dấu và dấu hai chấm (`"Hạn sử dụng: 05/04/2027"`), còn OCR trả `"HAN SU DUNG 05/04/2027"` hoặc chỉ `"05/04/2027"`. Yêu cầu `raw text` phải khớp sẽ biến ca đúng thành `UNSURE`, làm fail Test 20 và kéo coverage sập.
- **Hậu quả:** Vi phạm Contract #3 (lập trình viên phải tự đoán luật chọn ngày và chuẩn hóa `raw text`), đồng thời làm coverage trên ảnh dễ tụt mạnh vì sai khác dấu câu/dấu tiếng Việt giữa Gemini và OCR.
- **Cách sửa nhỏ nhất:** Quy định mỗi nguồn trả về **danh sách** các ngày tìm thấy `[(date_tokens, parsed_date, kind, bbox)]` kèm luật chọn tường minh: ưu tiên ngày `expiry`; có từ 2 ngày `expiry` khác nhau thì `UNSURE`; luật chạm mép chỉ kiểm tra `bbox` của ngày được chọn. Verifier chỉ yêu cầu khớp `(parsed_date, kind)` và chuỗi ký tự ngày đã chuẩn hóa (bỏ nhãn, khoảng trắng, dấu phân cách, chỉ giữ dãy số gốc), không so khớp nguyên văn `raw text` chứa nhãn.
- **Độ chắc chắn:** high. Kiểm chứng trực tiếp bằng Test 20 và 10 ảnh hộp sữa/mì gói thật có cả `NSX` và `HSD`.

### 7.6 Xung đột và khoảng trống trong luật `"12 months from production date"`, ngày không nhãn, và `NSX`-only (vi phạm Contract #2 và #3)

- **Chỗ sai:** Part 3: `"12 months from production date" is checked before any other date rule.` và `A date with no label is refused, but the app says it saw that date and does not know if it is production or expiry.` cùng Part 2 Test 11 (`"Tôi không chắc", đọc nguyên các con số`) và Test 12 (`Chỉ thấy "NSX: 01/06/2026" | Nói đó là ngày sản xuất | Không kết luận còn hạn`).
- **Ví dụ cụ thể:**
  1. Chai nước mắm/tương ớt in trên thân nhãn `"HSD: 12 tháng kể từ ngày sản xuất"` đồng thời in phun rõ ở cổ chai `"HSD: 15/06/2027"`. Kiểm tra luật `"12 tháng kể từ NSX"` *trước mọi luật khác* sẽ chặn hoặc ghi đè luôn hạn sử dụng tường minh. Ngược lại, nếu nhãn in `"HSD: 12 tháng kể từ NSX"` và cổ chai chỉ in một ngày không có tiền tố `"01/06/2026"` (vốn là HSD đã hết hạn), tự động cộng 12 tháng sẽ biến đồ hết hạn thành `01/06/2027` ("còn hạn"). Thiết kế cũng không ghi rõ luật này **trả ra kết quả gì** (cộng ngày hay từ chối?).
  2. Ở ảnh ngày không nhãn hoặc ngày mơ hồ (Test 11), nếu OCR đọc `03/12/2027` còn Gemini đọc `08/12/2027`, thiết kế không nói rõ **đọc con số của nguồn nào** hay cấm đọc số khi hai nguồn lệch nhau.
  3. Test 12 (`Chỉ thấy "NSX: 01/06/2026"`) **không có mã kết thúc** trong bảng `Phương án dự phòng` (là `ANSWERED`, `UNSURE`, hay mã riêng?), nên lập trình viên phải tự đoán và không rõ nó có được tính vào coverage không.
- **Hậu quả:** Vi phạm Contract #2 (nguy cơ đọc ra con số chưa được hai nguồn khớp ở ca `UNSURE`), vi phạm Contract #3 (mơ hồ mã kết thúc và hành vi luật), và tạo rủi ro đọc sai đồ hết hạn thành còn hạn.
- **Cách sửa nhỏ nhất:** (1) Chỉ áp dụng nhánh `"X tháng/ngày/năm kể từ NSX"` khi **không có** ngày `expiry` tường minh trong ảnh; trong V1 luôn trả `UNSURE` kèm thông báo đọc thấy quy tắc tương đối (không tự cộng tháng trừ khi cả hai nguồn khớp cả `NSX` có nhãn tường minh lẫn thời hạn). (2) Quy định cứng trong code: ở mọi ca `UNSURE` (không nhãn, mơ hồ), chỉ được đọc nguyên con số khi cả hai nguồn khớp đúng chuỗi chữ số đó; lệch số thì chỉ nói `"Tôi không chắc"`. (3) Gán mã kết thúc tường minh cho Test 12 (ví dụ `UNSURE`, không tính vào `ANSWERED`).
- **Độ chắc chắn:** high. Kiểm chứng ngay bằng bảng chân trị trạng thái của verifier.

### 7.7 Luồng bước 3 sang bước 4 vẫn gửi ảnh người/không có vật lên Gemini, và thứ tự `ordered list` chưa giải quyết xung đột giữa Test 16 và luật chạm mép

- **Chỗ sai:** Part 2 (4.4): `3. Nguồn thứ hai chạy: OCR và parser ngày, hoặc model tiền. Kiểm tra vùng cần đọc có chạm mép không. 4. Ảnh đạt mới được gửi tới Gemini.`, bảng dự phòng: `Ảnh đạt nhưng cả hai nguồn đều không thấy ngày hoặc tờ tiền nào | NOT_FOUND`, Test 8 (`Nút Tiền, ảnh chỉ có một người -> NOT_FOUND`), Test 16 (`ảnh có hai tờ chồng lên nhau -> UNSURE`), và Part 3: `Exit codes are decided by one ordered list; the first match wins.`
- **Ví dụ cụ thể:**
  1. Người khiếm thị bấm nút Tiền nhưng chĩa camera trúng mặt người đối diện hoặc CCCD trên bàn (Test 8). Model tiền chạy cục bộ ở bước 3 thấy 0 tờ tiền, nhưng bước 4 **vẫn gửi bức ảnh đó lên máy chủ Gemini ở nước ngoài**, dù kể cả Gemini có nhìn nhầm thành tiền thì verifier vẫn bắt buộc từ chối (không bao giờ ra `ANSWERED`).
  2. Ảnh có hai tờ tiền chồng lên nhau (Test 16) và một trong hai tờ chạm mép ảnh. Nếu trong `ordered list` mã `RETAKE` (chạm mép) đứng trước `UNSURE` (nhiều hơn 1 tờ), app sẽ đọc "dịch sang trái" thay vì "tôi thấy nhiều hơn một tờ, hãy đưa từng tờ một", phá Test 16.
- **Hậu quả:** Rò rỉ ảnh riêng tư (mặt người, giấy tờ) lên API nước ngoài hoàn toàn vô ích, tăng chi phí và độ trễ ở ứng dụng thực tế, và gây mâu thuẫn giữa luật ưu tiên exit code với Test 16.
- **Cách sửa nhỏ nhất:** Ở luồng ứng dụng thật, dừng ngay sau bước 3 (**không gọi Gemini**) nếu nguồn thứ hai thấy 0 đối tượng (trả `NOT_FOUND`) hoặc thấy >= 2 tờ tiền (trả `UNSURE` với câu nhắc tách tờ); đặt điều kiện `>= 2 tờ tiền` đứng **trước** điều kiện chạm mép trong `ordered list`. Việc gọi Gemini trên ảnh mà nguồn 2 không thấy chỉ chạy trong pipeline offline eval cho B1/B2.
- **Độ chắc chắn:** high. Kiểm chứng bằng trace trực tiếp từng bước của 4.4 với Test 8 và Test 16.

### 7.8 Thay đổi ở Part 3 ("mọi tờ tiền chạm mép đều chụp lại") mâu thuẫn với Test 3, có nguy cơ đánh sập coverage ở người mù, và bỏ lọt che khuất bằng tay/nếp gấp giữa khung hình

- **Chỗ sai:** Part 3: `Any banknote touching the photo edge is a retake, even if one denomination number is intact.` mâu thuẫn trực tiếp với Part 2 Test 3: `Tờ 200.000đ chạm mép, còn một số mệnh giá nguyên vẹn | "Hai trăm nghìn đồng" | Đúng mệnh giá, mã ANSWERED`.
- **Ví dụ cụ thể:** (a) Tiền polymer Việt Nam có tỷ lệ dài hẹp (500.000đ dài 152mm x 65mm). Khi người mù cầm tiền trên một tay và giơ điện thoại dọc cách 25-30cm bằng tay kia, đầu tờ tiền hoặc bàn tay giữ mép tờ tiền cực kỳ dễ chạm mép khung hình; nếu đưa ra xa 50cm để lọt trọn khung thì chữ số bị nhỏ/mờ, trượt bước kiểm tra độ mờ -> kẹt vòng lặp 3 lần ở 4.8. Hơn nữa không có định nghĩa ngưỡng pixel/tỷ lệ cho "touching the photo edge" trên box của detector (YOLO thường dự đoán box hơi rộng chạm viền ảnh). (b) Ngược lại, một tờ 200.000đ hoặc 500.000đ bị **gấp đôi** hoặc bị **ngón cái che mất một chữ số 0** nhưng nằm gọn giữa khung hình (không chạm mép) dưới ánh sáng vàng vẫn vượt qua luật chạm mép hoàn toàn.
- **Hậu quả:** Mâu thuẫn trực tiếp với acceptance test hiện có; rủi ro coverage tiền sập dưới sàn 60% trong sử dụng thật; tạo cảm giác an toàn giả khi bỏ sót dạng che khuất phổ biến nhất ở người mù (tay cầm và tờ tiền gấp).
- **Cách sửa nhỏ nhất:** Xóa hoặc cập nhật Test 3 cho khớp Part 3; định nghĩa rõ ngưỡng chạm mép theo % kích thước ảnh (ví dụ `< 1%` tính từ viền); kiểm chứng tỷ lệ `RETAKE` của luật này ngay trên 40 ảnh tiền probe tuần 2 (bắt buộc gồm ảnh người bịt mắt cầm tiền trên tay) trước khi khóa luật, và bổ sung kiểm tra tỷ lệ khung hình (`aspect ratio`) hoặc diện tích tối thiểu của box tờ tiền để bắt trường hợp tiền gấp đôi/quá xa.
- **Độ chắc chắn:** high cho mâu thuẫn Test 3 và thiếu ngưỡng pixel; medium cho mức giảm coverage thực tế (sẽ chốt bằng probe tuần 2).

### 7.9 Khái niệm `"next to a Vietnamese label"` và danh sách định dạng ngày ở Part 3 còn thiếu quy tắc tất định, dễ gây va chạm với số lô (lot number) và định dạng phổ biến

- **Chỗ sai:** Part 3: `Day-first reading applies only to a date next to a Vietnamese label, not to every date in the photo.` và `Rules are added for 2-digit years, dates without separators, and lot numbers. Any format not listed is refused.` đối chiếu Part 2 (4.5): `Không có chữ tiếng Việt và cả hai cách đọc ngày tháng đều hợp lệ | "Tôi không chắc"`.
- **Ví dụ cụ thể:**
  1. Trên hộp sữa/chai nước Việt Nam, dòng `"HSD:"` in sẵn trên vỏ hộp còn ngày phun `"12/03/2027"` lại nằm cách 2cm, lệch dòng hoặc xoay ngang. Không có định nghĩa hình học nào cho `"next to"` (cùng dòng? khoảng cách bao nhiêu theo chiều cao chữ?), khiến lập trình viên phải tự đoán.
  2. Với `"EXP 25/03/2027"` (không nhãn tiếng Việt, nhưng `25 > 12` nên chỉ có 1 cách đọc hợp lệ): Part 2 (4.5) cho phép đọc, còn câu chữ Part 3 (`Day-first reading applies only to a date next to a Vietnamese label`) dễ bị hiểu là từ chối.
  3. Định dạng `YYYY/MM/DD` (`2027.03.12`, rất phổ biến trên hàng Nhật/Hàn và một số hộp sữa tại VN) và tháng viết chữ (`12 MAR 2027`) chưa thấy liệt kê, nên sẽ bị từ chối sạch theo `Any format not listed is refused`. Ngược lại, cho phép ngày không dấu phân cách 6 chữ số (`120327`) dễ bắt nhầm **số lô 6 chữ số** không có tiền tố `"LOT"` in cạnh khu vực `"HSD"` (ví dụ `150827` ngay dưới nhãn `"HSD"` khi ngày thật bị mờ).
- **Hậu quả:** Vi phạm Contract #3 (nhiều cách diễn giải khi cài đặt), giảm coverage oan trên định dạng hợp lệ, hoặc đọc nhầm số lô thành hạn sử dụng (vi phạm Contract #1).
- **Cách sửa nhỏ nhất:** Viết bảng đặc tả chính thức các định dạng được phép (bổ sung tường minh `YYYY/MM/DD` và trường hợp `DD > 12` không cần nhãn VN), định nghĩa `"next to"` bằng công thức tọa độ trên bounding box OCR (ví dụ cùng dòng bên phải trong khoảng <= 3 lần chiều cao chữ, hoặc ngay phía dưới trong khoảng <= 2 lần chiều cao chữ), và **từ chối mọi chuỗi 6 chữ số không dấu phân cách** trừ khi đứng liền kề một nhãn `HSD`/`EXP` tường minh và không có số ngày khác trong ảnh.
- **Độ chắc chắn:** high. Kiểm chứng bằng bộ unit test biên cho parser ngay ở tuần 4.

### 7.10 Thiên lệch thu thập dữ liệu một người chụp (domain shift) và cơ chế "thêm ảnh khó hơn rồi thử lại" ở tuần 2 làm giảm giá trị ngoại suy của thí nghiệm

- **Chỗ sai:** Part 1 (Chốt vào CN 03/01/2027): `Nếu chưa đạt, thêm ảnh khó hơn và thử lại một lần.` cùng Part 1 (Bộ dữ liệu): `Ở mỗi chế độ, ít nhất 50 ảnh held-out do người khác chụp, bịt mắt, bằng điện thoại khác.` và `Nhóm dễ và nhóm khó được báo cáo riêng`.
- **Ví dụ cụ thể:** (a) Nếu Gemini chỉ sai 1-2/40 ảnh probe, tác giả chủ động tạo thêm ảnh cực khó cho tới khi Gemini sai >= 3 ảnh (peeking / selection bias để hợp thức hóa giả thuyết rằng Gemini cần verifier). (b) 150/200 ảnh held-out (75%), toàn bộ 200 ảnh dev và toàn bộ tập train model tiền đều do chính An chụp (nhiều khả năng cùng điện thoại, cùng phòng, cùng nền bàn, cùng hiểu biết nội bộ về ngưỡng kiểm tra ảnh). Model tiền rất dễ học ăn khớp với môi trường chụp của An nên đạt điểm cao trên 150 ảnh của An nhưng tụt mạnh trên 50 ảnh của người khác, trong khi báo cáo chỉ tách `dễ/khó`, không tách theo `người chụp`. (c) Ngay cả 50 ảnh "bịt mắt" cũng là người sáng mắt bịt mắt (vẫn nhớ vị trí tem/tờ tiền trước khi bịt), khác hành vi thật của người khiếm thị.
- **Hậu quả:** Kết quả trên held-out có nguy cơ đẹp giả tạo cho model tiền (vì cùng miền chụp với tập train) và phóng đại lỗi của Gemini trên các tình huống nhân tạo không đại diện cho người dùng thật.
- **Cách sửa nhỏ nhất:** (1) Đóng băng tiêu chí chụp ảnh khó của probe trước khi chạy; nếu chạy lần 2 phải ghi rõ là tập mở rộng với quy trình chụp mới, không gộp chọn lọc để qua cổng B. (2) Bắt buộc báo cáo tách biệt kết quả held-out giữa nhóm `150 ảnh An chụp` và nhóm `50 ảnh người khác chụp bằng điện thoại khác`. (3) Với tập train model tiền, bắt buộc chụp trên nhiều điện thoại, nhiều mặt nền và nhiều nguồn sáng khác nhau (trắng/vàng/tự nhiên) để không overfit môi trường của An.
- **Độ chắc chắn:** high cho rủi ro lệch miền dữ liệu; medium cho độ lớn chênh lệch thực tế (kiểm chứng ngay khi tách báo cáo theo người chụp trên dev/held-out).

### 7.11 Cổng kiểm duyệt pilot mâu thuẫn với mục tiêu an toàn, và phương án dự phòng "VLM khác hãng" phá vỡ câu hỏi nghiên cứu

- **Chỗ sai:** Part 1 (`Ngưỡng dừng trước pilot`): `Không đưa một chế độ cho người dùng pilot nếu... B3 không ít lỗi nguy hiểm hơn B2 ở cùng coverage`; Part 3: `The pilot gate changes from "at most 2 errors" to "at most 3% of spoken answers are wrong".`; Part 2 (`Pilot`): `Tổng số quyết định đúng bằng MatViet ở vòng 1 không thấp hơn khi dùng ứng dụng người tham gia đang dùng.`; và Part 2 (`Nguồn thứ hai có đủ mạnh không`): `Vẫn chưa đạt thì thay OCR bằng một VLM khác hãng.`
- **Ví dụ cụ thể:**
  1. Trên held-out, B3 đạt **0 lỗi nguy hiểm**, còn B2 có 3 lỗi nguy hiểm -> khác biệt chưa đạt p <= 0,025 -> chế độ đó **bị chặn không cho pilot** dù B3 hoàn toàn không sai câu nào. Ngược lại, cổng Part 3 (`<= 3% of spoken answers`) nếu B3 trả lời 100 ảnh sẽ cho phép tối đa 3 lỗi nguy hiểm (cận trên 95% lên tới ~8,5%) trên bộ ảnh 2/3 khó vốn không phản ánh tỷ lệ ngoài đời.
  2. Trong pilot vòng 1 (3 người x 3 lượt = 9 lượt/chế độ), app người dùng đang dùng trả lời đúng 8 lượt và **sai nguy hiểm 1 lượt**; MatViet trả lời đúng 7 lượt, từ chối an toàn 2 lượt và **0 lỗi nguy hiểm**. Theo Điều kiện 3 (`7 < 8`), MatViet **bị dừng trước vòng 2** dù an toàn hơn. Điều kiện này cũng ngầm giả định mọi người khiếm thị tham gia pilot đều đang dùng sẵn một ứng dụng AI đọc hạn dùng/tiền.
  3. Nếu OCR yếu và chuyển sang **VLM khác hãng**, nguồn thứ hai không còn là "khác loại" (trở thành ensemble 2 VLM cùng loại có lỗi tương quan), mất luôn bounding box cho luật chạm mép 4.6, và nhân đôi chi phí, độ trễ cũng như rủi ro gửi ảnh lên hai dịch vụ nước ngoài.
- **Hậu quả:** Cổng dừng hoạt động ngược với triết lý `cost_wrong >> cost_refuse`; fallback #2 làm mất tính nhất quán giữa triển khai và câu hỏi nghiên cứu cốt lõi (Contract #4).
- **Cách sửa nhỏ nhất:** (1) Tách riêng **cổng an toàn để pilot** (0 vi phạm ràng buộc cứng, coverage >= 60%, tỷ lệ lỗi B3 <= B2 về mặt trị số và không vượt ngưỡng lỗi tối đa quy định) khỏi **kết quả kiểm định thống kê** (p <= 0,025). (2) Sửa Điều kiện 3 vòng 1 pilot thành: số lỗi nguy hiểm của MatViet ít hơn hoặc bằng ứng dụng đối chứng (và tỷ lệ hoàn thành sau tối đa 3 lần chụp đạt sàn tối thiểu), kèm quy định khi người tham gia không dùng ứng dụng AI nào (so với Gemini hoặc ghi nhận không đối chứng). (3) Bỏ fallback "VLM khác hãng" khỏi thiết kế này (nếu bắt buộc đổi sau tuần 2 thì ghi nhận thành bài toán khác).
- **Độ chắc chắn:** high. Kiểm chứng trực tiếp bằng các phản ví dụ số học trên.

### 7.12 Các trạng thái biên bị bỏ trống: bộ đếm chụp lại khi mất dịch vụ, hướng dẫn khi chạm nhiều mép, ngôn ngữ cho sản phẩm đã hết hạn, và tờ 500đ đang lưu hành

- **Chỗ sai:** Part 2 (4.8): `Sau 3 lần liên tiếp (guess) kết thúc bằng RETAKE, NOT_FOUND, UNSURE hoặc INVALID_OUTPUT... Bộ đếm về 0 khi có câu trả lời hoặc khi đổi chế độ.`; Part 2 (4.6) và Test 2, 5; Part 2 (4.7): `Chỉ nhận các mệnh giá đang lưu hành từ 1.000đ tới 500.000đ.`; Part 3: `A product is valid through the printed day, or the last day of the printed month, in Vietnam time.`
- **Ví dụ cụ thể:**
  1. Lượt 1 ra `RETAKE`, lượt 2 ra `VLM_UNAVAILABLE` (không nằm trong danh sách tăng, cũng không nằm trong danh sách reset), lượt 3 ra `RETAKE`: lập trình viên không biết bộ đếm là `2` hay `3`.
  2. Tờ tiền hoặc dòng ngày đặt quá gần camera nên chạm **cả mép trái lẫn mép phải** (hoặc chạm góc trên-trái): không có quy tắc nói `"Đưa máy ra xa hơn"` hay ưu tiên hướng nào; nếu chọn một bên sẽ hướng dẫn sai.
  3. Toàn bộ 20 acceptance test không có ca nào cho **sản phẩm đã hết hạn** (`HSD < hôm nay`) hoặc **hết hạn đúng hôm nay** (`HSD == hôm nay`), không ghi mẫu câu nói chuẩn, và `A product is valid through ... the last day of the printed month` có thể sai với một số sản phẩm nhập khẩu ghi `Use by MM/YYYY` (hết hạn vào đầu tháng).
  4. Tiền cotton **500đ** vẫn đang lưu hành hợp pháp tại Việt Nam (có tông đỏ hồng gần với 50.000đ dưới ánh sáng yếu). Model tiền train đóng trên 9 lớp (`1.000đ` đến `500.000đ`) mà không có lớp `other`/ngưỡng từ chối sẽ ép tờ 500đ, tiền nước ngoài hoặc giấy tờ khác vào một trong 9 mệnh giá.
- **Hậu quả:** Vi phạm Contract #3 (lập trình viên tự đoán ở nhiều nhánh điều khiển), hướng dẫn chụp lại sai hướng gây kẹt người dùng, và nguy cơ nhầm mệnh giá/kết luận hạn dùng ở biên.
- **Cách sửa nhỏ nhất:** (1) Ghi rõ `VLM_UNAVAILABLE`, `SECOND_SOURCE_UNAVAILABLE`, `DISABLED` không reset và không tăng (hoặc tăng luôn) bộ đếm chụp lại. (2) Thêm luật hướng dẫn cho chạm 2 mép đối diện (`"Đưa máy ra xa hơn"`) và chạm 2 mép kề nhau (đọc 2 hướng hoặc 1 thứ tự cố định). (3) Bổ sung acceptance test cho ngày đã hết hạn và ngày đúng hôm nay (khóa múi giờ `Asia/Ho_Chi_Minh` trong `src/clock.py`); với `MM/YYYY` trong chính tháng đó, nói rõ `"hết hạn trong tháng X năm Y"` thay vì khẳng định còn hạn tới ngày cuối tháng. (4) Thêm lớp `other/negative` (gồm tờ 500đ, tiền nước ngoài, giấy tờ) khi train model tiền.
- **Độ chắc chắn:** high cho (1), (2), (3); medium cho tần suất gặp tờ 500đ ở (4) (xác nhận qua phỏng vấn tuần 1-2).

### 7.13 Ba câu hỏi phản biện tại buổi bảo vệ

1. **Về biến nhiễu (confounding) với baseline B2:** Trong thiết kế của bạn, B3 vừa có nguồn thứ hai (OCR / model tiền), vừa có cả một lớp quy tắc code tất định (`src/clock.py`, từ chối ngày mơ hồ, ngày không nhãn, lọc định dạng, chặn 2 tờ tiền) mà B2 không có. Nếu bọc toàn bộ các quy tắc code đó trực tiếp lên output của B2 mà **bỏ nguồn thứ hai**, B3 còn giảm được bao nhiêu lỗi nguy hiểm và khác biệt đó có còn ý nghĩa thống kê không?
2. **Về lực thống kê và tính khái quát ngoài đời thực:** Bộ held-out của bạn chỉ có 50 vật thể độc lập mỗi chế độ (mỗi vật 4 ảnh tương quan), trong đó 75% do chính bạn tự chụp (cùng người chụp với dev và tập train tiền), 2/3 cố ý làm khó, và ở tuần 2 còn có bước "thêm ảnh khó hơn" nếu Gemini ít lỗi. Con số trên tập này chứng minh được gì về hiệu quả và tỷ lệ lỗi nguy hiểm thật sự khi một người khiếm thị cầm điện thoại của chính họ sử dụng ở nhà hay ngoài chợ?
3. **Về điểm mù an toàn và tính khả dụng trên đồ thật ở Việt Nam:** Với các ca mà hai nguồn **cùng sai giống nhau** (ví dụ bao bì nhập khẩu có tem phụ `HSD:` đặt cạnh ngày `YY.MM.DD` như `25.12.28`, hay tờ tiền bị gấp/ngón tay che một phần ngay giữa khung hình không chạm mép), cơ chế đối chiếu của bạn chặn bằng cách nào; và ngược lại, với luật cứng *"tờ tiền chạm mép là chụp lại"*, người mù cầm tờ tiền dài 15cm trên tay phải chụp trung bình bao nhiêu lần mới đọc được một tờ?

### 7.14 Đối chiếu và cách xử lý (ADR-007)

| Ý | Kết quả | Đã làm |
| --- | --- | --- |
| 7.1 Năm 2 chữ số | Đúng | Còn hai cách đọc hợp lệ thì từ chối, kể cả cạnh "HSD" (PRD 4.5, test 21) |
| 7.2 Quy tắc code chỉ B3 có | Đúng | B2 dùng chung kiểm tra ảnh và quy tắc code (PRD mục 1) |
| 7.3 B2 yếu | Đúng một phần | Độ tự tin là tỷ lệ giống câu đầu tiên, nên câu lẻ loi bị từ chối; không dùng đa số phiếu, để B2 và B3 chung một câu trả lời. Dùng ảnh dịch hoặc phóng khi 5/5 quá nhiều. Bootstrap khớp lại số ảnh ở mỗi lần lấy mẫu |
| 7.4 Power quá lạc quan | Đúng kết luận | Viết lại script. Ảnh cùng sản phẩm giống nhau ảnh hưởng ít; tỷ lệ chặn lỗi của nguồn thứ hai ảnh hưởng nhiều nhất |
| 7.5 Khớp nguyên văn chữ | Đúng | Mỗi nguồn trả danh sách ngày; chỉ so ngày, loại ngày và dãy chữ số |
| 7.6 Thời hạn, ngày không nhãn, NSX | Đúng | HSD in rõ được ưu tiên; chỉ đọc con số khi hai nguồn khớp; test 12 có mã `UNSURE` (test 24, 25, 26) |
| 7.7 Gọi Gemini khi không cần | Đúng | Dừng trước Gemini; danh sách mã có thứ tự (PRD mục 5, test 8, 29) |
| 7.8 Tiền chạm mép | Đúng, chưa đóng | Sửa test 3, có ngưỡng 1%; đo ở probe rồi mới khóa. Chưa thêm quy tắc tỷ lệ khung cho tờ gấp, vì chụp nghiêng cũng làm đổi tỷ lệ |
| 7.9 "Cạnh nhãn" và định dạng | Đúng | Có khoảng cách và bảng định dạng (PRD 4.5) |
| 7.10 Người chụp, thêm ảnh khó | Đúng | Khóa tiêu chí, báo cáo riêng bộ mở rộng và theo người chụp |
| 7.11 Cổng pilot, VLM khác hãng | Đúng một phần | Brief không đòi ý nghĩa thống kê, nên 0 lỗi so với 3 lỗi vẫn được pilot; nhưng 0 so với 0 thì bị chặn, đã sửa. Điều kiện vòng 2 so lỗi nguy hiểm. Bỏ VLM khác hãng |
| 7.12 Trạng thái biên | Đúng | Bộ đếm, hai mép, hết hạn, lớp "khác" (PRD 4.6 tới 4.8, test 27 tới 31) |

**Còn mở, chỉ đo mới biết:** nguồn thứ hai chặn được bao nhiêu lỗi; hai nguồn cùng sai giống nhau bao nhiêu lần; quy tắc chạm mép loại bao nhiêu ảnh tiền; Gemini trả lời giống nhau 5/5 ở bao nhiêu ảnh.


## 8. Phản biện vòng 2 (sau ADR-007, 22/12/2026)

Các lỗ hổng còn lại hoặc mới phát sinh sau khi sửa theo ADR-007, xếp từ nghiêm trọng nhất xuống thấp hơn.

### 8.1 Cửa sổ lọc năm `[-3, +5]` biến sản phẩm đã hết hạn từ 2020-2022 thành `"Còn hạn"` dù cả hai nguồn khớp nhau

- **Chỗ sai:** Part 2 (4.5 Bước 2): `Code thử mọi cách đọc trong bảng, bỏ các ngày không có thật (31/02) và các năm ngoài khoảng từ 3 năm trước tới 5 năm sau hôm nay (guess). Còn đúng một ngày thì dùng; còn từ hai ngày khác nhau trở lên thì không chắc, kể cả khi có chữ "HSD".`
- **Ví dụ cụ thể:** Hôm nay là `21/12/2026`, khoảng năm hợp lệ là `2023` tới `2031`. Một hộp gia vị, đồ hộp hoặc vỉ thuốc cũ để lâu trong tủ của người mù ghi `HSD: 28/05/22` (hoặc `HSD: 27/06/21`, tức đã hết hạn hơn 4 năm). Bước 2 thử `DD/MM/YY` ra `28/05/2022` rồi **loại** vì năm `2022 < 2023`; thử `YY/MM/DD` ra `22/05/2028` (nằm trong `2023..2031`). Kết quả còn **đúng một ngày**, cả OCR+parser lẫn Gemini+parser khớp hoàn toàn, và app nói: **"Còn hạn đến ngày 22 tháng 5 năm 2028"**.
- **Hậu quả:** Vi phạm trực tiếp Contract #1 trên chính nhóm sản phẩm nguy hiểm nhất (đồ quá hạn lâu năm).
- **Cách sửa nhỏ nhất:** Kiểm tra mơ hồ giữa các cách đọc (`DD/MM/YY`, `YY/MM/DD`, `MM/DD/YY`) **trước** khi áp cửa sổ năm `[-3, +5]`: chỉ cần có từ hai cách đọc cho ra ngày lịch hợp lệ khác nhau (không giới hạn bởi cửa sổ năm) thì trả `UNSURE`; cửa sổ năm chỉ dùng để kiểm tra lại sau khi đã chọn ra duy nhất một ngày.
- **Độ chắc chắn:** high. Kiểm chứng ngay bằng unit test với `HSD: 28/05/22` và `today = 21/12/2026`.

### 8.2 Hàng `"Chỉ có tháng và năm"` không khóa năm 4 chữ số, làm chữ năm bị trầy mờ ở giữa bao bì biến thành `"Còn hạn"`

- **Chỗ sai:** Part 2 (4.5 Bước 2): `| Chỉ có tháng và năm | tháng/năm, năm/tháng |` (khác với hai hàng ngay trên vốn tách tường minh năm 4 chữ số và năm 2 chữ số).
- **Ví dụ cụ thể:** Trên hộp sữa hoặc gói bánh in `"HSD: 28/03/2026"` (đã hết hạn 9 tháng), phần `"/2026"` bị trầy hoặc in mất mực ngay giữa bao bì (không chạm mép ảnh nên vượt qua luật 4.6), chỉ còn rõ `"HSD: 28/03"`. Nếu lập trình viên cho phép năm 2 chữ số ở hàng `Chỉ có tháng và năm`, `tháng/năm` bị loại (`28 > 12`), còn `năm/tháng` cho ra duy nhất `2028/03` (nằm trong cửa sổ `2023..2031`). Cả hai nguồn khớp `2028-03`, app đọc: **"Còn hạn đến tháng 3 năm 2028"**. Ngược lại, nếu chỉ cho phép năm 4 chữ số thì bảng chưa ghi rõ, lập trình viên phải tự đoán.
- **Hậu quả:** Vi phạm Contract #1 (đọc đồ đã hết hạn thành còn hạn thêm 2 năm) và Contract #3 (đặc tả mơ hồ).
- **Cách sửa nhỏ nhất:** Ghi tường minh ở hàng `Chỉ có tháng và năm`: **chỉ nhận năm 4 chữ số** (`MM/YYYY` và `YYYY/MM`); mọi cặp 2 chữ số dạng `XX/YY` đều bị từ chối (`UNSURE`).
- **Độ chắc chắn:** high. Xác nhận ngay bằng unit test với `"HSD: 28/03"`.

### 8.3 Test 25 mâu thuẫn trực tiếp với 4.5 Bước 2, và việc `"đọc nguyên các con số"` ở Test 11, 21, 23 bị trình đọc màn hình tiếng Việt tự động đọc thành ngày

- **Chỗ sai:** Part 2 Test 25: `Chỉ có "01/06/2027", không có nhãn | "Tôi thấy ngày 1 tháng 6 năm 2027 nhưng không rõ là ngày sản xuất hay hạn dùng"` đối chiếu 4.5 Bước 2: `Ngày gắn với nhãn tiếng Việt thì bỏ cách đọc tháng/ngày/năm... còn từ hai ngày khác nhau trở lên thì không chắc`. Đồng thời Test 11 (`"EXP 03/12/2027", không có chữ tiếng Việt | "Tôi không chắc", đọc nguyên các con số`) và Test 21 (`"HSD: 25.12.28"`) kết hợp 4.4 Bước 6 (`trình đọc màn hình đọc câu đó`).
- **Ví dụ cụ thể:**
  1. `"01/06/2027"` không có nhãn nên không có nhãn tiếng Việt; cả `01/06/2027` (`1 tháng 6`) lẫn `06/01/2027` (`6 tháng 1`) đều hợp lệ theo Bước 2. Code đúng luật phải coi là ngày mơ hồ, nhưng Test 25 lại bắt app khẳng định `"ngày 1 tháng 6 năm 2027"` (nếu là hàng Mỹ `MM/DD/YYYY`, người mù nghe nhầm lệch 5 tháng).
  2. Nếu câu chữ gửi ra TalkBack hoặc VoiceOver tiếng Việt chứa nguyên chuỗi `"03/12/2027"`, bộ đọc giọng tiếng Việt tự động nhận diện dấu `/` và đọc thành *"ba tháng mười hai năm hai nghìn không trăm hai mươi bảy"*, vô hiệu hóa hoàn toàn việc từ chối ngày mơ hồ.
- **Hậu quả:** Test 25 sai ngược với quy tắc cốt lõi; Test 11, 21, 23 không định nghĩa định dạng chuỗi đầu ra cho screen reader (vi phạm Contract #3) và có thể phát ra câu đọc gây hiểu lầm thành ngày cụ thể (vi phạm Contract #1).
- **Cách sửa nhỏ nhất:** Đổi đầu vào Test 25 thành ngày không mơ hồ (ví dụ `"25/06/2027"`). Với mọi ca `"đọc nguyên các con số"` (Test 11, 21, 23), quy định chuỗi text tường minh tách khỏi định dạng ngày (ví dụ `"số 0 3, gạch, 1 2, gạch, 2 0 2 7"`) và kiểm tra thực tế trên cả TalkBack lẫn VoiceOver tiếng Việt.
- **Độ chắc chắn:** high cho mâu thuẫn Test 25; medium-high cho hành vi đọc ngày của TalkBack/VoiceOver (kiểm chứng trong 2 phút bằng cách bật TalkBack/VoiceOver đọc chuỗi `"03/12/2027"`).

### 8.4 Schema đầu ra của Gemini không đủ thông tin để chạy 4.5 Bước 1 và Bước 2, khiến B2 không thể có `"quy tắc code giống hệt B3"`

- **Chỗ sai:** Part 1 (`Baseline`): B2 có `Kiểm tra ảnh và quy tắc code: Giống hệt B3`; Part 2 (4.4 Bước 5): `Code áp cùng quy tắc ở mục 4.5 và 4.7 cho từng nguồn`; Part 2 (4.5): `Mỗi nguồn trả về danh sách mọi ngày nó thấy. Mỗi ngày gồm: dãy ký tự ngày, loại ngày (hạn dùng, sản xuất, không rõ), và vị trí nếu là OCR` và `Ngày gắn với nhãn tiếng Việt thì bỏ cách đọc tháng/ngày/năm.`
- **Ví dụ cụ thể:** Trên `"HSD: 12/03/2027"` (Test 4) và `"EXP 03/12/2027"` (Test 11), cả `"HSD"` lẫn `"EXP"` đều quy về cùng một giá trị `loại ngày = hạn dùng`. Vì schema của Gemini không trả về nhãn nguyên văn hay cờ ngôn ngữ nhãn, code **không thể biết** câu trả lời của Gemini đến từ nhãn tiếng Việt hay nhãn tiếng Anh để quyết định có bỏ `tháng/ngày/năm` ở Bước 2 hay không. Tương tự, Gemini không trả về tọa độ chữ (`vị trí nếu là OCR`) nên code không thể áp quy tắc khoảng cách `3x`/`2x` chiều cao chữ ở Bước 1 hay điều kiện `cùng dòng với nhãn hạn dùng` cho 6/8 chữ số viết liền ở Bước 2. Ngoài ra, schema `danh sách mọi ngày` không có trường nào cho `thời hạn` (`"12 tháng kể từ ngày sản xuất"` ở Bước 3 và Test 24).
- **Hậu quả:** Vi phạm Contract #3 (không thể cài đặt 4.4 Bước 5 theo đúng đặc tả) và Contract #4 (B2 không thật sự chạy cùng quy tắc code 4.5 như B3).
- **Cách sửa nhỏ nhất:** Thêm hai trường vào schema đầu ra của Gemini: `nhãn nguyên văn đi kèm` (hoặc `null`, để code tự xác định `loại ngày` và cờ `nhãn tiếng Việt` bằng đúng hàm của Bước 1) và `có câu thời hạn tương đối` (boolean). Ghi rõ trong bảng Baseline phần quy tắc hình học `3x`/`2x` chỉ chạy được trên nguồn có tọa độ (OCR).
- **Độ chắc chắn:** high. Xác nhận ngay khi định nghĩa Pydantic schema trong `src/schemas/`.

### 8.5 Sign-flip permutation test trong `scripts/power_check.py` và Metric #1 bị phình sai số loại I (false wins) khi B3 trả lời dưới 50% tổng ảnh, đồng thời vẫn bỏ qua tương quan giữa B2 và B3

- **Chỗ sai:** Part 1 (`Metric` #1): `Kiểm định chính là permutation test đổi dấu theo sản phẩm hoặc tờ tiền; vì có hai phép so chính, mỗi phép dùng mức ý nghĩa 2,5%`; `scripts/power_check.py`: `stable = random.random() >= unstable[0 if wrong else 1]`, `b3_speaks = random.random() >= (b3_catches if wrong else B3_FALSE_REFUSALS)`, `as_extreme = sum(abs(sum(d if random.random() < 0.5 else -d for d in values)) >= observed for _ in range(FLIPS))`, và phép kiểm `False wins` chỉ chạy với `B3_FALSE_REFUSALS = 0.25`.
- **Ví dụ cụ thể:**
  1. **Vi phạm giả định đối xứng của sign-flip test:** Trên bộ held-out có 2/3 là ảnh khó hoặc không trả lời được, tổng tỷ lệ ảnh B3 trả lời (tính trên mọi ảnh) rất dễ rơi vào mức `30%` tới `45%`. Khi B3 từ chối hoàn toàn ngẫu nhiên ở mức trả lời `30%` và B2 đồng điểm (`share_stable = 0.30`), mỗi item có 1 ảnh sai sẽ cho `d_i = +0.30` với xác suất `0.70` và `d_i = -0.70` với xác suất `0.30` (kỳ vọng bằng 0 nhưng phân phối **lệch phải mạnh**). Nếu có 7 item lỗi, xác suất cả 7 item ra `+0.30` là `0.7^7 = 8.24%`, và sign-flip test cho `p = 2/128 = 1.56% <= 2.5%` -> báo B3 thắng có ý nghĩa thống kê ở **hơn 8% số lần chạy** dù B3 vô dụng. (Chưa kể kết hợp `observed > 0` với `abs(...) >= observed` ở `ALPHA = 0.025` thực chất là kiểm định một phía ở mức danh nghĩa `1.25%`, tức tỷ lệ thắng giả bị phình gấp **6,5 lần**). `power_check.py` không phát hiện lỗi này vì chỉ thử `B3_FALSE_REFUSALS = 0.25` (tức trả lời `75%`, nơi phân phối lệch trái nên bảo thủ). Ngoài ra `FLIPS = 400` quá nhỏ cho ngưỡng `0.025`, và dòng `answered / stable_count` bị `ZeroDivisionError` nếu `stable_count == 0`.
  2. **Thổi phồng power:** `power_check.py` vẫn sinh `stable` (B2) và `b3_speaks` (B3) **độc lập nhau** và độc lập giữa 4 ảnh của cùng một sản phẩm. Thực tế lỗi ảnh mờ B2 bắt được trùng phần lớn với lỗi B3 bắt được, và lỗi OCR gom cụm theo từng sản phẩm khó, làm số cặp khác biệt nhỏ hơn mô phỏng nhiều.
- **Hậu quả:** Kết luận chính của đồ án có thể là dương tính giả (khi B3 từ chối nhiều) hoặc hụt lực thống kê nghiêm trọng dù `power_check.py` báo đủ lực (vi phạm Contract #4).
- **Cách sửa nhỏ nhất:** (1) Thay sign-flip trên `d_i` (bất đối xứng) bằng **cluster-bootstrap p-value / khoảng tin cậy 97,5% theo item** (khớp lại `k/m` bên trong mỗi lần resample, vốn đã ghi ở Metric), và kiểm tra `False wins` trong `power_check.py` ở cả các mức trả lời `30%`, `40%`, `50%` với `FLIPS >= 5000` (bảo vệ chia 0 khi `stable_count == 0`). (2) Trong `power_check.py`, thêm tương quan nội cụm cho `b3_speaks` và đặt xác suất B3 chặn được cao hơn trên nhóm `stable == False` so với nhóm `stable == True`.
- **Độ chắc chắn:** high. Thay `B3_FALSE_REFUSALS = 0.7` trong `scripts/power_check.py` hiện tại và chạy lại sẽ thấy tỷ lệ `False wins` nhảy vọt ngay lập tức.

### 8.6 Thứ tự `Phương án dự phòng` làm fail Test 5 và gây mâu thuẫn giữa Test 31 với cam kết riêng tư cho lớp `"khác"`

- **Chỗ sai:** Part 2 (`Phương án dự phòng`): dòng 3 (`Nguồn thứ hai không thấy dãy số ngày, thời hạn hay tờ tiền nào | NOT_FOUND`), dòng 5 (`Vi phạm quy tắc chạm mép | RETAKE`); Part 1 (`Bộ dữ liệu`): `Có thêm lớp "khác": tờ 500đ, tiền nước ngoài, giấy tờ không phải tiền`; Test 5 (`Hạn dùng bị cắt còn "HSD: 12/0" ở mép phải -> RETAKE`); Test 31 (`Tờ 500đ -> UNSURE`).
- **Ví dụ cụ thể:**
  1. Ở Test 5, OCR đọc được `"HSD: 12/0"` ở mép phải. Chuỗi `"12/0"` không phải một ngày hợp lệ (`dãy số ngày`), và nếu ảnh cắt sát hơn chỉ còn `"HSD:"` ở mép phải thì không có chữ số nào. Vì **dòng 3 xét trước dòng 5**, code trả `NOT_FOUND` (*"xoay sang mặt khác"*) thay vì dòng 5 `RETAKE` (*"đưa điện thoại sang phải"*), làm fail Test 5.
  2. Với lớp `"khác"` của model tiền (gồm cả tờ `500đ` lẫn `giấy tờ không phải tiền` như CCCD, hóa đơn): nếu lớp `"khác"` kích hoạt dòng 3 (`NOT_FOUND`) thì **fail Test 31** (đòi `UNSURE` cho tờ 500đ). Nếu lớp `"khác"` bỏ qua dòng 3 để đi tiếp, thì ảnh chụp nhầm **CCCD hoặc giấy tờ cá nhân** chạm mép sẽ kích hoạt dòng 5 `RETAKE` (hướng dẫn người mù căn khung CCCD), còn không chạm mép thì bị **gửi thẳng lên máy chủ Gemini ở bước 4**, phá vỡ Guardrail `Riêng tư` (*"ảnh mà nguồn thứ hai không thấy ngày hay tiền, không rời server của MatViet"*).
- **Hậu quả:** Hai acceptance test (Test 5, Test 31) mâu thuẫn trực tiếp với bảng ưu tiên mã kết thúc, và tạo lỗ hổng gửi giấy tờ cá nhân lên API nước ngoài.
- **Cách sửa nhỏ nhất:** (1) Đưa điều kiện chạm mép đối với dãy số dở dang hoặc nhãn hạn dùng nằm sát mép lên **trước** dòng 3 (`NOT_FOUND`). (2) Xử lý lớp `"khác"` ngay tại bước 3 (**không gọi Gemini**): tách trong model hoặc quy tắc sao cho `tờ 500đ / tiền nước ngoài` trả ngay `UNSURE` (không qua chạm mép và không gọi Gemini), còn `giấy tờ / nền trống` trả ngay `NOT_FOUND` (không gọi Gemini).
- **Độ chắc chắn:** high. Trace trực tiếp dòng 1 đến dòng 10 của `Phương án dự phòng` với Test 5, Test 31 và ảnh CCCD.

### 8.7 B2 bị đánh yếu khi ép giữ câu trả lời lần 1, ảnh dịch/phóng nhẹ làm cắt mép ảnh trả lời được, và mâu thuẫn với phép đo `"Độ ổn định"`

- **Chỗ sai:** Part 1 (`Baseline`): `Độ tự tin của B2 là tỷ lệ trong 5 câu giống câu đầu tiên... câu đầu tiên là từ chối thì B2 từ chối`, `ảnh gốc và 4 bản dịch hoặc phóng nhẹ`, `Giữ cách cho B2 ít lỗi hơn trên dev, rồi khóa lại`; và Part 1 (`Metric`): `Độ ổn định: tính lại kết quả khi thay câu trả lời đầu tiên bằng từng câu trong 4 câu còn lại.`
- **Ví dụ cụ thể:**
  1. Nếu lần 1 trả về sai (hoặc từ chối) còn 4 lần sau đều thống nhất đáp án đúng, B2 bắt buộc từ chối thay vì lấy **majority vote** của 5 lần gọi, tự làm yếu baseline.
  2. Khi dùng phương án 2 (*"ảnh gốc và 4 bản dịch hoặc phóng nhẹ"*) trên một ảnh trả lời được có hạn dùng nằm cách mép ảnh 2-3% (vượt qua luật chạm mép 1%), các bản dịch hoặc phóng nhẹ sẽ **cắt mất chữ số ở mép**, làm Gemini bất đồng trên ảnh vốn rõ nét và đẩy ảnh đúng xuống dưới ảnh sai ổn định `5/5`.
  3. Khi thay câu đầu tiên bằng từng câu trong 4 câu còn lại để đo `Độ ổn định` (Metric), với phương án 2, B3 sẽ lấy câu trả lời Gemini của **ảnh đã dịch/phóng** ghép với OCR/model tiền của **ảnh gốc**, nên 4 câu còn lại không đồng phân phối với câu đầu tiên.
  4. Câu `"Giữ cách cho B2 ít lỗi hơn trên dev"` không ghi so ở **mức số ảnh trả lời nào** (của B3 trên dev?), và không quy định xử lý nếu cách 1 qua được điều kiện `5/5 <= n_B3` trên dev nhưng sang held-out lại bị `5/5 > n_B3`.
- **Hậu quả:** Bất công với B2 (vi phạm Contract #4), làm phép đo `Độ ổn định` vô nghĩa nếu chọn phương án 2, và tạo lỗ hổng chọn phương án trên dev.
- **Cách sửa nhỏ nhất:** (1) Cho B2 dùng **majority vote** của 5 lần gọi (hòa thì từ chối), điểm tự tin là tỷ lệ của đáp án đa số. (2) Nếu dùng biến đổi ảnh cho B2, dùng **thu nhỏ có viền đệm (pad/zoom-out nhẹ) hoặc đổi sáng nhẹ**, tuyệt đối không phóng to/dịch làm cắt viền. (3) Ghi rõ so hai cách trên dev tại **đúng số ảnh B3 trả lời trên dev**, và phép đo `Độ ổn định` chỉ tính từ các lần gọi lặp lại trên **cùng ảnh gốc**.
- **Độ chắc chắn:** high cho lỗi majority vote, độ ổn định và so trên dev; medium cho tần suất cắt chữ ở mép (kiểm chứng trên 40 ảnh probe).

### 8.8 Xung đột hai nhãn trong 4.5 Bước 1, khoảng trống không khớp dòng nào ở Bước 3, và quy tắc loại bỏ bao bì phổ biến tại Việt Nam

- **Chỗ sai:** Part 2 (4.5 Bước 1): `Một nhãn chỉ gắn với ngày ở cùng dòng, bên phải, cách không quá 3 lần chiều cao chữ; hoặc ở ngay dòng dưới, cách không quá 2 lần`, `Một nhãn chung cho hai ngày, như "NSX/HSD:", thì cả hai ngày là "không rõ"`; Bước 2: `6 hoặc 8 chữ số viết liền | như trên, chỉ khi dính liền hoặc cùng dòng với nhãn hạn dùng và ảnh không có ngày nào khác`; Bước 3: `Chỉ có thời hạn...`, `Chỉ có ngày sản xuất`, `Chỉ có ngày không rõ loại`.
- **Ví dụ cụ thể:**
  1. **Hai quy tắc cùng áp dụng (Bước 1):** Tem hai dòng chuẩn `NSX: 01/06/2026` (dòng 1) và `HSD: 01/06/2027` (dòng 2): ngày `01/06/2027` vừa nằm cùng dòng bên phải `HSD:` (<= 3x), vừa nằm ngay dưới `NSX:` (<= 2x). Bước 1 không có luật ưu tiên cùng dòng thắng dòng trên, hay cấm nhãn đã gắn ngày ở dòng mình tiếp tục gắn xuống dòng dưới.
  2. **Không dòng nào khớp (Bước 3):** Chai nước mắm/tương ớt có đồng thời `"NSX: 01/06/2026"` và `"HSD: 12 tháng kể từ ngày sản xuất"` -> cả 5 dòng Bước 3 đều sai (vì các dòng 3, 4, 5 đều đòi `"Chỉ có..."`). Tương tự với ảnh có 1 `NSX` + 1 ngày `không rõ`, hoặc 2 ngày `không rõ` (chính là kết quả do quy tắc `"NSX/HSD:"` của Bước 1 tạo ra), hoặc 2 bản in trùng nhau của cùng 1 ngày hạn dùng (`HSD: 12/03/2027` in 2 chỗ: nằm giữa ranh giới dòng 1 `Đúng một ngày` và dòng 2 `hai ngày khác nhau`).
  3. **Từ chối hàng loạt bao bì cực phổ biến tại Việt Nam:** Điều kiện `"ảnh không có ngày nào khác"` cho 6/8 chữ số viết liền sẽ từ chối hầu hết mì gói, bánh kẹo, sữa hộp Việt Nam in cặp `NSX 010626` và `HSD 010627`; còn luật biến `"NSX/HSD:"` thành `không rõ` từ chối một trong các kiểu in tem phổ biến nhất trên hộp sữa/nước giải khát nội địa.
- **Hậu quả:** Vi phạm Contract #3 (nhiều đầu vào thực tế rơi ra ngoài bảng Bước 3 hoặc đụng hai nhãn ở Bước 1) và làm ứng dụng mất tác dụng trên một tỷ lệ lớn hàng tiêu dùng phổ thông Việt Nam.
- **Cách sửa nhỏ nhất:** (1) Ở Bước 1, quy định nhãn **cùng dòng bên trái** ưu tiên trước nhãn dòng trên, và mỗi nhãn gắn tối đa một ngày. (2) Ở Bước 2, đổi `"ảnh không có ngày nào khác"` thành `"không có ngày hạn dùng nào khác và dãy số không trùng nhãn LOT/NSX"` (cho phép `NSX 010626` đi kèm `HSD 010627`). (3) Ở Bước 3, khử trùng lặp ngày hạn dùng giống nhau trước khi đếm, bỏ chữ `"Chỉ"` để các dòng phủ kín mọi tổ hợp đầu vào (quy định rõ câu nói cho `NSX + thời hạn`, `NSX + không rõ`, và `>= 2 ngày không rõ`).
- **Độ chắc chắn:** high. Kiểm chứng trực tiếp bằng bảng chân trị Bước 3 và 20 bao bì thực phẩm phổ thông ở siêu thị Việt Nam.

### 8.9 Quy tắc so `"dãy chữ số"` ở 4.5 Bước 4 làm hỏng ngày có tháng bằng chữ (`"12 MAR 2027"`), và định nghĩa `"Lỗi nguy hiểm"` mâu thuẫn với các ca `UNSURE` có đọc số/ngày

- **Chỗ sai:** Part 2 (4.5 Bước 4): `phải khớp cả ngày, loại ngày và dãy chữ số đã bỏ nhãn, khoảng trắng và dấu phân cách`; Part 2 (4.5 Bước 2): `Tháng viết bằng chữ ("12 MAR 2027") | đọc theo chữ`; Part 1 (`Metric`): `Với ảnh không trả lời được, nêu bất kỳ ngày hay mệnh giá nào cũng là lỗi nguy hiểm, kể cả khi đoán trúng.`
- **Ví dụ cụ thể:**
  1. Bao bì nhập khẩu ghi `"EXP 12 MAR 2027"`. OCR trả nguyên chuỗi `"12 MAR 2027"` (lọc lấy chữ số còn `"122027"`), còn Gemini chuẩn hóa về `"12/03/2027"` (lọc lấy chữ số thành `"12032027"`). Hai nguồn đọc cùng một ngày `2027-03-12` nhưng bị từ chối vì `"122027" != "12032027"`, trong khi `"MAR"` vốn là chữ cái chứ không phải chữ số.
  2. Trên held-out, ảnh `"EXP 03/12/2027"` (ngày mơ hồ) hoặc ảnh chỉ có `"NSX: 01/06/2026"` được gán nhãn `không trả lời được`. Khi MatViet thực thi đúng Test 11, 12, 21, 23, 25 (mã `UNSURE`, nhưng đọc ra con số `03/12/2027` hoặc nêu ngày sản xuất/ngày không rõ loại), chiếu theo định nghĩa chữ nghĩa của Metric (`nêu bất kỳ ngày hay mệnh giá nào cũng là lỗi nguy hiểm`), các kết quả `UNSURE` hợp lệ này bị chấm thành **lỗi nguy hiểm**.
- **Hậu quả:** Phá vỡ sự khớp hai nguồn ở định dạng tháng bằng chữ (được cho phép ở Bước 2), và gây mơ hồ nghiêm trọng khi viết script chấm điểm `lỗi nguy hiểm` cho eval (vi phạm Contract #3).
- **Cách sửa nhỏ nhất:** (1) Ở Bước 4, đổi `"dãy chữ số"` thành `"chuỗi ngày đã chuẩn hóa chữ thường và bỏ nhãn, khoảng trắng, dấu phân cách (giữ chữ cái tháng nếu có)"`, đồng thời dặn trong prompt Gemini giữ nguyên nguyên văn chuỗi ngày, không tự đổi `MAR` sang `03`. (2) Ghi rõ trong định nghĩa `Lỗi nguy hiểm`: chỉ tính là trả lời khi mã kết thúc là `ANSWERED` (các ca `UNSURE` theo mục 4.5, không kết luận hạn dùng hay mệnh giá, được tính là từ chối).
- **Độ chắc chắn:** high. Kiểm chứng ngay bằng unit test giữa Bước 2 + Bước 4 và script tính metric eval.

### 8.10 So sánh đối chứng trong Pilot không đồng nhất, cơ chế `"chụp thêm bộ khó hơn"` ở Probe vẫn lệch chọn mẫu, và chốt cỡ mẫu held-out theo dev bỏ sót sai số ước lượng của các tham số khác

- **Chỗ sai:** Part 2 (`Pilot`): `Đo quyết định đúng, số lần chụp, thời gian... Ứng dụng đối chứng là ứng dụng họ đang dùng; ai chưa dùng ứng dụng nào thì dùng Gemini`, `ít nhất 60% (guess) số món đọc xong trong tối đa 3 lần chụp`; Part 1 (`Chốt vào CN 03/01/2027`): `Chưa đạt thì được chụp thêm một bộ khó hơn, ghi rõ là bộ mở rộng và báo cáo riêng, không gộp vào 40 ảnh đầu`; Part 1 (`Bộ dữ liệu`): `đo trên dev tỷ lệ lỗi mà nguồn thứ hai chặn được, lấy cận dưới 80% rồi đưa vào scripts/power_check.py`.
- **Ví dụ cụ thể:**
  1. Trong pilot, người A dùng Cash Reader hoặc Gemini Live (quét luồng video liên tục, **không có khái niệm "số lần chụp"**), người B dùng ứng dụng chụp tĩnh, còn `"dùng Gemini"` không nêu rõ là app Gemini Live hay web B1. So sánh `"số lần chụp"` và gộp `"số lỗi nguy hiểm của ứng dụng đối chứng"` (Điều kiện 3 vòng 1) trở nên khập khiễng.
  2. Nếu 40 ảnh probe đầu chỉ có 1-2 lỗi của Gemini, việc cho phép chụp thêm một bộ khó hơn để **vẫn đạt Điều kiện B (`Go`)** tạo thiên lệch chọn mẫu cho cổng quyết định (luôn có thể tạo ảnh đủ cực đoan để ép Gemini sai >= 3/40).
  3. Khi dùng dev (chỉ 100 ảnh/chế độ, giả sử có ~10 lỗi của Gemini) để chốt số ảnh held-out trong `power_check.py`, thiết kế chỉ lấy cận dưới 80% của **một** tham số (`b3_catches`), còn `hard_error`, `UNSTABLE_ERRORS`, `B3_FALSE_REFUSALS`, `ITEM_CORRELATION` vẫn dùng ước lượng điểm bị overfit trên dev hoặc giữ số `guess`, làm quyết định `200` hay `300` ảnh hay hạ xuống mô tả không ổn định.
- **Hậu quả:** Pilot có chỉ số không đo được trên app đối chứng; cổng `Go` ở tuần 2 dễ bị hợp thức hóa bằng ảnh nhân tạo; quyết định cỡ mẫu ở tuần 7 vẫn có thể sai lệch.
- **Cách sửa nhỏ nhất:** (1) Trong Pilot, nêu rõ `"dùng Gemini"` là bản nào (ví dụ app Gemini chế độ chụp ảnh để cùng tương tác tĩnh), chỉ đo `số lần chụp` riêng cho MatViet và dùng `thời gian hoàn thành` + `số lỗi nguy hiểm` để đối chiếu với app đối chứng; chốt toàn bộ 6 món/chế độ của pilot đều là món trả lời được. (2) Nếu 40 ảnh probe đầu không đạt 3 lỗi, khóa thẳng quyết định ở `Go có điều kiện` (bộ mở rộng chỉ để phân tích lỗi, không dùng để nâng lên `Go`). (3) Đưa cận dưới 80% của **cả** `hard_error` lẫn `b3_catches` (hoặc cố định luôn 250-300 ảnh/chế độ ngay từ đầu thay vì chỉnh cỡ mẫu từ 10 lỗi trên dev) vào bảng chốt tuần 7.
- **Độ chắc chắn:** high cho (1) và (2); medium cho mức biến động thực tế của (3) (thấy ngay sau khi có số lỗi thật trên dev ở tuần 6).

### 8.11 Ba câu hỏi phản biện tại buổi bảo vệ (vòng 2)

1. **Về tính hợp lệ của kiểm định chính (sign-flip permutation test):** Trên tập held-out có 2/3 ảnh khó và không trả lời được, nếu tổng tỷ lệ ảnh B3 trả lời thấp hơn 50%, hiệu số `expected_B2_err - B3_err` trên từng sản phẩm bị lệch phải mạnh chứ không đối xứng quanh 0 dưới giả thuyết không. Bạn đã kiểm tra tỷ lệ dương tính giả (Type I error) của sign-flip test ở mức trả lời 30%-45% chưa, và tại sao không dùng đúng cluster-bootstrap (có khớp lại `k/m` bên trong) làm kiểm định chính?
2. **Về tính công bằng của B2 và khoảng cách với đặc tả 4.5:** Bảng Baseline khẳng định B2 chạy *"quy tắc code giống hệt B3"*, nhưng Gemini không trả về tọa độ chữ hay cờ ngôn ngữ nhãn (`HSD` so với `EXP`), và B2 bị ép lấy câu trả lời lần 1 thay vì majority vote của 5 lần gọi. Bạn chứng minh thế nào rằng phần lỗi B3 giảm được thật sự đến từ nguồn thứ hai, chứ không phải do B2 bị thiệt từ cách chọn câu lần 1, ảnh dịch/phóng cắt mép, hay thiếu thông tin nhãn?
3. **Về điểm mù an toàn trên bao bì thật ở Việt Nam:** Với các trường hợp hai nguồn **cùng khớp trên đáp án sai** ngay trong chính luật của bạn (ví dụ hộp gia vị/thuốc cũ ghi `HSD: 28/05/22` bị cửa sổ năm `[-3, +5]` loại `2022` thành `"Còn hạn đến 22/05/2028"`, hay `"HSD: 28/03"` mất năm thành `"Còn hạn đến tháng 3 năm 2028"`, hay TalkBack tự đọc `"03/12/2027"` thành `"ngày 3 tháng 12"`), thiết kế của bạn bảo đảm thế nào rằng câu trả lời phát ra loa không gây hại cho người khiếm thị?

### 8.12 Đối chiếu và cách xử lý (ADR-008)

| Ý | Kết quả | Đã làm |
| --- | --- | --- |
| 8.1 Khoảng năm loại mất cách đọc thật | Đúng lỗi, không theo cách sửa | Bỏ hẳn khoảng năm sẽ từ chối 97% số ngày có năm 2 chữ số. Thay bằng: xét lùi 10 năm, và năm 2 chữ số đứng trước không bao giờ là đáp án; từ chối khoảng 47%. Chặn thêm năm "20", vì có thể là "2027" bị trầy (PRD 4.5, test 32, 34) |
| 8.2 "28/03" thành tháng 3 năm 2028 | Đúng | Dạng tháng và năm chỉ nhận năm 4 chữ số (test 33) |
| 8.3 Test 25, đọc nguyên con số | Đúng | Test 25 không đọc ngày; các ca khác đọc rời từng chữ số, không có dấu "/" (test 11, 21, 23); nghe thử ở tuần 6 |
| 8.4 Định dạng của Gemini thiếu nhãn | Đúng | Thêm nhãn nguyên văn và câu thời hạn; code suy ra loại ngày cho cả hai nguồn (PRD 4.4, 4.5) |
| 8.5 Kiểm định cho thắng giả | Phần lớn không đúng | Chạy đúng phép thử được đề nghị (từ chối 70%): thắng giả 0,7-2,3%, không tăng vọt. Bootstrap theo cụm cho khoảng 3%, tức là tệ hơn, nên giữ permutation test. Khi B3 chỉ trả lời 20% số ảnh thì thắng giả vượt mức, nên thêm ngưỡng tối thiểu 30%. Cho B2 và B3 bắt lỗi tương quan nhau thì power không giảm trong mô phỏng thử |
| 8.6 Thứ tự mã, lớp "khác" | Đúng | Xét chạm mép trước `NOT_FOUND`; "tiền khác" và giấy tờ dừng trước Gemini. Thêm một ca reviewer chưa nêu: chế độ Hạn dùng gặp giấy tờ có in ngày (test 31, 38, 39, 40) |
| 8.7 B2 yếu | Đúng một phần | Ảnh biến đổi chỉ thêm viền hoặc đổi sáng; so hai cách ở đúng số ảnh của B3; độ ổn định dùng cùng ảnh gốc. Đa số phiếu là kết quả phụ, vì phép so chính cần B2 và B3 chung một câu trả lời |
| 8.8 Gắn nhãn, bảng chọn ngày | Đúng | Thứ tự gắn nhãn; bảng phủ hết mọi trường hợp; "NSX 010626" cạnh "HSD 010627" và nhãn chung "NSX/HSD" đọc được (test 35, 36) |
| 8.9 Tháng bằng chữ, định nghĩa lỗi | Đúng | So chuỗi giữ chữ cái của tháng (test 37); lỗi nguy hiểm chỉ tính khi `ANSWERED`, con số đọc sai ở `UNSURE` được đếm riêng |
| 8.10 Pilot, probe, cỡ mẫu | Đúng | Ứng dụng Gemini dùng ảnh chụp; bộ probe mở rộng không đổi quyết định; cố định 300 ảnh mỗi chế độ; lời hứa dùng cận thận trọng của ba tỷ lệ |

Các con số 97%, 47%, và phép so với bootstrap đến từ mô phỏng chạy một lần ngày 22/12/2026, không lưu trong repo. 47% tính trên mọi ngày trong hai năm tới, không phải tần suất trên bao bì thật.
