#!/usr/bin/env python3
"""Xưởng tài nguyên: cung cấp prompt để copy + nhận ảnh upload (dạng base64 JSON).
Chạy: python3 tools_server.py   -> mở http://<host>:12001
Là công cụ tạm, xóa sau khi xong việc."""
import base64
import glob
import html as html_lib
import io
import json
import mimetypes
import os
import re
import sys
from urllib.parse import parse_qs, urlparse
from http.server import BaseHTTPRequestHandler, HTTPServer

ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

try:
    from game import nhan_dien_anh as ND  # nhận diện ảnh (Gemini vision)
except Exception:
    ND = None
try:
    from game import nen_anh as NEN  # nén ảnh trước khi lưu
except Exception:
    NEN = None
try:
    from PIL import Image  # chuyển png/webp sang jpg đúng tên slot KLO
except Exception:
    Image = None
ENV_PATH = f"{ROOT}/.env"
try:
    from game.tai_san import co_gi as CO_GI  # tệp cục bộ hoặc đã có trên kho
except Exception:  # noqa: BLE001 - thiếu module thì chỉ xét tệp cục bộ
    def CO_GI(ten: str) -> bool:
        return os.path.isfile(f"{ROOT}/docs/assets/{ten}")

UI_DIR = f"{ROOT}/docs/assets/ui"
SCENE_DIR = f"{ROOT}/docs/assets/scene"
DOCS_DIR = f"{ROOT}/docs"
KLO_DIR = f"{ROOT}/docs/assets/klo"
FIELDS = ["OPENROUTER_API_KEY", "geminikey", "geminikey1", "geminikey2", "geminikey3"]

# Khối phong cách dùng chung cho TOÀN BỘ Xưởng ảnh (sếp chốt 2026-12-21).
# Một khối duy nhất cho cả ảnh truyện, nhân vật, đồ vật và giao diện.
STYLE_MOI = (
    "Richly detailed 2D eastern fantasy painting style (xianxia visual novel & mobile game illustration). "
    "TECHNIQUE: fine, delicate dark-brown ink linework softly blended with layered painterly shading, "
    "translucent watercolor-gouache coloring, and rich tactile textures on silk, fur, aged wood, carved "
    "wood, carved stone, packed earth, tree bark, and woven cloth. Clear foreground-to-background depth "
    "with soft atmospheric mist and layered lighting. Crisp rendering on characters, hands, sleeves, "
    "foliage, and architecture in focus, softer painterly brushwork in the distance. Not photorealistic, "
    "not 3D render, not glossy plastic digital sheen, not cel-shaded flat anime, no cosplay photo look. "
    "No decorative border, no torn paper frame, no vignette rectangle. PALETTE: rich, cohesive, grounded "
    "eastern fantasy tones — cinematic contrast between cool moonlight and warm lantern light, deep "
    "indigo shadows with warm amber accents, warm timber browns, weathered grey-slate stones, dusty "
    "earth beiges, and soft teal shadows (with faint glowing cold cyan-blue light or small crimson "
    "accents where the scene calls for it). Mature restrained saturation and rich atmosphere — vivid "
    "enough to feel alive and immersive, yet mature and restrained. Positive guard: realistic mature "
    "young-adult facial proportions, expressive grounded eyes, natural matte hand-painted skin and "
    "clothing. AVOID: oversized round chibi/anime eyes, flat even lighting, glossy 3D/plastic skin, "
    "harsh pure-black cartoon outlines, muddy washed-out bare-paper backgrounds, overly symmetrical "
    "straight-on composition."
)
# Giữ hai tên cũ để mọi chỗ nạp prompt không phải đổi; nay cùng một khối.
STYLE_GOC = STYLE_MOI
MAU_GOC = STYLE_MOI

NO_TEXT = (
    "IMPORTANT: absolutely no text, no letters, no numbers, no calligraphy, no signature, "
    "no watermark, no logo, no UI labels."
)
STYLE = STYLE_GOC + " " + NO_TEXT
STYLE_MAU = MAU_GOC + " " + NO_TEXT
# Avatar cắt sát người: cùng phong cách mới, chỉ thay nền phía sau bằng xanh phẳng để tách.
STYLE_MAU_TRONG = (
    STYLE_MAU + " "
    "IMPORTANT: this is a CHARACTER CUT-OUT, but the FIGURE must still be painted "
    "in exactly the same richly detailed 2D eastern fantasy style as the chapter illustrations: "
    "fine dark-brown ink linework, layered painterly shading, rich tactile textures, "
    "realistic mature young-adult face. Do not turn it into a clean digital character sheet or vector art. "
    "Only the empty background behind the figure is a perfectly flat, uniform chroma-key "
    "green (#00FF00). Do not paint scenery, paper texture, frame, border, ground shadow "
    "or cast shadow in that background. Keep the painted texture and brushwork "
    "on the figure itself. Keep the figure fully inside the frame with a small even green "
    "margin; clean edges suitable for cutting out."
)
# Ấn son là ngoại lệ: chữ trong dấu là nội dung chính, không được cấm chữ.
STYLE_CHU = STYLE_GOC + " " + (
    "IMPORTANT: the ONLY text allowed is the words inside the seal; "
    "no other letters, numbers, signature, watermark, logo or UI labels."
)

# Khung hình theo loại ảnh — nối vào cuối prompt riêng của từng ảnh (ảnh giao diện không có).
KHUNG_HINH = {
    "nhan_vat": (
        "FRAMING: the figure fills the right half of the frame, head in the upper-right quadrant, "
        "cropped by the bottom edge at waist level — no hands, no feet, no floor, no standing pose. "
        "Behind the figure, deep indigo and soft teal shadows gather on the right and top, densest "
        "behind the head, fading into soft atmospheric mist; the left side stays quieter and less "
        "detailed so game text can sit over it."
    ),
    "do_vat": (
        "FRAMING: the object sits centred in the frame, whole and fully visible with generous calm "
        "negative space around it. No stand, no cloth, no ground shadow, no hands."
    ),
    "canh": (
        "FRAMING: wide view, camera at seated eye level, the centre of the frame kept low and calm "
        "so game text can sit on top."
    ),
}


UI_KEYS = {"bg-main", "panel-character", "panel-story", "avatar-ring", "btn-choice", "seal", "divider-ink"}


def la_anh_giao_dien(a: dict) -> bool:
    return a.get("key") in UI_KEYS


def loai_anh(a: dict) -> str:
    """Đoán loại khung hình từ khoá ảnh: nhân vật / đồ vật / cảnh."""
    if a["key"].startswith("vt_"):
        return "do_vat"
    if a["key"].startswith("nv_") or a.get("nhom") == "mau":
        return "nhan_vat"
    return "canh"


# Bốn ảnh mẫu cũ từng dùng khối bán thực tế; nay mọi ảnh dùng chung STYLE_MOI.
MAU_KEYS = ["bc_tan_xa_sang", "bc_tan_xa_dem", "vt_ngoc_cot", "nv_tuyet_co"]

# Khối mô tả chung cho ảnh MẪU: một nhân vật, nửa người, nền studio trung tính, không cảnh vật.
MAU_SHEET = "Character reference sheet for a game: one single figure, half body, natural relaxed pose, face and upper body clearly readable against a plain, softly neutral studio background. No scenery, no props, no other objects. Clear, consistent design reference with generous calm space around. "
# Ngọc cốt là đồ vật, không phải người — cùng khối nhưng đổi "figure" thành "object".
MAU_SHEET_OBJECT = (
    "Object reference sheet for a game: one single object, front view, centred on a plain, softly "
    "neutral studio background. No scenery, no props, no other objects. Clear, simple, consistent "
    "design reference with generous calm space around. "
)

