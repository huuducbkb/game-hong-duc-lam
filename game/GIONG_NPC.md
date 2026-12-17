# Bảng giọng nhân vật — để prompt tiếng không tự đoán

Mỗi nhân vật có một chất giọng cố định, **kể cả nhân vật chính**. Prompt tiếng phải
ghi đúng tuổi + giới + chất giọng, nếu không công cụ tạo tiếng sẽ tự đoán và mỗi
cảnh ra một người khác.

Bảng này gồm hai loại: NPC và nhân vật chính (`nvc`). Cả hai đều có giọng riêng và
đều phải lên tiếng khi truyện có lời của họ.

| Mã | Nhân vật | Tuổi | Giới | Chất giọng | Câu tiếng Hoa |
|---|---|---|---|---|---|
| `tuyet_co` | Tuyết Cơ | **25–30** | nữ | **người phụ nữ từng trải, nhiều kinh nghiệm — giọng ngọt ngào, trong trẻo, lẳng lơ, dâm dục, thích chào mời đàn ông giống kỹ nữ lầu xanh.** Khi nghiêm túc/dạy/chiến đấu hoặc vừa tỉnh ngủ vẫn giữ chất giọng trong trẻo 25–30 tuổi, thay đổi sắc thái theo tình huống. | 我先问你——你是谁？ |
| `nvc` | Nhân vật chính (người chơi) | **18** | nam | **ấm, nhiệt huyết** — không lạnh, không khoe, nói rõ ràng. Đây là giọng người chơi nghe suốt chương, phải cùng một người ở mọi cảnh. | 多谢前辈。 |
| `kiem_linh` | Kiếm Linh (Hồng Trần) | **30** | nam | trầm, trững trạc, phẳng, băng giá, rõ, hơi vang ma quái | 若我想杀你，你碰到盒子的那一刻就已经死了。 |
| `han_lap` | Hàn Lập | **20** | nam | **lạnh lùng, đề phòng** — điềm đạm, trầm, ít lộ cảm xúc | 今晚谁都有秘密。我不问你，你也别问我。 |
| `do_tam` | Đỗ Tam | ~40 | nam | khàn, thô, lớn, chậm, có mối đe dọa dưới | 又来一只老鼠。 |
| `mac_dai_phu` | Mạc Đại Phu | ~60 | nam | già, khàn nhẹ, chậm rãi, điềm tĩnh | 你…和他们不一样。 |
| `he_thong` | Hệ thống | — | máy | vô cảm, đều như máy, không ngữ điệu | — |
| `an_may_que` | Lão ăn mày què | ~60 | nam | lẩm bẩm, khàn, thì thào | — |
| `an_may_khac` | Gã ăn mày khác | ~35 | nam | cười gằn, chua chát | （chưa lên tiếng — cảnh `cho_02` chỉ lấy lời lão què） |
| `phu_khuan_vac` | Phu khuân vác | ~35 | nam | quát to, gắt, hụt hơi | — |
| `su_huynh_to` | Sư huynh to con | ~25 | nam | oang oang, khoe khoang, độc địa | — |
| `hung_ba` | Hùng Bá | ~45 | nam | khàn, từ xa vọng lại, nặng | — |
| `de_tu_nho` | Đệ tử nhỏ | ~14 | nam | thều thào, yếu, đau | — |
| `ga_rau` | Gã râu quai nón | ~40 | nam | hạ giọng, bí mật, hào hứng | — |
| `su_huynh_thi_thao` | Sư huynh (chứng kiến) | ~25 | nam | thì thào, sửng sốt | — |
| `hai_de_tu` | Hai đệ tử luyện võ | ~20 | nam | hai người nói chuyện, một háo hức một sợ | 嘘！想死啊？ |

## Quy tắc chọn câu thoại

**Lấy lời của cả NPC và nhân vật chính.** Cảnh có lời ai nói thì prompt phải có tiếng
người đó. Riêng câu của nhân vật chính đọc bằng giọng `nvc` (nam 18, ấm, nhiệt huyết) — vẫn
là thoại thật, không bỏ.

Chỉ bỏ khi câu đó là **suy nghĩ trong đầu**, không phải lời nói ra.

Cách nhận biết trong truyện:

- Câu của NPC đứng sau dấu gạch nối có tên hoặc chức danh: `— Tuyết Cơ nói`,
  `— kiếm linh nói`, `— ông khẽ nói`, `— hắn gầm lên`.
- Câu của nhân vật chính đứng sau `— ta nói`, `— ta đáp`, `— ta quát`, `— ta hỏi`,
  hoặc nằm trong ngoặc kép ngay sau một câu kể ở ngôi thứ nhất.
  Ví dụ `“Đa tạ tiền bối,” — ta nói` → câu tiếng Hoa 「多谢前辈。」, giọng `nvc`.
- Câu không có ai dẫn, mà đứng một mình sau một dòng `*suy nghĩ*` — đó là nhân vật
  chính tự nhủ trong đầu. Bỏ, vì không ai nói ra.

Cảnh có cả NPC và nhân vật chính nói thì đưa 1–2 câu, chọn câu quan trọng hơn. Cảnh
chỉ có nhân vật chính nói thì **vẫn phải có câu của nhân vật chính** — đây là chỗ
từng bị bỏ sót, làm cảnh `vuon_thuoc_im` mất hẳn câu 「多谢前辈。」.

