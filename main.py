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
    """In ba nhóm kết quả đối soát; nhóm rỗng in '(không có)'."""
    only_system, only_bank, amount_diff = result
    print("Chỉ có ở hệ thống: " + (", ".join(only_system) if only_system else "(không có)"))
    print("Chỉ có ở ngân hàng: " + (", ".join(only_bank) if only_bank else "(không có)"))
    if amount_diff:
        for code, system_amount, bank_amount in amount_diff:
            print(f"Lệch số tiền: {code} hệ thống {money(system_amount)}, ngân hàng {money(bank_amount)}")
    else:
        print("Lệch số tiền: (không có)")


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
    code_text = input("Nhập mã giao dịch: ")
    amount_text = input("Nhập số tiền: ")
    try:
        transaction = add_tx(book, code_text, amount_text)
        print(f"Đã thêm {transaction[0]} {money(transaction[1])}. Sổ có {len(book)} giao dịch.")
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
    previous_v1 = None
    previous_v2 = None
    for n, time_v1, time_v2 in rows:
        line = f"{n} | {time_v1:.1f}"
        if previous_v1 is not None:
            line += f" (x{time_v1 / previous_v1:.1f})"
        line += f" | {time_v2:.1f}"
        if previous_v2 is not None:
            line += f" (x{time_v2 / previous_v2:.1f})"
        print(line)
        previous_v1 = time_v1
        previous_v2 = time_v2


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lựa chọn sai in thông báo và hỏi lại."""
    system, bank = make_books()
    while True:
        show_menu()
        choice = input("Chọn chức năng (1-5): ").strip()
        if choice == "1":
            count, total = summary(system)
            print(f"Hệ thống: {count} giao dịch, tổng {money(total)}")
            count, total = summary(bank)
            print(f"Ngân hàng: {count} giao dịch, tổng {money(total)}")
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
