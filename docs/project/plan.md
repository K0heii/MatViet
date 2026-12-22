# Kế hoạch 12 tuần

Ngày bắt đầu tuần 1 là thứ Hai 21/12/2026 (guess: chỉnh lại theo lịch của trường, gồm hạn nộp đề cương, giữa kỳ, nộp quyển và bảo vệ).
Mùng 1 Tết Nguyên Đán 2027 là khoảng thứ Bảy 06/02 (guess: kiểm tra lịch nghỉ), nên tuần 7 và tuần 8 mỗi tuần chỉ tính là nửa tuần.

## Các mốc

| Mốc | Tuần | Hạn (guess) | Sản phẩm phải có |
| --- | --- | --- | --- |
| **G1 · Chốt đề** | 1-2 | CN 03/01/2027 | Brief, PRD, wireframe, phỏng vấn 5-8 người, thử ứng dụng hiện có trên 20 món đồ và 20 tờ tiền, probe Gemini và OCR trên 80 ảnh khó, quyết định go hay no-go, repo và CI |
| **G2 · MVP** | 3-6 | CN 31/01/2027 | Hai chế độ hạn dùng và tiền chạy end-to-end, nguồn thứ hai và parser ngày, model tiền, verifier bản đầu (hai nguồn phải khớp), bộ dev khoảng 200 ảnh, B1 đo được, 6 test thủ công, sơ đồ kiến trúc |
| **G3 · Hoàn thiện** | 7-10 | CN 28/02/2027 | Ngưỡng từ chối đã hiệu chỉnh (B3), PREREG, eval trên held-out và red-team, deploy, tiếng bíp và tự chụp, pilot 2 vòng |
| **Bảo vệ** | 11-12 | CN 14/03/2027 | Báo cáo, slide, video demo, README "What we submit" |

## Vòng lặp cho mỗi thay đổi code

Mỗi bước có ghi (PR) ở dưới đi đúng vòng này:

1. Tạo nhánh từ `develop` (`CONTRIBUTING.md`).
2. Logic có đúng sai rõ ràng (parser, quy tắc, verifier): viết test trước với `mattpocock-skills:tdd`.
3. Trước khi mở PR: `/ponytail:ponytail-review`, rồi `make check`.
4. Mở PR, đợi CI xanh, squash vào `develop`.

Gặp lỗi khó thì dùng `mattpocock-skills:diagnosing-bugs`.
Tên có dấu `/` là lệnh phải tự gõ; các skill còn lại chỉ cần nhắc tên trong câu yêu cầu.
Bước không ghi skill là việc phải tự làm.

## Theo tuần

### Tuần 1 (21/12 - 27/12): hiểu bài toán

- [x] Brief và PRD v1; đánh giá so với Gemini (`docs/research/gemini-evaluation.md`).
- [x] Hỏi xoáy PRD, sửa thành v2 (ADR-004).
- [x] Liên hệ hội người mù và người quen để hẹn 5-8 buổi phỏng vấn. Làm đầu tiên vì phải chờ người khác.
- [ ] Hỏi giảng viên hạn nộp, tiêu chí chấm, có bắt buộc tự train model không, mẫu quyển, yêu cầu khi gửi ảnh pilot ra nước ngoài. Skill: `/mattpocock-skills:to-questionnaire`. Tạm thời theo An (22/12/2026): chỉ fine-tune model tiền, không có thủ tục riêng; trường yêu cầu khác thì đổi sau.
- [ ] Thử các ứng dụng hiện có (Gemini, Be My AI; Cash Reader cho tiền) trên 20 lượt hạn dùng và 20 lượt tiền bằng tiếng Việt, một nửa cố ý chụp xấu, theo `docs/research/existing-apps.md`.
- [x] Research các chỗ chưa kiểm chứng (`docs/research/open-questions.md`) và phản biện PRD (ADR-007, ADR-008).

**Xong khi:** có bảng kết quả 20 món đồ và 20 tờ tiền.

