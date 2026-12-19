# QUY TRÌNH GIAO TIẾP & PHỐI HỢP: GEMINI ↔ OPENHANDS

Mục tiêu:
1. Hai AI (**Gemini** và **OpenHands**) không bao giờ làm trùng việc đã xong.
2. Sếp luôn biết ngay **AI đang chạy ở đâu** (máy chủ riêng của OpenHands chưa đẩy lên GitHub, sandbox của Gemini, hay đã lên GitHub `main`).
3. Phối hợp mượt vụ **Ảnh và Video**: Gemini xem hiểu được **cả ảnh lẫn video**, còn OpenHands chỉ xem hiểu được **ảnh tĩnh**.

## 1. Nhãn báo NƠI ĐANG CHẠY (BẮT BUỘC ở đầu & cuối mỗi báo cáo)

Mỗi khi báo cáo xong việc hoặc đang làm dở, AI **bắt buộc** ghi rõ 1 trong 3 nhãn sau ngay dòng đầu:

| Nhãn | Ý nghĩa | Sếp hiểu nhanh là |
| :--- | :--- | :--- |
| `[SERVER-OPENHANDS · CHƯA PUSH]` | OpenHands đã sửa file trên máy chủ riêng của nó, **chưa commit/push lên GitHub** | Trên web/GitHub **chưa có** thay đổi này! |
| `[GITHUB-MAIN · ĐÃ PUSH <hash>]` | Đã commit và push thẳng lên nhánh `main` của GitHub | Đã lên kho chính thức, xem/chơi thật được (kèm mã commit 7 ký tự) |
| `[SANDBOX-GEMINI · FILE BÀN GIAO]` | Gemini xuất file hoàn chỉnh để sếp/OpenHands chép vào repo | Cần đưa file vào repo và push thì GitHub mới cập nhật |

### Mẫu báo cáo chuẩn cuối mỗi phiên (chép dán trực tiếp)
```text
📍 Nơi đang chạy: [SERVER-OPENHANDS · CHƯA PUSH] (hoặc [GITHUB-MAIN · ĐÃ PUSH abc1234])
🌿 Nhánh: main | Thời gian: YYYY-MM-DD HH:MM (GMT+7)
📋 Mã việc: <ID trong TRANG-THAI-DU-AN.md>
✅ Trạng thái: XONG — ĐÃ LÊN GITHUB / XONG — CHỜ PUSH / ĐANG LÀM DỞ / CHỜ GEMINI XEM VIDEO
📂 File đã sửa: ...
⏸ Đang dừng ở đâu (nếu dở): ...
➡️ Bước tiếp theo: ...
```

## 2. Bộ 5 trạng thái chuẩn trong `tai-lieu/TRANG-THAI-DU-AN.md`

- `CHỜ`: Chưa ai nhận làm.
- `ĐANG LÀM`: Có AI đang làm (ghi rõ tên AI + nơi chạy).
- `CHỜ GEMINI XEM VIDEO`: Việc liên quan tới video, OpenHands **dừng lại chuyển qua Gemini**.
- `XONG — CHỜ PUSH`: Đã sửa xong trên server/sandbox nhưng **chưa lên GitHub `main`**.
- `XONG — ĐÃ LÊN GITHUB`: Đã commit & push lên GitHub `main` (kèm hash commit). **AI khác không được làm lại mục này trừ khi sếp ra lệnh mở lại.**

## 3. Quy trình phối hợp Ảnh & Video (Giải quyết điểm yếu của OpenHands)

- **Với ảnh tĩnh (`.jpg`, `.png`, `.webp`):** Cả Gemini và OpenHands đều đọc hiểu được → ai nhận việc đó thì tự kiểm tra và sửa.
- **Với video (`.mp4`, `.webm`, preview xưởng video):**
  1. **OpenHands KHÔNG tự đoán nội dung video.** Khi gặp việc cần xem lỗi hình/tiếng/nhịp/phụ đề của video, OpenHands ghi mục đó vào `tai-lieu/TRANG-THAI-DU-AN.md` với trạng thái `CHỜ GEMINI XEM VIDEO`, kèm **đường dẫn file video** và **câu hỏi cần kiểm tra**.
  2. Sếp mở **Gemini** và bảo *"xem các việc CHỜ GEMINI XEM VIDEO"*.
  3. **Gemini** xem video, ghi lại thật cụ thể ngay vào bảng:
     - **Mốc giây** bị lỗi (ví dụ `00:04 – 00:07`).
     - **Mô tả lỗi rõ ràng** (hình méo, lệch miệng, chớp khung, sai ánh sáng, mất tiếng…).
     - **Hướng dẫn sửa cụ thể** (hoặc prompt tạo lại) + trích ảnh tĩnh khung lỗi nếu cần OpenHands đối chiếu trực tiếp.
     - Đổi trạng thái thành `CHỜ` (giao `OpenHands`) để OpenHands vào sửa bằng hướng dẫn chữ/ảnh mà **không cần xem video**.