ASSETS = [
    {
        "key": "bg-main",
        "name": "1. Nền toàn màn hình",
        "ratio": "9:16 dọc (1080×1920)",
        "file": "bg-main.jpg",
        "use": "Nền sau tất cả (dùng background-size: cover).",
        "prompt": STYLE + " "
        "A dark, atmospheric eastern fantasy background for a mobile game screen, portrait orientation. "
        "Subtle layered texture with soft mist and faint ink shadows near the corners and edges, "
        "a very faint silhouette of distant misty mountains along the very top and bottom edges, "
        "deep indigo and soft teal shadows at the margins. "
        "The whole center is left calm and uncluttered so game text can be placed on top. Low contrast, quiet, immersive.",
    },
    {
        "key": "panel-character",
        "name": "2. Khung bảng nhân vật",
        "ratio": "3:4 dọc (900×1200)",
        "file": "panel-character.jpg",
        "use": "Khung bảng chỉ số nhân vật (cột trái). Ruột để trống cho chữ.",
        "prompt": STYLE + " "
        "A vertical hanging-scroll card for a game interface, portrait orientation. "
        "The border is a hand-painted dark-brown ink rectangle with straight even edges and solid stroke ends, "
        "and a thin second inner line. "
        "The INSIDE of the panel is plain empty warm neutral with no decoration at all, reserved for text. "
        "One small red square seal stamp sits in the bottom-right corner of the border. "
        "Flat frontal view, centered, the frame fills almost the entire image with a small even margin.",
    },
    {
        "key": "panel-story",
        "name": "3. Khung bảng truyện",
        "ratio": "4:5 dọc (960×1200)",
        "file": "panel-story.jpg",
        "use": "Khung bảng nội dung câu chuyện. Ruột để trống cho chữ.",
        "prompt": STYLE + " "
        "A large rectangular story panel for a game interface, portrait orientation, slightly softer and simpler than a scroll. "
        "A hand-painted dark-brown ink border with gently rounded corners and a smooth even stroke, "
        "very subtle. The entire interior is plain empty warm neutral with nothing drawn inside, reserved for long text. "
        "No seal, no ornaments. Flat frontal view, the frame fills almost the whole image with a small even margin.",
    },
    {
        "key": "avatar-ring",
        "name": "4. Viền ảnh đại diện",
        "ratio": "1:1 vuông (1024×1024)",
        "file": "avatar-ring.png",
        "use": "Viền tròn quanh ảnh đại diện (sẽ đè lên ảnh người dùng).",
        "prompt": STYLE + " "
        "A single decorative circular ring for a game avatar frame, centered, on a plain neutral background. "
        "The ring is painted with bold dark-brown ink brush strokes, smooth and solid all the way round. "
        "The inside of the circle and everything outside it is completely plain neutral. "
        "Only the ring itself, nothing else, no face, no figure.",
    },
    {
        "key": "btn-choice",
        "name": "5. Nền nút lựa chọn",
        "ratio": "5:1 ngang (1200×240)",
        "file": "btn-choice.jpg",
        "use": "Nền cho các nút chọn A/B/C. Ruột để trống cho chữ.",
        "prompt": STYLE + " "
        "A wide horizontal blank plaque / name-plate shape for a game button, very wide and short. "
        "Drawn as a simple hand-painted dark-brown ink rounded rectangle with a thin smooth border and even edges. "
        "The interior is plain empty warm neutral, reserved for a single line of text. Minimal, one ink brush stroke along the bottom edge. "
        "Flat frontal view, the plaque fills almost the whole image.",
    },
    {
        "key": "seal",
        "name": "6. Ấn son (con dấu)",
        "ratio": "1:1 vuông (512×512)",
        "file": "seal.png",
        "use": "Con dấu đỏ trang trí (góc bảng, góc tranh). Chữ bên trong: HỒNG ĐỨC — chữ Latin, font kiểu Hán, xếp DỌC (trên xuống).",
        "prompt": STYLE_CHU + " "
        "A single traditional red seal stamp (chop) on a plain neutral background, centered. "
        "A square vermilion-red stamped mark with slightly uneven edges like a real ink seal impression, "
        "faded a little, authentic antique look. "
        "CRITICAL LAYOUT — the text inside the seal MUST be on TWO SEPARATE LINES stacked "
        "vertically, like two rows of a Chinese vertical banner read top-to-bottom. "
        "LINE 1 (top half of the square): the word \"HỒNG\". "
        "LINE 2 (bottom half of the square): the word \"ĐỨC\". "
        "Each word is written normally and stays UPRIGHT and readable (do NOT rotate or tilt the "
        "letters, do NOT write the words side by side on one single horizontal line, do NOT write "
        "\"HỒNG ĐỨC\" as one line). The two lines are centered, one above the other, in the Latin "
        "alphabet, ALL CAPITALS. "
        "The letters are NOT in a modern font: they are rendered in a traditional East Asian "
        "calligraphy style, as if the Latin letters were brushed with a Chinese ink brush — "
        "thick tapered brush strokes, angular Han-character (Hán) flavour, classical and ornamented, "
        "like an old Sino-Vietnamese seal inscription. "
        "The two stacked lines fill the square evenly, leaving a small even margin on all sides. "
        "The text is clearly legible and perfectly spelled. "
        "Only these two stacked lines of text, nothing else. Only the seal, nothing else.",
    },
    {
        "key": "divider-ink",
        "name": "7. Đường kẻ mực (tùy chọn)",
        "ratio": "10:1 ngang (1600×160)",
        "file": "divider-ink.jpg",
        "use": "Đường phân cách giữa các mục.",
        "prompt": STYLE + " "
        "A single horizontal decorative divider line for a game interface, extremely wide and short. "
        "A simple dark-brown ink brush stroke that starts thin, swells in the middle and tapers to a clean point. "
        "On a plain neutral background. "
        "Only the single brush stroke, nothing else.",
    },

    # ---- Bối cảnh truyện (Chương 1) — dùng chung 1 thư viện ảnh cho cả ảnh lẫn video ----
    {
        "key": "bc_tan_xa_dem",
        "name": "B.2 Tân xá — đêm (phòng tu luyện)",
        "ratio": "3:4 dọc (900×1200)",
        "file": "bc_tan_xa_dem.jpg",
        "use": "Phòng ở tập thể môn phái, ban đêm — tu luyện, song tu, đột phá. Dùng nhiều nhất (14 đoạn).",
        "prompt": STYLE + " "
        "A simple communal sleeping quarters in an ancient Chinese martial sect at night, seen from inside. "
        "A low wooden sleeping platform with thin rolled bedding, a small paper-lantern window on one side, "
        "a plain low table with a bowl, bare timber walls and a beam. "
        "Cool blue night light from the window, one warm dim lamp glow, deep quiet shadow in the corners. "
        "Composition keeps the center low and calm so game text can sit above. "
        "Empty, still, faint incense smoke in the air.",
    },
    {
        "key": "vt_ngoc_cot",
        "name": "B.3 Ngọc cốt bí ẩn (vật phẩm cơ duyên)",
        "ratio": "1:1 vuông (1000×1000)",
        "file": "vt_ngoc_cot.jpg",
        "use": "Khối ngọc chứa Tuyết Cơ — hiện ở bảng thông tin cơ duyên + cảnh 'ngọc phát sáng' (6 đoạn).",
        "prompt": STYLE + " "
        "A single mysterious jade bone artifact resting on plain empty paper, centered, still life. "
        "A smooth pale bluish-white jade piece shaped like a slender bone or finger-bone, "
        "faintly glowing from within with a soft cold light, delicate carved cloud patterns on its surface. "
        "A few thin wisps of pale mist curling around it, tiny floating light motes. "
        "Faint reflection shadow beneath. Nothing else in the frame, generous empty space around it. "
        "Cold, mysterious, sacred.",
    },
    {
        "key": "nv_tuyet_co",
        "name": "B.4 Tuyết Cơ (nhân vật)",
        "ratio": "3:4 dọc (900×1200)",
        "file": "nv_tuyet_co.jpg",
        "use": "Nữ tu Hợp Hoan Tông trong ngọc cốt — chân dung gợi cảm, quyến rũ, bí ẩn (25 đoạn nhắc tên).",
        "prompt": STYLE + " "
        "Portrait of a stunningly beautiful, sensual and mysterious female cultivator of an ancient "
        "Chinese fantasy sect, upper body only, facing the viewer at a slight angle. Young woman with "
        "luminous pale jade-like skin, long black hair partly loose and partly pinned with a simple jade "
        "hairpin, a few loose strands falling across her cheek, slender willow brows, long half-lidded "
        "sultry eyes with a teasing, knowing gaze, and a faintly flirtatious half-smile. She wears "
        "flowing pale blue-and-white silk robes of thin translucent gauze that slip off one shoulder, "
        "revealing a bare collarbone, the soft curve of her neck and a hint of décolletage, the fabric "
        "clinging softly to her figure; a sheer gauze veil draping loosely around her bare arms. "
        "Faint cold mist and a subtle inner glow surround her, like a spirit sealed for ages — "
        "alluring yet dangerous and enigmatic. "
        "Background left almost empty with soft ink wash so game text can sit beside. "
        "Sensual, seductive, elegant, mysterious, ethereal.",
    },

    {
        "key": "bc_quan_nuoc",
        "name": "Quán nước đầu trấn — dò tin",
        "ratio": "3:4 dọc (900×1200)",
        "file": "bc_quan_nuoc.jpg",
        "use": "Quán nước đầu trấn nơi khách giang hồ tụ tập, nghe ngóng tin Dã Lang Bang (p05).",
        "prompt": STYLE_MAU + " "
        "A humble wayside tea stall at the edge of an ancient Chinese mountain town, seen at eye level. "
        "A low thatched awning on rough wooden posts, a few worn benches and low tables, a steaming "
        "iron kettle on a clay stove, rows of coarse ceramic bowls. A handful of travelling men in "
        "plain robes sitting close together and talking in low voices, drawn with solid readable shapes; no faces in detail. Late-afternoon light, thin smoke from the stove, dust in the air. "
        "Composition leaves the upper third and one side calm and empty for game text. "
        "Quiet, watchful, a place where rumours change hands.",
    },
    {
        "key": "bc_mon_phai_tan_hoang",
        "name": "Thất Huyền Môn — sau trận, Mạc Đại Phu cứu người",
        "ratio": "3:4 dọc (900×1200)",
        "file": "bc_mon_phai_tan_hoang.jpg",
        "use": "Thất Huyền Môn tổn thất nặng sau trận; Mạc Đại Phu xách hòm thuốc cứu chữa (p16).",
        "prompt": STYLE_MAU + " "
        "The aftermath of a battle inside an ancient Chinese martial sect at first grey dawn, seen from "
        "the ruined training courtyard. A broken stone gate and a collapsed wall, splintered wooden "
        "weapon racks and fallen practice poles, torn blue banners lying in the dust, thin smoke still "
        "curling from a burnt storehouse. An old physician in a plain long robe bends over the wounded, "
        "a wooden medicine box open at his feet; a few weary disciples sit or kneel nearby, drawn with solid readable shapes and simple clear faces. Pale cold dawn light, low mist, ash on the "
        "ground. Composition keeps the center low and calm so game text can sit above. "
        "Solemn, exhausted, stubbornly unbroken.",
    },
    {
        "key": "bc_binh_minh_ngoc_cot",
        "name": "Bình minh — ngọc cốt trong vạt áo",
        "ratio": "3:4 dọc (900×1200)",
        "file": "bc_binh_minh_ngoc_cot.jpg",
        "use": "Bình minh đầu tiên sau đêm đầu; khối ngọc cốt khẽ ấm trong vạt áo — kết chương (p19).",
        "prompt": STYLE_MAU + " "
        "First dawn light over the quiet back hill of an ancient Chinese martial sect, seen at eye "
        "level. Soft warm sunrise glow spreading across the sky, long pale rays through low mist, the "
        "distant roofs of the sect and mountain ridges fading into gentle haze. In the foreground, the "
        "shadowed figure of a young disciple seen from behind and to one side, worn robe torn at the "
        "hem, one hand pressed lightly to the chest where a faint warm jade-coloured glow seeps through "
        "the cloth — a small jade-bone relic hidden in the robe. Face not visible. A worn stone path "
        "and a thin bare tree by the way. Composition keeps the upper third soft and empty for game "
        "text. Quiet, guarded hope, a secret carried into the morning.",
    },
    {
        "key": "nv_chinh_mau",
        "name": "MẪU Nhân vật chính",
        "ratio": "3:4 dọc (900×1200)",
        "file": "nv_chinh_mau.jpg",
        "nhom": "mau",
        "use": "Ảnh MẪU tham chiếu — đính kèm khi vẽ ảnh cảnh để giữ nhân vật nhất quán.",
        "prompt": STYLE_MAU + " " + MAU_SHEET + "A poor young male drifter of an ancient Chinese fantasy world, about sixteen or seventeen, who reads unmistakably as a boy not yet grown. BROAD, slightly square jaw and a WIDE face. Smooth warm-tan skin with a few faint freckles across the nose. THICK straight eyebrows, one small nick scar through the left brow. ROUND, wide-open dark eyes that move quickly, always scanning. A wide mouth with a faint crooked half-smile. Wiry build with slightly broad shoulders for his age, a neck a little too thick, restless energy. SHORT, choppy, unevenly cut black hair — hacked short with a knife, sticking up in places, no tie, no knot. Oversized patched hemp coat of coarse grey-brown cloth, sleeves rolled to the elbow, a rope belt, torn hem, mismatched mended patches at the shoulder and knee. Guarded, calculating expression. No jewellery, no ornaments. DISTINCTNESS: he must read as a rough, restless village boy — wide square face, thick brows, short choppy hair, wide open eyes. He must NOT have a long narrow face, hollow temples, deep-set narrow eyes, thin sparse brows, or hair tied at the nape.",
    },

    {
        "key": "nv_han_lap_mau",
        "name": "MẪU Hàn Lập",
        "ratio": "3:4 dọc (900×1200)",
        "file": "nv_han_lap_mau.jpg",
        "nhom": "mau",
        "use": "Ảnh MẪU tham chiếu — đính kèm khi vẽ ảnh cảnh có Hàn Lập.",
        "prompt": STYLE_MAU + " " + MAU_SHEET + "A lean youth of an ancient Chinese fantasy world of the same age who LOOKS OLDER THAN HIS YEARS. LONG NARROW face, hollow temples, hollow cheeks, high forehead. Weathered, sun-darkened, dry skin. NARROW, DEEP-SET eyes under heavy upper lids, a flat unreadable gaze; THIN, SPARSE brows. Thin straight lips pressed together, no smile. Tall and thin, slightly stooped shoulders, long neck. Medium-length black hair, FLAT and NEAT, tied in a simple knot at the nape with a plain cord — no loose strands, no bun. A plain, neat, well-kept grey hemp robe with NO patches, sleeves worn thin at the cuffs, a simple cloth sash, a small worn cloth bag at his belt. Quiet, guarded, reserved expression. No jewellery, no ornaments. DISTINCTNESS: he must read as a gaunt, weathered youth who looks older than his age — long narrow face, hollow temples, narrow deep-set eyes, neat hair tied flat at the nape. He must NOT have a wide square face, round wide-open eyes, thick brows, short choppy hair, freckles, or a scarred eyebrow.",
    },
    {
        "key": "nv_tuyet_co_mau",
        "name": "MẪU Tuyết Cơ",
        "ratio": "3:4 dọc (900×1200)",
        "file": "nv_tuyet_co_mau.jpg",
        "nhom": "mau",
        "use": "Ảnh MẪU tham chiếu — đính kèm khi vẽ ảnh cảnh có Tuyết Cơ.",
        "prompt": STYLE_MAU + " " + MAU_SHEET + "A beautiful woman of unearthly stillness, seemingly in her early twenties. Long black hair flowing loose down to the waist. Skin like white jade, faintly luminous. Slender figure. Eyes bright as stars yet deep as an abyss, cold and knowing. Lips soft and pale red. Wearing a flowing pale-cyan and white robe of a secret cultivation sect, thin and elegant, loosely draped. Seductive and dangerous bearing with a soft, icy edge. Real flesh and blood, not a ghost. No jewellery, no ornaments. DISTINCTNESS: she must read as a cold, still, unearthly beauty — long black hair loose to the waist, a high bun with a jade hairpin, pale jade skin, heavy-lidded eyes. She must NOT look girlish, round-faced, cheerful, or heavily jewelled.",
    },
    {
        "key": "vt_ngoc_cot_mau",
        "name": "MẪU Ngọc cốt",
        "ratio": "3:4 dọc (900×1200)",
        "file": "vt_ngoc_cot_mau.jpg",
        "nhom": "mau",
        "use": "Ảnh MẪU tham chiếu — đính kèm khi vẽ ảnh cảnh có khối ngọc cốt.",
        "prompt": STYLE_MAU + " " + MAU_SHEET_OBJECT + "A fist-sized chunk of pale, translucent jade shaped roughly like a bone or a hollow rib. Surface cold and smooth. From within, a faint bluish light pulses like a slow heartbeat, and a very faint shadowy female figure is hinted inside the stone. An aura of great age and sealed power. No stand, no cloth, no ground shadow.",
    },
]

