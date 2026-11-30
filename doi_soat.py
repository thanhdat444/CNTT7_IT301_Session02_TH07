"""Nghiệp vụ đối soát giao dịch cuối ngày giữa VNPAY và ngân hàng.

Mỗi giao dịch là [mã giao dịch, số tiền]. Không dùng dict/set và không sửa sổ gốc.
"""
import timeit

SAMPLE_SYSTEM = [["VP1001", 150000], ["VP1002", 2300000], ["VP1003", 89000], ["VP1005", 560000], ["VP1006", 1200000]]
SAMPLE_BANK = [["VP1006", 1200000], ["VP1001", 150000], ["VP1003", 98000], ["VP1004", 45000], ["VP1002", 2300000]]


def make_books():
    """Có sẵn. Trả về (bản sao sổ hệ thống, bản sao sao kê ngân hàng)."""
    return [tx[:] for tx in SAMPLE_SYSTEM], [tx[:] for tx in SAMPLE_BANK]


def make_big_books(n):
    """Có sẵn. Hai sổ giả lập khoảng n giao dịch, có vài giao dịch thiếu và lệch tiền, thứ tự xáo trộn."""
    system = [[f"VP{(k * 7919) % (n + 17):07d}", 10000 + k] for k in range(n)]
    bank = [[code, amount + (1 if k % 97 == 0 else 0)] for k, (code, amount) in enumerate(system) if k % 50]
    bank.reverse()
    return system, bank


def money(amount):
    """Có sẵn. 2300000 -> "2.300.000đ"."""
    return f"{amount:,}".replace(",", ".") + "đ"


def add_tx(book, code_text, amount_text):
    """Thêm giao dịch; lỗi theo đúng thông báo trong yêu cầu."""
    code = code_text.strip().upper()
    if len(code) < 6 or not code.startswith("VP") or not code[2:].isdigit():
        raise ValueError("Mã giao dịch phải gồm VP và 4 chữ số trở lên")
    for tx in book:
        if tx[0] == code:
            raise ValueError(f"Mã {code} đã có trong sổ")
    amount_raw = str(amount_text).strip()
    if not amount_raw.isdigit():
        raise ValueError("Số tiền phải là số nguyên dương")
    amount = int(amount_raw)
    if amount <= 0:
        raise ValueError("Số tiền phải là số nguyên dương")
    transaction = [code, amount]
    book.append(transaction)
    return transaction


def summary(book):
    """Trả về (số giao dịch, tổng tiền)."""
    total = 0
    for tx in book:
        total += tx[1]
    return len(book), total


def reconcile_v1(system, bank):
    """Giải pháp 1: tìm kiếm tuần tự lồng nhau; trả ba nhóm đã sắp xếp, không sửa sổ."""
    only_system = []
    only_bank = []
    amount_diff = []
    for system_tx in system:
        found = False
        for bank_tx in bank:
            if system_tx[0] == bank_tx[0]:
                found = True
                if system_tx[1] != bank_tx[1]:
                    amount_diff.append((system_tx[0], system_tx[1], bank_tx[1]))
                break
        if not found:
            only_system.append(system_tx[0])
    for bank_tx in bank:
        found = False
        for system_tx in system:
            if bank_tx[0] == system_tx[0]:
                found = True
                break
        if not found:
            only_bank.append(bank_tx[0])
    only_system.sort()
    only_bank.sort()
    amount_diff.sort(key=lambda item: item[0])
    return only_system, only_bank, amount_diff


def reconcile_v2(system, bank):
    """Giải pháp 2: sắp xếp bản sao rồi dùng hai con trỏ để ghép mã giao dịch."""
    sorted_system = sorted((tx[:] for tx in system), key=lambda tx: tx[0])
    sorted_bank = sorted((tx[:] for tx in bank), key=lambda tx: tx[0])
    only_system = []
    only_bank = []
    amount_diff = []
    i = 0
    j = 0
    while i < len(sorted_system) and j < len(sorted_bank):
        system_tx = sorted_system[i]
        bank_tx = sorted_bank[j]
        if system_tx[0] < bank_tx[0]:
            only_system.append(system_tx[0])
            i += 1
        elif system_tx[0] > bank_tx[0]:
            only_bank.append(bank_tx[0])
            j += 1
        else:
            if system_tx[1] != bank_tx[1]:
                amount_diff.append((system_tx[0], system_tx[1], bank_tx[1]))
            i += 1
            j += 1
    while i < len(sorted_system):
        only_system.append(sorted_system[i][0])
        i += 1
    while j < len(sorted_bank):
        only_bank.append(sorted_bank[j][0])
        j += 1
    return only_system, only_bank, amount_diff


def benchmark(sizes, number=1):
    """Đo một lần đối soát bằng timeit; trả list (n, ms v1, ms v2)."""
    rows = []
    for n in sizes:
        system, bank = make_big_books(n)
        time_v1 = timeit.timeit(lambda: reconcile_v1(system, bank), number=number)
        time_v2 = timeit.timeit(lambda: reconcile_v2(system, bank), number=number)
        rows.append((n, time_v1 * 1000 / number, time_v2 * 1000 / number))
    return rows
