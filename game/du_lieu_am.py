"""Dữ liệu tiếng cảnh — MỖI CẢNH MỘT FILE RIÊNG.

Trước đây gom 9 nhóm, nên một file phải gánh nhiều ngữ cảnh khác nhau: tiếng
"chợ sớm lúc sạp còn đang dựng" bị dùng luôn cho "góc chợ chiều mòn mỏi". Nghe
là thấy sai. Giờ mỗi ảnh trong game có file riêng, từ khoá riêng.

Mỗi cảnh có hai bộ từ khoá, phục vụ hai việc khác nhau:
  `tim`   — cụm tiếng Anh để tìm nguồn trên thư viện âm thanh (Freesound,
            Pixabay, YouTube). Đây là thứ người ta đặt tên cho file.
  `mo_ta` — cụm tiếng Anh mô tả chính âm thanh đó, để dán vào Google khi cần
            tìm hiểu hoặc tìm nguồn khác.

Prompt tạo tiếng nằm ở `prompt_am.py` (Chương 1) và `prompt_am_ch2.py`
(Chương 2) — trang Xưởng ghép hai nguồn đó với danh sách cảnh ở đây, nên cảnh
mới phải khai ở cả hai chỗ: thiếu prompt là thẻ cảnh mất ô prompt, thiếu cảnh
là prompt mồ côi (test canh đúng).

`nhom` là đề mục trong Xưởng; Chương 2 dùng đề mục riêng khai trong
`du_lieu_am_ch2.py`. Không còn nhóm cũ làm đường lùi: cảnh chưa có file riêng
thì im, không mượn tiếng cảnh khác.

ĐỘ DÀI KHÔNG CỐ ĐỊNH. Mỗi cảnh có trường `giay` riêng: cảnh bối cảnh 10 giây,
cảnh có thoại 3–6 giây tuỳ độ dài câu nói. Trước đây mọi cảnh đều 10 giây vì
prompt nào cũng mở bằng "10-second" — rập khuôn, và âm mở cửa dài 1 giây thì
không có chỗ trong khuôn đó.
"""

import glob
import json
import os

from du_lieu_am_ch2 import CHUONG as CHUONG2, MOI_CH2, NHOM_CH2

# Độ dài mặc định cho cảnh không ghi rõ. Cảnh có thoại phải ghi `giay` riêng.
GIAY_MAC_DINH = 10

