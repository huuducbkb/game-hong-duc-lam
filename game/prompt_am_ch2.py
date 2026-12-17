"""Prompt tạo tiếng cho 28 cảnh Chương 2 — viết đúng khuôn của Chương 1.

Khuôn bốn phần, y như `prompt_am.py`:

1. Mở bằng một câu khai báo: dài bao lâu, chất âm gì, ở đâu.
2. Tả tiếng trong câu liền mạch, khoảng cách gắn tự nhiên vào câu.
3. Chèn 1–2 câu thoại tiếng Hoa trong ngoặc 「」, kèm tuổi + giới + chất giọng,
   lấy từ chính đoạn truyện của cảnh (`game/chapters/chuong2.json`).
4. Chốt bằng một thẻ chất âm ngắn, riêng cho cảnh đó. Dùng Boba AI (không giới hạn
   ký tự) theo chuẩn `game/GIONG_NPC.md`.

Giọng lấy theo `game/GIONG_NPC.md`: Tuyết Cơ `A woman's voice, twenty-five,
flirtatious, bewitching, breathy, teasing`; Hàn Lập `young man's voice, twenty,
cold and guarded, level`; nhân vật chính `young man's voice, eighteen, warm and
passionate`.

Độ dài giữ như bản cũ: cảnh nền 10 giây, cảnh thoại ngắn 6 giây.
"""

