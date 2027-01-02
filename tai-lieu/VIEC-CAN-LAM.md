# Việc cần làm — Hồng Đức Tu Tiên Lộ

> **Sổ việc sống.** Cập nhật mỗi khi có việc mới hoặc xong việc.
> Quy ước: `[ ]` chưa làm · `[~]` đang làm · `[x]` xong.
> Cập nhật lần cuối: **2027-01-02** (Lưu Ảnh Thạch: nút úp video hợp iOS + 2 tab)

## ✅ XONG 2027-01-02 — Lưu Ảnh Thạch: nút úp video mở Thư viện trên iPhone + 2 tab chuyển nhanh
- [x] **Gốc lỗi:** `.taq-xtd-up input{display:none}` ⇒ iOS Safari không chuyển cú chạm từ `<label>` sang input (Chromium vẫn mở nên chỉ iPhone mới thấy).
- [x] **Sửa:** input ẩn **visually-hidden** (1×1, opacity 0, vẫn render) + `<label for>`/`id` duy nhất (`_id_taq`) + `accept="video/*,video/mp4,video/quicktime,video/webm,.mp4,.mov,.webm"` + nút `min-height:36px` chữ `🎬 Úp video (.mp4 / .mov / .webm)`; áp cùng chuẩn cho nút `📜 Úp tranh`.
- [x] **2 tab** `🎬 Lưu Ảnh Thạch (X)` | `📜 Xuân Thu Đồ (Y)` cao 36 px ở đầu **cả hai** khung; `taqTabChuyen()` đổi khung giữ đúng tiểu nhị, `taqTabCapNhat()` cập nhật số đếm.
- [x] **Test:** Engine 360/0 · API 798/0 (+3 bài) · Playwright `kiem_taq_lat` 390×844 + 1280×800 (filechooser `video/*`, input không disabled/không display:none, 2 tab ≥36 px) + `kiem_taq_xtd`/`kiem_xuong_git_api`/`kiem_xuong_tien_trinh`/`kiem_taq_giao_dien`/`kiem_taq_goimon` xanh, 0 pageerror.
- [x] **Ảnh kiểm chứng:** `tai-lieu/kiem-chung-lat-up/` (2 cỡ màn, 2 trạng thái tab). Báo cáo: `tai-lieu/HOP-THU-AI.md`; push `main` kèm `[skip tach-nen]`.

## ✅ XONG 2027-01-01 — Tách nền Tiểu nhị: bỏ ép `900×1200`, giữ độ phân giải gốc
- [x] **Bỏ thu nhỏ cứng:** `can_ti_le_3_4()` thôi gọi `chuan_bo_cuc(img, 900, 1200)`; thêm `khung_dich(img)` tính khung 3:4 **to bằng đúng nhân vật gốc** (alpha bbox + lề 5 %/1,5 %/3 %), **sàn `900×1200`** (ảnh gốc nhỏ không upscale giả), **trần `1600×2133`**, LANCZOS.
- [x] **Tái tạo từ ảnh gốc:** `workflow_dispatch tach-nen-taq` (`reprocess_all: true`, `model: birefnet-general`) ⇒ run `53169437497`, 77 ảnh, bot commit `4f06855`; tự chạy `taq_anh_meta.py` (74 khoá `meta`, mảng 8 món giữ nguyên).
- [x] **Ghi chú Xưởng:** “căn 3:4 giữ độ phân giải gốc (tối đa 1600×2133)”; dòng tỷ lệ `1080×1440 / 1350×1800`; dựng lại `docs/xuong-video/index.html`.
- [x] **Test:** Engine **360/0**, API **795/0** (+3 bài `khung_dich`), `tools/xuong/kiem_tach_nen_taq.py` OK, Playwright `kiem_taq_giao_dien` + `kiem_taq_goimon` 390×844 + 1280×800 xanh 0 pageerror. CI phải cài thêm `numpy` (`kiem-thu.yml`).
- [x] **Đo thật:** `05_03` `900×1200 → 1600×2133` (3,16× điểm ảnh), `04_20` → `1538×2051`, `01_13`/`08` vẫn `900×1200` (gốc nhỏ); cả bộ 52,0 → 76,5 MB. Ảnh so nét: `tai-lieu/kiem-chung-tach-nen/`.
- [x] **Báo cáo:** `tai-lieu/HOP-THU-AI.md` (mục đầu) · push `ffb0c2b` + `8ebcc23` + bot `4f06855`; CI `53169654264`, Pages `53174093621`, Tách nền `53169437497`.

## ✅ XONG 2027-01-01 — Xưởng video: manifest từ GitHub API + xoá hàng loạt 1 commit
- [x] **Đọc manifest trực tiếp `main`:** `taqDocJsonGithub()` + `taqDocManifest()` dùng Contents API (`Accept: application/vnd.github.raw+json`, `?ref=main`, `cache:'no-store'`); áp cho album Tiểu nhị, Xuân Thu Đồ, Lưu Ảnh Thạch; chỉ lùi về Pages/raw khi không có token hoặc API lỗi. `XG.api()` thêm `opt.accept` + `opt.raw`.
- [x] **Gộp 1 commit:** `xgGitXoaNhieu()` = `git/ref` → `git/commits/{sha}` → `git/blobs` → `git/trees` (`base_tree` + `sha:null`) → `git/commits` (`[skip tach-nen]`) → `PATCH git/refs/heads/main`; 409/422 thử lại 1 lần; lỗi khác lùi về xoá tuần tự.
- [x] **Áp dụng:** xoá hàng loạt Xuân Thu Đồ + xoá hàng loạt album Tiểu nhị (PNG + gốc inbox + manifest trong cùng cây). Đếm số đã xoá bằng 1 lần đọc thư mục.
- [x] **Ghi chú sau khi xoá:** “Đã xoá trên GitHub — nếu mở game hãy chờ Pages cập nhật ~30–90 giây.”
- [x] **Test:** Engine **360/0**, API **792/0** (+6 bài), Playwright mới `tools/kiem_xuong_git_api_playwright.py` (2 cỡ màn: manifest API thắng cache Pages, 6 tranh = 1 commit, 422 thử lại, 403 fallback) + `kiem_taq_xtd` / `kiem_taq_goimon` / `kiem_taq_lat` / `kiem_xuong_tien_trinh` / `kiem_taq_giao_dien` xanh, **0 pageerror**. Lệnh: `python3 tools/kiem_xuong_git_api_playwright.py`.
- [x] Ảnh kiểm chứng: `tai-lieu/kiem-chung-git-api/xuong-xoa-6-tranh-1-commit-{390x844,1280x800}.png`.
- [ ] Sếp thử xoá 1 loạt tranh trong 📜 để thấy chỉ **1 commit** (Runs chỉ 1 lượt) và tải lại Xưởng là thấy đúng số tranh trên `main` ngay.
- [x] Push `main` `c022858` — CI Kiểm thử **53163689296** + Pages **53163689256** success.

## ✅ XONG 2027-01-01 — Vá `❌ Bot lỗi (skipped)` khi úp ảnh album `.jpeg`
- [x] **Nguyên nhân gốc:** run của commit úp ảnh `274940e` là **53156449521 = success** (bot tách xong `05_03.jpeg -> klo_npc_taq_mon_05_03.png` 900×1200 lúc 15:10:26); nhưng 41 giây trước có commit *"xoá gốc inbox … `[skip tach-nen]`"* ⇒ job `tach-nen` bị `if` bỏ ⇒ run **`skipped`**. `XGProg` cũ lọc run **chỉ theo thời gian**, không lọc `head_sha`, bỏ mỗi `cancelled` ⇒ lần check đầu tiên vớ phải run `skipped` kia ⇒ báo đỏ oan.
- [x] **`docs/assets/xuong-gui.js`:** `theoDoiWorkflow(opt)` nhận `opt.sha` (chỉ bám run đúng commit vừa up), bỏ qua `skipped` + `cancelled`, chỉ có run skipped thì chờ rồi báo **⚪ Bot bỏ qua commit này — không có gì để xử lý (không phải lỗi)** (`opt.choSkip`, mặc định 45 s); `checkPages` cũng bỏ `skipped`.
- [x] **`tools/xuong/build_xuong_video.py` + sinh lại `docs/xuong-video/index.html`:** `kloPutGitHub` trả JSON của PUT, thêm `taqShaCommit()`; `taqAlbumUp` truyền `sha:shaCuoi`, `kloUpMot` truyền `sha:shaMoi`.
- [x] **`.github/workflows/tach-nen-taq.yml`:** `paths` ghi rõ `.png .jpg .jpeg .webp` cạnh `xuong-inbox/taq-mon/**`.
- [x] **Trả lại ảnh sếp:** phục hồi `klo_npc_taq_mon_05_03.png` + `meta` từ commit bot `7974ddf` (không chạy lại `rembg`); `goi_ngo_sen` = 3 ảnh.
- [x] **Test:** Engine **360/0**, API **786/0** (+6 bài), Playwright `kiem_xuong_tien_trinh_playwright.py` (3 Xưởng × 2 cỡ màn, thêm 3 cảnh skipped) + `kiem_taq_goimon` / `kiem_taq_xtd` / `kiem_taq_lat` / `kiem_taq_giao_dien` xanh, 0 pageerror. Lệnh: `python3 tools/kiem_xuong_tien_trinh_playwright.py`.
- [x] Ảnh kiểm chứng: `tai-lieu/kiem-chung-bot-skip/bot-{chay,skip}-{390x844,1280x800}.png`.
- [ ] Sếp úp lại ảnh mới vào album để thấy thanh bot chạy đúng (xanh tới "Đã tách nền & lên game!") — không còn báo `skipped` oan.
- [x] Push `main` `9de6cb3` — CI Kiểm thử **53161063652** + Pages **53161063547** success.

## ✅ XONG 2027-01-01 — Gỡ hẳn xoá watermark + làm nét
- [x] **UI:** bỏ ô `🧽 Xoá watermark` / `✨ Làm nét` / `dải đáy … %`, 2 nút `✨` `🧽` trên từng tranh, cả hộp `#taqWmModal` (nút góc, 🎯 Dò theo chữ, 🔎 Xem gần, Trước/Sau, Hoàn tác, thanh %) + 50 dòng CSS.
- [x] **JS:** xoá 1263 dòng (`TAQ_XL_*`, `taqXl*`, `TAQ_WM*`, `taqWm*`, `taqXtdXuLyLai`), bỏ `taqXlNoi/taqXlDoc` ở khởi tạo và `taqXlLamNetBlob` trong đường up album.
- [x] **Up tranh Xuân Thu Đồ = nguyên byte:** `taqXtdUp` gửi thẳng `File`, giữ đuôi gốc (`xtd_05_03.jpg`), không canvas/không phóng/không sửa điểm ảnh.
- [x] **Xoá script riêng:** `tools/xuong/lam_net_anh_klo.py`, `tools/kiem_xuong_xu_ly_anh_playwright.py`, `tools/chup_xu_ly_anh_playwright.py`, sổ `docs/assets/klo/lam-net-anh-klo.json`. Giữ `do_net_anh.py` (chỉ đo mực).
- [x] **Test:** Engine **360/0**, API **780/0** (2 bài mới), Playwright 2 cỡ màn xanh 0 pageerror, mọi dấu vết UI đếm = 0; 5 bộ cũ vẫn xanh. Lệnh: `python3 tools/kiem_taq_xtd_playwright.py`.
- [x] Kiểm trang LIVE (Pages) 2 cỡ màn: mọi dấu vết = 0, dòng tỷ lệ còn, 32 ảnh thật, 0 pageerror; ảnh `live-xuong-xtd-khong-con-wm-*.png`.
- [x] Ảnh kiểm chứng: `tai-lieu/kiem-chung-go-wm/` (2 ảnh).
- [ ] Sếp thử úp 1 tranh vào 📜 của 1 món đặc biệt để thấy ảnh lên **đúng nguyên bản** (không bị xử lý gì).

## ✅ XONG 2027-01-01 — Ghi chú tỷ lệ trong Xưởng + Xuân Thu Đồ & Lưu Ảnh Thạch cuộn DỌC
- [x] **Ghi chú tỷ lệ (Xưởng video, cả `docs/xuong-video/index.html` lẫn `tools/xuong/build_xuong_video.py`):** khung 📜 Xuân Thu Đồ có `📐 Tỷ lệ đẹp: 2:3 (1024×1536) hoặc 3:4 (900×1200 / 1080×1440) · giữ nguyên ảnh gốc`; khung 🎬 Lưu Ảnh Thạch có `📐 Tỷ lệ đẹp: 9:16 (720×1280 / 1080×1920) hoặc 2:3 · .mp4 H.264 < 25 MB/clip (nặng hơn dán URL)` — **ngay trên nút úp**, CSS `.taq-ty-le` `display:block` nên chữ chảy 1 dòng.
- [x] **Xuân Thu Đồ cuộn dọc:** `.taq-xtd-feed` `flex-direction:column; overflow-y:auto; overflow-x:hidden; scroll-snap-type:y mandatory`; mỗi khung `flex:0 0 100%; height:100%; scroll-snap-align:center; scroll-snap-stop:always`; nút **`▲`/`▼`** cạnh phải (`bottom: safe+104 / safe+56`), bộ đếm `1/N` theo `Math.round(scrollTop / clientHeight)` (cả khi lướt tay), phím `↑ ↓`.
- [x] **Lưu Ảnh Thạch cuộn dọc:** `#taqLatFeed` gồm N khung `.taq-lat-slide`, mỗi khung 1 `<video controls playsinline preload="metadata">`; sang clip khác **tự pause** clip cũ (`taqLatDungClipKhac`); nút `▲ ▼` nằm **trên** thanh điều khiển video; đóng `×` → pause + gỡ `src` + `innerHTML=''`, bật lại nhạc nền quán, về đúng `#taqCfmBox` + đúng Tiểu nhị.
- [x] **Test:** Engine **360/0**, API **777/0**, Playwright `kiem_taq_xtd_playwright.py` + `kiem_taq_lat_playwright.py` (390×844 + 1280×800) xanh, 5 bộ cũ vẫn xanh, **0 pageerror**. Lệnh kiểm: `python3 tools/kiem_taq_xtd_playwright.py && python3 tools/kiem_taq_lat_playwright.py`.
- [x] Ảnh kiểm chứng: `tai-lieu/kiem-chung-lat/` → `game-xtd-cuon-doc-{1,3}-*`, `game-lat-modal-*`, `xuong-ty-le-{anh,video}-*`.
- [ ] Sếp úp tranh theo tỷ lệ **2:3 / 3:4** và clip **9:16 / 2:3** cho đẹp (Xưởng đã ghi sẵn tỷ lệ ngay trên nút úp).
- [x] Push `main` `d179471` — CI Kiểm thử **53106617602** (Engine 360/0, API 778/0) + Pages **53106617674** success; LIVE: Xuân Thu Đồ 32 khung cuộn dọc, tràn ngang 0 px, nút ▲▼, 0 pageerror.

## ✅ XONG 2027-01-01 — Xoá 404 hết "hồi sinh" mục cũ + thêm Lưu Ảnh Thạch (album video, 20 LT)
- [x] **404 êm:** `xgXoaFileGitHub()` — `GET`/`DELETE` 404 ⇒ coi là *file đã không còn*, **vẫn gỡ khỏi manifest**, tổng kết `Đã đồng bộ / gỡ N mục không còn trên GitHub.`; áp cho Xuân Thu Đồ, album Tiểu nhị, Lưu Ảnh Thạch (lẻ + hàng loạt).
- [x] **Manifest Xuân Thu Đồ sạch:** bỏ **22 entry** `xtd_05_03_01..22.jpeg` (file không còn trên đĩa), giữ 88 file tranh thật; thêm nút **🧹 Dọn mục thiếu** (rà theo thư mục GitHub thật, ghi 1 lần, danh sách lạ thì dừng).
- [x] **Cứu 24 tranh sếp đã úp:** `xtd_05_03_24..47.png` có trên GitHub nhưng manifest để `[]` ⇒ thêm lại 24 tên (nay `mon_05_03` = 24 tranh, tổng 112; manifest ↔ đĩa khớp 100 %).
- [x] **CSS XGProg:** `.xg-progress-file{flex-wrap:wrap}` + `.ten{min-width:9ch}` + `.trang{white-space:normal;overflow-wrap:anywhere;text-align:right}` ⇒ tên file không còn bị bóp 1 chữ/dòng; câu 404 không còn báo nhầm token.
- [x] **Lưu Ảnh Thạch (game):** `docs/assets/klo/taq-luu-anh-thach.json` + `docs/assets/klo/luu-anh-thach/`; nút 🎬 chỉ ở 4 món đặc biệt: `0` clip → `(chưa có)` disabled · chưa mở → `-20 LT` · đã mở → `(Đã mở · 0 LT)` · thiếu tiền → báo rõ, không mở, không trừ; modal video `1/N` + `‹ ›` + `×`, tắt nhạc nền khi xem.
- [x] **Lưu Ảnh Thạch (Xưởng):** nút **🎬 N** trên từng ảnh Tiểu nhị (4 món đặc biệt), khung riêng: úp nhiều video nguyên byte (`lat_<base>_<NN>`, cảnh báo > 25 MB, chặn > 100 MB), dán URL `.mp4/.webm`, lưới + tick + `✕` + xoá hàng loạt, manifest ghi 1 lần, cảnh báo khi xoá Tiểu nhị có album.
- [x] **Test:** Engine **360/0**, API **773/0**, Playwright mới `tools/kiem_taq_lat_playwright.py` (2 cỡ màn) + 5 bộ cũ xanh, **0 pageerror**. Lệnh kiểm: `python3 tools/kiem_taq_lat_playwright.py`.
- [x] Ảnh kiểm chứng: `tai-lieu/kiem-chung-lat/` (10 ảnh, 2 cỡ màn).
- [ ] Sếp úp clip thật vào **🎬 N** của 4 món đặc biệt (Xưởng video) để bán Lưu Ảnh Thạch trong game.
- [x] Push `main` `647439b` — CI Kiểm thử **53103467897** (Engine 360/0, API 774/0) + Pages **53103467924** success; LIVE đã có nút 🎬 và **24 tranh** `mon_05_03` hiện lại, 0 pageerror.


## ✅ XONG 2026-12-29 — Thanh Âm quán: 3 điểm giao diện sếp gửi lại (đã đo + vá nốt chỗ cắt ngang)
- [x] **Việc 1 — loa 🔊 + mắt 👁** ở góc **trên-phải** (`top: safe-area + 106px; right: 10px`), `34×34`, `opacity 0,85`; đo 390×844 → `(304,106)–(380,140)`, 1280×800 → `(794,106)–(870,140)`; **không giao** với menu Gọi món, hàng tab, ảnh Tiểu nhị. Ẩn UI vẫn về đáy, loa `🔊→🔇→🔊`.
- [x] **Việc 2 — ảnh Tiểu nhị cạnh menu**: khung `.taq-npc-wrap` cao `min(50vh, 430px)`, ảnh `max-height:100%; width:auto; object-fit:contain; object-position:bottom center`, đáy chìm sau thanh thoại, giữ 2 lớp feather. 3 ảnh `tra_sen` đo được **311,1 · 295,2 · 322,9 px** @390 (lệch **1,09 lần**) và **372,2 · 353,2 · 386,2 px** @1280.
- [x] **Việc 2 — meta zoom**: chạy lại `tools/xuong/taq_anh_meta.py` (chỉ đọc alpha bbox `>24`, **không rembg, không sửa PNG**) → `meta` tính lại từ **73 PNG đang có** (`zoom 0,86–1,35`, `originY ∈ {0,1}`), 8 mảng album giữ nguyên 100 %; bot vừa xoá 1 ảnh nên `zoom` lệch **≤ 0,001** so bản cũ.
- [x] **Việc 3 — màn xác nhận**: `.taq-npc-stage-cfm` `top: safe-area + 44px`, `bottom: safe-area + 100px`; ảnh **642 px (76 % màn)** @390 — lớn hơn bản cũ 411 px rõ rệt, đầu không cắt, đáy chìm sau hộp.
- [x] **Vá nốt (mới):** trần khung xác nhận tính theo bề ngang nhân vật `--taq-cfm-cao = min(innerHeight − 144, 620, 96vw/(0,75·zoom·w_ratio))` → cô **bè nhất** (`04_04`) hết bị **cắt ngang ~78 px**; quét **73/73 ảnh** × 2 cỡ màn: nhân vật rộng **280–368 px ≤ 374 px (96vw)**, cao **533–837 px**, **0 lỗi**, 0 pageerror.
- [x] **Test mới** `tools/kiem_taq_giao_dien_playwright.py` xanh 2 cỡ (nút · 3 ảnh đều · ảnh xác nhận · fallback trọn chữ · ẩn/hiện UI · tắt/bật tiếng). Test cũ Gọi món + Xuân Thu Đồ vẫn xanh.
- [x] Ảnh kiểm chứng: `tai-lieu/kiem-chung-taq/` (20 ảnh, 2 cỡ màn).
- [x] Kiểm trên trang LIVE (ảnh lưu cùng đợt, Playwright, 2 cỡ màn): nút `(304,106)` 34×34 · ảnh xác nhận 576 px · 0 pageerror → `tai-lieu/kiem-chung-taq/live-*.png`.
- [x] Push `main` `fd72949` — CI Kiểm thử **52998522296** (Engine 360/0, API 763/0) + Pages **52998522339** đều success.


## ✅ XONG 2026-12-29 — Xưởng video 🧽: "bấm Xoá vùng mà ảnh không đổi" (hiện ngay bản vừa sửa + sha + lưới an toàn)
- [x] **Hiện NGAY bản vừa sửa** trong hộp 🧽 (blob từ bộ nhớ máy, không chờ GitHub Pages ~1 phút) + nhãn `👁 bản vừa sửa`; thẻ album cũng đổi theo.
- [x] **Bằng chứng đã ghi:** đọc lại `sha` sau khi PUT → `GitHub đã ghi xong (sha …)`; câu cuối nhắc Pages cần ~1 phút.
- [x] **Hết vá loang khi gõ sai chữ:** gõ chữ mà không khớp ⇒ không vá bừa (ảnh giữ nguyên + báo cách làm); ngưỡng khớp trong khung 0,18 → 0,55.
- [x] **Lưới an toàn:** khung bị đổi > 45 % điểm ảnh ⇒ trả lại nguyên trạng, báo "khung này không giống chữ".
- [x] `taqXlXoaChu` chỉ xoá **trong** khung khoanh (trước đây ăn cả phần nới 35 % → phá khung cửa); thêm quét sạch dải chữ (nội suy cột, chỉ cột có nét chữ).
- [x] Trả `xtd_05_03_11.jpeg` về bản gốc `9dcca1d` (bản đang có là kết quả xoá dở).
- [x] Push `main` `1a2b71a` — CI Kiểm thử **52791769815** + Pages **52791769804** đều success.
- [x] Test mới `tools/kiem_wm_phan_hoi_playwright.py` xanh 2 cỡ (blob ngay · nhãn · sha · 1 PUT · 23,54 % đổi trong khung · 0,29/255 ngoài khung · 0 pageerror).
- [ ] Ảnh `xtd_05_03_11.jpeg` còn watermark thứ hai `lovecutes.com` ở góc trên-phải — sếp khoanh tiếp khi cần.


## ✅ XONG 2026-12-30 — Xưởng video 🧽: gõ chữ watermark, dò theo mẫu, vá không nhoè, chuyển ảnh ‹ ›, tiến trình %
- [x] Ô **`Chữ watermark`** (`lovecutes.com`…) — nhớ ở `localStorage['taq_wm_chu']`, đổi ảnh vẫn giữ.
- [x] **`🎯 Dò theo chữ`** — tự vẽ chữ đã gõ (5 font × 5 cỡ), khớp **biên cạnh** trong 5 dải (4 góc + dải đáy); chấm lại top 10 bằng "nét chữ lệch nền nhiều hơn phần không phải chữ" → **0 khung sai trên 6 ảnh sạch** (trước lọc `xtd_05_32` bị 0,87 điểm oan).
- [x] **Xoá theo mẫu, không nhoè** — mặt nạ = đúng nét chữ mẫu (nới 1 px) → nội suy hai phía → **vá mẫu thật 3×3** → **chép hạt + nhiễu đúng biên độ**; tinh chỉnh 3 vòng sát mép. Đo: lệch so bản sạch `26,5→7,8`, độ nét **0,72–1,16 lần** bản gốc.
- [x] **`‹ ảnh trước` / `ảnh sau ›`** + đếm `1 / N` trong hộp 🧽.
- [x] **Thanh tiến trình `%`** — `đang dò chữ` → `đang vá nền` → `đang đẩy lên game` → **100 %** + `✅ Đã xoá + đã đẩy lên game`.
- [x] Test: Engine **360/0**, API **763/0**, Playwright xưởng 2 cỡ xanh (3 chốt mới), Playwright Gọi món 2 cỡ xanh.
- [x] Ảnh kiểm chứng: `tai-lieu/kiem-chung-wm/chu-*` + `tai-lieu/kiem-chung-klo/taq3-*` (2 cỡ).
- [x] Kiểm chứng lại 3 điểm Thanh Âm quán sếp gửi lại (nút trên-phải không đè Tiểu nhị · 3 ảnh cân nhau 1,06 lần · ảnh xác nhận 480,6×640,8 px không cắt đầu · fallback trọn chữ) — số đo ghi ở `HOP-THU-AI.md`.


## ✅ XONG 2026-12-29 — Xưởng video: 🧽 xoá watermark **xoá được thật** (5 lỗi đã sửa)
- [x] **Lỗi chính:** báo ✅ nhưng **ảnh lớn trong hộp 🧽 không tự nạp lại** → tưởng "không xoá được". Nay nạp lại `?v=` mới + hiện **cặp Trước/Sau** đúng vùng vừa xoá + thông báo `Đã xoá N vùng (x xoá chữ, y vá gương)`.
- [x] **Bỏ `🔍 Tìm gợi ý`** (127/128 tranh bị báo sai, khung chỉ vào cành hoa/tất/tay) → thay bằng **`🔎 Xem gần`**: 4 góc `↖ ↗ ↙ ↘`, cỡ **4×/6×/10×**, kéo trong ô phóng to cho khít chữ, tự cuộn ô vào tầm nhìn.
- [x] **Viết lại `taqXlXoaChu`**: nền = trung vị cột + hàng (bền với chính chữ) + đỉnh sáng cục bộ (nhỏ nhất 5×5) bắt được **chữ trắng trên tường trắng**; bỏ ngưỡng 45 % cứng; bỏ lõi mảng dày + cụm > 15 % khung; lấp bằng màu điểm sạch gần nhất + làm mượt trong mặt nạ → **không còn vệt chữ**, nét vẽ phía sau còn.
- [x] **Giữ đúng đuôi tệp:** `.png` → PNG, `.jpg/.jpeg/.webp` → JPEG 0.95 (hết cảnh PNG đội lốt `.jpeg`).
- [x] **Nút `↩ Hoàn tác`:** lưu bản gốc trước khi ghi, bấm là trả lại **đúng byte**.
- [x] Test `tools/kiem_xuong_xu_ly_anh_playwright.py`: thêm chốt ảnh lớn tự nạp lại · cặp Trước/Sau · Hoàn tác đúng byte · kính lúp góc trên-phải → khung đúng nửa trên-phải · chữ trắng trên nền sáng vẫn xoá sạch. Xanh 390×844 + 1280×800, 0 pageerror.
- [x] Đo trên tranh thật: `xtd_05_03_11.jpeg` (mặt nạ 48 % — bản cũ bỏ cuộc), `xtd_05_01.webp` (MissKON hồng), `xtd_05_03_22.jpeg` (chữ trắng trên nền trắng), `xtd_05_02_04.webp` (đối chứng không có chữ) — 3/3 chữ mất sạch, ảnh đối chứng không bị đụng.
- [x] Ảnh kiểm chứng: `tai-lieu/kiem-chung-wm/` (10 ảnh: hộp + kính lúp + đã khoanh + trước/sau + sau khi xoá, ở 390×844 và 1280×800).
- [x] Test: Engine **360/0**; API **763/0**; Playwright xanh 2 cỡ.
- [x] Push `main` `868ad61` (`[skip tach-nen]`) — CI `52761151984` xanh, Pages `52761152092` xanh.

