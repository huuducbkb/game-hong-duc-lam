# 🎧 Hộp nhận tiếng Xưởng âm thanh

> **Cách chính (từ 2026-12-11): mở trang Xưởng âm thanh, chọn file dưới đúng cảnh,
> bấm 📤 Gửi file này.** Trang tự đẩy lên nhánh tạm; bot cắt, nén rồi chỉ lưu bản cuối
> vào `docs/assets/am/`. Cần token GitHub (Contents: Read and write), dán một lần.

## Cách 1 — trang Xưởng (một nút)

Mở **https://huuducbkb.github.io/game-hong-duc-lam/xuong-am/** — mỗi cảnh có prompt,
ô nghe thử và nút **📤 Gửi file này**. Gửi được cả video; trang tự trích tiếng.

## Cách 2 — dán vào Issue (dự phòng, không cần token)

1. Mở [trang tạo Issue](https://github.com/huuducbkb/game-hong-duc-lam/issues/new).
2. Kéo file tiếng vào ô nội dung. GitHub tự tạo link.
3. Viết **mã nhóm ở dòng ngay trên file**, ví dụ `cho`.
4. Gắn nhãn `xuong-am`, bấm **Submit new issue**.

Bot trả lời trong Issue khi xong.

## Cách 3 — thả tay vào thư mục (ĐÃ ĐÓNG)

Không dùng nữa. Mỗi lần thả file là một lần lưu chứa file thô; xoá ở lần sau không
xoá được bản trong lịch sử.

## Chín mã nhóm

| mã | cảnh |
|---|---|
| `cho` | chợ |
| `tran` | trận chiến |
| `nui` | núi, đường mòn |
| `san` | sân tập |
| `vuon` | vườn thuốc |
| `mieu` | miếu, chùa |
| `dem` | đêm |
| `lang` | làng, xóm |
| `tinh` | tĩnh, trong nhà |

## Hệ thống làm gì

1. Chuyển mọi định dạng về **mp3 96 kbps**, 44.1 kHz, stereo.
2. Cân âm lượng về **−18 LUFS**, đỉnh dưới −2 dB.
3. Chỉ lưu bản cuối vào `docs/assets/am/<mã>.mp3`.
4. Ghi lại `danh-sach.json` để game biết nhóm nào đã có bản thật.
5. Dọn hộp nhận, commit bản cuối, deploy. Không lưu file thô vào kho.

Nhóm nào chưa có file thì game dùng tiếng tổng hợp sẵn trong máy — **không bao giờ im**.

## Lưu ý

- **Đừng** tự đặt file vào `assets/am/`. Đi qua hộp nhận để còn cân âm lượng.
- File nên dài **30 giây** và **lặp được** (đầu khớp cuối). Nếu không lặp được, chỗ nối
  sẽ nghe thấy một cái "cụp".
- Không có nhạc, không có lời nói rõ nghĩa — xem prompt ở trang Xưởng.
