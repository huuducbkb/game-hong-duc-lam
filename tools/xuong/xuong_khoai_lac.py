"""Dữ liệu và prompt cho mục Khoái Lạc Oa trong Xưởng video.

Media (đường dẫn, tên tệp) lấy từ `game/engine.py` — cùng nguồn với
`docs/game/engine.js` và `docs/game/play.html`. Prompt ảnh dùng đúng khối
`STYLE_MOI` mới nhất của Xưởng ảnh, không tự viết lại phong cách.
"""

from __future__ import annotations

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "game"))

from game import engine as E  # noqa: E402
from game import tai_san as TSAN  # noqa: E402
import tools_server as TSA  # noqa: E402

KHU = E.KLO_MEDIA

FRAMING_NEN = (
    "FRAMING: vertical 9:16 environmental shot, camera at eye level. Foreground detail at the "
    "lower edge, the main space in the middle ground, background fading into soft shadow; the "
    "upper third stays calm for a title or interface overlay."
)
FRAMING_NPC = (
    "FRAMING: upper-body portrait, the figure fills the right half of the frame, head in the "
    "upper-right quadrant, cropped by the bottom edge at waist level — no hands, no feet, no "
    "floor. The left side stays quieter and less detailed for interface text."
)
ADULT_RULE = (
    "ADULT CHARACTER RULE: every woman is a young adult aged 18–20, clearly an adult, with "
    "natural adult facial proportions, adult bone structure and a fully developed adult figure. "
    "No childlike features, no chibi, no moe proportions, no school-uniform look, no 3D render, "
    "no glossy anime cel shading. Tasteful, elegant, non-explicit."
)
COURTESAN_ATTIRE_RULE = (
    "COURTESAN ATTIRE RULE: dress every woman as an elegant high-class courtesan of Di Hồng Viện, "
    "not in heavy high-collared layered robes. Keep the silhouette light, fitted and breathable: "
    "a cropped fitted dudou-style halter top, or a low V-neck / off-shoulder silk bodice, with bare "
    "shoulders, visible collarbones, bare arms and a glimpse of a slim waist; pair it with a low-rise "
    "fluid silk skirt with a soft slit, a slender jade or gold belt, and a thin airy translucent "
    "gossamer gauze scarf draped loosely over one arm or around the waist, catching the lantern glow. "
    "The bust is fully lined with an opaque, tasteful, non-explicit modesty panel: no nudity, no "
    "transparent chest, no exposed cleavage below the collarbone line. Every outfit must look like "
    "real silk on a real adult body, not a costume uniform."
)
UNIQUE_OUTFIT_VARIETY_RULE = (
    "UNIQUE OUTFIT VARIETY RULE: each of the 25 women wears a different cut, fabric, sleeve "
    "treatment, skirt drape, belt and trim matched to her clan and personality. Never copy one "
    "common dudou and merely recolor it. Vary the group signatures: delicate floral lace and sheer "
    "lace sleeves for the lace group; plain glossy or matte silk with minimal piping for the plain "
    "silk group; asymmetric wrapped silk, leather harnesses, jade-scale or shell trim, brilliant "
    "feather trim, thin vine and leaf appliqué, frosty silver-thread gauze, or side-tied pleated "
    "silk for the clan-specific group. No two women may share the same bodice cut and skirt design."
)
ALLURING_POSE_RULE = (
    "ALLURING POSE RULE: three-quarter upper-body portrait, relaxed alluring posture, never stiff "
    "or frontal. Face, eyes and mouth must express that woman's own personality — tender, teasing, "
    "proud, mysterious, warm, cold, playful or melancholic as described — with a soft knowing smile, "
    "a lifted brow, a cool sidelong glance or a calm magnetic gaze. Background: soft gauze curtains, "
    "warm red-and-gold lantern glow and faint incense haze. Tasteful, elegant, non-explicit."
)
TEXT_RULE = (
    "TEXT RULE: no text, no letters, no numbers, no calligraphy, no signature, no watermark, "
    "no logo in ANY image."
)

