# Phân tích và thiết kế: hàng chờ pha chế

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| `1. Xem hàng chờ` | Không nhập thêm | In danh sách theo `(giờ đặt, mã đơn)` dạng `<stt>. <HH:MM> \| <mã> \| <món>` | Hàng trống -> `Không có đơn chờ`; không sửa `orders` |
| `2. Nhận đơn` | `str` (`code`, `time_text`, `drink`) | `Đã nhận <mã>` (chuẩn hóa `CH` + 3 chữ số) | Mã sai -> `Lỗi: Mã đơn phải có dạng CH và 3 chữ số`; mã trùng -> `Lỗi: Mã đơn đã có: <mã>`; giờ sai -> `Lỗi: Giờ đặt phải có dạng HH:MM từ 07:00 đến 22:00`; món trống -> `Lỗi: Tên món không được để trống` |
| `3. Pha xong đơn sớm nhất` | Không nhập thêm | `Mời nhận <mã>: <món> (đặt lúc <giờ>)` và xóa đơn đó khỏi `orders` | Hàng trống -> `Lỗi: Không có đơn chờ` |
| `4. Đo hai cách xếp` | Không nhập thêm (`1000`, `2000`, `4000`) | Bảng `n \| Insertion (ms) \| Selection (ms) \| bản chép (byte)` | Hai thuật toán chạy trên cùng bản chép gần xếp xong (`5` đơn muộn ở đầu) |
| `5. Thoát` | `str` (`"5"`) | `Còn <m> đơn chờ. Tạm biệt!` rồi thoát vòng lặp | Chọn sai menu -> `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

## 2. Luồng chương trình

1. Khởi tạo `orders = make_orders()` (5 đơn mẫu) và lặp menu chính `1..5` trong `main()`.
2. Với lựa chọn `1`: tạo bản xem đã sắp xếp bằng `insertion_view(orders)` (không sửa `orders`) rồi in từng dòng.
3. Với lựa chọn `2`: gọi `add_order(orders, code, time_text, drink)` trong khối `try/except ValueError` để kiểm tra mã, giờ `07:00..22:00`, tên món và nối vào cuối.
4. Với lựa chọn `3`: gọi `serve(orders)` để lấy và gỡ đơn sớm nhất theo khóa `(giờ đặt, mã đơn)`; nếu rỗng thì in `Lỗi: Không có đơn chờ`.
5. Với lựa chọn `4`: gọi `bench(size)` cho `1000, 2000, 4000` và in bảng thời gian + kích thước bản chép; với `5`: in số đơn còn lại và thoát.

## 3. Số phép so sánh trên hàng gần xếp

- **Insertion sort (`insertion_view`):** Tận dụng tính gần có thứ tự. Các đơn đã đúng vị trí chỉ so sánh khoảng `1` lần với phần tử liền trước; chỉ `k` đơn lệch (ví dụ `k = 5` đơn muộn ở đầu) phải dịch qua nhiều phần tử. Số phép so sánh xấp xỉ `O(n + k * n)` (khi `k` nhỏ, gần tuyến tính `O(n)`).
- **Selection sort (`selection_view`):** Không tận dụng được trạng thái gần xếp xong vì ở mỗi bước `i` vẫn phải quét toàn bộ phần còn lại để tìm phần tử nhỏ nhất. Số phép so sánh luôn là `n * (n - 1) / 2` (`O(n^2)`), nên trên hàng gần xếp xong số phép so sánh lớn hơn Insertion sort hàng trăm lần (ví dụ ở `n = 4000`, xấp xỉ `~8.000.000` so với `~14.000`).

## 4. Bảng số đo trên máy của bạn

| n | Insertion (ms) | Selection (ms) | bản chép (byte) |
|---|---|---|---|
|1000 | 2.3 | 103.7 | 8104|
|2000 | 3.3 | 393.8 | 16104|
|4000 | 6.2 | 1403.0 | 32104|

Phiên bản Python, máy đo: Python 3.14.6, Windows 11 Home Single Language 64-bit, AMD Ryzen 5 7235HS (Lenovo LOQ 83JC, 24GB RAM).

- Khi `n` gấp đôi, `Selection` tăng khoảng `3.80x` (`103.7 -> 393.8`) rồi `3.56x` (`393.8 -> 1403.0`), bám sát `O(n^2)`.
- `Insertion` tăng chậm hơn nhiều (`2.3 -> 3.3 -> 6.2 ms`), nhanh hơn `Selection` khoảng `226.3x` ở `n = 4000` vì chỉ có vài đơn lệch cần chèn lại.

## 5. Bộ nhớ phụ

- `insertion_view` và `selection_view` tạo một bản chép `list` mới (`copied = list(orders)`), nên bộ nhớ phụ của bản chép tăng tuyến tính `O(n)` theo `n` (cách nhau `8000` byte khi `n` tăng từ `1000` lên `2000`, và `16000` byte khi tăng từ `2000` lên `4000` trên hệ 64-bit).
- Nên **sắp xếp tại chỗ** khi danh sách rất lớn, bộ nhớ hạn chế, hoặc không cần giữ nguyên bản gốc; nên **xếp trên bản chép** khi cần bảo toàn thứ tự nhận đơn gốc của `orders` (như khi xem hàng chờ hoặc đối chiếu hai thuật toán).