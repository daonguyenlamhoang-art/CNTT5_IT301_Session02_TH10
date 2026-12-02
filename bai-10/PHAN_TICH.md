# Phân tích và thiết kế: bảng xếp hạng Liên Quân

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem top k | Chọn "1" (str), nhập k (str) | Danh sách top k dạng `<hạng>. <tên> - <điểm> điểm` | Bẫy 1 (bằng điểm): ai đăng ký trước xếp trước. Bẫy 2 (k > số người): in hết tất cả; danh sách rỗng in `(chưa có người chơi)`. Bẫy 5 (k <= 0 hoặc không phải số nguyên): `Lỗi: Số người phải là số nguyên dương` |
| 2. Cập nhật điểm sau trận | Chọn "2" (str), tên người chơi (str), điểm trận +/- (str) | Cộng/trừ điểm (không phân biệt hoa thường tên), in `<tên> có <điểm> điểm, hạng <h>/<n>.` | Bẫy 4 (trừ quá điểm hiện có): điểm về 0. Bẫy 5: không thấy tên -> `Lỗi: Không có người chơi <tên>`; điểm ngoài -100..100 hoặc không phải số nguyên -> `Lỗi: Điểm trận phải là số nguyên từ -100 đến 100` (bảng giữ nguyên) |
| 3. Tra cứu hạng | Chọn "3" (str), tên người chơi (str) | `Hạng của <tên>: <h>/<n> (<điểm> điểm).` | Bẫy 1 (bằng điểm): tính đúng thứ tự đăng ký. Bẫy 3: không sắp xếp lại, không đổi danh sách gốc. Bẫy 5 (tên không có): `Không có người chơi <tên>` |
| 4. Đo so sánh bản cũ và bản mới | Chọn "4" (str) | Bảng thời gian tra hạng (ms) và tỉ lệ tăng với n = 500, 1000, 2000 | Không ảnh hưởng danh sách người chơi hiện tại |
| 5. Thoát / Menu chính | Lựa chọn "1".."5" (str) | Chọn "5": in `Đã khóa bảng xếp hạng. GG!` và dừng chương trình | Bẫy 5 (nhập ngoài 1-5): `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` và hỏi lại |