### Tuần 2 (28/12 - 03/01): thử trước khi xây

- [x] Phỏng vấn, ghi vào `docs/research/interviews.md`; điền Evidence của brief và baseline của PRD.
- [x] Viết tiêu chí chụp ảnh khó, dùng chung cho probe, dev và held-out (`docs/research/photo-recipe.md`). Commit trước khi chụp tấm đầu tiên để khóa.
- [ ] Chụp bộ probe 80 ảnh khó: 40 hạn dùng, 40 tiền, theo số lượng ở `docs/research/photo-recipe.md`. Ghi đáp án trước khi chạy model. Không chờ lịch phỏng vấn.
- [x] Chọn bản Gemini chưa có lịch ngừng: `gemini-helium` (ADR-010). Kiểm tra lại lịch ngừng trước khi khóa held-out.
- [x] Script chạy probe (PR), `scripts/probe.py`: Gemini trả lời thẳng, Gemini được dặn từ chối, OCR. Lưu mọi câu trả lời thô. Hỏi 5 lần theo cả hai cách ở PRD mục 1 và đếm bao nhiêu ảnh đạt 5/5.
- [ ] Chạy probe với API key thật: thử `--limit 2` trước, rồi chạy hết. Điền bảng ở `docs/research/gemini-evaluation.md` mục 5.
- [ ] Chọn nguồn thứ hai theo PRD mục 5, ghim phiên bản Gemini, đếm tần suất năm 2 chữ số, ngày 1 chữ số, nhãn chung "NSX/HSD" và "12 tháng kể từ ngày sản xuất", chốt quy tắc tờ tiền chạm mép (PRD mục 4.6); ghi ADR.
- [ ] Wireframe hai nút và luồng chụp lại, nền tối và chữ rất to. Skill: `mattpocock-skills:prototype`.
- [ ] CN 03/01: chốt go, go có điều kiện, not yet hay no-go theo brief mục 6; gộp `develop` vào `main`.

**Xong khi (G1):** có quyết định bằng văn bản kèm số đo, ADR, và brief có trích dẫn thật.

### Tuần 3 (04/01 - 10/01): dữ liệu và B1

- [ ] Viết quy ước gán nhãn, chụp và gán nhãn bộ dev khoảng 200 ảnh, mỗi chế độ một nửa; manifest vào git (có mã sản phẩm hoặc mã tờ tiền), ảnh thì không.
- [ ] Bắt đầu chụp ảnh tiền để train; xem các bộ ảnh tiền Việt trên Roboflow có dùng thêm được không (giấy phép, chất lượng nhãn). Dùng ít nhất 2 điện thoại, nhiều nền và ánh sáng, có lớp "tiền khác" và ảnh giấy tờ không phải tiền (PRD mục 1). Dùng các tờ tiền không xuất hiện trong dev và held-out.
- [ ] API nhận ảnh và chế độ (hạn dùng hoặc tiền), với Gemini thật và Gemini giả (PR). Skill: `mattpocock-skills:tdd`.
- [ ] Script eval và số đo B1 trên bộ dev (PR).

**Xong khi:** một lệnh chạy ra được bảng kết quả B1.

### Tuần 4 (11/01 - 17/01): đọc hạn dùng

- [ ] Parser ngày theo PRD mục 4.5 (PR). Skill: `mattpocock-skills:tdd`; test 4, 10, 11, 12, 20 tới 28, 32 tới 37 của PRD, thêm ngày 31/02.
- [ ] Nguồn thứ hai cho hạn dùng nối vào parser (PR). PaddleOCR làm rơi chữ có dấu ("Hạn sử dụng" thành "Hn s dng"), nên cần VietOCR đọc lại dòng có nhãn, hoặc so nhãn chịu được lỗi này.
- [ ] Chụp xong ảnh tiền để train; chụp held-out phần hạn dùng: 300 ảnh, khoảng 75 sản phẩm.

**Xong khi:** test 4, 10, 11, 12, 20 tới 28, 32 tới 37 xanh trong CI với model giả.

