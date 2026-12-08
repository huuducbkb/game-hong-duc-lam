# Các hệ thống trong tu tiên giới — Hồng Đức Tu Tiên Lộ

> Trạng thái: **bản nháp thiết kế**, chưa sửa code game.
> Phạm vi trước mắt: Chương 2, đoạn `c2_p10` — lựa chọn tự đánh tà tu.
> Mục tiêu: đủ rõ để làm code, đủ mở để thêm chương sau.

## 0. Quy ước trạng thái

- **ĐÃ CHỐT**: người dùng đã xác nhận.
- **ĐỀ XUẤT**: tôi đề xuất, chờ duyệt.
- **CHƯA CHỐT**: còn phải hỏi.

---

## 1. Mục tiêu

1. Phân biệt rõ **công pháp**, **võ kỹ**, **pháp thuật**.
2. Mỗi món có **cảnh giới sử dụng**, **phẩm giai**, **mức thành thục**.
3. Học một lần; nâng mức thành thục bằng linh thạch.
4. Võ kỹ tốn **thể lực**; pháp thuật tốn **linh lực**; đánh tay và Thủ không tốn.
5. Phường thị bán công pháp / võ kỹ / pháp thuật còn thiếu.
6. Trận `c2_p10` có gameplay theo lượt, tự đánh, đan dược, bùa chú.
7. Thắng trận mở **phần thưởng ẩn Chương 2**; mọi trạng thái khác khoá.

---

## 2. Thuật ngữ

| Thuật ngữ | Nghĩa |
|---|---|
| Công pháp | Pháp môn hấp thu linh khí, tăng tu vi và chỉ số. Không dùng trong trận. |
| Võ kỹ | Chiêu đánh cận chiến. Dùng trong trận, tốn thể lực. |
| Pháp thuật | Chiêu phép. Dùng trong trận, tốn linh lực. |
| Cảnh giới | Cấp độ tu luyện: Luyện Khí, Trúc Cơ, Kết Đan… |
| Phẩm giai | Chất lượng kỹ năng: Hoàng → Huyền → Địa → Thiên. |
| Mức thành thục | Độ luyện thành: Sơ → Tiểu → Đại → Viên mãn. |
| Thể lực | Tài nguyên riêng cho võ kỹ; khác sinh lực. |
| Linh lực | Tài nguyên riêng cho pháp thuật. |

---

## 3. Ba nhóm kỹ năng — ĐÃ CHỐT

Tách riêng:

1. **Công pháp**
   - Tu luyện.
   - Không hiện trong màn trận.
   - Tăng tu vi và chỉ số theo từng món.

2. **Võ kỹ**
   - Chiến đấu cận chiến.
   - Hiện trong tab Kỹ năng và màn trận.
   - Tốn thể lực.

3. **Pháp thuật**
   - Chiến đấu bằng phép.
   - Hiện trong tab Kỹ năng và màn trận.
   - Tốn linh lực.

---

## 4. Ba trục của một kỹ năng — ĐÃ CHỐT

Mỗi món có:

1. **Cảnh giới sử dụng** — Luyện Khí, Trúc Cơ, Kết Đan…
2. **Phẩm giai** — Hoàng, Huyền, Địa, Thiên.
3. **Mức thành thục** — Sơ, Tiểu, Đại, Viên mãn.

Không có số cấp 1–9.

Ví dụ:

> Hỏa Cầu Thuật — dùng cho Luyện Khí kỳ, phẩm giai Hoàng, mức thành thục Sơ.

Kỹ năng có cảnh giới tối thiểu. Ví dụ `Ngự Kiếm Phi Hành` phải Trúc Cơ mới học; Luyện Khí không học được.

---

## 5. Chỉ số dùng chung — ĐỀ XUẤT

Người chơi, NPC, kẻ thù dùng chung bảng nhân vật.

Chỉ số hiện có:

- Sinh lực
- Linh lực
- Thần niệm
- Tấn công
- Phòng thủ
- Tốc độ
- Bạo kích
- Chí mạng
- Xuyên giáp
- Hệ tấn công / kháng hệ

Bổ sung:

- **Thể lực** — tài nguyên dùng võ kỹ.

Phân biệt:

| Loại | Vai trò | Có chỉ số/kỹ năng? | Có AI trận? |
|---|---|---|---|
| Người chơi | Điều khiển | Có | Không |
| NPC | Đối thoại, quan hệ, nhiệm vụ, bán hàng, truyền công | Có | Không, trừ khi cốt truyện cho |
| Kẻ thù | Chiến đấu | Có | Có |

