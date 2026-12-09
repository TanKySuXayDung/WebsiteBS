/* =====================================================================
   BSVN-MODULES-TABLE.JS — vẽ bảng sản phẩm con BSVN BIM Tools
   (BSVN-GT, SN, TN, ATGT, HG, CAU...) với cột Giới thiệu, Video, Giá cả.
   ===================================================================== */

(function () {
  const esc = (s) =>
    String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

  const isLocalHost = window.isAdminMode
    ? window.isAdminMode()
    : (location.hostname === "127.0.0.1" || location.hostname === "localhost" || location.protocol === "file:");

  const MANAGER_MODULES_URL = "http://127.0.0.1:8090/?tab=modules";

  function extractYoutubeId(rawUrl) {
    const raw = String(rawUrl || "").trim();
    if (!raw) return "";
    if (/^[a-zA-Z0-9_-]{11}$/.test(raw)) return raw;
    try {
      const u = new URL(raw);
      if (u.hostname.includes("youtu.be")) {
        return u.pathname.replace(/^\/+/, "").split("/")[0];
      }
      if (u.searchParams.get("v")) {
        return u.searchParams.get("v");
      }
      const m = u.pathname.match(/\/(?:embed|shorts|live)\/([a-zA-Z0-9_-]{11})/);
      if (m) return m[1];
    } catch {
      const m = raw.match(/(?:v=|youtu\.be\/|embed\/|shorts\/)([a-zA-Z0-9_-]{11})/);
      if (m) return m[1];
    }
    return "";
  }

  function openVideoModal(title, ytId) {
    const existing = document.getElementById("bsvn-video-modal");
    if (existing) existing.remove();

    const backdrop = document.createElement("div");
    backdrop.id = "bsvn-video-modal";
    backdrop.className = "bsvn-modal-backdrop";
    backdrop.innerHTML = `
      <div class="bsvn-modal">
        <div class="bsvn-modal-head">
          <span>${esc(title)}</span>
          <button type="button" class="bsvn-modal-close" aria-label="Đóng">&times;</button>
        </div>
        <div class="sw-video-box" style="border-radius:0;">
          <iframe src="https://www.youtube.com/embed/${encodeURIComponent(ytId)}?autoplay=1&rel=0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe>
        </div>
      </div>
    `;
    backdrop.addEventListener("click", (e) => {
      if (e.target === backdrop || e.target.closest(".bsvn-modal-close")) {
        backdrop.remove();
      }
    });
    document.body.appendChild(backdrop);
  }

  function mountTable(container) {
    if (!container || container.dataset.mounted === "1") return;
    container.dataset.mounted = "1";

    const url = window.siteUrl;
    const allModules = (window.DATA.bsvnModules || []).slice();
    const adminBarHtml = isLocalHost
      ? `<div class="team-toolbar">
           <span><i class="fas fa-tools" style="color:var(--primary)"></i> Quản lý Bộ công cụ BSVN (<strong>${allModules.length}</strong> sản phẩm)</span>
           <a class="btn btn-primary" href="${MANAGER_MODULES_URL}" target="_blank" rel="noopener">
             <i class="fas fa-plus"></i> Thêm công cụ · Thay ảnh · Giá/năm
           </a>
         </div>`
      : "";

    container.innerHTML = `
      ${adminBarHtml}
      <div class="bsvn-table-tools">
        <div class="bsvn-search">
          <i class="fas fa-search"></i>
          <input type="search" placeholder="Tìm sản phẩm (BSVN-GT, SN, TN, ATGT, HG, CAU)...">
        </div>
        <div style="font-size:14px;color:var(--muted);">
          Tổng cộng: <strong class="bsvn-count">${allModules.length}</strong> sản phẩm trong bộ <strong>BSVN BIM Tools</strong>
        </div>
      </div>
      <div class="table-wrap">
        <table class="bsvn-mod-table">
          <thead>
            <tr>
              <th style="width:20%;">Sản phẩm</th>
              <th style="width:32%;">Giới thiệu</th>
              <th style="width:13%;">Link Video</th>
              <th style="width:13%;">Link tải</th>
              <th style="width:12%;">Giá cả</th>
              <th style="width:10%;">Liên hệ</th>
            </tr>
          </thead>
          <tbody></tbody>
        </table>
      </div>
    `;

    const tbody = container.querySelector("tbody");
    const countEl = container.querySelector(".bsvn-count");
    const searchInput = container.querySelector("input");

    function draw() {
      const q = (searchInput.value || "").trim().toLowerCase();
      const rows = q
        ? allModules.filter((m) =>
            `${m.ma} ${m.ten} ${m.gioiThieu} ${m.gia}`.toLowerCase().includes(q)
          )
        : allModules;

      countEl.textContent = rows.length;
      if (!rows.length) {
        tbody.innerHTML = `<tr><td colspan="6" class="empty">Không tìm thấy sản phẩm phù hợp.</td></tr>`;
        return;
      }

      tbody.innerHTML = rows
        .map((m) => {
          const ytId = extractYoutubeId(m.youtube);
          const productLabel = m.ma ? `${m.ma} - ${m.ten}` : m.ten;
          const contactHref = url(`lien-he.html?loai=bao-gia&sanpham=${encodeURIComponent(productLabel)}`);
          const thumbHtml = m.anh
            ? `<img src="${url(m.anh)}" alt="${esc(productLabel)}" style="width:52px;height:38px;object-fit:cover;border-radius:6px;margin-top:6px;border:1px solid var(--border);">`
            : "";

          const videoCell = ytId
            ? `<div style="display:flex;flex-direction:column;gap:4px;align-items:flex-start;">
                 <button type="button" class="bsvn-video-btn" data-yt="${esc(ytId)}" data-title="${esc(productLabel)}">
                   <i class="fab fa-youtube"></i> Xem video
                 </button>
                 <a href="https://www.youtube.com/watch?v=${encodeURIComponent(ytId)}" target="_blank" rel="noopener" style="font-size:12px;">Mở YouTube ↗</a>
               </div>`
            : `<span style="color:var(--muted);font-size:13px;">Đang cập nhật</span>`;

          const downloadHref = String(m.linkTai || "").trim();
          const downloadCell = downloadHref
            ? `<a class="btn btn-primary" style="padding:6px 12px;font-size:13px;white-space:nowrap;" href="${url(downloadHref)}" target="_blank" rel="noopener"><i class="fas fa-download"></i> Tải về ↗</a>`
            : (isLocalHost && m.id
                ? `<a class="btn btn-ghost" style="padding:5px 10px;font-size:12.5px;white-space:nowrap;" href="${MANAGER_MODULES_URL}&edit=${encodeURIComponent(m.id)}" target="_blank" rel="noopener">+ Gắn link tải</a>`
                : `<span style="color:var(--muted);font-size:13px;">Đang cập nhật</span>`);

          return `
            <tr>
              <td>
                ${m.ma ? `<span class="bsvn-mod-code">${esc(m.ma)}</span>` : ""}
                <span class="bsvn-mod-name">${esc(m.ten)}</span>
                ${thumbHtml}
              </td>
              <td>${esc(m.gioiThieu)}</td>
              <td>${videoCell}</td>
              <td>${downloadCell}</td>
              <td><span class="bsvn-mod-price">${esc(m.gia || "Liên hệ")}</span></td>
              <td>
                <div style="display:flex;gap:6px;flex-wrap:wrap;">
                  <a class="btn btn-ghost" style="padding:6px 12px;font-size:13px;white-space:nowrap;" href="${contactHref}">Đăng ký</a>
                  ${isLocalHost && m.id ? `<a class="btn btn-primary" style="padding:6px 12px;font-size:13px;white-space:nowrap;" href="${MANAGER_MODULES_URL}&edit=${encodeURIComponent(m.id)}" target="_blank" rel="noopener">Sửa / Giá</a>` : ""}
                </div>
              </td>
            </tr>
          `;
        })
        .join("");
    }

    tbody.addEventListener("click", (e) => {
      const btn = e.target.closest(".bsvn-video-btn");
      if (!btn) return;
      openVideoModal(btn.dataset.title, btn.dataset.yt);
    });

    searchInput.addEventListener("input", draw);
    draw();
  }

  window.extractYoutubeId = extractYoutubeId;
  function mountCards(container) {
    if (!container || container.dataset.mounted === "1") return;
    container.dataset.mounted = "1";

    const url = window.siteUrl;
    const allModules = (window.DATA.bsvnModules || []).slice();
    if (!allModules.length) {
      container.innerHTML = `<p class="empty">Chưa có công cụ nào.</p>`;
      return;
    }

    container.innerHTML = `
      ${
        isLocalHost
          ? `<div class="team-toolbar">
               <span><i class="fas fa-cubes" style="color:var(--primary)"></i> Chỉnh sửa từng công cụ (Thay ảnh · Video YouTube · Giá theo năm)</span>
               <a class="btn btn-primary" href="${MANAGER_MODULES_URL}" target="_blank" rel="noopener">
                 <i class="fas fa-plus"></i> Thêm công cụ mới
               </a>
             </div>`
          : ""
      }
      <div class="card-grid">
        ${allModules
          .map((m) => {
            const ytId = extractYoutubeId(m.youtube);
            const productLabel = m.ma ? `${m.ma} - ${m.ten}` : m.ten;
            const imgSrc = m.anh ? url(m.anh) : url("assets/images/BSVNTools.jpg");
            const contactHref = url(`lien-he.html?loai=bao-gia&sanpham=${encodeURIComponent(productLabel)}`);
            return `
              <article class="card">
                <div class="card-img">
                  <img src="${imgSrc}" alt="${esc(productLabel)}" loading="lazy">
                </div>
                <div class="card-body">
                  <div class="card-top">
                    <span class="bsvn-mod-code">${esc(m.ma || "BSVN")}</span>
                    <span class="badge badge-xanh">${esc(m.gia || "Liên hệ")}</span>
                  </div>
                  <h3>${esc(m.ten)}</h3>
                  <p>${esc(m.gioiThieu)}</p>
                  <div class="card-actions">
                    ${
                      m.linkTai
                        ? `<a class="btn btn-primary" href="${url(m.linkTai)}" target="_blank" rel="noopener"><i class="fas fa-download"></i> Tải ứng dụng ↗</a>`
                        : ""
                    }
                    ${
                      ytId
                        ? `<button type="button" class="btn ${m.linkTai ? "btn-ghost" : "btn-primary"} bsvn-video-btn" data-yt="${esc(ytId)}" data-title="${esc(productLabel)}"><i class="fab fa-youtube"></i> Xem video</button>`
                        : (!m.linkTai ? `<a class="btn btn-primary" href="${contactHref}">Đăng ký demo</a>` : "")
                    }
                    <a class="btn btn-ghost" href="${contactHref}">Báo giá</a>
                    ${isLocalHost && m.id ? `<a class="btn btn-ghost" href="${MANAGER_MODULES_URL}&edit=${encodeURIComponent(m.id)}" target="_blank" rel="noopener"><i class="fas fa-pen"></i> Sửa · Link · Giá</a>` : ""}
                  </div>
                </div>
              </article>`;
          })
          .join("")}
      </div>
    `;

    container.addEventListener("click", (e) => {
      const btn = e.target.closest(".bsvn-video-btn");
      if (!btn) return;
      openVideoModal(btn.dataset.title, btn.dataset.yt);
    });
  }

  window.renderBsvnModulesTables = function () {
    document.querySelectorAll("[data-bsvn-modules]").forEach(mountTable);
    document.querySelectorAll("[data-bsvn-module-cards]").forEach(mountCards);
  };

  window.onReady(window.renderBsvnModulesTables);
})();
