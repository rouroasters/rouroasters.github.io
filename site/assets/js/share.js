/* ROU Roasters｜分享列。沒有第三方追蹤。
   - 需要 JS 的按鈕（IG 限動分享、複製連結、更多分享）在 HTML 裡預設 hidden，
     由這支腳本在瀏覽器支援時才顯示；沒有 JS 時只看到 LINE / Threads / Facebook 三個連結。
   - IG 限動分享（data-ig-post-url 為空時）：
       1. 先把「標題＋網址＋@rouroasters」寫進剪貼簿（失敗不阻斷）。
       2. 瀏覽器支援分享圖片檔（navigator.canShare({files})）→ 直接叫出系統分享選單，
          手機可選 Instagram 或儲存圖片。
       3. 不支援（例如桌機）→ 彈出預覽 Modal：下載 9:16 限動圖、複製連結與 @rouroasters。
   - data-ig-post-url 有填時，IG 按鈕是外連 <a>（IG 轉發限動），這支腳本不處理它。 */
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
    // 圖示版分享列沒有文字標籤：改用區塊裡的狀態列顯示提示
    var box = btn.closest('[data-share-title]');
    var st = box && box.querySelector('.share-status');
    if (st && (!label || getComputedStyle(label).position === 'absolute')) {
      st.textContent = message;
      clearTimeout(st._t);
      st._t = setTimeout(function () { st.textContent = ''; }, 2500);
    }
  }

  /* ---------- 限動圖預覽 Modal（整個頁面共用一個） ---------- */
  var modal = null, lastFocus = null;

  function buildModal() {
    if (modal) return modal;
    modal = document.createElement('div');
    modal.className = 'story-modal';
    modal.hidden = true;
    modal.innerHTML =
      '<div class="story-modal__backdrop" data-close></div>' +
      '<div class="story-modal__dialog" role="dialog" aria-modal="true" aria-labelledby="story-modal-title">' +
        '<button class="story-modal__close" type="button" data-close aria-label="關閉">×</button>' +
        '<h2 id="story-modal-title">分享到 IG 限動</h2>' +
        '<img class="story-modal__img" alt="9:16 IG 限動分享圖預覽" width="1080" height="1920">' +
        '<div class="story-modal__actions">' +
          '<a class="share-btn story-modal__download" download="rou-roasters-story.jpg">下載 9:16 限動圖</a>' +
          '<button class="share-btn story-modal__copy" type="button"><span class="share-label">複製連結與 @rouroasters</span></button>' +
        '</div>' +
        '<p class="story-modal__note">打開 IG 限動，放上這張圖片，用連結貼紙貼上文章連結，並標記 <span class="nowrap">@rouroasters</span>。</p>' +
        '<p class="story-modal__status" role="status" aria-live="polite"></p>' +
      '</div>';
    document.body.appendChild(modal);

    modal.addEventListener('click', function (e) {
      if (e.target.hasAttribute('data-close')) closeModal();
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && !modal.hidden) closeModal();
    });
    modal.querySelector('.story-modal__copy').addEventListener('click', function () {
      var btn = this;
      copyText(modal._copyText).then(function () {
        flash(btn, '已複製連結與 @rouroasters');
        modal.querySelector('.story-modal__status').textContent = '已複製，可以貼到 IG 限動的連結貼紙或文字。';
      }, function () {
        modal.querySelector('.story-modal__status').textContent = '無法自動複製，請長按網址列手動複製。';
      });
    });
    return modal;
  }

  function openModal(storySrc, copyTextValue) {
    var m = buildModal();
    m._copyText = copyTextValue;
    m.querySelector('.story-modal__img').src = storySrc;
    m.querySelector('.story-modal__download').href = storySrc;
    m.querySelector('.story-modal__status').textContent = '';
    lastFocus = document.activeElement;
    m.hidden = false;
    document.documentElement.classList.add('story-modal-open');
    m.querySelector('.story-modal__close').focus();
  }

  function closeModal() {
    if (!modal) return;
    modal.hidden = true;
    document.documentElement.classList.remove('story-modal-open');
    if (lastFocus && lastFocus.focus) lastFocus.focus();
  }

  /* ---------- 每個分享區塊 ---------- */
  Array.prototype.forEach.call(boxes, function (box) {
    var title = box.getAttribute('data-share-title');
    var url = box.getAttribute('data-share-url') || location.href.split('#')[0];
    var storyAttr = box.getAttribute('data-story-image');
    var status = box.querySelector('.share-status');
    var fallback = box.querySelector('.share-fallback');
    var shareText = title + '\n' + url + '\n@rouroasters';

    function say(msg) { if (status) status.textContent = msg; }

    var ig = box.querySelector('button[data-share="ig"]');
    var copy = box.querySelector('[data-share="copy"]');
    var native = box.querySelector('[data-share="native"]');

    /* 預先抓限動圖，點擊時才能在同一次點擊裡直接叫出系統分享選單（iOS 需要） */
    var storyPromise = null;
    function storySrc() { return new URL(storyAttr, location.href).href; }
    function loadStory() {
      if (!storyPromise) {
        storyPromise = fetch(storySrc()).then(function (r) {
          if (!r.ok) throw new Error('story image ' + r.status);
          return r.blob();
        }).then(function (blob) {
          return new File([blob], 'rou-roasters-story.jpg', { type: 'image/jpeg' });
        });
        storyPromise.catch(function () { storyPromise = null; });
      }
      return storyPromise;
    }
    function canShareFiles(file) {
      try { return !!(navigator.share && navigator.canShare && navigator.canShare({ files: [file] })); }
      catch (e) { return false; }
    }

    if (ig) {
      if (storyAttr) loadStory();
      ig.hidden = false;
      ig.addEventListener('click', function () {
        // 1. 先複製，失敗不阻斷
        var copied = copyText(shareText).then(function () { return true; }, function () { return false; });

        if (!storyAttr) { // 沒有限動圖：只複製
          copied.then(function (ok) {
            if (ok) { flash(ig, '已複製（含 @rouroasters）'); say('已複製標題、連結和 @rouroasters，可以直接貼到 IG 限動或貼文。'); }
            else { if (fallback) fallback.hidden = false; say('無法自動複製，請手動複製連結。'); }
          });
          return;
        }

        loadStory().then(function (file) {
          if (!canShareFiles(file)) { openModal(storySrc(), shareText); return; }
          return navigator.share({ files: [file], title: title, text: '@rouroasters ' + url }).then(function () {
            copied.then(function (ok) {
              say(ok ? '已複製連結，選 Instagram 發限動後可直接貼上。' : '分享完成。若要附上連結，可以再按「複製連結」。');
            });
          }, function (err) {
            // 取消系統分享選單（AbortError）或分享失敗：改顯示預覽 Modal，方便手動下載限動圖
            openModal(storySrc(), shareText);
          });
        }, function () {
          openModal(storySrc(), shareText);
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