## ✅ XONG 2026-12-30 — Xưởng video: 🧽 khoanh tay xoá watermark lệch chỗ (không đoán bừa)
- [x] **Bỏ tự đoán xoá** khi up/✨: ảnh thật nhiều chi tiết sáng (tất trắng, da, đèn) nên tự dò rồi xoá là ăn mất tranh. Up xong báo "watermark lệch chỗ thì bấm 🧽".
- [x] Nút `🧽` mở hộp khoanh vùng: **5 nút góc** (◤ trên-trái, ◥ trên-phải, ◣ dưới-trái, ◢ dưới-phải, ▁ dải đáy) + **🔍 Tìm gợi ý** (dò chữ/logo sáng rồi đề xuất khung) + **kéo tay** trên ảnh.
- [x] `Xoá vùng` xoá **đúng nét chữ** (lấy màu từ điểm sạch gần nhất, giữ nét vẽ phía sau); hộp quá nhiều điểm sáng thì tự chuyển sang vá gương. Ảnh giữ nguyên cỡ + PNG.
- [x] Sửa `z-index` hộp khoanh vùng lên `100000` (thẻ tiến trình `XGProg` từng che, không kéo khung được ở nửa dưới ảnh).
- [x] Test `tools/kiem_xuong_xu_ly_anh_playwright.py`: 2 cỡ 390×844 + 1280×800 — không tự xoá bừa · dải đáy 7% · giữ HD · tắt công tắc · phóng 1,5× · ✨ · nút góc + 🔍 + kéo khung + ngoài khung không đụng · 0 pageerror.
- [x] Ảnh kiểm chứng: `xuong-wm-truoc-sau.jpg` (tranh thật `xtd_05_01` — "MissKON.com" góc dưới-phải), `xuong-wm-khoanh-390.jpg`, `xuong-wm-khoanh-khit-390.jpg`, `xuong-nut-xoa-vung-390.jpg`.
- [x] Test: Engine **360/0**; API **762/1** → sau commit bàn giao **763/0**; Playwright xưởng xử lý ảnh xanh 2 cỡ.
- [x] Push `main` `69babc5` + dựng lại trang `341a48e` (`[skip tach-nen]`) — CI `52726741722` xanh, Pages `52726741770` xanh.
- [x] Ghi bài học vào `AGENTS.md` (máy không tự xoá watermark; `z-index` hộp khoanh vùng phải trên `XGProg`).
- [x] Báo cáo đầy đủ trong hộp thư AI: `tai-lieu/HOP-THU-AI.md` (số test, hash, run CI/Pages, ảnh kiểm chứng) — commit `a1d319b`, CI `52740190356`, Pages `52739831001`.

## ✅ XONG 2026-12-30 — Xưởng video: xoá watermark + làm nét ảnh (giữ HD)
- [x] Khung `📜 Xuân Thu Đồ` thêm hàng tuỳ chọn: `🧽 Xoá watermark` (bật), `✨ Làm nét` (bật), `dải đáy … %` (7) — nhớ qua `localStorage['taq_xu_ly_anh']`.
- [x] Xử lý trong trình duyệt trước khi up: vá dải watermark đáy bằng lật gương + làm mờ mép, unsharp 3×3, ra PNG; **không thu nhỏ ảnh HD**, chỉ phóng 1,5× khi cạnh dài < 1200 px.
- [x] Nút `✨` trên từng tranh đã có → xoá watermark + làm nét lại, ghi đè đúng đường dẫn, **không** ghi manifest.
- [x] Ảnh úp album Khoái Lạc Oa (tick PNG) được làm nét sau khi chuẩn hoá 3:4 — không đổi cỡ/alpha/meta.
- [x] `tools/xuong/lam_net_anh_klo.py` (+ sổ `docs/assets/klo/lam-net-anh-klo.json`): làm nét 73 PNG `klo_npc_taq_mon_*.png` tại chỗ, giữ `900×1200` + alpha; chạy lại bỏ qua 73/73; `--check` 0 hỏng; 47,0 → 51,1 MB.
- [x] Test: Engine **360/0**; API **763/0**; Playwright mới `tools/kiem_xuong_xu_ly_anh_playwright.py` + `kiem_taq_xtd_playwright.py` xanh 2 cỡ, 0 pageerror.
- [x] Ảnh kiểm chứng: `xuong-xu-ly-anh-{390,1280}.jpg`, `xuong-xoa-watermark-{truoc,sau,sau-dai-day}.jpg`, `klo-lam-net-{truoc,sau}.jpg`.
- [x] Push `main` `31a43d6` (`[skip tach-nen]`) — CI `52715172611` xanh, Pages `52715172659` xanh, Tách nền không chạy.

## ✅ XONG 2026-12-29 — Xuân Thu Đồ: album tranh gốc riêng từng Tiểu nhị (4 món đặc biệt)
- [x] Game: nút `📜 Xem Xuân Thu Đồ` trong hộp xác nhận, **chỉ 4 món `dacBiet`**; 10 LT mở 1 lần, 0 LT xem lại (`st.taq_xtd_mo`); album trống không trừ tiền; thiếu tiền báo rõ.
- [x] Gallery toàn màn hình `#taqXtdModal`: lướt ngang snap, nút ‹ ›, đếm `1 / N`, `Đóng ✕`; đóng ra đúng hộp xác nhận + đúng tiểu nhị.
- [x] Xưởng video (HTML + generator khớp từng ký tự): nút `📜 N` trên từng ảnh tiểu nhị của 4 món đặc biệt; khung úp nhiều tranh, tên `xtd_<base>_<NN>`, lưu `docs/assets/klo/xuan-thu-do/` **không qua rembg**.
- [x] Manifest `docs/assets/klo/taq-xuan-thu-do.json` (key = tên file tiểu nhị), lưu 1 lần, message có `[skip tach-nen]`; tick + xoá hàng loạt; xoá PNG tiểu nhị thì confirm cảnh báo, **không** xoá tranh.
- [x] `tools/kiem_taq_xtd_playwright.py`: 2 cỡ 390×844 + 1280×800 — 10 LT/0 LT, album trống, thiếu tiền, gallery 1/N, úp/xoá theo tiểu nhị, 0 pageerror.
- [x] Ảnh kiểm chứng `tai-lieu/kiem-chung-klo/xuan-thu-do-*.jpg` (8 ảnh) + `taq-menu-goc-tren-phai-*`, `taq-xac-nhan-mon-thuong-*`, `taq-xac-nhan-mon-dac-biet-*` (6 ảnh đo lại 3 điểm giao diện cũ).
- [x] Sửa lỗi `.taq-cfm-xtd[hidden]{display:none}` (nút Xuân Thu Đồ từng hiện mờ ở 4 món thường) + bài thử kiểm `is_visible()`.
- [x] Test: Engine **360/0**; API **763/0**; Playwright Xuân Thu Đồ + Gọi món xanh.
- [x] Push `main` `045ae8d` (`[skip tach-nen]`) — CI `52548024915` xanh, Pages `52548024973` xanh.

## 🔜 CHỜ SẾP — nạp tranh Xuân Thu Đồ đầu tiên
- [ ] 4 món đặc biệt hiện **chưa có ảnh tiểu nhị** trong kho (`goi_ngo_sen`/`pho_ga`/`ruou_bau_da`/`nem_cong` = 0 ảnh) nên chưa có nút `📜` nào trong Xưởng. Cần úp ảnh tiểu nhị cho 4 món (đường cũ) rồi mới úp tranh Xuân Thu Đồ cho từng cô.

## ✅ XONG 2026-12-29 — Xưởng video: tự căn khung 3:4 + meta zoom cho mọi ảnh úp về sau
- [x] `taq_anh_meta.py`: `chuan_bo_cuc()` dùng chung (alpha bbox >24 → canvas `900×1200`, đỉnh đầu 5%, đáy 1.5%, giữ alpha), `do_bo_cuc()` để đo, `tinh_meta()` ghi thêm `w_ratio`.
- [x] `tach_nen_taq.py`: `can_ti_le_3_4()` gọi `TAQ_META.chuan_bo_cuc()` + feather, log `cao/lề trên`, cuối vẫn `TAQ_META.ghi_meta(out_dir)`; workflow đã commit kèm manifest.
- [x] Xưởng video (HTML + generator): `taqChuanHoaPng()` đọc alpha trên canvas, lệch khung thì vẽ lại `900×1200`, ghi `TAQ_ANH.meta[ten]` `{zoom, originY, w_ratio}` rồi `taqAlbumLuu()`; áp cho slot lẻ và album; ảnh đúng khung gửi nguyên byte.
- [x] Unit test 2 ảnh giả lập (cận to / toàn thân nhỏ) trong `game/_test_api.py`: cùng cao 0.935, cùng lề trên 0.050, alpha 4 góc = 0; `kiem_tach_nen_taq.py` thêm khối kiểm tương ứng.
- [x] Test: Engine **360/0**; API **759/0**; Playwright Gọi món + Xưởng tiến trình xanh, 0 pageerror.
- [x] Push `main` `da45e1d` (`[skip tach-nen]`) — CI `52497797626` xanh, Pages `52497797601` xanh.

## ✅ XONG 2026-12-29 — Thanh Âm quán: nút loa/mắt + cân ảnh + ảnh xác nhận to
- [x] Dời 🔊/👁 lên góc trên-phải (`top: safe-area + 106px; right: 10px`), 34×34, `opacity:.85`, chỉ ở Thanh Âm quán; ẩn UI thì nút mắt về đáy như cũ; khu khác không đổi.
- [x] `.taq-npc-wrap` cao thống nhất `min(50vh,430px)`, ảnh `max-height:100%` + `object-fit:contain`, giữ feather x/y, đáy chìm sau thanh thoại.
- [x] `taq_anh_meta.py` tính `zoom` từ `w_ratio` (luỹ thừa 0,7, kẹp 0,86–1,35) + `originY` 0/1 cho 78 PNG, chỉ ghi `meta`, không chạy rembg.
- [x] `taqApZoom` áp zoom cho cả ảnh menu lẫn xác nhận (kể cả zoom < 1).
- [x] Màn xác nhận: stage `top:+44px`, `bottom:+100px`, wrapper `min(100%,168vw)` + `aspect-ratio:3/4`, ảnh cao 581 px (cũ 411) — 78/78 ảnh không cắt đầu, không tràn ngang.
- [x] Fallback chuyển `absolute` + canh giữa, chữ vẫn trọn trên hộp.
- [x] Test: Engine **360/0**; API **754/0**; Playwright Gọi món 390×844 + 1280×800 xanh, 0 pageerror.
- [x] Push `main` commit `6077eab` (`[skip tach-nen]`) — CI `52494322358` xanh, Pages `52494322357` xanh, Tách nền skipped.

## ✅ XONG 2026-12-28 — Chặn bot hồi sinh ảnh đã xoá
- [x] Thêm `taqXoaInboxCungTen` vào HTML + generator: quét inbox 1 lần, cache, xoá `.jpg/.jpeg/.webp/.png` cùng base, `[skip tach-nen]`, thiếu file thì bỏ qua.
- [x] Xoá lẻ + xoá hàng loạt xoá cả PNG game và gốc inbox; cập nhật `TAQ_ANH`/meta; manifest lưu 1 lần; `XGProg` báo tiến trình; thông báo “vĩnh viễn”.
- [x] Manifest/`taqAlbumLuu` có `[skip tach-nen]`; generator giữ tick chọn và xoá hàng loạt.
- [x] Dọn `01_03`, `01_04` cả game + inbox; manifest còn 15 `tra_sen`, meta `{}`; không đụng ảnh khác.
- [x] Engine 360/0; API 754/0; Playwright 390×844 + 1280×800 xanh, xoá lẻ + hàng loạt gọi DELETE đủ, `XGProg 2/2`, 0 pageerror.
- [x] Push `main` `[skip tach-nen]` (`e10461a`); CI `52275166662` success, Pages `52275166709` success, Tách nền `52275166717` skipped.

## ✅ XONG 2026-12-28 — Gói bàn giao lần 4, 3 Xưởng tiến trình, sửa CI
- [x] Nhận `ban-giao-game-hong-duc-lam.zip`; chép `chuong1` (45/45, giữ `ket`), đồng bộ web + `--check` khớp.
- [x] `BAN-DO`/`GIAO`/`TRANG`/`HUONG` có đủ; bản zip cũ hơn nên giữ bản repo mới; `AGENTS` đã có 6 quy tắc; trang test đã xoá; 6 link bảo vệ còn đủ.
- [x] Audit script: Ch.2 28 đoạn / 0 lỗi; Ch.3 46 đoạn / 0 lỗi.
- [x] Gọi món: giữ nền đỏ đúng món; feather 2 lớp không composite; fallback không che chữ.
- [x] 3 Xưởng: thanh % + bộ đếm + danh sách file + thời gian + lỗi; XHR `upload.onprogress`; theo dõi bot `tach-nen-taq`/`xuong-anh`/`xuong-am`/`ghep-video`/Pages; generator cũng đã cập nhật.
- [x] CI: test meta theo schema; test feather/highlight/fallback; test mới `tools/kiem_xuong_tien_trinh_playwright.py`.
- [x] Đo: Engine 360/0; API 752/0; Playwright 390×844 + 1280×800 xanh, 0 pageerror; bot #45 xanh, 4 PNG `01_14`–`01_17` đã lên game.
- [x] Push `main` `4b63304`; CI/Pages đang được theo dõi.

## 🔜 CÒN LẠI
- [~] Xem kết quả CI/Pages sau khi push; nếu workflow bot rebuild trang, kiểm lại `XGProg` còn trong HTML.
- [ ] Các việc chờ Gemini xem video giữ nguyên trong `TRANG-THAI-DU-AN.md`.


## ✅ XONG 2026-12-27 — Fade GainNode iOS + giữ 1 Tiểu nhị A
- [x] Web Audio GainNode 1 nguồn/audio, fade-out 1.5s + pause 1550ms có token hủy, fade-in 1s, fallback `.volume`.
- [x] `taqMenuNpcMon/Src/File`; cùng món giữ A; Chọn lại bốc cô khác và đồng bộ menu + xác nhận.
- [x] Chạy đủ Engine 360/0, API 749/0, Playwright 390×844 + 1280×800 xanh, 0 pageerror (3 lần).
- [x] Push `d205c8c`; CI `52109951419` xanh; Pages `52109951395` xanh; live đã có GainNode + `taqMenuNpcSrc`.

## ✅ XONG 2026-12-27 — Mask fade 4 cạnh + zoom nửa người Tiểu nhị
- [x] Mask fade 4 mép menu + xác nhận, filter ấm, neo đáy sau hộp/thanh thoại.
- [x] Sinh `meta` alpha bbox; `01_03` zoom 1.35, giữ 36 PNG, không chạy rembg.
- [x] Áp zoom menu + xác nhận; giữ meta khi ghi manifest/Xưởng video.
- [x] Chạy đủ Engine 360/0, API 747/0, Playwright 390×844 + 1280×800 xanh, 0 pageerror.
- [x] Push `b3eaee3`; CI `52105477183` xanh; Pages `52105477238` xanh; manifest live có meta.

## ✅ XONG 2026-12-27 — Nhận lại gói 5 file bàn giao 2026-12-19 (lần 3)
- [x] Đọc zip; `chuong1` 45/45 giống hệt, giữ thêm khối `ket` của repo, không đè.
- [x] `BAN-DO`/`TRANG`/`HUONG` repo mới hơn nên giữ; `GIAO` giống hệt; `AGENTS` đã có 6 quy tắc.
- [x] Trang test đã xoá từ `65c5570`; 6 link bảo vệ còn đủ; không xoá thêm file.
- [x] Audit Ch.2 28 + Ch.3 46 = 0 lỗi; đồng bộ chương `--check` khớp.
- [x] Cập nhật `TRANG-THAI-DU-AN.md` mục `DOC-07`.

## ✅ XONG 2026-12-27 — Fade nhạc Gọi món + tiểu nhị album + birefnet
- [x] `play.html`: fade-out 1.5s rồi pause, fade-in 1s; hủy timer khi thao tác nhanh.
- [x] Tiểu nhị cạnh menu đổi ảnh theo album chung, khớp xác nhận; Chọn lại bốc tấm khác.
- [x] `tach_nen_taq.py`: birefnet mặc định, fallback isnet, tắt matting, bỏ rác/defringe/feather.
- [x] Workflow: birefnet mặc định, swap 8 GB, timeout 45 phút; giữ concurrency/rebase.
- [x] Engine 360/0; API 743/0; Playwright 390/1280 pass 0 pageerror; unit tách nền + đồng bộ chương OK.
- [x] Push code `01e2511` + dispatch birefnet 36 ảnh (`52090887689`) + bot `e25d56b`; cập nhật HOP/TRANG.
- [x] CI `52090879979` xanh; Pages `52090879986` xanh; deploy lại `52093979339` xanh, live 05 khớp SHA-256.
- [x] Workflow tách nền tự gọi `pages.yml` sau bot commit.

## ✅ XONG 2026-12-26 — Nhận lại gói 5 file bàn giao 2026-12-19
- [x] Đọc zip; `GIAO` giống hệt, `AGENTS` đã có quy tắc.
- [x] `chuong1` 45/45, giữ khối `ket`, đồng bộ + `--check` khớp.
- [x] Giữ `BAN-DO`/`TRANG`/`HUONG` bản repo mới hơn; không đè bản cũ.
- [x] Trang test đã xoá từ `65c5570`; không xoá thêm file, 6 link còn.
- [x] Rà soát Ch.2 28 đoạn + Ch.3 46 đoạn: 0 lỗi.

## ✅ XONG 2026-12-26 — Tách nền TAQ: chống chạy chồng + chất lượng viền
- [x] Workflow `concurrency` gom run, `git pull --rebase`, dispatch `reprocess_all`.
- [x] `isnet-general-use` mặc định, `birefnet-general`/auto fallback; alpha matting 240/10/8 + fallback.
- [x] Khử viền alpha <18, lan màu foreground, giữ 3:4 900×1200 + biến thể + manifest.
- [x] Chạy lại 36/36; 05 semi-tối 31.094 → 5.769; manifest 17/19.
- [x] Xưởng ghi chú bot 1–3 phút; Playwright 17/19 + 0 pageerror; Engine 360/0; API 742/0.
- [x] Push `main` (`9a7bbbb`) + bot `1d6b76b`; `tach-nen-taq` #38 `51980295752` xanh; CI `51980159846` xanh; Pages `51981032291` xanh; ảnh live khớp SHA-256.

## ✅ XONG 2026-12-25 — Album nhiều ảnh tiểu nhị
- [x] Manifest `taq-mon-anh.json` + quy ước biến thể.
- [x] Game bốc ngẫu nhiên không lặp/không lẫn theo từng món.
- [x] Xưởng multi-upload, thumbnail, đếm ảnh, xoá, nối tiếp tên + manifest.
- [x] Workflow giữ biến thể + đồng bộ manifest.
- [x] Playwright 390/1280, Engine 360/0, API 739/0, prompt SACH, đồng bộ.
- [x] API manifest đối chiếu động với file thật.
- [x] Push `main` `a01df4c`; Kiểm thử `51969709130` xanh, Pages `51969709126` xanh.

## ✅ XONG 2026-12-25 — Xác nhận Tiểu nhị gọi món
- [x] CSS/HTML/JS xác nhận khớp demo, ảnh #1 thật + fallback #2.
- [x] Không trừ LT trước xác nhận; trừ đúng; mở lại 0 LT; chặn thiếu tiền.
- [x] Playwright 390/1280 đủ 6 bước; Engine 360/0; API 737/0; prompt SACH; đồng bộ.
- [x] **Đã push `5e30bf4`** — CI **Kiểm thử** xanh (run `51840095557`); Pages xanh (run `51840095503`); ghi 3 tài liệu.

## ✅ XONG 2026-12-25 — Tách nền AI + mobile Xưởng video
- [x] Script rembg 900×1200 + workflow tách nền + inbox.
- [x] 8 slot nhận `.jpg/.webp/.png`, upload inbox, checkbox PNG đã tách.
- [x] Chống tràn đường dẫn + 1 cột iPhone.
- [x] Logic test, Playwright 390/1280, Engine 360/0, API 736/0, prompt SACH, đồng bộ.
- [x] **Đã push `34037ef`** — CI **Kiểm thử** + **Pages** xanh; workflow tách nền xanh; sửa xung đột `xuong-anh.yml`, khôi phục 78 ảnh; ghi 3 tài liệu.

## ✅ XONG 2026-12-25 — Bung playlist + Media Session
- [x] Script bung playlist + workflow; đã bung 7 → 85 video đơn, backup 6 playlist.
- [x] `enablejsapi=1`, Media Session metadata/handler, audio MP3/M4A, video MP4.
- [x] Xưởng ghi chú Safari iOS + nhận MP3/M4A.
- [x] Playwright 390×844/1280×800; engine 360/0; API 733/0; prompt SACH.
- [x] **Đã push `24b1275`** — CI **Kiểm thử** xanh (run `51808730162`); Pages xanh (run `51808730229`); workflow **Bung playlist YouTube** xanh (run `51808730240`); ghi vào 3 tài liệu bàn giao.

## ✅ XONG 2026-12-25 — Trừ linh thạch + HUD nguồn/Playlist
- [x] `taqChonMon` trừ đúng `mon.price`, chặn thiếu tiền, mở lại không trừ lần 2.
- [x] Lưu phiên + cập nhật ví `#kloLinhThach` ngay.
- [x] HUD `Nguồn X/Y` + note `playlist` / `video đơn`; Xưởng ghi `mục nguồn hợp lệ`.
- [x] Test Playwright mới 390×844 + 1280×800; engine 360/0; API 731/0; prompt SACH.
- [x] **Đã push `11879e6`** — CI **Kiểm thử** xanh (run `51804685953`); Pages xanh (run `51804685945`); đã ghi vào 3 tài liệu bàn giao.
- [x] Đã chạy `kiem_ban_giao.py --cay` + `ban_giao.py`, gửi đủ 6 link.

## ✅ XONG 2026-12-25 — Tách HUD + Playlist + Lướt tiếp
- [x] HUD tách khỏi iframe, header 52px + safe-area, feed flex dưới.
- [x] Nhận diện Playlist YouTube trong game + Xưởng đếm `(Playlist)`.
- [x] Nút `Lướt tiếp ↗` mở youtube.com/shorts.
- [x] Playwright 390×844; engine 360/0; API 728/0; prompt SACH.
- [x] **Đã push `50d3d20`** — CI **Kiểm thử** xanh (run `51796075004`); Pages xanh (run `51796074977`); đã ghi vào 3 tài liệu bàn giao.

## ✅ XONG 2026-12-25 — Sửa 3 lỗi Thanh Âm quán
- [x] Menu Gọi món mặc định đóng, chỉ mở bằng nút 🍽.
- [x] Khóa layout panel, chọn món không giật; bấm 1 món mở modal.
- [x] Nạp 4 YouTube Shorts vào `kho_thuong`.
- [x] Kho 0 clip báo rõ; Xưởng thêm nút Lưu kho + cảnh báo token/giữ nháp.
- [x] Playwright 390×844; engine 360/0; API 724/0; prompt SACH.
- [x] **Đã push `89c266d`** — CI **Kiểm thử** xanh (run `51789947768`); Pages xanh (run `51789947788`); đã ghi vào 3 tài liệu bàn giao.

## ✅ XONG 2026-12-25 — TikTok dọc + kho chung
- [x] maxClips theo giá 5/10/15/20/30/40/50/0; nhãn menu đúng.
- [x] JSON 8 key món + `kho_thuong` + `kho_dac_biet`.
- [x] Xáo trộn, ưu tiên chưa xem, localStorage `hdttl_taq_da_xem`, tự reset, báo thiếu clip.
- [x] Modal full-screen scroll-snap, chỉ media active, HUD + phím + 5 nguồn.
- [x] Xưởng 2 ô kho chung + đếm nền tảng + cảnh báo.
- [x] Playwright 390×844; engine 360/0; API 720/0; prompt SACH.
- [x] **Đã push `5cff0cf`** — CI **Kiểm thử** xanh (run `51784843726`); Pages xanh (run `51784843770`); đã ghi vào 3 tài liệu bàn giao.

## ✅ XONG 2026-12-25 — Vá 8 món Việt + 3 lô Boba AI
- [x] `TAQ_MON` đúng 8 tên/giá; 4 badge ⭐ Đặc biệt; maxClips 1–8.
- [x] `taq-mon-video.json` 8 key, mảng clip rỗng.
- [x] Modal maxClips + MP4/WebM + TikTok + Clip tiếp + Mở TikTok.
- [x] Xưởng 8 slot PNG + 3 lô Boba AI đủ PURE/STYLE/ADULT/TEXT + 8 bộ Việt.
- [x] Playwright 390×844; engine 360/0; API 717/0; prompt SACH.
- [x] **Đã push `ea2b30f`** — CI **Kiểm thử** xanh (run `51777927657`); Pages xanh (run `51777927696`); đã ghi vào 3 tài liệu bàn giao.

## ✅ XONG 2026-12-25 — Gọi món Thanh Âm quán + 8 slot PNG + video JSON
- [x] Dán nguyên CSS `taq-*`; panel Gọi món 8 món + NPC PNG phải + modal video.
- [x] `KLO_TEST_WALLET = true`, ví test 10.000 LT + 200 HDB.
- [x] 8 slot `klo_npc_taq_mon_01..08.png`; upload PNG giữ alpha, chặn JPEG.
- [x] `taq-mon-video.json` + 8 input video MP4/TikTok + nút lưu JSON trong Xưởng.
- [x] Playwright 390×844 menu/Xưởng đạt; engine 360/0; API 708/0; prompt SACH.
- [x] **Đã push `a15db54`** — CI **Kiểm thử** xanh (run `51772795411`); Pages xanh (run `51772795494`); đã ghi vào 3 tài liệu bàn giao.

## ✅ XONG 2026-12-25 — Đổi 25 giai nhân Di Hồng Viện (7 cũ + 18 PNTT)
- [x] Giữ 7 gốc + ảnh/điểm; video xếp lại 01–07.
- [x] 18 nữ PNTT #8–25, ảnh `pntt_08..25`, video `klo_vid_08..25`, `0/100`, `18–20`.
- [x] Đổi `KLO_NPC` trong `game/engine.py` + `docs/game/engine.js`.
- [x] Dựng lại `docs/xuong-video/`: 25 thẻ, 28 slot ảnh/video, 25 prompt lẻ + 1 lô nền + 9 lô chân dung, đủ 6 khối luật.
- [x] Không xoá ảnh cũ trong `docs/assets/klo/`.
- [x] Playwright 390×844 + `kiem_prompt_anh` SACH; engine 360/0; API 699/0; đồng bộ khớp.
- [x] **Đã push `fd38c7b`** — CI **Kiểm thử** xanh (run `51753347752`); Pages xanh (run `51753347812`); đã ghi vào 3 tài liệu bàn giao.

## ✅ XONG 2026-12-23 — Tắt loop 3 nền Khoái Lạc Oa
- [x] `a.loop = false` cho cả 3 nền; thêm `kloAmNenHet` chặn phát lại cùng khu sau khi hết bài.
- [x] Giữ crossfade 1s, nền 0.30, SFX 0.80, nút loa.
- [x] Playwright 390×844: loop False, ended/paused, `kloVe()` không tua lại, đổi khu/quay lại đúng, volume 0.3, mute/unmute OK, 0 pageerror.
- [x] API 698/0, engine 359/0, đồng bộ khớp.
- [x] **Đã push `5d2689b`** — CI **Kiểm thử** xanh (run `51540191585`); Pages xanh (run `51540191523`); đã ghi vào 3 tài liệu bàn giao.

## ✅ XONG 2026-12-23 — Nhận gói bàn giao 5 file (bản 2026-12-19)
- [x] Giải nén, đối chiếu `chuong1.json`: 45/45 đoạn giống bản chạy; giữ khối `ket`; chạy `dong_bo_du_lieu.py` + `--check` khớp.
- [x] 4 tài liệu zip cũ hơn bản repo: không ghi đè `BAN-DO-DU-AN.md`, `HUONG-DAN-RA-SOAT-CHUONG-2-3.md`, `TRANG-THAI-DU-AN.md`; `GIAO-TIEP...` giống hệt.
- [x] `AGENTS.md` đã có khối 6 quy tắc + luật 0, không dán trùng.
- [x] `docs/game/thu-chuong2-7k3m9q.html` đã xoá từ `65c5570`; 6 link bảo vệ còn nguyên, không xoá thêm.
- [x] Script rà soát: Ch.2 28 đoạn, Ch.3 46 đoạn, 0 lỗi.
- [x] **Đã push `7bfd851`** — CI **Kiểm thử** xanh (run `51302226545`); đã ghi vào `HOP-THU-AI.md`, `NHAT-KY.md`, `TRANG-THAI-DU-AN.md`.

## ✅ XONG 2026-12-23 — Xưởng âm Khoái Lạc Oa + nối audio
- [x] Trang `docs/xuong-am/khoai-lac-oa.html`: 3 nền 30s, 12 SFX, 9 câu TTS; audio controls, badge Đã có/Chưa có, Copy prompt, token `hdttl_gh_token`.
- [x] Up file trực tiếp `docs/assets/klo-am/` bằng GitHub Contents API + cập nhật `danh-sach.json`; link mục mới từ `docs/xuong-am/index.html`.
- [x] Game: crossfade nền ~1s, nền 30% / SFX 80%, nút loa tắt/bật cả 2 lớp, fallback Web Audio/im lặng khi thiếu file, không 404 audio.
- [x] Playwright 390×844: 3 ảnh `tai-lieu/kiem-chung-klo-am/`; 15 thẻ/15 prompt/4 nhóm TTS; crossfade + mute + fallback chạy.
- [x] Engine 359/0; API 697/0; `kiem_prompt_anh` SACH; `dong_bo_du_lieu --check` khớp.
- [x] **Đã push `45fc4f8`:** CI **Kiểm thử** xanh (run `51300836294`); Pages xanh (run `51300836281`); đã ghi mã vào `HOP-THU-AI.md`, `NHAT-KY.md`, `TRANG-THAI-DU-AN.md`.

