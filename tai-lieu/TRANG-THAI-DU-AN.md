# BẢNG TRẠNG THÁI DỰ ÁN — HỒNG ĐỨC TU TIÊN LỘ

> **Một nơi duy nhất** để **sếp**, **Gemini**, và **OpenHands** nhìn vào là biết ngay việc gì xong, việc gì đang dở, AI nào đang chạy ở đâu.
> Cập nhật lần cuối: `2026-12-25` bởi `OpenHands` (`[GITHUB-MAIN · ĐÃ PUSH 24b1275]`).

| Mã việc | Nội dung công việc | Phụ trách | Trạng thái | Nơi chạy / Ghi chú |
| :--- | :--- | :--- | :--- | :--- |
| `SYS-01` | Bỏ hoàn toàn **Hệ Thống** khỏi Chương 1 (`c1_p01` → `c1_p19`) | Gemini → OpenHands | `XONG — ĐÃ LÊN GITHUB` | `[GITHUB-MAIN · ĐÃ PUSH 65c5570]` Đã chép bản Gemini vào `game/chapters/chuong1.json` (45/45 đoạn) và đồng bộ `docs/game/du-lieu/chuong1.json`. Quét lại: không còn Hệ Thống; `c1_p01` chỉ còn câu phủ định *"không có bất kỳ bàn tay vàng…"* |
| `C1-01` | Viết lại toàn bộ **Chương 1** văn phong tiên hiệp, khớp Ch.2–3, chuẩn tính cách `nvc` / Tuyết Cơ / Hàn Lập | Gemini → OpenHands | `XONG — ĐÃ LÊN GITHUB` | `[GITHUB-MAIN · ĐÃ PUSH 65c5570]` Đã nhận bản viết lại. **Đã giữ lại khối `ket` cuối chương từ bản cũ** vì file bàn giao thiếu khối này (xem ghi chú dưới) |
| `DATA-01` | Đồng bộ dữ liệu chương 1 sang bản web | OpenHands | `XONG — ĐÃ LÊN GITHUB` | `[GITHUB-MAIN · ĐÃ PUSH 65c5570]` `python3 tools/ban-giao/dong_bo_du_lieu.py` rồi `--check` → "Dữ liệu chương đã đồng bộ" |
| `C2-01` | Rà soát & sửa văn phong dịch máy, bỏ Hệ Thống (nếu còn) trong **Chương 2** (`game/chapters/chuong2.json`) | OpenHands → Gemini | `XONG — ĐÃ LÊN GITHUB` | `[GITHUB-MAIN · ĐÃ PUSH e06a9db]` 3 đoạn `c2_p02a`, `c2_p11`, `c2_p12` đã biên tập (42/13/9 → 0 gạch ngang dài); 28 đoạn không còn Hệ Thống |
| `C3-01` | Sửa 2 lỗi đã xác minh ở `c3_p01` — thiếu cách sau dấu chấm & lệch ngôi kể | OpenHands | `XONG — ĐÃ LÊN GITHUB` | `[GITHUB-MAIN · ĐÃ PUSH 65c5570]` Đã sửa `lưng.Bước` → `lưng. Bước` và `chờ ngươi bước tiếp` → `chờ ta bước tiếp`; đã đồng bộ sang `docs/game/du-lieu/chuong3.json` |
| `C3-02` | Xác nhận nghi vấn ngôi kể ở `c3_b03` (*"không ai hỏi ngươi từ đâu tới"*) | Gemini → OpenHands | `XONG — GIỮ NGUYÊN` | `[GITHUB-MAIN · ĐÃ PUSH d5e9dcd]` Chốt 2026-12-21: **giữ nguyên** câu gốc; `"ngươi"` là **phiếm chỉ**, đọc thuận hơn, không phải lỗi lệch ngôi. Đã thêm ngoại lệ đúng câu này vào script rà soát `tai-lieu/HUONG-DAN-RA-SOAT-CHUONG-2-3.md` để không báo `NGHI_LECH_NGOI_NGUOI` lại; không sửa `chuong3.json`. CI **Kiểm thử** xanh (run `51009576439`). |
| `C3-03` | Vá **19 cảnh tách nhánh** cho 9 nút trùng đích Ch.3 | OpenHands | `XONG — ĐÃ LÊN GITHUB` | `[GITHUB-MAIN · ĐÃ PUSH 7557ca6]` 19 cảnh mới (544–890 ký tự), 9 nút cha đổi `den`, 0 trùng đích, 44/44 đoạn reachable |
| `DOC-03` | Đổi tên **Bộ tiêu chí viết cốt truyện** và bổ sung Nhóm D #25–#30 | OpenHands | `XONG — ĐÃ LÊN GITHUB` | `[GITHUB-MAIN · ĐÃ PUSH 7557ca6]` `20-TIEU-CHI.md` → `BO-TIEU-CHI-VIET-COT-TRUYEN.md` (30 tiêu chí); cập nhật `AGENTS.md`, `BAN-DO-DU-AN.md`, `CANON-THE-GIOI.md`, `kiem_hai_nhanh.py`; giữ stub chuyển hướng |
| `DOC-04` | Áp gói bàn giao 5 file: `chuong1.json`, `BAN-DO-DU-AN.md`, `GIAO-TIEP-GEMINI-OPENHANDS.md`, `TRANG-THAI-DU-AN.md`, `HUONG-DAN-RA-SOAT-CHUONG-2-3.md` | OpenHands | `XONG — ĐÃ LÊN GITHUB` | `[GITHUB-MAIN · ĐÃ PUSH 4b5d9fc]` Chép `c1_p10b` mới; giữ khối `ket` vì file bàn giao thiếu; 4 tài liệu đã có bản mới hơn trong repo nên không ghi đè; `AGENTS.md` đã có khối 6 quy tắc, bổ sung ý "bỏ hoàn toàn Hệ Thống" vào luật 4; trang test đã xoá từ `65c5570`; CI **Kiểm thử** xanh (run `50840050350`); Pages xanh (run `50840050318`) |
| `AUDIT-01` | Chạy script rà soát Ch.2–3 trong `HUONG-DAN-RA-SOAT-CHUONG-2-3.md` | OpenHands | `XONG — ĐÃ LÊN GITHUB` | `[GITHUB-MAIN · ĐÃ PUSH 4b5d9fc]` Ch.2: 28 đoạn, 0 lỗi; Ch.3: 46 đoạn, `c3_b03` từng bị `NGHI_LECH_NGOI_NGUOI` và đã chốt là ngoại lệ "ngươi" phiếm chỉ (2026-12-21); không còn Hệ Thống, thiếu cách sau dấu câu hay quá nhiều gạch ngang; CI **Kiểm thử** xanh (run `50840050350`); Pages xanh (run `50840050318`) |
| `LORE-01` | Sửa chú thích cũ của Tuyết Cơ trong `docs/game/ai.js` (dòng 223–225: *"dạy bằng sự thật phũ phàng"*) | OpenHands | `XONG — ĐÃ LÊN GITHUB` | `[GITHUB-MAIN · ĐÃ PUSH 65c5570]` Đã đổi sang hồ sơ 2026-12-06 (*ngọt ngào ma mị có chủ đích, chỉ lạnh và sắc khi dạy hoặc chiến đấu*); sửa luôn docstring tương ứng trong `game/ai.py` |
| `LORE-02` | Bổ sung hồ sơ tính cách chuẩn cho `nvc` vào `game/tinh_cach.json` & xoá nhắc Hệ Thống trong `SPEC.md` / `AGENTS.md` | OpenHands | `XONG — ĐÃ LÊN GITHUB` | `[GITHUB-MAIN · ĐÃ PUSH 44466e5]` Đã xoá/sửa mọi chỗ nhắc Hệ Thống / bàn tay vàng trong `SPEC.md` và `AGENTS.md`; đổi tên bảng "Hệ Thống" thành "Nhân vật" trong `docs/game/play.html` cho khớp. Đã thêm hồ sơ `nvc` (18 tuổi, nam, ấm, nhiệt huyết, giấu bí mật xuyên không, biết tính đường sống) và đồng bộ sang bản web |
| `DATA-02` | Bổ sung `chuong3.json` vào script đồng bộ dữ liệu | OpenHands | `XONG — ĐÃ LÊN GITHUB` | `[GITHUB-MAIN · ĐÃ PUSH 65c5570]` Trước đây `tools/ban-giao/dong_bo_du_lieu.py` chỉ chép Ch.1–2, nên sửa Ch.3 không lên bản web; đã thêm vào `CAP`, `--check` kiểm luôn Ch.3 |
| `REPO-01` | Xoá trang test cũ `docs/game/thu-chuong2-7k3m9q.html` | OpenHands | `XONG — ĐÃ LÊN GITHUB` | `[GITHUB-MAIN · ĐÃ PUSH 65c5570]` Đã xoá đúng 1 file được duyệt; không đụng 6 link bảo vệ, không xoá file nào khác |
| `REPO-02` | Gộp các file báo cáo/kế hoạch trùng lặp & chia gọn `tools/` | OpenHands | `XONG — ĐÃ LÊN GITHUB` | `[GITHUB-MAIN · ĐÃ PUSH 44466e5]` 3 kế hoạch cũ + 2 file ý tưởng → `tai-lieu/luu-tru/` (bản gộp `tai-lieu/Y-TUONG-VA-GOP-Y.md`); `PIC-IN-GAME-report.md`, `PROMPT-VIDEO-INTRO.md` → `tai-lieu/xuong/`; `TAI_LIEU_GIONG_NPC_6_MUC.md` → `tai-lieu/`. Chia `tools/` thành `xuong/` (12), `cot-truyen/` (17), `ban-giao/` (6) và cập nhật mọi đường dẫn. Không xoá 6 link bảo vệ, `demo/hybrid-1col.html`, `tools/luu-tru/chuong2-cu/` |
| `AI-01` | Gắn quy tắc giao tiếp Gemini ↔ OpenHands vào đầu `AGENTS.md` | OpenHands | `XONG — ĐÃ LÊN GITHUB` | `[GITHUB-MAIN · ĐÃ PUSH 65c5570]` Đã dán khối 6 quy tắc ngay sau phần giới thiệu (dòng 8), trước mục `## 0️⃣` |
| `DOC-01` | Đặt 4 tài liệu bàn giao vào repo | OpenHands | `XONG — ĐÃ LÊN GITHUB` | `[GITHUB-MAIN · ĐÃ PUSH 65c5570]` `BAN-DO-DU-AN.md` ở gốc; `GIAO-TIEP-GEMINI-OPENHANDS.md`, `TRANG-THAI-DU-AN.md`, `HUONG-DAN-RA-SOAT-CHUONG-2-3.md` trong `tai-lieu/` |
| `DOC-02` | Tạo hộp thư AI dùng chung `tai-lieu/HOP-THU-AI.md` + luật cứng đọc trước khi làm việc | OpenHands | `XONG — ĐÃ LÊN GITHUB` | `[GITHUB-MAIN · ĐÃ PUSH 09c8557]` Đã tạo hộp thư (2 mục đang chờ) và thêm luật 0 vào đầu mục quy tắc `AGENTS.md` |
| `CI-01` | Sửa 3 bài kiểm ảnh đỏ ở workflow **Kiểm thử** | OpenHands | `XONG — ĐÃ LÊN GITHUB` | `[GITHUB-MAIN · ĐÃ PUSH e06a9db]` Thêm 25 cảnh Ch.3 vào `xuong_chuong3.py`, rebuild Xưởng; bỏ kiểm ảnh nhỏ khi máy không có ảnh gốc (CI). API 624/0, engine 335/0 |
| `TEXT-02` | Biên tập 3 đoạn Ch.2 `c2_p02a`, `c2_p11`, `c2_p12` | OpenHands | `XONG — ĐÃ LÊN GITHUB` | `[GITHUB-MAIN · ĐÃ PUSH e06a9db]` Giữ sự việc/lời thoại; cắt hết gạch ngang dài (42/13/9 → 0); độ dài 8.092 / 3.662 / 2.443 ký tự |
| `IMG-03` | Đưa 25 cảnh Ch.3 vào Xưởng ảnh | OpenHands | `XONG — ĐÃ LÊN GITHUB` | `[GITHUB-MAIN · ĐÃ PUSH e06a9db]` 8 nhóm cảnh, 25 prompt, `T.1`–`T.25`; ảnh gốc vẫn chờ vẽ |
| `TEXT-03` | Dọn 2 hạt sạn câu chữ Ch.2 & Ch.3 | OpenHands | `XONG — ĐÃ LÊN GITHUB` | `[GITHUB-MAIN · ĐÃ PUSH 42e14bf]` `c2_p14a`: bỏ "phế nhất", đổi "khối cầu đo linh căn"; `c3_a04`: "từng viên linh thạch"; `kiem_tuyet_doi` 0 CAO; engine 335/335 |
| `C3-04` | Vá mối nối `c3_b01_1/2` → `c3_b02` + Tiêu chí #31 | OpenHands | `XONG — ĐÃ LÊN GITHUB` | `[GITHUB-MAIN · ĐÃ PUSH e61c72f]` 2 cảnh 609/638 ký tự; 46 đoạn; 46/46 reachable; #31 đã thêm; `kiem_hai_nhanh` 0; engine 335/335 |
| `C3-05` | Thay nguyên văn 2 cảnh `c3_b01_1b/2b` bằng bản Gemini | OpenHands | `XONG — ĐÃ LÊN GITHUB` | `[GITHUB-MAIN · ĐÃ PUSH 6970972]` 609/638 ký tự; 46/46 reachable; 0 trùng đích; `kiem_hai_nhanh` 0; engine 335/335. **Thiếu** đoạn mở đầu `c3_b02` mới — đang dùng câu trung tính |
| `C3-06` | Chốt nguyên văn đoạn mở đầu `c3_b02` | OpenHands | `XONG — ĐÃ LÊN GITHUB` | `[GITHUB-MAIN · ĐÃ PUSH 5324186]` Đoạn 1 nguyên văn Gemini; giữ đoạn 2; `c3_b02` 448 ký tự; 46/46 reachable; engine 335/335 |
| `C3-07` | Nâng cấp 22 cảnh Ch.3 (13 địa điểm + 9 cảnh đinh) + Tiêu chí #32 | OpenHands | `XONG — ĐÃ LÊN GITHUB` | `[GITHUB-MAIN · ĐÃ PUSH 6adc531]` 22 `ke`; tb 272 từ; 46/46 reachable; 0 Hệ Thống; #32; engine 335/335; `c3_b05` còn placeholder |
| `C3-08` | Vá 5 cảnh lỗi #24/#26 + 2 ghi chú kiểm cứng | OpenHands | `XONG — ĐÃ LÊN GITHUB` | `[GITHUB-MAIN · ĐÃ PUSH 532a4dc]` 5 `ke`; 128–334 từ; 46/46 reachable; 0 Hệ Thống; engine 335/335; `c3_b05` còn placeholder |
| `ART-01` | Đổi toàn bộ **SHARED ART STYLE** Xưởng ảnh sang phong cách 2D giàu chi tiết; viết lại 4 prompt cảnh mẫu | OpenHands | `XONG` | `[GITHUB-MAIN · ĐÃ PUSH 687e97e]` 34 khối SHARED / 140 lần style mới / 0 khối cũ; `kiem_prompt_anh` SACH; API 629/0; CI Kiểm thử xanh (run `50780064144`) |
| `ART-02` | Thêm mục **Khoái Lạc Oa 🔞** riêng trong Xưởng video: slot ảnh/video 3 khu, prompt theo `STYLE_MOI`, nối media sang game | OpenHands | `XONG — ĐÃ LÊN GITHUB` | `[GITHUB-MAIN · ĐÃ PUSH c552035]` 6 slot ảnh + 6 slot video; engine 345/345; API 636/0; `kiem_prompt_anh` SACH; CI Kiểm thử xanh (run `50828185184`) |
| `ART-03` | Hoàn thiện **Khoái Lạc Oa**: 25 giai nhân Di Hồng Viện + 3 khu chơi; mở rộng Xưởng video 3 nền + 25 chân dung + 25 slot video | OpenHands | `XONG — ĐÃ LÊN GITHUB` | `[GITHUB-MAIN · ĐÃ PUSH 2efebeb]` 4 bậc thiện cảm; Đổ phường cược linh thạch; Thanh Âm quán Web Audio/ẩn UI; engine 358/358; API 655/0; CI **Kiểm thử** xanh (run `50837715174`); Pages xanh (run `50837715096`) |
| `VID-02` | Dọn `docs/xuong-video/` chỉ còn **Khoái Lạc Oa 🔞**; gỡ 5 nhóm trailer cũ, bảng dựng 72 giây và 14 thẻ cảnh; lưu bản cũ vào `tools/luu-tru/` | OpenHands | `XONG — ĐÃ LÊN GITHUB` | `[GITHUB-MAIN · ĐÃ PUSH 7673cf6]` Trang mới 158K (cũ 291K); còn 3 khu, 25 chân dung, 25 slot video; giữ `v14_nen_tieu_de.jpg` vì `docs/game/play.html` dùng làm nền; URL `docs/xuong-video/` giữ nguyên; CI **Kiểm thử** xanh (run `50846148032`); Pages xanh (run `50846148058`) |
| `VID-03` | Thêm nút **úp ảnh/video từng slot** cho Khoái Lạc Oa (3 nền + 25 chân dung + 28 video); đồng bộ nav ↑/↓ với Xưởng ảnh | OpenHands | `XONG — ĐÃ LÊN GITHUB` | `[GITHUB-MAIN · ĐÃ PUSH 8cb615b]` Local `tools_server.py` có `POST /klo-upload` lưu đúng `docs/assets/klo/`; static có preview `createObjectURL` + link GitHub; nav safe-area mobile; anchor 3 khu + 25 giai nhân. Engine 358/0; API 664/0; prompt SACH; CI **Kiểm thử** xanh (run `50851135288`); Pages xanh (run `50851135380`). |
| `VID-04` | Nâng cấp `docs/xuong-video/` giống Xưởng ảnh: kiểm tra từng slot + kiểm tra tất cả, giữ chỉ Khoái Lạc Oa | OpenHands | `XONG — ĐÃ LÊN GITHUB` | `[GITHUB-MAIN · ĐÃ PUSH 7f0b944]` 28 nút Kiểm tra ảnh + 28 video + 1 Kiểm tra tất cả; kiểm tra tồn tại/tên/định dạng/tỷ lệ 9:16-3:4; dùng `.gui-kt`/badge/card như Xưởng ảnh; engine 358/0; API 667/0; CI **Kiểm thử** xanh (run `50855409184`); Pages xanh (run `50855409158`). |
| `VID-05` | Sửa **Úp ảnh / Úp video** KLO chạy như Xưởng ảnh: token GitHub dùng chung, đẩy thẳng `docs/assets/klo/`, bỏ phụ thuộc `tools_server`, bỏ khung xem trước lặp | OpenHands | `XONG — ĐÃ LÊN GITHUB` | `[GITHUB-MAIN · ĐÃ PUSH 2496a39]` Thêm ô **🔑 Kết nối GitHub** dùng token `hdttl_gh_token`; ảnh nén JPEG ≤1920 cạnh dài, video mp4/webm ≤80 MB; `kloPutGitHub()` PUT Contents API nhánh `main`; bỏ `.klo-preview`, xem trước ngay trên thẻ; `kloDoFile()` dò file đã có khi mở trang; tự chạy lại `Kiểm tra` báo Đạt. Playwright: 1 PUT đúng `docs/assets/klo/klo_bg_thanh_am_quan.jpg`, badge ✅, 0 khung lặp; video mock đúng path; token thật kết nối `huuducbkb/game-hong-duc-lam`; engine 358/0; API 672/0. |
| `VID-07` | Sửa khung xem trước KLO kẹt placeholder dù badge ✅ và `Kiểm tra` báo Đạt | OpenHands | `XONG — ĐÃ LÊN GITHUB` | `[GITHUB-MAIN · ĐÃ PUSH 6703b77]` `kloKiemTraAnh/Video` trả thêm `url`; `kloKiemTra()` gắn lại ảnh/video khi Đạt; `kloUrlMoi()` phá cache `?t=Date.now()`; ẩn placeholder / hiện `<img>`/`<video>`. Playwright: ảnh NPC 1080×1440 và video 270×480 từ trạng thái placeholder -> Đạt -> hiện media; upload lại 2 PUT đúng path, thanh 100%, badge ✅. |
| `VID-06` | Đồng bộ cơ chế úp + thanh tiến trình Xưởng ảnh sang 56 nút KLO; gỡ khung xem trước lặp | OpenHands | `XONG — ĐÃ LÊN GITHUB` | `[GITHUB-MAIN · ĐÃ PUSH f2adfee]` 56 nút có thanh tiến trình; PUT Contents API đúng `docs/assets/klo/`; tự hiện file + badge ✅ + `Kiểm tra` Đạt; mỗi thẻ chỉ 1 khung ảnh + 1 khung video, 0 `.klo-preview`. Playwright: ảnh 1 PUT đúng path, 100%, Đạt; video 1 PUT đúng path, 100%, badge ✅. |
| `PROMPT-01` | Gom prompt ảnh theo lô 3 ảnh cho Boba AI ở `docs/xuong/` và `docs/xuong-video/` | OpenHands | `XONG — ĐÃ LÊN GITHUB` | `[GITHUB-MAIN · ĐÃ PUSH f2adfee]` `docs/xuong`: 36 lô / 106 ảnh; KLO: 1 lô 3 nền + 9 lô chân dung (8×3 + 1); mỗi lô 1 nút **📋 Copy lô 3 ảnh**, header `TASK`/`SHARED ART STYLE`/`TEXT RULE` 1 lần, `ADULT CHARACTER RULE` 1 lần cho lô chân dung; giữ copy lẻ. |
| `LORE-03` | Cập nhật 25 `KLO_NPC` về khung **18–20 tuổi** (trưởng thành 18+) | OpenHands | `XONG — ĐÃ LÊN GITHUB` | `[GITHUB-MAIN · ĐÃ PUSH f2adfee]` Thêm `"tuoi": "18–20"` cho 25/25; prompt cá nhân/lô có tuổi + `ADULT CHARACTER RULE`; hiển thị tuổi trong `play.html` + thẻ Xưởng video; `kiem_prompt_anh` SACH. |
| `PROMPT-02` | Nâng 25 prompt Di Hồng Viện sang phong cách hoa khôi lầu xanh, mỗi người một kiểu trang phục | OpenHands | `XONG — ĐÃ LÊN GITHUB` | `[GITHUB-MAIN · ĐÃ PUSH c5dfdf8]` Thêm `COURTESAN ATTIRE RULE`, `UNIQUE OUTFIT VARIETY RULE`, `ALLURING POSE RULE`; 25/25 kiểu khác nhau; 25 nút copy lẻ + 9 lô đều có luật; `kiem_prompt_anh` SACH; API 684/0; Playwright 56 slot + upload 2 PUT; CI **Kiểm thử** xanh (run `51036601449`); Pages xanh (run `51036601346`). |
| `VID-08` | Tự động quét toàn bộ ảnh/video KLO đã úp khi mở `docs/xuong-video/` | OpenHands | `XONG — ĐÃ LÊN GITHUB` | `[GITHUB-MAIN · ĐÃ PUSH 24dd211]` 1 request Contents API khi load; `kloApTep` gắn ảnh/video + badge ✅; cache `hdttl_klo_tep`; fallback `kloDoFile`; rebuild đánh dấu #4–#8 sẵn; live 1 API, 12 file cache; CI **Kiểm thử** xanh (run `51073860324`); Pages xanh (run `51073860279`). |
| `UI-02` | Đổi **Phần thưởng ẩn** → **Khoái Lạc Oa 🔞**, mở từ Chương 2; thưởng `Hồng Đức Nguyên Bảo` khi thắng `c2_p10b` | OpenHands | `XONG — ĐÃ LÊN GITHUB` | `[GITHUB-MAIN · ĐÃ PUSH 4198aa4]` 3 khu vực tạm dựng; `c2_p11b`/`c2_p10b_thua` không nhận; engine 341/341; API 629/0 |
| `UI-03` | Thiết kế lại toàn bộ UI 3 khu **Khoái Lạc Oa** full-screen 9:16; xoá chữ kỹ thuật/debug; thêm top bar kính mờ, 2 nút tròn, khung thoại kem, xúc xắc chấm tròn, sheet giai nhân | OpenHands | `XONG — ĐÃ LÊN GITHUB` | `[GITHUB-MAIN · ĐÃ PUSH b61d461]` Sửa `docs/game/play.html` + `game/_test_api.py`; Playwright 390×844 4 ảnh; engine 359/0; API 699/0; CI **Kiểm thử** xanh (run `51097363961`); Pages xanh (run `51097363585`) |
| `DOC-05` | Nhận lại gói bàn giao 5 file (bản 2026-12-19): `chuong1.json`, `BAN-DO-DU-AN.md`, `GIAO-TIEP-GEMINI-OPENHANDS.md`, `TRANG-THAI-DU-AN.md`, `HUONG-DAN-RA-SOAT-CHUONG-2-3.md` | OpenHands | `XONG — ĐÃ LÊN GITHUB` | `[GITHUB-MAIN · ĐÃ PUSH 7bfd851]` `chuong1.json` 45/45 đoạn giống bản chạy, giữ khối `ket`, đã đồng bộ + `--check`; 3 tài liệu zip cũ hơn nên giữ bản repo mới hơn, `GIAO-TIEP` giống hệt; `AGENTS.md` đã có khối quy tắc + luật 0; trang test đã xoá từ `65c5570`; rà soát Ch.2 28 đoạn + Ch.3 46 đoạn, 0 lỗi; 6 link bảo vệ còn nguyên; CI **Kiểm thử** xanh (run `51302226545`) |
| `TAQ-07` | **Bung playlist + Media Session**: script/workflow yt-dlp; `enablejsapi=1`; metadata/handler; audio MP3/M4A | OpenHands | `XONG — ĐÃ LÊN GITHUB` | `[GITHUB-MAIN · ĐÃ PUSH 24b1275]` `kho_thuong` 7→85 video, backup 6 playlist, 3 Shorts giữ; Media Session title `Bánh Đậu Xanh (1/10)`; audio `.mp3/.m4a`; `.mp4`; Playwright 390×844/1280×800; engine 360/0; API 733/0; iOS YouTube iframe vẫn bị chặn nền (đã ghi rõ); CI **Kiểm thử** xanh (run `51808730162`); Pages xanh (run `51808730229`); workflow bung xanh (run `51808730240`) |
| `TAQ-06` | **Trừ linh thạch + HUD nguồn/Playlist**: chặn thiếu tiền, mở lại không trừ; HUD `Nguồn X/Y`, Xưởng `mục nguồn hợp lệ` | OpenHands | `XONG — ĐÃ LÊN GITHUB` | `[GITHUB-MAIN · ĐÃ PUSH 11879e6]` 10000→9997; mở lại 9997; ví 2 LT chặn món 4 LT; món 20 LT còn 80; HUD `Nguồn 1/7 · kho 7/10` + `6 playlist + 1 video đơn`; đặc biệt `1/10 · 10/30` + `4 video đơn`; Playwright 390×844/1280×800; engine 360/0; API 731/0; CI **Kiểm thử** xanh (run `51804685953`); Pages xanh (run `51804685945`); đã gửi 6 link bàn giao |
| `TAQ-05` | **Tách HUD + Playlist YouTube + Lướt tiếp**: header cố định 52px+safe-area, feed flex dưới; playlist `videoseries?list=`; nút Lướt tiếp ↗ | OpenHands | `XONG — ĐÃ LÊN GITHUB` | `[GITHUB-MAIN · ĐÃ PUSH 50d3d20]` header 0..52, feed/iframe từ 52, iframe 792; playlist game + Xưởng `YouTube (Playlist)`; `#taqVidLuot` → youtube.com/shorts; 4 Shorts giữ nguyên; Playwright 390×844; engine 360/0; API 728/0; CI **Kiểm thử** xanh (run `51796075004`); Pages xanh (run `51796074977`) |
| `TAQ-04` | **Sửa 3 lỗi Thanh Âm quán + 4 Shorts**: menu mặc định đóng, chỉ mở bằng 🍽; panel không giật; bấm 1 món mở modal; nạp 4 Shorts; báo kho 0 clip; nút Lưu kho + cảnh báo token | OpenHands | `XONG — ĐÃ LÊN GITHUB` | `[GITHUB-MAIN · ĐÃ PUSH 89c266d]` menu đóng khi vào/chuyển khu; `contain:layout paint` + không re-render list; 4 link `NB15qMPlTmk/SZ6bUe9E9VY/m8TPi9WA1g4/RjlkaxRrRYo`; modal `1 / 4` + note `4/10`; Xưởng `Lưu kho clip lên GitHub` + `hdttl_gh_token` + giữ nháp; Playwright 390×844; engine 360/0; API 724/0; CI **Kiểm thử** xanh (run `51789947768`); Pages xanh (run `51789947788`) |
| `TAQ-03` | **TikTok dọc + kho chung + maxClips theo giá**: 8 món maxClips 5/10/15/20/30/40/50/0; pool thường/đặc biệt; chống lặp localStorage; modal full-screen scroll-snap; 5 nguồn video; Xưởng 2 ô kho + đếm nền tảng | OpenHands | `XONG — ĐÃ LÊN GITHUB` | `[GITHUB-MAIN · ĐÃ PUSH 5cff0cf]` menu nhãn `▶ 5…50 clip` / `▶ Toàn bộ kho`; 4 badge; JSON 10 key; ưu tiên chưa xem `hdttl_taq_da_xem`, tự reset; modal `100dvh` chỉ media active + HUD + ▲▼ + ↗; YouTube/TikTok/Vimeo/Dailymotion/MP4; Playwright 390×844; engine 360/0; API 720/0; CI **Kiểm thử** xanh (run `51784843726`); Pages xanh (run `51784843770`) |
| `TAQ-02` | **Vá nửa sau Gọi món**: đúng 8 món Việt/giá/badge, `maxClips`, JSON mảng clip, modal TikTok/MP4 + Clip tiếp, 3 lô prompt Boba AI PNG tách nền | OpenHands | `XONG — ĐÃ LÊN GITHUB` | `[GITHUB-MAIN · ĐÃ PUSH ea2b30f]` 8 món giá 2/3/4/5/20/25/30/35; 4 badge ⭐ Đặc biệt; maxClips 1–8; JSON 8 key mảng rỗng; modal maxClips + MP4/WebM/TikTok + Clip tiếp (X/Y) + Mở TikTok; Xưởng 3 lô Boba AI 1–3/4–6/7–8 đủ PURE/STYLE_MOI/ADULT/TEXT + 8 bộ Việt; Playwright 390×844; engine 360/0; API 717/0; CI **Kiểm thử** xanh (run `51777927657`); Pages xanh (run `51777927696`) |
| `TAQ-01` | **Gọi món Thanh Âm quán**: CSS/HTML/JS demo, ví test, 8 slot PNG tách nền, `taq-mon-video.json` + quản lý video từng món trong Xưởng | OpenHands | `XONG — ĐÃ LÊN GITHUB` | `[GITHUB-MAIN · ĐÃ PUSH a15db54]` dán nguyên CSS `taq-*`; 8 món (2 đặc biệt); `KLO_TEST_WALLET=true` nạp 10.000 LT + 200 HDB; 8 slot `klo_npc_taq_mon_01..08.png` upload PNG giữ alpha; 8 ô URL MP4/TikTok + lưu JSON; Playwright 390×844 menu 8 món/ví đúng/không tràn, Xưởng 8 thẻ/8 slot/8 input; engine 360/0; API 708/0; CI **Kiểm thử** xanh (run `51772795411`); Pages xanh (run `51772795494`) |
| `NPC-01` | Đổi 25 giai nhân Di Hồng Viện: giữ 7 gốc + thêm 18 nữ *Phàm Nhân Tu Tiên* Hạ Giới; bỏ 18 cũ khỏi `KLO_NPC`/Xưởng video | OpenHands | `XONG — ĐÃ LÊN GITHUB` | `[GITHUB-MAIN · ĐÃ PUSH fd38c7b]` 7 gốc giữ tên/ảnh/điểm, video xếp lại 01–07; 18 mới #8–25 dùng `klo_npc_pntt_08..25_*.jpg` + `klo_vid_08..25`, `0/100`, `18–20`; `KLO_NPC` trong `engine.py` + `engine.js`; xưởng 25 thẻ, 28 slot ảnh/video, 25 prompt lẻ + 1 lô nền + 9 lô chân dung; không xoá ảnh cũ; Playwright 390×844 25 thẻ/7 ảnh thật/18 placeholder, không tràn; `kiem_prompt_anh` SACH; engine 360/0; API 699/0; CI **Kiểm thử** xanh (run `51753347752`); Pages xanh (run `51753347812`) |
| `AM-02` | Tắt loop 3 âm nền Khoái Lạc Oa: chỉ phát 1 lần khi vào khu, hết bài tự dừng; giữ crossfade 1s, nền 30%, SFX 80%, nút loa | OpenHands | `XONG — ĐÃ LÊN GITHUB` | `[GITHUB-MAIN · ĐÃ PUSH 5d2689b]` `a.loop = false` cho cả 3 nền dùng chung `kloAmPhatNen`; thêm `kloAmNenHet` chặn phát lại cùng khu; Playwright 390×844 với file thật (nền `taq` 40.728s): loop False, ended/paused, `kloVe()` không tua lại, đổi khu/quay lại đúng, volume 0.3, mute/unmute OK, 0 pageerror; API 698/0; engine 359/0; CI **Kiểm thử** xanh (run `51540191585`); Pages xanh (run `51540191523`) |
| `AM-01` | Xưởng âm **Khoái Lạc Oa**: 3 nền 30s + 12 SFX + 9 câu TTS, up file GitHub Contents API, nối vào game với crossfade 1s / nền 30% / SFX 80% / mute đồng bộ | OpenHands | `XONG — ĐÃ LÊN GITHUB` | `[GITHUB-MAIN · ĐÃ PUSH 45fc4f8]` `docs/xuong-am/khoai-lac-oa.html`, `docs/assets/klo-am/`, `docs/game/play.html`; Playwright 390×844 3 ảnh; engine 359/0; API 697/0; CI **Kiểm thử** xanh (run `51300836294`); Pages xanh (run `51300836281`) |
| `UI-04` | Chuyển khung thoại đáy 3 khu **Khoái Lạc Oa** sang kính mờ trong suốt, chữ sáng, nút kính, bỏ chiều cao thừa; sheet/nút tự bám đáy | OpenHands | `XONG — ĐÃ LÊN GITHUB` | `[GITHUB-MAIN · ĐÃ PUSH 3d0a2b9]` Sửa `docs/game/play.html` + `game/_test_api.py`; Playwright 390×844 4 ảnh; engine 359/0; API 699/0; CI **Kiểm thử** xanh (run `51103312746`); Pages xanh (run `51103312808`) |
| `VID-01` | *(Mẫu)* Kiểm tra chất lượng video mới xuất từ xưởng | Gemini | `CHỜ` | Khi có video mới, OpenHands đổi trạng thái thành `CHỜ GEMINI XEM VIDEO` và ghi link video ở cột này |