### Tuần 5 (18/01 - 24/01): đọc tiền và kiểm tra ảnh

- [ ] Fine-tune model tiền, báo cáo độ chính xác từng mệnh giá trên bộ dev. Chưa đạt mức ở PRD mục 5 thì chụp thêm và train lại.
- [ ] Kiểm tra mờ, tối, lóa (PR). Skill: `mattpocock-skills:tdd`, test 7.
- [ ] Quy tắc chạm mép và câu chỉ hướng (PR). Skill: `mattpocock-skills:tdd`, test 2, 3, 5, 30 và 40.
- [ ] Chụp held-out phần tiền: 300 ảnh, khoảng 75 tờ, đủ 9 mệnh giá. Ở mỗi chế độ, hai phần ba là ảnh khó và ít nhất 50 ảnh do người khác chụp. Không mở ra để chỉnh hệ thống.

**Xong khi:** test 2, 3, 5, 7, 30, 40 xanh; có bảng nhầm lẫn giữa các mệnh giá.

### Tuần 6 (25/01 - 31/01): MVP

- [ ] Verifier và các mã kết thúc: chỉ trả lời khi hai nguồn khớp (PR). Skill: `mattpocock-skills:tdd`, test 6, 8, 9, 15, 16, 18, 19, 26, 29, 31, 38 và 39. Phải xong trước web app để MVP không đọc ra số chưa kiểm chứng.
- [ ] Web app hai nút, chụp từng ảnh, câu trả lời do TalkBack và VoiceOver đọc, giới hạn 3 lần chụp lại, nền tối và chữ rất to, ghim được ra màn hình chính kèm hướng dẫn cho Android và iPhone (PR). Skill: `agent-skills:frontend-ui-engineering`, test 17 và 42.
- [ ] Tự làm test 1, 2, 4, 5, 7, 16 trên điện thoại thật.
- [ ] Nghe câu đọc rời từng con số (test 11) bằng TalkBack và VoiceOver tiếng Việt; nếu vẫn thành một ngày thì đổi cách viết.
- [ ] Sơ đồ kiến trúc trong README; gộp `develop` vào `main`.

**Xong khi (G2):** 6 test thủ công đạt trên điện thoại thật.

### Tuần 7 (01/02 - 07/02, vướng Tết): chuẩn bị eval

- [ ] Chỉnh và khóa B3 trên bộ dev; chọn cách hỏi 5 lần mạnh hơn cho B2 (PR).
- [ ] Đo trên dev ba tỷ lệ ở PRD mục 1 (Gemini sai, nguồn thứ hai chặn được, từ chối thừa), thay các số guess trong `scripts/power_check.py`, rồi chốt lời hứa của từng chế độ.
- [ ] Nhờ người thứ hai gán nhãn khoảng 100 ảnh, mỗi chế độ một nửa, tính kappa.
- [ ] Khóa held-out: ghi SHA-256 vào manifest. Chụp bộ red-team theo 5 giả thuyết thất bại của PRD, thêm khoảng 10 ảnh chữ dập nổi.
- [ ] Viết PREREG trước khi chạy: hai phép so chính (hạn dùng và tiền) B3 với B2 khi trả lời cùng số ảnh, permutation test theo sản phẩm hoặc tờ tiền ở mức 2,5%, cách khớp số ảnh, và mức tối thiểu 30% số ảnh được trả lời. Nhờ một model khác hãng phản biện. Skill: `/mattpocock-skills:grill-me` để tìm lỗ hổng trong thiết kế thí nghiệm.

**Xong khi:** PREREG đã merge trước lần chạy held-out đầu tiên.

### Tuần 8 (08/02 - 14/02, vướng Tết): eval chính