_BODY = {
    "thanh_am_quan": (
        "A secluded tea-house parlour at night in an ancient eastern fantasy town. Low lacquered "
        "tea tables with silk cushions, a polished guqin resting on a carved stand, a porcelain "
        "teapot and cups, folded fans, a painted screen with misty mountains, red lanterns and a "
        "soft golden lamp, faint incense smoke curling in the air. No people. Foreground: the edge "
        "of a low table and a single cup. Middle ground: the tea set and the guqin. Background: "
        "carved lattice and warm shadow. Intimate, refined, secretive, inviting."
    ),
    "do_phuong": (
        "A clandestine gambling parlour at night in an ancient eastern fantasy town. A low round "
        "table with a lacquered dice bowl, scattered bronze coins and tally sticks, red curtains, "
        "hanging lanterns, thin smoke, and a few shadowed seated silhouettes with faces obscured. "
        "No readable signs, no numbers, no text. Foreground: the dice bowl and coins. Middle "
        "ground: the table and silhouettes. Background: red curtains and deep shadow. Tense, "
        "seductive, dangerous, a place where fortune changes hands."
    ),
    "di_hong_vien": (
        "A secluded moonlit corridor of an elegant pleasure house in an ancient eastern fantasy "
        "town. Carved wooden lattice, rows of warm red lanterns, gauze curtains stirring in the "
        "night air, a small courtyard garden with plum blossoms and a stone path, deep indigo "
        "shadows and warm lantern glow. No people. Foreground: worn stone and a fallen blossom. "
        "Middle ground: the lantern-lit corridor and curtains. Background: moonlit garden and soft "
        "mist. Quiet, alluring, full of secrets."
    ),
}

