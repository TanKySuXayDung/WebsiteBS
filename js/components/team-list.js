/* =====================================================================
   TEAM-LIST.JS — Hiển thị Ban lãnh đạo & Nhân sự (có ô dấu + chờ cập nhật
   và nút Thêm nhân sự / ảnh / nội dung khi mở trên máy local)
   ===================================================================== */

(function () {
  const url = window.siteUrl;
  const esc = (s) =>
    String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

  const isLocalHost = window.isAdminMode
    ? window.isAdminMode()
    : (location.hostname === "127.0.0.1" || location.hostname === "localhost" || location.protocol === "file:");

  const MANAGER_TEAM_URL = "http://127.0.0.1:8090/?tab=team";

  window.onReady(() => {
    const root = document.getElementById("team-list-app");
    if (!root) return;

    const list = window.DATA.nhanSu || [];

    const cardsHtml = list
      .map((m) => {
        const tags = (m.kyNang || []).map((t) => `<span class="tag">${esc(t)}</span>`).join("");
        const editHref = `${MANAGER_TEAM_URL}&edit=${encodeURIComponent(m.id || "")}`;

        if (m.placeholder) {
          const avatar = `<div class="member-plus-circle" aria-hidden="true"><i class="fas fa-plus"></i></div>`;
          const inner = `
            ${avatar}
            <div>
              <h3>${esc(m.ten || "Vị trí nhân sự mới")}</h3>
              <div class="role">${esc(m.chucVu || "Đang cập nhật chức danh")}</div>
              ${tags ? `<div class="tags">${tags}</div>` : ""}
              <p>${esc(m.moTa || "Vị trí chờ cập nhật ảnh và thông tin thành viên.")}</p>
              ${
                isLocalHost
                  ? `<div class="member-actions">
                      <a class="btn btn-primary btn-mini-link" href="${editHref}" target="_blank" rel="noopener">
                        <i class="fas fa-user-plus"></i> Thay người vào vị trí (+) này
                      </a>
                    </div>`
                  : ""
              }
            </div>`;
          return `<div class="member member-placeholder">${inner}</div>`;
        }

        const imgSrc = m.anh ? url(m.anh) : url("assets/images/BS-Logo.png");
        return `
          <div class="member">
            <img src="${imgSrc}" alt="${esc(m.ten)}">
            <div>
              <h3>${esc(m.ten)}</h3>
              <div class="role">${esc(m.chucVu)}</div>
              ${tags ? `<div class="tags">${tags}</div>` : ""}
              <p>${esc(m.moTa)}</p>
              ${
                isLocalHost
                  ? `<div class="member-actions">
                      <a class="btn btn-ghost btn-mini-link" href="${editHref}" target="_blank" rel="noopener">
                        <i class="fas fa-pen"></i> Sửa nhân sự
                      </a>
                    </div>`
                  : ""
              }
            </div>
          </div>`;
      })
      .join("");

    const addSlotCard = isLocalHost
      ? `
        <a class="member member-placeholder member-add-slot" href="${MANAGER_TEAM_URL}" target="_blank" rel="noopener">
          <div class="member-plus-circle"><i class="fas fa-plus"></i></div>
          <div>
            <h3>Thêm nhân sự mới</h3>
            <div class="role">Tải ảnh chân dung · Chức danh · Nội dung mô tả</div>
            <p>Bấm vào đây để mở bảng thêm nhân sự tự động và đẩy thẳng lên GitHub.</p>
          </div>
        </a>`
      : "";

    const toolbarHtml = isLocalHost
      ? `
        <div class="team-toolbar">
          <span><i class="fas fa-users" style="color:var(--primary)"></i> Đang hiển thị <strong>${list.filter((x) => !x.placeholder).length}</strong> nhân sự chính thức &amp; <strong>${list.filter((x) => x.placeholder).length}</strong> vị trí dấu (+) chờ bổ sung</span>
          <a class="btn btn-primary" href="${MANAGER_TEAM_URL}" target="_blank" rel="noopener">
            <i class="fas fa-plus"></i> Thêm nhân sự (Ảnh · Nội dung)
          </a>
        </div>`
      : "";

    root.innerHTML = `
      ${toolbarHtml}
      <div class="grid grid-2">
        ${cardsHtml}
        ${addSlotCard}
      </div>
    `;
  });
})();
