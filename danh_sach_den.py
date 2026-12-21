"""Kiểm tra tài khoản nhận tiền với danh sách cảnh báo lừa đảo của VietinBank."""
import timeit


def make_blacklist():
    """Có sẵn. Danh sách tài khoản cảnh báo mẫu (có số viết kèm dấu cách, dấu gạch)."""
    return ["1903 5566 7788", "0071000123456", "108-869-123-456", "19035566778899", "123456789", "9704 1234 5678"]


def money(amount):
    """Có sẵn. Số tiền có dấu chấm ngăn cách hàng nghìn."""
    return f"{amount:,}".replace(",", ".")


def normalize_account(text):
    """Bỏ dấu cách, dấu gạch; hợp lệ khi gồm 9 đến 14 chữ số."""
    account = text.replace(" ", "").replace("-", "")
    if not (9 <= len(account) <= 14 and account.isdigit()):
        raise ValueError("Số tài khoản phải gồm 9 đến 14 chữ số")
    return account


def build_index(accounts):
    """Set các số tài khoản đã chuẩn hóa (tạo một lần, tra nhiều lần)."""
    return {normalize_account(account) for account in accounts}


def check_transfer(index, account_text, amount_text):
    """Dòng kết quả kiểm tra một giao dịch."""
    account = normalize_account(account_text)
    try:
        amount = int(amount_text)
    except (TypeError, ValueError):
        raise ValueError("Số tiền phải là số nguyên từ 10000 trở lên") from None
    if amount < 10000:
        raise ValueError("Số tiền phải là số nguyên từ 10000 trở lên")

    if account in index:       # set: trung bình O(1)
        return f"CHẶN: tài khoản {account} nằm trong danh sách cảnh báo"
    return f"Cho phép chuyển {money(amount)}đ tới {account}"


def add_to_blacklist(index, account_text):
    """Thêm tài khoản cảnh báo; trả số đã chuẩn hóa."""
    account = normalize_account(account_text)
    if account in index:
        raise ValueError("Tài khoản đã có trong danh sách cảnh báo")
    index.add(account)
    return account


def screen_batch(index, batch_text):
    """Kiểm tra một lô số tài khoản cách nhau dấu phẩy; trả (số bị chặn, tổng số, list số bị chặn theo thứ tự)."""
    cac_so = batch_text.split(",")
    so_bi_chan = 0
    ds_bi_chan = []
    for so in cac_so:
        account = normalize_account(so)
        if account in index:
            so_bi_chan += 1
            ds_bi_chan.append(account)
    return so_bi_chan, len(cac_so), ds_bi_chan


def bench(sizes, queries=2000):
    """Mỗi n: (n, ms tra queries lần bằng `in` trên list, ms tra bằng `in` trên set). Dữ liệu dựng ngoài phần tính giờ."""
    queries_accounts = [f"{900000000 + i:012d}" for i in range(queries)]
    ket_qua = []

    for n in sizes:
        # Dựng dữ liệu và danh sách truy vấn trước khi bấm giờ.
        ds_list = [f"{100000000 + i:012d}" for i in range(n)]
        ds_set = set(ds_list)

        ms_list = timeit.timeit(
            lambda: [account in ds_list for account in queries_accounts],
            number=1,
        ) * 1000
        ms_set = timeit.timeit(
            lambda: [account in ds_set for account in queries_accounts],
            number=1,
        ) * 1000
        ket_qua.append((n, round(ms_list, 3), round(ms_set, 3)))

    return ket_qua
