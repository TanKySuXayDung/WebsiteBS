/* =====================================================================
   HEADER — vẽ thanh menu từ js/config/menu.js
   Trang nào có <div id="site-header"></div> sẽ được chèn menu vào đó.
   ===================================================================== */

(function () {
  const url = window.siteUrl;

  function currentFile() {
    if (location.pathname.includes("/bai-viet/")) return "tin-tuc.html";
    if (location.pathname.includes("/phan-mem/")) return "giai-phap-bim.html";
    const file = location.pathname.split("/").pop() || "index.html";
    if (file === "cung-cap-bsvn-bim.html" || file === "cung-cap-cde.html" || file === "bim-gis-3d.html") {
      return "giai-phap-bim.html";
    }
    return file;
  }

  function render() {
    const box = document.getElementById("site-header");
    if (!box) return;
    const here = currentFile();

    const items = window.MENU.map((m) => {
      const active = m.href.split("#")[0] === here ? " active" : "";
      const sub = m.sub
        ? `<div class="dropdown">${m.sub.map((s) => `<a href="${url(s.href)}">${s.text}</a>`).join("")}</div>`
        : "";
      return `<div class="nav-item${m.sub ? " has-sub" : ""}">
        <a class="nav-link${active}${m.button ? " nav-btn" : ""}" href="${url(m.href)}">
          ${m.text}${m.sub ? ' <i class="fas fa-angle-down"></i>' : ""}
        </a>${sub}
      </div>`;
    }).join("");

    box.outerHTML = `
      <header class="site-header">
      <a class="logo" href="${url("index.html")}">
        <img src="${url("assets/images/BS-Logo.png")}" alt="BIMTECHVN">
        <span><span class="red">BIM</span><span class="blue">TECH</span><span class="red">VN</span></span>
      </a>
        <button class="menu-toggle" aria-label="Mở menu"><i class="fas fa-bars"></i></button>
        <nav class="main-nav">${items}</nav>
      </header>`;

    // Menu trên điện thoại
    const nav = document.querySelector(".main-nav");
    document.querySelector(".menu-toggle").addEventListener("click", () => nav.classList.toggle("open"));
    document.querySelectorAll(".has-sub > .nav-link").forEach((a) => {
      a.addEventListener("click", (e) => {
        const item = a.parentElement;
        if (window.innerWidth <= 1180 && !item.classList.contains("open")) {
          e.preventDefault();               // chạm lần 1: mở menu con
          item.classList.add("open");
        }
      });
    });
  }

  window.onReady(render);
})();
