/* =====================================================================
   CAROUSEL — trượt trang cho các khối .carousel (dùng ở trang chủ)
   (chuyển từ file carousel.js cũ, giữ nguyên cách hoạt động)
   ===================================================================== */

window.onReady(function () {
  document.querySelectorAll(".carousel").forEach((carousel) => {
    const track = carousel.querySelector(".carousel-track");
    const pages = carousel.querySelectorAll(".carousel-page");
    const prev = carousel.querySelector(".nav.prev");
    const next = carousel.querySelector(".nav.next");
    if (!track || !prev || !next) return;

    let page = 0;
    function update() {
      track.style.transform = `translateX(-${page * 100}%)`;
      prev.disabled = page === 0;
      next.disabled = page === pages.length - 1;
    }
    prev.addEventListener("click", () => { if (page > 0) { page--; update(); } });
    next.addEventListener("click", () => { if (page < pages.length - 1) { page++; update(); } });
    update();
  });
});
