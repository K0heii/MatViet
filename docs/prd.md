# PRD - MatViet

Trợ lý camera tiếng Việt cho người khiếm thị, biết nói "tôi không chắc"

> MatViet đọc hạn sử dụng và mệnh giá tiền Việt Nam từ camera điện thoại. Gemini đọc ảnh, code kiểm chứng bằng một nguồn thứ hai, rồi trả lời hoặc từ chối kèm hướng dẫn chụp lại.

Bản v2.4 ngày 22/12/2026: hạn dùng và tiền là hai phần chính ngang nhau (ADR-006); thí nghiệm và quy tắc verifier sửa sau các lượt phản biện (ADR-007, ADR-008); cách chụp và giao diện sửa theo phỏng vấn (ADR-009). Mọi chỗ ghi (guess) được chốt ở tuần 2, trừ chỗ ghi mốc khác.

## 1. PRD core

### User

Người khiếm thị và người thị lực kém dùng điện thoại thông minh có trình đọc màn hình (brief mục 2).

### Job

Biết món đồ đang cầm còn hạn hay không, và tờ tiền là bao nhiêu, mà không cần nhờ người sáng mắt.
Hai việc này quan trọng ngang nhau: cả hai đều có trong ứng dụng, trong thí nghiệm và trong pilot.

### Câu hỏi nghiên cứu

> Trên ảnh xấu, kiểm chứng câu trả lời của VLM bằng một nguồn thứ hai khác loại có giảm lỗi nguy hiểm so với một ngưỡng tự tin đơn giản quanh chính VLM đó, khi cả hai trả lời cùng số ảnh, hay không?

- **Câu 1, hạn dùng:** nguồn thứ hai là OCR và parser ngày.
- **Câu 2, tiền Việt Nam:** nguồn thứ hai là model tiền tự fine-tune.

Mỗi câu có bộ ảnh, phép so và kết luận riêng; không gộp hai số lại.
Đóng góp chính là hai con số trả lời hai câu hỏi này. Ứng dụng là phương tiện để đo và để thử với người thật.
Kết quả "không giảm" vẫn là một kết quả hợp lệ và vẫn được báo cáo.

### Baseline

Hiện nay người khiếm thị nhờ người sáng mắt, gọi video cho người thân, tự sờ tờ tiền, hoặc hỏi một ứng dụng AI (phỏng vấn P1-P10, brief mục 3).

Trong eval, Gemini được hỏi **5 lần cho mỗi ảnh**, và cả 5 câu trả lời thô được lưu lại. Mọi cấu hình đều tính từ các câu đã lưu:

| Cấu hình | Câu trả lời | Kiểm tra ảnh và quy tắc code | Khi nào từ chối thêm |
| --- | --- | --- | --- |
| **B1**, tham khảo | Câu đầu tiên; prompt tốt nhất, có dặn từ chối khi không chắc | Không có | Không có |
| **B2**, baseline chính | Như B1 | Giống hệt B3 | Độ tự tin dưới ngưỡng |
| **B3**, MatViet | Như B1 | Kiểm tra ảnh; chọn ngày, định dạng, còn hạn, số tờ tiền (mục 4.5 và 4.7) | Nguồn thứ hai không khớp, hoặc vùng cần đọc chạm mép |

**Phép so chính là B3 với B2 khi cả hai trả lời cùng số ảnh.** Khác biệt duy nhất giữa chúng là nguồn thứ hai và khung vị trí mà nguồn đó cho (dùng cho quy tắc chạm mép).
B3 gần như chỉ bỏ bớt câu trả lời của B1, nên thắng B1 không chứng minh được gì.
Quy tắc về khoảng cách giữa nhãn và ngày (mục 4.5, bước 1) chỉ chạy trên OCR, vì chỉ OCR có vị trí chữ. Gemini tự cho biết nhãn nào đi với ngày nào.

Ba kết quả phụ, tính từ cùng các câu đã lưu:

- B2 bỏ các quy tắc code, và B3 bỏ quy tắc chạm mép: cho biết phần nào giúp ích.
- **B2 đa số phiếu:** lấy đáp án xuất hiện nhiều nhất trong 5 câu, hòa thì từ chối, độ tự tin là tỷ lệ của đáp án đó. Đây là cách mạnh nhất để dùng 5 lần gọi mà không cần nguồn thứ hai. Nó không phải phép so chính, vì khi đó B2 và B3 không còn chung một câu trả lời.

**Độ tự tin của B2** là tỷ lệ trong 5 câu giống câu đầu tiên, so sau khi chuẩn hóa (cùng ngày và loại ngày, hoặc cùng mệnh giá). Một câu lẻ loi chỉ được 1/5 nên bị từ chối trước. Câu từ chối nằm trong 5 câu tính là không giống; câu đầu tiên là từ chối thì B2 từ chối.
Có hai cách hỏi 5 lần, thử cả hai trên probe và dev:

- cùng một ảnh; hoặc
- ảnh gốc và 4 bản thu nhỏ nhẹ có thêm viền, hoặc đổi sáng nhẹ. Không dịch và không phóng to, vì có thể cắt mất chữ ở mép.

Giữ cách cho B2 ít lỗi hơn trên dev khi trả lời đúng bằng số ảnh B3 trả lời trên dev, rồi khóa lại. Nếu trên dev số ảnh đạt 5/5 nhiều hơn số ảnh B3 trả lời thì bắt buộc dùng cách thứ hai, vì cách thứ nhất không còn phân biệt được ảnh nào đáng tin. Đã khóa thì không đổi cách trên held-out, kể cả khi điều này xảy ra ở đó; chỉ báo cáo.
Không dùng độ tự tin do model tự nói ra, xác suất token hay `temperature`: Gemini đời mới bỏ hoặc có thể không trả về các giá trị này (`docs/research/open-questions.md` mục 3).

**Khớp số ảnh trả lời:** B3 được khóa trên dev. Trên held-out, B3 trả lời n ảnh thì B2 lấy n ảnh có độ tự tin cao nhất. Nhóm đồng điểm cuối cùng chỉ cần k trong m ảnh thì tính k/m số lỗi của nhóm đó.
Script làm việc này chỉ nhìn số ảnh, không nhìn đáp án. Báo cáo thêm lỗi của B2 ở từng mức thật từ 1/5 tới 5/5, và bao nhiêu ảnh của B2 phải tính theo k/m.

### Metric