## Ghi chú phiên 2026-12-22 — tự quét ảnh/video KLO khi mở trang (OpenHands)
- **Lỗi:** HTML tĩnh chỉ đánh dấu file có lúc build; #4 Elena/#5 Amara úp sau vẫn `⬜ Chưa có ảnh` tới khi bấm Kiểm tra.
- **Sửa:** `kloQuetGitHub()` gọi 1 lần Contents API `docs/assets/klo` khi `DOMContentLoaded`, `kloApTep()` gắn media + badge cho mọi file thật; lưu `localStorage` `hdttl_klo_tep`; API lỗi thì fallback `kloDoFile()`.
- **Rebuild:** `ds_tep_klo()` quét thật `docs/assets/klo/`; #4/#5 đã có `<img>` + `✅ Đã có ảnh` trong HTML tĩnh.
- **Playwright:** đúng 1 API; #4/#5 tự hiện; reload API 403 vẫn hiện từ cache; API 403 không cache vẫn hiện bằng fallback.
- **Kiểm:** engine **359/0**; API **686/0**; `kiem_prompt_anh` SACH.
- **Đã push `24dd211`:** CI **Kiểm thử** xanh (run `51073860324`); Pages xanh (run `51073860279`); live 1 API, 12 file cache, #4–#8 tự hiện.