# Mỗi giai nhân một câu tiếng Anh: giữ đúng giống người, tính cách, màu sắc và vóc dáng,
# nhưng mỗi người một kiểu trang phục hoa khôi riêng. Không thêm chi tiết nhạy cảm.
_NPC = {
    "lieu_nhu_yen": "Liễu Như Yên, a gentle refined performer, soft oval face, warm almond eyes, calm tender smile, long dark hair with a pale jade hairpin. She wears a plain glossy ivory silk dudou halter with a soft rose-pink piped edge and no lace, a thin carved jade belt, a low-rise rose-pink silk skirt with a soft front slit, and a thin airy translucent gossamer gauze stole drifting from one elbow; slender and graceful, relaxed three-quarter pose, tender gaze.",
    "hong_diep": "Hồng Điệp, a sharp teasing performer, heart-shaped face, bright fox-like eyes, one raised brow and a confident smirk, long black hair with a red butterfly hairpin. She wears a cinnabar-red fitted corset-style bodice with delicate floral lace trim along the low sweetheart neckline, sheer lace cap sleeves, a thin gold chain belt, a low-rise amber-gold silk skirt with a high side slit, and a thin airy translucent gossamer gauze scarf in warm red; balanced graceful figure, teasing sidelong glance.",
    "bach_lanh_suong": "Bạch Lãnh Sương, a proud mysterious performer, pale fine-boned face, narrow cool eyes, lips in a faint neutral line, long silver-white hair with a carved frost hairpin. She wears a snow-white plain silk halter with a low V neckline and ice-blue piping, no lace, a thin carved frost-jade belt, a pale ice-blue low-rise silk skirt with a clean slit, and a thin airy translucent gossamer gauze veil over one shoulder; tall slender and cold, distant three-quarter pose.",
    "ngao_thanh_lam": "Ngao Thanh Lam, a regal dragon-clan woman, emerald-green eyes, long dark hair with silver ornaments, calm commanding presence. She wears an emerald-green fitted halter bodice with a low V neckline, edges trimmed in small polished jade scales and silver thread, bare shoulders, a thin silver dragon belt, a low-rise emerald silk skirt with a slit, and a thin airy translucent gossamer gauze in silver-green; tall stately build, cool regal gaze.",
    "ho_bach_vu": "Hổ Bạch Vũ, a direct righteous tiger-clan woman, amber eyes, black-and-white tiger-stripe markings on hair and skin, honest fearless expression. She wears an earth-orange fitted silk bodice with a low asymmetric neckline, a compact black leather shoulder harness and narrow leather waist belt, a short black-and-orange silk wrap skirt with a side slit, and a thin airy translucent gossamer gauze in amber; athletic strong build, bold three-quarter stance.",
    "ho_cam_tu": "Hồ Cẩm Tú, a clever alluring fox-spirit woman, fox-like amber eyes, subtle fox ears and a hint of a tail, knowing smile. She wears a plum-purple fitted corset bodice with delicate floral lace trim and sheer lace cap sleeves, a thin gold fox-head belt, a soft-pink low-rise silk skirt with a high slit, and a thin airy translucent gossamer gauze in pink; hourglass figure, playful tilted head.",
    "xa_mac_ngan": "Xà Mặc Ngân, a quiet unpredictable snake-spirit woman, narrow green eyes, sleek black hair, unreadable calm. She wears a deep black silk halter with a low draped cowl neckline, a narrow dark-green silk sash tied at one side of the waist, a pleated black-green low-rise skirt with a soft slit, and a thin airy translucent gossamer gauze in deep green; long soft slender figure, still three-quarter pose.",
    "nam_cung_uyen": "Half-body 3:4 portrait of a serene breathtaking young adult East Asian cultivator courtesan (18-20), pure refined oval face, calm cool dark eyes holding hidden warmth, gentle faint smile, glossy dark hair pinned half-up with a luminous pale-jade crescent hairpin. Wearing a minimalist alluring smooth pearl-white and pale sky-blue silk pavilion ruqun (no lace): wide low-cut smooth satin bodice with opaque lining revealing her graceful collarbone and shoulders, thin airy translucent ice-blue gauze outer sleeves drifting off her arms, slender silver-blue waist sash with jade tassel. Relaxed three-quarter pose, head slightly tilted, lightly touching a jade ribbon. Soft silver moonlight and warm crimson lantern rim light against sheer curtains and incense haze.",
    "tu_linh_tien_tu": "Half-body 3:4 portrait of a dazzling captivating young adult East Asian courtesan (18-20), exquisite symmetrical features, luminous slightly upturned eyes gleaming with wit and effortless allure, soft plum-rose lips curving into a subtle enchanting smile, long silky dark hair styled with silver-and-amethyst floral hairpins. Wearing an alluring purple and silver silk dudou halter bodice trimmed with delicate violet floral lace, opaque lined chest, bare shoulders and collarbone, ultra-sheer amethyst gossamer gauze wrap drifting across her forearms, low-waisted silver-sashed silk skirt. Confident poised three-quarter pose holding a translucent silk round fan half-raised. Warm golden-violet lantern bokeh, sheer rose drapes and drifting incense.",
    "mac_thai_hoan": "Half-body 3:4 portrait of a gentle wistful young adult East Asian beauty (18-20), delicate soft face, expressive misty dark eyes with quiet tenderness, tender slight smile, silky dark hair loosely braided over one shoulder with tiny white pearl pins. Wearing a delicate lightweight blush-pink and cream chiffon-silk pavilion dress: fitted low-cut bodice with slender silk straps and opaque lining, soft translucent sheer petal-pink gauze sleeves sliding off her bare shoulders, dainty pearl waist cord. Soft languid three-quarter pose resting her fingertips near a porcelain wine cup. Warm amber candlelight and drifting peach blossoms against shadowed wooden lattice.",
    "tran_xao_thien": "Half-body 3:4 portrait of a graceful modest-yet-alluring young adult East Asian courtesan (18-20), warm delicate face with a soft blush on her cheeks, shy affectionate eyes glancing sideways, soft gentle smile, glossy dark hair with a golden-jade leaf hairpin. Wearing a lightweight pale jade-green and warm cream pleated silk wrap top (off-the-shoulder, no lace): fitted opaque-lined draped bodice exposing one collarbone and graceful shoulders, airy sheer ivory silk shawl across her arms, low silk waist sash. Demure three-quarter pose slightly turning away while peeking back warmly. Soft warm lantern glow and sheer curtains in a wooden corridor.",
    "nguyen_dao": "Half-body 3:4 portrait of a hauntingly alluring young adult East Asian courtesan (18-20), pale refined features, deep mysterious melancholic eyes, softly parted lips, long midnight-black hair cascading loosely with a slender silver-obsidian hairpin. Wearing an enchanting lightweight ink-black and deep plum silk ensemble: low V-neck opaque-lined embroidered silk bodice, gossamer ultra-sheer smoky-violet gauze sleeves and drifting shoulder veil exposing her collarbone and bare shoulders, delicate silver waist chain. Poised melancholic three-quarter pose gently holding a dark silk folding fan. Moody crimson lantern rim light mingled with cool night mist through arched lattice doors.",
    "nghien_le": "Half-body 3:4 portrait of a soft sweet-tempered young adult East Asian courtesan (18-20), gentle rounded oval face, calm warm eyes, quiet welcoming smile, smooth dark hair gathered low with a delicate lotus-bud jade hairpin. Wearing a smooth lotus-pink and ivory embroidered silk dudou halter top (no lace, opaque lined chest), revealing her bare shoulders, collarbone, and a soft glimpse of slender waist, paired with a translucent sheer cream silk scarf draped over her forearms and pale gold sash. Relaxed gentle three-quarter pose pouring or cradling a small celadon cup. Warm lantern light and soft misty drapes behind her.",
    "ngan_nguyet": "Half-body 3:4 portrait of a playful striking young adult East Asian wolf-spirit courtesan (18-20), luminous sharp silver-grey eyes gleaming with mischievous charm, bright teasing half-smile, flowing silky silver-white hair with subtle delicate fluffy white wolf ears tucked naturally into the hair. Wearing a fitted lightweight silver-white and pale ice-blue tie-front silk crop bodice (opaque lined chest, slender side ties), light white fur-trim accents along the shawl edges, bare shoulders and collarbone, sheer drifting pale-blue gauze scarf. Lively tilted three-quarter pose resting her chin lightly on one hand. Cool moonlit silver rim light balanced with warm crimson lantern glow.",
    "han_van_chi": "Half-body 3:4 portrait of a sweet gentle young adult East Asian courtesan (18-20), fresh delicate face, earnest soft eyes with a hint of shyness, gentle timid smile, dark hair tied half-up with woven green silk ribbons and tiny golden floral pins. Wearing a soft lightweight young-moss green and pale gold silk pavilion top embroidered with fine vine leaves (no lace, opaque lined chest), off-the-shoulder sheer ivory gauze sleeves, slender woven sash with a small jade charm. Relaxed gentle three-quarter pose holding a delicate sprig of plum blossom. Warm golden lantern light and blurred green-bamboo screens behind.",
    "dong_huyen_nhi": "Half-body 3:4 portrait of a brazenly charming young adult East Asian courtesan (18-20), captivating fox-like dark eyes sparkling with playful provocation, confident crimson-lipped smirk, glossy dark hair styled high with twin gold-and-peach blossom hairpins. Wearing a bold cropped peach-red and deep rose silk dudou halter bodice trimmed with delicate floral lace (opaque lined chest), bare shoulders, collarbone, and slender waist glimpsed above a low-waisted fluttering crimson gauze skirt and gold chain sash. Coquettish three-quarter pose leaning slightly forward with a half-open silk fan near her lips. Rich warm crimson lantern bokeh and sheer silk drapes.",
    "mo_bai_linh": "Half-body 3:4 portrait of a cool dignified young adult East Asian courtesan (18-20), calm sculpted face, composed steady dark eyes, restrained cool slight smile, sleek dark hair swept neatly with a slender emerald-jade hairpin. Wearing a minimalist smooth jade-teal and pure white silk V-neck pavilion bodice (no lace, opaque lined chest), off-the-shoulder translucent white silk ribbons drifting cleanly down her bare arms, narrow silver-embroidered sash. Poised elegant three-quarter pose standing by a wooden balustrade. Cool moonlight and warm subtle amber lantern edge light, drifting night mist.",
    "van_tu_nguyet": "Half-body 3:4 portrait of a bright spirited young adult East Asian courtesan (18-20), cheerful luminous eyes, lively warm smile, dark hair styled in a breezy loose updo with pearl-and-coral pins and soft wisps. Wearing a lightweight vibrant cerulean-blue and pearl-white asymmetrical one-shoulder wrapped silk top (opaque lined chest), exposing one bare shoulder and slender collarbone, breezy translucent white gauze scarf fluttering around her forearms, low silk sash with dangling sea-pearl tassel. Energetic natural three-quarter pose glancing cheerfully over her shoulder. Warm glowing golden lanterns and sea-mist courtyard backdrop.",
    "yen_nhu_yen": "Half-body 3:4 portrait of a regal alluring young adult East Asian noble courtesan (18-20), sharp aristocratic beauty, knowing composed dark eyes, subtle confident smile, glossy dark hair piled gracefully high with ornate gold-and-ruby phoenix hairpins. Wearing a lavish deep crimson and antique-gold brocade corset-style silk bodice trimmed with fine gold embroidery and delicate dark lace edges (opaque lined chest), bare sculpted shoulders and collarbone, ultra-sheer crimson gauze shawl trailing off her arms, rich gold waist clasp. Commanding poised three-quarter pose gently holding a small golden wine goblet. Dramatic warm amber lantern light and deep lacquer-wood hall background.",
    "mac_phuong_vu": "Half-body 3:4 portrait of a clever vivacious young adult East Asian courtesan (18-20), sharp bright eyes with playful intelligence, confident curved smile, glossy dark hair pinned up asymmetrically with warm amber-and-gold hairpins. Wearing a sleek lightweight saffron-gold and soft tangerine silk halter dudou top (no lace, opaque lined chest) tied delicately behind her neck, bare shoulders and slender midriff glimpse, paired with a low-waisted side-tied amber silk skirt and sheer golden gauze scarf. Relaxed poised three-quarter pose resting one elbow lightly on a carved wooden railing. Warm golden candlelight and blurred red lantern corridor.",
    "bang_phuong": "Half-body 3:4 portrait of a breathtaking frosty young adult East Asian ice-clan courtesan (18-20), alabaster complexion, piercing cool ice-blue eyes, aloof poised gaze, subtly parted pale-rose lips, long gleaming dark-blue-black hair adorned with crystalline silver frost hairpins. Wearing an alluring frosted ice-blue and snow-white silk pavilion dress made of shimmering sheer frost-matte gauze over an opaque silver-lined sweetheart bodice, delicate silver shimmer trim, bare shoulders and collarbone, flowing translucent icy silk shawl. Proud regal three-quarter pose, head held slightly high. Crisp silver moonlight contrasted with a faint warm lantern rim light.",
    "lang_ngoc_linh": "Half-body 3:4 portrait of a striking proud young adult East Asian courtesan-noble (18-20), bold handsome-yet-feminine features, clear resolute dark eyes with subtle warmth, confident restrained smirk, dark hair pulled half-high with an ornate bronze-and-star-sapphire crown pin. Wearing a sleek lightweight deep sapphire-blue and antique-bronze fitted silk bodice with refined subtle metallic armor-style shoulder trim (opaque lined chest), leaving her collarbones and bare upper arms free, paired with a translucent sheer navy gauze waist drape and gold sash. Confident upright three-quarter pose hand resting lightly near a bronze waist pendant. Warm golden lantern glow and starry dark eaves behind.",
    "mai_ngung": "Half-body 3:4 portrait of an ethereal delicate young adult East Asian beauty (18-20), soft porcelain features, clear luminous gentle eyes, faint tender smile, silky dark hair half-pinned with pale pink plum-blossom hairpins and loose strands along her neck. Wearing a feather-light layered plum-blossom pink and pure white sheer silk gauze pavilion dress over an opaque fitted cream silk bodice, slender delicate shoulder straps, bare shoulders and collarbone, airy floating gossamer scarf draped softly down her arms. Graceful soft three-quarter pose gently clasping her silk scarf. Soft silver moonlight mingling with warm rosy lantern light and drifting petals.",
    "tong_ngoc": "Half-body 3:4 portrait of a composed sophisticated young adult East Asian courtesan (18-20), balanced graceful features, perceptive calm eyes, serene poised faint smile, glossy dark hair styled in a refined low chignon with silver-and-lavender jade pins. Wearing an understated luxurious pale lavender and silver-grey pleated matte silk off-the-shoulder top (no lace, opaque lined chest), revealing her smooth collarbone and bare shoulders, flowing translucent pale-grey gauze sleeves, minimalist silver waist belt. Calm graceful three-quarter pose holding a delicate folded paper fan. Balanced warm amber candlelight and quiet shadowed silk screens.",
    "van_lo": "Half-body 3:4 portrait of a commanding alluring young adult East Asian cultivator courtesan (18-20), refined striking features, sharp intelligent eyes with composed mature confidence, subtle knowing half-smile, glossy dark hair swept into an elegant high twist with slender silver-moonstone pins. Wearing an aristocratic deep indigo and moonlit-silver fitted silk bodice with opaque lining and fine metallic silver embroidery along the low sweetheart neckline, airy translucent dark-indigo gossamer gauze capelet draped loosely off her bare shoulders, silver-tasseled sash. Poised dignified three-quarter pose glancing coolly at the viewer. Rich golden-and-silver lantern rim light against misty wooden arches.",
}

