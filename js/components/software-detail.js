/* =====================================================================
   SOFTWARE-DETAIL.JS — tự động dựng trang chi tiết phần mềm từ data/phan-mem.js
   Hỗ trợ: ảnh đại diện, thư viện nhiều ảnh, video YouTube (mọi dạng link),
   giới thiệu nhiều đoạn văn và danh sách tính năng nổi bật.
   ===================================================================== */

(function () {
  const esc = (s) =>
    String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

  function extractYoutubeId(rawUrl) {
    return window.extractYoutubeId ? window.extractYoutubeId(rawUrl) : "";
  }

  function renderParagraphs(text) {
    const blocks = String(text || "")
      .split(/\n{2,}/)
      .map((p) => p.trim())
      .filter(Boolean);
    if (!blocks.length) return "";
    return blocks
      .map((block) => `<p>${esc(block).replace(/\n/g, "<br>")}</p>`)
      .join("");
  }

  window.onReady(function () {
    const root = document.getElementById("sw-detail-root");
    if (!root) return;

    const url = window.siteUrl;
    const list = window.DATA.phanMem || [];
    const params = new URLSearchParams(location.search);
    const id = params.get("id") || "";
    const item = list.find((x) => x.id === id) || list[0];

    if (!item) {
      root.innerHTML = `<section class="blk"><div class="container"><p class="empty">Không tìm thấy thông tin công cụ.</p><p><a class="btn btn-primary" href="${url("cung-cap-bsvn-bim.html")}">Quay lại Cung cấp BSVN BIM</a></p></div></section>`;
      return;
    }

    document.title = `${item.tieuDe} | BIMTechVN`;
    const ytId = extractYoutubeId(item.youtube);
    const embedSrc = ytId ? `https://www.youtube.com/embed/${encodeURIComponent(ytId)}?rel=0` : "";
    const watchHref = ytId ? `https://www.youtube.com/watch?v=${encodeURIComponent(ytId)}` : "";

    const galleryList = [];
    if (Array.isArray(item.hinhAnh)) {
      item.hinhAnh.forEach((src) => {
        if (src && !galleryList.includes(src)) galleryList.push(src);
      });
    }
    if (item.anh && !galleryList.includes(item.anh)) {
      galleryList.unshift(item.anh);
    }

    const introText = item.gioiThieu || item.moTa || "";
    const features = Array.isArray(item.tinhNang) ? item.tinhNang.filter(Boolean) : [];
    const tags = Array.isArray(item.the) ? item.the : [];

    const encodedName = encodeURIComponent(item.tieuDe);
    const badgeClass = `badge-${esc(item.mauNhan || "xanh")}`;

    root.innerHTML = `
      <section class="page-hero" style="padding:28px 20px">
        <div class="breadcrumb">
          <a href="${url("index.html")}">Trang chủ</a> /
          <a href="${url("giai-phap-bim.html")}">Giải pháp BIM</a> /
          <a href="${url("cung-cap-bsvn-bim.html")}">Cung cấp BSVN BIM</a> /
          <span>${esc(item.tieuDe)}</span>
        </div>
      </section>

      <section class="blk">
        <div class="container sw-head">
          ${item.anh ? `<img src="${url(item.anh)}" alt="${esc(item.tieuDe)}" style="${item.anhLogo ? "padding:16px;object-fit:contain;max-height:240px;" : ""}">` : ""}
          <div>
            <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-bottom:8px;">
              ${item.nhan ? `<span class="badge ${badgeClass}">${esc(item.nhan)}</span>` : ""}
              ${ytId ? `<span class="badge badge-youtube"><i class="fab fa-youtube"></i> Có video giới thiệu</span>` : ""}
            </div>
            <h1>${esc(item.tieuDe)}</h1>
            ${item.moTa ? `<p class="sub">${esc(item.moTa)}</p>` : ""}
            <div class="sw-facts">
              <span><i class="fas fa-building"></i> ${esc(item.nhaPhatTrien || "BIMTECH")}</span>
              ${item.danhMuc ? `<span><i class="fas fa-layer-group"></i> ${esc(item.danhMuc)}</span>` : ""}
              ${item.phienBan ? `<span><i class="fas fa-code-branch"></i> Phiên bản: ${esc(item.phienBan)}</span>` : ""}
              ${tags.length ? `<span><i class="fas fa-tags"></i> ${esc(tags.join(", "))}</span>` : ""}
            </div>
            <div class="sw-actions">
              <a class="btn btn-primary" href="${url(`lien-he.html?loai=demo&sanpham=${encodedName}`)}"><i class="fas fa-play"></i> Đăng ký demo</a>
              <a class="btn btn-ghost" href="${url(`lien-he.html?loai=bao-gia&sanpham=${encodedName}`)}"><i class="fas fa-file-invoice"></i> Yêu cầu báo giá</a>
              ${watchHref ? `<a class="btn btn-ghost" href="${watchHref}" target="_blank" rel="noopener"><i class="fab fa-youtube" style="color:#dc2626"></i> Mở trên YouTube</a>` : ""}
            </div>
          </div>
        </div>
      </section>

      <section class="blk soft">
        <div class="container">
          <div class="tabs">
            <button class="tab-btn active" data-tab="sw-gioi-thieu">Giới thiệu &amp; Video</button>
            ${galleryList.length ? `<button class="tab-btn" data-tab="sw-thu-vien">Hình ảnh (${galleryList.length})</button>` : ""}
            ${features.length ? `<button class="tab-btn" data-tab="sw-tinh-nang">Tính năng nổi bật (${features.length})</button>` : ""}
          </div>

          <div class="tab-panel active" id="sw-gioi-thieu">
            <div class="${embedSrc ? "sw-media-grid" : ""}">
              <div class="sw-intro-rich">
                <h2 style="font-size:20px;margin-bottom:12px;">Giới thiệu phần mềm</h2>
                ${renderParagraphs(introText) || "<p>Đang cập nhật nội dung giới thiệu.</p>"}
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
              galleryList.length
                ? `<div class="sw-gallery-grid">
                    ${galleryList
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
            galleryList.length
              ? `<div class="tab-panel" id="sw-thu-vien">
                  <div class="sw-gallery-grid">
                    ${galleryList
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
            features.length
              ? `<div class="tab-panel" id="sw-tinh-nang">
                  <ul class="check-list">
                    ${features.map((f) => `<li>${esc(f)}</li>`).join("")}
                  </ul>
                </div>`
              : ""
          }

          ${
            item.id === "bsvn-bim-tools"
              ? `<div style="margin-top:36px;">
                   <h2 style="font-size:22px;margin-bottom:8px;">Danh sách sản phẩm trong bộ BSVN BIM Tools</h2>
                   <p style="color:var(--muted);margin-bottom:16px;">Mỗi công cụ chuyên biệt gồm giới thiệu chức năng, video hướng dẫn YouTube và thông tin giá cả.</p>
                   <div data-bsvn-modules></div>
                 </div>`
              : ""
          }
        </div>
      </section>

      <section class="blk">
        <div class="container">
          <div class="cta">
            <div>
              <h2>Muốn xem ${esc(item.tieuDe)} hoạt động thực tế?</h2>
              <p>Liên hệ BIMTECH để được cài đặt dùng thử hoặc tư vấn giải pháp phù hợp.</p>
            </div>
            <div class="actions">
              <a class="btn btn-white" href="${url(`lien-he.html?loai=tu-van&sanpham=${encodedName}`)}">Nhận tư vấn</a>
              <a class="btn btn-outline-white" href="${url("cung-cap-bsvn-bim.html")}">Xem bộ BSVN BIM</a>
            </div>
          </div>
        </div>
      </section>
    `;

    if (window.renderBsvnModulesTables) {
      window.renderBsvnModulesTables();
    }
  });
})();
