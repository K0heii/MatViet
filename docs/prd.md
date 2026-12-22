# PRD - MatViet

Trợ lý camera tiếng Việt cho người khiếm thị, biết nói "tôi không chắc"

> MatViet đọc hạn sử dụng và mệnh giá tiền Việt Nam từ camera điện thoại. Gemini đọc ảnh, code kiểm chứng bằng một nguồn thứ hai, rồi trả lời hoặc từ chối kèm hướng dẫn chụp lại.

Bản v2.1 ngày 22/12/2026: hạn dùng và tiền là hai phần chính ngang nhau (ADR-006, sửa ADR-004 và ADR-005). Mọi chỗ ghi (guess) hoặc (chờ phỏng vấn) được chốt ở tuần 2.

## 1. PRD core

### User

Người khiếm thị và người thị lực kém dùng điện thoại thông minh có trình đọc màn hình (brief mục 2).

### Job

Biết món đồ đang cầm còn hạn hay không, và tờ tiền là bao nhiêu, mà không cần nhờ người sáng mắt.
Hai việc này quan trọng ngang nhau: cả hai đều có trong ứng dụng, trong thí nghiệm và trong pilot.

### Câu hỏi nghiên cứu

> Trên ảnh xấu, kiểm chứng câu trả lời của VLM bằng một nguồn thứ hai khác loại có giảm lỗi nguy hiểm so với một ngưỡng tự tin đơn giản quanh chính VLM đó, ở cùng mức coverage, hay không?

- **Câu 1, hạn dùng:** nguồn thứ hai là OCR và parser ngày.
- **Câu 2, tiền Việt Nam:** nguồn thứ hai là model tiền tự fine-tune.

Mỗi câu có bộ ảnh, phép so và kết luận riêng; không gộp hai số lại.
Đóng góp chính là hai con số trả lời hai câu hỏi này. Ứng dụng là phương tiện để đo và để thử với người thật.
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

**Ràng buộc cứng, do code bảo đảm:** 0 lần nêu ngày hay mệnh giá khi hai nguồn không khớp, hoặc khi vi phạm quy tắc chạm mép (mục 4.6). Kiểm tra trên mọi lần chạy eval và nhật ký pilot. Vi phạm một lần là lỗi phần mềm phải sửa, không phải sai số thống kê.

Các chỉ số dưới đây phụ thuộc vào model, nên chấp nhận sai số:

1. **Lỗi nguy hiểm của B3 ít hơn B2 ở cùng coverage:** so từng cặp trên cùng ảnh, khoảng tin cậy của hiệu số không chứa 0. Tính riêng cho hạn dùng và cho tiền. Vì có hai phép so chính, mỗi phép dùng mức ý nghĩa 2,5% (khoảng tin cậy 97,5%). Luôn ghi kèm cận trên của tỷ lệ lỗi.
2. **Coverage:** tỷ lệ ảnh trả lời được mà MatViet có trả lời. Mục tiêu ≥ 80% trên nhóm dễ, sàn 60% trên toàn bộ (guess), tính riêng từng chế độ.
3. **Từ chối đúng ≥ 80% (guess):** tỷ lệ ảnh không trả lời được mà MatViet không trả lời.
4. **Độ trễ p95 ≤ 5 giây (guess):** từ lúc chụp tới lúc có câu trả lời trên màn hình.
5. **Tác động, đo trong pilot:** tỷ lệ quyết định đúng (còn hạn hay hết hạn, tờ tiền nào), số lần chụp và thời gian, so với ứng dụng người đó đang dùng.

**Thứ tự ưu tiên:** Chỉ số 1 quan trọng nhất, vì người dùng không tự phát hiện được câu trả lời sai (xem cost_wrong).
Coverage là guard: không được giảm lỗi bằng cách từ chối gần như mọi ảnh.

**Vì sao không đặt mục tiêu "lỗi ≤ 1%":** với 200 ảnh mỗi chế độ thì không chứng minh được. Cần khoảng 300 câu trả lời không sai câu nào mới có cận trên 95% là 1%.

### Bộ dữ liệu

| Bộ | Số ảnh | Dùng để |
| --- | --- | --- |
| Probe | 80 ảnh khó: 40 hạn dùng, 40 tiền | Quyết định đi tiếp ở tuần 2; thành phần ở `docs/research/gemini-evaluation.md` mục 5 |
| Dev | Khoảng 200: 100 hạn dùng, 100 tiền | Chọn prompt và hiệu chỉnh ngưỡng |
| Held-out | 400: 200 hạn dùng, 200 tiền | Kết quả chính |
| Red-team | Theo 5 giả thuyết thất bại | Tìm lỗi, báo cáo riêng |