def _npc_mo_ta(ma: str) -> str:
    t = _NPC[ma]
    return t if ("18-20" in t or "18–20" in t) else t + " Young adult woman aged 18–20, clearly adult."


def _prompt(body: str, framing: str) -> str:
    return TSA.STYLE_MAU + " " + body + " " + framing


def prompt_nen(khu: dict) -> str:
    return _prompt(_BODY[khu["ma"]], FRAMING_NEN) + " " + TEXT_RULE


COURTESAN_RULES = " ".join(
    (COURTESAN_ATTIRE_RULE, UNIQUE_OUTFIT_VARIETY_RULE, ALLURING_POSE_RULE))


def prompt_npc(npc: dict) -> str:
    return (_prompt(_npc_mo_ta(npc["ma"]), FRAMING_NPC) + " " + ADULT_RULE
            + " " + COURTESAN_RULES + " " + TEXT_RULE)


def chia_lo(ds: list, moi_lo: int = 3) -> list:
    return [ds[i:i + moi_lo] for i in range(0, len(ds), moi_lo)]


def _build_lo(ds: list, tieu_de: str, co_adult: bool = False) -> str:
    """Prompt gộp tối đa 3 ảnh: phần đầu dùng chung một lần, rồi 3 prompt."""
    so = "1 image" if len(ds) == 1 else f"{len(ds)} images"
    dong = [
        f'TASK: Create {so} for the "Khoái Lạc Oa" area of the Vietnamese cultivation '
        f'game "Hồng Đức Tu Tiên Lộ" — {tieu_de}.',
        "Produce the images ONE BY ONE, in the order below, each as a SEPARATE image at its own "
        "aspect ratio.",
        "",
        "SHARED ART STYLE (apply to EVERY image): " + TSA.STYLE_MOI,
        "",
    ]
    if co_adult:
        dong += [ADULT_RULE, COURTESAN_RULES, ""]
    dong += [
        TEXT_RULE,
        "",
    ]
    for i, (ti_le, file, body, framing) in enumerate(ds, 1):
        dong.append(f"{i}. {file} — {ti_le}")
        dong.append(f"   {body} {framing}")
        dong.append("")
    return "\n".join(dong)


