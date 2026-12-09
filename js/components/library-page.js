/* =====================================================================
   LIBRARY-PAGE.JS — Thẻ chọn nhanh danh mục phần mềm trong Thư viện
   (AutoCAD, Revit, Civil 3D, InfraWorks, Navisworks, Tài liệu BIM chung...)
   ===================================================================== */

(function () {
  const esc = (s) =>
    String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

  const PRESET_CATS = [
    { key: "Bảng tính", label: "Bảng tính", icon: "fas fa-file-excel", desc: "Cống hộp, Hố ga, Tường chắn, Áo đường" },
    { key: "AutoCAD", label: "AutoCAD", icon: "fas fa-drafting-compass", desc: "Lisp, Block động, Hatch, Template DWT" },
    { key: "Revit", label: "Revit", icon: "fas fa-building", desc: "Revit Family, Template RVT, Video" },
    { key: "Civil 3D", label: "Civil 3D", icon: "fas fa-road", desc: "Template đường, Subassembly PKT, Style" },
    { key: "InfraWorks", label: "InfraWorks", icon: "fas fa-globe-asia", desc: "Địa hình BIM-GIS, Phối cảnh cầu đường" },
    { key: "Navisworks", label: "Navisworks", icon: "fas fa-cubes", desc: "Rule Clash Detection, Search Set, 4D" },
    { key: "Chung", label: "BIM & CDE chung", icon: "fas fa-book-open", desc: "Tiêu chuẩn, BEP, Biểu mẫu ISO 19650" },
  ];

  const isLocalHost = window.isAdminMode
    ? window.isAdminMode()
    : (location.hostname === "127.0.0.1" || location.hostname === "localhost" || location.protocol === "file:");

  const MANAGER_LIB_URL = "http://127.0.0.1:8090/?tab=library";

  window.onReady(() => {
    const adminBar = document.getElementById("lib-admin-bar");
    if (adminBar) {
      if (isLocalHost) {
        const count = (window.DATA.thuVien || []).length;
        adminBar.hidden = false;
        adminBar.innerHTML = `
          <span><i class="fas fa-download" style="color:var(--primary)"></i> Thư viện Free — đang có <strong>${count}</strong> tài liệu &amp; công cụ miễn phí</span>
          <a class="btn btn-primary" href="${MANAGER_LIB_URL}" target="_blank" rel="noopener">
            <i class="fas fa-plus"></i> Thêm tài liệu &amp; Link tải
          </a>`;
      } else {
        adminBar.hidden = true;
      }
    }

    const catsBox = document.getElementById("lib-cats");
    const statusBox = document.getElementById("lib-active-bar");
    const dataBox = document.querySelector('.data-list[data-source="thuVien"]');
    if (!catsBox || !dataBox) return;

    const items = window.DATA.thuVien || [];
    const counts = items.reduce((acc, item) => {
      const k = (item.phanMem || "").trim();
      if (k) acc[k] = (acc[k] || 0) + 1;
      return acc;
    }, {});

    // Giữ thứ tự ưu tiên + tự động thêm phần mềm mới nếu có trong data/thu-vien.js
    const seen = new Set(PRESET_CATS.map((c) => c.key));
    const cats = [{ key: "", label: "Tất cả thư viện", icon: "fas fa-layer-group", desc: "Toàn bộ tài liệu & công cụ" }, ...PRESET_CATS];
    Object.keys(counts).forEach((k) => {
      if (!seen.has(k)) {
        cats.push({ key: k, label: k, icon: "fas fa-folder-open", desc: `Tài liệu chuyên đề ${k}` });
      }
    });

    const swSelect = dataBox.querySelector('select[data-field="phanMem"]');

    function currentFilter() {
      if (swSelect) return swSelect.value || "";
      return new URLSearchParams(location.search).get("phanMem") || "";
    }

    function renderBar(activeKey) {
      if (!statusBox) return;
      if (!activeKey) {
        statusBox.hidden = true;
        return;
      }
      const found = cats.find((c) => c.key === activeKey);
      const label = found ? found.label : activeKey;
      statusBox.hidden = false;
      statusBox.innerHTML = `
        <span><i class="fas fa-filter" style="color:var(--primary)"></i> Đang lọc mục: <strong>${esc(label)}</strong></span>
        <button type="button" class="btn btn-ghost" data-reset-lib="1" style="padding:6px 14px;font-size:13.5px;">Xem tất cả</button>
      `;
    }

    function updateActiveCards() {
      const activeKey = currentFilter();
      catsBox.querySelectorAll(".sw-cat").forEach((el) => {
        el.classList.toggle("active", (el.dataset.key || "") === activeKey);
      });
      renderBar(activeKey);
    }

    catsBox.innerHTML = cats
      .map((c) => {
        const count = c.key ? counts[c.key] || 0 : items.length;
        const href = c.key ? `thu-vien.html?phanMem=${encodeURIComponent(c.key)}#danh-sach` : "thu-vien.html#danh-sach";
        return `
          <a class="sw-cat" href="${href}" data-key="${esc(c.key)}">
            <i class="${c.icon}"></i>
            <b>${esc(c.label)}</b>
            <span>${esc(c.desc)}</span>
            <span class="lib-count">${count} mục</span>
          </a>`;
      })
      .join("");

    function applyFilter(key, shouldScroll) {
      if (swSelect) {
        swSelect.value = key;
        swSelect.dispatchEvent(new Event("change", { bubbles: true }));
      }
      const url = new URL(location.href);
      if (key) url.searchParams.set("phanMem", key);
      else url.searchParams.delete("phanMem");
      history.replaceState(null, "", url.pathname + url.search + "#danh-sach");
      updateActiveCards();
      if (shouldScroll) {
        const target = document.getElementById("danh-sach");
        if (target) target.scrollIntoView({ behavior: "smooth", block: "start" });
      }
    }

    catsBox.addEventListener("click", (e) => {
      const card = e.target.closest(".sw-cat");
      if (!card) return;
      e.preventDefault();
      applyFilter(card.dataset.key || "", true);
    });

    if (statusBox) {
      statusBox.addEventListener("click", (e) => {
        if (e.target.closest("[data-reset-lib]")) applyFilter("", false);
      });
    }

    if (swSelect) {
      swSelect.addEventListener("change", () => {
        const url = new URL(location.href);
        if (swSelect.value) url.searchParams.set("phanMem", swSelect.value);
        else url.searchParams.delete("phanMem");
        history.replaceState(null, "", url.pathname + url.search + (swSelect.value ? "#danh-sach" : ""));
        updateActiveCards();
      });
    }

    updateActiveCards();
  });
})();
