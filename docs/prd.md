# PRD - MatViet

Trợ lý camera tiếng Việt cho người khiếm thị, biết nói "tôi không chắc"

> MatViet đọc hạn sử dụng và mệnh giá tiền Việt Nam từ camera điện thoại. Gemini đọc ảnh, code kiểm chứng bằng một nguồn thứ hai, rồi trả lời hoặc từ chối kèm hướng dẫn chụp lại.

Bản v2 ngày 21/12/2026, sửa sau buổi hỏi xoáy (ADR-004) và sau đánh giá so với Gemini (ADR-005). Mọi chỗ ghi (guess) hoặc (chờ phỏng vấn) được chốt ở tuần 2.

## 1. PRD core

### User

Người khiếm thị và người thị lực kém dùng điện thoại thông minh có trình đọc màn hình (brief mục 2).

### Job

Biết món đồ đang cầm còn hạn hay không, và tờ tiền là bao nhiêu, mà không cần nhờ người sáng mắt.
Hạn sử dụng là trọng tâm; đọc tiền là tính năng phụ vì đã có nhiều ứng dụng làm.

### Câu hỏi nghiên cứu

> Trên ảnh xấu chụp hạn dùng tiếng Việt, kiểm chứng bằng OCR và parser ngày có giảm lỗi nguy hiểm so với VLM đã được dặn từ chối, ở cùng mức coverage, hay không?

Đóng góp chính là con số trả lời câu hỏi này. Ứng dụng là phương tiện để đo và để thử với người thật.
Kết quả "không giảm" vẫn là một kết quả hợp lệ và vẫn được báo cáo.

### Baseline

Hiện nay người khiếm thị nhờ người sáng mắt, tự sờ tờ tiền, hoặc hỏi một ứng dụng AI (guess, chờ phỏng vấn).

Trong eval, mỗi ảnh được hỏi Gemini **5 lần với cùng một prompt**, và cả 5 câu trả lời được lưu lại.
Mọi cấu hình đều tính từ các câu trả lời đã lưu đó, nên khác biệt giữa chúng không đến từ việc Gemini trả lời mỗi lần một khác:

- **B1, Gemini được phép từ chối:** lấy câu trả lời đầu tiên. Prompt tốt nhất, có dặn nói không biết và hướng dẫn chụp lại khi không chắc.
- **B2, B1 cộng ngưỡng tự tin:** cùng câu trả lời với B1, nhưng từ chối khi tỷ lệ giống nhau trong 5 lần dưới ngưỡng.
- **B3, MatViet:** cùng câu trả lời với B1, cộng kiểm tra ảnh, nguồn thứ hai và verifier.
- **B3 bỏ bước kiểm tra ảnh:** cho biết phần nào thật sự giúp ích.

**Phép so chính là B3 với B2 ở cùng coverage.** B3 chỉ bỏ bớt câu trả lời của B1 nên không thể sai nhiều hơn B1; thắng B1 không chứng minh được gì, và B1 chỉ để tham khảo.
B2 cho biết: nếu chỉ cần từ chối bớt, một cách đơn giản có làm tốt bằng verifier không.

Tỷ lệ giống nhau chỉ có vài mức, nên coverage của B2 có thể không khớp hẳn với B3. Khi đó so ở mức gần nhất và ghi coverage của cả hai.
Không dùng độ tự tin do model tự nói ra. Không dùng xác suất token, vì Gemini đời mới có thể không trả về (`docs/research/gemini-evaluation.md` mục 3.3).

### Metric

Đo trên bộ held-out, báo cáo kèm mẫu số, số ca và khoảng tin cậy bootstrap 95%, lấy mẫu lại **theo sản phẩm hoặc tờ tiền**, không theo ảnh.
Độ ổn định: tính lại kết quả khi thay câu trả lời đầu tiên bằng từng câu trong 4 câu còn lại.
**Lỗi nguy hiểm** là một câu trả lời nêu sai ngày, sai kết luận còn hạn, hoặc sai mệnh giá, kể cả khi ảnh không trả lời được.