---

## 6. Thể lực và linh lực — ĐÃ CHỐT CƠ CHẾ HỒI

Đã chốt:

- Thể lực là chỉ số riêng, khác sinh lực.
- Chỉ võ kỹ tốn thể lực.
- Pháp thuật tốn linh lực.
- Đánh tay và Thủ không tốn.
- Hết thể lực vẫn đánh tay được.
- Hồi theo **phương án B**: nghỉ / đả tọa / qua ngày.
- Không hồi đầy sau trận; muốn hồi phải nghỉ, đả tọa hoặc tiêu ngày.

Đề xuất mức hồi (số cụ thể có thể chỉnh):

| Nguồn hồi | Linh lực | Thể lực |
|---|---:|---:|
| Nghỉ 1 ngày | +50% max | +50% max |
| Đả tọa | +20% max | +20% max |
| Mỗi ngày trôi qua trong động phủ | +10% max | +10% max |
| Đột phá cảnh giới | Hồi đầy | Hồi đầy |

Hiện trạng linh lực trong code:

- Khởi đầu 8–10.
- Mỗi lần đột phá: `max += 4`, hồi đầy.
- Chưa có cơ chế tiêu hao.
- Chưa có cơ chế hồi ngoài đột phá.
- Chưa dùng trong chiến đấu.

Ghi chú: khi thêm pháp thuật, pháp thuật sẽ tiêu hao linh lực; cơ chế hồi linh lực và thể lực dùng chung bảng trên.

---

## 7. Công pháp — ĐỀ XUẤT

### 7.1. Danh sách hiện có

| Món | Phẩm | Cảnh giới | Nguồn |
|---|---|---|---|
| Hô hấp pháp | Hoàng | Luyện Khí | Mặc định; đề xuất không bán |
| Hợp Hoan hô hấp pháp | Huyền | Luyện Khí | Tuyết Cơ truyền, **không bán** |
| Thanh Tâm Quyết | Hoàng | Luyện Khí | Phường thị |
| Tụ Linh Quyết | Hoàng | Luyện Khí | Phường thị |
| Huyền Thủy Quyết | Huyền | Luyện Khí | Phường thị |

### 7.2. Chỉ số mỗi bậc — ĐỀ XUẤT

Cộng dồn theo bậc:

| Công pháp | Mỗi bậc tăng |
|---|---|
| Hô hấp pháp | +1 linh lực max, +1 thể lực max, +2% tu vi khi đả tọa |
| Hợp Hoan hô hấp pháp | +2 linh lực max, +2 thể lực max, +5% tu vi khi đả tọa, +1 sinh lực max |
| Thanh Tâm Quyết | +1 thần niệm, +1 linh lực max, +2% tu vi khi đả tọa |
| Tụ Linh Quyết | +2 linh lực max, +1 thể lực max, +3% tu vi khi đả tọa |
| Huyền Thủy Quyết | +2 linh lực max, +2 thể lực max, +1 sinh lực max, +4% tu vi khi đả tọa |

Ví dụ `Hô hấp pháp` ở Viên mãn:

- +4 linh lực max
- +4 thể lực max
- +8% tu vi đả tọa

Ghi chú: `Hô hấp pháp` là công pháp mặc định; đề xuất không bán. Các món còn lại (trừ `Hợp Hoan`) bán ở phường thị.

---

## 8. Võ kỹ — ĐỀ XUẤT

### 8.1. Danh sách

| Món | Phẩm | Cảnh giới | Ghi chú |
|---|---|---|---|
| Thất Huyền quyền | Hoàng | Luyện Khí | Bỏ bản `Thất Huyền quyền nhập môn` |
| Lưu Vân Chưởng | Hoàng | Luyện Khí | Mẫu bổ sung |
| Phá Sơn Quyền | Hoàng | Luyện Khí | Mẫu bổ sung |

Đã chốt:

- Bỏ `Thất Huyền quyền nhập môn`.
- Chỉ còn `Thất Huyền quyền`.
- Nhân vật khởi đầu không có.
- Ai chọn đúng nhánh chương 1 thì học.
- Ai không học thì mua ở phường thị.

### 8.2. Hiệu ứng — ĐỀ XUẤT

