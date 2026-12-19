/* ================= tiện ích ================= */
function cpText(id, btn){
  const t = document.getElementById(id);
  if(!t) return;
  const chu = t.value;
  const xong = () => {
    const cu = btn.textContent;
    btn.textContent = '✅ Đã copy';
    setTimeout(() => btn.textContent = cu, 1600);
  };
  if(navigator.clipboard && navigator.clipboard.writeText){
    navigator.clipboard.writeText(chu).then(xong).catch(() => chon(t, xong));
  } else chon(t, xong);
}
function chon(t, xong){
  t.removeAttribute('readonly'); t.select(); t.setSelectionRange(0, 999999);
  try{ document.execCommand('copy'); xong(); }catch(e){}
  t.setAttribute('readonly','');
}
/* Copy một chuỗi rời (từ khoá tiếng Anh) — không có textarea để chọn. */
function cpChu(btn, chu){
  const xong = () => {
    const cu = btn.textContent;
    btn.classList.add('da');
    btn.textContent = '✅ ' + cu;
    setTimeout(() => { btn.textContent = cu; btn.classList.remove('da'); }, 1500);
  };
  if(navigator.clipboard && navigator.clipboard.writeText){
    navigator.clipboard.writeText(chu).then(xong).catch(() => {});
    return;
  }
  // Safari cũ: tạo vùng chọn tạm
  const t = document.createElement('textarea');
  t.value = chu; t.style.position = 'fixed'; t.style.opacity = '0';
  document.body.appendChild(t); t.select();
  try{ document.execCommand('copy'); xong(); }catch(e){}
  document.body.removeChild(t);
}
function taiTxt(id, ten){
  const t = document.getElementById(id);
  if(!t) return;
  const b = new Blob([t.value], {type:'text/plain;charset=utf-8'});
  const a = document.createElement('a');
  a.href = URL.createObjectURL(b); a.download = ten; a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 4000);
}

/* ================= GitHub ================= */
const GH_REPO = '__REPO__';
const GH_BRANCH = 'main';
const GH_LS = 'hdttl_gh_token';
const AM_DIR = '__DIR__';

// Bản thu KHÔNG nằm trong repo nữa: đã đẩy lên Hugging Face (xem .gitignore), nên
// `assets/am/<file>` trên Pages trả 404 — đó là lý do các thẻ "đã có" vẫn báo lỗi.
// Mọi đường dẫn phải đi qua danh mục `assets/am/danh-sach.json` + taiSan().
let AM_DS = null;

function duongAm(file, moi){
  const ma = String(file || '').replace(/\.mp3$/i, '');
  const muc = AM_DS && AM_DS[ma];
  const ten = (muc && muc.file) || file;
  const goc = window.taiSan ? window.taiSan('assets/am/' + ten) : ('../' + AM_DIR + ten);
  const u = new URL(goc, location.href);
  // ?v= là mã băm nội dung: đổi bản là đổi URL, không phải phá bộ nhớ đệm.
  u.searchParams.set('v', moi ? Date.now() : ((muc && muc.v) || Date.now()));
  return u.href;
}

async function napDanhSachAm(){
  try{
    const r = await fetch('../' + AM_DIR + 'danh-sach.json?v=' + Date.now(), {cache:'no-store'});
    if(r.ok) AM_DS = await r.json();
  }catch(e){ /* mất mạng: coi như chưa có danh mục */ }
  if(!AM_DS) AM_DS = {};
  apDungAm();
}

// Trạng thái thẻ lấy từ DANH MỤC, không tin dấu "đã có" đóng cứng lúc sinh trang:
// bản thu có thể đã chuyển lên kho, hoặc chưa từng tồn tại (26 cảnh như vậy).
function apDungAm(){
  document.querySelectorAll('article.canh[data-file]').forEach(the => {
    const file = the.dataset.file;
    const ma = String(file || '').replace(/\.mp3$/i, '');
    const co = !!(AM_DS && AM_DS[ma]);
    const audio = the.querySelector('[data-audio]');
    const chua = the.querySelector('[data-chua]');
    const nhan = the.querySelector('[data-badge]');
    if(audio){
      if(co){ audio.src = duongAm(file); audio.hidden = false; }
      else { audio.removeAttribute('src'); audio.hidden = true; }
    }
    if(chua){
      chua.hidden = co;
      if(!co) chua.textContent = '⬜ Chưa có tiếng — cảnh này đang im. Gửi file ở dưới để thêm.';
    }
    if(nhan){
      nhan.className = co ? 'badge chac' : 'badge thieu';
      nhan.textContent = co ? '✅ đã có' : '⬜ chưa có';
    }
    the.dataset.co = co ? '1' : '0';
    the.classList.toggle('done', co);
  });
}

