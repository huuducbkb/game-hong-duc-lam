"""Prompt tạo tiếng cho từng cảnh.

Mỗi prompt làm bốn việc:

1. Mở bằng một câu khai báo đầy đủ: dài bao lâu, chất âm gì, không khí gì, ở đâu.
2. Tả tiếng trong câu liền mạch, khoảng cách gắn tự nhiên vào câu.
3. Chốt bằng một thẻ chất âm ngắn, riêng cho cảnh đó.
4. Tạo tiếng bằng ElevenLabs Sound Effects (tối đa 450 ký tự/prompt) theo Quy tắc diễn xuất 3 lớp (trạng thái/chuyển biến, âm lượng/khoảng cách, nhịp nói/hơi thở) — xem `game/GIONG_NPC.md`.

CẢNH CÓ THOẠI: mọi cảnh mà đoạn truyện có lời ai đó nói đều phải có 1–2 câu tiếng
Hoa trong ngoặc 「」, kèm tuổi, giới và chất giọng. Không chỉ 21 cảnh nhóm "gap" —
cả cảnh nền cũng có NPC nói (Tuyết Cơ nhắc, sư huynh quát, ăn mày lẩm bẩm…). Bảng giọng ở `game/GIONG_NPC.md`.

Lời của NHÂN VẬT CHÍNH cũng lấy — đọc bằng giọng `nvc` (nam 18, ấm, nhiệt huyết). Chỉ bỏ câu
suy nghĩ trong đầu (`*...*`), vì không ai nói ra. Cảnh chỉ có nhân vật chính nói vẫn
phải có câu của nhân vật chính; từng bỏ sót nên `vuon_thuoc_im` mất câu 「多谢前辈。」.

Cảnh chỉ có giọng Hệ thống (máy, vô cảm, không phải NPC) thì để nguyên không
thoại, ví dụ khe_nui_dem, san_sau_anh_sang.

Đã bỏ lối cũ "No music, no speech, seamless loop." lặp ở cuối mọi prompt: game phát
mỗi file một lần rồi thôi, không lặp.
"""

