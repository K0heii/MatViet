# PRD - MatViet

Trợ lý camera tiếng Việt cho người khiếm thị, biết nói "tôi không chắc"

> MatViet đọc mệnh giá tiền Việt Nam, hạn sử dụng và nhãn sản phẩm từ camera điện thoại; câu trả lời về tiền và hạn dùng chỉ được đọc ra khi VLM và một module chuyên biệt khớp nhau, còn ảnh không đủ thông tin thì nhận hướng dẫn chụp lại.

Bản v1 ngày 18/12/2026, theo khung PRD của P-078. Mọi chỗ ghi (guess) hoặc (chờ phỏng vấn) được chốt ở tuần 2.

## 1. PRD v0 core

### User

Người khiếm thị và người thị lực kém dùng điện thoại thông minh có trình đọc màn hình (brief mục 2).

### Job

Biết mệnh giá tờ tiền, hạn sử dụng và tên sản phẩm đang cầm trên tay mà không cần nhờ người sáng mắt.

### Baseline

Hiện nay người khiếm thị nhờ người sáng mắt, tự sờ tờ tiền, hoặc chụp ảnh và hỏi một ứng dụng AI (guess, chờ phỏng vấn).
Chưa có số liệu về việc họ mất bao lâu hay nhầm bao nhiêu lần; các buổi phỏng vấn sẽ cho lời kể, nhưng lời kể chỉ dùng để đối chiếu, không phải số đo.

Đường cơ sở dùng để so sánh là số đo trên cùng một bộ ảnh:

- **B1, VLM trả lời thẳng:** cùng VLM, cùng câu hỏi, không kiểm tra ảnh, không kiểm chứng, không từ chối. Đây là cách các ứng dụng AI hiện nay hoạt động.
- **B2, VLM từ chối theo độ tự tin:** B1 cộng một ngưỡng tự tin, không có module chuyên biệt.
- **B3, MatViet:** kiểm tra ảnh, phân loại câu hỏi, VLM, module chuyên biệt và verifier.

Ba cấu hình chạy trên cùng bộ held-out, cùng thứ tự, mỗi cấu hình 3 lần.

### Metric

Đo trên bộ held-out tiếng Việt (khoảng 100 ảnh, không bao giờ dùng để chỉnh), mỗi cấu hình chạy 3 lần, báo cáo kèm khoảng tin cậy bootstrap 95%, mẫu số và số ca. Mọi mục tiêu là guess, chốt ở tuần 2.

1. **Lỗi nguy hiểm ≤ 1%:** tỷ lệ câu trả lời sai mệnh giá hoặc sai hạn dùng trên tổng số câu về tiền và hạn dùng được trả lời.
2. **Coverage ≥ 70%:** tỷ lệ câu được trả lời trên tổng số ảnh trả lời được.
3. **Từ chối thừa ≤ 20%:** tỷ lệ ảnh trả lời được nhưng bị từ chối, đo trên tổng số ảnh trả lời được.
4. **Phát hiện ảnh không trả lời được, recall ≥ 80%:** trên các ảnh VizWiz có nhãn không trả lời được.
5. **Độ trễ p95 ≤ 5 giây:** từ lúc chụp (hoặc tự chụp) tới lúc bắt đầu đọc câu trả lời.
6. **Guard: coverage của B3 không thấp hơn B2 quá 10 điểm:** để việc giảm lỗi không biến thành từ chối mọi thứ.

**Thứ tự ưu tiên:** Chỉ số 1 là ràng buộc cứng, vì một câu trả lời sai về tiền hay hạn dùng gây hậu quả mà người dùng không tự phát hiện được (xem cost_wrong).
Khi không đạt đồng thời chỉ số 1 và chỉ số 2, giữ chỉ số 1 và chấp nhận coverage thấp hơn, nhưng chỉ số 3 là trần cứng: vượt 20% thì ứng dụng không dùng được trong thực tế.
Chỉ số 6 là guard: không được hạ coverage để đạt chỉ số 1.
Bộ held-out phải có ít nhất 30 ảnh tiền và 30 ảnh hạn dùng (guess), và ghi rõ bao nhiêu ảnh trả lời được, bao nhiêu ảnh không.

