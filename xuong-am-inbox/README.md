# 🎧 Hộp nhận tiếng Xưởng âm thanh

> **Từ 2026-12-05: KHÔNG thả file trực tiếp vào thư mục này nữa.**
> Thư mục đã bị chặn để file thô không đi vào lịch sử kho. Dùng **Cách 1 — dán file
> vào Issue** bên dưới. Chỉ bản cuối đã xử lý mới được lưu vào `docs/assets/am/`.

## Cách 1 — dán vào Issue (không cần token, làm trên điện thoại được)

1. Mở [trang tạo Issue](https://github.com/huuducbkb/game-hong-duc-lam/issues/new).
2. Kéo file tiếng vào ô nội dung. GitHub tự tạo link.
3. Viết **mã nhóm ở dòng ngay trên file**, ví dụ `cho`.
4. Gắn nhãn `xuong-am`, bấm **Submit new issue**.

Bot trả lời trong Issue khi xong.

## Cách 2 — dùng trang Xưởng (cần token, tiện trên máy tính)

Mở **https://huuducbkb.github.io/game-hong-duc-lam/xuong-am/** — ở đó có prompt cho
từng cảnh, ô nghe thử, và nút gửi.

## Cách 3 — thả tay vào thư mục (ĐÃ ĐÓNG)

Không dùng nữa. Mỗi lần thả file là một lần lưu chứa file thô; xoá ở lần sau không
xoá được bản trong lịch sử. Dùng Cách 1.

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