function ghToken(){ return localStorage.getItem(GH_LS) || ''; }

function ghHienTT(el, loai, html){
  if(!el) return;
  el.hidden = false;
  el.innerHTML = `<span class="${loai}">${html}</span>`;
}

async function ghLuuToken(){
  const inp = document.getElementById('gh-token');
  const tt = document.getElementById('gh-tt');
  // Ô token luôn trống sau khi tải lại (trình duyệt xoá ô password), nên nếu
  // người dùng bấm Lưu mà không dán gì thì kiểm tra lại token đã lưu.
  const t = (inp.value || '').trim() || ghToken();
  if(!t){ ghHienTT(tt,'warn','⚠️ Chưa dán token.'); return; }
  ghHienTT(tt,'muted','Đang kiểm tra token…');
  try{
    const r = await fetch(`https://api.github.com/repos/${GH_REPO}`, {
      headers:{'Authorization':`Bearer ${t}`,'Accept':'application/vnd.github+json'}});
    if(!r.ok){
      ghHienTT(tt,'warn',`⚠️ Token không dùng được (HTTP ${r.status}). Kiểm tra quyền Contents: Read and write.`);
      return;
    }
    const j = await r.json();
    if(j.permissions && j.permissions.push === false){
      ghHienTT(tt,'warn','⚠️ Token chưa có quyền ghi (cần Contents: Read and write).');
      return;
    }
    localStorage.setItem(GH_LS, t);
    ghHienTT(tt,'ok',`✅ Đã kết nối <b>${j.full_name}</b>.`);
  }catch(e){ ghHienTT(tt,'warn',`⚠️ Lỗi kết nối: ${e}`); }
}

function ghQuenToken(){
  localStorage.removeItem(GH_LS);
  const i = document.getElementById('gh-token'); if(i) i.value = '';
  ghHienTT(document.getElementById('gh-tt'),'muted','Đã quên token trong trình duyệt này.');
}

function blobB64(blob){
  return new Promise((res, rej) => {
    const r = new FileReader();
    r.onload = () => res(r.result.split(',')[1]);
    r.onerror = () => rej(new Error('đọc file lỗi'));
    r.readAsDataURL(blob);
  });
}

/* ===== trích tiếng từ video, ngay trong trình duyệt =====
   Video không bao giờ được gửi lên: trình duyệt đọc luồng tiếng, ghi ra WAV,
   rồi chỉ file WAV đó được đẩy vào inbox. Bot nén WAV thành mp3 như mọi file
   khác. Nhờ vậy repo không phải chứa video, kể cả trong lịch sử git.

   decodeAudioData đọc thẳng được tiếng trong mp4/mov — đã đo thật trên WebKit
   (nhân Safari của iPhone): cả .mp4 và .mov đều ra đúng số giây. Không cần
   thẻ <video> cũng không cần MediaRecorder. */
const DUOI_VIDEO = ['mp4','mov','m4v','webm','mkv','avi','3gp','mpg','mpeg','wmv'];
const GIAY_LAY = 12;        // phải khớp GIAY_LAY trong tools/xuong/xu_ly_am.py
const TRAN_VIDEO_MB = 5;    // video lớn hơn mức này thì giải mã trên điện thoại quá chậm

function laVideo(f){
  const ten = (f.name || '').toLowerCase();
  const duoi = ten.split('.').pop();
  if(DUOI_VIDEO.includes(duoi)) return true;
  // MIME trên iPhone hay để trống hoặc "application/octet-stream", nên đuôi
  // file là dấu hiệu đáng tin hơn.
  return /^video\//.test(f.type || '');
}

