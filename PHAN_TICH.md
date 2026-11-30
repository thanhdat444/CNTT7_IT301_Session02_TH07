# Phân tích và thiết kế: đối soát VNPAY

## 1. Input / Output

| Chức năng | Input | Output khi hợp lệ | Trường hợp biên / lỗi |
|---|---|---|---|
| 1. Xem tóm tắt | Hai danh sách giao dịch `system`, `bank` (không nhập từ bàn phím) | In số giao dịch và tổng tiền của từng sổ. Dữ liệu mẫu: hệ thống `5`, `4.299.000đ`; ngân hàng `5`, `3.793.000đ`. | Sổ rỗng có số giao dịch `0`, tổng `0đ`; một sổ rỗng không ảnh hưởng sổ còn lại. |
| 2. Thêm giao dịch | Chọn sổ `1` hoặc `2`; nhập mã và số tiền | Chuẩn hóa mã thành chữ hoa, thêm `[mã, tiền]` vào cuối sổ; in mã, số tiền và số giao dịch mới. | Mã không đúng `VP` + ít nhất 4 chữ số: `Lỗi: Mã giao dịch phải gồm VP và 4 chữ số trở lên`; mã đã có trong sổ: `Lỗi: Mã <MÃ> đã có trong sổ`; tiền không phải số nguyên dương: `Lỗi: Số tiền phải là số nguyên dương`. Không thêm dữ liệu khi lỗi. Chọn sổ sai: `Lựa chọn không hợp lệ.` |
| 3. Đối soát | Chọn giải pháp `1` hoặc `2`; dùng hai sổ hiện tại | In ba nhóm: chỉ có ở hệ thống, chỉ có ở ngân hàng, lệch số tiền. Mã trong mỗi nhóm tăng dần; nhóm rỗng in `(không có)`. | Hai sổ rỗng: cả ba nhóm rỗng. Một sổ rỗng: toàn bộ mã của sổ kia nằm ở nhóm tương ứng. Hai sổ khác thứ tự vẫn ghép đúng theo mã. Chọn giải pháp sai: `Lựa chọn không hợp lệ.` Hai sổ gốc không bị thay đổi. |
| 4. Đo so sánh | Không nhập; dùng `make_big_books` với n = 1.000, 2.000, 4.000 | `benchmark` đo bằng `timeit`, trả các bộ `(n, ms_v1, ms_v2)`; menu in thời gian và hệ số so với n trước. | `benchmark` vẫn nhận được các kích thước khác, ví dụ 200 và 400 trong kiểm thử. |
| 5. Thoát | Chọn `5` | In `Đã lưu biên bản đối soát. Tạm biệt!` và kết thúc vòng lặp. | Lựa chọn menu chính ngoài 1–5 hoặc không phải số: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` rồi tiếp tục hỏi. |

## 2. Luồng chương trình

1. Gọi `make_books()` để nhận hai bản sao dữ liệu mẫu; mọi thao tác làm việc trên hai bản sao này.
2. Hiển thị menu chính, nhận lựa chọn. Nếu là `1`, gọi `summary` cho từng sổ và in kết quả.
3. Nếu là `2`, hiển thị menu chọn sổ. Khi chọn hợp lệ, nhận mã và số tiền, gọi `add_tx`. Hàm nghiệp vụ tự kiểm tra dữ liệu và chỉ thêm giao dịch sau khi tất cả điều kiện hợp lệ. Nếu có `ValueError`, menu bắt lỗi, in đúng thông báo và quay lại menu chính.
4. Nếu là `3`, nhận lựa chọn giải pháp, gọi `reconcile_v1` hoặc `reconcile_v2`, sau đó chuyển kết quả cho `print_result`.
5. Nếu là `4`, gọi `benchmark((1000, 2000, 4000))`, in bảng thời gian. Hệ số tăng = thời gian ở kích thước hiện tại / thời gian ở kích thước ngay trước đó.
6. Nếu là `5`, in lời chào tạm biệt và `break`. Mọi lựa chọn menu chính khác đều báo lỗi và tiếp tục vòng lặp.

## 3. Hai giải pháp đối soát

### Giải pháp 1 — Tìm kiếm tuần tự lồng nhau

**Ý tưởng:** Với từng giao dịch trong sổ hệ thống, duyệt lần lượt sổ ngân hàng để tìm mã trùng. Nếu tìm thấy thì so sánh tiền; nếu duyệt hết không thấy thì mã chỉ có ở hệ thống. Tiếp tục làm chiều ngược lại để tìm mã chỉ có ở ngân hàng. Cuối cùng sắp xếp ba nhóm theo mã.

**Minh họa dữ liệu mẫu:**

- Hệ thống: `VP1001, VP1002, VP1003, VP1005, VP1006`.
- Ngân hàng: `VP1006, VP1001, VP1003, VP1004, VP1002`.
- `VP1001`, `VP1002`, `VP1006`: có ở cả hai và tiền bằng nhau.
- `VP1003`: có ở cả hai nhưng `89.000đ` khác `98.000đ`.
- `VP1005`: chỉ có ở hệ thống; `VP1004`: chỉ có ở ngân hàng.

**Mã giả:**

```text
only_system = []; only_bank = []; amount_diff = []
for mỗi giao dịch s trong system:
    tìm s.code trong toàn bộ bank
    nếu tìm thấy:
        nếu s.amount khác giao dịch tìm được: thêm bộ (code, tiền_system, tiền_bank)
    nếu không tìm thấy: thêm s.code vào only_system
for mỗi giao dịch b trong bank:
    tìm b.code trong toàn bộ system
    nếu không tìm thấy: thêm b.code vào only_bank
