/* =====================================================================
   LIST.JS — tự vẽ danh sách thẻ (card) từ các file trong thư mục data/
   ---------------------------------------------------------------------
   Cách dùng trong HTML:
     <div class="data-list" data-source="duAn"></div>

   Tùy chọn (thêm vào thẻ div):
     data-source="duAn"            -> tên mảng dữ liệu (duAn, phanMem, thuVien, tinTuc, doiTac)
     data-filter="danhMuc"         -> 1 trường  : hiện nút lọc dạng chip
     data-filter="danhMuc,dinhDang"-> nhiều trường: hiện ô chọn (select)
     data-search="true"            -> hiện ô tìm kiếm
     data-limit="3"                -> chỉ hiện N mục đầu (dùng ở trang chủ)
     data-style="logo"             -> kiểu thẻ chỉ có logo (đối tác)
     data-noi-bat="true"           -> chỉ lấy mục có noiBat: true
     data-danh-muc="Dự án BIM"     -> chỉ lấy mục thuộc 1 danh mục cố định
   Mặc định danh sách sắp xếp theo "ngay" mới nhất (nếu có).
   ===================================================================== */

(function () {
  const isLocal =
    location.hostname === "127.0.0.1" ||
    location.hostname === "localhost" ||
    location.protocol === "file:";

  const url = (p) => {
    const u = window.siteUrl(p);
    if (!u || isLocal || /^https?:\/\//i.test(u)) return u;
    return u.replace(/\.html(?=$|[?#])/i, "");
  };

  // Tên hiển thị cho các bộ lọc
  const FILTER_LABEL = {
    danhMuc: "Danh mục",
    dinhDang: "Định dạng",
    phi: "Miễn phí / Trả phí",
    phanMem: "Phần mềm",
    nguon: "Nguồn",
  };

  const esc = (s) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

  const isLocalHost = window.isAdminMode
    ? window.isAdminMode()
    : (location.hostname === "127.0.0.1" || location.hostname === "localhost" || location.protocol === "file:");

  function card(it, style, source) {
    if (style === "logo") {
      const img = `<img src="${url(it.anh)}" alt="${esc(it.tieuDe)}">`;
      return `<div class="logo-card" title="${esc(it.tieuDe)}">${it.link ? `<a href="${url(it.link)}" target="_blank" rel="noopener">${img}</a>` : img}</div>`;
    }

    const detailBase =
      source === "duAn"
        ? "du-an-chi-tiet.html"
        : source === "tinTuc"
          ? "tin-tuc-chi-tiet.html"
          : "phan-mem/chi-tiet.html";
    const hasRichDetail = Boolean(
      it.id &&
      (source === "duAn" ||
        source === "tinTuc" ||
        it.gioiThieu ||
        it.noiDung ||
        it.youtube ||
        (it.hinhAnh && it.hinhAnh.length) ||
        (it.tinhNang && it.tinhNang.length))
    );
    const detailHref = it.link || (hasRichDetail ? `${detailBase}?id=${encodeURIComponent(it.id)}` : "");
    const isExtDetail = /^https?:\/\//i.test(detailHref);
    const extDetailAttr = isExtDetail ? ' target="_blank" rel="noopener noreferrer"' : "";

    const tags = (it.the || []).map((t) => `<span class="tag">${esc(t)}</span>`).join("");
    const info = (it.thongTin || []).map((t) => `<span>${esc(t)}</span>`).join("");
    const rawBtns = (it.nut || []).slice().filter((b) => !(source === "thuVien" && (!b.href || b.href === "#danh-sach")));
    if (!rawBtns.some((b) => b.href === detailHref) && detailHref) {
      const btnLabel = isExtDetail
        ? (source === "tinTuc" ? "Đọc bài gốc ↗" : "Mở liên kết ↗")
        : (source === "tinTuc"
            ? (it.youtube ? "Xem bài & Video" : "Đọc chi tiết")
            : (it.youtube ? "Giới thiệu & Video" : "Xem chi tiết"));
      rawBtns.unshift({ text: btnLabel, href: detailHref });
    }
    if (source === "thuVien" && !rawBtns.length) {
      rawBtns.push({ text: "Đang cập nhật link tải", href: "#danh-sach" });
    }
    if (isLocalHost && source === "duAn" && it.id) {
      rawBtns.push({ text: "Sửa dự án", href: `http://127.0.0.1:8090/?tab=projects&edit=${encodeURIComponent(it.id)}` });
    }
    if (isLocalHost && source === "thuVien" && it.id) {
      rawBtns.push({ text: "Sửa · Gắn link", href: `http://127.0.0.1:8090/?tab=library&edit=${encodeURIComponent(it.id)}` });
    }
    if (isLocalHost && source === "tinTuc" && it.id) {
      rawBtns.push({ text: "Sửa tin tức", href: `http://127.0.0.1:8090/?tab=news&edit=${encodeURIComponent(it.id)}` });
    }
    const btns = rawBtns.map((b, i) =>
      `<a class="btn ${i === 0 ? "btn-primary" : "btn-ghost"}" href="${url(b.href)}"${/^https?:\/\//i.test(b.href) ? ' target="_blank" rel="noopener noreferrer"' : ""}>${esc(b.text)}</a>`
    ).join("");
    const ngay = it.ngay ? `<span><i class="far fa-calendar"></i> ${new Date(it.ngay).toLocaleDateString("vi-VN")}</span>` : "";
    const ytBadge = it.youtube ? `<span class="badge badge-youtube"><i class="fab fa-youtube"></i> Video</span>` : "";

    return `
      <article class="card">
        ${it.anh ? `<a class="card-img${it.anhLogo ? " is-logo" : ""}" href="${url(detailHref || "#")}"${extDetailAttr}><img src="${url(it.anh)}" alt="${esc(it.tieuDe)}" loading="lazy"></a>` : ""}
        <div class="card-body">
          <div class="card-top">
            ${it.danhMuc ? `<span class="cat">${esc(it.danhMuc)}</span>` : ""}
            <span style="display:inline-flex;gap:6px;align-items:center;flex-wrap:wrap">
              ${ytBadge}
              ${it.nhan ? `<span class="badge badge-${esc(it.mauNhan || "xanh")}">${esc(it.nhan)}</span>` : ""}
            </span>
          </div>
          <h3>${detailHref ? `<a href="${url(detailHref)}"${extDetailAttr}>${esc(it.tieuDe)}</a>` : esc(it.tieuDe)}</h3>
          ${it.moTa ? `<p>${esc(it.moTa)}</p>` : ""}
          ${tags ? `<div class="tags">${tags}</div>` : ""}
          ${info || ngay ? `<div class="meta">${ngay}${info}</div>` : ""}
          ${btns ? `<div class="card-actions">${btns}</div>` : ""}
        </div>
      </article>`;
  }

  function setup(box) {
    const sourceName = box.dataset.source;
    const all = (window.DATA[sourceName] || []).slice();
    const style = box.dataset.style || "";
    const limit = parseInt(box.dataset.limit || "0", 10);
    const fields = (box.dataset.filter || "").split(",").map((s) => s.trim()).filter(Boolean);

    let items = box.dataset.noiBat === "true" ? all.filter((x) => x.noiBat) : all;
    if (box.dataset.danhMuc) items = items.filter((x) => x.danhMuc === box.dataset.danhMuc);
    items.sort((a, b) => (b.ngay || "").localeCompare(a.ngay || ""));

    // Thanh công cụ: tìm kiếm + lọc
    const state = { q: "" };
    const tools = document.createElement("div");
    tools.className = "list-tools";
    let html = "";

    if (box.dataset.search === "true") {
      html += `<div class="search"><i class="fas fa-search"></i><input type="search" placeholder="Tìm kiếm theo tên, từ khóa..."></div>`;
    }
    const values = (f) => [...new Set(items.map((x) => x[f]).filter(Boolean))];

    if (fields.length === 1) {
      const f = fields[0];
      state[f] = "";
      html += `<div class="chips" data-field="${f}"><button class="chip active" data-v="">Tất cả</button>${values(f).map((v) => `<button class="chip" data-v="${esc(v)}">${esc(v)}</button>`).join("")}</div>`;
    } else if (fields.length > 1) {
      html += `<div class="selects">${fields.map((f) => {
        state[f] = "";
        return `<select data-field="${f}"><option value="">${FILTER_LABEL[f] || f}: tất cả</option>${values(f).map((v) => `<option>${esc(v)}</option>`).join("")}</select>`;
      }).join("")}</div>`;
    }

    // Cho phép mở sẵn bộ lọc qua đường dẫn, ví dụ: phan-mem.html?danhMuc=Plugin%20%26%20Add-in
    const params = new URLSearchParams(location.search);
    fields.forEach((f) => { if (params.get(f)) state[f] = params.get(f); });

    const grid = document.createElement("div");
    grid.className = style === "logo" ? "logo-grid" : "card-grid";

    function draw() {
      const q = state.q.toLowerCase();
      let list = items.filter((x) =>
        fields.every((f) => !state[f] || x[f] === state[f]) &&
        (!q || JSON.stringify(x).toLowerCase().includes(q))
      );
      if (limit) list = list.slice(0, limit);
      const addProjectCard = isLocalHost && sourceName === "duAn"
        ? `<a class="card member-add-slot" href="http://127.0.0.1:8090/?tab=projects" target="_blank" rel="noopener" style="border:1.5px dashed #93c5fd;background:#f8fafc;text-decoration:none;color:inherit;justify-content:center;align-items:center;text-align:center;padding:28px 20px;min-height:240px;">
             <div class="member-plus-circle" style="margin:0 auto 14px;"><i class="fas fa-plus"></i></div>
             <h3 style="font-size:18px;margin-bottom:6px;">Thêm / Chỉnh sửa Dự án</h3>
             <p style="font-size:14px;color:var(--muted);">Tải nhiều ảnh · Gắn video YouTube · Nhập giới thiệu chi tiết &amp; Đẩy GitHub</p>
           </a>`
        : "";
      const libCatParam = state.phanMem ? `&cat=${encodeURIComponent(state.phanMem)}` : "";
      const addLibCard = isLocalHost && sourceName === "thuVien"
        ? `<a class="card member-add-slot" href="http://127.0.0.1:8090/?tab=library${libCatParam}" target="_blank" rel="noopener" style="border:1.5px dashed #93c5fd;background:#f8fafc;text-decoration:none;color:inherit;justify-content:center;align-items:center;text-align:center;padding:28px 20px;min-height:220px;">
             <div class="member-plus-circle" style="margin:0 auto 14px;"><i class="fas fa-plus"></i></div>
             <h3 style="font-size:18px;margin-bottom:6px;">Thêm ${esc(state.phanMem || "Tài liệu / Bảng tính")} mới</h3>
             <p style="font-size:14px;color:var(--muted);">Nhập tên, mô tả, gắn link tải Free &amp; tự động đẩy GitHub</p>
           </a>`
        : "";
      const addNewsCard = isLocalHost && sourceName === "tinTuc"
        ? `<a class="card member-add-slot" href="http://127.0.0.1:8090/?tab=news" target="_blank" rel="noopener" style="border:1.5px dashed #93c5fd;background:#f8fafc;text-decoration:none;color:inherit;justify-content:center;align-items:center;text-align:center;padding:28px 20px;min-height:240px;">
             <div class="member-plus-circle" style="margin:0 auto 14px;"><i class="fas fa-plus"></i></div>
             <h3 style="font-size:18px;margin-bottom:6px;">Thêm Tin tức / Bài viết mới</h3>
             <p style="font-size:14px;color:var(--muted);">Đăng bài viết, tải ảnh, gắn video YouTube &amp; đẩy GitHub</p>
           </a>`
        : "";
      const cardsOut = list.map((x) => card(x, style, sourceName)).join("") + addProjectCard + addLibCard + addNewsCard;
      grid.innerHTML = cardsOut ? cardsOut : `<p class="empty">Chưa có nội dung phù hợp.</p>`;
    }

    if (html) {
      tools.innerHTML = html;
      box.appendChild(tools);
      const input = tools.querySelector("input");
      if (input) input.addEventListener("input", () => { state.q = input.value; draw(); });

      tools.querySelectorAll(".chips").forEach((c) => {
        const f = c.dataset.field;
        c.querySelectorAll(".chip").forEach((b) => b.classList.toggle("active", b.dataset.v === state[f]));
        c.addEventListener("click", (e) => {
          const b = e.target.closest(".chip"); if (!b) return;
          c.querySelectorAll(".chip").forEach((x) => x.classList.remove("active"));
          b.classList.add("active"); state[f] = b.dataset.v; draw();
        });
      });
      tools.querySelectorAll("select").forEach((s) => {
        s.value = state[s.dataset.field];
        s.addEventListener("change", () => { state[s.dataset.field] = s.value; draw(); });
      });
    }
    box.appendChild(grid);
    draw();
  }

  window.onReady(() => document.querySelectorAll(".data-list").forEach(setup));
})();
