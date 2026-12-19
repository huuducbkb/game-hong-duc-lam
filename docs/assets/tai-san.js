// Gốc tài nguyên nặng: ảnh cảnh, video, tiếng.
// Rỗng = tải cùng trang (GitHub Pages). Khi đã đẩy lên Hugging Face thì đặt:
//   https://huggingface.co/datasets/<tài khoản>/hong-duc-tu-tien-assets/resolve/main/
// tools/ban-giao/day_len_hf.py --goc <url> ghi đúng dòng dưới đây, các trang sinh ra
// (Xưởng ảnh, Xưởng âm thanh, Xưởng video) đọc lại giá trị này lúc dựng trang.
window.TAI_SAN_GOC = "https://huggingface.co/datasets/namvung777/hong-duc-tu-tien-assets/resolve/main/";

// "../assets/scene/x.jpg" -> "<gốc>scene/x.jpg"; gốc rỗng thì giữ nguyên.
// Nhận cả đường dẫn đã có gốc (gọi hai lần không sao).
window.taiSan = function (duong) {
  var g = window.TAI_SAN_GOC;
  var s = String(duong || "");
  if (!g || s.indexOf(g) === 0) return s;
  var i = s.indexOf("assets/");
  if (i < 0) return s;
  return g + s.slice(i + "assets/".length);
};
