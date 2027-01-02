# Nhật ký công việc

File này để **mở khung chat mới vẫn nắm được việc đã làm**. Chat cũ lỗi thì đọc file này
là hiểu ngay: đã làm gì, đang ở đâu, còn gì chưa xong, đo bằng cách nào.

Quy ước ghi: mới nhất ở **trên cùng**. Mỗi mục có **ngày · việc · đã đổi file nào ·
kiểm chứng bằng số đo nào**. Không ghi "đã sửa cho đẹp hơn" — phải ghi đo được cái gì.

## 2027-01-01 · Xưởng video: đọc manifest từ GitHub API + xoá hàng loạt **1 commit** (Git Data API)
- **Sếp báo (video 22:20):** xoá 50 tranh Xuân Thu Đồ (`xtd_05_03_01..50`) mất **2 m 33 s** (50 commit lẻ, kẹt hàng đợi build Pages); vừa xoá xong 4 giây, tải lại Xưởng vẫn hiện **50 tranh / 3 ảnh** vì trang đọc `taq-mon-anh.json` + `taq-xuan-thu-do.json` qua **cache GitHub Pages**, không phải bản trên `main`.
- **Vá 1 — đọc manifest trực tiếp từ GitHub Contents API:**
  - `XG.api()` (`docs/assets/xuong-gui.js`) nhận thêm `opt.accept` + `opt.raw` (trả nguyên văn body, vẫn `cache:'no-store'` và retry 429/403 như cũ).
  - Thêm `taqDocJsonGithub()` (gọi `/repos/{owner}/{repo}/contents/<đường>?ref=main` với **`Accept: application/vnd.github.raw+json`**) và `taqDocManifest(đường, dsDựPhòng)`: có token ⇒ đọc **thẳng `main`**; API lỗi/không quyền ⇒ mới lùi về `../assets/...?t=Date.now()` (+ `raw.githubusercontent.com`).
  - Áp cho **cả 3** manifest: album Tiểu nhị (`taqAlbumTai`), Xuân Thu Đồ (`taqXtdTai`), Lưu Ảnh Thạch (`taqLatTai`).
- **Vá 2 — gộp xoá hàng loạt thành ĐÚNG 1 commit (Git Data API):**
  - `xgGitXoaNhieu(dsXoa, tapTin, msg)` → `GET git/ref/heads/main` → `GET git/commits/{base_sha}` (lấy `base_tree`) → `POST git/blobs` (manifest mới) → `POST git/trees` (`base_tree` + `{path, mode:'100644', type:'blob', sha:null}` cho từng tệp xoá) → `POST git/commits` (kèm `[skip tach-nen]`) → `PATCH git/refs/heads/main`. Gặp **409/422** (nhánh vừa đổi) ⇒ **thử lại 1 lần**; lỗi khác/quyền ⇒ ném ra để lùi về xoá tuần tự.
  - Áp cho **xoá hàng loạt Xuân Thu Đồ** (`taqXtdXoaHangLoat`) và **xoá hàng loạt album Tiểu nhị** (`taqAlbumXoaHangLoat`: PNG game + file gốc inbox cùng tên + manifest trong **1 cây**).
  - Đếm “đã xoá / đã đồng bộ” bằng **1 lần** đọc danh sách thư mục (`taqThuMucGithub`), không cần `GET` từng tệp nữa.
  - Xong việc hiện thêm dòng: **“Đã xoá trên GitHub — nếu mở game hãy chờ Pages cập nhật ~30–90 giây.”** (`TAQ_GHI_CHU_PAGES`).
- **Đo lại:** 6 tranh = **1 commit** (không DELETE lẻ, không PUT manifest), cây commit có 6 mục `sha:null` + blob manifest; 403 ⇒ lùi tuần tự vẫn xong; 422 ⇒ thử lại 1 lần.
- **Test:** Engine **360/0**; API **792/0** (+6 bài: `XG.api` accept/raw, manifest Contents API, 6 bước Git Data API, 1-commit + thứ tự fallback, ghi chú Pages, có bài thử Playwright mới); Playwright **390×844 + 1280×800, 0 pageerror**: mới `tools/kiem_xuong_git_api_playwright.py` (manifest API 8 tranh dù Pages trả 9 · xoá 6 tranh = 1 commit · 422 thử lại · 403 lùi tuần tự) + cập nhật `kiem_taq_xtd` (xoá hàng loạt = 1 commit), `kiem_taq_goimon` (album + inbox = 1 commit), `kiem_taq_lat`, `kiem_xuong_tien_trinh` (API 401 ⇒ vẫn chạy), `kiem_taq_giao_dien` xanh.
- **Kiểm trên trang LIVE** (Pages): `xuong-video/index.html` có `taqDocManifest`/`xgGitXoaNhieu` (7 chỗ), `assets/xuong-gui.js` có `opt.accept`/`opt.raw` (3 chỗ); Playwright 2 cỡ màn trên trang LIVE: **3 lần** gọi Contents API (cả 3 `Accept: application/vnd.github.raw+json`), token giả 401 ⇒ vẫn hiện **73 ảnh album**, **0 pageerror**.
- **Ảnh kiểm chứng:** `tai-lieu/kiem-chung-git-api/xuong-xoa-6-tranh-1-commit-{390x844,1280x800}.png` (2 tranh còn lại + “(gộp vào 1 commit duy nhất)” + ghi chú Pages).
- **Giữ nguyên:** 6 đường dẫn bảo vệ, `KLO_TEST_WALLET = true`, `9de6cb3` (vá `Bot lỗi skipped`), `bc59388` (gỡ watermark/làm nét), `d179471` (cuộn dọc), `d205c8c` (`GainNode`), `0da9863` (A→A), `ee23eeb`, `4b63304`/`6cb4cbf`, `84d06be`, `birefnet-general`, `.taq-npc-feather-x/y`, `#taqCfmBox`. Không xoá ảnh nào, không chạy `rembg`, không sửa pixel PNG.

## 2027-01-01 · Vá `❌ Bot lỗi (skipped)` khi úp ảnh album `.jpeg` (XGProg bám sai run)
- **Sếp báo (ảnh 22:08):** úp `SnapEdit_20270101_163836839.jpeg` cho `klo_npc_taq_mon_05.png` → thanh trên `✅ Đã hoàn tất 1/1 tệp!` (✓ Đã úp lên GitHub), thanh bot lại `❌ Bot lỗi (skipped)`.
- **Nguyên nhân gốc (đo từ log thật, không đoán):**
  - Run của **chính commit úp ảnh** `274940e` là **53156449521 → success**; bot tách nền xong lúc **15:10:26**: `[OK] klo_npc_taq_mon_05_03.jpeg -> docs/assets/klo/klo_npc_taq_mon_05_03.png (900x1200) · nhân vật 93.6% cao`, commit `7974ddf` + entry trong `taq-mon-anh.json`.
  - Nhưng **41 giây trước** có commit `ad6f866` *"Xưởng video: xoá gốc inbox goi_ngo_sen — klo_npc_taq_mon_05_03.jpeg **[skip tach-nen]**"* (dọn bản gốc của lần up trước) ⇒ `tach-nen-taq.yml` **có chạy** nhưng job bị `if: !contains(head_commit.message,'[skip tach-nen]')` bỏ ⇒ run **53156301571 = `skipped`**.
  - `XGProg.theoDoiWorkflow` bản cũ lọc run **chỉ theo thời gian** (`created_at >= first - 90s`), chỉ bỏ `cancelled`, **không lọc `head_sha`**; lần `check()` **đầu tiên chạy ngay** nên thấy run `skipped` kia (đã `completed`) là run mới nhất ⇒ in `❌ Bot lỗi (skipped)` rồi `stop()`. Run thật xong sau đó nhưng **không còn ai theo dõi**.
  - Vì tưởng lỗi, 15:20:54 sếp xoá ảnh `05_03` (nút ✕) ⇒ xoá luôn PNG + bản gốc inbox ⇒ album còn 2 ảnh.
- **Vá (4 chỗ):**
  1. `docs/assets/xuong-gui.js` — `theoDoiWorkflow(opt)` nhận thêm **`opt.sha`**: chỉ bám run có `head_sha` = commit vừa up; **bỏ qua cả `skipped` lẫn `cancelled`**; nếu chỉ có run skipped thì chờ (ghi *"Run này đã bị bỏ qua — chờ run mới của commit vừa up"*), quá `opt.choSkip` (mặc định 45 s) mới báo **⚪ Bot bỏ qua commit này — không có gì để xử lý (không phải lỗi)** màu xanh, không log đỏ. `checkPages` cũng bỏ run `skipped`.
  2. `tools/xuong/build_xuong_video.py` (+ **sinh lại** `docs/xuong-video/index.html`): `kloPutGitHub` **trả JSON của PUT** (cả 2 nhánh `return`), thêm `taqShaCommit(r)= r.commit.sha`; `taqAlbumUp` giữ `shaCuoi` (commit của ảnh cuối), `kloUpMot` giữ `shaMoi`, truyền `sha:` vào `theoDoiWorkflow('tach-nen-taq.yml')`.
  3. `.github/workflows/tach-nen-taq.yml` — ghi rõ `paths` 4 đuôi (`.png .jpg .jpeg .webp`) bên cạnh `xuong-inbox/taq-mon/**` để không ai sửa thành lọc thiếu đuôi.
  4. Code up ảnh gốc **không** gắn `[skip tach-nen]` (chỉ lệnh xoá inbox / xoá tranh mới gắn) — nay có test chốt.
- **Trả lại ảnh của sếp:** phục hồi **đúng** `docs/assets/klo/klo_npc_taq_mon_05_03.png` + entry `meta` (`zoom 1.067, originY 0, w_ratio 0.628`) từ commit bot `7974ddf` — **không chạy lại `rembg`**, không sửa điểm ảnh; `goi_ngo_sen` nay **3 ảnh**.
- **Test:** Engine **360/0**; API **786/0** (thêm 6 bài: lọc `head_sha`, skipped/cancelled không báo đỏ, truyền `sha` cho 1 ảnh + nhiều ảnh, lệnh up không gắn `[skip tach-nen]`, workflow đủ 4 đuôi, script `EXTS` đủ 4 đuôi); Playwright `kiem_xuong_tien_trinh_playwright.py` **3 Xưởng × 2 cỡ màn** thêm 3 cảnh (`skipped` của commit cũ ⇒ vẫn chờ, **không** "Bot lỗi"; `skipped` của chính commit ⇒ "Bot bỏ qua", không đỏ; `skipped` chen trước run success ⇒ vẫn báo xong) + `kiem_taq_goimon`, `kiem_taq_xtd`, `kiem_taq_lat`, `kiem_taq_giao_dien` xanh, **0 pageerror**.
- **Ảnh kiểm chứng:** `tai-lieu/kiem-chung-bot-skip/bot-{chay,skip}-{390x844,1280x800}.png` — `bot-chay` = thanh "✅ Đã tách nền & lên game!" dù **có** run skipped chen trước; `bot-skip` = "⚪ Bot bỏ qua commit này — không có gì để xử lý (không phải lỗi)".
- **Kiểm trên trang LIVE** (`xuong-video/index.html` + `assets/xuong-gui.js` trên Pages): `200` cả 4 tệp; `xuong-gui.js` có `opt.sha` + so `"skipped"` (3 chỗ); `index.html` có `taqShaCommit`/`sha:shaCuoi`; `assets/klo/taq-mon-anh.json` → `goi_ngo_sen` = **3 ảnh** (`05`, `05_02`, `05_03`); `assets/klo/klo_npc_taq_mon_05_03.png` trả **200** (ảnh sếp đã về album).
- **Đã push `main` `9de6cb3`** (`[skip tach-nen]`): CI Kiểm thử **53161063652** (Engine 360/0, API 786/0), Pages **53161063547**.
- **Giữ nguyên:** 6 đường dẫn bảo vệ, `KLO_TEST_WALLET = true`, `bc59388` (gỡ watermark/làm nét), `d179471` (cuộn dọc), `d205c8c` (`GainNode`), `0da9863` (A→A), `ee23eeb`, `4b63304`/`6cb4cbf`, `84d06be`, `.taq-npc-feather-x/y`, `#taqCfmBox`. Không xoá ảnh nào, không chạy `rembg`, không sửa pixel PNG.

## 2027-01-01 · Gỡ **hẳn** xoá watermark + làm nét khỏi Xưởng video / Khoái Lạc Oa
- **Sếp giao:** xoá sạch 2 tính năng (xoá watermark, làm nét) trong Khoái Lạc Oa / Xưởng video / Thanh Âm quán — không để rác code, không đụng phần đang chạy tốt.
- **Rà soát:** 2 tính năng nằm **trọn** trong `docs/xuong-video/index.html` (sinh từ `tools/xuong/build_xuong_video.py`) + 3 script riêng. `docs/xuong/index.html` (Xưởng ảnh) và `docs/game/play.html` **không** có (chữ "watermark" ở đó chỉ là câu prompt "no watermark" — giữ nguyên). `tools/xuong/xuong_khoai_lac.py`, `xuong_video.py` cũng chỉ có prompt — giữ.
- **Đã xoá trong generator + trang dựng sẵn (đo được):** 1263 dòng JS (`TAQ_XL_*`, `taqXl*` 40 hàm, `TAQ_WM*`, `taqWm*` 26 hàm, `taqXtdXuLyLai`, `taqXlDoc/Noi/TuyChon/XuLyAnh/LamNetBlob`), 50 dòng CSS (`.taq-xtd-loc`, `.taq-album-xu-ly`, `.taq-album-wm`, `.taq-wm-*`), markup ô tick `🧽 Xoá watermark` / `✨ Làm nét` / `dải đáy … %`, 2 nút `✨` `🧽` trên mỗi tranh, cả hộp `#taqWmModal` (58 dòng: 5 nút góc, ô gõ chữ + 🎯 Dò theo chữ, 🔎 Xem gần 4 góc, Trước/Sau, Hoàn tác, thanh %), 3 lời gọi `taqXlNoi(hop)` + `taqXlDoc()` ở khởi tạo, và dòng `if(TAQ_XL.net) blob=await taqXlLamNetBlob(blob,0.55)` trong đường up album.
- **Up tranh Xuân Thu Đồ nay NGUYÊN BYTE:** `taqXtdUp` gửi thẳng `File` gốc, **giữ đúng đuôi** (`xtd_05_03.jpg` thay vì luôn `.png`), không canvas, không phóng 1,5×, không đổi điểm ảnh; câu xong đổi thành `✅ Đã úp xong N/M tranh Xuân Thu Đồ (nguyên byte gốc).`; ghi chú khung đổi thành *"Ảnh giữ nguyên byte gốc — không nén, không đổi kích thước, không sửa điểm ảnh."*
- **Xoá file:** `tools/xuong/lam_net_anh_klo.py` (làm nét 73 PNG), `tools/kiem_xuong_xu_ly_anh_playwright.py` (bài thử chỉ của 2 tính năng), `tools/chup_xu_ly_anh_playwright.py` (ảnh kiểm chứng của 2 tính năng), sổ `docs/assets/klo/lam-net-anh-klo.json`. **Giữ** `tools/xuong/do_net_anh.py` — chỉ **đo** độ đặc mực line-art, không sửa ảnh.
- **Test:** Engine **360/0**; API **780/0** (thêm 2 bài: *"đã gỡ HẲN…"* — không còn 19 dấu vết UI/hàm ở cả trang dựng sẵn lẫn generator + 3 script đã mất; *"úp NGUYÊN BYTE"* — `const blob=f;`, không còn `taqXl`); Playwright **390×844 + 1280×800, 0 pageerror**: `[data-taq-xtd-loc]=0`, `.taq-album-wm=0`, `.taq-album-xu-ly=0`, `#taqWmModal=0`, chữ "Xoá watermark"/"Làm nét"/"dải đáy" = 0, dòng tỷ lệ vẫn còn 1, lưới tranh vẫn 2; `kiem_taq_xtd` xanh (úp 2 tranh → `xtd_05_03.jpg`/`xtd_05_04.jpg`, manifest 1 lần, xoá hàng loạt), `kiem_taq_lat`, `kiem_xuong_tien_trinh`, `kiem_taq_giao_dien`, `kiem_taq_goimon` xanh.
- **Kiểm trên trang LIVE** (`xuong-video/index.html` trên Pages, Playwright 2 cỡ màn): mở 📜 `klo_npc_taq_mon_05.png` → `[data-taq-xtd-loc]=0`, `.taq-album-wm=0`, `.taq-album-xu-ly=0`, `#taqWmModal=0`, dòng `📐 Tỷ lệ đẹp` = 1, lưới **32** ảnh thật mỗi ảnh chỉ còn ✕, **0 pageerror**.
- **Ảnh kiểm chứng:** `tai-lieu/kiem-chung-go-wm/xuong-xtd-khong-con-wm-{390x844,1280x800}.png` (khung 📜 chỉ còn ghi chú + dòng tỷ lệ + nút úp + lưới tranh có ✕).
- **Giữ nguyên:** 6 đường dẫn bảo vệ, `KLO_TEST_WALLET = true`, `birefnet-general` (`tach_nen_taq.py`), `meta` zoom (`taq_anh_meta.py`), 36 PNG album, `GainNode` (`d205c8c`), `0da9863` (A→A), `#taqCfmBox`, Xuân Thu Đồ + Lưu Ảnh Thạch cuộn dọc (`d179471`), `.taq-ty-le`, 4 link Shorts, `docs/xuong-am/`, `docs/xuong/`, `docs/so-do/`. Không xoá ảnh nào, không chạy `rembg`, không sửa pixel ảnh.

## 2027-01-01 · Ghi chú tỷ lệ trong Xưởng + **Xuân Thu Đồ & Lưu Ảnh Thạch chuyển sang CUỘN DỌC**
- **Sếp giao:** (1) gắn dòng tỷ lệ khuyên dùng ngay trong khung úp của Xưởng video; (2) đổi cả 2 trình xem (`#taqXtdModal`, `#taqLatModal`) từ **cuộn ngang** sang **cuộn dọc** kiểu TikTok, nút `▲ ▼` gọn cạnh phải.
- **Việc 1 — dòng tỷ lệ (cả `docs/xuong-video/index.html` lẫn `tools/xuong/build_xuong_video.py`, sinh từ generator nên rebuild không mất):**
  - Khung 📜 Xuân Thu Đồ: `📐 Tỷ lệ đẹp: 2:3 (1024×1536) hoặc 3:4 (900×1200 / 1080×1440) · giữ nguyên ảnh gốc` — **ngay trên** nút `📜 Úp nhiều tranh`.
  - Khung 🎬 Lưu Ảnh Thạch: `📐 Tỷ lệ đẹp: 9:16 (720×1280 / 1080×1920) hoặc 2:3 · .mp4 H.264 < 25 MB/clip (nặng hơn dán URL)` — **ngay trên** nút `🎬 Úp nhiều video`.
  - CSS mới `.taq-ty-le` (nền nâu vàng, viền trái 3 px) `display:block` ⇒ chữ chảy 1 dòng, không bị chia cột như `flex`.
- **Việc 2 — Xuân Thu Đồ cuộn dọc:** `.taq-xtd-feed{flex-direction:column; overflow-y:auto; overflow-x:hidden; scroll-snap-type:y mandatory; overscroll-behavior-y:contain}`; `.taq-xtd-slide{flex:0 0 100%; width:100%; height:100%; scroll-snap-align:center; scroll-snap-stop:always}`; nút `▲`/`▼` (`right:10px`, `bottom: safe+104px / safe+56px`) — **không còn `‹ ›` hai bên**, không che mặt nhân vật. JS: `feed.scrollTop`, `scrollTo({top: i*clientHeight, behavior:'smooth'})`, bộ đếm `Math.round(scrollTop / clientHeight)` cập nhật cả khi **lướt tay** (gói trong `requestAnimationFrame`), phím `↑ ↓` (giữ `← →` làm bí danh).
- **Việc 3 — Lưu Ảnh Thạch cuộn dọc:** bỏ `<video>` đơn, dựng `#taqLatFeed` gồm **N khung** `.taq-lat-slide` (mỗi khung 1 `<video controls playsinline preload="metadata" object-fit:contain>`); cuộn sang clip khác ⇒ `taqLatDungClipKhac(i)` **pause mọi clip khác** (không bao giờ chồng tiếng 2 clip); bộ đếm `1/N` theo khung giữa màn hình; nút `▲ ▼` (`bottom: safe+128px / safe+78px`) nằm **trên** thanh điều khiển `<video>`; đóng `×` ⇒ pause + `removeAttribute('src')` + `load()` + `innerHTML=''`, bật lại nhạc nền quán (`GainNode`), về đúng `#taqCfmBox` + đúng Tiểu nhị.
- **Test (chạy thật):** Engine **360/0**; API **777/0** (thêm 3 bài: cuộn dọc Xuân Thu Đồ + nút ▲▼, cuộn dọc Lưu Ảnh Thạch + tự pause, 2 dòng tỷ lệ khớp cả generator lẫn trang dựng sẵn). Playwright 2 cỡ màn **390×844 + 1280×800, 0 pageerror**: Xuân Thu Đồ `1/3→2/3→3/3` bằng nút **và** lướt tay, không tràn ngang, nút ▲▼ cạnh phải không đè nhau, đóng giữ đúng Tiểu nhị; Lưu Ảnh Thạch `1/2↔2/2`, `paused[0]=true` khi sang clip 2, đóng gỡ hết video, 0 LT lần 2; 5 bộ cũ vẫn xanh.
- **Ảnh kiểm chứng:** `tai-lieu/kiem-chung-lat/` → `game-xtd-cuon-doc-{1,3}-*` (khung 1 và 3 của Xuân Thu Đồ), `game-lat-modal-*` (khung clip dọc), `xuong-ty-le-{anh,video}-*` (2 dòng tỷ lệ).
- **Đã push `main` `d179471`** (`[skip tach-nen]`): CI **Kiểm thử 53106617602 success** (Engine **360/0**, API **778/0**), **Pages 53106617674 success**. Kiểm trên trang LIVE: Xuân Thu Đồ `mon_05` = **32 khung**, `y mandatory` + `column`, **tràn ngang 0 px**, `1/32 → 2/32` khi bấm `▼`, nút `▲ ▼`, **0 pageerror** (ảnh `tai-lieu/kiem-chung-lat/live-xtd-cuon-doc-*.png`).
- **Giữ nguyên:** 6 đường dẫn bảo vệ, `KLO_TEST_WALLET = true`, `647439b` (`xgXoaFileGitHub` 404 êm + 20 LT / 0 LT + 10 LT / 0 LT), `50bc805`, `fd72949` (`taqCfmCao`), `0da9863` (A→A), `6cb4cbf` (`XGProg`). Không xoá file nào, **không chạy `rembg`**, không sửa pixel ảnh.

## 2027-01-01 · Vá lỗi xoá 404 "hồi sinh" mục cũ (Xuân Thu Đồ) + thêm **Lưu Ảnh Thạch** (album video riêng từng Tiểu nhị, 20 LT)
- **Sếp báo (video 13:12):** xoá 22 mục `xtd_05_03_01..22.jpeg` → GitHub trả **404 cả 22** → app hiện *"Không thấy repo hoặc token không được cấp quyền"*; vì coi 404 là lỗi nên **không gỡ khỏi `taq-xuan-thu-do.json`** ⇒ tải lại trang vẫn còn 22 mục. Thanh `XGProg` dòng lỗi dài bóp tên file cột trái thành **1 chữ/dòng** (`x / t / d / _ / 0 / 5…`).
- **Gốc lỗi:** `taqXtdXoaFile()` gọi `GET /contents/<file>` để lấy `sha`; file đã bị xoá (hoặc xoá xong ở máy khác) ⇒ 404 ném ra ngoài ⇒ nhánh `catch` báo lỗi token và **bỏ qua** bước gỡ manifest.
- **Vá (đo được, cả `docs/xuong-video/index.html` lẫn `tools/xuong/build_xuong_video.py`):**
  - Thêm `xgXoaFileGitHub(đường, msg)` dùng chung: `GET`/`DELETE` trả **404 ⇒ `return false`** ("file đã không còn"), **không ném lỗi**; trả `true` khi vừa xoá thật.
  - `taqXtdXoa`, `taqXtdXoaHangLoat`, `taqAlbumXoa`, `taqAlbumXoaHangLoat`, `taqLatXoa(HangLoat)` đều dùng hàm này ⇒ **luôn gỡ tên khỏi manifest**, tổng kết `Đã đồng bộ / gỡ N mục không còn trên GitHub.`; chỉ `daDongBo` (không phải `loi`) nên **không còn dòng đỏ**.
  - Thêm nút **🧹 Dọn mục thiếu** trong khung Xuân Thu Đồ: `taqXtdDonManifest()` liệt kê thư mục thật 1 lần rồi ghi manifest 1 lần; **danh sách không phải mảng thì DỪNG** (thà không dọn còn hơn xoá nhầm).
  - `docs/assets/xuong-gui.js`: `.xg-progress-file` → `flex-wrap:wrap`, `.ten{flex:1 1 9ch;min-width:9ch}`, `.trang{flex:1 1 auto;min-width:0;white-space:normal;overflow-wrap:anywhere;text-align:right}` ⇒ tên file **≥ 9ch**, không bao giờ 1 chữ/dòng. Câu lỗi 404 đổi thành *"GitHub trả 404 — không thấy tệp/đường dẫn này (tệp có thể đã bị xoá trước đó)…"*.
  - Dọn dữ liệu thật: `taq-xuan-thu-do.json` bỏ **22 entry** trỏ tới `.jpeg` không còn trong `docs/assets/klo/xuan-thu-do/` (giữ nguyên 32+38+18 tranh thật); key `klo_npc_taq_mon_05_03.png` còn `[]`.
- **Phát hiện thêm khi đồng bộ `main`:** sếp đã úp **24 tranh** `xtd_05_03_24..47.png` lên GitHub nhưng **không vào manifest** (key `klo_npc_taq_mon_05_03.png` còn `[]`) ⇒ tranh có trên đĩa mà game không thấy. Đã thêm lại **24 tên** vào `taq-xuan-thu-do.json` (nay `mon_05_03` = 24, tổng 112 tranh; manifest ↔ đĩa khớp 100 %).
- **Lưu Ảnh Thạch (mới):** `docs/assets/klo/taq-luu-anh-thach.json` (`{}` khi chưa có clip) + thư mục `docs/assets/klo/luu-anh-thach/`; **chỉ 4 món đặc biệt**.
  - Game (`docs/game/play.html`): nút `🎬 Xem Lưu Ảnh Thạch (-20 LT)` dưới nút Xuân Thu Đồ; `0` clip → disabled `(chưa có)`; đã mở (`st.taq_lat_mo` + `luuPhien()`) → `(Đã mở · 0 LT)`; thiếu tiền → báo `Không đủ linh thạch để mở Lưu Ảnh Thạch: cần 20 LT, đang có N LT.`; modal `#taqLatModal` (`z-index 9999`) `<video controls playsinline preload="metadata">` + `‹ ›` + đếm `1 / N` + `×` (dừng & gỡ `src` khi chuyển/đóng, quay lại đúng `#taqCfmBox` và đúng Tiểu nhị); mở video thì `kloAmNenFadeOut(600)`, đóng thì `taqAmNenFadeInNeuRanh()` (nhường cả `#taqVidModal` lẫn `#taqLatModal`); lời mời riêng cho từng món (`TAQ_LAT_MOI`).
  - Xưởng: nút **🎬 N** trên từng ảnh Tiểu nhị của 4 món đặc biệt (xếp **trên** nút 📜 N để không đè nhau trên thumbnail 44 px), khung `data-taq-lat` riêng từng cô: úp nhiều video (`.mp4/.webm/.mov`, tên `lat_<base>_<NN>.<ext>`, gửi **nguyên byte**, cảnh báo `> 25 MB`, chặn `> 100 MB`), ô dán **URL trực tiếp**, lưới clip + tick + `✕` + xoá hàng loạt (manifest ghi **1 lần**), cảnh báo `confirm()` khi xoá Tiểu nhị đang có album (không tự xoá clip).
- **Test:** Engine **360/0**; API **773 đạt / 0 hỏng** (thêm 8 bài: schema `taq-luu-anh-thach.json`, 20 LT/0 LT, nhạc nền, Xưởng có 🎬/URL/100 MB, JS Xưởng khớp generator, 404 → gỡ manifest, CSS XGProg, manifest Xuân Thu Đồ sạch). Playwright mới `tools/kiem_taq_lat_playwright.py` **2 cỡ màn** xanh: 4 món thường không có nút · 20 LT lần đầu · 0 LT lần 2 · 0 clip không trừ · thiếu tiền chặn · Xưởng úp 2 video → `lat_05_03.mp4` + `lat_05_04.webm` · dán URL · xoá hàng loạt có 1 clip 404 → gỡ manifest, **0 dòng đỏ** · XGProg tên file rộng **≥ 55 px**, không bóp dọc · 0 pageerror. Test cũ vẫn xanh: `kiem_taq_goimon`, `kiem_taq_xtd`, `kiem_taq_giao_dien`, `kiem_xuong_tien_trinh`, `kiem_xuong_xu_ly_anh`.
- **Ảnh kiểm chứng:** `tai-lieu/kiem-chung-lat/` (10 ảnh, 2 cỡ màn) — `game-hop-xac-nhan-*`, `game-lat-modal-*`, `game-lat-clip2-*`, `xuong-lat-khung-*`, `xuong-lat-xoa-404-*`.
- **Đã push `main` `647439b`** (`[skip tach-nen]`): CI **Kiểm thử 53103467897 success** (Engine **360/0**, API **774/0**), **Pages 53103467924 success**. Kiểm trên trang LIVE (Playwright 2 cỡ màn): nút `🎬 Lưu Ảnh Thạch (chưa có)` hiện đúng trong hộp xác nhận (`338×35` @390, `392×35` @1280), `taqXtdCua('klo_npc_taq_mon_05_03.png')` = **24 tranh**, **0 pageerror** — ảnh `tai-lieu/kiem-chung-lat/live-hop-xac-nhan-*.png`.
- **Giữ nguyên:** 6 đường dẫn bảo vệ, `KLO_TEST_WALLET = true`, `0da9863`, `50bc805`, `fd72949`, `e10461a`, `6cb4cbf`; không xoá file nào, không chạy `rembg`, không sửa pixel ảnh.

## 2026-12-29 · Thanh Âm quán: chốt lại 3 điểm giao diện (loa/mắt trên-phải, ảnh Tiểu nhị đều nhau, ảnh xác nhận cao lớn) + chặn cắt ngang cô bè
- **Sếp gửi lại 3 điểm** (nút 🔊/👁 đè đùi Tiểu nhị · 3 ảnh cạnh menu lệch cỡ · ảnh xác nhận nhỏ). Bản `6077eab` đã làm 3 việc đó; lần này **đo lại từng điểm** rồi vá nốt chỗ còn hở.
- **Đo lại (Playwright Chromium, 390×844 + 1280×800):**
  - Nút 🔊/👁 `(304,106)–(380,140)` @390 · `(794,106)–(870,140)` @1280, `34×34`, `opacity 0,85`; **không giao** với `.taq-menu-panel`, `#kloKhuNav`, `#taqNpcImg` (kiểm bằng hàm giao 2 hình chữ nhật).
  - 3 ảnh `tra_sen` cạnh menu: `01_09` **311,1 px** · `01_11` **295,2 px** · `01_12` **322,9 px** @390 (lệch **1,09 lần**); `372,2 · 353,2 · 386,2 px` @1280.
  - Màn xác nhận `01_12`: ảnh **471,9×629,3 px** → nay **642 px (76 % màn)**, đỉnh đầu y≈136 (không cắt), đáy chìm sau `#taqCfmBox` (y=721,1).
  - Fallback `Phở Gà Đêm Sương · chưa có ảnh riêng`: chữ còn cách mép hộp **> 8 px**, không tràn ngang.
- **Vá nốt (mới):** `docs/game/play.html` thêm `taqCfmCao(src)` + biến `--taq-cfm-cao`. Khung xác nhận vẫn `height: min(100%, var(--taq-cfm-cao))` nhưng trần tính theo **bề ngang nhân vật** (`w_ratio`) và `zoom`: `min(innerHeight − 144, 620, 96vw / (0,75 × zoom × w_ratio))`. Trước đây cô **bè nhất** (`04_04`, w_ratio 0,92) bị **cắt ngang ~78 px** vì khung 508 px rộng hơn màn 390 px; nay nhân vật rộng **≤ 368 px ≤ 374 px (96vw)**. Thêm listener `resize` để xoay máy tính lại.
- **Quét toàn bộ 73 ảnh có `meta`** ở màn xác nhận (2 cỡ màn): **0 lỗi** — cao **533–837 px**, nhân vật rộng **280–368 px**, không cắt đầu, đáy chìm sau hộp, **0 pageerror**.
- `tools/xuong/taq_anh_meta.py`: chạy lại **chỉ đọc alpha bbox** (ngưỡng `> 24`), **không rembg, không sửa pixel** — `meta` tính lại từ **73 PNG đang có** (`zoom 0,86–1,35`, `originY ∈ {0,1}`); 8 mảng album giữ nguyên 100 %. Bot vừa xoá 1 ảnh nên trung vị `w_ratio` nhích ⇒ `zoom` lệch **≤ 0,001** so bản cũ (không đổi hình thức hiển thị).
- **Test mới** `tools/kiem_taq_giao_dien_playwright.py` (2 cỡ màn, chạy thật trong game): chốt nút `34×34` + `opacity 0,85` + không giao menu/tab/ảnh · 3 ảnh menu lệch **≤ 12 %** · ảnh xác nhận **≥ 50 % màn**, đầu không cắt, nhân vật **≤ 96vw** · fallback trọn chữ · loa `🔊→🔇→🔊` · ẩn UI ẩn menu + thanh thoại nhưng **giữ nút mắt** để hiện lại · 0 pageerror. Ảnh kiểm chứng: `tai-lieu/kiem-chung-taq/` (20 ảnh).
- **Test cũ vẫn xanh:** `tools/kiem_taq_goimon_playwright.py` (2 cỡ, gồm zoom 1,35 + mask feather + fallback) và `tools/kiem_taq_xtd_playwright.py` (2 cỡ).
- **Giữ nguyên:** 6 đường dẫn bảo vệ, `KLO_TEST_WALLET = true`, `0da9863` (Tiểu nhị đúng món), `taqMonDangChon` (`ee23eeb`), `.taq-npc-feather-x/y`, `GainNode` fade nhạc (`d205c8c`), `XGProg` 2 thanh `%` (`4b63304`, `6cb4cbf`), xoá hàng loạt (`84d06be`). Không xoá file nào, không chạy `rembg`.
- **Kiểm trên trang LIVE** (ảnh lưu cùng đợt) (`https://huuducbkb.github.io/game-hong-duc-lam/game/play.html`, Playwright Chromium, 2 cỡ màn): nút 🔊 `(304,106)` 34×34, ảnh Tiểu nhị cạnh menu nằm phải menu (`x=180` vs mép menu `217`), ảnh xác nhận **576 px** cao, **0 pageerror** — ảnh `tai-lieu/kiem-chung-taq/live-{menu,xac-nhan}-{390x844,1280x800}.png`.
- **Đã push `main` `fd72949`** (`[skip tach-nen]`, tách nền **không chạy**): CI **Kiểm thử 52998522296 success** (Engine **360/0**, API **763/0**), **Pages 52998522339 success**; trang live đã có `taqCfmCao` + `--taq-cfm-cao`. Ảnh kiểm chứng: `tai-lieu/kiem-chung-taq/` (20 ảnh).

## 2026-12-29 · Xưởng video 🧽: "bấm Xoá vùng mà ảnh không đổi" — hiện NGAY bản vừa sửa + sha xác nhận + lưới an toàn
- **Nguyên nhân (đo được):** sau khi ghi GitHub, hộp 🧽 nạp lại ảnh từ **GitHub Pages** (`?v=Date.now()` chỉ phá cache trình duyệt). Pages phải dựng lại trang **~1 phút** → ảnh vẫn là bản CŨ dù file trên GitHub đã mới ⇒ "tiến trình chạy 100 % mà ảnh không đổi". Thông báo cũ `ảnh trên đã nạp lại` là **sai sự thật**.
- **Nguyên nhân 2 (ảnh sếp gửi):** ô chữ ghi `lovecutes.com` nhưng chữ trong ảnh là `https://t.me/vamanimeXXX`; `taqXlXoaChuTheoMau()` khi **không khớp mẫu** lại rơi xuống nhánh ngưỡng Otsu → vá loang thành **ô vuông** trên nền sáng (đúng vệt còn lại trong `xtd_05_03_11.jpeg`).
- `tools/xuong/build_xuong_video.py` → dựng lại `docs/xuong-video/index.html`:
  - **Hiện ngay bản vừa sửa** từ bộ nhớ máy: `URL.createObjectURL(blob)` gán vào `[data-taq-wm-anh]` **trước** khi đẩy GitHub; nhãn xanh `.taq-wm-badge` `👁 bản vừa sửa — xem ngay tại đây`; thẻ trong album cũng đổi sang bản mới (`img[src*=tên ảnh]`).
  - **Đọc lại `sha`** sau khi ghi (`GET /contents/...`) → báo `GitHub đã ghi xong (sha abc1234)`; câu cuối nói rõ `Pages cần ~1 phút mới phục vụ bản mới, đừng tưởng là chưa xoá`.
  - **Bỏ nhánh Otsu khi đã gõ chữ:** gõ chữ mà không khớp ⇒ trả `0`, **không vá bừa**; không gõ chữ ⇒ tách chữ theo vùng như cũ. Ngưỡng khớp trong khung `TAQ_WM_DIEM_TRONG_HOP` 0,18 → **0,55**.
  - **Lưới an toàn:** chụp khung trước khi xoá; nếu **> 45 % điểm ảnh** đổi thì `putImageData` trả lại nguyên trạng và báo "khung này không giống chữ".
  - `taqXlXoaChu()` **chỉ xoá TRONG khung khoanh** (trước đây ăn cả phần nới 35 % để ước lượng nền → phá khung cửa).
  - `taqXlXoaChuTheoMau()` thêm **quét sạch dải chữ**: nội suy mỗi cột giữa hàng sát trên và sát dưới dải, **chỉ ở các cột có nét chữ** → hết quầng mờ, cành cây/mặt trăng không bị kéo thành vệt.
- Trả `docs/assets/klo/xuan-thu-do/xtd_05_03_11.jpeg` về **bản gốc** (`git show 9dcca1d:`) vì bản đang có là kết quả xoá dở (còn vệt ô vuông).
- **Đã push `main` `1a2b71a`** — CI **Kiểm thử 52791769815 success**, **Pages 52791769804 success** (`[skip tach-nen]`, không chạy tách nền). Ảnh trước/sau: `tai-lieu/kiem-chung-wm/xoa-chu-truoc-sau.png`.
- Test mới `tools/kiem_wm_phan_hoi_playwright.py` (mock GitHub API, 390×844 + 1280×800): ảnh lớn **`src` là `blob:`** ngay sau khi bấm, nhãn hiện, thông báo có `VỪA SỬA` + `sha`, **đúng 1 lần PUT**, **đổi 23,54 %** điểm ảnh trong khung, **ngoài khung lệch 0,29/255** (chỉ do JPEG xuất lại), **0 pageerror**. Ảnh kiểm chứng `tai-lieu/kiem-chung-wm/phan-hoi-xoa-vung-{390x844,1280x800}.png`.


## 2026-12-30 · Xưởng video 🧽: gõ CHỮ watermark để dò + xoá theo mẫu, vá chép hạt (không nhoè), chuyển ảnh ‹ ›, tiến trình %
- `tools/xuong/build_xuong_video.py` → dựng lại `docs/xuong-video/index.html`: thêm ô `[data-taq-wm-chu]` (nhớ `localStorage['taq_wm_chu']`), nút `🎯 Dò theo chữ`, `‹ ảnh trước` / `ảnh sau ›` + đếm `1 / N` (`[data-taq-wm-dem]`), thanh `%` (`[data-taq-wm-prog]` + `[data-taq-wm-pc]` + `[data-taq-wm-prog-nhan]`).
- **Dò chữ không cần OCR:** `taqXlMauChu()` vẽ chữ người dùng gõ bằng 5 font × 5 cỡ, `taqXlTimChuMau()` lấy biên Sobel rồi trượt trong 5 dải (4 góc + dải đáy); chấm lại 10 ứng viên đầu bằng `tiLe` = "nét chữ lệch nền cục bộ / phần không phải chữ" → **loại sạch khoanh nhầm** (nếp vải, vân tóc, lá): 6 ảnh sạch → **0 khung sai** (trước lọc: `xtd_05_32` sạch bị 0,87 điểm).
- **Xoá theo mẫu, chống nhoè:** `taqXlXoaChuTheoMau()` — mặt nạ = **đúng nét chữ của mẫu đã khớp** (nới 1 px) nên chữ bán trong suốt vẫn bị phủ; vá 3 tầng: `taqXlVaLap()` **nội suy hai phía theo trục ngắn** → `taqXlVaMau()` **vá mẫu thật 3×3 (cửa sổ ±8, nguồn chỉ điểm sạch)** → `taqXlThemHat()` **chép hạt + nhiễu cùng biên độ RMS** của vùng sạch; thêm **tinh chỉnh 3 vòng** chỉ dọn sát mép (≤3 px), tổng mặt nạ ≤ 60 %.
- **Đo trên ảnh thật** (dán `lovecutes.com` trắng 55 %, so với bản sạch): lệch `6,9→7,5` · `26,5→7,8` · `7,9→8,6` · `19,2→12,2`; độ nét vùng vá / bản gốc **0,72 · 1,16 · 0,72 · 0,97** (nhoè kiểu cũ còn 0,05–0,1) → chữ mất mà vải/tóc vẫn có hạt.
- **Đo trên app** (Playwright 390×844 + 1280×800, mock GitHub API, ảnh `xtd_05_07.webp` dán chữ bằng PIL — **không sửa file nào trong repo**): 🎯 khoanh đúng chữ, `Xoá vùng` → **100 %** + `✅ Đã xoá + đã đẩy lên game`; `‹ ›` đổi ảnh `1/N → 2/N` và giữ chữ đã gõ; **0 pageerror**.
- Test: Engine **360/0**; API **763/0**; Playwright `tools/kiem_xuong_xu_ly_anh_playwright.py` xanh 2 cỡ (thêm 3 chốt: dò đúng chỗ + `lechSau < 0,5·lechTruoc` + `netSau > 0,5·netGoc`; `‹ ›` + nhớ chữ; tiến trình 100 %).
- **Kiểm chứng lại Thanh Âm quán (3 điểm sếp gửi lại):** nút 🔊/👁 `(304,106)–(380,140)` @390 · `(794,106)–(870,140)` @1280, **không giao** ảnh Tiểu nhị (`184,477 211×281`); 3 ảnh `tra_sen` cạnh menu cao **279,6 · 279,6 · 295,8 px** @390 (lệch 1,06) và **371,1 · 334,5 · 358,4** @1280 (lệch 1,11); màn xác nhận ảnh **480,6×640,8** @390, đỉnh đầu y=153,9 (**không cắt đầu**), hộp xác nhận y=678,1; fallback `Phở Gà Đêm Sương · chưa có ảnh riêng` hiện **trọn chữ** (đáy 620,0 < mép hộp 678,1); 0 pageerror.
- Ảnh kiểm chứng mới: `tai-lieu/kiem-chung-wm/chu-{do,sau-xoa}-{390x844,1280x800}.png`, `chu-truoc-sau-cat-390x844.png`; `tai-lieu/kiem-chung-klo/taq3-{nut-va-tieunhi,ba-anh-canh-menu,xac-nhan,fallback-chu}-{390x844,1280x800}.png`.


## 2026-12-30 · Xưởng video: xoá watermark dải đáy + làm nét ảnh Khoái Lạc Oa (giữ HD)
- `tools/xuong/build_xuong_video.py` → dựng lại `docs/xuong-video/index.html` (2 bản khớp): khung `📜 Xuân Thu Đồ` có thêm hàng `.taq-xtd-loc`: ô `🧽 Xoá watermark` (mặc định bật), ô `✨ Làm nét` (mặc định bật), ô số `dải đáy … %` (mặc định **7**), lưu vào `localStorage['taq_xu_ly_anh']` nên mở lại vẫn nhớ.
- Xử lý chạy **trong trình duyệt** trước khi đẩy GitHub: `taqXlXuLyAnh()` giải mã ảnh → canvas đúng cỡ gốc (chỉ phóng **1,5×** khi cạnh dài < 1200 px, **không bao giờ thu nhỏ** ảnh HD) → `taqXlXoaWatermark()` vá dải đáy bằng cách **lật gương** dải ngay trên rồi làm mờ lan qua mép (downsample 6×) → `taqXlLamNet()` unsharp 3×3 (hệ số 0,62, bỏ qua điểm alpha < 8) → PNG giữ alpha.
- `taqXtdUp()` xử lý từng tệp trước khi `kloPutGitHub`, nên tên lưu luôn là `xtd_<base>_<NN>.png` (ảnh JPEG/WebP up vào cũng ra PNG sạch). Thêm nút `✨` (góc dưới-trái mỗi tranh, `.taq-album-xu-ly`) → `taqXtdXuLyLai()` tải tranh cũ, xử lý, **ghi đè đúng đường dẫn**, **không** ghi manifest.
- Ảnh úp vào album Khoái Lạc Oa (đường tick PNG đã tách nền, `taqAlbumUp`) cũng được làm nét sau khi chuẩn hoá 3:4 (`taqXlLamNetBlob`, hệ số 0,55) — **không đổi kích thước, không đổi alpha, không đổi meta**.
- File mới `tools/xuong/lam_net_anh_klo.py` (+ sổ `docs/assets/klo/lam-net-anh-klo.json`): unsharp mask bán kính 1,2 · 90% · ngưỡng 3, ghi đè tại chỗ, **giữ 900×1200 + alpha**, chạy lại thì bỏ qua ảnh đã nét, có `--thu` và `--check`.
- **Đo thật** (Playwright Chromium 390×844 + 1280×800, mock GitHub API, ảnh mẫu 1200×1600 có dải đỏ 7% đáy):
  - Ảnh up vào Xuân Thu Đồ ra `xtd_05_02.png`, vẫn **1200×1600**, hàng đáy **không còn điểm đỏ** nào (quét mỗi 97 px), ruột ảnh vẫn có màu (không bị xoá trắng).
  - Tắt ô `🧽` → hàng đáy **vẫn đỏ** (công tắc có tác dụng thật).
  - Ảnh nhỏ 400×520 → **600×780** (phóng 1,5×).
  - Nút `✨` → `PUT …/xuan-thu-do/xtd_05_01.png`, **không** PUT manifest (đếm trước/sau bằng nhau).
  - **0 pageerror** ở cả 2 cỡ.
  - `tools/kiem_taq_xtd_playwright.py` cũ: ảnh thử đổi sang PNG thật (trước đây là bytes JPEG rác, qua xử lý sẽ hỏng), kỳ vọng tên `xtd_05_03.png` / `xtd_05_04.png`, thêm `XGProg.dong()` trước khi bấm lưới; 2 cỡ xanh.
  - Làm nét 73 PNG Khoái Lạc Oa: `47,0 MB → 51,1 MB` (+8,6%); chạy lại bỏ qua **73/73**; `--check` **0 hỏng**; kích thước và alpha giữ nguyên (`900×1200 RGBA`).
- **Ảnh kiểm chứng:** `tai-lieu/kiem-chung-klo/xuong-xu-ly-anh-{390,1280}.jpg` (hàng tuỳ chọn trong khung úp), `xuong-xu-ly-anh-xong-390.jpg`, `xuong-xoa-watermark-truoc.jpg` / `xuong-xoa-watermark-sau.jpg` / `xuong-xoa-watermark-sau-dai-day.jpg` (dải đỏ đáy trước–sau), `klo-lam-net-truoc.jpg` / `klo-lam-net-sau.jpg` (crop mặt `klo_npc_taq_mon_01.png`, bản trước lấy từ `git show HEAD:…`).
- **Test:** Engine **360/0**; API **763/0**; Playwright mới `tools/kiem_xuong_xu_ly_anh_playwright.py` + `kiem_taq_xtd_playwright.py` xanh 2 cỡ, 0 pageerror.
- **Gộp với bot:** nhánh `main` trên GitHub đã đi trước 144 commit (bot tách nền + tranh Xuân Thu Đồ). Đã rebase lên `origin/main`: 3 ảnh bot đã xoá (`01_06`, `03_12`, `03_14`) thì **giữ việc xoá**, không hồi sinh; 2 ảnh mới về sau (`05_02`, `08`) cũng đã làm nét; sổ `lam-net-anh-klo.json` tự bỏ mục của ảnh đã xoá nên `--check` **0 hỏng** (73 ảnh).
- **Lưu ý:** việc này **đổi pixel 73 PNG** trong `docs/assets/klo/` (sếp đã đồng ý "cứ làm theo mặc định"); bản gốc lấy lại được bằng `git show <hash-trước>:docs/assets/klo/<tên>.png`. Ảnh úp về sau là **ảnh HD** nên pipeline không thu nhỏ, chỉ làm nét + xoá dải watermark.
- **Đã push** `main` `31a43d6` (`[skip tach-nen]`) — CI `52715172611` success, Pages `52715172659` success; live `xuong-video/index.html` 200 (có `taqXlXuLyAnh`) + `assets/klo/lam-net-anh-klo.json` 200.
- **Giữ nguyên:** không xoá file nào, không chạy rembg; 6 đường dẫn bảo vệ, `KLO_TEST_WALLET = true`, `0da9863`, `taqMonDangChon` (`ee23eeb`), feather x/y, `GainNode` (`d205c8c`), `XGProg` 2 thanh % (`4b63304`, `6cb4cbf`), xoá hàng loạt (`84d06be`), `taqChuanHoaPng`/`TAQ_KHUNG` (`da45e1d`).


## 2026-12-29 · Xuân Thu Đồ — album tranh gốc riêng từng Tiểu nhị cho 4 món đặc biệt
- `docs/game/play.html`: thêm nút `📜 Xem Xuân Thu Đồ` trong hộp xác nhận Gọi món, **chỉ hiện khi `mon.dacBiet`** (Gỏi Ngó Sen · Phở Gà · Rượu Bầu Đá · Nem Công). Giá **10 LT mở 1 lần**, mở lại **0 LT**; trạng thái mở lưu trong phiên (`st.taq_xtd_mo` + `luuPhien()`), không mất khi tải lại. Album trống → nút khoá `📜 Xuân Thu Đồ (chưa có)`, không trừ tiền. Thiếu tiền → báo `Không đủ linh thạch để mở Xuân Thu Đồ: cần 10 LT…`, không mở gallery. Gallery toàn màn hình `#taqXtdModal` (lướt ngang `scroll-snap-type: x mandatory`, nút `‹ ›`, đếm `1 / N`, `Đóng ✕`); đóng gallery quay lại **đúng** hộp xác nhận và đúng tiểu nhị.
- `docs/xuong-video/index.html` + `tools/xuong/build_xuong_video.py` (2 bản JS giống hệt từng ký tự, có test so khớp): mỗi ảnh tiểu nhị của 4 món đặc biệt có nút `📜 N` → mở khung quản lý **theo đúng tiểu nhị đó**; úp nhiều tranh một lượt, tên `xtd_<base>_<NN>.<ext>`, lưu thẳng `docs/assets/klo/xuan-thu-do/` (**không** qua rembg, giữ nguyên pixel gốc), manifest `docs/assets/klo/taq-xuan-thu-do.json` (key = tên file tiểu nhị) lưu **1 lần** ở cuối, message có `[skip tach-nen]`; `XGProg` báo `x/y tệp`; tick chọn + `🗑 Xoá` hàng loạt xoá đúng tranh đã chọn; xoá PNG tiểu nhị đang có album thì `confirm()` **cảnh báo** và **không** xoá tranh.
- File mới: `docs/assets/klo/taq-xuan-thu-do.json` (`{}`), `docs/assets/klo/xuan-thu-do/.gitkeep` (giữ thư mục trên git/Pages), `tools/kiem_taq_xtd_playwright.py`.
- **Sửa lỗi phát hiện khi chụp ảnh:** `.taq-cfm-xtd` đặt `display:flex` nên **đè** thuộc tính `hidden` — nút Xuân Thu Đồ vẫn hiện (mờ) ở 4 món thường dù `el.hidden = true`. Thêm `.taq-cfm-xtd[hidden]{display:none}`; bài thử nay kiểm **cả `is_visible()`**, không chỉ `hidden` (đo lại: món thường `is_visible = False`, món đặc biệt `True`).
- **Đo thật** (Playwright Chromium, 390×844 và 1280×800, mock GitHub API + manifest):
  - Game: 4/4 món thường **không** hiện nút; món đặc biệt có 3 tranh → ví `10000 → 9990` (đúng **10 LT**), mở lại lần 2 vẫn `9990` và nút đổi `📜 Xem Xuân Thu Đồ (Đã mở · 0 LT)`; album trống → nút `disabled`, ví không đổi; ví 5 LT → không trừ, không mở gallery, hiện đúng câu báo thiếu tiền; gallery `1/3 → 2/3 → 1/3`, đóng ra hộp xác nhận với **cùng `src`** tiểu nhị; **0 pageerror**.
  - Xưởng: đúng **4** khung `data-taq-xtd` (goi_ngo_sen · pho_ga · ruou_bau_da · nem_cong), **0** ở `tra_sen`; úp 2 tranh → `PUT .../xuan-thu-do/xtd_05_03.jpg` + `xtd_05_04.jpg`, manifest `PUT` **1 lần** có `[skip tach-nen]`, `XGProg` “Đã hoàn tất 2/2 tệp!”; tick 2 + xoá hàng loạt → **2 DELETE** + manifest 1 lần + `✅ Đã xoá xong 2/2 tranh Xuân Thu Đồ!`; xoá tiểu nhị có album → confirm cảnh báo, **không** DELETE tranh nào; **0 pageerror**.
  - Ảnh kiểm chứng: `tai-lieu/kiem-chung-klo/xuan-thu-do-*.jpg` (8 ảnh: hộp xác nhận + gallery + Xưởng danh sách + Xưởng khung úp, mỗi cỡ 390/1280) và `taq-menu-goc-tren-phai-*.jpg`, `taq-xac-nhan-mon-thuong-*.jpg`, `taq-xac-nhan-mon-dac-biet-*.jpg` (đo lại 3 điểm giao diện cũ: nút 🔊/👁 ở `(304,106)-(380,140)` @390 và `(794,106)-(870,140)` @1280, ảnh tiểu nhị cạnh menu cao 311/381 px, **0 giao nhau**; 3 ảnh `tra_sen` đều `233×311` @390 và `286×381` @1280; ảnh xác nhận `490×654` @390 = **77%** chiều cao màn hình, đỉnh đầu y≈90, đáy chìm 23 px sau hộp).
- **Test:** Engine **360/0**; API **763/0** (thêm 4 mục kiểm Xuân Thu Đồ); Playwright `kiem_taq_xtd_playwright.py` 2 cỡ xanh; Playwright Gọi món xanh.
- **Đã push** `main` (`[skip tach-nen]`): code `045ae8d`, báo cáo `1f4f6c3`, vá nút `e216fdd` — CI `52548024915` + `52550332183` success, Pages `52548024973` + `52550332322` success, Tách nền không chạy; live `game/play.html` (có `.taq-cfm-xtd[hidden]`) + `xuong-video/index.html` + `assets/klo/taq-xuan-thu-do.json` đều 200.
- **Giữ nguyên:** không xoá file nào, không chạy rembg, không sửa pixel PNG nào; 6 đường dẫn bảo vệ, `KLO_TEST_WALLET = true`, `0da9863`, `taqMonDangChon` (`ee23eeb`), feather x/y, `GainNode` (`d205c8c`), `XGProg` 2 thanh % (`4b63304`, `6cb4cbf`), xoá hàng loạt (`84d06be`).

## 2026-12-29 · Xưởng video: tự căn khung 3:4 + meta zoom cho mọi ảnh úp về sau
- `tools/xuong/taq_anh_meta.py`: thêm `hop_alpha()`, `chuan_bo_cuc()`, `do_bo_cuc()` — cắt theo alpha bbox `>24`, scale vừa khung, dán vào canvas `900×1200` trong suốt: nhân vật cao `1 − 5% − 1.5%`, **đỉnh đầu cách mép trên đúng 5%** (cùng tầm mắt), bề ngang bị chặn thì neo đáy 1.5% (chân bám mép dưới). `tinh_meta()` ghi thêm `w_ratio` để Xưởng tính zoom bằng đúng công thức.
- `tools/xuong/tach_nen_taq.py`: `can_ti_le_3_4()` giờ gọi `TAQ_META.chuan_bo_cuc()` (một nguồn duy nhất, hết lệch giữa bot và Xưởng), vẫn feather `GaussianBlur(0.8)` + dọn alpha rác; log mỗi ảnh `nhân vật …% cao · lề trên …%`; cuối vẫn `TAQ_META.ghi_meta(out_dir)` nên `taq-mon-anh.json` có `meta` mới, key ảnh khác giữ nguyên. Workflow `tach-nen-taq.yml` vốn đã commit kèm manifest — không phải sửa.
- `docs/xuong-video/index.html` + `tools/xuong/build_xuong_video.py` (giữ 2 bản khớp nhau): thêm `TAQ_KHUNG`, `taqAnhBBox()`, `taqWChuan()`, `taqMetaTuWR()`, `taqChuanHoaPng()` — đọc alpha trên `<canvas>` trước khi gửi; **lệch khung quá 1% tỉ lệ / 2% chiều cao / 2% lề trên** thì vẽ lại `900×1200` (alpha giữ 100%, `toBlob('image/png')` không mất alpha), rồi ghi `TAQ_ANH.meta[tenFile] = {zoom, originY, w_ratio}` và `taqAlbumLuu()`. Áp cho **cả** úp slot lẻ (`kloUpMot`) lẫn úp album (`taqAlbumUp`); ảnh đã đúng khung thì gửi nguyên byte (không nén lại).
- **Đo thật:**
  - Python (unit test `game/_test_api.py`, ảnh giả lập): cận 800×1000 chủ thể 600×880 và toàn thân 1400×2000 chủ thể 280×1600 → **cùng cao 0.935, cùng lề trên 0.050**, `w_ratio` 0.850 vs 0.219, 4 góc alpha 0, ruột 255.
  - Bot (`tach_nen_taq.py`, rembg giả lập, inbox `klo_npc_taq_mon_07_99.webp`): ra `900×1200`, **cao 93.7%**, **lề trên 4.9%**, meta `{zoom: 1.0, originY: 0, w_ratio: 0.929}`.
  - Trình duyệt (Playwright Chromium): 2 ảnh giả lập → `900×1200`, cao 0.935, lề trên 0.050, góc alpha 0; ảnh thật `01_05.png` → `lech=false` (gửi nguyên byte), `zoom 0.878` **trùng khít** meta Python; **0 pageerror**.
  - `tools/xuong/kiem_tach_nen_taq.py` thêm 3 khối kiểm (cận/toàn thân, alpha, ảnh quá bè) → xanh.
- **Test:** Engine **360/0**; API **759/0**; Playwright Gọi món 390×844 + 1280×800 và Xưởng tiến trình xanh, 0 pageerror.
- **Đã push** `main` `da45e1d` (`[skip tach-nen]`): CI `52497797626` success, Pages `52497797601` success, Tách nền không chạy.

## 2026-12-29 · Thanh Âm quán: dời loa/mắt, cân ảnh Tiểu nhị, phóng to ảnh xác nhận
- `docs/game/play.html`: 2 nút tròn 🔊/👁 dời lên góc trên-phải **chỉ ở Thanh Âm quán** (`[data-khu="thanh_am_quan"] .klo-congcu{top:calc(env(safe-area-inset-top)+106px);right:10px;bottom:auto}`), thu còn `34×34`, `opacity:.85`; khi ẩn UI (`klo-an-ui`) nút mắt tự về góc dưới-phải như cũ; khu khác (Đồ phường/Di Hồng Viện) giữ nguyên vị trí cũ.
- `.taq-npc-wrap`: khung cao thống nhất `height:min(50vh,430px)` + `display:flex; align-items:flex-end; justify-content:flex-end`; ảnh `width:auto; height:auto; max-width:100%; max-height:100%; object-fit:contain; object-position:bottom center`. Giữ 2 lớp feather `taq-npc-feather-x/y`, đáy vẫn chìm sau thanh thoại (`bottom:calc(var(--klo-thoai-cao,148px) + env(safe-area-inset-bottom) - 24px)`).
- `.taq-npc-stage-cfm`: `top:+44px`, `bottom:+100px` (ảnh chìm ~13 px sau mép trên `#taqCfmBox`), `overflow:hidden`; wrapper cao `min(100%,168vw)` (chặn tràn ngang), `aspect-ratio:3/4`; `#taqNpcImgCfm` phủ kín khung `width/height:100%` + `object-fit:contain`; feather trái/phải 7%, trên 4.5% cho khung lớn; fallback đổi sang `position:absolute; left:50%; bottom:124px` để không bị khung ảnh đẩy lệch.
- `tools/xuong/taq_anh_meta.py`: quét alpha bbox `>24` toàn bộ 78 PNG, tính `h_ratio`, `w_ratio`; `zoom = (trung vị w_ratio / w_ratio) ** 0.7` kẹp `[0.86,1.35]` (cân cả bề ngang lẫn chiều cao), `originY=0` khi phóng (neo đỉnh, không cắt đầu), `=1` khi thu (neo đáy, chân vẫn chìm); chỉ ghi `meta`, **không chạy rembg**, không sửa/xoá PNG.
- `taqApZoom(img, src)`: áp `zoom` + `originY` cho **cả** ảnh cạnh menu lẫn ảnh xác nhận, kể cả zoom < 1.
- `tools/kiem_taq_goimon_playwright.py`: đếm album Xưởng đọc từ `taq-mon-anh.json` thay vì số cứng 15/19/16/50 (người dùng đã thêm/xoá ảnh), để bài thử không đỏ oan.
- **Đo thật** (Playwright Chromium 390×844 + 1280×800, 78 ảnh):
  - Nút: `(304,106)–(380,140)` @390, `(794,106)–(870,140)` @1280, 34×34. **Không ảnh nào giao nút**: mép trên ảnh thấp nhất 413,7 px @390 / 370,5 px @1280 (nút đáy 140) → cách 273,7 / 230,5 px.
  - Ảnh cạnh menu (3 ảnh `tra_sen` 01_05 / 01_11 / 01_17): cao 252,2 / 272,9 / 293,3 px @390 (lệch 1,16 lần; trước đây cả 3 đều 287 px nhưng bề ngang 104–215 px, lệch 2,06 lần); bề ngang nay 135,2–193,3 px @390 / 163,3–234,8 px @1280.
  - Màn xác nhận: ảnh 01.png cao 581 px (bản cũ 411 px, **+41%**), đầu ở y≈109 (bản cũ 386), đáy chìm sau hộp; 78/78 ảnh **không cắt đầu**, **không tràn ngang**, đáy đều chìm sau `#taqCfmBox`; cao nhỏ nhất 517,4 px.
  - Fallback món chưa có ảnh: chữ dưới cùng 574,7 px, mép hộp 721,1 px @390 (cách 146 px); @1280 530,7 / 677,1 (cách 146 px).
  - Loa đổi 🔊→🔇→🔊, ẩn/hiện UI OK, Đồ phường nút về đáy `(290,607)`; `scrollWidth = clientWidth`; **0 pageerror**.
- **Test:** Engine **360/360**; API **754/754** (sau khi cập nhật bàn giao); Playwright Gọi món 390×844 + 1280×800 xanh.
- **Trạng thái:** `[GITHUB-MAIN · ĐÃ PUSH 6077eab]` — CI `52494322358` success, Pages `52494322357` success, Tách nền không chạy (`[skip tach-nen]`).

## 2026-12-28 · Chặn bot tách nền hồi sinh ảnh đã xoá
- `docs/xuong-video/index.html` + `tools/xuong/build_xuong_video.py`: thêm `taqXoaInboxCungTen(tenPng, ma, cache)` — lấy base từ `.png`, đọc 1 lần `GET /repos/${XG.REPO}/contents/xuong-inbox/taq-mon?ref=main`, cache khi xoá hàng loạt, xoá mọi file gốc cùng base (`.jpg/.jpeg/.webp/.png`, không phân biệt hoa/thường) bằng `DELETE` có `[skip tach-nen]`; không có file thì bỏ qua.
- Áp cho **xóa lẻ ✕** và **xóa hàng loạt**: xoá PNG trong `docs/assets/klo/` + gốc inbox, cập nhật `TAQ_ANH`/`meta`, lưu manifest **1 lần** ở cuối, `XGProg` báo `x/y tệp`; thông báo `✅ Đã xoá vĩnh viễn N ảnh (cả file game lẫn file gốc inbox) và cập nhật manifest!`.
- `taqAlbumLuu()`/message manifest có `[skip tach-nen]`; sửa luôn generator để bot rebuild không mất bản vá và giữ tick chọn/xoá hàng loạt.
- Dọn đúng 2 ảnh người dùng đã xoá: `01_03.png`, `01_04.png` trong game + `01_03.webp`, `01_04.webp` trong inbox; bỏ 2 key khỏi `taq-mon-anh.json` (còn **15** ảnh `tra_sen`, meta `{}`); không đụng 16 ảnh `banh_dau` hay ảnh khác.
- **Đo:** Engine **360/0**; API **754/0**; Playwright Gọi món **390×844 + 1280×800** pass, xoá lẻ gọi DELETE PNG + inbox `.webp`, xoá hàng loạt gọi DELETE PNG + inbox `.webp/.jpeg/.png`, `XGProg 2/2 tệp`, 0 pageerror; Playwright 3 Xưởng pass.
- **Trạng thái:** `[GITHUB-MAIN · ĐÃ PUSH e10461a]`; CI `52275166662` success, Pages `52275166709` success, Tách nền `52275166717` skipped.


## 2026-12-28 · Nhận gói bàn giao 2026-12-19 (lần 4) + 3 Xưởng có thanh % & theo dõi bot + sửa CI
- Nhận zip `ban-giao-game-hong-duc-lam.zip`: `chuong1` 45/45 đoạn, giống bản repo; **giữ khối `ket`** vì zip thiếu, đã chép đè rồi đồng bộ `docs/game/du-lieu/chuong1.json`; `--check` → “Dữ liệu chương đã đồng bộ”.
- Tài liệu: `GIAO-TIEP` giống hệt; `BAN-DO`/`TRANG`/`HUONG` trong zip cũ hơn bản repo (thiếu ngoại lệ `c3_b03` 2026-12-21 và trỏ `tools/dong_bo_du_lieu.py` cũ) nên giữ bản repo mới hơn. `AGENTS.md` đã có khối 6 quy tắc. Trang test `docs/game/thu-chuong2-7k3m9q.html` đã xoá từ `65c5570`; 6 link bảo vệ còn đủ.
- Rà soát bằng script trong `HUONG-DAN`: Ch.2 **28 đoạn, 0 lỗi**; Ch.3 **46 đoạn, 0 lỗi** (đã có ngoại lệ “ngươi” phiếm chỉ ở `c3_b03`).
- UI Gọi món: nền đỏ bám `taqMonDangChon` (không quay về món #1 sau “Chọn lại” / mở lại menu); 2 lớp feather `taq-npc-feather-x/y` + ambient glow, ảnh không còn mask/composite/drop-shadow; fallback #2 nâng trên hộp xác nhận, không che chữ.
- 3 Xưởng: `XGProg` (thanh %, bộ đếm `x/y tệp`, danh sách file, thời gian, lỗi, thu gọn/thoát), `xhrPut`/`datMain` dùng `upload.onprogress`, theo dõi Actions `tach-nen-taq`/`xuong-anh`/`xuong-am`/`ghep-video` + Pages; nối vào video (single/album/xoá hàng loạt), ảnh (single/nhóm/bìa), âm thanh; cập nhật cả generator `build_xuong.py` + `build_xuong_video.py` để không mất khi bot rebuild.
- CI: nới kiểm `meta` sang **schema** (`zoom > 0`, `originY ∈ {0, 0.5, 1}`) để người dùng xoá ảnh không làm đỏ test; cập nhật test feather/fallback/highlight và thêm `tools/kiem_xuong_tien_trinh_playwright.py`.
- **Đo:** Engine **360/0**; API **752/0**; Playwright Gọi món 390×844 + 1280×800 pass 0 pageerror; Playwright 3 Xưởng 390×844 + 1280×800 pass (XHR 0→50→100, 1 file lỗi, bot + Pages, không tràn ngang); bot `tach-nen-taq` #45 (`52262129908`) xanh, 4 PNG `01_14`–`01_17` đã vào game (`604eb06`).
- **Trạng thái:** `[GITHUB-MAIN · ĐÃ PUSH 4b63304]` — CI/Pages kiểm sau khi push.


## 2026-12-27 · Fade iOS Safari bằng GainNode + giữ 1 Tiểu nhị A
- `play.html`: `kloAmGainNen` tạo `createMediaElementSource` đúng 1 lần/`<audio>` + `GainNode`; fade-out `cancelScheduledValues → setValueAtTime → linearRampToValueAtTime(0)`, pause sau 1550ms có token hủy; fade-in resume/play/ramp 0.30; fallback `.volume`.
- Lưu `taqMenuNpcMon/Src/File`; cùng món giữ nguyên cô A sang xác nhận; đổi món/mở menu mới mới bốc; `Chọn lại` bốc cô khác và cập nhật cả `#taqNpcImgCfm` lẫn menu.
- Không đụng 36 PNG, `meta` zoom, `KLO_TEST_WALLET`, 4 Shorts, `birefnet-general`, file bảo vệ.
- **Đo:** Engine 360/0; API 749/0; Playwright 390×844 + 1280×800 pass 0 pageerror (3 lần), gồm GainNode, hủy timer, A→A, Chọn lại A→B đồng bộ menu + xác nhận.
- **CI** `52109951419` xanh; **Pages** `52109951395` xanh; live có `createMediaElementSource`, `GainNode`, `taqMenuNpcSrc`, `1550`.
- **Trạng thái:** `[GITHUB-MAIN · ĐÃ PUSH d205c8c]`.

## 2026-12-27 · Mask fade 4 cạnh + zoom nửa người Tiểu nhị
- `play.html`: mask fade 4 mép (`-webkit-mask-composite: source-in` + `mask-composite: intersect`), filter ấm, neo đáy sau `#taqCfmBox`/thanh thoại.
- `taq_anh_meta.py` quét alpha bbox; `klo_npc_taq_mon_01_03.png` (toàn thân, tỉ lệ 0.395) có `zoom=1.35`, `originY=0`; 35 ảnh còn lại giữ nguyên, không chạy rembg, không xoá PNG.
- `play.html` áp `scale(1.35)` + `transform-origin: 50% 0%` cho menu + xác nhận; manifest/Xưởng video giữ `meta`.
- **Đo:** Engine 360/0; API 747/0; Playwright 390×844 + 1280×800 pass, 0 pageerror.
- **CI** `52105477183` xanh; **Pages** `52105477238` xanh; manifest live có `meta` zoom.
- **Trạng thái:** `[GITHUB-MAIN · ĐÃ PUSH b3eaee3]`.

## 2026-12-27 · Nhận lại gói 5 file bàn giao 2026-12-19 (lần 3)
- Zip `ban-giao-game-hong-duc-lam.zip`: `chuong1` 45/45 đoạn giống hệt bản repo, chỉ thiếu `ket` → giữ `ket`, không đè; `BAN-DO`/`TRANG`/`HUONG` repo mới hơn nên giữ; `GIAO` giống hệt.
- `AGENTS.md` đã có khối 6 quy tắc; trang test `thu-chuong2-7k3m9q.html` đã xoá từ `65c5570`; 6 link bảo vệ còn đủ.
- Chạy script rà soát: Ch.2 **28 đoạn, 0 lỗi**; Ch.3 **46 đoạn, 0 lỗi**; đồng bộ chương `--check` khớp.
- **Trạng thái:** `[GITHUB-MAIN · ĐÃ PUSH 9c4aeb9]`.

## 2026-12-27 · Fade nhạc Gọi món + tiểu nhị đổi ảnh + birefnet
- `docs/game/play.html`: fade-out 1.5s rồi pause, fade-in 1s khi đóng menu; tiểu nhị cạnh menu bốc album chung, truyền cùng ảnh sang xác nhận; `Chọn lại` bốc tấm khác.
- `tools/xuong/tach_nen_taq.py`: birefnet mặc định + fallback isnet; tắt matting; alpha<24, bỏ đảo <48 px, defringe, feather 0.8 px, giữ ruột 255; guard RAM+swap.
- `tach-nen-taq.yml`: birefnet mặc định, swap 8 GB idempotent, timeout 45 phút; giữ concurrency/rebase.
- **Đo:** Engine 360/0; Playwright 390×844 + 1280×800 pass, 0 pageerror; API 743/0; unit tách nền + đồng bộ chương OK.
- **Workflow #39** `52090887689` xanh 14m34s, birefnet 36/36; bot `e25d56b` 37 tệp, album 17+19; CI `52090879979` xanh, Pages `52090879986` xanh; deploy lại `52093979339` xanh, live 05 khớp SHA-256.
- **Trạng thái:** `[GITHUB-MAIN · ĐÃ PUSH 5b99fdd]`.

## 2026-12-26 · Nhận lại gói 5 file bàn giao 2026-12-19
- Zip `ban-giao-game-hong-duc-lam.zip`: `GIAO` giống hệt; `chuong1` 45/45 giống bản chạy trừ `ket` → giữ `ket`, đồng bộ khớp.
- `BAN-DO`/`TRANG`/`HUONG` zip cũ hơn bản repo nên giữ bản mới; `AGENTS` đã có quy tắc; trang test đã xoá từ `65c5570`.
- Rà soát Ch.2 28 đoạn + Ch.3 46 đoạn: **0 lỗi**.
- **Trạng thái:** `[GITHUB-MAIN · ĐÃ PUSH 1d6b76b]`.

## 2026-12-26 · Tách nền TAQ: chống chạy chồng + khử viền tối
- Workflow thêm concurrency gom run, `git pull --rebase` trước push, dispatch `reprocess_all`.
- Script: `isnet-general-use` mặc định, `birefnet-general`/auto fallback, alpha matting 240/10/8, lỗi matting fallback; `lam_sach_vien` alpha <18 + lan màu foreground.
- Chạy lại 36/36 ảnh; manifest 17/19; 05: semi-tối 31.094 → 5.769, alpha min 1 → 18; 900×1200.
- Xưởng báo đúng ghi chú bot 1–3 phút; Playwright 17/19 + 0 pageerror; Engine 360/0; API 742/0; unit + đồng bộ OK.
- **Trạng thái:** `[GITHUB-MAIN · ĐÃ PUSH 1d6b76b]` — code `9a7bbbb`; CI `51980159846` xanh; Pages `51981032291` xanh; `tach-nen-taq` #38 `51980295752` xanh (5m08s); ảnh live `01_16` khớp SHA-256.

## 2026-12-25 · Album nhiều ảnh tiểu nhị
- Tạo `taq-mon-anh.json` đúng 8 key; `tra_sen` 01, `goi_ngo_sen` 05, còn lại rỗng.
- Game bốc ảnh theo album từng món, local key `hdttl_taq_anh_da_xem`, reset khi hết, fallback khi rỗng.
- Xưởng multi-upload, thumbnail, đếm `X ảnh`, xoá `✕`, tên nối tiếp `_02`…, cập nhật manifest.
- Workflow tách nền giữ biến thể + đồng bộ manifest.
- API manifest check đọc động từ đĩa.
- Playwright 390/1280: 3 ảnh tra_sen không lặp/không lẫn; 0 pageerror; Engine 360/0; API 739/0; prompt SACH; đồng bộ.
- **Trạng thái:** `[GITHUB-MAIN · ĐÃ PUSH a01df4c]`; Kiểm thử `51969709130` xanh, Pages `51969709126` xanh.

## 2026-12-25 · Xác nhận Tiểu nhị gọi món
- Thêm giao diện xác nhận tiểu nhị khớp demo (sân khấu ảnh, đèn ấm, backdrop mờ, menu thu gọn, hộp 2 nút, nhấp nháy ví).
- `taqChonMon` chỉ mở xác nhận; trừ LT và mở video chỉ sau `Xác nhận`.
- `Chọn lại` giữ ví và mở menu; `Xem lại (0 LT)` không trừ lần 2; thiếu tiền bị chặn.
- Playwright 390/1280 đủ 6 kịch bản, ảnh #1 naturalWidth > 0, #2 fallback, 0 pageerror.
- Engine 360/0; API 737/0; prompt SACH; đồng bộ khớp.
- **Trạng thái:** `[GITHUB-MAIN · ĐÃ PUSH 5e30bf4]` — CI **Kiểm thử** xanh (run `51840095557`); Pages xanh (run `51840095503`).

## 2026-12-25 · Tách nền AI + sửa tràn chữ Xưởng video
- Thêm script rembg `tools/xuong/tach_nen_taq.py`, workflow `tach-nen-taq.yml`, inbox `.gitkeep`.
- 8 slot Gọi món nhận `.jpg/.webp/.png`, upload gốc vào inbox, workflow sinh PNG 900×1200; checkbox PNG đã tách đưa thẳng.
- Mobile: chống tràn đường dẫn, 1 cột ở ≤520px.
- Test logic 900×1200 RGBA; Playwright 390/1280 Xưởng; Engine 360/0; API 736/0; prompt SACH; đồng bộ khớp.
- **Trạng thái:** `[GITHUB-MAIN · ĐÃ PUSH 34037ef]` — CI **Kiểm thử** + **Pages** xanh; workflow tách nền xanh; đã sửa xung đột `xuong-anh.yml` và khôi phục 78 ảnh.

## 2026-12-25 · Bung playlist + Media Session
- Thêm script `tools/xuong/bung_playlist_youtube.py` + workflow `.github/workflows/bung-playlist.yml`.
- Đã chạy yt-dlp: `kho_thuong` 7 → 85 video đơn; backup 6 playlist; `kho_dac_biet` vẫn 3 Shorts.
- `play.html`: `enablejsapi=1`, Media Session metadata/handler, audio MP3/M4A, video MP4; không pause khi visibilitychange.
- Xưởng ghi chú Safari iOS; nhận MP3/M4A.
- Playwright 390×844/1280×800: giá 10000→9997, mở lại không trừ, ví 2 chặn món 4, 20→80, Media Session OK, 0 pageerror.
- Engine 360/0; API 733/0; prompt SACH; đồng bộ khớp.
- **Đã push `24b1275`** — CI **Kiểm thử** xanh (run `51808730162`); Pages xanh (run `51808730229`); workflow **Bung playlist YouTube** xanh (run `51808730240`).

## 2026-12-25 · Trừ linh thạch + HUD nguồn/Playlist
- `taqChonMon`: món active chỉ mở lại; món mới kiểm tra `mon.price`, thiếu báo cần/đang có, đủ trừ + `luuPhien` + cập nhật ví.
- HUD: `Nguồn 1/7 · kho 7/10`; note `6 playlist + 1 video đơn`; title giải thích playlist phát nhiều bài/khung.
- Xưởng: `mục nguồn hợp lệ` + dòng `(Playlist)` và `video đơn/liên kết khác`.
- Giữ 7 mục `kho_thuong`, 3 Shorts `kho_dac_biet`, ví test, 8 PNG, file bảo vệ.
- Playwright mới `tools/kiem_taq_goimon_playwright.py`: 390×844 + 1280×800; trừ 10000→9997, mở lại không trừ, ví 2 LT chặn món 4 LT, món 20 LT còn 80, 0 pageerror.
- Engine 360/0; API 731/0; prompt SACH; đồng bộ khớp.
- **Đã push `11879e6`** — CI **Kiểm thử** xanh (run `51804685953`); Pages xanh (run `51804685945`).
- Đã chạy `kiem_ban_giao.py --cay` + `ban_giao.py`, gửi đủ 6 link bàn giao.

## 2026-12-25 · Tách HUD + Playlist YouTube + Lướt tiếp
- Header HUD cố định 52px + safe-area, feed flex dưới; iframe không bị đè.
- Playlist `videoseries?list=`; URL `list=` không `v=` là playlist; Xưởng đếm `YouTube (Playlist Y)`.
- Nút `Lướt tiếp ↗` mở youtube.com/shorts tab mới.
- Playwright 390×844: header 0..52, feed/iframe từ 52, 0 pageerror.
- Engine 360/0; API 728/0; prompt SACH.
- **Đã push `50d3d20`** — CI **Kiểm thử** xanh (run `51796075004`); Pages xanh (run `51796074977`).

## 2026-12-25 · Sửa 3 lỗi Thanh Âm quán + nạp 4 Shorts
- Menu Gọi món mặc định đóng; chỉ mở bằng `🍽 Gọi món`; reset khi vào KLO/chuyển khu.
- Khóa layout panel + không render lại list khi chọn món; bấm 1 món mở modal ngay.
- `kho_thuong` có 4 YouTube Shorts: NB15qMPlTmk, SZ6bUe9E9VY, m8TPi9WA1g4, RjlkaxRrRYo.
- Kho 0 clip báo rõ; Xưởng có nút `Lưu kho clip lên GitHub` + cảnh báo token `hdttl_gh_token`, giữ nháp.
- Playwright 390×844 đạt; engine 360/0; API 724/0; prompt SACH.
- **Đã push `89c266d`** — CI **Kiểm thử** xanh (run `51789947768`); Pages xanh (run `51789947788`).

## 2026-12-25 · TikTok dọc + kho chung + maxClips theo giá
- maxClips `5/10/15/20/30/40/50/0`; 4 món đặc biệt; nhãn `▶ X clip` / `▶ Toàn bộ kho`.
- JSON thêm `kho_thuong`, `kho_dac_biet`; xáo trộn, ưu tiên chưa xem, localStorage `hdttl_taq_da_xem`, tự reset khi hết.
- Modal full-screen `100dvh` scroll-snap; chỉ media active; HUD + ▲▼ + ↗ Mở gốc; ArrowUp/Down/Escape; 5 nguồn.
- Xưởng 2 ô kho chung + đếm nền tảng + cảnh báo link rút gọn/sai.
- Playwright 390×844 đạt; engine 360/0; API 720/0; prompt SACH.
- **Đã push `5cff0cf`** — CI **Kiểm thử** xanh (run `51784843726`); Pages xanh (run `51784843770`).

## 2026-12-25 · Vá 8 món Việt + 3 lô Boba AI cho Gọi món
- `TAQ_MON` đúng 8 món Việt, giá 2/3/4/5/20/25/30/35, 4 badge ⭐ Đặc biệt, maxClips 1–8.
- `taq-mon-video.json` 8 key, mỗi key mảng clip rỗng.
- Modal giới hạn maxClips; MP4/WebM + TikTok embed; nút Clip tiếp (X/Y), Đóng, Mở TikTok ↗.
- Xưởng 8 slot PNG + 3 lô Boba AI (1–3, 4–6, 7–8), đủ PURE transparent, STYLE_MOI, ADULT 18–20, TEXT RULE, 8 bộ Việt.
- Playwright 390×844 đạt; engine 360/0; API 717/0; prompt SACH; đồng bộ khớp.
- **Đã push `ea2b30f`** — CI **Kiểm thử** xanh (run `51777927657`); Pages xanh (run `51777927696`).

## 2026-12-25 · Gọi món Thanh Âm quán + 8 slot PNG + taq-mon-video.json
- Dán nguyên CSS `taq-*` vào `docs/game/play.html`; panel Gọi món 8 món + NPC PNG phải + modal video.
- `KLO_TEST_WALLET = true`: ví test 10.000 LT + 200 HDB khi mở KLO lần đầu.
- 8 slot `docs/assets/klo/klo_npc_taq_mon_01..08.png`; Xưởng upload PNG giữ alpha, không nén JPEG.
- `docs/assets/klo/taq-mon-video.json` + 8 ô URL video MP4/TikTok và nút lưu JSON trong Xưởng.
- Playwright 390×844: menu 8 món, ví đúng, đóng/mở panel, không tràn; Xưởng 8 thẻ/8 PNG/8 video input, JSON 8 món; 0 pageerror.
- Engine 360/0; API 708/0; prompt SACH; đồng bộ khớp.
- **Đã push `a15db54`** — CI **Kiểm thử** xanh (run `51772795411`); Pages xanh (run `51772795494`).

## 2026-12-25 · Đổi 25 giai nhân Di Hồng Viện (7 cũ + 18 PNTT)
- Giữ 7 gốc đúng tên/ảnh/điểm: Liễu Như Yên 20, Hồng Điệp 10, Bạch Lãnh Sương 5, Ngao Thanh Lam 0, Hổ Bạch Vũ 0, Hồ Cẩm Tú 0, Xà Mặc Ngân 0; video xếp lại 01–07.
- Thay 18 cũ bằng 18 nữ PNTT #8–25, ảnh `klo_npc_pntt_08..25_*.jpg`, video `klo_vid_08..25`, tất cả `0/100`, `18–20`.
- `KLO_NPC` trong `game/engine.py` + `docs/game/engine.js`; dựng lại `docs/xuong-video/` 25 thẻ, 28 slot ảnh/video, 25 prompt lẻ + 10 lô (1 nền + 9 chân dung), đủ 6 khối luật prompt.
- Không xoá ảnh cũ trong `docs/assets/klo/`.
- Playwright 390×844: 25 thẻ, 7 ảnh gốc thật, 18 placeholder, không tràn ngang, chọn Vân Lộ đúng; xưởng 25 thẻ/28 video upload.
- `kiem_prompt_anh` SACH; engine **360/0**; API **699/0**; đồng bộ khớp.
- **Đã push `fd38c7b`** — CI **Kiểm thử** xanh (run `51753347752`); Pages xanh (run `51753347812`).

## 2026-12-23 · Tắt loop 3 âm nền Khoái Lạc Oa
- `docs/game/play.html`: `a.loop = false` cho cả 3 nền (`klo_am_taq_nen`, `klo_am_dp_nen`, `klo_am_dhv_nen` — dùng chung `kloAmPhatNen`).
- Thêm `kloAmNenHet`: khi bài hết thì `kloVe()` cùng khu không phát lại; đổi khu vẫn crossfade ~1s và phát bài mới; quay lại khu cũ phát lại.
- Giữ nền 0.30, SFX 0.80, nút loa.
- Playwright 390×844 với MP3 tạm 1,2s: loop False, ended/paused đúng, `kloVe()` không tua lại, đổi khu OK, quay lại OK, volume 0.3, mute/unmute OK, 0 pageerror.
- API **698/0** (thêm 1 test chống loop), engine **359/0**, đồng bộ khớp.
- **Đã push `5d2689b`** — CI **Kiểm thử** xanh (run `51540191585`); Pages xanh (run `51540191523`).

## 2026-12-23 · Nhận lại gói bàn giao 5 file (bản 2026-12-19)
- Đã giải nén `ban-giao-game-hong-duc-lam.zip` và đối chiếu từng file với repo.
- `chuong1.json`: bản zip có đúng 45/45 đoạn, giống bản đang chạy; **thiếu khối `ket`** nên giữ khối kết chương hiện có, không làm mất đoạn kết. Đã chạy `tools/ban-giao/dong_bo_du_lieu.py` và `--check` → khớp.
- 4 tài liệu: `GIAO-TIEP...` giống hệt; `BAN-DO...`, `HUONG-DAN...`, `TRANG-THAI...` trong zip **cũ hơn** bản đang có (lần lượt thiếu mục Bộ tiêu chí, thiếu ngoại lệ `c3_b03`, và là bảng 2026-12-19). Giữ bản mới hơn, không ghi đè.
- `AGENTS.md`: khối 6 quy tắc đã có sẵn ở đầu, kèm luật 0 đọc `HOP-THU-AI`; không dán trùng.
- `docs/game/thu-chuong2-7k3m9q.html`: đã xoá từ `65c5570`; lần này không xoá thêm file nào. Đủ 6 link bảo vệ + `demo/hybrid-1col.html` + `tools/luu-tru/chuong2-cu/`.
- Chạy script trong `HUONG-DAN-RA-SOAT-CHUONG-2-3.md`: Ch.2 28 đoạn, Ch.3 46 đoạn, **0 lỗi**.
- **Đã push `7bfd851`** — CI **Kiểm thử** xanh (run `51302226545`).

## 2026-12-23 · Xưởng âm Khoái Lạc Oa + nối 2 lớp âm thanh vào game
- **Mục mới:** `docs/xuong-am/khoai-lac-oa.html` (link từ Xưởng âm thanh), gồm 3 prompt nền 30s loop, 12 prompt SFX, 9 câu thoại TTS chia 4 nhóm giọng; mỗi slot có `<audio controls>`, badge **Đã có / Chưa có**, **Copy prompt**, ô chọn file và nút gửi.
- **Token/up file:** dùng chung `hdttl_gh_token` + `docs/assets/xuong-gui.js`; gửi trực tiếp `docs/assets/klo-am/<file>` bằng GitHub Contents API, sau đó cập nhật `docs/assets/klo-am/danh-sach.json`. Không tạo file giả; file chưa có thì badge Chưa có.
- **Game:** `docs/game/play.html` thêm `KLO_AM_NEN` + `KLO_AM_SFX`, `kloAmPhatNen()` crossfade ~1s, `kloAmPhat()` SFX, `kloAmDatAm()` fade, `kloAmDongBo()` đồng bộ nút loa; nền 30%, SFX 80%; đọc `danh-sach.json` trước khi phát nên file thiếu không tạo 404 audio; fallback Web Audio cũ hoặc im lặng.
- **Nối hành động:** rớt trà/ca múa/thưởng hoa, đặt cược/lắc bát/mở bát/thắng/thua, xòe quạt/đổi giai nhân/đối ẩm/tặng quà/đêm riêng.
- **Playwright 390×844:** `tai-lieu/kiem-chung-klo-am/` 3 ảnh; 15 thẻ, 15 prompt, 4 nhóm TTS, 0 pageerror; crossfade đo được, mute dừng nền, fallback không lỗi audio.
- **Kiểm:** engine **359/0**; API (sau khi cập nhật bàn giao) **697/0**; `kiem_prompt_anh` SACH; `dong_bo_du_lieu --check` khớp.
- **Đã push `45fc4f8`** — CI **Kiểm thử** xanh (run `51300836294`); Pages xanh (run `51300836281`); live workshop + manifest + game 200, 0 lỗi audio.

## 2026-12-22 · Khung thoại Khoái Lạc Oa chuyển sang kính mờ trong suốt
- **Khung thoại:** `.klo-thoai` nền `rgba(20,12,10,.38)`, `backdrop-filter:blur(8px)`, viền `rgba(255,220,175,.24)`, shadow `0 8px 24px rgba(0,0,0,.35)`, bo 22px, `padding:12px 14px`; bỏ `min-height:164px`, đặt `min-height:0;max-height:240px` để không còn khoảng trống dưới hàng nút.
- **Chữ:** `#f7efe2` + `text-shadow:0 1px 4px rgba(0,0,0,.85)`.
- **Nút/chip/tag:** nền kính `rgba(32,18,15,.60)`, viền `rgba(255,215,160,.35)`, chữ `#f7efe2`; active/chính `rgba(124,36,36,.88)`.
- **Bám đáy động:** `kloDoCaoThoai()` đo chiều cao thật và ghi `--klo-thoai-cao`; nút công cụ, sheet giai nhân, khối nội dung dùng biến này nên không đè/không hở.
- **Playwright 390×844:** 4 ảnh mới `tai-lieu/kiem-chung-klo/`; panel Thanh Âm 153px, Đổ phường 179px, Di Hồng 92–110px; nút công cụ cách panel 8px; 0 pageerror; 3 chế độ cờ bạc và đêm riêng vẫn chạy.
- **Kiểm:** engine **359/0**; API **699/0**; `kiem_prompt_anh` SACH; `dong_bo_du_lieu --check` khớp.
- **Đã push `3d0a2b9`** — CI **Kiểm thử** xanh (run `51103312746`); Pages xanh (run `51103312808`); live panel 153/179/92px, nút cách 7,9px, 0 pageerror.

## 2026-12-22 · Thiết kế lại UI Khoái Lạc Oa full-screen 9:16
- **Giao diện:** thay form giấy cuộn dọc bằng `.klo-dialog` full-screen (`position:fixed;inset:0;overflow:hidden;max-width:480px`), nền `<img object-fit:cover>` + gradient, top bar kính mờ, ví `💎 | 🌕`, 2 nút tròn âm thanh/ẩn UI.
- **3 khu:** Thanh Âm quán (Tỳ bà + 3 nút mới), Đổ phường (3 tab, xúc xắc chấm tròn, chip 5/10/25, Tài/Xỉu/Bộ ba ×24, nút Lắc bát full-width), Di Hồng Viện (card + 3 nút mới, sheet scroll-snap trên khung thoại).
- **Dọn chữ kỹ thuật:** không còn `assets/klo/...`, `· 3:4`, `· 9:16`, `Bảng chọn`, `Fade to black` trên màn hình; đêm riêng chỉ còn narrative.
- **Sửa nền:** ảnh KLO dùng local `docs/assets/klo/klo_bg_*.jpg`; HF đang 404 nên không qua `taiSan`; video chỉ chèn khi file thật tồn tại.
- **Playwright 390×844:** 4 ảnh `tai-lieu/kiem-chung-klo/`; 0 pageerror; 0 video; nền 940×1672; thử trà/âm thanh, Tài–Xỉu +10, Đoán, Nhà Cái, Bộ ba, đổi giai nhân, Đối ẩm +6, Đêm riêng −1 HDB, ẩn/hiện UI.
- **Kiểm:** engine **359/0**; API **699/0**; `kiem_prompt_anh` SACH; `dong_bo_du_lieu --check` khớp.
- **Đã push `b61d461`** — CI **Kiểm thử** xanh (run `51097363961`); Pages xanh (run `51097363585`); live `play.html` 200, nền 940×1672, Tài–Xỉu ra kết quả, sheet 25 giai nhân, 0 pageerror.

## 2026-12-22 · Tự quét ảnh/video KLO khi mở trang
- **Lỗi:** HTML tĩnh chỉ đánh dấu file có lúc build; #4 Elena/#5 Amara úp sau vẫn `⬜ Chưa có ảnh` tới khi bấm Kiểm tra.
- **Sửa:** `kloQuetGitHub()` gọi 1 lần Contents API `docs/assets/klo` khi `DOMContentLoaded`; `kloApTep()` gắn media + badge ✅; lưu `localStorage` `hdttl_klo_tep`; API lỗi fallback `kloDoFile()`.
- **Rebuild:** `ds_tep_klo()` quét thật `docs/assets/klo/`; #4/#5 có `<img>` + `✅ Đã có ảnh` trong HTML tĩnh.
- Playwright: đúng 1 API; #4/#5 tự hiện; reload API 403 vẫn hiện từ cache; API 403 không cache vẫn hiện bằng fallback.
- Kiểm: engine **359/0**; API **686/0**; `kiem_prompt_anh` SACH.
- **Đã push `24dd211`** — CI **Kiểm thử** xanh (run `51073860324`); Pages xanh (run `51073860279`); live 1 API, 12 file cache, #4–#8 tự hiện ảnh + badge ✅.

## 2026-12-22 · Hoa khôi Di Hồng Viện + vá khung xem trước

- **Khung xem trước:** `kloHienAnh()` / `kloHienVideo()` ẩn placeholder (`hidden` + `display:none`), hiện `<img>`/`<video>` (`display:block`), gắn lại `src` có `?t=Date.now()`; `kloKiemTra()` gọi lại khi Đạt. Áp dụng 28 ảnh + 28 video.
- **Prompt:** thêm `COURTESAN ATTIRE RULE`, `UNIQUE OUTFIT VARIETY RULE`, `ALLURING POSE RULE`; 25/25 kiểu trang phục khác nhau; giữ `STYLE_MOI`, `TEXT RULE`, `ADULT CHARACTER RULE`, 18–20 tuổi; ngực lót kín, không NSFW.
- **Đồng bộ:** 25 nút copy lẻ + 9 lô 3 ảnh đều có 3 luật; copy thật 4.603 / 6.628 ký tự.
- Playwright: ảnh thật 1086×1448 và video 270×480 từ placeholder -> Đạt -> media hiện; 56/56 slot render; upload 2 PUT đúng path, 100%, badge ✅.
- Kiểm: engine **359/0**; API **684/0**; `kiem_prompt_anh` SACH.
- **Đã push `c5dfdf8`** — CI **Kiểm thử** xanh (run `51036601449`); Pages xanh (run `51036601346`); live 35 khối luật hoa khôi, ảnh thật 1086×1448 Đạt -> ảnh hiện, placeholder ẩn.

## 2026-12-22 · Sửa khung xem trước KLO kẹt placeholder

- **Lỗi:** badge ✅ + `Kiểm tra` Đạt nhưng khung giữa vẫn “Chưa có ảnh chân dung”; `<img>` từng bị `onerror` ẩn, nhánh kiểm tra Đạt không gắn lại `src`.
- **Sửa:** `kloKiemTraAnh/Video` trả `url`; `kloKiemTra()` gọi `kloHienAnh(hop,r.url)` / `kloHienVideo(hop,r.url)` khi Đạt; `kloUrlMoi()` phá cache `?t=Date.now()`; `kloHienAnh()` ẩn placeholder + hiện `<img>`; `kloHienVideo()` dựng lại `<video>` + xoá placeholder. Áp dụng 28 slot ảnh + 28 slot video.
- Playwright: ảnh NPC 1080×1440 từ `<img hidden>` + placeholder -> Đạt -> ảnh hiện, placeholder ẩn, `src` có `?t=`; video 270×480 từ placeholder -> Đạt -> video hiện, placeholder xoá; upload lại 2 PUT đúng path, thanh 100%, badge ✅.
- Quét đủ 56 slot: 28/28 ảnh hiện + placeholder ẩn; 28/28 video có `<video>` + placeholder xoá.
- Kiểm: engine **359/0**; API **680/0**; `kiem_prompt_anh` SACH.
- **Đã push `6703b77`** — CI **Kiểm thử** xanh (run `51024552905`); Pages xanh (run `51024552907`); live test ảnh thật 1086×1448 Đạt → ảnh hiện, placeholder ẩn.

## 2026-12-22 · Úp KLO + lô 3 ảnh + tuổi 18–20

- **Úp KLO:** 56 nút dùng token GitHub chung, nén ảnh JPEG ≤1920 cạnh dài / video `.mp4/.webm` ≤80 MB, PUT Contents API vào `docs/assets/klo/`; thêm thanh tiến trình từng nút; bỏ khung xem trước lặp, còn 1 khung ảnh + 1 khung video mỗi thẻ.
- **Lô 3 ảnh:** `docs/xuong` 36 lô / 106 ảnh; `docs/xuong-video` 1 lô 3 nền + 9 lô chân dung (8×3 + 1). Mỗi lô 1 nút **📋 Copy lô 3 ảnh**, header `TASK`/`SHARED ART STYLE`/`TEXT RULE` 1 lần, `ADULT CHARACTER RULE` 1 lần cho lô chân dung; giữ copy lẻ.
- **Tuổi:** 25/25 `KLO_NPC` có `"tuoi": "18–20"`; `ADULT_RULE` đổi 25+ → 18–20, vẫn tả người trưởng thành rõ; hiển thị trong `docs/game/play.html` + thẻ Xưởng video.
- Playwright: ảnh 1080×1920 -> 1 PUT đúng `klo_bg_thanh_am_quan.jpg`, thanh 100%, badge ✅, `Kiểm tra` Đạt, 0 `.klo-preview`, 28 khung ảnh; video mock -> 1 PUT đúng `klo_vid_thanh_am_quan.mp4`, thanh 100%, badge ✅; copy lô nhận đúng prompt.
- Kiểm: engine **359/0**; API **680/0**; `kiem_prompt_anh` SACH; `kiem_hai_nhanh` 0; `kiem_noi_tiep` 0; `kiem_tuyet_doi` 0 CAO; `kiem_van_phong` còn 1 lỗi cũ `c1_p03d`; `dong_bo_du_lieu --check` khớp.
- **Đã push `f2adfee`** — CI **Kiểm thử** xanh (run `51013488305`); Pages xanh (run `51013488297`).

## 2026-12-21 · Chốt `C3-02` — giữ nguyên `c3_b03`

- Chốt **GIỮ NGUYÊN** câu *"không ai hỏi ngươi từ đâu tới"* trong `c3_b03`; `"ngươi"` là **phiếm chỉ**, đọc thuận hơn, không phải lỗi lệch ngôi kể.
- Thêm ngoại lệ đúng câu này vào script rà soát trong `tai-lieu/HUONG-DAN-RA-SOAT-CHUONG-2-3.md`; chạy lại script: Ch.2 **0 lỗi**, Ch.3 **0 lỗi** `NGHI_LECH_NGOI_NGUOI`.
- Không sửa `game/chapters/chuong3.json` hay bản web; `dong_bo_du_lieu.py --check` vẫn khớp.
- Cập nhật `tai-lieu/HOP-THU-AI.md` (mục `C3-02` đã xong), `tai-lieu/TRANG-THAI-DU-AN.md`, `tai-lieu/VIEC-CAN-LAM.md`.
- **Đã push `d5e9dcd`** — CI **Kiểm thử** xanh (run `51009576439`).

## 2026-12-21 · Sửa úp ảnh/video KLO chạy như Xưởng ảnh

- Bỏ luồng `POST /klo-upload` khỏi `docs/xuong-video/`; thêm ô **🔑 Kết nối GitHub** dùng chung token `hdttl_gh_token` với Xưởng ảnh.
- `kloPutGitHub()` PUT GitHub Contents API vào `docs/assets/klo/<slot>` nhánh `main`; ảnh nén JPEG ≤1920 cạnh dài, video `.mp4/.webm` ≤80 MB.
- Bỏ `.klo-preview`; xem trước ngay trong khung ảnh/video của thẻ. Sau khi úp: hiện file, badge **✅ Đã có**, tự chạy `Kiểm tra` và báo **Đạt**.
- `kloDoFile()` dò file đã có trên GitHub khi mở trang (fallback raw), nên file vừa úp vẫn hiện dù HTML chưa dựng lại.
- Playwright: ảnh 1080×1920 -> 1 PUT đúng `docs/assets/klo/klo_bg_thanh_am_quan.jpg`, badge ✅, kiểm tra Đạt, `previewCount=0`; video mock -> 1 PUT đúng `klo_vid_thanh_am_quan.mp4`; thiếu token báo đúng; token thật kết nối `huuducbkb/game-hong-duc-lam`.
- Kiểm: engine **358/0**; API **672/0**; `kiem_prompt_anh` SACH; `kiem_hai_nhanh` 0; `kiem_noi_tiep` 0; `kiem_tuyet_doi` 0 CAO; `kiem_van_phong` còn 1 lỗi cũ `c1_p03d`.
- **Đã push `2496a39`** — CI **Kiểm thử** xanh (run `50933412057`); Pages xanh (run `50933412037`); live `xuong-video/` 200, 234.020 byte, 1 ô token, 0 `.klo-preview`.

## 2026-12-21 · Kiểm tra từng slot KLO + giao diện giống Xưởng ảnh

- Thêm nút **🔄 Kiểm tra** cho 28 slot ảnh + 28 slot video KLO; kiểm tra file tồn tại, đúng tên slot/thư mục, định dạng ảnh `.jpg/.jpeg/.png/.webp` hoặc video `.mp4/.webm`, tỷ lệ **9:16 / 3:4**; báo **Đạt** hoặc **Lỗi** ngay trên thẻ.
- Thêm nút **🔄 Kiểm tra tất cả** ở đầu mục KLO, tổng kết `X/28 ảnh` · `Y/28 video` sẵn sàng.
- Dùng lại kiểu `.card`, `.badge`, `.cp`, `.dl`, `.ratio` của Xưởng ảnh; thêm `.gui-kt`, `.gui-hang`, màu trạng thái đạt/lỗi.
- Giữ luồng úp local `POST /klo-upload` + xem trước static `URL.createObjectURL` + link GitHub; `xuong_khoai_lac.py` trả đường dẫn local cho slot thiếu để check 404 nhanh.
- Dọn lại trailer: trang chỉ còn KLO, không còn 5 nhóm trailer/bảng dựng 72 giây/14 thẻ cảnh; archive `tools/luu-tru/xuong-video-trailer/` còn đủ. `docs/game/play.html` còn dùng `v14_nen_tieu_de.jpg`, `intro.mp4`, `intro-poster.jpg` nên giữ; `v01–v13` không còn tham chiếu.
- Kiểm: engine **358/0**; API **667/0**; `kiem_prompt_anh` SACH; `kiem_hai_nhanh` 0; `kiem_noi_tiep` 0; `kiem_tuyet_doi` 0 CAO; `kiem_van_phong` còn 1 lỗi cũ `c1_p03d`.
- Browser: ảnh đúng tỷ lệ Đạt; ảnh sai tỷ lệ báo lỗi cụ thể; video thiếu báo lỗi; `Kiểm tra tất cả` báo `1/28 ảnh · 0/28 video` với 1 ảnh đúng. Upload local PNG 1080×1920 vào slot nền lưu đúng và báo Đạt; đã xoá file thử.
- **Đã push `7f0b944`** — CI **Kiểm thử** xanh (run `50855409184`); Pages xanh (run `50855409158`); live 200, 57 nút Kiểm tra.

## 2026-12-21 · Úp ảnh/video KLO + đồng bộ nav ↑/↓

- Thêm nút **📤 Úp ảnh** cho 28 slot ảnh (3 nền 9:16 + 25 chân dung 3:4) và **📤 Úp video** cho 28 slot video (3 khu + 25 giai nhân) trong `docs/xuong-video/`.
- `tools_server.py`: thêm `POST /klo-upload` lưu đúng `docs/assets/klo/<tên-slot>`; ảnh png/webp chuyển jpg khi có Pillow; video mp4/webm; tự gọi `build_va_ghi()` để trang cập nhật **Đã có ảnh / Đã có video**.
- Bản tĩnh GitHub Pages: chọn file xem trước bằng `URL.createObjectURL`, ghi rõ đích + nút **Mở GitHub ↗**; không gọi được server thì chỉ xem trước cục bộ.
- `tools_server.py` phục vụ `/xuong-video/` và `/assets/...` để mở local đúng trang.
- Nav ↑/↓ đồng bộ Xưởng ảnh, thêm `env(safe-area-inset-bottom)` + nâng 72px trên mobile; anchor 3 khu + `#klo-25-giai-nhan`; mục lục và dải “Nhảy nhanh” đủ 4 nhóm.
- Sửa `xuong_khoai_lac.py`: chuẩn hoá `assets/klo/...` → `klo/...`, ưu tiên file local vừa úp.
- Kiểm: engine **358/0**; API **664/0**; `kiem_prompt_anh` SACH; `kiem_hai_nhanh` 0; `kiem_noi_tiep` 0; `kiem_tuyet_doi` 0 CAO; `kiem_van_phong` còn 1 lỗi cũ `c1_p03d`. Upload thử ảnh/video local đều lưu đúng slot, đã xoá file thử.
- **Đã push `8cb615b`** — CI **Kiểm thử** xanh (run `50851135288`); Pages xanh (run `50851135380`); live 200, đủ 28 nút ảnh + 28 nút video, nav có mặt.

## 2026-12-21 · Dọn Xưởng video chỉ còn Khoái Lạc Oa

- Gỡ khỏi trang 5 nhóm trailer cũ (**Mở — Phàm nhân, Tiên giới, Sức mạnh, Mất mát, Kết**), bảng dựng 72 giây, 14 thẻ cảnh, prompt tổng/nhạc và ghi chú dựng phim.
- Trang mới chỉ còn **Khoái Lạc Oa 🔞**: 3 khu, 3 nền 9:16, 25 chân dung 3:4, 25 slot video `klo_vid_01…25`; kích thước **158K** (bản cũ **291K**).
- Lưu bản cũ vào `tools/luu-tru/xuong-video-trailer/`: `index.html`, `build_xuong_video.py`, `xuong_video.py`, `README.md`.
- Kiểm chéo ảnh trailer: `docs/game/play.html` còn dùng `v14_nen_tieu_de.jpg` (nền màn hình) → **giữ ảnh này**; `intro.mp4` + `intro-poster.jpg` cũng còn dùng. Các `v01–v13` không thấy tham chiếu trong `game/` hoặc `docs/game/`. Trong `docs/xuong-video/` chỉ có `index.html`, không có file ảnh để xoá.
- `build_xuong_video.py` đã rút gọn, chỉ dựng KLO; vẫn đọc danh mục `tai-san-co-gi.json` và nạp `tai-san.js`. Cập nhật test cũ `video/xem-truoc.mp4` → kiểm trang chỉ còn KLO.
- Kiểm: engine **358/358**; API **655/0**; `kiem_prompt_anh` SACH; `kiem_hai_nhanh` 0; `kiem_noi_tiep` 0; `kiem_tuyet_doi` 0 CAO; `kiem_van_phong` còn 1 lỗi cũ `c1_p03d`.
- **Đã push `7673cf6`** — CI **Kiểm thử** xanh (run `50846148032`); Pages xanh (run `50846148058`).

## 2026-12-21 · Áp gói bàn giao 5 file + rà soát Ch.2–3

- Chép `chuong1.json` từ gói bàn giao đè `game/chapters/chuong1.json`; file gói **thiếu khối `ket`**, đã giữ lại khối `ket` cũ. Đoạn đổi: `c1_p10b` (bản mới). 45/45 đoạn; `ket` còn; md5 `437b7b7e…` khớp `docs/game/du-lieu/chuong1.json` sau `tools/ban-giao/dong_bo_du_lieu.py`.
- 4 tài liệu bàn giao đã nằm đúng chỗ và bản trong repo **mới hơn** bản zip: `GIAO-TIEP` giống hệt; `BAN-DO` có thêm dòng Bộ tiêu chí; `HUONG-DAN` đã sửa đường dẫn `tools/ban-giao/`; `TRANG-THAI` có đủ lịch sử tới 2026-12-21. Không ghi đè để khỏi lùi trạng thái.
- `AGENTS.md` đã có khối 6 quy tắc + luật 0; luật 4 bổ sung câu **“Đã bỏ hoàn toàn Hệ Thống khỏi cốt truyện”**.
- `docs/game/thu-chuong2-7k3m9q.html` **đã xoá từ `65c5570`**, lần này không xoá thêm file nào; 6 link bảo vệ, `demo/hybrid-1col.html`, `tools/luu-tru/chuong2-cu/` còn nguyên.
- Rà soát bằng script trong `HUONG-DAN-RA-SOAT-CHUONG-2-3.md`: Ch.2 **28 đoạn, 0 lỗi**; Ch.3 **46 đoạn, 1 lỗi** `c3_b03` — `NGHI_LECH_NGOI_NGUOI`; 0 `CON_HE_THONG`, 0 `THIEU_CACH_SAU_DAU_CAU`, 0 `NHIEU_GACH_NGANG`.
- Kiểm: engine **358/358**; API **655/0**; `dong_bo_du_lieu.py --check` khớp; `kiem_prompt_anh` SACH; `kiem_hai_nhanh` 0; `kiem_noi_tiep` 0; `kiem_tuyet_doi` 0 CAO; `kiem_van_phong` còn 1 lỗi cũ `c1_p03d`.
- **Đã push `4b5d9fc`** — CI **Kiểm thử** xanh (run `50840050350`); Pages xanh (run `50840050318`).

## 2026-12-21 · Khoái Lạc Oa hoàn thiện: 25 giai nhân + 3 khu chơi

- Mở rộng `KLO_MEDIA` / `KLO_NPC` (Python + JS) từ 3 lên **25 giai nhân**, đủ trường `chung_toc`, `tinh_cach`, `trang_phuc`, `anh`, `video`, `diem_dau`; #1/#2/#3 khởi điểm `20/10/5`, #4–#25 `0`.
- Thêm luật thiện cảm dùng chung: 4 bậc Khách lạ/Quen mặt/Tri kỷ/Hồng nhan; Đối ẩm `+6`, Trâm ngọc `+14`, Dải lụa gấm `+24`, Đêm riêng `+25` tốn `1` Hồng Đức Nguyên Bảo. Đêm riêng là fade-to-black, không nội dung thô tục.
- `docs/game/play.html`: 3 khu động — Thanh Âm quán (Gọi trà/Ca múa/Thưởng hoa, hoa rơi, Ẩn UI, Web Audio cổ cầm/chuông có bật/tắt), Đổ phường (Tài Xỉu/Đoán Linh Thạch/Làm nhà cái VIP, cược linh thạch, cập nhật ví ngay), Di Hồng Viện (băng chuyền 25 avatar `scroll-snap-type:x mandatory`, đầu khung có avatar tròn + tên + bậc).
- Khung thoại cố định **164px**; mọi bảng chọn `.klo-sheet` nằm phía trên. Ảnh thiếu hiện placeholder gọn, không vỡ layout.
- Xưởng video: 3 nền 9:16 + 25 chân dung 3:4 + 25 slot video `klo_vid_01`…`klo_vid_25`; prompt dùng `STYLE_MOI` và `ADULT CHARACTER RULE`.
- Kiểm: engine **358/358**; API **655/0**; JS syntax OK; `kiem_prompt_anh` SACH.
- **Đã push `2efebeb`** — CI **Kiểm thử** xanh (run `50837715174`); Pages xanh (run `50837715096`).

## 2026-12-21 · Media Khoái Lạc Oa trong Xưởng video

- Thêm mục riêng **🔞 Khoái Lạc Oa** (`#phan-khoai-lac-oa`) vào `docs/xuong-video/index.html`, **không trộn** với 14 cảnh trailer.
- 3 khu: **Thanh Âm quán 🫖**, **Đổ phường 🎲**, **Di Hồng Viện 👩🏻‍❤️‍💋‍👩🏼**; mỗi khu có slot ảnh nền 9:16, slot video chờ `klo_vid_*` (mp4/webm), và 3 chân dung 3:4 ở Di Hồng Viện.
- Nhãn trạng thái từng mục: **Đã có ảnh / Chưa có ảnh** và **Đã có video / Chưa có video (sẵn sàng úp)**; thiếu file thì placeholder gọn, không vỡ bố cục.
- Prompt ảnh của mục lấy **`STYLE_MAU` / `STYLE_MOI`** mới nhất từ `tools_server.py` qua `tools/xuong/xuong_khoai_lac.py`; có nút copy từng ảnh và copy cả khu.
- Media khai một nguồn ở `KLO_MEDIA` (`game/engine.py` + `docs/game/engine.js`); `docs/game/play.html` nối 6 ảnh qua `data-klo-anh` + `taiSan()`, thiếu ảnh thì `onerror` hiện ô chờ.
- Tạo `docs/assets/klo/.gitkeep`; cập nhật `AGENTS.md`, `docs/game/cac-he-thong-trong-tu-tien-gioi.md`.
- Kiểm: engine **345/345** (thêm 4 test KLO_MEDIA); API **636/0** (thêm 7 test media KLO); `kiem_prompt_anh` SACH.
- **Đã push `c552035`** — CI **Kiểm thử** xanh (run `50828185184`); Pages xanh (run `50828185113`); trang live `xuong-video/` 200, mục KLO + 3 khu có mặt.

## 2026-12-21 · Khoái Lạc Oa + Hồng Đức Nguyên Bảo

- Đổi UI `🎁 Phần thưởng ẩn` → **Khoái Lạc Oa 🔞** trong `docs/game/play.html`; tự mở từ **Chương 2**, không còn phụ thuộc cờ thắng boss `mo_truyen_an_c2`.
- Khung gồm 3 khu vực: **Thanh Âm quán 🫖**, **Đổ phường 🎲**, **Di Hồng Viện 👩🏻‍❤️‍💋‍👩🏼**; ví hiển thị số Hồng Đức Nguyên Bảo.
- `c2_p10b` lựa chọn thắng (tin Tuyết Cơ) +1 **Hồng Đức Nguyên Bảo**; `c2_p10b_thua` và `c2_p11b` không nhận.
- Thêm `Hồng Đức Nguyên Bảo` vào `TL_VAT_COT_TRUYEN` (Python + JS) với chú thích công dụng nối sau.
- Đồng bộ `docs/game/du-lieu/chuong2.json` md5 `b8aca97…`.
- Kiểm: engine 341/341; API 629/0; `kiem_hai_nhanh` 0; `kiem_tuyet_doi` 0 CAO; `kiem_noi_tiep` 0; `kiem_van_phong` 1 #23 cũ `c1_p03d`.
- **Đã push `4198aa4`** — workflow **Kiểm thử** xanh (run `50756874403`).

## 2026-12-21 · Đổi toàn bộ SHARED ART STYLE Xưởng ảnh

- `tools_server.py`: thay khối cũ bằng **`STYLE_MOI`** nguyên văn sếp chốt — tranh 2D đông phương giàu chi tiết, nét nâu đậm mảnh, màu nước-gouache, texture gỗ/đá/đất/vải, ánh sáng điện ảnh. `STYLE_GOC` và `MAU_GOC` cùng trỏ về `STYLE_MOI`; bỏ `NET_CO` / `NET_MOI`.
- 4 prompt cảnh mẫu viết lại theo phong cách mới: `bc_san_sau_luyen_dem`, `bc_san_tap_cai_lai`, `bc_san_sau_anh_sang`, `bc_san_sau_chon_lai`; giữ `TEXT RULE`, `ATTACHED REFERENCE IMAGE(S)`, tỷ lệ `3:4 dọc (900×1200)`.
- `KHUNG_HINH`, `MAU_SHEET`, `MAU_SHEET_OBJECT`, `STYLE_MAU_TRONG` bỏ nhắc giấy dó trắng / mực đen; 7 prompt giao diện cũng đổi sang nền trung tính, viền nâu đậm; thêm `la_anh_giao_dien()` để ảnh giao diện không bị nối khung ảnh truyện.
- Dựng lại `docs/xuong/index.html` + `docs/xuong/txt/*.txt`: **34** khối SHARED, **140** lần `Richly detailed 2D eastern fantasy`, **0** khối cũ; mỗi tệp `.txt` có đúng **1** khối style.
- `kiem_prompt_anh`: **SACH** (106 prompt · 99 ảnh truyện/nhân vật). API: **629/0**; engine **341/341**.
- Cập nhật `AGENTS.md` mục NÉT VẼ và `tai-lieu/VIEC-CAN-LAM.md` theo phong cách mới.
- **Đã push:** `687e97e` — CI **Kiểm thử** xanh (run `50780064144`); Pages xanh; trang live `xuong/` trả 200, 140 lần style mới, 0 khối cũ.

### Ghi thêm sau khi rebase

Trong lúc làm, nhánh `main` có 32 commit mới (Chương 3, prompt ElevenLabs, sửa
`HF_TOKEN`). Đã rebase lên đầu. Hai việc phát sinh:

- `tai-san-co-gi.json` có 4 tệp tiếng mới (`am/c2_p03_hem_nui.mp3`,
  `c2_p03a_gap_han_lap`, `c2_p03b_hoi_tin`, `c2_p04_cho_phien`) do lượt chạy cũ
  đẩy lên mà chưa có dấu `bam` → lấy dấu từ API danh sách của kho, giờ 252/252.
- Số bước canh `bo_qua` trong `xuong-anh.yml` là 12 (bản cũ 10, thêm bước cài
  thư viện và bước dựng lại sau khi đẩy kho) → sửa bài thử cho khớp.

- `build_xuong_video.py` còn hai chỗ chỉ kiểm đĩa nên **mất cả khối "Xem trước"** và
  khối "Video intro": `xem-truoc.mp4` với `intro.mp4` giờ chỉ có trên kho → đổi sang
  `co_gi("video/…")`. Trang video có lại trình phát bản nháp 72s và video intro.

Hai bài thử còn đỏ là **lỗi có sẵn từ commit Chương 3**, không liên quan việc này:
`game/chapters/chuong3.json` dùng 25 cảnh `bc_c3_*` mà Xưởng ảnh chưa có thẻ
(chưa viết prompt) — cần viết prompt 25 cảnh đó ở phiên sau.

## 2026-12-20 (đợt 7) · Vá 5 cảnh lỗi #24/#26

- Chép đè **chỉ `ke`** của 5 ID: `c3_b04_1` (128 từ) + `c3_a06a` (334), `c3_a06b` (311),
  `c3_b05a` (293), `c3_b05b` (299); giữ nguyên mọi trường khác.
- Thêm **2 ghi chú kiểm cứng** dưới #24 (cụm "đúng như NPC nói/dự đoán" phải truy được thoại verbatim)
  và #26 (cảnh giao chiến/ám sát/cướp đồ phải đủ 3 nhịp, cấm cụm né cảnh).
- **Ch.3:** 46 đoạn; **46/46 reachable**; **0 trùng đích**; **0 Hệ Thống**; tổng **9.792 từ**.
- **Đồng bộ:** `docs/game/du-lieu/chuong3.json` md5 `f64e53b…` khớp nguồn chuẩn.
- **Kiểm:** `kiem_hai_nhanh` 0 · `kiem_tuyet_doi` 0 CAO · `kiem_noi_tiep` 0 ·
  `kiem_van_phong` 1 #23 cũ `c1_p03d` · engine 335/335 · API 624/0.
- **Đã push `532a4dc`** — workflow **Kiểm thử** xanh (run `50651232397`).
- **Còn lại:** `c3_b05` vẫn giữ dòng `[Chỗ trống tác giả tự điền]` chờ Sếp/Gemini.

## 2026-12-20 (đợt 6) · Nâng cấp 22 cảnh Ch.3 (Tiêu chí #32)

- Chép đè **chỉ trường `ke`** của **22 ID**: 13 cảnh địa điểm/cao trào + 9 cảnh đinh;
  giữ nguyên toàn bộ `lua_chon`, `den`, `hinh_anh`, `hoi`, `boi_canh`.
- 22 cảnh đạt **252–356 từ/cảnh**, trung bình **272 từ**; toàn Ch.3 **8.947 từ**.
- **Ch.3:** 46 đoạn; **46/46 reachable**; **0 trùng đích**; **0 Hệ Thống**.
- Thêm **Tiêu chí #32** "Ba lớp không gian của cảnh" (địa hình – giác quan – khí tức);
  bộ tiêu chí lên **32**; cập nhật `AGENTS.md`, `BAN-DO-DU-AN.md`.
- **Đồng bộ:** `docs/game/du-lieu/chuong3.json` md5 `a35959d…` khớp nguồn chuẩn.
- **Kiểm:** `kiem_hai_nhanh` 0 · `kiem_tuyet_doi` 0 CAO · `kiem_noi_tiep` 0 ·
  `kiem_van_phong` 1 #23 cũ `c1_p03d` · engine 335/335 · API 624/0.
- **Đã push `6adc531`** — workflow **Kiểm thử** xanh (run `50633444642`).
- **Lưu ý:** `c3_b05` còn dòng `[Chỗ trống tác giả tự điền]` đúng như file bàn giao — chờ Sếp/Gemini viết.

## 2026-12-20 (đợt 5) · Chốt nguyên văn đoạn mở đầu c3_b02

- Thay đoạn 1 của `c3_b02` bằng nguyên văn Gemini: "Khói lửa tan dần giữa bãi lá mục ẩm lạnh…";
  giữ nguyên đoạn 2. `c3_b02` hiện dài **448** ký tự.
- **Ch.3:** 46 đoạn; 46/46 reachable; 0 trùng đích; 0 Hệ Thống.
- **Đồng bộ:** `docs/game/du-lieu/chuong3.json` md5 `87323b1…` khớp nguồn chuẩn.
- **Kiểm:** `kiem_hai_nhanh` 0 · `kiem_tuyet_doi` 0 CAO · `kiem_noi_tiep` 0 ·
  `kiem_van_phong` 1 #23 cũ `c1_p03d` · engine 335/335 · API 624/0.
- **Đã push `5324186`** — workflow **Kiểm thử** xanh (run `50624731928`).

## 2026-12-20 (đợt 4) · Thay nguyên văn 2 cảnh c3_b01 bằng bản Gemini

- Chép đè **nguyên văn** `c3_b01_1b` (**609** ký tự) và `c3_b01_2b` (**638**) từ JSON của Gemini;
  giữ nguyên `den` về `c3_b02`.
- **Thiếu:** JSON chỉ có 2 cảnh, không kèm đoạn mở đầu `c3_b02` mới. Đã giữ đoạn 2 và tạm dùng
  câu mở trung tính: "Rừng đêm tĩnh mịch trở lại…" (đoạn 1+2 dài 371 ký tự).
- **Ch.3:** 46 đoạn; **46/46 reachable**; **0 trùng đích**; **0 Hệ Thống**.
- **Đồng bộ:** `docs/game/du-lieu/chuong3.json` md5 `9f8509a…` khớp nguồn chuẩn.
- **Kiểm:** `kiem_hai_nhanh` 0 · `kiem_tuyet_doi` 0 CAO (4 THẤP cũ) · `kiem_noi_tiep` 0 ·
  `kiem_van_phong` 1 #23 cũ `c1_p03d` · engine 335/335 · API 624/0.
- **Đã push `6970972`** — workflow **Kiểm thử** xanh (run `50618143123`).

## 2026-12-20 (đợt 3) · Vá mối nối c3_b01 → c3_b02 + Tiêu chí #31

- **Nguồn:** file `CHUONG3-VA-C3-B01-LUAT-31.md` không có trong workspace/sandbox;
  đã viết bản tương đương đúng **609** và **638** ký tự theo yêu cầu, nhờ Gemini đối chiếu.
- Thêm `c3_b01_1b` (609 ký tự) sau `c3_b01_1`; `c3_b01_2b` (638) sau `c3_b01_2`.
- Đổi `den`: `c3_b01_1` → `c3_b01_1b`; `c3_b01_2` → `c3_b01_2b`; hai cảnh mới cùng về `c3_b02`.
- `c3_b02` mở trung tính (407 ký tự), bỏ câu tóm tắt trận đánh; giữ mảnh ngọc giản Hắc Phong Phường.
- **Ch.3:** 46 đoạn; **46/46 reachable**; **0 trùng đích**; **0 Hệ Thống**.
- **Tiêu chí #31** "Hợp đồng đầu–cuối ở điểm gộp nhánh" đã thêm; bộ tiêu chí lên **31**;
  cập nhật `AGENTS.md`, `BAN-DO-DU-AN.md`.
- **Đồng bộ:** `docs/game/du-lieu/chuong3.json` md5 `af94f73…` khớp nguồn chuẩn.
- **Kiểm:** `kiem_hai_nhanh` 0 · `kiem_tuyet_doi` 0 CAO (4 THẤP cũ) · `kiem_noi_tiep` 0 ·
  `kiem_van_phong` 1 #23 cũ `c1_p03d` · engine 335/335 · API 624/0.
- **Đã push `e61c72f`** — workflow **Kiểm thử** xanh (run `50612837050`).

## 2026-12-20 (đợt 2) · Dọn 2 hạt sạn câu chữ Ch.2 & Ch.3

- `c2_p14a`: "phế nhất trong tu tiên giới" → "bị xếp vào hàng thấp kém nơi tu tiên giới";
  "khối cầu đá phàm tục này" → "khối cầu đo linh căn này".
- `c3_a04`: "tính toán từng đồng" → "tính toán từng viên linh thạch".
- **Đồng bộ:** `docs/game/du-lieu/chuong2.json` (md5 `30b470b…`) và
  `docs/game/du-lieu/chuong3.json` (md5 `db0eff8…`) khớp nguồn chuẩn.
- **Kiểm:** `kiem_tuyet_doi.py` **0 CAO** (còn 4 THẤP cũ ở Ch.1–2); engine **335/335**.
- **Đã push `42e14bf`** — workflow **Kiểm thử** xanh (run `50606060818`).

## 2026-12-20 · Vá 19 cảnh tách nhánh Ch.3 + đổi tên Bộ tiêu chí viết cốt truyện

- **Ch.3:** áp dụng 19 cảnh mới (544–890 ký tự/cảnh) vào `game/chapters/chuong3.json`;
  đổi `den` của 9 nút cha (`c3_a01a`, `c3_a01b`, `c3_a02`, `c3_a03`, `c3_a04`,
  `c3_a05`, `c3_b01`, `c3_b04`, `c3_b06`) sang cảnh riêng. Tổng 44 đoạn;
  **0 trùng đích `den`**, 44/44 đoạn reachable, **0 Hệ Thống**.
- **Đồng bộ:** `docs/game/du-lieu/chuong3.json` (md5 `8e31292…` khớp nguồn chuẩn).
  Repo không có `docs/game/chapters/`; bản web thật nằm ở `docs/game/du-lieu/`.
- **Bộ tiêu chí:** `tai-lieu/20-TIEU-CHI.md` → `tai-lieu/BO-TIEU-CHI-VIET-COT-TRUYEN.md`
  (30 tiêu chí: 24 cũ + Nhóm D #25–#30). Cập nhật `AGENTS.md`, `BAN-DO-DU-AN.md`,
  `tai-lieu/CANON-THE-GIOI.md`, docstring `tools/cot-truyen/kiem_hai_nhanh.py`;
  giữ `20-TIEU-CHI.md` làm stub chuyển hướng.
- **Mở rộng tool:** `kiem_hai_nhanh.py` quét mặc định Ch.1–3 và thêm kiểm trùng `den`;
  `kiem_van_phong.py` quét mặc định Ch.1–3.
- **Kiểm:** `kiem_hai_nhanh` 0 lỗi · `kiem_noi_tiep` 0 · `kiem_tuyet_doi` 0 câu Ch.3
  (còn 1 CAO cũ `c2_p14a`) · `kiem_van_phong` 0 chỗ Ch.3 (còn 1 cũ `c1_p03d`) ·
  engine 335/335 · API 624/0.
- **Sửa nhỏ để qua #23:** thêm câu nhắc 2 linh thạch ở `c3_p01`; đổi nhãn
  `c3_a01a` "nhận lệnh bài" → "nhận phần việc"; reword 3 câu tuyệt đối ở
  `c3_a01b_2`, `c3_a04`, `c3_a05_2`.
- **Đã push `7557ca6`** — workflow **Kiểm thử** xanh (run `50604373457`).

## 2026-12-19 (đợt 4) · Xử lý hộp thư AI: sửa 3 đoạn Ch.2 + 25 cảnh Ch.3

- **Hộp thư AI:** Gemini bàn giao 2 việc (không mở được GitHub); OpenHands làm trực tiếp.
- **Biên tập 3 đoạn Ch.2:** `c2_p02a` (8.092 ký tự), `c2_p11` (3.662), `c2_p12` (2.443).
  Giữ nguyên sự việc, lời thoại, ngôi `ta`; bỏ hết gạch ngang dài (42/13/9 → 0);
  sửa câu dịch máy, câu lặp. Không đụng `c3_b03`.
- **25 cảnh Ch.3:** tạo `tools/xuong/xuong_chuong3.py` — 25 cảnh, 8 nhóm, prompt vẽ lại;
  nạp vào `tools_server.py` (ASSETS, DOAN_CUA_ANH, NHOM_CANH), thêm phần
  **Chương 3 · Hoàng Phong Sơn**, đánh số `T.1`–`T.25`; rebuild `docs/xuong/index.html`.
- **CI:** 2 bài "cảnh trong Xưởng" xanh; bài `ảnh nhỏ khớp ảnh gốc` bỏ qua khi
  `docs/assets/scene` không có ảnh gốc (CI không tải media từ kho HF).
- **Kiểm:** engine 335/335; API 624/0; `dong_bo_du_lieu.py --check` khớp.
- **Còn lại:** 25 ảnh `bc_c3_*` chờ vẽ; `xuong-anh.yml` tự tạo lại ảnh nhỏ khi có ảnh.
- **Đã push `e06a9db`** — workflow **Kiểm thử** xanh (run `50473975882`).

## 2026-12-19 (đợt 3) · Hộp thư AI + soi CI đỏ `3603d91`

- Tạo `tai-lieu/HOP-THU-AI.md` — hộp thư duy nhất Gemini ↔ OpenHands, chỉ giữ việc đang
  chờ, xong thì xoá mục. Hiện có 2 mục: CI đỏ ở `3603d91` và chờ Gemini gửi nguyên văn 3 đoạn Ch.2.
- Thêm **luật 0** vào đầu mục *QUY TẮC BÀN GIAO GEMINI ↔ OPENHANDS* trong `AGENTS.md`:
  mỗi lần vào GitHub phải đọc hộp thư trước.
- Soi run `50467591428` (workflow **Kiểm thử**, commit `3603d91`): **624 đạt, 3 hỏng**.
  Ba bài hỏng đều là ảnh: `ảnh nhỏ khớp ảnh gốc (--kiem-tra)` (mong đợi 1, nhận 0),
  `mọi ảnh truyện dùng đều có cảnh trong Xưởng ảnh` và `ảnh truyện khai mà chưa vẽ
  đều có cảnh chờ trong Xưởng` (thiếu 25 cảnh `bc_c3_*`).
- Đối chiếu run cũ `afca483`, `65c5570`, `f3ba8cb`: cũng đỏ đúng 3 bài → **không do
  `3603d91`**, là nợ nội dung Ch.3 đã ghi từ 2026-12-16.
- **Chưa sửa 3 đoạn Ch.2:** không có bản Gemini biên tập trong tin nhắn, tệp đính kèm,
  zip bàn giao hay nhánh repo. Giữ nguyên `c2_p02a`, `c2_p11`, `c2_p12`, `c3_b03`.
- Thêm mục 2 vào hộp thư: yêu cầu Gemini dán nguyên văn `c2_p02a`, `c2_p11`, `c2_p12`
  (giữ mã đoạn) để OpenHands chép vào JSON, đồng bộ, test, push.
- Soạn `tai-lieu/GUI-GEMINI-3-DOAN.md` (15.832 ký tự) gồm lời nhắn + nguyên văn 3 đoạn,
  để sếp copy gửi Gemini vì Gemini không mở được hộp thư AI.
- Đã xoá tệp tạm đó sau khi sếp copy xong; game không đọc tệp này, nội dung truyện vẫn ở `chuong2.json`.
- **Đã commit & push `09c8557`** — `[GITHUB-MAIN · ĐÃ PUSH 09c8557]`.

## 2026-12-19 (đợt 2) · REPO-02 + LORE-02: chia tools/, gộp tài liệu, bỏ Hệ Thống khỏi đặc tả

**REPO-02 — gộp tài liệu**
- `KE-HOACH-CHI-TIET.md`, `KE-HOACH-JS-PAGES.md`, `CO-2-CHUONG2.md` → `tai-lieu/luu-tru/`.
  Phần còn dùng (4 luật cứng Ch.2, 2 lối kết tử địch, sổ tay Mạc Đại Phu, quyết định
  chỉ số / số đoạn / PIC-IN-GAME) đã chép vào `tai-lieu/TRANG-THAI-DU-AN.md`.
- `GOP-Y-BAN-THAO.md` + `Y-TUONG-3-NHANH-CHUA-XAY.md` → gộp thành
  `tai-lieu/Y-TUONG-VA-GOP-Y.md` (243 dòng); bản gốc vào `tai-lieu/luu-tru/`.
- `PIC-IN-GAME-report.md`, `PROMPT-VIDEO-INTRO.md` → `tai-lieu/xuong/`.
- `TAI_LIEU_GIONG_NPC_6_MUC.md` → `tai-lieu/`; `tao_tai_lieu_giong_npc.py` ghi thẳng vào đó.

**REPO-02 — chia tools/**
- `tools/xuong/` 12 script, `tools/cot-truyen/` 17 script, `tools/ban-giao/` 6 script.
  Giữ nguyên `tools/chuong2/` và `tools/luu-tru/chuong2-cu/`.
- Mọi script bị chuyển thêm một cấp `..` khi tính gốc repo; `sys.path` cho import chéo
  trỏ về thư mục script. `game/_test_api.py` nạp 3 module `ban-giao` / `cot-truyen`
  bằng `importlib` vì tên thư mục có dấu gạch nối.
- Cập nhật đường dẫn trong `AGENTS.md`, `README.md`, `.githooks/post-commit`, 7 workflow,
  `tools_server.py`, `xuong_tu_dong.py`, `game/_test_api.py` và tài liệu đang dùng.

**LORE-02**
- `SPEC.md`: sửa 10 chỗ nhắc Hệ Thống / bàn tay vàng (người dẫn truyện, chỗ dựa, mục 5,
  game loop, sơ đồ giao diện, lộ trình). `grep -i "hệ thống|bàn tay vàng" SPEC.md` → 0.
- `AGENTS.md`: bỏ mục "HỆ THỐNG & BÍ MẬT XUYÊN KHÔNG", thay bằng "BÍ MẬT XUYÊN KHÔNG";
  bỏ định dạng `👁️‍🗨️ 【Hệ thống】`; đổi "bảng/ngăn Hệ Thống" → "bảng/ngăn Nhân vật".
  Chỉ còn dòng ghi chốt 2026-12-19.
- `docs/game/play.html`: nút + tiêu đề "Hệ Thống" → "Nhân vật"; không còn chuỗi nào.
- `game/tinh_cach.json`: thêm hồ sơ `nvc` (18 tuổi, nam, ấm, nhiệt huyết, giấu bí mật
  xuyên không, biết tính đường sống); `ghi_chu` đổi thành "NPC + nhân vật chính".
  `_test_api.py` đổi kỳ vọng thành 3 hồ sơ.

**Kiểm**
- `node game/_test_engine.js`: 335/335.
- `python3 tools/ban-giao/dong_bo_du_lieu.py --check`: khớp nguồn chuẩn.
- `python3 game/_test_api.py`: 621 đạt, 3 hỏng — 1 là "bàn giao" (chưa cập nhật nhật ký,
  xanh sau commit này), 2 là lỗi có sẵn `bc_c3_*`.
- 27/35 script chạy được `--help` hoặc import; 4 script xưởng ảnh/video không chạy vì máy
  thiếu `Pillow`, `numpy`, `scipy`, `imageio_ffmpeg`.
- Lỗi có sẵn: `kiem_cum_chuong2.py` báo `Hồng Trần` thiếu hồ sơ; `tao_chuong2.py --kiem`
  báo Ch.2 LỆCH; `sua_gia_dinh.py` assert `c2_p04_0`.
- Sửa nốt dòng chốt ở `AGENTS.md` (mục 4) để `grep -i "hệ thống|bàn tay vàng"` trên `SPEC.md` + `AGENTS.md` ra **0**. Bản ghi chốt vẫn nằm ở `tai-lieu/TRANG-THAI-DU-AN.md`.
- **Đã commit & push `44466e5`** lên `main` — `[GITHUB-MAIN · ĐÃ PUSH 44466e5]`.

## 2026-12-19 · Nhận bàn giao Gemini: Chương 1 sạch Hệ Thống, dọn 1 trang test

- Sếp giao 5 tệp trong `ban-giao-game-hong-duc-lam.zip`. Đã chép `chuong1.json`
  (45/45 đoạn) vào `game/chapters/` rồi chạy `tools/dong_bo_du_lieu.py`;
  `--check` báo "Dữ liệu chương đã đồng bộ".
- File bàn giao **thiếu khối `ket`** cuối chương. Đã giữ lại khối `ket` từ bản cũ
  (khối này không chứa Hệ Thống) để màn kết Chương 1 còn lời kết và `chuong_sau = 2`;
  toàn bộ 45 đoạn vẫn là bản viết lại của Gemini.
- Đặt `BAN-DO-DU-AN.md` ở gốc; `GIAO-TIEP-GEMINI-OPENHANDS.md`,
  `TRANG-THAI-DU-AN.md`, `HUONG-DAN-RA-SOAT-CHUONG-2-3.md` vào `tai-lieu/`.
  Dán khối 6 quy tắc Gemini ↔ OpenHands vào đầu `AGENTS.md` (dòng 8).
- Xoá đúng `docs/game/thu-chuong2-7k3m9q.html`; kiểm lại 6 link bảo vệ vẫn còn.
- Quét Ch.2 (28 đoạn): 0 Hệ Thống, 3 đoạn nhiều gạch ngang — `c2_p02a` (42),
  `c2_p11` (13), `c2_p12` (9). Quét Ch.3 (25 đoạn): `c3_p01` thiếu cách sau dấu chấm
  và lệch ngôi "ngươi"; thêm nghi vấn `c3_b03` ("ngươi" phiếm chỉ).
- Sửa 1 bài thử theo bản viết lại: `c1_p13` giờ dùng "chẳng phải vì khế ước" →
  regex nhận cả "không/chẳng".
- Sửa `c3_p01` Chương 3: `lưng.Bước` → `lưng. Bước`, `chờ ngươi bước tiếp` →
  `chờ ta bước tiếp`. Quét lại Ch.3 chỉ còn nghi vấn `c3_b03` ("ngươi" phiếm chỉ).
- Sửa chú thích Tuyết Cơ ở `docs/game/ai.js` dòng 223–225 và docstring tương ứng
  trong `game/ai.py` theo hồ sơ 2026-12-06.
- `tools/dong_bo_du_lieu.py` trước đây chỉ chép Ch.1–2 → thêm `chuong3.json` vào
  `CAP`; `--check` giờ kiểm cả Ch.3, `docs/game/du-lieu/chuong3.json` khớp nguồn.
- Kiểm: `node game/_test_engine.js` 335/335; `game/_test_api.py` 622 đạt, 2 hỏng
  còn lại là lỗi có sẵn từ commit Chương 3 (25 cảnh `bc_c3_*` chưa có thẻ Xưởng ảnh).
- **Đã commit & push `65c5570`** lên `main` — `[GITHUB-MAIN · ĐÃ PUSH 65c5570]`.

## 2026-12-16 (tiếp 9) · Xưởng ảnh/video: bấm "Kiểm tra" hết 404

Người dùng báo: vào Xưởng ảnh bấm "🔄 Kiểm tra" thì báo không tìm thấy ảnh. Nguyên
nhân: trang vẫn hỏi git — `api.github.com/.../contents/docs/assets/scene/<tệp>` rồi
dựng ảnh từ `raw.githubusercontent.com` — trong khi từ bản chuyển kho (16-12) thư
mục đó **chỉ còn `.gitkeep`**. Mọi ảnh vì thế trả 404, trang hiểu thành "chưa có".

Đo thật: `bc_c2_p10b_thua.jpg`, `nv_chinh_mau.jpg`, `vt_ngoc_cot_mau.jpg`… GitHub
Contents API 404, raw 404, kho Hugging Face 200. Xưởng video dính y hệt
(`docs/assets/video/` cũng rỗng). Xưởng âm thanh thì đã sửa từ trước nên không sao.

Cách sửa: cả hai Xưởng giờ đọc `docs/assets/tai-san-co-gi.json` (`cache:'no-store'`,
kèm `?v=`), dựng URL bằng `taiSan()` — cùng đường với Xưởng âm thanh. Ảnh giao diện
(`ui/`) nằm trong repo nên kiểm bằng HEAD cục bộ và xem trực tiếp `../assets/ui/…`.

- Danh mục có thêm `bam`: dấu nội dung từng tệp (sha256[:10]). Xưởng gắn vào `?v=`
  nên thay ảnh là thấy bản mới ngay, và so dấu để biết ảnh vừa gửi đã lên chưa.
  `day_len_hf.py` ghi dấu lúc đẩy; 248 tệp cũ đã lấy dấu từ API danh sách của kho.
- Mở trang là chỉnh nhãn ✅/⬜ theo danh mục thật, khỏi bấm từng thẻ.

Workflow: `xuong-anh.yml` và `nen-video.yml` mang đúng hai lỗi đã sửa cho Xưởng âm
thanh (token `${ secrets.HF_TOKEN }` thiếu ngoặc, thiếu `pip install huggingface_hub`)
→ sửa cả hai, và thêm bước dựng lại Xưởng **sau** khi đẩy kho để trạng thái khớp
danh mục mới. `tao_anh_nho.py` vẫn chạy trước bước đẩy nên ảnh nhỏ `scene/nho/` lên
kho cùng lượt.

Kiểm bằng trình duyệt thật (chromium headless, iframe 390px): bấm Kiểm tra ở thẻ
`bc_tan_xa_sang` → `…/resolve/main/scene/bc_tan_xa_sang.jpg?v=179a646239`, ảnh tải
được 900×1200; thẻ ảnh giao diện `bg-main` → `../assets/ui/bg-main.jpg` 820×1457;
tệp không có trong danh mục → báo "chưa có" đúng.

## 2026-12-16 (tiếp 8) · Tệp kẹt 30 phút: workflow chết ở bước đẩy kho

Người dùng gửi `c2_p02b_binh_minh` lúc 15:08, đợi 30 phút không thấy lên. Hai lượt
chạy `xuong-am` (15:08) đều đỏ, cùng một bước: **Đẩy tài nguyên mới lên Hugging Face**.
Hai lỗi chồng nhau trong workflow:

1. `HF_TOKEN: ${ secrets.HF_TOKEN }` — **một ngoặc** thay vì `${{ }}`. GitHub không
   hiểu biểu thức nên truyền nguyên chuỗi `${ secrets.HF_TOKEN }` làm token; phép
   kiểm `-z` thấy "có" nên vượt qua, tới lúc xác thực mới hỏng.
2. Thiếu `pip install huggingface_hub` → `day_len_hf.py` chết ngay
   `ModuleNotFoundError`, chưa kịp gọi mạng.

Hậu quả: bot xử lý xong, ghi danh mục, nhưng chết trước bước đẩy kho nên không
commit gì; tệp nằm lại ở nhánh tạm `kho-tam-mxq9mhsp-z7cv`.

Đã sửa và chạy lại: dựng nhánh `kho-tam-lai-binh-minh` từ `main` (bản workflow đã
sửa) chứa đúng tệp kẹt, đẩy lên → bot chạy xanh tới hết, tệp lên kho
(`am/c2_p02b_binh_minh.mp3`, 200), commit `ae48346` cập nhật `danh-sach.json` (48
mục) + `tai-san-co-gi.json` (49 tệp tiếng) + sinh lại trang. Trang live: 45 thẻ
"đã có", cả 45 phát từ kho. Đã xoá 3 nhánh tạm.

Lỗi thứ ba phát hiện thêm: `xu_ly_am.py` ghi bản đã xử lý ra **cả** `assets/am/` ở
gốc repo, thư mục này chưa bị ignore nên bước Commit của bot nuốt mp3 vào lịch sử
(4 tệp). Đã thêm `assets/am/*` vào `.gitignore` và bỏ theo dõi.

`ghep-video.yml` có y nguyên lỗi token + thiếu thư viện → sửa luôn.

## 2026-12-16 (tiếp 7) · Xưởng âm thanh: 44 thẻ "đã có" phát ra lỗi 404

Người dùng báo: tiếng đã úp trong Xưởng âm thanh lại báo lỗi. Truy ra: trang sinh
ra `<audio>` rỗng, rồi **lúc chạy** mới ghép `../assets/am/<file>` (hàm `datNgheSan`).
Sau khi media chuyển lên Hugging Face thì `docs/assets/am/` chỉ còn `.gitkeep` →
mọi thẻ có tiếng đều 404, Safari hiện "không phát được".

Số liệu: 70 cảnh có nút nghe, 44 cảnh có bản thu (47 mục trong `danh-sach.json`,
3 mục là nhóm `nui/san/tran`), 26 cảnh chưa từng có bản thu. Cả 44 cảnh đều lỗi;
26 cảnh kia cũng hiện sai (thẻ bảo "chưa có" nhưng vẫn có nút phát rỗng).

Sửa tận gốc ở bộ sinh, không vá HTML (HTML bị sinh lại mỗi lần bot chạy):
- `game/xuong_am.js`: thêm `duongAm()` lấy đường dẫn qua `danh-sach.json` +
  `taiSan()`, và `napDanhSachAm()` đối chiếu từng thẻ với danh mục — có thì trỏ
  lên kho, không có thì ẩn nút phát và ghi "chưa có". Trạng thái thẻ không còn
  tin dấu "đã có" đóng cứng lúc sinh trang.
- Nút 🔄 Kiểm tra và vòng theo dõi sau khi gửi cũng đọc kho thay vì tìm file
  trong repo (file đó không còn được commit nên luôn 404).
- `game/tao_xuong_am.py`: nạp `../assets/tai-san.js` trước JS của Xưởng.

Xưởng **ảnh** và Xưởng **video** KHÔNG bị: hai trang đó nhúng thẳng URL kho lúc
sinh trang (0 đường dẫn cục bộ). Thêm 4 bài test canh để lỗi này không tái diễn
(trang phải nạp `tai-san.js`, phải dùng `duongAm()`, phải đọc `danh-sach.json`,
và Xưởng video không được trỏ tệp cục bộ).

## 2026-12-16 (tiếp 6) · Chốt 10 tu vi/ngày: lên tầng 6 đúng 3 349 ngày

Anh chốt: giữ khung 8–10 năm cho Luyện Khí 1→6, nên đả tọa phải cho **10 tu
vi/ngày** với nhân vật khởi đầu. Gốc lỗi: `TL_TU_VI_DA_TOA` vốn đã là 10 nhưng
`_lam_tron(TL_TU_VI_DA_TOA * lc["he_so"])` nhân thêm ×0,6 của Ngũ Hành Tạp Linh
Căn, ra 6. Hai chú thích (Python và JS) đều đã ghi "10 tu vi/ngày … 3 350 ngày"
trong khi code chạy 6 — chú thích đúng ý, code sai.

Sửa: `TL_TU_VI_DA_TOA` nay là mức của **linh căn khởi đầu**, chia cho hệ số khởi
đầu để lấy mốc chuẩn (`_tu_vi_da_toa()` trong `engine.py`, `_tu_vi_da_toa()` trong
`docs/game/engine.js`, dùng chung cho cả đả tọa và bế quan). Tỉ lệ giữa các linh
căn không đổi: tạp 10, chân 18, địa 25, thiên 33 tu vi/ngày.

Đo lại: 33 500 tu vi ÷ 10 = **3 349 ngày (~9,3 năm)**, đúng khung đã chốt. Săn yêu
thú **giữ nguyên thưởng** — không cần săn 60 ngày lên tầng 2 vì trần 60 ngày đã
bỏ; săn là đường lấy nguyên liệu và tu vi đều, lên tầng là việc của đả tọa.

Chú thích cũ trong `engine.py` ("35 mỗi ngày … 30 ngày lên tầng 6, mốc 992") đã
xoá — nó sai từ lúc bảng mốc nới lên 2 800…11 500. Test cập nhật theo: engine
**335/335**, API **602/602**.

## 2026-12-16 (tiếp 5) · 31 bài test cân bằng đỏ: cập nhật theo số liệu mới

Không sửa một thông số cân bằng nào của game. Sửa test cho khớp thực tế, và chỉ
chỗ nào số liệu mới cho thấy trải nghiệm đã khác hẳn thì ghi lại để anh quyết.

Đã khớp lại:
- Yêu thú: 17 con (5 thường, 6 tinh anh, 6 yêu vương), không còn 10/5/3/2.
- Trục sức mạnh nay là `bac` (1→13) chứ không phải `hang`: yêu vương bậc 5 (110
  máu) không còn trâu hơn tinh anh bậc 8 (142 máu). Bài kiểm đổi thành "máu không
  giảm khi bậc tăng" + "trung bình yêu vương nặng hơn tinh anh".
- Máu tà tu tầng 8: 810 → **990**.
- Đả tọa: thực nhận chỉ **6 tu vi/ngày** vì `TL_TU_VI_DA_TOA = 10` còn bị nhân
  tiếp ×0,6 của Ngũ Hành Tạp Linh Căn → 33 500 tu vi mất 5 583 ngày. (Đã chốt sửa
  lại ngay sau mục này, xem "Chốt 10 tu vi/ngày".)
- Luyện đan từ chương 2 trả bằng **linh thạch** (4), không phải bạc.
- Linh thạch rơi theo từng con: 1–5, yêu vương rơi nhiều hơn (bản cũ mọi con đều 1).
- Bài "bạo kích": hàm ngẫu nhiên trả 0,0 cho cả ba lần gọi thì đòn đầu bị NÉ
  (sát thương 0) — nay truyền dãy 0,99 / 0,5 / 0,0 đúng thứ tự né → dao động →
  bạo kích.
- Bài "rơi pháp bảo": tỉ lệ thật 9%/trận nên 80 trận vẫn có lúc không rơi; ghim
  100% trong lúc kiểm rồi trả lại, để bài test không đỏ vì xui.
- Bài "tầng 6 + đồ thượng thắng 65-90%": cách dựng cũ gán thẳng `canh_gioi` nên
  chỉ số vẫn ở mức tầng 1 → tỉ lệ ra **0%**, test tự lừa mình. Nay lên tầng thật
  bằng `_thang_cap` rồi mới đo: **56%**.

Kết quả: `_test_engine.js` **335/335 đạt**, `_test_api.py` **602 đạt, 0 hỏng**.

Hai chỗ số liệu mới đáng để anh xem lại (em KHÔNG tự sửa) — anh đã chốt ngay sau
đó, xem mục "Chốt 10 tu vi/ngày" bên dưới.

## 2026-12-16 (tiếp 4) · Bot đẩy thẳng lên kho; một lượt deploy lỗi tạm

Thử đường `--chi` của bot bằng chính workflow (chạy tay với `chi=am`): chạy xong,
danh mục vẫn 247 tệp, không mất mục nào — đường dùng cho bot đã đúng.

Deploy `2d3f12a` hỏng hai lượt ở `actions/deploy-pages@v4`: "Fetching artifact
metadata failed" dù artifact `github-pages` đã upload xong (4 MB, ID 16984808315),
Pages/Actions đều báo operational. Đẩy lại bằng `workflow_dispatch` thì xanh —
lỗi phía GitHub, không phải phía mình. Bài học: deploy hỏng kiểu "không thấy
artifact" thì chạy lại workflow, đừng đi sửa nội dung.

Bản `docs/xuong/index.html` trong `2d3f12a` ghi sai "đã có 8/81 ảnh" (lúc dựng,
danh mục đọc ra rỗng nên chỉ còn 8 ảnh `ui/` có sẵn trên đĩa). Lượt workflow sau
dựng lại đúng 81/81 và commit đè lên. Từ nay `co_gi()` là nguồn duy nhất, đã kiểm
lại trên máy không còn tệp nào: 81/81.

## 2026-12-16 (tiếp 3) · Tài nguyên nặng đã sang Hugging Face, docs/ còn 5,6 MB

Đẩy xong: 231 tệp / 51,6 MB lên `namvung777/hong-duc-tu-tien-assets` (Dataset công
khai). Gốc ghi trong `docs/assets/tai-san.js`:
`https://huggingface.co/datasets/namvung777/hong-duc-tu-tien-assets/resolve/main/`.

Kiểm link thật, không phải kiểm mẫu: **cả 247 tệp trong danh mục đều trả 206**
(kèm `accept-ranges: bytes`), ba mẫu kiểm đủ kiểu nội dung — `image/jpeg`,
`video/mp4`, `audio/mpeg`. Hugging Face trả 302 sang CDN `us.gcp.cdn.hf.co`; đầu
cuối CDN gửi `access-control-allow-origin: *` nên `fetch()` từ trang GitHub Pages
đọc được. Range 0-1023 trả đúng 1024 byte, `content-range: bytes 0-1023/14222573`
— Safari iOS tua video được.

Trong trình duyệt (Chromium headless, khung 390×844, tải từ gốc HF thật): ảnh cảnh
300×400 nạp được, tiếng 200 / 120 729 byte, 12/12 ảnh lấy từ trang Xưởng nạp được,
0 lỗi JS. Riêng `loadedmetadata` của video không bắn — vì Chromium mã nguồn mở
không giải mã H.264 (tệp là `avc1`+`mp4a`); Safari giải mã sẵn, và Range đã kiểm
riêng nên đây là giới hạn của Chromium, không phải của kho.

Xoá khỏi repo: 222 tệp (scene 18 MB, video 22 MB, am 5 MB). `docs/` từ 55 MB còn
**5,6 MB**. Giữ lại cục bộ: `ui/` 1,4 MB và `bia.jpg` 2,2 MB (CSS trỏ thẳng, để
nguyên cho khỏi FOUC), `am/danh-sach.json`, `library/index.json`.

Đổi theo để không phụ thuộc tệp cục bộ:
- `game/tai_san.py`: `danh_muc()` + `co_gi()` — "có tệp" = có cục bộ HOẶC có
  trong `docs/assets/tai-san-co-gi.json` (247 mục).
- `tools_server.py`, `tools/xuong_video.py`, `tools/build_xuong.py`: ba Xưởng xét
  `co_gi()` thay vì `os.path.isfile` — nếu không thì xoá media là cả ba báo thiếu.
- `game/ghi_danh_sach_am.py`: giữ mục cũ trong `danh-sach.json` (đã có `v` để
  chống cache) cho tệp không còn cục bộ.
- `.gitignore`: chặn `scene/`, `video/`, `am/*.mp3` quay lại repo.
- Bot Xưởng (`xuong-anh`, `xuong-am`, `nen-video`, `ghep-video`): thêm bước đẩy
  `--chi` lên kho TRƯỚC khi dọn hộp nhận/commit; thiếu token thì dừng, hộp nhận
  còn nguyên tệp. `docs/xuong-video/xem-truoc.mp4` (4,7 MB) dời vào
  `assets/video/` và trỏ qua `duong_tai_san()`.
- Test: danh sách ảnh/tiếng lấy từ danh mục thay vì `os.listdir` (bài "mỗi ảnh
  cảnh có đúng một ảnh nhỏ", "ảnh tán tu đã xoá hết" — nay kiểm cả trên kho,
  "ảnh khai mà chưa vẽ"). Bài so dung lượng ảnh nhỏ/ảnh gốc bỏ qua khi không còn
  tệp cục bộ.

Test sau khi xoá: `_test_api.py` **583 đạt, 17 hỏng** — đúng 17 bài cân bằng cũ
(10 yêu thú, 3 tinh anh, 2 yêu vương, tầng 6, máu boss, luyện đan, rơi đồ, bạo
kích) cộng bài bàn giao (sẽ xanh sau khi ghi nhật ký này). `_test_engine.js`
321/14, không đổi.

## 2026-12-16 (tiếp 2) · Thêm workflow đẩy tài nguyên; secret vẫn thiếu

`.github/workflows/day-hf.yml` (chạy tay, `workflow_dispatch`): kiểm secret →
đẩy Dataset → kiểm `resolve/main` → ghi gốc vào `tai-san.js` → sinh lại ba trang
Xưởng → commit. Không xoá tài nguyên khỏi repo.

Chạy thử một lượt để dò secret: dừng ngay ở bước "Kiểm secret" — **repo GitHub
cũng chưa có `HF_TOKEN`**, không chỉ máy này. Nên cả hai đường đều chưa đẩy được.

`tools/day_len_hf.py`: thêm `--chi` (chỉ đẩy `am`, `scene/nho`, `video`…) để bot
chỉ đẩy phần mới, và ghi `docs/assets/tai-san-co-gi.json` làm danh mục tệp đã có
trên kho (bước sau, khi xoá media khỏi repo, Xưởng phải dựa vào danh mục này chứ
không dựa vào tệp cục bộ nữa).

Còn tồn: workflow "Kiểm thử" đang đỏ từ trước (f2f1419, beeccc0, 7a10ab0…), do
14 bài engine + 17 bài API hỏng — toàn bài cân bằng/số liệu, không liên quan tài
nguyên. Trang live: `/`, `/game/play.html`, ba Xưởng, `/assets/tai-san.js` đều 200.

## 2026-12-16 (tiếp) · Xoá `docs/play.html` bản cũ; token HF chưa vào được máy

`docs/play.html` (227 KB) là bản game cũ, không còn ai trỏ tới: trang chủ chuyển
sang `game/play.html`, `game_server.py` phục vụ `/game` từ `docs/game/play.html`,
không workflow/test nào nhắc tới tệp cũ. Đã xoá.

Token: anh báo đã thêm secret `HF_TOKEN`, nhưng trong máy này biến rỗng — đo lại
thì `geminikey` (secret có từ trước) vẫn vào bình thường (53 ký tự), còn `HF_TOKEN`
và 9 tên gần giống đều rỗng, `env` cũng không có biến nào chứa "HF". Nghĩa là
secret chưa được lưu vào đúng chỗ runtime đọc, chứ không phải em gõ sai. Chưa đẩy
được tệp nào lên Hugging Face, nên **chưa xoá media** và **chưa đổi bot**.

Test sau khi xoá tệp: `_test_api.py` 584/17, `_test_engine.js` 321/14, dữ liệu
chương đồng bộ — y như trước.

## 2026-12-16 · Chuẩn bị chuyển tài nguyên nặng sang Hugging Face Dataset

Đo trước khi làm: repo 90 MB (`.git` 77 MB pack), `docs/` 55 MB, riêng
`docs/assets/` **46,9 MB / 230 tệp** (scene 18 MB, video 22 MB, am 4,8 MB,
ui 1,4 MB, bia.jpg 2,2 MB). Chưa gần trần 1 GB, nhưng mỗi lần deploy Pages phải
đăng lại cả 55 MB nên chậm — đó mới là cái đáng sửa.

Đã dựng đường dẫn tài nguyên dùng chung, một chỗ duy nhất:

- `docs/assets/tai-san.js`: `window.TAI_SAN_GOC` + `taiSan("..\/assets/…")`.
  Gốc rỗng thì trả nguyên đường dẫn cũ, nên chưa đổi gì trên trang đang chạy.
- `game/tai_san.py`: đọc lại đúng dòng đó cho các trang sinh tự động.
- Đã nối vào `docs/game/play.html` (ảnh cảnh, ảnh nhân vật, tiếng cảnh, video
  intro + poster), Xưởng ảnh, Xưởng âm thanh, Xưởng video.
- `tools/day_len_hf.py`: đẩy `scene/ ui/ video/ am/ library/ bia.jpg` lên Dataset
  giữ nguyên cấu trúc; `--thu` chỉ liệt kê (230 tệp, 46,9 MB); `--goc <url>` ghi
  địa chỉ gốc; sau khi đẩy thì tự kiểm `resolve/main` (mã trả về, content-type,
  CORS, Range) và tự ghi gốc. Token chỉ đọc từ `HF_TOKEN`, không nằm trong repo.

Giữ cục bộ (cố ý): `docs/assets/ui/`, `bia.jpg`, `video/v14_nen_tieu_de.jpg` —
ba thứ này nằm trong CSS `url()`, không đổi được bằng JS; `am/danh-sach.json` và
`anh-phien-ban.json` cũng để cục bộ vì là danh mục nhỏ, phải tươi.

Đo: dựng một gốc giả (máy chủ nội bộ có CORS, phục vụ `docs/assets`), đặt
`TAI_SAN_GOC` vào đó rồi mở `game/play.html` trong Chromium: ảnh cảnh tải được
(300 px), `fetch` tiếng trả 200 đủ 120 729 byte, 0 lỗi JS; ba trang Xưởng sinh ra
70 + 15 + 8 chỗ trỏ về gốc giả, không còn đường dẫn `../assets/scene|video|am`
nào sót. Trả gốc về rỗng thì trang sinh lại **giống hệt** bản cũ (không đổi gì).

Test: `_test_api.py` **584 đạt / 17 hỏng** (đúng 17 lỗi cân bằng có sẵn),
`_test_engine.js` **321/14** (y như trước khi sửa), `dong_bo_du_lieu.py --check`
báo đồng bộ. Hai test soi `play.html` được cập nhật theo dạng mới
(`coV(taiSan(...))`), vẫn giữ ý cũ: ảnh cuối cùng phải là bản gốc 900 px.

**Chưa làm được**: chưa có tên tài khoản HF và token Write (đề bài để chỗ trống),
nên chưa đẩy, chưa kiểm CORS/Range thật, và **chưa xoá tệp nặng** khỏi `docs/`.
Xoá tệp khỏi cây làm việc không thu nhỏ `.git` (77 MB pack) — muốn nhỏ thật thì
phải viết lại lịch sử, việc đó phải hỏi trước.

## 2026-12-15 · Gửi 242 KB báo lỗi: bot chạy xong, Pages deploy hỏng

Người dùng gửi `Ancient-Courtyard-Approved-Final-10s.mp3` (242 KB) cho
`c2_p01_roi_mon`, trang báo "⏳ Lâu hơn thường lệ. Bản mới CHƯA thấy trên trang."

- **File ĐÃ vào main**: `docs/assets/am/c2_p01_roi_mon.mp3`, commit 07f4e94, lượt chạy
  49559732035 job `xu-ly` **success**. Không phải lỗi mạng của máy, cũng không phải
  mã trang sai.
- **Bệnh thật: job `deploy` hỏng** — `Fetching artifact metadata failed` /
  `No artifacts named "github-pages"` (API artifact phía GitHub), thử 3 lượt vẫn hỏng,
  nên trang vẫn là bản cũ. Đo: `GET /assets/am/c2_p01_roi_mon.mp3` = **404** dù file
  có trong main.
- **Hai lỗi phụ**: (1) mỗi lần gửi sinh 2 push (file rồi `_xong.json`) nên 2 lượt
  chạy; lượt đầu xoá nhánh, lượt sau `git fetch` nhánh đã mất → đỏ oan. (2) 25 nhánh
  `kho-tam-*` rác tích lại vì lượt hỏng không chạy bước xoá nhánh.
- **Sửa**: checkout nhánh tạm `continue-on-error` + bước giải thích khi nhánh đã bị
  xoá; `upload-pages-artifact` v3 → **v4**; 3 lượt deploy hỏng thì
  `gh workflow run pages.yml` đẩy hộ (thêm quyền `actions: write`); bước dọn nhánh
  tạm quá 3 giờ chạy `always()`; trang chờ **20 lượt (5 phút)** thay vì 10, hết lượt
  thì hỏi thẳng repo xem bot đã commit chưa để báo đúng bệnh.
- **Dọn**: xoá 25 nhánh `kho-tam-*` rác.

Đo: hai nhánh thông báo mới chạy đúng (Chromium, `fetch` giả + thời gian ảo):
"⚠️ Bot đã ghép xong nhưng trang chưa cập nhật (deploy chậm)…" khi repo đã có file, và
"⏳ Lâu hơn thường lệ, bot chưa đưa bản mới lên…" khi repo chưa có.

## 2026-12-15 · Gửi .mp3 không được — thêm đuôi tệp cho iOS và tem bản sinh

Người dùng báo "không thể up file .mp3" sau khi ô chọn file đã có.

- **Chạy lại toàn bộ luồng gửi** trong Chromium, thay `fetch` bằng hàm giả để không
  tạo nhánh thật: chọn mp3 → `GET /git/ref/heads/main` → `POST /git/refs` →
  `PUT xuong-am-inbox/<mã>/<mã>.mp3` → `PUT xuong-am-inbox/_xong.json` → hiện
  "✅ Đã gửi. Bot cắt/nén rồi đưa vào game". **Mã trang không sai.**
- **Ba nghi phạm phía máy người dùng**: (a) Safari còn giữ trang cũ trong bộ nhớ đệm
  (Pages cho giữ 10 phút) — bản cũ **không có** ô chọn file; (b) chưa dán token nên
  bấm Gửi chỉ ra câu cảnh báo; (c) iOS làm mờ tệp khi `accept` chỉ ghi `audio/*`.
- **Sửa**: `accept` thêm đuôi cụ thể `.mp3,.wav,.m4a,.aac,.ogg,.flac,.mp4,.mov,.webm`;
  footer in **tem bản sinh** lấy mtime mới nhất của 6 tệp nguồn, để nhìn một cái là
  biết đang xem bản mới hay bản trong bộ nhớ đệm.

Đo: trang 412 676 byte, 70 ô chọn, tem hiện "Bản sinh từ nguồn cập nhật 15/12/2026
13:47"; `python3 game/_test_api.py` **585 đạt / 16 hỏng** (16 lỗi cân bằng có sẵn).

## 2026-12-15 · Xưởng âm thanh không có ô chọn file — chỉ còn nút Gửi

Người dùng báo "không thấy chỗ bấm úp". Đúng: trong mỗi thẻ cảnh chỉ có hai nút
📤 Gửi / 🔄 Kiểm tra, **không có ô chọn file nào**. Bấm Gửi thì trang báo "Chạm ô
chọn file ở trên trước" — mà ô đó không tồn tại.

- **Nguyên nhân**: `the_canh()` trong `game/tao_xuong_am.py` mất khối
  `<label class="tha-am"><input type="file" data-chon>`; CSS `.tha-am`/`.thanh` và
  JS `hop.querySelector('[data-chon]')` vẫn còn nhưng không có phần tử nào để bắt.
  Đo: `type="file"` trong trang sinh ra = **0**; `data-chon` chỉ xuất hiện 1 lần, ở
  chính mã JS. Lỗi có từ trước (bản 9b4a758 cũng 0), chỉ lộ ra khi trang được sinh
  lại đúng từ mẫu thay vì bản dán tay.
- **Sửa**: trả lại vùng chạm `.tha-am` bọc `<input type="file" data-chon
  accept="audio/*,video/*">`, thêm thanh tiến độ `data-thanh`/`data-ruot`, và để nút
  Gửi **tắt** cho tới khi chọn file (trước đây bấm vào chỉ ra câu cảnh báo).
- **Canh**: `game/_test_api.py` thêm 2 check — thẻ cảnh nào cũng có `data-chon`, và
  ô đó nằm trong vùng chạm `.tha-am`.
- **Dọn**: tệp thử `docs/xuong-am/_thu_kt.html` lỡ lọt vào commit fb2b95f, đã bỏ ở
  commit d178d84. Từ nay dựng trang thử trong `/tmp` rồi trỏ `<base>`, không đặt
  trong `docs/`.

Đo trên Chromium (iframe 390 px, chọn file thật bằng `DataTransfer`): 70 ô chọn
(1/thẻ); chạm vùng chạm → click tới được input (`true`); chọn file xong: nút Gửi từ
**tắt → bật**, chữ đổi thành tên file + số MB, `co-file` bật, dòng trạng thái "Đã
chọn file…", `hop._tep` giữ đúng tệp. `python3 game/_test_api.py` **584 đạt / 16
hỏng** (16 lỗi cân bằng có sẵn).

## 2026-12-15 · Prompt tiếng Chương 2 viết lại theo khuôn Chương 1 · đưa 28 cảnh vào nguồn sinh trang

Bối cảnh: 28 thẻ Chương 2 trong Xưởng âm thanh là **bản dán tay vào HTML** (commit
58d1e77), prompt là danh sách từ khoá ngăn bằng dấu phẩy, không có câu thoại nào.

- **Viết lại 28 prompt** trong `game/prompt_am_ch2.py` (mới), đúng khuôn bốn phần của
  Chương 1: mở bằng "N-second …", tả liền mạch có gần/xa, 1–2 câu thoại tiếng Hoa
  trong 「」 lấy từ chính đoạn truyện, kèm tuổi + giới + chất giọng theo
  `game/GIONG_NPC.md`, chốt bằng thẻ chất âm riêng cảnh. Đo: **279–417 ký tự** (trần
  450), **28/28** mở bằng số giây, **28/28** có 「」, **0** lần "xianxia" và "no vocals"
  (bản cũ: 16 và 2).
- **Đưa cảnh vào nguồn**: `game/du_lieu_am_ch2.py` (mới) khai 28 cảnh (mã, tên, đề mục,
  ảnh, từ khoá, mô tả, số giây) + `CHUONG`/`NHOM_CH2`; `game/du_lieu_am.py` gộp `MOI_CH2`
  và thêm `CHUONG` (2 chương); `game/prompt_am.py` gọi `PROMPT.update(PROMPT_CH2)`
  trước bộ lọc cảnh-còn-thật. Giữ thời lượng cũ: **15 cảnh 10 giây, 13 cảnh 6 giây**.
- **Sinh trang theo chương**: `game/tao_xuong_am.py` nay tự dựng khối gấp/mở
  `<details class="chuong">`, bộ đếm "x / y đã có", mục lục hai nhóm, nút Mở/Thu gọn
  tất cả, thanh "cảnh chưa có tiếng", kèm CSS và JS tương ứng. Trước đây mấy thứ này
  chỉ tồn tại trong HTML dán tay nên lần sinh sau là mất.
- **Vì sao phải đưa vào nguồn**: workflow `xuong-am.yml` chạy `python3
  game/tao_xuong_am.py` sau **mỗi** lần gửi file tiếng. Đo trước khi sửa: chạy lại
  script, trang còn **0** thẻ ch2 (84 = 42 cảnh × 2) — lần gửi tiếng kế tiếp là mất
  sạch 28 thẻ, cả ô prompt lẫn ô gửi file.
- **Canh để không lặp**: `game/_test_api.py` thêm 5 check — trang sinh đủ mọi cảnh
  trong nguồn, trang không có thẻ cảnh ngoài nguồn, prompt mở bằng số giây, cảnh
  Chương 2 có 「」, không prompt nào quá 450 ký tự.

Đo: trang **70 thẻ** (140 `data-ma`), đánh số **1→70 liên tục**, 2 khối chương đếm
"41 / 42" và "0 / 28"; 28 thẻ ch2 có ảnh + khối cốt truyện + prompt; iframe 390 px:
`clientWidth = scrollWidth = 390`, **không** phần tử nào tràn; `python3
game/_test_api.py` **582 đạt / 17 hỏng** — 16 hỏng y hệt bản gốc 9b4a758 (đo trên
worktree sạch: 578/16), 1 hỏng là khối bàn giao lúc chưa ghi sổ; `node
game/_test_engine.js` **321/14**, giống bản gốc.

Ghi chú: trang sinh lại lấy đoạn truyện hiện tại của `chuong1.json` — **1/42** khối
cốt truyện chương 1 khác bản cũ (bản cũ sinh từ JSON trước commit 2aa996d).

## 2026-12-13 · Tuổi đứng yên ở lưu cũ · thọ nguyên không tăng khi đột phá · log Auto mỗi dòng một ký tự

Ba lỗi báo sau khi chơi thử bản "thời gian = tuổi + thọ nguyên".

- **Tuổi đứng yên**: `state.tuoi` chỉ được cộng trong `_tl_ghi`, nên bản lưu cũ (đã tu
  1800 ngày mà `tuoi` vẫn 16) không bao giờ đuổi kịp. Nay tuổi **suy ra** từ số ngày:
  `_tuoi_chinh_xac(state) = TUOI_DAU + ngay_da_dung / 360`; `_tl()` gán lại mỗi lần đọc.
  Đo: lưu cũ 1800 ngày → tuổi **21** (trước: 16).
- **Thọ nguyên không tăng khi đột phá**: thêm bảng `THO_NGUYEN_THEO_CANH_GIOI`
  (Phàm nhân 80 · Luyện Khí 120 · Trúc Cơ 250 · Kết Đan 500 · Nguyên Anh 1000 ·
  Hóa Thần 2000). `_cap_nhat_tho_nguyen` chỉ nâng, không hạ; gọi trong `_thang_cap`
  (kèm dòng "☯ Thọ nguyên tăng: 120 → 250 năm") và trong `_tl()` để lưu cũ tự nhận mốc
  mới. Bỏ ngoại lệ "Trúc Cơ không chết vì thọ" trong `_kiem_tra_tho` — nay thọ Trúc Cơ
  là 250 năm nên không cần ngoại lệ.
- **Log Auto săn mỗi dòng một ký tự**: `autoThemLog(ds)` duyệt thẳng chuỗi, nên
  `autoThemLog("▶ Treo liên tục")` đẻ 15 dòng, mỗi dòng 1 ký tự (log 60 dòng toàn ký
  tự). Nay chuỗi được bọc thành mảng một phần tử.
- Hiển thị thống nhất một kiểu: thanh động phủ "Tuổi 17 / 120", thẻ Thân phận
  "17 / 120 năm" + "còn 103 năm", nút ngăn kéo "Tuổi 17 · còn 103 năm". Số lẻ một chữ
  số thập phân, số nguyên thì bỏ ".0" (`soNam`).
- Chạm vào `capNhatTrangThai` là hỏng cả bảng Hệ Thống nếu gọi `Engine.tl_chi_so`
  (không tồn tại — chỉ có `Engine._tl_chi_so`): nay đi qua `tuoiThoHienTai(tt)`.
  Đo: `#dTen` từ "—" thành "Thu", `#dTuoi` = "16 / 120 năm".

Đo: `node game/_test_engine.js` 335/0 · `python3 game/_test_api.py` 593/1 (chỉ khối
bàn giao lúc chưa ghi sổ) · Chromium 390×844: bế quan 1 năm → "Tuổi 17 / 120",
log 60 dòng đều là câu đầy đủ, khung log rộng 340px.

**Chưa chốt:** con số thọ theo cảnh giới (250/500/1000/2000) là mốc canon *Phàm Nhân
Tu Tiên*, người dùng chưa xác nhận — sửa một chỗ trong `THO_NGUYEN_THEO_CANH_GIOI`
(`docs/game/engine.js` và `game/engine.py`).

## 2026-12-13 · Thời gian chỉ còn TUỔI + THỌ NGUYÊN, bế quan/auto, cân bằng kinh tế

Người dùng yêu cầu: bỏ kiểu "mỗi chương 60 ngày" (cày hết là kẹt, phải sang chương
mới có ngày), chuyển sang **chỉ tính tuổi + thọ nguyên**; thêm bế quan/auto/tọa hóa;
cân bằng giá bán – tỉ lệ rơi; sửa RNG; port đồng bộ Python.

- Bỏ `NGAY_MOI_CHUONG` ở cả `engine.js` và `engine.py`. `tu_luyen.ngay_con` chỉ còn
  là số suy ra từ tuổi (`ngay_da_dung`), không chặn việc gì.
- Thêm hệ tuổi: `NGAY_MOI_NAM=360`, `TUOI_DAU=16`, thọ Luyện Khí **120 năm**.
  Hết thọ → cờ `chet`, màn `__tu_vong__` (tọa hóa), mọi việc tu luyện bị chặn
  ngay trong `_tl_kiem_tra` (kiểm thọ TRƯỚC khi trừ ngày).
- `tl_be_quan(N)`: đả tọa liên tục, tự dừng khi chạm trần chương hoặc còn ≤3 năm thọ.
  `tl_bo_qua` (lẩn tránh, nửa ngày) + `tl_auto_buoc` (một bước Auto săn, dừng khi
  sinh lực ≤30% hoặc ≤3 năm thọ) — UI chỉ đếm nhịp, luật nằm trong engine.
- Tu vi không còn kẹp ở mốc: phần dư mang sang tầng sau. Bảng `TL_TU_VI_CAN` mới
  (tầng 2 = **2800**, tầng 6 = **33500**); đả tọa **10 tu vi/ngày** ⇒ Luyện Khí
  tầng 6 mất ~3350 ngày (~9,3 năm tuổi).
- Kinh tế: bán lại 22,5% giá mua; nguyên liệu bán theo lô **10 món = 1 linh thạch**;
  pháp bảo/phù/đan bán lại được; tỉ lệ rơi theo hạng (`TL_TI_LE_ROI`: thường 30%,
  tinh anh 45%, yêu vương 9%) — không còn "đánh là chắc rơi".
- `_ngau_nhien` đổi sang murmur3 (LCG cũ chỉ rơi 6/17 món).
- Vì tu vi thú và thưởng truyện tính theo thang cũ, phải nhân lại cho khớp thang mới:
  thú ×5 (thường 60–80, tinh anh 130–150, yêu vương 475–525), tà tu ×5 (240/360/200),
  thưởng truyện chương 1: 30 → **930** (ba lần ở p11/p11b/p11c ⇒ 10 + 2790 = đúng
  mốc tầng 2 ở p12), 8 → 250. Dữ liệu sửa ở `game/chapters/chuong1.json`, chép sang
  `docs/game/du-lieu/` bằng `tools/dong_bo_du_lieu.py`.
- `play.html`: thẻ Thân phận hiện tuổi/thọ nguyên/năm còn lại; nút ngày trong ngăn kéo
  đổi thành "Tuổi N · còn M năm"; khối Auto săn + nút bế quan; màn tọa hóa.
- Test cập nhật theo cơ chế mới (`_test_api.py`, `_test_engine.js`): bỏ mọi phụ thuộc
  `ngay_con`/`NGAY_MOI_CHUONG`, kiểm tuổi/thọ, kiểm chặn khi tọa hóa, kiểm bán lô 10,
  kiểm tỉ lệ rơi 4–15%, kiểm đả tọa 3350 ngày lên tầng 6.

**Số đo:** `node game/_test_engine.js` **335 đạt / 0 hỏng** ·
`python3 game/_test_api.py` **594 đạt / 0 hỏng** ·
`python3 tools/dong_bo_du_lieu.py --check` khớp · đối chiếu hằng số Python ↔ JS
(`TL_TU_VI_CAN`, `TL_TU_VI_DA_TOA`, `TL_TI_LE_ROI`, `TL_BAN_HE_SO`, `TL_PHAM_ROI_THEO_HANG`,
`TL_YEU_THU[].tu_vi`, tuổi/thọ, đan cực phẩm 850) **khớp 11/11**.

## 2026-12-12 · Tách nhánh thua (hết máu) và nhánh rút lui ở trận c2_p10

- Trước: `tran_dau.thua` của lựa chọn solo ở `c2_p10` là `c2_p10b_thua`, nên **thua vì
  hết máu** và **bỏ trận giữa chừng** cùng rơi vào một cảnh.
- Nay dữ liệu (`game/chapters/chuong2.json`, chép sang `docs/game/du-lieu/chuong2.json`):
  `{"doi_thu":"ta_tu_tang8","thang":"c2_p10b","thua":"c2_p11b","rut_lui":"c2_p10b_thua"}`.
- `engine.js` + `engine.py` (hai bản phải khớp nhau):
  - `_bat_dau_tran` giữ `rut_lui_den` từ `cau_hinh.rut_lui`; đánh lại giữ nguyên nhánh này.
  - `tl_tran_tiep("di")`: rút lui (`rut_lui`) ưu tiên `rut_lui_den`, chưa khai mới lùi về
    `thua_den`; hết máu (`HP = 0`, `rut_lui = false`) đi `thua_den`.
  - Thông báo và nhật ký tách lời: "Ngươi rút lui — đi tiếp." / "Ngươi thua — đi tiếp…".
  - `co_the_rut` (JS) = có `thua_den` **hoặc** `rut_lui_den`; `tl_tran_rut` (Python) đi
    `rut_lui_den` trước, thiếu mới lùi về `thua_den`.
  - `kiem_chuong` kiểm thêm khoá `rut_lui` khi có khai.
- `play.html`: banner đã đúng ngữ cảnh từ trước — thắng "Đại thắng!", rút lui "Đã rút lui
  an toàn!", hết máu "Thất bại! Trọng thương…" — không phải sửa.
- Test: thêm điều kiện cho cả hai nhánh ở `_test_api.py` và `_test_engine.js`
  (hết máu → `c2_p11b`, rút lui → `c2_p10b_thua`, lời thông báo khác nhau, không mở truyện ẩn).
- `tools/tao_so_do_chuong2.py`: bảng nhánh tách 2 dòng (thua hết máu → `c2_p11b`, rút lui →
  `c2_p10b_thua`), chú thích lại; số đoạn/lựa chọn lấy động thay vì viết cứng 26/33.

## 2026-12-12 · Tách nhân vật khỏi sàn: khung trống + 2 sprite toàn thân

- Khung `docs/assets/ui/chien_dau_khung.jpg` thay bằng bản **sàn Bát Quái trống**
  (672×1451) — 2 nhân vật không còn nằm trong ảnh nền.
- Thêm 2 sprite toàn thân nền trong suốt: `nv_nguoi_choi_san.png` (770×936) và
  `nv_ta_tu_san.png` (796×817). Nhân vật giờ là phần tử DOM thật nên **lao tới và
  rung lắc được**.
- `.sprite`: `top: 38.5%`, `width: 45%`, `height: 26.5%`; `.sprite img` dùng
  `max-width/max-height: 100%`, `object-fit: contain`,
  `filter: drop-shadow(0 4px 5px rgba(20, 14, 8, 0.28))` — **bỏ** `mask-image` bầu dục
  và `mix-blend-mode: multiply` vì ảnh đã có nền trong suốt.
- `.f-ava img` giữ `object-fit: cover; object-position: 50% 18%` (avatar bán thân).
- JS lao tới/rung vẫn khoá theo `hiệp + số dòng nhật ký`, địch trễ 220ms khi cả hai
  cùng đánh; `tlManTranTruyen(t, nav)`, `hanh()`, `tlTuDanhBuoc` không đổi.
- `tools/tao_anh_nho.py`: tạo 2 ảnh nhỏ mới (78 ảnh gốc), dấu `v=b84009e092`,
  `--kiem-tra` 0 chỗ lệch.
- Kiểm: harness 23 điều kiện (CSS avatar/sprite/ảnh sprite, 2 sprite trỏ đúng tệp,
  float vẫn trong sprite, trình tự lao tới → rung, trễ 220ms, không diễn lại) + ảnh
  chụp màn hình: 2 nhân vật đứng đúng trên vòng Bát Quái của khung trống.

## 2026-12-12 · Thay 3 ảnh gốc màn chiến đấu + avatar cắt `cover`

- Nhận 3 ảnh gốc qua link Google Drive (bản đính kèm trong chat chỉ là ảnh thu nhỏ
  237×512 / 384×512, không dùng được), thay đúng chỗ:
  - `docs/assets/ui/chien_dau_khung.jpg` — khung mới 672×1451.
  - `docs/assets/scene/nv_nguoi_choi_tran.png` — avatar Hồng Đức Lâm 864×1152, nền trong suốt.
  - `docs/assets/scene/nv_ta_tu_cam_dau.png` — avatar Tà tu cầm đầu 864×1152, nền trong suốt.
- `tools/tao_anh_nho.py`: tạo lại 2 ảnh nhỏ (74 giữ nguyên), dấu phiên bản
  `v=a268ba6ac5`; `--kiem-tra` báo 0 chỗ lệch / 76 ảnh gốc.
- CSS `.tran-board .f-ava img`: `object-fit: contain; object-position: center bottom`
  → `cover` + `50% 18%`. Khung avatar trong thẻ ≈ 73×100 (tỉ lệ 0,73) gần đúng tỉ lệ
  ảnh 864×1152 (0,75) nên gần như không cắt; điểm neo 18% giữ mặt nhân vật ở nửa trên.
- Vẫn giữ việc `.sprite.mc` / `.sprite.en` không có `<img>` (sàn Bát Quái do ảnh nền vẽ).
- Ảnh chụp màn hình: 2 thẻ khớp ô vẽ trên khung mới, avatar hiện rõ, sàn chỉ còn 2 nhân
  vật của ảnh nền.

## 2026-12-12 · Trả avatar về thẻ, bỏ ảnh nhân vật ở sàn Bát Quái

- Khôi phục `.f-ava` trong `.f-card.mc` / `.f-card.en`: thẻ đầu màn lại đủ
  **Avatar + Tên + Cảnh giới + 3 thanh** Sinh Lực / Linh Lực / Thể Lực (CSS `.f-ava`,
  `.f-ava img`, `.f-top` và nhánh `.f-card.en .f-top` trả về như cũ).
- Bỏ hẳn 2 thẻ `<img>` bên trong `.sprite.mc` / `.sprite.en`: ảnh nền
  `chien_dau_khung.jpg` đã vẽ sẵn 2 nhân vật thủ thế trên sàn Bát Quái, để `<img>`
  là bị đè 2 lớp người lên nhau. Hai div `.sprite` giữ nguyên (kèm id
  `tlSpriteMc` / `tlSpriteEn`) làm mốc vị trí cho `.dmg-float` — số sát thương 4 màu
  vẫn bay đúng chỗ. Xoá luôn CSS `.sprite img` không còn dùng.
- Hiệu ứng lao tới / rung vẫn chạy trên 2 mốc `.sprite` (giờ là div rỗng) nên số sát
  thương vẫn giật theo nhịp đòn; `tlTuDanhBuoc`, `hanh()`, chữ ký `tlManTranTruyen(t, nav)`
  không đổi.
- Kiểm: harness 18 điều kiện (avatar trở lại, sprite rỗng không còn `<img>`, float vẫn
  nằm trong sprite, thứ tự lao tới → rung, trễ 220ms, không diễn lại khi vẽ lại khay)
  + ảnh chụp màn hình: sàn chỉ còn 2 nhân vật của ảnh nền, thẻ có avatar.

## 2026-12-12 · Chiến đấu: bỏ ảnh đại diện trên thẻ, thêm hiệu ứng lao tới / rung

- Hai thẻ `.f-card.mc` / `.f-card.en` bỏ hẳn khối `.f-ava`: đầu thẻ chỉ còn **Tên +
  Cảnh giới** (căn giữa) và 3 thanh Sinh Lực / Linh Lực / Thể Lực; 2 nhân vật vẫn
  đứng đối đầu ở sàn Bát Quái bên dưới. Xoá luôn CSS `.f-ava` không còn dùng.
- Trước đây lớp `lunge-r` / `lunge-l` / `shake` gắn ngay trong chuỗi HTML nên **không
  bao giờ chạy** (phần tử mới tạo đã mang sẵn transform, không có mốc để transition).
  Nay sprite có id `#tlSpriteMc` / `#tlSpriteEn` và JS trong `tlManTranTruyen(t, nav)`
  chạy theo trình tự: lao tới 150ms → bỏ lớp → rung 340ms.
  - Mình đánh (`phe` khác `dich`/`minh_nhan`, không phải `hoi_mau`): mình `lunge-r`,
    địch `shake`.
  - Địch đánh (`phe` = `dich` hoặc `minh_nhan`): địch `lunge-l`, mình `shake`; nếu cả
    hai cùng đánh trong một hiệp thì địch trễ 220ms.
  - Khoá chống lặp: `_tlDonAnimKey = hiệp + "|" + số dòng nhật ký` — mở/đóng khay
    pháp bảo vẽ lại khung mà không diễn lại đòn cũ.
- `c2_p10b`: lựa chọn 2 đổi thành "Thấy thế địch còn hung, không dám mạo hiểm theo
  lời Tuyết Cơ mà thu kiếm lùi về thế thủ" (vẫn → `c2_p11b`), sửa cả hai tệp dữ liệu.
  Sơ đồ nhánh và 2 thẻ ảnh mới trong Xưởng giữ nguyên.
- Kiểm: harness 22 điều kiện (bố cục thẻ, thứ tự lao tới → rung, trễ 220ms khi cả hai
  cùng đánh, không lặp khi vẽ lại, hồi máu không tính là đòn) + đo `getComputedStyle`
  thật trên trình duyệt: `lunge-r` → `matrix(1.04,0,0,1.04,18,0)`, `shake` → `tlHitShake`.

## 2026-12-12 · Nhận bàn giao 3 đầu việc (Ban_Giao_Ai_Agent_Github.md)

### 1. Giao diện chiến đấu cốt truyện — áp thiết kế `demo_chien_dau_v6`
- Thay toàn bộ khối CSS `.tran-*` cũ (dòng 336–687) bằng khối `.tran-board` của bản
  giao: khung `chien_dau_khung.jpg`, 2 thẻ nhân vật, 3 thanh nét mực `#inkBrushClip`
  mỗi bên, ấn tròn "Hiệp N", dải dẫn trận, 2 sprite + số sát thương bay 4 màu
  (thường trắng viền tối, bạo kích đỏ, phép xanh dương, võ kỹ vàng, hồi máu xanh lá),
  khay pháp bảo, 5 vùng bấm khớp 5 nút vẽ tay, ô nhật ký đáy khung.
- **Lệch so với bản giao (đã sửa cho khớp kiến trúc hiện tại):** bản giao viết
  `tlManTranTruyen()` không tham số, gọi `Engine._tran_view()` + `render()` toàn cục.
  Repo hiện dùng `tlManTranTruyen(t, nav)`, `st` toàn cục, `hanh()`, `Engine.tl_tran_*(st)`
  và **không có** `render()`. Nên giữ nguyên chữ ký `(t, nav)` và nối nút vào đúng
  luồng cũ — nếu dán nguyên văn thì màn chiến đấu chết (không có `render`, sai tham số).
- Khay pháp bảo gộp phẳng võ kỹ + pháp thuật + bùa + đan (bỏ 4 tab cũ) đúng thiết kế v6;
  hết trận hiện "Đi tiếp" (+ "Đánh lại" khi thua) như hành vi cũ.
- Suýt mất hàm `tlTuDanhBuoc` vì thay theo khoảng dòng — đã khôi phục nguyên văn.
- Kiểm: harness DOM 21 điều kiện (dựng khung, 6 thanh, bạo kích/phép, khay, thắng/thua,
  khoá chạy trốn, bấm nút gọi engine) + ảnh chụp màn hình thật.

### 2. Hiệu ứng nền "Vào game" — đã có sẵn, không phải làm
Repo **đã** có "Cách 1" từ trước: `.bia-khung` 2 lớp bán ảnh `bia-char-left/right`
thở lệch pha, `bia-celestial-ring` xoay 52s, `bia-qi-hand/jade` nhấp nháy, canvas
`#biaFxCanvas` 36 hạt + nghiêng theo chạm (`--px/--py`), tôn trọng
`prefers-reduced-motion`. Ảnh nền `bia.jpg` không dính chữ cứng nên giữ nguyên URL.
Chỉ kiểm lại bằng trình duyệt: bìa hiện đủ hiệu ứng, bấm "Vào game" chạy phim intro.

### 3. Vá mạch `c2_p10a` / `c2_p10b` + 2 prompt mới
- `c2_p10a` → `c2_p11a` (trước đổ về `c2_p11`).
- `c2_p10b`: giữ "Tin theo Tuyết Cơ" → `c2_p11`, thêm lựa chọn "Do dự, thu kiếm lùi về
  thế thủ" → `c2_p11b`.
- Thêm 2 đoạn `c2_p11a` (chia chiến lợi phẩm, Hàn Lập rời đi) và `c2_p11b` (trọng thương,
  ngọc cốt bùng hàn khí cứu mạng), cả hai → `c2_p12`; chương 2: 26 → **28 đoạn**.
  Sửa **cả hai** tệp `game/chapters/chuong2.json` và `docs/game/du-lieu/chuong2.json`
  (giống hệt từng byte).
- Xưởng ảnh: thêm 2 cảnh `bc_c2_p11a_chia_chien_loi`, `bc_c2_p11b_trong_thuong` vào
  `tools/xuong_chuong2.py` + nhóm `c2-co-duyen-2` → **70 cảnh**, chương 2 **28 prompt**.
- `docs/assets/library/index.json`: 74 → **76** mục (`loai: boi_canh`, `dung_o` đúng đoạn).
- Nhãn "Chương 2 (25 prompt)" trong `build_xuong.py` là số **viết cứng** (đã lệch từ
  trước) → đổi sang đếm động từ bản gộp, nay hiện đúng 42 / 28.
- Ảnh 2 cảnh mới **chưa vẽ**: game ẩn ô ảnh (có callback lỗi), Xưởng đánh dấu
  "còn thiếu" và có sẵn prompt. Test BM đổi từ "phải có tệp thật" sang "thiếu tệp thì
  phải có cảnh chờ trong Xưởng" — đúng quy ước khai trước, vẽ sau của dự án.

## 2026-12-12 · Xưởng ảnh thiếu cảnh `c2_p10` (đoạn trận đầu ở khe núi)

Sếp thấy Xưởng ảnh không có đoạn `c2_p10`. So 68 ảnh truyện dùng với 67 cảnh
Xưởng khai: thiếu đúng **một** — `bc_c2_p10_tran_a.jpg`, không thừa cảnh nào.

Nguyên nhân: Xưởng dựng từ danh sách **khai tay** `SCENES` trong
`tools/xuong_chuong2.py`, không quét thư mục. Khi viết tệp ấy, chương 2 **đã có
sẵn đúng một ảnh** là `bc_c2_p10_tran_a.jpg`, nên người viết chỉ khai prompt cho
24 đoạn còn thiếu ảnh — đoạn `c2_p10` không bao giờ được khai.

Vì sao test không bắt: mục **S. Chương 2** có điều kiện "ảnh gán trong dữ liệu đều
có thật trong Xưởng" nhưng **cả mục bị bỏ qua** vì `co_chuong_du(2)` = False
(chương 2 chưa đủ hai nhánh, chưa có `ket.ke`). Điều kiện ấy chưa từng chạy.

### Đã sửa

1. `tools/xuong_chuong2.py`: thêm cảnh `bc_c2_p10_tran_a` (tên "Khe núi — bị chặn
   đường, trận đầu", `doan` `c2_p10`, `use` + prompt tiếng Anh cùng giọng) và gắn
   vào nhóm `c2-co-duyen-2`; sửa docstring lỗi thời (nói `c2_p10b_thua` chưa hiện
   — thực tế đã hiện).
2. Dựng lại Xưởng: 68 cảnh, trang `docs/xuong/index.html` có 8 chỗ nhắc
   `bc_c2_p10_tran_a`; tệp prompt gộp `txt/c2-nguyen-van-tung-anh.txt` cũng có.
3. `_test_api.py`: mục **BM** (5 điều kiện) kiểm **mọi chương**, **không phụ thuộc**
   `co_chuong_du`: ảnh truyện dùng ↔ cảnh Xưởng ↔ nhóm cảnh ↔ ASSETS ↔ prompt ↔
   tệp thật trong `docs/assets/scene`. Lỗi này sẽ đỏ ngay nếu tái diễn.

## 2026-12-12 · Ảnh cảnh mờ: bản nhỏ 300px bị phóng 3,3 lần

Sếp báo ảnh trong khung truyện hơi mờ. Đo ra nguyên nhân: khung truyện rộng
~330 CSS px trên iPhone, màn 3× nên cần **990 điểm ảnh**, mà game hiện bản nhỏ
**300px** → phóng **3,3 lần** (iPad 3,07×, máy tính 1,53×). Độ nét (phương sai
Laplacian ở đúng cỡ hiển thị): bản nhỏ **123** so với ảnh gốc **518** — gốc nét
hơn **4,2 lần**. Nén JPEG q82 chỉ lệch 2,65/255 nên **không phải** nguyên nhân.

### Phương án A (bản nhỏ 900px) đã đo và loại

Tưởng làm bản 900px là vừa nét vừa nhẹ, nhưng đo thật: ảnh gốc đã nén tối ưu ở
đúng 900px, **encode lại còn nặng hơn** — q82 164 KB, q86 181 KB, q78 157 KB, kể
cả q70 vẫn 139 KB so với gốc 156 KB. Tức bản 900px là **bản sao vô ích**.

### Cách đã làm: hiện bản nhỏ rồi thay bằng bản gốc

`datAnhNho()` giờ: đặt `src` = bản nhỏ (có hình ngay, ~20 KB), đồng thời tải ngầm
ảnh gốc bằng một `new Image()`; `tam.onload` xong thì đổi `src` sang bản gốc
900px. Ảnh cuối cùng **luôn là bản gốc** nên nét; vẫn có hình ngay lúc chuyển
cảnh. Thiếu bản nhỏ thì lùi về bản gốc; cả hai hỏng mới gọi `khiLoi`.
`nho/` 300px vẫn giữ cho lúc chờ và cho trang Xưởng âm thanh.

Giới hạn còn lại: ảnh gốc chỉ 900×1200 nên trên iPhone 3× vẫn hơi mềm ~1,1 lần
(cần ~990–1440 px mới thật nét). Muốn hết hẳn thì phải vẽ lại ảnh gốc 1440×1920.

### Kiểm chứng

- Test `datAnhNho` (Node, giả lập DOM + `Image`): **6/6 đạt** — nhỏ trước rồi gốc,
  `onload` lần hai không đổi gì, thiếu bản nhỏ → gốc, cả hai hỏng → `khiLoi`.
- `game/_test_api.py` **577 đạt, 0 hỏng** (mục BL thêm 1 điều kiện chống tái phát);
  `game/_test_engine.js` **326 đạt**.

## 2026-12-12 · Ảnh nhỏ `nho/` lệch: game hiện ảnh cũ dù ảnh gốc đã thay

Sếp báo vào link game vẫn thấy ảnh cũ. Máy chủ và deploy **không lỗi**; lỗi ở chỗ
game tải **bản nhỏ** `docs/assets/scene/nho/<tên>` trước, mà **43 bản nhỏ vẫn là bản
11/12 16:22** trong khi ảnh gốc đã thay ngày 12/12. `nho/` chỉ được tạo **một lần**
(commit `c09eedd`), **không tool nào sinh lại** → thay ảnh gốc là lệch vĩnh viễn.
Trang Xưởng lại hiện ảnh gốc nên Xưởng trông đúng, game trông sai.

### Đã sửa 4 việc

1. **`tools/tao_anh_nho.py`** (mới) — tạo bản nhỏ rộng 300px từ ảnh gốc, giữ PNG
   trong suốt, xoay theo EXIF.
   `--tat-ca` tạo lại hết · `--kiem-tra` chỉ kiểm (mã thoát 1 nếu lệch) ·
   `--don-dep` xoá bản nhỏ mồ côi. Đã tạo lại **74/74** bản nhỏ, dọn 2 bản mồ côi
   (`nv_hung_ba_mau.jpg`, `nv_mac_dai_phu_mau.jpg`).
2. **`xuong-anh.yml`** — thêm bước *"Tạo lại ảnh nhỏ cho ảnh cảnh (nho/)"* ngay sau
   bước xử lý ảnh (và cả trong nhánh dựng lại khi rebase xung đột), nên ảnh up/ghi
   đè qua Xưởng tự có bản nhỏ mới. Workflow giờ 13 bước, 10 bước canh `bo_qua`.
3. **`docs/assets/anh-phien-ban.json`** (mới) — `v` (dấu cho `?v=`) + `nguon`
   (dấu vân tay md5 từng ảnh gốc). **Bẫy đã dính:** lần đầu tôi so bằng *giờ sửa
   tệp*, mà bản clone mới cho mọi tệp cùng một giờ → tưởng đã đồng bộ, đo pixel lại
   còn **30 ảnh sai**. Chuyển sang dấu vân tay nội dung mới đúng, và chạy lại hai
   lần liền không sinh thay đổi (chạy lần 2: tạo lại 0, giữ nguyên 74).
4. **`play.html`** — thêm `V_ANH` + `coV()`: nạp `assets/anh-phien-ban.json`
   (`cache:"no-store"`) lúc khởi động rồi gắn `?v=<dấu>` vào **cả** địa chỉ bản nhỏ
   và bản gốc, nên Safari không dùng bản cũ 10 phút sau khi thay ảnh. Thiếu tệp dấu
   cũng không sao (ảnh vẫn chạy, chỉ không có `?v=`).

### Kiểm chứng

- Đo pixel 74 cặp ảnh nhỏ ↔ ảnh gốc: **0 chỗ lệch** (trước khi sửa: 30 chỗ).
- `python3 tools/tao_anh_nho.py --kiem-tra` → **0 chỗ lệch / 74 ảnh gốc**.
- Test riêng `coV`/`datAnhNho` (Node, giả lập DOM): **6/6 đạt** — thêm `?v=` đúng,
  dùng `&` khi địa chỉ đã có `?`, lỗi ảnh vẫn lùi về bản gốc kèm `?v=`.
- `game/_test_api.py` **576 đạt, 0 hỏng** (thêm mục **BL**, 8 điều kiện);
  `game/_test_engine.js` **326 đạt**.
- `nho/` còn **2,0 MB** cho 74 ảnh; bản nhỏ nhẹ hơn ảnh gốc ở cả 74 cặp.

## 2026-12-12 · Xưởng: sửa treo "⏳ Bot đang xử lý" và lỗi không chọn lại được ảnh

Sếp gặp 2 lỗi: gửi ảnh xong giao diện đứng ở `⏳ Bot đang xử lý` suốt 10 phút, và sau khi
gửi lỗi thì không chọn lại được chính ảnh đó. Truy ra 5 chỗ, đã sửa đủ 5.

### 1. Workflow chạy 2 lượt cho một lần gửi

`docs/assets/xuong-gui.js` đẩy ảnh lên nhánh `kho-tam-*` trước, rồi mới đẩy
`xuong-inbox/_xong.json` — mỗi lần đẩy đều kích hoạt `xuong-anh.yml`, nên một lần gửi
sinh 2 lượt xếp hàng trong `concurrency: group: xuong-anh`.

→ Thêm bước **"Nhánh tạm chưa đẩy xong thì dừng"** ngay sau checkout `.kho-tam`: chưa có
`_xong.json` thì đặt `bo_qua=1` và mọi bước sau (setup-python, pip install, xử lý ảnh,
dựng Xưởng, commit, deploy, xoá nhánh) đều bị bỏ. Mỗi lần gửi chỉ xử lý **1 lượt**.

### 2. Nuốt lỗi xung đột ở bước commit

Cũ: `git pull --rebase --autostash origin main || true` — rebase xung đột vẫn đi tiếp, hết
5 lượt thì `sleep` thoát mã 0, `da_commit` rỗng, ảnh không lên `main`, nhánh tạm không
được xoá, web chờ mãi mà CI vẫn xanh.

→ Vòng lặp mới: `git rebase --abort` trước mỗi lần thử; `git pull --rebase` sạch thì thử
push lại; nếu vẫn xung đột thì abort, **giữ `docs/assets` + `xuong-inbox` sang `/tmp`**,
`fetch` + `reset --hard origin/main`, trả ảnh về, chạy lại `build_xuong.py` +
`build_xuong_video.py` rồi commit lại. Hết 5 lượt mà `da_commit != 1` thì
`echo "::error::..."` + `exit 1` — CI đỏ thật thay vì xanh giả.

### 3. Không chọn lại được ảnh

`inp.value=''` chỉ chạy ở nhánh thành công, nên khi lỗi ô chọn vẫn giữ tệp cũ và chọn lại
đúng tệp đó không phát sinh `change`.

→ Đưa `inp.value=''` vào `finally` của `guiAnhMot` và `guiNhom`, thêm nhánh chọn thiếu ảnh
trong `khoiTaoO`. Thêm cờ `hop.dataset.dangGui='1'` chống gửi trùng, nhả trong `finally`.

### 4. `⏳ Bot đang xử lý` treo 10 phút

`theoDoiMot`/`theoDoiNhom` bọc `ghCommitAnh` trong `catch(e){ kq=null }` nên lỗi 401/403/429
hay mất mạng đều bị nuốt, vòng lặp quay đủ `HAN_THEO_DOI = 10 phút`.

→ Thêm `phanLoaiLoi()`: **401 → dừng ngay**, báo dán token mới; **403/429/mất mạng → cảnh
báo trên `.gui-tt` và giãn nhịp 10s → 30s** (tự hồi về 10s khi hết lỗi). Thêm `botHongGi()`
hỏi lượt chạy mới nhất của `xuong-anh.yml` (30 giây/lần): `completed` + `failure` /
`cancelled` / `timed_out` và mới hơn lúc gửi 2 phút → báo `❌ Bot xử lý lỗi (lượt #N, …)`
ngay, không bắt chờ hết 10 phút.

### Đã đổi file

- `.github/workflows/xuong-anh.yml` — thêm bước chặn `_xong.json`; viết lại bước commit;
  9 bước sau đều có `if: steps.chua_xong.outputs.bo_qua != '1'`.
- `tools/build_xuong.py` — JS mẫu (sửa ở đây, không sửa tay `docs/xuong/index.html`).
- `docs/xuong/index.html` — dựng lại bằng `python3 tools/build_xuong.py`.
- `game/_test_api.py` — mục **BK**: 7 điều kiện canh 5 sửa đổi trên.
- `tai-lieu/NHAT-KY.md`, `tai-lieu/VIEC-CAN-LAM.md`.

### Kiểm chứng

- YAML đọc được: **12 bước**, đúng điều kiện `if` từng bước; 9 script `run:` qua `bash -n`.
- JS: khối script nội tuyến của `docs/xuong/index.html` qua `new Function` — không lỗi;
  không còn ký tự backspace (bẫy escape của `TEMPLATE` không phải raw string).
- Test riêng logic mới (Node, giả lập `fetch`): **14/14 đạt** — 401→token, 403/429→rate,
  mất mạng→mang; run `failure`/`cancelled` báo ngay, run `success`/`in_progress`/cũ im lặng.
- `python3 game/_test_api.py` **566 đạt, 0 hỏng**; `node game/_test_engine.js` **326 đạt**.
- Mở `docs/xuong/` bằng Chromium headless: trang dựng bình thường, không lỗi JS.

## 2026-12-11 · Màn "Vào game": hiệu ứng Cách 1 (CSS + Canvas)

Sếp yêu cầu nâng cấp màn bìa `#bia` theo bản thiết kế "Cách 1": hai nửa ảnh tách bằng
`mask-image` để mỗi nhân vật thở/nghiêng riêng, vòng thiên đạo xoay, quầng sáng ở ấn
quyết và ngọc bội, hạt linh khí bay trên canvas.

### Ba chỗ lệch bản thiết kế, đã xin phép và sửa

1. **Toạ độ `%` không dính vào ảnh.** Ảnh `bia.jpg` là 810x1440 (9:16) còn `.bia-anh`
   dùng `background:center/cover`, nên `%` của màn hình khác `%` của ảnh. Trên iPhone
   390x844 điểm 30,8% của ảnh rơi vào ~27% màn hình (lệch ~16 px), trên máy tính ngang
   thì ngọc bội ở 72,8% bị cắt mất. → Thêm `.bia-khung`: khung đúng 9:16, JS đặt
   `width = max(clientWidth, clientHeight * 0.5625)` nên khung trùng khít vùng ảnh mà
   `cover` đang vẽ; mọi toạ độ `%` đặt trong khung.
2. **Bóng ma 9 giây đầu.** `.bia-lop` để `inset:-2%` (to hơn nền 4%) chồng lên
   `.bia-anh` đang chạy `biaTroi` 1.12 → 1.04. → Đổi `inset:0`; JS thêm class
   `co-hieu-ung` để tắt `biaTroi` của lớp nền; hai lớp bán ảnh chỉ hiện khi có class đó
   (JS lỗi thì vẫn là ảnh nền cũ, không bao giờ chồng đôi).
3. **Vòng thiên đạo lệch chỗ.** `top:46%` nằm giữa khoảng trống. → Dời về `top:18%`,
   rộng `44%` khung, đúng vầng hào quang có sẵn trong ảnh.

### Số đo lấy từ ảnh (không đoán)

- Ấn quyết của nhân vật trái: tâm vùng sáng **x 30,8% · y 49,1%** → `.bia-qi-hand`.
- Ngọc bội (quả sáng xanh ở hông trái): **x 19,5% · y 72,8%**, cỡ `min(18%, 120px)`
  (≈84 px trên iPhone) → `.bia-qi-jade`.
- Rãnh giữa hai nhân vật: trái hết ~45%, phải bắt đầu ~57% → mask trái đặc tới **44%**,
  mờ hết **58%**; mask phải soi gương **42% / 56%**.

### Đã đổi file

- `docs/game/play.html` — **chỉ file này** (thêm 142 dòng): CSS sau khối `.bia-anh`,
  HTML trong `#bia`, JS là một IIFE riêng ngay dưới thẻ `<script>` của khối bìa.
- Không đụng `docs/game/engine.js`, `.tran-truyen`, `tlManTranTruyen`, `#inkBrushClip`,
  `tlManSan`, `tlGanSan`, `Engine.tl_danh`; không sửa `vao()`, `boQuaBia()`, `vaoTuBia()`,
  `vaoThangNhanh()`, `chayPhim()`, khoá `hdttl_phien`, nút `#biaVao`.
- `game/_test_api.py` — mục **BI**: 9 điều kiện canh hiệu ứng bìa.
- `tai-lieu/NHAT-KY.md`, `tai-lieu/VIEC-CAN-LAM.md`.

### Kiểm chứng

- `git diff --stat`: 1 file nguồn + tài liệu; `engine.js` không xuất hiện trong diff.
- Cú pháp: cả 2 khối `<script>` của play.html qua `new Function` — không lỗi.
- Ảnh chụp bằng Chromium headless: 390x844 (điện thoại dọc) thấy đủ vầng hào quang,
  quầng ấn quyết, quầng ngọc bội, hạt bay; 1920x1080 (máy tính ngang) hai nhân vật tách
  đúng, không bóng ma, không lỗi console.
- Bấm nút **Vào game** trên bản chạy thật: bìa mờ dần rồi phim intro chạy — đường đi cũ
  còn nguyên.
- Test: `node game/_test_engine.js` **326 đạt**; `python3 game/_test_api.py` **559 đạt, 0 hỏng**
  (mục BI mới: 9/9 đạt). `tools/kiem_ban_giao.py --cay` báo bàn giao đã cập nhật.

### Điều còn biết trước

Màn **ngang** (máy tính, iPad nằm) cắt mất phần trên/dưới của ảnh 9:16, nên vầng hào
quang và ngọc bội nằm ngoài vùng thấy — vòng và quầng ngọc không hiện. Điện thoại dọc
và iPad dọc thì hiện đủ. Muốn có hiệu ứng cả trên màn ngang thì phải đặt thêm vị trí
riêng cho màn rộng (chưa làm, chờ sếp quyết).

## 2026-12-11 · Nhớ ảnh đang chờ: đóng tab vẫn báo kết quả khi mở lại

Sếp muốn tự báo cả khi đã đóng tab. Trang tĩnh không đẩy thông báo được (iOS Safari
cũng chặn), nên chọn cách **nhớ trong trình duyệt**: gửi ảnh xong thì ghi vào
`localStorage` mã ảnh + sha cũ + giờ gửi; lần sau mở Xưởng, dù cách vài ngày, trang tự
kiểm từng mục rồi hiện khung nhắc ở đầu trang.

### Đã đổi

- `tools/build_xuong.py` + `tools/build_xuong_video.py` — thêm `choDoc/choGhi/choThem/choXoa`
  và `kiemChoCu()`; khung `#nhac-cho` ở đầu trang; `kiemChoCu()` chạy ngay khi mở trang.
- Gửi ảnh là ghi vào danh sách chờ; thấy vào game (qua `theoDoiMot`/`theoDoiNhom`) thì xoá.
- Khung nhắc: xanh `🔔 N ảnh gửi lúc … đã vào game: mã…`; vàng khi quá 15 phút vẫn chưa
  vào. Khoá lưu riêng: `hdttl_cho_anh`, `hdttl_cho_video`.
- `game/_test_api.py` — mục TD thêm 3 điều kiện cho mỗi trang.

### Đo

- Trang dựng lại (byte): `docs/xuong/index.html` 528.347 → **530.728**, `docs/xuong-video/`
  **154.428**. Số thẻ không đổi: 78 `gui-o`, 4 `mau-the`, 103 ô prompt.
- `node --check` cả 2 khối script: không lỗi cú pháp.

## 2026-12-11 · Xưởng tự báo "đã vào game" — bỏ thao tác bấm Kiểm tra

Sếp chốt: up ảnh xong thì trang **tự** báo, không phải bấm 🔄 Kiểm tra nữa (chọn mức A:
báo khi ảnh đã nằm trong repo, chưa cần chờ lên site).

### Đã đổi

- `tools/build_xuong.py` + `tools/build_xuong_video.py` — thêm `theoDoiMot` (1 ảnh) và
  `theoDoiNhom` (cả nhóm). Trước khi gửi thì ghi lại sha của tệp; gửi xong thì 10 giây
  hỏi GitHub một lần, thấy sha đổi là gọi `kiemTraAnh` → tự hiện ✅ + ảnh mới.
  Hết 10 phút chưa thấy thì báo vàng, chỉ lúc đó mới cần bấm nút.
- Bỏ hết câu "bấm 🔄 Kiểm tra để xem"; nút giữ lại làm đường dự phòng.
- `game/_test_api.py` — mục **TD**: chốt 4 điều kiện cho cả 2 trang.

### Đo

- Trang dựng lại: `docs/xuong/index.html` 510.302 → **512.613 B** (78 thẻ, 4 ảnh mẫu,
  103 ô prompt — không đổi), `docs/xuong-video/index.html` 152.201 B.
- `node --check` cả 2 khối script: **không lỗi cú pháp**.
- Test: **545 đạt** (thêm 7 bài), 0 hỏng sau khi cập nhật bàn giao.

## 2026-12-11 · Ảnh mẫu up lên nhưng game vẫn hiện ảnh cũ (đã sửa)

Sếp gửi 4 ảnh mẫu mới, Xưởng báo "✅ Đã vào game · 8dff1b0" mà ảnh trong game vẫn là
ảnh cũ; Boba quét cũng ra ảnh cũ.

### Nguyên nhân (hai lỗi chồng nhau)

1. Bot đẩy ảnh commit bằng `[skip ci]` → **không workflow nào chạy**, kể cả Pages.
2. Workflow `xuong-anh.yml` có job `deploy` tự deploy Pages, nhưng job đó **hỏng ngay**:
   chạy 16:23:59 → 16:24:01 (2 giây, không có runner). Lượt trùng thì commit rỗng nên
   `deploy` bị bỏ qua (`da_commit=0`). Kết quả: ảnh nằm trong repo, site vẫn bản cũ.

### Đã sửa

- `.github/workflows/xuong-anh.yml` — **bỏ job `deploy`**, thay bằng bước
  `gh workflow run pages.yml --ref main` sau khi push (đúng cách 2 workflow video đang
  dùng). Thêm `actions: write`, bỏ `pages: write` + `id-token: write`.
- `game/_test_api.py` — mục **WF**: chốt chặn để không ai thêm lại job `deploy` tự làm.
- Đã dispatch `pages.yml` một lần để đẩy 4 ảnh đang chờ lên site.

### Đo

- Trước: live `nv_tuyet_co_mau.jpg` = 162.078 B (bản cũ) trong khi repo = 163.508 B.
- Sau: cả 4 ảnh mẫu **md5 repo = md5 live** (`51068c59`, `7fa5ec9f`, `75e07953`, `68bf4259`).
- Lệnh kiểm: `md5sum docs/assets/scene/nv_tuyet_co_mau.jpg` so với `curl … | md5sum`.

## 2026-12-11 · Sự cố: repo chuyển Private → GitHub gỡ site Pages (đã khắc phục)

Sếp báo link game 404. Điều tra ra **không phải lỗi code**.

### Triệu chứng

- 14:20 deploy commit `bf9eb4e` **thành công**; 15:39 deploy commit `3c45c65` hỏng ở
  `actions/configure-pages@v5`:
  `Get Pages site failed. Error: Not Found` → `Create Pages site failed. Error: Resource not accessible by integration`.
- `GET /repos/…/pages` trả **404**, `has_pages: false`, nhưng environment `github-pages`
  vẫn còn → site từng tồn tại rồi bị gỡ.
- githubstatus.com: Pages / Actions / API đều **operational** → không phải sự cố GitHub.
- `GET /repos/…` trả `private: true`, `updated_at: 2026-12-11T15:55Z`. Trang Settings →
  Pages hiện đúng câu: *"Upgrade or make this repository public to enable Pages"*.

### Nguyên nhân

Repo bị **chuyển sang Private**. Pages miễn phí chỉ chạy cho repo công khai, nên GitHub
**tự gỡ** site. Workflow không tự cứu được vì `enablement: true` trong `configure-pages`
cần quyền admin, còn token của workflow chỉ có `pages: write`.

### Cách khắc phục (làm trong giao diện, không cần sửa code)

1. Settings → General → Danger Zone → **Change repository visibility → Public**.
2. Settings → **Pages** → Source: **GitHub Actions**. **Không** bấm "Configure" ở hai ô
   mẫu (Jekyll / Static HTML) — repo đã có `.github/workflows/pages.yml`, bấm vào là sinh
   workflow thứ hai tranh nhau deploy.
3. Kích lại deploy: `POST /actions/workflows/pages.yml/dispatches` với `{"ref":"main"}`.

### Đo sau khi sửa

- `private: False`, `has_pages: True`, `build_type: workflow`, deploy **completed success**.
- 200: `/`, `/xuong/`, `/xuong-am/`, `/xuong-video/`, `c1-…txt` (32.919 B),
  `c2-…txt` (21.872 B, **25** mục), `assets/scene/nv_chinh_mau.jpg`.
- `/xuong/` có **94** chỗ "Semi-realistic" và **2** chỗ `scrollTo` → đúng bản mới.

### Ghi nhớ

Thấy site 404 thì **kiểm repo còn Public trước**, đừng nghi code. Token của agent không có
quyền admin nên **không tự bật Pages được** — phải nhờ chủ repo bấm.

## 2026-12-11 · Đổi toàn bộ prompt Xưởng ảnh sang phong cách bán thực tế

Sếp chốt ảnh mẫu mới: minh hoạ bán thực tế (nét mảnh + màu nước loang trên giấy dó),
không còn "tranh mực đơn sắc cổ". Ảnh mẫu đầu tiên tôi viết chỉ đạt 70%: thiếu mảng
tối, dáng toàn thân đối xứng, tóc xám, mặt ngọt, áo kín. Sếp tự sửa prompt, đạt.

### Đã đổi

- `tools_server.py` — `MAU_GOC` viết lại thành khối bán thực tế (TECHNIQUE + PALETTE +
  AVOID + positive guard), thêm `NET_MOI` (cấm vỡ nét nhưng **cho phép** loang màu nước,
  khác `NET_CO` cũ cấm cả loang). 7 ảnh giao diện vẫn dùng `STYLE_GOC` (mực đen, phẳng).
- `KHUNG_HINH` + `loai_anh()` — khung hình theo loại: nhân vật (nửa người, lệch phải,
  cắt ngang hông, không tay/chân), đồ vật (giữa khung, trọn vật), cảnh (tâm khung thấp).
  Nối tự động vào `prompt_gui_ai()` và `_prompt_than()` nên cả prompt lẻ lẫn prompt gộp đều có.
- **DISTINCTNESS** cho 3 nhân vật: người chơi, Hàn Lập, Tuyết Cơ.
- Người chơi và Hàn Lập trước đây ra **cùng một khuôn mặt** (sếp vẽ 3 lần vẫn giống) vì
  hai prompt chỉ khác từ đồng nghĩa. Nay tách 6 trục: dáng mặt (rộng/vuông vs dài/hẹp),
  mắt (tròn mở, mày dày vs hẹp sâu, mày thưa), da (nâu ấm có tàn nhang vs sạm khô),
  tóc (ngắn cắt chéo vs phẳng buộc gáy), tuổi nhìn (non vs già hơn tuổi), áo (vá rách
  vs lành gọn).
- `MAU_SHEET` đổi từ "full body, front view" sang "half body" — chính chữ "full body
  front view" là thứ ép ảnh mẫu thành bảng thiết kế đối xứng.
- Dọn 5 câu chỉ phong cách cũ nằm trong mô tả riêng (`xuong_monphai.py`, `xuong_chuong2.py`).
- Xoá **40** ảnh Chương 1 trong `docs/assets/scene/`, giữ 3 tệp Boba đang dùng làm tham
  chiếu: `nv_chinh_mau.jpg`, `nv_tuyet_co.jpg`, `nv_han_lap_gap.jpg`.

### Đo

- Prompt viết lại: **71** (4 ảnh mẫu + 42 Chương 1 + 25 Chương 2); 7 ảnh giao diện giữ nguyên.
- `prompt_gui_ai("nv_chinh_mau")` = 3.304 ký tự, có đủ TECHNIQUE / AVOID / DISTINCTNESS / FRAMING.
- `docs/xuong/txt/c1-…txt` vẫn **42** mục, `c2-…txt` vẫn **25** mục, nay mang style mới.
- Test: API **534/534**, engine **326/326**.

## 2026-12-11 · Vá nút ⬇︎ xuống cuối trang ở cả 3 xưởng

Sếp báo: nút ⬆︎ lên đầu chạy, nút ⬇︎ xuống cuối không chạy.

Nguyên nhân: `#cuoi-trang` là thẻ `<a>` rỗng, cao 0px, nằm ở dòng cuối tài liệu; Safari
trên iPad không cuộn tới neo rỗng ở cuối trang, và sau lần bấm đầu địa chỉ đã là
`#cuoi-trang` nên bấm lại cũng không làm gì.

### Đã đổi

- `tools/build_xuong.py`, `tools/build_xuong_video.py` — hai nút gọi
  `window.scrollTo({top:…, behavior:'smooth'})` thay cho `href="#…"`.
- `game/tao_xuong_am.py` — **thêm** khối CSS + 2 nút vào chính bộ sinh trang, vì trước đây
  nút ở Xưởng âm được chèn tay vào file HTML, dựng lại là mất.

### Đo

- Cả 3 trang có **2** chỗ `scrollTo`: `docs/xuong`, `docs/xuong-video`, `docs/xuong-am`.

## 2026-12-11 · Xuất bản gộp prompt ra .txt (dán một lần vào chat AI)

Boba (chat AI tạo ảnh) chỉ đọc được tệp do người dùng gửi vào chat, không đọc được
ô textarea trên trang. Nên bản gộp prompt phải có tệp thật để tải về.

### Đã đổi

- `tools/build_xuong.py` — thêm `TEN_TXT_GOP`, `xuat_txt_gop()`; `build_va_ghi()`
  ghi `docs/xuong/txt/c1-nguyen-van-tung-anh.txt` và `c2-nguyen-van-tung-anh.txt`
  (đúng nội dung `build_gop_prompt_phan`, không chép tay). Thêm 2 link tải trong mục
  "Cách làm — 2 bước".

### Đo

- `c1-…txt`: 23.917 ký tự, **42** mục đánh số, 42 tên tệp khác nhau.
- `c2-…txt`: 18.082 ký tự, **25** mục đánh số, 25 tên tệp khác nhau.
- Tổng 67 prompt, khớp 42 C1 + 25 C2 mà Boba đếm.
- Ảnh tham chiếu Boba xin đều trả 200: `nv_chinh_mau.jpg` 119.714 B ·
  `nv_tuyet_co.jpg` 162.083 B · `nv_han_lap_gap.jpg` 188.113 B.
- Trạng thái thật: **Chương 1 đã có 42/42**, Chương 2 **0/25**. Vẽ lại cả 67 sẽ
  ghi đè 42 ảnh C1 đã xong → chỉ nên nhờ vẽ 25 ảnh Chương 2.

## 2026-12-11 · Vá lỗi nút 🔄 Kiểm tra trong thẻ ảnh mẫu

Sếp bấm Kiểm tra ở thẻ "Nhân vật chính" thì trang báo
`TypeError: null is not an object (evaluating 'im.dataset')`.

Nguyên nhân: `kiemTraAnh()` lấy `hop.querySelector('.gui-game')` rồi ghi `im.dataset.sha`.
Thẻ ảnh cảnh có `<img class="gui-game">`, còn thẻ ảnh mẫu tôi viết lại hôm nay thì thiếu.

### Đã sửa

- `tools/build_xuong.py` — `_the_mau()` thêm `<img class="gui-game" alt="" hidden>`;
  dựng lại `docs/xuong/index.html`.

### Đo

- Thẻ ảnh mẫu trong trang: **4** thẻ, **4** `img.gui-game`, **4** nút Kiểm tra (trước: 0 `img.gui-game`).
- Bấm Kiểm tra trên trang thật: ra "✅ Đã vào game · …" thay vì TypeError.
- `game/_test_api.py`: **532 đạt, 0 hỏng** · `node game/_test_engine.js`: **326 đạt, 0 hỏng**.

## 2026-12-11 · Ảnh mẫu: còn 4 (thêm Hàn Lập) + prompt vẽ lại + nút lên/xuống đầu trang

Sếp chốt: thư viện ảnh mẫu chỉ để giữ **khuôn mặt** cho AI. Bỏ Hùng Bá và Mạc Đại Phu
(không dùng ở cảnh nào), thêm **Hàn Lập**, mỗi ảnh mẫu có prompt vẽ lại và ô gửi ảnh mới.

### Đã sửa

- `tools_server.py` — thay 2 asset `nv_mac_dai_phu_mau`, `nv_hung_ba_mau` bằng 3 asset
  `nv_han_lap_mau`, `nv_tuyet_co_mau`, `vt_ngoc_cot_mau`; gom khối mô tả chung vào
  `MAU_SHEET` / `MAU_SHEET_OBJECT`; `THU_VIEN_THU_TU` còn **4**; cập nhật `ANH_MAU_TEN`.
- `tools/xuong_monphai.py` — 5 nhóm cảnh Chương 1 đổi sang ảnh mẫu mới
  (`nv_tuyet_co` → `nv_tuyet_co_mau`, `nv_han_lap_gap` → `nv_han_lap_mau`); nhóm có
  Mạc Đại Phu / Hùng Bá bỏ ảnh mẫu đã xoá.
- `tools/xuong_chuong2.py` — gắn ảnh mẫu cho cả 8 nhóm Chương 2 (trước đó để trống nên
  trang ghi "Đính kèm: không cần").
- `tools/build_xuong.py` — thư viện ảnh mẫu thành 4 thẻ: ảnh + tải về + **prompt vẽ lại**
  (copy/.txt) + **ô gửi ảnh mẫu mới**; thêm nút nổi **⬆︎ lên đầu / ⬇︎ xuống cuối**.
- `tools/build_xuong_video.py`, `docs/xuong-am/index.html` — thêm cùng bộ nút nổi.
- Xoá `docs/assets/scene/nv_hung_ba_mau.jpg`, `nv_mac_dai_phu_mau.jpg`.
- Sinh lại `docs/xuong/index.html`, `docs/xuong-video/index.html`.

### Đo

- Ảnh mẫu: **6 → 4** (`nv_chinh_mau`, `nv_han_lap_mau`, `nv_tuyet_co_mau`, `vt_ngoc_cot_mau`).
- `ASSETS`: **77 → 78**; `kiem_prompt_anh.py`: `SACH`, 78 prompt.
- Trang Xưởng ảnh: **4** thẻ ảnh mẫu, **4** prompt vẽ lại, **0** chuỗi `nv_hung_ba_mau` /
  `nv_mac_dai_phu_mau`; cả 8 nhóm Chương 2 có dòng "Đính kèm" (trước: 8/8 ghi "không cần").
- Prompt gộp nhóm "Miếu cũ" có câu `I am attaching 3 reference images — Nhân vật chính,
  Tuyết Cơ, Ngọc cốt.`
- Nút nổi: có ở **3/3** xưởng (`xuong/`, `xuong-am/`, `xuong-video/`).
- `game/_test_api.py`: **532 đạt, 0 hỏng** · `node game/_test_engine.js`: **326 đạt, 0 hỏng**.

### Còn treo

- 3 ảnh mẫu mới **chưa có tệp** (chờ sếp vẽ rồi gửi ngay trong thẻ ảnh mẫu).
- 25 ảnh cảnh Chương 2 vẫn chưa có tệp.

## 2026-12-11 · Khai ảnh cho đoạn `c2_p10b_thua` — Chương 2 đủ 25 cảnh

Sếp chốt phương án **1**: đoạn thua trận cũng phải có ảnh riêng, đủ mọi đoạn đều có hình.

### Đã sửa

- `game/chapters/chuong2.json` — thêm `hinh_anh` cho `c2_p10b_thua`:
  `bc_c2_p10b_thua.jpg`, tags `thua trận · ngọc cốt · tuyết cơ · khe núi`.
- `docs/game/du-lieu/chuong2.json` — sinh lại bằng `tools/dong_bo_du_lieu.py`.
- `docs/xuong/index.html` — sinh lại: cảnh `bc_c2_p10b_thua` nay lọt bộ lọc "ảnh đang dùng".

### Đo

- md5 hai bản dữ liệu khớp: `eba9b7172a3acf99b9f73963f59660be`.
- `ASSETS`: **76 → 77**; cảnh Chương 2 trong Xưởng: **24 → 25**; đánh số `H.1…H.25`
  (`bc_c2_p10b_thua` = **H.19**).
- `tools/kiem_prompt_anh.py`: `SACH`, 77 prompt.
- `python3 game/_test_api.py`: **532 đạt, 0 hỏng**.
- `node game/_test_engine.js`: **326 đạt, 0 hỏng**.
- `tools/kiem_cum_chuong2.py`: **15 đạt, 1 hỏng** — hỏng ở phép "mọi NPC có hồ sơ
  tính cách" (cum cũ `tools/chuong2/cum_d01_d04.py` còn nhắc **Hồng Trần**, hồ sơ đã
  xoá theo yêu cầu bỏ nhóm tán tu). **Có từ trước**, không do lần sửa này.

### Còn treo

- 25 ảnh Chương 2 vẫn **chưa có tệp nào** (trừ `bc_c2_p10_tran_a.jpg`); chờ vẽ ở AI ngoài.

## 2026-12-11 · Chương 2: viết prompt 24 cảnh còn thiếu ảnh (bước ① của PIC-IN-GAME)

Sếp yêu cầu "viết prompt ảnh cho chương 2". Chương 2 có 26 đoạn nhưng chỉ 1 ảnh
(`bc_c2_p10_tran_a.jpg`); 24 đoạn còn lại đã khai tên tệp trong
`game/chapters/chuong2.json` mà **chưa có ảnh nào** — người chơi vào chương 2 là mất hình.

### Đã làm

- `tools/xuong_chuong2.py` (mới) — 24 cảnh, mỗi cảnh đúng một đoạn, prompt tiếng Anh
  theo `STYLE_MAU` (thủy mặc điểm màu trên giấy dó, chừa khoảng trống cho chữ game).
  Kèm `DOAN_CUA_ANH` và 8 nhóm cảnh theo mạch truyện.
- `tools_server.py` — nạp module mới: `ASSETS.extend(C2.assets(STYLE_MAU))`,
  `DOAN_CUA_ANH.update(C2.doan_cua_anh())`, thêm phần **Chương 2 · Tiểu hội Thái Nam
  Sơn Cốc** vào `XUONG_PHAN` / `NHOM_BO_CUC`, nối `C2.NHOM_CANH`, đánh số `H.1…H.24`.
- `docs/xuong/index.html` — sinh lại.

### Đo

- `ASSETS`: **52 → 76**; số cảnh Chương 2 trong Xưởng: **0 → 24**.
- `python3 tools/kiem_prompt_anh.py`: `SACH`, 76 prompt.
- `docs/xuong/index.html`: **24** tên tệp `bc_c2_*`, nhãn **H.1 … H.24**.
- `python3 game/_test_api.py` (server chạy): xem mục dưới sau khi commit.

### Còn treo

- Đoạn `c2_p10b_thua` **không khai `hinh_anh`** trong dữ liệu nên cảnh của nó chưa
  hiện ở Xưởng (prompt đã viết sẵn trong module). Cần sếp chốt mới thêm vào JSON.
- Chưa có ảnh nào được vẽ: 24 ảnh chờ gửi AI ngoài (bước ② NHẬN ẢNH).

## 2026-12-11 · Bỏ mục "Trận Tà tu" khỏi Xưởng (giữ ảnh cho màn trận)

Mục này là bản thử "Cách 3" (avatar + tranh liền) nhưng vẫn nằm trong Xưởng dù
truyện đã đổi. Sếp chốt xoá khỏi Xưởng, **giữ 3 file ảnh** vì `docs/play.html`
đang dùng 2 avatar làm chân dung hai bên trong màn trận.

### Đã sửa

- `tools_server.py` — xoá phần `c2-tran-ta-tu`, 2 nhóm cảnh, 3 asset, 2 dòng
  `ANH_MAU_TEN` và đoạn đặc cách `DOAN_CUA_ANH[...] = ["c2_p10"]`.
- `game/_test_api.py` — xoá 4 phép kiểm riêng và 2 ngoại lệ ở phép kiểm cảnh
  Chương 2.
- Xoá `docs/game/tran-demo.html`.
- Sinh lại `docs/xuong/index.html`.

### Đo

- `ASSETS`: **55 → 52**; `XUONG_PHAN` còn **2** phần (dùng chung, Chương 1).
- Trang Xưởng: **0** chuỗi "Trận Tà tu".
- `node game/_test_engine.js`: **326 đạt, 0 hỏng**.
- `python3 game/_test_api.py` (server chạy): **534 đạt, 0 hỏng**.

## 2026-12-11 · Xưởng: chọn file → 1 nút → tự gửi (bỏ Issue, bỏ Release)

Sếp chốt: upload trực tiếp bằng GitHub API, **một token chung** cho cả ba xưởng,
giữ trần **25 MB** cho ảnh/tiếng. Mục tiêu: chọn file là xong, không mở Issue,
không đặt tên, không kéo thả.

### Cách làm

Trang tạo nhánh tạm `kho-tam-<mã>` từ `main`, đẩy file vào hộp nhận trên nhánh đó,
rồi đẩy `_xong.json` sau cùng. Workflow nhận push `kho-tam-*`, checkout nhánh vào
`.kho-tam/` (đã gitignore), xử lý, commit bản cuối vào `main`, xoá nhánh. File thô
không bao giờ vào lịch sử `main`.

Video cắt mảnh 8 MB; mẩu tin `<lô>.json` đẩy sau khi đủ mảnh nên workflow không
bao giờ ghép file thiếu phần.

### Đã sửa

- `docs/assets/xuong-gui.js` — **mới**: `window.XG` (token chung `hdttl_gh_token`,
  tạo nhánh, PUT Contents, nén ảnh 1920px, cắt mảnh video, báo lỗi tiếng Việt,
  thử lại khi GitHub giới hạn tốc độ).
- `tools/build_xuong.py` — bỏ `_gui_url`/`ISSUE_URL`; mỗi thẻ thành ô chọn ảnh tự
  gửi; nhóm gửi nhiều ảnh; bảng hộp nhận trỏ về thẻ; token khoá chung.
- `tools/build_xuong_video.py` — bỏ Issue + Release; ô chọn ảnh từng cảnh, gửi cả
  phần, ô chọn video; thêm mục 🔑 token.
- `game/tao_xuong_am.py`, `game/xuong_am.js` — bỏ `moIssueAm`; `guiMot` nén/trích
  tiếng rồi đẩy lên nhánh tạm, theo dõi bản mới như cũ; token khoá chung.
- `.github/workflows/xuong-anh.yml`, `xuong-am.yml`, `ghep-video.yml` — nhận nhánh
  `kho-tam-*`, đọc hộp nhận trong `.kho-tam/`, xoá nhánh khi thấy `_xong.json`
  và job thành công.
- `.gitignore` — thêm `.kho-tam/`.
- `AGENTS.md`, `xuong-inbox/README.md`, `xuong-am-inbox/README.md` — mô tả luồng mới;
  Issue còn là đường dự phòng.

### Đo

- 3 trang sinh lại không lỗi; **0** chuỗi “Mở Issue”/`issues/new` còn trong HTML.
- Cả 3 trang nạp `xuong-gui.js`; `hdttl_gh_token` là khoá duy nhất còn lại.
- `node --check` 3 khối script nội tuyến: **OK**.
- Test `XG` bằng GitHub API giả: tạo nhánh → PUT `<lô>-0.part` → PUT `<lô>.json` →
  PUT `_xong.json`, mọi request mang `Bearer <token>`: **đúng**.
- 3 workflow parse YAML: **OK**; `branches: [main, 'kho-tam-*']`.

## 2026-12-07 · Hiện mã đoạn cuối mỗi đoạn truyện

Sếp muốn nhìn thấy mã đoạn (`c1_p01`, `c2_p01`…) ngay trong màn đọc để dễ
đối chiếu, báo lỗi và biết mình đang ở đâu. Chỉ thêm nhãn, **không sửa chữ**.

### Đã sửa

- `docs/game/play.html` — thêm `nhanMaDoan(kq)` và nhãn `.ma-doan` ở cuối
  `#storyBody`, ngay trên các nút lựa chọn. Chữ nhỏ, mờ, canh giữa.
- Màn kết chương (`__ket_thuc__`) hiện **“Chương N · kết”** vì đây không phải
  một đoạn truyện có mã riêng.
- Không đổi mã cũ, không sửa nội dung truyện.
- `game/_test_api.py` — thêm kiểm tra nhãn, kiểm tra mọi đoạn Chương 1 & 2
  có mã và không trùng.

### Đo

- Chương 1: **45 đoạn**, tất cả có mã, không trùng.
- Chương 2: **25 đoạn**, tất cả có mã, không trùng.
- `node game/_test_engine.js`: **260 đạt, 0 hỏng**.
- `python3 game/_test_api.py`: **465 đạt, 0 hỏng**.
- Trình duyệt: Chương 1 hiện `c1_p01`; Chương 2 hiện `c2_p01` ở cuối đoạn,
  trên nút lựa chọn.

## 2026-12-07 · Giảm chi phí: Đả tọa 1 ngày, Đi chợ 0 ngày

Sếp chốt lại chi phí trong động phủ: **Đả tọa chỉ tốn 1 ngày** (trước là 3),
**Đi chợ không tốn ngày** (trước là 1). Các việc khác giữ nguyên.

### Đã sửa

- `game/engine.py`, `docs/game/engine.js` — `TL_VIEC`:
  `da_toa` từ **3 → 1 ngày**, `cho` từ **1 → 0 ngày**.
- `docs/game/play.html` — màn động phủ hiện **“Không tốn ngày”** cho việc 0 ngày;
  màn chợ hiện **“Không tốn ngày · giá”** cho cả mua và bán.
- `game/_test_engine.js`, `game/_test_api.py` — cập nhật kỳ vọng:
  đả tọa 30 → 29 ngày; đả tọa 30 ngày lên tầng 3, tu vi 120/182;
  thêm kiểm tra mua/bán ở chợ không đổi `ngay_con`.

### Đo

- `node game/_test_engine.js`: **260 đạt, 0 hỏng**.
- `python3 game/_test_api.py`: **458 đạt, 0 hỏng**.
- Trình duyệt: màn động phủ hiện Đả tọa **1 ngày**, Đi chợ **Không tốn ngày**;
  bấm Đả tọa một lần, `ngay_con` từ **30 → 29**.
- Màn chợ: các dòng mua/bán đều hiện **“Không tốn ngày”**.

## 2026-12-07 · Động phủ mở ngay đầu Chương 2, bỏ hẳn Dò la

Sếp chốt: động phủ **không mở ở Chương 1**; vào Chương 2 là mở **ngay từ đoạn
đầu**, không đợi `c2_p12`. Bỏ hẳn nút **Dò la** và mọi tin cũ. Khi vào Chương 2
hiện **một dòng nhắc nhỏ** để người chơi biết đường vào động phủ.

### Đã sửa

- `game/chapters/chuong1.json` — xoá `"mo_tu_luyen": true` khỏi `c1_p13`.
  Chương 1 không còn đoạn nào mở động phủ.
- `game/chapters/chuong2.json` — chuyển cổng mở từ `c2_p12` về `c2_p01`;
  đổi câu mô tả ở `c2_p12` từ “dò la tin tức” sang “sắp xếp chiến lợi phẩm”.
- `game/engine.py`, `docs/game/engine.js` — bỏ `do_la` khỏi `TL_VIEC`, bỏ hàm
  `tl_do_la`, bỏ `TL_TIN`, bỏ trường `tin_da_biet`, bỏ khoá điều kiện `tin`/`co_tin`.
  `tl_trang_thai` còn **4 việc**.
- `docs/game/play.html` — bỏ màn `tlManDoLa`, nút Dò la, mục “Tin đã biết”;
  thêm dòng nhắc `#nhacDongPhu` dưới thanh trên, có nút **×**, tự tắt sau **5 giây**.
- `game/engine.py`, `docs/game/engine.js` — thêm cờ `da_nhac_dong_phu` để dòng nhắc
  chỉ hiện **một lần mỗi ván**; bản lưu cũ Chương 1 bị đóng cổng, bản lưu cũ
  Chương 2 được mở cổng ngay khi nạp (cả phiên đang chơi).
- `game_server.py` — bỏ nhánh `/api/tu_luyen` hành động `do_la`.
- `docs/game/du-lieu/chuong1.json`, `chuong2.json` — đồng bộ bằng
  `tools/dong_bo_du_lieu.py`.
- `game/_test_engine.js`, `game/_test_api.py` — sửa phép kiểm: Chương 1 đóng,
  `c2_p01` mở, bản lưu cũ Chương 1 bị đóng, bản lưu cũ Chương 2 được mở,
  4 việc, không còn Dò la, có dòng nhắc một lần.

### Đo

- `node game/_test_engine.js`: **256 đạt, 0 hỏng**.
- `python3 game/_test_api.py`: **453 đạt, 0 hỏng**.
- Kiểm dữ liệu: `chuong1.json` có **0** đoạn `mo_tu_luyen`; `chuong2.json` có
  đúng **1** đoạn là `c2_p01`.
- Kiểm chữ: `do_la`, `TL_TIN`, `tin_da_biet` không còn trong engine, giao diện,
  server và test hiện hành.

## 2026-12-06 · Đăng đoạn sửa thẳng lên GitHub

Sếp muốn nút **✎ Sửa đoạn** không chỉ lưu trong Safari nữa: bấm Lưu là ghi thẳng
vào repo, rồi báo **Đã cập nhật lên GitHub** và sau khi Pages deploy xong thì báo
**Web đã cập nhật**. Token GitHub lưu trong Safari, mở lại trang không phải dán lại.

### Đã sửa

- `docs/game/play.html` — thêm mục **Đăng truyện lên GitHub** trong ⚙️ Cài đặt:
  ô token (ẩn/hiện), nút Lưu & kiểm tra, Xoá token, trạng thái kết nối.
- Token lưu `localStorage` khoá `hdttl_gh_token`; `napGhToken()` khôi phục lúc mở
  Cài đặt (ô trống + placeholder “Đã lưu token…”), không tự gọi API mỗi lần tải.
- Nút **Lưu đoạn** giờ mở hộp **📤 Đăng lên GitHub**: bên trái là bản đang có trên
  GitHub, bên phải là bản mới; nút Đăng / Quay lại sửa / Chỉ lưu trên máy.
- `thayKeTrongJson()` thay đúng chuỗi `"ke": "..."` của đoạn, **không**
  `JSON.stringify` cả file — giữ nguyên định dạng, thứ tự và các trường khác.
- Commit qua GitHub **Git Data API**: tạo blob + tree + commit rồi PATCH
  `refs/heads/main`, ghi **cả hai** `game/chapters/chuongN.json` và
  `docs/game/du-lieu/chuongN.json` trong **một** commit.
- Chống ghi đè: lưu raw JSON lúc mở trang; trước khi đăng so lại với GitHub, khác
  thì dừng và bảo tải lại. Trước khi PATCH còn so `ref` một lần nữa.
- Sau commit, chờ tối đa **3 phút** bằng cách tải lại
  `https://huuducbkb.github.io/game-hong-duc-lam/game/du-lieu/chuongN.json?v=...`
  và so đúng đoạn; xong thì **✅ Web đã cập nhật**, quá hạn thì hiện **Kiểm tra lại**.
- `game/_test_api.py` — thêm 7 phép kiểm canh các mảnh UI/API này.
- `AGENTS.md`, `tai-lieu/VIEC-CAN-LAM.md` — ghi quy ước và việc còn treo.

### Đo

- `node --check` hai khối JS trong `play.html`: **OK**.
- Trình duyệt thật (work-2, Chương 2):
  - token giả → báo đúng **“Token GitHub sai hoặc đã hết hạn”**;
  - không có token → vẫn mở xem trước, hiện đúng bản cũ trên GitHub và bản mới,
    nút Đăng thành **“Chưa có token”**;
  - **Chỉ lưu trên máy** → lưu `localStorage`, nút đổi **✎ Đã sửa**.
- Thử chuỗi API commit trên **nhánh tạm** `test-gh-edit-*`: tạo blob/tree/commit,
  PATCH ref, đọc lại thấy marker **đúng**; sau đó **đã xoá nhánh tạm**. Không ghi
  vào `main`.
- `node game/_test_engine.js`: **255 đạt, 0 hỏng**.
- `python3 game/_test_api.py`: **447 đạt, 0 hỏng**.

### Còn treo

- Sếp cần dán token fine-grained (Contents: Read and write) vào ⚙️ Cài đặt rồi
  đăng thử một đoạn thật. Em chưa dùng token của sếp để ghi vào `main`.

## 2026-12-06 · Nút sửa đoạn ngay trong game

Sếp đọc game, thấy đoạn không đúng ý thì phải nhờ agent sửa, bất tiện. Thêm nút
**✎ Sửa đoạn** trên mỗi cảnh: bấm vào, hộp thoại hiện sẵn toàn bộ đoạn đang đọc,
sếp dán đè bản đã chỉnh rồi bấm **Lưu đoạn**. Bản sửa được ưu tiên hơn bản gốc
và còn nguyên sau khi tải lại trang.

### Đã sửa

- `docs/game/play.html` — thêm nút nhỏ `✎ Sửa đoạn` / `✎ Đã sửa`, hộp thoại
  `#suaDoan`, textarea dán đè, nút Lưu / Hủy / Về bản gốc.
- Bản sửa lưu ở `localStorage` khoá `hdttl_sua_doan`, dạng
  `{ "chuong:doan_id": "văn bản" }`.
- `hienThi()` áp bản sửa **sau** AI kể; `keBangAI()` bỏ qua đoạn đã sửa để AI
  không ghi đè và khỏi tốn lượt gọi.
- `xuatSave()` mang thêm `sua_doan`; `nhapSaveTep()` nạp lại nếu file có trường
  này (file cũ không có thì giữ nguyên bản sửa đang có).
- `AGENTS.md` — ghi quy ước để phiên sau không vô tình xoá cơ chế này.

### Đo

- Trình duyệt thật (work-2, Chương 2): nút hiện đúng; lưu thử `TEST-EDIT`;
  tải lại trang vẫn thấy `TEST-EDIT`, nút đổi thành **✎ Đã sửa**; bấm
  **Về bản gốc** thì về đoạn cũ và khoá `hdttl_sua_doan` thành `{}`.
- `node --check` phần JS trong `play.html`: **OK**.
- `node game/_test_engine.js`: **255 đạt, 0 hỏng**.
- `python3 game/_test_api.py`: **440 đạt, 0 hỏng**.
- Không sửa `game/chapters/*.json`: bản sửa này chỉ nằm trên máy người chơi.

## 2026-12-06 · Thay đoạn `c2_p11`: đòn kết liễu, thêm dư chấn

Sếp đưa bản mới cho đoạn kết liễu tên cầm đầu hắc y ở khe núi. Bản mới thêm cảm giác
vết thương, góc nhìn của kẻ trúng đòn, dư chấn sau trận và chi tiết nhìn cái xác trẻ.

### Đã sửa

- `game/chapters/chuong2.json` — thay `ke` của `c2_p11`; giữ `id`, `npc`, `lua_chon`,
  `hinh_anh`.
- `docs/game/du-lieu/chuong2.json` — bản web, đồng bộ lại.

### Đo

- Bản cũ **1.177 ký tự** → bản mới **3.698 ký tự**, **17 đoạn**.
- `tools/dong_bo_du_lieu.py --check` báo **đã đồng bộ**; JSON hợp lệ.
- Lựa chọn duy nhất `c2_p12` vẫn giữ nguyên.
- `node game/_test_engine.js` **255/255**; `python3 game/_test_api.py` **440/440**.

## 2026-12-06 · Thay lại `c2_p02a` sau khi bản main có bản cũ

Sau commit `a2daf14`, bản `main` có thêm các sửa của sếp ở Chương 1 và Chương 2. Trong
đó `c2_p02a` đang là **bản cũ 2.303 ký tự** (“Đống lửa trại lụi dần…”), không phải bản
mới. Em giữ nguyên các sửa khác, chỉ thay lại đúng `c2_p02a` bằng bản mới **8.221 ký
tự, 38 đoạn**.

### Đã sửa

- `game/chapters/chuong2.json` — thay `ke` của `c2_p02a`; giữ `id`, `npc`, `lua_chon`,
  `hinh_anh`.
- `docs/game/du-lieu/chuong2.json` — bản web, đồng bộ lại.
- Không đụng các đoạn sếp vừa sửa ở Chương 1 / Chương 2.

### Đo

- Bản cũ **2.303 ký tự** → bản mới **8.221 ký tự**, **38 đoạn**.
- `tools/dong_bo_du_lieu.py --check` báo **đã đồng bộ**; JSON hợp lệ.
- `node game/_test_engine.js` **255/255**; `python3 game/_test_api.py` **440/440**.

## 2026-12-06 · Thay đoạn `c2_p02a`: Tuyết Cơ trêu, dẫn dụ theo hồ sơ mới

Sếp đưa đoạn mới cho cảnh Tuyết Cơ chữa trị / song tu ở miếu cũ, thay hẳn đoạn cũ
trong `c2_p02a`. Đoạn mới dài hơn, thêm thoại trêu, cử chỉ thân mật và lời dẫn dụ
đúng hồ sơ Tuyết Cơ mới.

### Đã sửa

- `game/chapters/chuong2.json` — thay `ke` của `c2_p02a`; giữ nguyên `id`, `npc`,
  `lua_chon`, `hinh_anh`.
- `docs/game/du-lieu/chuong2.json` — bản web, chép lại bằng `tools/dong_bo_du_lieu.py`.

### Đo

- Đoạn cũ **2.698 ký tự** → đoạn mới **8.221 ký tự**, **38 đoạn**.
- `python3 -m json.tool game/chapters/chuong2.json` **OK**; `tools/dong_bo_du_lieu.py
  --check` báo **đã đồng bộ**.
- Câu cũ “Tuyết Cơ cất giọng lạnh nhạt” **không còn** trong `c2_p02a`.
- `node game/_test_engine.js` **255/255**; `python3 game/_test_api.py` **440/440**.

> Đoạn này sửa trực tiếp JSON vì `tools/chuong2/` chưa có cụm `p01–p04`. Đừng chạy
> `tools/tao_chuong2.py` khi chưa bổ sung cụm, kẻo ghi đè mất đoạn.

## 2026-12-06 · Hàn Lập: điềm đạm, lợi ích trên hết; bỏ hồ sơ Mạc Đại Phu + Kiếm Linh

Sếp chốt Hàn Lập **điềm đạm**, xem **lợi ích thực tế là trên hết**, **cẩn thận**,
**không khoe khoang**; **không phải kẻ cuồng sát**, nhưng **cũng không phải người lương
thiện**. Đồng thời bỏ hồ sơ tính cách của **Mạc Đại Phu** và **Kiếm Linh (Hồng Trần)**
vì đã bỏ nhóm tán tu.

### Đã sửa

- `game/tinh_cach.json` — Hàn Lập: 7 tính cách, 5 cách nói, 5 câu cửa miệng; xoá hẳn
  hồ sơ Mạc Đại Phu và Hồng Trần. Còn lại **2 hồ sơ**: Hàn Lập, Tuyết Cơ.
- `docs/game/du-lieu/tinh_cach.json` — bản web, chép lại bằng `tools/dong_bo_du_lieu.py`.
- `game/GIONG_NPC.md` — Hàn Lập đổi từ “lạnh lùng” sang “điềm đạm, ít lộ cảm xúc”;
  giữ bảng giọng cũ cho Mạc Đại Phu / Kiếm Linh để không làm hỏng cảnh cũ.
- `AGENTS.md` — thêm hồ sơ Hàn Lập và ghi chú đã bỏ hai hồ sơ kia.
- `tai-lieu/20-TIEU-CHI.md` — tiêu chí 15 bỏ câu Hồng Trần, thêm mô tả Hàn Lập mới.
- `game/_test_api.py` — kỳ vọng còn **2 hồ sơ**, bỏ kiểm Hồng Trần.

### Đo

- `python3 -m json.tool game/tinh_cach.json` **OK**; `tools/dong_bo_du_lieu.py --check`
  báo **đã đồng bộ**.
- `node game/_test_engine.js` **255/255**; `python3 game/_test_api.py` **440/440**.
- Không sửa Chương 2; sếp tự sửa cốt truyện.

## 2026-12-06 · Chốt hồ sơ Tuyết Cơ: lẳng lơ, đùa giỡn, ngọt ngào ma mị

Sếp chốt Tuyết Cơ là **yêu nữ Hợp Hoan Tông**, không phải cô giáo lạnh: giọng ngọt,
thở nhẹ, kéo dài cuối câu, hay trêu; hành vi lẳng lơ, đùa giỡn, ngọt ngào ma mị kiểu
kỹ nữ dụ dỗ đàn ông, nhưng là lả lơi có chủ đích, không buông thả. Khi dạy hoặc chiến
đấu thì lạnh, ngắn, dứt khoát.

### Đã sửa

- `game/tinh_cach.json` — hồ sơ Tuyết Cơ: 6 tính cách, 5 cách nói, câu cửa miệng mới;
  bỏ hồ sơ cũ “giọng lạnh, câu gọn, đùa khô, người thầy”.
- `docs/game/du-lieu/tinh_cach.json` — bản web, chép lại bằng `tools/dong_bo_du_lieu.py`.
- `game/GIONG_NPC.md` — giọng nền ngọt/trêu, thêm biến thể “dẫn dụ, thử lòng”; ghi rõ
  lả lơi là vũ khí có chủ đích, khi dạy/chiến đấu mới lạnh.
- `AGENTS.md` — thêm mục hồ sơ Tuyết Cơ để phiên sau không viết sai.
- `tai-lieu/20-TIEU-CHI.md` — sửa tiêu chí 15 còn ghi hồ sơ cũ.

### Đo

- `python3 -m json.tool game/tinh_cach.json` **OK**; `tools/dong_bo_du_lieu.py --check`
  báo **đã đồng bộ**.
- `node game/_test_engine.js` **255/255**; `python3 game/_test_api.py` **440/440**.
- Không sửa Chương 2; sếp tự sửa cốt truyện. Hồ sơ mới chỉ áp dụng cho chương mới.

## 2026-12-05 · Link thử Chương 2, hạn 5 ngày

Sếp cần một link riêng để thử cốt truyện Chương 2 mà không phải bấm qua Chương 1;
link chỉ dùng 5 ngày, hết hạn thì xoá để báo “không tìm thấy”.

### Đã sửa

- `docs/game/play.html` — thêm `moi=1`: bỏ qua ván đang lưu, mở chương từ cảnh
  đầu và giữ ván cũ ở khoá dự phòng. Thêm `v` để tải dữ liệu chương mới, tránh
  bản lưu tạm của trình duyệt.
- `docs/game/thu-chuong2-7k3m9q.html` — trang thử riêng, tự mở Chương 2 với tên
  Hồng Đức; hết hạn cuối ngày **11/12/2026** (giờ Việt Nam) thì chuyển tới địa
  chỉ không có để báo “không tìm thấy”. Mở kèm `?khoi_phuc=1` để lấy lại ván
  trước khi thử.
- `.github/workflows/xoa-link-thu-ch2.yml` — lịch xoá trang thử và chính tệp lịch
  vào **00:10 ngày 12/12/2026** (giờ Việt Nam).

### Đo

- Mở link thử trên trình duyệt sạch → chuyển đúng tới `play.html?chuong=2&moi=1…`,
  hiện **“Chương 2 · Tiểu hội Thái Nam Sơn Cốc”** và đoạn `c2_p01`.
- Bấm một lựa chọn để sang `c2_p02`, mở lại link thử → quay về `c2_p01`.
- Sau khi mở lại, khoá `hdttl_phien_cu` vẫn giữ ván cũ ở `c2_p02`; ván mới ở
  `hdttl_phien` là `c2_p01`.
- Cú pháp đoạn mã trong hai trang: `node --check` **OK**; `git diff --check` sạch.

## 2026-12-05 · Chương 2: thêm thoại, mở rộng song tu và chiến đấu

Sếp chốt giữ nhịp văn chương 2 hiện tại, chỉ bổ sung thoại và mở rộng các cảnh
song tu / chiến đấu; đồng thời giảm câu lặp.

### Đã sửa

- `game/chapters/chuong2.json` + `docs/game/du-lieu/chuong2.json` — **22/22 đoạn
  có thoại**; thêm thoại người chơi ↔ NPC và NPC ↔ NPC ở chợ, sạp đồ cũ, hẻm
  chặn đường, khe núi, đài tiếp dẫn.
- `c2_p02a`, `c2_p12` — mở rộng cảnh song tu: thêm đối thoại về cái giá, nhịp
  thở, hàn khí / nguyên dương, kinh mạch; giữ mức gợi cảm, không tả tục.
- `c2_p08`, `c2_p10a`, `c2_p10b`, `c2_p11` — mở rộng chiến đấu: thế đao, đỡ đòn,
  phối hợp với Hàn Lập, chỉ điểm của Tuyết Cơ, vết thương và nhịp thở.
- Các cảnh còn lại — thêm thoại ngắn để cảnh có người nói, không chỉ tóm tắt.

### Đo

- **22 đoạn**, **4.573 từ**, **265 câu**, trung vị **11 câu/đoạn**.
- **143 lượt thoại**, **23,8%** số từ nằm trong thoại; **0 câu trùng** nguyên văn.
- Độ dài đoạn: **436–2.231 ký tự**, tất cả trong ngưỡng 300–3.000.
- `tools/kiem_cum_chuong2.py`: **16 đạt / 0 hỏng** (4 đoạn mẫu).
- `tools/kiem_van_phong.py`: không phát sinh lỗi mới; vẫn còn 2 cảnh báo cũ ở
  Chương 1 và 1 cảnh báo #23 báo nhầm ở `c2_p06`.

## 2026-12-05 · Xoá hẳn nhánh tán tu khỏi hai Xưởng, thêm bộ lọc tự động

Sếp báo đã xoá nhánh tán tu trong truyện mà Xưởng ảnh / Xưởng âm thanh vẫn còn.
Kiểm tra thì đúng: truyện đã sạch, nhưng hai Xưởng giữ danh sách riêng nên còn sót.

### Đã sửa

- `tools_server.py` — thêm bộ lọc đọc ảnh + mã đoạn đang có trong
  `game/chapters/chuong*.json`; bỏ nhóm/ảnh không còn xuất hiện. Xưởng ảnh chỉ còn
  **49 thẻ** (7 giao diện + 42 cảnh Chương 1 nhánh môn phái), **14 nhóm**, hai phần
  `chung` và `c1-mon-phai`. Bỏ luôn `c1-tan-tu` khỏi mục lục, hộp nhận, thư viện mẫu.
- `game/du_lieu_am.py` — thêm cùng kiểu lọc: chỉ giữ cảnh tiếng có ảnh còn trong
  truyện. Xưởng âm thanh còn **42 cảnh**, **7 nhóm**; mất hẳn Chợ (3), Miếu (4), Tĩnh (1).
- Xoá **78 tệp**: 27 ảnh (26 ảnh cảnh + ảnh mẫu Đỗ Tam, mỗi ảnh có bản gốc và bản nhỏ)
  và 24 tệp tiếng, gồm 26 cảnh tán tu còn file + `cho.mp3`.
- `docs/assets/library/index.json` — 68 mục → **42 mục**, không còn đoạn `c1_d01`…`c1_d17`.
- `docs/assets/am/danh-sach.json` — ghi lại còn **44 mục** (41 cảnh có file + 3 tệp nhóm; cảnh `ngoc_cot` chưa có file tiếng).
- `game/nen_anh.py`, `game/_test_api.py` — đổi ảnh thử từ `bc_cho_01` (đã xoá) sang
  `bc_tan_xa_sang`; đổi mốc kiểm prompt sang cảnh còn dùng.
- `tools/xuong_monphai.py` — ảnh mẫu Hàn Lập đổi từ `nv_han_lap` (đã xoá) sang
  `nv_han_lap_gap` (ảnh cảnh còn dùng).
- `game/prompt_am.py` — xoá **26 prompt cũ** khỏi nguồn; còn **42 prompt**, khớp
  đúng 42 cảnh tiếng hiện tại.
- `game/du_lieu_am.py` — xoá **26 cảnh cũ** và 3 nhóm Chợ/Miếu/Tĩnh khỏi nguồn;
  nguồn còn **42 cảnh**, **7 nhóm**.
- `tools_server.py` — xoá **26 ảnh cũ**, 12 nhóm cảnh cũ, mục lục/hộp nhận/lưới
  đợt 1 và prompt gộp tán tu khỏi nguồn; chỉ còn ảnh/nhóm đang dùng.
- `tai-lieu/NHAT-KY.md`, `tai-lieu/VIEC-CAN-LAM.md` — xoá **10 mục lịch sử riêng
  của nhánh tán tu** (7 mục nhật ký + 3 mục sổ việc) cùng **2 mục con**. Giữ các câu
  về khái niệm tán tu trong truyện hiện tại, không xoá canon.

### Đo

- `docs/xuong/index.html`: **49** thẻ, **14** nhóm, **0** chữ “tán tu”.
- `docs/xuong-am/index.html`: **42** thẻ, **0** chữ “tán tu”; đề mục còn
  Trận chiến, Núi, Sân tập, Vườn thuốc, Đêm, Làng, Gặp gỡ.
- `game/_test_api.py`: **440 đạt / 0 hỏng** sau khi thêm kiểm nguồn prompt.
- Không còn tệp `docs/assets/scene/{bc_cho_01,bc_tran_lua,nv_kiem_linh,...}.jpg`
  hay `docs/assets/am/{cho_01,tran_lua,mieu_hoang,...}.mp3`.
- Đã đẩy `main` và kiểm trang live: Xưởng ảnh **49 thẻ / 14 nhóm**, Xưởng âm thanh
  **42 thẻ / 7 nhóm**, cả hai **0** chữ “tán tu”.

### Vì sao trước đây vẫn còn

Trang Xưởng không đọc trực tiếp từ truyện. Nó đọc một danh sách chép tay riêng
(`NHOM_CANH` trong `tools_server.py`, `MOI` trong `game/du_lieu_am.py`). Xoá truyện
không tự xoá danh sách đó. Nay danh sách được lọc lại theo truyện mỗi lần dựng trang,
nên lần sau xoá nhánh truyện thì Xưởng tự bỏ theo.

## 2026-12-05 · Xưởng video gửi qua Issue + Release, chặn nốt file thô

Sếp chốt: chặn luôn đường tải file thô còn lại ở Xưởng video.

### Đã sửa

- `tools/build_xuong_video.py` — bỏ ô chọn ảnh từng cảnh, ô chọn nhiều ảnh, ô thả
  video intro và toàn bộ JS `PUT` lên `xuong-inbox/` / `xuong-video-inbox/`.
  - Mỗi cảnh có **📤 Mở Issue để gửi ảnh**, điền sẵn `mã-ảnh: v01`…`v14`.
  - Đầu mỗi phần có **📤 Gửi ảnh cho CẢ PHẦN**, điền nhiều dòng `mã-ảnh` đúng thứ tự.
  - Video intro có **📤 Mở trang tạo Release để gửi video**; `nen-video.yml` tự tải,
    nén, đưa vào game. File thô nằm trong Release, ngoài lịch sử kho.
  - Giữ nút **🔄 Kiểm tra**; bỏ mục token vì kiểm tra công khai được.
- `.gitignore` — chặn `xuong-video-inbox/` như hai hộp nhận kia.
- `AGENTS.md`, `tai-lieu/VIEC-CAN-LAM.md` — cập nhật quy trình.

### Đo

- `docs/xuong-video/index.html`: **14** nút "Mở Issue để gửi ảnh" + **5** nút gửi cả
  phần; **0** `input type=file`; **0** chuỗi `upload/main`, `xuong-inbox`,
  `xuong-video-inbox`; **1** link `releases/new`.
- 19 link Issue sinh đúng `mã-ảnh` (v01…v14), không trùng, đúng thứ tự từng phần.
- JS cú pháp **OK**; bấm **🔄 Kiểm tra** ở cảnh v01 trả "Đã lên trang · 99d9d1a".
- Bấm **📤 Mở Issue** mở đúng Issue `Ảnh trailer v01`, body `mã-ảnh: v01`.

### Ghi chú

- `ghep-video.yml` (đường cắt mảnh cũ) còn trong kho để tham khảo nhưng không còn
  nút nào trên trang gọi tới. Đường chính thức là Release → `nen-video.yml`.

## 2026-12-05 · Xưởng ảnh và Xưởng âm thanh gửi qua Issue

Sếp yêu cầu chặn hẳn đường đưa file thô vào kho.

### Đã sửa

- `tools/build_xuong.py` — bỏ ô chọn ảnh và lệnh `PUT` vào `xuong-inbox`. Mỗi thẻ
  thành link **📤 Mở Issue để gửi ảnh**, điền sẵn `mã-ảnh: <mã>`. Bảng "Gửi" cũng
  mở Issue. Token chỉ còn để **🔄 Kiểm tra** và đổi ảnh bìa.
- `game/tao_xuong_am.py`, `game/xuong_am.js` — nút **📤 Mở Issue để gửi** điền sẵn
  `mã: <mã>`; bỏ `ghPutFile` và hằng `INBOX`; token chỉ còn để kiểm tra.
- `AGENTS.md` — cập nhật quy trình mới.

### Đo

- `docs/xuong/index.html`: **77** nút "Mở Issue để gửi ảnh"; **0** link
  `upload/main/xuong-inbox`.
- `docs/xuong-am/index.html`: **73** nút "Mở Issue để gửi"; **0** chuỗi
  `xuong-am-inbox`.
- Bấm thử trên trình duyệt: mở Issue `title=Tiếng cảnh: cho_01`,
  `body=mã: cho_01` — đúng mã cảnh, không gọi API ghi file.

### Chưa làm

- ~~Trang Xưởng video vẫn tải ảnh cảnh vào `xuong-inbox/` và video vào
  `xuong-video-inbox/`; chưa đổi trong đợt này.~~ → **đã làm ở mục trên** (Issue + Release).

## 2026-12-05 · Chặn hộp nhận file thô, chỉ giữ bản cuối

Sếp yêu cầu: không đưa `xuong-inbox/` và `xuong-am-inbox/` vào kho; chỉ đưa bản cuối.

### Đã sửa

- `.gitignore` — chặn mọi tệp trong hai hộp nhận, chỉ chừa `README.md` và `.gitkeep`.
- `xuong-inbox/README.md`, `xuong-am-inbox/README.md` — đóng cách tải trực tiếp vào
  thư mục; chỉ dùng Issue để tệp thô nằm ngoài lịch sử; chỉ lưu bản cuối vào
  `docs/assets/`.
- `AGENTS.md` — thêm quy tắc hộp nhận.

### Đo

- `git ls-files xuong-inbox xuong-am-inbox` chỉ còn **4 tệp**: 2 `README.md` và
  2 `.gitkeep`.
- `docs/assets/scene`: **72 ảnh gốc + 72 ảnh thu nhỏ**; không có tên `_v1`, `_cu`,
  `_old`.
- `docs/assets/am`: **70 tệp**; không có bản trùng tên.
- Tệp đang dùng khoảng **86 MB**; lịch sử kho **542 MB**.

### Sự cố gặp khi kiểm

- Máy tự động ảnh hỏng ở bước "Commit + đẩy lên main", mã lỗi 128:
  `fatal: pathspec 'assets' did not match any files`. Nguyên nhân: lệnh cũ còn
  `git add -A assets docs game xuong-inbox`, nhưng thư mục `assets/` đã bị xoá từ
  đợt dọn trước. Đây là **lỗi cũ**, không phải cơ chế game và không phải do quy tắc
  hộp nhận mới. Đã sửa `.github/workflows/xuong-anh.yml` thành
  `git add -A docs game xuong-inbox`.

### Chưa làm

- **Chưa xoá bản cũ trong lịch sử.** Xoá tệp đang có không làm giảm 542 MB; muốn giảm
  phải viết lại lịch sử, cần sao lưu đầy đủ và đổi mã mọi lần lưu. Chờ sếp chốt.

## 2026-12-05 · Dọn kho, sửa bài kiểm tra cũ, đưa dữ liệu về một nguồn

Sếp yêu cầu làm 10 việc dọn dẹp, theo thứ tự đã chốt: bản sao riêng, dữ liệu chuẩn
`game/chapters`, giao diện chuẩn `docs/game/play.html`, dọn file trùng trước rồi mới
tính chuyện file nặng.

### Đã sửa

- `game/_test_engine.js` — 10 bài hỏng đều do số cũ, không phải game hỏng. Sửa theo
  dữ liệu thiết kế: `mon_phai` khởi đầu **10 tu vi, 1 bạc, 4 phòng thủ**; công thức
  luyện đan cần **2 bạc** nên bài thử phải tự thêm bạc.
- `game/_test_api.py` — bỏ đường dẫn ghi cứng `/workspace/...`; chỉ kiểm ảnh trong
  `docs/assets/`; thêm `chuong2.json` vào danh sách phục hồi sau khi thử; bỏ bài
  kiểm câu tri kỷ cũ ở `c2_p08` (chương 2 đã viết lại) và bài trần tầng 3 trùng nhánh;
  trong máy tự kiểm tra thì bài bàn giao kiểm commit thay vì cây làm việc (cây có tệp tạm).
- `tools/dong_bo_du_lieu.py` — chép `game/chapters/*.json`, `tinh_cach.json`,
  `xuat_than.json` sang `docs/game/du-lieu/`; có `--check` để máy báo lệch.
- `.github/workflows/kiem-thu.yml` — máy tự chạy khi lưu thay đổi: kiểm dữ liệu khớp,
  kiểm cú pháp Python, chạy bộ kiểm tra engine.
- `.github/workflows/pages.yml` — chép dữ liệu chuẩn trước khi deploy.
- `game_server.py`, `tools_server.py`, `game/ghi_danh_sach_am.py` — chỉ còn **một bản
  tài nguyên** trong `docs/assets/`; đường dẫn cũ `/assets/...` được chuyển sang đó.
- `game_server.py` — sếp chốt **hướng B**: `/game` chuyển hướng sang `/game/` và phục
  vụ `docs/game/play.html`; mọi đường `/game/...` lấy từ `docs/game/`. Xoá
  `game/play.html` (bản Python cũ). Thêm 3 bài kiểm máy chủ phục vụ đúng tệp docs.
- Xoá `assets/` (149 tệp, tất cả trùng hoàn toàn với `docs/assets/`) và 4 ảnh tạm
  `.agent_tmp/`.
- `docs/game/play.html` — hiện ảnh thu nhỏ `scene/nho/` trước; bấm vào mới tải ảnh gốc.
  Thêm 2 ảnh thu nhỏ còn thiếu (`bc_tran_lua_2_hoi.jpg`, `bc_tran_lua_3_hoi.jpg`).
- Chuyển `docs/nhap` → `tai-lieu/nhap`; `docs/luu-tru/ban-thao` →
  `tai-lieu/luu-tru/ban-thao`. Sửa link tương đối trong 19 tệp HTML.
- `tools/ban_giao.py` + `game/_test_api.py` — hai link bản thảo/sơ đồ chuyển sang
  GitHub, vẫn đủ **6 link**.
- `tools/bao_cao_dung_luong.py` — báo tệp nặng nhất và dung lượng lịch sử.
- `SPEC.md` — ghi chú phần công nghệ đã cũ.

### Đo

- JS: **255 đạt / 0 hỏng** (trước: 245/10).
- md5 bốn tệp dữ liệu khớp từng cặp, ví dụ `chuong1.json`:
  `ff33ebb0d74e2146b6b5148740d05748` ở cả hai nơi.
- Máy chủ chạy lại: `/game` trả **200**; `/assets/scene/bc_cho_01.jpg` trả **200**
  (189.786 byte); `/assets/am/cho.mp3` trả **200** (159.844 byte).
- Trình duyệt tải **3 ảnh thu nhỏ** (`/assets/scene/nho/...`); bấm ảnh mới sinh thêm
  request ảnh gốc `bc_san_tap_ngay.jpg` — đúng ý.
- Tệp đang dùng: **78,2 MB** (trước khi bỏ bản trùng khoảng 106 MB).
- 72 ảnh cảnh có đủ 72 ảnh thu nhỏ.
- API máy chủ: **432 đạt / 0 hỏng** sau commit (thêm 3 bài kiểm trang `/game`).
- Máy chủ: `/game` trả **301** sang `/game/`; `/game/` trả đúng md5
  `e8369a333692f613b86e3e57ce769c72` của `docs/game/play.html`; `engine.js` và
  `du-lieu/chuong1.json` trả **200**.
- Trình duyệt thật: mở `/game/`, bỏ qua video, thấy thẻ xuất thân; nhập tên, bấm
  **Bắt đầu**, hiện chương 1; bấm lựa chọn **Ra sân tập**, hiện đoạn tiếp theo.

### Chưa làm

- **Chuyển file nặng sang kho riêng**: mới có báo cáo. Tệp lớn nhất là
  `docs/assets/video/intro.mp4` **13,6 MB**. Cách này chỉ chặn phình thêm; muốn giảm
  lịch sử cũ phải viết lại lịch sử, chưa được phép.

## 2026-11-17 · Chốt (B): 2 lối kết đều tử địch + đồng bộ tên chương 2

Sếp chốt **(B)**: chương 2 còn **2 lối kết mỗi nhánh, cả hai đều tử địch**; bỏ hẳn
trục hảo hữu. Bản đồ cũ ghi 4 lối (thắng/thua × hảo hữu/tử địch) — nay thay.

### Đã sửa

- `tai-lieu/CO-2-CHUONG2.md` — mục đầu (chốt cũ gạch ngang, ghi chốt mới kèm ngày
  và lý do), mục 2 (ma trận 4 → 2 lối, bảng điều kiện bỏ `da_noi_sach`), chặng 6
  (sơ đồ 4 nhánh → 2 nhánh), nhánh P, thứ tự thi công.
- `AGENTS.md` — mục chương 2 ghi rõ "phương án B, 2026-11-17".
- `tools/tao_chuong2.py` + hai JSON — tên chương về lại **"Tiểu hội Thái Nam Sơn Cốc"**
  cho khớp câu cuối chương 1 (`*Chương sau: Tiểu hội Thái Nam Sơn Cốc.*`).
  Trước đó em đổi thành "Thái Nam Tiểu Hội" mà không đối chiếu câu chuyển chương,
  gây lệch tên.
- `game/_test_engine.js` — test tên chương đổi thành "khớp câu cuối chương 1".

### Đo

- Python **525 đạt / 0 hỏng** (sau khi ghi mục này).
- JS **341 đạt / 0 hỏng**.
- Kiểm cụm **16 đạt / 0 hỏng**, 4 đoạn.
- md5 hai nguồn khớp `1f74259b`.

### Ghi chú về token GitHub

Token không hết hạn: `OH_GIT_CREDENTIAL_ACCESS_TOKEN_GITHUB` là JWT sống **12 giờ**
(không phải 3 tháng), nhưng credential helper `git credential fill` trả token khác
dài 40 ký tự, **còn tốt** — gọi `api.github.com/user` ra **HTTP 200, login
huuducbkb**, quyền repo `push: true`, `admin: true`. Lần trước em kết luận "token
hết hạn" là **sai**, vì em chỉ thử biến môi trường mà không hỏi credential helper.

## 2026-11-17 · Sửa canon "số tấm Thăng Tiên Lệnh" + dựng khung viết Chương 2 theo cụm

Sếp chốt: **chỉ MỘT tấm Thăng Tiên Lệnh, nằm trong túi Kim Quang Thượng Nhân**
(không phải Hàn Lập mang theo, không phải ba tấm).

### Vì sao phải sửa — tài liệu tự mâu thuẫn

Cùng tệp `tai-lieu/CANON-THAI-NAM.md` nói ba lần ba kiểu:

| Dòng (trước khi sửa) | Câu | Hàm ý |
|---|---|---|
| 24 | "Vật mang theo: **Thăng Tiên Lệnh**…" | Hàn Lập có sẵn 1 tấm |
| 40 | "Kim Quang… giữ một Thăng Tiên Lệnh **khác**" | có tấm thứ 2 |
| 43 | "đoạt túi: **thêm một** Thăng Tiên Lệnh" | cộng vào → tổng 3 |

`game/engine.py:741` + `docs/game/engine.js:421` lại ghi "chỉ có **ba tấm**".

### Đã sửa 5 chỗ

- `tai-lieu/CANON-THAI-NAM.md` dòng 24, 40, 43, 86 — Hàn Lập **không** mang lệnh;
  Kim Quang giữ **tấm duy nhất**; đoạt túi là **được** tấm ấy, không phải "thêm".
- `AGENTS.md` dòng 551 — cùng nội dung.
- `game/engine.py:741` + `docs/game/engine.js:421` — "ba tấm" → "một tấm, trong túi
  Kim Quang Thượng Nhân".

### Dựng khung viết theo cụm (4 đoạn/lượt, sếp duyệt mới làm tiếp)

- `tools/tao_chuong2.py` — gộp các cụm trong `tools/chuong2/` rồi ghi **cả hai**
  nguồn (`game/chapters/` + `docs/game/du-lieu/`), nên Two-source không thể lệch.
- `tools/kiem_cum_chuong2.py` — 16 phép kiểm/cụm: mã đoạn, độ dài ≥300, **không
  gán ảnh**, đích có thật, hai lựa chọn không cùng đích, đoạn cụt, **từ cấm canon**,
  NPC phải có hồ sơ tính cách, khoá hiệu ứng phải là khoá engine hiểu.
- `tools/chuong2/cum_d01_d04.py` — **4 đoạn đầu nhánh Tán tu** (`c2_d01`→`c2_d04`).
- Xoá `tools/viet_dot1.py` — tệp sinh 4 lối kết **có hảo hữu**; sếp chốt chương 2
  **chỉ còn 2 lối kết, đều tử địch**.

### Đo — máy kiểm có thật sự bắt lỗi?

Cố tình cài 7 lỗi vào cụm 1, chạy `kiem_cum_chuong2.py` sau từng lỗi:

| Lỗi cài vào | Máy kiểm |
|---|---|
| gán `hinh_anh` cho một đoạn | **bắt** |
| hai lựa chọn cùng đích | **bắt** |
| đoạn ngắn <300 ký tự | **bắt** |
| chèn "ba tấm" (phạm canon) | **bắt** |
| đích trỏ `c2_d99` (không có) | **bắt** |
| NPC "Người Bí Ẩn" (không hồ sơ) | **bắt** |
| khoá hiệu ứng `gap_npc_sai` | **bắt** |

7/7 bắt được. Cụm 1 sạch: **16 đạt / 0 hỏng**.

### Chưa ghi `chuong2.json` ra đĩa — và vì sao

`engine.kiem_chuong()` **từ chối nạp** chương có đích trỏ vào hư không:

```
ValueError: chuong2.json hỏng: c2_d04 → 'c2_d05' không có đoạn này;
            doan_dau_theo_nhom[mon_phai] → 'c2_p01' không có đoạn này
```

Viết 4 đoạn/lượt thì đuôi cụm luôn trỏ vào cụm sau **chưa viết** → ghi ra là
`load_chuong(2)` ném lỗi, cả web lẫn test gãy. Nên 4 đoạn nằm trong
`tools/chuong2/cum_d01_d04.py`, `chuong2.json` **chưa sinh**. Cần sếp chốt cách
(ví dụ: viết đủ 36 đoạn một nhánh rồi mới sinh file, hoặc cho phép "cụm chưa xong"
làm đuôi tạm).

### Đo

`node game/_test_engine.js` **333/0** · `python3 game/_test_api.py` **516/1**
(1 hỏng là khối BG đòi cập nhật nhật ký + sổ việc — chính là mục này).

---

## 2026-11-17 · Gỡ Chương 2 khỏi dự án (xoá dữ liệu + nội dung, game chạy chỉ với Chương 1)

Sếp yêu cầu gỡ Chương 2. Đã xoá **9 tệp** và sửa 5 tệp để game + test không gãy.

### Xoá

`game/chapters/chuong2.json` · `docs/game/du-lieu/chuong2.json` ·
`docs/luu-tru/ban-thao/chuong2-{mon-phai,tan-tu}.{html,md}` ·
`docs/nhap/{chuong2-canon,chuong2-thai-nam,cot-truyen-chuong2}.html`

### Sửa — test phải BỎ QUA chương thiếu, không được đỏ

- `game/_test_api.py` + `game/_test_engine.js`: thêm `co_chuong(so)` / `CO_CHUONG(so)`;
  mọi khối kiểm **nội dung** Chương 2 in `⤼ … bỏ qua`.
- Khối kiểm **cơ chế** (ngân sách ngày, chợ linh thạch, pháp bảo theo phẩm, buff,
  sang chương) vẫn chạy: nạp một **chương 2 rỗng** (`__c2_tam`) chỉ để engine có
  chỗ đứng. Ghi rõ trong code: đó là chỗ tạm cho test, không phải nội dung.
- Python nạp engine qua **hai đường** (`engine` và `game.engine`) → hai `_cache`
  riêng; hàm `_cai_chuong_tam()` cài cho cả hai, và mở luôn `co_chuong` (vì
  `sang_chuong` hỏi đĩa chứ không hỏi cache).

### Sửa — lỗi thật do xoá chương

- `xuong_tu_dong.py`: `CHUONG_FILES` nay **lọc theo tệp có thật**. Trước đây cứng
  `chuong2.json`, nên `/luu_loat` (lưu ảnh Xưởng) ném `FileNotFoundError` → 500.
  Đã thử lại: lưu 1 ảnh trả `ok: true`.
- `tools/tao_so_do_cot_truyen.py`: đọc chương thiếu thì trả khung rỗng; trang sơ đồ
  chỉ còn Chương 1, phạm vi ghi "Chương 1".

### Đo

`node game/_test_engine.js` **333 đạt / 0 hỏng** ·
`python3 game/_test_api.py` **516 đạt / 1 hỏng** — chỗ hỏng duy nhất là chốt bàn
giao (`thieu_trong_cay`), chính mục nhật ký này giải.

### Xoá tiếp 3 trang báo cáo tĩnh cũ (sếp chốt "xoá")

`docs/nhap/{ban-dong-hanh,giong-npc-theo-hao-cam,vat-pham-va-ket-xau}.html` và
`tools/tao_bao_cao_ban_dong_hanh.py` — tool chỉ phục vụ Chương 2, chạy lại thì
`FileNotFoundError`.

Dọn theo:

- `docs/nhap/index.html`: bỏ 3 thẻ card chết (`ban-dong-hanh`, `chuong2-thai-nam`,
  `cot-truyen-chuong2`); sửa `href="xuong-am/"` → `../xuong-am/` (link gãy có sẵn).
  Kiểm lại: **0 link gãy** trong trang.
- `tools/tao_so_do_cot_truyen.py`: bỏ hẳn mục chương khi chương không có đoạn —
  trước đây in tiêu đề `# CHƯƠNG 2 —` trống rỗng.
- `tai-lieu/VIEC-CAN-LAM.md`: 3 mục treo trỏ vào trang đã xoá → gạch bỏ.

Đo lại sau khi xoá: JS **333/0** · Python **517/0**.

## 2026-11-17 · Viết lại chương 2 — ĐỢT 1: đoạn giao + 4 lối kết nhánh D

Sếp chốt: bắt đầu viết, **viết cả hai nhánh cho xong** (không theo nhịp từng đoạn),
duyệt đề xuất của agent. Hai câu 3–4 trước đây còn treo thì sếp duyệt luôn:
**câu 3 = Hướng A** (sổ tay Mạc Đại Phu, 17 tên / 14 gạch / 3 trắng),
**câu 4 = viết lại phía P cho 13 cặp trùng**, giữ phía D làm chuẩn.

### Đợt 1 đã làm (nhánh D)

Thêm 8 đoạn mới: `c2_d_doi_dau` (đoạn giao) → `c2_d_thang` / `c2_d_thua` →
4 lối kết `c2_d_thang_hao_huu`, `c2_d_thang_tu_dich`, `c2_d_thua_hao_huu`,
`c2_d_thua_tu_dich`, cộng nhánh phụ `c2_d_bo_di` (không đánh).

Nối dây: `c2_d27c_thang` → `c2_d_doi_dau` (trước đây chết ở `c2_d28`).

### HAI BỘ SỐ HÀN LẬP — thay đổi engine

Trước: một hằng số `TL_HAN_LAP` (`he: "moc"`, sinh_luc 24). Nay: `TL_HAN_LAP_D`
và `TL_HAN_LAP_P`, **hệ trung tính** (`he: ""`) — canon `CANON-THE-GIOI.md` dòng 149:
Hàn Lập **tứ linh căn**, người chơi thiên linh căn. Để `moc` là sai: hệ kim khắc mộc
1.5×, nên ai cầm đao (kim) ăn thêm 1.5× — đó là một trong ba nguyên nhân tỉ lệ nhảy cóc.

Vì sao phải hai bộ: **nhánh P mạnh hơn nhánh D ở CẢ BỐN chỉ số**
(D: máu 336/công 18/thủ 7/tốc 9 · P: máu 384/công 22/thủ 9/tốc 11), nên với **mọi**
đối thủ P luôn thắng ≥ D. Quét 48 ô (máu 40–120 × công 10–20) **không có ô nào**
cho cả hai nhánh cùng 40–90%. Hai nhánh là hai dòng thời gian riêng (luật A) nên
mỗi nhánh có lần gặp Hàn Lập riêng — hai bộ số là cách đúng, không phải mẹo.

| Bộ | máu | công | thủ | bạo kích | D/P tầng 6 + Huyền Thiết Đao |
|---|---|---|---|---|---|
| `han_lap_d` | 44 | 16 | 16 | 45 | **58%** (mục tiêu 60%) |
| `han_lap_p` | 50 | 20 | 16 | 10 | **70%** (mục tiêu 70%) |

Tay không vẫn thua gần chắc (0% / 2%) — giữ ý "phải chuẩn bị mới thắng".

### Số đo

| Phép đo | Kết quả |
|---|---|
| `node game/_test_engine.js` | **411 đạt / 0 hỏng** (+7) |
| `python3 game/_test_api.py` | **595 đạt / 3 hỏng** → đang sửa |
| `tools/kiem_viet_lai.py` | 174 đoạn · 8 ✅ · 166 ⬜ · khớp |
| `tools/kiem_noi_tiep.py` | 0 cụm lặp |
| `tools/kiem_hai_nhanh.py` | 13 cặp (chưa đụng — đợt 4) |
| md5 hai nguồn | `7324c9ec` (giống nhau) |

### Còn lại

Đợt 2–6: sửa `c2_d15`/`d16a`/`d16b`/`d22`/`d20`/`d27c_thang`/`d27c_thua`,
quét 24 tiêu chí nhánh D, viết lại 13 cặp trùng phía P, 4 lối kết nhánh P.

---

Nằm ở `tai-lieu/` (ngoài `docs/`) nên **không bị Pages phục vụ ra web công khai**.

## 2026-11-17 · Engine: thêm bảng đối thủ + Hàn Lập làm đối thủ trận cuối chương 2

Sếp chốt: **cách A** (Hàn Lập tầng 9 nhưng đã kiệt) · cho sửa engine · duyệt test chặn ·
đột phá tầng 6 **sau trận**.

### Vì sao phải sửa engine

Hai dòng **viết cứng một đối thủ** — thêm đối thủ thứ hai là lỗi ngay:

| File | Dòng cũ |
|---|---|
| `docs/game/engine.js` | `const doi_thu = (lc.tran_dau.doi_thu === TL_TA_TU.ma) ? TL_TA_TU : null;` |
| `game/engine.py` | `doi_thu = TL_TA_TU if tran.get("doi_thu") == TL_TA_TU["ma"] else None` |

### Đã sửa

- Thêm `TL_HAN_LAP` (tầng 9, `sinh_luc: 24`, `tan_cong: 18`, `phong_thu: 12`,
  `thuong_linh_thach: 0`) vào **cả hai** engine.
- Thêm bảng `TL_DOI_THU` tra theo mã, thay hai dòng so sánh cứng.
- Thưởng linh thạch đọc `thuong_linh_thach` của từng đối thủ: Hàn Lập chạy cùng túi
  nên **không lục được gì** — khớp ý "hắn luôn có cách chạy trốn".

### Vì sao `sinh_luc: 24`

Mô phỏng 400–800 trận/tổ hợp. Tỉ lệ thắng **không có vùng trung gian** — có pháp bảo
thì 100%, tay không thì gần 0% (pháp bảo cộng thẳng `tan_cong` + `xuyen_giap`).
Chọn 24 để: **có Huyền Thiết Đao → thắng**, **tay không → thua**. Thắng/thua phản ánh
việc người chơi có chuẩn bị, đúng cách A.

### Số đo

| Bộ test | Trước | Sau |
|---|---|---|
| `node game/_test_engine.js` | 400 đạt / 0 hỏng | **404 đạt / 0 hỏng** (+4) |
| `python3 game/_test_api.py` | 583 đạt / 0 hỏng | **588 đạt / 0 hỏng** (+5) |

### Đã thử phá để chắc test chặn thật

Xoá Hàn Lập khỏi `TL_DOI_THU` ở cả hai engine → **cả hai bộ báo đỏ**:
`✗ bảng đối thủ có Hàn Lập`. Khôi phục xong mới xanh lại.

### Chưa làm

Chưa sửa một chữ nào trong `chuong2.json` / `du-lieu/chuong2.json` (md5 vẫn `170ae5f0`).
Chưa dựng 4 lối kết, chưa thêm `tran_dau` với Hàn Lập vào JSON.

---

## 2026-11-17 · Dựng 5 lớp chống quên + bản đồ cốt truyện chương 2

Sếp chốt: **câu 6 = (A)** hai nhánh KHÔNG giao nhau · **duyệt 5 lớp** · viết **nhánh D trước**.
Đã dựng xong **hạ tầng**, chưa sửa một chữ nội dung nào.

### Sếp đã chốt (ghi lại để phiên sau không hỏi lại)

| Câu | Sếp chốt |
|---|---|
| 1. Số lối kết | **(b) 4 lối**: thắng/thua × hảo hữu/tử địch |
| 2. Mức "tử địch" | **(c)** cướp của nhau — nhưng **Hàn Lập không bao giờ bị giết**, hắn luôn có đường chạy |
| 3–4. Sổ tay + cảnh trùng | Giao cho agent viết lại rồi hỏi sau |
| 5. Nhịp | **(a)** từng đoạn một — kèm 5 lớp chống quên |
| 6. Hai nhánh gặp nhau? | **(A)** KHÔNG giao nhau |

### Năm lớp đã dựng (đo được)

| Lớp | File / tool | Trạng thái |
|---|---|---|
| 1 | `tai-lieu/VIET-LAI-CHUONG2.md` — sổ 166 dòng | ✅ dựng, đang 166 `⬜` |
| 2 | `tools/kiem_viet_lai.py` | ✅ **đã thử bắt lỗi**: đánh dấu ✅ cho `c2_d01` mà chưa sửa → báo `[LỖI A]` đúng |
| 3 | `tai-lieu/CO-2-CHUONG2.md` — bản đồ cốt truyện | ✅ dựng, có ma trận 4 kết + bản đồ 87 đoạn nhánh D |
| 4 | mục 🚧 trong `AGENTS.md` | ✅ thêm, nạp tự động mỗi phiên |
| 5 | khối **VL** trong `game/_test_api.py` | ✅ 3 phép kiểm mới |

### Số đo

| Phép đo | Trước | Sau |
|---|---|---|
| `game/_test_api.py` | 580 đạt | **583 đạt / 0 hỏng** |
| `kiem_viet_lai.py` | — | 166 đoạn · ⬜ 166 · **khớp** |
| md5 hai nguồn | `170ae5f0` | `170ae5f0` (chưa đổi nội dung) |

### Chưa làm

Bước 1 của thứ tự thi công: dựng **4 đoạn kết** nhánh D + đoạn giao. Chờ sếp duyệt
bản đồ cốt truyện (`CO-2-CHUONG2.md`) trước.

---

## 2026-11-17 · Thêm tiêu chí #22/#23/#24 + hai tool kiểm mới

Sếp duyệt bổ sung 3 tiêu chí và 2 tool. Đã làm xong phần **công cụ**, chưa sửa nội dung.

### Đã thêm vào `tai-lieu/20-TIEU-CHI.md` (21 → **24 tiêu chí**)

| # | Nội dung |
|---|---|
| **22** | Câu kết đoạn là **tóm tắt trừu tượng** thay cho cảnh cụ thể |
| **23** | **Lựa chọn không đủ thông tin để cân** |
| **24** | Đoạn kể **việc không hề xảy ra** (bịa chi tiết) |

### Hai tool mới

- `tools/kiem_van_phong.py` — #22 + #23.
- `tools/kiem_hai_nhanh.py` — quy tắc phụ "Hai dòng thời gian" (hai nhánh dùng
  chung một cảnh).

### Số đo (bằng chứng)

| Phép đo | Kết quả |
|---|---|
| `kiem_van_phong.py` | #22 **20 chỗ** · #23 **3 chỗ** |
| `kiem_hai_nhanh.py` chương 1 | **0 cặp** vượt 0.80 |
| `kiem_hai_nhanh.py` chương 2 | **13 cặp** vượt 0.80 |
| Trong đó trùng **100% byte** | `c2_p19 == c2_d22`, `c2_p23c_thang == c2_d27c_thang` |
| `game/_test_api.py` | **579 đạt / 1 hỏng** — hỏng đúng khối BG "quên bàn giao", đã ghi mục này |

### Vì sao phải có `kiem_hai_nhanh.py`

Quy tắc "Hai dòng thời gian" đã có trong tài liệu từ lâu nhưng **không tool nào
kiểm**. Chương 2 vi phạm **13 lần** mà 580 test vẫn xanh. Nay chạy tool là đỏ ngay.

### Chưa làm (chờ sếp chốt)

Viết lại toàn bộ chương 2 theo 24 tiêu chí, mỗi nhánh 2 lối kết (tử địch / hảo hữu
với Hàn Lập). Đã nêu 6 câu hỏi, chờ sếp trả lời.

---

## 2026-11-17 · `c2_p07`: sửa câu giảng Trúc Cơ — sai canon "một bậc", thay bằng "khác loại"

Sếp thấy câu này **kỳ**:

> "Trên Luyện Khí một bậc. Một bậc thôi, nhưng khoảng cách giữa hai bậc ấy là khoảng cách
> giữa người biết bơi và người biết đi trên nước." — "Ta từng ở bậc đó. Rất lâu rồi."

### Bốn lỗi

1. **Sai canon.** `CANON-THE-GIOI.md`: `Luyện Khí tầng 1…13` rồi mới `Trúc Cơ`. Trúc Cơ
   **không phải** "trên Luyện Khí một bậc" — người chơi đang tầng ba/bốn, cách 9–10 tầng.
   Đọc ra thành *"hơn ngươi một tầng"*.
2. **Hai vế không song song.** *"biết bơi"* (ai cũng làm) so với *"đi trên nước"* (thần
   thông). Lại là thành ngữ Trung dịch thẳng (水上行走), tiếng Việt không có hình ảnh đó.
3. **Câu sau phá câu trước.** Vừa nói bậc ấy xa không tưởng, rồi khoe *"Ta từng ở bậc đó"* —
   đang báo nguy mà lại khoe, rớt hết căng thẳng.
4. **Bỏ sót mốc canon.** `CANON-THE-GIOI.md` chưa ghi Trúc Cơ là chỗ **đổi xác**. Đã bổ sung.

### Sếp sửa, rồi em sửa tiếp — ba vòng

Sếp viết: *"Ngươi sống được bao lâu? … Luyện Khí Kỳ cũng chỉ 150 năm… thoát thai hoán cốt
phàm nhân"*. **Hai chỗ sếp hay hơn em**: thêm *"nếu không đột phá"* (nhân vật có hy vọng,
và hy vọng đó mới là thứ bị đập vỡ), và dùng đúng chữ **thoát thai hoán cốt** của Vong Ngữ.

Nhưng bốn chỗ phải sửa:

| Vấn đề | Sửa |
|---|---|
| **"150 năm"** sai canon (Luyện Khí ~100, nguyên tác *"与凡人无异"*), và **đá lại chính luận điểm** "vẫn là phàm nhân" — sống 150 năm thì đâu còn phàm | bỏ con số, dùng *"Đột phá rồi cũng chỉ đến thế"* |
| **"Đúng vậy"** lệch logic: khen "đúng" cho câu *60–70*, rồi đưa *150* | cùng cách sửa trên |
| *"Luyện Khí **Kỳ**"* (K hoa) · *"**150**"* (chữ số Ả-rập) | canon viết `Luyện Khí kỳ`; **cả chương 2 không có chữ số Ả-rập nào** |
| *"thoát thai hoán cốt **phàm nhân**"* — gắn danh từ sau động từ, câu gãy | *"đã thoát thai hoán cốt"* |

**Điểm cốt lõi em nhận ra sau ba vòng**: **tuổi thọ là trục yếu.** Canon chỉ cho Trúc Cơ
~200 năm, gấp đôi Luyện Khí — **không đủ** để nói "lạch trời". Trục thật là **bay được /
không bay được** và **còn xác phàm / đã hoán cốt**. Và người áo trắng **đang đứng trên kiếm**
ngay đoạn trên — bằng chứng có sẵn, không cần giảng.

### Bản chốt

> "Trúc Cơ?"
> "Ngươi sống được bao lâu?" — Nàng hỏi.
> "Ta không biết. Sáu bảy chục năm, nếu không đột phá."
> "Đột phá rồi cũng chỉ đến thế." — Nàng nói, giọng chậm lại. — "Luyện Khí vẫn là xác phàm:
> ăn cơm, ngủ, chết vì một nhát dao. **Mười ba tầng cũng không bay được.** Còn hắn thì đã
> thoát thai hoán cốt — hai ba trăm năm, và hắn bay. Ngươi với hắn không cùng một loại người nữa."

Đã kiểm: `Nàng hỏi`, `giọng chậm lại`, `xác phàm`, `Mười ba tầng`, `không bay`, `cùng một
loại người`, `thoát thai` — **đều 0 lần** trong chương trước khi thêm. Riêng *"trăm năm"*
đã có 4 lần nên **không dùng**.

**Chỉ `c2_p07`** có câu này; nhánh Tán tu (`c2_d11`) do kiếm linh dẫn, không có đoạn giảng
cảnh giới → không cần port.

**Kiểm:** md5 `170ae5f0`, Python **580/0**, JS **400/0**, quét tuyệt đối exit 0.

## 2026-11-17 · Ba lỗi liền: lặp cảnh thung lũng (#12), lặp "Nàng ngừng" (#13), mâu thuẫn tầng tà tu

Sếp giao **"làm 2 việc luôn và cái mâu thuẫn tà tu"**.

### 1. #12 — hai đoạn liền tả cùng một cảnh thung lũng

`c2_p06` kết bằng *"Một thung lũng đầy lều trại, đèn lồng treo khắp nơi"*, rồi
`c2_p07` mở ra và **tả lại y hệt**: *"thung lũng trải ra như một cái chợ khổng lồ:
hàng trăm lều trại dựng san sát, đèn lồng treo thành dãy"*.

**Phát hiện thêm khi kiểm**: cặp `c2_d10`/`c2_d11` (nhánh Tán tu) **lặp y hệt** —
cùng một câu, cùng một vị trí. Nên phải sửa **cả hai nhánh**, không chỉ nhánh môn phái.

| | Trước | Sau |
|---|---|---|
| `p07` | tả lại cảnh thung lũng | *"Ta bước xuống dốc. Con đường mòn dẫn thẳng vào chỗ ồn nhất."* |
| `d11` | tả lại y hệt | *"Ta nhìn xuống. Chân ta chưa nhấc, nhưng mắt ta đã đi trước."* |

Lần viết đầu em để `p07` kết bằng *"Bây giờ — Chúng ta xuống"*, nhưng câu ngay trên đã
là *"Xuống dưới kia"* → lặp ý. Đã đổi. Ở `d11` cũng vậy: em viết *"Xuống đi"* trùng
*"Xuống dưới kia đi"* và *"giọng khô"* trùng *"khô như đá"* ngay trên → đã bỏ cả hai.

### 2. #13 — "Nàng ngừng" 19 lần

Thay 18 chỗ bằng câu khác, mỗi câu dùng **tối đa 2 lần**:

`Nàng nói, không đổi giọng` · `Nàng thở ra` · `Giọng nàng đổi` · `Nàng hạ giọng` ·
`Nàng nói chậm` · `Nàng nói tiếp` · `Nàng nói, rất khẽ` · `Nàng nói` ·
`Nàng nhìn sang chỗ khác` · `Nàng đáp ngay` · `Nàng nói, như nhớ lại` ·
`Nàng nói, giọng đã mỏng` · `Rồi nàng không nói nữa`

**19 → 1.** Làm luôn cho kiếm linh: `Nó ngừng` **7 → 2**.

**Một lỗi em tự mắc rồi tự bắt**: lần đầu em dùng *"Nàng nói chậm"* **4 lần** — tức là
đổi một cụm lặp thành một cụm lặp khác. Đã siết còn 2.

### 3. Mâu thuẫn tà tu — gốc là **hai nhóm khác nhau bị gộp làm một**

- `c2_d22c_0` / `c2_p19c_0`: đêm đó **ba kẻ** — *một tầng bốn, hai tầng ba*.
- `c2_d24b` / `c2_p21b`: *"một tên tà tu thấp nhất ở đây cũng **tầng năm**"*.

Đọc kỹ thì đây **không phải lỗi số** mà là **lỗi logic**: câu "thấp nhất cũng tầng năm"
hàm ý cả bọn đều từ tầng năm trở lên — mà ba kẻ kia chỉ tầng ba, tầng bốn. Và nó cũng
vô tình nói rằng trận đánh đêm ấy là vô vọng, trong khi người chơi **sống sót được**.

**Cách sửa: tách làm hai nhóm, giữ nguyên mọi con số.**

> "Đêm nay chúng chỉ cho ba tên đi bắt người — một tầng bốn, hai tầng ba. Nhưng kẻ
> **sai khiến** ba tên ấy thì khác. Hắn tầng năm — {hon_nguoi}. {loi_khuyen}"

Sửa ở **cả 4 chỗ** (`d24b`, `p21b` và bản song song). Thêm một câu ở `d27c_0` và
`p23c_0` để kẻ tầng năm trong trận **rõ là kẻ khác** ba tên bắt người:

> "Ba tên bắt người đã đi từ lâu. Kẻ này ở lại — và khí tức hắn dày hơn hẳn ba tên kia."

**Một lỗi em tự mắc rồi tự bắt (lần 2)**: em viết *"Gặp hắn thì ngươi **không đánh được
đâu**"* — đúng loại **câu tuyệt đối** của #21, và nó phá luôn `{loi_khuyen}` (hàm này
tính tỉ lệ thắng thật; người luyện tầng sáu thắng tà tu tầng năm 98%). Đã trả lại
`{hon_nguoi}` + `{loi_khuyen}`.

Em cũng **hoàn nguyên** một sửa ở `c2_p19c_0`: định thêm cảnh báo tầng năm vào đó,
nhưng `c2_p19b` ngay trước **đã** cảnh báo ba kẻ → thêm nữa là lặp (#12).

**Kiểm:** md5 hai bản khớp `f3bb4f39`. Python **580/0**, JS **400/0**,
`kiem_tuyet_doi.py` exit 0, CAO thiếu dẫn chứng **0**. Dựng lại 4 đầu ra.

## 2026-11-17 · `c2_p06`: viết lại ba lượt thoại linh khí đậm/loãng (cách A)

Sếp chốt **cách A** và hai điều chỉnh sau khi em trình ba chỗ gãy.

### Ba chỗ gãy (em trình, sếp duyệt)

1. **Hỏi lệch**: Tuyết Cơ vừa nói *"Loãng"*, người chơi hỏi lại *"Đậm là tốt hay xấu?"*.
2. **Đáp lạc đề**: hỏi về độ **đậm**, nàng đáp về **ngọc cốt**. Câu ấy là bản chép gần
   nguyên văn từ `c1_p09b` — cảnh ký khế ước — bị bê sang ngữ cảnh khác.
3. **Sai canon (#21)**: *"Nhưng cũng có nghĩa là ở đây có nhiều kẻ mạnh hơn ngươi"* —
   chữ "cũng có nghĩa là" phải nối vào *linh khí đậm*, mà nàng vừa nói **loãng**.
   Sự thật là cốc này đông kẻ mạnh vì **tụ tán tu bốn phương**, không vì đất tốt.

### Đã sửa

| | Câu |
|---|---|
| Cũ | "Đậm là tốt hay xấu?" / "Với ngươi thì tốt. Ngươi hấp thu linh khí nhanh gấp mấy lần người thường." … "Nhưng cũng có nghĩa là ở đây có nhiều kẻ mạnh hơn ngươi rất nhiều." |
| Mới | "Loãng là tốt hay xấu?" / "Với người thường thì xấu. Tu chậm." — Giọng nàng đổi. — "Với ngươi thì khác. **Ta đã nói với ngươi rồi** — ngọc cốt hấp thu linh khí nhanh gấp mấy lần người thường." / "Vậy ở đây ta không thiệt." / "Đừng mừng." — Nàng nói. — "Đáng lo không phải chỗ đất. Là người. Cái cốc này **tụ tán tu bốn phương**, kẻ mạnh nhiều hơn ngươi tưởng. Đi cẩn thận." |

Hai điều chỉnh sếp chốt:
- **Giữ** câu "hấp thu nhanh gấp mấy lần" nhưng thêm *"Ta đã nói với ngươi rồi"* → thành
  cố ý nhắc lại, hết bị coi là chép lặp. **Đã kiểm**: câu gốc nằm ở `c1_p09b`, cùng
  nhánh `p_*`, nên nhánh môn phái **thật sự đã nghe** — câu nhắc lại đứng được.
- **Đổi** *"gần như xúc động"* → *"gần như thất vọng"* (nàng từng ở tông môn, thấy chỗ
  loãng phải thất vọng, không xúc động).

### Một chỗ em tự siết thêm để không mắc #19

Lần viết đầu em để *"Đáng lo không phải **linh khí**"* — đoạn thành 3 lần "linh khí"
trong 5 câu, chạm tiêu chí #19. Đã đổi thành *"không phải **chỗ đất**"*. Còn "người"
4 lần nhưng rải trên 16 câu, dưới ngưỡng.

### Thêm một chỗ em thấy nhưng CHƯA sửa

`c2_p06` kết bằng *"Ta chọn nhánh vòng xuống… thấy thung lũng đầy lều trại"*. Đoạn sau
`c2_p07` lại **tả lại** đúng cảnh ấy: *"thung lũng trải ra như một cái chợ khổng lồ:
hàng trăm lều trại dựng san sát, đèn lồng treo thành dãy"*. Hai đoạn liền tả cùng một
cảnh hai lần → chạm **#12**. Em **không tự sửa** vì phải chọn cắt bên nào; chờ sếp.
Ngoài ra `c2_p05` và `c2_p06` đều có *"Nàng ngừng. — 'Và…'"* cùng kiểu → **#13**
("Nàng ngừng" xuất hiện **20 lần** trong chương 2).

**Kiểm:** port **cả hai** bản, md5 khớp `05b7ac985e40b552f501d1b8bcaf6736`. Đối chiếu
máy: #21 ✓ · #11 ✓ · #15 ✓ (mở đầu bằng bác bỏ: "Đừng mừng") · #1 ✓ · #19 dưới ngưỡng.
Test Python **580/0**, JS **400/0**, `kiem_tuyet_doi.py` exit 0. Dựng lại 4 đầu ra.

## 2026-11-17 · Tiêu chí #21 + bảng canon thế giới + công cụ quét câu tuyệt đối

Sếp ra lệnh **"cả a b c"** sau khi chốt câu *"linh khí đậm thế này từ khi còn sống"* là
lỗi **MỚI**, không khớp 20 tiêu chí cũ.

### (a) Tiêu chí #21 — `tai-lieu/20-TIEU-CHI.md`

> **#21. Nhân vật khẳng định một sự thật của thế giới trái/không có căn cứ trong canon.**

Giữ nguyên tên file `20-TIEU-CHI.md` để không gãy đường dẫn; header đã đổi thành
"21 tiêu chí". Bước 3 của quy trình trước đây gọi `kiem_chuong.py` — **file không tồn
tại** — nay thay bằng `tools/kiem_tuyet_doi.py`.

### (b) Bảng thiết lập thế giới — `tai-lieu/CANON-THE-GIOI.md`

Gom về một chỗ: tầng cảnh giới theo chương/nhánh, độ đậm linh khí từng vùng, giá
linh thạch, danh sách yêu thú. Mọi câu tuyệt đối rủi ro CAO phải truy về **một dòng**
trong file này.

**Agent viết sai một dòng rồi tự bắt được:** ghi trần nhánh `mon_phai` là *tầng ba*,
nhưng nguyên văn `c1_p12` là **"Luyện Khí tầng hai"**. Đã sửa. Đây đúng là lỗi #21 do
chính agent gây ra — bằng chứng tiêu chí này cần thiết.

### (c) Công cụ quét — `tools/kiem_tuyet_doi.py`

Quét chương 1–2: **74 câu tuyệt đối** (CAO 4 · VỪA 12 · THẤP 58). Lần chạy đầu **không
bắt được** câu lỗi cũ; đã vá regex, nay bắt cả `chưa …`, `từ khi còn sống` (câu cũ) và
`hơn … từng` (câu mới). Thoát mã 1 khi còn câu CAO thiếu dẫn chứng — đã kiểm bằng
cách xoá thử một mục: đỏ đúng như mong đợi.

Dẫn chứng điền vào `tai-lieu/tuyet-doi-da-duyet.json`: 4/4 câu CAO đã có, mỗi câu ghi
`ly_do` + dòng canon chống lưng.

### Lỗi thật thứ hai, lộ ra khi chạy #21

`c2_d22c_2` viết cứng **"một kẻ tầng hai … trước ba kẻ tầng ba"**. Nhưng người chơi
nhánh `tan_tu` **vào chương 2 ở tầng 3** (đột phá ở `c1_d10`, cày thêm 30 ngày) — mô
phỏng 30 ván: **25 ván tầng 3, 5 ván tầng 2**. Tức câu này sai với **5/6 người chơi**,
và sai cả logic (ba kẻ tầng ba không còn "mạnh hơn" một kẻ tầng ba).

| | Câu |
|---|---|
| Cũ | "việc duy nhất một kẻ **tầng hai** làm được trước ba kẻ **tầng ba**…" |
| Mới | "việc duy nhất một kẻ **{canh_gioi}** làm được trước ba kẻ **mạnh hơn**…" |

Đã port **cả hai** bản (`game/chapters/` + `docs/game/du-lieu/`), md5 khớp
`fa430d9e42a0667851268f4b7892d56d`. Kiểm render ở tầng 2/3/6: cả ba đều đúng.

**Test:** Python **579 đạt / 0 hỏng**, JS **400 đạt / 0 hỏng**. Dựng lại 4 đầu ra.
`kiem_tuyet_doi.py` thoát 0.

### Tự thú: một dòng canon do agent viết sai rồi tự bắt được

`CANON-THE-GIOI.md` từng khen `c2_d22c_2` là *"đã làm đúng"* — trong khi chính đoạn
ấy đang viết cứng *"kẻ tầng hai"* và là chỗ có lỗi. Đã sửa lời ghi chú, giữ nguyên
vết để phiên sau thấy. Bài học: **không dẫn chứng canon bằng một đoạn chưa kiểm**.

### Còn treo (chưa sửa, chờ sếp)

`c2_d24b`: tà tu *"thấp nhất cũng tầng năm"*. `c2_d22c_0`: ba kẻ đi bắt là *"một
tầng bốn, hai tầng ba"*. Cùng một cốc, cùng bắt lô đỉnh → mâu thuẫn. Hai cách xử:
ba kẻ đêm đó **không phải** Hắc Sát Giáo, hoặc hạ mốc "thấp nhất tầng năm".

## 2026-11-17 · Sửa canon `c2_p06`: Thái Nam Cốc là linh khí loãng, không phải đậm

Sếp bắt lỗi: *"chổ tuyết cơ cảm thấy linh khí nồng đậm dù lúc nàng còn sống thì vô lý"*
— và chốt: *"cả đoạn truyện tôi gửi em đều hợp lý duy chỉ có chổ ... thôi"*.

### Sai ở đâu

Thái Nam Tiểu Hội là hội chợ của **tán tu Luyện Khí kỳ**. Linh khí ở đó chỉ **loãng**,
hơn chỗ phàm nhân một chút. Câu cũ cho Tuyết Cơ — người bị phong ấn **ngàn năm**, từng
sống ở **Hợp Hoan Tông** — nói *"chưa thấy linh khí đậm thế này từ khi còn sống"* là
nói ngược: một chỗ loãng như thế mà lại hơn cả tông môn của nàng.

### Sửa (đúng một câu, không đụng gì khác)

| | Câu |
|---|---|
| Cũ | "Ta chưa thấy linh khí **đậm** thế này từ khi còn sống." |
| Mới | "**Loãng.** Loãng hơn động phủ ta từng ở rất nhiều." — Nàng ngừng. — "Nhưng vẫn là linh khí." |

Giữ nguyên: đất ấm, lá óng ánh, vệt sáng như đom đóm, câu hỏi *"Đậm là tốt hay xấu?"*,
và câu *"ở đây có nhiều kẻ mạnh hơn ngươi rất nhiều"* — sếp xác nhận phần đó hợp lý.

### Lỗi thứ hai lộ ra khi dựng lại trang

`tools/tao_trang_cot_truyen.py` giả định hai nhánh chương 2 **có mạch chung**
(`machs["tan_tu"].index(diem_gap)`) và **vỡ** `ValueError: None is not in list`. Hai nhánh
`d_*` / `p_*` thực tế tách hẳn tới hết chương — giao của hai mạch là **rỗng**. Script còn
chưa từng chạy được trên chương 2 (trước đây chỉ xuất chương 1). Đã cho nhánh không-nhập:
mỗi bên in trọn kèm nhãn *"(N đoạn, trọn chương)"*, bỏ mục "Mạch chung".

### Kiểm chứng

- Sửa **cả hai** bản: `game/chapters/chuong2.json` + `docs/game/du-lieu/chuong2.json`,
  md5 khớp (`ab10cc84…`).
- Dựng lại 4 đầu ra: bản thảo (87/79), `cot-truyen-chuong2.html` (**166 đoạn, 243 lựa
  chọn**), `so-do-cot-truyen.html`, `xuong-am/index.html` (406 KB).
- Câu mới có mặt ở **4/4** nơi, câu cũ **0** chỗ còn sót (`grep -rc`).
- Python **579 đạt** (1 hỏng là chốt bàn giao), JS **400 đạt**.

## 2026-11-17 · Chương 2 có bản thảo + sơ đồ nhánh đủ 87/79 đoạn

Sếp: *"bạn hãy đẩy lên github trước để tôi kiểm tra xong rồi hãy tới dàn ý chương"*.
Bài cũ treo ở `VIEC-CAN-LAM.md`: *"Chương 2 chưa có bản thảo — 166 đoạn không thuộc
nhánh nào"*. Nay xong.

### Nguyên nhân (đo trước khi sửa)

`tools/export_ban_thao.py` chỉ đọc `doan_dau` của `xuat_than.json` — mà tệp đó chỉ khai
điểm mở đầu **chương 1**. Cả **166 đoạn** `c2_*` vì thế bị coi là mồ côi. Điểm mở đầu
đúng đã nằm sẵn trong `chuong1.json` / `chuong2.json` ở khoá `doan_dau_theo_nhom`
(chương 2: `{"tan_tu": "c2_d01", "mon_phai": "c2_p01"}`) nhưng không ai đọc.

### Lỗi thứ hai, chỉ lộ ra sau khi sửa lỗi đầu

Sau khi nối được nhánh, 4 đoạn vẫn mồ côi: `c2_d27c_thang`, `c2_d27c_thua`,
`c2_p23c_thang`, `c2_p23c_thua`. Chúng vào bằng **kết quả trận đánh**
(`lua_chon[].tran_dau.thang` / `.thua`) — loại lựa chọn này **không có `den`**, nên
mọi chỗ duyệt `lua_chon[].den` đều bỏ sót.

Sửa ở **ba** nơi, không chỉ một:

| Nơi | Trước | Sau |
|---|---|---|
| `export_ban_thao.py` · `doan_theo_nhanh` | chỉ `lua_chon.den` | thêm `tran_dau.thang/thua` |
| `so_do_nhanh.py` · dựng sơ đồ | chỉ `lua_chon.den` | hàm chung `dich_cua()` |
| `export_ban_thao.py` · `phan_tich_nhanh` | chỉ `lua_chon.den` | dùng lại `dich_cua()` |

Gom về **một** hàm `so_do_nhanh.dich_cua()` để lần sau thêm kiểu liên kết mới chỉ phải
sửa một chỗ. Kèm `nhan_cua_canh()` để dòng sơ đồ chữ ghi đúng nhãn của nhánh trận.

### Số đo (trước → sau)

| Việc | Trước | Sau |
|---|---|---|
| Chương 2 có bản thảo | **không có tệp** | 2 tệp HTML + 2 tệp MD |
| Đoạn chương 2 trong sơ đồ (tán tu) | 85 | **87** |
| Đoạn chương 2 trong sơ đồ (môn phái) | 77 | **79** |
| Điểm rẽ chương 2 | 27 / 26 | 27 / 26 (không đổi) |
| Cạnh nối chương 2 | 121 / 112 | **124 / 115** |
| Cảnh báo "mồ côi" khi export | 166 đoạn | **0** |

Lựa chọn vào trận đánh giờ hiện **hai** lối trên sơ đồ, ghi rõ `→ thắng` / `→ thua`
— trước đây để trơn thì người đọc tưởng đó là hai lựa chọn khác nhau.

### Kiểm chứng

- `python3 tools/export_ban_thao.py` → 34 · 44 · **87** · **79** đoạn, 0 cảnh báo.
- `grep -c "<section class='doan'"`: chương 2 = **87** / **79**, khớp số nút sơ đồ.
- Mục lục `docs/luu-tru/ban-thao/index.html` hiện **cả 4** nhánh (trước chỉ 2 nhánh chương 1).
- `game/_test_api.py`: **579 đạt**, 1 hỏng duy nhất là chốt bàn giao (chính mục này).
  Thêm **12 test** chặn hồi quy: chương 2 phải có tệp, đủ 27/26 điểm rẽ, mỗi đoạn có
  `<section>` + id, và **phải có** đoạn kết thua `c2_d27c_thua` / `c2_p23c_thua`.

### Chưa làm

- **Dàn ý chương** — việc kế tiếp sếp dặn.

## 2026-11-17 · Xưởng ảnh: thêm khối chống nét vỡ (brushwork) vào mọi prompt

Sếp: *"prompt trong xưởng ảnh hiện tại khi vẽ nó không mượt, tôi bổ sung thêm prompt …"*
rồi chốt: *"bạn chỉ sửa prompt trong xưởng ảnh thôi là được"*.

### Lỗi tìm được (đo trước khi sửa)

Khối phong cách chung chỉ có `clean controlled brushwork` và `crisp, well-defined edges`.
Quét từng cụm chống lỗi: **thiếu cả 9 cụm** — `continuous`, `organic`, `tapered`,
`no jagged`, `sawtooth`, `stair-step`, `dither`, `no speckles`, `hand-painted`.
Hai câu cũ quá yếu, AI không hiểu là "cấm nét răng cưa" → vẽ ra mảng vỡ khối.

### Đã làm

| Việc | Chi tiết |
|---|---|
| Khối mới `NET_CO` | 568 ký tự, đúng đoạn sếp bổ sung |
| Nối vào **cả hai** khối | `STYLE_GOC` (8 ảnh giao diện) **và** `MAU_GOC` (141 ảnh truyện/NV) |
| Bỏ 2 câu yếu cũ | `clean controlled brushwork` trùng ý với câu mạnh mới |
| Đặt **trước** mô tả cảnh | vị trí 326 so với 1402 — máy vẽ cắt đuôi prompt dài không bỏ mất |
| Palette vermilion nới ra | `only for fire, lamps, the candle flame and blood spatter` — nếu chỉ để "máu và nến" thì cảnh **trấn cháy** mất màu lửa |
| **Không** đụng xưởng video | `tools/xuong_video.py` dùng `STYLE_VIDEO` riêng — kiểm: không lây |

`MAU_GOC` 781 → **1.280** ký tự; `STYLE_GOC` 320 → **866**.

### Kiểm chứng

- **149/149** prompt xưởng ảnh có `CRITICAL brushwork`; thiếu **0**.
- Môn phái 36/36, chương 2 70/70 — mọi module nối `STYLE_MAU` đều nhận khối mới.
- Trang xưởng dựng lại: **198/198** `<textarea>` chứa khối mới, thiếu **0**.
- Prompt gộp cả nhóm chỉ chứa khối **1 lần** (không lặp 7 lần), dài 5.831 ký tự.
- `python3 tools/kiem_prompt_anh.py` → **SACH**.
- `game/_test_api.py`: **+4 test** chặn (2 khối đều có, mọi prompt có, đứng trước mô tả
  cảnh). Tổng **567 đạt**; 1 hỏng duy nhất là test bàn giao, đã xử lý ngay sau.
- `game/_test_engine.js`: **400 đạt, 0 hỏng**.

### Chưa làm — quan trọng

- **70 ảnh đã vẽ vẫn là ảnh cũ.** Sửa prompt **không chữa được ảnh đã ra lò**; muốn thấy
  nét mượt phải **vẽ lại**. 79 ảnh còn lại sẽ tự dùng prompt mới.
- **Chương 2 vẫn chưa có bản thảo** — chờ sếp chốt cách khai `doan_dau` theo chương.
- **Dàn ý chương** — chưa làm, đúng thứ tự sếp dặn.

## 2026-11-17 · Bản thảo: nút nổi về đầu trang + link bản thảo thành link thứ 6

Sếp yêu cầu hai việc, và dặn **hỏi trước khi làm**. Em hỏi 4 câu, sếp chốt
**1A, 2A, 2 nút, 4A** rồi mới sửa.

### Lý do (đo trước khi sửa)

| Trang | Chiều cao | Quy ra iPad dọc |
|---|---|---|
| Bản thảo Tán tu | 25.455 px | **21,6 màn hình** |
| Bản thảo Môn phái | 39.603 px | **33,6 màn hình** |

Trang chỉ có link "← Mục lục bản thảo" ở **trên cùng**. Đang đọc ở đoạn 30 mà muốn về
đầu thì phải vuốt hơn 30 màn hình → nút nổi là bắt buộc, không phải trang trí.

### Đã làm

| Việc | Chi tiết |
|---|---|
| Nút nổi `↑ đầu` + `☰ mục lục` | góc phải dưới, `bottom` có `env(safe-area-inset-bottom)` |
| Chỉ hiện khi đã cuộn | ngưỡng **600px**; ở đầu trang thì ẩn hẳn (`visibility:hidden`) |
| Chừa chỗ cuối trang | `.wrap` `padding-bottom: 140px` để nút không đè chữ cuối |
| Tôn trọng giảm chuyển động | `prefers-reduced-motion` → cuộn tức thì, không mượt |
| Link thứ 6 trong bàn giao | `NAM_LINK` thêm `("Bản thảo", "luu-tru/ban-thao/")` |
| Luật trong `AGENTS.md` | đổi **năm → sáu link**, 10 câu đếm số + bảng + khối mẫu |

Chọn **mục lục** `luu-tru/ban-thao/` thay vì thẳng nhánh Tán tu: một link vào được cả
hai nhánh (phương án 4A sếp chốt).

### Kiểm chứng

- Playwright + chromium, **iPhone dọc 390×844** và **iPad dọc 820×1180**:
  - mở trang: nút **ẩn**; cuộn 3000: nút **hiện** ✅
  - bấm `↑` → `scrollY = 0` sau 1,5s, nút tự **ẩn** lại ✅
  - vị trí: cách mép phải **14px**, cách đáy **14px**, rộng 46px ✅
  - cuộn hết trang: chữ cuối **nằm trên** nút ở **cả hai** cỡ màn hình (không bị che) ✅
  - `elementFromPoint` tại tâm nút trả về `nav-len` — nút nằm trên cùng, bấm được ✅
  - **không lỗi JS**
- `game/_test_api.py`: **+13 test** (5 nút × 2 trang + 3 link bàn giao).
  Tổng **563 đạt**, 1 hỏng là test bàn giao (đã xử lý ngay sau đó).
- `game/_test_engine.js`: **400 đạt, 0 hỏng**.
- `python3 tools/ban_giao.py --khong-kiem` → in đúng **6 link**, mục Bản thảo ở cuối.

### Chưa làm

- **Chương 2 vẫn chưa có bản thảo** — chờ sếp chốt cách khai `doan_dau` theo chương.
- **Dàn ý chương** — chưa làm, đúng thứ tự sếp dặn.

## 2026-11-17 · Bản thảo: sơ đồ nhánh bấm được (thay sơ đồ chỉ vẽ 1 điểm rẽ)

Sếp: *"cái link mục bản thảo đó bạn thiết kế sơ đồ nhánh chi tiết hơn, chọn cách nhánh
được luôn để tôi theo dõi cốt truyện rõ hơn"*.

### Lỗi tìm được trước khi sửa

`phan_tich_nhanh()` trong `tools/export_ban_thao.py` chỉ dò **điểm rẽ ĐẦU TIÊN**, in ra
rồi gộp mọi thứ còn lại thành một dòng `Hội tụ → …`. Đo được: nhánh tán tu có **9 điểm
rẽ**, môn phái **13** — bản thảo cũ chỉ hiện **1**. Người đọc mất dấu 8–12 chỗ rẽ.

### Đã làm

| Việc | Số đo |
|---|---|
| Tệp mới `tools/so_do_nhanh.py`: tính toạ độ cây từ dữ liệu, sinh SVG + JS tự chứa | 0 phụ thuộc ngoài |
| Sơ đồ **bấm được**: bấm lựa chọn để đi như đang chơi, đường tô đỏ | tán tu 34 ô / 44 cạnh |
| Bảng **Đường đang đi**: hiện cờ nhận được (`✦`), khoá thiếu cờ (`🔒`) | môn phái 44 ô / 61 cạnh |
| Lọc bản thảo theo đường đang đi | bật lọc → hiện **3/34** đoạn |
| Lưu đường vào `#duong=…` để mở lại đúng chỗ | mở lại 19 bước khôi phục đúng `c1_p14` |
| Bản Markdown: 2 bảng (điểm rẽ + chỗ nhập lại) thay cây thụt 27 tầng | môn phái 13 điểm rẽ |

Bố cục đổi sang **dọc** (cuộn dọc tự nhiên trên iPad) sau khi đo bản ngang rộng **4240px**
— không dùng được. Bản dọc: **606×2142px** (tán tu), **764×2142px** (môn phái), không
tràn ngang (`trànNgang: false` ở khung 648px).

### Kiểm chứng

- Playwright + chromium thật, cửa sổ 820×1180 (cỡ iPad dọc):
  - 34 ô, 44 cạnh, 34 `<section>`; bộ đếm `34 đoạn · 44 nhánh nối · 9 điểm rẽ`
  - đi 2 bước → hash `#duong=c1_d01,c1_d02,c1_d02b`, ô đang đứng `c1_d02b`, 3 ô tô đỏ
  - bật lọc → **hiện 3 / ẩn 31 / tổng 34**, đúng 3 đoạn của đường
  - bấm ô `c1_d15` → cuộn tới đúng (top = 0 sau 1,5s), có hiệu ứng nháy
  - lựa chọn bị khoá hiện đúng: *"Quát lớn: Hùng Bá… 🔒 cần cờ: biet_dau_linh"*
  - **không lỗi JS** (404 duy nhất là `favicon.ico`, không liên quan)
- `game/_test_api.py`: thêm **10 test** chặn hồi quy (đủ 9 / 13 điểm rẽ, mọi đoạn có
  `<section>` + id). Tổng **550 đạt**, 1 hỏng duy nhất là test bàn giao (đã xử lý sau).
- `game/_test_engine.js`: **400 đạt, 0 hỏng**.

### Chưa làm

- **Chương 2 chưa có bản thảo**: `export_ban_thao.py` báo `166 đoạn không thuộc nhánh nào`
  cho `c2_*` vì `game/xuat_than.json` chỉ khai `doan_dau` cho chương 1. Lỗi có sẵn từ
  trước, không do lần này. Cần sửa `xuat_than.json` thêm `doan_dau` theo chương — chờ
  sếp chốt cách (xem `VIEC-CAN-LAM.md`).
- Dàn ý chương vẫn chưa làm, đúng yêu cầu "kiểm tra xong rồi hãy tới dàn ý chương".

## 2026-11-17 · Bỏ hảo cảm số → quan hệ định tính + hồ sơ tính cách NPC

Sếp chốt: bỏ thang hảo cảm 0..100. Quan hệ chuyển thành **chữ** trong dữ liệu
(`quan_he`: `tri kỷ`, `bạn`, `thù`…), và giọng kể bám **hồ sơ tính cách** cố định
của từng NPC thay vì bám điểm số.

### Đã đổi

- **Dữ liệu**: `hao_cam` còn **0** ở `chuong1.json` + `chuong2.json`; `bien_the`
  còn **0**; điều kiện `hao_cam`/`hao_cam_max` còn **0**. Mỗi đoạn giờ chỉ có một
  lời kể — bản biến thể "tri kỷ" đã được **chọn tay** thành bản chính.
- **`game/tinh_cach.json`** (mới, + bản sao `docs/game/du-lieu/tinh_cach.json`):
  4 nhân vật × `tinh_cach` / `cach_noi` / `cau_cua_mieng` / `kieng` / `theo_quan_he`.
  Hàn Lập lạnh vì tính đường lui, Tuyết Cơ dạy bằng sự thật phũ phàng, kiếm linh
  châm chọc rồi im.
- **`engine.py` / `engine.js`**: xoá `MUC_HAO_CAM`, `muc_hao_cam()`,
  `_ke_theo_hao_cam()`, `_doi_hao_cam()`, nhánh `hieu_ung.hao_cam`, điều kiện
  `hao_cam`/`hao_cam_max`. Thêm `load_tinh_cach()` / `tinh_cach_cua()` /
  `napTinhCach()`. `_npc_trong_canh` giờ trả `{ten, tinh_cach, cach_noi, quan_he,
  da_chet}` thay cho điểm.
- **`ai.py` / `ai.js`**: `_GIONG_THEO_THAI_DO` + `_phan_thai_do` → `_phan_tinh_cach`.
  Khoá cache đổi từ `thai_do` sang `quan_he` + tính cách + cách nói.
- **`play.html`**: bỏ thanh hảo cảm (`.hcam*`), sổ NPC chỉ hiện `quan_he`/`đã chết`,
  nạp thêm `du-lieu/tinh_cach.json`.
- **Sửa lỗi phát sinh**: `_goi_y` giờ tự ghi NPC có mặt vào sổ. Trước đây sổ NPC chỉ
  có ai được `gap_npc`; đoạn khai `npc` mà không có `gap_npc` (vd `c1_d16`) thì
  không ai vào sổ, nên hồ sơ tính cách không tới được prompt.

- **`game/play.html`** (bản dev máy chủ Python phục vụ ở `/game`): cùng sửa như
  `docs/game/play.html` — bỏ thanh hảo cảm, sổ NPC hiện quan hệ dạng chữ.

### Máy sinh cũng phải sửa, không chỉ dữ liệu

Đây là **lần thứ ba** cùng một cái bẫy: sửa dữ liệu mà quên máy sinh, chạy lại là
công cũ về mo. Đã dọn:

- `tools/dung_chuong2_tantu.py`, `tools/dung_chuong2_monphai.py`: xoá **58** chỗ
  gán `hao_cam`/`hao_cam_max` trong hiệu ứng và điều kiện. Sinh lại: **0** `hao_cam`.
- `tools/lap_chuong2.py`: bạn đồng hành vào sổ bằng `quan_he: "tri kỷ"` (trước là
  `hao_cam: 100`).
- `tools/tao_so_do_cot_truyen.py`, `tools/tao_bao_cao_ban_dong_hanh.py`: hiển thị
  “gặp X (tri kỷ)” / “Quan hệ” thay cho điểm số.
- **Xoá** `tools/them_hao_cam_chuong2.py` — máy sinh ra đúng thứ vừa bị bỏ.

### Kiểm

- md5 hai nguồn: `chuong1.json` `126df8d3…` · `chuong2.json` `1a6d02a6…` ·
  `tinh_cach.json` `e993de03…`
- `python3 game/_test_api.py`: **537 đạt, 0 hỏng**
- `node game/_test_engine.js`: **398 đạt, 0 hỏng**
- Quét toàn kho: `hao_cam` trong dữ liệu game + `docs/game` = **0**.
- Máy sinh chạy lại: `hao_cam` sinh ra = **0**.

### Đã xoá hẳn máy sinh Chương 2 (sếp chốt)

Máy sinh chỉ dựng lại được **78/166** đoạn — 88 đoạn viết tay nằm ngoài tầm hiểu.
Giữ nó là giữ một cái nút bấm xoá nửa chương. Sếp chốt **xoá**.

Đã xoá **3 file** (một bộ, không tách rời được):
`tools/lap_chuong2.py`, `tools/dung_chuong2_tantu.py`, `tools/dung_chuong2_monphai.py`.

Kiểm trước khi xoá:
- Không file nào `import` chúng; không workflow nào gọi.
- Mọi đoạn máy sinh biết đều **đã có** trong `chuong2.json` (0 đoạn mồ côi),
  17 đoạn đã được sửa tay dài hơn bản máy sinh.
- `tools/xuong_chuong2.py` + `xuong_monphai.py` (máy xưởng ảnh) **không phụ thuộc**,
  vẫn import được sau khi xoá.

`chuong2.json` từ nay là **nguồn duy nhất**, sửa tay trực tiếp.

### ⚠️ Cảnh báo cũ (đã xử lý bằng cách xoá)

Lần đầu đọc file này em tưởng “chỉ cần thêm 10 mã `_0/_1/_2` vào danh sách `GIU`
là xong”. **Sai, và nguy hiểm.** Con số thật:

| | số đoạn |
|---|---|
| Máy sinh dựng lại được | **78** (59 sinh + 19 giữ) |
| `chuong2.json` đang có | **166** |
| Đoạn viết tay máy sinh không biết | **88** |

Chạy máy sinh = **ghi đè, xoá 88 đoạn**. Đã thử thật: 166 → 88, md5 đổi, phải
khôi phục từ `/tmp/c2_goc.json`. Vì vậy `GIU` đã trả về nguyên trạng.

Muốn dùng lại máy sinh thì phải **dạy nó biết đủ 166 đoạn** trước, không phải vá
assert cho qua.

## 2026-11-17 · Sự cố deploy Pages: rerun sinh 2 artifact cùng tên

Commit `a51a263` deploy **fail** ở bước `deploy-pages`:

```
##[error]Fetching artifact metadata failed.
##[error]Error: No artifacts named "github-pages" were found
```

Lỗi hạ tầng, không phải mã. Rerun `rerun-failed-jobs` → **vẫn fail**, nhưng lần này
đổi thông báo:

```
##[error]Error: Multiple artifacts named "github-pages" were unexpectedly found.
        Artifact count is 2.
```

Nguyên nhân: `upload-pages-artifact` chạy lại trong **cùng một run** sinh ra **hai**
artifact `github-pages`. `deploy-pages` không biết lấy cái nào → fail.

Hai lần thử sai, ghi lại để lần sau khỏi mất thời gian:

1. **Rerun không cứu được.** Rerun giữ nguyên run id, nên artifact cũ vẫn nằm đó.
2. **Commit rỗng không kích hoạt workflow.** `pages.yml` lọc `paths: ["docs/**"]`;
   commit rỗng không đụng `docs/` → không có run nào.

Cách đúng: `POST /actions/workflows/pages.yml/dispatches` với `{"ref":"main"}`.
Run mới, run id mới, một artifact duy nhất → **success** (run `46464349355`).

Kiểm LIVE sau deploy: nhánh `c2_p*` còn **0** chỗ "Ba tấm lệnh"; `c2_p24` — `ke` gốc,
1 `ke_theo_su_kien`, 6 `bien_the` — **tất cả** đều "Hai tấm".

## 2026-11-17 · Đợt 3 — phát sinh: bản sao trong `bien_the` bị bỏ sót

Hai việc, phát sinh khi sếp hỏi *"việc `p21b_1` làm chưa"*.

### (a) Việc em ghi sổ là SAI — không cần câu riêng cho `p21b_1`

Em đã ghi "đường `p21b_1` làm Hàn Lập còn 1 tấm, lệch với `p24` (2)". Tính lại thì
**không lệch**:

| Đoạn | Nói | Suy ra |
|---|---|---|
| `p16` | cả cốc có **3** tấm | tổng 3 |
| `p23` | Kim Quang có 1; "định giết ta để lấy tấm thứ **hai**" | Hàn Lập **≥1** |
| `p21b_1` | "đổi **một** tấm" | trước đó **≥2** |
| `p24` | "Ta có **hai** tấm" | |

Mô hình khớp mọi đoạn: Hàn Lập đầu **2** → đổi 1 → còn 1 → giết Kim Quang lấy 1 → **2**.
Tổng 2 + 1 = 3 ✓ khớp `p16`. **"Hai tấm" đúng cho mọi đường.** Đã xoá việc này khỏi sổ.

### (b) Lỗi THẬT: sửa V1 của đợt 3 không tới được người chơi

`c2_p24` có **6 biến thể `bien_the`** (theo 6 mức hảo cảm Hàn Lập), và chúng **phủ hết
mọi mức**. Engine đọc `_ke_theo_hao_cam` trước, `ke` gốc chỉ là đường lui không bao giờ
dùng. Em đợt trước chỉ sửa `ke` gốc → **không ai đọc được câu đã sửa**.

Kiểm bằng engine thật trước khi sửa: cả 6 mức đều trả về **"Ba tấm"**.

Đã sửa **7 bản** trong `c2_p24`: `ke` gốc + 1 `ke_theo_su_kien` + 6 `bien_the`.
Kiểm lại bằng `_ke_theo_hao_cam` + `_ke_theo_su_kien` trên 6 mức: **6/6 ra "Hai tấm"**.
Quét toàn bộ: nhánh `c2_p*` còn **0** chỗ "Ba tấm lệnh".

### Luật thêm vào AGENTS.md

Sửa câu trong đoạn có `bien_the` / `ke_theo_su_kien` phải sửa **mọi bản sao**, và phải
kiểm bằng cách **gọi engine thật** — không được tin `grep` trên `ke` gốc.

- Test: Python **523/523**, JS **396/396**.

## 2026-11-17 · Rà soát cốt truyện đợt 3 (Chương 2, nhánh tông môn) — sửa 16 lỗi

Rà 79 đoạn nhánh tông môn Chương 2 (`c2_p*`). Kiểm chứng bằng script trên chính
dữ liệu, không suy đoán: đếm số lần một tên xuất hiện, đối chiếu mốc thời gian,
đối chiếu điều kiện mở khoá với vật phẩm thật trong `tui_do`.

### Lỗi NẶNG (7)

| Mã | Đoạn | Lỗi |
|---|---|---|
| N1 | `c2_p04di` → `c2_p05` | "Chúng ta ra khỏi cổng môn… Hàn Lập đi trước" nhưng `p05` mở bằng "**Ta** đi bộ hai ngày" — quét `p05`→`p09`: chữ "Hàn Lập" **0 lần** |
| N2 | `c2_p03` ↔ `c2_p12` | `p03` "ta **không đọc được**. Chữ lạ" → `p12` "ta **đọc được** chữ này", giữa hai đoạn không có gì xảy ra; `p12` còn lặp y nguyên lời Tuyết Cơ ở `p03` |
| N3 | `c2_p12_0` | "**Áo này ta nhặt được**" — người chơi nhánh này là tân đệ tử thật (`c1_p12`: "hòa mình vào đám đệ tử, tập côn, gánh nước") |
| N4 | `c2_p16` + `c2_p20c` | "**viên linh thạch** cuối cùng" — quét cả chương 1 và 2: **0 lựa chọn nào** trao `linh_thach`; `c2_p09` còn nói "ngươi đang nghèo" |
| N5 | `c2_p23c_0` | Nút "bóc tráo phù" khoá bằng `co_vat` nhưng `c2_p22c_1` kể "lục được một mảnh phù" mà `hieu_ung: {}` — **không trao vật**, nên nút **không bao giờ** mở |
| N6 | `c2_p13a` | "Ngươi nợ ta **hai lần**. Lần trước là mảnh ngọc" — nhưng vào được từ `p11b` ("Ta đứng nhìn") và `p11c` ("Ta quay đi"), người chơi **không giúp gì** |
| N7 | `c2_p23c_thua` | Câu gãy nghĩa ở đoạn kết thua: "Đó là chỗ ta chết. **Không phải ở cổ họng**" |

### Lỗi VỪA (4)

V1 `c2_p24` "**ba** tấm lệnh" — `p21b_1` đổi một tấm, `p23` nhặt một tấm, `p16` nói cả cốc có ba → phải là **hai** ·
V2 `c2_p22` câu gãy chữ "trước khi chúng tìm thấy." ·
V3 `c2_p23` "Hàn Lập cất cái bình" nhưng `c2_p23giu` nói bình nằm trong túi **người chơi** ·
V4 **rút** — "2 ngày + 1 ngày mưa + nửa buổi lạc = chiều ngày 4" **khớp**, em bắt sai.

### Lỗi NHẸ (4)

L1 `c2_p15` Vạn Tiểu Sơn mặc "áo xám dài", trùng y phục 3 kẻ bám đuôi ở `p18` ·
L2 `c2_p18` "Áo xám, không có pháp khí" mơ hồ → nói rõ là bọn bám đuôi ·
L3 `c2_p19b` nói sớm câu "đừng đánh như kẻ muốn thắng" (điểm nhấn thật ở `p23c_thua`) ·
L4 `c2_p20c` "cả năm chưa thấy lần thứ hai" rồi ngay sau "cả năm chưa thấy một lần".

### Sếp chốt

N1 = **(b)** (sửa `p04di`, `p05` giữ nguyên) · N5 = **trao vật, KHÔNG xoá** (xem mục
dưới) · N7 = **A** ("Ta còn sống. Nhưng Tuyết Cơ đã nằm trong tay hắn…") ·
V5 ngưỡng hảo cảm **giữ nguyên 50** (không sửa).

### Bài học: suýt xoá 724 chữ vì một chữ "đồng ý"

Em đề xuất "N5: bỏ nút". Sếp gật. Nhưng `c2_p23c_1` — đoạn duy nhất mở bằng nút ấy —
là **724 chữ truyện viết tốt** (cảnh dùng phù thoát thân, kết bằng "Ở chỗ này, người
ta không hỏi nhau những câu như thế"). Sếp hỏi lại "đoạn đó là gì" thì mới lộ ra.

Lỗi thật không phải đề xuất sai, mà là **lấy được chữ đồng ý cho việc sếp không nhìn
thấy**. Sửa đúng rẻ hơn 700 lần: `c2_p22c_1` thêm `them_vat` một dòng — bảng
`TL_VAT_DUNG` trong `engine.py` **đã có sẵn** "Tráo phù chưa dùng". Luật đã ghi vào
`AGENTS.md`.

### Đã đổi tệp

- `game/chapters/chuong2.json` + `docs/game/du-lieu/chuong2.json` (md5 khớp) — 16 chỗ.
- `tools/dung_chuong2_monphai.py` — 12 câu (gồm 3 câu trải trên hai dòng mã).
- `tools/canh_c2_4.py` — 1 câu ("Áo này ta nhặt được").
- `AGENTS.md` — 4 luật duyệt-xoá.
- **Không đụng** `tools/dung_chuong2_tantu.py` và các đoạn `c2_d*` (đợt 4).

### Kiểm chứng

- 16/16 câu sửa có mặt; 8 câu cũ đã sạch trong nhánh `c2_p*` (còn lại chỉ ở `c2_d*`).
- Quét chữ lặp liền nhau toàn chương 2: **0** (đã bắt và sửa một chỗ do chính lượt
  sửa gây ra: `p19b` thành "ngươi mới ngươi mới").
- Python **522/523** · JS chờ chạy.

## 2026-11-17 · Rà soát cốt truyện đợt 1 (Chương 1, nhánh tông môn) — sửa 13 lỗi

Sếp yêu cầu rà toàn bộ Chương 1 & 2 tìm **đoạn văn vô nghĩa**. Chốt bộ **20 tiêu chí**
kiểm lỗi, gắn mức **NẶNG / VỪA / NHẸ**, chia **4 đợt** theo nhánh. Đợt 1: 44 đoạn
nhánh tông môn Chương 1.

**Luật sếp nhấn mạnh:** nhánh tán tu (`c2_d*`) và nhánh tông môn (`c2_p*`) là **hai
dòng thời gian riêng, không liên quan nhau** — không bao giờ đối chiếu chéo.

### Lỗi NẶNG (6)

| Mã | Đoạn | Lỗi |
|---|---|---|
| N1 | `c1_p08b` | Nhắc "gã to con gây ra lúc chiều" — ai đi vườn thuốc/dò tin ở `c1_p02` đâu có gặp hắn |
| N2 | `c1_p19` | "bị xô ngã giữa sân tập" — cùng bệnh, ở câu kết chương |
| N3 | `c1_p09c` | "chưa đầy một ngày" — đường sân tập đã trôi 6–7 đêm |
| N4 | `c1_p09` | Tuyết Cơ **tự giới thiệu lần hai** (đã nói ở `c1_p08`) |
| N5 | `c1_p09` | Tuyết Cơ biết Hàn Lập lén học công pháp — nàng phong ấn ngàn năm, không thể biết |
| N6 | `c1_p09c` | "gã to con ở sân tập" — cùng bệnh N1 |

### Lỗi VỪA (4 sửa)

V1 `c1_p13` đoản đao xuất hiện từ hư không · V2 `c1_p09b` "sinh cơ" → "dương khí" ·
V3 `c1_p08` câu hỏi của Tuyết Cơ bị bỏ lơ · V5 `c1_p17` Hàn Lập còn phàm nhân mà
"cảm nhận" được ngọc cốt.

### Lỗi NHẸ (2 sửa)

L1 `c1_p04a` "nhặt lá" → "bó thuốc" (khớp nhãn lựa chọn) · L3 `c1_p05` thêm "cuối
cùng trong túi".

### Sếp bác 2 đề xuất

- **V4** `c1_p13` "tới sớm hơn ta nghĩ" — sếp giữ nguyên. Đúng: `c1_p13` mở bằng
  *"đêm cuối cùng **trước khi ta tưởng**"*, tức cảnh đã ngầm nói chúng tới sớm một
  đêm. Không phải lỗi, em bắt quá tay.
- **N5b** — sếp chỉnh "tim ta thắt lại" → **"ta giật mình"**, vì "tim thắt lại" là
  cụm dành cho **mất mát** (người thân, chia tay), không dùng cho **sợ bị lộ**.

### Lỗi phát sinh khi xuất bản thảo (em tự gây, đã sửa)

`tools/export_ban_thao.py` in thẳng `ke` mà **không điền chỗ trống động**, nên bản
thảo hiện `{canh_gioi}` thô giữa câu thoại. Ba chỗ: `c1_p13`, `c1_p19`, `c1_d10`.
Bản thảo cũ không dính vì còn là bản xuất tay từ trước.

Đã thêm `_dien_cho_trong()` — thay `{canh_gioi}` / `{hon_nguoi}` / `{loi_khuyen}`
bằng nhãn đọc được (`*[cảnh giới của người chơi]*`), áp cho cả Markdown lẫn HTML.
Kiểm: 0 placeholder thô trong cả hai bản thảo.

### Sửa ở đâu

Chương 1 **không có máy sinh** — `tools/xuong_monphai.py` chỉ là tài liệu mô tả,
không chứa câu văn. Nên chỉ sửa 2 tệp JSON (khớp md5) rồi **xuất lại bản thảo**
bằng `tools/export_ban_thao.py 1`.

**Test:** Python **522 đạt / 1 hỏng** (chỉ chốt bàn giao — chính mục này), JS
**396 đạt / 0 hỏng**.

## 2026-11-17 · Cảnh song tu đầu tiên: thay bằng bản thứ hai

Sếp gửi bản mới cho `c1_p10b` và thay hẳn bản viết lại lúc trước. Bản này dài hơn
(20 đoạn so với 13), tả kỹ hơn, và **không còn câu "Ta thổi tắt đèn dầu"** — mở
thẳng bằng *"Ngọn đèn dầu tắt phụt."*

### Thuật ngữ

Bản sếp gửi dùng **"nguyên dương"** (5 chỗ). Sếp chốt đổi hết sang **"dương khí"**
như lần trước cho đồng bộ cả chương. Giữ nguyên **"âm dương"** (2 chỗ) vì
*"âm dương giao hòa"* là cụm cố định, đổi sẽ sai nghĩa.

Kết quả: cảnh có 5 chỗ "dương khí", 2 chỗ "âm dương", **0 chỗ "nguyên dương"** —
toàn bộ dữ liệu vẫn sạch chữ "nguyên dương".

### Câu nối với cảnh kế

Bản này kết bằng *"rạng sáng đã lấp ló ngoài khung cửa"*. `c1_p11` đang mở bằng
*"Trời đã sáng, ta ngồi dậy."* — vẫn liền mạch, **không phải sửa** (khác lần trước,
lúc đó `c1_p11` còn ghi "gần sáng").

### Giữ nguyên

`id`, `lua_chon` (1 lựa chọn → `c1_p11`), `npc` (Tuyết Cơ), ảnh cảnh, và `hieu_ung`
`sinh_luc: -8` ở lựa chọn dẫn vào — dương khí bị rút thì mất sinh lực, khớp câu
*"khí hải trống rỗng"* trong bản mới.

**Test:** Python **522 đạt / 1 hỏng** (chỉ chốt bàn giao — chính mục này), JS
**396 đạt / 0 hỏng**. Hai tệp JSON khớp md5.

## 2026-11-17 · Cảnh song tu đầu tiên: viết lại theo bản sếp gửi

Cảnh `c1_p10b` ("Tân xá — đêm, lần song tu đầu tiên") đổi toàn bộ phần kể. Bản cũ
tả nàng **mờ ảo, mềm hơn khói** — đọc ra hồn ma. Canon `CANON-NHAN-VAT-DO-VAT.md`
ghi rõ Tuyết Cơ là *"phân thân da thịt thật, không phải tàn hồn"*, nên bản mới khớp
canon hơn: có thân thể, có sức nóng, có dương khí bị rút.

### Sửa gì

| Chỗ | Cũ | Mới |
|---|---|---|
| Mở cảnh | "Ta thổi tắt đèn dầu. Bóng tối trùm lấy…" | "Ta thổi tắt đèn dầu. Ngọn lửa tắt phụt. Căn phòng chìm vào bóng tối đặc quánh…" |
| Mở `c1_p11` | "Trời **gần sáng**, ta ngồi dậy." | "Trời **đã sáng**, ta ngồi dậy." |

Lý do sửa `c1_p11`: cảnh trước kết bằng *"ánh bình minh đã len qua khe cửa"* (trời
sáng rồi), cảnh sau lại mở bằng "gần sáng" — thời gian lùi lại. Sửa cho liền mạch.

### Thuật ngữ: "nguyên dương" → "dương khí"

Bản sếp gửi dùng **"nguyên dương"** (4 chỗ), nhưng cả chương đang dùng **"dương
khí"** (lời Tuyết Cơ ở `c1_p09c`, `c1_p10`). Sếp chốt đổi hết về "dương khí" cho
đồng bộ — nên 4 chỗ trong cảnh mới đều là "dương khí", và toàn bộ dữ liệu **không
còn chữ "nguyên dương"** nào.

Nhãn ảnh `hinh_anh.tags` vốn đã ghi `"dương khí"` nên không phải sửa.

### Ba nơi, một nội dung

Sửa đồng thời `game/chapters/chuong1.json`, `docs/game/du-lieu/chuong1.json` và bản
thảo `docs/luu-tru/ban-thao/chuong1-mon-phai.md`. Hai tệp JSON khớp md5 sau khi sửa.

Giữ nguyên `hieu_ung` của lựa chọn dẫn vào cảnh (`sinh_luc: -8`) — dương khí bị rút
thì mất sinh lực, khớp với câu *"rỗng đi một phần sinh lực"* trong cảnh mới.

### Không đụng gì khác

Không thêm chặn tuổi (sếp chốt game dành cho người trên 18, nội dung đã lọc). Không
đổi `id`, `lua_chon`, `npc`, ảnh cảnh.

**Test:** Python **522 đạt / 1 hỏng** (chỉ chốt bàn giao — chính mục này), JS
**396 đạt / 0 hỏng**. Test chỉ khoá `doan_id`, không khoá câu chữ, nên đổi văn
không làm hỏng phép kiểm nào.

## 2026-11-17 · Động phủ mở theo cốt truyện + trần cảnh giới theo nhánh

Hai lỗi cùng gốc: engine cho người chơi cày tự do **trước khi cốt truyện cho phép**,
và trần cảnh giới khai **một con số cho cả chương** dù chương 1 có hai nhánh kể khác nhau.

### Đo trước khi sửa

Cho máy chơi đúng cốt truyện, **không cày**, rồi tới trận tà tu chương 2:

| Nhánh | Cảnh giới tới boss | Thắng boss |
|---|---|---|
| `mon_phai` | Luyện Khí tầng 2 | **0/40** |
| `tan_tu` | Luyện Khí tầng 3 | **0/40** |

Trận đó khoá cứng — không cày thì không bao giờ qua. Nhưng cày *lúc nào* cũng được,
kể cả ở đoạn đầu chương 1 khi nhân vật còn chưa biết tu luyện. Truyện kể "đêm thứ tư
ngồi điều tức trong miếu" mà người chơi đã tiêu 30 ngày trước đó.

### Cổng mở: chỉ cày từ đoạn truyện cho phép

Đoạn JSON khai `"mo_tu_luyen": true` thì cổng mở, và **ở mở suốt phần còn lại của
chương**. Bốn đoạn mở: `c1_d11`, `c1_p13` (chương 1), `c2_d27`, `c2_p23` (chương 2) —
mỗi nhánh một đoạn, ngay trước trận lớn.

`vao_dong` từ chối kèm lý do thay vì im lặng. Bản lưu cũ chưa có cờ thì suy từ `da_qua`
(`_da_qua_cong_mo`), nên người đang chơi dở không bị khoá oan.

### Trần cảnh giới: tách theo nhánh

`TRAN_CANH_GIOI` (một số/chương) → `_tran_canh_gioi(state)` (hàm, xét nhánh trước):

| Chương | Nhánh | Trần |
|---|---|---|
| 1 | `mon_phai` | Luyện Khí tầng 2 |
| 1 | `tan_tu` | Luyện Khí tầng 3 |
| 2 | — | Luyện Khí tầng 6 |

Lý do: nhánh `mon_phai` đột phá tầng hai ở `c1_p12`, nên trần chung tầng 3 để người
chơi cày vượt mốc rồi câu thoại *"Luyện Khí tầng hai"* hoá sai. Nhánh `tan_tu` đột
phá tầng ba ở `c1_d10`, nên trần tầng 3 mới đúng.

### Đo sau khi sửa

Cày hết 30 ngày ở đúng cổng, rồi đánh trận thật (40 ván mỗi nhánh):

| Nhánh | Cày xong | Thắng boss |
|---|---|---|
| `mon_phai` | Luyện Khí tầng 4 | **36/40** |
| `tan_tu` | Luyện Khí tầng 4 | **30/40** |

Cày ở cổng chương 1 (30 ngày) đưa nhánh `mon_phai` lên **đúng tầng 2**, không vượt —
đó là điều test khoá.

### Giao diện

Nút "Tiến vào tu luyện" khoá mờ khi cổng chưa mở, nhãn đổi thành *"🔒 Chưa tới lúc
tu luyện"*. Bấm vào (nếu còn bấm được) thì nút hiện lý do 2,6 giây thay vì không phản
hồi gì — trước đây `tlMo` `return` im lặng, người chơi tưởng game treo.

### Hai bản engine

Sửa **cả** `game/engine.py` và `docs/game/engine.js`: `_tran_canh_gioi`, cổng trong
`vao_dong`, mở cổng trong `_goi_y`, đóng cổng trong `sang_chuong`, migration trong
`nap`, cờ trong `trang_thai_moi` + `_trang_thai_gon`.

**Test:** Python **522 đạt / 1 hỏng** (chỉ còn chốt bàn giao — chính là mục này),
JS **396 đạt / 0 hỏng**. Thêm 21 phép kiểm Python + 8 phép kiểm JS cho cổng, trần
theo nhánh, migration bản lưu cũ. Kiểm giao diện thật trên trình duyệt: nút khoá
đúng ở đoạn đầu, mở đúng ở `c1_d11`, vào bảng được, "Xuất động" về truyện được.

## 2026-11-17 · Kinh tế: tách hai ví — bạc cho phàm trần, linh thạch cho tu tiên

Truyện đã nói rõ từ `c2_d09`: *"Ở Thái Nam sơn, người ta không mua bán bằng bạc."*
Nhưng engine vẫn chỉ có **một** ví `bac` từ đầu đến cuối, và **săn yêu thú không
cho đồng nào** — tiền chỉ đến từ việc bán xác thú. Người chơi chương 2 đi săn 30
ngày gom được **26 đơn vị tiền**, trong khi món pháp bảo rẻ nhất giá **8** và Kim
Đan Chung giá **130**: kinh tế không đỡ nổi chính nó.

### Hai ví, không có tỉ giá

Không đổi bạc ra linh thạch được, và cũng không cần: mỗi ví có nguồn riêng.

| Ví | Kiếm từ đâu | Tiêu vào đâu |
|---|---|---|
| **Bạc** | bán hàng phàm nhân (nón lá, bánh nướng, rượu) | hàng phàm nhân ở chợ, **luyện đan** |
| **Linh thạch** | giết yêu thú, giết tà tu, bán nguyên liệu/đan/pháp bảo | đan, phù lục, pháp bảo, nguyên liệu |

Luật chia ví nằm ở một hàm duy nhất, `_tien_cua` (bản JS: `_tien_cua`), nên sửa
một chỗ là cả hai engine đổi theo:

- `loai_hang == "pham_nhan"` → **bạc**, mọi chương.
- Còn lại → **linh thạch**, nhưng **chỉ từ chương 2**. Chương 1 người chơi còn là
  phàm nhân, chợ trấn chỉ biết bạc — nên chương 1 mọi món vẫn trả bạc (test khoá).

Sếp chốt: **luyện đan vẫn tốn bạc** (công lửa, củi, thời gian là thứ phàm trần),
còn **bán nguyên liệu thì thu linh thạch** (nanh sói, mật xà là hàng của người tu).

### Rơi linh thạch khai riêng từng con

Tỉ lệ thắng đo được chênh nhau **0% tới 100%** giữa các con, nên dùng chung một
tỉ lệ theo hạng là sai: Bạch Thố Tinh ở tầng 1 thắng 100% sẽ thành máy in, còn
Hắc Xà Yêu Vương thắng 0–6% thì không ai buồn đánh.

| Con | Hạng | Tỉ lệ rơi | Số viên |
|---|---|---|---|
| Sơn Trư | thường | 30% | 1 |
| Thanh Xà | thường | 35% | 1 |
| Bạch Thố Tinh | thường | 25% | 1 |
| Dã Lang | thường | 45% | 1 |
| Hắc Thử | thường | 30% | 1 |
| Hắc Lang Tinh Anh | tinh anh | 55% | 2 |
| Thiết Giáp Thử | tinh anh | 55% | 2 |
| Xích Viên Tinh Anh | tinh anh | 65% | 2 |
| Bạch Lang Yêu Vương | yêu vương | **100%** | 5 |
| Hắc Xà Yêu Vương | yêu vương | **100%** | 6 |

Tà tu (`c2_d25c_1` đã ghi *"trong túi hắn có ba viên linh thạch"*) cho **cố định
3 viên** khi thắng — giết người là mốc truyện, không đổ xúc xắc.

Đo thật, 30 nhân vật × 25 trận ở tầng 6: **440 trận thắng, 125 lần rơi = 28.4%**.
Chương 1 chạy cùng cách: **0 linh thạch** (đúng luật chia ví).

### Sửa kèm: Hắc Thử thôi rơi "Bạc vụn"

`TL_YEU_THU` khai Hắc Thử rơi `"Bạc vụn"` với `so_vat: 2` — nhưng "Bạc vụn" là
**tên vật phẩm khởi đầu**, không phải tiền: nhặt được 2 cái "Bạc vụn" mà ví không
tăng đồng nào, và bán lại cũng không ai thu. Đổi sang `Nanh sói ×1` cho khớp bảng
nguyên liệu luyện đan.

### Bản lưu cũ

`linh_thach` từng là **bí danh** của `bac` trong `luu`/`nap`, nên bản lưu cũ chỉ
có một trong hai khoá. Nay thêm `phien_ban_tien = 2` làm dấu: bản lưu **không có**
dấu này bị coi là bản cũ, `linh_thach` bị xoá và dồn hết về bạc. Bản lưu mới giữ
hai ví riêng.

### Giao diện

Bảng chỉ số thêm dòng **Linh thạch** (`dBac` trước đây đọc `tt.linh_thach ?? 0` —
đúng cái bí danh cũ, nay đọc thẳng `tt.bac`). Màn động phủ thêm ô thứ hai. Chợ và
danh sách bán lại đọc `h.tien` / `v.tien` do engine trả về, nên mỗi dòng hiện đúng
đơn vị của món đó thay vì viết cứng "bạc".

**Test:** Python **502 đạt / 1 hỏng** (chỉ còn chốt bàn giao — mục này giải), JS
**389 đạt / 0 hỏng**. Thêm 22 phép kiểm Python + 17 phép kiểm JS cho hai ví, rơi
linh thạch, tà tu và bản lưu cũ. Đối chiếu chéo: 5 nhân vật × 20 trận cho ra **cùng
một dãy số** ở hai engine.

## 2026-11-17 · Chương 2: cảnh giới viết cứng, sách mâu thuẫn, linh căn nói khống

Ba nhóm lỗi nội dung đã điều tra và chốt trước đó, nay sửa một lượt.

### 1. Cảnh giới người chơi bị viết cứng trong lời thoại

12 chỗ trong `chuong2.json` nói thẳng *"Luyện Khí tầng hai"* / *"tầng ba"*, nên
người chơi đã luyện vượt mốc vẫn bị NPC gọi sai tầng — và lời khuyên "ngươi
không thắng được" thành vô nghĩa khi người chơi đã mạnh hơn địch.

Thêm hai chỗ trống thay được trong lời kể, cả **hai engine**:

- `{canh_gioi}` → cảnh giới thật, dạng chữ (`canh_gioi_chu`): "Luyện Khí tầng 3"
  → "Luyện Khí tầng ba".
- `{hon_nguoi}` → khoảng cách tới cảnh giới địch khai ở `canh_gioi_dich` của đoạn:
  hơn ≥2 bậc thì "hơn ngươi ba bậc", hơn 1 bậc thì "hơn ngươi một bậc", bằng hoặc
  hơn thì "không còn hơn ngươi nữa".
- `{loi_khuyen}` → lời khuyên theo **tỉ lệ thắng thật**. Kịch bản viết cứng "ngươi
  chỉ có thể chọn cách sống sót", nhưng đo được: tầng 5 thắng **30%**, tầng 6 thắng
  **98%** — câu ấy thành sai. Nay ≥60% → "Ngươi đánh được…", ≥20% → "Ngươi có thể
  thử…", dưới nữa mới giữ câu gốc. Bỏ luôn ba câu "không thắng được" tuyệt đối.

Số đo (cùng một state, `canh_gioi_dich = Luyện Khí tầng 5`):

| Người chơi | Câu ra |
|---|---|
| Luyện Khí tầng 2 | "Ngươi mới Luyện Khí tầng hai. Hắn hơn ngươi ba bậc." |
| Luyện Khí tầng 4 | "… Hắn hơn ngươi một bậc." |
| Luyện Khí tầng 6 | "… Hắn không còn hơn ngươi nữa." |

### 2. Sách của Hàn Lập mâu thuẫn với chính nó

`c2_p03` (không thể tránh — đã đo bằng duyệt đồ thị: `p01 → p12` bỏ `p03` là
**không có đường**) nói Hàn Lập mở túi lấy cuốn sách của Mạc Đại Phu, chữ lạ.
Nhưng `c2_p12` lại bảo cuốn đó là **Trường Xuân Công, tầng bốn tới tầng sáu**, và
`c2_p13a` lặp lại y nguyên. Sửa cả hai theo `c2_p03`: chữ lạ, sổ tay của Mạc Đại
Phu. Đồng thời `c2_p12` bỏ câu "mua được ở quầy bên kia" — trái với nguồn gốc.

### 3. Nhân vật nói mình có thiên linh căn dù chưa đi đo

Đường tới `c2_p24` / `c2_p25x` có thể **tránh** cảnh đo linh căn `c2_p20c`
(đo được: `p01 → p24` bỏ `p20c` = có đường). Trong khi đó lời thoại vẫn nói
*"Ta có thiên linh căn"*.

Thêm cơ chế biến thể theo cờ sự kiện, cả **hai engine**:

- Đoạn khai `ke_theo_su_kien: [{su_kien: [...], ke}]`; lấy biến thể **đầu tiên**
  mà mọi cờ đều có, không có thì dùng `ke` gốc.
- Cờ dùng lại `biet_thien_linh_can` — **đã có sẵn** trong `hieu_ung` của lựa chọn ở
  `c2_p20c` / `c2_d23c`. Ban đầu tôi định thêm cờ mới `do_linh_can`; đo bằng luồng
  thật thì cờ bật ra là `biet_thien_linh_can`, nên biến thể **không bao giờ chạy**.
  Đã bỏ cờ thừa, trỏ biến thể về cờ có thật — kiểm lại thì `p20c → chọn → p24`
  ra đúng bản "nói thẳng thiên linh căn".
- `c2_p24`, `c2_p25x`: bản `ke` gốc = **chưa đo** (giấu, không nói ra linh căn);
  biến thể gắn cờ = bản cũ (nói thẳng thiên linh căn).

### 4. Kể ngược thời gian và nhãn nút trùng câu mở đoạn

- `c2_d22b` / `c2_p19b` (cảnh **trước** trận) đã kể *"Ta sống. Nhưng khi trời
  sáng, chỗ Hàn Lập nghỉ đã trống"* — tức kể việc chưa xảy ra. Cắt đoạn kết, dời
  xuống `c2_d23b` / `c2_p20b` (tìm hắn) và `c2_d23c` / `c2_p20c` (đi đo linh căn),
  thêm nhịp "Ta ngồi đó tới trưa" để nối canh ba → chiều.
- 8 nhãn nút trùng đúng câu mở đầu đoạn đích ("Sáng hôm sau", "Sáng ngày cuối")
  → đổi thành "Để sáng mai tính" / "Đi tiếp, không nhìn lại" / "Nói nốt rồi đi".

### 5. Túi đồ không cho thấy món nào thắng được

`tl_phap_bao_co` thêm `ti_le_thang`: tỉ lệ thắng tà tu **nếu mặc món đó**, chạy
mô phỏng thật rồi trả `trang_bi` về như cũ. Cùng bậc cùng phẩm mà chênh rất xa —
đo được: `tc=10, pt=8` → không mặc **92%**, Thanh Mộc Kiếm cực phẩm **44%**
(hệ mộc bị kim khắc), Huyền Thiết Đao cực phẩm **100%**.

### Kiểm chứng

| Việc | Số đo |
|---|---|
| Test Python | **481 đạt / 0 hỏng** |
| Test JS (`node game/_test_engine.js`) | **372 đạt / 0 hỏng** |
| Đối chiếu hai engine trên dữ liệu thật | 30 mẫu (3 cảnh giới × 2 cờ × 5 đoạn), **0 lệch** |
| `chuong2.json` game/ ↔ docs/ | `cmp` giống nhau **từng byte** |
| Cảnh giới viết cứng còn lại | 0 chỗ trong lời kể (đã quét `Luyện Khí tầng <số>`) |
| Trạng thái sau khi tính tỉ lệ | `trang_bi` trả về nguyên vẹn |

## 2026-11-17 · Nút "Sang chương" trong động phủ không được nhảy chương giữa truyện

Người chơi báo: đang ở chương 1, cốt truyện chưa xong, hết 30 ngày tu luyện thì
nút **"Sang chương 2 — nhận 30 ngày mới"** hiện ra; bấm là nhảy sang chương 2.
Người dùng chốt **phương án A**: giữ nút hiện luôn nhưng ở trạng thái mờ kèm lý do,
cùng kiểu với nút "Chương N — chưa mở" ở màn kết.

### Nguyên nhân

Hai chốt chặn đã có sẵn nhưng đều bị đi vòng:

- `capNhatNutSangChuong()` chỉ vẽ nút ở màn kết (đúng), và `game_server.py:222`
  từ chối khi `not st.get("ket_thuc")` (đúng).
- Nhưng bản Pages chạy **hoàn toàn trên trình duyệt**, không gọi máy chủ. Nút trong
  ngăn tu luyện gọi thẳng `Engine.sang_chuong(st)` không kiểm điều kiện gì, và bản
  JS của `sang_chuong` cũng chỉ kiểm chương đích có tồn tại.

Đo được trước khi sửa (chơi 5 lượt truyện rồi nghỉ hết 30 ngày):

```
đang ở giữa truyện chương 1: doan c1_d04d | ngày 30 | ket_thuc false
hết 30 ngày trong động phủ        | ket_thuc false | doan vẫn là c1_d04d
BẤM NÚT -> chuong 2 | doan c2_d01 | da_qua [c1_d01..c1_d04c]
```

Chương 1 có 76 đoạn; mất 71 đoạn và **không có hàm nào quay lại**
(`quay_lai_chuong` / `lui_chuong` / `ve_chuong` đều không tồn tại).

### Đã sửa

- `sang_chuong` ở **cả hai engine** chặn khi chưa hết chương:
  `"Chưa hết chương hiện tại — đi hết cốt truyện rồi mới sang được"`.
- `_tl_chi_so` / `tl_trang_thai` trả thêm `chuong`, `ket_thuc`, `chuong_sau`,
  `chuong_sau_mo` để giao diện biết khoá nút và hiện đúng số chương.
- `_chuong_sau_cua(chuong)` (mới, cả hai engine): đọc `ket.chuong_sau`, đoán
  `chuong + 1` khi file chương thiếu — save hỏng không làm sập bảng tu luyện.
- `docs/game/play.html`: nút hiện **luôn**, `disabled` + `opacity .45` khi chưa hết
  chương, nhãn *"Sang chương 2 — chưa hết chương (đi hết cốt truyện trước)"*; dòng
  lý do phía trên nói rõ vì sao chưa bấm được. Bấm khi bị chặn thì hiện lỗi trong
  khung kết quả thay vì im lặng đổi chữ trên nút.
- Hai đường gọi thẳng khác cũng phải đánh dấu `ket_thuc = true` vì chúng **dựng
  thẳng** cảnh chương N: link thử chương `?chuong=N` trong `play.html`, và
  `tools/tao_bao_cao_ban_dong_hanh.py`.

### Kiểm chứng

| Việc | Số đo |
|---|---|
| Test Python | **480 đạt / 1 hỏng** (chỉ còn khối BG bàn giao, chờ chính commit này) |
| Test JS | **372 đạt / 0 hỏng** |
| UI thật, giữa truyện + hết ngày | nút `disabled: true`, `opacity: 0.45`, nhãn "chưa hết chương"; bấm thử → `chuong` trong save vẫn **1** |
| UI thật, đã hết chương | nhánh bấm được (xem ghi chú dưới) |
| Lỗi trang khi chạy | không có |

Ghi chú: `vao_dong` đã chặn `ket_thuc` từ trước, nên trạng thái "đã hết chương mà
vẫn ở trong động phủ" chỉ tới được qua save cũ hoặc gọi API trực tiếp. Nút vẫn xử
lý đúng cả hai nhánh, nhưng đường chơi bình thường chỉ gặp nhánh mờ.

## 2026-11-17 · Chợ theo cảnh giới THẬT + vật phẩm truyện tặng dùng được + NPC chết

Ba lỗi người chơi nêu, gộp một lượt vì cùng gốc: **dữ liệu và giao diện nói một
đằng, luật chơi làm một nẻo**.

### 1. Trần chợ phải là min(trần chương, cảnh giới thật)

Chốt phương án (1a) với người dùng. Trước đây chợ chỉ so với **trần chương**, nên
nhân vật Luyện Khí vào chương 3 vẫn thấy đồ Trúc Cơ — trái hẳn luật "cảnh giới,
không phải tầng" đã chốt ở mục trước. Nay:

- `_tran_canh_gioi_chuong(chuong)` chỉ trả **trần của riêng chương**, `None` khi
  chương chưa khai. Bỏ fallback đoán "Kết Đan" — chính cái đoán đó làm chương 3
  mở toang đồ Kết Đan.
- `_tran_canh_gioi_hieu_dung(state)` = thấp hơn giữa trần chương và cảnh giới
  người chơi. `_hop_canh_gioi(mon, state)` so món với trần hiệu dụng.

Số đo (bạc 99999, cùng một bảng chạy cả Python và JS, **0 lệch**):

| Chương | Cảnh giới người chơi | Trần hiệu dụng | Số món | Có Tử Điện Đao? |
|---|---|---|---|---|
| 2 | Luyện Khí tầng 3 | Luyện Khí | 36 | không |
| 3 | Luyện Khí tầng 3 | Luyện Khí | 36 | không |
| 3 | Trúc Cơ tầng 1 | Trúc Cơ | 40 | **có** |
| 4 | Kết Đan tầng 1 | Kết Đan | 41 | có |
| 5 | Luyện Khí tầng 3 | Luyện Khí | 36 | không |

Mua Tử Điện Đao khi còn Luyện Khí ở chương 3 bị chặn kèm lý do đọc được:
*"Tử Điện Đao là Linh khí của Trúc Cơ kỳ — cảnh giới hiện tại chưa dùng được"*.

### 2. Sáu vật phẩm truyện tặng nằm chết trong túi

Chợ không bán chúng, chúng không nằm trong `TL_CONG_THUC` hay `TL_CHO_HANG`, nên
`tl_vat_chi_tiet` rơi vào nhánh cuối và gán mô tả **"Nguyên liệu — bán lấy bạc"**
trong khi giá là `null`. Người chơi bấm vào thấy một câu sai, và không dùng được gì.

Thêm hai bảng khai báo, cả Python và JS:

- `TL_VAT_DUNG` — vật tiêu hao: `Gói thuốc phòng thân` (uống, hồi 18 sinh lực),
  `Phù lục chưa dùng` và `Tráo phù chưa dùng` (chọn ở ô Phù lục, +14 sát thương hệ
  hỏa một trận). Phù nhặt trong truyện không ghi hệ nên khai hệ hỏa cho khớp câu
  chuyện "một luồng nóng quất ngang vai".
- `TL_VAT_COT_TRUYEN` — vật cốt truyện, **không** bán, **không** tiêu hao:
  `Hồng Trần Kiếm Hạp`, `Ngọc cốt bí ẩn`, `Thăng Tiên Lệnh`. Mỗi món có mô tả thật
  lấy từ chính đoạn truyện đã tặng nó.

Nối vào ba chỗ: `tl_uong` (uống được), `tl_dan_uong_duoc` (hiện nút uống),
`tl_danh` (ném phù truyện như phù chợ). `tl_vat_chi_tiet` trả `loai` là `vat_dung`
hoặc `cot_truyen` thay vì `khác`.

Số đo hai bên khớp: uống Gói thuốc phòng thân `sinh_lực 20 → 26`, món mất, uống
lại báo *"Không có Gói thuốc phòng thân trong túi"*; ném phù ra dòng
*"Ngươi ném Phù lục chưa dùng — +14 sát thương hệ hỏa"*. Chi tiết vật phẩm:
`vat_dung | {sinh_luc:18} | ["uống"]`, `cot_truyen | {} | []`.

Câu "Ngươi ném …" trước in ra hai dấu cách khi món không có phẩm chất — sửa luôn.

### 3. NPC đã chết vẫn hiện như còn sống

Mạc Đại Phu chết ở cổng đông từ chương 1, nhưng sổ NPC vẫn vẽ thẻ bình thường với
thanh hảo cảm, và `_gap_npc`/`_doi_hao_cam` vẫn cho hảo cảm tăng.

Thêm cờ `da_chet` + hàm `_npc_chet`, và khoá hiệu ứng `npc_chet` (danh sách tên)
đọc trong `_ap_hieu_ung`. Giữ NPC trong sổ để người chơi còn nhớ đã gặp ai, nhưng:

- `_gap_npc` không tính lại `thai_do` khi đã chết; `_doi_hao_cam` trả
  *"… đã chết — hảo cảm không đổi"* và không đụng số.
- UI: thẻ mờ, khung đứt nét, tên gạch ngang, ẩn thanh hảo cảm và ẩn điểm số.

Khai `npc_chet: ["Mạc Đại Phu"]` ở **hai** đoạn mở chương 2 — `c2_d01` (nhánh tán
tư) và `c2_p01` (nhánh môn phái) — vì mỗi nhánh vào chương bằng một đoạn khác nhau.

Lưu ý: bản lưu cũ đã đi qua `c2_p01` rồi thì cờ này **không áp lại**. Người dùng
đã chốt là chơi lại từ đầu, nên không viết bước vá save.

### 4. Test

`game/_test_api.py`: **473 đạt, 1 hỏng**. `game/_test_engine.js`: **365 đạt, 0 hỏng**.
Cái hỏng duy nhất là test bàn giao tài liệu — chính mục này là thứ nó đòi.

Hai test cũ khẳng định luật cũ "chương 3 bày được đồ Trúc Cơ" với nhân vật còn
Luyện Khí. Đã tách thành hai vế đúng luật mới: Luyện Khí ở chương 3 thì **không**
thấy Tử Điện Đao, Trúc Cơ tầng 1 ở chương 3 thì **có** — sửa ở cả hai bộ test.

File đã đổi: `game/engine.py`, `docs/game/engine.js`, `docs/game/play.html`,
`game/chapters/chuong2.json`, `docs/game/du-lieu/chuong2.json`,
`game/_test_api.py`, `game/_test_engine.js`.

## 2026-11-17 · Chợ chia nhóm thu gọn được + đồ chia theo cảnh giới (không theo tầng)

Người chơi chương 2 than chợ dài, phải cuộn mãi mới thấy đồ mới; và chương 1 vẫn
bày đan dược là đồ tu tiên. Gốc chung: **chợ không có khái niệm "vùng nào bán đồ
vùng đó"** — mọi món đều hiện, chỉ lọc theo bậc vũ khí.

### 1. Luật cảnh giới: cảnh giới, KHÔNG phải tầng

Chốt với người dùng: món đồ có **cảnh giới tối thiểu** tính theo **cảnh giới gốc**,
bỏ phần tầng. Luyện Khí tầng 1 và tầng 13 dùng chung đồ Luyện Khí; Luyện Khí
**không** dùng được đồ Trúc Cơ. Thêm `CANH_GIOI_GOC` (Phàm nhân → Luyện Khí →
Trúc Cơ → Kết Đan → Nguyên Anh → Hóa Thần) cùng `_canh_gioi_goc()` và
`_hop_canh_gioi(item, chuong)`; trần chương lấy từ `TRAN_CANH_GIOI`.

Trần hiện tại: chương 1–2 = Luyện Khí, chương 3 = Trúc Cơ, chương 4–5 = Kết Đan.

Mọi món trong `TL_CHO_HANG` (22 món), vũ khí, đan, phù đều khai `canh_gioi_can`.
`tl_cho` lọc theo `_hop_canh_gioi`, `tl_mua` từ chối kèm lý do đọc được. Thêm
Trúc Cơ Đan + 3 món Trúc Cơ/1 món Kết Đan để luật có vật chứng thật.

**Đổi tên bậc vũ khí** cho khớp cảnh giới (người dùng chốt phương án "khoá luôn"):

| Bậc | Tên cũ | Tên mới | Cảnh giới |
|---|---|---|---|
| 1 | Phàm khí | Phàm khí | Luyện Khí |
| 2 | Linh khí | **Pháp khí** | Luyện Khí |
| 3 | Pháp bảo | **Linh khí** | Trúc Cơ |
| 4 | — | **Pháp bảo** | Kết Đan |

### 2. Số đo — Python và JS khớp tuyệt đối

Đếm món chợ bày ra (bạc = 99999 để không bị chặn vì thiếu tiền):

| Chương | Python | JS | Trúc Cơ có bày? | Kết Đan có bày? |
|---|---|---|---|---|
| 1 | 28 | 28 | không | không |
| 2 | 36 | 36 | không | không |
| 3 | 94 | 94 | **có** | không |
| 4 | 98 | 98 | có | **có** |
| 5 | 98 | 98 | có | có |

So cả **mã hàng lẫn giá** từng chương: 0 lệch. Đây là kiểm chéo hai bản engine,
không phải chỉ chạy test của từng bên.

### 3. Giao diện: thu gọn từng nhóm

`docs/game/play.html` chỉ (bản `game/play.html` không có màn chợ nên không đụng).
Nhóm hàng: Đồ phàm nhân · Vũ khí · Đan dược · Phù lục. Cả dòng nhãn là nút, có
`aria-expanded`, mũi `▸`/`▾` và số món trong nhóm.

Mặc định **nhóm mới của chương đang chơi thì mở**, nhóm cũ thu gọn — biết bằng
cách so với chợ của chương trước. Nhãn nhóm cũ ghi thêm "· mở từ chương N".
Trạng thái người chơi tự bấm được nhớ **trong phiên**, không ghi localStorage:
nhớ vĩnh viễn thì sang chương mới người chơi lại thấy chợ trống mà không hiểu vì sao.

"BÁN LẠI" **không** thu gọn — đó là túi người chơi, không phải kệ hàng.

Đo trên trình duyệt thật: chương 2 mặc định vẽ 14 món (đồ phàm nhân 22 món bị
thu gọn), bấm nút Đan dược thì còn 12 món; thu gọn hết hai nhóm chương 1 thì chợ
còn 3 dòng nhưng "BÁN LẠI" vẫn hiện. Bấm mua/bán đều chạy, ghi nhớ đúng khoá
`"2|dan"`.

### 4. Test

Thêm 22 test Python + 18 test JS cho luật cảnh giới (tên bậc, cảnh giới gốc bỏ
tầng, chợ từng chương không bày/không bán đồ vượt trần, mọi món đều khai cảnh
giới). Sửa 1 test cũ đang đòi bậc 2 tên "Linh khí" — đúng chỗ vừa đổi theo yêu cầu.

`game/_test_api.py`: **472 đạt, 1 hỏng** — cái hỏng là test bàn giao tài liệu, và
chính mục này là thứ nó đòi. `game/_test_engine.js`: **364 đạt, 0 hỏng**.

File đã đổi: `game/engine.py`, `docs/game/engine.js`, `docs/game/play.html`,
`game/_test_api.py`, `game/_test_engine.js`.

## 2026-11-17 · Tinh anh tầng 4 hiện 100% thắng, và chợ chương 1 vẫn bán đan dược

Hai lỗi người chơi báo, hai gốc khác nhau. Cả hai đều **không phải lỗi công thức**.

### 1. "Tinh anh Luyện Khí tầng 4 mà hiện 100% thắng"

Đo trước khi sửa (người chơi Luyện Khí tầng 1, tay không, `_ti_le_thang`):

| Thú | Bậc | Máu khai trong bảng | Tỉ lệ hiện |
|---|---|---|---|
| Dã Lang (thường) | tầng 3 | 42 | 0% |
| Hắc Lang Tinh Anh | tầng 4 | **18** | 0% |
| Hắc Lang Tinh Anh + Huyền Thiết Đao | tầng 4 | **18** | **99%** |
| Hỏa Vân Chủy + Hắc Lang Tinh Anh | tầng 4 | **18** | **100%** |

Gốc: **bảng dữ liệu thú khai ngược**. Tinh anh và yêu vương có máu ÍT hơn thú
thường cùng bảng — Hắc Lang tinh anh 18, Thiết Giáp Thử 16, Xích Viên 32, trong
khi Dã Lang thường 42. Thú hạng cao chết trước thú hạng thấp, nên hễ người chơi
cầm món có tấn công cao là "tinh anh bậc 4" chết trong 3–4 hiệp. Công thức
`_ti_le_thang` vẫn đúng: nó mô phỏng thật, và mô phỏng thật cũng ra thắng.

Đã sửa — chỉ đổi **dữ liệu**, không đổi luật chơi:

- Hắc Lang Tinh Anh 18 → **56**, Thiết Giáp Thử 16 → **64**, Xích Viên 32 → **78**,
  Bạch Lang Yêu Vương 52 → **92**, Hắc Xà Yêu Vương 50 → **100**.
- Giữ nguyên `TL_NGUONG = {thuong: 0, tinh_anh: 0, yeu_vuong: 0}` — bạn đã chốt
  2026-11-28 là **bỏ ngưỡng cảnh giới**, tầng nào cũng có cơ duyên gặp yêu vương.
  Tôi đã thử dựng lại ngưỡng (tinh anh tầng 3, yêu vương tầng 5) rồi tự lùi: làm
  vậy là sửa triệu chứng và phá quyết định thiết kế của bạn.

Đo sau khi sửa (tay không):

| Cảnh giới | Hắc Lang tinh anh | Xích Viên tinh anh | Yêu vương |
|---|---|---|---|
| Luyện Khí tầng 1 | 0% | 0% | 0% |
| Luyện Khí tầng 3 (+Huyền Thiết Đao) | 86% | 0% | 0% |
| Luyện Khí tầng 5 (tay không) | 100% | 60% | 0% |
| Luyện Khí tầng 7 (tay không) | 100% | 100% | 94% |

Tinh anh bậc 4 giờ là **mốc phải lên tầng mới đánh được**, đúng ý nghĩa của nó.

### 2. "Chương 1, 2 vẫn ở phàm nhân mà chợ toàn đồ tu tiên"

Đo trước khi sửa, chợ chương 1: **28 món — 22 phàm nhân (78%), nhưng vẫn có 4 dòng
đan dược và 6 dòng phù lục**. Chương 2: thêm 10 dòng linh khí nữa.

Gốc: `_pham_tieu_hao` chỉ hạ phẩm chất xuống Hạ/Trung, **không bỏ hẳn nhóm hàng**.
Chợ thị trấn phàm nhân vẫn bày Tụ Khí Đan với Bạo Viêm Phù, chỉ là phẩm thấp.

Đã sửa:

- `_pham_tieu_hao` trả **tuple rỗng** ở chương 1 → chợ không bày đan, không bày
  phù lục. Mua cũng bị chặn kèm lý do: *"đan dược, phù lục là đồ tu tiên, phải tự
  luyện hoặc săn mà kiếm"*.
- Chương 2 (Thái Nam Tiểu Hội — lần đầu chạm giới tu tiên) mở **hạ phẩm**.
  Chương 3+ mở đủ bốn phẩm.
- `TL_PHAM_CHO` khoá theo **chương** thay vì theo **bậc vũ khí**. Trước đây phàm
  khí bán ở chương 2 vẫn hưởng luật "bậc 1 = 4 phẩm" của chương 1 — sai.
   Chương 1: phàm khí 2 phẩm thấp; chương 2: 3 phàm khí + 6 linh khí, mỗi món hạ phẩm.
- `_pc_mua`: mua không ghi phẩm thì lấy **phẩm rẻ nhất chợ đang bày**, không mặc
  định "trung". Trước đây ở chương 2 bấm mua món đang thấy trên kệ lại bị báo
  "chợ không bán phẩm đó" — bày mà không mua được.

Đo sau khi sửa:

| Chương | Tổng món | Phàm nhân | Đan | Phù lục | Pháp bảo |
|---|---|---|---|---|---|
| 1 | 28 | **22 (78%)** | **0** | **0** | 6 |
| 2 | 39 | 22 (56%) | 2 | 3 | 12 |
| 3 | 48 | 22 (46%) | 8 | 12 | 6 |

Cả hai bản Python và JS đều sửa y nhau. Test: **Python 453 đạt, JS 346 đạt**.

## 2026-11-17 · Chợ thành chợ thị trấn, và rơi đồ thành ngẫu nhiên thật

Hai lời phàn nàn, cùng một gốc: **bảng dữ liệu đúng nhưng đường chơi bị chặn**.

### 1. Chợ toàn đồ tu tiên

Đo trước khi sửa: chợ chương 1 có **34 món, chỉ 2 món phàm nhân** (Linh thảo, Bánh
nướng) — 6%. Một thị trấn phàm nhân mà quầy hàng toàn đan dược với linh khí.

Đã sửa:

- **Hàng phàm nhân từ 2 lên 22 món**: gạo, cá khô, mắm tép, củi, nồi đất, thúng,
  nón lá, áo tơi, guốc, kim chỉ, giấy gió, hương trầm, thuốc hoang, rượu gạo…
  Mỗi món có giá và mô tả riêng, không phải hàng trang trí.
- **Đồ ăn dùng được thật**: `tl_uong`/`tl_dan_uong_duoc` nhận cả đồ phàm nhân.
  Bánh nướng +3 sinh lực, cơm nắm +5, thuốc hoang +9, rượu gạo +4 sinh lực +1 thần
  niệm. Trước đây Bánh nướng ghi "ăn hồi 3 sinh lực" mà **không có hàm nào ăn được**.
- **Đan và phù lục cũng theo luật của pháp bảo** (`_pham_tieu_hao`): chương 1–2 chỉ
  bày Hạ/Trung phẩm. Phẩm cao phải luyện hoặc săn.
- Chợ có **nhóm hàng** trong giao diện: Đồ phàm nhân → Vũ khí → Đan dược → Phù lục.
- **Hàng phàm nhân bán lại được** (nửa giá chợ). Trước khi sửa: mua Nón lá xong chợ
  không thu — mua nhầm là mất trắng.

Đo sau khi sửa (chương 1): **44 món, 22 món phàm nhân = 50%**, là nhóm lớn nhất.
Chương 2: 56 món, 22 phàm nhân = 39%.

### 2. Farm hai con ra y hệt nhau

Đo trước khi sửa: cày 400 trận chỉ rơi **6/17 loại món**, phẩm gần như dính chặt
vào tên món. Nguyên nhân không phải bảng tỉ lệ mà là **hàm ngẫu nhiên**: LCG cũ
cho hai số liền nhau luôn cùng nửa khoảng, nên "tung xúc xắc chọn món" rồi "chọn
phẩm" thực chất dùng gần như cùng một số.

Đã sửa: viết lại `_ngau_nhien` ở **cả hai bản**, thêm `_tl_hat`, `_chon_theo_ti_le`,
`_chon_do_roi`; bảng `TL_TI_LE_ROI` (theo hạng thú) và `TL_TI_LE_PHAM_ROI` (theo
phẩm). Đo sau: 400 trận → **14/17 loại món**, ~8.5% cực phẩm, hai bản Python/JS
phát ra **cùng một dãy số**.

### Test

Python **441 đạt** (thêm 35) · JS **341 đạt** (thêm 29). Thêm kiểm chống tương
quan: hai số liền nhau phải khác nửa khoảng ~50% số lần.

## 2026-11-30 · Săn yêu thú cũng lên được tầng

Bạn nói: "tôi muốn săn yêu thú cũng lên tầng". Trước đây không được — tôi đo trước
khi sửa: **30 ngày săn thuần chỉ được 18.8/100 tu vi**, không ván nào lên tầng.

Nguyên nhân có hai, cả hai đều phải sửa:

1. **Thua không được gì.** Chỉ thắng mới có tu vi. Mà tỉ lệ thắng 17–20% (bạn chọn
   giữ độ khó), nên 30 ngày chỉ thắng được ~2 trận.
2. **Mỗi trận tốn quá nhiều sinh lực** so với ngày. Đánh 3 hiệp mất 6–9, thua mất
   thêm 4, nghỉ hồi 12. Nên 30 ngày chỉ đánh được ~10 trận.

### Đã sửa

- **Thua vẫn được tu vi** (`TL_TU_VI_THUA = 7`): cọ xát cũng ngộ đạo, ít hơn thắng
  nhiều (thắng 12–16). Đây là chỗ chính giúp lên tầng được.
- **Mỗi hiệp 1–2 sinh lực** (trước 2–3): một trận mất 3–6 thay vì 6–9.
- **Thua phạt 3** (trước 4).
- **Tu vi mỗi con tăng 2.5–3 lần**: thường 3–5 → 12–16; tinh anh 9–11 → 26–30;
  yêu vương 20–24 → 48–56. Đây là phần thưởng cho việc đánh con mạnh.

Tỉ lệ thắng **giữ nguyên 17%** — không đụng, đúng như bạn đã chọn.

### Đo sau khi sửa

| | Trước | Sau |
|---|---|---|
| Tu vi sau 30 ngày săn thuần | 18.8/100 | ~65/100 |
| Ván lên được tầng 2 | **0/30** | **93/100** |
| Trận đánh được trong 30 ngày | 10.8 | 12.2 |

Bấm nút thật trên giao diện: **11 trận + 4 lần nghỉ → Luyện Khí tầng 2**, còn dư 4 ngày.

Vẫn không dễ quá: 7/100 ván vẫn không lên tầng, và chương 1 chặn trần ở tầng 6 nên
không thể nhảy cóc.

## 2026-11-29 (tiếp 2) · Ba lỗi bạn báo tiếp: máy ngẫu nhiên, chợ, hết ngày

Lần này tôi **tái hiện được** cả ba trước khi sửa. Lần trước tôi sửa mù nên vẫn còn lỗi.

### Lỗi 1 — "random 20 lần ra đúng 2 con" → ĐÃ SỬA (đúng như bạn nói)

Tái hiện: bấm nút **"Đổi con khác" 20 lần** trên trình duyệt → ra
`thanh_xa bach_tho thanh_xa bach_tho ...` **đúng 2 con**, xen kẽ đều.

Nguyên nhân thật, khác hẳn lần sửa trước:

1. `_tl_ngau` khoá hạt giống theo **`ngay_da_dung`** và **số dòng nhật ký**. Hai thứ
   đó **chỉ đổi khi tốn ngày**. "Đổi con khác" không tốn ngày → trả về **đúng một
   con số** mỗi lần. Nên chỉ còn 2 con là do bước chọn hạng.
2. `_tl_chon_thu` gọi máy ngẫu nhiên **hai lần** một lượt (chọn hạng, rồi chọn con).
   Hai số liên tiếp của máy LCG này gần như đối nhau, nên xen kẽ đều.

Đã sửa: thêm bộ đếm **`luot_ngau`** tách rời khỏi ngày (mỗi lần gọi là một số mới),
và bước chọn con dùng số **phái sinh** từ số thứ nhất thay vì lấy số thứ hai.

Đo lại: **600 lần bấm** → **5 con**, **0 lần** lặp lại con vừa xem.

### Lỗi 2 — chợ chỉ mua, không bán → ĐÃ THÊM BÁN

Đúng, trước đây chợ **chỉ có 2 món để mua**, không thu lại gì. Nguyên liệu săn được
(manh sói, mật xà...) nằm chết trong túi, không có cách nào thành bạc — đúng như bạn nói.

Đã thêm hàm `tl_ban` + bảng giá thu, và mục **"BÁN LẠI — thứ ngươi có trong túi"** ở
màn chợ. Chỉ hiện thứ **đang có**, ghi rõ giá trước khi bấm.

| Món | Giá bán |
|---|---|
| Nanh sói · Mật xà · Linh thảo | 1 bạc |
| Tụ Khí Đan | 6 bạc |
| Hồi Lực Đan | 8 bạc |

Không thu **Bạc vụn** (đó là tiền, không phải hàng). Mua vào 2 bạc, bán ra 1 bạc nên
không lấy chợ làm máy in bạc.

Đo: túi có 3 nanh sói, bấm bán → **bạc 3 → 4**, túi còn 2.

**Vẫn chưa có** vũ khí / phù lục / công pháp. Bạn hỏi đúng chỗ trống đó — nhưng ba thứ
ấy chưa tồn tại trong game (chưa có mã vật phẩm, chưa có chỗ dùng). Thêm chợ bán thứ
không tồn tại thì chỉ là nút bấm ra lỗi. Tôi để riêng, chờ bạn chốt có muốn làm hệ
vũ khí/phù lục không.

### Lỗi 3 — "test hết 30 ngày vẫn chưa lên nổi 1 level" → ĐÃ SỬA

Tôi tái hiện được **hai** chuyện khác nhau, cả hai đều thật:

**a. Chơi 30 ngày chỉ săn (không đả tọa) thì đúng là không lên tầng.**
Đo: 10 trận, thắng 1, hết ngày ở **tầng 1, tu vi 15/100**. Đây là *thiết kế* (bạn chọn
phương án B: săn là đường phụ), nhưng giao diện **không nói** cho bạn biết phải đả tọa.
Chữ trên màn chỉ ghi "+12 tu vi" ở nút Đả tọa — không nói đó là đường chính.

**b. Hết 30 ngày là KẸT THẬT, không có nút nào bấm.** Đây là lỗi nặng nhất.
Ngày **chỉ hồi khi sang chương**, mà nút "Sang chương" chỉ nằm ở **màn truyện**.
Người chơi ở trong động phủ thấy "Hết ngày của chương này. Xuất động để về truyện"
nhưng bấm Xuất động xong vẫn không thấy nút sang chương ở đâu rõ ràng → tưởng hỏng.

Đã sửa: màn tu luyện khi hết ngày có **nút to "Sang chương N — nhận 30 ngày mới"**.
Đo: 0 ngày → bấm → **30 ngày, chương 2**, tu vi giữ nguyên, trần nâng lên tầng 6.

### Một lỗi tôi tự tạo rồi tự bắt

Tôi viết nhãn nút bán là `+1 ngày · 1 bạc` — sai dấu, đọc thành "được thêm 1 ngày".
Bán **tốn** 1 ngày. Đã sửa thành `1 ngày · +1 bạc`. Đọc lại chữ trên màn hình mới thấy.

### Test

- JS: **272 đạt, 0 hỏng** (thêm 9 phép cho ba lỗi này)
- Python: **312 đạt, 0 hỏng** (thêm 9 phép)
- Python ↔ JS: dãy yêu thú và tỉ lệ thắng **khớp từng ký tự**

## 2026-11-29 (tiếp) · Lỗi 2 — bạn chọn B: sửa tu vi + sinh lực, giữ 18% làm độ khó

Bạn chọn **B**. Tôi chỉ đụng **tu vi** và **sinh lực**. Không sửa tỉ lệ thắng, không
thêm kinh tế bạc, không thêm bán nguyên liệu — đúng phạm vi bạn chốt.

### Bốn con số đã đổi

| Thứ | Trước | Sau | Vì sao |
|---|---|---|---|
| Đả tọa mỗi lượt (3 ngày) | 8 tu vi | **12 tu vi** | 8 × 10 lượt = **80**, cần **88** → không lên nổi tầng nào. 12 × 10 = **120**, lên được tầng 2 rồi còn 6 ngày |
| Sát thương mỗi hiệp | 4–8 | **2–3** | một trận 3 hiệp mất 6–9 thay vì 12–25 |
| Phạt khi thua | −6 | **−4** | thua không còn bị phạt nặng gấp đôi một hiệp |
| Nghỉ 1 ngày hồi | 6 | **12** | nghỉ 1 ngày là đánh tiếp được, không phải nghỉ 3 ngày |

### Đo lại sau khi sửa

| Số đo | Trước | Sau |
|---|---|---|
| Đả tọa 30 ngày | tầng 1, tu vi 80/100 (không lên tầng) | **tầng 2**, tu vi 24/135 |
| Sinh lực mất mỗi trận | 21.5 (đánh được **1.2** trận) | **10.8** (đánh được **2.4** trận) |
| Nghỉ 1 ngày | hồi 6 | **hồi 12** |
| **Tỉ lệ thắng tầng 1** | **18%** | **18%** — **giữ nguyên**, đúng ý bạn |

Tỉ lệ thắng đo lại 300 trận: **53/300 = 18%**, y như trước. Độ khó đánh nhau vẫn thật.

### Chỗ vẫn còn khó — tôi nói thẳng để bạn biết

Đường **săn thuần** vẫn chậm: 30 ngày săn + nghỉ chỉ được khoảng 1 nguyên liệu, không
lên tầng. Nhưng **không còn bế tắc**, vì đả tọa là đường chính và nó đã thông. Đường
luyện đan vẫn cần **2 linh thảo** mà bạc khởi đầu chỉ 3 (mua được 1) — đây là **kinh tế
bạc**, nằm ngoài phạm vi B bạn chọn, nên tôi **không sửa**.

### Test

- JS: **261 đạt, 0 hỏng** (thêm 3 phép chống bế tắc)
- Python: **301 đạt, 0 hỏng** (thêm 3 phép chống bế tắc)
- Python ↔ JS: dãy yêu thú và tỉ lệ thắng **khớp từng ký tự**

## 2026-11-29 · Ba lỗi bạn báo: sửa 2, đo xong 1 còn chờ bạn chọn

Bạn báo ba lỗi trong màn "Tiến vào tu luyện". Tôi đo từng cái bằng số trước khi sửa,
vì hai lần trước tôi đoán sai nguyên nhân.

### Lỗi 1 — "mục tiêu cứ lặp lại một con, không đổi được" → ĐÃ SỬA

Nguyên nhân thật **không phải** máy ngẫu nhiên. Gieo hạt vẫn đúng. Có ba chỗ cộng lại:

1. Bảng chỉ có **4 con**, nên 1/4 khả năng gặp lại y con cũ.
2. `tl_dau` (xem trận) **cũng bị khoá khi bị thương** — mà nó là đường duy nhất để
   xem con khác. Bị thương là mù luôn.
3. `tlKqHtml` giữ kết quả trận cũ khi quay lại màn Săn, nên thấy y nguyên chữ cũ.

Đã sửa:

| Việc | Trước | Sau |
|---|---|---|
| Số yêu thú | 4 | **10** (5 thường, 3 tinh anh, 2 yêu vương) |
| Hạng theo cảnh giới | không có | tầng 1–2 chỉ gặp thường; tinh anh từ tầng 3; **yêu vương từ tầng 5** |
| Con vừa đánh | gặp lại ngay | **không bao giờ trả lại y con vừa đánh** |
| Thua hết cả nhóm | kẹt vĩnh viễn | cho thử lại từ đầu, **vẫn tránh con vừa đánh** |
| Xem trận khi bị thương | bị chặn | **vẫn xem được**, chỉ Đánh mới cần sức |
| Màn Săn khi bị thương | chỉ báo lỗi, ngõ cụt | **có nút Nghỉ tại chỗ**, ẩn nút Đánh |
| Đổi mục tiêu | không có | **nút "Đổi con khác"**, không tốn ngày |
| Tu vi mỗi con | cố định 6 | theo con: 3–24 (yêu vương thưởng lớn) |

Kiểm bằng số: chạy 10 vòng "xem → đánh → nghỉ", **0 lần** gặp lại đúng con vừa thua.
Bản Python và bản JS ra **cùng một dãy** (so từng ký tự, khớp tuyệt đối).

Một lỗi phụ tôi tự tạo rồi tự bắt: tôi viết `dau =` thay vì `dau +=` trong `tlManSan`,
làm cảnh báo bị thương bị ghi đè nên nút Nghỉ không hiện. Test trình duyệt bắt được.

### Lỗi 3 — nút "Hệ Thống" nhảy lên trên → ĐÃ SỬA

Tôi **đo được** chứ không đoán. Quét 9 độ rộng màn hình, so vị trí nút giữa chương 1
và chương 2:

| Rộng | Trước | Sau |
|---|---|---|
| 320px | lệch | **giống** (y=115) |
| 360 / 390px | giống | giống (y=65) |
| **414px** | **LỆCH: chương 1 y=13, chương 2 y=65** | **giống** (y=65) |
| **430px** | **LỆCH** | **giống** (y=65) |
| 431px+ | giống | giống |

Đúng cỡ **iPhone Pro Max (430px)**. Nguyên nhân: mỗi nút tự co giãn riêng, nên khi nhãn
chương dài (chương 2 dài hơn chương 1) thì nút Hệ Thống bị đẩy lên hàng của tiêu đề.
Sửa: gộp 4 nút vào một khối `.topbar-nut` chiếm trọn một hàng, chia đều `flex:1 1 0`.

### Lỗi 2 — bế tắc, không lên được tầng → ĐÃ ĐO, CHƯA SỬA (chờ bạn chọn)

Đây là **đổi cân bằng**, không phải sửa bug, nên tôi dừng lại hỏi. Ba số đo:

| Số đo | Giá trị | Nghĩa |
|---|---|---|
| Đả tọa 30 ngày | **80 tu vi** | cần **88** để lên tầng 2 → **không lên nổi tầng nào** |
| Sinh lực mất mỗi trận | **21.5 / 26** | đánh được **1.2 trận** là kiệt sức |
| Tỉ lệ thắng ở tầng 1 | **18%** | thua 5 lần mới thắng 1 lần |

Cộng lại: đả tọa thì không lên tầng, đánh thì kiệt sức sau 1 trận, thắng chỉ 18%, mà
bạc chỉ có 3 và chợ chỉ bán 2 món — không có đường nào thoát.

## 2026-11-28 (tiếp 6) · Ba chốt chặn cho bước bàn giao (người dùng chọn "cả 3")

Người dùng trả lời ba câu tôi hỏi: **1. cả 3** · **2. đợi tôi đọc rồi chỉ định** ·
**3. đợi tôi chơi thử**. Nên phiên này chỉ làm việc 1; việc 2 và 3 **không đụng vào**.

### Đã làm cả ba cách chặn

| # | Cách | File | Bắt được gì |
|---|---|---|---|
| a | Kiểm trong bộ test | `game/_test_api.py` khối **BG** | `python3 game/_test_api.py` **hỏng 2 phép** nếu quên bàn giao |
| a | Script kiểm | `tools/kiem_ban_giao.py` (mới) | `--cay` kiểm **trước** khi commit; `--commit REF` kiểm commit cũ |
| b | Git hook | `.githooks/post-commit` (mới) + `core.hooksPath` | Sau mỗi commit tự in khối năm link |
| c | Đưa lên đầu | `AGENTS.md` mục **0️⃣** | Ba bước nằm ở dòng 8 thay vì giữa file |

Hai chi tiết đáng ghi:

- **Chốt theo commit là chưa đủ.** Lúc tôi chạy test thì commit chưa tồn tại, nên phải
  thêm `--cay` kiểm `git status`. Không có nó thì chốt chặn chỉ bắt lỗi sau khi đã đẩy.
- **Bỏ qua ảnh và `.json`.** Commit chỉ có ảnh/dữ liệu sinh tự động thì không cần bàn
  giao — nếu không, mỗi lần thêm ảnh lại bị chặn vô ích.

### Số đo kiểm chứng

| Phép đo | Kết quả |
|---|---|
| `tools/kiem_ban_giao.py --cay` **trước** khi ghi nhật ký | **exit 1**, liệt kê đúng 2 tệp thiếu |
| `game/_test_api.py` **trước** khi ghi nhật ký | **289 đạt, 2 hỏng** — đúng hai phép BG |
| Commit cũ `HEAD~1` (thật sự thiếu nhật ký) | `--commit HEAD~1` → **✗ THIẾU**, exit 1 |
| Commit cũ `HEAD~3` (có đủ) | **✓ có đủ bàn giao** |
| Commit thử `--allow-empty` | hook in **đủ năm link** ngay trong terminal |
| `--ngay-cay` | thoát 0, không phạt |
| Sau khi ghi nhật ký | **290 đạt, 0 hỏng** (Python) · **248 đạt, 0 hỏng** (JS) |
| Thử lại: gỡ `NHAT-KY.md` khỏi cây (`git stash`) | test về **289 đạt, 1 hỏng** → chốt chặn còn sống |
| Commit chỉ có ảnh `HEAD~5` | vẫn **bị chặn** — `.html` viết tay là việc thật, dùng `--ngay-cay` khi cần |

Đã xoá commit thử (`git reset --mixed HEAD~1`) để lịch sử sạch.

### Còn chờ người dùng — KHÔNG tự làm

- **Cổng boss chương 2**: chưa cảnh nào khai `dieu_kien: {canh_gioi}` / `{tin}`.
  Người dùng đang đọc truyện để chỉ định cảnh.
- **Số cân bằng**: đang chờ người dùng chơi thử.

---

## 2026-11-28 (tiếp 5) · TÔI LẠI QUÊN GỬI LINK — lần thứ hai, cùng một lỗi

Người dùng: *"tại sao bạn cứ quên tôi có nhắc sau mỗi phiên làm việc bạn gửi tôi các
link tôi yêu cầu và hãy hỏi tôi cơ mà?"*

**Đúng, và đây là lần thứ hai.** Lần đầu ghi ở mục 2026-11-27: *"phiên trước em đã
không gửi danh sách link cuối phiên"*. Đã ghi vào nhật ký, đã ghi luật vào `AGENTS.md`
dòng 43, đã có script `tools/ban_giao.py` — **vẫn quên lại**. Tài liệu không phải chỗ
hỏng. Chỗ hỏng là tôi báo xong trước khi chạy bước cuối.

### Vì sao lặp lại

Bước bàn giao là **bước số 3, nằm cuối**. Khi việc chính xong, tôi có xu hướng báo
ngay — trí nhớ là chốt chặn duy nhất, và trí nhớ hỏng y như lần trước. Luật ghi trong
tài liệu chỉ có ích nếu đọc lại; tôi đọc lúc mở phiên, không đọc lúc kết phiên.

### Đã làm ngay trong phiên này

- Chạy `python3 tools/ban_giao.py --tu HEAD~3` → **exit 0**, không cảnh báo.
- Tự gọi lại cả năm link bằng `curl` → **200 · 200 · 200 · 200 · 200**.
- Gửi đủ năm link cho người dùng.

### Đề xuất biến nó thành cổng chặn kỹ thuật — CHỜ NGƯỜI DÙNG QUYẾT

Không dựa vào trí nhớ nữa. Ba cách, tôi **chưa làm cách nào** vì đây là đổi cơ chế,
phải hỏi trước:

1. **Thêm kiểm vào bộ test** — `_test_api.py` kiểm commit mới nhất có kèm
   `NHAT-KY.md` + `VIEC-CAN-LAM.md` không; thiếu thì test **hỏng**. Rẻ nhất, chặn được
   đúng lúc tôi chạy test trước khi báo xong.
2. **Git hook `post-commit`** (đặt trong `.githooks/`, bật bằng `core.hooksPath`) tự in
   khối năm link sau mỗi lần commit. Nhắc ngay tại chỗ, nhưng `.git/config` không đi
   theo repo nên máy khác phải bật tay.
3. **Đưa bước bàn giao lên đầu `AGENTS.md`** thành mục 0 "trước khi báo xong", thay vì
   nằm giữa file. Chỉ sửa chữ, không sửa mã.

Nghiêng về **cách 1 + 3**: cách 1 là chốt chặn thật, cách 3 rẻ và sửa đúng thứ tự đọc.

---

## 2026-11-28 (tiếp 4) · "Tiến vào tu luyện": từ thảo luận thành mã chạy được

Người dùng chốt 3 câu cuối, rồi nói *"làm cả 5 việc"*. Đã làm đủ.

### Người dùng chốt gì

1. Ngân sách ngày → **cách A**: 30 ngày dùng chung cả chương, vào nhiều lần vẫn còn ngần ấy.
2. Bảng chi phí → **theo đề xuất**, chấp nhận số là đoán.
3. Dò la → **ngẫu nhiên**, không chắc ra tin.

### Đã làm

- **`game/engine.py`** — thêm khối tu luyện: 5 việc (đả tọa · săn · luyện đan · chợ · dò la)
  + nghỉ. Ngân sách `NGAY_MOI_CHUONG = 30`. Trần `TRAN_CANH_GIOI = {2: "Luyện Khí tầng 6"}`
  ép trong `_thang_cap`. Thêm khoá `canh_gioi` và `tin`/`co_tin` vào `_dieu_kien_hop`.
  `sang_chuong` cấp lại 30 ngày nhưng giữ `ngay_da_dung`.
- **`docs/game/engine.js`** — bản dịch song song, **khớp từng số** với bản Python.
- **`docs/game/play.html`** — nút "🧘 Tiến vào tu luyện" trong ngăn Hệ Thống → màn toàn khổ;
  màn Động phủ + 4 màn phụ (Săn · Đan · Chợ · Dò la); xuất/nhập file save + dòng nhắc.
- **`game_server.py`** — thêm `POST /api/tu_luyen`.
- **`game/_test_engine.js`** — khối **TL** (39 phép kiểm).
- **`game/_test_api.py`** — khối **TL · TL2 · TL3 · TL4** (27 phép kiểm).

### Ba lỗi thật gặp trong lúc làm (ghi lại để lần sau khỏi mò)

1. **`_ap_hieu_ung` trả về danh sách, không nhận tham số `tb`.** Tôi viết
   `_ap_hieu_ung(state, hu, tb)` → `TypeError`. Sửa thành `tb = _ap_hieu_ung(state, hu)`.
2. **Màn phụ không mở.** `tlLam` so `ma === "luyen_dan"` nhưng `tlManCon` dùng `"dan"`.
   Sửa bằng bảng ánh xạ `MAN`.
3. **Ngăn kéo Hệ Thống đè lên màn truyện sau khi xuất động** — người chơi tưởng game treo.
   Thêm `tlDongNganKeo()` gọi ở cả lúc vào và lúc ra. Đây là loại lỗi **chỉ trình duyệt thật
   mới thấy**, test engine không bắt được.

### Số đo kiểm chứng

| Phép đo | Kết quả |
|---|---|
| `node game/_test_engine.js` | **248 đạt, 0 hỏng** |
| `python3 game/_test_api.py` | **289 đạt, 0 hỏng** |
| Hạt giống hai bản | `_hat_giong("Hàn Lập", 0)` = **254229688** ở **cả Python và JS** |
| Ngẫu nhiên bước 0 | **0.568700356176123** ở cả hai bản |
| Cố tình phá trần | test báo *"mong đợi tầng 11, nhận được tầng 6"* → bắt đúng lỗi |
| Cày 200 lần ở chương 2 | dừng ở **Luyện Khí tầng 6** |
| Khổ 390×844 | 7 nút ≥44px, không tràn chữ, `scrollWidth 390 = clientWidth 390`, **0 lỗi JS** |
| Xuất save → xoá localStorage → nạp | tu vi **20**, ngày **27**, tên **khớp tuyệt đối** |

### Còn để ngỏ

- **Chưa cảnh nào trong `chuong2.json` khai `dieu_kien: {canh_gioi}` hay `{tin}`** — cơ chế
  khoá đã sẵn và đã test, nhưng chưa nối vào truyện. Cần người dùng quyết cảnh nào làm cổng.
- Số cân bằng là đoán, chơi thử rồi chỉnh.
- Màn Động phủ chưa có ảnh riêng, đang dùng nền giấy.

---

## 2026-11-28 (tiếp) · Bàn giao: đã đẩy lên live, xác nhận bằng trang thật

Người dùng: *"hãy cập nhập lên repo để tôi chuyển sang khung chat khác làm việc để bạn có
thể tiếp tục hiểu và làm tiếp"* → phiên này chỉ để **đóng gói bàn giao**, không thêm tính năng.

### Trạng thái thật lúc bàn giao (đã kiểm, không phải suy đoán)

| Thứ | Số đo |
|---|---|
| Chương 2 | **164 đoạn** (tán tu 86 · môn phái 78, đếm theo tiền tố `c2_d` / `c2_p`) |
| Đoạn kết thua | 2 — `c2_d27c_thua`, `c2_p23c_thua` |
| Test JS | `node game/_test_engine.js` → **209 đạt, 0 hỏng** |
| Test Python | `python3 game/_test_api.py` → **262 đạt, 0 hỏng** |
| Xưởng ảnh | **70 cảnh**, 23 nhóm — 12 cảnh chiến đấu mới **đã khai, chưa vẽ** |
| Sơ đồ cốt truyện | **240 thẻ** |
| Trang live | `game/du-lieu/chuong2.json` trả **164 đoạn + 2 đoạn thua** (gọi thật, có `?x=` chống cache) |

### Đã đẩy lên `main` trong phiên này

- `680d647` — Chương 2: 24 đoạn mới, engine hai bản, màn thua ở hai bản `play.html`,
  khai 12 cảnh trong Xưởng, dựng lại sơ đồ + txt, cập nhật AGENTS/NHẬT-KÝ/SỔ VIỆC.
- `49ccfb9` — `docs/nhap/ket-thua-chuong-2.html` + 3 ảnh chụp **từ trang live** (390×844 @2x).

Rebase hai lần vì remote có commit mới giữa lúc làm (`b4ec622`, `4a73675`). Xung đột chỉ ở
`tai-lieu/VIEC-CAN-LAM.md` và `docs/xuong/index.html` — giữ cả hai bên, số cảnh lấy theo
thực tế 70 (remote ghi 58).

### Chơi thử trên chính trang live (không phải bản trên máy)

Playwright + chromium, context 390×844 `deviceScaleFactor: 2`, mở
`https://huuducbkb.github.io/game-hong-duc-lam/game/play.html`:

- `c2_d27c_0` → bấm "Đánh tới cùng" → `c2_d27c_thua`
- 2 nút: "↩ Lùi lại, đánh khác" + "↺ Chơi lại từ đầu"; **0** nút sang chương
- `scrollWidth` **390** (không tràn ngang), **0** pageerror, **0** request hỏng

### Sửa số liệu sai trong tài liệu (việc của phiên này)

Sổ việc ghi "nhánh môn phái còn **56** đoạn chưa có cảnh" — đo lại được **67**. Nguyên nhân
lệch: phiên này thêm 12 đoạn môn phái (66 → 78 đoạn, trong đó 55 → 67 đoạn thiếu ảnh), mà
con số 56 trong sổ việc đã cũ từ trước. `AGENTS.md` mục *Cần làm tiếp* còn ghi chương 2
"140 đoạn" và "tán tu 57 · môn phái 56" — đã sửa thành 164 / 86 / 78. Lần sau đọc số ở đây
là số đo lại, không phải số chép tay.

### Câu cho khung chat mới

> Đọc `tai-lieu/NHAT-KY.md` và `tai-lieu/VIEC-CAN-LAM.md` trước, rồi tiếp tục.

### Còn treo (nguyên văn trong sổ việc)

- **67 đoạn nhánh môn phái chương 2 chưa khai cảnh** trong Xưởng.
- **70 cảnh nhánh tán tu chưa vẽ** tấm nào (prompt đã có).
- Ý tưởng RPG grind/tu luyện: người dùng hẹn thảo luận sau, đừng tự làm.

---

## 2026-11-27 (tiếp 3) · Chương 2 có cảnh chiến đấu thật + nhánh "kết thua"

Người dùng nêu: **chương 2 không có cảnh nào người chơi thật sự đánh nhau**. Trước đó
cao trào là người chơi đứng nhìn Hàn Lập giết Kim Quang Thượng Nhân — hoàn toàn thụ động.
Người dùng chọn: thêm **nhánh kết thua**, và ưu tiên làm việc này trước (ý tưởng RPG
grind để sau).

**Ràng buộc canon:** người chơi chỉ Luyện Khí tầng 1–3, **không thể giết tà tu**. Nên
mọi cảnh đánh đều viết theo hướng: thoát thân, chọn địa hình, đánh vào chỗ hở rồi chạy —
không có cảnh "chém chết tà tu tầng năm". Chỉ hai chỗ người chơi thật sự giết được:
tà tu **đã bị thương nặng** (tầng thấp, sắp chết), và đó là lựa chọn của người chơi,
không phải mặc định.

**Đã thêm 24 đoạn** (chương 2: 140 → 164):

- Tán tu: `c2_d22c_0/1/2/3` (ba kẻ áo xám đêm, 3 cách đánh), `c2_d25c_0/1/2` (tà tu bị
  thương ở miệng khe), `c2_d27c_0/1/2/3` + `c2_d27c_thua` (chặn đường, 4 lựa chọn).
- Môn phái: `c2_p19c_0/1/2/3`, `c2_p22c_0/1/2`, `c2_p23c_0/1/2/3` + `c2_p23c_thua`.

**Cơ chế mới trong engine:** đoạn kết thua khai `ket_thuc: true` + `thua: true`, không có
`lua_chon`. `_doan_thua` / `_man_ket_thua` trong `game/engine.py` và `docs/game/engine.js`
trả `thua: true, chuong_sau: null, cho_phep_tu_do: false`. Giao diện bày nút lùi lại và
chơi lại ngay trong màn thua, để người chơi không kẹt ở một màn chữ trơ.

**Kiểm chứng (số đo thật):**

```
node game/_test_engine.js    -> 209 đạt, 0 hỏng
python3 game/_test_api.py    -> 262 đạt, 0 hỏng
```

Chứng minh chốt chặn bắt được lỗi, mỗi lần đều thoát mã 1 rồi khôi phục:

- Bỏ `ket_thuc` khỏi `c2_d27c_thua` → `✗ đoạn kết thua khai đủ cờ ... mong đợi: ["c2_d27c_thua"]`
- Cho mọi cạnh trỏ khỏi `c2_d27c_thua` → `✗ mọi đoạn kết thua đều có đường vào`

Chơi thật trên trình duyệt 390×844 (Playwright + chromium), cả hai nhóm:

- tán tu: `c2_d27 → c2_d27c_0 → c2_d27c_thua`, hiện 2 nút, không có nút sang chương,
  không tràn ngang (`scrollWidth` 390).
- môn phái: `c2_p23 → c2_p23c_0 → c2_p23c_thua`, bấm "Lùi lại" về đúng `c2_p23c_0`
  với đủ 4 lựa chọn.
- Gọi API thật (`/api/new` → chơi hết chương 1 → `/api/sang_chuong` → tới `c2_d27c_thua`):
  payload `thua: true`, `chuong_sau: None`, `cho_phep_tu_do: False`, 0 lựa chọn; thử
  `/api/sang_chuong` khi đang thua bị từ chối đúng.

**Lỗi tự tìm ra khi làm (ghi lại để khỏi lặp):**

1. **Nhánh "tự tìm chỗ nấp" không có phù** → ở ngã ba chỉ còn "chỉ tay phản bạn" hoặc
   "chết". Thêm lựa chọn thứ ba trung tính (ném đá lệch hướng) để mọi nhánh đều có lối
   thoát không phải phản bội.
2. **Test treo chứ không hỏng**: mục L duyệt hảo cảm đệ quy không có tập đã thăm; thêm
   nhánh là số đường nổ theo cấp số nhân — đo được **>5 triệu lần gọi**. Đổi sang duyệt
   theo cặp `(đoạn, hảo cảm)` đã thăm.
3. **Test đi đường trên giấy**: hàm tìm đường duyệt cả lựa chọn bị khoá và đoạn thua, nên
   báo "tới được" trong khi người chơi thật không tới. Đã bỏ hai loại cạnh đó.
4. **Khối S (thêm từ commit khác) đòi mọi đoạn tán tu thiếu ảnh phải khai cảnh trong
   Xưởng.** Mười hai cảnh chiến đấu mới chưa khai → test hỏng. Đã khai đủ (Xưởng: 58 → 70
   cảnh, 19 → 23 nhóm). Ảnh thì chưa vẽ, chỉ mới có prompt.
5. **Bản `game/play.html` không có `lichSu`** (cơ chế lùi là riêng của bản `docs/`), nên
   khối màn thua chép sang bị `ReferenceError`. Bản dev chỉ mời "Chơi lại từ đầu".

Sơ đồ cốt truyện + bản txt đã xuất lại: **240 thẻ** (trước 216), 10 mã cảnh mới có mặt,
không tràn ngang ở 390, nút tải .txt còn.

---

## 2026-11-27 (tiếp 2) · Ghi nhớ lỗi "lựa chọn khác nhau ra cùng một cảnh" + chốt chặn thật

Người dùng yêu cầu: **ghi nhớ lỗi này để tương lai không lặp lại**.

Kiểm tra lại thì phát hiện một sai sót của phiên trước: `AGENTS.md` ghi *"đã có test
chặn tái phát trong `game/_test_engine.js`"* nhưng **thực tế không có test nào**.
Ghi như vậy còn tệ hơn không ghi, vì phiên sau sẽ tin là đã được bảo vệ.

### Đã làm

| File | Việc |
|---|---|
| `game/_test_engine.js` | Thêm khối **N4**: mỗi chương kiểm không cùng đích · đích tồn tại · đoạn ≥ 300 ký tự · chọn thật từng lựa chọn rồi so văn bản |
| `game/_test_api.py` | Thêm khối **Q**: bốn phép kiểm tương tự, chạy trên engine Python |
| `game/chapters/chuong2.json` | Xoá hai cảnh mồ côi `c2_p04_0`, `c2_p23_2` (bị `c2_p04di` / `c2_p23giu` thay thế, không ai trỏ tới): 142 → **140 đoạn** |
| `AGENTS.md` | Sửa phần "test chặn tái phát" cho đúng thực tế; thêm mục **⚠ Tách cảnh dễ để lại cảnh mồ côi** kèm lệnh BFS kiểm; thêm **⚠ Bài học: đừng ghi "đã có test" khi chưa viết test**; thêm **Bẫy khi chạy lại `tools/tach_canh.py`** (không idempotent, tạo cảnh lồng `c2_d27_0_0`) |

### Số đo kiểm chứng

- **Test JS**: 207 đạt · **0 hỏng** · mã thoát 0
- **Test Python**: 249 đạt · **0 hỏng** · mã thoát 0
- **Đoạn mồ côi**: chương 1 `[]` · chương 2 `[]` (trước khi xoá: `c2_p04_0`, `c2_p23_2`)
- **Sơ đồ cốt truyện**: sinh lại, 216 thẻ (76 + 140), 402.106 → đo lại sau khi xoá
- **Trang sơ đồ 390×844**: `scrollWidth` 390 (không tràn ngang), có nút tải, 0 lỗi JS
- **Chứng minh chốt chặn bắt được lỗi**: cố tình sửa `c1_d05` cho hai lựa chọn cùng
  trỏ `c1_d06_0` → test báo `✗ chương 1: không có hai lựa chọn cùng đích` với
  `["c1_d05 -> c1_d06_0 (2 lựa chọn)"]`, mã thoát **1**. Khôi phục xong trở lại 205/0.
- **Dữ liệu sau khôi phục**: `git status` sạch cho `docs/game/du-lieu/chuong1.json`

### Còn treo

- Nhánh `bien_the` chương 2 vẫn chỉ có 2 đoạn (mục cũ trong sổ việc), chưa đụng lần này.
- Chương 2 giờ 140 đoạn (không phải 142) — con số 142 trong các mục cũ là trước khi xoá cảnh mồ côi.

---

## 2026-11-27 (tiếp) · Nút tải toàn bộ cốt truyện (.txt) + sửa danh sách link bàn giao

Người dùng nói rõ hai việc:

1. **Danh sách link cuối phiên sai.** Không phải "các trang vừa đổi", mà là **năm
   link cố định**: xưởng âm thanh · xưởng ảnh · xưởng video · game để chơi · sơ đồ
   cốt truyện. Cơ chế bàn giao thì cứ ghi trong repo là được.
2. **Trang sơ đồ cốt truyện cần nút xuất toàn bộ cốt truyện ra .txt để tải về.**

### Đã làm

| File | Việc |
|---|---|
| `tools/tao_so_do_cot_truyen.py` | Thêm `xuat_txt()`: sinh `docs/nhap/cot-truyen-day-du.txt` cùng lúc với trang sơ đồ. Có ngắt dòng 78 cột, bỏ dấu `*` in nghiêng, in cả giọng kể khác (`bien_the`), điều kiện lựa chọn và hiệu ứng |
| `docs/nhap/so-do-cot-truyen.html` | Thêm nút **⬇ Tải toàn bộ cốt truyện (.txt)**, kèm gợi ý iPhone: *Chia sẻ → Lưu vào Tệp* |
| `tools/ban_giao.py` | Đổi từ "liệt kê trang đã đổi" sang **in đúng năm link cố định**, gọi thử từng cái, in ⚠ nếu khác 200 |
| `AGENTS.md` | Ghi bảng năm link + ví dụ khối link cuối phiên |

### Số đo kiểm chứng

- **Đủ đoạn**: 144/144 đoạn (C1 66 + C2 78), không thiếu mã nào
- **Kích thước**: 256.669 byte · 4.533 dòng
- **Có đủ phần**: lời kết chương ✓ · giọng kể khác ✓ · điều kiện `[cần:` ✓
- **Không còn dấu `*`**: 0 dòng (đã sửa lỗi in nghiêng mở/đóng khác đoạn)
- **Bấm thật trên Chromium 390×844**: tải về `cot-truyen-day-du.txt` 256.669 byte ✓
- **Bố cục**: nút rộng 344px, mép phải 367/390 → **không tràn ngang** ✓
- **Lỗi JS**: 0
- **Test**: Python **227/227** · JS **185/185**
- **Năm link**: cả 5 trả **200**

### Lỗi đã gặp và cách sửa

Dấu `*` in nghiêng có thể **mở ở đoạn này, đóng ở đoạn kia**. Regex theo từng dòng
không bắt được, còn 12 dấu sót. Sửa: chạy regex với `flags=re.S` **trước** khi cắt
đoạn, rồi xoá dấu `*` lẻ còn lại.

---

## 2026-11-27 (tiếp) · Thiết lập cơ chế BÀN GIAO + sửa ngày nhật ký lệch

Người dùng: "sau mỗi phiên làm việc hãy nhớ thêm việc này vào repo để có 1 ngày khung
chat này bị lỗi hoặc bạn bị lỗi tôi có thể mở khung chat mới hoặc AI khác nó vẫn có thể
tiếp tục làm việc thay bạn — điều này gọi là bàn giao, hãy thiết lập cơ chế này."
Và nhắc: "bạn quên 1 việc đó là tôi có nhắc sau mỗi phiên làm việc gửi cho tôi các link
bạn đã không làm" → **đúng, phiên trước em đã không gửi danh sách link cuối phiên.**

### Đã làm

| File | Việc |
|---|---|
| `AGENTS.md` | Thêm mục **🔁 BÀN GIAO** ngay sau phần nhật ký: ba bước bắt buộc (ghi `NHAT-KY.md` → cập nhật `VIEC-CAN-LAM.md` → chạy `ban_giao.py` và **gửi link**), kèm lý do và câu người dùng dán vào chat mới |
| `tools/ban_giao.py` | Script mới: liệt kê trang `.html` đã đổi → đổi thành URL Pages → **gọi thử từng link** (chỉ gửi link trả 200) → in link commit → cảnh báo nếu nhật ký/sổ việc chưa commit. Thoát mã 1 khi còn cảnh báo |
| `tai-lieu/NHAT-KY.md` | Sửa **3 mục ghi sai ngày**: mục hôm nay `11-17` → `11-27`; hai mục "Gợi ý cơ chế chuyển chương" và "CHỐT CHƯƠNG 1" ghi `11-17` nhưng commit thật là `11-25` |

### Phát hiện: đồng hồ máy và ngày trong phiên chat LỆCH NHAU

Đầu phiên ghi `2026-11-17`, nhưng `date -u` và ngày commit đều là **`2026-11-27`** — lệch
10 ngày. Vì vậy `ban_giao.py` **không so ngày** để kiểm bàn giao, mà kiểm
**tệp có nằm trong commit của khoảng đang báo hay không**. Đừng "sửa" nó về cách so ngày.

Đã kiểm đường cảnh báo: `kiem_nhat_ky('0f71b76')` (khoảng rỗng) trả về đúng 2 cảnh báo.

### Số đo kiểm chứng

- `python3 tools/ban_giao.py --tu HEAD~2` → 3 link Pages, **cả 3 trả 200**, 2 link commit
- Đường cảnh báo: khoảng không đụng nhật ký → in 2 nhắc, `exit 1` ✓
- Thứ tự ngày nhật ký sau khi sửa: `11-27 → 11-25 → 11-25 → 11-21 …` ✓

### Cách dùng từ nay

```bash
python3 tools/ban_giao.py --tu HEAD~N   # N = số commit của phiên
```

---

## 2026-11-27 · Bạn đồng hành xuất hiện ngay khi vào đoạn — ĐÃ XONG, ĐÃ ĐẨY

Người dùng: "bạn đồng hành phải xuất hiện ngay khi vào đoạn, không đợi bấm lựa chọn".
Sau đó: "khi viết ảnh các cảnh không cần thêm tôi sẽ tự bổ sung sau" → trang báo cáo
**chỉ có chữ**, không ảnh cảnh.

### Đã sửa

| File | Việc |
|---|---|
| `game/engine.py` | `_doan()` gọi `_ap_hieu_ung_vao(state, d)`. Hàm mới áp `hieu_ung_vao` của chính đoạn, ghi vào `state["da_ap_vao"]` nên **mỗi đoạn chỉ áp một lần** |
| `docs/game/engine.js` | `_doan()` gọi `_ap_hieu_ung_vao(state, d)` — đồng bộ bản web |
| `tools/lap_chuong2.py` | gắn `hieu_ung_vao` cho `c2_d01` (Hồng Trần) và `c2_p01` (Tuyết Cơ), hảo cảm 100 |
| `game/_test_api.py` | thêm mục **R**: có mặt ngay, không cộng dồn khi mở lại, hai nhánh khác NPC |
| `game/_test_engine.js` | trỏ 4 phép kiểm từ nhóm `c2_c*` (đã bỏ khi tách nhánh) về đoạn của từng nhánh |
| `tools/tao_bao_cao_ban_dong_hanh.py` | sinh `docs/nhap/ban-dong-hanh.html`; mỗi đường chơi **mô phỏng bằng chính engine** nên số liệu không chép tay |

### Số đo kiểm chứng

- Python `game/_test_api.py`: **227 đạt, 0 hỏng**
- JS `game/_test_engine.js`: **185 đạt, 0 hỏng** (trước khi sửa: 171 đạt / 4 hỏng / 1 crash)
- Bản live, engine thật trong trình duyệt: `c2_d01` → **Hồng Trần 100 tri kỷ**;
  `c2_p01` → **Tuyết Cơ 100 tri kỷ** — có mặt trước khi bấm gì
- Trang báo cáo live: 6 đường, 160 bước, 0 tràn ngang ở khổ 390, 0 lỗi JS
- Commit `46fcb63`, đã push `main`, Pages trả 200

### CHƯA LÀM — việc còn treo cho phiên sau

1. **`bien_the` rơi 8/10 đoạn.** Bản tách hai nhánh viết lại phần Thái Nam nên cơ chế
   đổi giọng kể theo hảo cảm chỉ còn ở `c2_d06` và `c2_p02`. Cần gắn lại vào đoạn mới
   của hai nhánh (`c2_d22`, `c2_d23`, `c2_p19`, `c2_p20`… là chỗ tương ứng cảnh cũ).
   Đây là **viết nội dung**, không phải sửa lỗi — phải hỏi người dùng trước khi làm.
2. **Ảnh cảnh trang báo cáo** — người dùng tự bổ sung. 164 ảnh em chụp đã dời ra
   `/tmp/anh-c2/` (chưa từng vào git), không đụng 112 ảnh có sẵn trong `docs/nhap/`.

### Bài học cho phiên sau

- **Đừng chụp ảnh cảnh khi chưa được yêu cầu.** Người dùng tự làm việc đó.
- Bộ test JS trỏ theo id đoạn cụ thể → **tách nhánh là hỏng test**, dù engine không sai.
  Kiểm nhanh: `node game/_test_engine.js | grep -c "✗"`.
- Trang báo cáo phải sinh bằng script (`tools/tao_bao_cao_ban_dong_hanh.py`), không viết
  tay — dữ liệu đổi là chạy lại, số liệu tự khớp.

---

## 2026-11-25 · Gợi ý cơ chế chuyển chương — chỉ báo cáo, KHÔNG sửa mã

Người dùng: "gợi ý cơ chế chuyển chương tôi xem thử." Đã làm **trang báo cáo để chọn**,
**chưa đụng một dòng mã game nào**.

**File:** `docs/nhap/co-che-chuyen-chuong.html` (báo cáo), ảnh
`docs/nhap/chuyen-chuong-toan-trang.jpg`.

### Phát hiện quan trọng nhất — có HAI engine, bản live là bản JS

Trước đây tài liệu chỉ nói về `game/engine.py`. Sai thiếu. Thực tế:

| Bản | Engine | Dữ liệu | Dùng khi nào |
|---|---|---|---|
| `game/play.html` | `engine.py` qua `/api/chon` | `game/chapters/` | chạy `game_server.py` trên máy |
| `docs/game/play.html` | `engine.js`, chạy trong máy | `docs/game/du-lieu/` | **GitHub Pages — bản người dùng chơi** |

→ Mọi thay đổi cơ chế chương phải sửa **cả hai**, và chép `chuong2.json` sang **cả hai**
thư mục dữ liệu. Đây là chi phí thật, không phải chi tiết phụ.

### Điểm thuận lợi: chỗ cắm đã có sẵn

Hai đoạn kết chương 1 đã trỏ tới mã không phải đoạn thật `__ket_thuc__` (đếm được đúng 2 chỗ):
`c1_d17` (tán tu) và `c1_p19` (môn phái), cả hai có lựa chọn "Khép lại Chương 1".
Nút, chữ, dữ liệu đều có — chỉ thiếu phần đổi `state.chuong`.

### Ba phương án đã trình bày

- **A — nút "Sang chương 2" trên màn kết.** Giữ nguyên nhân vật. Em khuyên cách này.
- **B — tự chuyển, không nút.** Mượt nhưng mất màn kết và lùi qua ranh giới chương dễ lỗi.
- **C — khoá chương 2 tới khi có dữ liệu.** Làm cơ chế trước, viết truyện sau.

**Đề xuất chốt: A + một phần C** — nút hiện mờ "Chương 2 — chưa mở" khi chưa nạp được
`chuong2.json`. Làm cơ chế ngay được, mà không dẫn người chơi vào màn trắng.

### Chỗ phải sửa (số dòng đã kiểm lại bằng grep, không đoán)

| File:dòng | Vấn đề |
|---|---|
| `game/engine.py:368` + `docs/game/engine.js:352` | **viết cứng** `"Chương 1 — hết"` và câu "Chương sau: Huyết Sát Thí Luyện" |
| `game/engine.py:194` + `docs/game/engine.js:179-180` | `_doan()` có nhánh dự phòng lặng lẽ lấy `doan[0]` khi mã không có |
| `game/engine.py:570` | `_chuyen_doan()` đặt `ket_thuc = true` khi mã đích không tồn tại → gõ sai một chữ là kết thúc chương giữa đường, im lặng |
| `docs/game/play.html:2500` | chỉ `fetch("du-lieu/chuong1.json")` |
| `game/xuat_than.json` | `doan_dau` đang trỏ `c1_d01`/`c1_p01` → cần bảng đoạn đầu **theo chương**, đừng sửa đè |

### Ba test nên viết trước khi viết truyện chương 2

1. Mọi `den` trong mọi chương trỏ tới đoạn thật, hoặc đúng `__ket_thuc__`.
2. Chuyển chương giữ nguyên nhân vật (cảnh giới, bạc, túi đồ, hảo cảm, cờ sự kiện).
3. Hai file dữ liệu `game/chapters/` và `docs/game/du-lieu/` giống nhau từng byte.

Hiện **chưa có test nào** kiểm `den` có trỏ tới đoạn thật — đã grep, 0 kết quả.

### Đo kiểm trang báo cáo (bắt được 2 lỗi thật của chính trang)

- **Bảng tràn ngang:** `scrollWidth` 511px trên màn 390px. Nguyên nhân: `table-layout` mặc
  định + mã dài trong ô. Sửa `table-layout:fixed` + `overflow-wrap:anywhere` → **390/390**.
- **Khối `<pre>` tràn:** 506px trong ô 322px, phải vuốt ngang mới đọc hết mã. Sửa
  `white-space:pre-wrap` → không còn phần tử nào bị cắt chữ.
- Ba màn 320 / 390 / 768 đều `scrollWidth` = đúng bề rộng, không tràn.

**Bài học:** báo cáo cho người dùng điện thoại cũng phải đo như giao diện game. Bảng và
khối mã là hai chỗ tràn ngang dễ nhất, và mắt thường không thấy vì trang vẫn "hiện ra".

### Đính chính sau khi đọc kỹ: màn kết chương 1 là NGÕ CỤT HẲN

Lần đầu em viết "nút bấm đã có". Sai. `_man_ket_chuong()` trả `lua_chon: []` **và**
`cho_phep_tu_do: false` (`docs/game/engine.js:361-362`, tương ứng `game/engine.py`).
Nghĩa là màn kết **không có một nút nào**, cũng không gõ tự do được. Người chơi chỉ còn
tải lại trang, hoặc bấm "Chơi lại" — mà nút đó **xoá sạch tiến trình**.

Nên "thêm cơ chế chuyển chương" thực chất là **hai** việc: (1) thêm nút vào màn kết đang
rỗng, (2) viết phần đổi `state.chuong`. Đã sửa lại trong trang báo cáo.

### Pages deploy có lần hỏng — kiểm bằng API chứ đừng tin `git push` thành công

Sau khi push `8c16906`, cả trang mới và ảnh đều **404** dù file đã có trên GitHub (kiểm
qua `contents` API: sha `a55e72a`). Nguyên nhân: workflow "Triển khai GitHub Pages"
**failure** ở bước `actions/deploy-pages@v4` với lỗi `Deployment failed, try again later.`
— lỗi tạm thời phía GitHub, **không phải file sai**. Chạy lại (`POST .../runs/{id}/rerun`)
thì `completed success`, sau đó cả hai URL trả 200.

**Cách kiểm đúng khi push xong mà live vẫn 404:**
1. `curl` file qua `contents` API — nếu có sha nghĩa là file đã lên, lỗi ở khâu deploy.
2. `curl "https://api.github.com/repos/.../actions/runs?per_page=3"` xem `conclusion`.
3. Nếu `failure` → đọc log job, gặp `try again later` thì rerun, đừng sửa file.

---

## 2026-11-25 · CHỐT CHƯƠNG 1 — bàn giao sang chương 2

Người dùng: "chương 1 đã xong, ghi nhớ những gì đã làm để sang chương 2." Đây là mục
bàn giao. Đọc mục này là đủ để bắt đầu chương 2 mà không cần dựng lại từ chat cũ.

### Chương 1 đã có gì (số đo thật, đếm từ file)

| Hạng mục | Số lượng | Ghi chú |
|---|---|---|
| File truyện | `game/chapters/chuong1.json` | Chỉ có **1 file chương** trong `game/chapters/` |
| Tên chương | Đại chiến Dã Lang Bang | |
| Tổng số đoạn | **66** | Mở 19 · Thân 38 · Kết 9 |
| Nhánh **tán tu** | **24 đoạn**, `c1_d01` → `c1_d17` | Kết riêng `c1_d17` |
| Nhánh **môn phái** | **42 đoạn**, `c1_p01` → `c1_p19` | Kết riêng `c1_p19` |
| Tổng lựa chọn | **95** | Không đoạn nào thiếu lựa chọn (0 đoạn rỗng) |
| Ảnh minh họa | **66 ảnh, mỗi đoạn một ảnh riêng** | Không ảnh nào dùng lại; **0 ảnh thiếu file** |
| Prompt tiếng | **66/66** cảnh có | `game/prompt_am.py` |
| File tiếng thật | **64/66** | Thiếu `kiem_hap_nhan.mp3`, `ngoc_cot.mp3` (2 ảnh vật phẩm) |
| Đoạn có `video` | **0** | Chương 1 không dùng video nào |

Hai nhánh **không hội tụ**: mỗi nhánh có đoạn kết riêng. Ràng buộc cũ "mọi nhánh về
`c1_d18`" đã bỏ, `c1_d18` đã xoá. Đừng dựng lại chỗ hội tụ.

### Mẫu dữ liệu một đoạn (chép đúng khuôn này khi viết chương 2)

```json
{
  "id": "c1_d01",
  "hoi": "Mở",                      // Mở | Thân | Kết
  "boi_canh": "Chợ sớm Thất Huyền trấn",
  "hinh_anh": {"tags": ["chợ", "ăn mày", "sáng"], "anh": "bc_cho_01.jpg"},
  "ke": "Ta mở mắt giữa một góc chợ…",
  "lua_chon": [{"chu": "Lê bước tới ngõ sau chợ", "den": "c1_d02"}]
}
```

Trường tuỳ chọn đã dùng thật trong chương 1 — chỉ **2 lựa chọn** có điều kiện:

```json
{"chu": "Vận Thất Huyền quyền đỡ đòn rồi phản kích", "den": "c1_p14d",
 "dieu_kien": {"co_su_kien": ["hoc_that_huyen_quyen"]},
 "ly_do_khoa": "Chưa học Thất Huyền quyền"}
```

Tức cơ chế điều kiện **có sẵn và đã chạy**, nhưng chương 1 dùng rất tiết kiệm. Chương 2
có thể dùng nhiều hơn cho nhánh Huyết Sát Thí Luyện (ví dụ bắt buộc đã có ngọc cốt /
đã học Thất Huyền quyền mới mở lựa chọn sống sót).

### Quy ước ID — chương 2 phải theo

- Chương 1: nhánh tán tu `c1_dNN`, nhánh môn phái `c1_pNN`.
- Chương 2 đặt **`c2_dNN`** (tán tu) và **`c2_pNN`** (môn phái). Đừng dùng lại tiền tố `c1_`.
- `id` không được trùng trong cùng file — chương 1 có 66 id, 0 trùng.
- Đoạn kết đánh dấu `"ket_thuc": true` (chương 1: `c1_d17`, `c1_p19`).

### Cơ chế chuyển chương — CHƯA CÓ, phải làm

Đây là **việc đầu tiên của chương 2**, chưa ai làm:

- `engine.load_chuong(so)` đọc `game/chapters/chuong{so}.json`.
- `engine._chuyen_doan()`: khi `den` không có trong chương hiện tại → đặt
  `state["ket_thuc"] = True`. Tức chương 1 kết thúc bằng cách **đi tới một đoạn không
  tồn tại**, không phải bằng cách tăng số chương.
- **Không có** hàm nào tăng `state["chuong"]`, không có API "sang chương 2", không có
  nút trên giao diện. Grep `sang chuong` / `next_chapter` / `tiep_chuong` → 0 kết quả.
- `_man_ket_chuong()` đang **viết cứng** chữ "Chương 1 — hết" và câu
  "*Chương sau: Huyết Sát Thí Luyện.*" → khi làm chương 2 phải sửa thành theo
  `state["chuong"]`, nếu không chương 2 vẫn hiện "Chương 1 — hết".
- `khởi tạo state` đặt cứng `"chuong": 1`; `doan_dau_cua(nhom)` lấy `doan_dau` từ
  `game/xuat_than.json` — trường này đang trỏ đoạn `c1_*`, nên chương 2 cần bảng
  đoạn đầu **riêng theo chương**, đừng sửa đè lên `doan_dau` của chương 1.

### Ràng buộc canon chương 2 — Huyết Sát Thí Luyện

Đã chốt trong `SPEC.md`: chương 2 = **Huyết Sát Thí Luyện**, Hàn Lập ở trong môn phái,
người chơi chen vào thí luyện tranh cơ duyên.

**Vẫn ở tầng phàm nhân/giang hồ** (SPEC ghi rõ chương 1–3 là tầng giang hồ). Canon bắt buộc:

- Tiền tệ là **bạc/vàng**, **KHÔNG "linh thạch"**.
- Thất Huyền Môn vẫn là **môn phái võ lâm phàm nhân**, đừng gọi đệ tử là "tu sĩ".
- Tu luyện vẫn **bí mật**: người chơi giấu ngọc cốt, Hàn Lập giấu Trường Xuân Công.
- "Xuyên không" **chỉ trong suy nghĩ nội tâm**, không nói ra với người bản địa.
- Giọng Hệ thống đúng định dạng `👁️‍🗨️ 【Hệ thống】“…”`.
- Văn phong: tránh từ đời thường ("đồ bỏ" → "phàm vật"); **ngoại lệ nhánh tán tu** giữ
  giọng dân dã vì thân phận ăn mày là dụng ý.

### Bài học chương 1 phải mang sang (đã trả giá thật)

1. **Ảnh phải vẽ bằng prompt thủy mặc đã sửa** (commit `14a108a`). Prompt cũ có bốn cụm
   `wet ink bleeding edges` / `dry brush strokes` / `visible paper fiber texture` /
   `rough handmade` → mực loang lỗ, mặt như tranh trừu tượng.

   **Đã đo lại toàn bộ 66 ảnh chương 1 (2026-11-17, `tools/do_net_anh.py`):**

   | Số đo | Kết quả |
   |---|---|
   | Đo được | 66/66 |
   | Trung vị `LOANG` | **0.279** |
   | Thấp nhất / cao nhất | 0.087 / **0.477** |
   | Loang, trên ngưỡng 0.15 | **60 ảnh** |
   | Đạt (≤ 0.15) | **6 ảnh** |

   Ảnh tệ nhất: `nv_han_lap` 0.477 · `bc_vuon_thuoc_im` 0.430 · `nv_han_lap_cuoi_tru` 0.428.
   Tốt nhất: `bc_khe_nui_chon` 0.087 · `nv_tuyet_co_dieu_kien` 0.089.

   Tức **gần như cả chương 1 phải vẽ lại** mới sạch. Chương 2 đừng dùng lại ảnh chương 1
   trừ khi đo từng ảnh và thấy ≤ 0.15.
2. **Mỗi đoạn một ảnh riêng** là chuẩn chương 1 (66 đoạn / 66 ảnh). Chương 2 nên theo,
   nhưng **vẽ một ảnh thử rồi đo** trước khi vẽ cả loạt — đừng vẽ 40 ảnh rồi mới phát
   hiện prompt sai.
3. **Tiếng theo cảnh** dùng tên file đã bỏ tiền tố: `bc_cho_01.jpg` → `cho_01.mp3`.
   Quên bỏ tiền tố là cảnh im hoàn toàn (lỗi đã từng xảy ra).
4. **Trạng thái "đã có tiếng" phải sinh từ dữ liệu**, không viết cứng.
5. **Sửa mã sinh trang thì sửa ở NGUỒN** (`tools/build_*.py`), rồi sinh lại — đừng sửa
   thẳng file HTML đã sinh.
6. **Kiểm hành vi, không chỉ kiểm "có tín hiệu"**: "có tiếng" khác "tiếng đổi đúng";
   "có ảnh" khác "ảnh đúng cảnh".

### Việc còn nợ của chương 1 (nên trả trước khi làm chương 2)

- [x] ~~`AGENTS.md` mục "NÉT VẼ" đã SAI~~ — đã viết lại theo thủy mặc (2026-11-17).
- [ ] **60/66 ảnh chương 1 vẽ bằng prompt cũ** (trung vị loang 0.279) — chưa vẽ lại.
- [ ] **Thiếu tiếng 2 ảnh**: `vt_kiem_hap_nhan.jpg`, `vt_ngoc_cot.jpg`.
- [ ] **Chưa có cơ chế chuyển chương 1 → 2** (xem mục trên).

### File đã đụng trong việc này

`tai-lieu/NHAT-KY.md` (mục này), `AGENTS.md` (sửa mục NÉT VẼ). Không đụng mã game,
không đụng ảnh, không đụng `chuong1.json`.

---

## 2026-11-21 (tiếp) · Hướng 3 — tiếng theo cảnh

Người dùng chọn hướng 3 thay vì nhạc nền. Lý do đúng: nhạc nền vướng **nguồn nhạc** (đang đăng
công khai trên Pages), còn tiếng cảnh sinh bằng sóng âm trong máy nên không có file để truy
nguyên.

**68 cảnh chia chín nhóm** theo nghĩa (đọc tên ảnh, không chia máy móc): chợ (3), trận (3),
núi (3), sân tập (6), vườn thuốc (5), miếu (2), đêm (3), làng (11), tĩnh (còn lại). Ảnh nhân
vật/vật (26) không phải nơi chốn → không cắt nền, chỉ thêm một nốt trầm ngắn.

**Kỹ thuật:** nhiễu nâu lặp vòng (buffer 2 giây, `loop = true`) lọc bandpass, mỗi nhóm một tâm
tần và Q riêng; chỗ nối đầu-cuối trộn 0.2 giây để không "cạch" khi lặp. Thêm lớp "thưa": chuông
chùa, dế, gió qua khe, lá động, tiếng xa — hẹn giờ ngẫu nhiên.

**Ba lỗi tự tìm ra khi đo:**

1. `nhomCanh` không khớp vì `src` là đường dẫn đầy đủ (`../assets/scene/bc_cho_01.jpg`) chứ
   không phải tên file trần → cảnh im hoàn toàn. Đo được `nhom=""`, đỉnh 0. Sửa: lấy
   `split("/").pop()` trước khi so tiền tố.
2. Cắt tiếng nền khi hiện ảnh nhân vật → tiếng tụt về 0 đúng lúc đang đọc. Đang đứng giữa chợ
   mà nhìn cận mặt nhân vật thì tiếng chợ vẫn phải còn. Sửa: giữ nền, chỉ thêm điểm nhấn.
3. Đặt nút lên thanh trên làm thanh cao thêm **52px** ở màn 320px, khung truyện còn 238px. Game
   đọc chữ nên đây là hồi quy thật. Chuyển nút vào bảng Hệ Thống (tab Nhân vật).

**Số đo (analyser song song, WebKit iPhone 13):** nền chín nhóm 0.023–0.043; tiếng bấm 0.333;
bấm 8 lần chồng lên nền 0.349 (không vượt 1.0); tắt phông cảnh → 0; tắt tiếng chính → phông
cảnh im theo; bốn tiếng cũ không đổi.

**Mặc định TẮT.** Người chơi phải tự bật trong bảng Hệ Thống. Lý do: tiếng nền là lựa chọn,
bật sẵn thì ai không thích phải đi tìm nút tắt.

**Giới hạn đã nói rõ với người dùng:** tôi đo được mức tín hiệu nhưng **không nghe được**, nên
không biết nghe có hay không — cái đó phải do người dùng quyết.

**File:** `docs/nhap/tieng-theo-canh.html` (báo cáo), ảnh `canh-1-tat.jpg`, `canh-2-bat.jpg`,
`canh-3-trong-game.jpg`. Test: 124 đạt; API 161 đạt/0 hỏng.

**Ba chỗ tôi nói sai, kiểm lại mới thấy:**

1. **Bản `game/play.html` thiếu dòng gọi `doiCanhTieng(ten)` trong `hienThiAnh`.** Lần đầu tôi
   thử bản đó, thấy tiếng nền chạy nên kết luận đã đúng — nhưng tiếng đang chạy là tiếng của
   cảnh **đầu**, không đổi khi sang cảnh mới. Đo lại bằng cách đếm số nhóm khác nhau qua sáu
   cảnh mới thấy: chỉ 1 nhóm. Đã thêm dòng gọi; giờ cả hai bản đều đổi đúng (4 nhóm qua 6 cảnh).
   **Bài học: "có tiếng" không bằng "tiếng đổi đúng".** Phải kiểm hành vi theo thời gian, không
   chỉ kiểm có tín hiệu.
2. **Test "ảnh lưu ra nhẹ hơn ảnh gốc" hỏng, tôi đổ cho Pillow 13 nén tốt hơn — sai.** Đo trực
   tiếp mới thấy file lưu ra **đúng bằng kích thước PNG gốc**, tức khâu nén thất bại và rơi vào
   nhánh dự phòng, ghi thẳng PNG vào file `.jpg`. Nguyên nhân thật: **tiến trình `game_server.py`
   đang chạy được khởi động từ trước khi cài Pillow**, nên `import PIL` trong tiến trình đó thất
   bại và mọi ảnh lưu ra đều là PNG đội lốt `.jpg`. Khởi động lại server: nén đúng 3.2MB → 665KB,
   đầu file `ffd8ff`. Test xanh 161/161.

   **Bài học: `catch Exception` nuốt lỗi biến lỗi nặng thành lỗi im lặng.** Nhánh dự phòng ghi
   nguyên bản là đúng ý đồ, nhưng không để lại dấu vết nào nên không ai biết nén đã hỏng. Và khi
   chẩn đoán, **phải khởi động lại tiến trình sau khi cài thư viện** — tiến trình cũ giữ
   `sys.modules` cũ.

3. **Tiếng phông cảnh đặt quá nhỏ VÀ sai dải tần — người dùng không nghe được gì.** Tôi đo
   đỉnh tín hiệu 0.023–0.043 và báo "có nền", nhưng đo RMS sau khi lọc như loa điện thoại
   (highpass 700 Hz) ra −39…−50 dBFS: gần như im lặng. Nguyên nhân kép: (a) mức đặt để "có
   số trong máy", không phải để nghe trên loa; (b) nhiễu nâu dồn ~70% năng lượng dưới 300 Hz,
   mà loa điện thoại cắt dưới ~700 Hz — phần lớn tiếng **không ra khỏi loa**. Sửa: nhiễu hồng
   (1/f), tâm dải 800–1500 Hz, highpass 400 Hz, nâng mức ~8 lần. Giờ −31…−37 dBFS, 42–81%
   năng lượng ở 700–2000 Hz. Thêm thanh trượt âm lượng 0–150% vì tôi không nghe được trên
   máy người dùng — phần đó để họ quyết.

   **Bài học: đo đỉnh tín hiệu không nói được gì về việc tai người có nghe thấy hay không.**
   Phải đo RMS và phải đo qua bộ lọc của loa đích.

4. **Bật phông cảnh lên thì cả tiếng bấm lẫn tiếng nền đều câm.** Người dùng báo đúng
   triệu chứng này. Tìm ra **ba** lỗi, cùng một dạng: *thoát sớm rồi không ai gọi lại*.
   - `doiCanhTieng` gọi `resume()` (bất đồng bộ) rồi `return` ngay vì `state !== "running"`.
     `resume()` xong thì không ai dựng lại lớp nền.
   - `thucDayTieng` chỉ dựng lại nền **bên trong** nhánh `state !== "running"`. Nền chết
     trong lúc context vẫn `"running"` thì không có gì chữa — mọi cú chạm sau đều vô ích.
   - `if (nhom === canhLoai) return;` chặn trước khi biết chắc đã phát được, vì `canhLoai`
     được gán **trước** khi kiểm tra context.

   **Bài học quan trọng nhất về cách kiểm:** WebKit headless **không tái hiện** được lỗi
   này — mọi thứ vẫn kêu. Tôi phải chủ động tạo đúng điều kiện (`ctxTieng.suspend()`, hoặc
   `nguon.stop()` để làm chết lớp nền) rồi mới thấy. Và phải chạy **cùng phép thử trên bản
   cũ** để chứng minh phép thử thật sự bắt được lỗi: 0 → 0.107 và 0 → 0.10. Nếu bản cũ
   không hỏng thì phép thử của tôi vô dụng, không phải code đã đúng.

5. **"Tiếng chợ" mà tôi làm ra là tiếng rè dò đài.** Người dùng phản hồi đúng: "nghe giống
   tiếng rè rè dò đài", và hỏi sao không có tiếng người qua lại, tiếng rao bán hàng. Lỗi gốc:
   tôi lấy **nhiễu lọc qua bandpass** rồi đổi tần số theo cảnh, và gọi đó là gió/chợ/chuông.

   **Nhiễu lọc không bao giờ thành tiếng người.** Nhiễu là tín hiệu không cấu trúc; tai nhận
   ra nơi chốn qua **sự kiện rời rạc có cấu trúc**: nhịp âm tiết, đường cao độ của giọng, bước
   chân, kim loại chạm. Đổi tần số lọc chỉ đổi màu "xì xì", không đổi nghĩa.

   Đã làm lại bằng **tổng hợp formant**: sóng răng cưa (dây thanh) qua 3 bandpass ở tần số
   formant nguyên âm, cộng LFO rung giọng, cộng đường bao từng âm tiết. Rao hàng khác nói
   chuyện ở **đường cao độ: lên nửa đầu, xuống nửa sau**. Nhiễu chỉ còn làm nền ở nơi tiếng
   thật cũng là nhiễu, và phải có LFO làm "thở".

   Đo lại bằng hai chỉ số đúng: **số sự kiện/8 giây** (đếm khung RMS vọt lên rồi xuống) và
   **độ nhấp nhô** (độ lệch chuẩn / trung bình). Nhiễu đều → nhấp nhô thấp = rè.

   **Lỗi phụ tìm ra khi đo:** một âm tiết giọng người có 69% năng lượng **dưới 700 Hz** —
   dải loa điện thoại không phát được — nên dù formant đúng, tai vẫn chỉ nghe phần đuôi.
   Sửa: highpass 620 Hz + cho F2/F3 to hơn F1 → 30% lên 56% năng lượng trong dải phát được.
   Chuông chùa tương tự: gốc 196 Hz → 520 Hz, hài 2–3 to hơn hài 1 → 67% xuống 3%.

   **Bài học: đổi tham số của một chất liệu sai không bao giờ ra chất liệu đúng.** Và khi
   người dùng nói "nghe giống X", phải kiểm **cấu trúc thời gian** của tín hiệu, không chỉ
   mức và phổ.

6. **Đừng tin `confirm()` khi test bằng Playwright.** Playwright tự huỷ hộp thoại, nên nút "Chơi
   lại" chưa hề chạy; mức 0.126 tôi đo được là tiếng `mo` của chính cú bấm, không phải lỗi game.
   Phải đăng ký `page.on("dialog", d => d.accept())`.

---

## 2026-11-21 (tiếp) · Phòng đo tiếng — trang đo trên iPhone thật

Người dùng xác nhận hướng 1 (tiếng bấm) đã chạy đúng trên iPhone thật. Hướng 2 (tiếng lật
trang khi truyện sang trang) đã có sẵn từ trước — `hienThi()` gọi `keTieng("lat")`.

Chỗ còn mù: máy giả lập Linux **không mô phỏng** trạng thái `interrupted` của iOS. Nên làm
`docs/phong-do/tieng.html` để người dùng tự đo trên máy thật.

**Trang đo được:** trạng thái `AudioContext` theo thời gian (bắt `statechange`, `visibilitychange`,
`pageshow`, `pagehide`, `freeze`, `resume`); mức đỉnh tín hiệu thật qua analyser móc **song song**
vào loa chung (không cắt đường tiếng); số lần chạm có tiếng; nút thử `suspend` và `close`; xuất
báo cáo dạng văn bản để copy gửi lại.

**Bài đo bắt được lỗi trong chính thiết kế:** lúc vừa mở trang, WebKit báo `interrupted` —
nhưng đó chỉ là "chưa có cú chạm nào", **không** phải bị ngắt phiên âm thanh. Bản đầu của trang
ghi "CÓ XẢY RA interrupted" trong báo cáo, tức là báo động sai và làm người đọc đi sai hướng.
Đã sửa: thêm cờ `daTungChay`, phân biệt `interrupted` **trước** khi mở khóa với `interrupted`
**thật giữa chừng**; báo cáo chỉ báo động khi là loại thứ hai.

**Số đo trên máy giả lập (WebKit, iPhone 13):** bốn tiếng đều kêu (bam 0.322, lat 0.178,
lui 0.280, mo 0.254); 10/10 lần chạm có tiếng; sau `suspend` tự hồi phục (0.171); sau `close`
tự dựng lại (0.148); cú chạm đầu sau khi tải lại trang vẫn kêu (0.235).

**File mới:** `docs/phong-do/tieng.html` (trang đo), `docs/nhap/phong-do-tieng.html` (hướng dẫn
kèm 3 ảnh chụp), ảnh `docs/nhap/pd-1-mo-trang.jpg`, `pd-3-muoi-lan.jpg`, `pd-4-bao-cao.jpg`.
Test: **161 đạt**, **124 đạt**.

---

## 2026-11-21 (tiếp) · Sửa "bấm lần đầu kêu, lần sau không"

**Người dùng báo:** "khó hiểu lần đầu bấm kêu lần sau không kêu nữa?"

Đo được **ba lỗi thật** trong phần tiếng, cộng một lỗi chặn bấm:

**1. Tải lại trang khi đang chơi dở → cả phiên im.** Đường vào này đi qua
`docPhien()` → `vaoThangNhanh()`, **không** đi qua nút "Vào game" nên chưa có cú chạm nào
mở khóa tiếng. Đo: sau khi tải lại, `ctxTieng.state = "suspended"`, bấm → tín hiệu **0**.
Đây chính là hiện tượng người dùng gặp: lần đầu vào qua nút thì kêu, lần sau tải lại thì không.

**2. `keTieng` bỏ tiếng khi context đang ngủ.** Trước đó tôi cho `keTieng` `return` luôn khi
`state !== "running"`, nên cú chạm đầu tiên sau khi mở lại trang **mất tiếng** dù `resume()`
vẫn chạy. Đo được: lần bấm 1 có `bam` bị bỏ (`state=suspended`), tới tiếng `lat` 320ms sau mới
kêu. Sửa: `resume().then(() => keTieng(loai))` — đánh thức rồi phát, không bỏ.

**3. Chỉ `resume()` khi `"suspended"`.** iOS còn hai trạng thái nữa: `"interrupted"` (cuộc gọi
tới, video/ứng dụng khác chiếm phiên âm thanh) và `"closed"` (bị thu hồi khi chạy nền lâu).
Đo: đóng hẳn context rồi bấm → trước khi sửa **im vĩnh viễn**; sau khi sửa **tự dựng lại và kêu
0.337**. Nay `moKhoaTieng`/`keTieng` dựng lại context nếu `"closed"` và `resume()` cho mọi
trạng thái khác `"running"`.

**4. Cờ `dangCho` có thể kẹt `true`.** `chon`, `tuDo`, `lui` đặt `dangCho = true` rồi nhả ở
cuối hàm; nếu `hienThi` ném lỗi thì cờ kẹt và **mọi lần bấm sau bị chặn ngay từ đầu** — không
kêu, không chuyển trang. Đã bọc `try/finally` cả ba hàm.

**Thêm:** `thucDayTieng()` gắn vào `touchstart`/`click`/`visibilitychange` để đánh thức tiếng
ở mọi cú chạm; gọi lại 60ms sau khi phim intro nhả phiên âm thanh; và ở đường khôi phục phiên
thì đánh thức ngay ở cú chạm đầu.

**Kiểm chứng (đo tín hiệu thật qua analyser móc song song vào loa chung):**

| Trường hợp | Trước | Sau |
| --- | --- | --- |
| 12 lần bấm liên tiếp | — | **12/12 kêu**, đỉnh 0.337 |
| Đóng hẳn AudioContext rồi bấm | im vĩnh viễn | **tự dựng lại, kêu 0.337** |
| Tải lại trang khi đang chơi dở | **0 (im)** | **0.227 kêu** |
| Tắt tiếng | — | **0, im đúng** |
| Bật lại | — | **0.337 kêu lại** |

Test `_test_api.py` **161 đạt**, `_test_engine.js` **124 đạt**, hai bản khớp khối âm thanh
từng ký tự, không lỗi JS.

**File đã sửa:** `docs/game/play.html`, `game/play.html`.

**Biết trước:** máy giả lập Linux không mô phỏng `"interrupted"` của iOS. Đã xử lý theo tài
liệu WebKit và đo được phần `"closed"`/`"suspended"`; phần `"interrupted"` chưa đo trực tiếp
được, nên nếu trên máy thật vẫn còn im thì cần biết lúc đó làm gì (nghe nhạc, có cuộc gọi...).

---

## 2026-11-21 (tiếp) · Bỏ nút loa trên phim + sửa gốc lỗi nút "Bắt đầu"

**Người dùng báo:** "trong video intro cái icon cái loa che mất chữ trong video nên bạn chỉ
bỏ cái icon trong video intro là được còn những chổ khác cứ giữ" và "lỗi này là lỗi cũ bị lại
ở trong giao diện xuất thân khi tôi chọn xuất thân xong bấm nút bắt đầu thì nó không bấm được".

**1. Bỏ nút loa trên phim mở đầu.** Xoá hẳn markup `#phimTieng`, CSS `.phim-intro .tieng-noi`,
và hai chỗ đăng ký trong `capNhatNutTieng()` / `ganNutTieng()`. Hai nút còn lại giữ nguyên
(thanh trên, trong thẻ tạo nhân vật). Đo lại: `#phimIntro` chỉ còn **một** nút là `phimThoi`.

**2. Nút "Bắt đầu" — tìm ra nguyên nhân GỐC, lần sửa trước chưa đúng gốc.**

Nguyên nhân thật: khung `.setup` dùng `position:fixed; inset:0`. Trên iPhone, khung `fixed`
được tính theo **chiều cao màn hình đầy đủ** (kể cả phần thanh công cụ Safari che), không
phải phần đang nhìn thấy. Thẻ `.card` lại dùng `max-height:92vh` — cũng tính theo màn đầy đủ.
Nên thẻ cao hơn vùng nhìn thấy và nút ở đáy bị đẩy ra ngoài.

Số đo tái hiện (ép khung cao 776 như iPhone 13 thật, vùng nhìn thấy 664):
thẻ cao **776**, nút ở `top=651..701`, bị cắt **37 điểm** dưới đáy; đo 13 điểm dọc nút chỉ
**2/13** bấm được. Trên iPhone SE (nhìn thấy 500): nút ra **hoàn toàn ngoài màn**, **0/13** điểm.

**Vì sao lần trước không bắt được:** máy giả lập trên Linux không có thanh công cụ Safari,
nên `vh` = `svh` = chiều cao viewport, lỗi không xuất hiện. Lần này phải **ép** khung cao hơn
vùng nhìn thấy mới tái hiện được.

**Cách sửa:**
- `.setup`: `height:100vh; height:100svh` (bỏ `inset:0`, dùng `left/right/top:0` + height).
- `.setup .card`: `max-height:calc(100vh - 40px); max-height:calc(100svh - 40px)`.
- `svh` = chiều cao vùng nhìn thấy **khi thanh công cụ đang hiện** (trường hợp nhỏ nhất) nên
  luôn vừa, và không giật khi thanh công cụ ẩn/hiện. Máy cũ không hiểu `svh` thì lùi về `vh`.

**Kiểm chứng (bấm thật rồi kiểm có vào game, cả 6 trường hợp đều ĐẠT):**

| Trường hợp | Nút trong màn | Điểm bấm được | Vào game |
| --- | --- | --- | --- |
| iPhone 13 (664) | có | 13/13 | được |
| iPhone SE (500) | có | 13/13 | được |
| iPhone 13 xoay ngang (430) | có | 13/13 | được |
| Màn ngang 390 | có | 13/13 | được |
| iPhone 15 Pro Max (700) | có | 13/13 | được |
| Màn rất thấp (600) | có | 13/13 | được |

Không hỏng gì khác: bốn tiếng vẫn kêu **0.149 / 0.076 / 0.122 / 0.113**; tắt tiếng vẫn nhớ;
chơi 2 lượt không lỗi JS; test `_test_api.py` **161 đạt** và `_test_engine.js` **124 đạt**;
hai bản khớp nhau (`phimTieng` = 0 ở cả hai, `100svh` và `setupTieng`/`nutTieng` khớp).

**File đã sửa:** `game/play.html`, `docs/game/play.html`, `docs/nhap/sua-loi.html`,
`docs/nhap/sua-1-phim.jpg`, `docs/nhap/sua-2-nut-bat-dau.jpg`, `docs/nhap/index.html`.

---

## 2026-11-21 (tiếp) · Tầng 1 âm thanh: bốn tiếng, có nút tắt

**Người dùng yêu cầu:** "làm tầng 1 theo đề xuất của bạn" — tức tầng đơn giản nhất trong
ba tầng đã đề xuất: chỉ thêm tiếng cho thao tác, chưa làm nhạc nền.

**Đã làm:** game từ chỗ **im ru hoàn toàn** giờ có bốn tiếng ngắn, dựng **ngay trong máy**
bằng Web Audio, **không thêm file âm thanh nào** (repo vốn không có file âm thanh nào; thêm
file là nặng thêm và vướng bản quyền).

| Tiếng | Kêu khi |
| --- | --- |
| `bam` | Bấm một dòng hành động |
| `lat` | Truyện sang trang mới |
| `lui` | Lùi hành động |
| `mo` | Mở Hệ Thống, Bắt đầu, Chơi lại, đổi tab |

**Nút tắt tiếng ở ba chỗ** (vì ba chỗ đó người chơi ở lâu): trên thanh trên, nổi trên phim
mở đầu, và trong thẻ tạo nhân vật. Trạng thái nhớ trong `localStorage` khoá `hdttl_tieng`.
Phim mở đầu cũng theo trạng thái này (`v.muted = !tiengBat`).

**Đã đổi file:** `game/play.html`, `docs/game/play.html` (thêm khối `napTieng` /
`keTieng` / `batTatTieng` / `moKhoaTieng` ngay sau `const $ =`), `docs/nhap/am-thanh.html`,
`docs/nhap/tieng-1..4.jpg`, `docs/nhap/index.html`.

**Bốn lỗi tìm ra khi đo, đã sửa (đều là lỗi thật):**

1. **Tín hiệu bị nhân đôi.** Dao động nối vào cả bộ lọc lẫn bộ điều âm lượng, nên đi hai
   đường: đỉnh đo được **1.45** (mức tối đa là 1.0) và một đường không có bao âm lượng →
   nghe "bụp". Đã nối lại một đường duy nhất.
2. **Tiếng lật giấy to gấp bảy lần.** Phần nhiễu nối tắt vào bộ lọc, **vòng qua** bộ điều âm
   lượng: đỉnh **0.544** trong khi đặt `vol: 0.075`. Đã cho nhiễu đi qua bộ điều âm lượng →
   còn **0.078**.
3. **Bấm nhanh thì rè.** 10 lần sát nhau → đỉnh **1.485**, 52 mẫu vượt 1.0. Đã thêm
   `DynamicsCompressor` trước loa: 20 lần sát nhau vẫn chỉ **0.732**, 0 mẫu vượt.
4. **Nút loa bị che ở hai màn.** Ở phim mở đầu và màn tạo nhân vật, thanh trên bị lớp phủ
   che nên **không nút nào bấm được** — đo `elementFromPoint` cho cả `openSys`, `nutKeAI`,
   `openReset` đều trả về phần tử khác. **Lỗi này có sẵn từ trước, không phải do lần này.**
   Đã đặt nút loa nổi trên hai màn đó.

**Kiểm chứng (số đo thật):**

- Render lại từng tiếng bằng `OfflineAudioContext` để có số chính xác (đo qua
  `requestAnimationFrame` chỉ được 5–6 mẫu, không đủ tin): đỉnh lần lượt
  **0.149 / 0.078 / 0.122 / 0.111**, mẫu đầu và mẫu cuối đều **0**, **0** chỗ nhảy đột ngột
  (không "bụp").
- Bấm nhiều lần sát nhau: 1 lần **0.073**, 5 lần **0.326**, 10 lần **0.588**, 20 lần
  **0.732** — không lần nào vượt 0.99.
- Có tiếng thật khi bấm hành động: đo tín hiệu ra **1.1** trước khi sửa, sau khi sửa nằm
  trong ngưỡng; tắt tiếng rồi bấm lại → **0 mẫu tín hiệu** (im hẳn).
- `AudioContext` sau cú chạm đầu: `state = "running"`. Sau 4 lượt chơi + mở Hệ Thống +
  đổi tab + lùi: vẫn `running`, **không lỗi JS** nào.
- Bố cục thanh trên: iPhone SE (320) / iPhone 13 (390) / iPad Pro 11 (834) — nút loa
  **44×44**, **không** nút nào chồng nút, **không** tràn ngang.
- Nhớ lựa chọn: tắt → tải lại → vẫn tắt; bật → tải lại → vẫn bật.
- Đo chồng chữ bằng `Range.getClientRects()` (hộp chữ thật, không phải hộp phần tử):
  iPhone SE ban đầu nút đè chữ "Lộ" cuối tiêu đề → đã đệm phải tiêu đề `46px`, đo lại
  **0 chỗ chồng** ở cả 3 máy.
- Test cũ: `game/_test_api.py` **161 đạt, 0 hỏng**; `game/_test_engine.js` **124 đạt, 0 hỏng**.
- Hai bản khớp nhau: khối module âm thanh **giống hệt từng ký tự**, số điểm gọi
  `keTieng` khớp (bam 4, lat 1, lui 1, mo 3), ba nút tiếng có đủ ở cả hai bản.

**Biết trước, chưa xử lý được:**

- WebKit giả lập trên Linux **không** mô phỏng luật chặn tự phát tiếng của iPhone. Nên
  không kết luận được gì về tự phát từ bài test này; đã thiết kế theo hướng chắc chắn:
  **chỉ mở khóa ở cú chạm đầu tiên**, không dựa vào tự phát.
- Nút loa dùng emoji 🔊/🔇. Trên iOS hiện đúng, nhưng nếu sau này muốn đồng bộ với nét
  vẽ của game thì nên thay bằng hình vector.

---

## 2026-11-21 (tiếp) · Dòng hành động sáng đỏ khi bấm

**Người dùng yêu cầu:** "khi bấm vô lựa chọn hành động nào thì dòng chữ hành động đó
sáng đỏ lên để người chơi biết là bấm vào đó".

**Làm:** thêm class `.choice.dang-chon` (đỏ `--seal-dam` + quầng sáng đỏ), hàm
`danhDauChon()` / `boDanhDauChon()`, gắn vào `onclick` của từng dòng. Chỉ dòng vừa bấm
đổi màu; số 壹 貳 ở đầu dòng cũng đổi theo.

**Vấp lần 1 — đổi màu mà không thấy gì:** game trả lời dưới 0.1 giây nên danh sách
hành động được dựng lại trước khi mắt kịp thấy đỏ. Đo được **0 dòng đỏ**. Sửa: giữ đỏ
tối thiểu `SANG_DO_MS = 320` rồi mới gọi `hienThi`. Đo lại: **1 dòng đỏ**, đúng dòng
bấm, sau đó tự tắt. Tổng thời gian bấm → truyện mới: **328 ms** (thêm 320 ms, vẫn
dưới 0.4 giây nên không thấy chậm).

**Vấp lần 2 — màu đỏ không đọc được:** đỏ son gốc `#a8352a` chỉ đạt **2.28:1** trên
nền thật. Lần đầu tôi chọn `#8a2a1e` tính trên giấy ra 5.05:1, nhưng **đo trên ảnh
chụp thật** chỉ còn **3.01:1** — vì nền thật sau chữ tối hơn: **(165,151,124)**, không
phải (213,196,167) như tôi lấy ở mép ảnh. Đổi sang `#5e150f`: đo trên ảnh thật
**4.62:1**, đạt ngưỡng 4.5:1.
- Vẫn ra đỏ chứ không thành nâu đen: điểm ảnh ngả đỏ trong vùng chữ **5.9% → 47.7%**.
- Chữ vẫn sắc nét: p90 **7 → 6**.

**Chống kẹt màu:** lỗi mạng → `boDanhDauChon()` ngay trong nhánh `kq.loi` (đã giả lập
lỗi, đo được 0 dòng đỏ, có hiện thông báo lỗi). Đang tải mà bấm tiếp → `if (dangCho) return`
trước khi đánh dấu.

**Kiểm chứng:** bấm dòng thứ 2 trong 2 dòng → chỉ dòng thứ 2 đỏ, dòng đầu vẫn mực đen.
Test engine **124 đạt / 0 hỏng**, API **161 / 0**. Hai bản `game/play.html` và
`docs/game/play.html` khớp nhau, cú pháp JS qua `node --check`.

**Báo cáo:** `docs/nhap/do-hanh-dong.html` (ảnh `do-1.jpg`).

## 2026-11-21 (tiếp) · Sửa nút "Bắt đầu" bị đẩy ra ngoài màn hình

**Người dùng báo:** "sau khi sửa thì lỗi hiện tại tôi không thể bấm bắt đầu sau khi
chọn xuất thân? tôi không thể vô game được".

**Nguyên nhân:** nút **không hỏng**, nó bị **đẩy ra ngoài màn hình**. Chọn xuất thân
làm hiện khối trích đoạn mở đầu (`.xt-trich`, cao 58px) ngay dưới hai thẻ, đẩy nút
xuống. Đo trên iPhone 13: trước khi chọn nút ở **y=593** (thấy được), sau khi chọn
nút ở **y=795** nhưng màn hình chỉ cao **664** → nút ngoài màn hình **131px**.
Bấm vào chỗ đó là bấm khoảng trống.

**Lỗi này KHÔNG do lần sửa nền vuông trước đó.** Đã lấy `git show 790d99c:docs/game/play.html`
chạy lại: cũng y=795, cũng ngoài màn hình. Nó có từ commit `74d1e16` (hiện trích đoạn
mở đầu khi chọn xuất thân).

**Cách sửa:** tách thẻ làm hai phần — `.card-than` cuộn riêng (`overflow-y:auto`),
nút `.go` là con trực tiếp của `.card` (flex, `flex:0 0 auto`) nên đứng yên ở đáy,
không bị đẩy. Thẻ `max-height:92vh;overflow:hidden`.

**Thử lần đầu thất bại (ghi lại để khỏi lặp):** dùng `position:sticky` cho nút thì
nút hiện ra nhưng **đè lên nội dung** (`.xt-trich` và `.xt-tu-do` bị che). Đã bỏ,
chuyển sang tách thân thẻ cuộn. Đo lại: phần tử ngay trên nút là `card`, không còn
là nội dung bị che; cuộn được tới cuối thẻ.

**Kiểm chứng (bấm thật rồi xem có vào game):**
- iPhone 13: nút y=568 trong màn hình, bấm OK, vào game, truyện 1512 ký tự, 1 lựa chọn.
- iPhone SE: y=476, OK, vào game.
- iPad Pro 11: y=948, OK, vào game.
- Xoay ngang iPhone 13 và iPad (màn cao 390px): y=305, OK, vào game.
- Mở ô "tự gõ xuất thân" (thẻ dài nhất): OK, vào game.
- Không lỗi JS ở cả 5 trường hợp. Test engine **124 đạt / 0 hỏng**, API **161 / 0**.

**File đã sửa:** `game/play.html`, `docs/game/play.html` (cả hai khớp nhau).
**Báo cáo:** `docs/nhap/nut-bat-dau.html` (ảnh `nut-1.jpg`).

## 2026-11-21 (tiếp) · Bỏ hộp giấy ở dòng hành động

**Người dùng báo:** "chổ chọn hành động mỗi dòng hành động nó có 1 cái nền vuông…
làm cái nền đó trong suốt và thu nhỏ nó lại, tốt hơn là xoá được thì xoá luôn,
nhìn nó mất thẩm mỹ".

**Nó là gì:** không phải viền CSS thường mà là **ảnh giấy** `btn-choice.jpg` cắt 9 mảnh
rồi lót bằng `border-image: … 67 42 73 41 fill / 11px 11px`. Chữ `fill` làm ảnh lót
**cả ruột** nút, nên thành một ô giấy đặc chứ không chỉ là đường kẻ.

**Sửa:** bỏ hẳn `border-image`, bỏ viền 10px, đệm `12px 16px` → `9px 6px`, thêm
`text-shadow` mờ để chữ tách khỏi vân giấy. Sửa **cả hai** bản `game/play.html`
và `docs/game/play.html` (Pages chạy bản trong `docs/`).

**Đo trước/sau (WebKit, iPhone 13, màn 2 dòng hành động):**
- Đường kẻ ngang chạy >60% chiều rộng: **11 → 0**.
- Chiều cao mỗi dòng: **62px → 44px** (gọn 29%); viền **10px → 0**; ảnh nền trong nút: có → không.
- Vẫn giữ **44px** chiều cao chạm (ngưỡng tối thiểu cho ngón tay).

**Chữ có bị nhạt đi không:** đo độ đậm nét chữ so với nền ngay cạnh —
p90 **100 → 102** (thang 0–255), tức **không nhạt**. Tương phản tổng **12,3:1**,
vượt mức cao nhất WCAG (7:1).

**Không vỡ chỗ khác:** iPhone 13 và iPad Pro 11 đều không tràn ngang, không lỗi JS;
nút "Lùi hành động" (36px) vẫn còn và không bị đè. Test engine **124 đạt / 0 hỏng**,
API **161 đạt / 0 hỏng**.

**Không xoá ảnh:** `btn-choice.jpg` vẫn để trong kho, vẫn dùng ở `demo/hybrid*.html`.

**File đã sửa:** `game/play.html`, `docs/game/play.html`.

**Báo cáo:** `docs/nhap/hop.html` (ảnh so sánh `hop-1.jpg`).

## 2026-11-21 (tiếp) · Tách nền ấn son `seal.png`

**Vì sao làm:** cùng loại lỗi với `avatar-ring.png` — ấn son cũng là PNG "có alpha"
nhưng **đục 100%**, nên nó hiện thành **khối giấy kem vuông 22×22px** đè lên thẻ
nhân vật. Người dùng đồng ý sửa luôn.

**Đo bản cũ:** 0% pixel trong suốt trên 300×300; 4 góc đều là giấy kem
(~232,216,184) chứ không trong suốt. Nền giấy có **độ đỏ** `r - max(g,b)` ≈ 14–18,
mực son đỏ ≈ 65–149 — hai nhóm tách rời hẳn nên tách theo độ đỏ chính xác hơn
tách theo độ sáng (cách cũ bị vân giấy lọt lại 30% nền).

**Cách sửa:** `alpha = (do_do - 25) / (70 - 25)`, kẹp 0..255. Cắt sát viền theo
alpha (khung thật 1,38 → 298,262), được **297×224**.

**Đo bản mới:** **86,5% trong suốt**, 11,6% đặc; 4 góc alpha = 0; màu mực đặc
trung bình (195, 87, 62) — đúng đỏ son.

**Kiểm chứng không làm hỏng hình:** đặt bản tách lên nền giấy kem rồi so với ảnh gốc
cùng khung — lệch trung bình **13,6/255 mỗi kênh**, chỉ **0,04%** pixel lệch > 40.
Tức là tách nền gần như không đổi hình.

**Kiểm chứng trong game thật** (WebKit, iPhone 13): `.seal-mini` hiện 22×22, ảnh tải
được, không lỗi JS. So ảnh chụp trước/sau: **91,9%** pixel đổi — trước là khối giấy
đặc, sau chỉ còn nét son, thấy được nền thẻ phía sau.

**Test:** engine 124 đạt / 0 hỏng · API 161 đạt / 0 hỏng.

**File đã sửa:** `assets/ui/seal.png`, `docs/assets/ui/seal.png`.

**Báo cáo:** `docs/nhap/seal.html` (ảnh so sánh `seal-1.jpg`).

## 2026-11-21 · Sửa lỗi không up được ảnh đại diện

**Người dùng báo:** "chổ avatar người chơi tôi up 1 tấm ảnh vô không đc".

**Tái hiện được (WebKit = Safari, khổ iPhone 13 / iPad Pro, cả bản live):** đúng là hỏng,
và hỏng vì **ba** nguyên nhân khác nhau, không phải một.

**Nguyên nhân 1 — ảnh vòng trang trí đục che kín avatar (nặng nhất).**
`assets/ui/avatar-ring.png` là PNG có kênh alpha nhưng **alpha = 255 ở mọi pixel**
(đo: 0% pixel trong suốt trên 512×512). Ảnh này đè lên avatar qua `.ring`/`.rg`
(`position:absolute;inset:-8px`), nên dù ảnh có up thành công thì người dùng
**vẫn chỉ thấy tờ giấy kem** — tưởng là up không được.
Sửa: tách nền theo độ sáng thật của ảnh (giấy kem ~232 → alpha 0, mực ~22 → alpha 255),
cả hai bản `assets/ui/` và `docs/assets/ui/`. Đo lại: **85,6% trong suốt**, alpha giữa = 0,
alpha ở vòng mực (bán kính 176/512) = 189.

**Nguyên nhân 2 — avatar trong tab Nhân vật không bấm được.**
`.char-avatar` chỉ có 2 thẻ `<img>`, **không** có `label`/`input`/`onclick` (đo:
`coLabelBenTrong: false`, `coNutBam: "KHONG co onclick"`, `cursor: auto`).
Chạm vào → không phản ứng gì. Trước đây chỉ up được qua avatar nhỏ trên thanh trên
hoặc nút trong hộp Cài đặt, chỗ dễ tìm nhất thì lại chết.
Sửa: thêm `<label>` bọc `<input type="file" id="avatarInput3">`, thêm CSS
`.char-avatar label{position:absolute;inset:0;...}` và `pointer-events:none` cho `.rg`
(để vòng không chặn cú chạm). Đo lại: chạm vào avatar tab Nhân vật → **mở được** hộp chọn ảnh.

**Nguyên nhân 3 — lưu thất bại thì im lặng.**
`luuAvatar()` bọc `try{}catch(e){}` rỗng. Khi localStorage đầy (`QuotaExceededError`),
ảnh hiện trong phiên nhưng **mất khi tải lại**, người dùng không biết vì sao.
Sửa: `luuAvatar()` trả `true/false`, hiện dòng chữ đỏ ở `#loiAvatar`; thêm vòng lặp
hạ chất lượng JPEG (0,82 → 0,4) khi ảnh > 400KB để giảm khả năng chạm trần.
Đo: làm đầy localStorage rồi up ảnh nhiễu → ô lỗi hiện `display:block` kèm câu giải thích.

**Kiểm chứng (WebKit, giả lập iPhone 13 `390×664` + iPad Pro 11, cảm ứng thật):**
- Trước khi sửa: chạm avatar tab Nhân vật → **không mở** hộp chọn ảnh.
- Sau khi sửa: chạm → mở; chọn ảnh → `#charAv` và `#avatarImg` cùng đổi sang
  `data:image/jpeg`, ảnh 256×192, lưu localStorage 1KB.
- Ảnh chụp `.char-head` trước/sau khác nhau thật (`ImageChops.difference` bbox
  `(2,3,152,153)`, trước đó là `None` — tức trước khi sửa ảnh **không hề đổi**).
- Đo màu trong ảnh chụp: tâm avatar = màu ảnh gốc 100%, mực đen chỉ ở bán kính ≥ 28px
  (mép ngoài) → vòng ôm quanh chứ không che.
- Nút "Xoá ảnh" vẫn đúng: cả hai chỗ về lại ảnh mặc định, xoá khỏi localStorage.
- Test: engine **124 đạt / 0 hỏng**, API **161 đạt / 0 hỏng**.

**File đã đổi:** `assets/ui/avatar-ring.png`, `docs/assets/ui/avatar-ring.png`,
`docs/game/play.html`, `game/play.html`.

**Lưu ý cho sau:** `game/play.html` (bản chạy bằng `game_server.py`) là bản **cũ hơn**
`docs/game/play.html` — nó **không có** hộp Cài đặt key AI, nên ô `#loiAvatar` phải đặt
ở chỗ khác (dưới `.char-head`). Đừng giả định hai file giống nhau.

**Còn để ngỏ:** `assets/ui/seal.png` cũng đục 100%, nhưng nó hiện thành khối vuông
có nền giấy nên không che gì — chưa sửa, chỉ ghi lại.

**Người dùng xác nhận (2026-11-21):** "đã ok rồi" — thử trên máy thật, up ảnh được.
Việc này **đóng**, không cần mở lại.

## 2026-11-20 (tiếp) · Mỗi xuất thân có chỉ số khởi đầu riêng

**Người dùng yêu cầu:** sau khi xem hướng C, thấy ghi chú "hai xuất thân vẫn cho chỉ số
y hệt nhau" → nói **"có hãy làm đi"**, tức là cho phép sửa dữ liệu + engine để mỗi xuất
thân có chỉ số riêng thật.

**Đã làm:**

- `xuat_than.json` (cả `docs/game/du-lieu/` và `game/`): thêm khối **`chi_so_dau`** cho
  từng nhóm, gồm `ly_do` (giải thích vì sao số như vậy, **dẫn nguyên văn truyện**),
  `bac`, `tu_vi`, `chi_so`, `ky_nang`. Nhóm ẩn `tuyet_co` **không** khai → rơi về mặc định.
- `game/engine.py` + `docs/game/engine.js`: thêm `chi_so_dau_cua(nhom)` +
  `CHI_SO_DAU_MAC_DINH`; `trang_thai_moi()` đọc từ đó thay vì số viết cứng.
- `game_server.py`: `/api/xuat_than` trả thêm `chi_so_dau` để giao diện bản `game/` hiện số.
- Hai `play.html`: thêm `daiChiSo()` vẽ dải số trên thẻ; thẻ tăng **126px → 148px**
  (126px cũ làm dải số bị cắt 13px — đo mới thấy).

**Số đã chốt và lý do (dựa trên nguyên văn, không tuỳ tiện):**

| | Tán tu / ăn mày | Đệ tử môn phái |
|---|---|---|
| Sinh lực | 26 | 34 |
| Tu vi khởi đầu | 12 | 10 |
| Tấn công | 3 | 7 |
| Phòng thủ | 2 | 4 |
| Tốc độ | 9 | 11 |
| Bạc | 3 | 1 |
| Kỹ năng | Hô hấp pháp, Nhận biết linh khí | Thất Huyền quyền nhập môn, Hô hấp pháp |

- Tán tu: `c1_d01` "vài đồng bạc lẻ trong túi rách" → **3 bạc**; `c1_d02` "không võ công"
  → công/thủ thấp.
- Môn phái: `c1_p01` "thân thủ hạng bét, chỉ hơn kẻ mới học võ chút đỉnh" → **có** võ công
  nên công 7 > 3; ở trong môn không cần tiền mặt → **1 bạc**.

**Ràng buộc quan trọng đã kiểm tra: cảnh giới cuối chương phải khớp nguyên văn.**
Đây là chỗ dễ hỏng nhất, vì tu vi khởi đầu đổi là mốc lên tầng lệch theo.

- `c1_d17` (tán tu) nói *"ngươi đã lên Luyện Khí tầng ba"* → phải kết ở **tầng 3**.
- `c1_p12` (môn phái) nói *"Luyện Khí tầng hai"*, `c1_p19` nói *"đã lên Luyện Khí tầng hai"*
  → phải lên tầng 2 ở `p12` và **giữ** tầng 2 tới hết chương.

Lần đầu tôi đặt môn phái tu vi 8 → mô phỏng cho ra **tầng 1**, sai nguyên văn. Dò lại
thấy **10** mới đúng (mô phỏng: `p12`=tầng 2, `p19`=tầng 2). Đã khoá bằng test.

**Kiểm chứng (số đo):**

- `game/_test_engine.js`: **124 đạt, 0 hỏng** (thêm 19 test: số từng nhóm, khác biệt giữa
  hai nhóm, và 5 test khoá cảnh giới cuối chương khớp nguyên văn).
- `game/_test_api.py`: **161 đạt, 0 hỏng**.
- Trình duyệt thật (390×844, server 12001): thẻ hiện đúng
  `Sinh lực 26 · Tu vi 12 · Công 3 · Thủ 2 · Tốc độ 9 · Bạc 3` (tán tu) và
  `34 · 10 · 7 · 4 · 11 · 1` (môn phái). Vào game chọn môn phái, bảng Hệ Thống hiện
  `Tu vi 10/100, Sinh lực 34/34, Công 7, Thủ 4, Tốc độ 11, Bạc 1 lượng` → khớp thẻ.
- Đo tràn thẻ: trước khi tăng chiều cao, `.xt-so` thò ra ngoài đáy thẻ **13px**; sau khi
  lên 148px thì đáy nội dung ở 135px, gọn trong thẻ. Không lỗi JS.
- Tự gõ xuất thân vẫn nhận đúng: "ăn mày" → 26 sinh lực/3 bạc; "tạp dịch" → 34/1.

**Chưa làm:** chưa cân lại độ khó chiến đấu theo bộ số mới (chương 1 hiện không có
công thức so sánh công/thủ, chỉ trừ sinh lực theo kịch bản), nên đổi số **không** làm
hỏng trận nào. Nếu sau này thêm chiến đấu theo chỉ số thì phải cân lại.

---

## 2026-11-20 · Giao diện chọn xuất thân — hướng C

**Người dùng yêu cầu:** màn chọn xuất thân "đơn điệu quá", xin đề xuất làm đẹp hơn.
Ràng buộc nói rõ: *"cái giao diện lúc chọn xuất thân không đụng gì vô game"* → chỉ
giao diện, **không** đổi logic, chỉ số, dữ liệu, luồng chơi.

**Đã làm qua 2 bước:**

1. Bước đầu (commit `f501130`): đổi thẻ xuất thân thành **thẻ có ảnh nền**, tên lớn kiểu
   thư pháp, dấu ✓ khi chọn, xếp **một cột** cho dễ chạm trên iPhone; ô "tự gõ" thu lại
   thành một link.
2. Người dùng hỏi xin **đề xuất** (agent đã lỡ làm luôn — rút kinh nghiệm: hỏi trước khi
   sửa khi người dùng hỏi "có đề xuất gì không"). Agent dựng 3 bản xem thử, chụp ảnh,
   người dùng **chọn hướng C** (commit này).

**Hướng C là gì:** giữ nguyên bố cục thẻ ngang đã kiểm tra chạy tốt, **thêm 2 thứ**:

- **Nền màn hình đổi theo xuất thân đang chọn** — `<div class="nen-chon">` phủ toàn màn,
  `opacity:.42`, ảnh lấy từ chính đoạn mở đầu của xuất thân đó. Bỏ chọn → nền tắt.
- **Trích đoạn mở đầu thật** — `#xtTrich` hiện **câu đầu tiên** của đoạn `doan_dau`,
  cắt ở ~120 ký tự. Lấy từ dữ liệu truyện, **không bịa**.

Thẻ card đổi sang nền trắng đục + `backdrop-filter:blur(9px)` để chữ vẫn đọc rõ trên nền ảnh.

**File đã sửa:**

| File | Sửa gì |
|---|---|
| `docs/game/play.html` | CSS `.nen-chon`/`.lop-phu`/`.xt-trich`; HTML 2 div mới; JS `doiNenXuatThan()`, `trichDoanDau()`; gọi trong `onclick` thẻ |
| `game/play.html` | Y hệt, nhưng `doiNenXuatThan()` đọc từ `_doanDau` (nạp sẵn), và `cauDau()` tách câu |
| `.gitignore` | thêm `node_modules/`, `package-lock.json` (chỉ để test giao diện) |
| `tai-lieu/NHAT-KY.md` | file này |

**Một lỗi đã gặp và sửa:** bản `game/` gọi `fetch("/chapters/chuong1.json")` → **404**,
vì `game_server.py` phục vụ từ **gốc repo** chứ không phải từ `game/`. Đường dẫn đúng là
`/game/chapters/chuong1.json`. Và API `/api/xuat_than` **không trả `doan_dau`**, nên phải
đọc thêm `/game/xuat_than.json` để biết xuất thân nào mở đầu ở đoạn nào.

**Kiểm chứng (số đo thật, không phải "trông có vẻ đúng"):**

- `node --check` phần script inline cả 2 file → **OK**.
- Test jsdom mới (`28` điểm kiểm): nền ẩn trước khi chọn, hiện sau khi chọn, đổi ảnh khi
  chọn thẻ khác, tắt khi bỏ chọn, trích đoạn khớp chữ thật trong truyện, không lẫn chỉ số
  bịa, `Bắt đầu` vẫn chạy → **PASS cả 2 bản**.
- Test cũ: `game/_test_engine.js` **105 đạt, 0 hỏng**; `game/_test_api.py` **161 đạt, 0 hỏng**.
- Trình duyệt thật (Playwright, khổ iPhone 390×844, server cổng 12001): trước khi chọn
  `nenHien=false, trich=""`; chọn tán tu → `bg=bc_cho_01.jpg`, trích đoạn *"Ta mở mắt giữa
  một góc chợ…"*; so 2 ảnh chụp tán tu vs môn phái → **78%** điểm ảnh vùng mép trái đổi
  màu → nền **thật sự** đổi theo lựa chọn.

**Ảnh chụp kết quả:** `docs/nhap/` (`C-truoc.png`, `C-tantu.png`, `C-monphai.png`).

**Chưa làm / biết trước:**

- Cả 2 xuất thân vẫn cho **chỉ số khởi đầu y hệt nhau** (30 sinh lực, 12 tu vi, 3 bạc) —
  chỉ đoạn mở đầu khác. Vì vậy **không** hiện chỉ số trên thẻ (bản demo hướng A từng bịa
  số, đã bỏ). Muốn mỗi xuất thân có chỉ số riêng thì phải sửa **dữ liệu + engine** —
  người dùng đã dặn không đụng, nên **chưa làm**.
- `docs/nhap/` là thư mục tạm để người dùng xem ảnh; **xoá được** khi không cần.

---

## Nút chuyển chương 1 → 2 (phương án A + C) — 17/11

Người dùng chọn **A + C**: sang chương giữ nguyên nhân vật, và nút hiện mờ cho tới khi có
`chuong2.json`. Đã làm xong cả hai bản (Python + JS) và kiểm trên trình duyệt thật.

**Đã sửa:**

- `game/engine.py` + `docs/game/engine.js`: thêm `sang_chuong()`, `co_chuong()`,
  `kiem_chuong()`; màn kết đọc khối `ket` từ file chương thay vì viết cứng; `napChuong`
  (JS) ném lỗi khi dữ liệu hỏng thay vì im lặng.
- `game/chapters/chuong1.json` + bản sao `docs/game/du-lieu/chuong1.json`: thêm
  `doan_dau_theo_nhom` và khối `ket`.
- `game_server.py`: thêm `POST /api/sang_chuong`, chặn khi chưa hết chương, chặn số chương
  sai kiểu.
- `game/play.html` + `docs/game/play.html`: nút `#nutSangChuong` ở màn kết, dùng lại
  `lc.khoa`/`b.disabled`. Bản JS tự dò `chuong2.json`, `chuong3.json` lúc tải.
- Test: `game/_test_engine.js` **151 đạt** (thêm mục N chuyển chương, O bắt lỗi dữ liệu);
  `game/_test_api.py` **171 đạt**.

**Bài học / bẫy gặp phải:**

- **Lỗi tự tìm ra:** gọi `/api/sang_chuong` thất bại vẫn đẩy ảnh chụp vào ngăn lùi → bấm
  "Lùi" bị kẹt ở màn kết cũ. Sửa: kiểm `co_chuong(dich)` **trước** `_luu_lich_su()`. Test
  cũ bắt được lỗi này (2 phép kiểm lùi hỏng) — đừng bỏ test lùi.
- **Bẫy test:** đoạn `c1_d17`/`c1_p19` tự khai `ket_thuc: true` nhưng vẫn có một lựa chọn
  dẫn tới `__ket_thuc__`. Vòng lặp test dừng theo `ket_thuc` sẽ dừng **sớm**, chưa tới màn
  kết thật → phải dừng theo `doan_id === "__ket_thuc__"`.
- **Bẫy môi trường:** máy này **không có** Python Playwright và **không có** Pillow, nhưng
  **có** Playwright bản Node ở `node_modules/playwright` + `/usr/bin/chromium`. Dùng Node,
  chụp thẳng `type: 'jpeg'` để khỏi cần nén.
- Muốn kiểm nút ở trạng thái mở: `Engine.napChuong(2, {...})` trong trang, dữ liệu giả phải
  có **đủ mọi đoạn** mà `doan_dau_theo_nhom` trỏ tới, không thì bị `kiem_chuong` chặn — đúng
  như thiết kế.
- Gọi thẳng `hienThi()` bỏ qua màn tạo nhân vật thì biến `st` của trang vẫn `null` và lớp
  `#bia`/`#phimIntro` còn che. Muốn kiểm thật phải bấm đúng luồng: `#ten` → `#go` → bấm
  `#choices button` 18 lần.

**Báo cáo cho người dùng:** `docs/nhap/ket-qua-a-c.html` + 3 ảnh JPEG
(`a-c-man-ket.jpg`, `a-c-nut-sang.jpg`, `a-c-sang-chuong-2.jpg`). Đo 320/390/768: không
tràn ngang, ảnh tải đủ.

---

## 2026-11-17 — Hệ thống chiến đấu: 4 lớp chỉ số, pháp bảo, phù lục, tà tu

Người dùng yêu cầu trận đánh "có chiều sâu" thay vì chỉ một phép so sánh. Đã dựng lại
toàn bộ đường đánh, và **bỏ ngưỡng cảnh giới** khi gặp tinh anh / yêu vương.

**Bốn lớp chỉ số (thay cho một `tan_cong`):**

| Lớp | Vai trò |
|---|---|
| `tan_cong` / `phong_thu` | sát thương cơ bản |
| `xuyen_giap` | bỏ qua một phần phòng thủ địch |
| `toc_do` | quyết định ai đánh trước mỗi hiệp |
| `mau` = `sinh_luc × TL_MAU_HE_SO (6)` | máu trong trận |

**Nguyên tắc đã sửa:** `sinh_luc` là **sức lao động** (đả tọa, luyện đan tốn nó), **không
phải máu trận đấu**. Trước đây `tl_danh` gán thẳng HP trận vào `sinh_luc` — sai. Nay trừ
theo **tỉ lệ HP đã mất** (`TL_SINH_LUC_SAU_TRAN = 5`), sàn 1, mất ít nhất 1.

**Cơ chế mới thêm:**

- `TL_YEU_THU` — 10 yêu thú, 3 hạng (thường / tinh anh / yêu vương), mỗi con có hệ và
  nguyên liệu rơi riêng.
- `KHAC_CHE` — bảng khắc chế hệ (kim→mộc→thổ→thủy→hỏa→kim), nhân sát thương.
- `TL_PHAP_BAO` — 2 pháp bảo mặc được; `tl_mac()` gắn/tháo, chỉ số cộng vào
  `_cs_hieu_dung()`.
- `TL_PHU_LUC` — phù lục dùng **một lần**, cộng sát thương hiệp đầu.
- `TL_TA_TU` — nhánh tà tu: thắng nhanh hơn nhưng bị phản phệ.
- Buff đồng hành (`kiem_linh` / `tuyet_co`), 2 lượt mỗi chương, thắng chắc một trận.
- `tran_dau: {thang, thua}` trong dữ liệu truyện — thua trận đi nhánh riêng, không
  `den: null`. `kiem_chuong()` và `chon()` hai bản đều hiểu.

**Lỗi tự tìm ra trong phiên (đáng nhớ):**

1. **Hàm cũ ghi đè hàm mới (JS)** — `_ti_le_thang` được viết lại bằng mô phỏng thật, nhưng
   bản công thức cũ `50 + chenh*22 + ...` vẫn còn **phía sau** trong cùng file, nên
   JavaScript lấy bản sau. Triệu chứng: mặc Huyền Thiết Đao, `tan_cong` 3→8, tỉ lệ **vẫn
   22%**. Đếm trực tiếp 200 trận ra 56% — chứng minh hàm trả số khác. Đã xoá bản cũ.
   *Bài học: khi port, phải `grep` tên hàm sau khi sửa, không chỉ sửa chỗ mình thấy.*
2. `Engine.tl_co` không tồn tại (tên thật `_tl_co`) — UI `play.html` chết màn săn.
   Phát hiện nhờ bắt `pageerror` của Playwright, không phải nhìn màn hình.
3. `_nhan_vat` không tồn tại — phải dùng `_ap_hieu_ung(state, {them_vat: [...]})`.
4. Test "tầng 1 gặp yêu vương" chập chờn: yêu vương chỉ ~8% số trận, 40 lần thử vẫn có
   ~4% không gặp. Tăng lên 300 lần.

**Đo được (Python và JS khớp tuyệt đối):**

| Cảnh giới | Sơn Trư | Dã Lang | Bạch Lang Vương |
|---|---|---|---|
| Tầng 1 | 56% | 0% | 0% |
| Tầng 5 | 100% | 100% | 50% |

Hạt giống FNV-1a và LCG: `0.568700356176`, `0.590531152673` — hai bản ra **cùng dãy số**.
Tà tu tầng 5: Python 44%, JS 46% (khác hạt giống mô phỏng, cùng mức).

**Giao diện mới (`docs/game/play.html`):**

- Màn săn có khối **Pháp bảo** (chip chọn/tháo), **Phù lục** (chọn 1 tấm), **người bạn
  đồng hành** (kèm số lượt còn lại). Chọn xong thì xoá sau trận.
- Màn **Uống đan** (0 ngày) trong động phủ — đan luyện ra nằm trong túi, uống mới có tác
  dụng. Trước đây luyện xong là mất hút.
- `TL_VIEC` thêm `uong_dan`, tự disable khi túi không có đan.

**Test:** `game/_test_engine.js` **277 đạt / 0 hỏng**; `game/_test_api.py` **350 đạt**
(còn 1 đỏ là chốt bàn giao — chính phiên này giải).

**Kiểm bằng trình duyệt (máy ảo 390×844, Playwright + chromium):** vào game → tu luyện →
săn → nhờ Kiếm Linh ra tay → **thắng 1 đòn**, lượt 2→1 → nhắm con mới. Uống Tụ Khí Đan
×2 → còn ×1, tu vi +15. Mặc Huyền Thiết Đao → tỉ lệ đổi từ 22% lên đúng theo chỉ số mới.
**0 lỗi console.**

---

## 2026-11-17 (tiếp) — Ba lỗi chợ/vũ khí + cấp bậc vũ khí theo chương

**Người chơi báo:** đánh boss được Lôi Đình Chùy, nằm trong túi, không biết có được
trang bị không, và cũng không bán được ở chợ.

Tái hiện **cả ba** lỗi trong mã, không phải cảm giác:

1. **Không bán được** — `TL_BAN_GIA` chỉ có 5 món nguyên liệu/đan. Pháp bảo không nằm
   trong bảng nên `tl_ban` trả `"Chợ không thu …"`. Đồ rơi từ yêu vương nằm chết.
2. **Không mua được** — `tl_cho()` **bày bán** cả 9 pháp bảo, nhưng `tl_mua()` chỉ tra
   `TL_CHO_HANG` (2 món ăn/nguyên liệu). Bấm mua pháp bảo → `"Món này không bán"`.
   Bày mà không bán được: lỗi nặng hơn không bày, vì người chơi tưởng game hỏng.
3. **Không biết đã được trang bị chưa** — rơi đồ chỉ `_nhan_vat` vào túi rồi báo một
   dòng "Đoạt được pháp bảo: X". Không nói chỉ số, không tự mặc. Người chơi phải tự
   đoán là vào màn Săn rồi bấm chip.

**Sửa:**

| Lỗi | Cách sửa |
|---|---|
| Không bán được | `TL_BAN_GIA` sinh thêm giá bán lại = **nửa giá chợ** (Lôi Đình Chùy 30 → 15) |
| Không mua được | `tl_mua` tra thêm `TL_PHAP_BAO` khi không thấy trong `TL_CHO_HANG` |
| Không biết đã mặc chưa | rơi đồ mà **tay đang trống** thì `tl_mac` luôn, in kèm chỉ số: "đã tự trang bị (+7 tấn công, +25 xuyên giáp)" |

**Cấp bậc vũ khí theo chương (người chơi nêu tiếp):** chương 1 còn phàm nhân, chương 2
mới đang chuyển từ phàm sang tu tiên. Trước đây **không có** ràng buộc này — chợ bày cả
9 món ngay từ chương 1, và Hắc Xà Yêu Vương (bậc 6) rơi `TL_PHAP_BAO[6-1]` = Lôi Đình
Chùy, tức đồ linh khí rơi vào tay phàm nhân. Đó chính là cái người chơi gặp.

Thêm hai bảng:

```python
TL_BAC_VU_KHI = {1: "Phàm khí", 2: "Linh khí", 3: "Pháp bảo"}
TL_TRAN_VU_KHI = {1: 1, 2: 2}     # chương -> bậc tối đa
```

Gắn vào cả 4 chỗ: chợ bày hàng, mua, mặc, rơi từ yêu thú. Mặc đồ vượt cấp bị chặn kèm
lời giải thích ("Lôi Đình Chùy là Linh khí — cảnh giới hiện tại chưa dùng được").

Chia lại 9 món: **phàm khí** (Thanh Mộc Kiếm 8, Huyền Thiết Đao 12, Thạch Giáp Thuẫn 10)
và **linh khí** (Hỏa Vân Chủy, Huyền Thủy Châm, Lôi Đình Chùy, Phong Vân Đái, Băng Tâm
Châm, Độc Long Châu). Giá hạ theo bậc — trước đây món phàm khí bán 12–18 bạc, đắt hơn cả
một ngày săn.

**Giao diện:** chip pháp bảo và hàng chợ hiện nhãn bậc (`Phàm khí` / `Linh khí`); màn săn
ghi rõ "Chương 1 — tối đa Phàm khí" để người chơi biết vì sao đồ bị khoá.

**Bẫy test gặp phải:** test cũ `_cd5` mặc Lôi Đình Chùy trên state **không đặt chương**
(mặc định 1), nên giờ bị chặn đúng luật và báo đỏ. Không phải hồi quy — test thiếu bối
cảnh. Đã thêm `_cd5["chuong"] = 2`.

**Test:** thêm **14 phép kiểm** cho ba lỗi và phân bậc, gồm cả nhánh chặn (chương 1
không mua/mặc được linh khí). Python **362 đạt / 1 hỏng** (chỉ còn chốt bàn giao — phiên
này giải), JS **277 đạt / 0 hỏng**.

---

## 2026-11-17 (tiếp) — Phẩm chất vật phẩm, đánh dấu đồ đang mặc, bấm xem chi tiết

**Người chơi hỏi:** "lượm 2 cái Thạch Giáp Thuẫn thì game tự đeo cả 2 cái luôn sao?"
Câu trả lời là **không** — chỉ có một ô pháp bảo, cái thứ hai là hàng dự phòng. Nhưng
lúc kiểm để trả lời, tôi vấp một lỗi thật khác.

### Lỗi tìm ra trong lúc kiểm: bán đồ đang mặc vẫn giữ chỉ số

```
Đang mặc Thạch Giáp Thuẫn  → phòng thủ 8
Bán ở chợ (+5 bạc)         → túi còn 0 cái
trang_bi vẫn ghi "thach_giap_thuong"
Phòng thủ VẪN 8            ← +6 từ cái khiên đã bán
```

`tl_ban` trừ đồ trong túi nhưng không đụng `trang_bi`. Bán rồi mua lại là ăn gian vô
hạn. Người chơi chọn cách **(C): vẫn cho bán, nhưng chỉ số mất ngay** — nên `tl_ban`
giờ tháo ra nếu bán đúng món đang mặc và không còn cái dự phòng nào, kèm câu báo
*"(đã tháo Thạch Giáp Thuẫn đang mặc)"*. Màn chợ cũng cảnh báo trước khi bấm:
*"ĐANG MẶC, bán là mất chỉ số"*.

### Phẩm chất: bốn đẳng cấp cho mỗi món

Trước đây mỗi món chỉ có một bộ chỉ số cố định. Nay thêm `TL_PHAM_CHAT`:

| Phẩm | Hệ số | Thạch Giáp Thuẫn | Giá |
|---|---|---|---|
| Hạ phẩm | ×0.6 | +4 phòng thủ | 6 bạc |
| Trung phẩm | ×1.0 | +6 phòng thủ | 10 bạc |
| Thượng phẩm | ×1.4 | +8 phòng thủ | 14 bạc |
| Cực phẩm | ×1.9 | +11 phòng thủ | 19 bạc |

Hệ số nhân vào chỉ số gốc trong bảng, nên **thêm món mới không phải khai bốn lần** —
chỉ khai một bộ gốc. Áp cho pháp bảo, đan dược và phù lục. Chợ bày đủ bốn phẩm để
người chơi thấy rõ đồng tiền đổi được gì; yêu vương cao bậc dễ rơi phẩm tốt hơn.

**Cái bẫy quan trọng:** `_nhan_vat` gộp theo `(tên, trạng thái)`, nên hai Thạch Giáp
Thuẫn hạ phẩm và cực phẩm **cộng dồn thành một dòng ×2** — người chơi mất một món quý
mà không biết. Nay gộp theo `(tên, trạng thái, phẩm chất)`, và `tl_phap_bao_co` trả
mỗi phẩm một dòng riêng.

### Đánh dấu và tra cứu

- Chip pháp bảo và dòng trong túi có nhãn **"đang mặc"** màu xanh.
- Màu viền theo phẩm (xám → lam → hổ phách → tím) để liếc là biết món nào xịn.
- **Bấm một món trong túi mở bảng chi tiết**: nó là gì, công dụng, chỉ số thật theo
  phẩm, giá bán. Bốn loại có bốn kiểu mô tả: pháp bảo ("mặc để cộng chỉ số, chỉ mặc
  được MỘT món"), đan ("uống để nhận hiệu ứng ngay"), phù lục ("chọn trước khi đánh,
  dùng là mất"), nguyên liệu ("bán lấy bạc hoặc luyện đan").

Hàm mới: `tl_vat_chi_tiet(state, ten, pham_chat)`, `_chi_so_vat`, `_gia_theo_pham`,
`_pc_theo_hat`, `_pc`, `_pc_ten`. `tl_mac`, `tl_ban`, `_tl_co`, `_tl_bot` đều nhận
thêm tham số phẩm chất.

Mặc không chỉ định phẩm thì **tự lấy món tốt nhất** đang có — người chơi bấm một lần,
khỏi phải tự so bốn dòng.

### Ghi chú kỹ thuật

- Mã hàng chợ có dạng `ma|pham_chat` (ví dụ `loi_dinh_chuy|cuc`); `tl_mua` tách ra.
- `tl_ban` nhận thêm `pham_chat`, giá bán lại = nửa giá chợ × hệ số phẩm.
- Sửa một chỗ khó thấy: `engine.js` có **hai** khối xử lý `them_vat` (một ở
  `_ap_hieu_ung`, một ở `_ap_hieu_ung_vao`). Sửa một khối thì túi vẫn gộp sai — phải
  sửa cả hai.
- Mã hệ trong dữ liệu là tiếng Việt không dấu (`tho`, `thuy`), hiện thẳng ra thì thành
  "hệ tho". Thêm `TL_NHAN_HE` để dịch khi hiển thị.

**Test:** Python **388 đạt / 1 hỏng** (chỉ còn chốt bàn giao — phiên này giải), JS
**295 đạt / 0 hỏng**. Thêm 24 phép kiểm Python + 18 phép kiểm JS cho phẩm chất, đánh
dấu đang mặc, bán đồ đang mặc và bảng chi tiết.

---

## 2026-11-17 (tiếp 3) — Phẩm chất áp cho đan dược và phù lục

Trước đó phẩm chất mới chỉ đổi **chỉ số pháp bảo** và **giá**. Đan dược và phù lục
tuy có nhãn phẩm, nhưng uống Thượng phẩm Tụ Khí Đan vẫn hồi đúng 15 tu vi như Hạ
phẩm — nhãn phẩm chỉ để trang trí. Nay hiệu ứng cũng nhân theo phẩm.

### Cùng một công thức, bốn mức hiệu ứng

| Phẩm | Tụ Khí Đan | Hồi Lực Đan | Bạo Viêm Phù |
|---|---|---|---|
| Hạ | +9 tu vi | +7 sinh lực | +8 sát thương |
| Trung | +15 | +12 | +14 |
| Thượng | +21 | +17 | +20 |
| Cực | +29 | +23 | +27 |

### Hai lỗi thật tìm ra trong lúc làm

**1. Phù lục không có cách nào kiếm được.** Chúng nằm trong `TL_PHU_LUC` từ lâu,
có mô tả, có sát thương, có chỗ chọn trước trận — nhưng chợ không bán, yêu thú
không rơi, luyện đan không ra. Người chơi chỉ thấy chúng trong bảng dữ liệu. Nay
chợ bán cả ba loại phù lục đủ bốn phẩm, và phù lục bán lại được.

**2. Python và JS làm tròn khác nhau.** `round()` của Python làm tròn **chẵn**
(28.5 → 28), `Math.round` của JS làm tròn **lên** (28.5 → 29). Bốn món bị lệch
một điểm giữa hai bản engine:

| Món | Chỉ số | Python cũ | JS |
|---|---|---|---|
| Tụ Khí Đan cực phẩm | tu vi | 28 | 29 |
| Huyền Thiết Đao cực phẩm | xuyên giáp | 28 | 29 |
| Độc Long Châu cực phẩm | bạo kích | 66 | 67 |

Thêm `_lam_tron(x) = int(x + 0.5)` ở Python để hai bản khớp nhau. Bản JS mới là
bản người chơi thật chạy, nên Python theo JS.

### Uống đan: mặc định dùng phẩm THẤP trước

Bấm "uống" mà không chọn phẩm thì game uống món **hạ phẩm** trước, giữ cực phẩm
lại cho lúc cần. Ngược với pháp bảo (mặc là lấy món **tốt nhất**), vì mặc thì
không mất đồ còn uống thì mất.

Phù lục trong trận thì ngược lại: ném là **cố ý**, nên tự chọn tấm **cao nhất**
đang có.

### Giao diện

- Màn uống đan: mỗi phẩm một dòng riêng, ghi rõ "+29 tu vi" của đúng phẩm đó.
- Màn săn: mỗi tấm phù một chip riêng kèm nhãn phẩm và sát thương thật (+8 / +27),
  thấy trước khi ném.
- Chợ: 12 dòng đan + 12 dòng phù lục, đủ bốn phẩm, giá tăng dần.
- Bảng chi tiết: hiện chỉ số **thật theo phẩm**, kèm `chi_so_goc` để đối chiếu.
- "hệ hoa" → "hệ hỏa": mã hệ trong dữ liệu không dấu, thêm `TL_NHAN_HE` / `_ten_he`.

**Test:** Python **406 đạt / 1 hỏng** (chỉ còn chốt bàn giao — phiên này giải), JS
**312 đạt / 0 hỏng**. Thêm 18 phép kiểm Python + 17 phép kiểm JS cho đan, phù lục,
giá chợ và làm tròn.

### Xưởng video — 🧽 khoanh tay xoá watermark lệch chỗ (2026-12-30)

Sếp gửi ảnh chụp: tranh có watermark **không nằm ở dải đáy** (ví dụ "lovecutes.com"
góc dưới-trái, "t.me/…" góc trên-trái, "MissKON.com" góc dưới-phải). Bản trước chỉ
vá dải đáy nên chỗ khác vẫn còn chữ.

Đã thử cho máy **tự dò rồi tự xoá** — hỏng: tranh thật có tất trắng, da, đèn, hoa
văn sáng nên máy khoanh cả chân váy, cả bàn tay. Vậy nên chốt: **máy không tự xoá**,
chỉ **đề xuất khung**, người dùng duyệt.

Cách dùng bây giờ (trên điện thoại):

1. Up tranh như cũ (vẫn có công tắc làm nét + dải đáy cho ai muốn).
2. Thấy chữ còn thì bấm **🧽** trên đúng tấm đó.
3. Trong hộp khoanh vùng: bấm **một nút góc** (◤ ◥ ◣ ◢ ▁) hoặc **🔍 Tìm gợi ý**,
   hoặc **kéo tay** một khung quanh chữ.
4. Bấm **Xoá vùng** → xoá đúng nét chữ, giữ nét vẽ phía sau, ảnh vẫn đúng cỡ.

Chi tiết kỹ thuật:

- `taqXlTimVet` dò chữ/logo sáng (lệch nền, ít màu) ở 4 mép + dải đáy, gộp cụm rồi
  trả khung — **chỉ để gợi ý**.
- `taqXlXoaChu` xoá theo mặt nạ nét chữ: mỗi điểm chữ lấy màu trung bình của điểm
  sạch gần nhất theo 8 hướng, nở mặt nạ 2 px, làm mượt đúng chỗ vá. Hộp có hơn 45%
  điểm sáng thì bỏ, chuyển sang `taqXlVaHop` (vá gương) như cũ.
- Hộp khoanh vùng nâng `z-index` lên `100000`: thẻ tiến trình `XGProg` (z-index 9999,
  nằm đáy màn hình) từng nằm trên, làm kéo khung ở nửa dưới ảnh không ăn.

**Test:** Engine **360 đạt / 0 hỏng**; API **762 đạt / 1 hỏng** (chốt bàn giao — chính
commit này giải); Playwright xưởng xử lý ảnh **2/2 cỡ** (390×844, 1280×800), 0 pageerror.

Push: `69babc5` (tính năng) + `341a48e` (dựng lại trang sau khi bot thêm
`klo_npc_taq_mon_05_03.png`), cả hai có `[skip tach-nen]`. CI **Kiểm thử**
`52726741722` xanh, **Pages** `52726741770` xanh.
Bài học đã ghi vào `AGENTS.md`: (1) đừng cho máy tự dò rồi tự xoá watermark — tranh thật
nhiều chi tiết sáng; (2) hộp khoanh vùng phải có `z-index` trên thẻ `XGProg`.
Đã viết báo cáo đầy đủ vào hộp thư AI (`tai-lieu/HOP-THU-AI.md`), mục
"Xưởng video: 🧽 khoanh tay xoá watermark lệch chỗ".
Báo cáo trong hộp thư AI: commit `a1d319b`, CI **Kiểm thử** `52740190356` xanh, **Pages** `52739831001` xanh.

## 2026-12-29 — 🧽 xoá watermark: sửa 5 lỗi để xoá được THẬT
Sếp báo "chức năng watermark không xoá được". Kiểm lại thì đúng, và lỗi nặng nhất không
phải thuật toán: **bấm `Xoá vùng` xong app báo ✅ nhưng ảnh LỚN trong hộp 🧽 không tự nạp
lại** — người dùng vẫn nhìn ảnh cũ còn chữ nên tưởng không xoá được. Ngoài ra:

- `🔍 Tìm gợi ý` (thêm ở đợt trước) **hỏng**: quét 128 tranh thì 127 bị báo "có watermark",
  khung chỉ vào cành hoa/mặt trăng/tất chứ không vào chữ. **Đã bỏ hẳn.**
- `taqXlXoaChu` bỏ cuộc khi mặt nạ > 45 % (đo trên `xtd_05_03_11.jpeg`: 48,1 %) và nền ước
  lượng bằng ảnh thu nhỏ 1/40 (hộp 374×37 → nền 9×2 px) nên vô nghĩa.
- Watermark thật chỉ cao ~6 px trong ảnh 1536 px → trên iPhone hiện ~1,4 px, không thể
  khoanh khít bằng ngón tay.
- Ảnh `.jpeg`/`.webp` bị ghi đè bằng PNG (205 KB → 1.784 KB).

Cách dùng bây giờ:

1. Bấm **🧽** trên đúng tấm tranh.
2. Bấm **🔎 Xem gần** → chọn góc (`↖ trên-trái` `↗ trên-phải` `↙ dưới-trái` `↘ dưới-phải`),
   đổi cỡ **4× / 6× / 10×**, rồi **kéo trong ô phóng to** cho khít chữ.
3. Bấm **Xoá vùng** → hiện ngay **cặp Trước/Sau** và ảnh lớn tự nạp lại. Khoanh nhầm thì
   bấm **↩ Hoàn tác** (trả lại đúng byte ảnh cũ).

Chi tiết kỹ thuật:

- `taqXlNenHop` ước lượng nền bằng **trung vị theo từng cột + từng hàng** (chữ chỉ chiếm một
  dải nên trung vị vẫn là màu nền) — bền với chính chữ, khác hẳn kiểu thu nhỏ 1/40 cũ.
- `taqXlNhoNhat` (nhỏ nhất ô 5×5) để bắt **đỉnh sáng lồi lên**: nhờ nó chữ trắng trên tường
  trắng vẫn bị bắt (ca `xtd_05_03_22.jpeg`).
- Mặt nạ: `(sáng hơn nền > 6 và lồi > 9) hoặc (lệch màu > 26 và lồi > 6)`; bỏ **lõi mảng dày**
  (`taqXlCoNhiPhan` co 3 px — khung cửa, mảng da, tất) và bỏ **cụm > 15 % khung** (mảng liền
  khối không phải chữ); nở 3 px rồi lấp bằng màu điểm sạch gần nhất + làm mượt vài vòng
  trong mặt nạ. **Không còn ngưỡng 45 % cứng.**
- Ghi đúng đuôi: `.png` → PNG; `.jpg/.jpeg/.webp` → JPEG 0.95.

**Test:** Engine **360 đạt / 0 hỏng**; API **763 đạt / 0 hỏng** (sau commit bàn giao);
Playwright `tools/kiem_xuong_xu_ly_anh_playwright.py` xanh **390×844 + 1280×800**, 0 pageerror
— thêm các chốt: ảnh lớn tự nạp lại · cặp Trước/Sau · Hoàn tác trả đúng byte · kính lúp
chọn góc trên-phải thì khung rơi đúng nửa trên-phải · **chữ trắng trên nền sáng vẫn xoá sạch**.

Push: `868ad61` (`[skip tach-nen]`). CI **Kiểm thử** `52761151984`, **Pages** `52761152092`.
Ảnh kiểm chứng: `tai-lieu/kiem-chung-wm/` (10 ảnh, 2 cỡ màn hình).
Báo cáo đầy đủ trong hộp thư AI (`tai-lieu/HOP-THU-AI.md`).

## 2027-01-01 — Tách nền Tiểu nhị: bỏ ép `900×1200`, giữ độ phân giải gốc (zoom cận mặt không vỡ)

**Sếp báo (video iPhone 23:44):** ảnh Xuân Thu Đồ zoom cận mặt **nét căng**, còn ảnh Tiểu nhị
(qua `tools/xuong/tach_nen_taq.py`) zoom cận mặt **mờ/vỡ** dù cùng một tấm gốc trong Ảnh iPhone.

**Nguyên nhân:** `can_ti_le_3_4()` gọi cứng `TAQ_META.chuan_bo_cuc(img, 900, 1200)` — mọi ảnh
gốc (kể cả `2000×3000`) đều bị LANCZOS thu về `900×1200`. Xuân Thu Đồ đi đường nguyên byte nên
không bị.

**Sửa:** thêm `MAX_W, MAX_H = 1600, 2133` và `khung_dich(img)` — lấy alpha bbox rồi nới đúng lề
`chuan_bo_cuc` (đỉnh 5 %, đáy 1,5 %, ngang 3 %) nên khung 3:4 **to bằng đúng nhân vật gốc**;
kẹp **sàn `900×1200`** (ảnh gốc nhỏ không upscale giả) và **trần `1600×2133`**;
`can_ti_le_3_4(img, rong=None, cao=None)`. Log bot in kích thước thật.

**Tái tạo:** `workflow_dispatch` `tach-nen-taq` run **53169437497** (`birefnet-general`,
`reprocess_all: true`) ⇒ bot commit `4f06855`, **77 ảnh** làm lại, 0 bỏ qua. Tự chạy
`taq_anh_meta.py` ⇒ `meta` 74 khoá (ví dụ `05_03`: `zoom 1,082 · originY 0 · w_ratio 0,626`).

**Đo thật:** `05_03` (gốc `2000×3000`) `900×1200 → 1600×2133` (**3,16×** điểm ảnh);
`04_20` → `1538×2051`; `05_02` → `1299×1732`; `02_05` → `1226×1635`; `01` → `957×1276`.
Chỉ `01_13` (gốc `600×800`) và `08` (gốc `640×960`) vẫn `900×1200` — đúng luật. Cả bộ
74 ảnh: **52,0 MB → 76,5 MB**.

**Test:** Engine **360/0**; API **795/0** (thêm 3 bài chốt `khung_dich` + sàn/trần);
`python3 tools/xuong/kiem_tach_nen_taq.py` **OK** (`950x1490 → 1196x1595`);
Playwright `kiem_taq_giao_dien` + `kiem_taq_goimon` **390×844 + 1280×800, 0 pageerror**
(ảnh xác nhận cao 671 px = 79 % màn, không cắt đầu; nút 🔊/👁 vẫn 34×34 góc trên-phải).

**CI:** run `53169428119` đỏ vì runner thiếu `numpy` (numpy chỉ có ở workflow tách nền) ⇒ thêm
`pip install pillow numpy` vào `kiem-thu.yml`, run **`53169654264` xanh**.

Push: `ffb0c2b` (code) · `8ebcc23` (CI) · bot `4f06855`. Pages **53174093621** xanh.
Ảnh kiểm chứng: `tai-lieu/kiem-chung-tach-nen/` (1 ảnh so nét 900×1200 vs 1600×2133 + 4 ảnh app).

## 2027-01-02 — Lưu Ảnh Thạch: nút úp video mở được Thư viện trên iPhone + 2 tab chuyển nhanh

**Sếp báo:** mở khung **Lưu Ảnh Thạch (🎬)** trên iPhone, bấm nút úp video **không mở được
Thư viện Ảnh/Video**.

**Nguyên nhân gốc:** `.taq-xtd-up input{display:none}` — `display:none` gỡ input khỏi **cây
render**, iOS Safari **không chuyển cú chạm của `<label>` sang input** ⇒ im lặng, không có gì xảy
ra. Chromium vẫn mở hộp chọn tệp dù `display:none` (đã thử với bản cũ) nên lỗi chỉ hiện trên
iPhone. Kèm: `<label>` thiếu `id`/`for`, `accept` thiếu `video/*` (iOS lọc rất chặt), nút chỉ
~26 px. Đã rà: **0** `preventDefault()` trong trang, `stopPropagation()` không đặt trên label,
input không `disabled`, id không trùng ⇒ không phải các nguyên nhân đó.

**Sửa (`build_xuong_video.py` → dựng lại `docs/xuong-video/index.html`):**
- input ẩn kiểu **visually-hidden** (`position:absolute;width:1px;height:1px;opacity:0`), **vẫn render**;
- `<label for>` + `id` duy nhất (`_id_taq(key)` → `taqLatUp_<khoá>` / `taqXtdUp_<khoá>`);
- `accept="video/*,video/mp4,video/quicktime,video/webm,.mp4,.mov,.webm"` (ảnh `image/*,…`);
- nút `min-height:36px`, chữ **`🎬 Úp video (.mp4 / .mov / .webm)`**;
- **2 tab** `🎬 Lưu Ảnh Thạch (X)` | `📜 Xuân Thu Đồ (Y)` cao 36 px ở đầu **cả hai** khung,
  `taqTabChuyen()` đổi khung giữ đúng tiểu nhị, `taqTabCapNhat()` cập nhật số đếm;
- giữ `XGProg` (tiến độ %), chặn > 100 MB (gợi ý dán URL), nhắc > 25 MB, nhận `.mov`.

**Test:** Engine **360/0** · API **798/0** (+3 bài chốt) · Playwright `kiem_taq_lat` **390×844 +
1280×800** thêm cảnh *filechooser mở với accept `video/*`, input không `display:none`, 1×1, không
disabled* + *2 tab cao ≥36 px chuyển qua lại đúng tiểu nhị*; `kiem_taq_xtd`, `kiem_xuong_git_api`,
`kiem_xuong_tien_trinh`, `kiem_taq_giao_dien`, `kiem_taq_goimon` xanh, **0 pageerror**.

Ảnh kiểm chứng: `tai-lieu/kiem-chung-lat-up/` (4 ảnh, 2 cỡ màn). Báo cáo: `tai-lieu/HOP-THU-AI.md`.