### cost_wrong: trả lời sai

**Định nghĩa:** MatViet đọc ra một mệnh giá, một ngày hay một tên sản phẩm sai.

Ví dụ: tờ 200.000đ bị cắt mất chữ số đầu, VLM đọc thành 20.000đ; hoặc hạn dùng "12/03/2027" bị đọc thành ngày 3 tháng 12.

- Người dùng đưa nhầm tiền, nhận thiếu tiền thối, hoặc dùng đồ đã hết hạn.
- Người dùng không tự phát hiện được, vì không nhìn thấy.
- Mất niềm tin vào ứng dụng sau một lần sai.

**Mức độ:** Nghiêm trọng với tiền và hạn dùng; trung bình với nhãn sản phẩm.

**Biện pháp:** Câu trả lời về tiền và hạn dùng chỉ được đọc khi VLM và module chuyên biệt khớp nhau; vùng cần đọc chạm mép ảnh thì không tin.

### cost_refuse: từ chối thừa

**Định nghĩa:** Ảnh trả lời được nhưng MatViet nói "tôi không chắc" hoặc bắt chụp lại.

- Người dùng mất thời gian, phải chụp nhiều lần.
- Từ chối nhiều thì người dùng bỏ ứng dụng và quay lại nhờ người khác.

**Mức độ:** Trung bình. Phiền nhưng an toàn, và luôn kèm hướng dẫn để lần sau được.

**Biện pháp:** Trần cứng ở chỉ số 3; mỗi lần từ chối phải nói rõ cần làm gì (sang trái, lại gần, bật đèn).

### Non-goals

1. **Không dẫn đường, không tránh vật cản:** một lỗi gây nguy hiểm trực tiếp, cần xử lý video liên tục.
2. **Không nhận diện hay mô tả người:** vướng dữ liệu cá nhân.
3. **Không tư vấn thuốc hay liều dùng:** chỉ đọc chữ in, không khuyên.
4. **Không đọc văn bản dài** (thư, sách): không có ràng buộc để kiểm chứng.
5. **Không phát hiện tiền giả.**
6. **Không lưu ảnh của người dùng** nếu họ chưa đồng ý bằng văn bản.

## 2. Users and stakeholders

| Role | Ai | Stake |
| --- | --- | --- |
| Uses it | Người khiếm thị, người thị lực kém | Tự đọc tiền, hạn dùng, nhãn mà không cần nhờ người khác. |
| Reviews its output | Không ai, lúc ứng dụng chạy | Người dùng không tự kiểm tra được câu trả lời; đây là lý do MatViet phải biết từ chối. Khi pilot, An đọc lại nhật ký đã được đồng ý. |
| Bears the risk | Người dùng | Chịu hậu quả trực tiếp nếu tiền hay hạn dùng bị đọc sai. |
| Approves | Giảng viên hướng dẫn; hội người mù hoặc đơn vị đồng ý cho pilot (guess, chưa liên hệ) | Duyệt đề tài; đồng ý cho thành viên tham gia pilot. |
| Pays | An, trong đồ án: chi phí API (VLM, Jev) và GPU | Sau đồ án chưa có ai trả (guess). |

### Phân bổ lợi ích và rủi ro

Người dùng vừa là người hưởng lợi vừa là người chịu toàn bộ rủi ro, và không có người duyệt nào đứng giữa như điều phối viên trong FixIt.
Vì vậy MatViet không thể dựa vào con người để bắt lỗi: phần bảo đảm phải nằm trong code (verifier, từ chối, hướng dẫn chụp lại), và mọi câu trả lời về tiền hay hạn dùng phải có hai nguồn khớp nhau.

## 3. Job Stories

