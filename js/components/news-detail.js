/* =====================================================================
   NEWS-DETAIL.JS — Thanh thêm tin tức quản trị + Trang chi tiết bài viết
   Hỗ trợ: ảnh đại diện, bộ sưu tập ảnh, video YouTube, nội dung bài viết
   và liên kết ngoài tùy chọn.
   ===================================================================== */

(function () {
  const url = window.siteUrl;
  const esc = (s) =>
    String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

  const isLocalHost = window.isAdminMode
    ? window.isAdminMode()
    : (location.hostname === "127.0.0.1" || location.hostname === "localhost" || location.protocol === "file:");

  const MANAGER_NEWS_URL = "http://127.0.0.1:8090/?tab=news";

  function extractYtId(raw) {
    if (window.extractYoutubeId) return window.extractYoutubeId(raw);
    const s = String(raw || "").trim();
    if (!s) return "";
    if (/^[a-zA-Z0-9_-]{11}$/.test(s)) return s;
    const m = s.match(/(?:v=|youtu\.be\/|embed\/|shorts\/|live\/)([a-zA-Z0-9_-]{11})/);
    return m ? m[1] : "";
  }

  function renderParagraphs(text) {
    const blocks = String(text || "")
      .split(/\n{2,}/)
      .map((p) => p.trim())
      .filter(Boolean);
    if (!blocks.length) return "";
    return blocks.map((block) => `<p>${esc(block).replace(/\n/g, "<br>")}</p>`).join("");
  }

  window.onReady(() => {
    const adminBar = document.getElementById("news-admin-bar");
    if (adminBar) {
      if (isLocalHost) {
        const count = (window.DATA.tinTuc || []).length;
        adminBar.hidden = false;
        adminBar.innerHTML = `
          <span><i class="far fa-newspaper" style="color:var(--primary)"></i> Đang có <strong>${count}</strong> bài viết &amp; tin tức (hỗ trợ Ảnh · Video · Nội dung)</span>
          <a class="btn btn-primary" href="${MANAGER_NEWS_URL}" target="_blank" rel="noopener">
            <i class="fas fa-plus"></i> Thêm Tin tức mới
          </a>`;
      } else {
        adminBar.hidden = true;
      }
    }

    const root = document.getElementById("news-detail-root");
    if (!root) return;

    const list = window.DATA.tinTuc || [];
    const params = new URLSearchParams(location.search);
    const id = params.get("id") || "";
    const item = list.find((x) => x.id === id) || list[0];

    if (!item) {
      root.innerHTML = `<section class="blk"><div class="container"><p class="empty">Không tìm thấy bài viết.</p><p><a class="btn btn-primary" href="${url("tin-tuc.html")}">Quay lại Tin tức</a></p></div></section>`;
      return;
    }

    document.title = `${item.tieuDe} | Tin tức BIMTechVN`;
    const ytId = extractYtId(item.youtube);
    const embedSrc = ytId ? `https://www.youtube.com/embed/${encodeURIComponent(ytId)}?rel=0` : "";
    const watchHref = ytId ? `https://www.youtube.com/watch?v=${encodeURIComponent(ytId)}` : "";

    const gallery = [];
    if (Array.isArray(item.hinhAnh)) {
      item.hinhAnh.forEach((src) => {
        if (src && !gallery.includes(src)) gallery.push(src);
      });
    }
    if (item.anh && !gallery.includes(item.anh)) gallery.unshift(item.anh);

    const bodyText = item.noiDung || item.gioiThieu || item.moTa || "";
    const ngayText = item.ngay ? new Date(item.ngay).toLocaleDateString("vi-VN") : "";
    const encodedName = encodeURIComponent(item.tieuDe || "");

    root.innerHTML = `
      <section class="page-hero" style="padding:28px 20px">
        <div class="breadcrumb">
          <a href="${url("index.html")}">Trang chủ</a> /
          <a href="${url("tin-tuc.html")}">Tin tức</a> /
          <span>${esc(item.tieuDe)}</span>
        </div>
      </section>

      <section class="blk">
        <div class="container sw-head">
          ${item.anh ? `<img src="${url(item.anh)}" alt="${esc(item.tieuDe)}">` : ""}
          <div>
            <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-bottom:8px;">
              ${item.danhMuc ? `<span class="cat">${esc(item.danhMuc)}</span>` : ""}
              ${ytId ? `<span class="badge badge-youtube"><i class="fab fa-youtube"></i> Có video</span>` : ""}
              ${ngayText ? `<span style="font-size:13px;color:var(--muted)"><i class="far fa-calendar"></i> ${esc(ngayText)}</span>` : ""}
            </div>
            <h1>${esc(item.tieuDe)}</h1>
            ${item.moTa ? `<p class="sub">${esc(item.moTa)}</p>` : ""}
            <div class="sw-actions">
              ${item.link ? `<a class="btn btn-primary" href="${url(item.link)}"${/^https?:/.test(item.link) ? ' target="_blank" rel="noopener"' : ""}><i class="fas fa-arrow-up-right-from-square"></i> Mở bài viết gốc</a>` : ""}
              ${watchHref ? `<a class="btn btn-ghost" href="${watchHref}" target="_blank" rel="noopener"><i class="fab fa-youtube" style="color:#dc2626"></i> Xem video trên YouTube</a>` : ""}
              ${isLocalHost && item.id ? `<a class="btn btn-ghost" href="${MANAGER_NEWS_URL}&edit=${encodeURIComponent(item.id)}" target="_blank" rel="noopener"><i class="fas fa-pen"></i> Sửa bài viết này</a>` : ""}
            </div>
          </div>
        </div>
      </section>

      <section class="blk soft">
        <div class="container">
          <div class="${embedSrc ? "sw-media-grid" : ""}">
            <div class="sw-intro-rich">
              <h2 style="font-size:20px;margin-bottom:12px;">Nội dung bài viết</h2>
              ${renderParagraphs(bodyText) || "<p>Đang cập nhật nội dung chi tiết.</p>"}
            </div>
            ${
              embedSrc
                ? `<div>
                    <div class="sw-video-box">
                      <iframe src="${embedSrc}" title="${esc(item.tieuDe)}" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe>
                    </div>
                  </div>`
                : ""
            }
          </div>
          ${
            gallery.length > 1 || (gallery.length === 1 && item.hinhAnh && item.hinhAnh.length)
              ? `<div class="sw-gallery-grid" style="margin-top:24px;">
                  ${gallery
                    .map(
                      (imgSrc) =>
                        `<a class="sw-gallery-item" href="${url(imgSrc)}" target="_blank" rel="noopener"><img src="${url(imgSrc)}" alt="${esc(item.tieuDe)}" loading="lazy"></a>`
                    )
                    .join("")}
                </div>`
              : ""
          }
        </div>
      </section>

      <section class="blk">
        <div class="container">
          <div class="cta">
            <div>
              <h2>Quan tâm tới giải pháp &amp; công cụ từ BIMTechVN?</h2>
              <p>Liên hệ để được tư vấn triển khai BIM, đào tạo hoặc dùng thử bộ công cụ BSVN BIM Tools.</p>
            </div>
            <div class="actions">
              <a class="btn btn-white" href="${url(`lien-he.html?loai=tu-van&sanpham=${encodedName}`)}">Liên hệ tư vấn</a>
              <a class="btn btn-outline-white" href="${url("tin-tuc.html")}">Xem tất cả tin tức</a>
            </div>
          </div>
        </div>
      </section>
    `;
  });
})();
