/* 中文文章页：侧栏目录高亮当前章节 + 阅读进度，并让高亮项始终留在侧栏可视区 */
(function () {
  var list = document.getElementById('toc-list');
  if (!list) return;
  var links = [].slice.call(list.querySelectorAll('a[href^="#"]'));
  var heads = [].slice.call(document.querySelectorAll('article.post h2[id],article.post h3[id]'));
  if (!links.length || !heads.length) return;
  var article = document.querySelector('article.post');
  var fill = document.getElementById('toc-fill');
  var pct = document.getElementById('toc-pct');

  function pageTop(el) { return el.getBoundingClientRect().top + window.scrollY; }

  function setActive(a) {
    links.forEach(function (x) {
      var on = x === a;
      x.classList.toggle('active', on);
      if (on) x.setAttribute('aria-current', 'location');
      else x.removeAttribute('aria-current');
    });
    if (!a) return;
    // 只滚动目录容器本身，不干扰页面阅读位置
    var box = list.getBoundingClientRect(), item = a.getBoundingClientRect();
    if (item.top < box.top + 16) list.scrollTop -= (box.top + 16 - item.top);
    else if (item.bottom > box.bottom - 16) list.scrollTop += (item.bottom - box.bottom + 16);
  }

  function currentHeading() {
    var line = window.scrollY + 100, cur = heads[0];
    for (var i = 0; i < heads.length; i++) {
      if (pageTop(heads[i]) <= line) cur = heads[i]; else break;
    }
    return cur;
  }

  function progress() {
    if (!article) return 0;
    var start = pageTop(article);
    var end = start + article.offsetHeight - window.innerHeight;
    if (end <= start) return 1;
    return Math.min(1, Math.max(0, (window.scrollY - start) / (end - start)));
  }

  function sync() {
    var href = '#' + currentHeading().id;
    var a = links.filter(function (x) { return x.getAttribute('href') === href; })[0];
    setActive(a);
    var p = progress();
    if (fill) fill.style.width = (p * 100).toFixed(1) + '%';
    if (pct) pct.textContent = Math.round(p * 100) + '%';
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
    a.addEventListener('click', function () { setActive(a); });
  });
  sync();
})();

