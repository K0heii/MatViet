# Ba câu hỏi còn mở: ảnh tiền, ViFoodLabel, độ tự tin của Gemini

Ngày: 22/12/2026. Đã đọc nguyên văn hoặc toàn văn, trừ chỗ ghi khác. Chỗ ghi "(suy luận)" là cách hiểu của người viết, không phải lời của nguồn. Phần pháp lý không thay cho tư vấn của luật sư.

## Kết luận

- **Đổi, ảnh tiền:** rủi ro 8 của PRD nặng hơn đang ghi. Nghị định 87/2023 coi mọi bản ghi hình điện tử là "sao, chụp" và không có ngoại lệ cho nghiên cứu hay học tập. Mức phạt cá nhân là 40-50 triệu đồng. Hỏi hoặc xin phép Ngân hàng Nhà nước (NHNN) bằng văn bản trước khi chụp hàng loạt; ý kiến giảng viên không thay được.
- **Đổi, B2:** tài liệu Gemini ghi các bản Flash mới và Gemini 4 đã bỏ `temperature`. Không thể dựa vào việc tăng nhiệt độ để 5 câu trả lời khác nhau. Đo ở probe tuần 2: nếu hầu hết ảnh đều giống nhau 5/5 thì B2 gần như không có ngưỡng để chỉnh.
- **Đổi, cách so ở cùng coverage:** đừng so ở "mức gần nhất". Trong nhóm ảnh đồng điểm, tính số lỗi kỳ vọng khi chọn ngẫu nhiên, để B2 có đúng coverage của B3.
- **Sửa một câu trong brief (mục 3):** "VLM đọc hạn dùng kém hơn tên sản phẩm" chỉ rõ ở 2 trong 7 model, và trường này phần lớn không phải là ngày.
- **Giữ:** nguồn thứ hai khác loại, và phép so B3 với B2. Nghiên cứu ủng hộ hướng này, nhưng chưa thấy bài nào đo cho ngày hay tiền Việt Nam.
- **Thêm vào phần công trình liên quan:** Consensus Entropy và Geometric Risk Controller. Hai bài này đã làm việc từ chối cho OCR bằng VLM, nên đồ án không được nhận ý tưởng đó là mới.

## 1. Nghị định 87/2023/NĐ-CP

Nguyên văn đọc ở [caselaw.vn](https://caselaw.vn/van-ban-phap-luat/411628-nghi-dinh-so-87-2023-nd-cp-ngay-08-12-2023-cua-chinh-phu-quy-dinh-ve-phong-chong-tien-gia-va-bao-ve-tien-viet-nam); Điều 3 khoản 5 và Điều 17 tới 19 đối chiếu khớp với bản ở [VCCI](https://vcci.com.vn/van-ban-phap-luat/nghi-dinh-872023nd-cp-quy-dinh-ve-phong-chong-tien-gia-va-bao-ve-tien-viet-nam). Đây là bản đăng lại, không phải bản ký.

### Quy định

- **Định nghĩa (Điều 3 khoản 5):** tạo bản sao hoặc bản ghi hình từ tiền Việt Nam bằng bất kỳ phương tiện nào, "bao gồm cả việc tạo bản sao dưới hình thức điện tử". Ảnh chụp bằng điện thoại nằm trong định nghĩa này.
- **Nguyên tắc (Điều 17), phải đạt tất cả:**
  - không làm thay đổi hình ảnh tiền ngoài phóng to, thu nhỏ, chụp nghiêng cùng tỷ lệ; giữ nguyên vẹn chân dung và quốc huy;
  - không ghép với nội dung dung tục, bạo lực, trái pháp luật;
  - không nhằm mục đích thương mại, không thu tiền. Ngoại lệ cho báo chí, phim tài liệu, lưu trữ thư viện để nghiên cứu chỉ gắn với ý này.
- **Điều kiện (Điều 18 khoản 1), phải đạt ít nhất một:**
  - a) chỉ một phần, không quá 1/3 diện tích một mặt; hoặc
  - b) một mặt, kích thước dưới 75% hoặc trên 150% tiền thật; hoặc
  - c) hai mặt, kích thước dưới 50% hoặc trên 200% tiền thật; hoặc
  - d) bản điện tử đưa lên không gian mạng: tối đa 72 dpi với kích thước tương đương tiền thật.