/* Nén AudioBuffer thành mp3 bằng lamejs (nhúng sẵn ở lamejs.js). Gửi mp3 thay
   vì WAV là cố ý: WAV 12 giây là 2 MB, base64 thành 2,7 MB, và mọi file đẩy
   vào inbox đều nằm vĩnh viễn trong lịch sử git. 43 cảnh như vậy là 29 MB;
   mp3 96 kbps chỉ 8 MB. Hạ xuống 22 kHz mono vì tiếng môi trường không có
   thông tin gì ở tần số cao, mà bot cũng nén về 96 kbps.
   WebKit không có MediaRecorder nên không dùng cách đó được. */
function mp3TuBuffer(buf){
  if(typeof lamejs === 'undefined'){
    throw new Error('Thiếu bộ nén mp3. Tải lại trang rồi thử lại.');
  }
  const sr = 22050;
  const kenh = Math.min(2, buf.numberOfChannels);
  // Trộn về mono: tiếng môi trường không cần stereo, mà mono rẻ hơn một nửa.
  const n = Math.max(1, Math.round(buf.length * sr / buf.sampleRate));
  const pcm = new Int16Array(n);
  const duLieu = [];
  for(let c=0;c<kenh;c++) duLieu.push(buf.getChannelData(c));
  const buoc = buf.sampleRate / sr;
  for(let i=0;i<n;i++){
    const viTri = i * buoc;
    const j = Math.floor(viTri);
    const le = viTri - j;
    let v = 0;
    for(let c=0;c<kenh;c++){
      const a = duLieu[c][j] || 0;
      const b = duLieu[c][j+1] !== undefined ? duLieu[c][j+1] : a;
      v += a + (b - a) * le;
    }
    v = Math.max(-1, Math.min(1, v / kenh));
    pcm[i] = v < 0 ? v * 0x8000 : v * 0x7fff;
  }
  const enc = new lamejs.Mp3Encoder(1, sr, 96);
  const phan = [];
  for(let i=0;i<n;i+=1152){
    const ra = enc.encodeBuffer(pcm.subarray(i, Math.min(i+1152, n)));
    if(ra.length) phan.push(new Int8Array(ra));
  }
  const cuoi = enc.flush();
  if(cuoi.length) phan.push(new Int8Array(cuoi));
  return new Blob(phan, {type:'audio/mpeg'});
}

/* Trả về {blob, ten, giay}. Chỉ lấy GIAY_LAY giây đầu, đúng như bot vẫn làm. */
async function tiengTuVideo(f, giayLay){
  const ab = await f.arrayBuffer();
  const Ctx = window.AudioContext || window.webkitAudioContext;
  if(!Ctx) throw new Error('Trình duyệt này không đọc được tiếng trong video.');
  const ctx = new Ctx();
  let buf;
  try{
    buf = await new Promise((res, rej) => ctx.decodeAudioData(ab, res, rej));
  }catch(e){
    throw new Error('Không đọc được tiếng trong video này. Video có thể không '
      + 'có tiếng, hoặc dùng định dạng máy này không hỗ trợ.');
  }
  if(!buf || !buf.length) throw new Error('Video này không có luồng tiếng.');
  const can = Math.min(buf.length, Math.round(buf.sampleRate * giayLay));
  const cat = ctx.createBuffer(buf.numberOfChannels, can, buf.sampleRate);
  for(let c=0;c<buf.numberOfChannels;c++){
    cat.copyToChannel(buf.getChannelData(c).subarray(0, can), c);
  }
  const ten = (f.name || 'video').replace(/\.[^.]+$/, '') + '.mp3';
  return {blob: mp3TuBuffer(cat), ten, giay: can / buf.sampleRate};
}

async function ghLaySha(duong){
  const r = await fetch(
    `https://api.github.com/repos/${GH_REPO}/contents/${duong}?ref=${GH_BRANCH}`,
    {headers:{'Authorization':`Bearer ${ghToken()}`,'Accept':'application/vnd.github+json'}});
  if(r.status === 200){ const j = await r.json(); return j.sha || null; }
  return null;
}

