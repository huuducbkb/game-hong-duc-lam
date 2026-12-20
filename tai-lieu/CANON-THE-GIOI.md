# Canon — Thiết lập thế giới

> **Đọc trước khi viết bất kỳ câu nào khẳng định một sự thật về thế giới.**
> Sinh ra vì lỗi `c2_p06` (2026-11-17): `CANON-THAI-NAM.md` chỉ ghi **sự kiện**
> (ai, khi nào, việc gì), **không ghi thiết lập** (độ đậm linh khí, trần cảnh
> giới, quan hệ giữa các nơi). Đọc hết canon mà vẫn không có dữ kiện để biết
> mình sai — nên câu *"linh khí đậm thế này"* ở một hội chợ Luyện Khí kỳ lọt qua.
>
> Đây là tệp **dữ kiện để tra**, không phải tệp văn xuôi. Sai một dòng ở đây là
> sai lan ra mọi đoạn viết sau.

**Nguồn:** nguyên tác 《Phàm Nhân Tu Tiên Truyện》 — Vong Ngữ; cộng quyết định
của sếp ghi trong `CANON-THAI-NAM.md` mục 5b/5c.

---

## 1. Linh khí — độ đậm theo nơi

Đây là bảng **quan trọng nhất** của tệp. Mọi câu *"linh khí đậm/như thế này"*
phải truy được về một dòng dưới đây.

| Nơi | Độ đậm | Ai ở đó | Ghi chú |
|---|---|---|---|
| **Phàm giới** (thị trấn, làng, đường phàm) | Gần như **không có** | Phàm nhân | Người phàm **không cảm nhận** được. `c1_p02`: *"không một ai tỏa ra linh khí"* |
| **Núi Thất Huyền** (chân núi, tân xá, sân tập) | **Rất loãng** | Tạp dịch đệ tử Luyện Khí | Chỉ đủ cho người **đã có** linh căn tu luyện. Vệt sáng **mờ**, thấy lúc chập tối hoặc nơi rêu ẩm (`c1_p03d`, `c1_p05b`) |
| **Thái Nam sơn** (sườn núi, chân núi) | **Loãng** — hơn phàm giới một chút, **kém xa tông môn** | Tán tu, đệ tử gia tộc nhỏ | Đất ấm, lá óng ánh. Đây **không phải** nơi linh khí dồi dào |
| **Thái Nam Sơn Cốc** (thung lũng hội chợ) | **Loãng** — bằng hoặc kém sườn núi | Tán tu **Luyện Khí kỳ** | Hội chợ tự phát vài năm một lần. **Không có** đại tu sĩ nào trú ở đây |
| **Tông môn lớn** (Thất Huyền Môn, Hoàng Phong Cốc, Hợp Hoan Tông…) | **Đậm** | Trúc Cơ trở lên | Có **linh mạch** riêng. Đệ tử nội môn tu trong động phủ |

### Hệ quả bắt buộc

- **Không nhân vật nào từng sống ở tông môn lớn được ngạc nhiên vì linh khí ở
  Thái Nam.** Câu *"chưa thấy linh khí đậm thế này từ khi còn sống"* chỉ dùng
  được cho người **chưa từng** vào tông môn.
- Tuyết Cơ bị phong ấn **ngàn năm** ở **Hợp Hoan Tông** — một trong những tông
  môn song tu nổi tiếng Cửu Châu. Với nàng, Thái Nam là **loãng**.
  Đúng: *"Loãng. Loãng hơn động phủ ta từng ở rất nhiều."*
- Hàn Lập ở Thái Nam là **Luyện Khí tầng 6–7** — đúng tầm của hội chợ, không
  phải cá nhỏ lạc vào chỗ toàn người mạnh.

---

## 2. Cảnh giới — thang và trần từng chương

### Thang đầy đủ (theo `docs/game/engine.js`)

`Phàm nhân` → `Luyện Khí tầng 1…13` → `Trúc Cơ` → `Kết Đan` → `Nguyên Anh` → `Hóa Thần`

### Mốc phân loại: Luyện Khí **vẫn là xác phàm**

Đây là chỗ dễ viết sai nhất. **Luyện Khí không phải "Trúc Cơ ít hơn vài tầng"** — hai bên
**khác loại**, không cùng một thang.

