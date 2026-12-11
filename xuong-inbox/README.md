# 📥 Hộp nhận ảnh Xưởng

> **Cách chính (từ 2026-12-11): mở trang Xưởng ảnh, chạm ô 📤 ở thẻ ảnh, chọn ảnh.**
> Trang tự nén và đẩy lên nhánh tạm; bot xử lý rồi chỉ lưu bản cuối vào `docs/assets/`.
> Cần token GitHub (quyền Contents: Read and write), dán một lần ở mục 🔑.

## Cách 1 — trang Xưởng (một chạm)
1. Mở https://huuducbkb.github.io/game-hong-duc-lam/xuong/
2. Dán token ở mục **🔑 Kết nối GitHub** (một lần).
3. Chạm **📤 Chạm để chọn ảnh** dưới đúng prompt, chọn ảnh trong thư viện.

Gửi nhiều ảnh: dùng nút **📤 Gửi ảnh cho CẢ NHÓM**, chọn ảnh đúng thứ tự mã.

### Cách 2 — dán ảnh vào Issue (dự phòng, không cần token)
1. Mở [trang tạo Issue](https://github.com/huuducbkb/game-hong-duc-lam/issues/new).
2. Tiêu đề bất kỳ, **kéo tất cả ảnh vào ô nội dung** rồi bấm **Submit new issue**.
3. Gắn nhãn `xuong-anh` cho Issue (nếu có).

Hệ thống tự nhận diện ảnh nào ở đâu rồi trả lời trong Issue.

### Cách 3 — thả tay vào thư mục này (ĐÃ ĐÓNG)
Không dùng nữa. Mỗi lần thả file là một lần lưu chứa file thô; xoá ở lần sau
không xoá được bản trong lịch sử.

## Hệ thống làm gì sau đó
1. Nhận diện mỗi ảnh ứng với prompt nào (theo tên file → thư mục → AI).
2. Nén ảnh và chỉ lưu bản cuối vào `docs/assets/`.
3. Ghép ảnh vào đúng đoạn trong Chương 1.
4. Cập nhật thư viện ảnh + dựng lại Xưởng + deploy web.

Ảnh nào AI không chắc sẽ **để lại** và báo trong Issue để bạn xác nhận.
