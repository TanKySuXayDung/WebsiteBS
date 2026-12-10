/* =====================================================================
   FOOTER — chân trang dùng chung, lấy thông tin từ js/config/contact.js
   Trang nào có <div id="site-footer"></div> sẽ được chèn chân trang.
   ===================================================================== */

(function () {
  const url = window.siteUrl;

  function render() {
    const box = document.getElementById("site-footer");
    if (!box) return;
    const c = window.CONTACT;

    box.outerHTML = `
      <footer class="site-footer">
        <div class="footer-grid">
          <div>
            <h4><span class="red">BIM</span><span class="blue-light">TECH</span><span class="red">VN</span> SOLUTION</h4>
            ${c.legalName ? `<p style="font-weight:700;color:#f8fafc;margin-bottom:4px;">${c.legalName}</p>` : ""}
            ${c.taxId ? `<p style="font-size:13px;opacity:.85;margin-bottom:8px;">MST: ${c.taxId}${c.englishName ? ` · ${c.englishName}` : ""}</p>` : ""}
            <p>${c.slogan}</p>
            <div class="footer-social">
              <a href="${c.facebook}" target="_blank" rel="noopener" aria-label="Facebook"><i class="fab fa-facebook"></i></a>
              <a href="${c.zalo}" target="_blank" rel="noopener" aria-label="Zalo"><i class="fas fa-comment-dots"></i></a>
              <a href="${c.youtube}" target="_blank" rel="noopener" aria-label="YouTube"><i class="fab fa-youtube"></i></a>
            </div>
          </div>
          <div>
            <h4>Giải pháp &amp; Dịch vụ</h4>
            <a href="${url("cung-cap-bsvn-bim.html")}">Bộ công cụ BSVN BIM</a>
            <a href="${url("cung-cap-cde.html")}">Nền tảng CDE</a>
            <a href="https://lachongcde.com/Login" target="_blank" rel="noopener">Đăng nhập Hệ thống CDE ↗</a>
            <a href="${url("bim-gis-3d.html")}">BIM GIS 3D</a>
            <a href="${url("dich-vu.html")}">Dịch vụ tư vấn BIM</a>
          </div>
          <div>
            <h4>Tài nguyên</h4>
            <a href="${url("thu-vien.html")}">Thư viện tài liệu</a>
            <a href="${url("du-an.html")}">Dự án</a>
            <a href="${url("tin-tuc.html")}">Tin tức & Kiến thức</a>
            <a href="${url("doi-tac.html")}">Đối tác</a>
          </div>
          <div>
            <h4>Liên hệ</h4>
            <p><i class="fas fa-location-dot"></i> ${c.address}</p>
            <p><i class="fas fa-phone"></i> <a href="tel:${c.phone}">${c.phone}</a></p>
            <p><i class="fas fa-envelope"></i> <a href="mailto:${c.email}">${c.email}</a></p>
          </div>
        </div>
        <div class="footer-bottom">
          <span>© ${new Date().getFullYear()} ${c.legalName || c.company}${c.taxId ? ` (MST: ${c.taxId})` : ""}. All rights reserved.</span>
          <span style="margin-left:14px;opacity:.72">·
            <a href="#toggle-admin" id="bsvn-admin-toggle" style="color:inherit;text-decoration:underline">${window.isAdminMode && window.isAdminMode() ? "Đang bật Quản trị (Tắt)" : "Quản trị"}</a>${window.isAdminMode && window.isAdminMode() ? ` · <a href="http://127.0.0.1:8090/" target="_blank" style="color:inherit;text-decoration:underline">Mở trình quản lý nội dung</a>` : ""}
          </span>
        </div>
      </footer>`;
    const toggleBtn = document.getElementById("bsvn-admin-toggle");
    if (toggleBtn) {
      toggleBtn.addEventListener("click", (ev) => {
        ev.preventDefault();
        const cur = window.isAdminMode ? window.isAdminMode() : false;
        if (window.isAdminMode) window.isAdminMode(!cur);
        const url = new URL(location.href);
        url.searchParams.delete("admin");
        location.href = url.toString();
      });
    }
  }

  window.onReady(render);
})();
