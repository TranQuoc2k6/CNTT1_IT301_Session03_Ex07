# Phân tích và thiết kế: đối soát VNPAY

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem tóm tắt hai sổ | Không cần nhập | Số giao dịch và tổng tiền của Hệ thống, Ngân hàng (định dạng `x.xxx.000đ`) | Sổ rỗng: `0 giao dịch, tổng 0đ` |
| 2. Thêm giao dịch | Menu phụ (`1`/`2`), `code: str`, `amount: str` | `Đã thêm <MÃ> <tiền>. Sổ có <N> giao dịch.` | - Mã sai: `Lỗi: Mã giao dịch phải gồm VP và 4 chữ số trở lên`<br>- Trùng mã: `Lỗi: Mã <MÃ> đã có trong sổ`<br>- Tiền sai (`<= 0`, chữ, rỗng): `Lỗi: Số tiền phải là số nguyên dương`<br>- Menu phụ sai: `Lựa chọn không hợp lệ.` |
| 3. Đối soát | Menu phụ (`1` hoặc `2`) | 3 dòng: `Chỉ có ở hệ thống`, `Chỉ có ở ngân hàng`, `Lệch số tiền` (xếp tăng dần theo mã; giữ nguyên 2 sổ) | - Nhóm rỗng hoặc sổ rỗng: in `(không có)`<br>- Menu phụ sai: `Lựa chọn không hợp lệ.` |
| 4. Đo so sánh | Không cần nhập | Bảng thời gian (ms) và tỉ lệ tăng của 2 giải pháp với `n = 1000, 2000, 4000` | Không có bẫy nhập liệu |
| Menu chính | `choice: str` (`1`–`5`) | Thực hiện chức năng; chọn `5` in `Đã lưu biên bản đối soát. Tạm biệt!` và thoát | Ngoài `1`–`5`: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

## 2. Luồng chương trình

1. Khởi tạo `system, bank = make_books()` (mỗi sổ 5 giao dịch mẫu).
2. Lặp vô hạn: in menu chính (`show_menu()`) và đọc `choice`.
3. Rẽ nhánh: `1` -> in `summary(system)` và `summary(bank)`, `2` -> `add_menu`, `3` -> `reconcile_menu`, `4` -> `benchmark_menu`, `5` -> in lời chào và `break`, khác -> báo lỗi và lặp lại.
4. Các lỗi nhập liệu được bắt bằng `try/except ValueError`, bảo đảm không dừng chương trình và giữ nguyên dữ liệu hai sổ.

## 3. Hai giải pháp đối soát

### Giải pháp 1 (`reconcile_v1` — So khớp lồng nhau)
- **Ý tưởng:** Với mỗi giao dịch trong `system`, duyệt tuần tự toàn bộ `bank` để tìm mã trùng (nếu không thấy -> `only_system`, nếu thấy nhưng khác tiền -> `diff_amount`). Làm tương tự từ `bank` sang `system` để tìm `only_bank`. Cuối cùng sắp xếp 3 danh sách kết quả tăng dần theo mã.
- **Minh họa dữ liệu mẫu:**
  - `VP1001`, `VP1002`, `VP1006`: tìm thấy ở `bank` và khớp tiền.
  - `VP1003`: thấy ở `bank` nhưng `89000 != 98000` -> `diff_amount = [("VP1003", 89000, 98000)]`.
  - `VP1005`: không thấy ở `bank` -> `only_system = ["VP1005"]`.
  - Duyệt `bank`: `VP1004` không thấy ở `system` -> `only_bank = ["VP1004"]`.
- **Mã giả:**
```text
VỚI MỖI (mã, tiền_sys) TRONG system:
    tìm mã trong bank -> nếu không thấy thêm vào only_system; nếu khác tiền thêm vào diff_amount
VỚI MỖI (mã, _) TRONG bank:
    tìm mã trong system -> nếu không thấy thêm vào only_bank
SẮP XẾP only_system, only_bank, diff_amount tăng dần theo mã
```

