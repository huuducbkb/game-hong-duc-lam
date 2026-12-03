"""Chương 2 — cụm 1, nhánh Tán tu: c2_d01 → c2_d04.

Rời Thất Huyền trấn, kiếm linh chỉ hướng nam, ra tới đường cái.
Chương 2 KHÔNG gán ảnh/âm thanh (sếp chốt 2026-11-17) — chỉ cốt truyện.
"""

BOI_CANH_01 = "Thất Huyền trấn — bình minh ngày thứ năm"

DOAN = [
    {
        "id": "c2_d01",
        "hoi": "Mở",
        "boi_canh": BOI_CANH_01,
        "npc": ["Hồng Trần"],
        "hieu_ung_vao": {"gap_npc": {"Hồng Trần": {"quan_he": "tri kỷ"}}},
        "ke": (
            "Trời chưa sáng hẳn. Tro từ đám cháy đêm qua còn lơ lửng trong không khí, "
            "bám vào vai áo ta như một lớp phấn xám.\n\n"
            "Ta ngồi trên bậc đá trước cổng chợ, chỗ bốn ngày trước ta từng co ro xin "
            "một bát cơm. Cặp kiếm nằm trong vạt áo, lạnh ngắt. Và trong đầu ta có một "
            "giọng nói đã thức dậy từ trước khi ta mở mắt.\n\n"
            "“Đừng ngồi đó đếm tro,” — Hồng Trần nói. — “Tro không nuôi được kiếm.”\n\n"
            "“Vậy cái gì nuôi được?”\n\n"
            "“Hồng trần.” — Y ngừng một nhịp, đủ để ta kịp thấy mình vừa hỏi một câu "
            "ngớ ngẩn. — “Ngươi tưởng ta nằm trong hộp gỗ qua năm mươi bảy đời chủ là "
            "để ngắm núi? Kiếm này lớn lên bằng chuyện của người ta. Chợ búa. Nợ nần. "
            "Máu. Tiếng mặc cả. Đi. Về phía nam.”\n\n"
            "Ta nhìn về phía nam. Chỉ thấy mái nhà cháy dở, và một con đường đất chạy "
            "vào sương.\n\n"
            "“Về nam có gì?”\n\n"
            "“Ta không biết.” — Giọng y đều, không giấu. — “Năm mươi bảy người trước "
            "ngươi, ta cũng chỉ nói được đúng thế. Sáu người trong số họ chết trước khi "
            "ra khỏi cái trấn này.”"
        ),
        "lua_chon": [
            {"chu": "Hỏi thẳng: sáu người ấy chết vì cái gì",
             "den": "c2_d02"},
            {"chu": "Đứng dậy, đi ngay — không hỏi thêm một câu",
             "den": "c2_d03"},
        ],
    },
    {
        "id": "c2_d02",
        "hoi": "Thân",
        "boi_canh": BOI_CANH_01,
        "npc": ["Hồng Trần"],
        "ke": (
            "“Sáu người ấy chết vì cái gì?”\n\n"
            "Hồng Trần im lâu hơn ta tưởng. Lâu tới mức ta nghe được tiếng một viên "
            "ngói rơi từ mái nhà bên kia chợ, vỡ thành hai mảnh.\n\n"
            "“Vì họ tưởng cầm được ta là thành người khác.” — Y nói chậm. — “Người thứ "
            "nhất nghĩ mình thành kiếm khách. Người thứ ba nghĩ mình thành công tử. "
            "Người thứ sáu nghĩ mình thành người không ai giết nổi. Ta không làm ai mạnh "
            "lên. Ta chỉ nhân cái họ vốn có lên gấp nhiều lần. Kẻ hèn thì thành hèn hơn. "
            "Kẻ liều thì chết sớm hơn.”\n\n"
            "“Còn ta thì sao?”\n\n"
            "“Ngươi á?” — Có tiếng cười rất khẽ trong đầu ta, khô như giấy. — “Ngươi "
            "đã thấy một kẻ giết người bằng cách chờ. Đứng trong bóng, đợi đối thủ mệt, "
            "rồi mới ra tay. Sáu người kia chưa ai thấy chuyện đó. Đó là thứ duy nhất "
            "trong ngươi đáng để ta tốn lời.”\n\n"
            "Y ngừng. Rồi thêm, như thể đang tự nhắc mình:\n\n"
            "“Đừng lấy làm may. Ngươi hiểu một chuyện, không có nghĩa là ngươi làm được "
            "chuyện đó.”"
        ),
        "lua_chon": [
            {"chu": "Đứng dậy, đi về phía nam",
             "den": "c2_d04"},
        ],
    },
    {
        "id": "c2_d03",
        "hoi": "Thân",
        "boi_canh": BOI_CANH_01,
        "npc": ["Hồng Trần"],
        "ke": (
            "Ta không hỏi. Ta đứng dậy, phủi tro trên vạt áo, và đi.\n\n"
            "Con đường đất về phía nam rời khỏi chợ, men theo bức tường đá đổ một nửa. "
            "Sương còn dày, và mỗi bước chân ta để lại một dấu mờ rồi bị sương xoá ngay "
            "sau lưng.\n\n"
            "Đi được một quãng, Hồng Trần mới lên tiếng.\n\n"
            "“Ngươi không hỏi.”\n\n"
            "“Hỏi thì ngươi cũng không biết.”\n\n"
            "“Đúng.” — Y nói. — “Nhưng người ta thường vẫn hỏi. Hỏi để nghe một câu "
            "trả lời, dù câu ấy vô dụng. Hỏi để khỏi phải tự quyết.”\n\n"
            "Ta bước tiếp. Sương lạnh chạm vào mặt, và trong ngực ta có một cảm giác lạ "
            "— không phải sợ, mà là cái cảm giác của một người vừa tự tay đóng cửa sau "
            "lưng mình.\n\n"
            "“Ngươi không hỏi,” — Hồng Trần nói, giọng nhẹ hơn trước — “nên ta sẽ nói "
            "một điều ngươi không hỏi. Đường nam này có người đang đi cùng chiều. Ngươi "
            "sẽ gặp họ. Đừng tin ai chỉ vì họ cũng đang đi.”"
        ),
        "lua_chon": [
            {"chu": "Đi tiếp, giữ im lặng",
             "den": "c2_d04"},
        ],
    },
    {
        "id": "c2_d04",
        "hoi": "Thân",
        "boi_canh": "Đường cái về nam — quán nước bên gốc đa",
        "npc": ["Hồng Trần"],
        "ke": (
            "Tới trưa thì đường cái đông người. Không phải người đi chợ — người chạy.\n\n"
            "Cả một dòng người lếch thếch về phía nam: gánh hàng, con nhỏ ngồi trên "
            "lưng mẹ, một ông lão dắt con bò gầy. Không ai nói to. Ai cũng đi như đang "
            "nghe ngóng phía sau lưng.\n\n"
            "Ta ghé quán nước bên gốc đa, ngồi xuống mép chiếu. Bà chủ rót cho ta một "
            "bát nước vối, nhìn cặp kiếm thò ra khỏi vạt áo ta, rồi nhìn mặt ta, và "
            "không hỏi gì.\n\n"
            "“Bà ơi,” — ta nói — “người ta đi đâu mà đông thế?”\n\n"
            "“Đi đâu thì đi,” — bà đáp — “miễn khỏi đây. Nghe nói phía nam, trong núi, "
            "mấy năm một lần có cái hội chợ của mấy ông tu hành. Đổi chác, mua bán. Ai "
            "có đồ thì đổi được đồ tốt.”\n\n"
            "“Tu hành?”\n\n"
            "Bà nhìn ta kỹ hơn. “Cậu không biết thật à?” — Bà hạ giọng. — “Mấy ông ấy "
            "bay trên trời. Ta thấy một lần rồi. Đừng có nhìn thẳng vào mắt họ.”\n\n"
            "Trong đầu ta, Hồng Trần nói, rất khẽ: “Thái Nam. Họ gọi chỗ ấy là Thái Nam.”"
        ),
        "lua_chon": [
            {"chu": "Hỏi bà chủ đường tới chỗ hội chợ ấy",
             "den": "__ket_thuc__"},
            {"chu": "Cảm ơn, rồi lặng lẽ đi theo dòng người",
             "den": "__ket_thuc__"},
        ],
    },
]

# Đuôi cụm trỏ `__ket_thuc__` TẠM (sếp chốt 2026-11-17, cách b): engine từ chối
# nạp chương có đích trỏ vào đoạn chưa viết, mà cụm 2 chưa có. Khi viết cụm 2 thì
# đổi hai đích này thành c2_d05 / c2_d06 và gỡ dòng này.
PENDING = set()