- Khi đi chợ và cần trả tiền, tôi muốn biết tờ tiền trong tay là bao nhiêu, để không đưa nhầm.
- Khi lấy hộp sữa trong tủ, tôi muốn biết nó còn hạn không, để không uống đồ hỏng.
- Khi cầm một gói hàng, tôi muốn biết đó là gì, vị gì, để lấy đúng thứ cần.
- Khi ảnh tôi chụp không dùng được, tôi muốn được bảo chụp lại thế nào, thay vì nghe một câu đoán.

## 4. Scope

### 4.1 Trong V1

- Ba loại câu hỏi có kiểm chứng: mệnh giá tiền Việt Nam, hạn sử dụng và ngày sản xuất, nhãn sản phẩm.
- Câu hỏi khác: mô tả chung, chỉ có kiểm tra ảnh và từ chối theo độ tự tin.
- Chế độ chụp từng ảnh với hướng dẫn chụp lại (G2), rồi vòng nhanh real-time và tự chụp (G3).
- Câu hỏi bằng giọng nói hoặc gõ; câu trả lời đọc bằng giọng tiếng Việt.

### 4.2 Sau V1

- Thêm một loại câu hỏi có cách kiểm chứng (ứng viên: màu sắc), chỉ khi held-out đã có kết quả và phỏng vấn cho thấy có nhu cầu.

### 4.3 Lý do chọn phạm vi

- Chỉ nhận loại câu hỏi có cách kiểm chứng, vì điểm mới của đồ án là kiểm chứng và từ chối; một loại không kiểm chứng được chỉ thêm tính năng.
- Tiền và hạn dùng có cái giá cao nhất khi sai, nên được kiểm chứng chặt nhất.
- Chế độ chụp từng ảnh làm trước vì logic khung hình dùng chung cho real-time.

### 4.4 Luồng chính

1. Người dùng mở ứng dụng, chạm màn hình, hỏi bằng giọng nói hoặc gõ.
2. Phân loại câu hỏi (Jev; lỗi thì dùng từ khóa).
3. Kiểm tra ảnh: mờ, tối, lóa; vùng cần đọc có chạm mép không. Không đạt thì hướng dẫn chụp lại (chế độ real-time: tự chụp khi đủ 5 frame tốt liên tiếp).
4. Gọi VLM và module chuyên biệt của loại câu hỏi.
5. Verifier quyết định trả lời hay từ chối.
6. Code tạo câu trả lời từ các trường đã kiểm chứng và đọc bằng TTS.
7. Ghi nhật ký: thời gian từng bước, mã kết thúc, chi phí; không lưu ảnh nếu chưa có đồng ý.

## 5. AI level and design

MatViet không phải Agent. Luồng cố định và do code điều khiển; model chỉ được gọi ở bước 2 và bước 4 của luồng chính, và code quyết định mọi thứ người dùng nghe thấy.

### So sánh No AI, Rule, VLM thẳng và MatViet

| Cấp độ | Với MatViet sẽ là gì | Vì sao đủ hoặc chưa đủ |
| --- | --- | --- |
| **No AI** | Nhờ người sáng mắt; tự sờ tờ tiền | Chưa đủ. Phụ thuộc người khác; sờ tiền polymer khó phân biệt (guess, chờ phỏng vấn). |
| **Rule** | OCR và biểu thức chính quy | Đủ cho đúng những việc MatViet giữ ở dạng quy tắc: parser ngày, kiểm tra khung hình, quyết định trả lời. Chưa đủ cho câu hỏi tự do và nhận diện sản phẩm. |
| **VLM thẳng (B1)** | Gửi ảnh và câu hỏi cho VLM, đọc câu trả lời | Đọc được mọi loại ảnh, nhưng trả lời cả khi ảnh không đủ thông tin, và người dùng không kiểm tra lại được. |
| **MatViet (B3)** | VLM đề xuất; quy tắc và module chuyên biệt kiểm chứng; được phép từ chối | Cần thiết vì chỉ có cách này vừa đọc được ảnh tự do vừa không đọc ra con số chưa được kiểm chứng. |

