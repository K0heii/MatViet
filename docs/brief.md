# Brief - MatViet

Bản nháp ngày 18/12/2026. Mọi điểm đánh dấu (guess) chờ phỏng vấn xác nhận.

## Vấn đề

Người khiếm thị cần biết mệnh giá tờ tiền, hạn sử dụng và tên sản phẩm trong sinh hoạt hằng ngày, và thường phải nhờ người sáng mắt (guess).
Các ứng dụng hiện có dùng mô hình thị giác-ngôn ngữ (VLM) trả lời rất tự tin kể cả khi ảnh mờ hoặc chụp lệch.
Người sáng mắt thấy câu trả lời sai thì tự biết; người khiếm thị thì không kiểm tra lại được.

## Người dùng

Người khiếm thị và người thị lực kém dùng điện thoại thông minh có trình đọc màn hình (guess: tỷ lệ Android và iPhone chờ phỏng vấn).

## Giải pháp

MatViet đọc ba loại thông tin bằng tiếng Việt: mệnh giá tiền, hạn sử dụng và nhãn sản phẩm.
VLM chỉ đề xuất. Câu trả lời về tiền và hạn dùng chỉ được đọc ra khi một module chuyên biệt (classifier tiền, OCR và parser ngày kiểu Việt Nam) đồng ý.
Khi ảnh mờ hoặc vùng cần đọc bị cắt, MatViet nói "tôi không chắc" và hướng dẫn chụp lại ("dịch sang phải", "đưa lại gần").

## Điểm mới

1. Trả lời có chọn lọc: kiểm chứng chéo VLM với module chuyên biệt và hướng dẫn chụp lại, đo bằng đường cong risk-coverage.
2. Bản địa hóa tiếng Việt có đo đạc: khoảng cách giữa hỏi bằng tiếng Anh và tiếng Việt, lỗi đọc ngày theo kiểu tháng trước ngày.
3. Bộ ảnh kiểm thử tiếng Việt khoảng 300 ảnh.

## Đo thành công bằng gì

Tỷ lệ lỗi nguy hiểm trên các câu được trả lời, tỷ lệ câu được trả lời, tỷ lệ từ chối thừa, số lần phải chụp lại, độ trễ. Mục tiêu cụ thể ở `docs/prd.md` mục 6.
