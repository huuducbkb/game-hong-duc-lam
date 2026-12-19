"""Cảnh riêng cho Chương 3 — Hoàng Phong Sơn và Hắc Phong Lâm.

Mỗi đoạn có ảnh trong `game/chapters/chuong3.json` có đúng MỘT cảnh ở đây, kèm
prompt vẽ lại. Danh sách này là nguồn của Xưởng ảnh: thêm ảnh mới cho truyện thì
phải thêm cảnh ở đây, nếu không Xưởng không có ô prompt lẫn ô gửi ảnh cho đoạn đó.
Test "mọi ảnh truyện dùng đều có cảnh trong Xưởng" canh đúng việc này.

`tools_server.py` nạp module này để mở rộng ASSETS / DOAN_CUA_ANH / NHOM_CANH.
"""

SCENES = [
    # ─ Rời Thái Nam, tới Hoàng Phong Sơn ─
    {
        "key": "bc_c3_p01_hai_loi",
        "name": "Rời Thái Nam — hai lối phía trước",
        "doan": "c3_p01",
        "use": "Khói sương Thái Nam tan sau lưng; đứng trước hai lối, chính thức bước vào tu tiên giới (c3_p01).",
        "body": "A high mountain pass at cold dawn, seen at eye level from behind a thin young man of about "
        "eighteen in patched grey-brown hemp with a rope belt and a cloth pack. Below and behind him the "
        "valley of a cultivator gathering fades under layers of mist; ahead the stony path splits into two "
        "forks, one climbing toward distant blue peaks, one descending into dark pine forest. A faint pale "
        "glow leaks from the jade shard at his chest through the cloth. Wind-bent pines, wet grey stone, "
        "thin cloud. Muted grey-green palette. Composition keeps the upper third soft and empty for game "
        "text. Solitary, resolute, at a threshold.",
    },
    {
        "key": "bc_c3_a01a_trac_linh_dai",
        "name": "Trắc linh đài — Ngũ Linh Căn",
        "doan": "c3_a01a",
        "use": "Đặt tay lên quả cầu thủy tinh: năm luồng sáng mỏng lóe lên rồi tắt, đám đệ tử xung quanh cười nhạo (c3_a01a).",
        "body": "A blue-stone testing platform on a cold misty mountainside at early morning, seen at eye "
        "level. A thin young man in patched grey-brown hemp stands with one palm pressed to a crystal orb "
        "set in a carved stone pedestal; five thin threads of coloured light, gold green blue red brown, "
        "flare inside the glass and are already fading. Around the platform, a loose crowd of young "
        "disciples in neat grey-blue sect robes watch with open amusement or indifference. Wet flagstones, "
        "pine branches, cold white mist. Composition keeps the upper third soft and empty for game text. "
        "Exposed, humiliated, quietly stubborn.",
    },
    {
        "key": "bc_c3_a01b_phuc_kich_doan_xe",
        "name": "Phục kích đoàn xe vật tư",
        "doan": "c3_a01b",
        "use": "Đường mòn sát sơn môn: hai mũi phi kiếm rỉ sét xé bụi, đám tán tu đói lao vào đoàn xe (c3_a01b).",
        "body": "A narrow mountain road one day's walk from a sect gate, seen at eye level. A wooden supply "
        "cart loaded with sacks and crates has stopped crookedly on the stones; two rusty flying swords "
        "tear out of the roadside brush, trailing dust, and ragged starving rogue cultivators in mismatched "
        "leather and hemp surge from cover. A thin young man in patched grey-brown hemp stands among the "
        "sect labourers, hand on a plain sword hilt, watching the ambush unfold. Cold grey light, dust "
        "haze, dark pines. Composition keeps the upper third soft and empty for game text. Sudden, "
        "dangerous, chaotic.",
    },
    # ─ Ngoại môn ─
    {
        "key": "bc_c3_a02_bach_duoc_vien",
        "name": "Bạch Dược Viên — tạp dịch và Triệu Khải",
        "doan": "c3_a02",
        "use": "Động phủ tạp dịch hẹp, vườn thuốc sườn bắc; Triệu Khải tới gây chuyện (c3_a02).",
        "body": "Terraced herb beds on a damp northern mountainside in flat grey daylight, seen at eye "
        "level. A narrow cave dwelling is cut into the slope behind, just wide enough for one person to sit "
        "cross-legged; baskets of cut roots and drying bundles hang by the entrance. A thin young man in "
        "patched grey-brown hemp kneels among the herbs, mud on his sleeves. Facing him stands an outer "
        "disciple of about twenty in a cleaner grey-blue robe, chin lifted, one hand resting on a sword "
        "hilt. Wet stone, low cloud, muted green and grey. Composition keeps the upper third soft and empty "
        "for game text. Tense, petty, watchful.",
    },
    {
        "key": "bc_c3_a03_phuong_ngoai_mon",
        "name": "Phường ngoại môn — mua đan và bùa",
        "doan": "c3_a03",
        "use": "Khu trao đổi đệ tử ngoại môn: gã mặt sẹo bán đan rẻ và Kim Cương Phù (c3_a03).",
        "body": "A crowded trading lane inside an outer-sect compound at midday, seen at eye level. Wooden "
        "stalls under patched awnings display small porcelain pill bottles, folded yellow talismans, cheap "
        "jade slips and worn weapons. A scarred vendor with a too-wide smile leans across his counter, "
        "pushing two bottles and a stack of gold-edged talismans toward a thin young man in patched "
        "grey-brown hemp. Disciples in grey-blue robes pass behind, carrying baskets. Dusty warm light, "
        "muted earth colours. Composition keeps the upper third soft and empty for game text. Busy, "
        "bargain-hunting, slightly crooked.",
    },
    {
        "key": "bc_c3_a04_gap_han_lap",
        "name": "Gặp Hàn Lập bên tường đá rêu",
        "doan": "c3_a04",
        "use": "Trời sập tối, Hàn Lập xuất hiện bên tường đá, cảnh báo về Hắc Phong Lâm (c3_a04).",
        "body": "A quiet corner of a sect herb garden at dusk, seen at eye level. A moss-stained stone wall "
        "runs along one side; wet flagstones and low herb beds fade into blue shadow. Two young men stand "
        "close, speaking low: a thin youth in patched grey-brown hemp, and a calm young man of the same age "
        "in worn dark grey-blue robes, eyes scanning the garden for listeners. A single paper lantern glows "
        "far off. Deep blue dusk, moss green, no bright colour. Composition keeps the upper third dark and "
        "calm for game text. Secretive, cautious, comradely.",
    },
    # ─ Hắc Phong Lâm ─
    {
        "key": "bc_c3_a05_hac_phong_lam",
        "name": "Hắc Phong Lâm — vào rừng đen",
        "doan": "c3_a05",
        "use": "Tổ đội bốn người tiến vào Hắc Phong Lâm; Triệu Khải giấu phi kiếm phù trong tay áo (c3_a05).",
        "body": "The edge of a black pine forest under thick grey mist, seen at eye level. Four cultivators "
        "walk in single file along a faint trail between huge dark trunks: a broad smiling young man in a "
        "clean grey-blue robe in the middle, a young woman in similar robes beside him, a thin youth in "
        "patched grey-brown hemp at the rear, and one more disciple ahead. The broad young man's sleeve "
        "hangs oddly, a folded talisman half-hidden in his palm. Wet black bark, pale fog, dead needles "
        "underfoot. Composition keeps the upper third soft and empty for game text. Closed in, false, "
        "ominous.",
    },
    {
        "key": "bc_c3_a06_phan_boi",
        "name": "Phản bội — Yêu Lang lao ra",
        "doan": "c3_a06",
        "use": "Chạm khóm linh thảo trăm năm: Yêu Lang lao ra, Triệu Khải chặn đường lui của Lâm Uyển (c3_a06).",
        "body": "A clearing in a black pine forest at dusk, seen at eye level. A huge grey-black wolf demon "
        "with matted fur and burning amber eyes lunges from behind a mossy boulder toward a clump of "
        "glowing herbs. A young woman in grey-blue robes stumbles back, off balance; behind her a broad "
        "young man in the same robes flicks a burning red talisman not at the beast but across her retreat, "
        "his face cold. A thin youth in patched hemp is half-hidden at the edge of the clearing, sword "
        "drawn. Fog, torn earth, scattered needles. Composition keeps the upper third dark and empty for "
        "game text. Betrayal, violence, split-second choices.",
    },
    {
        "key": "bc_c3_a06a_phan_sat",
        "name": "Phản sát Triệu Khải",
        "doan": "c3_a06a",
        "use": "Thần thức đâm vào thức hải Triệu Khải; phù lôi và đòn bên sườn của Lâm Uyển kết liễu (c3_a06a).",
        "body": "The same forest clearing a heartbeat later, seen at eye level. A broad young man in a "
        "grey-blue robe is frozen mid-turn, eyes wide and unfocused, one hand still raised with a talisman; "
        "blue-white lightning from a thrown talisman cracks across his shoulder, and a young woman in the "
        "same robes drives a short blade in from his flank. A thin youth in patched hemp stands a few paces "
        "off, two fingers pressed to his temple, face pale with strain. Burnt needles, drifting smoke, the "
        "wolf demon dead at the edge of frame. Composition keeps the upper third dark and empty for game "
        "text. Brutal, decisive, cold.",
    },
    {
        "key": "bc_c3_a06b_ngu_ong",
        "name": "Ngư ông đắc lợi — sau phiến đá rêu",
        "doan": "c3_a06b",
        "use": "Nấp sau phiến đá, chờ Yêu Lang gục và Triệu Khải bò tới gốc linh thảo mới bước ra (c3_a06b).",
        "body": "A forest clearing after a one-sided fight, seen at eye level from behind a moss-covered "
        "boulder in the foreground. The grey-black wolf demon lies dead in torn earth; a broad young man in "
        "a blood-soaked grey-blue robe staggers toward a clump of faintly glowing herbs, one arm clamped to "
        "his belly. A young woman's body lies still further off. In the shadow of the boulder, only the "
        "shoulder and watchful eye of a thin youth in patched hemp are visible. Low fog, broken branches, "
        "cold green-grey light. Composition keeps the upper third dark and empty for game text. Patient, "
        "calculating, grim.",
    },
    {
        "key": "bc_c3_a06c_do_toi",
        "name": "Đổ tội — ngọc bội bên gốc linh thảo",
        "doan": "c3_a06c",
        "use": "Ném mảnh ngọc bội khắc gia huy của Triệu Khải cạnh gốc linh thảo rồi lặng lẽ rút lui (c3_a06c).",
        "body": "The edge of the same clearing at deep dusk, seen at eye level from low behind a fallen "
        "trunk. A thin young man in patched grey-brown hemp crouches and sets a small carved jade token, "
        "its family crest visible, into the mud beside the roots of a glowing herb; his face is calm, "
        "deliberate. Behind him the clearing is already empty of the living, only dark shapes in the fog. "
        "Wet black earth, pale herb light, blue-grey mist. Composition keeps the upper third dark and empty "
        "for game text. Quiet, cold, self-preserving.",
    },
    # ─ Trở về, tu luyện, nhận nhiệm vụ ─
    {
        "key": "bc_c3_a07_du_chan",
        "name": "Dư chấn — trở về ngoại môn",
        "doan": "c3_a07",
        "use": "Tin chuyến đi bị dìm dưới hồ sơ; kẻ tạp dịch Ngũ Linh Căn cúi đầu giữa đám đông (c3_a07).",
        "body": "A busy outer-sect administrative yard in flat grey daylight, seen at eye level. Disciples "
        "in neat grey-blue robes queue at a long wooden counter piled with paper files; clerks stamp and "
        "sort without looking up. In the middle of the crowd a thin young man in patched grey-brown hemp "
        "keeps his head lowered, a bundle of herbs under one arm, deliberately unremarkable. High stone "
        "walls, wet flagstones, a bare tree. Muted grey and brown. Composition keeps the upper third soft "
        "and empty for game text. Invisible, watchful, restrained.",
    },
    {
        "key": "bc_c3_a08_song_tu_tang9",
        "name": "Song tu — đột phá tầng chín",
        "doan": "c3_a08",
        "use": "Linh dược thành linh khí nóng rực; Tuyết Cơ hiện ra, đẩy tu vi vượt tầng tám lên tầng chín (c3_a08).",
        "body": "A small stone cave at night, seen at eye level. A thin young man in patched hemp sits "
        "cross-legged on a flat rock, back straight, sweat on his brow; pale gold and cold blue threads of "
        "qi spiral around his torso and along his arms. Facing him kneels a beautiful woman in a flowing "
        "pale-cyan and white robe, long black hair loose, palms raised, a faint white mist pooling around "
        "her knees. A single candle, empty pill bottles, a jade shard glowing between them. Composition "
        "keeps the upper third dark and calm for game text. Intimate, intense, on the edge of breakthrough.",
    },
    {
        "key": "bc_c3_a09a_bang_nhiem_vu",
        "name": "Bảng nhiệm vụ — Huyết Sắc Thí Luyện",
        "doan": "c3_a09a",
        "use": "Tấm lệnh bài đỏ thẫm dán đầu bảng nhiệm vụ; đám đệ tử xôn xao, thoáng thấy bóng áo xanh (c3_a09a).",
        "body": "A stone mission board in an outer-sect courtyard at morning, seen at eye level. A crowd of "
        "disciples in grey-blue robes presses close to read a blood-red order slip freshly pasted at the "
        "top; the characters for a blood trial are just visible. At the edge of the crowd a thin young man "
        "in patched grey-brown hemp stands still, eyes on the notice; further off, a young woman in a blue "
        "robe turns away into the crowd. Cold white light, wet stones, bare branches. Composition keeps the "
        "upper third soft and empty for game text. Rumour, opportunity, unease.",
    },
    # ─ Bị bám đuôi, Hắc Phong Phường ─
    {
        "key": "bc_c3_b01_duoi_bam_rung_dem",
        "name": "Bị bám đuôi — rừng đêm",
        "doan": "c3_b01",
        "use": "Đi vòng qua ba con suối xóa dấu; lửa trại giả vừa nhen, Tuyết Cơ cảnh báo có người theo (c3_b01).",
        "body": "A dense forest at night, seen at eye level from beside a small false campfire under a rock "
        "overhang. A thin young man in patched hemp crouches just outside the firelight, listening; the "
        "flame is small and newly lit, throwing orange light on wet roots. In the darkness between trunks, "
        "two faint silhouettes stand motionless, barely visible. A pale woman's shadow seems to form in the "
        "mist beside the youth, one finger raised. Black-green night, one warm flame. Composition keeps the "
        "upper third dark and empty for game text. Hunted, silent, about to turn.",
    },
    {
        "key": "bc_c3_b02_chien_loi_pham",
        "name": "Chiến lợi phẩm — dọn hiện trường",
        "doan": "c3_b02",
        "use": "Giải quyết hai kẻ bám đuôi, thu túi trữ vật, thiêu rụi hiện trường (c3_b02).",
        "body": "A forest clearing at night after a short, silent fight, seen at eye level. Two bodies in "
        "dark rogue-cultivator clothes lie among trampled ferns; a thin young man in patched hemp kneels "
        "between them, calmly emptying storage pouches into a cloth, a sword across his knees. A small fire "
        "is already catching at the underbrush nearby, smoke curling into the pines. Cold moonlight, orange "
        "flame, black trunks. Composition keeps the upper third dark and empty for game text. Cold, "
        "efficient, first time.",
    },
    {
        "key": "bc_c3_b03_hac_phong_phuong",
        "name": "Hắc Phong Phường — chợ trong khe núi",
        "doan": "c3_b03",
        "use": "Khe núi quanh năm không nắng; đẩy pháp khí cũ lấy linh thạch, mắt quét chợ (c3_b03).",
        "body": "A narrow market street wedged into a deep canyon that never sees direct sun, seen at eye "
        "level. Wooden stalls and hanging cloth awnings crowd both sides; lamps burn at midday under a "
        "strip of pale sky far above. Hooded rogue cultivators in mismatched robes bargain over weapons, "
        "jade slips and pill bottles. A thin young man in patched grey-brown hemp stands at a stall, laying "
        "out an old talisman and a chipped artifact, eyes moving over the crowd. Damp stone, smoke, muted "
        "brown and green. Composition keeps the upper third dark and empty for game text. Secretive, "
        "transactional, watchful.",
    },
    {
        "key": "bc_c3_b04_mac_lao_ban_do",
        "name": "Mặc Lão — tấm bản đồ da thú",
        "doan": "c3_b04",
        "use": "Mặc Lão kéo lại thì thầm, trải tấm da thú vẽ động phủ cổ tu ngoài hẻm núi tây (c3_b04).",
        "body": "A shadowed corner of a canyon market, seen at eye level across a low stone table. An old "
        "rogue cultivator with clouded eyes and a shrewd mouth leans in, one hand flattening a worn animal-"
        "hide map marked with faded ink lines; his other hand lifts a single finger. A thin young man in "
        "patched hemp sits opposite, listening, a few spirit stones on the table between them. Hanging "
        "cloth, a guttering lamp, damp rock walls. Warm dim light, deep shadows. Composition keeps the "
        "upper third dark and empty for game text. Conspiratorial, greedy, cautious.",
    },
    # ─ Phế tích đêm ─
    {
        "key": "bc_c3_b05_phe_tich_dem",
        "name": "Phế tích đêm — kẻ khống chế con mồi",
        "doan": "c3_b05",
        "use": "Nấp sau tảng đá rêu ngoài phế tích: gã tán tu mặt lạnh đang khống chế một người (c3_b05).",
        "body": "A ruined stone platform in a forest clearing at night, seen at eye level from behind a "
        "moss-covered boulder in the foreground. Broken pillars and a collapsed arch frame a bare earth "
        "floor; a cold-faced rogue cultivator in dark leather stands over a bound figure, a drawn blade "
        "in one hand and a small jade box in the other. A thin young man in patched hemp is visible only as "
        "a shoulder and a watchful eye behind the boulder. Moonlight, low mist, black pines. Composition "
        "keeps the upper third dark and empty for game text. Hidden, tense, about to intervene.",
    },
    {
        "key": "bc_c3_b05a_cuu_nguoi",
        "name": "Cứu người — thần thức và phù công",
        "doan": "c3_b05a",
        "use": "Thần thức đánh vào tâm trí gã kia, hai lá phù công kích; cắt phù trói cho nữ tu (c3_b05a).",
        "body": "The ruined platform a heartbeat later, seen at eye level. The cold-faced rogue cultivator "
        "reels, one hand pressed to his temple, sword arm dropping; two talismans burst in blue-white light "
        "against his chest. A thin young man in patched hemp steps out from behind the boulder, fingers "
        "still raised. At the base of a broken pillar a young woman in torn grey robes sits bound by a "
        "faintly glowing spirit rope, looking up. Dust, moonlight, scattered stone. Composition keeps the "
        "upper third dark and empty for game text. Fast, decisive, dangerous.",
    },
    {
        "key": "bc_c3_b05b_doat_bao",
        "name": "Đoạt bảo — im lặng trong bóng tối",
        "doan": "c3_b05b",
        "use": "Chọn im lặng, đợi gã kia lảo đảo mang hộp ngọc rời phế tích rồi mới ra tay (c3_b05b).",
        "body": "The ruined platform at deeper night, seen at eye level from the shadow of a broken wall. A "
        "wounded rogue cultivator limps away between the pillars, one arm clamped to his side, a small jade "
        "box clutched against his chest. In the foreground, half in darkness, a thin young man in patched "
        "hemp watches without moving, sword held low, face unreadable. The bound woman is a still shape "
        "behind him. Cold moonlight, drifting mist, black pines. Composition keeps the upper third dark and "
        "empty for game text. Patient, ruthless, quiet.",
    },
    # ─ Huyết Linh Đan, cắt đuôi, tin thí luyện ─
    {
        "key": "bc_c3_b06_huyet_linh_dan",
        "name": "Huyết Linh Đan — hộp ngọc và Tuyết Cơ",
        "doan": "c3_b06",
        "use": "Mở hộp ngọc: ba viên Huyết Linh Đan đỏ sẫm; Tuyết Cơ hiện bên ánh lửa, cảnh báo đồ ma đạo (c3_b06).",
        "body": "A small cave shelter at night, seen at eye level. A thin young man in patched hemp kneels "
        "beside a low fire, holding open a palm-sized jade box; inside, three dark red pills glisten like "
        "dried blood. Across the fire a beautiful woman in a pale-cyan and white robe has half-formed out "
        "of white mist, long black hair loose, her teasing expression gone serious, one hand raised in "
        "warning. Warm firelight, cold mist, rough stone walls. Composition keeps the upper third dark and "
        "calm for game text. Temptation, warning, unease.",
    },
    {
        "key": "bc_c3_b07_cat_duoi",
        "name": "Cắt đuôi — xóa dấu ở Hắc Phong Phường",
        "doan": "c3_b07",
        "use": "Nghe có kẻ định bán tin về tán tu thần thức dị thường; lập tức xóa dấu chân, đổi chỗ ở (c3_b07).",
        "body": "A muddy back lane at the edge of a canyon market at dusk, seen at eye level from low. A thin "
        "young man in patched hemp crouches by a puddle, smoothing over boot prints with a flat stone and "
        "scattering dry needles across the mud; his pack is already on his shoulder. Behind him the market "
        "lamps glow between hanging cloths; ahead the lane empties into dark pine forest. Wet stone, blue "
        "dusk, one distant lamp. Composition keeps the upper third dark and empty for game text. Wary, "
        "methodical, leaving no trace.",
    },
    {
        "key": "bc_c3_b08_tin_thi_luyen",
        "name": "Tin Huyết Sắc Thí Luyện",
        "doan": "c3_b08",
        "use": "Cảnh giới ổn định tầng chín; tin thất đại phái lan tới giới tán tu: Huyết Sắc Thí Luyện mở (c3_b08).",
        "body": "A camp of rogue cultivators in a dark forest clearing at night, seen at eye level. Around a "
        "low fire, men and women in mismatched leather and hemp crowd together, listening to a messenger "
        "who holds up a scrap of red paper; their faces are greedy, afraid, eager. At the edge of the fire "
        "a thin young man in patched hemp sits apart, listening without joining, a sword across his knees. "
        "Orange firelight, black trunks, thin smoke. Composition keeps the upper third dark and empty for "
        "game text. Rumour, hunger, danger.",
    },
    {
        "key": "bc_c3_b09b_nhin_hoang_phong",
        "name": "Nhìn Hoàng Phong — trước Huyết Sắc Thí Luyện",
        "doan": "c3_b09b",
        "use": "Đứng trên mỏm đá cao nhìn dãy Hoàng Phong giữa mây; siết ngọc cốt, tự mình tới tầng chín (c3_b09b).",
        "body": "A high rock ledge above the treeline at cold dawn, seen at eye level from behind a thin "
        "young man in patched grey-brown hemp. He stands with his back to the viewer, one hand closed "
        "around a faintly glowing jade shard at his chest, looking out over a vast range of blue-grey "
        "peaks half-buried in cloud; far below, a narrow valley and the pale line of a sect road. Wind "
        "moves his worn robe, a few pine branches frame the ledge. Cold blue and grey, thin gold at the "
        "horizon. Composition keeps the upper third soft and empty for game text. Solitary, determined, "
        "on the eve of a trial.",
    },
]

