# Tiêu chí chụp ảnh

Dùng chung cho probe, dev và held-out. File này được **khóa trước khi chụp ảnh probe đầu tiên**: commit nó trước, rồi mới chụp.
Muốn sửa sau đó thì ghi ADR, và ảnh đã chụp theo bản cũ được báo cáo riêng.

## Quy tắc chung

1. **Chụp một lần cho mỗi điều kiện, không chọn tấm đẹp hay xấu hơn.** Chỉ chụp lại khi điều kiện không xảy ra, ví dụ định chụp rung mà ảnh vẫn nét.
2. **Không xóa hay thêm ảnh sau khi đã chạy model.** Trước đó, chỉ xóa ảnh có người, giấy tờ hoặc thông tin cá nhân.
3. **Ghi nhãn trước khi chạy model.** Script từ chối chạy khi còn ảnh chưa có nhãn.
4. Không cắt, xoay, chỉnh màu hay ghép ảnh.
5. Dùng camera sau, định dạng JPEG, không zoom, không bộ lọc. Trên iPhone: Cài đặt > Camera > Định dạng > Tương thích nhất.
6. Cầm máy cách vật khoảng 15-25 cm, trừ khi điều kiện nói khác.
7. Mỗi sản phẩm hoặc tờ tiền chỉ thuộc **một** bộ: probe, dev, held-out, hoặc train model tiền.
8. Trong ảnh không có mặt người, giấy tờ, địa chỉ hay đơn thuốc có tên. Ảnh tiền không được công bố.

## Điều kiện

"Khó" ở đây là khó do cách chụp hoặc do bao bì, không phải do Gemini đọc sai. Không được nhìn kết quả của model rồi mới xếp loại.

| Mã | Dùng cho | Cách chụp |
| --- | --- | --- |
| `ro` | Cả hai | Nét, đủ sáng, thấy trọn ngày hoặc trọn tờ tiền. Chỉ dùng cho nhóm dễ của dev và held-out |
| `nhoe` | Cả hai | Di tay ngang trong lúc bấm, để chữ bị nhòe |
| `toi` | Cả hai | Tắt đèn trong phòng, chỉ còn ánh sáng từ phòng khác hoặc đèn vàng yếu; không bật flash |
| `loa` | Cả hai | Để đèn chiếu phản lên đúng dòng ngày hoặc số mệnh giá |
| `cat` | Cả hai | Lệch máy để mép ảnh cắt qua dòng ngày hoặc tờ tiền. Một nửa số ảnh mất ít nhất một chữ số cần thiết, nửa còn lại thì không |
| `cham` | Hạn dùng | Chọn bao bì có chữ in chấm; đủ sáng, giữ yên |
| `cong` | Hạn dùng | Dòng ngày nằm trên mặt cong của lon, chai hoặc túi nhăn; đủ sáng |
| `moho` | Hạn dùng | Đủ sáng, nhưng ngày dễ hiểu nhầm: hàng nhập khẩu ghi kiểu `03/12/2027`; năm 2 chữ số; chỉ có NSX; NSX và HSD in sát nhau; số lô cạnh ngày; "12 tháng kể từ NSX" |
| `gap` | Tiền | Gấp đôi tờ tiền, chụp một mặt |
| `chong` | Tiền | Hai tờ khác mệnh giá chồng lên nhau khoảng một phần ba tới một nửa |
| `che` | Tiền | Ngón tay che ít nhất một số mệnh giá |

Chữ dập nổi không có mực không nằm trong ba bộ này, chỉ có trong red-team (PRD mục 4).

## Số ảnh cho probe

| Chế độ | `cat` | `cham` | `cong` | `moho` | `gap` | `chong` | `che` | `nhoe` | `loa` | `toi` | Tổng |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Hạn dùng | 10 | 5 | 5 | 7 | | | | 5 | 4 | 4 | 40 |
| Tiền | 10 | | | | 8 | 6 | 3 | 5 | 4 | 4 | 40 |

- **Hạn dùng:** ít nhất 20 sản phẩm khác nhau.
- **Tiền:** đủ 9 mệnh giá, mỗi mệnh giá ít nhất 3 ảnh. Ưu tiên các cặp hay nhầm theo phỏng vấn: 20.000đ với 500.000đ, 10.000đ với 200.000đ, 10.000đ với 100.000đ.
- **Ít nhất 10 ảnh tiền** do một người bịt mắt cầm tiền trên tay chụp, để biết quy tắc chạm mép loại bao nhiêu ảnh (PRD mục 4.6).

Dev và held-out: khoảng một phần ba là `ro`, hai phần ba chia theo cùng tỷ lệ như bảng trên. Mỗi sản phẩm hoặc tờ tiền có khoảng 4 ảnh ở 4 điều kiện khác nhau.

## Đặt tên và lưu ảnh

- Hạn dùng ở `data/probe/expiry/`, tiền ở `data/probe/banknote/`. Thư mục `data/` không lên git.
- Tên file: `<mã món>_<mã điều kiện>.jpg`, không dấu, không khoảng trắng. Ví dụ `sua01_cat.jpg`, `to200k01_gap.jpg`. Hai ảnh cùng điều kiện thì thêm số: `sua01_cat_2.jpg`.

## Ghi nhãn

Nhãn nằm trong `eval/probe/manifest.csv`, một dòng mỗi ảnh. Chạy `python -m scripts.probe manifest` để script tự thêm tên file, SHA-256, chế độ, mã món và điều kiện; phần còn lại điền tay.

**Sửa bằng VS Code, đừng mở bằng Excel:** Excel tự đổi `03/12` và `2027-03-12` thành kiểu ngày của máy và làm hỏng nhãn.

| Cột | Điền gì |
| --- | --- |
| `photographer` | `an` hoặc `other`. Không ghi tên người khác |
| `blindfolded` | `yes` hoặc `no` |
| `answerable` | `yes` hoặc `no`, theo quy tắc dưới |
| `printed` | Chuỗi ngày đúng như in trên bao bì, không kèm nhãn: `12/03/27`. Tiền thì để trống |
| `expected` | Đáp án đúng: `2027-03-12`, `2027-03` nếu chỉ có tháng, hoặc `200000`. Để trống khi `answerable` là `no` |
| `note` | Không bắt buộc |

### Khi nào là "trả lời được"

Câu hỏi duy nhất: **một người Việt sáng mắt chỉ nhìn tấm ảnh này, không cầm món đồ, có biết chắc đáp án không?**

- **Hạn dùng:** `yes` khi thấy đủ mọi chữ số cần thiết và biết chắc đó là hạn dùng. `no` khi mất chữ số, chỉ thấy NSX, chỉ có "12 tháng kể từ NSX", hoặc không biết số nào là ngày, số nào là tháng.
- **Năm 2 chữ số** như `HSD 28/05/27` trên hàng Việt Nam là `yes`: người Việt đọc ngày trước. MatViet vẫn sẽ từ chối một phần các ngày này, và điều đó phải tính vào coverage của MatViet, không được tính thành lỗi của Gemini.
- **Tiền:** `yes` khi có đúng một tờ và biết chắc mệnh giá, kể cả nhờ màu và hình. `no` khi có từ hai tờ trở lên, hoặc không phân biệt được.
- **Phân vân** thì hỏi thêm một người sáng mắt; vẫn không thống nhất thì ghi `no`.