sắp xếp ba nhóm theo mã
trả về ba nhóm
```

**Độ phức tạp:** Với n giao dịch hệ thống và m giao dịch ngân hàng, hai lượt tìm kiếm tốn `O(n*m)`; sắp xếp kết quả không làm thay đổi bậc lớn nhất. Bộ nhớ phụ cho các nhóm kết quả tối đa `O(n+m)`.

### Giải pháp 2 — Sắp xếp và hai con trỏ

**Ý tưởng:** Tạo hai bản sao của sổ, sắp xếp theo mã giao dịch. Đặt hai con trỏ `i`, `j` ở đầu hai danh sách. So sánh hai mã: mã nhỏ hơn chỉ xuất hiện ở sổ tương ứng nên ghi nhận và tiến con trỏ đó; mã bằng nhau thì so sánh số tiền và tiến cả hai. Khi một danh sách hết, đưa phần còn lại của danh sách kia vào nhóm chỉ có ở sổ đó. Vì hai bản sao đã sắp xếp nên các nhóm mã đã theo thứ tự tăng dần.

**Minh họa:**

```text
Hệ thống đã sắp: VP1001 VP1002 VP1003 VP1005 VP1006
Ngân hàng đã sắp: VP1001 VP1002 VP1003 VP1004 VP1006
                 i/j     i/j     i/j
VP1001 = VP1001 -> tiền bằng nhau
VP1002 = VP1002 -> tiền bằng nhau
VP1003 = VP1003 -> ghi nhận lệch tiền
VP1004 < VP1005 -> chỉ ngân hàng: VP1004
VP1005 < VP1006 -> chỉ hệ thống: VP1005
VP1006 = VP1006 -> tiền bằng nhau
```

**Mã giả:**

```text
system_copy = bản sao system, sắp theo code
bank_copy = bản sao bank, sắp theo code
i = 0; j = 0
while i < len(system_copy) và j < len(bank_copy):
    nếu system[i].code < bank[j].code:
        thêm mã system[i] vào only_system; i tăng 1
    nếu system[i].code > bank[j].code:
        thêm mã bank[j] vào only_bank; j tăng 1
    nếu hai mã bằng nhau:
        nếu tiền khác nhau: thêm bộ lệch tiền
        i tăng 1; j tăng 1
thêm các phần tử còn lại của mỗi danh sách vào nhóm chỉ có ở sổ đó
trả về ba nhóm
```

**Độ phức tạp:** Sắp xếp hai sổ tốn `O(n log n + m log m)`. Vòng lặp hai con trỏ chỉ đi qua mỗi danh sách tối đa một lần, tốn `O(n+m)`. Tổng thể là `O(n log n + m log m)`. Bộ nhớ phụ `O(n+m)` do tạo bản sao và các nhóm kết quả. Việc sao chép giúp bảo toàn thứ tự dữ liệu gốc phục vụ kiểm toán.

## 4. So sánh

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Tốc độ (Big-O, số đo) | `O(n*m)`. Trên bộ đo bên dưới: 25,1 / 107,1 / 421,6 ms. Khi tăng gấp đôi n, thời gian xấp xỉ gấp 4. | `O(n log n + m log m)`. Trên bộ đo bên dưới: 0,7 / 1,2 / 3,3 ms. Nhanh hơn rõ rệt ở các kích thước đã đo. |
| Bộ nhớ phụ | `O(n+m)` cho các danh sách kết quả; không cần tạo bản sao toàn bộ sổ. | `O(n+m)` cho hai bản sao và danh sách kết quả; đổi lại không làm thay đổi sổ gốc. |
| Độ dễ đọc | Cách dò từng mã khá trực quan, dễ hiểu với người mới học vòng lặp. | Cần hiểu sắp xếp và hai con trỏ; nhiều bước hơn nhưng mỗi vòng lặp có quy tắc so sánh rõ ràng. |
| Dễ bảo trì | Dễ sửa với dữ liệu nhỏ; nếu thêm tiêu chí đối soát vẫn phải chú ý cả hai lượt tìm kiếm. | Tách rõ bước chuẩn bị dữ liệu và bước ghép; có thể mở rộng so sánh trường dữ liệu khi hai mã trùng. |
| Phù hợp bối cảnh | Phù hợp dữ liệu ít hoặc dùng để minh họa cách làm cơ bản; không phù hợp khi có hàng trăm nghìn giao dịch. | Phù hợp đối soát số lượng lớn; tốc độ tăng tốt hơn và vẫn giữ nguyên sổ gốc. |

### Số đo thực nghiệm

- Môi trường chạy đo trong phiên làm bài: Python `3.13.5`, Linux `6.18.57-x86_64`.
- Dữ liệu được tạo bằng `make_big_books(n)`. `timeit` đo một lần gọi cho mỗi giải pháp, đơn vị mili giây. Số đo có thể khác trên máy khác do CPU, hệ điều hành và tải máy.

| n | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---:|---:|---:|
| 1.000 | 25,1 | 0,7 |
| 2.000 | 107,1 (x4,3) | 1,2 (x1,8) |
| 4.000 | 421,6 (x3,9) | 3,3 (x2,6) |

**Lựa chọn và lý do:** Chọn giải pháp 2 cho ngày sale. Khi số giao dịch tăng, tìm kiếm lồng nhau phải quét đi quét lại hai sổ nên số phép so sánh tăng gần theo tích `n*m`. Giải pháp sắp xếp và hai con trỏ có chi phí tăng chậm hơn, không dùng `dict`, `set` hay `collections`, đồng thời chỉ sắp xếp bản sao nên giữ nguyên dữ liệu gốc. Kiểm thử tự động của đề cũng xác nhận giải pháp 2 xử lý bộ dữ liệu 100.000 giao dịch trong giới hạn 2 giây.