// File y hệt bản đã nằm trong hộp nhận thì đừng gửi lại: GitHub nhận nhưng tạo
// commit rỗng, không đổi file nào, workflow không chạy (lọc theo đường dẫn) và
// trang báo xong trong khi tiếng vẫn là bản cũ. Đúng cái làm người dùng tưởng
// đã cập nhật mà nghe không đổi.
async function tepYHetTrenGithub(duong, bamMoi){
  try{
    const r = await fetch(
      `https://api.github.com/repos/${GH_REPO}/contents/${duong}?ref=${GH_BRANCH}`,
      {headers:{'Authorization':`Bearer ${ghToken()}`,'Accept':'application/vnd.github.raw'}});
    if(!r.ok) return false;
    const buf = await r.arrayBuffer();
    const h = await crypto.subtle.digest('SHA-256', buf);
    const bam = [...new Uint8Array(h)].map(x => x.toString(16).padStart(2,'0')).join('').slice(0,8);
    return bam === bamMoi;
  }catch(e){ return false; }
}

async function bamTep(f){
  const buf = await f.arrayBuffer();
  const h = await crypto.subtle.digest('SHA-256', buf);
  return [...new Uint8Array(h)].map(x => x.toString(16).padStart(2,'0')).join('').slice(0,8);
}

/* ================= kiểm tra / gửi ================= */
// Mã băm nội dung file, 8 ký tự đầu — cùng cách ghi_danh_sach_am.py tính `v`.
async function bamNoiDung(duong){
  const r = await fetch(duong, {cache:'no-store'});
  if(!r.ok) return {ok:false, status:r.status};
  const buf = await r.arrayBuffer();
  const h = await crypto.subtle.digest('SHA-256', buf);
  const hex = [...new Uint8Array(h)].map(x => x.toString(16).padStart(2,'0')).join('');
  return {ok:true, bam:hex.slice(0,8), bytes:buf.byteLength};
}

// Bản đang có trên trang lúc này, rỗng nếu chưa có file.
async function bamHienTai(hop){
  try{
    const kq = await bamNoiDung(duongAm(hop.dataset.file, true));
    return kq.ok ? kq.bam : '';
  }catch(e){ return ''; }
}

async function kiemTraMot(hop, banTruoc){
  const file = hop.dataset.file;
  const tt = hop.querySelector('[data-tt]');
  const nut = hop.querySelector('[data-kiem]');
  const the = hop.closest('article');
  const oNghe = the.querySelector('[data-nghe]');
  const audio = oNghe.querySelector('[data-audio]');
  const chua = oNghe.querySelector('[data-chua]');
  if(nut) nut.classList.add('dang');
  try{
    // Tải thật file rồi băm nội dung. Trước đây chỉ hỏi HEAD "file có tồn tại
    // không": file cũ vẫn nằm đó nên lần nào cũng báo "đã có", kể cả khi bản
    // vừa gửi chưa hề lên trang — đúng cái làm người dùng tưởng đã xong mà
    // nghe vẫn ra tiếng cũ.
    // ?v= đổi mỗi lần: GitHub Pages giữ file 10 phút, không có mã này thì đọc
    // phải bản cũ trong bộ nhớ đệm.
    const duong = duongAm(file, true);
    const kq = await bamNoiDung(duong);
    if(!kq.ok){
      if(kq.status === 403){
        ghHienTT(tt,'warn','⚠️ Trang chưa cho xem file này. Chờ ~1–2 phút rồi bấm lại.');
        return {co:null};
      }
      audio.hidden = true; audio.removeAttribute('src');
      chua.hidden = false;
      ghHienTT(tt,'muted','⬜ Chưa thấy trên trang. Bot cần ~1–2 phút sau khi gửi; chờ rồi bấm 🔄 Kiểm tra lại.');
      return {co:false};
    }
    audio.src = duong;
    audio.hidden = false;
    chua.hidden = true;
    the.classList.add('done');
    the.dataset.co = '1';
    const nh = the.querySelector('[data-badge]');
    if(nh){ nh.className = 'badge chac'; nh.textContent = '✅ đã có'; }

    const kb = Math.round(kq.bytes / 1024);
    // Gửi xong thì theo dõi: chỉ báo xong khi bản trên trang KHÁC bản lúc bấm
    // gửi. Không có mốc so sánh thì không thể biết bản mới đã lên hay chưa.
    if(banTruoc){
      if(banTruoc === kq.bam){
        ghHienTT(tt,'warn',`⚠️ Vẫn là bản cũ (${kq.bam}). Bot chưa xử lý xong hoặc chưa đưa lên trang. `
          + 'Chờ ~1–2 phút rồi bấm 🔄 Kiểm tra lại.');
        return {co:true, moi:false};
      }
      ghHienTT(tt,'ok',`🎉 Bản mới đã lên trang (${banTruoc} → ${kq.bam}, ${kb} KB). Bấm ▶ để nghe.`);
      return {co:true, moi:true};
    }
    // Bấm kiểm tra tự do: nói đúng bản đang phát, không phán bừa là "đã xong".
    const laBaked = kq.bam === (the.dataset.ban || '');
    ghHienTT(tt, laBaked ? 'ok' : 'warn',
      `Đang phát bản ${kq.bam} · ${kb} KB.`
      + (laBaked ? '' : ' Khác bản ghi lúc tạo trang — tải lại trang để thấy trạng thái mới.'));
    return {co:true, moi:false, bam:kq.bam};
  }catch(e){
    ghHienTT(tt,'warn',`⚠️ Không kiểm tra được: ${e}`);
    return {co:null};
  }finally{
    if(nut) nut.classList.remove('dang');
  }
}