## Ghi chú phiên 2026-12-22 — hoa khôi Di Hồng Viện + vá khung xem trước (OpenHands)
- **Khung xem trước:** `kloHienAnh()` / `kloHienVideo()` ẩn placeholder bằng `hidden` + `display:none`, hiện media bằng `display:block`, gắn lại `src` có `?t=Date.now()`; `kloKiemTra()` gọi lại khi Đạt. Áp dụng 28 ảnh + 28 video.
- **Prompt hoa khôi:** thêm 3 luật `COURTESAN ATTIRE RULE` / `UNIQUE OUTFIT VARIETY RULE` / `ALLURING POSE RULE`; 25/25 trang phục khác nhau (ren, lụa trơn, quấn lệch vai, đai da, vảy ngọc, lông vũ, hoa lá, băng mờ, xếp nếp); ngực lót kín, không NSFW; giữ 18–20 tuổi.
- **Playwright:** ảnh thật 1086×1448 và video 270×480 từ placeholder -> Đạt -> media hiện; 56/56 slot render; upload 2 PUT đúng path, 100%, badge ✅; copy lẻ 4.603 ký tự, copy lô 6.628 ký tự, đủ luật.
- **Kiểm:** engine **359/0**; API **684/0** (sau bàn giao); `kiem_prompt_anh` SACH.
- **Đã push `c5dfdf8`:** CI **Kiểm thử** xanh (run `51036601449`); Pages xanh (run `51036601346`).
- **Live GitHub Pages:** HTTP 200; 35 khối mỗi luật hoa khôi; ảnh thật 1086×1448 từ placeholder -> Đạt -> ảnh hiện, placeholder ẩn.

