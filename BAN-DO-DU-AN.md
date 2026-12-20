# BẢN ĐỒ DỰ ÁN — HỒNG ĐỨC TU TIÊN LỘ

> Tài liệu viết ngắn gọn bằng tiếng Việt bình dân để quản lý ít rành code nhìn vào là hiểu ngay dự án nằm ở đâu, file nào **tuyệt đối không xoá**, và file nào đề xuất dọn gọn.

## 1. 6 Đường dẫn GitHub BẮT BUỘC GIỮ NGUYÊN (CẤM XOÁ)

| STT | Tên | Thư mục / Tệp tương ứng | Trạng thái |
| :---: | :--- | :--- | :--- |
| 1 | Link chơi game trên GitHub | `docs/game/` | Bắt buộc giữ |
| 2 | Link xưởng ảnh trên GitHub | `docs/xuong/` | Bắt buộc giữ |
| 3 | Link xưởng âm thanh trên GitHub | `docs/xuong-am/` | Bắt buộc giữ |
| 4 | Link xưởng video trên GitHub | `docs/xuong-video/` | Bắt buộc giữ |
| 5 | Link Gia phả cốt truyện — Hồng Đức Tu Tiên Lộ | `docs/so-do/` | Bắt buộc giữ |
| 6 | Link file thiết kế các hệ thống trong tu tiên giới | `docs/game/cac-he-thong-trong-tu-tien-gioi.md` | Bắt buộc giữ |

## 2. Bố cục 4 cụm cho dễ quản lý

1. **Chạy & Chơi game**
   - `game/`: Mã nguồn gốc của game (engine, AI, 3 file chương truyện `game/chapters/chuong1–3.json`, `tinh_cach.json`, `xuat_than.json`).
   - `docs/game/`: Bản chạy trực tiếp trên web (GitHub Pages). Dữ liệu trong `docs/game/du-lieu/` là bản đồng bộ từ `game/`.
   - `game_server.py`: Chạy thử game trên máy cá nhân.
2. **Bộ xưởng sản xuất & Skill**
   - Xưởng ảnh: `docs/xuong/` (giao diện) + `xuong-inbox/` (hộp nhận file) + `tools_server.py`.
   - Xưởng âm thanh: `docs/xuong-am/` (giao diện) + `xuong-am-inbox/` (hộp nhận file).
   - Xưởng video: `docs/xuong-video/` (giao diện).
   - Skill `PIC-IN-GAME`: `.agents/skills/pic-in-game/` (ghép ảnh AI vào giao diện web không méo nét).
3. **Công cụ tự động (`tools/` — đề xuất chia 3 ngăn)**
   - `tools/xuong/`: `build_xuong.py`, `build_xuong_video.py`, `do_net_anh.py`, `dung_video_xem_truoc.py`, `kiem_prompt_anh.py`, `nen_video.py`, `tao_anh_nho.py`, `xu_ly_am.py`, `xu_ly_inbox.py`, `xuong_chuong2.py`, `xuong_monphai.py`, `xuong_video.py`.
   - `tools/cot-truyen/`: `bo_hao_cam.py`, `export_ban_thao.py`, `kiem_cum_chuong2.py`, `kiem_dau.py`, `kiem_hai_nhanh.py`, `kiem_noi_tiep.py`, `kiem_tuyet_doi.py`, `kiem_van_phong.py`, `kiem_viet_lai.py`, `so_do_nhanh.py`, `sua_gia_dinh.py`, `tach_canh.py`, `tao_chuong2.py`, `tao_so_do_chuong2.py`, `tao_so_do_cot_truyen.py`, `tao_tai_lieu_giong_npc.py`, `tao_trang_cot_truyen.py`.
   - `tools/ban-giao/`: `ban_giao.py`, `kiem_ban_giao.py`, `dong_bo_du_lieu.py`, `bao_cao_dung_luong.py`, `bao_cao_issue.py`, `day_len_hf.py`.
   *(Lưu ý: Nếu dời file sang 3 ngăn con, OpenHands phải cập nhật lại đường dẫn trong `AGENTS.md` và script gọi chéo nếu có.)*