PROMPT = {

    # --------------------------- CHÁY / TRẬN ---------------------------

    "cong_dong_doi_mat": (
        "10-second tense, near-silent ambience at a broken gate before blades meet. "
        "Close at the ear, slow breath and cloth shifting; a few paces ahead, "
        "breathing, boot scuffing stone, a blade drawn an inch. A woman's voice, "
        "25 to 30, experienced, sweet and clear, sultry, breathy, coyly inviting, "
        "low quiet whisper in the head, slow breathy pace, in Mandarin: "
        "「选吧。但记住我的规矩。」 Cold, coiled, intimate stone field recording."
    ),

    "cong_dong_giau": (
        "10-second suppressed ambience at a walled gate. Close in, fast shallow "
        "breathing, blade turned aside, boots sliding on stone, cloth snapping, "
        "short grunt. A woman's voice, 25 to 30, experienced, sweet and clear, "
        "sultry, breathy, coyly inviting, low hushed whisper in the head, slow "
        "breathy pace, in Mandarin: 「这就对了。」 then 「藏好。活过今晚比赢更重要。」 "
        "Small sounds echo off close stone. Restrained, dry stone field recording."
    ),

    "cong_dong_toan_luc": (
        "10-second sudden, loud ambience at a gate. Close in, heavy impact, air "
        "torn, gravel thrown, stone struck, breath bursting. A young man's "
        "hushed voice, ~25, startled, in Mandarin: 「你……用的是什么？」 Then a "
        "woman's voice, 25 to 30, experienced, sweet and clear, cool and "
        "displeased, no teasing, low quiet volume in the head, sharp steady "
        "pace, in Mandarin: 「快是快，可你露了。记住：有人开始注意你了。」 Punchy, "
        "enclosed stone field recording."
    ),

    "cong_dong_quyen": (
        "10-second dry bare-handed combat ambience at a gate. At the ear, fist "
        "strikes chest, forearm blocks, sleeves snap, feet pivot on stone, "
        "steady nose breathing. A woman's voice, 25 to 30, experienced, sweet "
        "and clear, sultry, breathy, coyly inviting, pleased and teasing, low "
        "whisper in the head, slow breathy pace, in Mandarin: "
        "「不错。凡人的武功用对地方，就是最好的盾。」 Tight, dry stone field recording."
    ),

    "cong_dong_hung_ba": (
        "10-second courtyard ambience built on one shout and echo. At the ear, "
        "breath held; a wordless shout echoes off the far wall, then silence. "
        "From deep dark, a hoarse heavy man's voice, ~45, far off, in Mandarin: "
        "「谁敢直呼我的名字？」 A woman's voice, 25 to 30, experienced, sweet and "
        "clear, sultry, breathy, coyly inviting, amused and teasing, low quiet "
        "whisper in the head, slow pace, in Mandarin: 「胆子不小。不过好。」 Tense, "
        "open stone courtyard field recording."
    ),

    "hoa_truong_cuu": (
        "10-second urgent ambience in a burning hall. Close fire roaring, "
        "crackling, timber snapping, embers falling. At the ear, heavy "
        "breathing, wood thrown aside. A boy's voice, ~14, thin and broken, "
        "gasps in Mandarin: 「师兄……谢谢你……」 then a woman's voice, 25 to 30, "
        "experienced, sweet and clear, firm and serious, low urgent volume "
        "in the head, clipped steady pace, in Mandarin: 「够了。你已经救到人了。现在顾自己的命。」 "
        "Smoke-damped field recording."
    ),

    # ------------------------ NÚI / KHE NÚI ------------------------

    "khe_nui_dem": (
        "10-second cold, narrow ambience in a rock ravine at night. Close at the "
        "ear, a few drops fall into a pool, sparse insects, quiet breathing. "
        "The ravine makes the wind sigh, forced through the gap and coming back "
        "off wet stone on both sides. Far above, wind crosses the open ridge. "
        "Tight, echoing, enclosed rock field recording."
    ),

    "khe_nui_chon": (
        "10-second physical ambience of hurried digging in a mountain ravine at "
        "night. Close in, a shovel blade cuts wet soil, gravel slides, earth "
        "lands on a pile, heavy breathing with effort, the shovel scrapes rock. "
        "Further out, wind through the ravine gap and distant insects. Rock "
        "walls close in, so the digging comes back off both sides. Cold, "
        "physical, enclosed rock field recording."
    ),

    # ---------------------------- SÂN TẬP ----------------------------

    "san_tap_ngay": (
        "10-second dense, hot midday ambience in a large training yard. At the "
        "ear, bare feet stamp packed earth and breath is forced out on each "
        "move. A few paces off, wooden staffs strike each other, a sharp whistle "
        "cuts across. Two young male disciples, both around twenty, mutter close; the first hushed "
        "and eager in Mandarin: 「听见没？野狼帮快打过来了。」 then a second, "
        "sharp and scared: 「嘘！想死啊？」 Rhythmic, busy, hot open-air field "
        "recording."
    ),

    "san_tap_chen_ep": (
        "10-second hostile, quiet ambience in a training yard as a ring of "
        "students closes in. Low laughter, a mocking hum, feet shuffling as they "
        "circle. A big young man's voice, loud and sneering, close in Mandarin: "
        "「瞧啊，新来的！棍子打得跟拍苍蝇一样。」 Then low and threatening: "
        "「过几天跟野狼帮动手，你就躲我后头。」 Tight, unpleasant, "
        "close-recorded yard ambience."
    ),

    "san_tap_cai_lai": (
        "10-second ambience of a training yard going silent after one slap. A "
        "big young man's voice, furious, close in Mandarin: 「放肆！」 Then a "
        "flat slap lands, and the whole yard goes completely quiet. After a "
        "beat, a low hum of reaction spreads through the crowd, sound only. Far "
        "off, the rest of the training has stopped too. Sharp, still, open-yard "
        "field recording."
    ),

    # ---------------------------- SÂN SAU ----------------------------

    "san_sau_luyen_dem": (
        "10-second deliberately small ambience of solitary late-night practice "
        "in a back yard. Everything at the ear: bare feet on packed earth, "
        "cloth moving, breath held and released through the nose, a fist "
        "passing through air, a quiet landing after a step. Far off, insects "
        "and one dog. Open night air, no reflection, sound dying fast. Small, "
        "secretive, open-night field recording."
    ),

    "san_sau_anh_sang": (
        "10-second still ambience under a huge old tree in a back yard at "
        "night. Close at the ear, quiet breathing and one insect very near. "
        "Overhead, leaves move in a light wind, a thick branch creaks slowly, "
        "leaves let go and land. Far off, crickets and a dog. The canopy "
        "deadens everything above. Damp, faintly uneasy, close-recorded night "
        "field recording."
    ),

    "san_sau_chon_lai": (
        "10-second hurried digging ambience in a night yard. Close in, a small "
        "shovel bites soft earth, soil pours, roots snap, leaves rustle, "
        "breathing quickens. A woman's voice, 25 to 30, experienced, sweet and "
        "clear, sultry, breathy, coyly inviting, dreamy and coaxing, low faint "
        "whisper in the head, slow breathy pace, in Mandarin: "
        "「你……已经碰过我了。别把我丢下。」 Muffled, secretive night field recording."
    ),

    # --------------------------- VƯỜN THUỐC ---------------------------

    "vuon_thuoc_gap": (
        "10-second warm, secluded morning ambience in a walled herb garden. A "
        "gentle breeze rustles dense herbal leaves. A bee buzzes close by, "
        "sparse delicate insects behind it. Dry stems snap underfoot. An old "
        "man's voice, dry and unhurried, close in Mandarin: 「新来的弟子？」 then "
        "「老夫莫大夫，照看这片药园。」 Warm, tranquil, intimate walled-garden "
        "field recording."
    ),

    "vuon_thuoc_hoi": (
        "10-second tense, quiet ambience in a walled herb garden, two people "
        "standing close and wordless. What carries is the shape of it: slow dry "
        "breathing close on the left, a younger breath held tight, a foot "
        "shifting. An old man's voice, quiet and steady, close in Mandarin: "
        "「我行医几十年，受伤的人我一眼就看得出。可你……不像受伤的人。」 Warm, "
        "hushed, walled-in garden field recording."
    ),

    "vuon_thuoc_im": (
        "10-second deliberate stillness in a walled herb garden. Close at the "
        "ear, dried herbs handled and quiet breathing. Then a young man's "
        "voice, 18, warm and passionate, low quiet volume, unhurried, in "
        "Mandarin: 「多谢前辈。」 Light wind in leaves, insects, distant bird, "
        "then long quiet stretches inside the walls. Warm, still, walled-in "
        "garden field recording."
    ),

    "vuon_thuoc_ngoc": (
        "10-second secretive ambience in a walled herb garden where a heavy "
        "object is handled. Close in, a jade object is set down on wood with a "
        "solid knock, cloth unwrapped, fingers brush stone. An old man's voice, "
        "casual but probing, close in Mandarin: 「你是自己来的？没人带你来？」 "
        "Near the ear, two low unhurried breaths. Warm, hushed, close-recorded "
        "garden ambience."
    ),

    "vuon_thuoc_dem": (
        "10-second careful night ambience of digging in a herb garden. Close at "
        "the ear, a small tool cuts soft soil, roots snap, earth pours out, "
        "breath held. Further out, leaves swept aside and insects in wet garden "
        "air. The wall keeps it close, and damp air deadens whatever tries to "
        "travel. Still, cool, patient, close-recorded night garden ambience."
    ),

    # ---------------------------- TÂN XÁ ----------------------------

    "tan_xa_dem": (
        "10-second dry ambience in a cramped wooden dorm at night. Close at "
        "the ear, a bed frame creaks, cloth shifts, slow breathing. A woman's "
        "voice, 25 to 30, experienced, sweet and clear, sultry, breathy, coyly "
        "inviting, lazy and teasing, faint low whisper inside the head, slow "
        "breathy pace, in Mandarin: 「坐好。我教你合欢宗的呼吸法。」 Dry, hushed, "
        "intimate room field recording."
    ),

    "dem_tap_kich": (
        "10-second ambience turning from quiet night to chaos. In a wooden "
        "dorm, insects, bed frame, quiet breathing; then a forest horn cuts in "
        "and fire ignites, blades clash, running feet, gate slamming. A woman's "
        "voice, 25 to 30, experienced, sweet and clear, sharp with quiet alarm, "
        "low urgent whisper in the head, never shouted, quick held-breath pace, "
        "in Mandarin: 「野狼帮来得比我预想的早。」 Tense night field recording."
    ),

    "tan_xa_sang": (
        "10-second ordinary morning ambience in a martial sect dormitory. Close "
        "in, a wooden door bangs open, sandals on stone, water poured from a "
        "bucket, a bed frame creaks. A big man's voice, around thirty, loud and blustering, in "
        "Mandarin: 「新来的！还躺着？」 then 「七玄门不养懒人。马上去练武场！」 "
        "Unremarkable, easy, lived-in room field recording."
    ),

    "quan_nuoc": (
        "10-second warm, crowded ambience in a dark corner of a roadside tea "
        "house. Close at the ear, a clay cup is set on wood, tea poured, coins "
        "counted, a stool scraping. A bearded man's voice, around forty, dropped low and "
        "secretive, close in Mandarin: 「野狼帮最近动静很怪。」 Then sharp and "
        "scared: 「嘘！乱说会丢命的。」 Warm, crowded, close-recorded tea house "
        "ambience."
    ),

    "tan_xa_song_tu": (
        "10-second quiet, intimate ambience in a dark room at night. At the "
        "ear, slow breathing, pulse, cloth shifting, faint inner hum. A woman's "
        "voice, 25 to 30, experienced, sweet and clear, sultry, breathy, coyly "
        "inviting, trembling and teasing, very low hushed whisper in the head, "
        "slow breathy pace, in Mandarin: 「别怕。只是借一点。」 Private, close, "
        "intimate room field recording."
    ),

    "tan_xa_kho_tu": (
        "10-second raw, quiet ambience of sitting in the dark after failure. "
        "Close in, breathing too fast and too heavy, then a long shaky exhale, "
        "then silence. A hand pressed against a chest, cloth twisted. A woman's "
        "voice, 25 to 30, experienced and worldly, sweet and clear, scolding and "
        "stern, the teasing gone, low quiet volume in the head, measured "
        "unhurried pace, in Mandarin: 「错了。你太急。引气是十年的事，不是一夜。」 "
        "Dry, bare, intimate room field recording."
    ),

    "tan_xa_suyt_lo": (
        "10-second tight, tense ambience of held breath in a dark dorm. Close "
        "in, breath held then released carefully. Outside on the wooden "
        "walkway, slow footsteps approach, pause, fade. A woman's voice, 25 to "
        "30, experienced, sweet and clear, barely audible hushed whisper in "
        "the head, very low volume, never shouted, urgent yet breath-held, in "
        "Mandarin: 「让我来。」 then fading, weaker, slower: 「不妙。我得睡一阵子。别叫我。」 "
        "Tight, hushed room field recording."
    ),

    "tan_xa_nghi_dem": (
        "10-second quiet dorm before dawn. At the ear, tired body on wood, "
        "long sigh, cloth shifting; wind through broken roof. A woman's voice, "
        "25 to 30, experienced, sweet and clear, sultry, breathy, coyly "
        "inviting, low quiet whisper in the head, slow breathy pace, in "
        "Mandarin: 「坐那干什么？」 then 「刚才那个瘦子往后山去了。他看过你。」 A young man's "
        "voice, 18, warm and passionate, low quiet volume, unhurried, in "
        "Mandarin: 「我知道了。」 Cold room field recording."
    ),

    "tan_xa_dot_pha": (
        "10-second deep, sub-heavy room under pressure. A low rumble rises, "
        "holds with shimmer, settles; held breath, slow release. A woman's "
        "voice, 25 to 30, experienced, sweet and clear, groggy drowsy "
        "half-asleep just waking, soft low volume in the head, pausing "
        "sharply, catching breath into bright genuine surprise and faint "
        "smile, in Mandarin: 「你上了一个台阶。炼气二层。半个月。比我预想的快。」 "
        "Deep low-frequency room ambience."
    ),

    "mon_phai_tan_hoang": (
        "10-second wide, empty ambience in the ruins of a martial sect just "
        "before dawn. Close at the ear, quiet breathing and ash shifting. "
        "Further out, wind through broken walls, loose roof tiles sliding. An "
        "old man's voice, around sixty, quiet and kind, close in Mandarin: "
        "「你活下来……就好。」 then 「拿着。护身的药，需要就用。」 Cold, empty, "
        "wide ruined field recording."
    ),

    "binh_minh_ngoc_cot": (
        "10-second high, clean dawn ambience at a mountain sect gate. Close at "
        "the ear, cloth flaps, quiet breathing; far down the valley, a temple "
        "bell strikes once. A woman's voice, 25 to 30, experienced, sweet and "
        "clear, drowsy, languid and sweet, just waking, soft low volume, slow "
        "pace, in Mandarin: 「你活过了第一夜。」 then cooler, steady, hushed: "
        "「在这武林里，你的修为是死罪。藏深一点。」 Clean, open mountain field recording."
    ),

    # ---------------------- CẢNH NHÓM "GAP" ----------------------

    "ngoc_cot": (
        "6-second still scene in a small wooden room at night. At the ear, "
        "oil-lamp flame ticks, slow breathing, straw mat shifts. A woman's "
        "voice, 25 to 30, experienced, sweet and clear, sultry, breathy, coyly "
        "inviting, low quiet whisper close to the ear, slow breathy pace, in "
        "Mandarin: 「你……终于来了。」 The glowing jade makes no sound. Warm, hushed, "
        "intimate room field recording."
    ),

    "tuyet_co": (
        "5-second scene in a wooden room at night with the lamp lit. A woman's "
        "voice, 25 to 30, experienced and worldly, sweet and clear, sultry, "
        "breathy, coyly inviting and flirtatious like a courtesan, low whisper "
        "close to the ear, slow unhurried breathy pace, speaks in Mandarin: "
        "「我先问你——你是谁？」 Under it, a tiny lamp flame ticks. Warm, "
        "hushed, tense intimate field recording."
    ),

    "tuyet_co_canh_giac": (
        "3-second scene in a still night room. A woman's voice, 25 to 30, "
        "experienced and worldly, sweet and clear, sultry, breathy, coyly "
        "inviting and flirtatious like a courtesan, unhurried and teasing, low "
        "whisper close to the ear, slow steady breathy pace, speaks in Mandarin: "
        "「若我想害你，你碰到玉的那一刻就已经死了。」 Soft room tone and one "
        "unsteady breath behind. Quiet, cool, intimate room field recording."
    ),

    "tuyet_co_than_phan": (
        "6-second scene in a quiet wooden room at night. A woman's voice, 25 to "
        "30, experienced and worldly, sweet and clear, sultry, breathy, coyly "
        "inviting and flirtatious like a courtesan, as if telling a secret, low "
        "hushed whisper close to the ear, slow unhurried breathy pace, speaks in "
        "Mandarin: 「我是雪姬。」 A lamp flame ticks faintly in still air. "
        "Warm, silk-smooth, faintly cold intimate field recording."
    ),

    "tuyet_co_dieu_kien": (
        "4-second scene in a silent night room. A woman's voice, 25 to 30, "
        "experienced and worldly, sweet and clear, sultry, breathy, coyly "
        "inviting and flirtatious like a courtesan, businesslike with teasing "
        "under it, low whisper close to the ear, slow deliberate breathy pace, "
        "speaks in Mandarin: 「签，还是不签？」 Only quiet room tone and one "
        "breath behind it. Hushed, tense, intimate room field recording."
    ),

    "tuyet_co_do_du": (
        "5-second scene in a night room, breath held. At the ear, breath stops "
        "and releases slowly, oil-lamp flame ticks, dry wood creaks. A woman's "
        "voice, 25 to 30, experienced, sweet and clear, sultry, breathy, coyly "
        "inviting, light, low whisper close to the ear, slow breathy pace, in "
        "Mandarin: 「一部分阳气。」 Tense, nothing loud. Warm, hushed room field "
        "recording."
    ),

    "tuyet_co_khe_uoc": (
        "4-second scene in a quiet night room. A woman's voice, 25 to 30, "
        "experienced and worldly, sweet and clear, sultry, breathy, coyly "
        "inviting and flirtatious like a courtesan, pleased now, low whisper "
        "close to the ear, slow breathy pace, speaks in Mandarin: 「好。把手给我。」 "
        "Then a softer breath: 「从今往后，你是主，我是仆。」 The lamp ticks. "
        "Warm, hushed, resolved intimate field recording."
    ),

    "han_lap_gap": (
        "4-second scene on a rocky path behind a mountain at night. A young man's "
        "voice, twenty, cold and guarded, level, low calm volume, unhurried, "
        "speaks with his back turned, close in Mandarin: 「跟了我一路，不累吗？」 "
        "Light night wind crosses rock, gravel shifts. Cool, open, intimate "
        "night field recording."
    ),

    "han_lap_that": (
        "6-second scene on a very still mountain night. A young man's voice, "
        "twenty, cold and guarded, slow, low calm volume, steady breath, speaks "
        "close in Mandarin: 「你可知道，我会怎么对待知道太多的人？」 Dead air "
        "around it, no wind, no insect. Bare, exposed, intimate night field "
        "recording."
    ),

    "han_lap_cuoi_tru": (
        "4-second scene in quiet night air. A young man's voice, twenty, cold "
        "and guarded, unimpressed, low calm volume, unhurried, speaks close in "
        "Mandarin: 「碰巧的人，不会天没亮就跟着别人上后山。」 Still night "
        "behind it. Cool, thin, intimate night field recording."
    ),

    "han_lap_hoi_nguoc": (
        "6-second scene on a still mountain night. A young man's voice, twenty, "
        "cold and guarded, an edge under it, low calm volume, unhurried, speaks "
        "close to the ear in Mandarin: 「今晚谁都有秘密。我不问你，你也别问我。」 "
        "Faint wind far off. Cool, sharp, intimate night field recording."
    ),

    "han_lap_bau_nuoc": (
        "5-second scene on a night mountain, very quiet. A water flask cap "
        "opens, one swallow, then a young man's voice, twenty, cold and "
        "guarded, almost warm, low calm volume, unhurried, speaks close in "
        "Mandarin: 「你和这里的人不一样。」 Light wind behind. Cool, quiet, "
        "almost warm intimate field recording."
    ),
}

# Chương 2 viết trong `prompt_am_ch2.py`, cùng khuôn bốn phần như trên.
from prompt_am_ch2 import PROMPT_CH2  # noqa: E402

PROMPT.update(PROMPT_CH2)

# Chỉ giữ prompt của cảnh tiếng còn thật trong truyện hiện tại.
try:
    from du_lieu_am import THEO_MA as _THEO_MA
    PROMPT = {k: v for k, v in PROMPT.items() if k in _THEO_MA}
except Exception:
    pass
