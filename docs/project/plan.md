# Kế hoạch 12 tuần

Ngày bắt đầu tuần 1 là thứ Hai 21/12/2026 (guess: chỉnh lại theo lịch của trường, gồm hạn nộp đề cương, giữa kỳ, nộp quyển và bảo vệ).
Tết Nguyên Đán 2027 rơi vào khoảng tuần 7 (guess: kiểm tra lịch), nên tuần đó tính là nửa tuần.

## Các mốc

| Mốc | Tuần | Hạn (guess) | Sản phẩm phải có |
| --- | --- | --- | --- |
| **G1 · Chốt đề** | 1-2 | CN 03/01/2027 | Brief, PRD, wireframe, phỏng vấn 5-8 người, script thử Jev và VLM trên 20 ảnh, repo và CI |
| **G2 · MVP** | 3-6 | CN 31/01/2027 | Chế độ chụp từng ảnh chạy end-to-end, Jev phân loại câu hỏi, OCR và parser ngày, classifier tiền, bộ dev khoảng 200 ảnh, B1 đo được, 5 test thủ công, sơ đồ kiến trúc |
| **G3 · Hoàn thiện** | 7-10 | CN 28/02/2027 | Vòng nhanh real-time và tự chụp, verifier và từ chối (B3), thí nghiệm Jev trên ảnh (PREREG), eval trên held-out và red-team, deploy, pilot 2 vòng |
| **Bảo vệ** | 11-12 | CN 14/03/2027 | Báo cáo, slide, video demo, README "What we submit" |

## Theo tuần

| Tuần | Ngày | Việc |
| --- | --- | --- |
| 1 | 21/12 - 27/12 | Tìm tài liệu liên quan (VizWiz, ứng dụng hiện có, công trình cho tiếng Việt); liên hệ hội người mù; viết brief và PRD |
| 2 | 28/12 - 03/01 | Phỏng vấn; script thử Jev và VLM trên 20 ảnh (độ trễ, tiếng Việt, câu hỏi `box`); chốt metric; wireframe |
| 3 | 04/01 - 10/01 | Chụp và gán nhãn bộ dev; API `/ask` với VLM thật và VLM giả; B1 |
| 4 | 11/01 - 17/01 | OCR và parser ngày kiểu VN; Jev phân loại câu hỏi và phương án từ khóa khi Jev lỗi |
| 5 | 18/01 - 24/01 | Fine-tune classifier tiền; kiểm tra chất lượng ảnh và quy tắc chạm mép |
| 6 | 25/01 - 31/01 | Web app chụp từng ảnh và TTS; 5 test thủ công; sơ đồ kiến trúc; đóng G2 |
| 7 | 01/02 - 07/02 | Verifier và từ chối (B3); khóa held-out; PREREG cho B1/B2/B3 và Jev ảnh |
| 8 | 08/02 - 14/02 | Vòng nhanh real-time và tự chụp; chạy eval chính |
| 9 | 15/02 - 21/02 | Deploy; pilot vòng 1; phân loại phản hồi và sửa |
| 10 | 22/02 - 28/02 | Pilot vòng 2; eval lần 2 và so sánh; báo cáo reliability, chi phí, độ trễ; đóng G3 |
| 11 | 01/03 - 07/03 | Viết báo cáo |
| 12 | 08/03 - 14/03 | Slide, video, tập phản biện |

## Phần được cắt trước khi trễ

1. Thí nghiệm Jev trên ảnh và câu hỏi `box`.
2. Classifier chất lượng ảnh học từ VizWiz (giữ quy tắc).
3. Vòng nhanh real-time (giữ chế độ chụp từng ảnh và hướng dẫn chụp lại).

Không được cắt: bộ held-out, verifier cho tiền và hạn dùng, thí nghiệm B1 so với B3.