Nếu cảnh không có lời ai nói (chỉ tả cảnh, hoặc chỉ có suy nghĩ) thì **không thêm
thoại**. Prompt vẫn tả tiếng không gian bình thường.

**Mỗi câu phải ghi tuổi và giới của người nói.** `A woman's voice, 25 to 30` – không ghi thì máy tự đoán, mỗi cảnh ra một người khác.

## Ba giọng người dùng đã chốt

Người dùng chốt tuổi và chất giọng, dùng đúng một kiểu cho mọi cảnh:

| Vai | Cách viết trong prompt |
|---|---|
| Nhân vật chính | `A young man's voice, eighteen, warm and passionate` |
| Hàn Lập | `A young man's voice, twenty, cold and guarded` |
| Kiếm Linh | `A man's voice, thirty, deep and grave, flat and icy` |

## Tuyết Cơ – quy tắc riêng

Người dùng chốt: Tuyết Cơ là **nữ 25–30 tuổi, người phụ nữ từng trải, nhiều kinh nghiệm — giọng ngọt ngào, trong trẻo, lẳng lơ, dâm dục, thích chào mời đàn ông giống kỹ nữ lầu xanh.** Khi nghiêm túc/dạy/chiến đấu hoặc vừa tỉnh ngủ vẫn giữ chất giọng trong trẻo 25–30 tuổi, thay đổi sắc thái theo tình huống. Đây là NPC quan trọng nhất của chương một, xuất hiện trong **20 cảnh** – dùng đúng một khuôn mô tả cho tất cả, đừng mỗi cảnh một kiểu:

```
A woman's voice, 25 to 30, experienced and worldly, sweet and clear, sultry, breathy, coyly inviting and flirtatious like a courtesan
```

Biến thể theo tình huống, giữ nguyên "woman's voice, 25 to 30, experienced, sweet and clear...":

| Tình huống | Cách viết |
|---|---|
| Bình thường, trêu đùa | `experienced, sweet and clear, sultry, breathy, flirtatious, teasing` |
| Khen ngợi | `experienced, sweet and clear, flirtatious, pleased, teasing` |
| Nghiêm túc, cảnh báo | `experienced, sweet and clear, cool and displeased, the teasing gone` |
| Sốt ruột, gấp | `experienced, sweet and clear, urgent, then fading` |
| Mừng, ngạc nhiên | `experienced, sweet and clear, flirtatious, delighted, teasing` |
| Yếu, vừa tỉnh | `experienced, sweet and clear, lazy, almost fond` |
| Ngái ngủ -> kinh ngạc | `experienced, sweet and clear, groggy and sleepy at first, then suddenly pausing in genuine surprise` |
| Gấp gáp nhưng thì thầm nhỏ tiếng | `experienced, sweet and clear, urgent, hurried, barely audible hushed whisper, very low volume, close to the ear, breathy, never raised or shouted` |
| Trong lúc song tu | `experienced, sweet and clear, flirtatious, breathy, trembling, teasing` |
| Dẫn dụ, thử lòng | `experienced, sweet and clear, flirtatious, sultry, coyly inviting, deliberately seductive` |

**Lả lơi là vũ khí có chủ đích.** Khi trêu hoặc dẫn dụ: giọng chậm, thở nhẹ, kéo dài cuối câu, cười khẽ. Khi dạy hoặc chiến đấu: bỏ hẳn vẻ trêu, giọng lạnh và ngắn, nhưng vẫn giữ chất giọng trong trẻo 25–30 tuổi. Đừng viết nàng thành cô giáo lạnh suốt cảnh, cũng đừng viết thành kẻ buông thả vô não.

Không dùng `cold as ice` / `cold underneath`: chất giọng nền là ngọt ngào, trong trẻo, lẳng lơ kiểu kỹ nữ lầu xanh, cái lạnh chỉ hiện ra khi nàng nổi giận, viết bằng `the teasing gone`.

## Quy tắc diễn xuất 3 lớp cho mọi prompt có thoại

- **Lớp 1 — Trạng thái nền & chuyển biến cảm xúc**: phải ghi rõ diễn biến nếu có (vd: ngái ngủ/lờ đờ lúc đầu → khựng lại bật vẻ kinh ngạc, không chỉ ghi 1 cảm xúc phẳng).
- **Lớp 2 — Âm lượng & khoảng cách bắt buộc**: cảnh lén lút/nguy hiểm/trong đầu phải khóa rõ (`barely audible hushed whisper, very low volume, close to the ear, never raised or shouted`).
- **Lớp 3 — Nhịp nói & hơi thở**: ghi rõ tốc độ và cách nén/nhả hơi (vd: gấp gáp nhưng nén hơi, nói nhanh ngắt quãng).

## Công cụ tạo âm thanh

- Công cụ tạo âm thanh hiện dùng: **ElevenLabs Sound Effects (giới hạn tối đa 450 ký tự/prompt)**.
- Ưu tiên câu tiếng Anh súc tích, vẫn giữ đủ diễn xuất 3 lớp và câu thoại tiếng Hoa `「...」`.
