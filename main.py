"""Chương trình menu dòng lệnh kiểm tra tài khoản cảnh báo VietinBank. Chạy: python main.py"""
from danh_sach_den import make_blacklist, build_index, check_transfer, add_to_blacklist, screen_batch, bench

SIZES = (10000, 20000, 40000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== VIETINBANK - CẢNH BÁO TÀI KHOẢN =====")
    print("1. Kiểm tra giao dịch")
    print("2. Thêm tài khoản cảnh báo")
    print("3. Kiểm tra một lô tài khoản")
    print("4. Đo tra cứu list và set")
    print("5. Thoát")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    index = build_index(make_blacklist())

    while True:
        show_menu()
        lua_chon = input("Chọn chức năng (1-5): ").strip()

        if lua_chon == "1":
            tai_khoan = input("Tài khoản nhận: ")
            so_tien = input("Số tiền: ")
            try:
                print(check_transfer(index, tai_khoan, so_tien))
            except ValueError as loi:
                print(f"Lỗi: {loi}")

        elif lua_chon == "2":
            tai_khoan = input("Tài khoản cảnh báo: ")
            try:
                so_da_chuan_hoa = add_to_blacklist(index, tai_khoan)
            except ValueError as loi:
                print(f"Lỗi: {loi}")
            else:
                print(f"Đã thêm {so_da_chuan_hoa}. Danh sách có {len(index)} tài khoản.")

        elif lua_chon == "3":
            cac_tai_khoan = input("Các tài khoản (cách nhau dấu phẩy): ")
            try:
                so_bi_chan, tong_so, ds_bi_chan = screen_batch(index, cac_tai_khoan)
            except ValueError as loi:
                print(f"Lỗi: {loi}")
            else:
                if ds_bi_chan:
                    print(f"Chặn {so_bi_chan}/{tong_so}: {', '.join(ds_bi_chan)}")
                else:
                    print(f"Chặn 0/{tong_so}: không có")

        elif lua_chon == "4":
            print("n | list (ms) | set (ms)")
            for n, ms_list, ms_set in bench(SIZES):
                print(f"{n} | {ms_list:.1f} | {ms_set:.2f}")

        elif lua_chon == "5":
            print("Đã đóng công cụ kiểm tra. Tạm biệt!")
            break

        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()
