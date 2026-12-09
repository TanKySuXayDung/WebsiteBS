/* =====================================================================
   BIMGIS-PAGE.JS — Vẽ trang BIM GIS 3D:
   1. Danh sách dự án BIM-GIS 3D công khai (hình ảnh, mô tả, mở 3D, nút thêm/sửa local)
   2. Khu vực Dự án trọng điểm (hình ảnh, mô tả, nút sửa local)
   3. Khu vực Dự án bảo mật riêng ở bên dưới
   ===================================================================== */

(function () {
  const url = window.siteUrl;
  const esc = (s) =>
    String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

  const isLocalHost = window.isAdminMode
    ? window.isAdminMode()
    : (location.hostname === "127.0.0.1" || location.hostname === "localhost" || location.protocol === "file:");

  const MANAGER_BIMGIS_URL = "http://127.0.0.1:8090/?tab=bimgis";

  function formatDate(iso) {
    if (!iso) return "";
    const d = new Date(iso);
    return Number.isNaN(d.getTime()) ? "" : d.toLocaleDateString("vi-VN");
  }

  // publishedLoaded = true khi doc duoc bimgis/published/projects.json:
  // khi do CHI hien cac du an dang xuat ban (du an da xoa se bien mat),
  // danh sach mau chi dung de bo sung anh / mo ta, hoac khi mo offline.
  function mergePublicProjects(publishedProjects, fallbackList, publishedLoaded) {
    const fallbackMap = {};
    (fallbackList || []).forEach((x) => { fallbackMap[x.id] = x; });

    const seen = new Set();
    const merged = [];

    (publishedProjects || []).forEach((p) => {
      const id = String(p.id || "").trim();
      if (!id) return;
      seen.add(id);
      const custom = fallbackMap[id] || {};
      merged.push({
        id,
        name: custom.name || p.name || id,
        anh: custom.anh || "assets/images/hero-bim-tech.jpg",
        model_count: p.model_count ?? custom.model_count ?? 1,
        created_at: p.created_at || custom.created_at || "",
        moTa: custom.moTa || "Mô hình BIM/IFC hiển thị trực tiếp trên bản đồ số 3D (WGS84 / VN-2000).",
        heToaDo: custom.heToaDo || "WGS84 / VN-2000",
        linkUrl: custom.linkUrl || "",
      });
    });

    if (!publishedLoaded) {
      (fallbackList || []).forEach((x) => {
        if (x.id && !seen.has(x.id)) {
          merged.push(x);
        }
      });
    }

    return merged;
  }

  function renderPublicProjects(box, projects) {
    const addCardHtml = isLocalHost
      ? `<a class="card member-add-slot" href="${MANAGER_BIMGIS_URL}" target="_blank" rel="noopener" style="border:1.5px dashed #93c5fd;background:#f8fafc;text-decoration:none;color:inherit;justify-content:center;align-items:center;text-align:center;padding:28px 20px;min-height:280px;">
           <div class="member-plus-circle" style="margin:0 auto 14px;"><i class="fas fa-plus"></i></div>
           <h3 style="font-size:18px;margin-bottom:6px;">Thêm Dự án BIM-GIS 3D mới</h3>
           <p style="font-size:14px;color:var(--muted);">Tải ảnh minh họa · Nhập mô tả · Gắn mã hoặc link mô hình 3D</p>
         </a>`
      : "";

    if (!projects.length && !addCardHtml) {
      box.innerHTML = `<p class="empty">Chưa có dự án BIM-GIS 3D công khai nào được xuất bản.</p>`;
      return;
    }

    box.innerHTML = `
      <div class="card-grid">
        ${projects
          .map((p) => {
            const openHref = p.linkUrl
              ? url(p.linkUrl)
              : url(`bimgis/index.html?duan=${encodeURIComponent(p.id)}`);
            const imgSrc = url(p.anh || "assets/images/hero-bim-tech.jpg");
            const dateStr = formatDate(p.created_at);
            const count = Number(p.model_count || 0);
            const editHref = `${MANAGER_BIMGIS_URL}&kind=public&edit=${encodeURIComponent(p.id)}`;
            return `
              <article class="card">
                <a class="card-img" href="${openHref}" target="_blank" rel="noopener">
                  <img src="${imgSrc}" alt="${esc(p.name || p.id)}" loading="lazy">
                </a>
                <div class="card-body">
                  <div class="card-top">
                    <span class="cat">BIM GIS 3D</span>
                    <span class="badge badge-xanh">${count} mô hình</span>
                  </div>
                  <h3><a href="${openHref}" target="_blank" rel="noopener">${esc(p.name || p.id)}</a></h3>
                  <p>${esc(p.moTa || "Mô hình BIM/IFC hiển thị trực tiếp trên bản đồ số 3D (WGS84 / VN-2000).")}</p>
                  <div class="meta">
                    ${dateStr ? `<span><i class="far fa-calendar"></i> ${esc(dateStr)}</span>` : ""}
                    <span><i class="fas fa-hashtag"></i> ${esc(p.id)}</span>
                    ${p.heToaDo ? `<span><i class="fas fa-globe"></i> ${esc(p.heToaDo)}</span>` : ""}
                  </div>
                  <div class="card-actions">
                    <a class="btn btn-primary" href="${openHref}" target="_blank" rel="noopener">
                      <i class="fas fa-cube"></i> Mở mô hình 3D
                    </a>
                    ${isLocalHost ? `<a class="btn btn-ghost" href="${editHref}" target="_blank" rel="noopener"><i class="fas fa-pen"></i> Sửa · Ảnh</a>` : ""}
                  </div>
                </div>
              </article>`;
          })
          .join("")}
        ${addCardHtml}
      </div>`;
  }

  function renderKeyProjects(box, items) {
    if (!items.length) {
      box.innerHTML = `<p class="empty">Chưa có dự án trọng điểm nào đang được xuất bản.</p>`;
      return;
    }
    box.innerHTML = `
      <div class="card-grid">
        ${items
          .map((it, idx) => {
            const openHref = it.duAnId
              ? url(`bimgis/index.html?duan=${encodeURIComponent(it.duAnId)}`)
              : url("bimgis/index.html");
            const imgSrc = url(it.anh || "assets/images/hero-bim-tech.jpg");
            const meta = (it.thongTin || []).map((t) => `<span>${esc(t)}</span>`).join("");
            const keyId = it.id || `trong-diem-${idx + 1}`;
            const editHref = `${MANAGER_BIMGIS_URL}&kind=key&edit=${encodeURIComponent(keyId)}`;
            return `
              <article class="card">
                <a class="card-img" href="${openHref}" target="_blank" rel="noopener">
                  <img src="${imgSrc}" alt="${esc(it.tieuDe)}" loading="lazy">
                </a>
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
                    ${isLocalHost ? `<a class="btn btn-ghost" href="${editHref}" target="_blank" rel="noopener"><i class="fas fa-pen"></i> Sửa · Ảnh</a>` : ""}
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
    const adminBar = document.getElementById("bimgis-admin-bar");
    const pubBox = document.getElementById("bimgis-public-projects");
    const keyBox = document.getElementById("bimgis-key-projects");
    const secBox = document.getElementById("bimgis-security-section");

    let published = [];
    let publishedLoaded = false;
    if (pubBox || keyBox) {
      try {
        const res = await fetch(url("bimgis/published/projects.json"), { cache: "no-store" });
        if (res.ok) {
          const json = await res.json();
          if (Array.isArray(json.projects)) {
            published = json.projects;
            publishedLoaded = true;
          }
        }
      } catch (_err) {
        // Fallback sang danh sách mẫu khi mở offline qua file://
      }
    }
    if (pubBox) {
      const projects = mergePublicProjects(published, window.DATA.bimGisFallback || [], publishedLoaded);
      renderPublicProjects(pubBox, projects);
      if (adminBar) {
        if (isLocalHost) {
          adminBar.hidden = false;
          adminBar.innerHTML = `
            <span><i class="fas fa-globe-asia" style="color:var(--primary)"></i> Đang hiển thị <strong>${projects.length}</strong> dự án BIM-GIS 3D (có ảnh minh họa &amp; mô tả)</span>
            <a class="btn btn-primary" href="${MANAGER_BIMGIS_URL}" target="_blank" rel="noopener">
              <i class="fas fa-plus"></i> Thêm / Sửa Dự án BIM-GIS 3D
            </a>`;
        } else {
          adminBar.hidden = true;
        }
      }
    }

    if (keyBox) {
      // Du an trong diem tro toi du an da xoa -> an di (tru khi mo offline)
      const liveIds = new Set(published.map((p) => String(p.id || "").trim()));
      const keyList = (window.DATA.bimGisTrongDiem || []).filter(
        (it) => !publishedLoaded || !it.duAnId || liveIds.has(it.duAnId)
      );
      renderKeyProjects(keyBox, keyList);
    }

    if (secBox) {
      renderSecuritySection(secBox, window.DATA.bimGisBaoMat || {});
    }
  });
})();