- [ ] Gọi Gemini 5 lần cho mỗi ảnh held-out (9 lần nếu B2 dùng ảnh biến đổi) và lưu lại, rồi tính B1, B2, B3 và ba kết quả phụ ở PRD mục 1 từ các câu đã lưu; tách riêng ảnh An chụp và ảnh người khác chụp; kiểm tra ràng buộc cứng ở PRD mục 1; chạy red-team. Đây là kết quả chính.
- [ ] Vẽ đường cong risk-coverage cho từng chế độ, tách nhóm dễ và nhóm khó. Skill: `dataviz`.
- [ ] Kiểm tra khung hình trên điện thoại và tiếng bíp (PR), làm trước tự chụp. Skill: `mattpocock-skills:tdd`, test 41. Thử rung trên một máy Android và một iPhone thật.
- [ ] Tự chụp dùng lại phần kiểm tra khung hình đó (PR). Skill: `mattpocock-skills:tdd`, test 13 và 14. Phải xong trước pilot vòng 1.

**Xong khi:** có báo cáo so sánh các cấu hình, sinh ra từ script.

### Tuần 9 (15/02 - 21/02): deploy và pilot vòng 1

- [ ] Rà bảo mật và riêng tư trước khi có người dùng thật. Skill: `/security-review`.
- [ ] Deploy có HTTPS, vì trình duyệt chỉ mở camera trên trang HTTPS.
- [ ] Phiếu đồng ý và tiêu chí pilot (PRD mục 6), chốt trước khi đo.
- [ ] Kiểm tra cổng an toàn ở brief mục 6 cho từng chế độ. Chưa đạt thì không pilot chế độ đó.
- [ ] Pilot vòng 1, phân loại phản hồi, sửa lỗi nặng nhất trước (PR).

**Xong khi:** mỗi lỗi gặp trong pilot có một ca trong bộ red-team.

### Tuần 10 (22/02 - 28/02): pilot vòng 2 và chốt số liệu

- [ ] Kiểm tra điều kiện chạy vòng 2 cho từng chế độ (PRD mục 6), rồi pilot vòng 2 trên bản đã sửa.
- [ ] Eval lần 2, so sánh từng cặp với lần 1. Đây là kết quả phụ; ghi rõ held-out đã được dùng một lần.
- [ ] Báo cáo độ ổn định, chi phí, độ trễ p95. Skill: `dataviz`.
- [ ] Rà cả repo, dọn code thừa (PR). Skill: `/ponytail:ponytail-audit`.
- [ ] Gộp `develop` vào `main` và ngừng thêm tính năng.

**Xong khi (G3):** mọi con số sẽ đưa vào quyển đều có script và lần chạy tương ứng.

### Tuần 11 (01/03 - 07/03): viết quyển

- [ ] Viết theo mẫu của trường, mỗi con số có link tới bằng chứng. Skill: `docx` nếu nộp bằng Word.
- [ ] Viết phần giới hạn: cỡ mẫu, người gán nhãn, những ca vẫn sai.
- [ ] Rà câu chữ. Skill: `humanizer`; đọc lại để chắc số liệu không bị đổi.

**Xong khi:** giảng viên đã nhận bản nháp.

### Tuần 12 (08/03 - 14/03): bảo vệ

- [ ] Slide. Skill: `pptx`.
- [ ] Video demo quay trên điện thoại thật, phòng khi mạng lỗi lúc bảo vệ.
- [ ] Tập phản biện 2 lần. Skill: `/mattpocock-skills:grill-me`, đóng vai hội đồng.
- [ ] README "What we submit"; công bố mã nguồn, bộ ảnh hạn dùng và báo cáo lỗi.

**Xong khi:** trình bày đúng giờ và trả lời được câu "sao không gọi thẳng Gemini?" bằng số của B1, B2 và B3.

## Phần được cắt trước khi trễ

1. Pilot vòng 2.
2. Eval lần 2 ở tuần 10.
3. Tự chụp. Vẫn giữ tiếng bíp, chụp từng ảnh và hướng dẫn chụp lại.

Không được cắt: cả hai chế độ hạn dùng và tiền, probe tuần 2, held-out của cả hai chế độ, verifier, phép so B3 với B2.
