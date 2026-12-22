# Brief - MatViet

Bản v2.2 ngày 22/12/2026, theo khung brief của P-078: hạn dùng và tiền là hai phần chính ngang nhau (ADR-006); điều kiện đi tiếp và cổng an toàn trước pilot sửa sau phản biện (ADR-007).
Mọi chỗ ghi (chờ phỏng vấn) hoặc (guess) được điền hoặc sửa sau các buổi phỏng vấn ở tuần 2 (`docs/research/interviews.md`).

## 1. Problem statement

- **Actor:** Người khiếm thị và người thị lực kém đã dùng điện thoại thông minh có trình đọc màn hình.
- **Workflow:** Khi cần biết hạn sử dụng hay mệnh giá tờ tiền, họ nhờ người sáng mắt, tự sờ (với tiền), hoặc chụp ảnh và hỏi một ứng dụng AI (guess, chờ phỏng vấn).
- **Bottleneck:** Khó chĩa camera cho trúng khi không nhìn thấy; khi ảnh mờ hoặc lệch, AI có thể vẫn trả lời tự tin và người dùng không tự kiểm tra lại được.
- **Impact:** Dùng đồ đã hết hạn, đưa nhầm tiền (chờ phỏng vấn: cần lời kể về lần gần nhất chuyện này xảy ra).
- **Success metric:** Ở từng chế độ, ít lỗi nguy hiểm hơn cách từ chối đơn giản nhất quanh Gemini (B2), khi cả hai trả lời cùng số ảnh. Chi tiết ở PRD mục 1.
- **Boundary:** Chỉ hạn sử dụng và tiền. Không đọc nhãn, không mô tả, không dẫn đường, không tư vấn thuốc (PRD non-goals).

## 2. Who first

- **Serve first:** Người khiếm thị hoàn toàn đã quen dùng điện thoại với trình đọc màn hình, vì họ không thể tự kiểm tra câu trả lời của AI bằng mắt (guess: Android hay iPhone chờ phỏng vấn).
- **Turned down:**
  - Người thị lực kém còn đọc được chữ to bằng kính lúp hoặc phóng to màn hình: họ tự kiểm tra lại được.
  - Người khiếm thị không dùng điện thoại thông minh: cần một thiết bị khác.
  - Người cần một trợ lý đa năng: Gemini và Be My Eyes đã làm.

## 3. Evidence

### Từ phỏng vấn

Chưa có. Chỉ trích dẫn nguyên văn từ `docs/research/interviews.md`, ghi theo mã người được phỏng vấn, và ghi lại cả điều đi ngược ý tưởng.

- Hỗ trợ: (chờ phỏng vấn)
- Ngược với MatViet: (chờ phỏng vấn)

### Từ tài liệu (tra ngày 21/12/2026)

Hỗ trợ:

