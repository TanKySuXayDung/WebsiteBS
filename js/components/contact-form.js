/* =====================================================================
   CONTACT FORM — gửi form qua Formspree, không chuyển trang
   ---------------------------------------------------------------------
   Áp dụng cho mọi <form class="js-contact-form">.
   Tự điền sẵn từ đường dẫn, ví dụ:
     lien-he.html?loai=demo&sanpham=TKX%20BIM%20Tools
   loai: tu-van | bao-gia | demo | ho-tro
   ===================================================================== */

window.onReady(function () {
  const params = new URLSearchParams(location.search);

  document.querySelectorAll("form.js-contact-form").forEach((form) => {
    if (!form.action || form.getAttribute("action") === "") form.action = window.CONTACT.formAction;

    const loai = form.querySelector('[name="loai_yeu_cau"]');
    const sp = form.querySelector('[name="san_pham_dich_vu"]');
    if (loai && params.get("loai")) loai.value = params.get("loai");
    if (sp && params.get("sanpham")) sp.value = params.get("sanpham");

    const msg = form.querySelector(".form-message");

    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      const btn = form.querySelector('button[type="submit"]');
      btn.disabled = true;
      btn.textContent = "Đang gửi...";
      try {
        const res = await fetch(form.action, {
          method: "POST",
          body: new FormData(form),
          headers: { Accept: "application/json" },
        });
        if (!res.ok) throw new Error();
        form.reset();
        msg.className = "form-message ok";
        msg.textContent = "✅ Đã gửi yêu cầu thành công! Chúng tôi sẽ liên hệ lại sớm.";
      } catch {
        msg.className = "form-message err";
        msg.textContent = "❌ Gửi chưa thành công. Vui lòng thử lại hoặc gọi " + window.CONTACT.phone + ".";
      }
      btn.disabled = false;
      btn.textContent = "Gửi yêu cầu";
    });
  });
});
