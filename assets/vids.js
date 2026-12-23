// Click-to-play YouTube videos. Nothing from YouTube's player loads until the visitor presses play.
// In a guide the player replaces the still in place; on an indicator card it opens in a dialog.
(function () {
  function src(id) {
    return 'https://www.youtube-nocookie.com/embed/' + encodeURIComponent(id) + '?autoplay=1&rel=0&playsinline=1';
  }
  function frame(btn) {
    var f = document.createElement('iframe');
    f.src = src(btn.getAttribute('data-yt'));
    f.title = btn.getAttribute('data-title') || 'YouTube video';
    f.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen';
    f.allowFullscreen = true;
    f.referrerPolicy = 'strict-origin-when-cross-origin';
    return f;
  }
  var dlg;
  function dialog() {
    if (dlg) return dlg;
    dlg = document.createElement('dialog');
    dlg.className = 'vid-dlg';
    dlg.setAttribute('aria-label', 'Video');
    dlg.innerHTML = '<div class="vid-dlg-top"><b></b><button type="button" class="vid-close" aria-label="Close the video">&times;</button></div><div class="vid-box"></div>';
    document.body.appendChild(dlg);
    function close() { dlg.querySelector('.vid-box').innerHTML = ''; if (dlg.open) dlg.close(); }
    dlg.querySelector('.vid-close').addEventListener('click', close);
    dlg.addEventListener('click', function (e) { if (e.target === dlg) close(); });
    dlg.addEventListener('close', function () { dlg.querySelector('.vid-box').innerHTML = ''; });
    return dlg;
  }
  document.addEventListener('click', function (e) {
    var btn = e.target.closest && e.target.closest('.vid-btn');
    if (!btn) return;
    e.preventDefault();
    var fig = btn.closest('figure.vid');
    if (fig) {
      var box = document.createElement('div');
      box.className = 'vid-box';
      box.setAttribute('data-kind', btn.getAttribute('data-kind'));
      box.appendChild(frame(btn));
      btn.replaceWith(box);
      return;
    }
    var d = dialog();
    d.querySelector('.vid-dlg-top b').textContent = btn.getAttribute('data-title') || '';
    var b = d.querySelector('.vid-box');
    b.setAttribute('data-kind', btn.getAttribute('data-kind'));
    b.innerHTML = '';
    b.appendChild(frame(btn));
    if (d.showModal) d.showModal(); else window.open('https://www.youtube.com/watch?v=' + btn.getAttribute('data-yt'), '_blank', 'noopener');
  });
})();