- Trong khảo sát của AFB ở Mỹ, 61 người mù và thị lực kém, tức 21% số người dùng AI mô tả ảnh, nói AI đã sai và gây hại cho họ ([AFB, 8/2026](https://afb.org/sites/default/files/2026-09/New%20Doors%20New%20Locks%20-%20AI%20Blindness%20Report%20-%20Accessible.pdf)).
- Khi mô tả sản phẩm, VLM tốt nhất đúng 98% trên ảnh đẹp nhưng chỉ 75% trên ảnh có lỗi chất lượng ([CHI 2026](https://arxiv.org/abs/2511.08917)).
- Trên 600 nhãn thực phẩm Việt Nam, 2 trong 7 VLM đọc trường hạn dùng kém rõ so với tên sản phẩm, ví dụ GPT-5.4 đạt 0,58 so với 0,85 ([Discover Artificial Intelligence, 2026](https://link.springer.com/article/10.1007/s44163-026-02877-7)). Phần lớn trường này không phải là ngày, và Gemini không có trong bảng điểm.
- Chỉ dặn VLM từ chối và hướng dẫn chụp lại thì vẫn còn 16-29% ảnh không trả lời được bị trả lời bịa ([answer-or-guide](https://github.com/martinBlancoDev/answer-or-guide), dự án GitHub, chưa qua bình duyệt).

Ngược với MatViet:

- Từ chối khi các VLM đọc OCR không đồng thuận đã có người làm ([Consensus Entropy](https://arxiv.org/abs/2504.11101), [Geometric Risk Controller](https://arxiv.org/abs/2603.19790)).
- Cũng dự án đó cho thấy riêng việc đổi prompt đã giảm tỷ lệ bịa từ 48-67% xuống 16-29%, không cần thêm module nào.
- Gemini Guided Vision miễn phí trên Android và chỉ người dùng cách di chuyển camera ([Google, 10/2026](https://blog.google/innovation-and-ai/products/gemini-app/guided-vision-gemini-live/)). Chưa biết có hỗ trợ tiếng Việt không.
- Be My Eyes mở bản beta video trực tiếp với AI ([18/12/2026](https://www.bemyeyes.com/news/be-my-eyes-launches-live-ai-visual-assistance/)).
- Kính AI của hai học sinh Cần Thơ đọc tiền Việt, chỉ xác nhận khi ít nhất hai lần đọc khớp nhau, không thì yêu cầu chụp lại ([Tuổi Trẻ, 15/12/2026](https://tuoitre.vn/kinh-ai-doc-menh-gia-tien-viet-ho-tro-nguoi-khiem-thi-100261215123411709.htm)).
- Cash Reader đã hỗ trợ đồng Việt Nam ([danh sách tiền tệ](https://cashreader.app/currencies/), tra ngày 22/12/2026); chưa thử độ chính xác trên ảnh xấu.
- Chỉ khoảng 20.000 trong hơn 72.000 hội viên Hội Người mù thường xuyên dùng máy tính hoặc điện thoại thông minh ([VnEconomy, 1/2026](https://vneconomy.vn/techconnect/chuyen-doi-so-va-ai-chia-khoa-mo-rong-co-hoi-hoa-nhap-cho-nguoi-khuyet-tat.htm)).

Đánh giá đầy đủ so với Gemini: `docs/research/gemini-evaluation.md`.

## 4. Why this level of AI

- **Rule (OCR và parser ngày) hoặc model tiền đứng một mình:** Đủ khi ảnh rõ, yếu với chữ in chấm, ảnh rung và tờ tiền gấp (guess, đo ở tuần 2 và tuần 5).
- **Gemini thẳng:** Đọc ảnh xấu tốt hơn (guess), nhưng lời dặn từ chối chỉ là prompt. Đây là baseline B1.
- **MatViet:** Gemini đề xuất, nguồn thứ hai và code kiểm chứng.
- **Agent:** Không cần. Các bước cố định và do code điều khiển.

## 5. Positioning

MatViet không thay thế Gemini. MatViet là một lớp kiểm chứng quanh Gemini cho hai việc mà trả lời sai thì nguy hiểm, hạn sử dụng và tiền Việt Nam, và đo xem lớp đó có chặn lỗi tốt hơn một ngưỡng tự tin đơn giản quanh cùng bản Gemini đó không (chưa đo).

**Đóng góp của đồ án:**

1. Hai số đo cho hai câu hỏi nghiên cứu ở PRD mục 1, một cho hạn dùng và một cho tiền, kể cả khi kết quả là "không giảm".
2. Bộ ảnh hạn dùng tiếng Việt chụp trong điều kiện xấu, công bố kèm nhãn, không có người trong ảnh.
3. Mã nguồn mở và báo cáo lỗi: ngày mơ hồ, chữ in chấm, ảnh bị cắt, tờ tiền gấp hoặc chồng nhau. Ảnh tiền không công bố (PRD rủi ro 8).

## 6. Decision

**Go có điều kiện.** Đồ án tốt nghiệp (70%): làm được. Nghiên cứu (30%): khoảng trống hẹp nhưng có. Tác động ngoài đời: chưa có bằng chứng.

### Chốt vào CN 03/01/2027

Các ngưỡng dưới đây là guess.

- **Điều kiện A, có nhu cầu:** ít nhất 3 trong 5 người đầu tiên kể được một lần gặp khó với hạn dùng hoặc với tiền. Ghi riêng từng loại.
- **Điều kiện B, cách hiện có còn sai:** xét riêng từng chế độ. Các ứng dụng hiện có sai tự tin ít nhất 3 trong 20 món đồ (hoặc 20 tờ tiền), **và** Gemini được dặn từ chối vẫn sai tự tin ít nhất 3 trong 40 ảnh probe của chế độ đó. Tiêu chí chụp ảnh khó được khóa trước khi chụp. Chưa đạt thì được chụp thêm một bộ khó hơn, ghi rõ là bộ mở rộng và báo cáo riêng, không gộp vào 40 ảnh đầu. Đạt B khi ít nhất một chế độ đạt.

Cả hai chế độ đều được xây và đo, dù kết quả probe ra sao.
Probe chỉ quyết định có đi tiếp hay không. **Lời hứa của từng chế độ** (phép so có kết luận, hay chỉ mô tả và phân loại lỗi) được chốt ở tuần 7 theo bộ dev, cùng lúc với số ảnh held-out (PRD mục 1).

| Kết quả | Quyết định |
| --- | --- |
| Đạt cả A và B | **Go** |
| Chỉ đạt một trong hai | **Go có điều kiện:** làm như bài đánh giá, không hứa tác động |
| Chưa phỏng vấn đủ 3 người | **Not yet:** lùi hạn một tuần, rồi theo rủi ro 1 của PRD |
| Không đạt cả hai | **No-go:** đổi bài toán, giữ lại bộ khung đánh giá |

### Cổng an toàn trước pilot

Cổng này xét an toàn, tách khỏi kiểm định thống kê: B3 không cần thắng có ý nghĩa thống kê mới được pilot.
Một chế độ chỉ được đưa cho người dùng khi, trên held-out, đạt **tất cả**:

- ràng buộc cứng ở PRD mục 1 không bị vi phạm lần nào;
- B3 không có nhiều lỗi nguy hiểm hơn B2 khi trả lời cùng số ảnh;
- không quá 3% (guess) số câu trả lời của B3 là lỗi nguy hiểm;
- coverage từ 60% trở lên (guess).

Không đạt thì báo cáo kết quả như một phát hiện, và chỉ giữ phần kiểm tra ảnh và hướng dẫn chụp. Điều kiện từ pilot vòng 1 sang vòng 2 nằm ở PRD mục 6.