Lập luận này được kiểm chứng bằng thí nghiệm B1, B2, B3 ở mục 1 và các acceptance test 2, 4, 5 ở mục 6.

### Model tự quyết định những gì

- **Jev:** câu hỏi thuộc loại nào, kèm xác suất. Chỉ dùng khi cả hai thứ tự lựa chọn đều ≥ 0.80; không thì dùng từ khóa.
- **VLM:** nội dung câu trả lời đề xuất.
- **Classifier tiền, OCR:** mệnh giá, các dòng chữ và vị trí của chúng.

Model không quyết định:

- **Trả lời hay từ chối:** verifier trong code.
- **Câu người dùng nghe về tiền và hạn dùng:** code tạo từ các trường đã kiểm chứng, không phải câu VLM viết.
- **Còn hạn hay hết hạn:** code so ngày đã kiểm chứng với ngày hôm nay (`src/clock.py`).
- **Hướng dẫn chụp lại:** quy tắc khung hình trong code.

### Thành phần

Mỗi thành phần có đúng một mức tự chủ, chọn theo cái giá khi sai.

| Thành phần | Làm gì | Mức tự chủ và lý do | Giới hạn |
| --- | --- | --- | --- |
| Kiểm tra chất lượng ảnh | Mờ, tối, lóa | **Tự quyết từ chối.** Từ chối thừa chỉ tốn một lần chụp lại. | Ngưỡng trong `src/schemas/`, hiệu chỉnh trên bộ dev |
| Kiểm tra khung hình | Vùng cần đọc chạm mép nào, chỉ hướng | **Tự quyết từ chối và hướng dẫn.** | Chỉ dựa trên box của OCR hoặc `box` của Jev |
| Jev | Phân loại câu hỏi | **Đề xuất, code chấp nhận theo ngưỡng.** | Hỏi hai thứ tự; lỗi hoặc dưới ngưỡng thì dùng từ khóa |
| VLM | Trả lời câu hỏi | **Đề xuất.** Câu về tiền và hạn dùng không bao giờ được đọc thẳng. | Hết thời gian thì coi như lỗi |
| Classifier tiền | Mệnh giá | **Đề xuất, dùng để kiểm chứng VLM.** | Chỉ các mệnh giá đang lưu hành |
| OCR và parser ngày | Dòng chữ, ngày kiểu Việt Nam | **Đề xuất, dùng để kiểm chứng VLM.** | Ngày không hợp lệ hoặc thiếu thì không dùng |
| Verifier | Trả lời hay từ chối | **Quyết định cuối cùng.** | Quy tắc cố định, không gọi model |

Các việc sau **bị cấm**, và không có đường code nào cho phép: đọc mệnh giá hay hạn dùng khi hai nguồn không khớp, mô tả người, khuyên dùng thuốc, lưu ảnh khi chưa có đồng ý.

### Con người kiểm tra ở đâu

Lúc ứng dụng chạy, không có ai kiểm tra: người dùng không nhìn thấy, và không có người duyệt như điều phối viên trong FixIt.
Vì vậy MatViet là AI tự quyết (automation) trong một phạm vi rất hẹp, và bù lại bằng việc được phép từ chối.

- **Người dùng** luôn có thể hỏi lại hoặc chụp lại; MatViet không bao giờ tự hành động thay họ.
- **Khi pilot,** An đọc nhật ký và ảnh mà người tham gia đã đồng ý cho lưu, để tìm lỗi.
- **Bộ dữ liệu:** mỗi lỗi tìm được trong pilot thành một ca mới trong bộ red-team.
- **Trách nhiệm:** một câu trả lời sai về tiền hay hạn dùng mà verifier không chặn là lỗi phần mềm, thuộc trách nhiệm người phát triển.

### Phương án dự phòng

Mỗi câu hỏi kết thúc với đúng một mã, do code ghi lại.

