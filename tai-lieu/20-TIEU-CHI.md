# 20 tiêu chí kiểm lỗi cốt truyện

> **Bắt buộc**: trước khi trình sếp bất kỳ đoạn văn mới hoặc đoạn sửa nào, phải
> tự đối chiếu **đủ 20 tiêu chí** dưới đây và ghi rõ đã kiểm cái nào.
> Đây là bộ tiêu chí chốt ngày 2026-11-17 (rà soát đợt 1). Trước đó bộ này
> **chỉ được nhắc tên** trong `NHAT-KY.md` / `VIEC-CAN-LAM.md` mà **không lưu
> nguyên văn** — nên phiên sau đọc repo không thấy, và lỗi cũ lặp lại
> (`c1_d14a` "cán kiếm lún vào thứ gì đó mềm", `c1_d14c` "không ai nhớ ơn ta").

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
Hàn Lập: câu ngắn, đều, không đùa, không mỉa, "hỏi là để cân người đối diện".
Tuyết Cơ: giọng lạnh, câu gọn, hay bác bỏ điều người kể đang nghĩ. Hồng Trần:
"đừng tưởng thế", "đừng lấy làm may", không gọi "chủ".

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
2. Chạy đối chiếu **20 tiêu chí** — ghi ra giấy nháp cái nào đã kiểm.
3. Chạy `python3 tools/kiem_chuong.py` + `python3 tools/kiem_noi_tiep.py`.
4. Chạy test Python + JS.
5. Kiểm md5 hai nguồn.
6. Ghi nhật ký `tai-lieu/NHAT-KY.md` (mới nhất trên cùng, **kèm số đo cụ thể**).