Luồng chương trình (`main.py`):
1. Khởi tạo danh sách người chơi mẫu: `players = make_players()`.
2. Lặp vô hạn:
   - In menu chính bằng `show_menu()`, đọc lựa chọn `choice`.
   - `choice == "1"`: gọi `top_menu(players)` để kiểm tra `k` nguyên dương và in top `k` bằng `top_fast`.
   - `choice == "2"`: gọi `match_menu(players)` để nhập tên, điểm trận, gọi `apply_match`, bắt `ValueError` in `Lỗi: ...` nếu sai, đúng thì tính hạng bằng `rank_fast` và in điểm mới, hạng mới.
   - `choice == "3"`: nhập tên, tìm bằng `find_player`; nếu không thấy thì báo `Không có người chơi <tên>`, thấy thì gọi `rank_fast` và in hạng.
   - `choice == "4"`: gọi `benchmark_menu()` chạy `benchmark((500, 1000, 2000))` và in bảng kèm hệ số tăng.
   - `choice == "5"`: in `Đã khóa bảng xếp hạng. GG!` và `break`.
   - Lựa chọn khác: in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`.

## 2. Phân tích bản cũ

| Hàm | Việc làm | Số bước theo n | Big-O |
|---|---|---|---|
| top_slow | Sao chép sang `pool`, lặp tối đa k lần: mỗi lần duyệt hết `pool` còn lại tìm người điểm cao nhất rồi `pop(best)` đưa vào `result` | n + (n - 1) + ... + (n - k + 1) = k*(2n - k + 1)/2 (khi k = n là n*(n + 1)/2) | O(n * k), xấu nhất O(n^2) |
| rank_slow | Gọi `top_slow(players, len(players))` để sắp xếp cả n người, sau đó duyệt tuyến tính tìm tên `name` | n*(n + 1)/2 + tối đa n bước tìm tên | O(n^2) |

Vì sao tra hạng một người lại tốn như dựng cả bảng:
Vì trong `rank_slow`, dòng đầu tiên đã gọi thẳng `top_slow(players, len(players))` với `k = n`. Dù chỉ muốn biết hạng của đúng 1 người, hàm vẫn phải sắp xếp chọn toàn bộ n người chơi (tốn khoảng n^2 / 2 bước) rồi mới dò tìm vị trí của người đó.

## 3. Thiết kế bản mới; bằng điểm

- Hàm `top_fast(players, k)`:
  - Nếu `k <= 0` trả về `[]`.
  - Dùng `sorted(players, key=lambda p: p[1], reverse=True)[:k]`. Vì `sorted` tạo danh sách mới nên không làm đổi danh sách đăng ký gốc `players`.
  - Xử lý bằng điểm: thuật toán sắp xếp của Python (Timsort) có tính ổn định. Khi nhiều người có cùng điểm `p[1]`, Timsort giữ nguyên thứ tự ban đầu của họ trong `players` (kể cả khi `reverse=True`), nên ai đăng ký trước vẫn đứng trước.

- Hàm `rank_fast(players, name)`:
  - Không sắp xếp và không gọi bản cũ.
  - Lượt 1: duyệt `players` để tìm vị trí đăng ký (`target_index`) và điểm (`target_score`) của người có tên khớp (bỏ khoảng trắng, không phân biệt hoa thường). Không tìm thấy thì trả về `None`.
  - Lượt 2: đặt `rank = 1`, duyệt lại `players` một lượt. Nếu gặp người chơi `i` có `player[1] > target_score` hoặc (`player[1] == target_score` và `i < target_index`) thì tăng `rank` thêm 1.
  - Xử lý bằng điểm: một người chỉ đứng trên người cần tra khi điểm cao hơn hẳn, hoặc bằng điểm nhưng có chỉ số đăng ký nhỏ hơn (`i < target_index`). Nhờ vậy kết quả khớp hoàn toàn với quy tắc bằng điểm của bản cũ mà không cần sắp xếp.

## 4. Big-O và số đo

So sánh Big-O hai bản:
- Bản cũ: `top_slow` tốn `O(n * k)` (xấu nhất `O(n^2)`), `rank_slow` tốn `O(n^2)`, bộ nhớ phụ `O(n)`.
- Bản mới: `top_fast` tốn `O(n log n)` (bộ nhớ phụ `O(n)`), `rank_fast` tốn `O(n)` (bộ nhớ phụ `O(1)`).

Phiên bản Python, máy đo: Python 3.13.9, Windows 10.

| n | Bản cũ (ms) | Bản mới (ms) |
|---|---|---|
| 500 | 6.6 | 0.09 |
| 1.000 | 39.4 (x6.0) | 0.18 (x1.9) |
| 2.000 | 141.6 (x3.6) | 0.35 (x2.0) |

Khi n tăng gấp đôi, thời gian của bản mới (`rank_fast`) chỉ tăng khoảng x2 đúng với `O(n)`, còn bản cũ (`rank_slow`) tăng khoảng x4 (đến x6) đúng với `O(n^2)`. Với 200.000 người chơi, bản mới chạy cả `top_fast` và `rank_fast` dưới 2 giây.

## Nghiên cứu mở rộng

Kết quả chạy `python nghien_cuu.py` (Python 3.13.9, Windows 10):

| Dữ liệu 200.000 số | Thời gian sorted (ms) |
|---|---|
| Ngẫu nhiên | 45.57 |
| Đã xếp | 3.36 |
| Xếp ngược | 2.86 |
| Đã xếp, đảo 1% | 5.79 |

Tính ổn định và Timsort:
- Tính ổn định (stability) nghĩa là khi hai phần tử có giá trị khóa bằng nhau, thuật toán sắp xếp sẽ giữ nguyên thứ tự tương đối trước-sau của chúng như trong danh sách ban đầu.
- Vì sao `top_fast` cần tính ổn định: bảng xếp hạng chỉ sắp theo điểm (`p[1]`), nhưng khi bằng điểm phải giữ đúng thứ tự ai đăng ký trước xếp trước. Nhờ Timsort ổn định nên gọi `sorted(players, key=lambda p: p[1], reverse=True)` là tự động giữ đúng thứ tự đăng ký khi bằng điểm (ví dụ trong `nghien_cuu.py`: `[['An', 2000], ['Bình', 2500], ['Chi', 2000], ['Dũng', 2500], ['Em', 2000]]` sau khi xếp ra `Bình` vẫn trước `Dũng`, và `An`, `Chi`, `Em` vẫn đúng thứ tự ban đầu).
- Vì sao Timsort chạy rất nhanh trên dữ liệu gần như đã xếp: Timsort kết hợp Merge Sort và Insertion Sort. Khi chạy, nó quét mảng để tìm sẵn các đoạn con đã có thứ tự (gọi là "run", tăng dần hoặc giảm dần rồi đảo ngược lại). Trên dữ liệu đã xếp hoặc xếp ngược, cả mảng chỉ có 1 run nên chỉ mất O(n) (3.36 ms và 2.86 ms, nhanh hơn hơn 13 lần so với ngẫu nhiên 45.57 ms). Trên dữ liệu đã xếp nhưng đảo 1% vị trí, mảng vẫn còn rất nhiều run dài sẵn nên ít phải trộn, chỉ tốn 5.79 ms (nhanh hơn gần 8 lần so với ngẫu nhiên).

Nguồn đã đọc:

1. Tài liệu chính thức Python - Sorting Techniques (Sorting HOW TO): https://docs.python.org/3/howto/sorting.html
2. Tài liệu mô tả thuật toán Timsort của Tim Peters trong CPython (listsort.txt): https://github.com/python/cpython/blob/main/Objects/listsort.txt
