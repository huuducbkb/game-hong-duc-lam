"""Cảnh riêng cho Chương 2 — Tiểu hội Thái Nam Sơn Cốc.

Mỗi đoạn có ảnh trong `game/chapters/chuong2.json` có đúng MỘT cảnh ở đây, kèm
prompt vẽ lại. Danh sách này là nguồn của Xưởng ảnh: thêm ảnh mới cho truyện thì
phải thêm cảnh ở đây, nếu không Xưởng không có ô prompt lẫn ô gửi ảnh cho đoạn đó.
Test "mọi ảnh truyện dùng đều có cảnh trong Xưởng" canh đúng việc này.

`tools_server.py` nạp module này để mở rộng ASSETS / DOAN_CUA_ANH / NHOM_CANH.
"""

SCENES = [
    # ─ Rời Thất Huyền Môn ─
    {
        "key": "bc_c2_p01_roi_mon",
        "name": "Tân xá — mưa phùn, gói thuốc, khởi hành",
        "doan": "c2_p01",
        "use": "Ba ngày sau huyết chiến: tân xá ẩm mốc, quan tài khiêng ngang sân, mở gói thuốc Mạc Đại Phu (c2_p01).",
        "body": "A corner of a ruined communal dormitory of an ancient Chinese martial sect in cold drizzle, "
        "seen at eye level. Broken roof tiles leak thin streams of water, scorched beams, a bare wooden "
        "sleeping platform, a cloth bundle beside a thin young man of about seventeen in coarse patched "
        "grey-brown hemp with a rope belt; on his knees an opened paper packet of dried herbs, one sprig "
        "still faintly fresh. Through the open door, in the yard, two surviving disciples carry a rough "
        "wooden coffin past flagstones stained with old blood. Grey wet light, ash haze, no bright colour "
        "anywhere. Composition keeps the upper third soft and empty for game text. Cold, ruined, quietly "
        "determined.",
    },
    # ─ Miếu cũ ven suối ─
    {
        "key": "bc_c2_p02_mieu_hoang",
        "name": "Miếu hoang — đêm, ngọc cốt phát sáng",
        "doan": "c2_p02",
        "use": "Miếu đổ ven khe đá: đống lửa nhỏ, tượng đá sứt mẻ, ngọc cốt nóng rực (c2_p02).",
        "body": "A ruined wayside shrine by a mountain stream at night, seen at eye level from inside. "
        "Cracked moss-stained walls, a chipped stone statue whose face is broken away, a small fire of dry "
        "twigs on the earthen floor, thin mist drifting in through the collapsed roof. A thin young man in "
        "patched hemp sits beside the fire, and from the jade shard at his chest a pale white glow seeps "
        "out, spreading cold vapour over his robe. Wind-bent pines and a rocky streambed beyond the "
        "doorway. Deep blue-black night, one small warm flame, faint jade light. Composition keeps the "
        "upper part dark and calm for game text. Solitary, uncanny, expectant.",
    },
    {
        "key": "bc_c2_p02a_song_tu",
        "name": "Miếu hoang — song tu đêm đầu",
        "doan": "c2_p02a",
        "use": "Hai người ngồi đối diện trong vòng sương trắng, khí giao hòa dưới ánh trăng (c2_p02a).",
        "body": "The interior of the same ruined shrine at deep night, close and quiet, seen at eye level. "
        "Two figures kneel facing each other on the earthen floor inside a thin ring of white mist: a thin "
        "young man in patched hemp, and a beautiful woman in a flowing pale-cyan and white robe, long black "
        "hair loose to the waist, skin like white jade, eyes bright and knowing. Fine threads of pale jade "
        "light rise between them; the small fire has burned down to embers. Mossy walls and the broken "
        "stone statue in shadow, moonlight through the broken roof. Composition keeps the upper part calm "
        "and empty for game text. Hushed, seductive, dangerous.",
    },
    {
        "key": "bc_c2_p02b_binh_minh",
        "name": "Miếu hoang — bình minh se lạnh",
        "doan": "c2_p02b",
        "use": "Sáng hôm sau: tro tàn, sương lạnh, siết lại bọc đồ rồi đi, vẫn cảnh giác (c2_p02b).",
        "body": "The ruined shrine at cold grey dawn, seen at eye level. The ashes of a dead fire, thin "
        "frost on the flagstones, mist lying low over the streambed outside the doorway. A thin young man "
        "in patched hemp stands tightening the cord of his cloth pack, looking back once over his shoulder "
        "into the dark interior, jaw set. The broken stone statue and moss-stained walls half in shadow. "
        "Pale, almost colourless morning light. Composition keeps the upper third soft and empty for game "
        "text. Cold, watchful, resolved.",
    },
    # ─ Cửa hẻm núi Thái Nam ─
    {
        "key": "bc_c2_p03_hem_nui",
        "name": "Hẻm núi Thái Nam — chạm mặt Hàn Lập",
        "doan": "c2_p03",
        "use": "Cửa hẻm núi sương dày, hai người đứng cách nhau vài bước (c2_p03).",
        "body": "The mouth of a narrow mountain gorge at midday, seen at eye level. Two sheer wet rock walls "
        "close in on a stony path, thick white fog filling the gap so only a few paces are visible, wet moss "
        "and hanging ferns, a thin thread of water running down the rock. Two figures stand facing each "
        "other at a cautious distance: a thin young man in patched grey-brown hemp, and another young man of "
        "the same age in worn dark grey-blue robes with a calm, closed face. Muted grey-green palette, soft "
        "diffuse light. Composition keeps the upper third soft and empty for game text. Closed in, tense, "
        "guarded.",
    },
    {
        "key": "bc_c2_p03a_gap_han_lap",
        "name": "Hẻm núi — đi sau, giữ khoảng cách",
        "doan": "c2_p03a",
        "use": "Vào cốc: Hàn Lập đi trước, ta theo sau giữ khoảng cách (c2_p03a).",
        "body": "Inside the fog-filled gorge, seen at eye level from behind. A thin young man in worn dark "
        "grey-blue robes walks ahead along the stony path with a cloth pack on his shoulder; a few paces "
        "behind him follows a thin young man in patched grey-brown hemp, keeping the distance, watching. "
        "Rock walls and hanging ferns fade into white fog on both sides, no sky visible. Muted grey-green, "
        "flat diffuse light. Composition keeps the upper third soft and empty for game text. Suspicious, "
        "patient, measured.",
    },
    {
        "key": "bc_c2_p03b_hoi_tin",
        "name": "Hẻm núi — đổi tin, giọng thấp",
        "doan": "c2_p03b",
        "use": "Hai người trao đổi ngắn về chợ phiên và chỗ đổi bạc lấy linh thạch (c2_p03b).",
        "body": "Two young men standing apart in the fog at the gorge mouth, seen at eye level in "
        "three-quarter view. They speak in low voices, faces calm and closed; one in patched grey-brown "
        "hemp, one in worn dark grey-blue robes, neither turning his back. Wet rock, a stony path, fog "
        "swallowing everything beyond a few paces. Muted grey-green palette, flat diffuse light. "
        "Composition keeps one side soft and empty for game text. Wary, brief, transactional.",
    },
    # ─ Chợ phiên ─
    {
        "key": "bc_c2_p04_cho_phien",
        "name": "Chợ phiên Thái Nam — trưa, hàng trăm sạp",
        "doan": "c2_p04",
        "use": "Bước qua màn sương vào chợ: nắng trưa, sạp vải, đan dược, phù vàng, linh thạch (c2_p04).",
        "body": "A vast market filling the floor of a mountain valley at midday, seen at eye level down a "
        "long paved aisle. Hundreds of cloth stalls on both sides, coarse cloths spread with goods: small "
        "jade bottles of pills, yellow paper talismans marked in red cinnabar, peach-wood swords, clear "
        "glowing spirit stones, bleached animal bones. Cultivators in plain robes bargain in low voices, "
        "cooking smoke and dust in the air, lanterns strung overhead, grey cliffs beyond the tents. Warm "
        "ochre and jade accents laid over the grey wash. Composition keeps the upper third soft and empty for game "
        "text. Crowded, noisy, hungry.",
    },
    {
        "key": "bc_c2_p05_tra_quan",
        "name": "Trà quán rìa tây — nghe lỏm",
        "doan": "c2_p05",
        "use": "Ngồi trà quán rìa tây, nghe hai tu sĩ lang thang nói về sạp lão họ Tôn (c2_p05).",
        "body": "A tea stall at the western edge of the market, seen at eye level. A torn cloth awning on "
        "crooked poles, a rickety wooden table with a rough clay cup of steaming tea, a thin young man in "
        "patched hemp sitting with one shoulder turned, listening without looking. At the next table two "
        "wandering cultivators in frayed Daoist robes lean their heads together and whisper. Foot traffic "
        "blurs past behind. Late afternoon light through the awning, dust motes in the air. Composition "
        "keeps one side soft and empty for game text. Watchful, quiet, overheard.",
    },
    # ─ Cơ duyên 1: sạp đồ cũ ─
    {
        "key": "bc_c2_p06_sap_co_vat",
        "name": "Sạp đồ cũ cuối chợ — nắng xế",
        "doan": "c2_p06",
        "use": "Sạp lão họ Tôn cuối chợ: ngọc giản sứt góc lẫn giữa sắt vụn; Hàn Lập cũng tới (c2_p06).",
        "body": "The last stall at the end of the market in slanting late-afternoon light, seen at eye "
        "level. A square of worn cloth on the ground holds a jumble of old goods: a chipped jade slip, rusty "
        "iron scraps, a cracked bronze mirror, a few clay bottles. Behind it an old merchant with a thin "
        "grey beard sits hunched and tired. A thin young man in patched hemp crouches at the edge of the "
        "cloth; a second young man in worn dark grey-blue robes stands a step away, eyes lowered but fixed "
        "on the jade slip. Long shadows, warm low sun. Composition keeps the upper third soft and empty for "
        "game text. Shabby, still, a quiet contest.",
    },
    {
        "key": "bc_c2_p06a_tranh_doat",
        "name": "Sạp đồ cũ — cướp trước, mắt lạnh",
        "doan": "c2_p06a",
        "use": "Mua đứt món Hàn Lập nhắm tới; hắn nhìn theo, kết thù ngầm (c2_p06a).",
        "body": "A close view over the cloth of the old stall, seen slightly low. One hand of a thin young "
        "man closes first around a chipped jade slip; a hand's width away another hand, older and calmer, "
        "has stopped short in the air. In the background the stall keeper and a young man in worn dark "
        "grey-blue robes, his eyes cold and flat, watching without expression. Old iron, clay bottles and a "
        "bronze mirror scattered on the cloth, low golden light, long shadows. Composition keeps one side "
        "soft and empty for game text. Sharp, cold, a debt quietly opened.",
    },
    {
        "key": "bc_c2_p06b_giao_dich",
        "name": "Sạp đồ cũ — nhường ngọc giản, đổi hộp gỗ",
        "doan": "c2_p06b",
        "use": "Nhường mảnh ngọc giản, mua hộp gỗ tàn thiên; hai bên cân bằng ngầm (c2_p06b).",
        "body": "A close view over the same cloth, seen slightly low. Two hands meet in the middle: one "
        "passes a chipped jade slip, the other offers a small dark wooden box. Above the hands two calm "
        "faces in profile, a thin young man in patched hemp and a thin young man in worn dark grey-blue "
        "robes, neither smiling. Old goods, a cracked bronze mirror, low slanting light. Composition keeps "
        "one side soft and empty for game text. Even, careful, an unspoken balance.",
    },
    # ─ Cơ duyên 1: phục kích hẻm đá ─
    {
        "key": "bc_c2_p07_phuc_kich",
        "name": "Hẻm đá sau chợ — hai bóng chắn lối",
        "doan": "c2_p07",
        "use": "Vào hẻm đá: hai tên cướp chắn đường, tên mặt sẹo cười gằn (c2_p07).",
        "body": "A narrow stone alley behind the market at dusk, seen at eye level. Damp rock walls on both "
        "sides, green moss, water dripping from a crack overhead into a puddle, the sky a thin strip of dim "
        "light far above. Two men block the way ahead with short sabres raised, rusty blades carrying a "
        "faint pale glow; the leader has a long scar across his cheek and a yellow-toothed grin. A thin "
        "young man in patched hemp stands a few paces back, one hand inside his robe. Deep shadow with one "
        "cold shaft of light. Composition keeps the upper part dark and calm for game text. Cornered, "
        "close, about to break.",
    },
    {
        "key": "bc_c2_p08a_doat_tui",
        "name": "Hẻm đá — hạ tên mặt sẹo, lấy túi",
        "doan": "c2_p08a",
        "use": "Đánh trực diện: tên mặt sẹo gục, lấy túi trữ vật, tàn thiên, linh thạch (c2_p08a).",
        "body": "The same narrow alley after a short brutal fight, seen at eye level. A scarred man lies "
        "collapsed against the mossy wall, his sabre fallen from his hand, dark blood on the stone. A thin "
        "young man in patched hemp stands over him breathing hard, holding a small cloth storage pouch; the "
        "second thug is already gone into shadow. Damp walls, dripping water, a thin strip of dusk light "
        "overhead. Composition keeps the upper part dark and calm for game text. Brutal, brief, grimly "
        "practical.",
    },
    {
        "key": "bc_c2_p08b_khoi_doc",
        "name": "Hẻm đá — màn khói, đánh lén",
        "doan": "c2_p08b",
        "use": "Ném thuốc khói rồi vòng theo vách, hạ tên mặt sẹo trong màn khói (c2_p08b).",
        "body": "The same alley filled with a rolling cloud of grey-white smoke, seen at eye level. Inside "
        "the smoke two dark silhouettes stagger with sabres lowered, one hand at his throat; behind them a "
        "thin young man in patched hemp moves low along the wall, a torn paper packet still in his fingers. "
        "Wet stone, moss, one thin shaft of dusk light cutting through the smoke. Composition keeps the "
        "upper part dark and calm for game text. Choking, sly, quick.",
    },
    # ─ Cơ duyên 2: Thăng Tiên Lệnh ─
    {
        "key": "bc_c2_p09_rung_thong",
        "name": "Rừng thông — chập tối, tin Thăng Tiên Lệnh",
        "doan": "c2_p09",
        "use": "Rìa rừng thông chập tối: hai tu sĩ vội thu xếp hành lý, tin Thăng Tiên Lệnh lan ra (c2_p09).",
        "body": "The edge of a pine forest outside the valley at dusk, seen at eye level. Tall dark pines in "
        "rows, low black clouds, wind bending the crowns, a narrow footpath of packed earth. Under one pine "
        "two wandering cultivators in coarse cloth hurry to tie up their packs, one glancing back over his "
        "shoulder, faces tense. Cold wind lifts pine needles across the path. Deep indigo and charcoal, no "
        "warm colour. Composition keeps the upper third dark and calm for game text. Ominous, hurried, "
        "rumour-driven.",
    },
    {
        "key": "bc_c2_p10_tran_a",
        "name": "Khe núi — bị chặn đường, trận đầu",
        "doan": "c2_p10",
        "use": "Toán tà tu chặn ngang khe núi: hơn chục tên vây quanh, Hàn Lập nấp sau vách đá (c2_p10).",
        "body": "A dark narrow ravine at night, seen at eye level from the rocky floor. Seven or eight "
        "figures in black robes with drawn sabres spread across the ravine mouth, cutting off the way; "
        "among wet boulders a thin young man in patched hemp stands with his back to a rock wall, one hand "
        "raised, the other gripping a short blade; behind a ledge to his right the edge of a second figure "
        "in dark grey-blue robes, half hidden, watching. Wet ferns, scattered stones, cold mist lying low "
        "over the ground, one dim torch far off at the ravine mouth. Deep charcoal and blue-black, one "
        "small warm flame. Composition keeps the upper part dark and calm for game text. Cornered, "
        "outnumbered, about to fight.",
    },
    {
        "key": "bc_c2_p10a_hop_tac",
        "name": "Khe núi — gọng kìm cùng Hàn Lập",
        "doan": "c2_p10a",
        "use": "Hợp tác: Hỏa Đạn Phù nổ vào vách, hai người đánh gọng kìm toán tà tu (c2_p10a).",
        "body": "A dark ravine at night, seen from a high rock ledge looking down. Two young men attack "
        "from opposite sides: one in patched hemp hurls a burning yellow talisman that bursts into a sheet "
        "of flame against the rock, the other in dark grey-blue robes drives forward with a short blade. "
        "Five figures in black robes scatter below among boulders and wet ferns, one already down. Flame "
        "light, flying stone chips, deep shadow elsewhere. Composition keeps the upper part dark and calm "
        "for game text. Fast, coordinated, violent.",
    },
    {
        "key": "bc_c2_p10b_doc_chien",
        "name": "Khe núi — một mình phá vây",
        "doan": "c2_p10b",
        "use": "Độc chiến: ngọc cốt trong ngực lóe sáng, tà tu ép từ hai phía (c2_p10b).",
        "body": "The same ravine at night, close and low. A thin young man in patched hemp stands alone "
        "among boulders, his robe torn at the shoulder, blood at his lip, one palm pressed to his chest "
        "where a faint jade-white glow leaks between his fingers; black-robed figures close in from two "
        "sides. Wet ferns, scattered talisman scraps, cold mist. Only the jade glow and a distant flame "
        "light the scene. Composition keeps the upper part dark and calm for game text. Alone, cornered, "
        "refusing to fall.",
    },
    {
        "key": "bc_c2_p10b_thua",
        "name": "Khe núi — gục xuống, ngọc cốt cứu",
        "doan": "c2_p10b_thua",
        "use": "Thua trận một mình: quỳ gối, ngọc cốt bật sáng đẩy lùi tà tu, bóng Tuyết Cơ trong sương (c2_p10b_thua).",
        "body": "The same ravine at night, seen low from ground level. A thin young man in patched hemp has "
        "dropped to one knee on wet stone, one arm braced against a boulder, blood at his temple; from the "
        "jade shard at his chest a hard white light bursts outward in a thin sphere, throwing back the "
        "black-robed figures who shield their faces. In the white mist behind him, the faint outline of a "
        "woman in a pale robe, long hair loose, one hand raised. Composition keeps the upper part dark and "
        "calm for game text. Beaten, shielded, saved by something not human.",
    },
    {
        "key": "bc_c2_p11_thang_ta_tu",
        "name": "Khe núi — đòn kết liễu",
        "doan": "c2_p11",
        "use": "Kết liễu kẻ cầm đầu tà tu, máu trên đá, thu chiến lợi phẩm (c2_p11).",
        "body": "The ravine at deep night, close. A black-robed leader sinks back against the rock with a "
        "short blade still in his chest, dark blood spattering the wet stone; a thin young man in patched "
        "hemp stands over him breathing hard, robe torn, jade-white light fading at his chest. Scattered "
        "talismans, a dropped pouch, cold mist drifting between boulders. A single restrained vermilion "
        "accent, only for the blood. Composition keeps the upper part dark and calm for game text. Brutal, "
        "exhausted, coldly victorious.",
    },
    # ─ Động phủ tạm ─
    {
        "key": "bc_c2_p11a_chia_chien_loi",
        "name": "Khe núi — chia chiến lợi phẩm, Hàn Lập rời đi",
        "doan": "c2_p11a",
        "use": "Sau trận hợp kích: Hàn Lập đi khuất, ngồi tựa đá mở túi trữ vật, vết chém bên sườn rỉ máu (c2_p11a).",
        "body": "A dark ravine at deep night, seen at eye level. A thin young man in patched hemp sits with his "
        "back against a large boulder, a cloth bundle opened on his knees with spirit stones and small pill "
        "bottles spilling out, one hand pressed to a bleeding cut along his ribs, his robe torn at the "
        "shoulder; the jade shard at his chest glows faint and warm. Around him, in the background, the "
        "bodies of black-robed cultivators lie scattered among wet stones and scorched talisman scraps. "
        "Cold mist, faint smoke, deep blue-black night with one small glow of jade. Composition keeps the "
        "upper part dark and calm for game text. Spent, wounded, calculating.",
    },
    {
        "key": "bc_c2_p11b_trong_thuong",
        "name": "Khe núi — trọng thương, hàn khí bùng nổ",
        "doan": "c2_p11b",
        "use": "Do dự lùi thủ nên bị chém trọng thương; ngọc cốt bùng hàn khí đóng băng rêu đá, tà tu hoảng bỏ chạy (c2_p11b).",
        "body": "The same ravine at deep night, seen low from ground level. A thin young man in patched hemp "
        "has dropped to both knees on wet stone, his short blade knocked away out of reach, blood at his "
        "mouth, a torn pouch fallen into a dark crevice beside him; from the jade shard at his chest a hard "
        "white cold light bursts outward, frost racing across the moss and stones in a wide ring. Two "
        "black-robed figures recoil with arms raised against the glare, already turning to flee into the "
        "mist; far behind, the faint outline of a woman in a pale robe, long hair loose. Only the white "
        "cold light and the dark of the ravine. Composition keeps the upper part dark and calm for game "
        "text. Beaten, freezing, barely alive.",
    },
    {
        "key": "bc_c2_p12_dong_phu",
        "name": "Động phủ — nến, linh thạch, Tuyết Cơ hiện ra",
        "doan": "c2_p12",
        "use": "Hang đá sau màn dây leo: nến, linh thạch hạ phẩm, Tuyết Cơ bước ra từ sương (c2_p12).",
        "body": "A dry cave behind a curtain of thick vines at night, seen at eye level from inside. Rough "
        "rock walls, a single small candle on a flat stone throwing warm light, low-grade spirit stones "
        "glowing faintly on a cloth, a few clay pill bottles and a worn half-scroll. Thin white mist gathers "
        "in the middle of the cave, and from it steps a beautiful woman in a flowing pale-cyan and white "
        "robe, long black hair loose, eyes bright and knowing. Composition keeps one side calm and empty "
        "for game text. Hidden, warm, dangerous.",
    },
    # ─ Ngã rẽ & ba lối kết ─
    {
        "key": "bc_c2_p13_nga_re",
        "name": "Đỉnh đồi — ba lối rẽ lúc tảng sáng",
        "doan": "c2_p13",
        "use": "Ngày cuối Tiểu hội: đứng trên đồi nhìn xuống cốc, ba hướng đi (c2_p13).",
        "body": "A hilltop above a mountain valley at first light, seen at eye level from behind a lone "
        "figure. A thin young man in patched hemp stands at the crest with his pack, looking down at the "
        "market valley still half in shadow, lanterns going out, three roads leaving it: one toward a stone "
        "gate with a tall banner, one following a line of supply carts, one into deep forest. Cold pale "
        "sky, mist lying in the valley, pines at the edges. Composition keeps the upper sky soft and empty "
        "for game text. Still, weighing, a parting.",
    },
    {
        "key": "bc_c2_p14a_tong_mon",
        "name": "Kết A — đài tiếp dẫn, đo linh căn",
        "doan": "c2_p14a",
        "use": "Kết A: đặt tay lên khối cầu đá, năm tia sáng mờ đục hiện ra, xin nhập tông môn (c2_p14a).",
        "body": "A wooden reception platform outside the eastern edge of the valley in early morning wind, "
        "seen at eye level. A tall sect banner snapping on its pole, a long dark-wood table, a senior "
        "disciple in neat robes behind it. A thin young man in patched hemp stands before the table with his "
        "palm pressed on a round grey stone orb, in which five dim coloured lights glow weakly and muddled. "
        "Grey cliffs and morning mist behind. Composition keeps the upper third soft and empty for game "
        "text. Formal, exposed, hopeful and afraid.",
    },
    {
        "key": "bc_c2_p14b_hoang_phong",
        "name": "Kết B — bám theo đoàn xe Hoàng Phong Cốc",
        "doan": "c2_p14b",
        "use": "Kết B: đi cách đoàn xe vật tư Hoàng Phong Cốc một quãng, không ai để ý (c2_p14b).",
        "body": "A dusty road leaving the valley, seen at eye level from behind. A line of supply carts and "
        "pack mules with plain banners moves ahead through low morning mist; far behind them, keeping his "
        "distance, walks a thin young man in patched hemp with a cloth pack, head down, unnoticed. Dry "
        "grass, wheel ruts in the road, grey cliffs. Muted ochre and grey over the dark wash. Composition keeps the "
        "upper third soft and empty for game text. Patient, hidden, deliberate.",
    },
    {
        "key": "bc_c2_p14c_an_than",
        "name": "Kết C — đường mòn rừng sâu",
        "doan": "c2_p14c",
        "use": "Kết C: một mình đi vào rừng sâu, giữ kín Tuyết Cơ, tự tu bên ngoài (c2_p14c).",
        "body": "A narrow trail deep in old forest, seen at eye level. Tall trunks, thick undergrowth, roots "
        "across the path, thin shafts of morning light through the canopy, mist between the trees. A single "
        "thin young man in patched hemp walks away from the viewer, small in the frame, pack on his back; no "
        "other person anywhere. Deep green and charcoal black. Composition keeps the upper third soft and empty "
        "for game text. Alone, quiet, self-chosen.",
    },
]