# moi: (ma, ten, nhom, anh, tim[3], mo_ta[3], mota[, giay])
MOI = [

    # ---------------- TRẬN CHIẾN ----------------

    ("cong_dong_doi_mat", "Cổng đông — đối mặt địch", "tran",
     "bc_cong_dong_doi_mat.jpg",
     ["standoff tension ambience", "facing enemy silence",
      "western gate confrontation"],
     ["tense standoff quiet ambience", "before fight tension sound",
      "two sides facing ambience"],
     "Đối mặt trước khi đánh: căng, gần như im, chỉ có gió, thở, và tiếng vải áo "
     "khẽ động. Chưa có tiếng thép — chính cái im mới là căng."),

    ("cong_dong_giau", "Cổng đông — giấu thực lực", "tran",
     "bc_cong_dong_giau.jpg",
     ["held breath tension ambience", "restrained fight ambience",
      "quiet defensive stance"],
     ["suppressed tension ambience", "controlled breathing fight sound",
      "holding back ambience"],
     "Giấu lực: tiếng đánh bị nén lại, hơi thở giữ, bước chân chậm và chắc. Không "
     "bùng nổ, nhưng nặng."),

    ("cong_dong_toan_luc", "Cổng đông — dùng toàn lực", "tran",
     "bc_cong_dong_toan_luc.jpg",
     ["full power strike ambience", "explosive impact fight sound",
      "all out attack ambience"],
     ["powerful impact ambience", "full force martial exchange",
      "explosive clash soundscape"],
     "Toàn lực: va đập mạnh, gió bị xé, đất bật, hơi thở bung ra. To nhất trong "
     "nhóm cổng đông."),

    ("cong_dong_quyen", "Cổng đông — Thất Huyền quyền", "tran",
     "bc_cong_dong_quyen.jpg",
     ["martial arts fist exchange ambience", "punch impact ambience",
      "close combat sound"],
     ["fist strike impact sound", "close quarters combat ambience",
      "martial exchange soundscape"],
     "Đánh tay gần: quyền chạm quyền, tay áo phần phật, bước xoay trên đá, hơi thở "
     "đều. Gần và khô, không có nhạc."),

    ("cong_dong_hung_ba", "Cổng đông — gọi tên Hùng Bá", "tran",
     "bc_cong_dong_hung_ba.jpg",
     ["shout across courtyard ambience", "voice calling out echo",
      "sudden halt ambience"],
     ["single shout echo courtyard", "challenge shout ambience",
      "everything stops sound"],
     "Một tiếng gọi vang lên giữa sân: mọi thứ khựng lại, chỉ còn tiếng vọng và "
     "gió. Có giọng người nhưng không rõ chữ."),

    ("hoa_truong_cuu", "Hỏa trường — cứu người", "tran", "bc_hoa_truong_cuu.jpg",
     ["fire scene rescue ambience", "burning debris crackle",
      "smoke fire crackle sound"],
     ["fire crackling close ambience", "burning wood debris sound",
      "rescue in smoke ambience"],
     "Giữa đám cháy: lửa nổ lách tách, gỗ cháy sụp, khói, bước chân vội trên tro. "
     "Lửa là chính, người ở phía sau."),

    # ---------------- NÚI ----------------

    ("khe_nui_dem", "Hậu sơn — khe núi đêm", "nui", "bc_khe_nui_dem.jpg",
     ["mountain ravine night ambience", "narrow canyon wind night",
      "night mountain gorge sound"],
     ["night ravine wind ambience", "canyon echo night sound",
      "cold mountain night ambience"],
     "Khe núi ban đêm: gió dồn trong khe hẹp, vọng lại, côn trùng thưa, lạnh. Hẹp "
     "hơn đường mòn, có tiếng vọng."),

    ("khe_nui_chon", "Hậu sơn — chôn trả lại", "nui", "bc_khe_nui_chon.jpg",
     ["digging soil night ambience", "shovel dirt quiet night",
      "burying ground night sound"],
     ["digging in earth sound", "soil shovel night ambience",
      "quiet burial ground ambience"],
     "Đào đất ban đêm trong khe núi: xẻng lưỡi vào đất, sỏi rời, hơi thở nặng, gió "
     "khe núi phía sau. Việc nặng, làm lặng lẽ."),

    # ---------------- SÂN TẬP ----------------
    ("san_tap_ngay", "Sân tập Thất Huyền Môn — giữa ngày", "san",
     "bc_san_tap_ngay.jpg",
     ["training courtyard day ambience", "martial arts practice ambience",
      "many students training sound"],
     ["busy training yard ambience", "group martial practice sound",
      "daytime courtyard activity"],
     "Sân tập giữa ngày, đông: nhiều người cùng luyện, chân trên đất nện, vải áo "
     "phần phật, tiếng đếm nhịp xa. Đều và có nhịp của buổi tập."),

    ("san_tap_chen_ep", "Sân tập — bị chèn ép", "san", "bc_san_tap_chen_ep.jpg",
     ["tense courtyard ambience", "crowd mocking ambience",
      "hostile crowd murmur"],
     ["hostile crowd murmur ambience", "tense training yard sound",
      "uncomfortable crowd ambience"],
     "Bị vây giữa sân: tiếng cười khẽ, bàn tán chế giễu ở phía sau, bước chân vòng "
     "quanh. Không ai nói to, nhưng không thân thiện."),

    ("san_tap_cai_lai", "Sân tập — cãi lại", "san", "bc_san_tap_cai_lai.jpg",
     ["argument courtyard ambience", "raised voices argument sound",
      "confrontation crowd ambience"],
     ["angry voices argument ambience", "sudden silence after shout",
      "tense confrontation sound"],
     "Cãi lại: giọng bật lên giữa sân, rồi im phăng phắc, rồi xì xào. Có giọng "
     "người nhưng không rõ chữ."),

    ("san_sau_luyen_dem", "Tân xá — luyện lén trong đêm", "san",
     "bc_san_sau_luyen_dem.jpg",
     ["night training alone ambience", "quiet night practice sound",
      "solo martial practice night"],
     ["secret night training ambience", "quiet courtyard night sound",
      "lone practice at night"],
     "Luyện lén ban đêm: rất ít tiếng, chân trần trên đất, hơi thở nén, vải khẽ "
     "động. Phải giữ im nên mọi thứ đều nhỏ."),

    ("san_sau_anh_sang", "Sân sau — đêm, dưới gốc cổ thụ", "san",
     "bc_san_sau_anh_sang.jpg",
     ["night tree wind ambience", "old tree leaves night",
      "quiet garden night ambience"],
     ["large tree wind night ambience", "leaves overhead night sound",
      "still night garden ambience"],
     "Dưới gốc cổ thụ ban đêm: lá trên cao xào xạc, thân cây khẽ kêu, côn trùng "
     "thưa, không gian tĩnh."),

    ("san_sau_chon_lai", "Sân sau — chôn trả lại", "san",
     "bc_san_sau_chon_lai.jpg",
     ["digging soil night garden ambience", "shovel earth quiet sound",
      "burying backyard night"],
     ["digging garden soil sound", "quiet night digging ambience",
      "earth shovel night sound"],
     "Đào đất trong sân sau ban đêm: xẻng vào đất mềm, đất rơi, thở nặng, lá cây "
     "phía trên. Kín đáo, phải làm nhanh."),

    # ---------------- VƯỜN THUỐC ----------------
    ("vuon_thuoc_gap", "Vườn thuốc phía sau môn", "vuon", "bc_vuon_thuoc_gap.jpg",
     ["herb garden ambience", "medicinal garden morning sound",
      "garden leaves insects ambience"],
     ["herb garden morning ambience", "leaves rustle garden sound",
      "quiet walled garden ambience"],
     "Vườn thuốc buổi sáng: lá cọ nhau trong gió nhẹ, ong gần, côn trùng thưa, một "
     "con chim từ trên tường đáp lại. Ấm, kín, không người."),

    ("vuon_thuoc_hoi", "Vườn thuốc — hỏi thẳng", "vuon", "bc_vuon_thuoc_hoi.jpg",
     ["garden conversation ambience", "two people talking garden",
      "quiet garden voices"],
     ["low voices garden ambience", "tense conversation outdoor sound",
      "garden background voices"],
     "Hỏi thẳng trong vườn: hai giọng nói thấp, ngắt quãng, lá vẫn cọ phía sau. "
     "Không rõ chữ, nhưng nghe ra là đang gặng."),

    ("vuon_thuoc_im", "Vườn thuốc — im lặng", "vuon", "bc_vuon_thuoc_im.jpg",
     ["silent garden ambience", "still herb garden sound",
      "quiet garden no voices"],
     ["very quiet garden ambience", "still air garden sound",
      "silent outdoor ambience"],
     "Im lặng trong vườn: chỉ còn lá, gió, côn trùng rất xa. Không giọng người. "
     "Cái im này là cố ý, không phải file hỏng."),

    ("vuon_thuoc_ngoc", "Vườn thuốc — Mạc Đại Phu và khối ngọc", "vuon",
     "bc_vuon_thuoc_ngoc.jpg",
     ["garden with object handling ambience", "stone object set down sound",
      "quiet garden handling"],
     ["handling stone object ambience", "quiet garden with voices",
      "something placed on wood sound"],
     "Trong vườn, có người đang cầm một vật nặng: đá hoặc ngọc đặt xuống gỗ, vải "
     "bọc mở ra, lá vẫn động phía sau. Trầm và kín."),

    ("vuon_thuoc_dem", "Vườn thuốc — chôn trả lại", "vuon",
     "bc_vuon_thuoc_dem.jpg",
     ["night garden digging ambience", "soil digging night sound",
      "quiet garden night work"],
     ["night digging garden ambience", "dirt shovel quiet night",
      "garden at night ambience"],
     "Đào đất trong vườn thuốc ban đêm: đất mềm hơn sân sau, rễ cây đứt, lá bị gạt "
     "sang, thở nén. Làm lặng lẽ giữa luống thuốc."),

    # ---------------- ĐÊM ----------------
    ("tan_xa_dem", "Tân xá — tu luyện đêm đầu", "dem", "bc_tan_xa_dem.jpg",
     ["night room cultivation ambience", "quiet night dormitory sound",
      "night insects interior"],
     ["quiet night interior ambience", "night dormitory room tone",
      "crickets outside window night"],
     "Đêm trong tân xá: côn trùng ngoài cửa sổ, giường gỗ khẽ kêu, hơi thở đều, "
     "không gian chật. Yên nhưng không im."),

    ("dem_tap_kich", "Đêm cuối — Dã Lang Bang tập kích", "dem",
     "bc_dem_tap_kich.jpg",
     ["night raid attack ambience", "night attack chaos sound",
      "sudden night assault"],
     ["night attack chaos ambience", "distant screams fire night",
      "sudden assault at night sound"],
     "Đêm bị tập kích: từ im lặng bùng thành hỗn loạn, lửa, hét xa, chạy. Nửa đầu "
     "là đêm, nửa sau là loạn."),

    # ---------------- LÀNG ----------------

    ("tan_xa_sang", "Tân xá Thất Huyền Môn — sáng", "lang", "bc_tan_xa_sang.jpg",
     ["dormitory morning ambience", "morning courtyard activity sound",
      "students waking morning"],
     ["morning dormitory ambience", "people waking up sound",
      "morning activity courtyard"],
     "Tân xá buổi sáng: người dậy, cửa mở, nước đổ, bước chân ra sân, nói chuyện "
     "thường ngày. Đời thường, không có gì đặc biệt."),

    ("quan_nuoc", "Quán nước đầu trấn — dò tin", "lang", "bc_quan_nuoc.jpg",
     ["tea house ambience", "tavern chatter ambience", "busy tea stall sound"],
     ["tea house background chatter", "tavern murmur ambience",
      "cups and voices ambience"],
     "Quán nước: chén đặt xuống, nước rót, nhiều giọng nói chồng lên, tiếng cười "
     "thưa. Không rõ chữ — chỉ là chỗ đông người."),

    ("tan_xa_song_tu", "Tân xá — đêm, lần song tu đầu tiên", "lang",
     "bc_tan_xa_song_tu.jpg",
     ["quiet night room ambience", "night interior breathing sound",
      "still night dormitory"],
     ["quiet night room tone", "soft night interior ambience",
      "night stillness sound"],
     "Đêm trong phòng: rất tĩnh, hơi thở, vải khẽ động, côn trùng xa. Kín và riêng "
     "tư, không có gì ồn."),

    ("tan_xa_kho_tu", "Tân xá — khổ tu, lần thất bại", "lang",
     "bc_tan_xa_kho_tu.jpg",
     ["night exhausted breathing ambience", "quiet room tired sound",
      "frustrated night silence"],
     ["heavy breathing quiet room", "exhausted night ambience",
      "frustration silent room sound"],
     "Khổ tu thất bại: hơi thở mệt và gấp, rồi thở dài, im. Có cái nặng trong "
     "phòng, không phải tiếng động lớn."),

    ("tan_xa_suyt_lo", "Tân xá — suýt bị phát hiện", "lang",
     "bc_tan_xa_suyt_lo.jpg",
     ["held breath tension room ambience", "someone approaching quiet",
      "near discovery tension"],
     ["tense held breath ambience", "footsteps approaching quiet room",
      "near miss tension sound"],
     "Suýt bị phát hiện: nín thở, bước chân người khác tới gần rồi đi qua, im lại. "
     "Căng, không có tiếng lớn."),

    ("tan_xa_nghi_dem", "Tân xá — một mình trong đêm", "lang",
     "bc_tan_xa_nghi_dem.jpg",
     ["collapsed dormitory night ambience", "exhausted sitting alone quiet",
      "ruined barracks wind through gaps"],
     ["damaged room night ambience", "wind through broken roof tiles",
      "tired breathing quiet room"],
     "Tân xá sau trận, đêm chưa sáng: mái thủng, gió lùa qua khe ngói, tro bay "
     "rất khẽ, người bị thương rên đứt quãng ở đâu đó. Một người ngồi bệt xuống "
     "bậc cửa, thở dài, rồi im.", 10),

("tan_xa_dot_pha", "Tân xá — đột phá Luyện Khí tầng hai", "lang",
     "bc_tan_xa_dot_pha.jpg",
     ["energy surge ambience", "breakthrough moment sound",
      "low rumble rising ambience"],
     ["rising energy rumble ambience", "breakthrough surge sound",
      "deep hum building ambience"],
     "Đột phá: một luồng trầm dâng lên rồi lắng xuống, không khí rung nhẹ, rồi trở "
     "lại tĩnh. Không phải nhạc — là rung của không gian."),

    ("mon_phai_tan_hoang", "Sau trận — giữa đống đổ nát", "lang",
     "bc_mon_phai_tan_hoang.jpg",
     ["sect ruins aftermath ambience", "destroyed courtyard quiet",
      "post battle rubble sound"],
     ["destroyed building ambience", "rubble and wind ambience",
      "quiet ruins aftermath sound"],
     "Đống đổ nát của môn phái: tường sập, gỗ gãy còn rơi lả tả, gió lùa qua khoảng "
     "trống, không người. Rộng và trống hơn sân sau."),

    ("binh_minh_ngoc_cot", "Kết chương — bình minh Thất Huyền Môn", "lang",
     "bc_binh_minh_ngoc_cot.jpg",
     ["dawn temple courtyard ambience", "sunrise mountain gate sound",
      "early morning quiet sect"],
     ["dawn courtyard ambience", "sunrise quiet mountain air",
      "early morning stillness sound"],
     "Bình minh ở cổng môn: gió núi nhẹ, chim sớm, chuông rất xa, sân còn vắng. "
     "Sạch và cao, khác bình minh dưới trấn."),

    # ---------------- GẶP GỠ — CẢNH CÓ LỜI THOẠI ----------------
    # Ảnh nv_/vt_ là cận cảnh nhân vật hoặc vật giữa chừng. Mỗi cảnh có MỘT câu
    # thoại đầu tiên trong cốt truyện, không phải cả đoạn hội thoại: người chơi
    # đọc chữ, tiếng chỉ để nghe ra ai đang nói và không gian quanh đó.

    ("ngoc_cot", "Tân xá — đêm, khối ngọc phát sáng", "gap", "vt_ngoc_cot.jpg",
     ["oil lamp wick crackle", "small flame ticking", "quiet night room breath"],
     ["tiny oil lamp flame sound", "crackling lamp wick close",
      "silent night room with flame"],
     "Đêm trong tân xá: chỉ có tiếng đèn dầu tí tách rất nhỏ, hơi thở, vải chiếu khẽ "
     "động. Khối ngọc phát sáng KHÔNG có âm thanh — im hoàn toàn.", 6),

    ("tuyet_co", "Ngọc cốt — người trong ngọc", "gap", "nv_tuyet_co.jpg",
     ["young male voice startled", "quiet night room breath",
      "oil lamp flame faint"],
     ["startled young male voice", "uneasy male tone close", "lamp flame ticking"],
     "Nhân vật chính giật mình hỏi, giọng nam trẻ, hơi run. Nền: phòng gỗ đêm, đèn "
     "dầu tí tách.", 5),

    ("tuyet_co_canh_giac", "Ngọc cốt — cảnh giác", "gap",
     "nv_tuyet_co_canh_giac.jpg",
     ["young male voice defiant", "forced laugh male",
      "quiet room night ambience"],
     ["wary young male voice", "dry forced laugh", "still night interior"],
     "Nhân vật chính cười gằn, giọng nam trẻ, gượng. Nền phòng đêm im, chỉ có hơi "
     "thở.", 3),

    ("tuyet_co_than_phan", "Ngọc cốt — Tuyết Cơ giới thiệu thân phận", "gap",
     "nv_tuyet_co_than_phan.jpg",
     ["soft female voice close", "woman speaking softly",
      "quiet night room tone"],
     ["silky female voice low", "soft cold female speech", "still room at night"],
     "Tuyết Cơ nói, giọng nữ mềm như tơ nhưng lạnh, chậm như kể chuyện cũ. Nền: "
     "phòng đêm rất tĩnh, đèn dầu khẽ.", 6),

    ("tuyet_co_dieu_kien", "Ngọc cốt — điều kiện khế ước", "gap",
     "nv_tuyet_co_dieu_kien.jpg",
     ["young male voice trembling", "nervous male voice close",
      "quiet room night"],
     ["unsteady young male voice", "tense male tone", "silent night interior"],
     "Nhân vật chính hỏi, giọng nam trẻ đã run. Nền phòng đêm im, không có gì "
     "chen vào.", 4),

    ("tuyet_co_do_du", "Ngọc cốt — khoảnh khắc do dự", "gap",
     "nv_tuyet_co_do_du.jpg",
     ["quiet room night breathing", "silent hesitation ambience",
      "oil lamp small flame"],
     ["held breath quiet room", "very still night interior", "lamp wick ticking"],
     "Không có thoại. Chỉ im lặng do dự: hơi thở nín, đèn dầu tí tách, phòng gỗ "
     "khẽ kêu. Căng mà không có tiếng lớn.", 5),

    ("tuyet_co_khe_uoc", "Ngọc cốt — ký khế ước", "gap",
     "nv_tuyet_co_khe_uoc.jpg",
     ["young male voice resolved", "quiet room night tone",
      "soft female voice faint"],
     ["firm young male voice", "quiet night interior", "low female murmur"],
     "Nhân vật chính nói ngắn, giọng nam trẻ đã quyết. Nền phòng đêm, đèn dầu, rồi "
     "im.", 4),

    ("han_lap_gap", "Gặp Hàn Lập — sau trận", "gap", "nv_han_lap_gap.jpg",
     ["low male voice night", "quiet rocky path wind",
      "man speaking calmly"],
     ["low even male voice", "cold calm speech", "night wind on rock"],
     "Hàn Lập nói mà không quay đầu, giọng trầm đều. Nền: đá sau hậu sơn, gió đêm "
     "nhẹ, không người.", 4),

    ("han_lap_that", "Hàn Lập — lời thành thật", "gap", "nv_han_lap_that.jpg",
     ["hoarse male voice confessing", "tense quiet night",
      "man speaking low"],
     ["raspy young male voice", "strained honest tone", "still night air"],
     "Nhân vật chính nói ra, giọng khàn đi vì căng. Nền núi đêm rất tĩnh, không có "
     "gì che câu nói.", 6),

    ("han_lap_cuoi_tru", "Hàn Lập — lời cười trừ", "gap",
     "nv_han_lap_cuoi_tru.jpg",
     ["awkward male laugh voice", "young male voice deflecting",
      "quiet night ambience"],
     ["forced laugh young male", "evasive male tone", "still night background"],
     "Nhân vật chính cười gượng rồi nói, giọng nam trẻ, lảng tránh. Nền núi đêm im.", 4),

    ("han_lap_hoi_nguoc", "Hàn Lập — hỏi ngược", "gap",
     "nv_han_lap_hoi_nguoc.jpg",
     ["male voice questioning sharp", "quiet night air",
      "man speaking with edge"],
     ["probing male voice", "sharp questioning tone", "still night ambience"],
     "Nhân vật chính hỏi ngược lại, giọng nam trẻ, có gai. Nền núi đêm tĩnh, xa có "
     "gió.", 6),

    ("han_lap_bau_nuoc", "Hàn Lập — bầu nước", "gap",
     "nv_han_lap_bau_nuoc.jpg",
     ["low male voice quiet thanks", "water flask opening",
      "quiet night mountain"],
     ["low quiet male voice", "canteen cap opening", "still mountain night"],
     "Hàn Lập nhận bầu nước, mở nắp, uống một ngụm, rồi nói khẽ. Nền: núi đêm, gió "
     "rất nhẹ.", 5),
]