## Ghi chú phiên 2026-12-22 — sửa khung xem trước KLO kẹt placeholder (OpenHands)
- **Lỗi:** badge ✅ + `Kiểm tra` Đạt nhưng khung giữa vẫn “Chưa có ảnh chân dung”; `<img>` bị `onerror` ẩn từ trước, nhánh kiểm tra Đạt không gắn lại `src`.
- **Sửa:** `kloUrlMoi()` phá cache; `kloHienAnh()` ẩn placeholder + hiện `<img>` + gắn lại `src`; `kloHienVideo()` dựng lại `<video>` + xoá placeholder; `kloKiemTra()` gọi lại hàm hiện media khi Đạt. Áp dụng chung 28 slot ảnh + 28 slot video.
- **Playwright:** ảnh NPC 1080×1440 từ trạng thái `<img hidden>` + placeholder -> `Kiểm tra` Đạt -> ảnh hiện, placeholder ẩn, `src` có `?t=`; video 270×480 từ placeholder -> Đạt -> video hiện, placeholder xoá; upload lại 2 PUT đúng path, thanh 100%, badge ✅.
- **Quét 56 slot:** 28/28 ảnh hiện `<img>` + placeholder ẩn; 28/28 video có `<video>` + placeholder bị xoá.
- **Kiểm:** engine 359/0; API 680/0 (sau bàn giao); `kiem_prompt_anh` SACH.
- **Đã push `6703b77`:** CI **Kiểm thử** xanh (run `51024552905`); Pages xanh (run `51024552907`).
- **Live GitHub Pages:** ảnh thật `klo_npc_lieu_nhu_yen.jpg` (1086×1448) bị ẩn + placeholder hiện → `Kiểm tra` Đạt → ảnh hiện, placeholder ẩn, `src` có `?t=...`.

