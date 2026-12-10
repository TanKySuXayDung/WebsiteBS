/* =====================================================================
   HERO-NET — Mạng điểm nối động ở hero trang chủ (kiểu vệ tinh/GIS)
   ---------------------------------------------------------------------
   • Canvas siêu nhẹ: ~2KB JS, không thư viện ngoài, không ảnh.
   • Số điểm scale theo bề rộng (giới hạn tối đa) nên không nặng máy yếu.
   • Tự DỪNG khi: đổi tab (document.hidden), hero cuộn khỏi màn hình,
     hoặc người dùng bật "giảm chuyển động" (prefers-reduced-motion).
   • Chỉ vẽ lại khi đang nhìn thấy -> gần như 0% CPU khi không xem.
   ===================================================================== */
(function () {
  window.onReady(function () {
    var hero = document.querySelector("#home.hero-tech") || document.querySelector(".hero-tech");
    var canvas = document.querySelector(".hero-net");
    if (!hero || !canvas) return;

    var ctx = canvas.getContext("2d");
    if (!ctx) return;

    var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

    // Màu theo bộ nhận diện (đỏ BIM / xanh TECH / vàng nhấn)
    var LINE = "39,82,150";     // xanh #275296
    var DOT = "39,82,150";
    var HOT = [[226, 59, 59], [255, 211, 107], [39, 82, 150]]; // vài điểm đỏ/vàng/xanh nổi

    var DPR = Math.min(window.devicePixelRatio || 1, 2);
    var W = 0, H = 0, nodes = [], sats = [], raf = null, visible = true;

    function rand(a, b) { return a + Math.random() * (b - a); }

    function build() {
      var r = hero.getBoundingClientRect();
      W = Math.max(1, Math.round(r.width));
      H = Math.max(1, Math.round(r.height));
      canvas.width = Math.round(W * DPR);
      canvas.height = Math.round(H * DPR);
      canvas.style.width = W + "px";
      canvas.style.height = H + "px";
      ctx.setTransform(DPR, 0, 0, DPR, 0, 0);

      // Mật độ vừa phải, giới hạn tối đa để không nặng (mobile ít điểm hơn)
      var count = Math.round((W * H) / 20000);
      count = Math.max(16, Math.min(count, W < 760 ? 26 : 58));

      nodes = [];
      for (var i = 0; i < count; i++) {
        var hot = i % 7 === 0 ? HOT[i % HOT.length] : null;
        nodes.push({
          x: rand(0, W), y: rand(0, H),
          vx: rand(-0.18, 0.18), vy: rand(-0.18, 0.18),
          r: hot ? rand(2.2, 3.2) : rand(1.1, 2),
          hot: hot
        });
      }

      // Vài "vệ tinh" chạy dọc theo các liên kết để ra cảm giác truyền dữ liệu
      sats = [];
      var nSat = Math.min(5, Math.max(2, Math.round(count / 10)));
      for (var s = 0; s < nSat; s++) sats.push(spawnSat());
    }

    function spawnSat() {
      if (nodes.length < 2) return { a: 0, b: 0, t: 0, sp: 0 };
      var a = (Math.random() * nodes.length) | 0;
      var b = (Math.random() * nodes.length) | 0;
      if (b === a) b = (a + 1) % nodes.length;
      return { a: a, b: b, t: 0, sp: rand(0.004, 0.011) };
    }

    var LINK = 172; // khoảng cách tối đa để nối (px)

    function frame() {
      raf = null;
      ctx.clearRect(0, 0, W, H);

      // cập nhật vị trí điểm
      for (var i = 0; i < nodes.length; i++) {
        var p = nodes[i];
        p.x += p.vx; p.y += p.vy;
        if (p.x < 0 || p.x > W) p.vx *= -1;
        if (p.y < 0 || p.y > H) p.vy *= -1;
      }

      // vẽ đường nối giữa các điểm gần nhau
      for (var a = 0; a < nodes.length; a++) {
        for (var b = a + 1; b < nodes.length; b++) {
          var dx = nodes[a].x - nodes[b].x, dy = nodes[a].y - nodes[b].y;
          var d = Math.sqrt(dx * dx + dy * dy);
          if (d < LINK) {
            var o = (1 - d / LINK) * 0.42;
            ctx.strokeStyle = "rgba(" + LINE + "," + o.toFixed(3) + ")";
            ctx.lineWidth = 1;
            ctx.beginPath();
            ctx.moveTo(nodes[a].x, nodes[a].y);
            ctx.lineTo(nodes[b].x, nodes[b].y);
            ctx.stroke();
          }
        }
      }

      // vệ tinh chạy dọc liên kết
      for (var s = 0; s < sats.length; s++) {
        var st = sats[s];
        var na = nodes[st.a], nb = nodes[st.b];
        if (!na || !nb) { sats[s] = spawnSat(); continue; }
        st.t += st.sp;
        if (st.t >= 1) { sats[s] = spawnSat(); continue; }
        var sx = na.x + (nb.x - na.x) * st.t;
        var sy = na.y + (nb.y - na.y) * st.t;
        ctx.fillStyle = "rgba(226,59,59,0.9)";
        ctx.shadowColor = "rgba(226,59,59,0.8)";
        ctx.shadowBlur = 8;
        ctx.beginPath();
        ctx.arc(sx, sy, 2.1, 0, Math.PI * 2);
        ctx.fill();
        ctx.shadowBlur = 0;
      }

      // vẽ điểm
      for (var k = 0; k < nodes.length; k++) {
        var n = nodes[k];
        if (n.hot) {
          ctx.fillStyle = "rgba(" + n.hot.join(",") + ",0.95)";
          ctx.shadowColor = "rgba(" + n.hot.join(",") + ",0.7)";
          ctx.shadowBlur = 10;
        } else {
          ctx.fillStyle = "rgba(" + DOT + ",0.55)";
          ctx.shadowBlur = 0;
        }
        ctx.beginPath();
        ctx.arc(n.x, n.y, n.r, 0, Math.PI * 2);
        ctx.fill();
        ctx.shadowBlur = 0;
      }

      if (visible && !reduce) raf = requestAnimationFrame(frame);
    }

    function start() { if (!raf && visible && !reduce) raf = requestAnimationFrame(frame); }
    function stop() { if (raf) { cancelAnimationFrame(raf); raf = null; } }

    build();
    // vẽ 1 khung tĩnh cho trường hợp giảm chuyển động
    if (reduce) { frame(); return; }

    // Chỉ chạy khi hero đang hiển thị
    if ("IntersectionObserver" in window) {
      new IntersectionObserver(function (es) {
        visible = es[0].isIntersecting;
        visible ? start() : stop();
      }, { threshold: 0.01 }).observe(hero);
    }
    document.addEventListener("visibilitychange", function () {
      document.hidden ? stop() : start();
    });

    var rt;
    window.addEventListener("resize", function () {
      clearTimeout(rt);
      rt = setTimeout(function () { build(); }, 200);
    });

    start();
  });
})();