PROMPT_CH2 = {

    # ---------------- Rời môn & Miếu hoang ----------------

    "c2_p01_roi_mon": (
        "10-second grey, wet ambience in a ruined sect courtyard after a funeral. "
        "Fine drizzle ticking on stone flags and bamboo leaves, water dripping from a "
        "broken eave, a temple bell tolling once far off, slow footsteps of men carrying "
        "a coffin. Close in, two young men's voices, around twenty, whispering, one "
        "weary, one wary, in Mandarin: 「门都散了，你打算去哪儿？」 「回家吧。」 "
        "Ash-damp, mournful, enclosed courtyard field recording."
    ),

    "c2_p02_mieu_hoang": (
        "10-second cold, lonely ambience in a ruined wayside shrine at night. Mountain "
        "wind works at the broken roof, a stream runs close by, one dry wooden door "
        "creaks, crickets in the grass, a small fire ticks. Then a woman's voice, "
        "25 to 30, experienced and worldly, sweet and clear, sultry, breathy, coyly "
        "inviting and flirtatious like a courtesan, speaking in a soft hushed voice "
        "directly in the head, low volume, slow unhurried teasing pace, in Mandarin: "
        "「照这样练，十年也开不了一重经脉。」 Eerie, hushed, hollow stone-and-wood "
        "field recording."
    ),

    "c2_p02a_song_tu": (
        "10-second hushed, intimate ambience in a ruined shrine at deep night. Thin mist "
        "moving, a robe sliding over stone, slow close breathing, water lapping outside, "
        "a faint jade hum. A woman's voice, 25 to 30, experienced and worldly, sweet and "
        "clear, sultry, breathy, coyly inviting and flirtatious like a courtesan, "
        "deliberately seductive, whispering barely audibly right at the ear, very low "
        "volume, slow lingering breath, in Mandarin: 「坐好，手放在膝上——乖。」 then, "
        "softer: 「别怕，我不咬人。」 Warm, breath-held, dangerous intimate field recording."
    ),

    "c2_p02b_binh_minh": (
        "10-second pale, cold ambience at a ruined shrine at first light. Early birds "
        "calling thin and far, a stream running low, frost-brittle grass, wind moving "
        "through pine tops, ash shifting in a dead fire. A woman's voice, 25 to 30, "
        "experienced and worldly, sweet and clear, starting drowsy and cool, the teasing "
        "gone, soft low volume directly in the head, steady measured pace, in Mandarin: "
        "「你怕我，还是怕那个代价？」 Grey, watchful, almost colourless mountain dawn "
        "field recording."
    ),

    # ---------------- Thái Nam Sơn Cốc & Chợ phiên ----------------

    "c2_p03_hem_nui": (
        "10-second closed, foggy ambience at the mouth of a mountain gorge. Cold wind "
        "hisses between wet rock walls, water threads down stone, a muffled footfall on "
        "gravel, cloth shifting as someone stops. A young man's voice, twenty, cold and "
        "guarded, level, low even volume from a few paces off, calm unhurried breath, in "
        "Mandarin: 「一个人？」 Grey, muffled, walled-in gorge field recording."
    ),

    "c2_p03a_gap_han_lap": (
        "6-second sparse ambience on a misty mountain gravel path. Two sets of footsteps "
        "part and fade in opposite directions, cloth brushing, light wind in wet pines. A "
        "young man's voice, eighteen, warm and passionate, moderate open volume, easy "
        "breath, steady pace, speaks once in Mandarin: 「那就集市上见。」 No answer comes "
        "back. Thin, open, fog-damp mountain field recording."
    ),

    "c2_p03b_hoi_tin": (
        "6-second dry, guarded ambience on a misty valley road. One short gust, a robe "
        "settling, a jade token clicking against a belt, gravel under a boot. A young "
        "man's voice, twenty, cold and guarded, clipped, low close volume, brisk measured "
        "pace with minimal breath, in Mandarin: 「东门老王家的兑钱摊，抽头最少。进去之后，"
        "各走各的。」 Restrained, close, fog-blurred field recording."
    ),

    "c2_p04_cho_phien": (
        "10-second crowded, half-hushed market ambience in a cultivation valley. Dozens of "
        "low bargaining voices at a distance, coins and jade tokens clicking, metal set on "
        "wood, talisman paper rustling, boots on flagstones. A man's voice, around forty, "
        "sharp and indignant, close in Mandarin: 「一颗下品灵石换这个缺口瓷瓶？你疯了。」 "
        "Dense, bright, watchful market field recording."
    ),

    "c2_p05_tra_quan": (
        "10-second close, low-key ambience at a tea stall on the edge of a market. Hot tea "
        "poured into a clay cup, the lid set down with a click, a bench creaking, "
        "footsteps passing behind, two voices murmuring at the next table. A man's voice, "
        "around thirty-five, lowered, warning, in Mandarin: 「听说有几个眼尖的盯着那排摊"
        "子，别跟不该碰的人抢。」 Warm, cramped, confidential tea-stall field recording."
    ),

    "c2_p06_sap_co_vat": (
        "10-second dry, dusty ambience at an old goods stall at day's end. A small wind "
        "chime tinkling, brittle paper scrolls shifting, dried herbs rustling, a warped "
        "wooden box lid creaking open, an old man's wet cough. A man's voice, around "
        "sixty, hoarse and slow, in Mandarin: 「一口价，半颗灵石一件，不还价。」 "
        "Faded, dusty, end-of-day market field recording."
    ),

    "c2_p06a_tranh_doat": (
        "6-second sudden, airless ambience at a market stall. The market noise drops away, "
        "a low spiritual pressure hums, a sword shifts a hair in its sheath, cloth "
        "tightens. A young man's voice, twenty, cold and guarded, flat, low tight volume "
        "close by, controlled steady breath, in Mandarin: 「你出手比我预想的快。」 "
        "Everything held still. Sharp, dry, dangerous stall field recording."
    ),

    "c2_p06b_giao_dich": (
        "6-second even, careful ambience at a market stall. Spirit stones knocked together "
        "once, a drawstring pulled tight, a box set down on cloth, a light afternoon wind. "
        "A young man's voice, twenty, cold and guarded, level, quiet even volume close by, "
        "slow deliberate pace, in Mandarin: 「这件东西，算我记下了。往后别挡我的路，我也不"
        "动你的。」 Dry, balanced, watchful stall field recording."
    ),

    # ---------------- Phục kích & Rừng thông ----------------

    "c2_p07_phuc_kich": (
        "10-second tight, dark ambience in a narrow stone alley behind a market. Wind "
        "pulls through the cracks, water drips onto packed earth, boots scuff stone, cloth "
        "scrapes a wall, breath held low. A man's voice, around thirty, rough and eager, "
        "in Mandarin: 「大哥，他就带了一把武林铁剑，干脆做了他！」 Then a second man, "
        "low: 「想拿就自己上来拿。」 Narrow, cold, wet-stone alley field recording."
    ),

    "c2_p08a_doat_tui": (
        "6-second violent, close ambience in a stone alley. A blade cuts air and strikes "
        "rock in a burst of sparks, a pouch strap snaps, boots twist on gravel, breath "
        "bursts out. A man's voice, around thirty, panicked, in Mandarin: 「他不是凡人武者！"
        "快跑！」 Tight, dry, echoing alley field recording."
    ),

    "c2_p08b_khoi_doc": (
        "6-second sudden, choking ambience in a stone alley. A clay packet cracks on rock, "
        "thick smoke hisses out and spreads, a man coughs hard, boots scatter and run. A "
        "man's voice, around thirty, coughing, in Mandarin: 「咳……这是什么鬼东西！」 Then, "
        "further off: 「快走，有埋伏！」 Muffled, grey, smoke-filled alley field "
        "recording."
    ),

    "c2_p09_rung_thong": (
        "10-second dark, uneasy ambience at the edge of a pine forest at dusk. Wind moves "
        "through needles in long surges, a dry twig snaps under a careful boot, pines "
        "creak, one owl calls far off. A man's voice, around thirty, hushed and eager, in "
        "Mandarin: 「听说北边出了升仙令，是真的吗？」 Cold, resinous, coming-night forest "
        "field recording."
    ),

    # ---------------- Khe núi & Quyết đấu Tà tu ----------------

    "c2_p10_tran_a": (
        "10-second cold, encircled ambience in a dark ravine at night. A low malevolent "
        "hum under everything, boots scraping and echoing off wet walls, ferns hissing in "
        "the wind, a blade tapped on stone. A man's voice, around thirty, cold and "
        "commanding, in Mandarin: 「先把石壁边那小子抓出来！」 Then, further off: "
        "「围住，别让他跑！」 Narrow, echoing, fog-filled ravine field recording."
    ),

    "c2_p10a_hop_tac": (
        "6-second explosive ambience in a dark ravine. Talismans ignite with a roar, "
        "fireballs tear down through the fog, sword qi whistles past rock, impacts crack "
        "and gravel scatters. A young man's voice, twenty, cold and guarded, sharp across "
        "the noise, raised controlled volume, brisk urgent pace with steady breath, in "
        "Mandarin: 「左边三个我来，那个受伤的头目你自己解决！」 Then, closer, lower: "
        "「小心，他们还有同伙！」 Dry, violent, fog-split ravine field recording."
    ),

    "c2_p10b_doc_chien": (
        "6-second fast, ragged ambience in a dark ravine. Blades cut air and ring off rock, "
        "a shockwave thumps the wall and drops gravel, boots slide, breath comes hard. A "
        "woman's voice, 25 to 30, experienced and worldly, sweet and clear, cool and "
        "sharp, speaking in a tight hushed whisper directly in the head, low controlled "
        "volume, never raised or shouted, urgent yet tightly breath-held and rapid, in "
        "Mandarin: 「他真气聚在肩井穴——直刺左肩，别犹豫！」 Then, closer: 「别让他来得及"
        "转刀！」 Tight, breathless, echoing ravine field recording."
    ),

    "c2_p10b_thua": (
        "6-second blunt, brutal ambience in a dark ravine. A protective talisman cracks "
        "and fails with a flat snap, a body slams down onto wet stone, a sword clatters "
        "away, wind drops to nothing. A man's voice, around thirty, cold and level, in "
        "Mandarin: 「够了。你还不够。下次，别没准备好就逞强。」 Hollow, heavy, empty "
        "ravine field recording."
    ),

    "c2_p11_thang_ta_tu": (
        "6-second short, brutal ambience in a dark ravine. A blade passes close, cloth "
        "tears, then sword qi punches through with a low boom and a body folds onto stone. "
        "A young man's voice, twenty, cold and guarded, unimpressed, low level volume "
        "close by, steady breath, in Mandarin: 「你下手比我以为的干脆。」 Then a young "
        "man's voice, eighteen, warm and passionate, quiet close volume, catching his "
        "breath, measured pace: 「我学这个，只为保命。」 Cold, final, fog-bound ravine "
        "field recording."
    ),

    "c2_p11a_chia_chien_loi": (
        "6-second quiet, grim ambience in a ravine after a fight. Wind moves through the "
        "gap, embers tick, a boot pushes something aside, spirit stones click together in "
        "a palm, a drawstring is pulled. A woman's voice, 25 to 30, experienced and "
        "worldly, sweet and clear, sultry, pleased and teasing, soft low volume in the "
        "head, relaxed unhurried pace, in Mandarin: 「知道跟那个多疑的家伙联手保命，你脑子"
        "不笨嘛。」 Cold, spent, ash-smelling ravine field recording."
    ),

    "c2_p11b_trong_thuong": (
        "6-second desperate, close ambience in a dark ravine. Steel rings off steel, a "
        "short sword spins away across stone, boots stumble and drag, breath tears in and "
        "out. A man's voice, around thirty, vicious, in Mandarin: 「死吧，小崽子！」 Then, "
        "further off: 「撤！附近有前辈！」 Wet, stumbling, panicked ravine field recording."
    ),

    # ---------------- Động phủ & Ngã rẽ Tông môn ----------------

    "c2_p12_dong_phu": (
        "10-second dry, enclosed ambience in a hidden rock cave. Water ticks into a shallow "
        "pool, a candle flame gutters and spits, breath slows and evens, cloth shifts on "
        "stone, the rock answers with a soft echo. A woman's voice, 25 to 30, experienced "
        "and worldly, sweet and clear, businesslike on the surface with a coy teasing edge "
        "underneath, quiet close volume, steady unhurried pace, in Mandarin: 「调息双修，"
        "帮你通第三脉、合上伤口——不是你想的那件事。」 Hushed, mineral, close cave field "
        "recording."
    ),

    "c2_p13_nga_re": (
        "10-second wide, open ambience on a hilltop above a misty valley at dawn. Wind runs "
        "over grass, early birds call far below, a bronze bell tolls once from the valley, "
        "mist shifts and thins. A young man's voice, around twenty, casual, in Mandarin: "
        "「今年宗门连外门弟子也收吗？」 Then a young man's voice, eighteen, warm and "
        "passionate, quiet reflective volume close by, unhurried breath: 「我还在考虑。」 "
        "Cold, bright, high-open hill field recording."
    ),

    "c2_p14a_tong_mon": (
        "10-second formal, open-air ambience at a sect reception platform. A great bronze "
        "bell rings out and decays, silk banners snap in a high wind, boots cross wooden "
        "planks, a low crowd murmur. A young man's voice, around twenty-five, brisk and "
        "official, in Mandarin: 「报上姓名出身，把手放到测灵根的石台上。」 Ceremonious, "
        "wind-bright, timber-and-banner field recording."
    ),

    "c2_p14b_hoang_phong": (
        "6-second measured, dusty ambience behind a sect procession. Boots strike stone "
        "steps in step, jade pendants and sheathed flying swords chime, cart wheels grind, "
        "dust hisses. A man's voice, around thirty, flat and suspicious, in Mandarin: "
        "「你跟着队伍做什么？」 Then a young man's voice, eighteen, warm and passionate, "
        "calm even volume, steady unhurried breath: 「我走我的路，只是借个方向。」 Dry, "
        "marching, road-dust field recording."
    ),

    "c2_p14c_an_than": (
        "10-second hushed, empty ambience on a deep forest path leaving a valley. Dry "
        "leaves crush under a slow boot, wind moves high in old trees, birds call and fall "
        "silent, the last bell fades behind. A woman's voice, 25 to 30, experienced and "
        "worldly, sweet and clear, light, languid and curious, soft low volume in the "
        "head, unhurried pace, in Mandarin: 「你选了条没有宗门庇护的孤路？」 Solitary, "
        "green, fading-away forest field recording."
    ),
}