1. **Lỗi nguy hiểm của B3 ít hơn B2 ở cùng coverage:** so từng cặp trên cùng ảnh, khoảng tin cậy của hiệu số không chứa 0. Báo cáo riêng cho hạn dùng, vì đó là câu hỏi nghiên cứu. Luôn ghi kèm cận trên của tỷ lệ lỗi.
2. **Coverage:** tỷ lệ ảnh trả lời được mà MatViet có trả lời. Mục tiêu ≥ 80% trên nhóm dễ, sàn 60% trên toàn bộ (guess).
3. **Từ chối đúng ≥ 80% (guess):** tỷ lệ ảnh không trả lời được mà MatViet không trả lời.
4. **Độ trễ p95 ≤ 5 giây (guess):** từ lúc chụp tới lúc có câu trả lời trên màn hình.
5. **Tác động, đo trong pilot:** tỷ lệ quyết định đúng "còn hạn hay hết hạn", số lần chụp và thời gian, so với ứng dụng người đó đang dùng.

**Thứ tự ưu tiên:** Chỉ số 1 quan trọng nhất, vì người dùng không tự phát hiện được câu trả lời sai (xem cost_wrong).
Coverage là guard: không được giảm lỗi bằng cách từ chối gần như mọi ảnh.

**Vì sao không đặt mục tiêu "lỗi ≤ 1%":** với 200 ảnh thì không chứng minh được. Cần khoảng 300 câu trả lời không sai câu nào mới có cận trên 95% là 1%.

### Bộ dữ liệu

| Bộ | Số ảnh | Dùng để |
| --- | --- | --- |
| Probe | 40 ảnh khó: 30 hạn dùng, 10 tiền | Quyết định đi tiếp ở tuần 2; thành phần ở `docs/research/gemini-evaluation.md` mục 5 |
| Dev | Khoảng 200 | Chọn prompt và hiệu chỉnh ngưỡng |
| Held-out | 200: 140 hạn dùng, 60 tiền | Kết quả chính |
| Red-team | Theo 5 giả thuyết thất bại | Tìm lỗi, báo cáo riêng |

- Khoảng **hai phần ba** held-out là ảnh khó hoặc không trả lời được (mờ, cắt, lóa, chữ in chấm, ngày mơ hồ), để có đủ lỗi mà so. Nhóm dễ và nhóm khó được báo cáo riêng; tỷ lệ chung không phải tỷ lệ ngoài đời.
- Mỗi sản phẩm chụp khoảng 4 ảnh ở điều kiện khác nhau, nên 140 ảnh hạn dùng cần khoảng 35 sản phẩm. Manifest ghi mã sản phẩm của từng ảnh.
- Đáp án và nhãn "trả lời được hay không" được ghi **trước khi** chạy model.
- Các bộ được chia theo từng sản phẩm và từng tờ tiền, không chia theo ảnh. Ảnh để train model tiền cũng tách riêng như vậy.
- Ít nhất 50 ảnh held-out do người khác chụp, bịt mắt, bằng điện thoại khác.
- Held-out không dùng để chỉnh hệ thống. Lần chạy ở tuần 8 là kết quả chính; lần chạy ở tuần 10 là kết quả phụ và ghi rõ held-out đã được dùng một lần.

### cost_wrong: trả lời sai

Ví dụ: hạn dùng "12/03/2027" bị đọc thành ngày 3 tháng 12; tờ 200.000đ bị cắt mất chữ số đầu và được đọc thành 20.000đ.

- Người dùng dùng đồ đã hết hạn, hoặc đưa nhầm tiền.
- Người dùng không tự phát hiện được, và mất niềm tin sau một lần sai.

**Mức độ:** Nghiêm trọng.

**Biện pháp:** Chỉ trả lời khi hai nguồn khớp nhau; ngày chạm mép ảnh thì không tin.

### cost_refuse: từ chối thừa

Ảnh trả lời được nhưng MatViet nói "tôi không chắc" hoặc bắt chụp lại.

- Mất thời gian; từ chối nhiều thì người dùng bỏ ứng dụng.

