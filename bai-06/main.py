"""Chương trình menu dòng lệnh hàng chờ pha chế The Coffee House. Chạy: python main.py"""
from hang_cho_pha import make_orders, add_order, insertion_view, serve, bench


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== THE COFFEE HOUSE - HÀNG CHỜ PHA CHẾ =====")
    print("1. Xem hàng chờ")
    print("2. Nhận đơn")
    print("3. Pha xong đơn sớm nhất")
    print("4. Đo hai cách xếp")
    print("5. Thoát")


def _xem_hang_cho(orders):
    ordered = insertion_view(orders)
    if not ordered:
        print("Không có đơn chờ")
        return
    for idx, (code, order_time, drink) in enumerate(ordered, start=1):
        print(f"{idx}. {order_time} | {code} | {drink}")


def _nhan_don(orders):
    code = input("Mã đơn: ")
    order_time = input("Giờ đặt (HH:MM): ")
    drink = input("Món: ")
    try:
        saved_code = add_order(orders, code, order_time, drink)
        print(f"Đã nhận {saved_code}")
    except ValueError as err:
        print(f"Lỗi: {err}")


def _pha_xong_don_som_nhat(orders):
    try:
        code, order_time, drink = serve(orders)
        print(f"Mời nhận {code}: {drink} (đặt lúc {order_time})")
    except ValueError as err:
        print(f"Lỗi: {err}")


def _do_hai_cach_xep():
    print("n | Insertion (ms) | Selection (ms) | bản chép (byte)")
    for size in (1000, 2000, 4000):
        n, ms_ins, ms_sel, copy_bytes = bench(size)
        print(f"{n} | {ms_ins:.1f} | {ms_sel:.1f} | {copy_bytes}")


def main():
    """Vòng lặp menu; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    orders = make_orders()
    while True:
        show_menu()
        choice = input("Chọn chức năng (1-5): ").strip()
        if choice == "1":
            _xem_hang_cho(orders)
        elif choice == "2":
            _nhan_don(orders)
        elif choice == "3":
            _pha_xong_don_som_nhat(orders)
        elif choice == "4":
            _do_hai_cach_xep()
        elif choice == "5":
            print(f"Còn {len(orders)} đơn chờ. Tạm biệt!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()