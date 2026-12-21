# Phân tích và thiết kế: tài khoản cảnh báo VietinBank

## 1. Input / Output

Số tài khoản được chuẩn hóa bằng cách bỏ toàn bộ dấu cách và dấu gạch; sau đó phải gồm 9 đến 14 chữ số. Số tiền là chuỗi được đổi sang số nguyên, phải từ 10.000 trở lên.

| Chức năng / hàm | Dữ liệu nhập (kiểu) | Kết quả khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| `normalize_account(text)` | `text: str` | Trả chuỗi số tài khoản đã bỏ dấu cách, dấu gạch; ví dụ `" 1903 5566 7788 "` → `"190355667788"`, `"108-869-123-456"` → `"108869123456"` | Thiếu hơn 9 chữ số, nhiều hơn 14 chữ số, có chữ cái, rỗng hoặc chỉ có dấu: `ValueError("Số tài khoản phải gồm 9 đến 14 chữ số")` (Bẫy 1, 2) |
| `build_index(accounts)` | `accounts`: iterable các chuỗi số tài khoản | Trả `set` các số đã chuẩn hóa; dùng một lần và tra nhiều lần | Nếu một phần tử không hợp lệ, `normalize_account` ném `ValueError` như trên |
| `check_transfer(index, account_text, amount_text)` — Chức năng 1 | `index: set[str]`; `account_text: str`; `amount_text: str` | Nếu tài khoản thuộc danh sách cảnh báo: `CHẶN: tài khoản <số> nằm trong danh sách cảnh báo`. Nếu không: `Cho phép chuyển <tiền>đ tới <số>` (tiền có dấu chấm nghìn) | Số tài khoản sai: `ValueError("Số tài khoản phải gồm 9 đến 14 chữ số")`. Số tiền dưới 10.000, âm, thập phân, chữ, rỗng: `ValueError("Số tiền phải là số nguyên từ 10000 trở lên")` (Bẫy 2) |
| `add_to_blacklist(index, account_text)` — Chức năng 2 | `index: set[str]`; `account_text: str` | Thêm số đã chuẩn hóa vào `index`, trả về số đã chuẩn hóa. Giao diện in `Đã thêm <số>. Danh sách có <n> tài khoản.` | Số không hợp lệ: lỗi như `normalize_account`. Số đã có (kể cả viết khác kiểu): `ValueError("Tài khoản đã có trong danh sách cảnh báo")`, không ghi đè (Bẫy 1, 3) |
| `screen_batch(index, batch_text)` — Chức năng 3 | `index: set[str]`; `batch_text: str` gồm các số cách nhau dấu phẩy | Trả `(số bị chặn, tổng số, list số bị chặn theo thứ tự nhập)`. Giao diện in `Chặn <bị chặn>/<tổng>: <danh sách>`; nếu không có số nào bị chặn thì `Chặn 0/<tổng>: không có` | Một đoạn rỗng hoặc số sai định dạng: `ValueError("Số tài khoản phải gồm 9 đến 14 chữ số")`; không in kết quả dở dang (Bẫy 2) |
| `bench(sizes, queries=2000)` — Chức năng 4 | `sizes`: iterable các `int`; `queries: int` | Trả list các bộ `(n, ms_list, ms_set)`; dữ liệu và truy vấn được dựng trước khi tính giờ, chỉ đo các lần kiểm tra `in` bằng `timeit` | Không có lỗi dữ liệu; thời gian có thể dao động nhỏ ở cột set vì thời gian rất thấp (Bẫy 4) |
| Menu chính | Lựa chọn `str` từ bàn phím | `1` kiểm tra giao dịch, `2` thêm tài khoản, `3` kiểm tra lô, `4` đo, `5` thoát | Lựa chọn khác: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |
| Thoát — lựa chọn `5` | Lựa chọn `"5"` | In `Đã đóng công cụ kiểm tra. Tạm biệt!` và kết thúc | Không có |

Mọi lỗi nghiệp vụ được `main.py` bắt bằng `ValueError` và in `Lỗi: <thông báo>`. Các hàm trong `danh_sach_den.py` không gọi `input()`/`print()`.

## 2. Luồng chương trình

