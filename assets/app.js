
(function(){
  var en=document.documentElement.lang==='en';
  var q=document.getElementById('q'), grid=document.getElementById('grid'),
      chips=document.querySelectorAll('.chip'), cnt=document.getElementById('count');
  if(!grid) return;
  var cards=[].slice.call(grid.querySelectorAll('.card'));
  var cat='all';
  function apply(){
    var kw=(q&&q.value||'').trim().toLowerCase(), n=0;
    cards.forEach(function(c){
      var okCat = cat==='all' || c.dataset.cat===cat;
      var okKw = !kw || c.dataset.text.indexOf(kw)>=0;
      var show = okCat && okKw;
      c.style.display = show ? '' : 'none';
      if(show) n++;
    });
    if(cnt) cnt.textContent = n + ' / ' + cards.length + (en ? ' articles' : ' 篇');
  }
  if(q) q.addEventListener('input', apply);
  [].forEach.call(chips,function(ch){
    ch.addEventListener('click',function(){
      [].forEach.call(chips,function(c){c.classList.remove('on')});
      ch.classList.add('on'); cat=ch.dataset.cat; apply();
    });
  });
  document.addEventListener('keydown',function(e){
    if(e.key==='/' && document.activeElement!==q){ e.preventDefault(); q&&q.focus(); }
  });
  apply();
})();