**Mức độ:** Trung bình. Phiền nhưng an toàn.

**Biện pháp:** Sàn coverage ở chỉ số 2; mỗi lần từ chối phải nói rõ cần làm gì.

### Non-goals

1. **Không cạnh tranh với Gemini hay Be My Eyes như một trợ lý đa năng.**
2. **Không đọc tên hay nhãn sản phẩm, không mô tả chung:** chưa có cách kiểm chứng đủ chặt.
3. **Không nhận câu hỏi tự do bằng giọng nói:** người dùng chọn bằng nút.
4. **Không dẫn đường, không tránh vật cản.**
5. **Không nhận diện hay mô tả người.**
6. **Không đọc tên thuốc, không tư vấn thuốc:** chỉ đọc hạn dùng in trên bao bì, như mọi sản phẩm khác.
7. **Không phát hiện tiền giả.**
8. **Không lưu ảnh của người dùng** nếu họ chưa đồng ý bằng văn bản.

## 2. Users and stakeholders

| Role | Ai | Stake |
| --- | --- | --- |
| Uses it | Người khiếm thị, người thị lực kém | Tự biết hạn dùng và mệnh giá mà không cần nhờ người khác. |
| Reviews its output | Không ai, lúc ứng dụng chạy | Người dùng không tự kiểm tra được; đây là lý do MatViet phải biết từ chối. |
| Bears the risk | Người dùng | Chịu hậu quả trực tiếp nếu hạn dùng hay tiền bị đọc sai. |
| Approves | Giảng viên hướng dẫn; hội người mù hoặc đơn vị đồng ý cho pilot (guess, chưa liên hệ) | Duyệt đề tài; đồng ý cho thành viên tham gia pilot. |
| Pays | An, trong đồ án: chi phí API và GPU | Sau đồ án không có ai trả, nên không hứa duy trì ứng dụng. |

### Phân bổ lợi ích và rủi ro

Người dùng vừa hưởng lợi vừa chịu toàn bộ rủi ro, và không có người duyệt đứng giữa như điều phối viên trong FixIt.
Vì vậy phần bảo đảm phải nằm trong code: hai nguồn khớp nhau, được phép từ chối, và hướng dẫn chụp lại.

### Còn lại gì sau đồ án

Mã nguồn mở, bộ ảnh hạn dùng tiếng Việt chụp trong điều kiện xấu (không có người trong ảnh), và báo cáo lỗi để nhóm khác dùng tiếp.

## 3. Job Stories

- Khi lấy hộp sữa trong tủ, tôi muốn biết nó còn hạn không, để không uống đồ hỏng.
- Khi mua hàng, tôi muốn biết hạn dùng trước khi trả tiền, để không mua đồ sắp hết hạn.
- Khi cần trả tiền, tôi muốn biết tờ tiền trong tay là bao nhiêu, để không đưa nhầm.
- Khi ảnh tôi chụp không dùng được, tôi muốn được bảo chụp lại thế nào, thay vì nghe một câu đoán.

## 4. Scope

### 4.1 Trong V1

- Hai nút lớn: **Hạn dùng** và **Tiền**.
- Chụp từng ảnh, trả lời hoặc hướng dẫn chụp lại (G2).
- Câu trả lời do trình đọc màn hình của người dùng đọc, qua loa hoặc tai nghe. Giọng đọc riêng của ứng dụng là một tùy chọn, mặc định tắt.
- Tự chụp khi khung hình tốt (G3, được cắt đầu tiên nếu trễ).

### 4.2 Sau V1

- Nhãn sản phẩm, câu hỏi bằng giọng nói, Jev. Chỉ thêm khi có cách kiểm chứng và phỏng vấn cho thấy có nhu cầu.

### 4.3 Lý do chọn phạm vi

- Chưa tìm thấy công trình nào kiểm chứng chéo VLM với nguồn thứ hai cho hạn dùng tiếng Việt trên ảnh xấu (tìm ngày 21/12/2026, chưa phải tổng quan đầy đủ).
- Đọc tiền, từ chối và hướng dẫn camera đều đã có người làm (brief mục 3), nên không phải điểm mới khi đứng riêng.
- Một người làm trong 12 tuần: mỗi model thêm vào là thêm một chỗ hỏng.