async function theoDoi(hop, banTruoc){
  const tt = hop.querySelector('[data-tt]');
  const SO_LAN = 20;
  for(let lan = 1; lan <= SO_LAN; lan++){
    await new Promise(r => setTimeout(r, 15000));
    const kq = await kiemTraMot(hop, banTruoc);
    // Chỉ dừng khi bản trên trang THẬT SỰ khác bản trước khi gửi. Trước đây
    // dừng ngay khi thấy file tồn tại, nên báo "đã lên trang" trong khi vẫn
    // là tiếng cũ.
    if(kq.co && kq.moi) return;
    if(kq.co === null) return;
    if(lan < SO_LAN) ghHienTT(tt,'muted',
      `⏳ Bot đang xử lý… (lần ${lan}/${SO_LAN}, chừng ${Math.ceil(lan * 15 / 60)} phút). Cứ để trang mở.`);
  }
  // Hết lượt chờ thì hỏi thẳng repo: bot đã commit chưa? Câu trả lời tách được
  // "bot chưa xong" với "bot xong rồi nhưng trang chưa deploy" — hai bệnh khác
  // nhau, trước đây gộp làm một nên người dùng tưởng lần gửi hỏng.
  // Bản thu không còn trong repo nên hỏi thẳng danh mục: mã này đã có `v` khác
  // bản lúc bấm gửi nghĩa là bot đã xử lý xong và đã đẩy lên kho.
  let daCommit = null;
  try{
    const r = await fetch('../' + AM_DIR + 'danh-sach.json?v=' + Date.now(), {cache:'no-store'});
    if(r.ok){
      const ds = await r.json();
      const muc = ds && ds[hop.dataset.ma];
      daCommit = !!muc && muc.v !== banTruoc;
    }
  }catch(e){ /* không kết luận được */ }
  ghHienTT(tt,'warn', daCommit === true
    ? '⚠️ Bot đã xử lý xong nhưng bản trên trang chưa đổi (kho/CDN chậm). '
      + 'Chờ 1–2 phút rồi bấm 🔄 Kiểm tra.'
    : '⏳ Lâu hơn thường lệ, bot chưa đưa bản mới lên. Bấm 🔄 Kiểm tra để thử lại, '
      + 'hoặc mở tab Xem trước để biết bot chạy tới đâu.');
}