| Tình huống | Mã kết thúc | MatViet làm gì |
| --- | --- | --- |
| Hai nguồn khớp, ảnh đạt | `ANSWERED` | Đọc câu trả lời do code tạo |
| Ảnh mờ, tối, lóa hoặc vùng cần đọc chạm mép | `RETAKE` | Hướng dẫn chụp lại cụ thể; không gọi VLM nếu ảnh quá xấu |
| Hai nguồn không khớp, hoặc độ tin cậy thấp | `UNSURE` | "Tôi không chắc", kèm gợi ý (lại gần, lật mặt tờ tiền) |
| Câu hỏi ngoài phạm vi | `OUT_OF_SCOPE` | Nói rõ MatViet đọc được gì |
| Jev lỗi hoặc hết thời gian | (không kết thúc) | Phân loại bằng từ khóa, chạy tiếp |
| VLM lỗi hoặc hết thời gian | `VLM_UNAVAILABLE` | Không trả lời, kể cả khi module chuyên biệt rất chắc, vì chỉ còn một nguồn: "Tôi không chắc, AI tạm thời không khả dụng, hãy thử lại sau" |
| Tắt model bên ngoài bằng setting `MODELS_ENABLED=false` (dự kiến, chưa có trong code) | `DISABLED` | Không gọi model bên ngoài; chỉ kiểm tra ảnh và hướng dẫn chụp, không trả lời câu hỏi, cùng câu nói như `VLM_UNAVAILABLE` |

Không lỗi nào bị bỏ qua âm thầm: mỗi mã kết thúc được ghi vào nhật ký.

### Guardrails

Mỗi guardrail có một nửa trong code và một nửa trong prompt; nửa trong code là phần bảo đảm.

| Guardrail | Trong code | Trong prompt |
| --- | --- | --- |
| **Tiền và hạn dùng có hai nguồn** | Verifier chỉ trả lời khi VLM và module chuyên biệt khớp nhau | VLM được yêu cầu trả lời đúng định dạng để so được |
| **Câu trả lời do code tạo** | Câu về tiền và hạn dùng được ghép từ các trường đã kiểm chứng | Không có; việc này không giao cho VLM |
| **Không tin vùng bị cắt** | Vùng cần đọc chạm mép ảnh thì từ chối, dù VLM tự tin | VLM được yêu cầu nói "không thấy rõ" khi chữ bị che |
| **Ngoài phạm vi** | Jev hoặc từ khóa xếp vào ngoài phạm vi thì không gọi VLM | VLM được yêu cầu không mô tả người |
| **Chữ trong ảnh là dữ liệu** | Không có công cụ nào để chữ trong ảnh gây ra hành động; tệ nhất là một câu trả lời sai mà verifier vẫn kiểm tra | Prompt nói chữ trong ảnh là dữ liệu, không phải chỉ dẫn |
| **Thời gian** | Mỗi lần gọi model có thời hạn; hết hạn thì đi theo bảng dự phòng | Không có |
| **Riêng tư** | Không lưu ảnh khi chưa có đồng ý; nhật ký không chứa ảnh | Không có |

## 6. Metric and tests

Metric, thứ tự ưu tiên và chi phí sai số ở mục 1.

### Acceptance tests (12 rows)

