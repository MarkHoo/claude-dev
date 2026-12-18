/* 中文文章页：目录随滚动高亮当前章节 */
(function () {
  var links = [].slice.call(document.querySelectorAll('.toc-side .toc a'));
  if (!links.length) return;
  var heads = [].slice.call(document.querySelectorAll('article.post h2[id],article.post h3[id]'));
  if (!heads.length) return;

  function pageTop(el) {
    return el.getBoundingClientRect().top + window.scrollY;
  }

  function sync() {
    var line = window.scrollY + 110;
    var current = heads[0].id;
    for (var i = 0; i < heads.length; i++) {
      if (pageTop(heads[i]) <= line) current = heads[i].id;
      else break;
    }
    links.forEach(function (a) {
      var on = a.getAttribute('href') === '#' + current;
      a.classList.toggle('active', on);
      if (on) a.setAttribute('aria-current', 'location');
      else a.removeAttribute('aria-current');
    });
  }

  var queued = false;
  function onScroll() {
    if (queued) return;
    queued = true;
    window.requestAnimationFrame(function () { sync(); queued = false; });
  }

  window.addEventListener('scroll', onScroll, { passive: true });
  window.addEventListener('resize', onScroll);
  links.forEach(function (a) {
    a.addEventListener('click', function () {
      links.forEach(function (x) {
        x.classList.remove('active');
        x.removeAttribute('aria-current');
      });
      a.classList.add('active');
      a.setAttribute('aria-current', 'location');
    });
  });
  sync();
})();