```text
index = build_index(make_blacklist())
lặp:
    in menu chính
    đọc lựa chọn 1-5
    nếu 1:
        đọc tài khoản nhận, số tiền
        gọi check_transfer(index, tài khoản, tiền)
        nếu lỗi: in "Lỗi: ..."
        nếu thành công: in dòng CHẶN hoặc Cho phép
    nếu 2:
        đọc tài khoản cảnh báo
        gọi add_to_blacklist(index, tài khoản)
        nếu lỗi: in "Lỗi: ..."
        nếu thành công: in "Đã thêm <số>. Danh sách có <n> tài khoản."
    nếu 3:
        đọc các tài khoản cách nhau dấu phẩy
        gọi screen_batch(index, chuỗi)
        nếu lỗi: in "Lỗi: ..."
        nếu thành công:
            nếu có số bị chặn: in "Chặn <bị chặn>/<tổng>: <danh sách>"
            nếu không: in "Chặn 0/<tổng>: không có"
    nếu 4:
        in tiêu đề "n | list (ms) | set (ms)"
        với mỗi bộ trong bench(SIZES): in n, ms_list, ms_set
    nếu 5:
        in "Đã đóng công cụ kiểm tra. Tạm biệt!"
        dừng
    nếu khác:
        in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
```

Luồng dữ liệu chính:

```text
make_blacklist() -> danh sách mẫu chưa chuẩn hóa
build_index() -> set các số tài khoản đã chuẩn hóa (tạo một lần)
check_transfer(): validate tài khoản/tiền -> kiểm tra `account in index`
add_to_blacklist(): validate -> kiểm tra trùng -> index.add(account)
screen_batch(): tách chuỗi theo dấu phẩy -> chuẩn hóa từng số -> kiểm tra `in index` -> thống kê
bench(): dựng list/set và query ngoài vùng đo -> timeit các lần `in`
```

## 3. Số đo trên máy của bạn

Máy đo: Windows 11, Python 3.14.5; một lần chạy chức năng 4 với `SIZES = (10000, 20000, 40000)`, mỗi cách tra `2000` số:

| n | list (ms) | set (ms) | Tỉ lệ khi n gấp đôi |
|---:|---:|---:|---|
| 10000 | 314.3 | 0.31 | — |
| 20000 | 636.0 | 0.31 | list ≈ 2,0 lần; set ≈ 1,0 lần |
| 40000 | 1428.1 | 0.34 | list ≈ 2,25 lần; set ≈ 1,1 lần |

Nhận xét: khi `n` gấp đôi, thời gian tra trên **list** tăng khoảng 2,0 lần rồi 2,25 lần, phù hợp với độ phức tạp tuyến tính `O(n)` cho mỗi lần `in` (tổng `O(qn)` cho `q` truy vấn). Thời gian trên **set** chỉ ở mức dưới một mili-giây, dao động nhẹ quanh 0,3 ms và gần như không tăng khi `n` tăng; đây là nhiễu đo do thời gian quá nhỏ, còn về bản chất set tra trung bình `O(1)`. Số liệu thực tế có thể dao động giữa các lần chạy và giữa các máy, nhưng xu hướng list tăng theo `n` còn set gần như đứng yên là rõ ràng.

## 4. Big-O của `in` trên list và set

- `x in list`: duyệt tuần tự các phần tử, trường hợp xấu nhất `O(n)` cho một lần tra, vì phải so sánh tới phần tử cuối hoặc hết list. Với `q` lần tra trên danh sách `n` số, tổng chi phí là `O(qn)` (xấu nhất).
- `x in set`: tra theo bảng băm, trung bình `O(1)` cho một lần (không phụ thuộc `n`), nên `q` lần tra tốn trung bình `O(q)`. Trường hợp xấu nhất lý thuyết do đụng độ băm là `O(n)`, nhưng thực tế với chuỗi số tài khoản và kích thước này gần như không xảy ra.
- Bộ nhớ: cả list và set đều lưu `n` tài khoản, tốn `O(n)`; set có thêm bảng băm và hệ số bộ nhớ lớn hơn một chút.
- `build_index` tốn `O(n)` trung bình và `O(n)` bộ nhớ; `check_transfer`/`add_to_blacklist` sau khi chuẩn hóa tốn trung bình `O(1)`; `screen_batch` với `k` số tốn trung bình `O(k)` trên set.

## 5. Kết luận gửi ban quản lý

Nên chuyển danh sách cảnh báo từ **list** sang **set**. Với 2.000 lần tra, list mất khoảng 314–1.428 ms khi danh sách tăng từ 10.000 lên 40.000 tài khoản và còn tiếp tục tăng tuyến tính; set chỉ mất khoảng 0,3 ms và gần như không đổi khi danh sách lớn lên. Khi danh sách lên hàng trăm nghìn và hệ thống tra hàng triệu lần mỗi ngày, set tiết kiệm thời gian rất lớn và phù hợp với yêu cầu tra gần như tức thì. Chi phí bộ nhớ tăng nhẹ do bảng băm là chấp nhận được so với lợi ích hiệu năng.

Kiểm tra: `python kiem_tra.py` đạt **5/5 mục**, gồm kiểm tra lô 100.000 tài khoản trên danh sách 200.000 tài khoản trong giới hạn 2 giây và kịch bản menu có cả dữ liệu sai.