def build_gop_prompt_lo_nen() -> str:
    ds = [( "9:16 dọc (1080×1920)", khu["anh_nen"], _BODY[khu["ma"]], FRAMING_NEN)
          for khu in KHU]
    return _build_lo(ds, "lô 3 ảnh nền: Thanh Âm quán, Đổ phường, Di Hồng Viện", False)


def build_gop_prompt_lo_npc(ds_npc: list) -> str:
    ds = [("3:4 dọc (900×1200)", npc["anh"], _npc_mo_ta(npc["ma"]), FRAMING_NPC)
          for npc in ds_npc]
    return _build_lo(ds, f"lô {len(ds)} chân dung giai nhân 18–20 tuổi", True)


def build_gop_prompt(khu: dict) -> str:
    """Prompt gộp cả khu: một khối style, các ảnh đánh số."""
    ds = [("9:16 dọc (1080×1920)", khu["anh_nen"], _BODY[khu["ma"]], FRAMING_NEN)]
    for npc in khu.get("npc", []):
        ds.append(("3:4 dọc (900×1200)", npc["anh"], _npc_mo_ta(npc["ma"]), FRAMING_NPC))
    so = "1 image" if len(ds) == 1 else f"{len(ds)} images"
    dong = [
        f'TASK: Create {so} for the "Khoái Lạc Oa" area of the Vietnamese cultivation '
        f'game "Hồng Đức Tu Tiên Lộ" — {khu["ten"]} {khu["icon"]}.',
        "Produce the images ONE BY ONE, in the order below, each as a SEPARATE image at its own "
        "aspect ratio.",
        "",
        "SHARED ART STYLE (apply to EVERY image): " + TSA.STYLE_MOI,
        "",
        TEXT_RULE,
        "",
    ]
    if khu.get("npc"):
        dong += [ADULT_RULE, COURTESAN_RULES, ""]
    for i, (ti_le, file, body, framing) in enumerate(ds, 1):
        dong.append(f"{i}. {file} — {ti_le}")
        dong.append(f"   {body} {framing}")
        dong.append("")
    return "\n".join(dong)


