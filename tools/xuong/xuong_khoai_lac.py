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
        "town. Carved wooden lattice, gauze curtains stirring in the night air, red lanterns, a "
        "small courtyard garden with plum blossoms and a stone path, deep indigo shadows and warm "
        "lantern glow. No people. Foreground: worn stone and a fallen blossom. Middle ground: the "
        "corridor and curtains. Background: moonlit garden and soft mist. Quiet, alluring, full of "
        "secrets."
    ),
}

_NPC = {
    "lieu_nhu_yen": (
        "Portrait of Liễu Như Yên, a gentle and refined performer of an eastern fantasy pleasure "
        "house. Soft oval face, warm almond eyes with a calm tender gaze, a faint gentle smile, "
        "long dark hair partly pinned with a pale jade hairpin and a few loose strands framing her "
        "cheek. She wears layered ivory and soft-green silk robes with subtle embroidered plum "
        "branches, a light gauze shawl over her arms; one hand rests on a guqin string, the other "
        "holds a folded fan. Poetic, graceful, a scholar's elegance. Background: dark teal shadow "
        "and warm lantern bokeh."
    ),
    "hong_diep": (
        "Portrait of Hồng Điệp, a sharp and teasing performer of an eastern fantasy pleasure "
        "house. Heart-shaped face, bright fox-like eyes with a playful knowing glint, one raised "
        "brow and a small confident smirk. Long black hair swept up with a red butterfly hairpin, "
        "a few loose strands falling across her cheek. She wears deep crimson and warm rose silk "
        "robes with fine gold thread, a translucent outer layer slipping from one shoulder; she "
        "holds a half-open folding fan near her lips. Bold, flirtatious, quick-witted. Background: "
        "red lantern glow and dark carved wood."
    ),
    "bach_lanh_suong": (
        "Portrait of Bạch Lãnh Sương, a proud and mysterious performer of an eastern fantasy "
        "pleasure house. Pale, fine-boned face, narrow cool eyes with a distant unreadable gaze, "
        "lips set in a faint neutral line. Long silver-white hair partly pinned with a carved "
        "frost-pattern hairpin, a few strands drifting as if in cold air. She wears layered "
        "white and ice-blue silk robes with silver embroidery, a thin gauze veil over her "
        "shoulders; one hand holds a closed fan. Elegant, cold, untouchable. Background: pale "
        "blue mist and deep indigo shadow."
    ),
}


def _prompt(body: str, framing: str) -> str:
    return TSA.STYLE_MAU + " " + body + " " + framing


def prompt_nen(khu: dict) -> str:
    return _prompt(_BODY[khu["ma"]], FRAMING_NEN)


def prompt_npc(npc: dict) -> str:
    return _prompt(_NPC[npc["ma"]], FRAMING_NPC)


def build_gop_prompt(khu: dict) -> str:
    """Prompt gộp cả khu: một khối style, các ảnh đánh số."""
    ds = [("9:16 dọc (1080×1920)", khu["anh_nen"], _BODY[khu["ma"]], FRAMING_NEN)]
    for npc in khu.get("npc", []):
        ds.append(("3:4 dọc (900×1200)", npc["anh"], _NPC[npc["ma"]], FRAMING_NPC))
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


def co_anh(file: str) -> bool:
    return TSAN.co_gi("klo/" + file)


def co_video(base: str) -> bool:
    return TSAN.co_gi("klo/" + base + ".mp4") or TSAN.co_gi("klo/" + base + ".webm")


def duong_anh(file: str) -> str:
    return TSAN.duong("klo/" + file)


def duong_video(base: str, duoi: str) -> str:
    return TSAN.duong("klo/" + base + "." + duoi)
