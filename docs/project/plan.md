# Kế hoạch 12 tuần

Ngày bắt đầu tuần 1 là thứ Hai 21/12/2026 (guess: chỉnh lại theo lịch của trường, gồm hạn nộp đề cương, giữa kỳ, nộp quyển và bảo vệ).
Mùng 1 Tết Nguyên Đán 2027 là khoảng thứ Bảy 06/02 (guess: kiểm tra lịch nghỉ), nên tuần 7 và tuần 8 mỗi tuần chỉ tính là nửa tuần.

## Các mốc

| Mốc | Tuần | Hạn (guess) | Sản phẩm phải có |
| --- | --- | --- | --- |
| **G1 · Chốt đề** | 1-2 | CN 03/01/2027 | Brief, PRD, wireframe, phỏng vấn 5-8 người, script thử Jev và VLM trên 20 ảnh, repo và CI |
| **G2 · MVP** | 3-6 | CN 31/01/2027 | Chế độ chụp từng ảnh chạy end-to-end, Jev phân loại câu hỏi, OCR và parser ngày, classifier tiền, verifier bản đầu (hai nguồn phải khớp), bộ dev khoảng 200 ảnh, B1 đo được, 5 test thủ công, sơ đồ kiến trúc |
| **G3 · Hoàn thiện** | 7-10 | CN 28/02/2027 | Vòng nhanh real-time và tự chụp, ngưỡng từ chối đã hiệu chỉnh (B3), thí nghiệm Jev trên ảnh (PREREG), eval trên held-out và red-team, deploy, pilot 2 vòng |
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

- [x] Brief và PRD v1.
- [ ] Liên hệ hội người mù và người quen để hẹn 5-8 buổi phỏng vấn. Làm đầu tiên vì phải chờ người khác.
- [ ] Hỏi giảng viên hạn nộp, có bắt buộc tự train model không, mẫu quyển. Skill: `/mattpocock-skills:to-questionnaire`.
- [ ] Tìm tài liệu: VizWiz và giấy phép, ứng dụng hiện có, công trình cho tiếng Việt, tài liệu Jev. Skill: `mattpocock-skills:research`, lưu vào `docs/research/`.
- [ ] Hỏi xoáy PRD, sửa những chỗ yếu. Skill: `/mattpocock-skills:grill-me docs/prd.md`.

**Xong khi:** có ít nhất 2 lịch phỏng vấn, file tài liệu có link nguồn, PRD đã sửa sau khi bị hỏi xoáy.

### Tuần 2 (28/12 - 03/01): thử trước khi xây

- [ ] Phỏng vấn, ghi vào `docs/research/interviews.md`; điền Evidence của brief và baseline của PRD.
- [ ] Chụp 20 ảnh thử: tiền, hạn dùng, nhãn, vài ảnh cố ý xấu.
- [ ] Script gọi Jev và hai VLM trên 20 ảnh: độ trễ, giá, tiếng Việt, câu hỏi `box` (PR).
- [ ] Chọn VLM và nơi chạy, ghi ADR-004.
- [ ] Wireframe luồng chụp và nghe. Skill: `mattpocock-skills:prototype`.
- [ ] Chốt mục tiêu metric trong PRD; gộp `develop` vào `main`.

**Xong khi (G1):** có ADR-004, metric không còn (guess) hoặc ghi rõ vì sao còn, brief có trích dẫn thật.

### Tuần 3 (04/01 - 10/01): dữ liệu và B1

- [ ] Viết quy ước gán nhãn, chụp và gán nhãn bộ dev khoảng 200 ảnh; manifest vào git, ảnh thì không.
- [ ] Bắt đầu chụp ảnh tiền để train classifier. Bộ này tách khỏi dev và held-out, chụp vào buổi khác.
- [ ] API `/ask` với VLM thật và VLM giả (PR). Skill: `mattpocock-skills:tdd`.
- [ ] Script eval và số đo B1 trên bộ dev (PR).

**Xong khi:** một lệnh chạy ra được bảng kết quả B1.

### Tuần 4 (11/01 - 17/01): hạn dùng và phân loại câu hỏi

- [ ] Parser ngày kiểu Việt Nam (PR). Skill: `mattpocock-skills:tdd`; ca đầu tiên là test 3 và 10 của PRD, thêm ngày 31/02 và ngày mơ hồ.
- [ ] OCR nối vào parser (PR).
- [ ] Jev phân loại câu hỏi, lỗi thì dùng từ khóa (PR). Skill: `mattpocock-skills:tdd`, test 7 và 9.
- [ ] Chụp xong ảnh tiền để train.

**Xong khi:** test 7, 9, 10 xanh trong CI với model giả.