async function guiMot(hop){
  const ma = hop.dataset.ma;
  const tt = hop.querySelector('[data-tt]');
  const nut = hop.querySelector('[data-gui-kt]');
  const f = hop._tep;
  if(!f){
    ghHienTT(tt,'warn','⚠️ Chạm ô chọn file ở trên trước, rồi bấm Gửi.');
    return;
  }
  if(!ghToken()){
    ghHienTT(tt,'warn','⚠️ Chưa kết nối GitHub. Dán token ở mục 🔑 phía trên rồi thử lại.');
    return;
  }
  if(nut) nut.disabled = true;
  try{
    const mb = f.size / 1024 / 1024;
    let blob, ten;
    if(laVideo(f)){
      if(mb > TRAN_VIDEO_MB){
        throw new Error(`Video ${mb.toFixed(1)} MB, quá trần ${TRAN_VIDEO_MB} MB. Cắt bớt video rồi chọn lại.`);
      }
      ghHienTT(tt,'muted','Đang trích tiếng từ video…');
      const kq = await tiengTuVideo(f, GIAY_LAY);
      blob = kq.blob; ten = ma + '.mp3';
    }else{
      if(mb > XG.TRAN_MB){
        throw new Error(`File ${mb.toFixed(1)} MB, quá trần ${XG.TRAN_MB} MB. Nén bớt rồi chọn lại.`);
      }
      blob = f; ten = ma + '.' + ((f.name.split('.').pop() || 'mp3').toLowerCase());
    }
    const banTruoc = await bamHienTai(hop);
    const nhanh = await XG.taoNhanh();
    await XG.guiAm(nhanh, blob, ma, ten, m => ghHienTT(tt,'muted',m));
    await XG.baoXong(nhanh, 'xuong-am-inbox');
    ghHienTT(tt,'muted','✅ Đã gửi. Bot cắt/nén rồi đưa vào game — đang theo dõi…');
    theoDoi(hop, banTruoc);
  }catch(e){
    ghHienTT(tt,'warn','⚠️ ' + (window.XG ? XG.loi(e) : (e.message || e)));
  }finally{
    if(nut) nut.disabled = false;
  }
}

/* ================= nối sự kiện + kiểm lúc mở ================= */
function chonFile(hop, f){
  const tt = hop.querySelector('[data-tt]');
  const nut = hop.querySelector('[data-gui-kt]');
  const vung = hop.querySelector('.tha-am');
  const chu = hop.querySelector('.tha-am-chu');
  const thanh = hop.querySelector('[data-thanh]');
  const ruot = hop.querySelector('[data-ruot]');
  if(!f){
    hop._tep = null;
    if(nut) nut.disabled = true;
    if(vung) vung.classList.remove('co-file');
    if(chu) chu.innerHTML = 'Chạm để chọn file gửi<small>tự nén và đưa lên</small>';
    if(thanh) thanh.hidden = true;
    return;
  }
  const mb = f.size / 1024 / 1024;
  hop._tep = f;
  if(nut) nut.disabled = false;
  if(vung) vung.classList.add('co-file');
  const vid = laVideo(f);
  if(chu) chu.innerHTML = `${f.name}<small>${mb.toFixed(1)} MB${vid ? ' — video, sẽ chỉ lấy tiếng' : ''} — bấm 📤 Gửi file này</small>`;
  if(thanh){ thanh.hidden = true; if(ruot) ruot.style.width = '0%'; }
  if(tt){
    if(vid && mb > TRAN_VIDEO_MB){
      ghHienTT(tt,'warn',`⚠️ Video ${mb.toFixed(1)} MB, quá trần ${TRAN_VIDEO_MB} MB. `
        + 'Cắt bớt video rồi chọn lại.');
    }else if(vid){
      ghHienTT(tt,'muted',`Đã chọn video ${mb.toFixed(1)} MB. Bấm 📤 Gửi file này — `
        + `trang tự trích tiếng, video gốc không lên kho.`);
    }else{
      ghHienTT(tt,'muted','Đã chọn file. Bấm 📤 Gửi file này để đưa lên.');
    }
  }
}

