/* =====================================================================
   BIMGIS-PAGE.JS — Vẽ trang BIM GIS 3D:
   1. Danh sách dự án BIM-GIS 3D công khai (đọc từ bimgis/published/projects.json)
   2. Khu vực Dự án trọng điểm
   3. Khu vực Dự án bảo mật riêng ở bên dưới
   ===================================================================== */

(function () {
  const url = window.siteUrl;
  const esc = (s) =>
    String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

  function formatDate(iso) {
    if (!iso) return "";
    const d = new Date(iso);
    return Number.isNaN(d.getTime()) ? "" : d.toLocaleDateString("vi-VN");
  }

  function renderPublicProjects(box, projects) {
    if (!projects.length) {
      box.innerHTML = `<p class="empty">Chưa có dự án BIM-GIS 3D công khai nào được xuất bản.</p>`;
      return;
    }

    const fallbackMap = {};
    (window.DATA.bimGisFallback || []).forEach((x) => { fallbackMap[x.id] = x; });

    box.innerHTML = `
      <div class="card-grid">
        ${projects
          .map((p) => {
            const extra = fallbackMap[p.id] || {};
            const openHref = url(`bimgis/index.html?duan=${encodeURIComponent(p.id)}`);
            const dateStr = formatDate(p.created_at);
            const count = Number(p.model_count || 0);
            return `
              <article class="card">
                <div class="card-body">
                  <div class="card-top">
                    <span class="cat">BIM GIS 3D</span>
                    <span class="badge badge-xanh">${count} mô hình</span>
                  </div>
                  <h3><a href="${openHref}" target="_blank" rel="noopener">${esc(p.name || p.id)}</a></h3>
                  <p>${esc(extra.moTa || "Mô hình BIM/IFC hiển thị trực tiếp trên bản đồ 3D CesiumJS (WGS84 / VN-2000).")}</p>
                  <div class="meta">
                    ${dateStr ? `<span><i class="far fa-calendar"></i> ${esc(dateStr)}</span>` : ""}
                    <span><i class="fas fa-hashtag"></i> ${esc(p.id)}</span>
                    ${extra.heToaDo ? `<span><i class="fas fa-globe"></i> ${esc(extra.heToaDo)}</span>` : ""}
                  </div>
                  <div class="card-actions">
                    <a class="btn btn-primary" href="${openHref}" target="_blank" rel="noopener">
                      <i class="fas fa-cube"></i> Mở mô hình 3D
                    </a>
                  </div>
                </div>
              </article>`;
          })
          .join("")}
      </div>`;
  }

  function renderKeyProjects(box, items) {
    box.innerHTML = `
      <div class="card-grid">
        ${items
          .map((it) => {
            const openHref = it.duAnId
              ? url(`bimgis/index.html?duan=${encodeURIComponent(it.duAnId)}`)
              : url("bimgis/index.html");
            const meta = (it.thongTin || []).map((t) => `<span>${esc(t)}</span>`).join("");
            return `
              <article class="card">
                <div class="card-body">
                  <div class="card-top">
                    <span class="cat">${esc(it.khuVuc || "Dự án trọng điểm")}</span>
                    <span class="badge badge-do">${esc(it.nhan || "Trọng điểm")}</span>
                  </div>
                  <h3><a href="${openHref}" target="_blank" rel="noopener">${esc(it.tieuDe)}</a></h3>
                  <p>${esc(it.moTa)}</p>
                  ${meta ? `<div class="meta">${meta}</div>` : ""}
                  <div class="card-actions">
                    <a class="btn btn-primary" href="${openHref}" target="_blank" rel="noopener">
                      <i class="fas fa-globe-asia"></i> Xem bản đồ 3D
                    </a>
                    <a class="btn btn-ghost" href="${url("du-an.html")}">Hồ sơ dự án</a>
                  </div>
                </div>
              </article>`;
          })
          .join("")}
      </div>`;
  }

  function renderSecuritySection(box, sec) {
    const features = (sec.dacDiem || [])
      .map(
        (d) => `
        <div class="feature">
          <div class="ico"><i class="${esc(d.icon || "fas fa-shield-alt")}"></i></div>
          <h3>${esc(d.tieuDe)}</h3>
          <p>${esc(d.moTa)}</p>
        </div>`
      )
      .join("");

    box.innerHTML = `
      <div class="sw-intro-rich" style="border-left:4px solid var(--red);margin-bottom:24px;">
        <div style="display:flex;align-items:center;gap:10px;margin-bottom:10px;">
          <span class="badge badge-do"><i class="fas fa-lock"></i> Khu vực riêng · Bảo mật</span>
          <strong style="font-size:18px;color:var(--text);">${esc(sec.tieuDe || "Dự án Bảo mật")}</strong>
        </div>
        <p>${esc(sec.moTa || "")}</p>
        <form id="bimgis-secret-form" style="display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin-top:14px;">
          <input
            type="text"
            id="bimgis-secret-code"
            placeholder="Nhập mã dự án hoặc dán đường dẫn riêng (nếu đã được cấp)..."
            style="flex:1;min-width:260px;padding:11px 14px;border:1px solid var(--border);border-radius:8px;font-size:14.5px;"
          />
          <button type="submit" class="btn btn-primary">
            <i class="fas fa-unlock-alt"></i> Mở dự án riêng
          </button>
          <a class="btn btn-ghost" href="${url("lien-he.html?loai=demo&sanpham=Truy%20c%E1%BA%ADp%20d%E1%BB%B1%20%C3%A1n%20BIM-GIS%20b%E1%BA%A3o%20m%E1%BA%ADt")}">
            Yêu cầu cấp quyền truy cập
          </a>
        </form>
        <p id="bimgis-secret-msg" style="margin-top:10px;font-size:13.5px;color:var(--muted);"></p>
      </div>
      <div class="grid">${features}</div>
    `;

    const form = document.getElementById("bimgis-secret-form");
    const input = document.getElementById("bimgis-secret-code");
    const msg = document.getElementById("bimgis-secret-msg");
    if (form && input && msg) {
      form.addEventListener("submit", (e) => {
        e.preventDefault();
        const val = input.value.trim();
        if (!val) {
          msg.style.color = "var(--red)";
          msg.textContent = "Vui lòng nhập mã dự án hoặc dán đường dẫn được cấp quyền.";
          return;
        }
        if (/^https?:\/\//i.test(val)) {
          window.open(val, "_blank", "noopener");
          msg.style.color = "#15803d";
          msg.textContent = "Đang mở liên kết dự án trong tab mới...";
          return;
        }
        const target = url(`bimgis/index.html?duan=${encodeURIComponent(val)}`);
        window.open(target, "_blank", "noopener");
        msg.style.color = "#15803d";
        msg.textContent = `Đang mở trình xem BIM-GIS 3D cho mã dự án "${val}"...`;
      });
    }
  }

  window.onReady(async () => {
    const pubBox = document.getElementById("bimgis-public-projects");
    const keyBox = document.getElementById("bimgis-key-projects");
    const secBox = document.getElementById("bimgis-security-section");

    if (pubBox) {
      let projects = window.DATA.bimGisFallback || [];
      try {
        const res = await fetch(url("bimgis/published/projects.json"), { cache: "no-store" });
        if (res.ok) {
          const json = await res.json();
          if (Array.isArray(json.projects) && json.projects.length) {
            projects = json.projects;
          }
        }
      } catch (_err) {
        // Fallback sang danh sách mẫu khi mở offline qua file://
      }
      renderPublicProjects(pubBox, projects);
    }

    if (keyBox) {
      renderKeyProjects(keyBox, window.DATA.bimGisTrongDiem || []);
    }

    if (secBox) {
      renderSecuritySection(secBox, window.DATA.bimGisBaoMat || {});
    }
  });
})();