# Nhánh môn phái: mỗi đoạn một cảnh riêng (xem tools/xuong/xuong_monphai.py).
import importlib.util as _ilu
_mp_spec = _ilu.spec_from_file_location(
    "xuong_monphai", os.path.join(ROOT, "tools", "xuong", "xuong_monphai.py"))
MP = _ilu.module_from_spec(_mp_spec)
_mp_spec.loader.exec_module(MP)
ASSETS.extend(MP.assets(STYLE_MAU))

# Chương 2 hiện hành: mỗi đoạn một cảnh riêng (xem tools/xuong/xuong_chuong2.py).
# Bộ cảnh cũ (70 cảnh trỏ vào đoạn đã xoá) vẫn nằm ở tools/luu-tru/chuong2-cu/,
# không nạp — nạp là Xưởng ảnh hiện cảnh mồ côi.
_c2_spec = _ilu.spec_from_file_location(
    "xuong_chuong2", os.path.join(ROOT, "tools", "xuong", "xuong_chuong2.py"))
C2 = _ilu.module_from_spec(_c2_spec)
_c2_spec.loader.exec_module(C2)
ASSETS.extend(C2.assets(STYLE_MAU))

# Chương 3: Hoàng Phong Sơn và Hắc Phong Lâm (xem tools/xuong/xuong_chuong3.py).
_c3_spec = _ilu.spec_from_file_location(
    "xuong_chuong3", os.path.join(ROOT, "tools", "xuong", "xuong_chuong3.py"))
C3 = _ilu.module_from_spec(_c3_spec)
_c3_spec.loader.exec_module(C3)
ASSETS.extend(C3.assets(STYLE_MAU))

# Ảnh truyện/nhân vật dùng khối bán thực tế thay cho mực đen thuần.
for _a in ASSETS:
    if _a["key"] in MAU_KEYS and _a["prompt"].startswith(STYLE):
        _a["prompt"] = STYLE_MAU + _a["prompt"][len(STYLE):]

def load_env():
    """Đọc khoá: ưu tiên biến môi trường (dùng trong GitHub Actions), rồi tới .env."""
    env = {}
    if os.path.exists(ENV_PATH):
        for line in open(ENV_PATH):
            line = line.strip()
            if "=" in line:
                k, v = line.split("=", 1)
                env[k] = v
    for k in FIELDS:
        if os.environ.get(k):
            env[k] = os.environ[k]
    # Action đặt tên GEMINI_KEY → dùng như geminikey.
    if os.environ.get("GEMINI_KEY") and not env.get("geminikey"):
        env["geminikey"] = os.environ["GEMINI_KEY"]
    return env

def save_env(pairs):
    lines = [f"{k}={v}" for k, v in pairs.items() if v]
    if "GEMINI_MODEL" not in pairs:
        lines.append("GEMINI_MODEL=gemini-2.5-flash-image")
    if "IMAGE_MODEL" not in pairs:
        lines.append("IMAGE_MODEL=google/gemini-3.1-flash-image")
    with open(ENV_PATH, "w") as f:
        f.write("\n".join(lines) + "\n")
    os.chmod(ENV_PATH, 0o600)

def list_files(folder):
    if not os.path.isdir(folder):
        return []
    out = []
    for fn in sorted(os.listdir(folder)):
        p = os.path.join(folder, fn)
        if os.path.isfile(p):
            out.append((fn, os.path.getsize(p)))
    return out

def build_prompts_html():
    repo = "huuducbkb/game-hong-duc-lam"
    blocks = []
    for a in ASSETS:
        got = ""
        for fn, size in list_files(UI_DIR) + list_files(SCENE_DIR):
            if fn == a["file"]:
                got = f'<span class="got">✔ đã nhận ({size//1024} KB)</span>'
        thu_muc = f"https://github.com/{repo}/upload/main/xuong-inbox/{a['key']}"
        blocks.append(f"""
<div class="card">
  <div class="head"><b>{a['name']}</b> <span class="ratio">{a['ratio']}</span> {got}</div>
  <div class="use">{a['use']} &nbsp;·&nbsp; tên file khi lưu: <code>{a['file']}</code></div>
  <textarea readonly rows="6" onclick="this.select()">{a['prompt']}</textarea>
  <button class="cp" onclick="cp(this)">📋 Copy prompt</button>
  <label class="up-o">📤 Up ảnh cho đúng ô này (tự lưu + ghép vào game)
    <input type="file" accept="image/*" onchange="upMotO('{a['key']}', this)">
  </label>
  <a class="up-tm" href="{thu_muc}" target="_blank"
     title="Mở GitHub đã trỏ sẵn vào xuong-inbox/{a['key']}/ — kéo ảnh vào rồi bấm Commit changes">📁 Up thẳng vào thư mục <code>xuong-inbox/{a['key']}/</code></a>
  <div class="muted" id="o-{a['key']}"></div>
</div>""")
    return "\n".join(blocks)

def build_received_html():
    rows = []
    for folder, label in ((UI_DIR, "Giao diện"), (SCENE_DIR, "Bối cảnh")):
        for fn, size in list_files(folder):
            rows.append(f"<li>{label}: <b>{fn}</b> — {size//1024} KB</li>")
    thieu = con_thieu_anh()
    tong = len(ASSETS)
    if thieu:
        ds = ", ".join(f"<code>{a['file']}</code>" for a in thieu)
        nhac = (f"<p class='warn'>⚠️ Còn thiếu <b>{len(thieu)}/{tong}</b> ảnh: {ds}</p>")
    else:
        nhac = f"<p class='ok'>✅ Đã đủ {tong}/{tong} ảnh.</p>"
    if not rows:
        return nhac + "<p class='muted'>Chưa nhận được ảnh nào.</p>"
    return nhac + "<ul>" + "".join(rows) + "</ul>"

def khoi_style(p: str) -> str:
    """Khối phong cách nền của một prompt."""
    if p.startswith(MAU_GOC):
        return "mau"
    if p.startswith(STYLE_GOC):
        return "goc"
    return "khac"

def _prompt_than(a: dict) -> str:
    """Bỏ phần phong cách chung, chỉ giữ mô tả riêng của asset (+ khung hình)."""
    p = a.get("prompt", "")
    mau = not la_anh_giao_dien(a)
    for phan in (MAU_GOC, STYLE_GOC):
        if p.startswith(phan):
            p = p[len(phan):]
    p = p.strip()
    if p.startswith(NO_TEXT):
        p = p[len(NO_TEXT):].strip()
    if mau:
        p = (p + " " + KHUNG_HINH[loai_anh(a)]).strip()
    return p

# 4 ảnh truyện nền — cần vẽ lại cho khớp phong cách mới
CU_KEYS = ["bc_tan_xa_sang", "bc_tan_xa_dem", "vt_ngoc_cot", "nv_tuyet_co"]

# Tên tiếng Việt của ảnh mẫu — để ghi vào hướng dẫn "đính kèm ảnh mẫu nào".
ANH_MAU_TEN = {
    "nv_chinh_mau": "Nhân vật chính",
    "nv_han_lap_mau": "Hàn Lập",
    "nv_tuyet_co_mau": "Tuyết Cơ",
    "vt_ngoc_cot_mau": "Ngọc cốt",
    "nv_tuyet_co": "Tuyết Cơ",
    "vt_ngoc_cot": "Ngọc cốt",
}

# Đoạn truyện mà mỗi ảnh cảnh nhắm tới. Nhận được ảnh → gán thẳng vào đoạn này.
# QUY TẮC: mỗi cảnh một ảnh riêng — không ảnh nào gánh hai đoạn.
DOAN_CUA_ANH = {
    }