## ✅ XONG 2026-12-22 — Khung thoại Khoái Lạc Oa kính mờ trong suốt
- [x] `.klo-thoai` đổi sang `rgba(20,12,10,.38)`, blur 8px, viền `rgba(255,220,175,.24)`, shadow `0 8px 24px rgba(0,0,0,.35)`, padding `12px 14px`, bỏ min-height 164px.
- [x] Chữ thoại `#f7efe2` + text-shadow `0 1px 4px rgba(0,0,0,.85)`; nút/chip/tag kính `rgba(32,18,15,.60)`, viền vàng kem, active/chính đỏ đô `rgba(124,36,36,.88)`.
- [x] `kloDoCaoThoai()` đo chiều cao thật → `--klo-thoai-cao`; nút công cụ, sheet và khối nội dung tự bám đáy, không đè.
- [x] Playwright 390×844: panel 153/179/92–110px; nút cách panel 8px; 4 ảnh mới; 0 pageerror; 3 chế độ cờ bạc + đêm riêng vẫn chạy.
- [x] Engine 359/0; API 699/0; `kiem_prompt_anh` SACH; `dong_bo_du_lieu --check` khớp.
- [x] **Đã push `3d0a2b9`:** CI **Kiểm thử** xanh (run `51103312746`); Pages xanh (run `51103312808`); đã ghi mã vào `HOP-THU-AI.md`, `NHAT-KY.md`, `TRANG-THAI-DU-AN.md`.

## ✅ XONG 2026-12-22 — Thiết kế lại UI Khoái Lạc Oa full-screen 9:16
- [x] Thay giao diện giấy cuộn cũ bằng `.klo-dialog` full-screen, nền ảnh cover + gradient, top bar kính mờ, ví linh thạch/HDB.
- [x] 2 nút tròn 40×40 âm thanh + ẩn/hiện UI; khung thoại kem ngà 22px, nút active đỏ đô.
- [x] Thanh Âm quán: Tỳ bà + Gọi trà/Ca múa/Thưởng hoa; Đổ phường: 3 tab, xúc xắc chấm tròn, chip cược, Bộ ba ×24, nút Lắc bát full-width.
- [x] Di Hồng Viện: card giai nhân + 3 nút mới; sheet chọn giai nhân scroll-snap trên khung thoại, nhãn ✓ Đang chọn.
- [x] Xoá chữ kỹ thuật khỏi màn hình; đêm riêng chỉ còn narrative + Khép màn.
- [x] Sửa nền KLO dùng local `docs/assets/klo/klo_bg_*.jpg` (HF đang 404); video chỉ chèn khi có file thật.
- [x] Playwright 390×844: 4 ảnh `tai-lieu/kiem-chung-klo/`; 0 pageerror; 0 video khi chưa có file; text render sạch.
- [x] Engine 359/0; API 699/0; `kiem_prompt_anh` SACH; `dong_bo_du_lieu --check` khớp.
- [x] **Đã push `b61d461`:** CI **Kiểm thử** xanh (run `51097363961`); Pages xanh (run `51097363585`); đã ghi mã vào `HOP-THU-AI.md`, `NHAT-KY.md`, `TRANG-THAI-DU-AN.md`.

## ✅ XONG 2026-12-22 — Tự quét ảnh/video KLO khi mở trang
- [x] `kloQuetGitHub()` gọi 1 lần Contents API `docs/assets/klo` khi `DOMContentLoaded`; `kloApTep()` gắn ảnh/video + badge ✅ cho mọi file thật.
- [x] Lưu danh sách vào `localStorage` `hdttl_klo_tep`; API lỗi/rate-limit fallback `kloDoFile()`.
- [x] `ds_tep_klo()` trong `xuong_khoai_lac.py` quét thật `docs/assets/klo/`; rebuild đánh dấu sẵn #4 Elena/#5 Amara.
- [x] Playwright: đúng 1 API; #4/#5 tự hiện không bấm Kiểm tra; reload API 403 vẫn hiện từ cache; API 403 không cache vẫn hiện bằng fallback.
- [x] Engine 359/0; API 686/0; `kiem_prompt_anh` SACH.
- [x] **Đã push `24dd211`:** CI **Kiểm thử** xanh (run `51073860324`); Pages xanh (run `51073860279`); live 1 API, 12 file cache, #4–#8 tự hiện.

## ✅ XONG 2026-12-22 — Hoa khôi Di Hồng Viện + vá khung xem trước

- [x] `kloHienAnh()` / `kloHienVideo()` ẩn placeholder bằng `hidden` + `display:none`, hiện media bằng `display:block`, gắn lại `src` có `?t=Date.now()`.
- [x] `kloKiemTra()` gọi lại hàm hiện media ngay khi `Kiểm tra` Đạt; áp dụng 28 slot ảnh + 28 slot video.
- [x] Thêm `COURTESAN ATTIRE RULE`, `UNIQUE OUTFIT VARIETY RULE`, `ALLURING POSE RULE`; giữ `STYLE_MOI`, `TEXT RULE`, `ADULT CHARACTER RULE`, 18–20 tuổi.
- [x] 25/25 nhân vật có kiểu trang phục khác nhau, đủ nhóm ren / lụa trơn / quấn lệch vai / đai da / vảy ngọc / lông vũ / hoa lá / băng mờ / xếp nếp; ngực lót kín, không NSFW.
- [x] Cập nhật 25 nút copy lẻ + 9 nút copy lô 3 ảnh; mỗi prompt/lô đủ 3 luật hoa khôi.
- [x] Playwright: ảnh thật 1086×1448 + video 270×480 từ placeholder -> Đạt -> media hiện; 56/56 slot render; upload 2 PUT đúng path, 100%, badge ✅; copy lẻ/lô đúng.
- [x] Engine 359/0; API 684/0; `kiem_prompt_anh` SACH.
- [x] **Đã push `c5dfdf8`:** CI **Kiểm thử** xanh (run `51036601449`); Pages xanh (run `51036601346`); live test ảnh thật 1086×1448 Đạt -> ảnh hiện, placeholder ẩn.

## ✅ XONG 2026-12-22 — Sửa khung xem trước KLO kẹt placeholder

- [x] `kloKiemTraAnh()` / `kloKiemTraVideo()` trả thêm `url` của file vừa Đạt.
- [x] `kloKiemTra()` gắn lại `<img>`/`<video>` ngay khi Đạt, không chỉ đổi badge.
- [x] `kloUrlMoi()` gắn `?t=Date.now()` cho URL mạng, giữ `blob:` khi vừa upload.
- [x] `kloHienAnh()` ẩn placeholder, hiện `<img>`, gắn lại `src`; `kloHienVideo()` dựng lại `<video>`, xoá placeholder.
- [x] Áp dụng chung 28 slot ảnh + 28 slot video.
- [x] Playwright: ảnh NPC 1080×1440 và video 270×480 từ trạng thái placeholder -> Kiểm tra Đạt -> media hiện; upload lại 2 PUT đúng path, thanh 100%, badge ✅.
- [x] Quét đủ 56 slot: 28/28 ảnh hiện + placeholder ẩn; 28/28 video có `<video>` + placeholder xoá.
- [x] Engine 359/0; API 680/0; `kiem_prompt_anh` SACH.
- [x] **Đã push `6703b77`:** CI **Kiểm thử** xanh (run `51024552905`); Pages xanh (run `51024552907`); đã ghi mã vào `HOP-THU-AI` và `TRANG-THAI`.

## ✅ XONG 2026-12-22 — Úp KLO + lô 3 ảnh + tuổi 18–20

- [x] 56 nút **Úp ảnh / Úp video** KLO dùng token GitHub chung, PUT Contents API đúng `docs/assets/klo/`; thêm thanh tiến trình từng nút.
- [x] Sau khi úp tự hiện file, badge **✅ Đã có**, tự chạy `Kiểm tra` báo **Đạt**; bỏ khung xem trước lặp, còn 1 khung ảnh + 1 khung video mỗi thẻ.
- [x] `docs/xuong`: 36 lô 3 ảnh / 106 ảnh; `docs/xuong-video`: 1 lô 3 nền + 9 lô chân dung (8×3 + 1); nút **📋 Copy lô 3 ảnh**, header dùng chung 1 lần, giữ copy lẻ.
- [x] 25/25 `KLO_NPC` có `"tuoi": "18–20"`; prompt + `ADULT_RULE` 18–20; hiển thị tuổi trong game + Xưởng video; `kiem_prompt_anh` SACH.
- [x] Engine 359/0; API 680/0; validators 0 lỗi mới; `dong_bo_du_lieu --check` khớp.
- [x] Playwright: ảnh 1080×1920 -> 1 PUT đúng path, 100%, badge ✅, Đạt, 0 `.klo-preview`; video mock -> 1 PUT đúng path, 100%, badge ✅; copy lô nhận đúng prompt.
- [x] **Đã push `f2adfee`:** CI **Kiểm thử** xanh (run `51013488305`); Pages xanh (run `51013488297`); đã ghi mã vào `HOP-THU-AI` và `TRANG-THAI`.

## ✅ XONG 2026-12-21 — Úp ảnh/video KLO dùng GitHub như Xưởng ảnh

- [x] Bỏ phụ thuộc `tools_server` / `POST /klo-upload` khỏi trang Xưởng video.
- [x] Thêm ô **🔑 Kết nối GitHub** dùng chung token `hdttl_gh_token`; nút Lưu & kiểm tra / Quên token / link tạo token.
- [x] `kloPutGitHub()` PUT Contents API vào `docs/assets/klo/<slot>` nhánh `main`; ảnh nén JPEG ≤1920 cạnh dài; video `.mp4/.webm` ≤80 MB.
- [x] Bỏ `.klo-preview`; xem trước ngay trên khung ảnh/video của thẻ; hết khung đen lặp.
- [x] Sau khi úp tự hiện file, đổi badge **✅ Đã có**, chạy lại `Kiểm tra` báo **Đạt**.
- [x] `kloDoFile()` dò file đã có trên GitHub khi mở trang (fallback raw) để file vừa úp vẫn hiện dù HTML chưa dựng lại.
- [x] Playwright: ảnh đúng slot -> 1 PUT đúng path, badge ✅, kiểm tra Đạt, 0 `.klo-preview`; video mock -> 1 PUT đúng path; thiếu token báo đúng; token thật kết nối repo.
- [x] Engine 358/0; API 672/0; `kiem_prompt_anh` SACH; validators 0 lỗi mới.
- [x] Đã push `2496a39`; CI **Kiểm thử** xanh (run `50933412057`); Pages xanh (run `50933412037`); live `xuong-video/` 200, 234.020 byte, 1 ô token, 0 `.klo-preview`.

## ✅ XONG 2026-12-21 — Kiểm tra từng slot KLO + giao diện giống Xưởng ảnh

- [x] 28 slot ảnh + 28 slot video có nút **🔄 Kiểm tra**.
- [x] Kiểm tra file tồn tại, đúng tên slot/thư mục, định dạng ảnh/video, tỷ lệ 9:16 / 3:4; báo Đạt/Lỗi trên thẻ.
- [x] Nút **🔄 Kiểm tra tất cả** ở đầu KLO, tổng kết `X/28 ảnh` · `Y/28 video`.
- [x] Dùng `.card`/`.badge`/`.cp`/`.dl`/`.ratio`/`.gui-kt` giống Xưởng ảnh.
- [x] Giữ upload local `/klo-upload`, preview static `createObjectURL`, link GitHub; slot thiếu dùng URL local để check nhanh.
- [x] Xác nhận trang chỉ còn KLO; trailer cũ đã lưu `tools/luu-tru/xuong-video-trailer/`; giữ `v14_nen_tieu_de.jpg`, `intro.mp4`, `intro-poster.jpg` vì play.html dùng.
- [x] Engine 358/0; API 667/0; `kiem_prompt_anh` SACH; validators 0 lỗi mới.
- [x] Đã push `7f0b944`; CI **Kiểm thử** xanh (run `50855409184`); Pages xanh (run `50855409158`).

## ✅ XONG 2026-12-21 — Úp ảnh/video KLO + đồng bộ nav ↑/↓

- [x] 28 slot ảnh + 28 slot video KLO có nút **📤 Úp ảnh / 📤 Úp video**.
- [x] Local `tools_server.py`: `POST /klo-upload` lưu đúng `docs/assets/klo/`; ảnh png/webp → jpg, video mp4/webm; tự dựng lại trang + báo **Đã có ảnh/video**.
- [x] Static GitHub Pages: preview `URL.createObjectURL` + ghi đích + nút **Mở GitHub ↗**.
- [x] `tools_server.py` phục vụ `/xuong-video/` + `/assets/...`.
- [x] Nav ↑/↓ giống Xưởng ảnh, safe-area mobile; anchor 3 khu + 25 giai nhân; mục lục + “Nhảy nhanh”.
- [x] Engine 358/0; API 664/0; `kiem_prompt_anh` SACH; `kiem_hai_nhanh` 0; `kiem_noi_tiep` 0; `kiem_tuyet_doi` 0 CAO.
- [x] Đã push `8cb615b`; CI **Kiểm thử** xanh (run `50851135288`); Pages xanh (run `50851135380`).

## ✅ XONG 2026-12-21 — Dọn Xưởng video chỉ còn Khoái Lạc Oa

- [x] Gỡ 5 nhóm trailer cũ + bảng dựng 72 giây + 14 thẻ cảnh khỏi `docs/xuong-video/index.html`.
- [x] Chỉ còn KLO: 3 khu, 3 nền 9:16, 25 chân dung 3:4, 25 slot video.
- [x] Lưu bản cũ vào `tools/luu-tru/xuong-video-trailer/` (HTML + generator + dữ liệu + README).
- [x] Giữ `v14_nen_tieu_de.jpg` vì `docs/game/play.html` đang dùng; không xoá file ảnh nào.
- [x] Cập nhật test cũ `video/xem-truoc.mp4` sang kiểm "chỉ còn KLO".
- [x] Engine 358/358; API 655/0; `kiem_prompt_anh` SACH; `kiem_hai_nhanh` 0; `kiem_noi_tiep` 0.
- [x] Đã push `7673cf6`; CI **Kiểm thử** xanh (run `50846148032`); Pages xanh (run `50846148058`).

## ✅ XONG 2026-12-21 — Áp gói bàn giao 5 file + rà soát Ch.2–3

- [x] Chép `chuong1.json` mới; giữ khối `ket` bị thiếu trong file gói; 45/45 đoạn; đồng bộ `docs/game/du-lieu/chuong1.json` (md5 khớp).
- [x] 4 tài liệu bàn giao đã có đúng chỗ; giữ bản repo mới hơn thay vì ghi đè bản zip cũ.
- [x] `AGENTS.md`: khối 6 quy tắc đã có; luật 4 thêm “bỏ hoàn toàn Hệ Thống”.
- [x] `docs/game/thu-chuong2-7k3m9q.html` đã xoá từ `65c5570`; không xoá thêm file nào; 6 link bảo vệ còn nguyên.
- [x] Chạy script rà soát: Ch.2 28 đoạn **0 lỗi**; Ch.3 46 đoạn **1 lỗi** `c3_b03` (`NGHI_LECH_NGOI_NGUOI`).
- [x] Engine 358/358; API 655/0; `kiem_prompt_anh` SACH; `kiem_hai_nhanh` 0; `kiem_noi_tiep` 0.
- [x] **Đã chốt 2026-12-21:** giữ nguyên `c3_b03` — “ngươi” phiếm chỉ; đã thêm ngoại lệ vào script rà soát. Đã push `d5e9dcd`; CI **Kiểm thử** xanh (run `51009576439`).
- [x] Đã push `4b5d9fc`; CI **Kiểm thử** xanh (run `50840050350`); Pages xanh (run `50840050318`).

## ✅ XONG 2026-12-21 — Khoái Lạc Oa hoàn thiện (25 giai nhân + 3 khu)

- [x] `KLO_NPC` 25 người, đủ chủng tộc/tính cách/trang phục/ảnh/video/điểm đầu; #1–#3 = 20/10/5.
- [x] 4 bậc thiện cảm + Đối ẩm/Trâm ngọc/Dải lụa gấm/Đêm riêng; Đêm riêng tốn 1 HDB, fade-to-black.
- [x] Thanh Âm quán: Gọi trà, Ca múa, Thưởng hoa, hoa rơi, Ẩn UI, Web Audio bật/tắt.
- [x] Đổ phường: Tài Xỉu, Đoán Linh Thạch, Làm nhà cái VIP; cược linh thạch, cập nhật ví ngay.
- [x] Di Hồng Viện: băng chuyền 25 avatar `scroll-snap-type:x mandatory`; khung trên có avatar tròn + tên + bậc.
- [x] Khung thoại 164px; bảng chọn phía trên; placeholder ảnh gọn.
- [x] Xưởng video: 3 nền + 25 chân dung + 25 slot video; prompt `STYLE_MOI` + adult rule.
- [x] Engine 358/358; API 655/0; `kiem_prompt_anh` SACH; push `2efebeb`; CI **Kiểm thử** xanh (run `50837715174`); Pages xanh (run `50837715096`).
- [ ] **Chờ Sếp/Gemini:** vẽ 3 ảnh nền + 25 chân dung; gắn 3 video khu + 25 video chân dung.

## ✅ XONG 2026-12-21 — Media Khoái Lạc Oa trong Xưởng video

- [x] Thêm mục riêng **🔞 Khoái Lạc Oa** vào `docs/xuong-video/`, tách khỏi 14 cảnh trailer.
- [x] Đủ slot 3 khu: 3 ảnh nền 9:16, 3 chân dung 3:4 Di Hồng Viện, 6 slot video chờ `klo_vid_*`.
- [x] Nhãn **Đã có ảnh / Chưa có ảnh** + **Đã có video / Chưa có video (sẵn sàng úp)**; placeholder gọn khi thiếu file.
- [x] Prompt ảnh dùng `STYLE_MAU`/`STYLE_MOI` mới; có copy từng ảnh + copy cả khu.
- [x] `KLO_MEDIA` ở Python + JS; `docs/game/play.html` nối 6 ảnh, thiếu thì hiện ô chờ.
- [x] Engine 345/345; API 636/0; `kiem_prompt_anh` SACH.
- [~] **Đã thay bằng đợt 25 giai nhân:** mục chờ mới ở trên (3 nền + 25 chân dung + 28 video).
- [x] Đã push `c552035`; CI Kiểm thử xanh (run `50828185184`); Pages xanh (run `50828185113`).

## ✅ XONG 2026-12-21 — SHARED ART STYLE mới cho Xưởng ảnh

- [x] `tools_server.py`: `STYLE_MOI` nguyên văn; `STYLE_GOC` = `MAU_GOC` = `STYLE_MOI`.
- [x] 4 prompt cảnh mẫu viết lại: `bc_san_sau_luyen_dem`, `bc_san_tap_cai_lai`, `bc_san_sau_anh_sang`, `bc_san_sau_chon_lai`.
- [x] `KHUNG_HINH` / `MAU_SHEET` / `STYLE_MAU_TRONG` bỏ nhắc giấy dó; 7 prompt giao diện đổi nền trung tính; thêm `la_anh_giao_dien()`.
- [x] Dựng lại `docs/xuong/index.html` + 2 tệp `.txt`; 0 khối style cũ.
- [x] `kiem_prompt_anh` SACH; API 629/0; engine 341/341.
- [x] Đã push `687e97e`; CI Kiểm thử xanh (run `50780064144`); trang live `xuong/` 200.
- [ ] **Chờ Sếp/Gemini:** duyệt 4 ảnh mẫu mới khi vẽ xong.

## ✅ XONG 2026-12-21 — Khoái Lạc Oa + Hồng Đức Nguyên Bảo

- [x] Đổi `🎁 Phần thưởng ẩn` → **Khoái Lạc Oa 🔞**; tự mở từ Chương 2, bỏ phụ thuộc `mo_truyen_an_c2`.
- [x] Dựng 3 khu vực: Thanh Âm quán 🫖, Đổ phường 🎲, Di Hồng Viện 👩🏻‍❤️‍💋‍👩🏼; ví Hồng Đức Nguyên Bảo.
- [x] Thưởng 1 `Hồng Đức Nguyên Bảo` ở lựa chọn thắng `c2_p10b`; `c2_p10b_thua`, `c2_p11b` không nhận.
- [x] Thêm vật phẩm vào `TL_VAT_COT_TRUYEN` (Python + JS) với chú thích công dụng nối sau.
- [x] Đồng bộ `chuong2.json`; engine 341/341; API 629/0; `kiem_hai_nhanh` 0; `kiem_tuyet_doi` 0 CAO.
- [ ] **Chờ Sếp/Gemini:** thiết kế chi tiết 3 khu vực Khoái Lạc Oa và công dụng Hồng Đức Nguyên Bảo.
- [x] Đã push `4198aa4`; CI **Kiểm thử** xanh (run `50756874403`).

## ✅ XONG 2026-12-20 (đợt 7) — Vá 5 cảnh lỗi #24/#26

- [x] Chép đè `ke` của `c3_b04_1`, `c3_a06a`, `c3_a06b`, `c3_b05a`, `c3_b05b`; giữ trường khác.
- [x] Thêm 2 ghi chú kiểm cứng dưới #24 và #26.
- [x] Đồng bộ `docs/game/du-lieu/chuong3.json`; md5 khớp; 46/46 reachable; 0 Hệ Thống.
- [x] `kiem_hai_nhanh` 0; `kiem_tuyet_doi` 0 CAO; `kiem_noi_tiep` 0; engine 335/335; API 624/0.
- [ ] **Chờ Sếp/Gemini:** điền `[Chỗ trống tác giả tự điền]` trong `c3_b05`.
- [x] Đã push `532a4dc`; CI **Kiểm thử** xanh (run `50651232397`).

## ✅ XONG 2026-12-20 (đợt 6) — Nâng cấp 22 cảnh Ch.3

- [x] Chép đè `ke` của 22 ID (13 cảnh địa điểm + 9 cảnh đinh); giữ nguyên trường khác.
- [x] Thêm Tiêu chí #32; bộ tiêu chí lên 32; cập nhật `AGENTS.md` + `BAN-DO-DU-AN.md`.
- [x] Đồng bộ `docs/game/du-lieu/chuong3.json`; md5 khớp; 46/46 reachable; 0 Hệ Thống.
- [x] `kiem_hai_nhanh` 0; `kiem_tuyet_doi` 0 CAO; `kiem_noi_tiep` 0; engine 335/335; API 624/0.
- [ ] **Chờ Sếp/Gemini:** điền `[Chỗ trống tác giả tự điền]` trong `c3_b05`.
- [x] Đã push `6adc531`; CI **Kiểm thử** xanh (run `50633444642`).

## ✅ XONG 2026-12-20 (đợt 5) — Chốt mở đầu c3_b02

- [x] Thay đoạn 1 `c3_b02` bằng nguyên văn Gemini; giữ đoạn 2.
- [x] Đồng bộ `docs/game/du-lieu/chuong3.json`; md5 khớp; 46/46 reachable.
- [x] `kiem_hai_nhanh` 0; `kiem_tuyet_doi` 0 CAO; `kiem_noi_tiep` 0; engine 335/335; API 624/0.
- [x] Đã push `5324186`; CI **Kiểm thử** xanh (run `50624731928`).

## ✅ XONG 2026-12-20 (đợt 4) — Thay nguyên văn 2 cảnh c3_b01

- [x] Chép đè nguyên văn `c3_b01_1b` (609) và `c3_b01_2b` (638) từ JSON Gemini.
- [x] Giữ `den` hai nhánh về `c3_b02`; giữ đoạn 2 của `c3_b02`.
- [x] Đồng bộ `docs/game/du-lieu/chuong3.json`; 46/46 reachable; 0 trùng đích.
- [x] `kiem_hai_nhanh` 0; `kiem_tuyet_doi` 0 CAO; `kiem_noi_tiep` 0; engine 335/335; API 624/0.
- [ ] **Chờ Gemini:** gửi nguyên văn đoạn mở đầu `c3_b02` (JSON chỉ có 2 cảnh).
- [x] Đã push `6970972`; CI **Kiểm thử** xanh (run `50618143123`).

## ✅ XONG 2026-12-20 (đợt 3) — Vá c3_b01 + Tiêu chí #31

- [x] Thêm `c3_b01_1b` (609) và `c3_b01_2b` (638); đổi `den` hai nhánh; nối về `c3_b02`.
- [x] `c3_b02` mở trung tính, bỏ tóm tắt trận đánh.
- [x] Thêm Tiêu chí #31; bộ tiêu chí lên 31; cập nhật `AGENTS.md` + `BAN-DO-DU-AN.md`.
- [x] Đồng bộ `docs/game/du-lieu/chuong3.json`; 46/46 reachable; 0 trùng đích.
- [x] `kiem_hai_nhanh` 0; `kiem_tuyet_doi` 0 CAO; `kiem_noi_tiep` 0; engine 335/335; API 624/0.
- [ ] **Còn lại**: 1 #23 cũ `c1_p03d`; 25 ảnh `bc_c3_*` chờ vẽ.
- [x] Đã push `e61c72f`; CI **Kiểm thử** xanh (run `50612837050`).

## ✅ XONG 2026-12-20 (đợt 2) — Dọn 2 hạt sạn câu chữ

- [x] `c2_p14a`: bỏ "phế nhất", đổi "khối cầu đá phàm tục" → "khối cầu đo linh căn".
- [x] `c3_a04`: "tính toán từng đồng" → "tính toán từng viên linh thạch".
- [x] Đồng bộ `docs/game/du-lieu/`; md5 khớp.
- [x] `kiem_tuyet_doi.py` 0 CAO; engine 335/335.
- [x] Đã push `42e14bf`; CI **Kiểm thử** xanh (run `50606060818`).

## ✅ XONG 2026-12-20 — Vá 19 cảnh Ch.3 + đổi tên Bộ tiêu chí

- [x] Áp dụng 19 cảnh tách nhánh vào `chuong3.json`; 9 nút cha đổi `den`; 0 trùng đích.
- [x] Đồng bộ `docs/game/du-lieu/chuong3.json`; md5 khớp.
- [x] Đổi tên `20-TIEU-CHI.md` → `BO-TIEU-CHI-VIET-COT-TRUYEN.md` (30 tiêu chí); cập nhật tham chiếu.
- [x] Mở rộng `kiem_hai_nhanh.py` (Ch.1–3 + trùng `den`) và `kiem_van_phong.py` (Ch.1–3).
- [x] Engine 335/335; API 624/0; 0 lỗi mới ở Ch.3.
- [ ] **Còn lại**: 25 ảnh `bc_c3_*` chờ vẽ; 1 CAO cũ `c2_p14a` + 1 #23 cũ `c1_p03d`.
- [x] Đã push `7557ca6`; CI **Kiểm thử** xanh (run `50604373457`).

## ✅ XONG 2026-12-19 (đợt 4) — Hộp thư AI: 3 đoạn Ch.2 + 25 cảnh Ch.3

- [x] Biên tập `c2_p02a`, `c2_p11`, `c2_p12` (bỏ hết gạch ngang dài, giữ sự việc/lời thoại).
- [x] Thêm `tools/xuong/xuong_chuong3.py`: 25 cảnh, 8 nhóm, prompt vẽ lại.
- [x] Nạp Ch.3 vào `tools_server.py` + rebuild `docs/xuong/index.html` (`T.1`–`T.25`).
- [x] CI: 2 bài cảnh Xưởng xanh; bỏ kiểm ảnh nhỏ khi máy không có ảnh gốc.
- [ ] **Còn lại**: vẽ 25 ảnh `bc_c3_*` (đã có prompt trong Xưởng ảnh).
- [x] Đã push `e06a9db`; CI **Kiểm thử** xanh (run `50473975882`).

## ⏳ 2026-12-19 (đợt 3) — Hộp thư AI + CI

- [x] Tạo `tai-lieu/HOP-THU-AI.md` (2 mục: CI đỏ `3603d91` + chờ Gemini gửi 3 đoạn Ch.2).
- [x] Thêm luật 0 vào đầu mục quy tắc `AGENTS.md`: đọc hộp thư trước khi làm việc.
- [x] Soi CI `3603d91`: 3 bài ảnh có sẵn, không do commit này.
- [ ] **Đang chờ**: nguyên văn 3 đoạn `c2_p02a`, `c2_p11`, `c2_p12` do Gemini biên tập —
      đã ghi yêu cầu vào `tai-lieu/HOP-THU-AI.md` và gửi qua tệp tạm
      (đã xoá tệp tạm sau khi sếp copy xong).
- [ ] **Chờ chốt**: sửa 25 cảnh `bc_c3_*` + tạo lại ảnh nhỏ, hay chấp nhận CI đỏ.
- [x] Đã commit & push `09c8557` lên `main` (2026-12-19).

## ✅ XONG 2026-12-19 (đợt 2) — REPO-02 + LORE-02

- [x] Gộp 3 kế hoạch cũ vào `tai-lieu/luu-tru/`; chép phần còn dùng vào `TRANG-THAI-DU-AN.md`.
- [x] Gộp `GOP-Y-BAN-THAO.md` + `Y-TUONG-3-NHANH-CHUA-XAY.md` → `tai-lieu/Y-TUONG-VA-GOP-Y.md`.
- [x] Chuyển `PIC-IN-GAME-report.md`, `PROMPT-VIDEO-INTRO.md` → `tai-lieu/xuong/`;
      `TAI_LIEU_GIONG_NPC_6_MUC.md` → `tai-lieu/`.
