/* ROU Roasters — 文章頁小功能
   1. 文末「還想知道什麼？」問答：點問題展開／收合（沒有 JS 時答案直接全部顯示）
   2. 右下角「回到頂端」按鈕：往下捲超過 360px 才出現 */
(function () {
  "use strict";

  // ---- FAQ ----
  var faq = document.querySelector(".faq");
  if (faq) {
    faq.classList.add("is-ready");
    var items = faq.querySelectorAll(".faq-item");
    Array.prototype.forEach.call(items, function (item) {
      var btn = item.querySelector(".faq-btn");
      if (!btn) return;
      btn.setAttribute("aria-expanded", "false");
      btn.addEventListener("click", function () {
        var open = item.classList.toggle("is-open");
        btn.setAttribute("aria-expanded", open ? "true" : "false");
      });
    });
  }

  // ---- 回到頂端 ----
  var top = document.querySelector(".back-to-top");
  if (top) {
    var THRESHOLD = 360;
    var ticking = false;
    var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    top.hidden = false;
    var update = function () {
      ticking = false;
      top.classList.toggle("is-visible", (window.pageYOffset || document.documentElement.scrollTop) > THRESHOLD);
    };
    window.addEventListener("scroll", function () {
      if (!ticking) { ticking = true; window.requestAnimationFrame(update); }
    }, { passive: true });
    top.addEventListener("click", function () {
      window.scrollTo({ top: 0, behavior: reduce ? "auto" : "smooth" });
    });
    update();
  }
})();
