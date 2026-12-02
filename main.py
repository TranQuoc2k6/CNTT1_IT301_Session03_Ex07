"""Chương trình menu dòng lệnh đối soát VNPAY. Chạy: python main.py"""
from doi_soat import make_books, money, add_tx, summary, reconcile_v1, reconcile_v2, benchmark

SIZES = (1000, 2000, 4000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== VNPAY - ĐỐI SOÁT CUỐI NGÀY =====")
    print("1. Xem tóm tắt hai sổ")
    print("2. Thêm giao dịch")
    print("3. Đối soát")
    print("4. Đo so sánh hai giải pháp")
    print("5. Thoát")


def print_result(result):
    """In ba nhóm kết quả đối soát; nhóm rỗng in "(không có)"."""
    only_system, only_bank, diff_amount = result
    sys_text = ", ".join(only_system) if only_system else "(không có)"
    bank_text = ", ".join(only_bank) if only_bank else "(không có)"
    if diff_amount:
        diff_text = "; ".join(
            f"{code} hệ thống {money(sys_amt)}, ngân hàng {money(bank_amt)}"
            for code, sys_amt, bank_amt in diff_amount
        )
    else:
        diff_text = "(không có)"

    print(f"Chỉ có ở hệ thống: {sys_text}")
    print(f"Chỉ có ở ngân hàng: {bank_text}")
    print(f"Lệch số tiền: {diff_text}")


def add_menu(system, bank):
    """Chức năng 2, menu phụ: 1 sổ hệ thống, 2 sao kê ngân hàng; hỏi mã và số tiền."""
    print("1. Sổ hệ thống  2. Sao kê ngân hàng")
    choice = input("Chọn sổ: ").strip()
    if choice == "1":
        book = system
    elif choice == "2":
        book = bank
    else:
        print("Lựa chọn không hợp lệ.")
        return

    code_text = input("Mã giao dịch: ")
    amount_text = input("Số tiền: ")
    try:
        tx = add_tx(book, code_text, amount_text)
        print(f"Đã thêm {tx[0]} {money(tx[1])}. Sổ có {len(book)} giao dịch.")
    except ValueError as error:
        print(f"Lỗi: {error}")


def reconcile_menu(system, bank):
    """Chức năng 3, menu phụ: chọn giải pháp 1 hoặc 2 rồi in kết quả."""
    print("1. Giải pháp 1  2. Giải pháp 2")
    choice = input("Chọn giải pháp: ").strip()
    if choice == "1":
        print_result(reconcile_v1(system, bank))
    elif choice == "2":
        print_result(reconcile_v2(system, bank))
    else:
        print("Lựa chọn không hợp lệ.")


def benchmark_menu():
    """Chức năng 4: in bảng thời gian hai giải pháp với n = 1.000, 2.000, 4.000."""
    rows = benchmark(SIZES)
    print("n | giải pháp 1 (ms) | giải pháp 2 (ms)")
    prev_v1, prev_v2 = None, None
    for n, ms_v1, ms_v2 in rows:
        if prev_v1 is None:
            print(f"{n} | {ms_v1:.1f} | {ms_v2:.1f}")
        else:
            ratio_v1 = ms_v1 / prev_v1 if prev_v1 > 0 else 0
            ratio_v2 = ms_v2 / prev_v2 if prev_v2 > 0 else 0
            print(f"{n} | {ms_v1:.1f} (x{ratio_v1:.1f}) | {ms_v2:.1f} (x{ratio_v2:.1f})")
        prev_v1, prev_v2 = ms_v1, ms_v2


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lựa chọn sai in thông báo và hỏi lại."""
    system, bank = make_books()
    while True:
        show_menu()
        choice = input("Chọn chức năng (1-5): ").strip()
        if choice == "1":
            sys_count, sys_total = summary(system)
            bank_count, bank_total = summary(bank)
            print(f"Hệ thống: {sys_count} giao dịch, tổng {money(sys_total)}")
            print(f"Ngân hàng: {bank_count} giao dịch, tổng {money(bank_total)}")
        elif choice == "2":
            add_menu(system, bank)
        elif choice == "3":
            reconcile_menu(system, bank)
        elif choice == "4":
            benchmark_menu()
        elif choice == "5":
            print("Đã lưu biên bản đối soát. Tạm biệt!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()