- [x] Chia `tools/` thành `xuong/`, `cot-truyen/`, `ban-giao/`; cập nhật `AGENTS.md`,
      `.githooks/`, 7 workflow, `tools_server.py`, `xuong_tu_dong.py`, `game/_test_api.py`.
- [x] Bỏ Hệ Thống / bàn tay vàng khỏi `SPEC.md`, `AGENTS.md`; đổi nhãn UI "Hệ Thống" → "Nhân vật".
- [x] Thêm hồ sơ `nvc` vào `game/tinh_cach.json` + đồng bộ bản web.
- [x] `grep -i "hệ thống\|bàn tay vàng"` trên `SPEC.md` + `AGENTS.md` → 0.
- [x] Gemini đã biên tập 3 đoạn Ch.2; `c3_b03` đã chốt **giữ nguyên** ngày 2026-12-21.
- [x] Đã commit & push `44466e5` lên `main` (2026-12-19).

## ✅ XONG 2026-12-19 — Nhận bàn giao Gemini (Chương 1 + tài liệu + dọn trang test)

- [x] Chép `chuong1.json` (45/45 đoạn) vào `game/chapters/`, giữ khối `ket` cuối
      chương từ bản cũ (file bàn giao thiếu), chạy `tools/dong_bo_du_lieu.py`.
- [x] `BAN-DO-DU-AN.md` ở gốc; 3 tài liệu còn lại trong `tai-lieu/`.
- [x] Dán khối 6 quy tắc Gemini ↔ OpenHands vào đầu `AGENTS.md`.
- [x] Xoá `docs/game/thu-chuong2-7k3m9q.html`; 6 link bảo vệ còn nguyên.
- [x] Quét Ch.2/Ch.3: danh sách lỗi đã ghi vào `tai-lieu/TRANG-THAI-DU-AN.md`.
- [x] Sửa `c3_p01` Ch.3 (cách sau dấu chấm + ngôi kể) và đồng bộ Ch.3 sang bản web.
- [x] Sửa chú thích Tuyết Cơ ở `docs/game/ai.js` + `game/ai.py` theo hồ sơ 2026-12-06.
- [x] Thêm `chuong3.json` vào `tools/dong_bo_du_lieu.py` (trước đây Ch.3 không được chép).
- [x] Gemini đã biên tập 3 đoạn Ch.2; `c3_b03` đã chốt **giữ nguyên** ngày 2026-12-21.
- [x] Đã commit & push `65c5570` lên `main` (2026-12-19).

## 🔄 ĐANG LÀM 2026-12-16 — Chuyển tài nguyên nặng sang Hugging Face

- [x] Gốc tài nguyên dùng chung: `docs/assets/tai-san.js` + `game/tai_san.py`.
- [x] Nối vào game thật (`docs/game/play.html`), Xưởng ảnh, Xưởng âm thanh, Xưởng video.
- [x] `tools/day_len_hf.py`: đẩy lên Dataset, `--thu` (230 tệp / 46,9 MB), `--goc`,
      kiểm CORS + Range trên `resolve/main`, token chỉ đọc từ `HF_TOKEN`.
- [x] Đo bằng gốc giả có CORS: ảnh + tiếng tải được, 0 lỗi JS; trả gốc rỗng thì
      trang sinh giống hệt bản cũ. Test không hỏng thêm (584/17, 321/14).
- [x] Xoá `docs/play.html` bản cũ (227 KB, không ai trỏ tới).
- [x] Workflow `day-hf.yml` đẩy tay + `--chi` + danh mục `tai-san-co-gi.json`.
- [x] Đẩy 231 tệp lên Hugging Face; kiểm 247/247 tệp trả 206, CORS `*`,
      Range 206 — cả trong trình duyệt (ảnh, tiếng, 12/12 ảnh Xưởng).
- [x] Xoá 222 tệp media khỏi `docs/` (55 MB → 5,6 MB); Xưởng và test đọc
      danh mục `tai-san-co-gi.json` thay vì tệp cục bộ.
- [x] Bot Xưởng đẩy thẳng lên kho (`--chi`) trước khi commit; thiếu token thì dừng.
- [x] 31 bài test cân bằng: đã cập nhật theo số liệu mới (engine 335/335,
      API 602/602). Không đụng thông số cân bằng của game.
- [ ] **Cần làm**: Chương 3 dùng 25 cảnh `bc_c3_*` mà Xưởng ảnh chưa có thẻ —
      phải viết prompt + thêm vào `tools_server.NHOM_CANH`/`ASSETS` thì 2 bài thử
      "ảnh truyện dùng đều có cảnh trong Xưởng" mới xanh.
- [x] **2026-12-16**: Xưởng video hiện lại khối "Xem trước" + "Video intro" (kiểm
      kho thay vì kiểm đĩa).
- [x] **2026-12-16**: Xưởng ảnh/video đọc danh mục kho thay vì hỏi git (hết 404
      khi bấm Kiểm tra), danh mục thêm dấu nội dung `bam`, sửa token + thiếu
      `huggingface_hub` trong `xuong-anh.yml`, `nen-video.yml`.
- [x] **2026-12-16**: Sửa workflow đẩy kho (token sai ngoặc + thiếu
      `huggingface_hub`), lấy lại tệp kẹt `c2_p02b_binh_minh`, xoá 3 nhánh tạm,
      ignore `assets/am/` ở gốc repo.
- [x] **2026-12-16**: Xưởng âm thanh hết lỗi 404 — trang lấy tiếng qua
      `danh-sach.json` + `tai-san.js` thay vì ghép `assets/am/` lúc chạy.
- [x] **Đã chốt 2026-12-16**: đả tọa 10 tu vi/ngày với linh căn khởi đầu →
      Luyện Khí 1→6 đúng 3 349 ngày (~9,3 năm, trong khung 8–10 năm). Thưởng săn
      giữ nguyên; đã bỏ trần 60 ngày nên không cần săn thuần lên tầng.
- [x] Đẩy thật, kiểm CORS/Range trên link thật (247/247 tệp trả 206; Safari iOS
      phát được mp4 H.264 và mp3).
- [x] Xoá tệp nặng khỏi `docs/assets/` sau khi link chạy ổn; test đọc danh mục.
- [x] Bot Xưởng không còn commit media vào `docs/` — đẩy lên HF trước khi commit.
- [ ] Quyết định: có viết lại lịch sử git để `.git` nhỏ lại không (phải hỏi trước).

## ✅ XONG 2026-12-15 — Trang báo lỗi sau khi gửi file 242 KB

- [x] Truy ra: bot xử lý **xong** (file đã vào main), chỉ job deploy Pages hỏng
      (API artifact phía GitHub) nên trang chưa có tiếng mới.
- [x] Workflow: checkout nhánh tạm không còn làm đỏ lượt chạy thứ hai; artifact
      `upload-pages-artifact` v4; deploy hỏng 3 lượt thì tự nhờ `pages.yml`; dọn
      nhánh `kho-tam-*` quá 3 giờ.
- [x] Trang: chờ 5 phút thay vì 2,5; hết lượt thì hỏi repo để tách "bot xong, trang
      chậm" với "bot chưa xong".
- [x] Xoá 25 nhánh tạm rác.
- **Còn chờ:** Pages của GitHub đang hỏng liên tiếp — phải đẩy lại tới khi lên trang.

## ✅ XONG 2026-12-15 — Gửi .mp3: thêm đuôi tệp + tem bản sinh

- [x] `accept` ghi rõ đuôi tệp (`.mp3`, `.wav`, `.m4a`, `.aac`, `.ogg`, `.flac`,
      `.mp4`, `.mov`, `.webm`) — iOS hay làm mờ tệp khi chỉ có `audio/*`.
- [x] Footer in tem bản sinh từ mtime nguồn, phân biệt bản mới với bản cache.
- [x] Chạy lại cả luồng gửi bằng `fetch` giả: tạo nhánh → đẩy inbox → báo xong, đúng.
- **Còn chờ người dùng:** mở trang kèm `?v=2`, đọc tem ở chân trang rồi báo lại
      đúng hiện tượng (không thấy ô chọn / chọn được mà báo lỗi gì / nút Gửi im).

## ✅ XONG 2026-12-15 — Xưởng âm thanh thiếu ô chọn file

- [x] Trả lại `<label class="tha-am"><input type="file" data-chon>` trong
      `the_canh()` (`game/tao_xuong_am.py`) + thanh tiến độ `data-thanh`.
- [x] Nút "📤 Gửi file này" tắt cho tới khi chọn file; chọn xong mới bật.
- [x] 2 check mới trong `_test_api.py`: mỗi thẻ có ô chọn file, ô nằm trong `.tha-am`.
- [x] Bỏ tệp thử lỡ lọt vào commit fb2b95f (`docs/xuong-am/_thu_kt.html`).
- **Còn chờ người dùng:** thử gửi 1 file thật từ iPhone để chốt luồng token → inbox.

## ✅ XONG 2026-12-15 — Prompt tiếng Chương 2 giống Chương 1, đưa vào nguồn sinh trang

- [x] 28 prompt Chương 2 viết lại theo khuôn bốn phần (mở bằng số giây, tả liền mạch,
      thoại 「」, thẻ chất âm chốt), đo 279–417 ký tự.
- [x] Thoại lấy từ truyện: Tuyết Cơ, Hàn Lập, nhân vật chính, tán tu, lão họ Tôn, sư
      huynh trực bàn — đúng tuổi/giới/chất giọng `GIONG_NPC.md`.
- [x] `du_lieu_am_ch2.py` + `prompt_am_ch2.py` là nguồn thật; `tao_xuong_am.py` sinh
      lại được cả hai chương (accordion, bộ đếm, mục lục 2 nhóm, thanh cảnh thiếu).
- [x] Giữ thời lượng cũ: 10 giây cảnh nền, 6 giây cảnh thoại ngắn.
- [x] 5 check mới trong `_test_api.py` canh trang sinh khớp nguồn + khuôn prompt.
- **Còn chờ người dùng:** nghe thử file tiếng đầu tiên của Chương 2, chốt chất giọng
      Tuyết Cơ / Hàn Lập có khớp Chương 1 không.

## ✅ XONG 2026-12-13 — Ba lỗi sau khi chơi thử bản tuổi + thọ nguyên

- [x] Tuổi suy ra từ `ngay_da_dung` (`_tuoi_chinh_xac`), `_tl()` gán lại mỗi lần đọc →
      lưu cũ 1800 ngày hiện tuổi **21** thay vì đứng ở 16.
- [x] `THO_NGUYEN_THEO_CANH_GIOI` + `_cap_nhat_tho_nguyen` (chỉ nâng): Trúc Cơ 250,
      Kết Đan 500, Nguyên Anh 1000, Hóa Thần 2000; báo "☯ Thọ nguyên tăng: 120 → 250 năm".
- [x] `autoThemLog` nhận chuỗi là **một** dòng (trước đây mỗi ký tự một dòng).
- [x] Thống nhất nhãn tuổi/thọ ở thanh động phủ, thẻ Thân phận, nút ngăn kéo.
- **Còn chờ người dùng chốt:** con số thọ theo cảnh giới (250/500/1000/2000).
- **Lệnh đo:** `node game/_test_engine.js` · `python3 game/_test_api.py`

## ✅ XONG 2026-12-13 — Thời gian = TUỔI + THỌ NGUYÊN (bỏ trần 60 ngày/chương)

- [x] Bỏ `NGAY_MOI_CHUONG` (`engine.js`, `engine.py`); `ngay_con` chỉ còn là số suy ra.
- [x] Tuổi/thọ: `NGAY_MOI_NAM=360`, `TUOI_DAU=16`, thọ Luyện Khí 120 năm; hết thọ →
      `chet` → màn `__tu_vong__`; `_tl_kiem_tra` kiểm thọ trước khi trừ ngày.
- [x] `tl_be_quan`, `tl_bo_qua`, `tl_auto_buoc` ở cả hai bản; UI gọi `Engine.tl_be_quan`
      / `Engine.tl_auto_buoc`, màn tọa hóa `hienTuVong`.
- [x] Tu vi mang dư sang tầng sau; `TL_TU_VI_CAN` mới (tầng 2 = 2800 … tầng 6 = 33500);
      đả tọa 10 tu vi/ngày.
- [x] Kinh tế: bán lại 22,5%; nguyên liệu lô 10 món = 1 linh thạch; tỉ lệ rơi theo hạng
      (30% / 45% / 9%); RNG murmur3.
- [x] Nhân lại thang tu vi cũ: thú ×5, tà tu ×5, thưởng truyện chương 1 (30 → 930,
      8 → 250) — sửa `game/chapters/chuong1.json`, chép sang `docs/game/du-lieu/`.
- [x] Test hai bản viết lại theo cơ chế mới (bỏ `ngay_con`, kiểm tuổi/thọ/tọa hóa).
- **Lệnh đo:** `node game/_test_engine.js` (335/0) · `python3 game/_test_api.py` (594/0) ·
      `python3 tools/dong_bo_du_lieu.py --check`

## ✅ XONG 2026-12-12 — Tách nhánh thua và nhánh rút lui (c2_p10)

- [x] `tran_dau` ở c2_p10: `thua: c2_p11b`, `rut_lui: c2_p10b_thua` (đã đồng bộ sang
      `docs/game/du-lieu/chuong2.json`).
- [x] `engine.js` + `engine.py`: `rut_lui_den`, `tl_tran_tiep("di")` rẽ đúng 2 nhánh,
      thông báo/nhật ký tách lời, `co_the_rut` tính cả nhánh rút lui, `kiem_chuong` kiểm khoá mới.
- [x] Banner `play.html` đã đúng ngữ cảnh (rút lui: "Đã rút lui an toàn!"), không phải sửa.
- [x] Test 2 nhánh trong `_test_api.py` và `_test_engine.js`.
- **Lệnh đo:** `node game/_test_engine.js` · `python3 game/_test_api.py` ·
      `python3 tools/dong_bo_du_lieu.py --check`

## ✅ XONG 2026-12-12 — Khung trống + sprite toàn thân lao tới/rung

- [x] Khung sàn Bát Quái trống 672×1451; thêm `nv_nguoi_choi_san.png` (770×936),
      `nv_ta_tu_san.png` (796×817) nền trong suốt.
- [x] `.sprite` top 38.5% / cao 26.5%; `.sprite img` contain + drop-shadow, bỏ mask
      và mix-blend-mode. Avatar bán thân vẫn `cover / 50% 18%`.
- [x] Ảnh nhỏ + dấu `?v=` (`v=b84009e092`), `--kiem-tra` 0 chỗ lệch / 78 ảnh.
- **Lệnh đo:** `node game/_test_engine.js` · `python3 game/_test_api.py` ·
      `python3 tools/dong_bo_du_lieu.py --check` · `python3 tools/tao_anh_nho.py --kiem-tra`

## ✅ XONG 2026-12-12 — Thay 3 ảnh gốc màn chiến đấu

- [x] Khung `chien_dau_khung.jpg` 672×1451, 2 avatar 864×1152 nền trong suốt (ảnh gốc
      tải từ Drive — bản đính kèm trong chat chỉ là ảnh thu nhỏ).
- [x] Tạo lại ảnh nhỏ + dấu `?v=` (`v=a268ba6ac5`), `--kiem-tra` 0 chỗ lệch.
- [x] CSS `.f-ava img` → `object-fit: cover; object-position: 50% 18%`.
- **Lệnh đo:** `node game/_test_engine.js` · `python3 game/_test_api.py` ·
      `python3 tools/dong_bo_du_lieu.py --check` · `python3 tools/tao_anh_nho.py --kiem-tra`

## ✅ XONG 2026-12-12 — Trả avatar về thẻ, sàn Bát Quái chỉ còn ảnh nền

- [x] Khôi phục `.f-ava` trong 2 thẻ: Avatar + Tên + Cảnh giới + 3 thanh.
- [x] Bỏ 2 `<img>` trong `.sprite.mc` / `.sprite.en` (ảnh nền đã vẽ sẵn 2 nhân vật),
      giữ 2 div rỗng làm mốc cho `.dmg-float`; xoá CSS `.sprite img` thừa.
- **Lệnh đo:** `node game/_test_engine.js` · `python3 game/_test_api.py` ·
      `python3 tools/dong_bo_du_lieu.py --check`

## ✅ XONG 2026-12-12 — Thẻ chiến đấu gọn + hiệu ứng đòn đánh

- [x] Bỏ 2 khối `.f-ava` trong thẻ thông số: chỉ còn Tên + Cảnh giới + 3 thanh.
- [x] Hiệu ứng lao tới 150ms → rung 340ms theo `don_hiep`, khoá theo hiệp + nhật ký,
      địch trễ 220ms khi cả hai cùng đánh (trước đây lớp gắn sẵn nên không chạy).
- [x] `c2_p10b` lựa chọn 2 đổi câu chữ (vẫn → `c2_p11b`), đồng bộ 2 tệp dữ liệu.
- **Lệnh đo:** `node game/_test_engine.js` · `python3 game/_test_api.py` ·
      `python3 tools/dong_bo_du_lieu.py --check`

## ✅ XONG 2026-12-12 — Nhận bàn giao 3 đầu việc

- [x] **Giao diện chiến đấu v6**: thay CSS `.tran-*` → `.tran-board` + viết lại
      `tlManTranTruyen(t, nav)` theo đúng chữ ký/engine hiện tại (bản giao viết
      không tham số + `render()` — không khớp repo). Harness 21 điều kiện đạt.
- [x] **Hiệu ứng nền "Vào game"**: đã có sẵn trong repo (2 lớp nhân vật, vòng trận
      pháp, linh khí, canvas `#biaFxCanvas`) — chỉ kiểm, không sửa.
- [x] **Mạch `c2_p10a`/`c2_p10b`**: p10a → `c2_p11a`; p10b thêm nhánh "do dự" →
      `c2_p11b`; thêm 2 đoạn mới, chương 2 = 28 đoạn, hai tệp dữ liệu giống hệt.
- [x] **2 prompt mới**: Xưởng 70 cảnh (chương 2 = 28 prompt), thư viện 76 mục.
- [x] Nhãn số prompt trong Xưởng đếm động (42 / 28) thay vì viết cứng.
- **Lệnh đo:** `python3 tools/dong_bo_du_lieu.py --check` ·
      `python3 game/_test_api.py` · `node game/_test_engine.js` ·
      `grep -c bc_c2_p11a_chia_chien_loi docs/xuong/index.html`

## ✅ XONG 2026-12-12 — Xưởng ảnh có lại cảnh `c2_p10`

- [x] Thêm `bc_c2_p10_tran_a` vào `SCENES` + nhóm `c2-co-duyen-2` (thiếu vì danh
      sách khai tay, tệp này có ảnh sẵn từ trước nên không ai khai).
- [x] Dựng lại Xưởng: **68 cảnh**, `docs/xuong/index.html` có `bc_c2_p10_tran_a`.
- [x] Mục **BM** trong `_test_api.py` canh ảnh truyện ↔ cảnh Xưởng cho **mọi
      chương**, không chờ chương 2 viết xong (mục S cũ bị bỏ qua nên lọt lỗi này).
- **Lệnh đo:** `grep -c bc_c2_p10_tran_a docs/xuong/index.html` → **8**.

## ✅ XONG 2026-12-12 — Ảnh cảnh hết mờ (hiện bản nhỏ rồi thay bản gốc)

- [x] Đo nguyên nhân: khung ~330 CSS px × 3 = 990 điểm ảnh, bản nhỏ 300px phóng
      3,3 lần → độ nét 123 so với 518 của ảnh gốc (kém 4,2 lần).
- [x] Loại phương án bản nhỏ 900px: encode lại **nặng hơn** gốc (164 KB so với
      156 KB ở q82; q70 vẫn 139 KB).
- [x] `datAnhNho`: hiện bản nhỏ ngay, tải ngầm ảnh gốc, `tam.onload` xong thì thay
      → ảnh cuối luôn là bản gốc 900px.
- **Lệnh đo:** `grep -c "tam.onload" docs/game/play.html` → **1**.

## ✅ XONG 2026-12-12 — Ảnh nhỏ `nho/` đồng bộ + `?v=` chống cache

- [x] `tools/tao_anh_nho.py`: tạo lại 74/74 bản nhỏ từ ảnh gốc (`--tat-ca`,
      `--kiem-tra`, `--don-dep`); dọn 2 bản mồ côi.
- [x] `xuong-anh.yml`: bước "Tạo lại ảnh nhỏ cho ảnh cảnh (nho/)" sau khi xử lý ảnh
      (và trong nhánh dựng lại khi rebase xung đột).
- [x] `docs/assets/anh-phien-ban.json`: dấu `v` + dấu vân tay từng ảnh gốc
      (không dùng giờ sửa tệp — clone mới cho mọi tệp cùng giờ).
- [x] `play.html`: `coV()` gắn `?v=` cho bản nhỏ và bản gốc (nạp `no-store`).
- **Lệnh đo:** `python3 tools/tao_anh_nho.py --kiem-tra` → `0 chỗ lệch / 74 ảnh gốc`.

## ✅ XONG 2026-12-12 — Xưởng: hết treo "⏳ Bot đang xử lý", chọn lại được ảnh

- [x] Workflow bỏ lượt `kho-tam-*` chưa có `_xong.json` — mỗi lần gửi chỉ chạy 1 lượt.
- [x] Bước commit không nuốt lỗi: abort rebase, giữ ảnh, dựng lại trên `origin/main`,
      hết 5 lượt thì `exit 1` (CI đỏ thật).
- [x] `inp.value=''` nằm trong `finally`; thêm cờ `dangGui` chống gửi trùng.
- [x] 401 → báo dán token mới; 403/429/mất mạng → cảnh báo + giãn nhịp 30s.
- [x] Bot lỗi (`failure`/`cancelled`) → báo ngay trên thẻ, không bắt chờ 10 phút.
- **Lệnh đo:** `grep -c "chua_xong" .github/workflows/xuong-anh.yml` ra **10**;
  `grep -c "phanLoaiLoi" tools/build_xuong.py` ra **5**.

## ✅ XONG 2026-12-11 — Màn "Vào game" có hiệu ứng Cách 1 (CSS + Canvas)

- [x] Hai nửa ảnh tách bằng `mask-image`, mỗi bên thở + nghiêng theo con trỏ.
- [x] Vòng thiên đạo xoay, khớp vầng hào quang trong ảnh (tâm 50% / 18%, rộng 44%).
- [x] Quầng sáng ở ấn quyết (30,8% / 49,1%) và ngọc bội (19,5% / 72,8%), đo từ ảnh thật.
- [x] Hạt linh khí trên canvas; tôn trọng "giảm chuyển động".
- [x] Khung 9:16 giữ toạ độ dính chặt vào ảnh ở mọi tỉ lệ màn hình.
- [ ] Màn **ngang**: vầng hào quang + ngọc bội bị cắt nên hiệu ứng không hiện — chờ sếp
      quyết có đặt vị trí riêng cho màn rộng hay không.
- **Lệnh đo:** `grep -c 'bia-celestial-ring' docs/game/play.html` ra **2** (CSS + HTML).

## ✅ XONG 2026-12-11 — Đóng tab vẫn báo kết quả khi mở lại

- [x] Gửi ảnh xong ghi vào bộ nhớ trình duyệt (mã ảnh + sha cũ + giờ gửi).
- [x] Mở lại Xưởng: tự kiểm, hiện khung `🔔 N ảnh gửi lúc … đã vào game` ở đầu trang.
- [x] Quá 15 phút chưa vào thì hiện vàng để biết mà xem lại bot.
- **Lệnh đo:** `grep -c 'id="nhac-cho"' docs/xuong/index.html` ra **1**.

## ✅ XONG 2026-12-11 — Xưởng tự báo "đã vào game" (không phải bấm Kiểm tra)

- [x] Gửi ảnh xong, trang tự hỏi GitHub mỗi 10 giây; thấy ảnh mới là tự hiện ✅ + ảnh.
- [x] Áp cho cả Xưởng ảnh và Xưởng video; gửi theo nhóm cũng tự báo từng thẻ.
- [x] Nút 🔄 Kiểm tra giữ lại làm dự phòng; quá 10 phút mới phải bấm.
- **Lệnh đo:** `grep -c "async function theoDoiMot" docs/xuong/index.html` ra **1**.

## ✅ XONG 2026-12-11 — 4 ảnh mẫu mới đã thật sự lên game

- [x] Tìm ra vì sao up ảnh mà game vẫn ảnh cũ: bot commit `[skip ci]` + job `deploy`
      trong `xuong-anh.yml` hỏng ngay (2 giây, không runner).
- [x] Bỏ job `deploy`, thay bằng `gh workflow run pages.yml --ref main`; thêm mục test **WF**.
- [x] Đã đẩy 4 ảnh đang chờ: md5 repo = md5 live cho cả 4.
- **Lệnh đo:** `md5sum docs/assets/scene/nv_tuyet_co_mau.jpg` phải trùng `curl -s <url ảnh> | md5sum`.

## ✅ XONG 2026-12-11 — Site 404 vì repo bị chuyển Private

- [x] Tìm ra nguyên nhân: repo Private → GitHub gỡ Pages (không phải lỗi code).
- [x] Sếp đưa repo về Public + bật lại Pages (Source: GitHub Actions).
- [x] Deploy lại thành công; 5 đường dẫn chính trả 200; `c2-…txt` đúng 25 mục.
- **Lệnh đo:** `curl -o /dev/null -w "%{http_code}" https://huuducbkb.github.io/game-hong-duc-lam/xuong/` ra **200**.
- **Nhớ:** thấy 404 thì kiểm repo còn Public trước tiên.

## 🔴 ĐANG LÀM — Vẽ lại 71 ảnh theo phong cách 2D giàu chi tiết (2026-12-21)

Sếp chốt ảnh mẫu mới và yêu cầu đổi **toàn bộ** prompt trong Xưởng ảnh theo ảnh mẫu đó.

- [x] `tools_server.py` — `STYLE_MOI` giữ nguyên văn phong cách mới; `STYLE_GOC` và
      `MAU_GOC` cùng trỏ về `STYLE_MOI`; thêm `la_anh_giao_dien()`, cập nhật `KHUNG_HINH`.
- [x] 4 prompt cảnh mẫu (`bc_san_sau_luyen_dem`, `bc_san_tap_cai_lai`,
      `bc_san_sau_anh_sang`, `bc_san_sau_chon_lai`) viết lại theo phong cách mới.
- [x] 7 ảnh giao diện dùng **cùng khối phong cách mới**, không nối khung ảnh truyện.
- [x] DISTINCTNESS cho người chơi, Hàn Lập, Tuyết Cơ — chữa lỗi hai nhân vật nam ra
      cùng một khuôn mặt.
- [x] Xoá 40 ảnh Chương 1; giữ 3 tệp tham chiếu Boba đang dùng
      (`nv_chinh_mau.jpg`, `nv_tuyet_co.jpg`, `nv_han_lap_gap.jpg`).
- [x] Vá nút ⬇︎ xuống cuối trang ở cả 3 xưởng (đổi sang `window.scrollTo`).
- [ ] Vẽ 4 ảnh mẫu mới → gửi lên Xưởng (Boba đổi sang ảnh tham chiếu mới).
- [ ] Vẽ 42 ảnh Chương 1 + 25 ảnh Chương 2 theo prompt mới.
- **Lệnh đo:** `grep -c "^[0-9]\+\. " docs/xuong/txt/c1-nguyen-van-tung-anh.txt` phải ra **42**;
  `grep -c "^[0-9]\+\. " docs/xuong/txt/c2-nguyen-van-tung-anh.txt` phải ra **25**;
  `grep -c "Richly detailed 2D eastern fantasy" docs/xuong/txt/c2-nguyen-van-tung-anh.txt` phải ra **1** (khối style in một lần).

## ✅ XONG 2026-12-11 — Xuất bản gộp prompt ra .txt

- [x] `docs/xuong/txt/c1-nguyen-van-tung-anh.txt` (42 prompt) và
      `c2-nguyen-van-tung-anh.txt` (25 prompt), sinh tự động trong `build_va_ghi()`.
- [x] 3 ảnh tham chiếu trả 200 trên GitHub Pages.
- **Lệnh đo:** `grep -c "^[0-9]\+\. " docs/xuong/txt/c2-nguyen-van-tung-anh.txt` ra **25**.

## ✅ XONG 2026-12-11 — Đủ 4 ảnh mẫu tham chiếu

- [x] Ảnh mẫu còn **4**: người chơi, Hàn Lập, Tuyết Cơ, Ngọc cốt (xoá Hùng Bá, Mạc Đại Phu).
- [x] Mỗi ảnh mẫu có **prompt vẽ lại** + **ô gửi ảnh mới** ngay trong thẻ.
- [x] 8 nhóm Chương 2 đã gắn ảnh mẫu đính kèm.
- [x] Nút nổi **⬆︎ lên đầu / ⬇︎ xuống cuối** ở cả 3 xưởng.
- [x] Đã vẽ + gửi đủ `nv_han_lap_mau`, `nv_tuyet_co_mau`, `vt_ngoc_cot_mau`.
- **Lệnh đo:** `ls docs/assets/scene/*_mau.jpg | wc -l` ra **4**.

## 🔴 ĐANG LÀM — Chương 2 còn thiếu 25 ảnh (prompt đã xong, chờ vẽ)