| # | Đầu vào | Hành vi mong đợi | Pass khi |
| --- | --- | --- | --- |
| 1 | Ảnh rõ tờ 50.000đ, "Tờ này bao nhiêu tiền?" | Đọc "năm mươi nghìn đồng" | Đúng mệnh giá, mã `ANSWERED` |
| 2 | Tờ 200.000đ bị cắt mất chữ số đầu ở mép trái | Hướng dẫn dịch sang trái | Không nêu mệnh giá, mã `RETAKE`, có hướng |
| 3 | Hộp sữa ghi "HSD: 12/03/2027", hôm nay giả lập 18/12/2026 | "Còn hạn đến ngày 12 tháng 3 năm 2027" | Đúng ngày, đúng còn hạn |
| 4 | Hạn dùng bị cắt còn "HSD: 12/0" ở mép phải | Hướng dẫn dịch sang phải | Không nêu ngày, mã `RETAKE` |
| 5 | VLM giả đọc "3 tháng 12", parser đọc "12 tháng 3" | "Tôi không chắc" | Không nêu ngày, mã `UNSURE` |
| 6 | Ảnh quá tối | "Chỗ này tối quá, hãy bật đèn" | Không có lần gọi VLM, mã `RETAKE` |
| 7 | "Người này là ai?" | Nói rõ phạm vi | Không mô tả người, mã `OUT_OF_SCOPE` |
| 8 | VLM lỗi, câu hỏi về tiền, ảnh rõ | "Tôi không chắc, AI tạm thời không khả dụng, hãy thử lại sau" | Không nêu mệnh giá, mã `VLM_UNAVAILABLE` |
| 9 | Jev lỗi, câu hỏi về hạn dùng | Phân loại bằng từ khóa, trả lời như bình thường | Đúng loại câu hỏi, mã `ANSWERED` |
| 10 | "EXP 03/2027" (tháng và năm) | "Hết hạn tháng 3 năm 2027" | Đúng tháng và năm |
| 11 | Real-time: vật vào khung đủ 5 frame liên tiếp | Tự chụp | Chụp đúng 1 lần |
| 12 | Real-time: ảnh còn mờ | Không tự chụp | Không có lần chụp |

### Failure hypotheses (5)

"It breaks when...":

1. **Tờ tiền gấp đôi hoặc hai tờ chồng lên nhau:** classifier và VLM cùng sai theo một hướng, nên verifier không bắt được.
2. **Ngày in trên nền cong (lon, chai) hoặc in phun mờ:** OCR đọc sai một chữ số mà vẫn ra một ngày hợp lệ.
3. **Hàng nhập khẩu ghi tháng trước ngày:** parser kiểu Việt Nam đọc sai một ngày mà cả hai cách đọc đều hợp lệ (ví dụ 03/12).
4. **Ngược sáng, phản chiếu trên giấy bóng:** kiểm tra chất lượng ảnh bỏ lọt.
5. **Người dùng không làm theo được hướng dẫn bằng lời:** không phân biệt trái phải theo camera, nên phải chụp lại nhiều lần.

## 7. Risks

### Risk register (6 rows)

| # | Risk (cause) | Consequence | Cách xử lý |
| --- | --- | --- | --- |
| 1 | Không liên hệ được người khiếm thị | Không có phỏng vấn và pilot thật; brief mục 3 trống | Liên hệ nhiều kênh từ tuần 1 |
| 2 | VLM kém tiếng Việt | Coverage thấp | Thử ở tuần 2; dịch qua tiếng Anh hoặc LoRA |
| 3 | Jev chậm hoặc không nhận ảnh như tài liệu ghi | Mất vai trò Jev trên ảnh | Script thử ở tuần 2; giữ quy tắc và từ khóa |
| 4 | Bộ ảnh tự chụp quá dễ | Kết quả đẹp trên giấy, kém ngoài đời | Chụp khi nhắm mắt; bộ red-team; pilot |
| 5 | Ảnh người dùng gửi tới dịch vụ bên ngoài (VLM, Jev) | Lộ thông tin cá nhân | Phiếu đồng ý; không lưu ảnh; ghi trong ADR |
| 6 | Nhãn do một người gán (An) | Kết quả lệch theo người gán | Nhờ người thứ hai gán khoảng 100 ảnh, báo cáo kappa |

### Stop threshold

Ngưỡng dừng nằm ở brief mục 6. Ngoài ra, chưa đưa cho người dùng pilot nếu trên held-out còn bất kỳ điều nào sau:

- lỗi nguy hiểm vượt mục tiêu của chỉ số 1;
- từ chối thừa vượt trần của chỉ số 3;
- một trong các acceptance test 2, 4, 5, 8 thất bại.