| Võ kỹ | Bậc | Sát thương | Thể lực | Linh lực |
|---|---|---:|---:|---:|
| Thất Huyền quyền | Sơ | ×1.2 | 5 | 0 |
| Thất Huyền quyền | Tiểu | ×1.4 | 6 | 0 |
| Thất Huyền quyền | Đại | ×1.6 | 7 | 0 |
| Thất Huyền quyền | Viên mãn | ×1.8 | 8 | 0 |
| Lưu Vân Chưởng | Sơ | ×1.1 | 4 | 0 |
| Lưu Vân Chưởng | Tiểu | ×1.2 | 5 | 0 |
| Lưu Vân Chưởng | Đại | ×1.3 | 6 | 0 |
| Lưu Vân Chưởng | Viên mãn | ×1.4 | 7 | 0 |
| Phá Sơn Quyền | Sơ | ×1.3 | 6 | 0 |
| Phá Sơn Quyền | Tiểu | ×1.5 | 7 | 0 |
| Phá Sơn Quyền | Đại | ×1.7 | 8 | 0 |
| Phá Sơn Quyền | Viên mãn | ×1.9 | 9 | 0 |

Ghi chú: võ kỹ không tốn linh lực; chỉ tốn thể lực.

---

## 9. Pháp thuật — ĐỀ XUẤT

5 mẫu cho Chương 2, cảnh giới Luyện Khí:

| Tên | Phẩm | Hệ | Tác dụng | Linh lực | Học |
|---|---|---|---:|---:|---:|
| Hỏa Cầu Thuật | Hoàng | Hỏa | Sát thương 1.2× công | 3 | 10 |
| Băng Châm Thuật | Hoàng | Băng | Sát thương 1.0× + giảm tốc 2 hiệp | 3 | 10 |
| Lôi Điện Thuật | Huyền | Lôi | Sát thương 1.6× công | 5 | 25 |
| Thổ Giáp Thuật | Hoàng | Thổ | +30% phòng thủ 2 hiệp | 2 | 10 |
| Hồi Xuân Thuật | Hoàng | Mộc | Hồi 20% máu | 4 | 12 |

Đã chốt: 5 mẫu này ổn.

---

## 10. Giá học và nâng cấp — ĐỀ XUẤT

### 10.1. Bảng giá theo phẩm

| Phẩm | Học | Sơ → Tiểu | Tiểu → Đại | Đại → Viên mãn |
|---|---:|---:|---:|---:|
| Hoàng | 10 linh thạch | 10 | 25 | 60 |
| Huyền | 25 | 20 | 50 | 120 |
| Địa | 60 | 40 | 100 | 240 |
| Thiên | 150 | 80 | 200 | 480 |

### 10.2. Áp dụng

| Món | Loại | Phẩm | Học | Nâng cấp |
|---|---|---|---:|---:|
| Hô hấp pháp | Công pháp | Hoàng | Không bán | 10 / 25 / 60 |
| Hợp Hoan hô hấp pháp | Công pháp | Huyền | Không bán | 20 / 50 / 120 |
| Thanh Tâm Quyết | Công pháp | Hoàng | 10 | 10 / 25 / 60 |
| Tụ Linh Quyết | Công pháp | Hoàng | 10 | 10 / 25 / 60 |
| Huyền Thủy Quyết | Công pháp | Huyền | 25 | 20 / 50 / 120 |
| Thất Huyền quyền | Võ kỹ | Hoàng | 10 | 10 / 25 / 60 |
| Lưu Vân Chưởng | Võ kỹ | Hoàng | 10 | 10 / 25 / 60 |
| Phá Sơn Quyền | Võ kỹ | Hoàng | 10 | 10 / 25 / 60 |
| Hỏa Cầu Thuật | Pháp thuật | Hoàng | 10 | 10 / 25 / 60 |
| Băng Châm Thuật | Pháp thuật | Hoàng | 10 | 10 / 25 / 60 |
| Lôi Điện Thuật | Pháp thuật | Huyền | 25 | 20 / 50 / 120 |
| Thổ Giáp Thuật | Pháp thuật | Hoàng | 10 | 10 / 25 / 60 |
| Hồi Xuân Thuật | Pháp thuật | Hoàng | 12 | 10 / 25 / 60 |

Đã chốt:

- Nâng ngay trong tab Kỹ năng.
- Không tốn ngày.
- Không thất bại.

---

## 11. Phường thị — ĐỀ XUẤT

Thêm nhóm hàng:

- **CÔNG PHÁP**
- **VÕ KỸ**
- **PHÁP THUẬT**

Quy tắc:

