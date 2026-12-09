/* =====================================================================
   TABS — chuyển tab (dùng ở trang chi tiết phần mềm)
   HTML:
     <div class="tabs"><button class="tab-btn active" data-tab="a">A</button>...</div>
     <div class="tab-panel active" id="a">...</div>
   ===================================================================== */

window.onReady(function () {
  document.querySelectorAll(".tabs").forEach((bar) => {
    bar.addEventListener("click", (e) => {
      const btn = e.target.closest(".tab-btn");
      if (!btn) return;
      bar.querySelectorAll(".tab-btn").forEach((b) => b.classList.toggle("active", b === btn));
      document.querySelectorAll(".tab-panel").forEach((p) => p.classList.toggle("active", p.id === btn.dataset.tab));
    });
  });
});
