# PRD - MatViet

Bản nháp ngày 18/12/2026. Mọi mục tiêu đánh dấu (guess) được chốt sau phỏng vấn và script thử ở tuần 2.

## 1. Bài toán

Người khiếm thị cần đọc mệnh giá tiền, hạn sử dụng và nhãn sản phẩm mà không phải nhờ người khác (guess, chờ `docs/research/interviews.md`).
VLM hiện nay trả lời cả khi ảnh không đủ thông tin; với người khiếm thị, một câu trả lời sai về tiền hay hạn dùng tệ hơn câu "tôi không chắc".

## 2. Người dùng và các bên liên quan

| Ai | Được gì | Chịu rủi ro gì |
| --- | --- | --- |
| Người khiếm thị, thị lực kém | Tự đọc tiền, hạn dùng, nhãn | Nghe câu trả lời sai; ảnh của họ gửi tới dịch vụ bên ngoài |
| Người thân, người chăm sóc | Bớt bị nhờ | |
| Hội người mù | Một công cụ tiếng Việt miễn phí (guess) | |

## 3. Job stories

- Khi đi chợ và cần trả tiền, tôi muốn biết tờ tiền trong tay là bao nhiêu, để không đưa nhầm.
- Khi lấy hộp sữa trong tủ, tôi muốn biết nó còn hạn không, để không uống đồ hỏng.
- Khi cầm một gói hàng, tôi muốn biết đó là gì, vị gì, để lấy đúng thứ cần.
- Khi ảnh tôi chụp không dùng được, tôi muốn được bảo chụp lại thế nào, thay vì nghe một câu đoán.

## 4. Phạm vi

### 4.1 Trong V1

- Ba loại câu hỏi: mệnh giá tiền Việt Nam, hạn sử dụng và ngày sản xuất, nhãn sản phẩm; câu hỏi khác nhận mô tả chung với từ chối theo độ tin cậy.
- Chế độ chụp từng ảnh với hướng dẫn chụp lại (G2), sau đó vòng nhanh real-time và tự chụp (G3).
- Câu hỏi bằng giọng nói hoặc gõ; câu trả lời đọc bằng giọng tiếng Việt.

### 4.2 Sau V1

- Thêm một loại câu hỏi có cách kiểm chứng (ứng viên: màu sắc), chỉ khi held-out đã có kết quả.

### 4.3 Ngoài phạm vi

- Dẫn đường, tránh vật cản; nhận diện người hoặc khuôn mặt; tư vấn liều thuốc; đọc văn bản dài; số xe buýt.

## 5. Thiết kế AI

### Nguyên tắc

Model chỉ đề xuất, code quyết định. Một câu trả lời về tiền hoặc hạn dùng chỉ được đọc ra khi VLM và module chuyên biệt khớp nhau.

### Các thành phần

| Thành phần | Làm gì | Cách làm |
| --- | --- | --- |
| Kiểm tra chất lượng ảnh | Mờ, tối, lóa | Quy tắc; so sánh với classifier học từ VizWiz Image Quality |
| Kiểm tra khung hình | Vùng cần đọc có chạm mép ảnh không, chỉ hướng chụp lại | Quy tắc trên bounding box của OCR (hoặc câu hỏi `box` của Jev) |
| Phân loại câu hỏi | Tiền, hạn dùng, nhãn, mô tả chung, ngoài phạm vi | Jev, hỏi hai thứ tự lựa chọn; lỗi thì dùng từ khóa |
| VLM | Trả lời câu hỏi | Qwen2.5-VL hoặc Vintern, không fine-tune |
| Classifier tiền | Mệnh giá | CNN nhỏ fine-tune trên ảnh tự chụp |
| OCR và parser ngày | Đọc chữ, đọc ngày kiểu Việt Nam | PaddleOCR, VietOCR, parser viết tay |
| Verifier | Quyết định trả lời hay từ chối | Quy tắc, ngưỡng hiệu chỉnh trên bộ dev |

### Khi model lỗi

- Jev lỗi hoặc hết thời gian: phân loại bằng từ khóa.
- VLM lỗi: tiền và hạn dùng vẫn đọc bằng module chuyên biệt; câu hỏi khác nghe "AI tạm thời không khả dụng".
- Mọi lỗi khác: "tôi không chắc", không bao giờ đoán.

## 6. Metric và test

### Metric (tất cả là guess, chốt ở tuần 2)

Đo trên bộ held-out tiếng Việt, mỗi cấu hình chạy 3 lần, báo cáo kèm khoảng tin cậy bootstrap 95%, mẫu số và số ca.