- Món chưa học: hiện giá, bấm mua là học ngay.
- Món đã học: hiện “đã học”, không bán lại.
- `Hợp Hoan hô hấp pháp`: không bán.
- Mua bằng linh thạch.
- Không tốn ngày.

---

## 12. Chiến đấu — ĐỀ XUẤT

### 12.1. Màn trận

- Thanh máu địch.
- Thanh máu ngươi.
- Thanh linh lực.
- Thanh thể lực.
- Hiệp hiện tại.
- Nhật ký đầy đủ, cuộn được.

### 12.2. Hành động

- Đánh tay — không tốn.
- Thủ — giảm 50% sát thương hiệp đó, hồi 1 linh lực.
- Võ kỹ — tốn thể lực.
- Pháp thuật — tốn linh lực.
- Đan dược — dùng mất một lượt, mất vật phẩm.
- Bùa chú — dùng mất một lượt, mất vật phẩm.
- Tự đánh — bấm lần 1 chạy từng hiệp; bấm lần 2 dừng.
- Rút lui — tính như thua; hiện Đánh lại / Đi tiếp.

### 12.3. Tự đánh

Thứ tự ưu tiên đề xuất:

1. Uống đan khi máu thấp.
2. Dùng bùa nếu có.
3. Dùng pháp thuật / võ kỹ nếu đủ tài nguyên.
4. Đánh tay.

Tự đánh dùng đan/bùa là mất thật. Nếu thua rồi Đánh lại, trạng thái được hoàn về trước trận.

### 12.4. Kẻ thù — ĐÃ CHỐT

Kẻ thù cũng có kỹ năng, bùa chú và đan dược.

Với `ta_tu_tang8` ở `c2_p10`:

- Có đòn đánh thường.
- Có một tấm bùa gây sát thương đầu trận.
- Có đan hồi máu dùng khi máu thấp.
- Có thể có võ kỹ / pháp thuật nếu dữ liệu khai báo.
- AI ưu tiên: đan khi máu thấp → bùa/kỹ năng nếu có → đánh thường.

Công thức sát thương dùng chung cho đánh tay, võ kỹ và pháp thuật:

- Công × hệ số kỹ năng × khắc hệ × phòng thủ địch.

---

## 13. Phần thưởng ẩn — ĐÃ CHỐT

- Nằm trong bảng Hệ thống, ngay dưới nút **🧘 Vào động phủ**.
- Bấm mở **khung riêng** giống màn Động phủ.
- Hiện từ Chương 2.
- Nội dung để trống cho người dùng thiết kế sau.
- Trạng thái:
  - **MỞ**: đã thắng trận.
  - **KHOÁ**: chưa thắng, thua, rút lui, hoặc chưa tới cảnh chiến đấu.
- Thua rồi đi tiếp: khoá **vĩnh viễn**, quay lại cũng không mở.

Khung đề xuất:

```
PHẦN THƯỞNG ẨN
Chương 2 — Khe núi tối

Trạng thái: MỞ / KHOÁ
Nội dung: (để trống)

[← Quay lại động phủ]
```

---

## 14. NPC và kẻ thù — ĐÃ CHỐT

Dùng chung bảng nhân vật.

Khác:

- `loai`: `nguoi_choi` / `npc` / `ke_thu`.
- Hành vi:
  - NPC: đối thoại, quan hệ, nhiệm vụ, bán hàng, truyền công.
  - Kẻ thù: AI, hành động trận, loot, mục tiêu.

Cùng có:

- Chỉ số.
- Công pháp.
- Võ kỹ.
- Pháp thuật.
- Túi đồ.
- Bùa chú và đan dược.

Kẻ thù dùng được kỹ năng, bùa chú, đan dược trong trận. NPC chỉ dùng khi cốt truyện cho phép.

---

## 15. UI — ĐỀ XUẤT

### 15.1. Tab Kỹ năng

```
KỸ NĂNG

CÔNG PHÁP — TU LUYỆN
[Hô hấp pháp]
[Hợp Hoan hô hấp pháp]

VÕ KỸ — CHIẾN ĐẤU
[Thất Huyền quyền]

PHÁP THUẬT — CHIẾN ĐẤU
[Hỏa Cầu Thuật]
...
```

Mỗi món có:

- Tên.
- Phẩm giai.
- Mức thành thục.
- Mô tả.
- Nút **Nâng cấp** nếu chưa Viên mãn.

### 15.2. Màn trận

