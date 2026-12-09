/* =====================================================================
   CDE-PAGE.JS — dựng trang Cung cấp CDE (Giới thiệu, Chi tiết, Các Video)
   ===================================================================== */

(function () {
  const esc = (s) =>
    String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

  function renderParagraphs(text) {
    return String(text || "")
      .split(/\n{2,}/)
      .map((p) => p.trim())
      .filter(Boolean)
      .map((p) => `<p>${esc(p).replace(/\n/g, "<br>")}</p>`)
      .join("");
  }

  window.onReady(function () {
    const root = document.getElementById("cde-page-root");
    if (!root) return;

    const url = window.siteUrl;
    const cde = window.DATA.cde || {};
    const extractYt = window.extractYoutubeId || (() => "");

    const details = Array.isArray(cde.chiTiet) ? cde.chiTiet : [];
    const benefits = Array.isArray(cde.loiIch) ? cde.loiIch : [];
    const videos = Array.isArray(cde.videos) ? cde.videos : [];

    const videosHtml = videos.length
      ? `<div class="grid grid-2">
          ${videos
            .map((v) => {
              const ytId = extractYt(v.youtube);
              const watchHref = ytId ? `https://www.youtube.com/watch?v=${encodeURIComponent(ytId)}` : "";
              return `
                <article class="card">
                  ${
                    ytId
                      ? `<div class="sw-video-box" style="border-radius:0;">
                           <iframe src="https://www.youtube.com/embed/${encodeURIComponent(ytId)}?rel=0" title="${esc(v.tieuDe)}" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe>
                         </div>`
                      : ""
                  }
                  <div class="card-body">
                    <h3>${esc(v.tieuDe || "Video hướng dẫn CDE")}</h3>
                    ${v.moTa ? `<p>${esc(v.moTa)}</p>` : ""}
                    ${watchHref ? `<div class="card-actions"><a class="btn btn-ghost" href="${watchHref}" target="_blank" rel="noopener"><i class="fab fa-youtube" style="color:#dc2626"></i> Mở trên YouTube</a></div>` : ""}
                  </div>
                </article>`;
            })
            .join("")}
        </div>`
      : `<div class="note">Chưa có video hướng dẫn nào được gắn cho mục CDE. Bạn có thể thêm nhanh link YouTube tại công cụ quản lý (<code>http://127.0.0.1:8090/</code> → tab <strong>Cung cấp CDE</strong>).</div>`;

    root.innerHTML = `
      <section class="page-hero">
        <div class="breadcrumb">
          <a href="${url("index.html")}">Trang chủ</a> /
          <a href="${url("giai-phap-bim.html")}">Giải pháp BIM</a> /
          <span>Cung cấp CDE</span>
        </div>
        <h1>Cung cấp CDE (Môi trường Dữ liệu Chung)</h1>
        <p>${esc(cde.moTaNgan || "")}</p>
        <nav class="hero-sublinks" aria-label="Điều hướng CDE">
          <a href="#cde-gioi-thieu">Giới thiệu CDE</a>
          <a href="#cde-chi-tiet">Chi tiết giải pháp</a>
          <a href="#cde-video">Video hướng dẫn (${videos.length})</a>
        </nav>
      </section>

      <section class="blk" id="cde-gioi-thieu">
        <div class="container split">
          <div>
            <h2>${esc(cde.tieuDe || "Giải pháp Cung cấp CDE")}</h2>
            ${renderParagraphs(cde.gioiThieu)}
            <div style="display:flex;gap:10px;flex-wrap:wrap;margin-top:16px;">
              ${cde.loginUrl ? `<a class="btn btn-primary" href="${esc(cde.loginUrl)}" target="_blank" rel="noopener"><i class="fas fa-sign-in-alt"></i> Truy cập Hệ thống CDE →</a>` : ""}
              <a class="btn ${cde.loginUrl ? "btn-ghost" : "btn-primary"}" href="${url("lien-he.html?loai=demo&sanpham=Cung%20c%E1%BA%A5p%20CDE")}">Đăng ký demo CDE</a>
              <a class="btn btn-ghost" href="${url("lien-he.html?loai=bao-gia&sanpham=Cung%20c%E1%BA%A5p%20CDE")}">Yêu cầu báo giá</a>
            </div>
          </div>
          <div class="about-media-card">
            <img src="${url(cde.anh || "assets/images/Model.png")}" alt="Giải pháp CDE BIMTECH">
            <div class="about-media-cap">
              <i class="fas fa-database"></i>
              <span>Môi trường Dữ liệu Chung chuẩn ISO 19650</span>
            </div>
          </div>
        </div>
      </section>

      <section class="blk soft" id="cde-chi-tiet">
        <div class="container">
          <div class="tabs">
            <button class="tab-btn active" data-tab="cde-tab-chitiet">Chi tiết tính năng CDE</button>
            <button class="tab-btn" data-tab="cde-tab-loiich">Lợi ích triển khai</button>
            <button class="tab-btn" data-tab="cde-tab-videos">Video hướng dẫn (${videos.length})</button>
          </div>

          <div class="tab-panel active" id="cde-tab-chitiet">
            <div class="grid grid-2">
              ${details
                .map(
                  (d) => `
                  <div class="feature">
                    <div class="ico"><i class="${esc(d.icon || "fas fa-check-circle")}"></i></div>
                    <h3>${esc(d.tieuDe)}</h3>
                    <p>${esc(d.moTa)}</p>
                  </div>`
                )
                .join("")}
            </div>
          </div>

          <div class="tab-panel" id="cde-tab-loiich">
            <ul class="check-list">
              ${benefits.map((b) => `<li>${esc(b)}</li>`).join("")}
            </ul>
          </div>

          <div class="tab-panel" id="cde-tab-videos">
            ${videosHtml}
          </div>
        </div>
      </section>

      <section class="blk" id="cde-video">
        <div class="container">
          <h2 class="blk-title">Video giới thiệu &amp; Hướng dẫn sử dụng CDE</h2>
          <p class="blk-lead">Xem trực tiếp các video thao tác thực tế về phân quyền, phê duyệt và phối hợp mô hình trên CDE.</p>
          ${videosHtml}
        </div>
      </section>

      <section class="blk soft">
        <div class="container">
          <div class="cta">
            <div>
              <h2>Cần tư vấn hoặc triển khai CDE cho dự án của bạn?</h2>
              <p>BIMTECH hỗ trợ thiết lập quy trình ISO 19650 và đào tạo sử dụng trọn gói cho đội ngũ dự án.</p>
            </div>
            <div class="actions">
              ${cde.loginUrl ? `<a class="btn btn-white" href="${esc(cde.loginUrl)}" target="_blank" rel="noopener"><i class="fas fa-sign-in-alt"></i> Đăng nhập Hệ thống CDE →</a>` : ""}
              <a class="btn btn-outline-white" href="${url("lien-he.html?loai=demo&sanpham=Cung%20c%E1%BA%A5p%20CDE")}">Đăng ký demo</a>
              <a class="btn btn-outline-white" href="${url("giai-phap-bim.html")}">Xem Giải pháp BIM</a>
            </div>
          </div>
        </div>
      </section>
    `;
  });
})();