- **Miễn điều kiện (Điều 18 khoản 2, 3):** NHNN, cơ sở in đúc tiền, cơ quan giám định. Đơn vị khác thuộc bộ, cơ quan ngang bộ phải trao đổi bằng văn bản trước với NHNN.
- **Thủ tục (Điều 19):** ai không theo được Điều 18 khoản 1 thì nộp Mẫu số 06 kèm bản phác thảo hoặc hình minh họa, ghi rõ vị trí, diện tích, kích thước, độ phân giải. Nộp trực tiếp hoặc qua bưu chính tới Bộ phận Một cửa của NHNN. Trả lời trong tối đa 10 ngày từ khi đủ hồ sơ hợp lệ.
- **NHNN có trách nhiệm hướng dẫn** tổ chức, cá nhân sao chụp đúng luật (Điều 23), nên gửi câu hỏi bằng văn bản là hợp lý.

### Áp vào MatViet

| Việc | Nghị định có nói không | Cách làm an toàn (suy luận) |
| --- | --- | --- |
| Ảnh số giữ riêng để nghiên cứu | Nằm trong định nghĩa; không có ngoại lệ. Không nói cách tính "kích thước" của ảnh chưa in | Hỏi NHNN trước khi chụp hàng loạt |
| Ảnh để train model | Không nhắc tới. Augmentation đổi màu hay cắt ghép có thể chạm nguyên tắc không làm thay đổi hình ảnh | Nêu rõ trong câu hỏi gửi NHNN |
| Hình trong quyển | Không nhắc riêng; Điều 18 a, b, c áp dụng được | In một mặt nhỏ hơn 75%, hoặc không quá 1/3 tờ |
| Slide, video, trang web | Không nhắc riêng; đưa lên mạng thì có điểm d | Tối đa 72 dpi theo kích thước thật: số pixel = mm / 25,4 x 72 |
| Gửi ảnh tới API nước ngoài | Không nhắc tới; nghị định không định nghĩa "không gian mạng" | Hỏi NHNN; thử ở probe xem ảnh thu nhỏ còn đọc được không |
| Người dùng chụp tiền bằng ứng dụng | Không nhắc tới | Hỏi NHNN cùng lúc, vì đây là chức năng chính |

### Mức phạt và sửa đổi