```
⚔ Tà tu cầm đầu · Luyện Khí tầng 8

Địch   ██████████░░  96/135
Ngươi  ███████░░░░░  72/108
Linh lực ████░░░░░░   5/10
Thể lực  ██████░░░░   6/10
Hiệp 3

NHẬT KÝ TRẬN — đầy đủ
...

[Đánh] [Thủ] [Võ kỹ] [Pháp thuật]
[Đan] [Bùa] [Tự đánh] [Rút lui]
```

---

## 16. Lưu save — ĐỀ XUẤT

Thêm vào trạng thái:

```js
the_luc: { hien: 10, max: 10 }
cong_phap: {
  ho_hap_phap: "so",
  hop_hoan_ho_hap_phap: "so",
  thanh_tam_quyet: "so",
  tu_linh_quyet: "so",
  huyen_thuy_quyet: "so"
}
vo_ky: {
  that_huyen_quyen: "so",
  luu_van_chuong: "so",
  pha_son_quyen: "so"
}
phap_thuat: {
  hoa_cau_thuat: "so",
  bang_cham_thuat: "so",
  loi_dien_thuat: "so",
  tho_giap_thuat: "so",
  hoi_xuan_thuat: "so"
}
phan_thuong_an: {
  "2": "khoa" // "mo" | "khoa"
}
```

Ghi chú: đây là schema đề xuất, chưa phải code cuối.

---

## 17. Đã chốt

- [x] Tách 3 nhóm: Công pháp / Võ kỹ / Pháp thuật.
- [x] 4 phẩm giai: Hoàng – Huyền – Địa – Thiên.
- [x] 4 mức thành thục: Sơ – Tiểu – Đại – Viên mãn.
- [x] Không có số cấp 1–9.
- [x] Cảnh giới là cấp độ yêu cầu.
- [x] Bỏ `Thất Huyền quyền nhập môn`.
- [x] `Hợp Hoan hô hấp pháp` không bán.
- [x] Võ kỹ tốn thể lực; đánh tay/Thủ không tốn.
- [x] Hết thể lực vẫn đánh tay.
- [x] Nâng cấp trong tab Kỹ năng, không tốn ngày, không thất bại.
- [x] Rút lui = thua, có xác nhận, hiện Đánh lại / Đi tiếp.
- [x] Phần thưởng ẩn: chỉ thắng MỞ; còn lại KHOÁ.
- [x] Thua rồi đi tiếp: khoá vĩnh viễn.
- [x] Mục Phần thưởng ẩn hiện từ Chương 2.
- [x] NPC và kẻ thù dùng chung bảng nhân vật.
- [x] 5 pháp thuật mẫu.
- [x] Bảng giá học/nâng cấp.
- [x] Bảng công pháp tăng chỉ số.
- [x] Linh lực và thể lực hồi theo phương án B: nghỉ / đả tọa / qua ngày.
- [x] Thêm 3 công pháp mẫu và 2 võ kỹ mẫu.
- [x] Kẻ thù dùng được kỹ năng, bùa chú, đan dược.
- [x] Công thức sát thương dùng chung cho đánh tay, võ kỹ, pháp thuật.

## 18. Chưa chốt

- [ ] Mức hồi cụ thể của linh lực / thể lực (đề xuất: nghỉ 50%, đả tọa 20%, mỗi ngày 10%).
- [ ] `Hô hấp pháp` có bán ở phường thị không, hay chỉ mặc định có?
- [ ] Hiệu ứng giảm tốc / tăng phòng thủ kéo dài đúng bao nhiêu hiệp?
- [ ] Có cần hiển thị mô tả chi tiết từng bậc trong tab Kỹ năng không?
- [ ] AI kẻ thù chi tiết: khi nào dùng đan, khi nào dùng bùa, khi nào dùng kỹ năng?

## 19. Thứ tự triển khai đề xuất

1. Chốt các mục ở phần 18.
2. Thêm bảng dữ liệu: cảnh giới, phẩm giai, thành thục, công pháp, võ kỹ, pháp thuật.
3. Thêm `the_luc` vào trạng thái và UI.
4. Thêm học/nâng cấp trong tab Kỹ năng.
5. Thêm nhóm hàng ở phường thị.
6. Mở rộng engine chiến đấu: võ kỹ, pháp thuật, thể lực, tự đánh, AI kẻ thù.
7. Thêm khung Phần thưởng ẩn.
8. Kiểm thử `c2_p10`: thắng, thua, rút lui, đánh lại, mở/khoá thưởng ẩn.
9. Cập nhật save/export.