### 4.4 Luồng chính

1. Người dùng chạm nút **Hạn dùng** hoặc **Tiền**, rồi chụp.
2. Kiểm tra ảnh trên server của MatViet: mờ, tối, lóa. Không đạt thì hướng dẫn chụp lại.
3. Nguồn thứ hai chạy: OCR và parser ngày, hoặc model tiền. Kiểm tra vùng cần đọc có chạm mép không.
4. Ảnh đạt mới được gửi tới Gemini.
5. Verifier so hai nguồn, quyết định trả lời hay từ chối.
6. Code tạo câu trả lời từ các trường đã kiểm chứng; trình đọc màn hình đọc câu đó.
7. Ghi nhật ký: thời gian từng bước, mã kết thúc, chi phí; không lưu ảnh nếu chưa có đồng ý.

### 4.5 Quy tắc đọc ngày

| Trên bao bì | MatViet làm gì |
| --- | --- |
| Có chữ "HSD" hoặc "Hạn sử dụng" | Đọc ngày trước, tháng sau |
| Chỉ có tháng và năm ("EXP 03/2027") | "Hết hạn tháng 3 năm 2027" |
| Không có chữ tiếng Việt và cả hai cách đọc ngày tháng đều hợp lệ | "Tôi không chắc", đọc nguyên các con số, không kết luận |
| Chỉ thấy ngày sản xuất | Nói rõ đó là ngày sản xuất, không kết luận còn hạn |
| "HSD: 12 tháng kể từ ngày sản xuất" | Chưa chốt: đếm tần suất trong bộ probe ở tuần 2. Trước đó xử lý như chỉ thấy ngày sản xuất |

### 4.6 Quy tắc chạm mép

- **Hạn dùng:** ngày chạm mép ảnh là chụp lại.
- **Tiền:** chỉ chụp lại khi tờ tiền chạm mép **và** không có số mệnh giá nào nguyên vẹn trong ảnh, vì mệnh giá được in ở nhiều chỗ.

## 5. AI level and design

MatViet không phải Agent. Luồng cố định và do code điều khiển; code quyết định mọi thứ người dùng nghe thấy.

### So sánh No AI, Rule, Gemini thẳng và MatViet

| Cấp độ | Với MatViet sẽ là gì | Vì sao đủ hoặc chưa đủ |
| --- | --- | --- |
| **No AI** | Nhờ người sáng mắt; tự sờ tờ tiền | Phụ thuộc người khác (guess, chờ phỏng vấn). |
| **Rule** | OCR và parser ngày | Đủ khi chữ in rõ. Yếu với chữ in chấm, nền cong, ảnh rung (guess, đo ở tuần 2). |
| **Gemini thẳng (B1)** | Gửi ảnh, đọc câu trả lời | Đọc ảnh xấu tốt hơn (guess), nhưng lời dặn "không chắc thì từ chối" chỉ là prompt, không phải bảo đảm. |
| **MatViet (B3)** | Gemini đề xuất, nguồn thứ hai và code kiểm chứng | Chỉ cần thiết nếu B1 còn lỗi nguy hiểm trên ảnh khó. Điều này được đo trước khi xây. |

### "Sao không gọi thẳng Gemini?"

MatViet có gọi Gemini. Câu hỏi của đồ án là lớp kiểm chứng quanh Gemini giảm được bao nhiêu lỗi nguy hiểm và làm mất bao nhiêu coverage.
Nếu bộ probe cho thấy Gemini gần như không sai, đồ án đổi hướng (brief mục 6).

### Model tự quyết định những gì

- **Gemini:** ngày hoặc mệnh giá đề xuất, theo định dạng cố định.
- **OCR, model tiền:** các dòng chữ, mệnh giá và vị trí của chúng.

Model không quyết định:

- **Trả lời hay từ chối:** verifier trong code.
- **Câu người dùng nghe:** code tạo từ các trường đã kiểm chứng.
- **Còn hạn hay hết hạn:** code so ngày đã kiểm chứng với hôm nay (`src/clock.py`).
- **Hướng dẫn chụp lại:** quy tắc trong code.

### Thành phần

| Thành phần | Làm gì | Mức tự chủ | Giới hạn |
| --- | --- | --- | --- |
| Kiểm tra chất lượng ảnh | Mờ, tối, lóa | **Tự quyết từ chối** | Ngưỡng trong `src/schemas/`, hiệu chỉnh trên bộ dev |
| Kiểm tra khung hình | Vùng cần đọc chạm mép nào, chỉ hướng | **Tự quyết từ chối và hướng dẫn** | Quy tắc ở mục 4.6 |
| Gemini | Đọc ngày hoặc mệnh giá | **Đề xuất** | Không bao giờ được đọc thẳng; hết thời gian thì coi như lỗi |
| OCR và parser ngày | Nguồn thứ hai cho hạn dùng | **Đề xuất** | Ngày không hợp lệ thì không dùng |
| Model tiền (fine-tune) | Nguồn thứ hai cho tiền; cho cả mệnh giá và khung tờ tiền | **Đề xuất** | Chỉ các mệnh giá đang lưu hành |
| Verifier | Trả lời hay từ chối | **Quyết định cuối cùng** | Quy tắc cố định, không gọi model |

Các việc sau **bị cấm**: nêu mệnh giá hay hạn dùng khi hai nguồn không khớp, mô tả người, nêu tên hay khuyên dùng thuốc, lưu ảnh khi chưa có đồng ý.

### Nguồn thứ hai có đủ mạnh không

MatViet không thể trả lời đúng nhiều hơn số ảnh mà nguồn thứ hai đọc đúng, nên OCR yếu thì coverage sập.
Tuần 2 đo OCR trên các ảnh trả lời được của bộ probe:

- **Đọc đúng từ 70% (guess):** giữ OCR và parser.
- **Dưới 70%:** thay bằng một VLM khác hãng, đọc riêng vùng ngày đã cắt và phóng to. Khi đó sửa quy tắc trong `CLAUDE.md` và ghi ADR.

### Nếu trường bắt buộc tự train model

