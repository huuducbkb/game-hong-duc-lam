# Bộ tiêu chí (luật) khi viết cốt truyện

> **Tệp gốc:** đổi tên từ `tai-lieu/20-TIEU-CHI.md` ngày 2026-12-20 — giữ 24 tiêu chí cũ, thêm Nhóm D #25–#32.
>
> **Bắt buộc:** trước khi trình sếp bất kỳ đoạn văn mới hoặc đoạn sửa nào, phải tự đối chiếu đủ các tiêu chí dưới đây và ghi rõ đã kiểm những mục nào.

Ba mức lỗi logic: **NẶNG** (phải sửa, sai logic/sự thật) · **VỪA** (nên sửa, khó hiểu/lệch giọng) · **NHẸ** (sửa nếu tiện, gọn chữ).
Cộng thêm **Nhóm D (Tiêu chí nghệ thuật & mạch truyện — bổ sung mới)** giúp các AI khác giữ đồng đều chất lượng văn phong *Phàm Nhân Tu Tiên*.

---

## A. Nhóm NẶNG — sai sự thật trong truyện (phải sửa)

### 1. Người kể nhắc thứ mình **chưa từng gặp** trong nhánh này
Nhắc một nhân vật / sự việc mà nhánh đang chơi không đi qua.
> **Cách kiểm**: mỗi tên riêng / sự việc trong đoạn phải truy được về một đoạn **trước đó trong cùng nhánh**.

### 2. Hành động **không có tiền đề** (làm mà chưa có lý do)
"Đứng dậy" khi cả cảnh đang đứng. "Rút đao" khi chưa từng có đao.
> **Cách kiểm**: đọc đoạn **liền trước** và xác nhận tư thế / vật trong tay khớp.

### 3. Đếm hoặc đo **lệch với dữ kiện đã nêu**
Số người chết, số ngày, số linh thạch, số đời chủ kiếm — phải khớp mọi chỗ đã nói.
> **Cách kiểm**: grep con số đó trong toàn chương, so lại.

### 4. Nhân vật **nói/biết điều họ không thể biết**
Tuyết Cơ phong ấn ngàn năm mà biết chuyện chưa xảy ra; Hàn Lập còn là phàm nhân mà cảm nhận được ngọc cốt.
> **Cách kiểm**: hỏi *"nhân vật này có mặt ở đó không? có giác quan đó không?"*

### 5. Nhân vật **tự giới thiệu / tự kể lại lần hai**
Đã nói ở đoạn trước rồi nói lại y hệt.
> **Cách kiểm**: grep tên nhân vật, đọc các đoạn trước có mặt họ.

### 6. **Thứ trừu tượng / mơ hồ** đứng thay cho chi tiết cụ thể
"Thứ gì đó mềm", "một cảm giác lạ", "có gì đó".
> **Cách kiểm**: gặp *"gì đó"* / *"thứ gì"* / *"ai đó"* → thay bằng vật cụ thể hoặc bỏ câu.

### 7. **Than vãn về thứ mình chưa từng cho**
Tiếc một ân huệ chưa làm, buồn vì không ai nhớ ơn khi không cứu ai.
> **Cách kiểm**: mỗi câu *"không ai… ta"* → hỏi *"ta đã làm gì để đáng được vậy?"*

### 8. **Hai nhánh dùng chung một câu kể** trong khi việc đã xảy ra khác hẳn
Nhánh A làm một việc, nhánh B làm việc khác, rồi cả hai đổ thẳng vào một đích `den` hoặc một đoạn kể y hệt → lựa chọn mất giá trị.
> **Cách kiểm**: hai lựa chọn trong cùng một đoạn **không được trùng `den`**. Muốn hội tụ về đích chung thì mỗi lựa chọn phải đi qua **một cảnh riêng (tối thiểu 300 ký tự, mở đầu trung tính)** trước rồi mới nối vào đích chung.