## 4. Quy tắc chống đụng nhau & chống làm trùng (dán vào đầu `AGENTS.md`)

```markdown
## QUY TẮC BÀN GIAO GEMINI ↔ OPENHANDS (BẮT BUỘC)
1. **Đầu phiên:** Đọc `tai-lieu/TRANG-THAI-DU-AN.md` trước khi làm bất kỳ việc gì. Việc nào đang ghi `XONG — ĐÃ LÊN GITHUB` thì TUYỆT ĐỐI không làm lại trừ khi sếp yêu cầu.
2. **Báo nơi đang chạy:** Mọi câu trả lời có sửa file phải mở đầu bằng 1 trong 3 nhãn:
   - `[SERVER-OPENHANDS · CHƯA PUSH]`
   - `[GITHUB-MAIN · ĐÃ PUSH <hash>]`
   - `[SANDBOX-GEMINI · FILE BÀN GIAO]`
3. **Không tự xoá file:** Muốn xoá file phải hỏi sếp và ghi rõ 3 ý: file đó là gì, chức năng gì, xoá có ảnh hưởng game không. Tuyệt đối cấm xoá 6 đường dẫn bảo vệ trong `BAN-DO-DU-AN.md`.
4. **Cốt truyện:** Đã bỏ hoàn toàn **Hệ Thống** khỏi cốt truyện (chốt 2026-12-19). Ngôi kể thống nhất ngôi thứ nhất (`Ta`).
5. **Phân vai Video:** OpenHands không hiểu video → gắn `CHỜ GEMINI XEM VIDEO` trong `TRANG-THAI-DU-AN.md` và dừng ở đó.
6. **Cuối phiên:** Cập nhật lại `tai-lieu/TRANG-THAI-DU-AN.md` và ghi rõ: đã xong gì, đang dừng ở đâu, đã push GitHub chưa.
```

## 5. Xử lý khi hết token hoặc mất quyền truy cập GitHub

Để **không bao giờ mất công làm lại từ đầu** khi Gemini hoặc OpenHands hết token giữa chừng, hay Gemini bị chặn quyền vào GitHub:

1. **Chốt tiến độ theo chặng nhỏ (Checkpoint):**
   - Không đợi xong cả chương lớn mới lưu. Cứ xong **1 chặng nhỏ** (ví dụ 10 đoạn, 1 file, hoặc 1 lượt kiểm tra lỗi), AI phải cập nhật ngay vào `tai-lieu/TRANG-THAI-DU-AN.md` với trạng thái `ĐANG LÀM DỞ`, kèm đủ 3 dòng:
     - **Đã xong tới đâu:** (ví dụ `c1_p01 → c1_p15`)
     - **File đã xuất/sửa:** (kèm nhãn nơi chạy)
     - **Đoạn/việc kế tiếp phải làm:** (ví dụ `c1_p16 → c1_p29`)
2. **Khi Gemini không vào được GitHub → chuyển sang chế độ "đưa tận tay":**
   - OpenHands (có sẵn code trên máy chủ) gom đúng đoạn/file cần xử lý (hoặc file ảnh/video cần soi) thành 1 file nhỏ để sếp thả thẳng vào chat Gemini.
   - Gemini biên tập/kiểm tra xong, xuất file hoàn chỉnh (`[SANDBOX-GEMINI · FILE BÀN GIAO]`) để sếp đưa ngược lại cho OpenHands chép vào repo, chạy đồng bộ và push lên GitHub `main`.
3. **Khi hết token ở khung chat cũ:**
   - Mở khung chat Gemini mới, thả `tai-lieu/TRANG-THAI-DU-AN.md` (bản mới nhất) vào — không cần kể lại toàn bộ lịch sử cũ.
4. **Câu lệnh "cứu hộ" copy-paste gửi cho AI tiếp nhận:**
```text
Đọc tai-lieu/TRANG-THAI-DU-AN.md và nhật ký gần nhất.
Việc trước bị dừng giữa chừng do hết token / mất quyền GitHub.
Hãy báo rõ bạn đang chạy ở đâu ([SERVER-OPENHANDS · CHƯA PUSH] / [GITHUB-MAIN · ĐÃ PUSH <hash>] / [SANDBOX-GEMINI · FILE BÀN GIAO]),
không làm lại các mục đã ghi XONG, và tiếp tục đúng ngay tại mục ĐANG LÀM DỞ.
```
