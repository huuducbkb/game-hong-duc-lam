# Cốt truyện chương 2 — bản đồ viết lại

> **Lớp 3 chống quên.** Viết TRƯỚC khi sửa bất cứ đoạn nào. Mỗi đoạn khi viết phải
> tra ngược được về đây: *đoạn này nằm ở đâu, dẫn tới đâu, có trùng nhánh kia không.*
>
> Sếp chốt 2026-11-17: ~~4 lối kết~~ (đã thay, xem dòng dưới) ·
> **hai nhánh KHÔNG GIAO NHAU** (phương án A) · viết **nhánh D trước**.
>
> **Sếp đổi 2026-11-17 (sau khi đọc lại): còn 2 lối kết mỗi nhánh, CẢ HAI đều
> tử địch** (thắng-tử địch · thua-tử địch). Bỏ hẳn trục hảo hữu. Lý do: chương 2
> là chỗ hai người trở thành đối thủ thật, không phải chỗ kết bạn; để hảo hữu thì
> chương 3 mất thế đối đầu. Mục 2 dưới đây đã sửa theo chốt này.

---

## 1. Bốn luật cứng

| # | Luật | Vì sao |
|---|---|---|
| 1 | **Hàn Lập không bao giờ bị giết.** Thắng = đánh bại, hắn **luôn có đường chạy**. | Sếp chốt: hắn là nhân vật chính nguyên tác. |
| 2 | **Hai nhánh không giao nhau.** Không cảnh chung, không thoại chung, không cùng rời cốc. | Hai dòng thời gian riêng. |
| 3 | **Đoạn của nhánh này không được trùng nhánh kia** quá 0.80 (`tools/kiem_hai_nhanh.py`). | 13 cặp trùng hiện tại. |
| 4 | **Mỗi đoạn phải qua 24 tiêu chí**, đặc biệt #22 (không kết bằng câu tóm tắt trừu tượng) và #23 (lựa chọn phải đủ thông tin). | Lỗi cũ. |

---

## 2. Ma trận 2 lối kết (chốt 2026-11-17)

Trục duy nhất: **thắng/thua** trong cuộc đối đầu cuối chương với **Hàn Lập**
(giành Thăng Tiên Lệnh). Cả hai ngả đều kết **tử địch** — không còn ngả hảo hữu.

| | **Tử địch** (cả hai ngả) |
|---|---|
| **Thắng** (hạ được hắn) | Hắn chạy, **cướp mất thứ của ngươi** trên đường thoát. Hắn nhớ mặt, nhớ tên. → chương 3 hắn là mối đe |
| **Thua** (hắn hạ được ngươi) | Hắn **lấy hết**, để ngươi nằm đó. → hắn coi ngươi là chướng ngại |

**Hai mã kết:** `thang_tu_dich` · `thua_tu_dich`

**Điều kiện rẽ hai ngả** (không phải chọn bừa ở đoạn cuối — phải gieo từ trước):

| Biến | Gieo ở đâu | Ảnh hưởng |
|---|---|---|
| `da_lay_lenh` (lấy Thăng Tiên Lệnh của người chết) | cuối chương | quyết định ai đối đầu ai |
| `da_cuu_him` (đứng chắn gã áo gấm ở `c2_d13`) | `c2_d13` | **không còn mở ngả hảo hữu** — chỉ đổi lời thoại ở kết |

**Vì sao bỏ hảo hữu:** chương 2 là chỗ hai người thành đối thủ thật. Để một ngả
hảo hữu thì chương 3 mất thế đối đầu, và người chơi có đường "kết bạn với Hàn Lập"
trái với nguyên tác.

---

## 3. Cuốn sổ tay — nội dung chốt

**Hướng A** (em chọn, sếp duyệt sau):

> Sổ tay của Mạc Đại Phu. Trang đầu: một bài công pháp **bị xé mất nửa sau**.
> Mấy trang cuối: **17 cái tên**, **14 đã gạch chéo**, 3 còn trắng.
> **Mạc Đại Phu là một trong 14 người đã gạch** — tức ông đã giết 14 kẻ, và
> 3 kẻ còn sống vẫn đang truy cuốn sổ.

Vì sao hướng này:

- Nó **giải thích** câu `c2_d07`: *"Lão Mạc không phải lang y… lão là người tu hành,
  chỉ là sa cơ… ở ngoài kia người ta vẫn nhớ tên lão."*
- Nó làm hai lựa chọn **Nói / Giấu** có nghĩa: nói = hắn biết sư phụ mình là ai và
  biết mình đang giữ thứ có người truy; giấu = hắn bán rẻ, người mua đọc được danh sách.
- Nó **không mâu thuẫn** `CANON-THAI-NAM.md` (Mạc Đại Phu là người tốt, Hàn Lập không
  giết ông) — ông giết người **trong quá khứ**, trước khi về đây ẩn.

---

## 4. Bản đồ nhánh D (tán tu) — 87 đoạn hiện có

Ký hiệu: **GIỮ** = sửa câu theo 24 tiêu chí · **VIẾT LẠI** = đổi cốt truyện ·
**GỘP** = nhiều đoạn nhập một · **BỎ** = xoá.

### Chặng 1 — Rời trấn, tới Gia Nguyên thành (d01–d08)

| Đoạn | Cảnh | Xử lý |
|---|---|---|
| `c2_d01` | Bình minh, thấy Hàn Lập đi về đông | GIỮ |
| `c2_d01b` | Ngồi thêm chút, rồi đi theo | GIỮ |
| `c2_d02` | Đường mòn ra khỏi trấn | GIỮ |
| `c2_d03` | Quán nước, nghe chuyện | GIỮ |
| `c2_d04` | Gia Nguyên thành, cổng tây | GIỮ |
| `c2_d05` | Ngõ Thanh Trúc | GIỮ |
| `c2_d06` | Mạc phủ, sân trong, đám tang | GIỮ |
| `c2_d07` | Hiên sau, nghe lén **"lão Mạc không phải lang y"** | GIỮ — **cảnh neo**, không được đổi |
| `c2_d07_0/1/2` | Ba cách phản ứng ở sân trong | GIỮ |
| `c2_d08` | Sáng hôm sau, Hàn Lập rời Mạc phủ với túi vải | GIỮ |
| `c2_d08_0/1` | Kể / giữ chuyện nghe lén | GIỮ |
| `c2_d08b` | Vạn Tiểu Sơn xuất hiện | GIỮ |

### Chặng 2 — Đi Thái Nam (d09–d12)

| Đoạn | Cảnh | Xử lý |
|---|---|---|
| `c2_d09` | Vạn Tiểu Sơn giảng về linh thạch | GIỮ |
| `c2_d10` | Đường lên Thái Nam sơn | GIỮ |
| `c2_d11` | Mép thung lũng — **lần đầu thấy người bay** | GIỮ |
| `c2_d12`, `c2_d12b` | Chợ trong thung lũng | GIỮ |

### Chặng 3 — Gặp Hàn Lập ở chợ (d13–d17)

| Đoạn | Cảnh | Xử lý |
|---|---|---|
| `c2_d13` | Dãy hàng đông: Hàn Lập bày biến **di vật** ra bán | GIỮ + **thêm 1 câu** hắn nói vì sao bán |
| `c2_d14a` | Đứng chắn gã áo gấm, cứu giá | GIỮ |
| `c2_d14b` | Đứng nhìn | GIỮ |
| `c2_d15` | **Góc chợ — tối. Sổ tay.** | **VIẾT LẠI HOÀN TOÀN** — đây là đoạn sếp phê |
| `c2_d15_0/1` | Đi theo / đứng lại | GIỮ |
| `c2_d16a` | Nói: sổ tay là gì | **VIẾT LẠI** (bỏ "Trường Xuân Công" sai) |
| `c2_d16b` | Giấu, im | **VIẾT LẠI** |
| `c2_d17`, `c2_d17_0/1` | Ngủ ngoài trời, luyện quyền | GIỮ |

### Chặng 4 — Ba ngày ở tiểu hội (d18–d23c)

