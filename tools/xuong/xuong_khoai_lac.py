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

# Một câu tiếng Anh cho từng giai nhân: giữ đúng giống người, tính cách, trang phục và
# vóc dáng trong bảng bàn giao. Không thêm chi tiết nhạy cảm.
_NPC = {
    "lieu_nhu_yen": "Liễu Như Yên, a gentle refined performer, soft oval face, warm almond eyes, calm tender smile, long dark hair with a pale jade hairpin, layered ivory and soft-pink Hanfu with wide sleeves, slender and graceful, holding a folded fan.",
    "hong_diep": "Hồng Điệp, a sharp teasing performer, heart-shaped face, bright fox-like eyes, one raised brow and a confident smirk, long black hair with a red butterfly hairpin, deep cinnabar-red and amber-gold silk with a lightly slit skirt, balanced graceful figure, holding a half-open fan.",
    "bach_lanh_suong": "Bạch Lãnh Sương, a proud mysterious performer, pale fine-boned face, narrow cool eyes, lips in a faint neutral line, long silver-white hair with a carved frost hairpin, layered snow-white and ice-blue silk with a thin gauze shawl, tall slender and cold.",
    "elena": "Elena Vạn Hoa, a confident European noblewoman, warm ivory skin, wavy chestnut hair, direct intelligent gaze, navy-blue and bronze-gold court gown with a modest off-shoulder neckline, tall full figure, elegant and opinionated.",
    "amara": "Amara Nguyệt Ảnh, a warm open African woman, deep brown skin, braided dark hair with gold ornaments, saffron-yellow and copper-brown silk wrapped over one shoulder with bare arms, athletic toned build, relaxed confident smile.",
    "ngao_thanh_lam": "Ngao Thanh Lam, a regal dragon-clan woman, emerald-green eyes, long dark hair with silver ornaments, high-collared dragon-scale ceremonial robe in emerald and silver, tall stately build, calm commanding presence.",
    "ho_bach_vu": "Hổ Bạch Vũ, a direct righteous tiger-clan woman, amber eyes, black-and-white tiger-stripe markings on hair and skin, short practical silk armor in earth-orange and black, athletic strong build, honest fearless expression.",
    "ho_cam_tu": "Hồ Cẩm Tú, a clever alluring fox-spirit woman, fox-like amber eyes, plum-purple and soft-pink layered gauze robe over a fitted silk dress, hourglass figure, subtle fox ears and a hint of a tail, knowing smile.",
    "xa_mac_ngan": "Xà Mặc Ngân, a quiet unpredictable snake-spirit woman, narrow green eyes, sleek black hair, deep black and dark-green high-collared cheongsam with a modest side slit, long soft slender figure, unreadable calm.",
    "phuong_xich_tieu": "Phượng Xích Tiêu, a passionate proud phoenix-clan woman, fiery eyes, red and gold feather-embroidered dance robe with bare shoulders, tall elegant figure, proud lifted chin.",
    "huyen_tinh_nhi": "Huyền Tịnh Nhi, a patient steady turtle-clan woman, calm round face, moss-green and amber-brown long robe with a round collar, soft rounded dignified figure, gentle patient gaze.",
    "ky_lan_chieu_duong": "Kỳ Lân Chiêu Dương, a straightforward gentle qilin-clan woman, serene eyes, cream-gold and jade-white silk robe embroidered with cloud patterns, slender balanced figure, quiet integrity.",
    "ma_huyen_da": "Ma Huyền Dạ, a cold challenging demon-clan woman, sharp features, dark purple and deep red robe with slashed shoulders and a leather belt, tall sharp figure, cool daring gaze.",
    "moc_thanh_dao": "Mộc Thanh Đào, a kind approachable peach-tree spirit woman, soft eyes, peach-pink and fresh-green layered gauze floral dress, delicate slender figure, warm gentle smile.",
    "tung_bach_diep": "Tùng Bách Diệp, a calm listening ancient-tree spirit woman, quiet gaze, dark wood-brown and pine-green raw-silk robe embroidered with old leaves, tall steady figure, grounded patience.",
    "da_xoa_le_quyen": "Dạ Xoa Lệ Quyên, a strong hot-tempered yaksha woman, fierce eyes, wine-red and ash-grey modernized battle dress with bare shoulders, muscular athletic build, bold aggressive stance.",
    "quy_u_cam": "Quỷ U Cẩm, a deep melancholic ghost-clan woman, sorrowful eyes, silver-grey and dark indigo long silk robe trailing to the floor, frail slender figure, quiet sadness.",
    "cuong_thi_to_tam": "Cương Thi Tố Tâm, a taciturn tough jiangshi woman, stone-blue and pale-gold high-collared modernized official robe, straight slender figure, still expression, reserved strength.",
    "hac_dieu_lang": "Hắc Diệu Lăng, a playful European gambler woman, dark hair, mischievous eyes, matte-black and deep-red classic corset and long skirt, clear hourglass figure, teasing smile.",
    "zara": "Zara Sa Mạc, a thoughtful quietly alluring African woman, dark skin, cobalt-blue and gold silk with a headscarf, tall balanced figure, calm magnetic gaze.",
    "bich_hai_dao": "Bích Hải Dao, a free soaring sea-dragon woman, deep blue eyes, dark ocean-blue and white silk dress with a modest open back, flowing graceful figure, wind-swept hair.",
    "bang_lien_hoa": "Băng Liên Hoa, a closed unsmiling ice-demon woman, pale blue eyes, ice-blue and pale-purple long robe with a V neckline, tall thin graceful figure, cold reserve.",
    "tuyet_hac_nghi": "Tuyết Hạc Nghi, a refined crane-clan woman, serene eyes, jade-white and ink-black crossed-collar robe embroidered with crane wings, petite but clearly adult figure, elegant calm.",
    "lam_vu_phi": "Lâm Vũ Phi, a clever playful silver-wolf woman, silver-grey hair, teasing eyes, grey-silver and deep-jade short crossed-collar robe with a silk belt, athletic agile build, quick grin.",
    "thuong_lan_da": "Thương Lan Dạ, a calm experienced jade-dragon woman, warm eyes, deep blue and pale-gold long silk dress with a modest side slit, poised mature figure, quiet warm voice.",
}


def _npc_mo_ta(ma: str) -> str:
    return _NPC[ma] + " Young adult woman aged 18–20, clearly adult."


def _prompt(body: str, framing: str) -> str:
    return TSA.STYLE_MAU + " " + body + " " + framing


def prompt_nen(khu: dict) -> str:
    return _prompt(_BODY[khu["ma"]], FRAMING_NEN)


def prompt_npc(npc: dict) -> str:
    return _prompt(_npc_mo_ta(npc["ma"]), FRAMING_NPC) + " " + ADULT_RULE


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
        dong += [ADULT_RULE, ""]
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
        ds.append(("3:4 dọc (900×1200)", npc["anh"], _npc_mo_ta(npc["ma"]), FRAMING_NPC + " " + ADULT_RULE))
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


def co_anh(file: str) -> bool:
    return TSAN.co_gi("klo/" + _ten_trong_klo(file))


def co_video(base: str) -> bool:
    ten = _ten_trong_klo(base)
    return TSAN.co_gi("klo/" + ten + ".mp4") or TSAN.co_gi("klo/" + ten + ".webm")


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