# Chương 2 khai trong `du_lieu_am_ch2.py` để tệp này khỏi dài gấp đôi; vẫn cùng
# một khuôn dữ liệu, cùng đi qua bộ lọc ảnh dưới đây.
MOI = MOI + MOI_CH2


# Chỉ giữ cảnh tiếng có ảnh còn thật trong truyện hiện tại. Nhờ vậy xoá một
# nhánh truyện là Xưởng tự bỏ cảnh tiếng của nhánh đó, không để lại thẻ mồ côi.
def _anh_dang_dung():
    goc = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    anh = set()
    for p in sorted(glob.glob(os.path.join(goc, "game", "chapters", "chuong*.json"))):
        try:
            d = json.load(open(p, encoding="utf-8"))
        except Exception:
            continue
        for x in d.get("doan", []):
            a = (x.get("hinh_anh") or {}).get("anh")
            if a:
                anh.add(os.path.splitext(os.path.basename(a))[0])
    return anh

_ANH_DANG_DUNG = _anh_dang_dung()
MOI = [m for m in MOI if os.path.splitext(m[3])[0] in _ANH_DANG_DUNG]

def _khoi(m):
    # Phần tử thứ 8 là độ dài riêng, có thể bỏ. Cảnh có thoại ngắn 3–6 giây;
    # cảnh bối cảnh để trống thì dùng mặc định 10 giây.
    ma, ten, nhom, anh, tim, mo_ta, mota = m[:7]
    giay = m[7] if len(m) > 7 else GIAY_MAC_DINH
    return {
        "ma": ma, "ten": ten, "nhom": nhom, "anh": anh, "file": ma + ".mp3",
        "tim": tim, "mo_ta": mo_ta, "mota": mota, "giay": giay,
    }