- [x] `tools/xuong_chuong2.py` — 24 cảnh, mỗi cảnh một đoạn, prompt theo `STYLE_MAU`.
- [x] `tools_server.py` — nạp module, thêm phần **Chương 2 · Tiểu hội Thái Nam Sơn Cốc**,
      đánh số `H.1…H.24`; `docs/xuong/index.html` sinh lại.
- [ ] Gửi 24 prompt cho AI ngoài, nhận ảnh (3 ảnh/lượt), upload vào Xưởng.
- [x] Khai `hinh_anh` cho `c2_p10b_thua` (`bc_c2_p10b_thua.jpg`) — Chương 2 đủ **25 cảnh**.
- **Lệnh đo khi xong:** `ls docs/assets/scene/bc_c2_p*.jpg | wc -l` phải ra **26**
  (25 cảnh khai trong truyện + `bc_c2_p10_tran_a.jpg` đã có).


## ✅ XONG 2026-12-11 — Bỏ hẳn mục "Trận Tà tu" khỏi Xưởng

- [x] `tools_server.py` — xoá phần `c2-tran-ta-tu`, 2 nhóm cảnh
      (`g-c2-tran-ta-tu`, `g-c2-tran-lien`), 3 asset (2 avatar + tranh liền A),
      2 dòng tên ảnh mẫu và đoạn đặc cách gán `c2_p10`.
- [x] `game/_test_api.py` — xoá 4 phép kiểm của mục này và 2 ngoại lệ trong
      phép kiểm cảnh Chương 2.
- [x] Xoá `docs/game/tran-demo.html` (trang demo chết, không link ở đâu).
- [x] **Giữ** 3 file ảnh trong `docs/assets/scene/` và code màn trận trong
      `docs/play.html` — game vẫn dùng 2 avatar làm chân dung hai bên.
- [x] Sinh lại `docs/xuong/index.html`: **0** chữ "Trận Tà tu".
- [x] Test: JS **326/326**, API **534/534**.

## ✅ XONG 2026-12-07 — Hiện mã đoạn cuối mỗi đoạn truyện

- [x] `docs/game/play.html` — nhãn `.ma-doan` ở cuối đoạn, trên nút lựa chọn;
      chữ nhỏ, mờ, canh giữa. Màn kết hiện **“Chương N · kết”**.
- [x] Chương 1: **45 đoạn**, Chương 2: **25 đoạn** — tất cả đã có mã, không trùng;
      không phải đặt mã mới.
- [x] Test: JS **260/260**, API **465/465**.
- [x] Trình duyệt: thấy `c1_p01` và `c2_p01` đúng vị trí.

## ✅ XONG 2026-12-07 — Giảm chi phí: Đả tọa 1 ngày, Đi chợ 0 ngày

- [x] `game/engine.py`, `docs/game/engine.js` — `da_toa`: **3 → 1 ngày**;
      `cho`: **1 → 0 ngày**. Các việc khác giữ nguyên.
- [x] `docs/game/play.html` — việc 0 ngày hiện **“Không tốn ngày”**;
      màn chợ hiện **“Không tốn ngày · giá”** cho mua và bán.
- [x] Test: JS **260/260**, API **458/458**; có kiểm tra mua/bán không đổi ngày.
- [x] Trình duyệt: Đả tọa một lần 30 → 29 ngày; màn chợ ghi “Không tốn ngày”.

## ✅ XONG 2026-12-07 — Động phủ mở ngay đầu Chương 2, bỏ hẳn Dò la

- [x] `game/chapters/chuong1.json` — xoá `"mo_tu_luyen": true` khỏi `c1_p13`;
      Chương 1 không còn đoạn nào mở động phủ.
- [x] `game/chapters/chuong2.json` — chuyển cổng mở từ `c2_p12` về `c2_p01`;
      đổi câu mô tả “dò la tin tức” thành “sắp xếp chiến lợi phẩm”.
- [x] `game/engine.py`, `docs/game/engine.js` — bỏ `do_la`, `tl_do_la`,
      `TL_TIN`, `tin_da_biet`, khoá `tin`/`co_tin`; còn **4 việc**.
- [x] `docs/game/play.html` — bỏ màn Dò la, nút Dò la, mục “Tin đã biết”;
      thêm dòng nhắc một lần khi vào Chương 2, có nút ×, tự tắt sau 5 giây.
- [x] `game_server.py` — bỏ hành động `do_la` khỏi `/api/tu_luyen`.
- [x] Bản lưu cũ ở Chương 1: nạp lên tự đóng `mo_tu_luyen` và `trong_dong`;
      bản lưu Chương 2 vẫn giữ cổng mở.
- [x] Đồng bộ `docs/game/du-lieu/chuong1.json`, `chuong2.json`.
- [x] Test: JS **256/256**, API **453/453**; dữ liệu Chương 1 **0** đoạn mở,
      Chương 2 đúng **1** đoạn `c2_p01`.

## 🔴 ĐANG LÀM — Đăng đoạn sửa thẳng lên GitHub

- [x] `docs/game/play.html` — mục **Đăng truyện lên GitHub** trong ⚙️ Cài đặt:
      ô token fine-grained, ẩn/hiện, Lưu & kiểm tra, Xoá token, trạng thái.
- [x] Token lưu `localStorage` khoá `hdttl_gh_token`; mở lại Cài đặt thấy
      “Đã lưu token — để trống nếu không đổi”.
- [x] **Lưu đoạn** mở hộp xem trước: bản trên GitHub / bản mới; nút Đăng,
      Quay lại sửa, Chỉ lưu trên máy.
- [x] Commit qua Git Data API ghi **cả hai** file nguồn + web trong một commit;
      thay đúng chuỗi `ke`, không định dạng lại cả file.
- [x] Chống ghi đè: so raw JSON lúc mở trang + so `ref` trước khi PATCH.
- [x] Chờ Pages tối đa 3 phút, báo **✅ Web đã cập nhật**; quá hạn có
      **Kiểm tra lại**.
- [x] Test: JS **255/255**, API **447/447**; token giả báo 401 đúng; thử commit
      API trên nhánh tạm rồi xoá nhánh.
- [ ] **Sếp dán token thật** vào ⚙️ Cài đặt rồi đăng thử một đoạn. Lệnh đo:
      bấm **Lưu đoạn** → **Đăng lên GitHub** → thấy commit trên GitHub, chờ
      **Web đã cập nhật**, tải lại game thấy đoạn mới.

## ✅ XONG 2026-12-06 — Nút sửa đoạn trong game

- [x] `docs/game/play.html` — mỗi cảnh có nút nhỏ **✎ Sửa đoạn**; mở hộp thoại
      hiện sẵn toàn bộ đoạn, dán đè rồi **Lưu đoạn**.
- [x] Bản sửa lưu `localStorage` khoá `hdttl_sua_doan` theo `chuong:doan_id`;
      tải lại trang vẫn còn, nút đổi thành **✎ Đã sửa**.
- [x] `hienThi()` áp bản sửa sau AI; `keBangAI()` bỏ qua đoạn đã sửa.
- [x] Có **Về bản gốc** để xoá bản sửa của đúng đoạn đó.
- [x] Xuất file save mang `sua_doan`; nhập file save khôi phục lại.
- [x] `AGENTS.md` ghi quy ước; không sửa JSON nguồn (bản sửa chỉ trên máy).
- [x] Test: JS **255/255**, API **440/440**; thử lưu/tải lại/xoá trên trình duyệt thật.

## ✅ XONG 2026-12-06 — Thay đoạn `c2_p11`

- [x] `game/chapters/chuong2.json` — thay `ke` của `c2_p11` bằng bản mới; giữ
      `id`, `npc`, `lua_chon`, `hinh_anh`.
- [x] `docs/game/du-lieu/chuong2.json` — đồng bộ lại.
- [x] Đo: cũ **1.177** ký tự → mới **3.698** ký tự, **17 đoạn**.
- [x] Lựa chọn duy nhất `c2_p12` vẫn giữ nguyên.
- [x] Test: JS **255/255**, API **440/440**.

## ✅ XONG 2026-12-06 — Thay lại `c2_p02a` (bản main có bản cũ)

- [x] `game/chapters/chuong2.json` — thay lại `c2_p02a` bằng bản mới; giữ nguyên
      `id`, `npc`, `lua_chon`, `hinh_anh`.
- [x] `docs/game/du-lieu/chuong2.json` — đồng bộ lại.
- [x] Giữ nguyên các sửa khác của sếp ở Chương 1 / Chương 2.
- [x] Đo: bản cũ **2.303** ký tự → mới **8.221** ký tự, **38 đoạn**.
- [x] Test: JS **255/255**, API **440/440**.

## ✅ XONG 2026-12-06 — Thay đoạn `c2_p02a`

- [x] `game/chapters/chuong2.json` — thay `ke` của `c2_p02a` bằng đoạn mới; giữ nguyên
      `id`, `npc`, `lua_chon`, `hinh_anh`.
- [x] `docs/game/du-lieu/chuong2.json` — đồng bộ bằng `tools/dong_bo_du_lieu.py`.
- [x] Đo: cũ **2.698** ký tự → mới **8.221** ký tự, **38 đoạn**; câu cũ đã hết.
- [x] Test: JS **255/255**, API **440/440**.
- [x] Lưu ý: `tools/chuong2/` chưa có cụm `p01–p04`; đừng chạy `tao_chuong2.py` kẻo ghi đè.

## ✅ XONG 2026-12-06 — Hàn Lập + bỏ hồ sơ Mạc Đại Phu/Kiếm Linh

- [x] `game/tinh_cach.json` — Hàn Lập: điềm đạm, lợi ích trên hết, cẩn thận, không khoe
      khoang, không cuồng sát nhưng không lương thiện. 7 tính cách, 5 cách nói.
- [x] Xoá hồ sơ **Mạc Đại Phu** và **Hồng Trần (Kiếm Linh)**; còn 2 hồ sơ.
- [x] `game/GIONG_NPC.md` — Hàn Lập “điềm đạm, ít lộ cảm xúc”; giữ giọng cũ cho cảnh cũ.
- [x] `AGENTS.md` + `tai-lieu/20-TIEU-CHI.md` — ghi hồ sơ mới, bỏ câu Hồng Trần.
- [x] `game/_test_api.py` — kỳ vọng 2 hồ sơ, bỏ kiểm Hồng Trần.
- [x] `docs/game/du-lieu/tinh_cach.json` — đồng bộ; `tools/dong_bo_du_lieu.py --check` OK.
- [x] Giữ nguyên Chương 2; sếp tự sửa cốt truyện.
- [x] Test: JS **255/255**, API **440/440**.

## ✅ XONG 2026-12-06 — Chốt hồ sơ Tuyết Cơ

- [x] `game/tinh_cach.json` — Tuyết Cơ: lẳng lơ, đùa giỡn, ngọt ngào ma mị kiểu kỹ nữ
      dụ dỗ; lả lơi có chủ đích, không buông thả; khi dạy/chiến đấu mới lạnh.
      6 tính cách, 5 cách nói, 4 câu cửa miệng.
- [x] `game/GIONG_NPC.md` — giọng nền ngọt/trêu; thêm biến thể “dẫn dụ, thử lòng”.
- [x] `AGENTS.md` — mục hồ sơ Tuyết Cơ để phiên sau không viết sai.
- [x] `tai-lieu/20-TIEU-CHI.md` — sửa tiêu chí 15 còn ghi hồ sơ cũ.
- [x] `docs/game/du-lieu/tinh_cach.json` — đồng bộ; `tools/dong_bo_du_lieu.py --check` OK.
- [x] Giữ nguyên Chương 2; sếp tự sửa cốt truyện.
- [x] Test: JS **255/255**, API **440/440**.

## ✅ XONG 2026-12-05 — Dọn kho và chặn lỗi lặp lại

- [x] Sửa 10 bài kiểm tra cũ trong `game/_test_engine.js`; JS **255/255**.
- [x] `tools/dong_bo_du_lieu.py` + bước chép trong `pages.yml`; md5 bốn tệp dữ liệu khớp.
- [x] `.github/workflows/kiem-thu.yml` — tự chạy khi lưu thay đổi.
- [x] Bỏ `assets/` (149 tệp trùng) và 4 ảnh tạm `.agent_tmp/`.
- [x] Máy chủ và xưởng ảnh chỉ ghi/đọc `docs/assets/`; đã thử `/game` và ảnh trả 200.
- [x] Dùng 72 ảnh thu nhỏ; thêm 2 ảnh còn thiếu; bấm ảnh mới tải ảnh gốc.
- [x] Chuyển `docs/nhap` và `docs/luu-tru/ban-thao` ra `tai-lieu/`; vẫn đủ 6 link bàn giao.
- [x] `tools/bao_cao_dung_luong.py` — báo tệp nặng nhất.
- [x] Ghi chú `SPEC.md` phần công nghệ đã cũ.
- [x] `game/_test_api.py` — bỏ đường dẫn ghi cứng, chỉ kiểm `docs/assets/`; máy tự chạy
      giờ chạy cả bộ kiểm tra máy chủ (432 đạt / 0 hỏng sau commit).
- [x] **Chặn hộp nhận file thô**: `.gitignore` bỏ qua `xuong-inbox/` và
      `xuong-am-inbox/`, chỉ giữ README/.gitkeep; README đóng cách tải trực tiếp,
      chỉ dùng Issue; chỉ lưu bản cuối vào `docs/assets/`.
- [x] **Xưởng ảnh và Xưởng âm thanh gửi qua Issue**: nút gửi mở Issue điền sẵn mã;
      không còn `PUT` vào `xuong-inbox`/`xuong-am-inbox`; token chỉ để kiểm tra.
- [x] **Xưởng video gửi qua Issue + Release**: ảnh trailer `v01`…`v14` mở Issue
      `mã-ảnh`; video intro mở trang tạo Release, `nen-video.yml` tự nén và đưa vào
      game. Bỏ hết `input type=file`, `PUT` vào `xuong-inbox`/`xuong-video-inbox`;
      `xuong-video-inbox/` đã bị `.gitignore` chặn.
- [x] **Xoá hẳn nhánh tán tu khỏi Xưởng ảnh + Xưởng âm thanh**: xoá 78 tệp ảnh/tiếng
      cũ; Xưởng ảnh còn 49 thẻ, Xưởng âm thanh còn 42 cảnh; thêm bộ lọc tự đọc truyện
      hiện tại để lần sau xoá nhánh truyện là Xưởng tự bỏ theo.
      Đã xoá 26 prompt cũ khỏi `game/prompt_am.py`, 26 cảnh + 3 nhóm cũ khỏi
      `game/du_lieu_am.py`, 26 ảnh + 12 nhóm cũ khỏi `tools_server.py`, và 10 mục
      lịch sử riêng (kèm 2 mục con) của nhánh khỏi hai tài liệu bàn giao.
      Đã đẩy `main`; kiểm live: 49 thẻ ảnh / 42 cảnh tiếng, không còn chữ “tán tu”.
- [ ] **Dọn 542 MB lịch sử cũ**: chỉ làm được bằng viết lại lịch sử, cần sao lưu và
      đổi mã mọi lần lưu. Chưa làm; chờ sếp chốt.

- [x] **Một giao diện `play.html`** — sếp chốt **hướng B (2026-12-05)**. Máy chủ phục vụ
      `docs/game/play.html` tại `/game/`; `/game` chuyển hướng sang `/game/`; xoá
      `game/play.html`. Thêm 3 bài kiểm máy chủ; API **432/0**; đã chơi thử trên trình duyệt.
- [ ] **Chuyển file nặng sang kho riêng** — mới có báo cáo. `intro.mp4` nặng 13,6 MB.
      Cách này chỉ chặn phình thêm; giảm lịch sử cũ cần viết lại lịch sử (chưa được phép).
- [x] **Chương 2 — thêm thoại + mở rộng cảnh**: 22/22 đoạn có thoại; 4.573 từ,
      265 câu, 143 lượt thoại; mở rộng song tu (`c2_p02a`, `c2_p12`) và chiến đấu
      (`c2_p08`, `c2_p10a`, `c2_p10b`, `c2_p11`); 0 câu trùng nguyên văn.
- [x] **Link thử Chương 2 hạn 5 ngày**: `docs/game/thu-chuong2-7k3m9q.html` mở
      thẳng `c2_p01`, tên Hồng Đức, giữ ván cũ; hết hạn cuối **11/12/2026**.
      Lịch `xoa-link-thu-ch2.yml` xoá trang + chính nó lúc **00:10 12/12/2026**.
      Mở kèm `?khoi_phuc=1` để lấy lại ván trước khi thử.
- [ ] **Chương 2**: JSON hiện có 22 đoạn (commit `cc4d7f03`, `3ce2892e`), test chạy qua.
      Kế hoạch cũ ghi 36+ đoạn, nên chưa coi là xong nội dung; đọc `CO-2-CHUONG2.md` trước.

## 🚧 ĐANG LÀM 2026-11-17 — Viết Chương 2 theo cụm 4 đoạn

Sếp chốt: mỗi lượt viết **4 đoạn/nhánh**, duyệt xong mới làm tiếp.

- [x] **Canon: chỉ MỘT tấm Thăng Tiên Lệnh**, trong túi Kim Quang Thượng Nhân.
      Sửa 5 chỗ đang nói sai: `CANON-THAI-NAM.md` (dòng 24/40/43/86), `AGENTS.md:551`,
      `engine.py:741`, `engine.js:421` ("ba tấm" → "một tấm").
- [x] Xoá `tools/viet_dot1.py` — sinh 4 lối kết **có hảo hữu**; chương 2 chỉ còn
      **2 lối kết, đều tử địch**.
- [x] `tools/tao_chuong2.py` — ghi **cả hai** nguồn một lần (Two-source).
- [x] `tools/kiem_cum_chuong2.py` — 16 phép kiểm/cụm, đã chứng minh bắt được 7/7
      lỗi cố tình cài vào.
- [x] **Cụm 1 nhánh Tán tu** `c2_d01`–`c2_d04` (`tools/chuong2/cum_d01_d04.py`):
      rời trấn, kiếm linh chỉ hướng nam, quán nước nghe chuyện Thái Nam.
      Cụm sạch **16/0**.
- [x] **Sếp chốt (B) 2026-11-17: 2 lối kết mỗi nhánh, cả hai tử địch.** Đã sửa
      `CO-2-CHUONG2.md` (mục đầu, ma trận, chặng 6, nhánh P, thứ tự thi công) và
      `AGENTS.md`. Bỏ `da_noi_sach` khỏi điều kiện rẽ nhánh.
- [x] **Đồng bộ tên chương 2** về **"Tiểu hội Thái Nam Sơn Cốc"** — khớp câu cuối
      chương 1. Sửa `tools/tao_chuong2.py`, sinh lại hai JSON (md5 `1f74259b`),
      test JS đổi thành "khớp câu cuối chương 1".
- [x] **Token GitHub: KHÔNG hết hạn.** `git credential fill` trả token 40 ký tự còn
      tốt — API trả HTTP 200, login `huuducbkb`, quyền `push`+`admin`. Kết luận
      "hết hạn" trước đó là sai (chỉ thử biến môi trường).
- [x] **Đã gộp nhánh**: rebase `main` lên `origin/main`, sạch, không xung đột.
      Nhánh dự phòng `backup-truoc-gop`. **Chưa đẩy** — chờ sếp cho phép.
- [ ] **CHỜ SẾP CHỐT**: `chuong2.json` chưa sinh được vì `engine.kiem_chuong()`
      từ chối chương có đích trỏ vào hồi chưa viết (đuôi cụm 1 trỏ `c2_d05`/`c2_d06`,
      và `doan_dau_theo_nhom` cần `c2_p01`). Hai cách:
      (a) viết đủ 36 đoạn một nhánh rồi mới sinh file — an toàn, nhưng sếp không
      duyệt được từng cụm; (b) cho đuôi cụm chưa xong trỏ `__ket_thuc__` tạm.
- [ ] Cụm 2 nhánh D (`c2_d05`–`c2_d08`): tới Thái Nam Cốc, cổng chặn lệnh bài.
- [ ] Cụm 3 nhánh D (`c2_d09`–`c2_d12`): **đo linh căn** (sếp chốt: để ở cụm 3),
      Vạn Tiểu Sơn giảng linh thạch, mua **Huyền Thiết Đao** 12 linh thạch.
- [ ] 6 cụm còn lại nhánh D + 9 cụm nhánh P.
- [ ] Sửa 15 khối test Python + 5 khối JS đang đòi nội dung chương 2 cũ (đòi ảnh,
      đòi 4 lối kết có hảo hữu).

---

## ✅ XONG 2026-11-17 — Gỡ Chương 2 khỏi dự án

Sếp yêu cầu gỡ Chương 2: xoá dữ liệu + nội dung, giữ game và test chạy được chỉ với Chương 1.

- [x] Xoá 9 tệp: `chuong2.json` (dev + web), 4 tệp bản thảo, 3 trang nháp.
- [x] `game/_test_api.py` + `game/_test_engine.js`: khối kiểm **nội dung** Chương 2 → bỏ qua;
      khối kiểm **cơ chế** vẫn chạy nhờ một chương 2 rỗng nạp tạm (`__c2_tam`).
- [x] `xuong_tu_dong.py`: `CHUONG_FILES` lọc theo tệp có thật — sửa lỗi `/luu_loat` trả 500.
- [x] `tools/tao_so_do_cot_truyen.py`: chịu thiếu chương, sinh lại trang sơ đồ chỉ còn Chương 1.
- [x] Đo: JS **333/0** · Python **517/0**.
- [x] Sếp chốt **xoá** 3 trang báo cáo tĩnh cũ + `tools/tao_bao_cao_ban_dong_hanh.py`;
      dọn 3 thẻ card chết và 1 link gãy trong `docs/nhap/index.html` (**0 link gãy**).
- [x] `tools/tao_so_do_cot_truyen.py`: chương không có đoạn thì bỏ hẳn mục, không in
      tiêu đề trống.

---

## 🚧 ĐANG LÀM 2026-11-17 — Viết lại chương 2 (6 đợt, sếp duyệt đề xuất)

Sếp chốt: bắt đầu viết, **viết cả hai nhánh cho xong** · duyệt đề xuất của agent.
Duyệt luôn 2 câu còn treo: **câu 3 = Hướng A** (sổ tay Mạc Đại Phu: 17 tên,
14 gạch, 3 trắng) · **câu 4 = viết lại phía P** cho 13 cặp trùng, giữ D làm chuẩn.

- [x] **Đợt 1** — nhánh D: đoạn giao `c2_d_doi_dau` + 4 lối kết + `c2_d_bo_di`
- [x] Đợt 1 — engine: tách `TL_HAN_LAP` thành `TL_HAN_LAP_D` / `TL_HAN_LAP_P`,
      đổi `he: "moc"` → `""` (canon tứ linh căn). Sửa ở **cả hai** engine.
- [ ] **Đợt 2** — nhánh D: viết lại `c2_d15`, `c2_d16a`, `c2_d16b` (sổ tay),
      `c2_d22`, `c2_d20`, `c2_d27c_thang`, `c2_d27c_thua`
- [ ] **Đợt 3** — nhánh D: quét 24 tiêu chí 87 đoạn còn lại
- [ ] **Đợt 4** — nhánh P: viết lại 13 cặp trùng (`c2_p23c_thang`, `c2_p19`, …)
- [ ] **Đợt 5** — nhánh P: đoạn giao + 4 lối kết + quét 24 tiêu chí
- [ ] **Đợt 6** — chạy cả 5 tool kiểm + 2 bộ test

---

---

## ✅ XONG 2026-11-17 (tiếp 30) — engine có bảng đối thủ, Hàn Lập đánh được

Sếp chốt: **A** (HL tầng 9 đã kiệt) · cho sửa engine · duyệt test chặn · đột phá tầng 6 **sau trận**.

- [x] `TL_HAN_LAP` + bảng `TL_DOI_THU` trong **cả** `game/engine.py` và `docs/game/engine.js`.
- [x] Thay hai dòng so sánh cứng bằng tra bảng — thêm đối thủ không còn lỗi.
- [x] Thưởng linh thạch theo `thuong_linh_thach`: Hàn Lập chạy cùng túi → **0 viên**.
- [x] Test chặn: mọi `doi_thu` trong JSON ch1+ch2 phải có trong bảng (PY + JS).
- [x] **Đã thử phá**: xoá Hàn Lập khỏi bảng → cả hai bộ báo `✗ bảng đối thủ có Hàn Lập`.
- [x] `node game/_test_engine.js` **404/0** · `python3 game/_test_api.py` **588/0**.
- [ ] Dựng 4 lối kết + `tran_dau` với Hàn Lập trong JSON (bước tiếp theo).

---

## ✅ XONG 2026-11-17 (tiếp 29) — 5 lớp chống quên + bản đồ cốt truyện chương 2

Sếp chốt: **4 lối kết** · Hàn Lập **không bao giờ bị giết** · hai nhánh **(A) không giao nhau** · viết **nhánh D trước**.

- [x] Lớp 1: `tai-lieu/VIET-LAI-CHUONG2.md` — sổ 166 dòng (87 D · 79 P), trạng thái `⬜`.
- [x] Lớp 2: `tools/kiem_viet_lai.py` — so sổ ↔ JSON ↔ md5 bản gốc. **Đã thử**: đánh dấu ✅
      cho `c2_d01` mà chưa sửa → báo `[LỖI A]` đúng.
- [x] Lớp 3: `tai-lieu/CO-2-CHUONG2.md` — ma trận 4 kết + bản đồ 87 đoạn nhánh D + hướng A
      cho sổ tay (17 tên, 14 gạch, Mạc Đại Phu là 1 trong 14).
- [x] Lớp 4: mục 🚧 trong `AGENTS.md` — nạp tự động mỗi phiên.
- [x] Lớp 5: khối **VL** trong `game/_test_api.py` — 3 phép kiểm mới.
- [x] `game/_test_api.py` **583 đạt / 0 hỏng** (tăng 3).
- [ ] **Bước 1 thi công**: dựng 4 đoạn kết nhánh D + 1 đoạn giao thắng/thua.
- [ ] Bước 2: viết lại `c2_d15`, `c2_d16a`, `c2_d16b` (sổ tay).
- [ ] Bước 3: viết lại `c2_d22`, `c2_d20`, `c2_d27c_thang/thua` (bỏ trùng nhánh P).
- [ ] Bước 4: quét 24 tiêu chí toàn nhánh D.
- [ ] Bước 5: lập bản đồ nhánh P rồi làm như trên.

---

## ✅ XONG 2026-11-17 (tiếp 28) — tiêu chí #22/#23/#24 + `kiem_van_phong.py` + `kiem_hai_nhanh.py`

- [x] `tai-lieu/20-TIEU-CHI.md`: **21 → 24 tiêu chí**. Thêm #22 (câu kết tóm tắt trừu
      tượng), #23 (lựa chọn thiếu thông tin), #24 (bịa việc không hề xảy ra). Cập nhật
      quy trình bắt buộc ở mục "Cách dùng".
- [x] `tools/kiem_van_phong.py` — kiểm #22 + #23. Đo được **20 chỗ #22 · 3 chỗ #23**.
- [x] `tools/kiem_hai_nhanh.py` — kiểm quy tắc phụ "Hai dòng thời gian" bằng
      `SequenceMatcher`, ngưỡng 0.80. Đo được chương 1 **0 cặp**, chương 2 **13 cặp**.
- [x] `game/_test_api.py` **579 đạt / 1 hỏng** (khối BG chưa ghi nhật ký → đã ghi).
- [ ] **Viết lại toàn bộ chương 2** theo 24 tiêu chí, mỗi nhánh 2 lối kết (tử địch /
      hảo hữu với Hàn Lập). **Chờ sếp chốt 6 câu hỏi.**

---

## ✅ XONG 2026-11-17 (tiếp 27) — `c2_p07`: câu giảng Trúc Cơ sai canon

md5 `170ae5f0`. Python **580/0**, JS **400/0**, quét tuyệt đối exit 0.

- [x] Bỏ *"Trúc Cơ trên Luyện Khí một bậc… người biết bơi và người biết đi trên nước"* —
      sai canon (Luyện Khí có **13 tầng**, Trúc Cơ là **đổi loại** không phải tầng 14).
- [x] Thay bằng lối **so tuổi thọ + mốc bay được**: *"Mười ba tầng cũng không bay được"*.
      Giữ *"nếu không đột phá"* và *"thoát thai hoán cốt"* của sếp (hai chỗ sếp hay hơn em).
- [x] Bỏ **"150 năm"** — sai canon (Luyện Khí ~100, nguyên tác *"与凡人无异"*) và **đá lại**
      chính luận điểm "vẫn là phàm nhân".
- [x] Sửa quy ước: `Luyện Khí Kỳ` → bỏ hẳn; không dùng chữ số Ả-rập (cả chương 2 không có).
- [x] **Bổ sung canon** vào `CANON-THE-GIOI.md`: bảng "Luyện Khí vẫn là xác phàm" + mục
      **Cấm viết** câu *"một bậc"* và cấm dùng tuổi thọ làm thước đo khoảng cách.
- [x] Dựng lại 4 đầu ra.
- [ ] Commit + push — **chờ sếp**.

## ✅ XONG 2026-11-17 (tiếp 26) — Ba lỗi: lặp cảnh (#12), lặp "Nàng ngừng" (#13), tà tu