// Khôi phục trạng thái kết nối sau khi tải lại trang. Không có hàm này thì
// token vẫn nằm trong localStorage và việc gửi file vẫn chạy, nhưng ô token
// trống trơn nên người dùng tưởng đã mất và dán lại mỗi lần.
async function ghKhoiPhuc(){
  const inp = document.getElementById('gh-token');
  const tt = document.getElementById('gh-tt');
  const t = ghToken();
  if(!t) return;
  if(inp) inp.placeholder = 'Đã lưu token — để trống nếu không đổi';
  ghHienTT(tt,'muted','Đang kiểm tra token đã lưu…');
  try{
    const r = await fetch(`https://api.github.com/repos/${GH_REPO}`, {
      headers:{'Authorization':`Bearer ${t}`,'Accept':'application/vnd.github+json'}});
    if(!r.ok){
      ghHienTT(tt,'warn',`⚠️ Token đã lưu nhưng không dùng được (HTTP ${r.status}). `
        + 'Dán token mới rồi bấm Lưu, hoặc bấm Quên token.');
      return;
    }
    const j = await r.json();
    if(j.permissions && j.permissions.push === false){
      ghHienTT(tt,'warn','⚠️ Token đã lưu nhưng thiếu quyền ghi (cần Contents: Read and write).');
      return;
    }
    ghHienTT(tt,'ok',`✅ Đã kết nối <b>${j.full_name}</b> — token lưu trong trình duyệt này, không cần dán lại.`);
  }catch(e){
    // Mất mạng hoặc GitHub bị chặn: không xoá token, vì nó vẫn có thể dùng được.
    ghHienTT(tt,'warn','⚠️ Token vẫn đang lưu trong trình duyệt này, nhưng chưa '
      + 'kiểm tra được vì không gọi được GitHub. Cứ thử gửi file; nếu lỗi thì '
      + 'kiểm tra mạng rồi tải lại trang.');
  }
}

document.querySelectorAll('[data-gui]').forEach(hop => {
  const nut = hop.querySelector('[data-gui-kt]');
  const kiem = hop.querySelector('[data-kiem]');
  const inp = hop.querySelector('[data-chon]');
  if(nut) nut.addEventListener('click', () => guiMot(hop));
  if(kiem) kiem.addEventListener('click', () => kiemTraMot(hop));
  if(inp){
    inp.addEventListener('change', () => chonFile(hop, inp.files && inp.files[0]));
    // kéo-thả chỉ có ý nghĩa trên máy tính, nhưng thêm cũng không hại
    const vung = hop.querySelector('.tha-am');
    if(vung){
      vung.addEventListener('dragover', e => { e.preventDefault(); vung.classList.add('co-file'); });
      vung.addEventListener('dragleave', () => {
        if(!inp.files || !inp.files.length) vung.classList.remove('co-file'); });
      vung.addEventListener('drop', e => {
        e.preventDefault();
        if(e.dataTransfer && e.dataTransfer.files && e.dataTransfer.files.length){
          inp.files = e.dataTransfer.files;
          chonFile(hop, e.dataTransfer.files[0]);
        }
      });
    }
  }
  datNgheSan(hop);
});

// Cảnh đã có file thì trỏ thẳng vào file trong repo — không gọi GitHub API.
// Trước đây mỗi thẻ gọi API một lần, mở trang là 64 lượt, vượt hạn mức 60/giờ
// nên GitHub trả 403 và mọi cảnh hiện như chưa có tiếng.
function datNgheSan(hop){
  const the = hop.closest('article');
  if(!the) return;
  const ma = String(hop.dataset.file || '').replace(/\.mp3$/i, '');
  const co = !!(AM_DS && AM_DS[ma]);
  const oNghe = the.querySelector('[data-nghe]');
  if(!oNghe) return;
  const audio = oNghe.querySelector('[data-audio]');
  const chua = oNghe.querySelector('[data-chua]');
  if(co){
    if(audio){ audio.src = duongAm(hop.dataset.file); audio.hidden = false; }
    if(chua) chua.hidden = true;
  }else{
    if(audio){ audio.removeAttribute('src'); audio.hidden = true; }
    if(chua) chua.hidden = false;
  }
}

ghKhoiPhuc();
napDanhSachAm();