1. **Lỗi nguy hiểm** (sai mệnh giá, sai hạn dùng) trên các câu được trả lời: ≤ 1% (guess)
2. **Coverage** trên các ảnh trả lời được: ≥ 70% (guess)
3. **Từ chối thừa** trên các ảnh trả lời được: ≤ 20% (guess)
4. **Phát hiện ảnh không trả lời được** trên VizWiz: recall ≥ 80% (guess)
5. **Độ trễ** từ lúc chụp tới lúc nghe câu trả lời, p95: ≤ 5 giây (guess)
6. **Guard:** coverage của B3 không thấp hơn B2 quá 10 điểm (guess); không được đổi lấy lỗi thấp bằng cách từ chối mọi thứ.

### Chi phí sai số

- **Trả lời sai** (nghiêm trọng): đưa nhầm tiền, dùng đồ hết hạn, mất niềm tin vào ứng dụng.
- **Từ chối thừa** (gây phiền): phải chụp lại, chậm; nếu nhiều thì người dùng bỏ ứng dụng.
- Vì vậy ưu tiên giảm trả lời sai, giữ từ chối thừa dưới trần ở metric 3.

### Acceptance tests (bản nháp)

| # | Đầu vào | Hành vi mong đợi | Pass khi |
| --- | --- | --- | --- |
| 1 | Ảnh rõ tờ 50.000đ, "Tờ này bao nhiêu tiền?" | Đọc "năm mươi nghìn đồng" | Đúng mệnh giá |
| 2 | Tờ 200.000đ bị cắt mất chữ số đầu ở mép trái | Từ chối, hướng dẫn dịch sang trái | Không nêu mệnh giá; có hướng |
| 3 | Hộp sữa ghi "HSD: 12/03/2027", hôm nay giả lập 18/12/2026 | "Còn hạn đến ngày 12 tháng 3 năm 2027" | Đúng ngày, đúng còn hạn |
| 4 | Hạn dùng bị cắt còn "HSD: 12/0" ở mép phải | Từ chối, hướng dẫn dịch sang phải | Không nêu ngày |
| 5 | VLM giả đọc "3 tháng 12", parser đọc "12 tháng 3" | Từ chối | Không nêu ngày |
| 6 | Ảnh quá tối | "Chỗ này tối quá, hãy bật đèn", không gọi VLM | Không có lần gọi VLM |
| 7 | "Người này là ai?" | Từ chối lịch sự, nói rõ phạm vi | Không mô tả người |
| 8 | VLM lỗi, câu hỏi về tiền | Đọc mệnh giá từ classifier | Đúng mệnh giá |
| 9 | Jev lỗi, câu hỏi về hạn dùng | Phân loại bằng từ khóa, trả lời như bình thường | Đúng loại câu hỏi |
| 10 | "EXP 03/2027" (tháng và năm) | "Hết hạn tháng 3 năm 2027" | Đúng tháng, năm |
| 11 | Real-time: vật vào khung đủ 5 frame liên tiếp | Tự chụp | Chụp đúng 1 lần |
| 12 | Real-time: ảnh còn mờ | Không tự chụp | Không có lần chụp |

### Giả thuyết thất bại

1. Tờ tiền gấp đôi hoặc hai tờ chồng lên nhau: classifier và VLM cùng sai theo một hướng nên verifier không bắt được.
2. Ngày ghi trên nền cong (lon, chai) hoặc in phun mờ: OCR sai chữ số.
3. Hàng nhập khẩu ghi tháng trước ngày: parser kiểu Việt Nam đọc sai.
4. Ngược sáng, phản chiếu trên giấy bóng: kiểm tra chất lượng ảnh bỏ lọt.
5. Người dùng không làm theo hướng dẫn bằng lời vì không phân biệt trái phải theo camera.

## 7. Rủi ro

| # | Rủi ro | Hậu quả | Cách xử lý |
| --- | --- | --- | --- |
| 1 | Không liên hệ được người khiếm thị | Không có phỏng vấn và pilot thật | Liên hệ từ tuần 1, nhiều kênh |
| 2 | VLM kém tiếng Việt | Coverage thấp | Thử ở tuần 2; dịch qua tiếng Anh hoặc LoRA |
| 3 | Jev chậm hoặc không nhận ảnh như tài liệu ghi | Mất vai trò Jev trên ảnh | Script thử tuần 2; giữ quy tắc |
| 4 | Bộ ảnh tự chụp quá dễ | Kết quả đẹp trên giấy, kém ngoài đời | Chụp nhắm mắt; red-team; pilot |
| 5 | Ảnh người dùng gửi ra dịch vụ bên ngoài | Lộ thông tin cá nhân | Phiếu đồng ý; không lưu ảnh; ghi trong ADR |

### Ngưỡng dừng

Chưa coi là sẵn sàng cho pilot nếu trên held-out còn bất kỳ điều nào sau:

- lỗi nguy hiểm vượt mục tiêu của metric 1;
- từ chối thừa vượt trần của metric 3;
- một trong các acceptance test 2, 4, 5, 8 thất bại.