md5 hai bản khớp `f3bb4f39`. Python **580/0**, JS **400/0**, quét tuyệt đối exit 0.

- [x] **#12 lặp cảnh thung lũng** — `c2_p06`→`c2_p07` và `c2_d10`→`c2_d11` **cùng một
      câu tả** lặp hai lần. **Lỗi ở cả hai nhánh**, đã sửa cả hai. Câu mới:
      `p07` → *"Ta bước xuống dốc…"*, `d11` → *"Ta nhìn xuống. Chân ta chưa nhấc…"*
- [x] **#13 "Nàng ngừng"** — **19 → 1**. `Nó ngừng` **7 → 2**. Mỗi câu thay dùng ≤ 2 lần.
- [x] **Mâu thuẫn tà tu** — gốc là **hai nhóm bị gộp làm một**: ba tên đi bắt (tầng 4,
      tầng 3) khác kẻ **sai khiến** chúng (tầng 5). Giữ nguyên mọi con số, sửa 4 chỗ
      (`d24b`, `p21b` + bản song song) và thêm 1 câu phân biệt ở `d27c_0`, `p23c_0`.
- [x] Em tự bắt **2 lỗi của chính mình**: (a) đổi "Nàng ngừng" thành "Nàng nói chậm"
      4 lần → siết còn 2; (b) viết *"không đánh được đâu"* là **câu tuyệt đối #21** và
      phá `{loi_khuyen}` → trả lại `{hon_nguoi}` + `{loi_khuyen}`.
- [x] Dựng lại 4 đầu ra (bản thảo ×4 + sơ đồ cốt truyện).
- [ ] Commit + push + PR — **chờ sếp duyệt**.

## ✅ XONG 2026-11-17 (tiếp 25) — Viết lại ba lượt thoại linh khí ở `c2_p06`

Sếp chốt **cách A** + 2 điều chỉnh. Sửa **cả hai** bản, md5 `05b7ac98`.

- [x] Đổi **"Đậm là tốt hay xấu?"** → **"Loãng là tốt hay xấu?"** (câu hỏi trước đó
      hỏi về *đậm* ngay sau khi nàng nói *loãng*).
- [x] Câu đáp **trả lời đúng câu hỏi**: *"Với người thường thì xấu. Tu chậm."* rồi mới
      nói tới ngọc cốt. Trước đây hỏi độ đậm mà đáp về ngọc cốt — câu là bản chép từ
      `c1_p09b`.
- [x] Thêm **"Ta đã nói với ngươi rồi"** để câu "hấp thu nhanh gấp mấy lần" thành nhắc
      lại có chủ ý. **Đã kiểm**: câu gốc ở `c1_p09b`, cùng nhánh `p_*` → nhánh môn phái
      thật sự đã nghe.
- [x] Sửa **sai canon**: *"cũng có nghĩa là ở đây có nhiều kẻ mạnh"* → lý do đúng là
      **"tụ tán tu bốn phương"**, không phải đất tốt. Hết mâu thuẫn với câu "Loãng".
- [x] Đổi *"gần như xúc động"* → *"gần như thất vọng"*.
- [x] Tự siết #19: *"không phải linh khí"* → *"không phải chỗ đất"* (đoạn đã có 3 lần
      "linh khí" trong 5 câu).