### Giải pháp 2 (`reconcile_v2` — Sắp xếp bản sao + Hai con trỏ)
- **Ý tưởng:** Không dùng `dict`/`set`/`collections`. Tạo hai bản sao đã sắp xếp tăng dần theo mã (`sorted(system)` và `sorted(bank)`), sau đó dùng 2 con trỏ `i, j` đi song song một lượt:
  - `sys_code == bank_code`: kiểm tra lệch tiền, tăng cả `i` và `j`.
  - `sys_code < bank_code`: `sys_code` chỉ có ở hệ thống -> thêm vào `only_system`, tăng `i`.
  - `sys_code > bank_code`: `bank_code` chỉ có ở ngân hàng -> thêm vào `only_bank`, tăng `j`.
  - Xử lý phần dư của sổ còn lại. Kết quả tự động theo thứ tự tăng dần.
- **Minh họa dữ liệu mẫu sau khi sắp xếp bản sao:**
```text
sys_sorted : [VP1001, VP1002, VP1003(89k), VP1005, VP1006]
bank_sorted: [VP1001, VP1002, VP1003(98k), VP1004, VP1006]
- i=0, j=0 (VP1001 == VP1001): khớp -> i=1, j=1
- i=1, j=1 (VP1002 == VP1002): khớp -> i=2, j=2
- i=2, j=2 (VP1003 == VP1003): lệch (89k != 98k) -> diff_amount += (VP1003, 89k, 98k); i=3, j=3
- i=3, j=3 (VP1005 > VP1004): only_bank += VP1004; j=4
- i=3, j=4 (VP1005 < VP1006): only_system += VP1005; i=4
- i=4, j=4 (VP1006 == VP1006): khớp -> kết thúc
```
- **Mã giả:**
```text
sys_sorted <- sorted(system); bank_sorted <- sorted(bank)
i <- 0; j <- 0
TRONG KHI i < len(sys_sorted) VÀ j < len(bank_sorted):
    NẾU mã[i] == mã[j]: kiểm tra lệch tiền; i += 1; j += 1
    NGƯỢC LẠI NẾU mã[i] < mã[j]: thêm mã[i] vào only_system; i += 1
    NGƯỢC LẠI: thêm mã[j] vào only_bank; j += 1
THÊM phần còn lại của sys_sorted vào only_system; bank_sorted vào only_bank
```

## 4. So sánh

| Tiêu chí | Giải pháp 1 (`reconcile_v1`) | Giải pháp 2 (`reconcile_v2`) |
|---|---|---|
| Tốc độ (Big-O, số đo) | `O(n²)` (với `n ≈ m`); `4000` giao dịch mất `225.5 ms` (tăng ~x4 mỗi lần `n` gấp đôi) | `O(n log n)`; `4000` giao dịch mất `2.6 ms` (nhanh hơn ~87 lần, tăng ~x2 mỗi lần `n` gấp đôi) |
| Bộ nhớ phụ | `O(k)` cho 3 list kết quả | `O(n + m)` để giữ bản sao đã sắp xếp |
| Độ dễ đọc | Rất đơn giản, dễ hiểu ngay | Trung bình (cần nắm kỹ thuật 2 con trỏ) |
| Dễ bảo trì | Dễ sửa nhưng khó mở rộng khi dữ liệu lớn | Gọn, tách bạch rõ bước sắp xếp và bước trộn |
| Phù hợp ngày sale | **Không phù hợp** (>100.000 giao dịch sẽ mất nhiều phút) | **Rất phù hợp** (100.000 giao dịch chạy dưới 0.2 giây) |

Phiên bản Python, máy đo: Python 3.14.5, Apple M1 (macOS 26.7.2).

| n | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---|---|---|
| 1.000 | 13.9 | 0.6 |
| 2.000 | 59.5 (x4.3) | 1.3 (x2.2) |
| 4.000 | 225.5 (x3.8) | 2.6 (x2.0) |

Lựa chọn và lý do: Chọn **Giải pháp 2 (`reconcile_v2`)** cho ngày sale vì giảm độ phức tạp từ `O(n²)` xuống `O(n log n)`, xử lý 100.000 giao dịch trong tích tắc mà vẫn không cần `dict`/`set` và giữ nguyên hoàn toàn thứ tự sổ gốc phục vụ kiểm toán.
