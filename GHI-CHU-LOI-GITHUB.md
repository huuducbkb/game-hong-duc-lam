# Ghi chú lỗi GitHub

## 2026-12-28 — Sửa ảnh Tiểu nhị Thanh Âm quán

- Đọc tệp: tuyến raw ban đầu qua công cụ đọc trả 404. Khắc phục bằng cách đọc URL `raw.githubusercontent.com` trực tiếp trong trình duyệt, rồi đối chiếu diff và lịch sử trên GitHub.
- Sửa Hộp thư AI: lần dựng bản nháp đầu bị `SyntaxError: Invalid or unexpected token` do ký tự xuống dòng trong đoạn mã chèn. Khắc phục bằng `String.fromCharCode(10)`, kiểm tra bản nháp trong trình sửa, rồi commit và xác minh mục báo cáo trên main.
- Trình sửa `play.html` giữ trạng thái `Saving…` một lúc; không gửi lại. Lịch sử và diff xác nhận commit `0da9863` đã thành công.