# ─ Nhánh môn phái: mỗi đoạn một cảnh riêng (35 cảnh mới + 6 cảnh đã có) ─
DOAN_CUA_ANH.update(MP.doan_cua_anh())
# ─ Chương 2: mỗi đoạn một cảnh riêng (24 cảnh còn thiếu ảnh) ─
DOAN_CUA_ANH.update(C2.doan_cua_anh())
# ─ Chương 3: mỗi đoạn một cảnh riêng (25 cảnh còn thiếu ảnh) ─
DOAN_CUA_ANH.update(C3.doan_cua_anh())

# Bố cục Xưởng: nhóm theo chương / công dụng để dễ nhìn.
NHOM_BO_CUC = [
    {"ma": "mau", "ten": "Ảnh mẫu tham chiếu", "mota": "Vẽ một lần, đính kèm khi vẽ ảnh cảnh."},
    {"ma": "giao-dien", "ten": "Giao diện", "mota": "Nền, khung, nút, ấn son."},
    {"ma": "c1-mon-phai", "ten": "Chương 1 — nhánh môn phái", "mota": "Sân tập, vườn thuốc, tân xá, ngọc cốt."},
    {"ma": "c2-tieu-hoi", "ten": "Chương 2 — Tiểu hội Thái Nam Sơn Cốc", "mota": "Miếu cũ, hẻm núi, chợ phiên, khe núi, ba lối kết."},
    {"ma": "c3-hoang-phong", "ten": "Chương 3 — Hoàng Phong Sơn", "mota": "Trắc linh đài, ngoại môn, Hắc Phong Lâm, Hắc Phong Phường, phế tích."},
]

# key -> mã nhóm bố cục (mặc định suy theo `nhom`/tiền tố)
NHOM_CUA_ANH = {
    "bg-main": "giao-dien", "panel-character": "giao-dien", "panel-story": "giao-dien",
    "avatar-ring": "giao-dien", "btn-choice": "giao-dien", "seal": "giao-dien",
    "divider-ink": "giao-dien",
}

# ── Bố cục Xưởng ────────────────────────────────────────────────────────────
# Hai PHẦN lớn: dùng chung → nhánh môn phái. Trong mỗi phần là các NHÓM CẢNH
# (cảnh liên tiếp trong truyện), mỗi nhóm có prompt gộp riêng.
XUONG_PHAN = [
    {"ma": "chung", "icon": "🧰", "ten": "Dùng chung",
     "mota": "Ảnh mẫu và giao diện — vẽ một lần, dùng cho cả hai nhánh."},
    {"ma": "c1-mon-phai", "icon": "⛩️", "ten": "Chương 1 · Nhánh Môn phái",
     "mota": "Tân xá đêm, ngọc cốt, Tuyết Cơ."},
    {"ma": "c2-tieu-hoi", "icon": "🏔️", "ten": "Chương 2 · Tiểu hội Thái Nam Sơn Cốc",
     "mota": "Miếu cũ, hẻm núi, chợ phiên, Thăng Tiên Lệnh, ba lối kết."},
    {"ma": "c3-hoang-phong", "icon": "🌫️", "ten": "Chương 3 · Hoàng Phong Sơn",
     "mota": "Trắc linh đài, ngoại môn, Hắc Phong Lâm, chợ đen, phế tích."},
]

# Nhóm cảnh theo thứ tự truyện. `keys` = ảnh của nhóm; `mau` = ảnh mẫu cần
# đính kèm khi vẽ (giữ mặt/tóc/áo nhân vật y hệt). Ảnh mẫu nằm riêng ở
# THU_VIEN_THU_TU (thư viện), không đánh số trùng ở đây.
NHOM_CANH = [
    # ─ Dùng chung ─
    {"ma": "giao-dien", "phan": "chung", "ten": "Giao diện game",
     "mota": "Nền, khung, nút, ấn son — khung chứa toàn bộ game.",
     "keys": ["bg-main", "panel-character", "panel-story", "avatar-ring",
              "btn-choice", "seal", "divider-ink"],
     "mau": []},
    ] + MP.NHOM_CANH + C2.NHOM_CANH + C3.NHOM_CANH

# Xưởng chỉ được hiện cảnh còn thật trong truyện. Truyện đổi thì Xưởng đổi theo,
# không để lại thẻ mồ côi khi một nhánh truyện bị xoá.
def _anh_va_doan_dang_dung():
    anh, doan = set(), set()
    for p in sorted(glob.glob(os.path.join(ROOT, "game", "chapters", "chuong*.json"))):
        try:
            d = json.load(open(p, encoding="utf-8"))
        except Exception:
            continue
        for x in d.get("doan", []):
            if x.get("id"):
                doan.add(x["id"])
            a = (x.get("hinh_anh") or {}).get("anh")
            if a:
                anh.add(os.path.splitext(os.path.basename(a))[0])
    return anh, doan

_ANH_DANG_DUNG, _DOAN_DANG_DUNG = _anh_va_doan_dang_dung()
_UI_KEYS = {"bg-main", "panel-character", "panel-story", "avatar-ring",
            "btn-choice", "seal", "divider-ink"}
_LUON_HIEN = {a["key"] for a in ASSETS if a.get("luon_hien")}

def _loc_nhom(n):
    if n["phan"] == "chung":
        return n
    keys = [k for k in n["keys"] if k in _ANH_DANG_DUNG or k in _LUON_HIEN]
    if not keys:
        return None
    return {**n, "keys": keys}

NHOM_CANH = [x for n in NHOM_CANH if (x := _loc_nhom(n))]
XUONG_PHAN = [p for p in XUONG_PHAN if p["ma"] == "chung" or p["ma"] in {n["phan"] for n in NHOM_CANH}]
NHOM_CUA_ANH = {k: v for k, v in NHOM_CUA_ANH.items()
                if k in _UI_KEYS or k in _ANH_DANG_DUNG}
DOAN_CUA_ANH = {k: [d for d in v if d in _DOAN_DANG_DUNG]
                for k, v in DOAN_CUA_ANH.items() if k in _ANH_DANG_DUNG}
ASSETS[:] = [a for a in ASSETS
             if a["key"] in _UI_KEYS or a.get("nhom") == "mau"
             or a["key"] in _ANH_DANG_DUNG or a["key"] in _LUON_HIEN]
if any(a["key"] == "nv_han_lap_gap" for a in ASSETS):
    ANH_MAU_TEN["nv_han_lap_gap"] = "Hàn Lập"

# key -> mã nhóm cảnh (suy từ NHOM_CANH)
NHOM_CANH_CUA = {k: n["ma"] for n in NHOM_CANH for k in n["keys"]}
# key -> mã phần (suy từ NHOM_CANH)
PHAN_CUA = {k: n["phan"] for n in NHOM_CANH for k in n["keys"]}

def nhom_canh_cua(key: str) -> str:
    return NHOM_CANH_CUA.get(key, "")

def phan_cua(key: str) -> str:
    return PHAN_CUA.get(key, "")

def nhom_canh(ma: str) -> dict:
    return next((n for n in NHOM_CANH if n["ma"] == ma), {})

def so_hien_thi() -> dict:
    """key -> nhãn số hiển thị, đánh số tuần tự trong từng phần (C.x, D.x, P.x)."""
    tien_to = {"chung": "C", "c1-mon-phai": "P", "c2-tieu-hoi": "H", "c3-hoang-phong": "T"}
    dem, kq = {}, {}
    for n in NHOM_CANH:
        for k in n["keys"]:
            dem[n["phan"]] = dem.get(n["phan"], 0) + 1
            kq[k] = f"{tien_to.get(n['phan'], 'X')}.{dem[n['phan']]}"
    return kq

def build_gop_prompt_canh(nhom: dict) -> str:
    """Prompt gộp MỘT nhóm cảnh — dán 1 lần vào AI là nó vẽ lần lượt cả nhóm."""
    theo_key = {a["key"]: a for a in ASSETS}
    ds = [theo_key[k] for k in nhom["keys"] if k in theo_key]
    if not ds:
        return ""
    return _build_gop(ds, f'nhóm cảnh "{nhom["ten"]}"', mau=nhom.get("mau") or [])


def build_gop_prompt_lo(ds: list, tieu_de: str = "", mau: list = None) -> str:
    """Prompt gộp tối đa 3 ảnh — dán 1 lần cho Boba AI vẽ lần lượt từng lô."""
    return _build_gop(ds, tieu_de, mau=mau)

def build_gop_prompt_phan(ma_phan: str) -> str:
    """Prompt gộp CẢ một phần (dùng chung / môn phái)."""
    theo_key = {a["key"]: a for a in ASSETS}
    ds_nhom = [n for n in NHOM_CANH if n["phan"] == ma_phan]
    keys = [k for n in ds_nhom for k in n["keys"]]
    ds = [theo_key[k] for k in keys if k in theo_key]
    # Gom ảnh mẫu mà mọi nhóm trong phần cần đính kèm (giữ mặt/tóc/áo nhân vật).
    mau = []
    for n in ds_nhom:
        for k in n.get("mau") or []:
            if k not in mau:
                mau.append(k)
    ten = next((p["ten"] for p in XUONG_PHAN if p["ma"] == ma_phan), ma_phan)
    return _build_gop(ds, f"toàn bộ phần {ten}", mau=mau)

def nhom_cua(key: str) -> str:
    """Mã nhóm bố cục của asset."""
    if key in NHOM_CUA_ANH:
        return NHOM_CUA_ANH[key]
    for a in ASSETS:
        if a["key"] == key and a.get("nhom") == "mau":
            return "mau"
    return "giao-dien"

def doan_cua(key: str) -> list:
    return DOAN_CUA_ANH.get(key, [])

def so_thu_tu() -> dict:
    """key -> số thứ tự (1..n) theo đúng thứ tự ASSETS, để người dùng dễ đối chiếu."""
    return {a["key"]: i for i, a in enumerate(ASSETS, 1)}

def ma_anh(a: dict) -> str:
    """Khối nhận diện của một ảnh: số thứ tự + mã + vị trí dùng.

    Khối này đi kèm prompt để người dùng biết ảnh nào dùng ở đâu. Phần mô tả
    tiếng Anh cho AI vẽ KHÔNG chứa khối này (xem `prompt_gui_ai`).
    """
    so = so_thu_tu().get(a["key"], 0)
    doan = doan_cua(a["key"])
    noi = ", ".join(doan) if doan else "—"
    return (f"ẢNH #{so} — mã `{a['key']}`\n"
            f"  · Dùng ở : {noi}\n"
            f"  · Loại   : {a.get('name', '')}\n"
            f"  · Tỷ lệ  : {a.get('ratio', '')}\n"
            f"  · Lưu là : {a['file']}")

def ten_sach(a: dict) -> str:
    """Tên asset đã bỏ mã đợt cũ (vd 'D.4c Đỗ Tam' → 'Đỗ Tam') để tránh trùng số hiển thị."""
    import re
    return re.sub(r"^[A-Z]\.\d+[a-z]?\s+", "", a.get("name", "")).strip()

