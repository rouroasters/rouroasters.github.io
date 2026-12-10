/* ROU Roasters｜分享列。沒有第三方追蹤。
   需要複製的按鈕（IG 複製分享、複製連結）和「更多分享」在 HTML 裡預設 hidden，
   由這支腳本在瀏覽器支援時才顯示，沒有 JS 時只看到 LINE / Threads / Facebook 三個連結。 */
(function () {
  'use strict';
  var boxes = document.querySelectorAll('[data-share-title]');
  if (!boxes.length) return;

  function copyText(text) {
    if (navigator.clipboard && window.isSecureContext) {
      return navigator.clipboard.writeText(text);
    }
    return new Promise(function (resolve, reject) {
      var ta = document.createElement('textarea');
      ta.value = text;
      ta.setAttribute('readonly', '');
      ta.style.position = 'fixed';
      ta.style.top = '-1000px';
      document.body.appendChild(ta);
      ta.select();
      var ok = false;
      try { ok = document.execCommand('copy'); } catch (e) { ok = false; }
      document.body.removeChild(ta);
      ok ? resolve() : reject(new Error('copy failed'));
    });
  }

  function flash(btn, message) {
    var label = btn.querySelector('.share-label');
    if (label) {
      if (!btn.dataset.label) btn.dataset.label = label.textContent;
      label.textContent = message;
      clearTimeout(btn._t);
      btn._t = setTimeout(function () { label.textContent = btn.dataset.label; }, 2500);
    }
    btn.classList.add('is-done');
    setTimeout(function () { btn.classList.remove('is-done'); }, 2500);
  }

  Array.prototype.forEach.call(boxes, function (box) {
    var title = box.getAttribute('data-share-title');
    var url = box.getAttribute('data-share-url') || location.href.split('#')[0];
    var status = box.querySelector('.share-status');
    var fallback = box.querySelector('.share-fallback');

    function say(msg) { if (status) status.textContent = msg; }

    var ig = box.querySelector('[data-share="ig"]');
    var copy = box.querySelector('[data-share="copy"]');
    var native = box.querySelector('[data-share="native"]');

    if (ig) {
      ig.hidden = false;
      ig.addEventListener('click', function () {
        copyText(title + '\n' + url + '\n@rouroasters').then(function () {
          flash(ig, '已複製（含 @rouroasters）');
          say('已複製標題、連結和 @rouroasters，可以直接貼到 IG 限動或貼文。');
          if (fallback) fallback.hidden = true;
        }, function () {
          if (fallback) fallback.hidden = false;
          say('無法自動複製，請手動複製連結。');
        });
      });
    }
    if (copy) {
      copy.hidden = false;
      copy.addEventListener('click', function () {
        copyText(url).then(function () {
          flash(copy, '已複製連結');
          say('已複製連結。');
          if (fallback) fallback.hidden = true;
        }, function () {
          if (fallback) fallback.hidden = false;
          say('無法自動複製，請手動複製連結。');
        });
      });
    }
    if (native && typeof navigator.share === 'function') {
      native.hidden = false;
      native.addEventListener('click', function () {
        navigator.share({ title: title, text: '@rouroasters', url: url }).catch(function () {});
      });
    }
  });
})();
