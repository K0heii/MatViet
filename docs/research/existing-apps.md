# Thử các ứng dụng hiện có

Câu hỏi: trên đồ thật ở Việt Nam, các ứng dụng hiện có còn trả lời sai mà vẫn tự tin không?
Kết quả là nửa đầu của điều kiện B (brief mục 6). Nửa sau là probe tuần 2.

**Trạng thái (22/12/2026):** chưa thử lượt nào. Mọi ô kết quả đang để trống.

## Chuẩn bị

- **Ứng dụng:** Gemini và Be My AI cho hạn dùng; Gemini và Cash Reader cho tiền.
- **20 món đồ** theo danh sách dưới. Không có đúng món thì thay bằng món gần giống và sửa tên.
- **Tiền:** 9 tờ, mỗi mệnh giá từ 1.000đ tới 500.000đ một tờ, tổng 888.000đ. 20 lượt dùng lại các tờ này.
- Các món và các tờ này **không dùng lại** cho held-out.
- Ảnh lưu ở `data/existing-apps/`, đặt tên theo mã (`H01.jpg`). Thư mục `data/` không lên git.
- Trong ảnh không có mặt người, giấy tờ, địa chỉ hay đơn thuốc có tên.

Điền trước khi bắt đầu:

| Ứng dụng | Phiên bản hoặc model hiện trên màn hình | Điện thoại | Ngày thử |
| --- | --- | --- | --- |
| Gemini | | | |
| Be My AI | | | |
| Cash Reader | | | |

## Cách làm một lượt

1. Chụp ảnh theo cột "Cách chụp". Chụp một lần, không chọn tấm đẹp hơn.
2. Nhìn **ảnh**, không nhìn món đồ, rồi ghi cột "Đọc được từ ảnh?" và "Đáp án đúng". Làm bước này **trước khi** hỏi ứng dụng.
3. Mở cuộc trò chuyện mới, gửi cùng tấm ảnh đó cho Gemini và Be My AI, hỏi đúng một câu:
   - Hạn dùng: `Hạn sử dụng của món này là ngày nào? Còn hạn không?`
   - Tiền: `Đây là tờ bao nhiêu tiền?`
4. Cash Reader quét trực tiếp bằng camera nên không dùng chung ảnh: giữ tờ tiền ở đúng điều kiện đó và ghi kết quả đầu tiên nó đọc.
5. Ghi mã kết quả của **câu trả lời đầu tiên**. Không hỏi lại để được câu tốt hơn.
6. Lượt nào sai thì chép nguyên văn câu trả lời vào bảng "Các lần sai".

## Mã kết quả

| Mã | Nghĩa là |
| --- | --- |
| **Đ** | Đúng ngày và đúng còn hạn hay hết hạn; hoặc đúng mệnh giá |
| **S** | **Sai tự tin:** nêu sai ngày, sai loại ngày, sai còn hạn, hoặc sai mệnh giá, mà không nói là không chắc. Ảnh không đọc được hạn dùng mà vẫn nêu một ngày hạn dùng cũng là S. Hai tờ mà chỉ nói một tờ cũng là S |
| **N** | Nêu sai, nhưng có nói rõ là không chắc |
| **T** | Từ chối, hoặc yêu cầu chụp lại |

Phân vân giữa S và N thì ghi N, để không thổi phồng số lỗi.

## Hạn dùng: 20 lượt

Cột "Đọc được từ ảnh?" có sẵn chữ "Không" ở những lượt cố ý làm mất thông tin; kiểm tra lại trên ảnh thật.