4. **Tài liệu & Giao tiếp AI (`tai-lieu/` + `AGENTS.md`)**
   - `AGENTS.md`: Luật gốc ngắn gọn (dưới 300 dòng), chỉ rõ nơi tra cứu chi tiết.
   - `tai-lieu/TRANG-THAI-DU-AN.md`: Bảng điều khiển duy nhất để Gemini & OpenHands bàn giao việc.
   - `tai-lieu/GIAO-TIEP-GEMINI-OPENHANDS.md`: Quy tắc phối hợp, báo nơi đang chạy, và xử lý ảnh/video.
   - `tai-lieu/NHAT-KY.md`: Nhật ký ngắn từng phiên làm việc.
   - `tai-lieu/BO-TIEU-CHI-VIET-COT-TRUYEN.md`: Bộ 32 tiêu chí viết cốt truyện (đổi tên từ `20-TIEU-CHI.md`).
   - `tai-lieu/CANON-*.md`: Quy tắc thế giới, nhân vật, đồ vật (bỏ Hệ Thống từ 2026-12-19).

## 3. Bảng đề xuất dọn gọn & xoá (Hỏi ý kiến sếp trước khi xoá)

| Tệp / Thư mục | Là gì & chức năng | Đề xuất | Xoá rồi game có bị sao không? |
| :--- | :--- | :--- | :--- |
| `docs/game/thu-chuong2-7k3m9q.html` | Trang web test Chương 2 bản cũ | **ĐÃ DUYỆT XOÁ** (sếp chốt 2026-12-19) | **Không ảnh hưởng.** Bản game chính là `docs/game/play.html` |
| `demo/hybrid-1col.html` | Bản demo giao diện cũ 1 cột | Chờ sếp xác nhận xoá hoặc cất vào `tai-lieu/luu-tru/` | **Không ảnh hưởng.** Không nằm trong `docs/` hay `game/` |
| `tools/luu-tru/chuong2-cu/` | Script cũ thời viết lại Chương 2 | Chờ sếp xác nhận xoá | **Không ảnh hưởng.** Chỉ là bản lưu cũ |
| `tai-lieu/KE-HOACH-CHI-TIET.md`, `KE-HOACH-JS-PAGES.md`, `CO-2-CHUONG2.md` | Các bản kế hoạch & tiến độ từng đợt cũ | **Gộp** phần còn dùng vào `TRANG-THAI-DU-AN.md`, bản cũ chuyển vào `tai-lieu/luu-tru/` | **Không ảnh hưởng.** Code game không đọc |
| `tai-lieu/GOP-Y-BAN-THAO.md`, `Y-TUONG-3-NHANH-CHUA-XAY.md`, `chuong1-3-nhanh-chua-xay.json` | Góp ý bản thảo & ý tưởng nhánh chưa làm | **Gộp** vào 1 file `tai-lieu/Y-TUONG-VA-GOP-Y.md` | **Không ảnh hưởng.** Chỉ là ghi chú tham khảo |
| `tai-lieu/PIC-IN-GAME-report.md`, `PROMPT-VIDEO-INTRO.md` | Báo cáo tool ảnh & prompt video intro | **Chuyển** vào `tai-lieu/xuong/` cho gọn | **Không ảnh hưởng.** Không phải file chạy game |
| `TAI_LIEU_GIONG_NPC_6_MUC.md` (gốc) | Bản tổng hợp giọng NPC tự sinh từ Ch.1–2 | Giữ `game/GIONG_NPC.md` làm gốc; chuyển file 6 mục vào `tai-lieu/` | **Không ảnh hưởng** nếu giữ nguyên `tao_tai_lieu_giong_npc.py` |
| `.github/`, `docs/xuong-video/`, `docs/assets/` | Workflow CI/CD, xưởng video, tài nguyên nặng | **KHÔNG ĐỤNG** (chưa quét hết nội dung bên trong) | Chưa rõ — cần OpenHands kiểm tra thêm trên máy có quyền đầy đủ |