### 21. Nhân vật khẳng định một **sự thật của thế giới** trái với thiết lập
Khác #4 (*có mặt/có giác quan không?*). #21 hỏi *"mệnh đề có đúng với thế giới trong `tai-lieu/CANON-THE-GIOI.md` không?"*.
> **Cách kiểm**: gặp câu so sánh tuyệt đối (*"chưa từng thấy… như thế này"*, *"… nhất ta từng"*, *"lần đầu tiên"*, *"duy nhất"*) thì truy về bảng thiết lập thế giới và chạy `python3 tools/cot-truyen/kiem_tuyet_doi.py`.

---

## B. Nhóm VỪA — khó hiểu, lệch giọng (nên sửa)

### 9. Vật phẩm **xuất hiện từ hư không**
Đoản đao, vò nước, bùa chú có mặt trong cảnh mà chưa từng được nhắc/nhặt/mua.

### 10. Nhãn lựa chọn **không khớp** việc thực làm
Nhãn ghi "nhặt lá" mà đoạn kể làm "bó thuốc".

### 11. Câu hỏi của NPC **bị bỏ lơ**
NPC hỏi một câu, đoạn sau người kể làm việc khác, không trả lời hoặc không giải thích lý do im lặng.

### 12. **Lặp hành động / lặp câu** giữa hai đoạn liền nhau
"Đứng dậy", "gật đầu" hoặc một hình ảnh đặc trưng lặp liên tiếp hai đoạn.

### 13. **Lặp một cụm từ đặc trưng** quá nhiều lần trong chương
Ví dụ lặp *"ngồi bệt xuống bậc đá"*, *"như một thanh kiếm"* ở nhiều cảnh khác nhau.

### 14. **Sai nghề / sai thân phận nhân vật**
Đối chiếu `game/xuat_than.json` + `game/tinh_cach.json`.

### 15. **Sai giọng nhân vật** so với hồ sơ tính cách
- **Hàn Lập**: điềm đạm, xem lợi ích thực tế là trên hết, cẩn thận, không khoe khoang, câu ngắn, đều, không đùa, không mỉa.
- **Tuyết Cơ**: giọng nền ngọt ngào, thở nhẹ, hay trêu, lả lơi có chủ đích; khi dạy hoặc chiến đấu mới lạnh, ngắn, dứt khoát.
> **Cách kiểm**: mở `game/tinh_cach.json`, so `cach_noi` + `kieng`.

### 16. **Ẩn dụ sai chiều** hoặc dùng cụm dành cho cảnh khác
"Tim ta thắt lại" là cụm cho mất mát, không dùng cho sợ bị lộ.

### 17. **Thiếu chủ thể / thiếu ai làm**
Câu không rõ ai làm gì.

### 18. **Nhảy thời gian / nhảy cảnh không báo**
Từ đêm sang sáng, từ đang giao chiến sang nửa tháng sau trong động phủ mà không có câu chuyển hoặc cảnh giải quyết trận đánh ở giữa.

---

## C. Nhóm NHẸ — gọn chữ, rõ nghĩa (sửa nếu tiện)

### 19. **Từ lặp trong một đoạn** quá dày
Cùng một từ 3–4 lần trong 5 câu.

### 20. **Câu thừa, không mang thông tin**
Câu chỉ để kéo dài, không thêm hình ảnh, tâm lý hay hàm ý.

### 22. Câu kết đoạn là **tóm tắt trừu tượng** thay cho cảnh cụ thể
Đọc câu cuối mỗi đoạn — nếu là lời kể trừu tượng mở bằng *"Ta biết…"*, *"Đó là…"*, *"Điều đó…"* nén cả ngữ cảnh → viết cảnh cụ thể ra.

### 23. **Lựa chọn không đủ thông tin để cân**
Người đọc dựa vào đoạn ngay trước phải hiểu được mình đang chọn đánh đổi cái gì.

### 24. Đoạn kể **việc không hề xảy ra** (bịa chi tiết)
Mỗi sự việc nhắc lại phải truy được về đoạn trước có kể sự việc ấy.

