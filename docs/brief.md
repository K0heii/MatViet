# Brief - MatViet

Bản v2.3 ngày 22/12/2026, theo khung brief của P-078: hạn dùng và tiền là hai phần chính ngang nhau (ADR-006); điều kiện đi tiếp và cổng an toàn trước pilot sửa sau phản biện (ADR-007, ADR-008).
Phần phỏng vấn lấy từ `docs/research/interviews.md`. Mọi chỗ ghi (guess) được chốt ở tuần 2.

## 1. Problem statement

- **Actor:** Người khiếm thị và người thị lực kém đã dùng điện thoại thông minh có trình đọc màn hình.
- **Workflow:** Khi cần biết hạn sử dụng hay mệnh giá tờ tiền, họ nhờ người sáng mắt, tự sờ (với tiền), gọi video cho người thân, hoặc chụp ảnh và hỏi một ứng dụng AI (phỏng vấn P1-P10).
- **Bottleneck:** Khó chĩa camera cho trúng khi không nhìn thấy; khi ảnh mờ hoặc lệch, AI có thể vẫn trả lời tự tin và người dùng không tự kiểm tra lại được.
- **Impact:** Dùng đồ đã hết hạn (P2 ăn sữa chua quá hạn rồi đau bụng; mẹ của P10 ăn bánh quá hạn gần 1 tháng), đưa nhầm tiền (P1, P2, P6).
- **Success metric:** Ở từng chế độ, ít lỗi nguy hiểm hơn cách từ chối đơn giản nhất quanh Gemini (B2), khi cả hai trả lời cùng số ảnh. Chi tiết ở PRD mục 1.
- **Boundary:** Chỉ hạn sử dụng và tiền. Không đọc nhãn, không mô tả, không dẫn đường, không tư vấn thuốc (PRD non-goals).

## 2. Who first

- **Serve first:** Người khiếm thị hoàn toàn đã quen dùng điện thoại với trình đọc màn hình, vì họ không thể tự kiểm tra câu trả lời của AI bằng mắt. Phải chạy trên cả Android và iPhone: trong 9 người khiếm thị được phỏng vấn, 5 người dùng Android và 4 người dùng iPhone.
- **Turned down:**
  - Người thị lực kém còn đọc được chữ to bằng kính lúp hoặc phóng to màn hình: họ tự kiểm tra lại được.
  - Người khiếm thị không dùng điện thoại thông minh: cần một thiết bị khác.
  - Người cần một trợ lý đa năng: Gemini và Be My Eyes đã làm.

## 3. Evidence

### Từ phỏng vấn

10 buổi ngày 22/12/2026: 9 người khiếm thị hoặc thị lực kém (P1-P9) và 1 người thân (P10). An ghi lại theo trí nhớ, nên chỉ dẫn ý, không trích nguyên văn. Mẫu nhỏ, không đại diện cho cả cộng đồng. Chi tiết ở `docs/research/interviews.md`.

Hỗ trợ:

- **Hạn dùng:** 8 trong 9 người gặp khó; chỉ P7 ít gặp vì con cái lo sẵn.
- **Tiền:** P1, P2 và P6 kể được một lần đưa nhầm. Khó nhất khi trời tối, khi vội, hoặc khi mới mất thị lực.
- **Ứng dụng hiện có đọc sai:** cả 7 người từng dùng đều gặp. Có người nhận một ngày sai mà ứng dụng nói rất chắc chắn khi chữ bị nhòe (P1, P4), bị đảo ngày và tháng (P5), lấy nhầm số lô (P8), hoặc bị cắt mất số cuối (P9). P1, P3, P4 và P5 chỉ biết sai nhờ người sáng mắt xem lại.
- **Muốn nghe "không chắc":** P4 và P5 nói thà vậy còn hơn nghe một ngày sai.

Ngược với MatViet:

- **Tiền ít cấp thiết hơn hạn dùng:** P3, P7 và P9 ít gặp khó, vì quen tay, có người nhà lo, hoặc chuyển khoản.
- **Ngại chụp từng tấm:** P1 và P3 thích quét liên tục; P6 run tay; P2 không biết máy đang chĩa vào đâu.
- **Từ chối nhiều thì bỏ:** P5 sẽ gọi tình nguyện viên Be My Eyes nếu chụp 3 đến 4 lần vẫn không chắc.
- **Tìm đúng mặt in chữ** là khâu khó nhất với P9, trước cả khi chụp.
- **Muốn nhiều hơn hoặc cần khác đi:** P1 và P4 muốn đọc cả tên sản phẩm; P4 cần nền tối, chữ rất to; P8 lo mạng yếu.
- **Không cần ứng dụng:** P7 gọi cho con gái nhanh hơn.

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

**Go có điều kiện.** Đồ án tốt nghiệp (70%): làm được. Nghiên cứu (30%): khoảng trống hẹp nhưng có. Tác động ngoài đời: có nhu cầu thật theo phỏng vấn, nhưng chưa có bằng chứng là MatViet giúp được.

**Tình trạng ngày 22/12/2026:** điều kiện A đã đạt, điều kiện B chưa đo.

### Chốt vào CN 03/01/2027

Các ngưỡng dưới đây là guess.

- **Điều kiện A, có nhu cầu:** ít nhất 3 trong 5 người đầu tiên kể được một lần gặp khó với hạn dùng hoặc với tiền. Ghi riêng từng loại. **Đã đạt:** hạn dùng 4/5 (P1, P2, P4, P5), tiền 2/5 (P1, P2).
- **Điều kiện B, cách hiện có còn sai:** xét riêng từng chế độ. Ứng dụng hiện có tốt nhất vẫn sai tự tin ít nhất 3 trong 20 lượt (`docs/research/existing-apps.md`), **và** Gemini được dặn từ chối vẫn sai tự tin ít nhất 3 trong 40 ảnh probe của chế độ đó. Tiêu chí chụp ảnh khó được khóa trước khi chụp. Kết quả của 40 ảnh này là cuối cùng: được chụp thêm bộ khó hơn để phân tích lỗi, nhưng bộ đó không đổi quyết định. Đạt B khi ít nhất một chế độ đạt.

Cả hai chế độ đều được xây và đo, dù kết quả probe ra sao.
Probe chỉ quyết định có đi tiếp hay không. **Lời hứa của từng chế độ** (phép so có kết luận, hay chỉ mô tả và phân loại lỗi) được chốt ở tuần 7 theo bộ dev (PRD mục 1).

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