DOAN_CUA_ANH = {s["doan"]: s["key"] for s in SCENES}

# Nhóm cảnh để duyệt trong Xưởng — theo mạch truyện Chương 2.
NHOM_CANH = [
    {"ma": "c2-roi-mon", "phan": "c2-tieu-hoi", "ten": "Rời Thất Huyền Môn",
     "mota": "Tân xá mưa phùn; gói thuốc; quan tài ngoài sân.",
     "keys": ["bc_c2_p01_roi_mon"],
     "mau": ["nv_chinh_mau"]},
    {"ma": "c2-mieu-cu", "phan": "c2-tieu-hoi", "ten": "Miếu cũ ven suối",
     "mota": "Ngọc cốt phát sáng; song tu đêm đầu; bình minh se lạnh.",
     "keys": ["bc_c2_p02_mieu_hoang", "bc_c2_p02a_song_tu", "bc_c2_p02b_binh_minh"],
     "mau": ["nv_chinh_mau", "nv_tuyet_co_mau", "vt_ngoc_cot_mau"]},
    {"ma": "c2-hem-nui", "phan": "c2-tieu-hoi", "ten": "Hẻm núi Thái Nam",
     "mota": "Chạm mặt Hàn Lập; đi sau giữ khoảng cách; đổi tin.",
     "keys": ["bc_c2_p03_hem_nui", "bc_c2_p03a_gap_han_lap", "bc_c2_p03b_hoi_tin"],
     "mau": ["nv_chinh_mau", "nv_han_lap_mau"]},
    {"ma": "c2-cho-phien", "phan": "c2-tieu-hoi", "ten": "Chợ phiên & trà quán",
     "mota": "Trưa trong cốc; trà quán rìa tây nghe lỏm.",
     "keys": ["bc_c2_p04_cho_phien", "bc_c2_p05_tra_quan"],
     "mau": ["nv_chinh_mau"]},
    {"ma": "c2-co-duyen-1", "phan": "c2-tieu-hoi", "ten": "Cơ duyên 1 — sạp đồ cũ & hẻm đá",
     "mota": "Sạp lão Tôn; cướp trước; nhường ngọc giản; hẻm đá; hạ tên mặt sẹo hai cách.",
     "keys": ["bc_c2_p06_sap_co_vat", "bc_c2_p06a_tranh_doat", "bc_c2_p06b_giao_dich",
              "bc_c2_p07_phuc_kich", "bc_c2_p08a_doat_tui", "bc_c2_p08b_khoi_doc"],
     "mau": ["nv_chinh_mau", "nv_han_lap_mau"]},
    {"ma": "c2-co-duyen-2", "phan": "c2-tieu-hoi", "ten": "Cơ duyên 2 — Thăng Tiên Lệnh",
     "mota": "Rừng thông; bị chặn ở khe núi; gọng kìm; độc chiến; thua trận; đòn kết liễu; chia chiến lợi phẩm; trọng thương tháo chạy.",
     "keys": ["bc_c2_p09_rung_thong", "bc_c2_p10_tran_a", "bc_c2_p10a_hop_tac",
              "bc_c2_p10b_doc_chien", "bc_c2_p10b_thua", "bc_c2_p11_thang_ta_tu",
              "bc_c2_p11a_chia_chien_loi", "bc_c2_p11b_trong_thuong"],
     "mau": ["nv_chinh_mau", "nv_han_lap_mau", "nv_tuyet_co_mau", "vt_ngoc_cot_mau"]},
    {"ma": "c2-dong-phu", "phan": "c2-tieu-hoi", "ten": "Động phủ tạm",
     "mota": "Nến, linh thạch, Tuyết Cơ bước ra từ sương.",
     "keys": ["bc_c2_p12_dong_phu"],
     "mau": ["nv_chinh_mau", "nv_tuyet_co_mau", "vt_ngoc_cot_mau"]},
    {"ma": "c2-ket", "phan": "c2-tieu-hoi", "ten": "Ngã rẽ & ba lối kết",
     "mota": "Đỉnh đồi tảng sáng; Kết A tông môn; Kết B Hoàng Phong Cốc; Kết C rừng sâu.",
     "keys": ["bc_c2_p13_nga_re", "bc_c2_p14a_tong_mon", "bc_c2_p14b_hoang_phong",
              "bc_c2_p14c_an_than"],
     "mau": ["nv_chinh_mau"]},
]


def assets(style_mau: str) -> list:
    """Danh sách asset cho tools_server.ASSETS (prompt = STYLE_MAU + mô tả cảnh)."""
    return [
        {
            "key": s["key"],
            "name": s["name"],
            "ratio": "3:4 dọc (900×1200)",
            "file": f'{s["key"]}.jpg',
            "use": s["use"],
            "prompt": f'{style_mau} {s["body"]}',
        }
        for s in SCENES
    ]


def doan_cua_anh() -> dict:
    """key -> [đoạn] (mỗi ảnh đúng một đoạn)."""
    return {k: [d] for d, k in DOAN_CUA_ANH.items()}