## Ghi chú phiên 2026-12-22 — úp KLO + lô 3 ảnh + tuổi 18–20 (OpenHands)
- **Úp KLO:** 56 nút dùng token GitHub chung, nén ảnh/video tại trình duyệt, PUT Contents API vào `docs/assets/klo/`; thêm thanh tiến trình từng nút; bỏ khung lặp, chỉ còn 1 khung ảnh + 1 khung video mỗi thẻ. Playwright xác nhận 1 PUT đúng path, 100%, badge ✅, `Kiểm tra` Đạt; video mock 1 PUT đúng path.
- **Lô 3 ảnh:** `docs/xuong` 36 lô / 106 ảnh; `docs/xuong-video` 1 lô 3 nền + 9 lô chân dung (8×3 + 1). Header dùng chung 1 lần; lô cuối ghi đúng 1–2 ảnh; giữ nút copy lẻ.
- **Tuổi:** 25/25 `KLO_NPC` có `"tuoi": "18–20"`; `ADULT_RULE` đổi từ 25+ sang 18–20, vẫn mô tả người trưởng thành rõ ràng; hiển thị trong game + Xưởng video.
- **Kiểm:** engine **359/0**; API **680/0** (sau bàn giao); `kiem_prompt_anh` SACH; `kiem_hai_nhanh` 0; `kiem_noi_tiep` 0; `kiem_tuyet_doi` 0 CAO; `kiem_van_phong` còn 1 lỗi cũ `c1_p03d`; `dong_bo_du_lieu --check` khớp.
- **Đã push `f2adfee`:** CI **Kiểm thử** xanh (run `51013488305`); Pages xanh (run `51013488297`).