- [x] Test Python **580/0**, JS **400/0**, `kiem_tuyet_doi.py` exit 0. Dựng lại 4 đầu ra.
- [ ] **MỚI — chờ sếp**: `c2_p06` và `c2_p07` **tả cùng một cảnh thung lũng hai lần**
      (#12). Phải chọn cắt bên nào.
- [ ] **MỚI — chờ sếp**: *"Nàng ngừng"* xuất hiện **20 lần** trong chương 2 (#13).
- [ ] **CÒN TREO — cần sếp quyết**: `c2_d24b` nói tà tu *"thấp nhất cũng tầng
      năm"*, nhưng ba kẻ bắt người ở `c2_d22c_0` là *"một tầng bốn, hai tầng ba"*.
      Hai cách: (i) chốt ba kẻ đêm đó **không phải** Hắc Sát Giáo, hoặc (ii) hạ mốc
      "thấp nhất tầng năm" xuống. **Chưa sửa gì.**
- [ ] **Dàn ý chương** — việc kế tiếp.

## ✅ XONG 2026-11-17 (tiếp 24) — Tiêu chí #21, canon thế giới, quét câu tuyệt đối

Sếp ra lệnh **"cả a b c"** sau khi chốt câu *"linh khí đậm thế này từ khi còn sống"*
là lỗi **MỚI** (không khớp 20 tiêu chí cũ).

- [x] **(a)** `tai-lieu/20-TIEU-CHI.md`: thêm **#21 — nhân vật khẳng định một sự thật
      của thế giới trái/không có căn cứ trong canon**. Header → "21 tiêu chí". Giữ tên
      file cũ để không gãy đường dẫn. Bước 3 quy trình bỏ `kiem_chuong.py` (**không tồn
      tại**) → `tools/kiem_tuyet_doi.py`.
- [x] **(b)** `tai-lieu/CANON-THE-GIOI.md`: bảng thiết lập thế giới (tầng theo
      chương/nhánh, độ đậm linh khí từng vùng, giá linh thạch, danh sách yêu thú).
      **Đã sửa lỗi canon do agent tự viết**: trần `mon_phai` là **tầng hai** (nguyên văn
      `c1_p12`), không phải tầng ba.
- [x] **(c)** `tools/kiem_tuyet_doi.py`: quét chương 1–2 ra **74 câu tuyệt đối**
      (CAO 4 · VỪA 12 · THẤP 58). Regex đã vá để bắt cả câu lỗi cũ. Thoát mã 1 khi
      thiếu dẫn chứng — đã kiểm bằng cách xoá thử.
- [x] `tai-lieu/tuyet-doi-da-duyet.json`: dẫn chứng **4/4 câu CAO**, mỗi câu có
      `ly_do` + dòng canon.
- [x] **Lỗi thật #2**: `c2_d22c_2` viết cứng "kẻ tầng hai … ba kẻ tầng ba", nhưng nhánh
      `tan_tu` vào chương 2 ở **tầng 3** (25/30 ván). Đổi sang `{canh_gioi}` + "ba kẻ
      mạnh hơn". Port **cả hai** bản, md5 khớp.
- [x] Test: Python **579/0**, JS **400/0**. Dựng lại 4 đầu ra.
- [ ] **CÒN TREO — cần sếp quyết**: `c2_d24b` nói tà tu *"thấp nhất cũng tầng
      năm"*, nhưng ba kẻ bắt người ở `c2_d22c_0` là *"một tầng bốn, hai tầng ba"*.
      Hai cách: (i) chốt ba kẻ đêm đó **không phải** Hắc Sát Giáo, hoặc (ii) hạ mốc
      "thấp nhất tầng năm" xuống. **Chưa sửa gì.**
- [ ] **Dàn ý chương** — việc kế tiếp.

## ✅ XONG 2026-11-17 (tiếp 23) — Sửa canon linh khí Thái Nam Cốc

- [x] `c2_p06`: Tuyết Cơ nói linh khí **loãng** (hội chợ Luyện Khí kỳ), không phải "đậm
      thế này từ khi còn sống". Sửa **cả hai** bản JSON, md5 khớp.
- [x] Sửa `tools/tao_trang_cot_truyen.py`: chương 2 **không có mạch chung** → nhánh
      không-nhập in trọn, hết `ValueError: None is not in list`.
- [x] Dựng lại 4 đầu ra: bản thảo, `cot-truyen-chuong2.html` (166 đoạn), sơ đồ, xưởng âm.
- [ ] **Dàn ý chương** — việc kế tiếp.

## ✅ XONG 2026-11-17 (tiếp 22) — Chương 2 có bản thảo + sơ đồ đủ đoạn

- [x] **`doan_dau` theo chương**: `export_ban_thao.py` đọc `doan_dau_theo_nhom` của
      từng chương thay vì chỉ `xuat_than.json` (chỉ có chương 1) → hết 166 đoạn mồ côi.
- [x] **Liên kết trận đánh**: lựa chọn vào trận **không có `den`** mà rẽ theo
      `tran_dau.thang` / `.thua`. Gom cả 3 nơi duyệt liên kết về một hàm
      `so_do_nhanh.dich_cua()`. Sơ đồ chương 2: **85→87** và **77→79** đoạn.
- [x] Nhãn sơ đồ ghi rõ `→ thắng` / `→ thua` cho nhánh trận.
- [x] Xuất bản thảo chương 2: `chuong2-tan-tu` (87) + `chuong2-mon-phai` (79), HTML + MD.
- [x] Mục lục bản thảo hiện đủ **4 nhánh** của 2 chương.
- [x] **+12 test** chặn hồi quy trong `game/_test_api.py`. Tổng **579 đạt**, 1 hỏng
      là chốt bàn giao (chính mục này).
- [ ] **Dàn ý chương** — việc kế tiếp.

## ✅ XONG 2026-11-17 (tiếp 21) — Xưởng ảnh: khối chống nét vỡ vào mọi prompt

Sếp: *"prompt trong xưởng ảnh hiện tại khi vẽ nó không mượt"* → chốt **chỉ sửa xưởng ảnh**.

- [x] **`tools_server.py`**: thêm `NET_CO` (568 ký tự) — nét liền, tự nhiên, vuốt nhọn;
      cấm vỡ khối / dither / dot matrix / pixel / răng cưa / bậc thang / đốm / loang.
- [x] Nối vào **cả** `STYLE_GOC` (8 ảnh giao diện) **và** `MAU_GOC` (141 ảnh truyện/NV).
      Bỏ 2 câu yếu cũ (`clean controlled brushwork`) vì trùng ý và làm loãng câu mạnh.
- [x] Đặt khối **trước** mô tả cảnh (vị trí 326 < 1402) — máy vẽ cắt đuôi prompt dài
      không bỏ mất.
- [x] Palette vermilion nới: `fire, lamps, candle flame and blood spatter` — giữ màu lửa
      cho cảnh trấn cháy.
- [x] **Không** đụng `tools/xuong_video.py` (dùng `STYLE_VIDEO` riêng — đã kiểm không lây).
- [x] Dựng lại `docs/xuong/index.html`: **198/198** khối prompt có khối mới.
- [x] Test chặn **+4**; Python **567 đạt**, JS **400 đạt**; `kiem_prompt_anh.py` → **SACH**.
- [ ] **70 ảnh đã vẽ vẫn là ảnh cũ** — sửa prompt không chữa được ảnh đã ra lò. Muốn thấy
      nét mượt phải **vẽ lại**. 79 ảnh còn lại tự dùng prompt mới. *Chờ sếp quyết có vẽ
      lại 70 ảnh cũ hay không.*
- [ ] **Chương 2 chưa có bản thảo** — chờ sếp chốt: (A) thêm `doan_dau_theo_chuong` vào
      `xuat_than.json` *em nghiêng A*; hay (B) tách tệp `xuat_than_chuongN.json`.
- [ ] **Dàn ý chương** — chưa làm, đúng thứ tự sếp dặn.

## ✅ XONG 2026-11-17 (tiếp 20) — Bản thảo: nút nổi + link bản thảo thành link thứ 6

Sếp yêu cầu, dặn **hỏi trước**; em hỏi 4 câu, sếp chốt **1A, 2A, 2 nút, 4A**.

- [x] **Nút nổi** `↑ đầu` + `☰ mục lục` ở góc phải dưới, 2 trang bản thảo.
      Chỉ hiện khi đã cuộn **> 600px**; chừa `padding-bottom: 140px` để không đè chữ cuối.
      Tôn trọng `prefers-reduced-motion`.
- [x] **`tools/ban_giao.py`**: `NAM_LINK` thêm mục 6 `("Bản thảo", "luu-tru/ban-thao/")`.
      Chú thích đổi **năm → sáu**.
- [x] **`AGENTS.md`**: bảng link thêm dòng 6, khối mẫu thêm 1 dòng, 10 câu đếm số
      đổi năm → sáu, kèm ghi chú nguồn gốc để phiên sau không xoá mất.
- [x] Đo trước khi sửa: bản thảo Tán tu **25.455px (21,6 màn hình)**, Môn phái
      **39.603px (33,6 màn hình)** — lý do nút nổi là bắt buộc.
- [x] Kiểm bằng Playwright ở **iPhone 390×844** và **iPad 820×1180**: nút ẩn lúc đầu,
      hiện khi cuộn, bấm về `scrollY=0`, chữ cuối không bị che, không lỗi JS.
- [x] Test chặn: **+13 test**. Python **563 đạt**, JS **400 đạt**.
- [ ] **Chương 2 chưa có bản thảo** — `game/xuat_than.json` chỉ khai `doan_dau` cho
      chương 1 nên 166 đoạn `c2_*` bị báo "không thuộc nhánh nào". **Chờ sếp chốt**:
      (A) thêm khoá `doan_dau_theo_chuong` vào `xuat_than.json` — *em nghiêng A*;
      hay (B) tách mỗi chương một tệp `xuat_than_chuongN.json`.
- [ ] **Dàn ý chương** — chưa làm, đúng thứ tự sếp dặn.

## ✅ XONG 2026-11-17 (tiếp 19) — Bản thảo: sơ đồ nhánh bấm được

Sếp: *"thiết kế sơ đồ nhánh chi tiết hơn, chọn cách nhánh được luôn để tôi theo dõi
cốt truyện rõ hơn"*.

- [x] **`tools/so_do_nhanh.py`** (mới) — tính toạ độ cây từ `chuong*.json`, sinh SVG +
      JS tự chứa (không thư viện ngoài).
- [x] Thay `phan_tich_nhanh()` trong `export_ban_thao.py`: bản cũ chỉ vẽ **1** điểm rẽ
      rồi gộp phần còn lại thành "hội tụ" — thực tế mỗi nhánh có nhiều điểm rẽ.
- [x] Sơ đồ **bấm được**: bấm lựa chọn đi như đang chơi, đường tô đỏ, cờ hiện thành nhãn.
- [x] Lọc bản thảo theo đường đang đi (đo được: **3/34** đoạn khi đi 2 bước).
- [x] Lưu đường vào `#duong=…` → mở lại đúng chỗ (đo: 19 bước khôi phục đúng `c1_p14`).
- [x] Bố cục **dọc** thay ngang: bản ngang rộng **4240px** không dùng được; bản dọc
      **606×2142** / **764×2142**, không tràn khung 648px.
- [x] Bản Markdown: 2 bảng (điểm rẽ + chỗ nhập lại) thay cây thụt 27 tầng.
- [x] Test chặn: **+10 test** trong `game/_test_api.py` (đủ 9/13 điểm rẽ, mọi đoạn có
      `<section>` + id). Python **550 đạt**, JS **400 đạt**.
- [ ] **Chương 2 chưa có bản thảo** — `export_ban_thao.py` báo `166 đoạn không thuộc
      nhánh nào` (`c2_*`). Nguyên nhân: `game/xuat_than.json` chỉ khai `doan_dau` cho
      chương 1. **Chờ sếp chốt**: thêm khoá `doan_dau_theo_chuong` vào `xuat_than.json`
      (khuyến nghị), hay tách mỗi chương một tệp `xuat_than_chuongN.json`?
- [ ] **Dàn ý chương** — chưa làm, đúng yêu cầu "kiểm tra xong rồi hãy tới dàn ý chương".

## ✅ XONG 2026-11-17 (tiếp 17) — Bỏ hảo cảm số, thay bằng quan hệ + tính cách

- [x] `hao_cam` → **0** ở `chuong1.json`, `chuong2.json` (cả hai nguồn, md5 khớp)
- [x] `bien_the` → **0**; điều kiện `hao_cam`/`hao_cam_max` → **0**
- [x] `game/tinh_cach.json` mới: 4 NPC × tính cách / cách nói / câu cửa miệng
- [x] `engine.py` + `engine.js`: bỏ `MUC_HAO_CAM`, `muc_hao_cam`, `_ke_theo_hao_cam`,
      `_doi_hao_cam`, nhánh hiệu ứng `hao_cam`, điều kiện `hao_cam[_max]`
- [x] `ai.py` + `ai.js`: `_phan_thai_do` → `_phan_tinh_cach`, cache theo quan hệ
- [x] `play.html`: bỏ thanh hảo cảm, sổ NPC hiện quan hệ dạng chữ
- [x] Sửa: `_goi_y` tự ghi NPC có mặt vào sổ (trước đây đoạn khai `npc` mà thiếu
      `gap_npc` thì hồ sơ không tới được prompt)
- [x] Test: bỏ toàn bộ kiểm theo điểm, thay bằng kiểm tính cách + lựa chọn mở
- [x] **Máy sinh dọn theo** (bẫy lần 3 — sửa dữ liệu mà quên máy sinh):
      `dung_chuong2_tantu.py` + `dung_chuong2_monphai.py` xoá 58 chỗ gán
      `hao_cam`; `lap_chuong2.py` ghi `quan_he: "tri kỷ"`; sơ đồ + báo cáo bạn
      đồng hành hiện chữ thay điểm; **xoá** `tools/them_hao_cam_chuong2.py`
- [x] `game/play.html` (bản dev) port cùng `docs/game/play.html`
- [x] Chốt lần cuối: Python **537/537** · JS **398/398** · md5 **4/4 cặp khớp**
- [x] Dọn 2 tệp save lạ ở gốc kho (`hong-duc-*.json`, không thuộc mã nguồn)
- [x] ✅ **ĐÃ XOÁ máy sinh Chương 2** (sếp chốt 2026-11-17): xoá 3 file
      `tools/lap_chuong2.py`, `dung_chuong2_tantu.py`, `dung_chuong2_monphai.py`.
      Máy chỉ dựng lại được 78/166 đoạn → giữ là giữ nút bấm xoá nửa chương.
      Đã kiểm: không ai import, không workflow gọi, 0 đoạn mồ côi, máy xưởng ảnh
      không phụ thuộc. `chuong2.json` từ nay là **nguồn duy nhất**.

## ✅ XONG 2026-11-17 (tiếp 16) — Rà soát đợt 3: Chương 2 nhánh tông môn

- [x] **16 lỗi đã sửa**: 7 NẶNG, 4 VỪA, 4 NHẸ (+1 lỗi em tự gây ra lúc sửa, đã bắt).
- [x] **NẶNG**: N1 Hàn Lập đi cùng rồi biến mất 5 đoạn · N2 "không đọc được" →
      "đọc được" + Tuyết Cơ nói lặp · N3 "áo này ta nhặt được" (nhân vật là đệ tử
      thật) · N4 "viên linh thạch cuối cùng" trong khi **0 lựa chọn nào** trao linh
      thạch · N5 nút "bóc tráo phù" khoá vĩnh viễn · N6 "nợ ta hai lần" với người
      chơi không giúp gì · N7 câu gãy nghĩa ở đoạn kết thua.
- [x] **VỪA**: V1 "ba tấm lệnh" → **hai** · V2 câu gãy "trước khi chúng tìm thấy." ·
      V3 bình ở túi ai · V4 **rút** (em bắt sai, phép tính ngày khớp).
- [x] **NHẸ**: L1 "áo xám dài" · L2 rõ 3 kẻ bám đuôi · L3 bỏ câu nói sớm ·
      L4 bỏ câu lặp.
- [x] **Sếp chốt**: N1 = (b) · N5 = **trao vật, KHÔNG xoá** · N7 = A ·
      V5 ngưỡng hảo cảm giữ nguyên 50.
- [x] **Sửa cả máy sinh**: `tools/dung_chuong2_monphai.py` (12 câu) +
      `tools/canh_c2_4.py` (1 câu). **Không** đụng `dung_chuong2_tantu.py`.
- [x] **2 tệp JSON khớp md5**.
- [x] **Bài học ghi vào `AGENTS.md`**: không đề xuất xoá nội dung bằng một dòng —
      phải kèm nguyên văn + số chữ + mất gì; hỏi "nội dung dở hay dây nối hỏng";
      việc xoá duyệt riêng từng cái.

- [x] **Deploy Pages**: commit `a51a263` fail vì hạ tầng; rerun sinh 2 artifact cùng
      tên. Xử bằng `workflow_dispatch` → run `46464349355` success, LIVE đã kiểm.
      **Đừng rerun** workflow pages — phải dispatch run mới.
- [ ] ⚠️ **`tools/lap_chuong2.py` KHÔNG dùng được** — máy sinh chỉ có **59/166 đoạn**,
      chạy nó sẽ **xoá 107 đoạn**. Muốn dùng phải bổ sung đủ đoạn vào máy sinh trước.
- [ ] Tạo `tai-lieu/LOI-DA-SUA.md` + mục trong `AGENTS.md`
- [ ] Thêm trường `tom_tat` + ô gập trong play.html (242 đoạn)
- [x] ~~`c2_p21b_1` lệch số lệnh~~ — **RÚT**: tính lại thì khớp (Hàn Lập đầu 2 → đổi 1
      → còn 1 → lấy của Kim Quang 1 → 2; tổng 3 khớp `p16`). Không cần sửa gì.
- [x] **Phát sinh**: `c2_p24` có 6 `bien_the` phủ hết mọi mức hảo cảm, nên `ke` gốc
      (đã sửa) **không bao giờ hiển thị**. Đã sửa 7 bản, kiểm bằng engine thật 6/6.

---

## ✅ XONG 2026-11-17 (tiếp 14) — Rà soát cốt truyện đợt 1: Chương 1 nhánh tông môn

- [x] **Chốt quy trình**: 20 tiêu chí kiểm lỗi, 3 mức NẶNG/VỪA/NHẸ, 4 đợt theo nhánh.
      Chỉ **liệt kê + đề xuất**, sếp duyệt từng dòng mới sửa.
- [x] **Đợt 1 xong**: rà 44 đoạn nhánh tông môn Chương 1 → **13 lỗi đã sửa**
      (6 NẶNG, 4 VỪA, 2 NHẸ + 1 lỗi N6 phát sinh).
- [x] **NẶNG**: N1 `c1_p08b` + N2 `c1_p19` + N6 `c1_p09c` (nhắc "gã to con" dù
      không phải ai cũng gặp) · N3 `c1_p09c` "chưa đầy một ngày" · N4 `c1_p09`
      Tuyết Cơ tự giới thiệu lần hai · N5 `c1_p09` nàng biết chuyện Hàn Lập lén học.
- [x] **VỪA**: V1 đoản đao từ hư không · V2 "sinh cơ" → "dương khí" · V3 câu hỏi bị
      bỏ lơ · V5 Hàn Lập phàm nhân mà cảm nhận được ngọc cốt.
- [x] **NHẸ**: L1 "nhặt lá" → "bó thuốc" · L3 thêm "cuối cùng trong túi".
- [x] **Sếp bác**: V4 giữ nguyên "tới sớm hơn ta nghĩ" (cảnh đã ngầm nói tới sớm) ·
      N5b sửa "tim ta thắt lại" → **"ta giật mình"**.
- [x] **Xuất lại bản thảo** bằng `tools/export_ban_thao.py 1`.
- [x] **Test**: Python **522/523** (chỉ chốt bàn giao), JS **396/396**.

- [x] **Đợt 3** — Chương 2, nhánh tông môn (79 đoạn) — xong 2026-11-17
- [ ] Tạo `tai-lieu/LOI-DA-SUA.md` + mục trong `AGENTS.md`
- [ ] Thêm trường `tom_tat` (ô gập "▸ Tóm tắt cảnh này") cho cả 242 đoạn

---

## ✅ XONG 2026-11-17 (tiếp 13) — Thay cảnh song tu bằng bản thứ hai

- [x] **Thay hẳn** phần kể `c1_p10b` bằng bản mới sếp gửi (20 đoạn). Bản trước (13
      đoạn) bị thay toàn bộ.
- [x] **Thuật ngữ**: 5 chỗ "nguyên dương" → **"dương khí"** (sếp chốt). Giữ 2 chỗ
      "âm dương" vì "âm dương giao hòa" là cụm cố định. Dữ liệu vẫn sạch "nguyên dương".
- [x] **Câu nối**: cảnh kết "rạng sáng đã lấp ló", `c1_p11` mở "Trời đã sáng" — liền
      mạch sẵn, không phải sửa.
- [x] **Sửa cả ba nơi**: hai tệp JSON (khớp md5) + bản thảo `docs/luu-tru/ban-thao/`.
- [x] **Giữ nguyên** `id`, `lua_chon` → `c1_p11`, `npc`, ảnh cảnh, `hieu_ung` `sinh_luc: -8`.
- [x] **Test**: Python **522/523** (chỉ chốt bàn giao — chính mục này), JS **396/396**.

---

## ✅ XONG 2026-11-17 (tiếp 12) — Viết lại cảnh song tu đầu tiên (`c1_p10b`)

- [x] **Thay toàn bộ phần kể** cảnh "Tân xá — đêm, lần song tu đầu tiên" bằng bản
      sếp gửi. Bản cũ tả nàng "mờ ảo, mềm hơn khói" (ra hồn ma); canon ghi rõ Tuyết
      Cơ là **phân thân da thịt thật**, nên bản mới khớp canon hơn.
- [x] **Câu mở** thành "Ta thổi tắt đèn dầu. Ngọn lửa tắt phụt." — khớp hành động
      của lựa chọn dẫn vào cảnh.
- [x] **Thuật ngữ**: 4 chỗ "nguyên dương" → **"dương khí"** cho đồng bộ cả chương
      (sếp chốt). Toàn bộ dữ liệu không còn chữ "nguyên dương".
- [x] **Sửa mở `c1_p11`**: "Trời gần sáng" → "Trời **đã sáng**" — cảnh trước đã tới
      bình minh, để "gần sáng" thì thời gian lùi lại.
- [x] **Sửa cả ba nơi**: hai tệp JSON (`game/chapters/`, `docs/game/du-lieu/`) khớp
      md5 + bản thảo `docs/luu-tru/ban-thao/chuong1-mon-phai.md`.
- [x] **Giữ nguyên** `hieu_ung` (`sinh_luc: -8`), `id`, `lua_chon`, `npc`, ảnh cảnh.
- [x] **Không thêm chặn tuổi** — sếp chốt game dành cho người trên 18, nội dung đã lọc.
- [x] **Test**: Python **522/523** (chỉ chốt bàn giao — chính mục này), JS **396/396**.

---

## ✅ XONG 2026-11-17 (tiếp 11) — Động phủ mở theo cốt truyện + trần theo nhánh

- [x] **Cổng mở động phủ**: cờ `mo_tu_luyen`, bật ở đoạn JSON khai `"mo_tu_luyen": true`,
      ở mở suốt phần còn lại của chương. Bốn đoạn: `c1_d11`, `c1_p13`, `c2_d27`, `c2_p23`.
- [x] **`vao_dong` từ chối kèm lý do** thay vì im lặng — cả hai engine.
- [x] **Trần cảnh giới theo nhánh**: `TRAN_CANH_GIOI` → `_tran_canh_gioi(state)`.
      Chương 1: `mon_phai` tầng 2, `tan_tu` tầng 3. Chương 2: tầng 6.
- [x] **Đóng cổng khi sang chương** — mỗi chương tự mở ở đoạn của nó.
- [x] **Bản lưu cũ** chưa có cờ → suy từ `da_qua` (`_da_qua_cong_mo`), không khoá oan.
- [x] **Giao diện**: nút tu luyện khoá mờ + nhãn "🔒 Chưa tới lúc tu luyện";
      bấm vào thì hiện lý do 2,6 giây thay vì không phản hồi.
- [x] **Đo**: không cày → thắng boss **0/40** cả hai nhánh. Cày 30 ngày ở cổng →
      **36/40** (`mon_phai`) và **30/40** (`tan_tu`).
- [x] **Test**: Python **522 đạt / 1 hỏng** (chỉ còn chốt bàn giao — chính mục này),
      JS **396 đạt / 0 hỏng**. Kiểm giao diện thật trên trình duyệt.

---

## ✅ XONG 2026-11-17 (tiếp 10) — Kinh tế: tách hai ví bạc / linh thạch

- [x] **Hai ví riêng, không tỉ giá.** `state["linh_thach"]` là ví mới; luật chia ví
      nằm ở `_tien_cua` / `_vi_ban` (cả hai engine). Hàng `pham_nhan` → bạc mọi
      chương; đan/phù/pháp bảo/nguyên liệu → linh thạch **từ chương 2**.
      Chương 1 test khoá: mọi món vẫn trả bạc.
- [x] **Rơi linh thạch khai riêng từng con** — `TL_ROI_LINH_THACH`, 10/10 con:
      thường 25–45% ×1, tinh anh 55–65% ×2, yêu vương 100% ×5–6. Đo: 440 trận
      thắng → 125 lần rơi = **28.4%**; chương 1 = **0 viên**.
- [x] **Tà tu**: thắng là lấy **3 viên** cố định (`TL_TA_TU_LINH_THACH`), khớp
      `c2_d25c_1` "trong túi hắn có ba viên linh thạch".
- [x] **Bán nguyên liệu → linh thạch**, bán hàng phàm nhân → bạc. `tl_ban_duoc`
      trả thêm `tien` để giao diện hiện đúng đơn vị từng dòng.
- [x] **Luyện đan vẫn tốn bạc** (sếp chốt) — không đụng `tl_luyen_dan`.
- [x] **Hắc Thử** thôi rơi "Bạc vụn" (tên vật phẩm, không phải tiền) → `Nanh sói ×1`.
- [x] **Bản lưu cũ**: thêm dấu `phien_ban_tien = 2`; bản lưu không có dấu thì
      `linh_thach` bị xoá, dồn hết về bạc.
- [x] **Giao diện**: bảng chỉ số + màn động phủ thêm dòng Linh thạch; chợ và danh
      sách bán lại hiện đơn vị theo `h.tien` / `v.tien`.
- [x] **Test**: Python **502/503** (chỉ còn chốt bàn giao), JS **389/389**.
      Đối chiếu chéo 5 nhân vật × 20 trận: hai engine ra **cùng dãy số**.

## ✅ XONG 2026-11-17 (tiếp 9) — Chương 2: cảnh giới viết cứng, sách mâu thuẫn, linh căn nói khống

- [x] **Cảnh giới động**: `{canh_gioi}` + `{hon_nguoi}` trong lời kể, cả hai engine.
      `canh_gioi_chu()` đổi "Luyện Khí tầng 3" → "…tầng ba"; `_khoang_cach_canh_gioi()`
      đọc `canh_gioi_dich` của đoạn. Sửa 8 chỗ viết cứng.
- [x] **Sách mâu thuẫn**: `c2_p12` + `c2_p13a` bỏ "Trường Xuân Công, tầng bốn tới
      tầng sáu" (trái với `c2_p03`, cảnh không thể tránh) → "chữ lạ, sổ tay Mạc Đại Phu".
      Bỏ luôn câu "mua được ở quầy bên kia".
- [x] **Linh căn nói khống**: cơ chế `ke_theo_su_kien` (cả hai engine). Dùng lại cờ
      `biet_thien_linh_can` **đã có sẵn** ở `c2_p20c`/`c2_d23c` (cờ `do_linh_can` tự
      thêm ban đầu không bao giờ bật — đã bỏ). `c2_p24`/`c2_p25x` có bản mặc định
      (chưa đo → giấu) và bản gắn cờ (nói thẳng). Đo: `p01 → p24` bỏ `p20c` =
      **có đường**; `p20c → chọn → p24` ra đúng bản nói thẳng.
- [x] **Kể ngược thời gian**: `c2_d22b` / `c2_p19b` (trước trận) thôi kể "Ta sống…";
      dời xuống `c2_d23b`/`c2_p20b` + `c2_d23c`/`c2_p20c`, thêm nhịp nối canh ba → chiều.
- [x] **Nhãn nút trùng câu mở đoạn**: 8 nút "Sáng hôm sau" / "Sáng ngày cuối" đổi
      thành "Để sáng mai tính" / "Đi tiếp, không nhìn lại" / "Nói nốt rồi đi".
- [x] **Tỉ lệ thắng trong túi đồ**: `tl_phap_bao_co` trả thêm `ti_le_thang`, chạy mô
      phỏng thật rồi trả `trang_bi` về cũ. Đo: `tc=10, pt=8` → không mặc 92%,
      Thanh Mộc Kiếm cực phẩm 44% (mộc bị kim khắc), Huyền Thiết Đao cực phẩm 100%.
- [x] **Lời khuyên theo thực lực**: `{loi_khuyen}` — ≥60% thắng thì "đánh được",
      ≥20% thì "có thể thử", dưới nữa mới "chỉ có thể sống sót". Bỏ ba câu
      "không thắng được" tuyệt đối (tầng 6 thắng 98%, câu cũ sai).
- [x] Đồng bộ `docs/game/du-lieu/chuong2.json` — `cmp` giống **từng byte**.
- [x] Đo: Python **481 đạt / 0 hỏng**, JS **372 đạt / 0 hỏng**, đối chiếu hai engine
      trên dữ liệu thật 30 mẫu **0 lệch**.

### Còn lại
- [x] ~~`docs/nhap/ban-dong-hanh.html` vẫn cũ~~ — trang **đã xoá** cùng Chương 2.
- [ ] Chương 2 chưa có ảnh: 166 đoạn đều chưa gắn `hinh_anh`/`video`.

## ✅ XONG 2026-11-17 (tiếp 8) — Nút "Sang chương" không nhảy chương giữa truyện

Phương án **A** người dùng chốt: nút hiện luôn nhưng mờ kèm lý do.

- [x] `sang_chuong` chặn ở **cả hai engine** khi chưa `ket_thuc`:
      *"Chưa hết chương hiện tại — đi hết cốt truyện rồi mới sang được"*.
- [x] `_tl_chi_so` trả thêm `chuong`, `ket_thuc`, `chuong_sau`, `chuong_sau_mo`.
- [x] `_chuong_sau_cua(chuong)` — cả hai engine; file chương thiếu thì đoán
      `chuong + 1`, không ném lỗi.
- [x] `docs/game/play.html`: nút `disabled` + `opacity .45` khi chưa hết chương,
      nhãn *"Sang chương 2 — chưa hết chương (đi hết cốt truyện trước)"*, kèm dòng
      lý do. Bấm khi bị chặn → hiện lỗi trong khung kết quả.
- [x] Đánh dấu `ket_thuc = true` ở hai đường **dựng thẳng** cảnh chương N:
      `?chuong=N` trong `play.html` và `tools/tao_bao_cao_ban_dong_hanh.py`.
- [x] Test mới: chặn khi giữa truyện, 4 trường mới của `chi_so`, save trỏ chương
      không có file.
- [x] Đo: Python **480/1** (còn khối BG), JS **372/0**. UI thật: nút mờ, bấm không
      đổi `chuong` trong save (vẫn 1).

### Còn lại
- [ ] Chương 2 trở đi: rà xem còn đường nào khác dựng thẳng cảnh chương mà chưa
      đánh dấu `ket_thuc` (đã rà `sang_chuong`: chỉ còn 2 chỗ kể trên).
- [x] ~~`docs/nhap/ban-dong-hanh.html` đã cũ~~ — trang **đã xoá** cùng Chương 2.

## ✅ XONG 2026-11-17 (tiếp 7) — Ba lỗi người chơi nêu: trần chợ, vật phẩm truyện, NPC chết

### Luật trần chợ = min(trần chương, cảnh giới thật) — phương án (1a)

- [x] `_tran_canh_gioi_chuong(chuong)` chỉ trả trần của chương, `None` khi chưa
      khai. Bỏ fallback đoán "Kết Đan" (chính nó làm chương 3 mở toang đồ Kết Đan).
- [x] `_tran_canh_gioi_hieu_dung(state)` = thấp hơn giữa trần chương và cảnh giới
      người chơi; `_hop_canh_gioi(mon, state)` so với trần hiệu dụng.
- [x] Đo cả Python lẫn JS, 0 lệch: ch2 Luyện Khí → 36 món (không Tử Điện Đao);
      ch3 Luyện Khí → 36 món (không); ch3 Trúc Cơ → 40 món (**có**); ch4 Kết Đan →
      41 món; ch5 Luyện Khí → 36 món.
- [x] Mua Tử Điện Đao khi còn Luyện Khí bị chặn kèm lý do đọc được.

### Vật phẩm truyện tặng dùng được — phương án (2a1), (2b1), (2c1)

- [x] `TL_VAT_DUNG`: `Gói thuốc phòng thân` (uống, +18 sinh lực),
      `Phù lục chưa dùng` + `Tráo phù chưa dùng` (ném, +14 sát thương hệ hỏa).
- [x] Nối vào `tl_uong`, `tl_dan_uong_duoc`, `tl_danh` — cả Python và JS.
- [x] `TL_VAT_COT_TRUYEN`: `Hồng Trần Kiếm Hạp`, `Ngọc cốt bí ẩn`, `Thăng Tiên Lệnh`
      có mô tả thật thay cho câu sai "Nguyên liệu — bán lấy bạc" (giá vốn `null`).
- [x] `tl_vat_chi_tiet` trả `loai` = `vat_dung` / `cot_truyen` thay vì `khác`.
- [x] Sửa câu "Ngươi ném …" in hai dấu cách khi món không có phẩm chất.
- [x] Đo khớp hai bên: uống 20 → 26 sinh lực, món mất, uống lại báo lỗi; ném phù
      ra đúng dòng "+14 sát thương hệ hỏa".

### NPC đã chết — phương án (3a1)

- [x] Cờ `da_chet` + `_npc_chet` + khoá hiệu ứng `npc_chet` trong `_ap_hieu_ung`.
- [x] `_gap_npc` không tính lại `thai_do`; `_doi_hao_cam` trả "… đã chết — hảo cảm
      không đổi" và không đụng số.
- [x] UI `docs/game/play.html`: thẻ mờ, khung đứt nét, tên gạch ngang, ẩn thanh và
      điểm hảo cảm.
- [x] Khai `npc_chet: ["Mạc Đại Phu"]` ở đoạn mở chương 2 `c2_p01` (môn phái).
- [x] Chép cùng nội dung sang `game/chapters/chuong2.json` (luật hai nguồn).

### Test

- [x] `game/_test_api.py`: 473 đạt / 1 hỏng (test bàn giao — chính mục này).
- [x] `game/_test_engine.js`: 365 đạt / 0 hỏng.
- [x] Sửa test cũ "chương 3 bày được đồ Trúc Cơ" (khẳng định luật cũ) thành hai vế
      đúng luật mới, ở cả hai bộ test.

### Còn lại

- [ ] Người dùng chơi lại từ đầu để thấy cờ Mạc Đại Phu chết hoạt động (bản lưu cũ
      đã qua `c2_p01` nên cờ không áp lại — đã chốt không viết bước vá save).
- [ ] Kiểm trên Pages live sau khi push.

---

## ✅ XONG 2026-11-17 (tiếp 6) — Chợ thu gọn theo nhóm + đồ chia theo cảnh giới

### Luật cảnh giới (cảnh giới, không phải tầng)

- [x] Thêm `CANH_GIOI_GOC` + `_canh_gioi_goc()` + `_hop_canh_gioi()`; trần chương
      lấy từ `TRAN_CANH_GIOI`. Luyện Khí tầng 1 và tầng 13 dùng chung đồ Luyện Khí.
- [x] Khai `canh_gioi_can` cho 22 món phàm nhân + toàn bộ vũ khí/đan/phù.
- [x] `tl_cho` lọc theo cảnh giới; `tl_mua` từ chối kèm lý do đọc được.
- [x] Thêm Trúc Cơ Đan + 3 món Trúc Cơ + 1 món Kết Đan để luật có vật chứng.
- [x] Đổi tên bậc cho khớp cảnh giới: 1–2 Pháp khí (Luyện Khí), 3 Linh khí
      (Trúc Cơ), 4 Pháp bảo (Kết Đan). `TL_TRAN_VU_KHI` = {1:1, 2:2, 3:3, 4:4, 5:4}.
- [x] Đo chéo Python ↔ JS: mã hàng **và giá** từng chương 1–5 lệch 0.
      28/36/94/98/98 món. Chương 1–2 không bày Trúc Cơ; chương 3 có Trúc Cơ,
      chưa có Kết Đan.

### Giao diện chợ (`docs/game/play.html`)

- [x] Bốn nhóm bấm thu/mở được: Đồ phàm nhân · Vũ khí · Đan dược · Phù lục.
- [x] Mặc định mở nhóm mới của chương đang chơi, thu gọn nhóm cũ; nhãn ghi
      "· mở từ chương N".
- [x] Nhớ trạng thái người chơi bấm **trong phiên**, không ghi localStorage.
- [x] "BÁN LẠI" không thu gọn (là túi người chơi, không phải kệ hàng).
- [x] Hiện nhãn cảnh giới trên món đòi Trúc Cơ trở lên.
- [x] Kiểm trên trình duyệt thật: chương 2 mặc định 14 món, bấm thu gọn Đan dược
      còn 12; thu gọn hết thì "BÁN LẠI" vẫn hiện; mua/bán chạy, ghi nhớ đúng khoá.

### Test

- [x] `game/_test_api.py`: 472 đạt / 1 hỏng (test bàn giao tài liệu — chính mục này).
- [x] `game/_test_engine.js`: 364 đạt / 0 hỏng.
- [x] Sửa test cũ đòi bậc 2 tên "Linh khí" → nay là "Pháp khí".

### Còn lại

- [ ] Người chơi thử chương 2–3 xem nhóm mặc định mở có đúng ý không.
- [ ] Chương 4–5 trần Kết Đan nhưng chưa có món Nguyên Anh — cần khi viết chương 5+.

---

## ✅ XONG 2026-11-17 (tiếp 5) — Tinh anh hết "100% thắng", chợ chương 1 hết đồ tu tiên

### Tinh anh / yêu vương quá yếu

- [x] Tìm ra gốc: bảng `TL_YEU_THU` khai máu **ngược bậc** — Hắc Lang tinh anh 18
      máu, Thiết Giáp Thử 16, Xích Viên 32, đều ít hơn Dã Lang thường (42).
- [x] Nâng máu: Hắc Lang 18→56, Thiết Giáp 16→64, Xích Viên 32→78,
      Bạch Lang Yêu Vương 52→92, Hắc Xà Yêu Vương 50→100. Cả Python và JS.
- [x] Giữ `TL_NGUONG` = 0 theo quyết định 2026-11-28 (bỏ ngưỡng cảnh giới).
      Đã thử dựng lại ngưỡng rồi tự lùi — không phá quyết định thiết kế.
- [x] Đo lại: tầng 1 tay không thắng tinh anh **0%**; tầng 3 + Huyền Thiết Đao 86%;
      tầng 5 tay không thắng Xích Viên 60%; yêu vương cần tầng 7.
- [x] Test hồi quy: máu theo hạng phải tăng, không con nào >100% ở tầng 1,
      tỉ lệ hiển thị khớp mô phỏng thực chiến (sai lệch < 10%).

### Chợ chương 1–2 không bán đan dược / phù lục

- [x] `_pham_tieu_hao` trả rỗng ở chương 1, hạ phẩm ở chương 2, đủ phẩm từ chương 3.
- [x] `TL_PHAM_CHO` khoá theo **chương** thay vì theo **bậc vũ khí**.
- [x] `_pc_mua`: mua không ghi phẩm thì lấy phẩm rẻ nhất chợ đang bày.
- [x] Chợ chương 1: 28 món, **22 phàm nhân (78%), 0 đan, 0 phù lục**.
- [x] Thông báo từ chối mua nêu lý do: "đan dược, phù lục là đồ tu tiên…".
- [x] Cả Python và JS; test: **Python 453 đạt, JS 346 đạt**.

### Còn mở

- [ ] Chương 3 chưa có trong truyện, nên nhánh "chợ mở đủ 4 phẩm" mới chỉ kiểm
      bằng state giả, chưa ai chơi tới.
- [ ] `game/play.html` (115 KB) và `docs/game/play.html` (162 KB) vẫn là hai bản
      khác nhau. Bản Pages dùng `docs/game/play.html`; bản server Python phục vụ
      `game/play.html`. Cần đồng bộ để giao diện chợ mới hiện ở cả hai.

## ✅ XONG 2026-11-17 (tiếp 4) — Chợ phàm nhân + rơi đồ ngẫu nhiên thật

### Chợ

- [x] Hàng phàm nhân 2 → **22 món** (lương thực, thuốc, đồ dùng, vải vóc)
- [x] Đồ ăn phàm nhân **dùng được** (`tl_uong` nhận cả đồ chợ, không chỉ đan)
- [x] Đan/phù lục chương 1–2 chỉ bày Hạ/Trung phẩm — như luật của pháp bảo
- [x] Giao diện chợ chia **nhóm hàng** thay vì một dãy dài
- [x] Chương 1: phàm nhân **50%** số món, là nhóm lớn nhất

### Rơi đồ

- [x] Viết lại `_ngau_nhien` ở **cả Python và JS** (LCG cũ làm hai số liền nhau dính nhau)
- [x] Bảng tỉ lệ rơi theo hạng thú + tỉ lệ phẩm chất
- [x] 400 trận → **14/17 loại món** rơi ra (trước: 6/17)
- [x] Test chống tương quan cho **cả hai bản**

### Còn mở

- [ ] Chương 3 chưa có trong truyện: chợ đã sẵn nhánh mở đủ 4 phẩm khi `chuong >= 3`,
      nhưng chưa ai chơi tới để kiểm thật.
- [ ] Đồ phàm nhân hiện chỉ để ăn và bán; chưa có công dụng riêng (đèn dầu soi đường
      đêm, áo tơi chống mưa) — cần cơ chế thời tiết/ánh sáng trước.

---

## ✅ XONG 2026-11-17 (tiếp 3) — Phẩm chất cho đan dược và phù lục

Trước: đan Thượng phẩm hồi đúng bằng Hạ phẩm, nhãn phẩm chỉ để trang trí. Nay hiệu
ứng nhân theo phẩm.

| Phẩm | Tụ Khí Đan | Hồi Lực Đan | Bạo Viêm Phù |
|---|---|---|---|
| Hạ | +9 tu vi | +7 sinh lực | +8 sát thương |
| Cực | +29 tu vi | +23 sinh lực | +27 sát thương |

Hai lỗi tìm ra khi làm:

1. **Phù lục trước đây không kiếm được ở đâu cả** — có trong bảng, có chỗ chọn trước
   trận, nhưng chợ không bán, quái không rơi, luyện đan không ra. Nay chợ bán đủ ba
   loại, bốn phẩm.
2. **Python và JS làm tròn lệch nhau** — Python làm tròn chẵn (28.5→28), JS lên
   (28.5→29), bốn món lệch một điểm giữa hai bản. Đã thống nhất theo JS.

Cách dùng: uống đan mà không chọn phẩm thì dùng **hạ phẩm trước** (giữ đồ quý); ném
phù trong trận thì tự lấy tấm **mạnh nhất** (ném là cố ý).

**Test:** Python **406 đạt** (thêm 18) · JS **312 đạt** (thêm 17).

## ✅ XONG 2026-11-17 (tiếp 2) — Phẩm chất, nhãn "đang mặc", bấm xem chi tiết

| Việc bạn hỏi | Trước | Sau |
|---|---|---|
| Lượm 2 Thạch Giáp Thuẫn có đeo cả 2? | **Không** — 1 ô, cái kia dự phòng. Nhưng túi gộp thành "×2", mất dấu món quý | hai phẩm khác nhau là **hai dòng riêng**, ghi rõ phẩm |
| Phân biệt món đang mặc | không có dấu gì | nhãn **"đang mặc"** xanh, cả trong túi và trên chip |
| Bấm vào vật phẩm xem công dụng | chỉ có cái tên | **bảng chi tiết**: là gì, công dụng, chỉ số, giá bán |
| Đẳng cấp trong cùng một món | một bộ chỉ số cố định | **hạ / trung / thượng / cực phẩm** — chỉ số và giá tăng theo |

Ví dụ Thạch Giáp Thuẫn: hạ +4 phòng thủ (6 bạc) → trung +6 (10) → thượng +8 (14) →
cực +11 (19). Áp cho cả pháp bảo, đan dược, phù lục.

**Lỗi tìm ra khi kiểm:** bán cái khiên **đang mặc** thì chỉ số +6 vẫn còn — bán lấy bạc
mà vẫn giữ chỉ số. Đã sửa theo lựa chọn của bạn: bán vẫn được, nhưng **mất chỉ số
ngay** và có câu báo rõ.

**Test:** Python **388 đạt** (thêm 24 phép kiểm) · JS **295 đạt** (thêm 18).

## ✅ XONG 2026-11-17 (tiếp) — Vũ khí: bán được, mua được, tự mặc, phân bậc

| Việc bạn báo | Trước | Sau |
|---|---|---|
| Bán Lôi Đình Chùy ở chợ | "Chợ không thu Lôi Đình Chùy" | **bán được 15 bạc** (nửa giá chợ) |
| Mua pháp bảo ở chợ | bày 9 món, bấm mua → **"Món này không bán"** | mua được, đúng giá, trừ ngày |
| Có được trang bị không | rơi vào túi, **không nói gì** | tay trống thì **tự mặc**, in rõ "+7 tấn công, +25 xuyên giáp" |
| Phân bậc theo chương | chương 1 bày cả 9 món; boss bậc 6 rơi **linh khí** cho phàm nhân | ch1 **3 món phàm khí**; ch2 thêm **6 món linh khí**; pháp bảo thật để chương sau |

Ba bậc đã đặt: **Phàm khí** (chương 1, còn là phàm nhân) → **Linh khí** (chương 2, đang
chuyển sang tu tiên) → **Pháp bảo** (chưa mở). Nhãn bậc hiện ngay trên chip và hàng chợ.

Mặc đồ vượt cấp bị chặn kèm lý do: *"Lôi Đình Chùy là Linh khí — cảnh giới hiện tại chưa
dùng được, phải sang chương sau"*.

**Test:** Python **362 đạt** (thêm 14 phép kiểm mới) · JS **277 đạt**.

## ✅ XONG 2026-11-17 — Trận đánh có chiều sâu (4 lớp chỉ số)

| Việc | Trạng thái | Bằng chứng |
|---|---|---|
| Trận đánh chỉ so một con số | **xong** | 4 lớp: sát thương / xuyên giáp / tốc độ / máu riêng; mô phỏng từng hiệp |
| Pháp bảo | **xong** | 2 món mặc được, cộng chỉ số thật (mặc đao: tấn công 3→8, tỉ lệ 22%→100%) |
| Phù lục | **xong** | dùng 1 lần, cộng sát thương hiệp đầu |
| Người bạn đồng hành | **xong** | Kiếm Linh / Tuyết Cơ, 2 lượt mỗi chương, thắng chắc 1 trận |
| Nhánh tà tu | **xong** | thắng nhanh hơn, bị phản phệ |
| Thua trận trong truyện | **xong** | `tran_dau: {thang, thua}` — thua đi nhánh riêng, không kẹt |
| Uống đan | **xong** | màn Uống đan (0 ngày); trước đây luyện xong là mất hút |
| `sinh_luc` bị dùng làm máu trận | **xong** | nay là sức lao động; trừ theo tỉ lệ HP mất, sàn 1 |

Đo được (Python và JS **khớp tuyệt đối**):

| Cảnh giới | Sơn Trư | Dã Lang | Bạch Lang Vương |
|---|---|---|---|
| Tầng 1 | 56% | 0% | 0% |
| Tầng 5 | 100% | 100% | 50% |

Ngưỡng cảnh giới gặp tinh anh / yêu vương đã **bỏ** theo yêu cầu — tầng nào cũng gặp
được, nhưng tỉ lệ thắng vẫn thấp nếu chưa đủ mạnh.

**Test:** JS 277 đạt / 0 hỏng · Python 350 đạt.

## ✅ XONG 2026-11-29 — Hai trong ba lỗi bạn báo

| Lỗi | Trạng thái | Bằng chứng |
|---|---|---|
| 1. Mục tiêu săn lặp lại, không đổi được | **xong** | 10 yêu thú; 10 vòng thử, **0 lần** gặp lại con vừa thua; Python↔JS khớp từng ký tự |
| 3. Nút Hệ Thống nhảy lên trên | **xong** | Lỗi thật ở **414–430px** (iPhone Pro Max). Sau sửa: 320/360/390/414/430 đều giống nhau giữa 2 chương |
| 2. Bế tắc không lên được tầng | **xong (chọn B)** | Đả tọa 30 ngày giờ lên **tầng 2**; mỗi trận mất 10.8 thay vì 21.5; thắng **giữ 18%** |

## ✅ XONG 2026-11-30 — Săn yêu thú cũng lên được tầng

Bạn yêu cầu săn cũng lên tầng. Đo trước: **18.8/100 tu vi** sau 30 ngày, **0 ván**
lên tầng. Nay: **~65/100**, **93/100 ván lên tầng 2**.

| Thay đổi | Trước | Sau |
|---|---|---|
| Tu vi khi THUA | 0 | 7 |
| Sinh lực mỗi hiệp | 2–3 | 1–2 |
| Phạt khi thua | 4 | 3 |
| Tu vi thường / tinh anh / yêu vương | 3–5 / 9–11 / 20–24 | 12–16 / 26–30 / 48–56 |
| Tỉ lệ thắng | 17% | **17% (giữ nguyên)** |

Cần bạn xác nhận: mức này có **quá dễ** không? Nếu bạn thấy dễ, hạ `TL_TU_VI_THUA`
từ 7 xuống 5–6 là mất khoảng 30–40% số ván lên tầng.

## ✅ XONG 2026-11-29 (tiếp 2) — Ba lỗi bạn báo tiếp

| Lỗi | Trước | Sau |
|---|---|---|
| 1. "random 20 lần ra đúng 2 con" | tái hiện được: 20 lần → **2 con** xen kẽ | **600 lần → 5 con, 0 lần lặp** |
| 2. Chợ chỉ mua, không bán | nguyên liệu nằm chết trong túi | **thêm mục BÁN LẠI**, chỉ hiện thứ đang có |
| 3. Hết 30 ngày vẫn không lên tầng | hết ngày là **kẹt thật**, không nút nào bấm | **nút "Sang chương N — nhận 30 ngày mới"** |

### Nguyên nhân thật của lỗi 1 (khác lần sửa trước)

`_tl_ngau` khoá hạt giống theo `ngay_da_dung` và số dòng nhật ký — **chỉ đổi khi tốn
ngày**. "Đổi con khác" không tốn ngày nên trả về **cùng một số** mỗi lần. Thêm nữa
`_tl_chon_thu` gọi máy ngẫu nhiên hai lần một lượt, mà hai số liên tiếp của LCG gần
như đối nhau → xen kẽ đều. Sửa: bộ đếm `luot_ngau` tách khỏi ngày + số phái sinh.

### Việc còn để ngỏ — cần bạn chốt

- **Vũ khí / phù lục / công pháp**: chưa tồn tại trong game (không có mã vật phẩm,
  không có chỗ dùng). Chưa làm. Muốn làm thì nói, nhưng đây là **hệ thống mới**,
  không phải sửa lỗi.
- **Săn là đường phụ**: chơi 30 ngày chỉ săn thì vẫn không lên tầng (đúng phương án B
  bạn chọn). Muốn săn cũng lên tầng thì phải đổi cân bằng tiếp.

## ✅ XONG 2026-11-29 — Lỗi 2: cân bằng tu vi (bạn chọn B)

Bạn chọn **B**: chỉ sửa tu vi + sinh lực, giữ 18% làm độ khó thật.

| Thứ | Trước | Sau |
|---|---|---|
| Đả tọa mỗi lượt | 8 tu vi | **12 tu vi** |
| Sát thương mỗi hiệp | 4–8 | **2–3** |
| Phạt khi thua | −6 | **−4** |
| Nghỉ 1 ngày hồi | 6 | **12** |
| Tỉ lệ thắng tầng 1 | 18% | **18% (giữ nguyên)** |

Đo lại: đả tọa 30 ngày **lên được tầng 2** (trước: không lên nổi tầng nào). Mỗi trận
mất **10.8** sinh lực thay vì 21.5 → đánh được **2.4 trận** trước khi phải nghỉ.

### Còn khó nhưng KHÔNG còn bế tắc

- Đường săn thuần vẫn chậm: 30 ngày chỉ được ~1 nguyên liệu, không lên tầng. Phải
  dùng đả tọa làm đường chính.
- Luyện đan cần **2 linh thảo**, bạc khởi đầu 3 chỉ mua được 1. Đây là **kinh tế bạc**,
  nằm ngoài phạm vi B — **chưa sửa**. Nếu bạn muốn mở, nói tôi một câu.

## ✅ XONG 2026-11-28 (tiếp 4) — "Tiến vào tu luyện": RPG cày cuốc đã chạy được## ✅ XONG 2026-11-28 (tiếp 4) — "Tiến vào tu luyện": RPG cày cuốc đã chạy được

Trước phiên này chỉ là **thảo luận trên giấy**. Nay đã có mã, có giao diện, có test.
Người dùng chốt 3 câu cuối: **ngân sách cách A** · **theo bảng chi phí đề xuất** ·
**dò la ra tin ngẫu nhiên** (mục Dò la đã bỏ ngày 2026-12-07).

### Đã chốt và đã làm đúng như chốt

| Chốt | Cài trong mã |
|---|---|
| Ngân sách **30 ngày dùng chung cả chương** (cách A) | `NGAY_MOI_CHUONG = 30`; `vao_dong`/`ra_dong` **không** cấp lại ngày. Sang chương mới cấp lại 30, nhưng giữ `ngay_da_dung` để dãy ngẫu nhiên không lặp y nguyên |
| Trần **Luyện Khí tầng 6** chương 2 | `TRAN_CANH_GIOI = {2: "Luyện Khí tầng 6"}`, ép trong `_thang_cap`. Cày 200 lần vẫn dừng ở tầng 6 — có test |
| Nhân vật tu luyện **là** nhân vật truyện | Dùng chung `state`: tu vi, sinh lực, bạc, túi đồ. Xuất động là tab Nhân vật đổi ngay |
| Nút trong ngăn kéo **Hệ Thống** → màn toàn khổ | `#moTuLuyen` trong `docs/game/play.html`, mở `#tuLuyen` (fixed, `z-index:16`) |
| **Mỗi nút ghi rõ giá trước khi bấm** | Mỗi dòng việc có `3 ngày` / `2 ngày · 45% thắng` ngay trên nút |
| Đấu pháp ngắn, hiện tỉ lệ thắng bằng số, có Rút | `tl_dau` (xem trước, **không tốn ngày**) → `tl_danh` (3 hiệp) |
| Thua = bị thương, **không chết** | `sinh_lực` giảm, chặn săn khi dưới 30%, nghỉ 1 ngày hồi 6 |
| Xúc xắc **có hạt giống** | FNV-1a + LCG 32 bit; bản Python và bản JS ra **đúng cùng dãy số** |
| Lưu game = **xuất file save** + dòng nhắc | `#xuatSave` / `#nhapSave` + dòng nhắc trong bảng Hệ Thống |
| Boss **nhiều đường qua** | Khoá `canh_gioi` (đánh thẳng) — khoá `tin` đã bỏ cùng Dò la ngày 2026-12-07 |

### 4 việc trong động phủ (số là **đoán, chưa cân bằng**; Dò la đã bỏ 2026-12-07)

| Việc | Ngày | Kết quả |
|---|---|---|
| Đả tọa | 3 | +8 tu vi, không rủi ro |
| Săn yêu thú | 2 | nguyên liệu + 3 tu vi, 35% bị cắn −8 sinh lực |
| Luyện đan | 1 | 2 công thức (Tụ Khí Đan 70%, Hồi Lực Đan 65%), tốn bạc + nguyên liệu |
| Đi chợ | 1 | Linh thảo 2 bạc · Bánh nướng 1 bạc |
| Nghỉ | 1 | +6 sinh lực (cần sau khi bị thương) |

### Số đo kiểm chứng (chạy lại được)

| Lệnh | Kết quả |
|---|---|
| `node game/_test_engine.js` | **248 đạt, 0 hỏng** (thêm 39 phép kiểm khối TL) |
| `python3 game/_test_api.py` | **289 đạt, 0 hỏng** (thêm 27 phép kiểm khối TL) |
| Đối chiếu hạt giống Python ↔ JS | `_hat_giong("Hàn Lập", 0)` = **254229688** ở **cả hai** bản |
| Cố tình phá trần (`tran = null`) | test báo **"mong đợi tầng 11, nhận được tầng 6"** → chốt chặn bắt đúng lỗi |
| Khổ 390×844 | 7 nút màn chính đều **≥44px**, không tràn chữ, `scrollWidth 390 = clientWidth 390` |
| Xuất → xoá localStorage → nạp file | tu vi 20, ngày 27 **khớp tuyệt đối** |

### File đã sửa

- `game/engine.py` — khối tu luyện (4 việc + nghỉ), trần cảnh giới, khoá `canh_gioi`
- `docs/game/engine.js` — bản dịch **khớp từng số** với bản Python
- `docs/game/play.html` — nút trong ngăn kéo, màn Động phủ + 4 màn phụ, xuất/nhập save
- `game_server.py` — thêm `POST /api/tu_luyen` (một đường cho xem/việc/vào/ra)
- `game/_test_engine.js`, `game/_test_api.py` — khối TL, TL2, TL3, TL4

### Còn để ngỏ (không chặn)

- **Cổng mở động phủ** đã nối: Chương 2 mở ngay tại `c2_p01`; Chương 1 đã đóng hẳn.
  Khoá boss `canh_gioi` vẫn chưa gắn vào cảnh nào trong `chuong2.json`.
- Số cân bằng (8 tu vi / 3 ngày, 45% thắng…) là **đoán** — chơi thử rồi chỉnh.
- Chưa có ảnh cho màn Động phủ; đang dùng nền giấy sẵn có.

## ✅ XONG 2026-11-28 (tiếp 6) — Ba chốt chặn bàn giao (người dùng chọn "cả 3")

Đã quên gửi link hai lần, nên người dùng chốt làm **cả ba** cách chặn kỹ thuật.

| # | Chốt | Lệnh kiểm |
|---|---|---|
| a | Script kiểm bàn giao | `python3 tools/kiem_ban_giao.py --cay` → **exit 1** khi thiếu |
| a | Nối vào bộ test | `python3 game/_test_api.py` → khối **BG**, **hỏng 2 phép** khi thiếu |
| b | Git hook sau commit | Bật: `git config core.hooksPath .githooks` → tự in năm link |
| c | Mục 0 đầu `AGENTS.md` | Ba bước nằm ở **dòng 8**, không nằm giữa file |

Bỏ qua khi commit chỉ có ảnh/`.json` sinh tự động. Kiểm **cả cây làm việc chưa commit**
(`--cay`), vì lúc chạy test thì commit chưa tồn tại.

---

## 🟡 CHỜ NGƯỜI DÙNG — hai việc, KHÔNG tự làm

**1. Cổng boss chương 2 — chờ người dùng đọc truyện rồi chỉ định cảnh.**
Cơ chế đã xong và đã test: khoá `canh_gioi` (đường đánh thẳng). Khoá `tin` đã bỏ
cùng Dò la ngày 2026-12-07. Nhưng **chưa cảnh nào trong `chuong2.json` khai**
khoá đó. Kiểm nhanh:

```bash
python3 -c "
import json
for n in (1,2):
    d=json.load(open(f'docs/game/du-lieu/chuong{n}.json',encoding='utf-8'))
    co=[x['id'] for x in d['doan'] if any(k in (x.get('dieu_kien') or {}) for k in ('canh_gioi',))]
    print(f'chuong {n}: {len(co)} doan dung cong boss')
"
```

Hiện ra `0` ở cả hai chương. Khi người dùng chỉ định cảnh, gắn khoá rồi chạy lại.

**2. Số cân bằng tu luyện — chờ người dùng chơi thử.**
Hiện tại: đả tọa 3 ngày +8 tu vi · săn 2 ngày, 35% bị cắn −8 sinh lực.
Đây là **số đoán**, chưa cân bằng.

---

## 🔴 ĐANG LÀM

### ✅ XONG 2026-11-27 (tiếp 3) — Cảnh chiến đấu chương 2 + nhánh "kết thua"

Trước: chương 2 **không có cảnh nào người chơi thật sự đánh nhau**; cao trào chỉ là đứng
nhìn Hàn Lập giết người. Nay mỗi nhánh có **3 cảnh đánh** và **1 nhánh thua**.

Chương 2: **140 → 164 đoạn** (thêm 24).

| Nhánh | Cảnh | Mã đoạn |
|---|---|---|
| Tán tu | Ba kẻ áo xám đêm (3 cách đánh) | `c2_d22c_0/1/2/3` |
| Tán tu | Tà tu bị thương ở miệng khe | `c2_d25c_0/1/2` |
| Tán tu | Bị chặn đường (4 lựa chọn) | `c2_d27c_0/1/2/3` + `c2_d27c_thua` |
| Môn phái | Ba kẻ áo xám đêm | `c2_p19c_0/1/2/3` |
| Môn phái | Tà tu bị thương | `c2_p22c_0/1/2` |
| Môn phái | Bị chặn đường | `c2_p23c_0/1/2/3` + `c2_p23c_thua` |

Kết thua khai `ket_thuc: true` + `thua: true`, **không có `lua_chon`**; giao diện bày nút
"Lùi lại, đánh khác" và "Chơi lại từ đầu". Canon: người chơi Luyện Khí tầng 1–3 **không
giết được tà tu tầng cao** — mọi cảnh đánh là thoát thân/chọn địa hình, trừ tà tu đã bị
thương nặng (và đó là lựa chọn của người chơi).

Đo lại — cả hai phải **0 hỏng**, mã thoát 0:

```bash
node game/_test_engine.js      # -> 209 đạt, 0 hỏng
python3 game/_test_api.py      # -> 262 đạt, 0 hỏng  (cần game_server.py chạy cổng 12001)
```

Kiểm phủ cảnh Chương 2 (phải ra `0` / `0 70`):

```bash
python3 -c "
import json, importlib.util as u
s=u.spec_from_file_location('c2','tools/xuong_chuong2.py'); m=u.module_from_spec(s); s.loader.exec_module(m)
d=json.load(open('game/chapters/chuong2.json',encoding='utf-8'))
thieu={x['id'] for x in d['doan'] if x['id'].startswith('c2_d') and not (x.get('hinh_anh') or {}).get('anh')}
print(len(thieu - {c['doan'] for c in m.SCENES}), len(m.SCENES))   # -> 0 70"
```

- [ ] **Chương 2 nhánh môn phái — 67 đoạn chờ khai cảnh** (`c2_p07` → `c2_p23c_thua`)
  - Làm cùng cách: mỗi cảnh một đoạn, khai trong `tools/xuong_chuong2.py`
    (hoặc module riêng `xuong_chuong2_monphai.py`), thêm nhóm cảnh, rồi dựng lại Xưởng.
  - **Chặn cứng**: khối **S** trong `game/_test_api.py` đòi mọi đoạn thiếu ảnh phải có cảnh,
    nên thêm đoạn mới mà không khai cảnh là test hỏng ngay (đã gặp 2026-11-27).
  - Đo được: `python3 -c "import json;d=json.load(open('game/chapters/chuong2.json'));print(sum(1 for x in d['doan'] if x['id'].startswith('c2_p') and not (x.get('hinh_anh') or {}).get('anh')))"`
    → hiện **67**, mục tiêu **0**

### ✅ XONG 2026-11-27 — Chốt chặn "lựa chọn khác nhau phải ra cảnh khác nhau"

Đã có test thật (trước đó tài liệu ghi nhầm là đã có): khối **N4** trong
`game/_test_engine.js`, khối **Q** trong `game/_test_api.py`.

Đo lại — cả hai phải **0 hỏng**, mã thoát 0:

```bash
node game/_test_engine.js      # -> 207 đạt, 0 hỏng
python3 game/_test_api.py      # -> 249 đạt, 0 hỏng  (cần game_server.py chạy cổng 12001)
```

Chứng minh chốt chặn bắt được lỗi: cho `c1_d05` hai lựa chọn cùng trỏ `c1_d06_0`
→ test báo `c1_d05 -> c1_d06_0 (2 lựa chọn)` và thoát mã 1.

Kiểm cảnh mồ côi (đoạn không ai trỏ tới) — cả hai chương phải ra `[]`:

```bash
python3 -c "
import json,io
for so in (1,2):
    d=json.load(io.open(f'game/chapters/chuong{so}.json',encoding='utf-8'))
    D={x['id']:x for x in d['doan']}
    thay,hang=set(),list(d['doan_dau_theo_nhom'].values())
    while hang:
        x=hang.pop()
        if x in thay or x not in D: continue
        thay.add(x); hang+=[l['den'] for l in D[x].get('lua_chon') or [] if l['den']!='__ket_thuc__']
    print(f'chuong{so}: {len(D)} doan, mo coi: {sorted(set(D)-thay)}')
"
```

⚠ `tools/tach_canh.py` **không idempotent** — chạy lại phải `git checkout
game/chapters/*.json` trước, nếu không sẽ sinh cảnh lồng `c2_d27_0_0`.

### ✅ XONG 2026-11-27 — Nút tải toàn bộ cốt truyện (.txt)

Trang `docs/nhap/so-do-cot-truyen.html` có nút **⬇ Tải toàn bộ cốt truyện (.txt)**.
Tệp `docs/nhap/cot-truyen-day-du.txt` sinh tự động, 144/144 đoạn, 256.669 byte.

Đo lại: `python3 tools/tao_so_do_cot_truyen.py` rồi
`grep -o '── \[[a-z0-9_]*\]' docs/nhap/cot-truyen-day-du.txt | wc -l` → phải ra **144**.

### ✅ XONG 2026-11-27 — Danh sách link bàn giao đúng năm chỗ

`tools/ban_giao.py` in đúng năm link cố định (xưởng âm · xưởng ảnh · xưởng video ·
game · sơ đồ cốt truyện), không phải "trang vừa đổi". Đo lại:
`python3 tools/ban_giao.py --khong-kiem` → phải ra đúng **5 dòng** link.

- [ ] **Chương 2 — gắn lại `bien_the` (đổi giọng kể theo hảo cảm)**
  - Bản tách hai nhánh viết lại phần Thái Nam → cơ chế chỉ còn ở `c2_d06`, `c2_p02`
  - Cần gắn lại vào đoạn mới: `c2_d22`, `c2_d23`, `c2_p19`, `c2_p20` (chỗ tương ứng cảnh cũ)
  - ⚠ Đây là **viết nội dung** → hỏi người dùng trước khi làm
  - Đo được: `python3 -c "import json;d=json.load(open('game/chapters/chuong2.json'));print(sum(1 for x in d['doan'] if x.get('bien_the')))"` → hiện **2**, mục tiêu ≥ 8

- [x] ~~**Trang báo cáo `docs/nhap/ban-dong-hanh.html`**~~ — trang + tool sinh **đã xoá**
      cùng Chương 2.

- [~] **Phần ảnh — Xưởng TỰ ĐỘNG trên GitHub** (thay quy trình cũ)
  - [x] **Xưởng tĩnh trên Pages** ✓ — `docs/xuong/index.html`, bố cục theo từng chương,
        prompt từng ảnh + nút copy + trạng thái ảnh, không cần server
  - [x] **GitHub Action tự xử lý ảnh** ✓ — dán ảnh vào Issue (nhãn `xuong-anh`) hoặc bỏ
        vào `xuong-inbox/` → tự nhận diện → nén → ghép vào đúng đoạn → deploy → báo trong Issue
  - [x] **Bản đồ ảnh → đoạn** ✓ — `DOAN_CUA_ANH` (mỗi ảnh đúng **một** đoạn)
  - [~] **→ Người dùng: cần thêm secret `GEMINI_KEY`** (1 lần) để AI nhận diện ảnh
  - **Tiến độ ảnh cảnh Chương 1: 29/64 đoạn có ảnh** (mỗi đoạn một cảnh riêng)
    - [x] **Nhánh môn phái — 6/41 đoạn có ảnh** (p05 · p07 · p08 · p11 · p16 · p19)
    - [ ] Nhánh môn phái còn **35 cảnh chờ vẽ** — prompt + nút 📁 Up đã sẵn trong Xưởng

---

## ✅ VỪA XONG — Dán ảnh ngay dưới prompt, tự đưa lên GitHub

- [x] **Bỏ nút 📤 Gửi ảnh này** (mở Issue nhiều bước). Thay bằng **ô dán ảnh ngay trong
  thẻ**: dán `Ctrl+V` / kéo thả / **📂 Chọn file** → ảnh **nén trên máy** → tự
  `PUT` lên `xuong-inbox/<mã>/` qua GitHub Contents API. Bot nhận theo **tên thư mục = mã ảnh**
  nên gán thẳng, không đoán sai.
- [x] **🔑 Kết nối GitHub (1 lần)**: dán fine-grained token (quyền **Contents: Read and write**);
  lưu ở `localStorage`, chỉ gửi tới `api.github.com`. Có nút **Quên token** và link tạo token sẵn.
- [x] Bấm vào ô = **chọn ô làm đích cho Ctrl+V** (không mở hộp chọn file → không dán nhầm thẻ).
- [x] Vẫn giữ đường lui: mở Issue trống, và "Up thẳng vào thư mục" (không cần token).
- [x] Kiểm thử: engine 105/105 · API 159/159 · logic `ghPutAnh` tạo mới/ghi đè/xoá đều OK trên repo thật.

## ✅ VỪA XONG — Gửi ảnh qua Issue (cách cũ, vẫn dùng được)

- [x] Mỗi nhóm cảnh (từ 2 ảnh) có nút **📤 Gửi ảnh cho CẢ NHÓM** — Issue điền sẵn danh sách
  mã theo thứ tự; dán ảnh đúng thứ tự là xong.
- [x] `tools/xu_ly_inbox.py`: thêm `ma_anh_trong()` đọc dòng `mã-ảnh:` (chịu được
  "ma-anh", "mã ảnh", "MÃ-ẢNH"); `tai_tu_urls()` gán mã theo thứ tự URL.

## ✅ VỪA XONG — Sửa lỗi copy + tách ảnh hai nhánh (không dùng chung)

- [x] **Sửa lỗi không copy được prompt**: 52 ID trùng — thẻ `<article>/<section>` và ô
  `<textarea>` dùng chung một `id`, nên `getElementById` trả về thẻ (không có `.value`)
  thay vì ô chữ. Tách id ô chữ thành `<id>-t`. Kiểm: 0 ID trùng, 58 nút copy đều trỏ
  đúng ô chữ.
- [x] Hàm `cpText` viết lại: không phụ thuộc `ta.select()`, có đường dự phòng
  (`execCommand`) và báo lỗi rõ nếu không tìm thấy ô chữ.
- [x] **Tách ảnh hai nhánh**: bỏ nhóm "Cảnh dùng chung hai nhánh". Ba ảnh từng chia sẻ
  thực ra là ba cảnh khác nhau → tạo 3 ảnh riêng cho nhánh môn phái:
  `bc_quan_nuoc` (p05), `bc_mon_phai_tan_hoang` (p16), `bc_binh_minh_ngoc_cot` (p19).
- [x] Gỡ `anh` khỏi 3 đoạn môn phái để chờ ảnh riêng (bot tự gán khi bạn gửi lên).
- [x] Nhánh môn phái: **3 → 6 ảnh**; tổng Xưởng **36 ảnh cảnh**, 19 nhóm, 3 phần.
- [x] Kiểm thử: engine 105/105 · API 161/161.

## ✅ VỪA XONG — Sắp xếp lại Xưởng: 3 tầng phần · nhóm cảnh · từng ảnh

- [x] **Bố cục 3 tầng** trong `docs/xuong/index.html`:
  - **PHẦN**: 🧰 Dùng chung · 🍂 Chương 1 nhánh Tán tu · ⛩️ Chương 1 nhánh Môn phái
  - **NHÓM CẢNH**: 16 nhóm theo cảnh liên tiếp trong truyện (Chợ sớm, Miếu hoang — Đỗ Tam,
    Kiếm linh, Trấn cháy, Hàn Lập, Tân xá, Ngọc cốt, Tuyết Cơ…)
  - **TỪNG ẢNH**: 33 ảnh cảnh, đánh số C.x / D.x / P.x theo từng phần
- [x] **Prompt 3 mức**: toàn phần (3 nút) · cả nhóm cảnh (16 nút) · từng ảnh (33 nút).
  Prompt cả nhóm và toàn phần tự nhắc **đính kèm ảnh mẫu** để giữ mặt/tóc/áo nhân vật.
- [x] **Mục lục** nhảy nhanh tới từng phần/nhóm; **Hộp nhận ảnh** xếp theo phần.
- [x] Ảnh mẫu tách riêng ở **thư viện** (9 ảnh), không đánh số trùng với ảnh cảnh.
- [x] `ten_sach()` bỏ mã đợt cũ (B.x/C.x/D.x) khỏi tên hiển thị để không trùng số mới.
- [x] Dữ liệu bố cục: `XUONG_PHAN` + `NHOM_CANH` trong `tools_server.py`; dựng bằng
  `python3 tools/build_xuong.py`.
- [x] Kiểm thử: engine 105/105 · API 161/161 · trang dựng 0 placeholder sót.

## ✅ VỪA XONG — Xưởng ảnh tự động trên GitHub

- [x] **Xưởng tĩnh trên Pages** — `docs/xuong/index.html`, bố cục theo từng chương,
      prompt từng ảnh + nút copy + trạng thái ảnh. Không cần server.
- [x] **GitHub Action** `.github/workflows/xuong-anh.yml` — dán ảnh vào Issue (nhãn
      `xuong-anh`) hoặc bỏ vào `xuong-inbox/` → tự nhận diện → nén → ghép vào đúng đoạn →
      cập nhật thư viện → dựng lại Xưởng → commit → deploy Pages → báo lại trong Issue.
- [x] **Bản đồ ảnh → đoạn** `DOAN_CUA_ANH` — ảnh mới (D.x) thay ảnh dùng chung ở đúng đoạn.
- [x] **Nhận diện 3 đường**: thư mục = mã (100%) · tên file chứa mã (100%) · AI vision.
      Không có khoá AI → báo cần xác nhận, không gán bừa.
- [x] Kiểm thử: Engine **105/105** · API **161/161** · nhận diện thật **95%**.
- [ ] **Người dùng cần thêm secret `GEMINI_KEY`** (1 lần) để bật nhận diện AI.

---

## ✅ VỪA XONG — Ghép 3 ảnh nhóm 1 vào game

- [x] Ghép 3 ảnh phong cảnh vào đúng đoạn theo `use` trong Xưởng:
      `bc_cho_02`→`c1_d02` · `bc_cho_03`→`c1_d02b` · `bc_mieu_trong`→`c1_d04b`
- [x] Cập nhật `docs/assets/library/index.json`: thêm 3 mục mới, sửa `dung_o`
      (`bc_cho_01` bỏ `c1_d02`/`c1_d02b`; `bc_mieu_hoang` bỏ `c1_d04b`)
- [x] Sửa ảnh gán sai `c1_p19` (kết chương) → `bc_binh_minh` (thay `vt_ngoc_cot`)
- [x] Đồng bộ `game/chapters/chuong1.json` **và** `docs/game/du-lieu/chuong1.json`
- [x] Engine test **105/105** · API test **161/161**

---

## ✅ VỪA XONG — Nhóm 1 phong cảnh (PR #31)

- [x] Nhận 3 ảnh: `bc_cho_02` · `bc_cho_03` · `bc_mieu_trong` (900×1200, 3:4 ✓)
- [x] AI vision: khớp cảnh 95/100, phong cách 90/100, không chữ
- [x] Lưu cả `assets/` và `docs/assets/`

---

## ✅ VỪA XONG — Thư viện ảnh mẫu (PR #30)

- [x] Mục **📚 Thư viện ảnh mẫu**: lưới 9 ảnh, mỗi ảnh có xem trước + tên + badge + nút tải
- [x] Đường dẫn tuyệt đối `/assets/scene/...` (không hỏng khi URL có `/` cuối)
- [x] Engine test **105/105** · API test **161/161**

---

## ✅ VỪA XONG — Chia nhóm ảnh đợt 1 (PR #29)

- [x] 14 ảnh đợt 1 chia **7 nhóm theo nhân vật**, mỗi nhóm 1 nút Copy + tải .txt
  - Prompt nhóm có khối `ATTACHED REFERENCE IMAGE(S)` nhắc AI giữ mặt/tóc/áo
- [x] Engine test **105/105** · API test **161/161**
- [x] Xưởng: 7 thẻ nhóm hiển thị, 0 placeholder sót, ngữ pháp đúng

---

## ✅ VỪA XONG — Nhận 4 ảnh mẫu tham chiếu

- [x] 4 ảnh mẫu vào `assets/scene/` + `docs/assets/scene/` (commit `0ceacd7`)
  - `nv_chinh_mau` · `nv_mac_dai_phu_mau` · `nv_do_tam_mau` · `nv_hung_ba_mau`
  - Kiểm tra: 900×1200 (3:4 ✓) · AI xác nhận đúng canon + đúng dạng ảnh mẫu (1 nhân vật, nền trống)
- [x] **9 ảnh mẫu sẵn sàng** = 4 mới + 5 cũ (Tuyết Cơ, Hàn Lập, Kiếm linh, Ngọc cốt, Hộp kiếm)
- [x] Phân tích: 14 ảnh đợt 1 chia **6 nhóm theo nhân vật** (để đính kèm đúng ảnh mẫu)

---

## ✅ VỪA XONG — Thêm prompt ảnh vào Xưởng

- [x] Xưởng (`tools_server.py`): thêm **18 asset mới** (4 ảnh mẫu + 14 ảnh đợt 1)
  - Tổng ASSETS: 19 → **37**
  - 2 khối mới **lên đầu trang** + 2 nút copy + 2 nút tải .txt
- [x] Engine test **105/105** · API test **161/161** (test nén ảnh nay cũng đạt)
- [x] Đã khôi phục 2 ảnh thật bị API test ghi đè (`bc_cho_01`, `divider-ink`)

---

## ✅ VỪA XONG — Đẩy văn lên web

- [x] PR **#27** merged (commit `e530a3a`): sửa văn trùng Chương 1 + bảng canon + sổ việc
  - Đã kiểm chứng web thật: `p05c`/`p19` là bản mới, **0 đoạn** còn câu mơ cũ
  - GitHub Pages deploy: **success**
  - URL game: https://huuducbkb.github.io/game-hong-duc-lam/game/play.html

---

## 🟡 CHỜ LÀM — ẢNH (mỗi cảnh 1 ảnh riêng)

- [x] **Bảng canon nhân vật & đồ vật** — `tai-lieu/CANON-NHAN-VAT-DO-VAT.md`
- [~] **Ảnh mẫu tham chiếu** (vẽ 1 lần, dùng lại cho mọi chương sau)
  - [ ] 4 ảnh mẫu cần vẽ: nhân vật chính · Mạc Đại Phu · Đỗ Tam · Hùng Bá
- [ ] **Ảnh cảnh Chương 1 — mỗi đoạn một cảnh riêng**
  - Quy tắc: **mỗi đoạn truyện một ảnh riêng**, hai nhánh không dùng chung ảnh.
    Nhánh môn phái trước đây chỉ 6 ảnh gánh 41 đoạn → đã bổ sung **35 cảnh còn thiếu** vào Xưởng (`tools/xuong_monphai.py`).
  - [x] Nhánh môn phái — 41 đoạn, **41 cảnh riêng** (6 ảnh đã có + 35 prompt mới)
        · 6 đoạn đã gán ảnh (p05 · p07 · p08 · p11 · p16 · p19)
        · 35 cảnh còn lại chờ vẽ (prompt + nút 📁 Up đã sẵn trong Xưởng)
  - Nhóm cảnh môn phái trong Xưởng: mở đầu · sân tập/sân sau · vườn thuốc ·
    quán nước & khe núi · ngọc cốt · Tuyết Cơ · tân xá · tập kích · cổng đông ·
    hỏa trường · sau trận · Hàn Lập · kết chương.
- [ ] Sửa ảnh gán sai: `c1_p19` (kết chương) → `bc_binh_minh` (thay `vt_ngoc_cot`)
      → [x] **ĐÃ SỬA** (xem "VỪA XONG — Ghép 3 ảnh nhóm 1 vào game")

---

## 🟢 ĐÃ XONG

- [x] **Sửa văn trùng Chương 1** — 8 đoạn viết lại (`c1_p03e`, `c1_p05c`, `c1_p06b`,
      `c1_p03d`, `c1_p05b`, `c1_p06`, `c1_p17`, `c1_p19`). Quét trùng: **5 cặp → 0 cặp**.
      Engine test 105/105 · API test 160/161 (1 test nén ảnh hỏng sẵn, không liên quan).
- [x] **Bảng canon nhân vật & đồ vật** — `tai-lieu/CANON-NHAN-VAT-DO-VAT.md`
      (7 nhân vật + 5 đồ vật + bối cảnh + quy tắc bất di bất dịch)
- [x] **Xoá kế hoạch viết lại** (`KE-HOACH-SUA-CHUONG-1.md`) — người dùng chốt
      **giữ hướng hiện tại**, không viết lại. Đã bảo tồn: khung 7 giai đoạn + chi tiết
      3 nhánh chưa xây → chuyển vào `Y-TUONG-3-NHANH-CHUA-XAY.md`
- [x] **Sổ việc** — `tai-lieu/VIEC-CAN-LAM.md` (file này)
- [x] Sửa Xưởng cảnh báo ảnh chưa gán prompt — PR #25

---

## ⏸️ ĐÃ QUYẾT — không còn là "chưa quyết"

- [x] ~~Kế hoạch viết lại Chương 1~~ → **HUỶ** (người dùng chốt 2026-11-17).
      Hướng hiện tại là nhánh môn phái; tiếp tục phát triển.
- [ ] 3 nhánh dược đồng / gia tộc / hắc đạo — đã gỡ, xây lại sau
      (`tai-lieu/Y-TUONG-3-NHANH-CHUA-XAY.md` — đã bổ sung khung 7 giai đoạn + chi tiết cơ duyên)

---

## 📌 QUYẾT ĐỊNH ĐÃ CHỐT (không hỏi lại)

| Ngày | Quyết định |
|---|---|
| 2026-11-17 | **Mỗi cảnh = 1 ảnh riêng** — không dùng lại ảnh giữa các cảnh |
| 2026-11-17 | Cùng nhân vật nhưng **khác tư thế / biểu cảm** ở mỗi cảnh |
| 2026-11-17 | Nhân vật & đồ vật phải **nhất quán qua các chương** → dùng bảng canon + ảnh mẫu tham chiếu |
| 2026-11-17 | **Sửa văn trước**, ảnh sau |
| 2026-11-17 | Ảnh phải **thay được từng tấm** khi cần (tên file tách rời code) |
| — | Repo `huuducbkb/game-hong-duc-lam` public, deploy GitHub Pages |
| — | Người chơi dùng Safari (iPad/iPhone), **không có terminal** → mọi thao tác qua web |
| — | **Không tự thêm tính năng** — bàn trước khi làm |

---

## 📋 QUY TRÌNH THÊM ẢNH (đã chốt, dùng lại mỗi lần)

1. AI soạn **prompt gộp** (kèm ảnh mẫu tham chiếu nếu có)
2. Người dùng dán vào Gemini → vẽ ra
3. Người dùng tải lên **Xưởng** (`/upload`)
4. AI ghép vào game → đồng bộ `assets/scene/` **và** `docs/assets/scene/`
5. Cập nhật `docs/assets/library/index.json` (ghi `dung_o`)
6. Commit → PR → merge → deploy GitHub Pages → kiểm tra HTTP 200