CANH = [_khoi(m) for m in MOI]
THEO_MA = {c["ma"]: c for c in CANH}
THEO_ANH = {c["anh"]: c for c in CANH}

# Nhóm cũ -> tên hiển thị, dùng để chia đề mục trong trang xưởng.
NHOM = [
    ("tran", "Trận chiến"),
    ("nui", "Núi"),
    ("san", "Sân tập"),
    ("vuon", "Vườn thuốc"),
    ("dem", "Đêm"),
    ("lang", "Làng"),
    ("gap", "Gặp gỡ — cảnh có lời thoại"),
]
TEN_NHOM = dict(NHOM)
TEN_NHOM.update(dict(NHOM_CH2))

# Trang Xưởng chia theo chương: (mã khối, tên khối, tiền tố đề mục, đề mục).
# Tiền tố chỉ dùng cho <h2> của chương sau, để mục lục vẫn gọn tên đề mục.
CHUONG = [
    ("chuong-1", "Chương 1 — Khởi đầu & Tu luyện", "", [ma for ma, _ in NHOM]),
    (CHUONG2[0], CHUONG2[1], "Chương 2: ", [ma for ma, _ in NHOM_CH2]),
]

def canh_theo_nhom(nhom):
    return [c for c in CANH if c["nhom"] == nhom]

def ma_theo_anh(ten_anh):
    """Mã cảnh của một ảnh. Nhận cả tên trần lẫn đường dẫn đầy đủ."""
    t = str(ten_anh).split("/").pop()
    c = THEO_ANH.get(t)
    return c["ma"] if c else None