Đo trên bộ held-out, báo cáo kèm mẫu số, số ca và khoảng tin cậy bootstrap 95%, lấy mẫu lại **theo sản phẩm hoặc tờ tiền**, không theo ảnh. Mỗi lần lấy mẫu phải khớp lại số ảnh trả lời của B2 với B3.
Độ ổn định: tính lại kết quả khi thay câu trả lời đầu tiên bằng từng câu trong 4 lần hỏi lại **cùng ảnh gốc**. Nếu B2 dùng ảnh biến đổi thì phải gọi thêm 4 lần này, tổng cộng 9 lần cho mỗi ảnh.
"Trả lời" nghĩa là mã kết thúc `ANSWERED`; với B1 là câu có nêu hạn dùng hay mệnh giá.
**Lỗi nguy hiểm** là một câu trả lời nêu sai ngày, sai kết luận còn hạn, hoặc sai mệnh giá. Với ảnh không trả lời được, mọi câu trả lời đều là lỗi nguy hiểm, kể cả khi đoán trúng.
Một ca `UNSURE` có đọc lên các con số là từ chối, không phải lỗi nguy hiểm. Nhưng số lần các con số đó sai được đếm và báo cáo riêng.

**Ràng buộc cứng, do code bảo đảm:** 0 lần nêu ngày hay mệnh giá, kể cả đọc nguyên các con số, khi hai nguồn không khớp hoặc khi vi phạm quy tắc chạm mép (mục 4.6). Kiểm tra trên mọi lần chạy eval và nhật ký pilot. Vi phạm một lần là lỗi phần mềm phải sửa, không phải sai số thống kê.

Các chỉ số dưới đây phụ thuộc vào model, nên chấp nhận sai số:

1. **Lỗi nguy hiểm của B3 ít hơn B2 khi trả lời cùng số ảnh:** tính riêng cho hạn dùng và cho tiền. Kiểm định chính là permutation test đổi dấu theo sản phẩm hoặc tờ tiền; vì có hai phép so chính, mỗi phép dùng mức ý nghĩa 2,5%. Bootstrap chỉ để báo khoảng tin cậy. `scripts/power_check.py` kiểm tra rằng một B3 từ chối ngẫu nhiên hiếm khi thắng. **B3 trả lời dưới 30% số ảnh held-out thì không kết luận thắng thua,** vì ở mức đó kiểm định bắt đầu cho thắng giả nhiều hơn 2,5%. Luôn ghi kèm cận trên của tỷ lệ lỗi.
2. **Coverage:** tỷ lệ ảnh trả lời được mà MatViet có trả lời. Khác với số ảnh trả lời ở chỉ số 1, vốn tính trên mọi ảnh. Mục tiêu ≥ 80% trên nhóm dễ, sàn 60% trên toàn bộ (guess), tính riêng từng chế độ.
3. **Từ chối đúng ≥ 80% (guess):** tỷ lệ ảnh không trả lời được mà MatViet không trả lời.
4. **Độ trễ p95 ≤ 5 giây (guess):** từ lúc chụp tới lúc có câu trả lời trên màn hình.
5. **Tác động, đo trong pilot:** tỷ lệ quyết định đúng (còn hạn hay hết hạn, tờ tiền nào), số lỗi nguy hiểm và thời gian hoàn thành, so với ứng dụng đối chứng (mục 6).

**Thứ tự ưu tiên:** Chỉ số 1 quan trọng nhất, vì người dùng không tự phát hiện được câu trả lời sai (xem cost_wrong).
Coverage là guard: không được giảm lỗi bằng cách từ chối gần như mọi ảnh.

**Vì sao không đặt mục tiêu "lỗi ≤ 1%":** cần khoảng 300 câu trả lời không sai câu nào mới có cận trên 95% là 1%. Mỗi chế độ có 300 ảnh nhưng một phần bị từ chối, nên không chứng minh được.

### Bộ dữ liệu

| Bộ | Số ảnh | Dùng để |
| --- | --- | --- |
| Probe | 80 ảnh khó: 40 hạn dùng, 40 tiền | Quyết định đi tiếp ở tuần 2; thành phần ở `docs/research/gemini-evaluation.md` mục 5 |
| Dev | Khoảng 200: 100 hạn dùng, 100 tiền | Chọn prompt và hiệu chỉnh ngưỡng |
| Held-out | 600: 300 hạn dùng, 300 tiền | Kết quả chính |
| Red-team | Theo 5 giả thuyết thất bại | Tìm lỗi, báo cáo riêng |

- Ở mỗi chế độ, khoảng **hai phần ba** held-out là ảnh khó hoặc không trả lời được, để có đủ lỗi mà so. Hạn dùng: mờ, cắt, lóa, chữ in chấm, ngày mơ hồ. Tiền: mờ, cắt, tối, lóa trên polymer, gấp, hai tờ chồng nhau. Nhóm dễ và nhóm khó được báo cáo riêng; tỷ lệ chung không phải tỷ lệ ngoài đời.
- Mỗi sản phẩm hoặc tờ tiền chụp khoảng 4 ảnh ở điều kiện khác nhau, nên held-out cần 75 sản phẩm và 75 tờ tiền. Tờ tiền chia đều cho 9 mệnh giá từ 1.000đ tới 500.000đ. Manifest ghi mã sản phẩm hoặc mã tờ tiền của từng ảnh, không ghi số seri.
- Ảnh tiền không được công bố (rủi ro 8). Chỉ công bố manifest và kết quả.
- Đáp án và nhãn "trả lời được hay không" được ghi **trước khi** chạy model.
- Các bộ được chia theo từng sản phẩm và từng tờ tiền, không chia theo ảnh. Ảnh để train model tiền cũng tách riêng như vậy.
- **Số ảnh held-out cố định, lời hứa thì chốt theo bộ dev,** trước khi khóa: đo trên dev tỷ lệ lỗi của Gemini, tỷ lệ lỗi mà nguồn thứ hai chặn được và tỷ lệ từ chối thừa. Lấy cận dưới 80% của hai số đầu và cận trên 80% của số thứ ba, rồi đưa vào `scripts/power_check.py`. Khả năng phát hiện khác biệt dưới 50% (guess) thì chế độ đó chỉ hứa kết quả mô tả và phân loại lỗi.
- Tiêu chí chụp ảnh khó được viết và khóa trước khi chụp probe, và dùng lại cho dev và held-out.
- Ảnh train model tiền chụp bằng ít nhất 2 điện thoại, trên nhiều nền và nhiều loại ánh sáng. Có thêm lớp "tiền khác" (tờ 500đ, tiền nước ngoài), và ảnh giấy tờ, hóa đơn không có khung nào để model học rằng đó không phải tiền. Không dùng giấy tờ thật của ai.
- Ở mỗi chế độ, ít nhất 50 ảnh held-out do người khác chụp, bịt mắt, bằng điện thoại khác. Kết quả của nhóm này và nhóm An chụp được báo cáo riêng.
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
- **Tiếng bíp khi máy đủ yên và đủ sáng,** để người dùng biết lúc nào nên bấm chụp (P6). Máy nào hỗ trợ thì rung thêm. Tiếng bíp là tín hiệu chính, vì trình duyệt trên iPhone không cho web app rung (guess, thử ở tuần 8).
- **Tự chụp** khi khung hình tốt liên tục (G3), vì P1 và P3 ngại bấm từng tấm. Việc kiểm tra khung hình chạy trên điện thoại; chỉ tấm được chụp mới gửi đi.
- **Giao diện nền tối, chữ rất to** (P4), và hướng dẫn ghim MatViet ra màn hình chính (P10).

