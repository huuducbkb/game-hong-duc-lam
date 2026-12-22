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
    "elena": "Elena Vạn Hoa, a confident European noblewoman, warm ivory skin, wavy chestnut hair, direct intelligent gaze. She wears a navy-blue fitted lace corset with a delicate floral lace overlay and a modest off-shoulder neckline, a thin bronze-gold belt, a low-rise navy silk skirt with a soft side slit, and a thin airy translucent gossamer gauze drape over one arm; tall full figure, elegant and opinionated, chin lifted.",
    "amara": "Amara Nguyệt Ảnh, a warm open African woman, deep brown skin, braided dark hair with gold ornaments, relaxed confident smile. She wears saffron-yellow and copper-brown silk wrapped asymmetrically off one shoulder, leaving the other shoulder and both arms bare, a narrow hammered-gold belt, a low-rise copper silk skirt with a soft slit, and a thin airy translucent gossamer gauze wound loosely around one wrist; athletic toned build, easy three-quarter stance.",
    "ngao_thanh_lam": "Ngao Thanh Lam, a regal dragon-clan woman, emerald-green eyes, long dark hair with silver ornaments, calm commanding presence. She wears an emerald-green fitted halter bodice with a low V neckline, edges trimmed in small polished jade scales and silver thread, bare shoulders, a thin silver dragon belt, a low-rise emerald silk skirt with a slit, and a thin airy translucent gossamer gauze in silver-green; tall stately build, cool regal gaze.",
    "ho_bach_vu": "Hổ Bạch Vũ, a direct righteous tiger-clan woman, amber eyes, black-and-white tiger-stripe markings on hair and skin, honest fearless expression. She wears an earth-orange fitted silk bodice with a low asymmetric neckline, a compact black leather shoulder harness and narrow leather waist belt, a short black-and-orange silk wrap skirt with a side slit, and a thin airy translucent gossamer gauze in amber; athletic strong build, bold three-quarter stance.",
    "ho_cam_tu": "Hồ Cẩm Tú, a clever alluring fox-spirit woman, fox-like amber eyes, subtle fox ears and a hint of a tail, knowing smile. She wears a plum-purple fitted corset bodice with delicate floral lace trim and sheer lace cap sleeves, a thin gold fox-head belt, a soft-pink low-rise silk skirt with a high slit, and a thin airy translucent gossamer gauze in pink; hourglass figure, playful tilted head.",
    "xa_mac_ngan": "Xà Mặc Ngân, a quiet unpredictable snake-spirit woman, narrow green eyes, sleek black hair, unreadable calm. She wears a deep black silk halter with a low draped cowl neckline, a narrow dark-green silk sash tied at one side of the waist, a pleated black-green low-rise skirt with a soft slit, and a thin airy translucent gossamer gauze in deep green; long soft slender figure, still three-quarter pose.",
    "phuong_xich_tieu": "Phượng Xích Tiêu, a passionate proud phoenix-clan woman, fiery eyes, proud lifted chin. She wears a fiery red fitted halter bodice with a low V neckline, edges trimmed in brilliant gold-and-crimson feather tufts, bare shoulders, a thin gold feather belt, a low-rise red silk skirt with a slit, and a thin airy translucent gossamer gauze in gold; tall elegant figure, proud three-quarter pose.",
    "huyen_tinh_nhi": "Huyền Tịnh Nhi, a patient steady turtle-clan woman, calm round face, gentle patient gaze. She wears a moss-green plain silk halter with a soft draped neckline, an amber-brown pleated low-rise skirt tied with a silk cord at one hip, a thin amber jade belt, and a thin airy translucent gossamer gauze in moss green; soft rounded dignified figure, serene three-quarter pose.",
    "ky_lan_chieu_duong": "Kỳ Lân Chiêu Dương, a straightforward gentle qilin-clan woman, serene eyes, quiet integrity. She wears a cream-gold plain glossy silk halter with a low round neckline and jade-white piping, no lace, a thin jade belt, a jade-white low-rise silk skirt with a soft slit, and a thin airy translucent gossamer gauze in cream; slender balanced figure, calm open gaze.",
    "ma_huyen_da": "Ma Huyền Dạ, a cold challenging demon-clan woman, sharp features, cool daring gaze. She wears a dark-purple fitted corset bodice with delicate black floral lace trim and sheer lace shoulder straps, a thin black leather-and-silver belt, a deep-red low-rise silk skirt with a high slit, and a thin airy translucent gossamer gauze in smoky purple; tall sharp figure, challenging three-quarter stance.",
    "moc_thanh_dao": "Mộc Thanh Đào, a kind approachable peach-tree spirit woman, soft eyes, warm gentle smile. She wears a peach-pink fitted silk halter with a low V neckline, delicate embroidered peach blossoms and thin green vine tendrils tracing the edges, bare shoulders, a slim green jade belt, a low-rise peach silk skirt with a slit, and a thin airy translucent gossamer gauze in fresh green; delicate slender figure, warm inviting pose.",
    "tung_bach_diep": "Tùng Bách Diệp, a calm listening ancient-tree spirit woman, quiet gaze, grounded patience. She wears a dark wood-brown plain silk halter with a low square neckline, edges appliquéd with thin pine needles and old-leaf vines, bare arms, a braided bark-and-jade belt, a pine-green low-rise silk skirt with a slit, and a thin airy translucent gossamer gauze in brown-green; tall steady figure, quiet three-quarter pose.",
    "da_xoa_le_quyen": "Dạ Xoa Lệ Quyên, a strong hot-tempered yaksha woman, fierce eyes, bold aggressive stance. She wears a wine-red fitted silk bodice with a low asymmetric neckline, a compact ash-grey leather chest harness and wide leather waist belt, a short ash-grey silk wrap skirt with a high slit, thin silver chains, and a thin airy translucent gossamer gauze in smoke grey; muscular athletic build, fierce three-quarter stance.",
    "quy_u_cam": "Quỷ U Cẩm, a deep melancholic ghost-clan woman, sorrowful eyes, quiet sadness. She wears a silver-grey fitted halter bodice with a low draped neckline, fine silver metallic thread embroidery like frost, a thin silver belt, a dark-indigo low-rise silk skirt with a soft slit, and layers of pale ice-blue thin airy translucent gossamer gauze trailing from one shoulder; frail slender figure, melancholy three-quarter pose.",
    "cuong_thi_to_tam": "Cương Thi Tố Tâm, a taciturn tough jiangshi woman, still expression, reserved strength. She wears a stone-blue plain silk halter with a low V neckline and pale-gold piping, no lace, a thin pale-gold belt, a low-rise stone-blue silk skirt with a clean slit, and a thin airy translucent gossamer gauze in grey; straight slender figure, still guarded gaze.",
    "hac_dieu_lang": "Hắc Diệu Lăng, a playful European gambler woman, dark hair, mischievous eyes, teasing smile. She wears a matte-black fitted lace corset with a delicate floral lace overlay and a low sweetheart neckline, a thin black velvet choker and gold chain belt, a deep-red low-rise silk skirt with a high slit, and a thin airy translucent gossamer gauze in black; clear hourglass figure, playful three-quarter pose.",
    "zara": "Zara Sa Mạc, a thoughtful quietly alluring African woman, dark skin, calm magnetic gaze. She wears cobalt-blue and gold silk wrapped off one shoulder, leaving the other shoulder bare, a narrow gold belt, a low-rise cobalt silk skirt with a soft slit, and a thin airy translucent gossamer gauze in gold wound loosely around one arm; tall balanced figure, serene three-quarter pose.",
    "bich_hai_dao": "Bích Hải Dao, a free soaring sea-dragon woman, deep blue eyes, wind-swept hair. She wears an ocean-blue fitted halter bodice with a low V neckline, edges trimmed in iridescent shell and tiny pearl scales, bare shoulders, a thin pearl belt, a white low-rise silk skirt with a flowing slit, and a thin airy translucent gossamer gauze in sea blue; flowing graceful figure, free three-quarter pose.",
    "bang_lien_hoa": "Băng Liên Hoa, a closed unsmiling ice-demon woman, pale blue eyes, cold reserve. She wears an ice-blue fitted halter bodice with a low V neckline, fine silver thread frost patterns and a sheer pale-purple gauze overlay, a thin silver belt, a pale-purple low-rise silk skirt with a slit, and a thin airy translucent gossamer gauze in ice white; tall thin graceful figure, cold distant gaze.",
    "tuyet_hac_nghi": "Tuyết Hạc Nghi, a refined crane-clan woman, serene eyes, elegant calm. She wears a jade-white plain silk halter with a low crossed neckline and ink-black piping, no lace, a thin black jade belt, an ink-black low-rise silk skirt with a soft slit, and a thin airy translucent gossamer gauze in white; petite but clearly adult figure, elegant three-quarter pose.",
    "lam_vu_phi": "Lâm Vũ Phi, a clever playful silver-wolf woman, silver-grey hair, teasing eyes, quick grin. She wears a grey-silver silk halter with a low asymmetric neckline, a deep-jade pleated low-rise skirt tied with a silk cord at one hip, a thin silver belt, and a thin airy translucent gossamer gauze in silver-grey; athletic agile build, playful three-quarter stance.",
    "thuong_lan_da": "Thương Lan Dạ, a calm experienced jade-dragon woman, warm eyes, quiet warm voice. She wears a deep-blue fitted halter bodice with a low V neckline, edges trimmed in pale-gold jade scales and tiny mother-of-pearl, bare shoulders, a thin gold belt, a pale-gold low-rise silk skirt with a soft slit, and a thin airy translucent gossamer gauze in blue-gold; poised mature figure, calm warm gaze.",
}


def _npc_mo_ta(ma: str) -> str:
    return _NPC[ma] + " Young adult woman aged 18–20, clearly adult."


def _prompt(body: str, framing: str) -> str:
    return TSA.STYLE_MAU + " " + body + " " + framing


def prompt_nen(khu: dict) -> str:
    return _prompt(_BODY[khu["ma"]], FRAMING_NEN)


COURTESAN_RULES = " ".join(
    (COURTESAN_ATTIRE_RULE, UNIQUE_OUTFIT_VARIETY_RULE, ALLURING_POSE_RULE))


def prompt_npc(npc: dict) -> str:
    return (_prompt(_npc_mo_ta(npc["ma"]), FRAMING_NPC) + " " + ADULT_RULE
            + " " + COURTESAN_RULES)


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
        "TEXT RULE: no text, no letters, no numbers, no calligraphy, no signature, no watermark, "
        "no logo in ANY image.",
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
        "TEXT RULE: no text, no letters, no numbers, no calligraphy, no signature, no watermark, "
        "no logo in ANY image.",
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