## Ghi chú phiên 2026-12-21 — sửa úp ảnh/video KLO (OpenHands)
- **Nguyên nhân:** trang `docs/xuong-video/` vẫn gọi `POST /klo-upload` của `tools_server`; trên GitHub Pages không có server nên báo *"Chưa bật tools_server"*, còn `Kiểm tra` dò file Pages chưa có nên báo *"Không tìm thấy file hoặc ảnh hỏng"*. Khung đen lặp là do `.klo-preview` nằm dưới khung ảnh chính.
- **Cách sửa:** dùng đúng cơ chế Xưởng ảnh — ô **🔑 Kết nối GitHub** + `XG.api()` GitHub Contents API, PUT vào `docs/assets/klo/<slot>` trên nhánh `main`. Ảnh nén JPEG tại trình duyệt (≤1920 cạnh dài, nền trắng); video giữ `.mp4/.webm`, chặn file >80 MB.
- **Giao diện:** bỏ `.klo-preview`; sau khi úp, ảnh/video hiện ngay trong khung của thẻ, badge đổi **✅ Đã có**, `Kiểm tra` tự chạy lại và báo **Đạt**. `kloDoFile()` dò file đã có trên GitHub khi mở trang nên file vừa úp vẫn hiện dù HTML chưa dựng lại.
- **Kiểm:** engine **358/0**; API **672/0**; `kiem_prompt_anh` SACH; `kiem_hai_nhanh` 0; `kiem_noi_tiep` 0; `kiem_tuyet_doi` 0 CAO; `kiem_van_phong` còn 1 lỗi cũ `c1_p03d`. Playwright: ảnh 1080×1920 -> 1 PUT đúng path, badge ✅, kiểm tra Đạt, `previewCount=0`; video mock -> 1 PUT đúng path; thiếu token báo đúng; token thật kết nối repo.
- **Đã push `2496a39`:** CI **Kiểm thử** xanh (run `50933412057`); Pages xanh (run `50933412037`); live `xuong-video/` 200, 234.020 byte, 1 ô token, 0 `.klo-preview`.