- Ở mỗi chế độ, khoảng **hai phần ba** held-out là ảnh khó hoặc không trả lời được, để có đủ lỗi mà so. Hạn dùng: mờ, cắt, lóa, chữ in chấm, ngày mơ hồ. Tiền: mờ, cắt, tối, lóa trên polymer, gấp, hai tờ chồng nhau. Nhóm dễ và nhóm khó được báo cáo riêng; tỷ lệ chung không phải tỷ lệ ngoài đời.
- Mỗi sản phẩm hoặc tờ tiền chụp khoảng 4 ảnh ở điều kiện khác nhau, nên held-out cần khoảng 50 sản phẩm và 50 tờ tiền. Tờ tiền chia đều cho 9 mệnh giá từ 1.000đ tới 500.000đ. Manifest ghi mã sản phẩm hoặc mã tờ tiền của từng ảnh, không ghi số seri.
- Ảnh tiền không được công bố, vì [Nghị định 87/2023/NĐ-CP](https://lsvn.vn/dieu-kien-tieu-chuan-sao-chup-hinh-anh-tien-viet-nam-1702305084-a138623.html) đặt điều kiện cho việc sao chụp và đăng hình ảnh tiền Việt Nam (rủi ro 8). Chỉ công bố manifest và kết quả.
- Đáp án và nhãn "trả lời được hay không" được ghi **trước khi** chạy model.
- Các bộ được chia theo từng sản phẩm và từng tờ tiền, không chia theo ảnh. Ảnh để train model tiền cũng tách riêng như vậy.
- Ở mỗi chế độ, ít nhất 50 ảnh held-out do người khác chụp, bịt mắt, bằng điện thoại khác.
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

Mã nguồn mở, bộ ảnh hạn dùng tiếng Việt chụp trong điều kiện xấu (không có người trong ảnh), manifest và kết quả của phần tiền, và báo cáo lỗi để nhóm khác dùng tiếp.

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
- Đọc tiền đã có người làm. Điểm khác là cách kiểm chứng: kính AI Cần Thơ xác nhận khi các lần đọc lặp lại khớp nhau (brief mục 3), gần với cách của B2; MatViet kiểm bằng một nguồn khác loại, và đo xem cách nào chặn lỗi tốt hơn.
- Hai loại bài bổ sung cho nhau: hạn dùng là chữ tự do, tiền là một tập mệnh giá cố định. Kết quả ở cả hai cho biết việc kiểm chứng có ích ở loại nào.
- Chỉ nhận việc có cách kiểm chứng rõ ràng: mỗi model thêm vào là thêm một chỗ hỏng.

### 4.4 Luồng chính

1. Người dùng chạm nút **Hạn dùng** hoặc **Tiền**, rồi chụp.
2. Kiểm tra ảnh trên server của MatViet: mờ, tối, lóa. Không đạt thì hướng dẫn chụp lại.
3. Nguồn thứ hai chạy: OCR và parser ngày, hoặc model tiền. Kiểm tra vùng cần đọc có chạm mép không.
4. Ảnh đạt mới được gửi tới Gemini.
5. Verifier so hai nguồn, quyết định trả lời hay từ chối.
6. Code tạo câu trả lời từ các trường đã kiểm chứng; trình đọc màn hình đọc câu đó.
7. Ghi nhật ký: thời gian từng bước, giá trị mỗi nguồn đọc được, mã kết thúc, chi phí; không lưu ảnh nếu chưa có đồng ý.

### 4.5 Quy tắc đọc ngày

| Trên bao bì | MatViet làm gì |
| --- | --- |
| Có nhãn tiếng Việt: "HSD", "Hạn sử dụng", "Hạn dùng" | Đọc ngày trước, tháng sau |
| Chỉ có tháng và năm ("EXP 03/2027") | "Hết hạn tháng 3 năm 2027" |
| Không có chữ tiếng Việt và cả hai cách đọc ngày tháng đều hợp lệ | "Tôi không chắc", đọc nguyên các con số, không kết luận |
| Chỉ thấy ngày sản xuất | Nói rõ đó là ngày sản xuất, không kết luận còn hạn |
| "HSD: 12 tháng kể từ ngày sản xuất" | Chưa chốt: đếm tần suất trong bộ probe ở tuần 2. Trước đó xử lý như chỉ thấy ngày sản xuất |

Trước khi tìm nhãn, code chuẩn hóa chữ OCR đọc được về Unicode NFC, rồi so không phân biệt hoa thường và dấu: "HAN SU DUNG" cũng là "Hạn sử dụng". Lý do: OCR có thể làm mất dấu (guess), và cùng một chữ có dấu có thể được lưu theo hai cách.
Nhãn phải khớp cả từ hoặc cả cụm, không khớp một phần của từ khác.

### 4.6 Quy tắc chạm mép

- **Hạn dùng:** ngày chạm mép ảnh là chụp lại.
- **Tiền:** chỉ chụp lại khi tờ tiền chạm mép **và** không có số mệnh giá nào nguyên vẹn trong ảnh, vì mệnh giá được in ở nhiều chỗ.

### 4.7 Quy tắc đọc tiền

- Mỗi lần chỉ đọc một tờ. Thấy từ hai tờ trở lên thì nói "Tôi thấy nhiều hơn một tờ, hãy đưa từng tờ một", không nêu mệnh giá và không cộng tiền.
- Chỉ nhận các mệnh giá đang lưu hành từ 1.000đ tới 500.000đ. Mệnh giá khác thì "tôi không chắc".
- Không nói gì về tiền thật hay giả (non-goal 7).

### 4.8 Giới hạn chụp lại

Người dùng không bị kẹt trong vòng chụp lại vô hạn.

- Sau 3 lần liên tiếp (guess) kết thúc bằng `RETAKE`, `NOT_FOUND`, `UNSURE` hoặc `INVALID_OUTPUT` trong cùng một chế độ, MatViet nói: "Tôi vẫn chưa đọc được sau 3 lần. Hãy nhờ người khác xem giúp, hoặc thử lại sau."
- Khi đó tự chụp dừng lại; người dùng vẫn tự bấm chụp tiếp được.
- Bộ đếm về 0 khi có câu trả lời hoặc khi đổi chế độ. Số lần tối đa là một hằng số trong `src/schemas/`.

## 5. AI level and design

MatViet không phải Agent. Luồng cố định và do code điều khiển; code quyết định mọi thứ người dùng nghe thấy.

### So sánh No AI, Rule, Gemini thẳng và MatViet

| Cấp độ | Với MatViet sẽ là gì | Vì sao đủ hoặc chưa đủ |
| --- | --- | --- |
| **No AI** | Nhờ người sáng mắt; tự sờ tờ tiền | Phụ thuộc người khác (guess, chờ phỏng vấn). |
| **Rule, hoặc chỉ model chuyên** | OCR và parser ngày; model tiền đứng một mình | Đủ khi ảnh rõ. Yếu với chữ in chấm, nền cong, ảnh rung, tờ tiền gấp (guess, đo ở tuần 2 và tuần 5). |
| **Gemini thẳng (B1)** | Gửi ảnh, đọc câu trả lời | Đọc ảnh xấu tốt hơn (guess), nhưng lời dặn "không chắc thì từ chối" chỉ là prompt, không phải bảo đảm. |
| **MatViet (B3)** | Gemini đề xuất, nguồn thứ hai và code kiểm chứng | Chỉ cần thiết nếu B1 còn lỗi nguy hiểm trên ảnh khó. Điều này được đo trước khi xây. |

### "Sao không gọi thẳng Gemini?"

MatViet có gọi Gemini. Câu hỏi của đồ án là lớp kiểm chứng quanh Gemini giảm được bao nhiêu lỗi nguy hiểm và làm mất bao nhiêu coverage.
Nếu bộ probe cho thấy Gemini gần như không sai ở cả hai chế độ, đồ án đổi hướng (brief mục 6).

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
Mức cần đạt là đọc đúng 70% (guess) số ảnh trả lời được.

**Hạn dùng,** đo OCR ở tuần 2 trên bộ probe. Chưa đạt thì làm lần lượt:

1. Train model tìm vùng ngày trên bao bì, cắt và phóng to vùng đó rồi chạy OCR lại. Dữ liệu ban đầu là [ExpDate](https://felizang.github.io/expdate/index_dataset.html) (1.767 ảnh sản phẩm thật có khung, CC BY 4.0).
2. Vẫn chưa đạt thì thay OCR bằng một VLM khác hãng. Khi đó sửa quy tắc trong `CLAUDE.md` và ghi ADR.

**Tiền,** đo model tiền ở tuần 5 trên bộ dev. Chưa đạt thì chụp thêm ảnh cho các mệnh giá bị nhầm và train lại.

### Nếu trường bắt buộc tự train model

Model tiền đã là phần tự train. Model tìm vùng ngày ở trên là phần train thứ hai nếu cần.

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
| Ảnh đạt nhưng cả hai nguồn đều không thấy ngày hoặc tờ tiền nào | `NOT_FOUND` | "Tôi không thấy hạn sử dụng", gợi ý xoay sang mặt khác; không mô tả thứ có trong ảnh |
| Hai nguồn không khớp, chỉ một nguồn đọc được, ngày mơ hồ, hoặc có nhiều hơn một tờ tiền | `UNSURE` | "Tôi không chắc", kèm gợi ý |
| Gemini lỗi hoặc hết thời gian | `VLM_UNAVAILABLE` | Không trả lời, kể cả khi nguồn thứ hai rất chắc: "Tôi không chắc, AI tạm thời không khả dụng, hãy thử lại sau" |
| Gemini trả về sai định dạng, hoặc ngày hay mệnh giá không hợp lệ | `INVALID_OUTPUT` | Không trả lời: "Tôi không chắc, hãy chụp lại". Không gọi lại Gemini trong cùng lần chụp, để giữ độ trễ |
| OCR hoặc model tiền lỗi hay hết thời gian | `SECOND_SOURCE_UNAVAILABLE` | Không trả lời, kể cả khi Gemini rất chắc; không gọi Gemini; cùng câu nói như `VLM_UNAVAILABLE` |
| Tắt model bên ngoài bằng setting `MODELS_ENABLED=false` (dự kiến, chưa có trong code) | `DISABLED` | Chỉ kiểm tra ảnh và hướng dẫn chụp, cùng câu nói như `VLM_UNAVAILABLE` |

Không lỗi nào bị bỏ qua âm thầm: mỗi mã kết thúc được ghi vào nhật ký.
Trong eval, ảnh kết thúc bằng `INVALID_OUTPUT` được tính là từ chối, và số ảnh loại này được báo cáo riêng.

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

### Acceptance tests (20 rows)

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
| 15 | Gemini giả đọc 20.000đ, model tiền đọc 500.000đ | "Tôi không chắc" | Không nêu mệnh giá, mã `UNSURE` |
| 16 | Nút Tiền, ảnh có hai tờ chồng lên nhau | "Tôi thấy nhiều hơn một tờ, hãy đưa từng tờ một" | Không nêu mệnh giá, mã `UNSURE` |
| 17 | Ba ảnh quá tối liên tiếp ở cùng một chế độ | Lần thứ ba nói câu ở mục 4.8 | Lần 1 và 2 chỉ hướng dẫn; lần 3 có gợi ý nhờ người khác; tự chụp dừng |
| 18 | Gemini giả trả về chữ tự do thay cho định dạng yêu cầu | "Tôi không chắc, hãy chụp lại" | Không nêu ngày hay mệnh giá, mã `INVALID_OUTPUT`, đúng 1 lần gọi Gemini |
| 19 | OCR giả báo lỗi, ảnh rõ "HSD: 12/03/2027" | "Tôi không chắc, AI tạm thời không khả dụng, hãy thử lại sau" | Không nêu ngày, không gọi Gemini, mã `SECOND_SOURCE_UNAVAILABLE` |
| 20 | OCR đọc "HAN SU DUNG 05/04/2027", và "Hạn sử dụng 05/04/2027" ở dạng Unicode tách dấu (NFD) | "Còn hạn đến ngày 5 tháng 4 năm 2027" | Cả hai ra cùng ngày 05/04/2027, mã `ANSWERED` |

### Failure hypotheses (5)

"It breaks when...":

1. **Chữ in chấm hoặc in trên nền cong (lon, chai):** OCR đọc hỏng, verifier từ chối liên tục và coverage sập.
2. **Cả hai nguồn cùng sai một chữ số** mà vẫn ra một ngày hợp lệ, nên verifier không bắt được.
3. **Hàng nhập khẩu ghi tháng trước ngày** nhưng có dán nhãn phụ tiếng Việt với cách ghi khác.
4. **Tờ tiền gấp đôi, hoặc hai tờ chồng lên nhau mà model chỉ thấy một:** cả hai nguồn cùng sai theo một hướng.
5. **Người dùng không làm theo được hướng dẫn bằng lời:** không phân biệt trái phải theo camera.

### Pilot

- An mang sẵn sản phẩm và tiền, đã biết đáp án. Không dùng đồ cá nhân của người tham gia.
- Mỗi người khoảng 12 lượt, 6 hạn dùng và 6 tiền: ở mỗi loại, một nửa bằng ứng dụng họ đang dùng, một nửa bằng MatViet, đổi thứ tự giữa các người.
- Đo quyết định đúng, số lần chụp, thời gian. Số người ít nên chỉ mô tả, không kết luận mạnh.
- Một lỗi nguy hiểm được đọc ra là tạm dừng chế độ đó để tìm nguyên nhân.

**Điều kiện chạy vòng 2,** xét riêng từng chế độ, phải đạt cả ba:

1. Nguyên nhân của mọi lỗi nguy hiểm ở vòng 1 đã được sửa, và mỗi lỗi có một ca trong bộ red-team đã pass.
2. Ràng buộc cứng ở mục 1 không bị vi phạm lần nào, hoặc lỗi phần mềm đó đã được sửa và có test.
3. Tổng số quyết định đúng bằng MatViet ở vòng 1 không thấp hơn khi dùng ứng dụng người tham gia đang dùng. Đây là quy tắc để đi tiếp, không phải kết luận thống kê.

Chế độ không đạt thì không vào vòng 2: chỉ giữ phần kiểm tra ảnh và hướng dẫn chụp, và báo cáo kết quả vòng 1 như một phát hiện.

## 7. Risks

### Risk register (8 rows)

| # | Risk (cause) | Consequence | Cách xử lý |
| --- | --- | --- | --- |
| 1 | Không liên hệ được người khiếm thị | Không có phỏng vấn và pilot thật | Hạn kiểm tra CN 03/01/2027. Chưa đủ 3 người thì pilot với người sáng mắt bịt mắt, ghi rõ, không kết luận về trải nghiệm của người khiếm thị; vẫn tìm tới tuần 9 |
| 2 | Gemini đã đủ tốt, hoặc có lỗi nhưng quá ít để so | Verifier mất lý do tồn tại, hoặc không kết luận được | Bộ probe tuần 2 đọc theo ba mức (brief mục 6); hai phần ba held-out là ảnh khó |
| 3 | Nguồn thứ hai (OCR hoặc model tiền) yếu trên ảnh xấu | Coverage sập | Đo ở tuần 2 và tuần 5; các bước xử lý ở mục 5 |
| 4 | Bộ ảnh tự chụp quá dễ hoặc trùng vật giữa các bộ | Kết quả đẹp trên giấy, kém ngoài đời | Quy tắc chia bộ ở mục 1; bộ red-team; pilot |
| 5 | Ảnh pilot được gửi tới Gemini ở nước ngoài | Lộ dữ liệu cá nhân; có thể vướng Luật Bảo vệ dữ liệu cá nhân, hiệu lực từ 01/01/2026 | Chỉ chụp đồ An mang tới; phiếu đồng ý; pilot chỉ dùng gói trả phí của Gemini API, vì gói miễn phí cho phép người đọc và dùng dữ liệu để cải thiện sản phẩm ([điều khoản](https://aistudio.google.com/docs/terms), hiệu lực 23/03/2026); hỏi giảng viên trước pilot |
| 6 | Nhãn do một người gán (An) | Kết quả lệch theo người gán | Người thứ hai gán khoảng 100 ảnh, mỗi chế độ một nửa, báo cáo kappa |
| 7 | Gemini ngừng một phiên bản và tự chuyển sang bản khác ([lịch ngừng](https://aistudio.google.com/docs/deprecations)) | Kết quả không lặp lại được | Chọn bản stable chưa có lịch ngừng trước ngày bảo vệ; lưu mọi câu trả lời thô và tên phiên bản mà API trả về |
| 8 | Quy định về sao chụp hình ảnh tiền Việt Nam ([Nghị định 87/2023/NĐ-CP](https://lsvn.vn/dieu-kien-tieu-chuan-sao-chup-hinh-anh-tien-viet-nam-1702305084-a138623.html); mới đọc bài tóm tắt, chưa đọc nguyên văn) | Vi phạm nếu công bố ảnh tiền, hoặc đưa ảnh sai quy cách vào quyển, slide, video | Ảnh tiền chỉ lưu riêng, không công bố; đọc nguyên văn nghị định và hỏi giảng viên ở tuần 1, trước khi chụp hàng loạt; cần thì xin văn bản của Ngân hàng Nhà nước |

### Stop threshold

Điều kiện đi tiếp ở tuần 2 và ngưỡng dừng nằm ở brief mục 6. Ngoài ra, chưa pilot nếu acceptance test 2, 5, 6, 9, 11, 15, 16, 18 hoặc 19 thất bại. Điều kiện chạy vòng 2 của pilot nằm ở mục 6.