### Tuần 5 (18/01 - 24/01): đọc tiền và kiểm tra ảnh

- [ ] Fine-tune classifier tiền, báo cáo độ chính xác từng mệnh giá trên bộ dev.
- [ ] Kiểm tra mờ, tối, lóa (PR). Skill: `mattpocock-skills:tdd`, test 6.
- [ ] Quy tắc chạm mép và câu chỉ hướng (PR). Skill: `mattpocock-skills:tdd`, test 2 và 4.
- [ ] Bắt đầu chụp bộ held-out khoảng 100 ảnh. Không mở ra để chỉnh hệ thống.

**Xong khi:** test 2, 4, 6 xanh; có bảng nhầm lẫn giữa các mệnh giá.

### Tuần 6 (25/01 - 31/01): MVP

- [ ] Verifier: tiền và hạn dùng chỉ được đọc khi hai nguồn khớp (PR). Skill: `mattpocock-skills:tdd`, test 5 và 8. Phải xong trước web app để MVP không đọc ra số chưa kiểm chứng.
- [ ] Web app chụp từng ảnh, đọc to câu trả lời, dùng được với TalkBack và VoiceOver (PR). Skill: `agent-skills:frontend-ui-engineering`.
- [ ] Tự làm test 1, 2, 3, 6, 7 trên điện thoại thật.
- [ ] Sơ đồ kiến trúc trong README; gộp `develop` vào `main`.

**Xong khi (G2):** 5 test thủ công đạt trên điện thoại thật.

### Tuần 7 (01/02 - 07/02, vướng Tết): chuẩn bị eval

- [ ] Hiệu chỉnh ngưỡng trên bộ dev cho B2 và B3 (PR).
- [ ] Nhờ người thứ hai gán nhãn khoảng 100 ảnh, tính kappa.
- [ ] Khóa held-out: ghi SHA-256 vào manifest. Chụp bộ red-team theo 5 giả thuyết thất bại của PRD.
- [ ] Viết PREREG cho B1, B2, B3 và Jev trên ảnh trước khi chạy. Skill: `/mattpocock-skills:grill-me` để tìm lỗ hổng trong thiết kế thí nghiệm.

**Xong khi:** PREREG đã merge trước lần chạy held-out đầu tiên.

### Tuần 8 (08/02 - 14/02, vướng Tết): eval chính

- [ ] Chạy B1, B2, B3 trên held-out, mỗi cấu hình 3 lần, kèm bootstrap CI; chạy red-team và các ảnh VizWiz không trả lời được (chỉ số 4).
- [ ] Thí nghiệm Jev trên ảnh theo PREREG. Trễ thì cắt bước này đầu tiên.
- [ ] Vẽ đường cong risk-coverage. Skill: `dataviz`.
- [ ] Vòng nhanh real-time và tự chụp (PR). Skill: `mattpocock-skills:tdd`, test 11 và 12. Làm sau eval, vì phần này được phép cắt.

**Xong khi:** có báo cáo so sánh ba cấu hình, sinh ra từ script.

### Tuần 9 (15/02 - 21/02): deploy và pilot vòng 1

- [ ] Rà bảo mật và riêng tư trước khi có người dùng thật. Skill: `/security-review`.
- [ ] Deploy có HTTPS, vì trình duyệt chỉ mở camera trên trang HTTPS.
- [ ] Phiếu đồng ý và tiêu chí pilot, chốt trước khi đo.
- [ ] Kiểm tra ngưỡng dừng ở PRD mục 7. Chưa đạt thì không pilot chế độ đọc tiền và hạn dùng.
- [ ] Pilot vòng 1, phân loại phản hồi, sửa lỗi nặng nhất trước (PR).

**Xong khi:** mỗi lỗi gặp trong pilot có một ca trong bộ red-team.

### Tuần 10 (22/02 - 28/02): pilot vòng 2 và chốt số liệu

- [ ] Pilot vòng 2 trên bản đã sửa.
- [ ] Eval lần 2, so sánh từng cặp với lần 1. Ghi rõ held-out đã được dùng mấy lần.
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
- [ ] README "What we submit".

**Xong khi:** trình bày đúng giờ và trả lời được câu "sao không dùng VLM trả lời thẳng?" bằng số B1 và B3.

## Phần được cắt trước khi trễ

1. Thí nghiệm Jev trên ảnh và câu hỏi `box`.
2. Classifier chất lượng ảnh học từ VizWiz (giữ quy tắc).
3. Vòng nhanh real-time (giữ chế độ chụp từng ảnh và hướng dẫn chụp lại).

Không được cắt: bộ held-out, verifier cho tiền và hạn dùng, thí nghiệm B1 so với B3.