def prompt_gui_ai(a: dict) -> str:
    """Chỉ phần prompt để dán vào AI vẽ ảnh — KHÔNG kèm khối nhận diện.

    Khối nhận diện (`ma_anh`) chỉ để người dùng đối chiếu, không đưa vào AI
    vì prompt đã cấm chữ trong ảnh.
    """
    p = a.get("prompt", "")
    if not la_anh_giao_dien(a):
        p = p.rstrip() + " " + KHUNG_HINH[loai_anh(a)]
    return p

def _build_gop(ds: list, tieu_de: str = "", dong_dau: str = "", mau: list = None) -> str:
    """Dựng prompt gộp cho một bộ ảnh: dán 1 lần vào AI chat là nó vẽ lần lượt.

    mau: danh sách key ảnh mẫu cần đính kèm (rỗng/None = không cần).
    """
    if not dong_dau:
        so = f"{len(ds)} image" + ("" if len(ds) == 1 else "s")
        dong_dau = (f'TASK: Create {so} for a Vietnamese cultivation game named '
                    f'"Hồng Đức Tu Tiên Lộ"')
        dong_dau += f" — {tieu_de}." if tieu_de else "."
    phong_cach = STYLE_MOI.strip()
    dong = [
        dong_dau,
        "Produce the images ONE BY ONE, in the order below, each as a SEPARATE image at its "
        "own aspect ratio.",
        "If you cannot finish them all in one reply, make as many as you can and then stop; "
        'I will reply "tiếp tục" to get the next batch.',
        "",
    ]
    # Nhóm có nhân vật → nhắc đính kèm ảnh mẫu để giữ mặt/tóc/áo y hệt.
    if mau:
        ten = ", ".join(ANH_MAU_TEN.get(k, k) for k in mau)
        ref = "reference image" + ("" if len(mau) == 1 else "s")
        dong += [
            f"ATTACHED REFERENCE IMAGE(S): I am attaching {len(mau)} {ref} — {ten}.",
            "Every figure in EVERY image below must keep the SAME face, hair, clothing and colours "
            "as the attached reference(s). Only the pose, expression, camera angle, lighting and "
            "background may change. Do not redesign the character.",
            "",
        ]
    dong += [
        "SHARED ART STYLE (apply to EVERY image): " + phong_cach,
        "",
    ]
    i_seal = next((i for i, a in enumerate(ds, 1) if a["key"] == "seal"), None)
    if i_seal:
        dong.append(
            "TEXT RULE: no text, no letters, no numbers, no calligraphy, no signature, no watermark, "
            f"no logo in ANY image. The ONLY exception is image {i_seal} (the seal): inside the seal it must show "
            "the words \"HỒNG\" and \"ĐỨC\" in Latin capitals, drawn in a Chinese ink-brush (Hán) "
            "calligraphy style and stacked vertically one above the other (HỒNG on top, ĐỨC below), "
            "and nothing else."
        )
    else:
        dong.append(
            "TEXT RULE: no text, no letters, no numbers, no calligraphy, no signature, no watermark, "
            "no logo in ANY image."
        )
    dong.append("")
    for i, a in enumerate(ds, 1):
        doan = doan_cua(a["key"])
        vitri = ("  · dùng ở: " + ", ".join(doan)) if doan else ""
        dong.append(f"{i}. {a['file']} — {a['ratio']} — {ten_sach(a)}{vitri}")
        dong.append(f"   {_prompt_than(a)}")
        dong.append("")
    return "\n".join(dong)

def build_gop_prompt() -> str:
    """Một prompt gộp: dán 1 lần vào AI chat là nó vẽ lần lượt cả bộ ảnh."""
    return _build_gop(ASSETS, dong_dau=(
        'TASK: Create the full image set for a Vietnamese cultivation game named '
        '"Hồng Đức Tu Tiên Lộ".'
    ))

def build_gop_prompt_cu() -> str:
    """Prompt gộp riêng 4 ảnh truyện nền, vẽ lại theo phong cách mới."""
    ds = [a for a in ASSETS if a["key"] in CU_KEYS]
    return _build_gop(ds, "4 ảnh truyện cũ (Chương 1), vẽ lại theo phong cách mới")

def build_gop_prompt_mau() -> str:
    """Prompt gộp 4 ảnh MẪU tham chiếu — vẽ TRƯỚC khi vẽ ảnh cảnh."""
    ds = [a for a in ASSETS if a.get("nhom") == "mau"]
    return _build_gop(ds, "4 ảnh MẪU tham chiếu — vẽ TRƯỚC, dùng đính kèm khi vẽ ảnh cảnh")

THU_VIEN_THU_TU = [
    "nv_chinh_mau", "nv_han_lap_mau", "nv_tuyet_co_mau", "vt_ngoc_cot_mau",
]
THU_VIEN_THU_TU = [k for k in THU_VIEN_THU_TU if k in {a["key"] for a in ASSETS}]


def build_thu_vien_html() -> str:
    """Lưới 6 ảnh mẫu tham chiếu — xem + tải về để đính kèm khi vẽ cảnh."""
    theo_key = {a["key"]: a for a in ASSETS}
    the = []
    for k in THU_VIEN_THU_TU:
        a = theo_key.get(k)
        if not a:
            continue
        co = CO_GI("scene/" + a["file"])
        nhan = ANH_MAU_TEN.get(k, k)
        nhan_file = ("<span class='badge chac'>đã có</span>" if co
                     else "<span class='badge'>chưa có</span>")
        the.append(f"""
<div class="item{' thieu' if not co else ''}">
  <img src="/assets/scene/{a['file']}" alt="{nhan}" loading="lazy">
  <div class="meta">
    <b>{nhan}</b><br>
    <span class="muted" style="font-size:11px">{a['file']}</span><br>
    {nhan_file}
    <a class="up" style="display:block;text-align:center;text-decoration:none;margin-top:8px"
       href="/assets/scene/{a['file']}" download="{a['file']}">⬇️ Tải ảnh</a>
  </div>
</div>""")
    return "\n".join(the)

def page():
    env = load_env()
    keys_html = "".join(
        f'<label>{k}</label><input name="{k}" placeholder="{"sk-or-v1-..." if "OPENROUTER" in k else "AIza... / AQ..."}" '
        f'value="{env.get(k, "")[:0]}" autocomplete="off" autocapitalize="off">'
        for k in FIELDS
    )
    html = PAGE_TMPL
    html = html.replace("__PROMPTS__", build_prompts_html())
    html = html.replace("__RECEIVED__", build_received_html())
    html = html.replace("__KEYS__", keys_html)
    ds = [{"key": a["key"], "name": a["name"]} for a in ASSETS]
    html = html.replace("__ASSET_JSON__", json.dumps(ds, ensure_ascii=False))
    html = html.replace("__GOP_PROMPT__", html_lib.escape(build_gop_prompt()))
    html = html.replace("__GOP_PROMPT_CU__", html_lib.escape(build_gop_prompt_cu()))
    html = html.replace("__GOP_PROMPT_MAU__", html_lib.escape(build_gop_prompt_mau()))
    html = html.replace("__THU_VIEN_ANH_MAU__", build_thu_vien_html())
    return html