DOAN_CUA_ANH = {s["doan"]: s["key"] for s in SCENES}

NHOM_CANH = [
    {"ma": "c3-hoang-phong", "phan": "c3-hoang-phong", "ten": "Rời Thái Nam — Hoàng Phong Sơn",
     "mota": "Hai lối phía trước; trắc linh đài Ngũ Linh Căn; phục kích đoàn xe.",
     "keys": ["bc_c3_p01_hai_loi", "bc_c3_a01a_trac_linh_dai", "bc_c3_a01b_phuc_kich_doan_xe"],
     "mau": ["nv_chinh_mau"]},
    {"ma": "c3-ngoai-mon", "phan": "c3-hoang-phong", "ten": "Ngoại môn — tạp dịch & phường mua bán",
     "mota": "Bạch Dược Viên; gã mặt sẹo bán đan; gặp Hàn Lập bên tường đá.",
     "keys": ["bc_c3_a02_bach_duoc_vien", "bc_c3_a03_phuong_ngoai_mon", "bc_c3_a04_gap_han_lap"],
     "mau": ["nv_chinh_mau", "nv_han_lap_mau"]},
    {"ma": "c3-hac-phong-lam", "phan": "c3-hoang-phong", "ten": "Hắc Phong Lâm — phản bội & phản sát",
     "mota": "Vào rừng đen; Yêu Lang; Triệu Khải phản bội; phản sát; ngư ông; đổ tội.",
     "keys": ["bc_c3_a05_hac_phong_lam", "bc_c3_a06_phan_boi", "bc_c3_a06a_phan_sat",
              "bc_c3_a06b_ngu_ong", "bc_c3_a06c_do_toi"],
     "mau": ["nv_chinh_mau"]},
    {"ma": "c3-tu-luyen", "phan": "c3-hoang-phong", "ten": "Trở về — tu luyện & nhận nhiệm vụ",
     "mota": "Dư chấn ngoại môn; song tu đột phá tầng chín; bảng nhiệm vụ Huyết Sắc Thí Luyện.",
     "keys": ["bc_c3_a07_du_chan", "bc_c3_a08_song_tu_tang9", "bc_c3_a09a_bang_nhiem_vu"],
     "mau": ["nv_chinh_mau", "nv_tuyet_co_mau"]},
    {"ma": "c3-bi-bam", "phan": "c3-hoang-phong", "ten": "Bị bám đuôi — rừng đêm",
     "mota": "Lửa trại giả; hai kẻ theo dõi; dọn hiện trường.",
     "keys": ["bc_c3_b01_duoi_bam_rung_dem", "bc_c3_b02_chien_loi_pham"],
     "mau": ["nv_chinh_mau", "nv_tuyet_co_mau"]},
    {"ma": "c3-hac-phong-phuong", "phan": "c3-hoang-phong", "ten": "Hắc Phong Phường — chợ đen",
     "mota": "Chợ trong khe núi; Mặc Lão bán bản đồ động phủ cổ tu.",
     "keys": ["bc_c3_b03_hac_phong_phuong", "bc_c3_b04_mac_lao_ban_do"],
     "mau": ["nv_chinh_mau"]},
    {"ma": "c3-phe-tich", "phan": "c3-hoang-phong", "ten": "Phế tích đêm — cứu người & đoạt bảo",
     "mota": "Kẻ khống chế con mồi; thần thức + phù công; chọn im lặng đoạt hộp ngọc.",
     "keys": ["bc_c3_b05_phe_tich_dem", "bc_c3_b05a_cuu_nguoi", "bc_c3_b05b_doat_bao"],
     "mau": ["nv_chinh_mau"]},
    {"ma": "c3-huyet-linh", "phan": "c3-hoang-phong", "ten": "Huyết Linh Đan — cắt đuôi & tin thí luyện",
     "mota": "Ba viên đan đỏ; Tuyết Cơ cảnh báo; xóa dấu; tin Huyết Sắc Thí Luyện; nhìn Hoàng Phong.",
     "keys": ["bc_c3_b06_huyet_linh_dan", "bc_c3_b07_cat_duoi",
              "bc_c3_b08_tin_thi_luyen", "bc_c3_b09b_nhin_hoang_phong"],
     "mau": ["nv_chinh_mau", "nv_tuyet_co_mau"]},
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