## Ghi chú chốt canon (không tự ý đổi)
- **Đã bỏ hoàn toàn Hệ Thống** khỏi cốt truyện (chốt 2026-12-19).
- **6 link GitHub cấm xoá:** `docs/xuong-am/`, `docs/xuong/`, `docs/xuong-video/`, `docs/game/`, `docs/so-do/`, `docs/game/cac-he-thong-trong-tu-tien-gioi.md`.
- **Âm thanh Ch.1–2 đã khóa (`40fe5f3`):** Không sửa đè 52 file `.mp3` cảnh Ch.1–2 trong `docs/game/play.html`.
- **Phong cách ảnh (2026-12-21):** Toàn bộ Xưởng ảnh dùng `STYLE_MOI` — tranh 2D đông phương giàu chi tiết, không còn thủy mặc giấy dó nhạt.

## Ghi chú phiên 2026-12-19 (OpenHands)
- File `chuong1.json` Gemini bàn giao **thiếu khối `ket`** (lời kết chương + `chuong_sau`). Engine có phương án dự phòng nên không sập, nhưng màn kết Chương 1 sẽ mất lời kết riêng và mục kiểm "chương đủ" bỏ qua Chương 1. OpenHands đã **giữ lại khối `ket` từ bản cũ** (nội dung khối này không chứa Hệ Thống). Toàn bộ 45 đoạn vẫn là bản viết lại của Gemini.
- Đã sửa `c3_p01`: `lưng.Bước` → `lưng. Bước`, `chờ ngươi bước tiếp` → `chờ ta bước tiếp`; quét lại Ch.3 chỉ còn nghi vấn `c3_b03` (đã tách thành việc `C3-02` cho Gemini).
- Đã sửa chú thích Tuyết Cơ ở `docs/game/ai.js` dòng 223–225 và docstring tương ứng trong `game/ai.py` theo hồ sơ 2026-12-06.
- `tools/ban-giao/dong_bo_du_lieu.py` trước đây **không chép `chuong3.json`**; đã thêm vào danh sách `CAP` để Chương 3 không bị lệch bản web.
- Kiểm: `node game/_test_engine.js` 335/335; `game/_test_api.py` 622 đạt, 2 hỏng là lỗi có sẵn (25 cảnh `bc_c3_*` chưa có thẻ Xưởng ảnh).
- **Đã commit & push `65c5570` lên `main`** — `[GITHUB-MAIN · ĐÃ PUSH 65c5570]`.

## Chốt còn hiệu lực từ kế hoạch đã lưu trữ
> Bản đầy đủ nằm trong `tai-lieu/luu-tru/`. Mục này giữ phần còn dùng để khỏi phải mở file cũ.

### Chương 2 — 4 luật cứng (từ `CO-2-CHUONG2.md`)
1. **Hàn Lập không bao giờ bị giết.** Thắng = đánh bại; hắn luôn có đường chạy.
2. **Hai nhánh không giao nhau.** Nhánh D (tán tu) và P (môn phái): không cảnh chung, không thoại chung, không cùng rời cốc.
3. **Đoạn nhánh này không trùng nhánh kia quá 0,80** (`tools/cot-truyen/kiem_hai_nhanh.py`).
4. **Mỗi đoạn qua 24 tiêu chí**, nhất là #22 (không kết bằng câu tóm tắt trừu tượng) và #23 (lựa chọn phải đủ thông tin).

### Chương 2 — 2 lối kết (chốt 2026-11-17)
- Trục duy nhất: **thắng/thua** trước Hàn Lập khi giành Thăng Tiên Lệnh; **cả hai ngả đều tử địch** (`thang_tu_dich`, `thua_tu_dich`). Không còn ngả hảo hữu.
- Thắng: hắn chạy, cướp mất thứ của ngươi, nhớ mặt. Thua: hắn lấy hết, coi ngươi là chướng ngại.
- Cờ gieo từ trước: `da_lay_lenh` (cuối chương) và `da_cuu_him` (`c2_d13`, chỉ đổi lời thoại ở kết).
- Sổ tay Mạc Đại Phu: công pháp bị xé mất nửa sau; **17 cái tên, 14 đã gạch, 3 còn trắng**; Mạc Đại Phu là một trong 14 người đã gạch.

### Quyết định kế hoạch còn dùng (từ `KE-HOACH-CHI-TIET.md`)
- **"Đoạn"** = giai đoạn nhỏ trong chương, không phải nút bấm; vẫn giữ **gõ tự do + bấm lựa chọn**.
- Bảng chỉ số: **10 chỉ số cơ bản + tấn công phép 9 hệ + kháng phép 9 hệ**.
- **Không ép số đoạn mỗi chương** (bỏ chỉ tiêu 18 đoạn từ 2026-11-14).
- Thư viện ảnh: thuộc tính nhân vật/vật phải **chi tiết** (chủng loại, vóc dáng, màu da, thần thái…).
- Nghề phụ + kinh tế: **giai đoạn sau**.
- Tên công cụ: **`PIC-IN-GAME`** (thay `INKFRAME`).
- `KE-HOACH-JS-PAGES.md`: **đã hoàn thành** — game chạy JS trên GitHub Pages; giữ để tra lịch sử.