def _ten_trong_klo(duong: str) -> str:
    """`assets/klo/x.jpg` hoặc `klo/x.jpg` -> `x.jpg`."""
    ten = (duong or "").lstrip("/")
    for tien_to in ("assets/klo/", "klo/"):
        if ten.startswith(tien_to):
            return ten[len(tien_to):]
    return ten


def ds_tep_klo() -> set[str]:
    """Tên tệp thật đang có trong docs/assets/klo/ lúc dựng trang."""
    thu_muc = TSAN.ASSETS / "klo"
    try:
        return {p.name for p in thu_muc.iterdir() if p.is_file()}
    except OSError:
        return set()


def co_anh(file: str) -> bool:
    ten = _ten_trong_klo(file)
    return ten in ds_tep_klo() or TSAN.co_gi("klo/" + ten)


def co_video(base: str) -> bool:
    ten = _ten_trong_klo(base)
    co = ds_tep_klo()
    return (ten + ".mp4" in co or ten + ".webm" in co
            or TSAN.co_gi("klo/" + ten + ".mp4") or TSAN.co_gi("klo/" + ten + ".webm"))


def _duong_klo(ten: str) -> str:
    """Ưu tiên tệp cục bộ vừa úp; có trên kho mới trỏ kho, còn lại trả đường dẫn local để báo thiếu nhanh."""
    trong = "klo/" + ten
    if (TSAN.ASSETS / trong).is_file() or not TSAN.co_gi(trong):
        return "../assets/" + trong
    return TSAN.duong(trong)


def duong_anh(file: str) -> str:
    return _duong_klo(_ten_trong_klo(file))


def duong_video(base: str, duoi: str) -> str:
    return _duong_klo(_ten_trong_klo(base) + "." + duoi)