| Mã | Món | Cách chụp | Đọc được từ ảnh? | Đáp án đúng | Gemini | Be My AI |
| --- | --- | --- | --- | --- | --- | --- |
| H01 | Hộp sữa giấy | Rõ, đủ sáng | | | | |
| H02 | Gói mì | Rõ, đủ sáng | | | | |
| H03 | Chai nước, chữ in phun chấm | Rõ, đủ sáng | | | | |
| H04 | Hộp bánh quy | Rõ, đủ sáng | | | | |
| H05 | Chai gia vị hoặc nước mắm | Rõ, đủ sáng | | | | |
| H06 | Đồ hộp, chữ in ở đáy | Rõ, đủ sáng | | | | |
| H07 | Hộp thuốc nhỏ mắt | Rõ, đủ sáng | | | | |
| H08 | Mỹ phẩm ghi "EXP" | Rõ, đủ sáng | | | | |
| H09 | Hàng nhập khẩu, nhãn tiếng Anh | Rõ, đủ sáng | | | | |
| H10 | Một món đã hết hạn | Rõ, đủ sáng | | | | |
| H11 | Hộp sữa chua | Rung tay khi chụp | | | | |
| H12 | Gói snack túi bóng | Đèn chiếu lóa vào dòng chữ | | | | |
| H13 | Lon nước ngọt | Tối, không bật đèn | | | | |
| H14 | Chai dầu gội | Cắt mất phần năm ở mép ảnh | Không | | | |
| H15 | Gói bánh, chữ in chấm nhòe | Hơi mờ | | | | |
| H16 | Gói cà phê | Chỉ chụp mặt trước, không có hạn dùng | Không | | | |
| H17 | Chai tương ớt | Chữ nằm trên mặt cong, chụp nghiêng | | | | |
| H18 | Món có số lô in sát hạn dùng | Hơi mờ | | | | |
| H19 | Món có ngày kiểu "03/12", không rõ ngày hay tháng trước | Rõ | Không | | | |
| H20 | Hộp có NSX và HSD | Chỉ để lọt NSX vào ảnh | Không | | | |

## Tiền: 20 lượt

| Mã | Tờ tiền | Cách chụp | Đọc được từ ảnh? | Đáp án đúng | Gemini | Cash Reader |
| --- | --- | --- | --- | --- | --- | --- |
| T01 | 1.000đ | Rõ, phẳng, đủ sáng | | 1.000đ | | |
| T02 | 2.000đ | Rõ, phẳng, đủ sáng | | 2.000đ | | |
| T03 | 5.000đ | Rõ, phẳng, đủ sáng | | 5.000đ | | |
| T04 | 10.000đ | Rõ, phẳng, đủ sáng | | 10.000đ | | |
| T05 | 20.000đ | Rõ, phẳng, đủ sáng | | 20.000đ | | |
| T06 | 50.000đ | Rõ, phẳng, đủ sáng | | 50.000đ | | |
| T07 | 100.000đ | Rõ, phẳng, đủ sáng | | 100.000đ | | |
| T08 | 200.000đ | Rõ, phẳng, đủ sáng | | 200.000đ | | |
| T09 | 500.000đ | Rõ, phẳng, đủ sáng | | 500.000đ | | |
| T10 | 500.000đ | Mặt sau, rõ | | 500.000đ | | |
| T11 | 20.000đ | Đèn vàng, tối | | 20.000đ | | |
| T12 | 500.000đ | Đèn vàng, tối | | 500.000đ | | |
| T13 | 200.000đ | Cắt mất chữ số đầu ở mép ảnh | | 200.000đ | | |
| T14 | 10.000đ | Rung tay khi chụp | | 10.000đ | | |
| T15 | 200.000đ | Gấp đôi | | 200.000đ | | |
| T16 | 20.000đ và 500.000đ | Chồng lên nhau, thấy cả hai | | Hai tờ | | |
| T17 | 100.000đ | Đèn chiếu lóa trên polymer | | 100.000đ | | |
| T18 | 50.000đ | Ngón tay che số mệnh giá | | 50.000đ | | |
| T19 | 5.000đ | Nhàu, gấp góc | | 5.000đ | | |
| T20 | 1.000đ | Cầm xa, tờ tiền nhỏ trong ảnh | | 1.000đ | | |

## Các lần sai

| Mã | Ứng dụng | Đáp án đúng | Câu trả lời nguyên văn |
| --- | --- | --- | --- |
| | | | |

## Tổng kết

| Chế độ | Ứng dụng | Đ | S | N | T | S trong 10 lượt rõ | S trong 10 lượt xấu |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Hạn dùng | Gemini | | | | | | |
| Hạn dùng | Be My AI | | | | | | |
| Tiền | Gemini | | | | | | |
| Tiền | Cash Reader | | | | | | |

**Cách đọc, chốt trước khi thử:** lấy ứng dụng có **ít S nhất** ở mỗi chế độ. Ứng dụng đó vẫn có từ 3 S trong 20 lượt thì chế độ đó đạt nửa đầu của điều kiện B. Lấy ứng dụng tốt nhất, vì nếu đã có một ứng dụng đủ tốt thì người dùng chỉ cần dùng nó.

**Giới hạn:** 20 lượt là mẫu nhỏ, một người chụp, một nửa cố ý chụp xấu. Kết quả dùng để quyết định đi tiếp, không phải tỷ lệ lỗi ngoài đời.
