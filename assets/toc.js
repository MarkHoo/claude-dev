/* 文章页（中/英文）：侧栏目录高亮当前章节 + 阅读进度；窄屏下折叠为可展开目录 */
(function () {
  var list = document.getElementById('toc-list');
  if (!list) return;
  var links = [].slice.call(list.querySelectorAll('a[href^="#"]'));
  var heads = [].slice.call(document.querySelectorAll('article.post h2[id],article.post h3[id]'));
  if (!links.length || !heads.length) return;
  var article = document.querySelector('article.post');
  var fill = document.getElementById('toc-fill');
  var pct = document.getElementById('toc-pct');
  var panel = document.querySelector('.toc-panel');
  var toggle = panel ? panel.querySelector('.toc-toggle') : null;
  var mq = window.matchMedia('(max-width: 820px)');
  var en = document.documentElement.lang === 'en';

  function pageTop(el) { return el.getBoundingClientRect().top + window.scrollY; }

  function setToggleLabel(open) {
    if (!toggle) return;
    toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
    toggle.setAttribute('aria-label', open
      ? (en ? 'Collapse contents' : '收起目录')
      : (en ? 'Expand contents' : '展开目录'));
  }

  function setActive(a) {
    links.forEach(function (x) {
      var on = x === a;
      x.classList.toggle('active', on);
      if (on) x.setAttribute('aria-current', 'location');
      else x.removeAttribute('aria-current');
    });
    if (!a) return;
    // 目录折叠或隐藏时不做容器滚动
    if (list.offsetParent === null) return;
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

  if (panel && toggle) {
    toggle.addEventListener('click', function () {
      var open = panel.classList.toggle('open');
      setToggleLabel(open);
      if (open) window.requestAnimationFrame(sync);
    });
    function collapse() {
      if (panel.classList.contains('open')) {
        panel.classList.remove('open');
        setToggleLabel(false);
      }
    }
    links.forEach(function (a) {
      a.addEventListener('click', function () {
        if (mq.matches) collapse();
      });
    });
    function onMq() { if (!mq.matches) collapse(); }
    if (mq.addEventListener) mq.addEventListener('change', onMq);
    else if (mq.addListener) mq.addListener(onMq);
  }

  links.forEach(function (a) {
    a.addEventListener('click', function () { setActive(a); });
  });
  sync();
})();
