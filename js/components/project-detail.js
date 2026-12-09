/* =====================================================================
   PROJECT-DETAIL.JS — Thanh thêm dự án local + Trang chi tiết dự án
   Hỗ trợ: ảnh đại diện, thư viện nhiều ảnh, video YouTube, giới thiệu
   chi tiết, phạm vi thực hiện và liên kết mô hình BIM-GIS 3D.
   ===================================================================== */

(function () {
  const url = window.siteUrl;
  const esc = (s) =>
    String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

  const isLocalHost = window.isAdminMode
    ? window.isAdminMode()
    : (location.hostname === "127.0.0.1" || location.hostname === "localhost" || location.protocol === "file:");

  const MANAGER_PROJECTS_URL = "http://127.0.0.1:8090/?tab=projects";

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
    const adminBar = document.getElementById("project-admin-bar");
    if (adminBar) {
      if (isLocalHost) {
        const count = (window.DATA.duAn || []).length;
        adminBar.hidden = false;
        adminBar.innerHTML = `
          <span><i class="fas fa-diagram-project" style="color:var(--primary)"></i> Đang có <strong>${count}</strong> dự án (mỗi dự án hỗ trợ Hình ảnh · Video · Giới thiệu chi tiết)</span>
          <a class="btn btn-primary" href="${MANAGER_PROJECTS_URL}" target="_blank" rel="noopener">
            <i class="fas fa-plus"></i> Thêm dự án (Ảnh · Video · Giới thiệu)
          </a>`;
      } else {
        adminBar.hidden = true;
      }
    }

    const root = document.getElementById("project-detail-root");
    if (!root) return;

    const list = window.DATA.duAn || [];
    const params = new URLSearchParams(location.search);
    const id = params.get("id") || "";
    const item = list.find((x) => x.id === id) || list[0];

    if (!item) {
      root.innerHTML = `<section class="blk"><div class="container"><p class="empty">Không tìm thấy thông tin dự án.</p><p><a class="btn btn-primary" href="${url("du-an.html")}">Quay lại danh sách Dự án</a></p></div></section>`;
      return;
    }

    document.title = `${item.tieuDe} | Dự án BIMTechVN`;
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

    const scopes = Array.isArray(item.phamVi) && item.phamVi.length ? item.phamVi : (item.thongTin || []);
    const introText = item.gioiThieu || item.moTa || "";
    const badgeClass = `badge-${esc(item.mauNhan || "xanh")}`;
    const encodedName = encodeURIComponent(item.tieuDe || "");

    root.innerHTML = `
      <section class="page-hero" style="padding:28px 20px">
        <div class="breadcrumb">
          <a href="${url("index.html")}">Trang chủ</a> /
          <a href="${url("du-an.html")}">Dự án</a> /
          <span>${esc(item.tieuDe)}</span>
        </div>
      </section>

      <section class="blk">
        <div class="container sw-head">
          ${item.anh ? `<img src="${url(item.anh)}" alt="${esc(item.tieuDe)}">` : ""}
          <div>
            <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-bottom:8px;">
              ${item.danhMuc ? `<span class="cat">${esc(item.danhMuc)}</span>` : ""}
              ${item.nhan ? `<span class="badge ${badgeClass}">${esc(item.nhan)}</span>` : ""}
              ${ytId ? `<span class="badge badge-youtube"><i class="fab fa-youtube"></i> Có video dự án</span>` : ""}
            </div>
            <h1>${esc(item.tieuDe)}</h1>
            ${item.moTa ? `<p class="sub">${esc(item.moTa)}</p>` : ""}
            <div class="sw-facts">
              ${item.diaDiem ? `<span><i class="fas fa-location-dot"></i> ${esc(item.diaDiem)}</span>` : ""}
              ${item.nam ? `<span><i class="far fa-calendar"></i> Năm: ${esc(item.nam)}</span>` : ""}
              ${item.chuDauTu ? `<span><i class="fas fa-building"></i> ${esc(item.chuDauTu)}</span>` : ""}
            </div>
            <div class="sw-actions">
              <a class="btn btn-primary" href="${url(`lien-he.html?loai=tu-van&sanpham=${encodedName}`)}">
                <i class="fas fa-comments"></i> Tư vấn dự án tương tự
              </a>
              ${item.bimgisLink ? `<a class="btn btn-ghost" href="${url(item.bimgisLink)}" target="_blank" rel="noopener"><i class="fas fa-globe"></i> Mở mô hình BIM-GIS 3D</a>` : ""}
              ${watchHref ? `<a class="btn btn-ghost" href="${watchHref}" target="_blank" rel="noopener"><i class="fab fa-youtube" style="color:#dc2626"></i> Xem video trên YouTube</a>` : ""}
              ${isLocalHost ? `<a class="btn btn-ghost" href="${MANAGER_PROJECTS_URL}&edit=${encodeURIComponent(item.id)}" target="_blank" rel="noopener"><i class="fas fa-pen"></i> Sửa dự án này</a>` : ""}
            </div>
          </div>
        </div>
      </section>

      <section class="blk soft">
        <div class="container">
          <div class="tabs" id="proj-tabs">
            <button class="tab-btn active" data-tab="proj-gioi-thieu">Giới thiệu &amp; Video</button>
            ${gallery.length ? `<button class="tab-btn" data-tab="proj-hinh-anh">Hình ảnh dự án (${gallery.length})</button>` : ""}
            ${scopes.length ? `<button class="tab-btn" data-tab="proj-pham-vi">Phạm vi &amp; Hạng mục (${scopes.length})</button>` : ""}
          </div>

          <div class="tab-panel active" id="proj-gioi-thieu">
            <div class="${embedSrc ? "sw-media-grid" : ""}">
              <div class="sw-intro-rich">
                <h2 style="font-size:20px;margin-bottom:12px;">Tổng quan dự án</h2>
                ${renderParagraphs(introText) || "<p>Đang cập nhật nội dung giới thiệu dự án.</p>"}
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
              gallery.length
                ? `<div class="sw-gallery-grid">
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

          ${
            gallery.length
              ? `<div class="tab-panel" id="proj-hinh-anh">
                  <div class="sw-gallery-grid">
                    ${gallery
                      .map(
                        (imgSrc) =>
                          `<a class="sw-gallery-item" href="${url(imgSrc)}" target="_blank" rel="noopener"><img src="${url(imgSrc)}" alt="${esc(item.tieuDe)}" loading="lazy"></a>`
                      )
                      .join("")}
                  </div>
                </div>`
              : ""
          }

          ${
            scopes.length
              ? `<div class="tab-panel" id="proj-pham-vi">
                  <ul class="check-list">
                    ${scopes.map((f) => `<li>${esc(f)}</li>`).join("")}
                  </ul>
                </div>`
              : ""
          }
        </div>
      </section>

      <section class="blk">
        <div class="container">
          <div class="cta">
            <div>
              <h2>Cần triển khai dự án tương tự với BIMTECH?</h2>
              <p>Liên hệ để nhận hồ sơ năng lực đầy đủ và tư vấn giải pháp phù hợp quy mô công trình của bạn.</p>
            </div>
            <div class="actions">
              <a class="btn btn-white" href="${url(`lien-he.html?loai=tu-van&sanpham=${encodedName}`)}">Nhận tư vấn</a>
              <a class="btn btn-outline-white" href="${url("du-an.html")}">Xem tất cả dự án</a>
            </div>
          </div>
        </div>
      </section>
    `;

    const tabBar = document.getElementById("proj-tabs");
    if (tabBar) {
      tabBar.addEventListener("click", (e) => {
        const btn = e.target.closest(".tab-btn");
        if (!btn) return;
        tabBar.querySelectorAll(".tab-btn").forEach((b) => b.classList.toggle("active", b === btn));
        root.querySelectorAll(".tab-panel").forEach((p) => p.classList.toggle("active", p.id === btn.dataset.tab));
      });
    }
  });
})();