PAGE_TMPL = """<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Xưởng tài nguyên — Hồng Đức Tu Tiên Lộ</title>
<style>
 :root{--bg:#111a2b;--card:#182337;--ink:#e8e6df;--muted:#93a0b8;--gold:#ffd98a;--jade:#6fe0c0;--line:#2b3b57}
 *{box-sizing:border-box}
 body{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;background:var(--bg);color:var(--ink);
   margin:0;padding:18px;max-width:720px;margin:0 auto;line-height:1.55;-webkit-text-size-adjust:100%}
 h1{font-size:19px;color:var(--gold);margin:6px 0 2px}
 h2{font-size:15px;color:var(--jade);margin:26px 0 8px;border-bottom:1px solid var(--line);padding-bottom:6px}
 p,li{font-size:13.5px;color:#cbd4e4}
 .muted{color:var(--muted)}
 code{background:#0a1220;padding:1px 6px;border-radius:4px;color:var(--jade);font-size:12px}
 .card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px;margin:12px 0}
 .head{font-size:14px;display:flex;flex-wrap:wrap;gap:8px;align-items:center}
 .ratio{font-size:11px;color:var(--muted);background:#0a1220;padding:2px 8px;border-radius:99px}
 .got{font-size:11px;color:#7fe0a8;background:#12351f;padding:2px 8px;border-radius:99px}
 .use{font-size:12px;color:var(--muted);margin:6px 0 8px}
 .nhom{border-left:3px solid var(--jade)}
 .mau{color:#ffd166}
 details{margin:12px 0}
 summary{cursor:pointer;font-size:13px;color:var(--jade);padding:8px 0}
 textarea{width:100%;font-size:12.5px;line-height:1.5;background:#0a1220;color:#dfe7f5;border:1px solid var(--line);
   border-radius:8px;padding:10px;resize:vertical;font-family:ui-monospace,Menlo,monospace}
 button{font-family:inherit;font-size:14px;font-weight:600;border:0;border-radius:10px;padding:11px 16px;cursor:pointer}
 .cp{margin-top:8px;background:linear-gradient(135deg,#f7b32b,#ffd166);color:#3a2600;width:100%}
 .cp.done{background:#2f8f5a;color:#eafff3}
 .up{background:linear-gradient(135deg,#2f8f7a,#6fe0c0);color:#04231c;width:100%;margin-top:10px}
 .ok{background:#12351f;border:1px solid #2f8f5a;padding:12px;border-radius:10px;color:#7fe0a8;font-size:13px}
 .warn{background:#3a1a10;border:1px solid #a05a2a;padding:12px;border-radius:10px;color:#ffb98a;font-size:13px}
 label{display:block;font-size:12px;color:var(--muted);margin:12px 0 4px}
 input{width:100%;padding:12px;font-size:14px;border-radius:9px;border:1px solid var(--line);
   background:#0a1220;color:var(--ink)}
 #drop{border:2px dashed var(--line);border-radius:12px;padding:22px;text-align:center;color:var(--muted);
   font-size:13px;margin:10px 0;cursor:pointer}
 #drop.hot{border-color:var(--jade);color:var(--jade);background:#0f2230}
 ul{padding-left:18px}
 details{margin-top:22px}
 summary{cursor:pointer;color:var(--muted);font-size:13px}
 .steps li{margin:5px 0}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:12px;margin:10px 0}
.item{background:#0f1728;border:1px solid var(--line);border-radius:10px;overflow:hidden}
.item img{width:100%;height:150px;object-fit:cover;display:block;background:#0a1220}
.item .meta{padding:8px}
.item select{width:100%;margin:6px 0 4px;padding:8px;border-radius:8px;border:1px solid var(--line);
  background:#0a1220;color:var(--ink);font-size:12.5px}
.badge{display:inline-block;font-size:11px;padding:2px 8px;border-radius:99px;background:#0a1220;color:var(--muted)}
.badge.chac{background:#12351f;color:#7fe0a8}
.up-o{display:block;margin-top:8px;font-size:12.5px;color:var(--muted)}
.up-o input{width:100%;margin-top:6px;padding:9px;font-size:12.5px;border-radius:9px;
  background:#1b2540;color:var(--fg);border:1px dashed #4a628c}
.up-tm{display:block;margin-top:8px;padding:9px 12px;font-size:12.5px;text-decoration:none;
  background:#2a2338;border:1px dashed #6b5a8c;border-radius:9px;color:#d9c7ff;font-weight:600}
.up-tm:hover{background:#352c48;border-color:#a68cf0;color:#efe6ff}
.up-tm code{font-size:11.5px;color:#c9b6ff}
.item.thieu{border-color:#a05a2a}
.item.thieu .meta{background:#2a150d}
</style></head><body>

<h1>Xưởng tài nguyên</h1>
<p class="muted">Hồng Đức Tu Tiên Lộ · quy trình: bạn copy prompt → AI của bạn vẽ → bạn tải ảnh lên đây → tôi ghép vào game.</p>

<h2>Cách làm</h2>
<ol class="steps">
  <li><b>Cách nhanh:</b> ở khu <b>🎨 Vẽ cả bộ bằng 1 prompt</b> bên dưới, bấm <b>Copy</b> rồi dán
      <b>một lần</b> vào AI của bạn — nó vẽ lần lượt cả bộ ảnh. Hết lượt thì nhắn <b>“tiếp tục”</b>.</li>
  <li><b>Cách lẻ:</b> hoặc copy từng prompt ở danh sách dưới, dán vào AI, chọn đúng <b>tỷ lệ</b> ghi trên thẻ.</li>
  <li>Lưu ảnh về máy — <b>không cần đổi tên</b> (tên <code>IMG_1234.JPG</code> cũng được).</li>
  <li>Kéo <b>tất cả</b> ảnh vào ô <b>Tải ảnh lên</b> ở cuối trang (chọn nhiều ảnh một lúc).</li>
  <li>AI tự đoán mỗi ảnh thuộc prompt nào (theo tỷ lệ + nội dung). Ảnh nào chắc chắn thì tự gán;
      ảnh nào chưa chắc thì hiện lưới để bạn <b>xác nhận</b>.</li>
  <li>Bấm <b>Lưu ảnh</b> — xong, không cần đặt tên file bao giờ.</li>
</ol>
<p class="muted">Lưu ý: prompt đã ghi rõ <b>không có chữ/ký tự</b> trong ảnh (trừ ảnh ấn son — chữ Hồng Đức),
vì chữ do AI vẽ thường sai. Chữ trong game do tôi viết bằng code.</p>

<h2>1️⃣ Vẽ 4 ảnh MẪU tham chiếu (làm TRƯỚC)</h2>
<div class="card">
  <p class="muted">Đây là <b>bước nền</b>: vẽ 4 ảnh mẫu nhân vật <b>một lần</b>, rồi
  <b>đính kèm</b> chúng mỗi khi vẽ ảnh cảnh — nhờ vậy nhân vật giữ <b>cùng một gương mặt</b>
  qua mọi cảnh, mọi chương. Bấm <b>Copy</b> rồi dán vào Gemini chat.</p>
  <p class="muted"><b>Lưu ý:</b> 3 nhân vật/đồ vật khác <b>đã có sẵn</b> ảnh (Tuyết Cơ,
  Hàn Lập, Ngọc cốt) — không cần vẽ lại, dùng luôn làm ảnh mẫu.</p>
  <textarea readonly rows="10" id="gopmau" onclick="this.select()">__GOP_PROMPT_MAU__</textarea>
  <button class="cp" onclick="cpText('gopmau', this)">📋 Copy prompt 4 ảnh mẫu</button>
  <button class="up" onclick="taiPromptGop('gopmau', 'hong-duc-prompt-4-anh-mau.txt')">⬇️ Tải về file .txt</button>
</div>

<h2>📚 Thư viện ảnh mẫu — tải về để đính kèm</h2>
<div class="card">
  <p class="muted">Đây là <b>6 ảnh mẫu</b> dùng để đính kèm khi vẽ ảnh cảnh. Khi vẽ nhóm nào,
  bấm <b>⬇️ Tải ảnh</b> của ảnh mẫu mà nhóm đó ghi, rồi đính kèm vào Gemini chat cùng prompt.
  Trên iPad: bấm giữ ảnh → <b>“Lưu vào Ảnh”</b>.</p>
  <div class="grid">__THU_VIEN_ANH_MAU__</div>
</div>

<h2>🎨 Vẽ cả bộ bằng 1 prompt (đỡ copy từng cái)</h2>
<div class="card">
  <p class="muted">Bấm <b>Copy</b> rồi dán <b>một lần</b> vào Gemini chat — nó sẽ vẽ lần lượt
  các ảnh theo đúng tỷ lệ. Hết lượt thì nhắn <b>“tiếp tục”</b> để lấy ảnh còn lại.</p>
  <p class="muted">Ảnh truyện &amp; nhân vật vẽ <b>bán thực tế</b> (mực + màu nước trên giấy dó); ảnh giao diện
  (nền, khung, nút) giữ <b>mực đen</b> để chữ trong game dễ đọc.</p>
  <textarea readonly rows="10" id="gop" onclick="this.select()">__GOP_PROMPT__</textarea>
  <button class="cp" onclick="cpText('gop', this)">📋 Copy prompt gộp</button>
  <button class="up" onclick="taiPromptGop()">⬇️ Tải về file .txt</button>
</div>

<h2>🎨 Vẽ lại 4 ảnh truyện cũ bằng 1 prompt</h2>
<div class="card">
  <p class="muted">Gồm <b>4 ảnh truyện nền</b> (Tân xá sáng, Tân xá đêm, Ngọc cốt,
  Tuyết Cơ) — vẽ lại theo <b>phong cách mới</b> cho khớp các ảnh mới.
  Ảnh mới tải lên sẽ <b>đè</b> ảnh cũ cùng tên. Bấm <b>Copy</b> rồi dán <b>một lần</b> vào
  Gemini chat — hết lượt thì nhắn <b>“tiếp tục”</b> để lấy ảnh còn lại.</p>
  <textarea readonly rows="10" id="gopcu" onclick="this.select()">__GOP_PROMPT_CU__</textarea>
  <button class="cp" onclick="cpText('gopcu', this)">📋 Copy prompt gộp 4 ảnh cũ</button>
  <button class="up" onclick="taiPromptGop('gopcu', 'hong-duc-prompt-4-anh-cu.txt')">⬇️ Tải về file .txt</button>
</div>

<h2>Danh sách prompt</h2>
__PROMPTS__

<h2>Ảnh đã nhận</h2>
<div class="card">__RECEIVED__</div>

<h2>Tải ảnh lên</h2>
<div class="card">
  <div id="drop">Bấm để chọn ảnh, hoặc kéo ảnh vào đây<br><span class="muted">(chọn nhiều ảnh một lúc — tên gì cũng được)</span></div>
  <input id="file" type="file" accept="image/*" multiple hidden>
  <button class="up" onclick="document.getElementById('file').click()">Chọn ảnh để tải lên</button>
  <div id="msg"></div>
</div>

<div id="review" style="display:none">
  <h2>Duyệt ảnh</h2>
  <p class="muted" id="reviewHint"></p>
  <div class="grid" id="grid"></div>
  <button class="up" id="saveBtn" onclick="luuLoat()">💾 Lưu ảnh</button>
  <div id="saveMsg"></div>
</div>

<details>
  <summary>Cập nhật key (chỉ khi cần đổi)</summary>
  <form method="POST" action="/keys">
    __KEYS__
    <button class="up" type="submit" style="margin-top:14px">Lưu key</button>
  </form>
</details>

<script>
const DANH_SACH = __ASSET_JSON__;
function cp(btn){ cpText(null, btn); }
function cpText(id, btn){
  const ta = id ? document.getElementById(id) : btn.parentElement.querySelector('textarea');
  ta.select(); ta.setSelectionRange(0, 999999);
  const nhan = btn.textContent;
  const done = () => { btn.classList.add('done'); btn.textContent='✅ Đã copy';
    setTimeout(()=>{btn.classList.remove('done');btn.textContent=nhan;},1600); };
  if (navigator.clipboard && navigator.clipboard.writeText){
    navigator.clipboard.writeText(ta.value).then(done).catch(()=>{ try{document.execCommand('copy');done();}catch(e){} });
  } else { try{document.execCommand('copy');done();}catch(e){} }
}
function taiPromptGop(id, tenFile){
  const txt = document.getElementById(id || 'gop').value;
  const blob = new Blob([txt], {type:'text/plain;charset=utf-8'});
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = tenFile || 'hong-duc-prompt-ve-anh.txt';
  document.body.appendChild(a); a.click(); a.remove();
  setTimeout(()=>URL.revokeObjectURL(a.href), 4000);
}
const drop=document.getElementById('drop'), fileInput=document.getElementById('file'), msg=document.getElementById('msg');
drop.onclick=()=>fileInput.click();
['dragenter','dragover'].forEach(e=>drop.addEventListener(e,ev=>{ev.preventDefault();drop.classList.add('hot');}));
['dragleave','drop'].forEach(e=>drop.addEventListener(e,ev=>{ev.preventDefault();drop.classList.remove('hot');}));
drop.addEventListener('drop',ev=>nhanAnh(ev.dataTransfer.files));
fileInput.onchange=()=>nhanAnh(fileInput.files);

function docB64(f){return new Promise(res=>{const r=new FileReader();r.onload=()=>res(r.result.split(',')[1]);r.readAsDataURL(f);});}

async function nhanAnh(files){
  if(!files || !files.length) return;
  msg.innerHTML='<p class="muted">Đang đọc ảnh…</p>';
  const anh=[];
  for(const f of files){
    if(!f.type.startsWith('image/')) continue;
    anh.push({name:f.name, data:await docB64(f)});
  }
  if(!anh.length){ msg.innerHTML='<p class="warn">Không có ảnh hợp lệ.</p>'; return; }
  msg.innerHTML=`<p class="muted">Đang để AI nhận diện ${anh.length} ảnh… (chờ chút)</p>`;
  try{
    const r = await fetch('/doan_anh',{method:'POST',headers:{'Content-Type':'application/json'},
      body: JSON.stringify({anh})});
    const j = await r.json();
    if(!j.ok){ msg.innerHTML=`<p class="warn">⚠️ ${j.error||'lỗi'}</p>`; return; }
    hienDuyet(j.ket_qua, anh);
    msg.innerHTML=`<p class="ok">✅ Đã nhận diện ${anh.length} ảnh — xem khu <b>Duyệt ảnh</b> bên dưới.</p>`;
  }catch(e){ msg.innerHTML=`<p class="warn">⚠️ Lỗi: ${e}</p>`; }
}

let HANG_DOI = [];
function hienDuyet(ket_qua, anh){
  HANG_DOI = ket_qua.map((k,i)=>({...k, data: (anh[i]||{}).data}));
  const grid=document.getElementById('grid');
  const chac = HANG_DOI.filter(k=>k.tu_dong).length;
  document.getElementById('review').style.display='block';
  document.getElementById('reviewHint').textContent =
    `${HANG_DOI.length} ảnh · ${chac} ảnh AI chắc chắn (tự gán) · ${HANG_DOI.length-chac} ảnh cần bạn xác nhận.`;
  grid.innerHTML = HANG_DOI.map((k,i)=>`
    <div class="item ${k.key?'':'thieu'}" id="item${i}">
      <img src="data:image/jpeg;base64,${k.data||''}" alt="">
      <div class="meta">
        <div><span class="badge ${k.tu_dong?'chac':''}">${k.tu_dong?'AI chắc':'Cần duyệt'} · ${k.do_tin_cay||0}%</span></div>
        <div class="muted" style="font-size:11px;margin-top:4px">${k.kich_thuoc||''}</div>
        <select id="sel${i}" onchange="chonPrompt(${i}, this.value)">
          <option value="">— chọn prompt —</option>
          ${DANH_SACH.map(a=>`<option value="${a.key}" ${a.key===k.key?'selected':''}>${a.name}</option>`).join('')}
        </select>
        <div class="muted" id="trangThai${i}" style="font-size:11px">${k.key?'':'⚠️ chưa chọn prompt — sẽ KHÔNG được lưu'}</div>
        <div class="muted" style="font-size:11px">${k.mo_ta?k.mo_ta:''}</div>
      </div>
    </div>`).join('');
}

async function upMotO(key, input){
  const f = input.files && input.files[0];
  if(!f) return;
  const tt = document.getElementById('o-'+key);
  if(tt) tt.innerHTML = '<span class="muted">Đang lưu…</span>';
  const data = await docB64(f);
  try{
    const r = await fetch('/luu_loat',{method:'POST',headers:{'Content-Type':'application/json'},
      body: JSON.stringify({ds:[{key, name:f.name, data}], day:true})});
    const j = await r.json();
    if(!j.ok){ if(tt) tt.innerHTML = `<span class="warn">⚠️ ${j.error||'lỗi'}</span>`; return; }
    let t = '✅ Đã lưu';
    if(j.ghep && Object.keys(j.ghep).length) t += ' + ghép vào truyện';
    if(j.day_len === 'ok') t += ' + đẩy lên GitHub (web cập nhật ~1 phút)';
    else if(j.day_len) t += ` (${j.day_len})`;
    if(tt) tt.innerHTML = `<span class="ok">${t}</span>`;
    input.value = '';
  }catch(e){ if(tt) tt.innerHTML = `<span class="warn">⚠️ Lỗi: ${e}</span>`; }
}

function chonPrompt(i, key){
  HANG_DOI[i].key = key;
  const item = document.getElementById('item'+i);
  const tt = document.getElementById('trangThai'+i);
  if(item) item.className = 'item' + (key ? '' : ' thieu');
  if(tt) tt.innerHTML = key ? '' : '⚠️ chưa chọn prompt — sẽ KHÔNG được lưu';
}

async function luuLoat(){
  const ds = HANG_DOI.filter(k=>k.key).map(k=>({key:k.key, data:k.data}));
  const thieu = HANG_DOI.length - ds.length;
  const saveMsg = document.getElementById('saveMsg');
  if(!ds.length){ saveMsg.innerHTML='<p class="warn">Chưa chọn prompt nào — chọn prompt cho ảnh rồi bấm Lưu lại.</p>'; return; }
  if(thieu > 0 && !confirm(
      `⚠️ Còn ${thieu} ảnh CHƯA chọn prompt, sẽ KHÔNG được lưu.\n\n` +
      `Vẫn lưu ${ds.length} ảnh đã chọn?\n\n` +
      `(Bấm Hủy để quay lại chọn prompt cho ${thieu} ảnh kia.)`)) {
    saveMsg.innerHTML=`<p class="warn">Đã dừng — hãy chọn prompt cho ${thieu} ảnh còn lại rồi bấm Lưu.</p>`;
    return;
  }
  saveMsg.innerHTML='<p class="muted">Đang lưu…</p>';
  try{
    const r = await fetch('/luu_loat',{method:'POST',headers:{'Content-Type':'application/json'},
      body: JSON.stringify({ds, day:true})});
    const j = await r.json();
    if(!j.ok){ saveMsg.innerHTML=`<p class="warn">⚠️ ${j.error||'lỗi'}</p>`; return; }
    let html = `<p class="ok">✅ Đã lưu ${j.da_luu.length} ảnh: ${j.da_luu.map(x=>x.file).join(', ')}</p>`;
    const ghep = j.ghep || {};
    const soGhep = Object.keys(ghep).length;
    if(soGhep) html += `<p class="ok">🧩 Đã ghép vào truyện: ${soGhep} ảnh → ${Object.entries(ghep).map(([f,d])=>f+' → '+d.join(', ')).join(' · ')}</p>`;
    if(j.day_len === 'ok') html += `<p class="ok">🚀 Đã đẩy lên GitHub — bản chơi trên web sẽ cập nhật sau ~1 phút.</p>`;
    else if(j.day_len) html += `<p class="muted">Đẩy lên GitHub: ${j.day_len}</p>`;
    if(thieu > 0){
      html += `<p class="warn">⚠️ Bỏ qua ${thieu} ảnh chưa chọn prompt — chọn prompt rồi bấm Lưu lại.</p>`;
    } else {
      html += `<p class="muted">Xong hết. Tải lại trang để xem danh sách "Ảnh đã nhận".</p>`;
    }
    saveMsg.innerHTML = html;
    // Ảnh đã lưu xong thì bỏ khỏi hàng đợi, tránh lưu trùng khi bấm Lưu lần nữa.
    HANG_DOI = HANG_DOI.filter(k=>!k.key);
    if(!HANG_DOI.length){
      document.getElementById('review').style.display='none';
      document.getElementById('grid').innerHTML='';
    } else {
      hienDuyet(HANG_DOI.map(k=>k), HANG_DOI.map(k=>({data:k.data})));
    }
  }catch(e){ saveMsg.innerHTML=`<p class="warn">⚠️ Lỗi: ${e}</p>`; }
}
</script>
</body></html>"""

