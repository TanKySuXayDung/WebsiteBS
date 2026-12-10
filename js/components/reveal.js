/* =====================================================================
   REVEAL.JS — Hiệu ứng "hiện dần khi cuộn tới" cho toàn site.
   Tự gắn vào các khối nội dung phổ biến, không cần sửa HTML từng trang.
   An toàn: nếu trình duyệt không hỗ trợ hoặc lỗi, nội dung vẫn hiện đầy đủ.
   ===================================================================== */
(function () {
  function init() {
    // Người dùng chọn giảm chuyển động -> không làm gì (nội dung hiện bình thường)
    if (window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    if (!("IntersectionObserver" in window)) return;

    var selector = [
      ".blk-title", ".blk-lead",
      ".feature", ".pillar",
      ".sol-card", ".home-service-card", ".stack-card", ".tech-step",
      ".cde-card", ".cde-state", ".cde-benefit",
      ".eco-visual", ".about-eco-card", ".about-media-card",
      ".card", ".logo-card", ".step", ".member", ".hero-metric"
    ].join(",");

    var els = Array.prototype.slice.call(document.querySelectorAll(selector));
    if (!els.length) return;

    // Gắn class ẩn ban đầu + chỉ số nối tiếp trong cùng lưới
    els.forEach(function (el) {
      el.classList.add("reveal");
      var parent = el.parentElement;
      if (parent) {
        var sibs = Array.prototype.slice.call(parent.children).filter(function (c) {
          return c.classList && c.classList.contains("reveal");
        });
        var idx = sibs.indexOf(el);
        if (idx > 0) el.style.setProperty("--i", Math.min(idx, 6));
      }
    });

    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) {
          e.target.classList.add("in");
          io.unobserve(e.target);
        }
      });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.08 });

    els.forEach(function (el) { io.observe(el); });

    // An toàn: sau 2.5s hiện hết, phòng khi observer không kích hoạt
    setTimeout(function () {
      els.forEach(function (el) { el.classList.add("in"); });
    }, 2500);
  }

  if (window.onReady) window.onReady(init);
  else if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