- Nghị định 88/2019 đã bị thay từ 09/02/2026 bởi [Nghị định 340/2025/NĐ-CP](https://cdn.thuviennhadat.vn//upload/hinh-anh-bai-viet/NHDT/thang-12-2025/29/340.pdf) (đọc bản scan, Điều 72).
- Điều 36 khoản 4: phạt 40-50 triệu đồng với hành vi sao chụp hình ảnh tiền không đúng quy định. Kèm tịch thu tang vật, phương tiện (khoản 5). Đây là mức cho cá nhân, tổ chức gấp đôi (Điều 5 khoản 3).
- Chưa tìm thấy văn bản nào sửa Nghị định 87 tới 12/2026; trang VCCI ghi còn hiệu lực. [Nghị định 432/2026](https://datafiles.chinhphu.vn/cpp/files/vbpq/2026/12/121-vbhn-nhnn.signed.pdf) sửa Nghị định 40/2012 về phát hành tiền, không phải Nghị định 87.

## 2. ViFoodLabel

Nguồn: [bài báo toàn văn](https://link.springer.com/article/10.1007/s44163-026-02877-7), [mô tả bộ dữ liệu](https://data.mendeley.com/datasets/v97x4ys84h/2), và 600 file nhãn trong bộ đó.

- **Model:** 7 model, temperature 0. Không có Gemini trong bảng điểm; Gemini 3.1 Pro chỉ được dùng để gán nhãn thử cho loại lỗi.
- **Điểm từng trường** (Hình 2, so khớp nới lỏng, 600 ảnh):

| Model | Tên sản phẩm | Hạn dùng |
| --- | --- | --- |
| GPT-5.4 | 0,85 | 0,58 |
| Qwen3-VL-235B | 0,82 | 0,56 |
| MiMo-V2.5 | 0,76 | 0,74 |
| Claude Sonnet 5 | 0,72 | 0,73 |
| GLM-4.6V | 0,50 | 0,62 |
| Grok 4.20 | 0,47 | 0,54 |
| Vintern-3B | 0,31 | 0,31 |

- **Hai người gán nhãn** chỉ khớp nhau 0,750 ở hạn dùng, nên điểm thấp không chỉ do model đọc sai.
- **Trường này phần lớn không phải là ngày.** Bài báo nói nhiều nhãn chỉ ghi chỗ in ngày hoặc thời hạn tương đối. Tự đếm bằng regex: 417/600 nhãn có nội dung, khoảng 94 có ngày viết bằng số, 233 kiểu "xem trên bao bì", 92 kiểu "12 tháng kể từ ngày sản xuất". Vậy chỉ khoảng 94 ảnh dùng được cho dev của MatViet, trước khi xem từng ảnh.
- **Loại lỗi:** bài không tách loại lỗi cho riêng hạn dùng. Tính chung, sai giá trị cộng bịa chiếm 72,5-84,9% lỗi của 6 model lớn. Nên đọc gộp hai loại, vì quy tắc nhận "bịa" chỉ đúng 20%.
- **Điều kiện ảnh:** ảnh đã được sàng lọc cho dễ đọc, chụp bằng một iPhone 13. Ảnh xấu chỉ là giả lập trên 120 ảnh. Xoay 30 độ làm hạn dùng giảm trung bình 32,1%. Mờ nặng đưa điểm chung của cả 6 model lớn về 0,27-0,30. Lóa giả lập không có tác động, và tác giả dặn không suy ra cho lóa thật.
- **Từ chối và kiểm tra chéo:** không đo. Prompt có dặn để trống khi không thấy, nhưng không có risk-coverage. OCR chỉ được thử để thay ảnh, không để kiểm chứng; với MiMo, cách này kém 0,142 điểm.
- **Khoảng trống còn lại:** ảnh xấu thật do người không nhìn thấy chụp; ngày viết bằng số; lỗi nguy hiểm thay cho độ khớp chuỗi; từ chối; kiểm chứng bằng nguồn khác; Gemini.
- **Dùng được cho PRD:** tác giả kết luận hướng dẫn chụp nét và thẳng có lợi hơn đổi sang model mạnh hơn, và không nên đưa số đọc được cho người dùng khi chưa kiểm tra.

## 3. Hỏi nhiều lần để đo độ tự tin

### Tỷ lệ giống nhau tốt tới đâu

- **Có tín hiệu nhưng yếu.** Tương quan giữa độ giống nhau và đúng sai là 0,20-0,59. Khi giống nhau từ 80%, gpt-4.1 vẫn sai 48% trên GPQA ([Ding 2026](https://arxiv.org/abs/2607.08065), 50 mẫu mỗi câu, chỉ chữ).
- **So với cách khác:** cũng bài đó, trên 50 câu, độ giống nhau, tự khai và xác suất token không cái nào thắng rõ. Chưa thấy bài nào so đủ ba cách với 5 mẫu trên VLM; [Dang 2026](https://arxiv.org/abs/2604.17274) chỉ so xác suất token với tự khai.
- **Lỗi đã biết, sai mà vẫn nhất quán:** trên nhóm lỗi này, semantic entropy chỉ đạt AUROC 0,36-0,54, tức ngang hoặc kém đoán bừa ([Tan, EMNLP 2025](https://arxiv.org/abs/2505.17656)). Bài gốc về semantic entropy cũng nói không xử lý được lỗi có hệ thống ([Farquhar, Nature 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC11186750/)).
- **Có giới hạn lý thuyết:** không quy tắc nào chỉ nhìn phân bố câu trả lời mà luôn tách được số đông đúng với số đông sai ([Kim, EMNLP 2026](https://aclanthology.org/2026.emnlp-main.631/)). Với MatViet: chữ số bị cắt có thể cho 5 câu sai giống hệt nhau (suy luận).

### Số mẫu và temperature

- Nature 2024 dùng 10 mẫu ở temperature 1. Tan thấy số lỗi nhất quán giảm nhanh lúc đầu rồi ổn định khi quá 10 mẫu, nên 5 mẫu sẽ bỏ sót một phần. Kim thấy tăng từ 4 lên 16 mẫu chỉ đổi tỷ lệ này tối đa 1,5 điểm ở 4 trong 5 bộ. Vậy 5 mẫu chấp nhận được cho một baseline đơn giản.
- Các câu trả lời phải có khác biệt thì mới có điểm để đặt ngưỡng. [Tài liệu Gemini](https://ai.google.dev/gemini-api/docs/whats-new-gemini-3.6) ghi `temperature`, `top_p`, `top_k` đã bị bỏ từ Gemini 3.5 Flash tới mọi bản Gemini 4. Interactions API lặng lẽ bỏ qua `temperature` và `top_p` trong khoảng hợp lệ. `candidate_count` cũng không còn từ Gemini 3, nên phải gọi 5 lần riêng.
- **Phương án thay thế cho B2** nếu 5 câu gần như luôn giống nhau: hỏi trên 5 bản ảnh dịch, cắt, phóng nhẹ. [Geometric Risk Controller](https://arxiv.org/abs/2603.19790) làm vậy cho OCR, không cần temperature. Ở coverage khoảng 90%, tỷ lệ lỗi rất nặng là 0,3‰ so với 19,6‰ của ngưỡng xác suất token (LLaVA-Phi3, IIIT5K). Bài chỉ thử trên từ ngắn, và so với xác suất token, không so với hỏi lại cùng một ảnh.

### Nguồn khác có hơn tự hỏi lại không

- **Phần lớn bằng chứng nói có.** Cùng ngân sách mẫu, thêm bất đồng giữa các model vào tự nhất quán nâng AUROC của GPT-4o từ 0,59 lên 0,70 trên SimpleQA ([Hamidieh, ICLR 2026](https://arxiv.org/abs/2604.17112)). Kim thấy thêm một verifier mạnh giảm lỗi 3,01 điểm ở coverage 50%, còn verifier yếu thì không cải thiện rõ.
- **Với OCR:** [Consensus Entropy, CVPR 2026](https://arxiv.org/abs/2504.11101) dựa vào việc các VLM đọc đúng thì hội tụ, đọc sai thì tản ra. Định tuyến theo bất đồng tăng điểm OCRBench trung bình 6,5%, còn tự hỏi lại 3 lần giảm 2,8%. Đây là đo độ chính xác, không phải đo việc từ chối, và ca bất đồng được chuyển cho một model mạnh hơn đọc lại.
- **Phản chứng:** khi gpt-4.1 và Claude Haiku hoặc Sonnet cùng sai, chúng chọn cùng một đáp án sai 67-71% số lần (Ding 2026, chỉ 14-15 câu). Hai nguồn khớp nhau chưa phải là đúng. OCR hay model tiền tự train khác loại hơn hai LLM, nên có thể ít trùng lỗi hơn (suy luận); cần đo tỷ lệ hai nguồn cùng sai giống nhau trên bộ dev.

### So hai cách từ chối

- **So ở một điểm:** risk tại một coverage định trước là cách phổ biến khi hệ thống có ngưỡng cố định ([Traub, NeurIPS 2024](https://arxiv.org/abs/2407.01032)). B3 chỉ cho đúng một điểm nên hợp với cách này.
- **So cả đường cong:** AURC phổ biến nhất, nhưng Traub chỉ ra nó phạt quá nặng lỗi ở vùng rất tự tin, và đề xuất AUGRC. AUGRC dựa trên số lỗi được trả lời chia cho **toàn bộ** ảnh, gần với "lỗi nguy hiểm" của PRD. Chỉ nên là kết quả phụ, và B3 cần một ngưỡng quét được mới vẽ được đường cong.
- **Điểm rời rạc:** 5 lần hỏi cho tối đa 5 mức. Ngưỡng cứng phải nhận hoặc bỏ cả nhóm đồng điểm, nên không chọn được coverage tùy ý ([Sun 2026](https://arxiv.org/abs/2606.22179)).
- **Xử lý đồng điểm:** lấy kỳ vọng trên mọi thứ tự ngẫu nhiên trong nhóm đồng điểm ([2605.15588](https://arxiv.org/abs/2605.15588), phụ lục), hoặc lặp 500 thứ tự ngẫu nhiên (Kim, phụ lục).
- **Đề xuất cho PREREG (suy luận):**
  1. B3 trả lời n ảnh. Với B2, lấy hết các nhóm điểm cao; ở nhóm cuối chỉ cần k trong m ảnh thì cộng k/m số lỗi của nhóm đó.
  2. Bootstrap theo sản phẩm hoặc tờ tiền; mỗi lần lấy mẫu tính lại n và số lỗi của cả hai, rồi lấy hiệu.
  3. Báo thêm các điểm thật của B2 (từ 1/5 tới 5/5), để không giấu phần nội suy.
  4. "Cùng coverage" tính trên mọi ảnh. PRD đang định nghĩa coverage trên ảnh trả lời được, nên cần ghi rõ hai mẫu số.

## Chưa kiểm chứng được

- Bản ký của Nghị định 87 trên cổng Chính phủ; vbpl.vn không mở được đúng văn bản, thuvienphapluat.vn chặn truy cập. Nghị định 340 đọc từ bản scan do trang tư nhân đăng lại; mức phạt ở Điều 36 khớp với một [bản đăng lại khác](https://ketoananpha.vn/nghi-dinh-340-2025-nd-cp), chưa đối chiếu với bản ký.
- "Chưa có sửa đổi Nghị định 87" chỉ dựa trên tìm kiếm và nhãn hiệu lực của trang đăng lại.
- Cách NHNN hiểu ảnh số riêng tư, dữ liệu train và API nước ngoài: chưa tìm thấy hướng dẫn nào.
- `generateContent` xử lý `temperature` thế nào ở bản mới: tài liệu chỉ nói rõ cho Interactions API.
- Gemini trả lời khác nhau bao nhiêu khi hỏi 5 lần cùng một ảnh: phải tự đo ở probe.
- Con số 94 ảnh có ngày là đếm bằng regex, chưa xem từng ảnh.