def keys_page(msg=""):
    env = load_env()
    keys_html = "".join(
        f'<label>{k}</label><input name="{k}" autocomplete="off" autocapitalize="off">' for k in FIELDS
    )
    return f"""<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Cập nhật key</title>
<style>body{{font-family:-apple-system,sans-serif;background:#111a2b;color:#e8e6df;padding:20px;max-width:560px;margin:auto}}
label{{display:block;font-size:13px;color:#93a0b8;margin:14px 0 5px}}
input{{width:100%;padding:13px;border-radius:9px;border:1px solid #2b3b57;background:#0a1220;color:#e8e6df}}
button{{width:100%;margin-top:20px;padding:15px;border:0;border-radius:11px;font-size:16px;font-weight:600;
  background:linear-gradient(135deg,#f7b32b,#ffd166);color:#3a2600}}
.ok{{background:#12351f;border:1px solid #2f8f5a;padding:12px;border-radius:10px;color:#7fe0a8}}
a{{color:#6fe0c0}}</style></head><body>
<h1 style="font-size:18px;color:#ffd98a">Cập nhật key</h1>
{msg}
<form method="POST" action="/keys">{keys_html}<button type="submit">Lưu key</button></form>
<p><a href="/">← về Xưởng</a></p>
</body></html>"""

def luu_anh(name: str, b64: str, dich_ten: str = "", key: str = "") -> str:
    """Lưu ảnh upload (đã nén) vào bản web docs/assets/.

    - Ảnh cảnh (bc_/vt_/nv_) -> docs/assets/scene/
    - Ảnh giao diện còn lại -> docs/assets/ui/
    - Bản gốc (chưa nén) lưu vào assets/ui-orig/ hoặc assets/scene-orig/ (đã gitignore).
    - Nén theo game.nen_anh; thiếu Pillow thì lưu nguyên gốc.

    dich_ten: đặt tên file theo tên này (bỏ qua tên gốc) khi đã xác nhận asset.
    key: dùng để tra quy tắc nén (tỷ lệ/định dạng/cỡ đích).
    """
    name = os.path.basename(dich_ten or name or "image.png") or "image.png"
    if not re.search(r"\.(png|jpe?g|webp|gif)$", name, re.I):
        name += ".png"
    goc = base64.b64decode(b64)

    la_canh = bool(re.match(r"^(bc_|vt_|nv_)", name))
    if la_canh:
        dest, orig = SCENE_DIR, f"{ROOT}/assets/scene-orig"
    else:
        dest, orig = UI_DIR, f"{ROOT}/assets/ui-orig"

    # Bản gốc để riêng (không commit), phòng khi cần nén lại.
    os.makedirs(orig, exist_ok=True)
    with open(os.path.join(orig, name), "wb") as f:
        f.write(goc)

    data = None
    if NEN is not None:
        data = NEN.nen(goc, key=key, ten_file=name)
    if data is None:
        data = goc  # không nén được: vẫn lưu nguyên để không vỡ luồng

    os.makedirs(dest, exist_ok=True)
    with open(os.path.join(dest, name), "wb") as f:
        f.write(data)
    return name

def luu_theo_key(key: str, b64: str) -> str:
    """Lưu ảnh vào đúng tên file của asset (theo key). Trả tên file đã lưu."""
    for a in ASSETS:
        if a["key"] == key:
            return luu_anh(a["file"], b64, key=key)
    raise ValueError(f"Không có asset với key {key!r}")

def _klo_slots() -> tuple[set, set]:
    """Tên ảnh/video hợp lệ của Khoái Lạc Oa, lấy từ engine."""
    try:
        from game import engine as E
    except Exception:
        return set(), set()
    anh, video = set(), set()
    for khu in E.KLO_MEDIA:
        anh.add(os.path.basename(khu["anh_nen"]))
        video.add(os.path.basename(khu["video"]))
        for npc in khu.get("npc", []):
            anh.add(os.path.basename(npc["anh"]))
            video.add(os.path.basename(npc["video"]))
    return anh, video


def _chuyen_anh(data: bytes, ten: str) -> bytes:
    """Ảnh png/webp vẫn lưu đúng đuôi .jpg của slot."""
    if Image is None or not ten.lower().endswith((".jpg", ".jpeg")):
        return data
    try:
        im = Image.open(io.BytesIO(data))
        im.load()
        out = io.BytesIO()
        im.convert("RGB").save(out, "JPEG", quality=92, optimize=True, progressive=True)
        return out.getvalue()
    except Exception:
        return data