> *Kiểm cứng bắt buộc:* Mọi cụm `"đúng như [NPC] nói / dự đoán / dặn / bảo"` phải truy được đúng câu thoại verbatim của NPC đó ở đoạn trước — không thấy thì **FAIL** (xoá hoặc bổ sung câu thoại trước).

---

## D. Nhóm NÂNG CAO — tiêu chí nghệ thuật & giữ giọng (đề xuất bổ sung cho AI)

> *Mục tiêu: 24 tiêu chí trên bắt rất tốt lỗi logic (tránh viết **sai**), nhưng chưa dạy AI cách viết **hay** kiểu Phàm Nhân Tu Tiên. 6 tiêu chí dưới đây khóa kỹ thuật kể chuyện để bất kỳ AI nào cũng viết ra văn có chiều sâu, không bị "khô như báo cáo" hay "kịch quá đà".*

### 25. **Cái giá cụ thể cho mỗi lựa chọn** (Không có bữa trưa miễn phí)
Trong tu tiên hắc ám, mọi lựa chọn đều phải đánh đổi: mất tiền, lộ vết tích, nợ ân tình, mang sát khí, hay chịu thiệt trước mắt để giữ an toàn. Tuyệt đối tránh kiểu "chọn A vừa giàu vừa an toàn vừa được khen".

### 26. **Tỷ lệ "kể bằng hành động – giác quan" thay vì giải thích cảm xúc**
Tránh viết trực tiếp *"ta rất sợ"*, *"hắn rất gian xảo"*, *"không khí rất căng thẳng"*. Thay bằng **1 chi tiết nhìn thấy / nghe thấy / ngửi thấy**: ngón tay kẹp sẵn phù trong tay áo, mùi hỏa dầu mới pha, nhịp thở dừng nửa giây.

> *Kiểm cứng bắt buộc:* Cảnh giao chiến, ám sát hoặc cướp đồ **cấm** dùng các cụm né cảnh như `"ra tay dứt khoát"`, `"trận chiến khép lại chóng vánh"`, `"kết thúc gọn gàng"`. Bắt buộc tả đủ **3 nhịp**: (1) cách tiếp cận & chiêu thức ra đòn, (2) phản ứng/kháng cự của đối phương, (3) kết cục (chết/ngất/trốn) và cách thu vật phẩm.

### 27. **Mỗi đoạn có 1 "mỏ neo" không khí + 1 chuyển động thế cờ**
Không cần dài dòng, mỗi cảnh kể nên làm đủ 2 việc:
- Đầu cảnh: 1 chi tiết thời tiết/ánh sáng/mùi/âm thanh đúng bối cảnh (sương lạnh, bùn ẩm, mùi máu tanh...).
- Cuối cảnh: tình thế phải *dịch chuyển* (có rủi ro mới, thông tin mới, hoặc sức ép buộc người chơi ra quyết định).

### 28. **Nhịp câu theo cảm xúc (cắt câu khi nguy cấp)**
- Cảnh dò xét / tu luyện / suy tính: câu dài vừa, tiết tấu chậm, nhiều lớp quan sát.
- Cảnh phục kích / phản bội / giao đấu: **rút ngắn câu**, ưu tiên động từ mạnh, bỏ tính từ thừa để tạo tốc độ và sức căng.