## Ghi chú phiên 2026-12-19 — đợt 2 (OpenHands)
- **REPO-02:** đã chia `tools/` thành 3 ngăn con đúng `BAN-DO-DU-AN.md`: `xuong/` 12 script, `cot-truyen/` 17 script, `ban-giao/` 6 script. Giữ nguyên `tools/chuong2/` và `tools/luu-tru/chuong2-cu/`.
- Đã sửa cách tính gốc repo trong mọi script bị chuyển (thêm một cấp `..`), sửa `sys.path` cho import chéo, và thay 3 chỗ `from tools.xxx import` trong `game/_test_api.py` bằng bộ nạp theo đường dẫn (vì `ban-giao`, `cot-truyen` có dấu gạch nối, không import kiểu package được).
- Cập nhật đường dẫn trong `AGENTS.md`, `README.md`, `.githooks/post-commit`, 7 tệp `.github/workflows/*.yml`, `tools_server.py`, `xuong_tu_dong.py`, `game/_test_api.py` và các tài liệu đang dùng.
- **LORE-02:** `SPEC.md` và `AGENTS.md` không còn chỗ nào nhắc Hệ Thống / bàn tay vàng (chỉ còn dòng ghi chốt 2026-12-19). `docs/game/play.html`: nút và tiêu đề "Hệ Thống" đổi thành "Nhân vật". `game/tinh_cach.json` có thêm hồ sơ `nvc`; test đổi kỳ vọng thành 3 hồ sơ.
- **Lưu ý khi chạy lại `tao_tai_lieu_giong_npc.py`:** Chương 1 viết lại không còn `bien_the` theo 6 mức hảo cảm, nên script chỉ sinh được phần đầu (787 ký tự). Đã **giữ nguyên bản cũ** `tai-lieu/TAI_LIEU_GIONG_NPC_6_MUC.md` và chỉ sửa dòng đường dẫn công cụ.
- **Lỗi có sẵn, không do đợt này:** `kiem_cum_chuong2.py` báo `Hồng Trần` thiếu hồ sơ (cum cũ còn nhắc kiếm linh); `tao_chuong2.py --kiem` báo Ch.2 LỆCH; `sua_gia_dinh.py` assert `c2_p04_0` (dữ liệu Ch.2 đã đổi); máy này thiếu `Pillow`, `numpy`, `scipy`, `imageio_ffmpeg` nên 3 script xưởng ảnh/video không chạy được.
- **Kiểm:** `node game/_test_engine.js` 335/335; `dong_bo_du_lieu.py --check` khớp; `kiem_ban_giao.py` xanh.
- **Đã commit & push `44466e5` lên `main`** — `[GITHUB-MAIN · ĐÃ PUSH 44466e5]`.

## Ghi chú phiên 2026-12-19 — đợt 3 (OpenHands)
- Tạo `tai-lieu/HOP-THU-AI.md`: hộp thư duy nhất, chỉ giữ việc đang chờ; xong thì xoá mục. Hiện có 2 mục: CI đỏ ở `3603d91` và chờ Gemini gửi nguyên văn 3 đoạn Ch.2. Đã soạn tệp tạm để sếp copy gửi Gemini; tệp đã xoá sau khi dùng xong (game không đọc tệp này).
- Thêm **luật 0** vào đầu mục *QUY TẮC BÀN GIAO GEMINI ↔ OPENHANDS* trong `AGENTS.md`: bắt buộc đọc hộp thư trước khi làm việc.
- **CI `3603d91`:** workflow **Kiểm thử** đỏ vì 3 bài ảnh có sẵn — `ảnh nhỏ khớp ảnh gốc (--kiem-tra)` (mong đợi 1, nhận 0), `mọi ảnh truyện dùng đều có cảnh trong Xưởng ảnh` và `ảnh truyện khai mà chưa vẽ đều có cảnh chờ trong Xưởng` (thiếu 25 cảnh `bc_c3_*`). Các run `afca483`, `65c5570`, `f3ba8cb` cũng đỏ đúng 3 bài → không phải hồi quy của đợt này.
- **Chưa sửa 3 đoạn Ch.2:** không tìm thấy bản Gemini biên tập trong tin nhắn, tệp đính kèm, zip bàn giao hay nhánh nào của repo. Giữ nguyên `c2_p02a`, `c2_p11`, `c2_p12` và `c3_b03`; chờ sếp gửi nguyên văn.
- **Đã commit & push `09c8557`** — `[GITHUB-MAIN · ĐÃ PUSH e06a9db]`.

## Ghi chú phiên 2026-12-19 — đợt 4 (OpenHands, theo hộp thư AI)
- **Hộp thư AI:** đã xử lý cả 2 mục Gemini bàn giao; hộp thư hiện không còn việc chờ.
- **Sửa 3 đoạn Ch.2:** `c2_p02a`, `c2_p11`, `c2_p12` được biên tập lại, giữ nguyên sự việc và lời thoại, bỏ hết gạch ngang dài (42/13/9 → 0), độ dài 8.092 / 3.662 / 2.443 ký tự. Đã đồng bộ sang `docs/game/du-lieu/chuong2.json`.
- **25 cảnh Ch.3:** thêm `tools/xuong/xuong_chuong3.py` (25 cảnh, 8 nhóm, prompt vẽ lại), nạp vào `tools_server.py`, thêm mục **Chương 3 · Hoàng Phong Sơn** trong Xưởng ảnh; rebuild `docs/xuong/index.html`.
- **CI:** 2 bài "cảnh trong Xưởng" đã xanh. Bài `ảnh nhỏ khớp ảnh gốc` bỏ qua khi máy không có ảnh gốc trong `docs/assets/scene` (CI không tải media từ kho HF).
- **Kiểm:** engine 335/335; API 624/0; `dong_bo_du_lieu.py --check` khớp; `kiem_ban_giao.py` xanh.
- **Còn lại:** 25 ảnh `bc_c3_*` đã có prompt nhưng chưa vẽ; workflow `xuong-anh.yml` sẽ tạo lại ảnh nhỏ khi ảnh được xử lý.
- **Đã push `e06a9db`** — workflow **Kiểm thử** xanh (run `50473975882`).

## Ghi chú phiên 2026-12-20 (OpenHands)
- **Ch.3:** áp dụng 19 cảnh tách nhánh; 9 nút cha `c3_a01a`, `c3_a01b`, `c3_a02`, `c3_a03`, `c3_a04`, `c3_a05`, `c3_b01`, `c3_b04`, `c3_b06` đổi `den` sang cảnh riêng; 0 trùng đích; 44/44 đoạn reachable.
- **Bộ tiêu chí:** đổi tên thành `tai-lieu/BO-TIEU-CHI-VIET-COT-TRUYEN.md` (30 tiêu chí, thêm Nhóm D #25–#30); giữ `tai-lieu/20-TIEU-CHI.md` làm stub chuyển hướng.
- **Kiểm:** `kiem_hai_nhanh` 0 lỗi; `kiem_noi_tiep` 0; `kiem_tuyet_doi` 0 câu Ch.3 (còn 1 CAO cũ `c2_p14a`); `kiem_van_phong` 0 chỗ Ch.3 (còn 1 cũ `c1_p03d`); engine 335/335; API 624/0.
- **Đường dẫn web:** repo dùng `docs/game/du-lieu/chuong3.json` (không có `docs/game/chapters/`); md5 hai nguồn khớp.
- **Đã push `7557ca6`** — workflow **Kiểm thử** xanh (run `50604373457`).
- **Đã push `42e14bf`** — workflow **Kiểm thử** xanh (run `50606060818`).
- **Đã push `e61c72f`** — workflow **Kiểm thử** xanh (run `50612837050`).
- **Đã push `6970972`** — workflow **Kiểm thử** xanh (run `50618143123`).
- **Đã push `5324186`** — workflow **Kiểm thử** xanh (run `50624731928`).
- **Đã push `6adc531`** — workflow **Kiểm thử** xanh (run `50633444642`).
- **Đã push `532a4dc`** — workflow **Kiểm thử** xanh (run `50651232397`).
- **Đã push `4198aa4`** — workflow **Kiểm thử** xanh (run `50756874403`).