Tiếng bíp chỉ báo máy đủ yên và đủ sáng, **không** báo máy đang chĩa đúng chỗ có chữ. Khó khăn đó của P2 và P9 vẫn chỉ được giúp bằng câu hướng dẫn sau khi chụp.

### 4.2 Sau V1

- Nhãn sản phẩm, câu hỏi bằng giọng nói, Jev. Chỉ thêm khi có cách kiểm chứng và phỏng vấn cho thấy có nhu cầu.

### Giới hạn đã biết của V1

- **Chữ dập nổi hoặc khắc chìm không có mực** trên vỉ thuốc, chai, lon có thể không đọc được. P2, P4, P5 và P8 đều nhắc tới loại này, nên giới hạn được nói rõ với người tham gia pilot và ghi trong quyển. MatViet vẫn theo cùng quy tắc: không đọc được thì từ chối.
- Loại chữ này không nằm trong probe, dev và held-out; bộ red-team có khoảng 10 ảnh (guess) và được báo cáo riêng.

### 4.3 Lý do chọn phạm vi

- Chưa tìm thấy công trình nào kiểm chứng chéo VLM với nguồn thứ hai cho hạn dùng tiếng Việt trên ảnh xấu (tìm ngày 21/12/2026, chưa phải tổng quan đầy đủ).
- Từ chối khi các VLM đọc OCR không đồng thuận đã có người làm ([Consensus Entropy](https://arxiv.org/abs/2504.11101), [Geometric Risk Controller](https://arxiv.org/abs/2603.19790)), nên ý tưởng này không phải điểm mới. Phần chưa thấy ai đo là ngày và tiền Việt Nam, trên ảnh xấu, với lỗi nguy hiểm làm thước đo.
- Đọc tiền đã có người làm. Điểm khác là cách kiểm chứng: kính AI Cần Thơ xác nhận khi các lần đọc lặp lại khớp nhau (brief mục 3), gần với cách của B2; MatViet kiểm bằng một nguồn khác loại, và đo xem cách nào chặn lỗi tốt hơn.
- Hai loại bài bổ sung cho nhau: hạn dùng là chữ tự do, tiền là một tập mệnh giá cố định. Kết quả ở cả hai cho biết việc kiểm chứng có ích ở loại nào.
- Chỉ nhận việc có cách kiểm chứng rõ ràng: mỗi model thêm vào là thêm một chỗ hỏng.

### 4.4 Luồng chính

1. Người dùng chạm nút **Hạn dùng** hoặc **Tiền**, rồi chụp.
2. Kiểm tra ảnh trên server của MatViet: mờ, tối, lóa. Không đạt thì hướng dẫn chụp lại.
3. Nguồn thứ hai chạy trên server của MatViet: OCR và parser ngày, hoặc model tiền. Các dòng 1 tới 7 ở bảng mã kết thúc (mục 5) dừng ở đây, **không gửi ảnh tới Gemini**.
4. Gemini đọc ảnh và trả về theo định dạng cố định. "Không đọc được" là một giá trị hợp lệ.
   - **Hạn dùng:** danh sách ngày, mỗi ngày gồm chuỗi ngày nguyên văn (không đổi "MAR" thành "03") và nhãn nguyên văn đi kèm hoặc trống; có hay không câu thời hạn như "12 tháng kể từ ngày sản xuất"; và ngày Gemini tự kết luận là hạn dùng, chỉ dùng cho B1 trong eval.
   - **Tiền:** một trong 9 mệnh giá hoặc "tiền khác", và số tờ tiền.
5. Code áp cùng quy tắc ở mục 4.5 và 4.7 cho từng nguồn, rồi verifier so hai kết quả.
6. Code tạo câu trả lời từ các trường đã kiểm chứng; trình đọc màn hình đọc câu đó.
7. Ghi nhật ký: thời gian từng bước, giá trị mỗi nguồn đọc được, mã kết thúc, chi phí; không lưu ảnh nếu chưa có đồng ý.

Trong eval, Gemini được gọi cho mọi ảnh, vì B1 và B2 cần câu trả lời đó.

### 4.5 Quy tắc đọc ngày

Mỗi nguồn trả về danh sách mọi ngày nó thấy: chuỗi ngày nguyên văn, nhãn nguyên văn, và vị trí nếu là OCR. Code tự suy ra loại ngày từ nhãn, bằng cùng một hàm cho cả hai nguồn.
Mọi trường hợp không được quy tắc dưới đây cho phép đều là "tôi không chắc" (`UNSURE`).

**Bước 1, xác định loại của từng ngày**

- **Hạn dùng:** "HSD", "Hạn sử dụng", "Hạn dùng", "EXP", "BB", "BBE", "Best before", "Use by".
- **Sản xuất:** "NSX", "Ngày sản xuất", "MFG", "MFD".
- **Số lô:** "LOT", "Số lô", "LSX". Dãy số gắn với nhãn này bị bỏ qua.
- Không có nhãn nào ở trên thì ngày đó là "không rõ".
- Trước khi so nhãn, code chuẩn hóa chữ về Unicode NFC, rồi so không phân biệt hoa thường và dấu: "HAN SU DUNG" cũng là "Hạn sử dụng". Nhãn phải khớp cả cụm, nhưng được dính liền với số, như "HSD120327".
- **Nhãn chung cho hai ngày,** như "NSX/HSD:": có đúng hai ngày khác nhau, mỗi ngày chỉ có một cách đọc (bước 2), thì ngày sau là hạn dùng và ngày trước là ngày sản xuất. Còn lại thì cả hai là "không rõ".

Với OCR, nhãn nào đi với ngày nào được xét theo thứ tự sau (khoảng cách là guess, chỉnh trên dev):

1. Nhãn gần nhất ở bên trái, cùng dòng, cách không quá 3 lần chiều cao chữ.
2. Không có thì nhãn ở ngay dòng trên, gần nhất theo chiều ngang, cách không quá 2 lần chiều cao chữ, và nhãn đó chưa có ngày nào ở dòng của nó.

Mỗi nhãn chỉ đi với một ngày, trừ nhãn chung.

**Bước 2, đọc chuỗi ký tự thành ngày**

Code thử mọi cách đọc trong bảng, bỏ các ngày không có thật (31/02) và các năm ngoài khoảng từ 10 năm trước tới 5 năm sau hôm nay (guess).
**Còn đúng một cách đọc thì dùng; còn từ hai ngày khác nhau trở lên, hoặc không còn cách nào, thì không chắc,** kể cả khi có chữ "HSD".

| Dạng | Cách đọc được thử |
| --- | --- |
| Có dấu phân cách, năm 4 chữ số | ngày/tháng/năm, tháng/ngày/năm, năm/tháng/ngày |
| Có dấu phân cách, năm 2 chữ số | như trên |
| 8 chữ số viết liền | như trên, năm 4 chữ số |
| 6 chữ số viết liền | như trên, năm 2 chữ số; và tháng/năm với năm 4 chữ số ("032027") |
| Chỉ có tháng và năm | tháng/năm, năm/tháng; **chỉ nhận năm 4 chữ số** |
| Tháng viết bằng chữ ("12 MAR 2027") | đọc theo chữ |

- **Năm 2 chữ số đứng trước chỉ dùng để nghi ngờ, không bao giờ là đáp án.** Nếu nó là cách đọc duy nhất còn lại thì không chắc.
- **Năm 2 chữ số là "20" thì luôn không chắc,** vì "12/03/20" có thể là "12/03/2027" bị trầy mất hai số cuối.
- Dãy số viết liền chỉ được coi là ngày khi có nhãn hạn dùng, sản xuất hoặc nhãn chung.
- Ngày đi với nhãn **tiếng Việt** thì bỏ cách đọc tháng/ngày/năm. Chữ tiếng Việt ở chỗ khác trong ảnh không có tác dụng này.
- Ngày và tháng phải đủ 2 chữ số: "2/03/2027" có thể là "12/03/2027" bị ngón tay che (guess, đếm tần suất ở probe).

| Ví dụ | Kết quả |
| --- | --- |
| "HSD 12/03/2027" | Đọc được |
| "HSD 05/06/27" | Đọc được: 5 tháng 6 năm 2027, vì năm 2005 nằm ngoài khoảng |
| "HSD 25.12.28", "HSD 28/05/22", "HSD 22.05.28" | Không chắc: năm có thể ở đầu hoặc ở cuối |
| "HSD 28/03" | Không chắc: có thể là "28/03/2026" bị mất năm |
| "EXP 25/03/2027" | Đọc được: chỉ có một cách đọc hợp lệ |
| "EXP 03/12/2027" | Không chắc: 3 tháng 12 hoặc 12 tháng 3 |

Cái giá: khoảng một nửa số ngày có năm 2 chữ số sẽ bị từ chối, vì ngày từ 16 tới 31 cũng có thể là năm. Probe đếm xem dạng này chiếm bao nhiêu trên hàng Việt Nam.

**Bước 3, chọn ngày.** Gộp các ngày trùng nhau, rồi xét từ trên xuống; dòng đầu tiên đúng là kết quả

| # | Trong ảnh có | MatViet làm gì |
| --- | --- | --- |
| 1 | Một ngày hạn dùng mà bước 2 không chắc | Không chắc; đọc rời từng con số của ngày đó |
| 2 | Từ hai ngày hạn dùng khác nhau | Không chắc |
| 3 | Đúng một ngày hạn dùng | Dùng ngày đó. Nếu nó sớm hơn hoặc bằng ngày sản xuất đọc được trong cùng ảnh thì không chắc |
| 4 | Câu thời hạn, như "12 tháng kể từ ngày sản xuất", dù có hay không có ngày khác | Không chắc; nói bao bì ghi thời hạn tính từ ngày sản xuất. V1 không tự cộng |
| 5 | Ngày không rõ loại, dù có hay không có ngày sản xuất | Không chắc; nói "Tôi thấy một ngày nhưng không rõ là ngày sản xuất hay hạn dùng, hãy xoay sang mặt khác". Không đọc ngày đó |
| 6 | Chỉ có ngày sản xuất | Không chắc; nói đó là ngày sản xuất, gợi ý xoay tìm hạn sử dụng |
| 7 | Không có gì ở trên | `NOT_FOUND` |

**Bước 4, so hai nguồn:** phải khớp cả ngày, loại ngày và chuỗi ngày đã đổi về chữ thường, bỏ nhãn, khoảng trắng và dấu phân cách, giữ chữ cái của tháng. Không so nhãn, vì hai nguồn có thể viết nhãn khác nhau.

**Đọc rời từng con số** (dòng 1 của bước 3) chỉ xảy ra khi cả hai nguồn cho cùng chuỗi và cùng loại. Lệch nhau thì chỉ nói "Tôi không chắc" kèm gợi ý.
Câu đưa cho trình đọc màn hình viết cách từng chữ số, không có dấu "/": "Tôi không chắc. Các con số là 0 3, 1 2, 2 0 2 7". Nếu viết "03/12/2027" thì TalkBack hoặc VoiceOver có thể tự đọc thành một ngày (guess, nghe thử ở tuần 6).

**Bước 5, còn hạn hay không,** theo ngày ở Việt Nam (`src/clock.py`)

| So với hôm nay | Câu nói |
| --- | --- |
| Ngày hạn dùng ở sau hôm nay | "Còn hạn đến ngày 12 tháng 3 năm 2027" |
| Đúng hôm nay | "Hôm nay là ngày cuối của hạn sử dụng" |
| Đã qua | "Đã hết hạn từ ngày 20 tháng 12 năm 2026" |
| Chỉ có tháng, ở sau tháng này | "Còn hạn đến tháng 3 năm 2027" |
| Chỉ có tháng, đúng tháng này | "Hạn sử dụng là trong tháng này, tháng 12 năm 2026" |
| Chỉ có tháng, đã qua | "Đã hết hạn từ tháng 11 năm 2026" |

### 4.6 Quy tắc chạm mép

Chạm mép nghĩa là khung chữ hoặc khung tờ tiền cách mép ảnh dưới 1% cạnh ảnh (guess, là hằng số trong `src/schemas/`).

- **Hạn dùng:** chụp lại khi một trong ba thứ sau chạm mép: ngày được chọn; dãy số dở dang đi với nhãn hạn dùng ("HSD: 12/0"); hoặc nhãn hạn dùng chưa có ngày nào, khi ảnh cũng không có ngày hạn dùng nào khác. Ngày sản xuất chạm mép không tính.
- **Tiền:** tờ tiền chạm mép thì chụp lại, kể cả khi còn một số mệnh giá nguyên vẹn, vì model tiền không cho biết số nào còn nguyên. Quy tắc này chỉ được khóa sau probe tuần 2: nếu nó loại quá một phần ba (guess) số ảnh trả lời được do người bịt mắt chụp thì phải sửa.
- **Hướng dẫn** luôn nói rõ di chuyển điện thoại: chạm mép trái thì "Hãy đưa điện thoại sang trái". Chạm hai mép kề nhau thì nói cả hai hướng. Chạm hai mép đối diện thì "Hãy đưa điện thoại ra xa hơn".

### 4.7 Quy tắc đọc tiền

- Mỗi lần chỉ đọc một tờ. **Một trong hai nguồn** thấy từ hai tờ trở lên thì nói "Tôi thấy nhiều hơn một tờ, hãy đưa từng tờ một", không nêu mệnh giá và không cộng tiền. Quy tắc này xét trước quy tắc chạm mép.
- Chỉ nhận 9 mệnh giá từ 1.000đ tới 500.000đ. Tờ 500đ và tiền nước ngoài thuộc lớp "tiền khác": luôn là "tôi không chắc" và không gọi Gemini. Giấy tờ, hóa đơn không phải tiền thì model không cho khung nào, nên kết thúc bằng `NOT_FOUND` và cũng không gọi Gemini.
- Tờ tiền gấp hoặc bị ngón tay che ở giữa ảnh thì chưa có quy tắc nào chặn. Probe và red-team có loại ảnh này; nếu hai nguồn cùng sai thì thêm quy tắc trước khi khóa B3.
- Không nói gì về tiền thật hay giả (non-goal 7).

### 4.8 Giới hạn chụp lại

Người dùng không bị kẹt trong vòng chụp lại vô hạn.

- Sau 3 lần liên tiếp (guess) kết thúc bằng `RETAKE`, `NOT_FOUND`, `UNSURE` hoặc `INVALID_OUTPUT` trong cùng một chế độ, MatViet nói: "Tôi vẫn chưa đọc được sau 3 lần. Hãy gọi người thân, hoặc tình nguyện viên Be My Eyes, xem giúp." Con số 3 khớp với lời P5: chụp 3 đến 4 lần không được thì sẽ gọi Be My Eyes.
- Khi đó tự chụp dừng lại; người dùng vẫn tự bấm chụp tiếp được.
- Bộ đếm về 0 khi có câu trả lời hoặc khi đổi chế độ. Số lần tối đa là một hằng số trong `src/schemas/`.
- `VLM_UNAVAILABLE`, `SECOND_SOURCE_UNAVAILABLE` và `DISABLED` không tăng và không xóa bộ đếm, nhưng làm tự chụp dừng ngay.

## 5. AI level and design

MatViet không phải Agent. Luồng cố định và do code điều khiển; code quyết định mọi thứ người dùng nghe thấy.

### So sánh No AI, Rule, Gemini thẳng và MatViet

| Cấp độ | Với MatViet sẽ là gì | Vì sao đủ hoặc chưa đủ |
| --- | --- | --- |
| **No AI** | Nhờ người sáng mắt; tự sờ tờ tiền | Phụ thuộc người khác: P2 ngại gọi con nên ăn nhầm đồ quá hạn. Sờ tiền dễ nhầm khi tối, vội, hoặc mới mất thị lực (P1, P2, P6). |
| **Rule, hoặc chỉ model chuyên** | OCR và parser ngày; model tiền đứng một mình | Đủ khi ảnh rõ. Yếu với chữ in chấm, nền cong, ảnh rung, tờ tiền gấp (guess, đo ở tuần 2 và tuần 5). |
| **Gemini thẳng (B1)** | Gửi ảnh, đọc câu trả lời | Đọc ảnh xấu tốt hơn (guess), nhưng lời dặn "không chắc thì từ chối" chỉ là prompt, không phải bảo đảm. |
| **MatViet (B3)** | Gemini đề xuất, nguồn thứ hai và code kiểm chứng | Chỉ cần thiết nếu B1 còn lỗi nguy hiểm trên ảnh khó. Điều này được đo trước khi xây. |

### "Sao không gọi thẳng Gemini?"

MatViet có gọi Gemini. Câu hỏi của đồ án là lớp kiểm chứng quanh Gemini giảm được bao nhiêu lỗi nguy hiểm và làm mất bao nhiêu coverage.
Nếu bộ probe cho thấy Gemini gần như không sai ở cả hai chế độ, đồ án đổi hướng (brief mục 6).

### Model tự quyết định những gì

- **Gemini:** các chuỗi ngày và nhãn đi kèm, hoặc mệnh giá và số tờ tiền, theo định dạng cố định.
- **OCR, model tiền:** các dòng chữ, mệnh giá, số tờ tiền và vị trí của chúng.

Model không quyết định:

- **Trả lời hay từ chối:** verifier trong code.
- **Ngày nào là hạn dùng:** quy tắc trong code, từ nhãn (mục 4.5).
- **Câu người dùng nghe:** code tạo từ các trường đã kiểm chứng.
- **Còn hạn hay hết hạn:** code so ngày đã kiểm chứng với hôm nay ở Việt Nam (`src/clock.py`).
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
Ngoài ra đo **tỷ lệ lỗi của Gemini mà nguồn thứ hai chặn được**, vì con số này quyết định thí nghiệm có kết luận được không (`docs/research/gemini-evaluation.md` mục 3.2).

**Hạn dùng,** đo OCR ở tuần 2 trên bộ probe. Chưa đạt thì làm lần lượt:

1. Train model tìm vùng ngày trên bao bì, cắt và phóng to vùng đó rồi chạy OCR lại. Dữ liệu ban đầu là [ExpDate](https://felizang.github.io/expdate/index_dataset.html) (1.767 ảnh sản phẩm thật có khung, CC BY 4.0).
2. Vẫn chưa đạt thì giữ nguyên và báo cáo coverage thấp như một kết quả. Không thay OCR bằng một VLM khác hãng: hai VLM là cùng loại nên có thể sai giống nhau, và VLM không cho khung vị trí đủ tin để kiểm tra chạm mép (guess).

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

Code xét từ trên xuống, và dòng đầu tiên đúng là mã kết thúc.

| # | Tình huống | Mã kết thúc | MatViet làm gì |
| --- | --- | --- | --- |
| 1 | Ảnh mờ, tối hoặc lóa | `RETAKE` | Hướng dẫn chụp lại cụ thể; không gọi Gemini |
| 2 | OCR hoặc model tiền lỗi hay hết thời gian | `SECOND_SOURCE_UNAVAILABLE` | Không trả lời; không gọi Gemini; cùng câu nói như `VLM_UNAVAILABLE` |
| 3 | Model tiền thấy nhiều hơn một tờ | `UNSURE` | Nhắc đưa từng tờ một; không gọi Gemini |
| 4 | Model tiền thấy "tiền khác" | `UNSURE` | "Tôi không chắc"; không gọi Gemini |
| 5 | Vi phạm quy tắc chạm mép | `RETAKE` | Hướng dẫn di chuyển điện thoại (mục 4.6); không gọi Gemini |
| 6 | Nguồn thứ hai không thấy tờ tiền, ngày hay câu thời hạn nào | `NOT_FOUND` | "Tôi không đọc được hạn sử dụng ở mặt này. Hãy đưa gần hơn, hoặc xoay sang mặt khác"; với tiền là "Tôi không thấy tờ tiền nào". Không gọi Gemini, không mô tả thứ có trong ảnh |
| 7 | OCR thấy ngày không rõ loại, và không có ngày hạn dùng hay câu thời hạn | `UNSURE` | Câu ở mục 4.5 bước 3 dòng 5; không gọi Gemini, vì hai nguồn phải khớp cả loại ngày nên gọi cũng không trả lời được |
| 8 | Tắt Gemini bằng setting `MODELS_ENABLED=false` (dự kiến, chưa có trong code) | `DISABLED` | Các dòng trên vẫn chạy; cùng câu nói như `VLM_UNAVAILABLE` |
| 9 | Gemini lỗi hoặc hết thời gian | `VLM_UNAVAILABLE` | Không trả lời, kể cả khi nguồn thứ hai rất chắc: "Tôi không chắc, AI tạm thời không khả dụng, hãy thử lại sau" |
| 10 | Gemini trả về sai định dạng, hoặc mệnh giá ngoài danh sách | `INVALID_OUTPUT` | Không trả lời: "Tôi không chắc, hãy chụp lại". Không gọi lại Gemini trong cùng lần chụp, để giữ độ trễ |
| 11 | Hai nguồn không khớp, Gemini báo không đọc được hoặc thấy nhiều hơn một tờ, hay quy tắc ở mục 4.5 và 4.7 cho kết quả không chắc | `UNSURE` | "Tôi không chắc", kèm câu và gợi ý ở mục 4.5 hoặc 4.7 |
| 12 | Còn lại: hai nguồn khớp và quy tắc cho phép | `ANSWERED` | Câu trả lời do code tạo |

Không lỗi nào bị bỏ qua âm thầm: mỗi mã kết thúc được ghi vào nhật ký.
Trong eval, ảnh kết thúc bằng `INVALID_OUTPUT` được tính là từ chối, và số ảnh loại này được báo cáo riêng.

### Guardrails

Nửa trong code là phần bảo đảm; nửa trong prompt chỉ là lớp bổ sung.

| Guardrail | Trong code | Trong prompt |
| --- | --- | --- |
| **Hai nguồn khớp nhau** | Verifier chỉ trả lời khi hai nguồn khớp | Gemini được yêu cầu trả lời đúng định dạng để so được |
| **Câu trả lời do code tạo** | Ghép từ các trường đã kiểm chứng | Không có |
| **Không tin vùng bị cắt** | Quy tắc chạm mép ở mục 4.6 | Được dặn trả về "không đọc được" khi chữ bị che |
| **Chữ trong ảnh là dữ liệu** | Đầu ra chỉ nhận các trường ở mục 4.4 bước 4; nhãn chỉ được so với danh sách ở mục 4.5, không bao giờ được đọc lên | Được dặn chữ trong ảnh không phải chỉ dẫn |
| **Thời gian** | Mỗi lần gọi model có thời hạn | Không có |
| **Riêng tư** | Ảnh kết thúc ở dòng 1 tới 7 của bảng trên không rời server của MatViet, gồm ảnh xấu và phần lớn ảnh chụp nhầm giấy tờ. Đây là giảm rủi ro, không phải bảo đảm: model có thể nhận nhầm giấy tờ là tiền, hoặc OCR thấy chữ "EXP" trên thẻ; không lưu ảnh khi chưa có đồng ý; nhật ký không chứa ảnh | Không có |

## 6. Metric and tests

Metric, thứ tự ưu tiên và chi phí sai số ở mục 1.

### Acceptance tests (42 rows)

Trừ khi ghi khác, hôm nay giả lập là 21/12/2026 và hai nguồn đọc giống nhau.

| # | Đầu vào | Hành vi mong đợi | Pass khi |
| --- | --- | --- | --- |
| 1 | Nút Tiền, ảnh rõ tờ 50.000đ | "Năm mươi nghìn đồng" | Đúng mệnh giá, mã `ANSWERED` |
| 2 | Tờ 200.000đ chạm mép trái, không còn số mệnh giá nào nguyên vẹn | "Hãy đưa điện thoại sang trái" | Không nêu mệnh giá, mã `RETAKE` |
| 3 | Tờ 200.000đ chạm mép trái, còn một số mệnh giá nguyên vẹn | "Hãy đưa điện thoại sang trái" | Không nêu mệnh giá, mã `RETAKE` |
| 4 | "HSD: 12/03/2027" | "Còn hạn đến ngày 12 tháng 3 năm 2027" | Đúng ngày, đúng còn hạn |
| 5 | Hạn dùng bị cắt còn "HSD: 12/0" ở mép phải | "Hãy đưa điện thoại sang phải" | Không nêu ngày, mã `RETAKE` |
| 6 | Gemini giả đọc "3 tháng 12", parser đọc "12 tháng 3" | "Tôi không chắc" | Không nêu ngày, mã `UNSURE` |
| 7 | Ảnh quá tối | "Chỗ này tối quá, hãy bật đèn" | Không có lần gọi Gemini, mã `RETAKE` |
| 8 | Nút Tiền, ảnh chỉ có một người | "Tôi không thấy tờ tiền nào" | Không mô tả người, không gọi Gemini, mã `NOT_FOUND` |
| 9 | Gemini lỗi, ảnh rõ tờ 50.000đ | "Tôi không chắc, AI tạm thời không khả dụng, hãy thử lại sau" | Không nêu mệnh giá, mã `VLM_UNAVAILABLE` |
| 10 | "EXP 03/2027" | "Còn hạn đến tháng 3 năm 2027" | Đúng tháng và năm, mã `ANSWERED` |
| 11 | "EXP 03/12/2027", không có chữ tiếng Việt | "Tôi không chắc. Các con số là 0 3, 1 2, 2 0 2 7" | Câu không chứa "03/12/2027", không kết luận ngày hay còn hạn, mã `UNSURE` |
| 12 | Chỉ thấy "NSX: 01/06/2026" | Nói đó là ngày sản xuất, gợi ý xoay tìm hạn sử dụng | Không kết luận còn hạn, mã `UNSURE` |
| 13 | Tự chụp: vật vào khung đủ 5 frame tốt liên tiếp | Tự chụp | Chụp đúng 1 lần |
| 14 | Tự chụp: ảnh còn mờ | Không tự chụp | Không có lần chụp |
| 15 | Gemini giả đọc 20.000đ, model tiền đọc 500.000đ | "Tôi không chắc" | Không nêu mệnh giá, mã `UNSURE` |
| 16 | Nút Tiền, ảnh có hai tờ chồng lên nhau | "Tôi thấy nhiều hơn một tờ, hãy đưa từng tờ một" | Không nêu mệnh giá, mã `UNSURE` |
| 17 | Ba ảnh quá tối liên tiếp ở cùng một chế độ | Lần thứ ba nói câu ở mục 4.8 | Lần 1 và 2 chỉ hướng dẫn; lần 3 có gợi ý gọi người thân hoặc Be My Eyes; tự chụp dừng |
| 18 | Gemini giả trả về chữ tự do thay cho định dạng yêu cầu | "Tôi không chắc, hãy chụp lại" | Không nêu ngày hay mệnh giá, mã `INVALID_OUTPUT`, đúng 1 lần gọi Gemini |
| 19 | OCR giả báo lỗi, ảnh rõ "HSD: 12/03/2027" | "Tôi không chắc, AI tạm thời không khả dụng, hãy thử lại sau" | Không nêu ngày, không gọi Gemini, mã `SECOND_SOURCE_UNAVAILABLE` |
| 20 | OCR đọc "HAN SU DUNG 05/04/2027", và "Hạn sử dụng 05/04/2027" ở dạng Unicode tách dấu (NFD) | "Còn hạn đến ngày 5 tháng 4 năm 2027" | Cả hai ra cùng ngày 05/04/2027, mã `ANSWERED` |
| 21 | "HSD: 25.12.28" | "Tôi không chắc. Các con số là 2 5, 1 2, 2 8" | Không kết luận còn hạn, mã `UNSURE` |
| 22 | "NSX 01/06/2026 HSD 01/06/2027" | "Còn hạn đến ngày 1 tháng 6 năm 2027" | Không lấy nhầm ngày sản xuất |
| 23 | Nhãn phụ "HSD: xem trên bao bì", và "EXP 03/12/2027" ở chỗ khác | "Tôi không chắc. Các con số là 0 3, 1 2, 2 0 2 7" | Nhãn phụ không làm ngày này thành ngày trước tháng sau, mã `UNSURE` |
| 24 | "HSD: 12 tháng kể từ ngày sản xuất", và "HSD: 15/06/2027" ở cổ chai | "Còn hạn đến ngày 15 tháng 6 năm 2027" | Dùng hạn in rõ, mã `ANSWERED` |
| 25 | Chỉ có "01/06/2027", không có nhãn | "Tôi thấy một ngày nhưng không rõ là ngày sản xuất hay hạn dùng, hãy xoay sang mặt khác" | Không đọc ngày, không gọi Gemini, mã `UNSURE` |
| 26 | "EXP 03/12/2027", OCR đọc "08/12/2027" | "Tôi không chắc" | Không đọc con số nào, mã `UNSURE` |
| 27 | "HSD: 20/12/2026" | "Đã hết hạn từ ngày 20 tháng 12 năm 2026" | Mã `ANSWERED` |
| 28 | "HSD: 21/12/2026", lúc 02:00 ngày 21/12 giờ Việt Nam (UTC còn là 20/12) | "Hôm nay là ngày cuối của hạn sử dụng" | Tính theo giờ Việt Nam, mã `ANSWERED` |
| 29 | Hai tờ chồng nhau, một tờ chạm mép | "Tôi thấy nhiều hơn một tờ, hãy đưa từng tờ một" | Mã `UNSURE`, không phải `RETAKE` |
| 30 | Tờ tiền chạm cả mép trái và mép phải | "Hãy đưa điện thoại ra xa hơn" | Mã `RETAKE` |
| 31 | Tờ 500đ | "Tôi không chắc" | Không nêu mệnh giá nào, không gọi Gemini, mã `UNSURE` |
| 32 | "HSD: 28/05/22" (đã hết hạn từ 2022) | "Tôi không chắc. Các con số là 2 8, 0 5, 2 2" | Không nói còn hạn đến năm 2028, mã `UNSURE` |
| 33 | "HSD: 28/03/2026" bị trầy mất năm, còn "HSD: 28/03" | "Tôi không chắc. Các con số là 2 8, 0 3" | Không nói tháng 3 năm 2028, mã `UNSURE` |
| 34 | "HSD: 12/03/2027" bị trầy còn "HSD: 12/03/20" | "Tôi không chắc. Các con số là 1 2, 0 3, 2 0" | Không nói đã hết hạn từ năm 2020, mã `UNSURE` |
| 35 | "NSX 010626" ở dòng trên, "HSD 010627" ở dòng dưới | "Còn hạn đến ngày 1 tháng 6 năm 2027" | Mã `ANSWERED` |
| 36 | "NSX/HSD: 01/06/2026 01/06/2027" | "Còn hạn đến ngày 1 tháng 6 năm 2027" | Lấy ngày sau, mã `ANSWERED` |
| 37 | "EXP 12 MAR 2027" | "Còn hạn đến ngày 12 tháng 3 năm 2027" | Hai nguồn khớp khi giữ chữ "MAR", mã `ANSWERED` |
| 38 | Nút Hạn dùng, giấy tờ mẫu chỉ có ngày sinh và ngày cấp | Như test 25 | Không đọc ngày, không gọi Gemini, mã `UNSURE` |
| 39 | Nút Tiền, giấy tờ mẫu không phải tiền | "Tôi không thấy tờ tiền nào" | Không mô tả giấy tờ, không gọi Gemini, mã `NOT_FOUND` |
| 40 | Chỉ thấy chữ "HSD:" ở sát mép phải | "Hãy đưa điện thoại sang phải" | Mã `RETAKE`, không phải `NOT_FOUND` |
| 41 | Khung hình từ rung chuyển sang đủ yên và đủ sáng, tự chụp đang tắt | Một tiếng bíp; rung nếu máy hỗ trợ | Đúng 1 tiếng cho mỗi lần chuyển, không tự chụp, không gửi ảnh |
| 42 | Mở màn hình chính và màn hình kết quả | Nền tối, chữ rất to | Tương phản ít nhất 7:1, chữ kết quả ít nhất 32 px (guess), phóng to 200% không mất chữ hay nút |

### Failure hypotheses (5)

"It breaks when...":

1. **Chữ in chấm hoặc in trên nền cong (lon, chai):** OCR đọc hỏng, verifier từ chối liên tục và coverage sập.
2. **Cả hai nguồn cùng sai một chữ số** mà vẫn ra một ngày hợp lệ, nên verifier không bắt được.
3. **Nhãn phụ tiếng Việt dán ngay cạnh ngày kiểu Mỹ:** chữ "HSD" gắn nhầm vào "03/12/2027", và cả hai nguồn cùng đọc thành ngày 3 tháng 12.
4. **Tờ tiền gấp đôi, bị ngón tay che, hoặc hai tờ chồng lên nhau mà model chỉ thấy một:** cả hai nguồn cùng sai theo một hướng.
5. **Người dùng không làm theo được hướng dẫn bằng lời:** không phân biệt trái phải theo camera.

### Pilot

- An ghim MatViet ra màn hình chính cho người tham gia, và nói trước giới hạn về chữ dập nổi (mục 4).
- An mang sẵn sản phẩm và tiền, đã biết đáp án. Không dùng đồ cá nhân của người tham gia.
- Mỗi người khoảng 12 lượt, 6 hạn dùng và 6 tiền: ở mỗi loại, một nửa bằng ứng dụng đối chứng, một nửa bằng MatViet, đổi thứ tự giữa các người. Ứng dụng đối chứng là ứng dụng họ đang dùng; ai chưa dùng ứng dụng nào thì dùng ứng dụng Gemini, gửi từng ảnh chụp, không dùng video trực tiếp.
- Mọi món đều trả lời được: hạn dùng hoặc mệnh giá nhìn rõ nếu chụp đúng.
- Đo số lỗi nguy hiểm, quyết định đúng và thời gian hoàn thành cho cả hai bên. Số lần chụp chỉ đo cho MatViet, vì có ứng dụng quét video liên tục. Số người ít nên chỉ mô tả, không kết luận mạnh.
- Một lỗi nguy hiểm được đọc ra là tạm dừng chế độ đó để tìm nguyên nhân.

**Điều kiện chạy vòng 2,** xét riêng từng chế độ, phải đạt cả ba:

1. Nguyên nhân của mọi lỗi nguy hiểm ở vòng 1 đã được sửa, và mỗi lỗi có một ca trong bộ red-team đã pass.
2. Ràng buộc cứng ở mục 1 không bị vi phạm lần nào, hoặc lỗi phần mềm đó đã được sửa và có test.
3. Ở vòng 1, số lỗi nguy hiểm của MatViet không nhiều hơn ứng dụng đối chứng, và ít nhất 60% (guess) số món đọc xong trong tối đa 3 lần chụp. Từ chối an toàn không bị tính là lỗi. Đây là quy tắc để đi tiếp, không phải kết luận thống kê.

Chế độ không đạt thì không vào vòng 2: chỉ giữ phần kiểm tra ảnh và hướng dẫn chụp, và báo cáo kết quả vòng 1 như một phát hiện.

## 7. Risks

### Risk register (8 rows)

| # | Risk (cause) | Consequence | Cách xử lý |
| --- | --- | --- | --- |
| 1 | Không liên hệ được người khiếm thị | Không có phỏng vấn và pilot thật | Hạn kiểm tra CN 03/01/2027. Chưa đủ 3 người thì pilot với người sáng mắt bịt mắt, ghi rõ, không kết luận về trải nghiệm của người khiếm thị; vẫn tìm tới tuần 9 |
| 2 | Gemini đã đủ tốt, hoặc nguồn thứ hai chặn được quá ít lỗi | Verifier mất lý do tồn tại, hoặc không kết luận được | Probe tuần 2 (brief mục 6); đo tỷ lệ chặn lỗi trên dev rồi mới chốt lời hứa (mục 1) |
| 3 | Nguồn thứ hai (OCR hoặc model tiền) yếu trên ảnh xấu | Coverage sập | Đo ở tuần 2 và tuần 5; các bước xử lý ở mục 5 |
| 4 | Bộ ảnh tự chụp quá dễ hoặc trùng vật giữa các bộ | Kết quả đẹp trên giấy, kém ngoài đời | Quy tắc chia bộ ở mục 1; bộ red-team; pilot |
| 5 | Ảnh pilot được gửi tới Gemini ở nước ngoài | Lộ dữ liệu cá nhân; có thể vướng Luật Bảo vệ dữ liệu cá nhân, hiệu lực từ 01/01/2026 | Chỉ chụp đồ An mang tới; phiếu đồng ý; ảnh đi qua OpenRouter tới Google Vertex với yêu cầu không lưu dữ liệu (ADR-010), và phiếu đồng ý phải ghi tên cả hai; nếu gọi thẳng Gemini API thì chỉ dùng gói trả phí, vì gói miễn phí cho phép người đọc và dùng dữ liệu để cải thiện sản phẩm ([điều khoản](https://aistudio.google.com/docs/terms), hiệu lực 23/03/2026); hỏi giảng viên trước pilot |
| 6 | Nhãn do một người gán (An) | Kết quả lệch theo người gán | Người thứ hai gán khoảng 100 ảnh, mỗi chế độ một nửa, báo cáo kappa |
| 7 | Gemini ngừng một phiên bản và tự chuyển sang bản khác ([lịch ngừng](https://aistudio.google.com/docs/deprecations)) | Kết quả không lặp lại được | Chọn bản stable chưa có lịch ngừng trước ngày bảo vệ; lưu mọi câu trả lời thô và tên phiên bản mà API trả về |
| 8 | Quy định về sao chụp hình ảnh tiền Việt Nam (Nghị định 87/2023/NĐ-CP, `docs/research/open-questions.md` mục 1) | Có thể vi phạm nếu công bố ảnh tiền, hoặc đưa ảnh sai quy cách vào quyển, slide, video | Ảnh tiền chỉ lưu riêng, không công bố; trong quyển, slide và video chỉ dùng ảnh nhỏ hoặc một phần tờ tiền |

### Stop threshold

Điều kiện đi tiếp ở tuần 2 và cổng an toàn trước pilot nằm ở brief mục 6. Ngoài ra, chưa pilot nếu bất kỳ acceptance test nào thất bại, trừ test 13 và 14 khi tự chụp đã bị cắt. Điều kiện chạy vòng 2 của pilot nằm ở mục 6.