### 29. **Lựa chọn tạo khác biệt thật về *nhịp* chứ không chỉ đổi chữ**
Khi viết cặp cảnh tách nhánh (để tuân thủ #8), hai cảnh phải khác nhau rõ ở **ít nhất 1 trong 3 thứ**: (a) thông tin nhận được, (b) cái giá / vết tích để lại, hoặc (c) thái độ của NPC với người chơi. Tránh viết 2 cảnh dài 300 chữ nhưng giống hệt nhau về ý.

### 30. **Kèm cặp ví dụ ĐẠT / CHƯA ĐẠT trong tài liệu (Few-shot Anchor)**
Mỗi AI đọc luật trừu tượng vẫn hay trôi văn phong. Trong tài liệu mẫu văn phong (`tai-lieu/MAU-VAN-PHONG.md`), luôn giữ ít nhất 2–3 cặp *"Viết dở → Viết đạt"* lấy thẳng từ lỗi thật của dự án (như ca `c1_d14a`, `c2_p06`, `c3_a01b`). Khi giao việc cho AI khác, bắt buộc đọc cặp mẫu này trước khi viết.

### 31. **Hợp đồng đầu–cuối ở điểm gộp nhánh**
Khi nhiều nhánh cùng đổ về một đoạn gộp, câu cuối của **mỗi nhánh** phải chốt cùng một trạng thái tối thiểu: vị trí, người còn sống/chết, vật đang giữ, dấu vết để lại. Câu mở đầu đoạn gộp chỉ được dùng những sự thật chung đó, mở trung tính (thời gian, không gian, trạng thái) rồi mới đi tiếp; **không** tóm tắt riêng hành động của một nhánh, không nhắc chi tiết chỉ nhánh kia mới có.
> **Cách kiểm:** đọc câu cuối từng nhánh + câu đầu đoạn gộp. Nếu đoạn gộp kể lại một trận đánh cụ thể mà nhánh khác không làm theo cách đó → sai. Nếu một nhánh kết ở trạng thái khác (còn địch sống, chưa lấy túi, chưa xoá dấu) mà đoạn gộp vẫn mở như nhau → sai.

### 32. **Ba lớp không gian của cảnh (địa hình – giác quan – khí tức)**
Mỗi cảnh địa điểm hoặc cao trào phải dựng đủ ba lớp:
1. **Địa hình & kiến trúc:** chất liệu, độ cao, lối đi, vật cản, hướng gió và hướng sáng.
2. **Giác quan:** ánh sáng, mùi, âm thanh, nhiệt độ và cảm giác trên da thịt.
3. **Khí tức & quy củ ngầm:** ai được đứng đâu, ai kiểm soát không gian, điều gì không được nói lớn.
Không được thay ba lớp này bằng câu chung chung ("khung cảnh hùng vĩ", "không khí ngột ngạt") mà không có vật thể hoặc giác quan neo cụ thể.

---

## Quy tắc phụ (bắt buộc theo)

| Quy tắc | Nội dung |
|---|---|
| **Hai nguồn** | Sửa `game/...` **và** `docs/game/...`; md5 phải khớp |
| **Hai dòng thời gian** | Nhánh `tan_tu` và `mon_phai` không đối chiếu chéo, không dùng chung ảnh, không mượn nhân vật |
| **Mỗi cảnh một ảnh** | Không ảnh nào gánh hai đoạn khác cảnh |
| **Không Hệ Thống** | Tuyệt đối không đưa Hệ Thống, bảng chỉ số ảo hay giọng "kỹ năng/thông báo hệ thống" vào lời kể |
| **Ngoại lệ duy nhất** | Chỗ cố ý gộp nhánh phải khai `ke_theo_su_kien` để tách lời kể |

---

## Quy trình kiểm bắt buộc

1. Viết / sửa đoạn văn.
2. Tự đối chiếu **32 tiêu chí** (A: #1–#8, #21 · B: #9–#18 · C: #19, #20, #22–#24 · D: #25–#32).
3. Chạy bộ script kiểm tự động:
   - `python3 tools/cot-truyen/kiem_tuyet_doi.py` (câu tuyệt đối, #21)
   - `python3 tools/cot-truyen/kiem_noi_tiep.py` (nối tiếp, #18)
   - `python3 tools/cot-truyen/kiem_van_phong.py` (câu kết trừu tượng #22, lựa chọn thiếu thông tin #23)
   - `python3 tools/cot-truyen/kiem_hai_nhanh.py` (trùng cảnh / trùng đích, #8)
4. Chạy test Python + JS (`node game/_test_engine.js`).
5. Kiểm md5 hai nguồn (`game/` và `docs/game/`).
6. Ghi nhật ký `tai-lieu/NHAT-KY.md` (mới nhất trên cùng, **kèm số đo cụ thể**).