| | Luyện Khí (1–13 tầng) | Trúc Cơ |
|---|---|---|
| Thân xác | **Xác phàm** — ăn cơm, ngủ, chết vì một nhát dao | **Thoát thai hoán cốt** |
| Tuổi thọ | Ngang người thường (~100 năm; nguyên tác: *"与凡人无异"*) | ~200 năm |
| Bay | **Không bay được, dù tầng 13** | Ngự kiếm |
| Bản chất | Người biết dùng linh khí | Đã bước vào tiên đồ |

**Cấm viết:** *"Trúc Cơ trên Luyện Khí một bậc"* — sai, vì Luyện Khí có 13 tầng và Trúc Cơ
là **đổi loại**, không phải tầng 14. Cũng **cấm** dùng tuổi thọ làm thước đo khoảng cách:
canon chỉ cho Trúc Cơ ~200 năm, tức gấp đôi — **không đủ** để nói "một lạch trời". Trục
đúng để so là **bay được / không bay được** và **còn xác phàm / đã hoán cốt**.

> Đã sửa ở `c2_p07`: bỏ *"trên Luyện Khí một bậc… người biết bơi và người biết đi trên
> nước"*, thay bằng lối so tuổi thọ + *"Mười ba tầng cũng không bay được"*.

### Trần của lượt chơi (`TRAN_CANH_GIOI`)

| Chương | Trần chung | Trần riêng theo nhánh |
|---|---|---|
| **1** | Luyện Khí **tầng 3** | `mon_phai`: tầng **2** · `tan_tu`: tầng **3** |
| **2** | Luyện Khí **tầng 6** | — (hai nhánh cùng trần) |
| **3** | *chưa chốt* — dự kiến **Trúc Cơ** | — |

> Vì sao chương 1 có trần riêng: nhánh `mon_phai` đột phá tầng hai ở `c1_p12`
> rồi khép chương ở tầng hai; nhánh `tan_tu` đột phá tầng ba ở `c1_d10`. Để trần
> chung tầng ba thì nhánh môn phái cày vượt mốc truyện, và câu thoại *"Luyện Khí
> tầng hai"* ở `c1_p12` hoá sai.

### Mốc cảnh giới của từng nhân vật (chốt theo chương)

| Nhân vật | Chương 1 | Chương 2 | Ghi chú |
|---|---|---|---|
| **Người chơi** (`tan_tu`) | tầng 1 → **tầng 3** | tầng 3 → tối đa **tầng 6** | Đột phá tầng 3 ở `c1_d10` |
| **Người chơi** (`mon_phai`) | tầng 1 → **tầng 2** | tầng 2 → tối đa **tầng 6** | Đột phá tầng 2 ở `c1_p12` |
| **Hàn Lập** | phàm nhân luyện võ | **tầng 6–7** Trường Xuân Công | Hắn tự tu, không theo trần của người chơi |
| **Tuyết Cơ** | phong ấn ngàn năm, phân thân trong ngọc cốt | chưa hồi phục | Cần **khế ước nô lệ** |
| **Vạn Tiểu Sơn** | — | Luyện Khí **tầng 8** | Tán tu lớn tuổi, kiêu ngạo |
| **Kim Quang Thượng Nhân** | — | Luyện Khí tầng cao (không nêu số) | Bị Hàn Lập hạ sát |
| **Tà tu Hắc Sát Giáo** | — | **tầng 5** là thấp nhất | `c2_d24b`: *"Một tên tà tu thấp nhất ở đây cũng tầng năm"* |

> **Cấm**: viết một tên tà tu *"thấp nhất cũng tầng năm"* rồi cho người chơi
> **tầng hai** thắng nó bằng sức. Thắng phải bằng **địa hình + bẫy + đánh lén**,
> và phải nói rõ đó là cách duy nhất.