def luu_klo(file: str, b64: str, loai: str) -> str:
    """Lưu ảnh/video KLO đúng tên slot vào docs/assets/klo/."""
    ten = os.path.basename(file or "")
    if not ten:
        raise ValueError("Thiếu tên tệp.")
    anh_slots, video_slots = _klo_slots()
    if loai == "video":
        goc, duoi = os.path.splitext(ten)
        duoi = duoi.lower()
        if duoi not in (".mp4", ".webm"):
            duoi = ".mp4"
        ten = goc + duoi
        if video_slots and goc not in video_slots:
            raise ValueError(f"Slot video không hợp lệ: {goc}")
        if not goc.startswith("klo_vid_"):
            raise ValueError(f"Slot video không hợp lệ: {goc}")
    else:
        if not re.search(r"\.(jpe?g|png|webp)$", ten, re.I):
            raise ValueError("Ảnh phải là .jpg/.jpeg/.png/.webp")
        if anh_slots and ten not in anh_slots:
            raise ValueError(f"Slot ảnh không hợp lệ: {ten}")
        if not ten.startswith("klo_"):
            raise ValueError(f"Slot ảnh không hợp lệ: {ten}")
    raw = (b64 or "").split(",", 1)[-1]
    data = base64.b64decode(raw)
    if len(data) > 250 * 1024 * 1024:
        raise ValueError("Tệp quá lớn (giới hạn 250 MB).")
    if loai != "video":
        data = _chuyen_anh(data, ten)
    os.makedirs(KLO_DIR, exist_ok=True)
    with open(os.path.join(KLO_DIR, ten), "wb") as f:
        f.write(data)
    try:
        sys.path.insert(0, os.path.join(ROOT, "tools", "xuong"))
        import build_xuong_video as BX
        BX.build_va_ghi()
    except Exception:
        pass
    return ten


def con_thieu_anh() -> list:
    """Danh sách asset chưa có file (để nhắc người dùng vẽ gì tiếp)."""
    co = {fn for fn, _ in list_files(UI_DIR) + list_files(SCENE_DIR)}
    return [a for a in ASSETS if a["file"] not in co]

# ------------------------------------------------------- xử lý yêu cầu (dùng chung)
def _asset_theo_key(key: str):
    for a in ASSETS:
        if a["key"] == key:
            return a
    return None

def xu_ly_nhan_dien(anh_list: list, env: dict) -> dict:
    """Nhận diện loạt ảnh. anh_list: [{name, data(base64)}].

    Trả {ket_qua: [{name, kich_thuoc, ung_vien, key, ten, do_tin_cay, mo_ta, ly_do, tu_dong}],
         loi}.
    `tu_dong` = True khi độ tin cậy >= 80 (giao diện tự gán, không cần người dùng xác nhận).
    """
    if ND is None:
        return {"loi": "Thiếu mô-đun nhận diện ảnh", "ket_qua": []}
    kq = []
    for item in anh_list or []:
        ten_goc = os.path.basename(item.get("name", "") or "image")
        try:
            data = base64.b64decode(item.get("data", ""))
        except Exception:
            kq.append({"name": ten_goc, "loi": "Dữ liệu ảnh hỏng"})
            continue
        mime = "image/jpeg" if re.search(r"\.jpe?g$", ten_goc, re.I) else "image/png"
        if re.search(r"\.webp$", ten_goc, re.I):
            mime = "image/webp"
        if re.search(r"\.gif$", ten_goc, re.I):
            mime = "image/gif"
        r = ND.goi_y_mot_anh(data, mime, ASSETS, env)
        a = _asset_theo_key(r.get("key") or "")
        r["name"] = ten_goc
        r["ten"] = a["name"] if a else ""
        r["file"] = a["file"] if a else ""
        r["tu_dong"] = bool(r.get("key") and r.get("do_tin_cay", 0) >= 80)
        kq.append(r)
    return {"ket_qua": kq, "loi": ""}

def luu_loat_va_ghep(ds: list, day: bool = False) -> dict:
    """Lưu ảnh đã xác nhận RỒI ghép vào truyện, cập nhật thư viện, dựng lại Xưởng.

    ds: [{key, data(base64)}]. `day=True` mới commit + push lên GitHub — mặc định
    KHÔNG đẩy, để chạy thử và bộ kiểm thử không bao giờ đẩy ảnh thử lên main.
    """
    ket_qua = []
    for item in ds or []:
        key = (item.get("key") or "").strip()
        if not key or not _asset_theo_key(key):
            continue
        ket_qua.append({"key": key, "data": item.get("data", ""),
                        "name": item.get("name") or key,
                        "cach": "nguoi-xac-nhan", "do_tin_cay": 100})

    if not ket_qua:
        return {"ok": False, "da_luu": [], "loi": "Chưa chọn prompt nào."}

    try:
        import xuong_tu_dong as X
    except Exception as e:  # noqa: BLE001
        return {"ok": False, "da_luu": [], "loi": f"Thiếu mô-đun ghép ảnh: {e}"}

    bc = X.luu_va_ghep(ket_qua)
    bc["ok"] = not bc.get("loi")
    bc["ghep"] = bc.get("ghep", {})

    # Dựng lại Xưởng tĩnh + đẩy lên GitHub (nếu là kho git).
    bc["xuong"] = _dung_lai_xuong()
    bc["day_len"] = _day_len_github(bc.get("da_luu", [])) if day else "chưa đẩy (chưa bật)"
    return bc

def _dung_lai_xuong() -> str:
    """Dựng lại docs/xuong/index.html để trạng thái ảnh đúng ngay."""
    try:
        from tools.xuong import build_xuong as BX  # noqa: PLC0415
        BX.build_va_ghi()
        return "ok"
    except Exception as e:  # noqa: BLE001
        return f"lỗi: {e}"

def _day_len_github(da_luu: list) -> str:
    """Commit + push ảnh mới để bản chơi trên web cập nhật.

    Chỉ chạy khi thư mục là kho git và có remote (bỏ qua khi chạy thử cục bộ).
    """
    import subprocess

    def _run(*args):
        return subprocess.run(args, cwd=ROOT, capture_output=True, text=True)

    if os.environ.get("XUONG_KHONG_DAY"):
        return "bỏ qua (chế độ thử)"
    try:
        if _run("git", "rev-parse", "--is-inside-work-tree").returncode != 0:
            return "bỏ qua (không phải kho git)"
        if _run("git", "remote", "get-url", "origin").returncode != 0:
            return "bỏ qua (không có remote)"
        _run("git", "add", "-A")
        if _run("git", "diff", "--cached", "--quiet").returncode == 0:
            return "không có gì mới"
        ten = ", ".join(x.get("file", "") for x in da_luu[:5]) or "ảnh mới"
        msg = f"Xưởng: ghép {len(da_luu)} ảnh ({ten})"
        if _run("git", "commit", "-m", msg).returncode != 0:
            return "lỗi: không commit được"
        r = _run("git", "push", "origin", "HEAD:main")
        if r.returncode != 0:
            return f"lỗi đẩy: {(r.stderr or '').strip()[:160]}"
        return "ok"
    except Exception as e:  # noqa: BLE001
        return f"lỗi: {e}"

def xu_ly_luu_loat(ds: list) -> dict:
    """Lưu loạt ảnh đã xác nhận. ds: [{key, data(base64)}]. Trả {da_luu, loi}."""
    da_luu = []
    for item in ds or []:
        key = item.get("key") or ""
        if not key:
            continue
        try:
            ten = luu_theo_key(key, item.get("data", ""))
            da_luu.append({"key": key, "file": ten})
        except Exception as e:
            return {"da_luu": da_luu, "loi": str(e)}
    return {"da_luu": da_luu, "loi": ""}

class H(BaseHTTPRequestHandler):
    def _send(self, body, code=200, ctype="text/html; charset=utf-8"):
        b = body.encode() if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def _gui_tep(self, duong):
        if not os.path.isfile(duong):
            self._send("404", 404)
            return
        ctype = mimetypes.guess_type(duong)[0] or "application/octet-stream"
        with open(duong, "rb") as f:
            self._send(f.read(), ctype=ctype)

    def do_GET(self):
        p = urlparse(self.path).path
        if p.startswith("/keys"):
            self._send(keys_page())
        elif p.startswith("/upload"):
            self._send(json.dumps({"ok": False, "error": "dùng POST"}), ctype="application/json")
        elif p in ("/xuong-video", "/xuong-video/", "/xuong-video/index.html"):
            self._gui_tep(os.path.join(DOCS_DIR, "xuong-video", "index.html"))
        elif p.startswith("/assets/"):
            rel = p[len("/assets/"):]
            if ".." in rel.split("/"):
                self._send("404", 404)
            else:
                self._gui_tep(os.path.join(DOCS_DIR, "assets", rel))
        else:
            self._send(page())

    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(n)
        p = urlparse(self.path).path
        if p == "/klo-upload":
            try:
                j = json.loads(raw.decode())
                ten = luu_klo(j.get("file", ""), j.get("data", ""), j.get("loai", "anh"))
                self._send(json.dumps({"ok": True, "saved": ten,
                                       "path": "assets/klo/" + ten}, ensure_ascii=False),
                           ctype="application/json")
            except Exception as e:
                self._send(json.dumps({"ok": False, "error": str(e)}, ensure_ascii=False),
                           ctype="application/json")
            return
        if self.path.startswith("/upload"):
            try:
                j = json.loads(raw.decode())
                name = luu_anh(j.get("name", "image.png"), j["data"], j.get("dich_ten", ""))
                self._send(json.dumps({"ok": True, "saved": name}), ctype="application/json")
            except Exception as e:
                self._send(json.dumps({"ok": False, "error": str(e)}), ctype="application/json")
            return
        if self.path.startswith("/doan_anh"):
            try:
                j = json.loads(raw.decode())
                r = xu_ly_nhan_dien(j.get("anh", []), load_env())
                self._send(json.dumps({"ok": True, **r}, ensure_ascii=False),
                           ctype="application/json")
            except Exception as e:
                self._send(json.dumps({"ok": False, "error": str(e)}, ensure_ascii=False),
                           ctype="application/json")
            return
        if self.path.startswith("/luu_loat"):
            try:
                j = json.loads(raw.decode())
                r = xu_ly_luu_loat(j.get("ds", []))
                self._send(json.dumps({"ok": True, **r}, ensure_ascii=False),
                           ctype="application/json")
            except Exception as e:
                self._send(json.dumps({"ok": False, "error": str(e)}, ensure_ascii=False),
                           ctype="application/json")
            return
        # /keys
        from urllib.parse import parse_qs
        data = parse_qs(raw.decode())
        env = load_env()
        for k in FIELDS:
            v = (data.get(k, [""])[0] or "").strip()
            if v:
                env[k] = v
        save_env(env)
        self._send(keys_page('<p class="ok">✅ Đã lưu key.</p>'))

    def log_message(self, *a):
        pass

if __name__ == "__main__":
    print("Xưởng chạy tại http://0.0.0.0:12001")
    HTTPServer(("0.0.0.0", 12001), H).serve_forever()