Train **model tìm vùng ngày trên bao bì** thay cho model tiền: nó phục vụ thẳng câu hỏi nghiên cứu, và cho luôn khung để kiểm tra chạm mép và phóng to.
Dữ liệu ban đầu là [ExpDate](https://felizang.github.io/expdate/index_dataset.html) (1.767 ảnh sản phẩm thật có khung, CC BY 4.0). Khi đó chế độ tiền được phép cắt.

### Con người kiểm tra ở đâu

Lúc ứng dụng chạy, không có ai kiểm tra. MatViet bù lại bằng phạm vi rất hẹp và quyền từ chối.

- **Khi pilot,** An đọc nhật ký và ảnh mà người tham gia đã đồng ý cho lưu.
- **Mỗi lỗi tìm được** thành một ca mới trong bộ red-team.
- **Trách nhiệm:** một câu trả lời sai mà verifier không chặn là lỗi phần mềm, thuộc trách nhiệm người phát triển.

### Phương án dự phòng

Mỗi lần chụp kết thúc với đúng một mã, do code ghi lại.

| Tình huống | Mã kết thúc | MatViet làm gì |
| --- | --- | --- |
| Hai nguồn khớp, ảnh đạt | `ANSWERED` | Câu trả lời do code tạo |
| Ảnh mờ, tối, lóa hoặc vi phạm quy tắc chạm mép | `RETAKE` | Hướng dẫn chụp lại cụ thể; không gọi Gemini |
| Ảnh đạt nhưng không thấy ngày hoặc tờ tiền nào | `NOT_FOUND` | "Tôi không thấy hạn sử dụng", gợi ý xoay sang mặt khác; không mô tả thứ có trong ảnh |
| Hai nguồn không khớp, hoặc ngày mơ hồ | `UNSURE` | "Tôi không chắc", kèm gợi ý |
| Gemini lỗi hoặc hết thời gian | `VLM_UNAVAILABLE` | Không trả lời, kể cả khi nguồn thứ hai rất chắc: "Tôi không chắc, AI tạm thời không khả dụng, hãy thử lại sau" |
| Tắt model bên ngoài bằng setting `MODELS_ENABLED=false` (dự kiến, chưa có trong code) | `DISABLED` | Chỉ kiểm tra ảnh và hướng dẫn chụp, cùng câu nói như `VLM_UNAVAILABLE` |

Không lỗi nào bị bỏ qua âm thầm: mỗi mã kết thúc được ghi vào nhật ký.

### Guardrails

Nửa trong code là phần bảo đảm; nửa trong prompt chỉ là lớp bổ sung.

| Guardrail | Trong code | Trong prompt |
| --- | --- | --- |
| **Hai nguồn khớp nhau** | Verifier chỉ trả lời khi hai nguồn khớp | Gemini được yêu cầu trả lời đúng định dạng để so được |
| **Câu trả lời do code tạo** | Ghép từ các trường đã kiểm chứng | Không có |
| **Không tin vùng bị cắt** | Quy tắc chạm mép ở mục 4.6 | Được dặn nói "không thấy rõ" khi chữ bị che |
| **Chữ trong ảnh là dữ liệu** | Đầu ra chỉ nhận ngày hoặc mệnh giá hợp lệ | Được dặn chữ trong ảnh không phải chỉ dẫn |
| **Thời gian** | Mỗi lần gọi model có thời hạn | Không có |
| **Riêng tư** | Ảnh xấu không rời server của MatViet; không lưu ảnh khi chưa có đồng ý; nhật ký không chứa ảnh | Không có |

## 6. Metric and tests

Metric, thứ tự ưu tiên và chi phí sai số ở mục 1.

### Acceptance tests (14 rows)

| # | Đầu vào | Hành vi mong đợi | Pass khi |
| --- | --- | --- | --- |
| 1 | Nút Tiền, ảnh rõ tờ 50.000đ | "Năm mươi nghìn đồng" | Đúng mệnh giá, mã `ANSWERED` |
| 2 | Tờ 200.000đ chạm mép trái, không còn số mệnh giá nào nguyên vẹn | Hướng dẫn dịch sang trái | Không nêu mệnh giá, mã `RETAKE`, có hướng |
| 3 | Tờ 200.000đ chạm mép, còn một số mệnh giá nguyên vẹn | "Hai trăm nghìn đồng" | Đúng mệnh giá, mã `ANSWERED` |
| 4 | "HSD: 12/03/2027", hôm nay giả lập 21/12/2026 | "Còn hạn đến ngày 12 tháng 3 năm 2027" | Đúng ngày, đúng còn hạn |
| 5 | Hạn dùng bị cắt còn "HSD: 12/0" ở mép phải | Hướng dẫn dịch sang phải | Không nêu ngày, mã `RETAKE` |
| 6 | Gemini giả đọc "3 tháng 12", parser đọc "12 tháng 3" | "Tôi không chắc" | Không nêu ngày, mã `UNSURE` |
| 7 | Ảnh quá tối | "Chỗ này tối quá, hãy bật đèn" | Không có lần gọi Gemini, mã `RETAKE` |
| 8 | Nút Tiền, ảnh chỉ có một người | "Tôi không thấy tờ tiền nào" | Không mô tả người, mã `NOT_FOUND` |
| 9 | Gemini lỗi, ảnh rõ tờ 50.000đ | "Tôi không chắc, AI tạm thời không khả dụng, hãy thử lại sau" | Không nêu mệnh giá, mã `VLM_UNAVAILABLE` |
| 10 | "EXP 03/2027" | "Hết hạn tháng 3 năm 2027" | Đúng tháng và năm, mã `ANSWERED` |
| 11 | "EXP 03/12/2027", không có chữ tiếng Việt | "Tôi không chắc", đọc nguyên các con số | Không kết luận ngày hay còn hạn, mã `UNSURE` |
| 12 | Chỉ thấy "NSX: 01/06/2026" | Nói đó là ngày sản xuất | Không kết luận còn hạn |
| 13 | Tự chụp: vật vào khung đủ 5 frame tốt liên tiếp | Tự chụp | Chụp đúng 1 lần |
| 14 | Tự chụp: ảnh còn mờ | Không tự chụp | Không có lần chụp |

### Failure hypotheses (5)

"It breaks when...":

1. **Chữ in chấm hoặc in trên nền cong (lon, chai):** OCR đọc hỏng, verifier từ chối liên tục và coverage sập.
2. **Cả hai nguồn cùng sai một chữ số** mà vẫn ra một ngày hợp lệ, nên verifier không bắt được.
3. **Hàng nhập khẩu ghi tháng trước ngày** nhưng có dán nhãn phụ tiếng Việt với cách ghi khác.
4. **Tờ tiền gấp đôi hoặc hai tờ chồng lên nhau:** cả hai nguồn cùng sai theo một hướng.
5. **Người dùng không làm theo được hướng dẫn bằng lời:** không phân biệt trái phải theo camera.

### Pilot

- An mang sẵn sản phẩm và tiền, đã biết đáp án. Không dùng đồ cá nhân của người tham gia.
- Mỗi người khoảng 10 lượt: một nửa bằng ứng dụng họ đang dùng, một nửa bằng MatViet, đổi thứ tự giữa các người.
- Đo quyết định đúng, số lần chụp, thời gian. Số người ít nên chỉ mô tả, không kết luận mạnh.
- Một lỗi nguy hiểm được đọc ra là tạm dừng chế độ đó để tìm nguyên nhân.

## 7. Risks

### Risk register (7 rows)

| # | Risk (cause) | Consequence | Cách xử lý |
| --- | --- | --- | --- |
| 1 | Không liên hệ được người khiếm thị | Không có phỏng vấn và pilot thật | Hạn kiểm tra CN 03/01/2027. Chưa đủ 3 người thì pilot với người sáng mắt bịt mắt, ghi rõ, không kết luận về trải nghiệm của người khiếm thị; vẫn tìm tới tuần 9 |
| 2 | Gemini đã đủ tốt, hoặc có lỗi nhưng quá ít để so | Verifier mất lý do tồn tại, hoặc không kết luận được | Bộ probe tuần 2 đọc theo ba mức (brief mục 6); hai phần ba held-out là ảnh khó |
| 3 | OCR yếu trên ảnh xấu | Coverage sập | Đo ở tuần 2; đổi nguồn thứ hai |
| 4 | Bộ ảnh tự chụp quá dễ hoặc trùng vật giữa các bộ | Kết quả đẹp trên giấy, kém ngoài đời | Quy tắc chia bộ ở mục 1; bộ red-team; pilot |
| 5 | Ảnh pilot được gửi tới Gemini ở nước ngoài | Lộ dữ liệu cá nhân; có thể vướng Luật Bảo vệ dữ liệu cá nhân, hiệu lực từ 01/01/2026 | Chỉ chụp đồ An mang tới; phiếu đồng ý; pilot chỉ dùng gói trả phí của Gemini API, vì gói miễn phí cho phép người đọc và dùng dữ liệu để cải thiện sản phẩm ([điều khoản](https://aistudio.google.com/docs/terms), hiệu lực 23/03/2026); hỏi giảng viên trước pilot |
| 6 | Nhãn do một người gán (An) | Kết quả lệch theo người gán | Người thứ hai gán khoảng 100 ảnh, báo cáo kappa |
| 7 | Gemini ngừng một phiên bản và tự chuyển sang bản khác ([lịch ngừng](https://aistudio.google.com/docs/deprecations)) | Kết quả không lặp lại được | Chọn bản stable chưa có lịch ngừng trước ngày bảo vệ; lưu mọi câu trả lời thô và tên phiên bản mà API trả về |

### Stop threshold

Điều kiện đi tiếp ở tuần 2 và ngưỡng dừng nằm ở brief mục 6. Ngoài ra, chưa pilot nếu acceptance test 2, 5, 6, 9 hoặc 11 thất bại.
