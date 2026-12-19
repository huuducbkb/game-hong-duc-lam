# 24 tiêu chí kiểm lỗi cốt truyện

> **Bắt buộc**: trước khi trình sếp bất kỳ đoạn văn mới hoặc đoạn sửa nào, phải
> tự đối chiếu **đủ 24 tiêu chí** dưới đây và ghi rõ đã kiểm cái nào.
>
> Tên tệp vẫn là `20-TIEU-CHI.md` dù đã có 21 tiêu chí — đổi tên sẽ làm gãy mọi
> chỗ đang trỏ tới đường dẫn này. Số **21** là số thật, tên tệp chỉ là nhãn cũ.
>
> Bộ này chốt ngày 2026-11-17 (rà soát đợt 1). Trước đó nó **chỉ được nhắc tên**
> trong `NHAT-KY.md` / `VIEC-CAN-LAM.md` mà **không lưu nguyên văn** — nên phiên
> sau đọc repo không thấy, và lỗi cũ lặp lại (`c1_d14a` "cán kiếm lún vào thứ gì
> đó mềm", `c1_d14c` "không ai nhớ ơn ta").
>
> **Bổ sung 2026-11-17 (đợt 2): tiêu chí #21.** Lỗi `c2_p06` cho thấy cả 20 tiêu
> chí cũ đều so **truyện với chính truyện** (đoạn trước ↔ đoạn sau, nhân vật ↔
> điều đã kể). Không tiêu chí nào so **truyện ↔ thiết lập thế giới**. Xem #21.

Ba mức: **NẶNG** (phải sửa, sai logic/sự thật) · **VỪA** (nên sửa, khó hiểu)
· **NHẸ** (sửa nếu tiện, gọn chữ).

---

## A. Nhóm NẶNG — sai sự thật trong truyện (phải sửa)

### 1. Người kể nhắc thứ mình **chưa từng gặp** trong nhánh này
Nhắc một nhân vật / sự việc mà nhánh đang chơi **không đi qua**. Ví dụ lỗi cũ:
`c1_p08b`, `c1_p09c`, `c1_p19` nhắc "gã to con ở sân tập" dù người chơi đi đường
vườn thuốc không gặp hắn.

> **Cách kiểm**: mỗi tên riêng / sự việc trong đoạn phải truy được về một đoạn
> **trước đó trong cùng nhánh**.

### 2. Hành động **không có tiền đề** (làm mà chưa có lý do)
"Đứng dậy" khi cả cảnh đang đứng. "Rút đao" khi chưa từng có đao. "Ngồi bệt
xuống" khi vừa mô tả đang đi.

> **Cách kiểm**: đọc đoạn **liền trước** và xác nhận tư thế / vật trong tay khớp.

### 3. Đếm hoặc đo **lệch với dữ kiện đã nêu**
"Ba mạng" khi đoạn trước chỉ cứu một người. "Chưa đầy một ngày" khi đã qua sáu
đêm. Số người chết, số ngày, số đời chủ kiếm — phải khớp mọi chỗ đã nói.

> **Cách kiểm**: grep con số đó trong toàn chương, so lại.

### 4. Nhân vật **nói/biết điều họ không thể biết**
Tuyết Cơ phong ấn ngàn năm mà biết Hàn Lập lén học công pháp (`c1_p09`). Hàn Lập
còn là phàm nhân mà "cảm nhận" được ngọc cốt (`c1_p17`).

> **Cách kiểm**: hỏi "nhân vật này có mặt ở đó không? có giác quan đó không?"

### 5. Nhân vật **tự giới thiệu / tự kể lại lần hai**
Đã nói ở đoạn trước rồi nói lại y hệt. Ví dụ `c1_p09` Tuyết Cơ giới thiệu lần
hai dù đã nói ở `c1_p08`.

> **Cách kiểm**: grep tên nhân vật, đọc các đoạn trước có mặt nàng.

### 6. **Thứ trừu tượng / mơ hồ** đứng thay cho chi tiết cụ thể
"Thứ gì đó mềm", "một cảm giác lạ", "có gì đó". Người viết **né**, người đọc
**không thấy gì**.

> **Cách kiểm**: gặp "gì đó" / "thứ gì" / "ai đó" → phải thay bằng vật cụ thể,
> hoặc bỏ câu.
>
> **Ca thật (2026-11-17)**: `c1_d14a` viết *"cán kiếm lún vào thứ gì đó mềm"* —
> sai **hai** lớp: **cán kiếm** là tay cầm, không lún vào ai; và "thứ gì đó mềm"
> là né tránh. Sửa: *"cổ tay ta vẫn còn nhớ cú nảy lên khi lưỡi kiếm gặp xương"*.

### 7. **Than vãn về thứ mình chưa từng cho**
Tiếc một ân huệ chưa làm, buồn vì không ai nhớ ơn khi **không cứu ai**.

> **Cách kiểm**: mỗi câu "không ai… ta" → hỏi "ta đã làm gì để đáng được vậy?"
>
> **Ca thật (2026-11-17)**: `c1_d14c` (nhánh ra cổng môn, **không cứu ai**) viết
> *"không có ai nhớ ơn ta"* — vô nghĩa. Sửa: *"đêm ấy ta không cứu một ai. Không
> ai biết ta đã ở đó, và cũng không ai cần biết."*

### 8. **Hai nhánh dùng chung một câu kể** trong khi việc đã xảy ra khác hẳn
Nhánh A cứu dân, nhánh B không cứu ai, rồi **cả hai đổ vào một đoạn kể y hệt**
→ lựa chọn mất giá trị.

> **Cách kiểm**: mỗi chỗ gộp nhánh phải có **đoạn riêng trước khi gộp**, hoặc
> dùng `ke_theo_su_kien` để tách lời kể.

### 21. Nhân vật khẳng định một **sự thật của thế giới** trái với thiết lập

Khác #4 ở chỗ: #4 hỏi *"nhân vật có mặt đó / có giác quan đó không?"* — tức là
**khả năng tiếp cận**. #21 hỏi *"điều nàng nói có đúng với thế giới này không?"*
— tức là **nội dung mệnh đề**. Nhân vật có thể có mặt, có mắt, có ký ức đầy đủ
mà vẫn nói một câu sai sự thật về thế giới.

> **Ca thật (2026-11-17)**: `c2_p06` viết Tuyết Cơ — phong ấn **ngàn năm**, từng
> sống ở **Hợp Hoan Tông**, một trong những tông môn song tu nổi tiếng Cửu Châu —
> nói *"Ta chưa thấy linh khí **đậm** thế này từ khi còn sống."*
>
> Sai, vì Thái Nam Tiểu Hội là hội chợ của **tán tu Luyện Khí kỳ**: linh khí ở đó
> chỉ **loãng**, hơn chỗ phàm nhân một chút. Một chỗ loãng như thế không thể hơn
> tông môn nàng từng ở. Sửa: *"Loãng. Loãng hơn động phủ ta từng ở rất nhiều."*
>
> Vì sao 20 tiêu chí cũ trượt hết: nàng **có mặt** (#1 ok), **có mắt** (#4 ok),
> **câu văn cụ thể** (#6 ok), **đúng giọng lạnh** (#15 ok). Chỉ có mệnh đề là sai.

> **Cách kiểm**: gặp câu **so sánh tuyệt đối** — *"chưa từng thấy … như thế này"*,
> *"… nhất ta từng"*, *"lần đầu tiên"*, *"duy nhất"* — thì bắt buộc:
>
> 1. Truy mệnh đề về **một dòng trong bảng thiết lập thế giới**
>    (`tai-lieu/CANON-THE-GIOI.md`). Không có dòng nào → **không được viết**.
> 2. Hỏi: *kinh nghiệm của nhân vật này có đủ để so không?* Người phong ấn ngàn
>    năm ở tông môn lớn thì **không** được ngạc nhiên vì một chỗ loãng.
> 3. Chạy `python3 tools/cot-truyen/kiem_tuyet_doi.py` — nó liệt kê mọi câu tuyệt đối kèm
>    yêu cầu dẫn chứng.
>
> **Phân biệt với câu vô hại**: *"lần đầu tiên ta thấy người ta bay"* — so trong
> **đời nhân vật**, tự nó đúng, không cần bảng thiết lập. Câu nguy hiểm là câu
> khẳng định về **thế giới**, không phải về **trải nghiệm riêng**.

---

## B. Nhóm VỪA — khó hiểu, lệch giọng (nên sửa)

### 9. Vật phẩm **xuất hiện từ hư không**
Đoản đao có mặt trong trận mà chưa ai nhặt (`c1_p13`). Vò nước chưa nhắc rồi
đưa ra.

### 10. Nhãn lựa chọn **không khớp** việc thực làm
Nhãn ghi "nhặt lá" mà đoạn kể làm "bó thuốc" (`c1_p04a`).

### 11. Câu hỏi của NPC **bị bỏ lơ**
NPC hỏi một câu, đoạn sau người kể làm việc khác, không trả lời (`c1_p08`).

### 12. **Lặp hành động / lặp câu** giữa hai đoạn liền nhau
"Đứng dậy" hai lần liền. "Gật đầu" hai lần liền. "Bóng gầy lướt qua" nhắc hai
đoạn liền.

> **Cách kiểm**: đọc đoạn trước và đoạn sau, so hành động mở đầu.

### 13. **Lặp một cụm từ đặc trưng** quá nhiều lần trong chương
Ví dụ "ngồi bệt xuống bậc đá" dùng cho nhiều cảnh khác nhau.

### 14. **Sai nghề / sai thân phận nhân vật**
Hàn Lập là **tạp dịch đệ tử**, không phải "kẻ lang thang" (`c1_d16`, sửa
2026-11-17). Kẻ lang thang thật là **người chơi**.

> **Cách kiểm**: đối chiếu `game/xuat_than.json` + `game/tinh_cach.json`.

### 15. **Sai giọng nhân vật** so với hồ sơ tính cách
Hàn Lập: điềm đạm, xem lợi ích thực tế là trên hết, cẩn thận, không khoe khoang,
không cuồng sát nhưng cũng không lương thiện. Câu ngắn, đều, không đùa, không mỉa,
"hỏi là để cân người đối diện".
Tuyết Cơ: giọng ngọt, thở nhẹ, kéo dài cuối câu, hay trêu, lả lơi có chủ đích kiểu kỹ
nữ dụ dỗ; khi dạy hoặc chiến đấu mới lạnh, ngắn, dứt khoát.

> **Cách kiểm**: mở `game/tinh_cach.json`, so `cach_noi` + `kieng`.

### 16. **Ẩn dụ sai chiều** hoặc dùng cụm dành cho cảnh khác
"Tim ta thắt lại" là cụm cho **mất mát**, không dùng cho **sợ bị lộ** (sửa thành
"ta giật mình").

### 17. **Thiếu chủ thể / thiếu ai làm**
Câu không rõ ai làm gì. "Có tiếng động" mà không nói từ đâu.

### 18. **Nhảy thời gian / nhảy cảnh không báo**
Từ đêm sang sáng mà không có câu chuyển. Từ trong nhà ra ngoài sân mà không nói
bước ra.

---

## C. Nhóm NHẸ — gọn chữ, rõ nghĩa (sửa nếu tiện)

### 19. **Từ lặp trong một đoạn** quá dày
Cùng một từ 3–4 lần trong 5 câu.

### 20. **Câu thừa, không mang thông tin**
Câu chỉ để kéo dài, không thêm gì. Ví dụ "Hắn nhìn ta. Ta nhìn hắn." mà không
có hàm ý.

### 22. Câu kết đoạn là **tóm tắt trừu tượng** thay cho cảnh cụ thể

Người viết **nén** cả ngữ cảnh vào một câu rồi **tóm lại** nó. Người đọc không
được thấy cảnh, chỉ nhận được kết luận — nên không hiểu gì, và **lựa chọn ngay
sau đó thành hai nút bấm vô nghĩa**.

> **Ca thật (2026-11-17)**: `c2_p12` / `c2_d15` kết bằng
> *"Ta biết một thứ mà Hàn Lập không biết ta biết."*
>
> Câu ấy **nén** toàn bộ ngữ cảnh — Hàn Lập định bán sổ tay, sổ có cơ duyên,
> Tuyết Cơ biết còn hắn không — thành một câu trừu tượng. Người đọc **không
> biết** "một thứ" là gì, nên hai lựa chọn *"Nói cho hắn biết"* / *"Giấu"*
> không có gì để cân.

> **Cách kiểm**: đọc **câu cuối mỗi đoạn**. Nếu nó là **lời kể** (không phải
> thoại), ngắn, và mở bằng *"Ta biết…"*, *"Đó là…"*, *"Điều đó…"* → nghi ngờ.
> Hỏi: *câu này có thay được một cảnh cụ thể không?* Nếu có, viết cảnh ấy ra.
>
> **Phân biệt với câu vô hại**: *"Ta biết."* — hai chữ, là **thoại**, đúng giọng
> nhân vật. Không phải lỗi. Tool đã bỏ qua câu thoại.
>
> Chạy `python3 tools/cot-truyen/kiem_van_phong.py` — nó liệt kê mọi câu kết nghi vấn.

### 23. **Lựa chọn không đủ thông tin để cân**

Nhãn lựa chọn đúng chính tả, đúng việc, nhưng người chơi **không biết mình đang
chọn cái gì** — vì đoạn trước không nói ra nội dung, hậu quả, hay vật liên quan.

> **Ca thật (2026-11-17)**: `c2_p12` cho chọn *"Nói cho hắn biết sách viết gì"*
> / *"Giấu, chưa nói"* — trong khi đoạn chỉ nói *"cuốn sách này chưa mở hết"*.
> Người chơi không biết sách viết gì, nên không biết nói ra thì được gì, mất gì.

> **Cách kiểm**: đọc nhãn, rồi hỏi *"dựa vào đoạn này, ta có đủ để chọn không?"*
> Nếu phải đoán → đoạn thiếu thông tin, **không phải nhãn sai** (#10 lo nhãn sai).
>
> Chạy `python3 tools/cot-truyen/kiem_van_phong.py` — nó báo nhãn nhắc tới vật chưa từng
> xuất hiện trong chương.

### 24. Đoạn kể **việc không hề xảy ra** (bịa chi tiết)

Người viết thêm một sự việc nghe hợp lý nhưng **trái với đoạn trước**. Khác #1
(nhắc thứ chưa gặp) và #9 (vật từ hư không): ở đây là **một sự việc có thật
trong lời kể, nhưng chưa từng xảy ra trong truyện**.

> **Ca thật (2026-11-17)**: `c2_d15` viết *"cuốn sách ố **mua được ở quầy bên
> kia**"*. Sai — `c2_d08` và `c2_d13` nói rõ sách là **di vật Mạc Đại Phu**,
> Hàn Lập mang từ Mạc phủ. Cả chương **không có** cảnh mua sách.

> **Cách kiểm**: mỗi sự việc trong đoạn phải truy được về một đoạn trước **có
> kể sự việc ấy**. Không truy được → hoặc bỏ, hoặc viết đoạn gieo trước.
>
> Chạy `python3 tools/cot-truyen/kiem_hai_nhanh.py` để bắt trường hợp nặng hơn: **hai nhánh
> dùng chung một cảnh** (quy tắc phụ "Hai dòng thời gian").

---

## Quy tắc phụ (đã chốt, không nằm trong 20 nhưng phải theo)

| Quy tắc | Nội dung |
|---|---|
| **Hai nguồn** | Sửa `game/...` **và** `docs/game/...`; md5 phải khớp |
| **Hai dòng thời gian** | Nhánh `tan_tu` (`c*_d*`) và `mon_phai` (`c*_p*`) **không bao giờ đối chiếu chéo, không dùng chung ảnh, không mượn nhân vật** |
| **Mỗi cảnh một ảnh** | Không ảnh nào gánh hai đoạn khác cảnh |
| **Ngoại lệ duy nhất** | Chỗ **cố ý gộp nhánh** phải khai `ke_theo_su_kien` để tách lời kể |

---

## Cách dùng (quy trình bắt buộc)

1. Viết / sửa đoạn văn.
2. Chạy đối chiếu **24 tiêu chí** — ghi ra giấy nháp cái nào đã kiểm.
3. Chạy `python3 tools/cot-truyen/kiem_tuyet_doi.py` (câu tuyệt đối, #21) +
   `python3 tools/cot-truyen/kiem_noi_tiep.py` (nối tiếp) +
   `python3 tools/cot-truyen/kiem_van_phong.py` (câu kết trừu tượng #22, lựa chọn thiếu
   thông tin #23) + `python3 tools/cot-truyen/kiem_hai_nhanh.py` (hai nhánh trùng cảnh).
4. Chạy test Python + JS.
5. Kiểm md5 hai nguồn.
6. Ghi nhật ký `tai-lieu/NHAT-KY.md` (mới nhất trên cùng, **kèm số đo cụ thể**).

> **Sửa 2026-11-17**: bước 3 trước đây bắt chạy `tools/kiem_chuong.py` — tệp này
> **chưa từng tồn tại** (`git log --all` rỗng). Chỉ có `Engine.kiem_chuong()` bên
> JS, và nó chỉ kiểm mã trùng, không kiểm nội dung. Đã thay bằng
> `tools/cot-truyen/kiem_tuyet_doi.py`.