| Đoạn | Cảnh | Xử lý |
|---|---|---|
| `c2_d18`, `d18_0/1` | Đám đông giữa thung lũng | GIỮ |
| `c2_d19`, `d19b` | Bục đá — nghe giảng về Thăng Tiên Lệnh | GIỮ |
| `c2_d20`, `d20_0/1` | Dãy bắc: Hàn Lập trước quầy đan dược | **VIẾT LẠI** (trùng `c2_p17`) |
| `c2_d21`, `d21_0..3` | Ba ngày trôi qua | GIỮ |
| `c2_d22` | **Khe đá — Hàn Lập đặt tay lên vai** | **VIẾT LẠI** (trùng 100% `c2_p19`) |
| `c2_d22b`, `d22c_0..3` | Canh ba, ba kẻ tới | GIỮ |
| `c2_d23`, `d23_0..2` | Hắn nói *"vì ngươi không giống những kẻ khác"* | GIỮ |
| `c2_d23b`, `d23c` | Sáng, hắn đã đi | GIỮ |

### Chặng 5 — Ngày cuối, cái bình, cái xác (d24b–d27c)

| Đoạn | Cảnh | Xử lý |
|---|---|---|
| `c2_d24b`, `d24b_0/1` | Chợ đổi tính, phong toả | GIỮ |
| `c2_d25`, `d25b`, `d25c_0..2` | **Cái bình xanh** hắn nhặt ở Thất Huyền Môn | GIỮ — cảnh neo thứ hai |
| `c2_d26`, `d26_0..2` | Đêm, cái bình không phản chiếu lửa | GIỮ |
| `c2_d27`, `d27_0/1` | Xác Kim Quang Thượng Nhân | GIỮ |
| `c2_d27b` | Ra khỏi cốc đường bắc, một mình | GIỮ |
| `c2_d27c_0..3` | Sườn đông, bốn cách can thiệp | GIỮ |
| `c2_d27c_thang` | **Đánh thắng** | **VIẾT LẠI** (trùng 100% `c2_p23c_thang`) |
| `c2_d27c_thua` | **Đánh thua** | **VIẾT LẠI** (trùng gần hết `c2_p23c_thua`) |

### Chặng 6 — HAI LỐI KẾT (chốt 2026-11-17)

```
                        ┌─ thắng → c2_d_ket_thang_tu_dich
   đối đầu Hàn Lập ─────┤
   (giành lệnh)         └─ thua  → c2_d_ket_thua_tu_dich
```

**Đoạn mới cần viết:** 2 đoạn kết + 1 đoạn giao (`c2_d_doi_dau`) chia hai ngả
thắng/thua. Các đoạn `c2_d28*`, `c2_d29*` **bỏ** hoặc viết lại thành một trong hai kết.

**Nhánh D không còn cảnh "cùng rời cốc với Hàn Lập"** — vì luật A: hai nhánh không giao
nhau, và nhánh D phải tự có kết riêng. Hàn Lập rời cốc **trước hoặc sau**, không đi cùng.

---

## 5. Bản đồ nhánh P (môn phái) — 79 đoạn

Chưa lập chi tiết. Nguyên tắc khi lập:

1. Người chơi **đệ tử Thất Huyền Môn**, đi tiểu hội theo **lệnh môn phái** hoặc **Tuyết Cơ dẫn**.
2. **Không bám Hàn Lập** như nhánh D. Gặp hắn **2–3 lần, từ xa**.
3. Cuối chương: **đối đầu Hàn Lập** vì lý do **của môn phái** (ví dụ môn phái ra lệnh
   thu hồi Thăng Tiên Lệnh), không phải vì tranh mua.
4. Hai lối kết **giống cấu trúc** nhánh D nhưng **cảnh khác hoàn toàn**.

---

## 6. Thứ tự thi công

| Bước | Việc | Kiểm bằng |
|---|---|---|
| 1 | Dựng 2 đoạn kết nhánh D + đoạn giao | `kiem_hai_nhanh.py` |
| 2 | Viết lại `c2_d15`, `c2_d16a`, `c2_d16b` (sổ tay) | `kiem_van_phong.py` |
| 3 | Viết lại `c2_d22`, `c2_d20`, `c2_d27c_thang/thua` | `kiem_hai_nhanh.py` |
| 4 | Quét 24 tiêu chí toàn nhánh D | `kiem_van_phong.py`, `kiem_tuyet_doi.py` |
| 5 | Lập bản đồ nhánh P, rồi làm như trên | như trên |
