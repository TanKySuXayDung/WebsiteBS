/* =====================================================================
   APP.JS — FILE NẠP CHUNG (mỗi trang chỉ cần 1 dòng <script src="js/app.js">)
   ---------------------------------------------------------------------
   👉 Thêm file JS mới: thêm tên file vào mảng FILES (theo đúng thứ tự).
   👉 Bỏ một file: xóa/comment dòng đó.
   ===================================================================== */

const FILES = [
  // Cấu hình (sửa nội dung ở đây)
  "js/config/menu.js",
  "js/config/contact.js",

  // Dữ liệu danh sách (mỗi nhóm 1 file)
  "data/du-an.js",
  "data/phan-mem.js",
  "data/bsvn-modules.js",
  "data/cde.js",
  "data/bimgis-du-an.js",
  "data/nhan-su.js",
  "data/thu-vien.js",
  "data/tin-tuc.js",
  "data/doi-tac.js",

  // Thành phần giao diện
  "js/components/header.js",
  "js/components/footer.js",
  "js/components/list.js",
  "js/components/carousel.js",
  "js/components/contact-form.js",
  "js/components/tabs.js",
  "js/components/bsvn-modules-table.js",
  "js/components/software-detail.js",
  "js/components/cde-page.js",
  "js/components/bimgis-page.js",
  "js/components/team-list.js",
  "js/components/project-detail.js",
  "js/components/library-page.js",
  "js/components/news-detail.js",
  "js/components/reveal.js",
  "js/components/hero-net.js",
];

/* ---- Không cần sửa phần dưới ---- */
window.DATA = window.DATA || {};
window.SITE_ROOT = new URL("..", document.currentScript.src).href;   // thư mục gốc website

window.IS_LOCAL_HOST = (() => {
  const h = location.hostname;
  return location.protocol === "file:" || h === "127.0.0.1" || h === "localhost" || !h;
})();

// Trên web thật (bimtechvn.com / GitHub Pages): tự làm sạch đuôi .html trên thanh địa chỉ
if (!window.IS_LOCAL_HOST && /\.html$/i.test(location.pathname)) {
  const cleanPath = location.pathname
    .replace(/\/index\.html$/i, "/")
    .replace(/\.html$/i, "");
  try {
    history.replaceState(null, "", cleanPath + location.search + location.hash);
  } catch (_e) {}
}

window.siteUrl = (href) => {
  if (!href || /^(https?:|mailto:|tel:|#|data:)/i.test(href)) return href;
  let full = window.SITE_ROOT + href;
  if (!window.IS_LOCAL_HOST) {
    full = full
      .replace(/\/index\.html(?=$|[?#])/i, "/")
      .replace(/\.html(?=$|[?#])/i, "");
  }
  return full;
};

// Chế độ quản trị: tự bật trên localhost/127.0.0.1/file:, hoặc bật qua ?admin=1 / nút Quản trị ở cuối trang
window.isAdminMode = (toggle) => {
  try {
    const qp = new URLSearchParams(location.search);
    if (qp.get("admin") === "1") localStorage.setItem("bsvnAdmin", "1");
    else if (qp.get("admin") === "0") localStorage.removeItem("bsvnAdmin");
    if (typeof toggle === "boolean") {
      if (toggle) localStorage.setItem("bsvnAdmin", "1");
      else localStorage.removeItem("bsvnAdmin");
    }
    return window.IS_LOCAL_HOST || localStorage.getItem("bsvnAdmin") === "1";
  } catch (e) {
    return window.IS_LOCAL_HOST;
  }
};

// Chạy hàm khi trang đã tải xong HTML (dùng trong các component)
window.onReady = (fn) =>
  document.readyState === "loading" ? document.addEventListener("DOMContentLoaded", fn) : fn();

FILES.forEach((f) => {
  const s = document.createElement("script");
  s.src = window.SITE_ROOT + f;
  s.async = false;               // giữ đúng thứ tự nạp
  document.head.appendChild(s);
});