> **Ghi chú trung thực (2026-11-17).** Dòng trên từng viết thêm *"— như `c2_d22c_2`
> đã làm"*. Câu đó **sai ở thời điểm viết**: `c2_d22c_2` khi ấy viết cứng *"một kẻ
> **tầng hai** … trước ba kẻ **tầng ba**"*, mà người chơi nhánh `tan_tu` vào chương
> 2 **đã ở tầng ba** (đột phá `c1_d10`, cày thêm 30 ngày). Tức chính đoạn được khen
> là đoạn có lỗi. Đã sửa thành `{canh_gioi}` + *"ba kẻ mạnh hơn"*; chỉ sau đó câu
> này mới đúng. Bài học: canon không được dẫn chứng bằng một đoạn chưa kiểm.

> **Còn treo**: `c2_d24b` nói tà tu *"thấp nhất cũng tầng năm"*, nhưng ba kẻ đi bắt
> người ở `c2_d22c_0` là *"một tầng bốn, hai tầng ba"* — cùng là tà tu đi bắt lô
> đỉnh trong cùng một cốc. Cần chốt: hoặc ba kẻ đêm đó **không phải** tà tu Hắc Sát
> Giáo, hoặc hạ mốc "thấp nhất tầng năm" xuống. **Chưa sửa** — chờ sếp quyết.

---

## 3. Địa lý và quan hệ giữa các nơi

| Nơi | Thuộc | Vai trò trong truyện |
|---|---|---|
| **Thất Huyền Môn** | Việt Quốc, môn phái nhỏ | Nơi người chơi khởi đầu (nhánh `mon_phai`); Hàn Lập làm **tạp dịch đệ tử** |
| **Thị trấn Thất Huyền** | Dưới chân núi Thất Huyền | Nơi người chơi khởi đầu (nhánh `tan_tu`); chợ sớm, Mạc phủ |
| **Gia Nguyên thành** | Việt Quốc | Hàn Lập mang di vật Mạc Đại Phu về đây |
| **Thái Nam sơn / Thái Nam Cốc** | Việt Quốc, hẻo lánh gần biên giới | Hội chợ tán tu **vài năm một lần** |
| **Hoàng Phong Cốc** | Việt Quốc — một trong **Thất Đại Môn Phái** | Hàn Lập vào bằng **Thăng Tiên Lệnh** |
| **Cửu Châu** | Toàn cõi tu tiên | Nơi Hợp Hoan Tông nổi tiếng |

> **Cấm**: gọi Thái Nam Cốc là *"một trong Thất Đại Môn Phái"*, hay nói có tông
> môn **tuyển đệ tử** ở đó. Đây là **hội chợ**, không ai tuyển ai.

---

## 4. Tiền tệ và giá trị

| Vật | Giá trị | Nguồn |
|---|---|---|
| **Linh thạch** | Đơn vị tiền của giới tu tiên | `CANON-THAI-NAM.md` mục 3.1 |
| Vài viên linh thạch | Đủ cho một tán tu sống vài tháng | `c2_d25c_1`: tà tu chết để lại **3 viên** |
| **Thăng Tiên Lệnh** | Vào **ngoại môn** trực tiếp, không khảo hạch | `CANON-THAI-NAM.md` mục 5c |
| Sách công pháp cơ bản | Vài linh thạch | Hàn Lập mua ở hội chợ |

---

## 5. Linh căn — xếp loại (chốt, dùng lại nhiều chương)

| Loại | Số loại linh căn | Vào |
|---|---|---|
| **Thiên linh căn** | 1 | **Chân truyền đệ tử** |
| **Song linh căn** | 2 | **Nội môn** |
| **Tam linh căn** | 3 | **Ngoại môn** |
| **Tứ linh căn** | 4 | **Tạp dịch** |
| **Ngũ hành linh căn** | 5 | **Tạp dịch** |

> **Càng ít loại càng quý.** Người chơi: **thiên linh căn**. Hàn Lập: **tứ linh căn**.

---

## Cách dùng

1. Viết đoạn văn.
2. Gặp câu khẳng định về thế giới → tra bảng ở đây. **Không có dòng nào thì
   không được viết** — hoặc bổ sung dòng vào đây trước, kèm nguồn.
3. Chạy `python3 tools/cot-truyen/kiem_tuyet_doi.py` để máy liệt kê mọi câu tuyệt đối cần
   dẫn chứng.
4. Đối chiếu tiêu chí **#21** trong `tai-lieu/BO-TIEU-CHI-VIET-COT-TRUYEN.md`.
