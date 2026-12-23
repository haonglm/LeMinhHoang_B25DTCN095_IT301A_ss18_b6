"""Hàng chờ pha chế của The Coffee House: xếp theo giờ đặt, phục vụ đơn sớm nhất, đo hai cách xếp."""
import random
import sys
import timeit


def make_orders():
    """Có sẵn. Dữ liệu mẫu: list đơn (mã, giờ đặt HH:MM, món) theo thứ tự máy nhận đơn."""
    return [("CH101", "08:05", "Cà phê sữa đá"), ("CH102", "08:07", "Trà đào"), ("CH104", "08:06", "Bạc xỉu"),
            ("CH103", "08:07", "Latte"), ("CH105", "08:10", "Cold brew")]


def check_time(text):
    """Giờ HH:MM từ 07:00 đến 22:00; trả chuỗi đã bỏ khoảng trắng."""
    if not isinstance(text, str):
        raise ValueError("Giờ đặt phải có dạng HH:MM từ 07:00 đến 22:00")
    cleaned = text.strip()
    parts = cleaned.split(":")
    if len(parts) != 2:
        raise ValueError("Giờ đặt phải có dạng HH:MM từ 07:00 đến 22:00")
    hour_str, minute_str = parts
    if len(hour_str) != 2 or len(minute_str) != 2 or not hour_str.isdigit() or not minute_str.isdigit():
        raise ValueError("Giờ đặt phải có dạng HH:MM từ 07:00 đến 22:00")
    hour = int(hour_str)
    minute = int(minute_str)
    if minute < 0 or minute > 59:
        raise ValueError("Giờ đặt phải có dạng HH:MM từ 07:00 đến 22:00")
    total_minutes = hour * 60 + minute
    if total_minutes < 7 * 60 or total_minutes > 22 * 60:
        raise ValueError("Giờ đặt phải có dạng HH:MM từ 07:00 đến 22:00")
    return cleaned


def _normalize_code(code):
    """Chuẩn hóa và kiểm tra mã đơn dạng CH + 3 chữ số."""
    if not isinstance(code, str):
        raise ValueError("Mã đơn phải có dạng CH và 3 chữ số")
    cleaned = code.strip().upper()
    if len(cleaned) != 5 or not cleaned.startswith("CH") or not cleaned[2:].isdigit():
        raise ValueError("Mã đơn phải có dạng CH và 3 chữ số")
    return cleaned


def add_order(orders, code, time_text, drink):
    """Nhận đơn mới vào cuối; mã CH + 3 chữ số, không trùng; trả mã."""
    norm_code = _normalize_code(code)
    for existing_code, _, _ in orders:
        if existing_code.upper() == norm_code:
            raise ValueError(f"Mã đơn đã có: {norm_code}")
    norm_time = check_time(time_text)
    if not isinstance(drink, str) or drink.strip() == "":
        raise ValueError("Tên món không được để trống")
    orders.append((norm_code, norm_time, drink.strip()))
    return norm_code


def _order_key(order):
    """Khóa sắp xếp: giờ đặt tăng dần, cùng giờ thì mã đơn tăng dần."""
    return (order[1], order[0])


def insertion_view(orders):
    """List MỚI theo giờ đặt tăng dần, cùng giờ theo mã; Insertion sort; không sửa orders."""
    copied = list(orders)
    for i in range(1, len(copied)):
        current = copied[i]
        current_key = _order_key(current)
        j = i - 1
        while j >= 0 and _order_key(copied[j]) > current_key:
            copied[j + 1] = copied[j]
            j -= 1
        copied[j + 1] = current
    return copied


def selection_view(orders):
    """Cùng kết quả với insertion_view nhưng bằng Selection sort (để đo so sánh)."""
    copied = list(orders)
    n = len(copied)
    for i in range(n - 1):
        min_idx = i
        min_key = _order_key(copied[min_idx])
        for j in range(i + 1, n):
            j_key = _order_key(copied[j])
            if j_key < min_key:
                min_idx = j
                min_key = j_key
        if min_idx != i:
            copied[i], copied[min_idx] = copied[min_idx], copied[i]
    return copied


def serve(orders):
    """Lấy ra đơn sớm nhất (theo insertion_view) khỏi hàng chờ; trả đơn đó."""
    if not orders:
        raise ValueError("Không có đơn chờ")
    ordered = insertion_view(orders)
    earliest = ordered[0]
    orders.remove(earliest)
    return earliest


def bench(size):
    """(size, ms Insertion, ms Selection, số byte của list chép) trên hàng chờ gần xếp xong: đã xếp rồi chen 5 đơn muộn ở đầu."""
    base = []
    for idx in range(size):
        hour = 7 + (idx // 60) % 15
        minute = idx % 60
        code = f"CH{idx % 1000:03d}"
        base.append((code, f"{hour:02d}:{minute:02d}", "Món mẫu"))
    sorted_base = insertion_view(base)
    # Chèn 5 đơn muộn ở đầu để tạo hàng chờ gần xếp xong chỉ với vài đơn lệch
    late_orders = [
        ("CH995", "22:00", "Đơn muộn 1"),
        ("CH996", "22:00", "Đơn muộn 2"),
        ("CH997", "22:00", "Đơn muộn 3"),
        ("CH998", "22:00", "Đơn muộn 4"),
        ("CH999", "22:00", "Đơn muộn 5"),
    ]
    nearly_sorted = late_orders + sorted_base

    start_ins = timeit.default_timer()
    ins_result = insertion_view(nearly_sorted)
    ms_ins = (timeit.default_timer() - start_ins) * 1000.0

    start_sel = timeit.default_timer()
    sel_result = selection_view(nearly_sorted)
    ms_sel = (timeit.default_timer() - start_sel) * 1000.0

    copy_bytes = sys.getsizeof(ins_result)
    return (size, ms_ins, ms_sel, copy_bytes)