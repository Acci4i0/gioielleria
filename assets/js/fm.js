/* Movimenti di claudetype.com con gli stessi valori, codice riscritto. */
(function () {
  'use strict';
  var root = document.documentElement, $ = function (s, c) { return (c || document).querySelector(s); }, $$ = function (s, c) { return [].slice.call((c || document).querySelectorAll(s)); };
  var reduce = matchMedia('(prefers-reduced-motion: reduce)'), desk = matchMedia('(min-width: 768px)');
  var SNAPPY = 'cubic-bezier(.19,1,.22,1)';
  var wait = function (ms) { return new Promise(function (r) { setTimeout(r, ms); }); };

  // ---------- monogramma: 60 fotogrammi a 30 fps, velocità 1 o 2 ----------
  var FRAME = 1000 / 30, DRAW = { main: [0, 60, 'cubic-bezier(.936,0,.733,1)'], bar: [35, 45, 'linear'], gem: [48, 55, 'cubic-bezier(.667,0,.733,1)'] }, ERASE = { main: [0, 60], bar: [8, 23], gem: [7, 16] };
  function runMono(svg, speed, erase) {
    if (reduce.matches) return;
    $$('mask path', svg).forEach(function (p) {
      var k = (erase ? ERASE : DRAW)[p.dataset.d];
      p.getAnimations().forEach(function (a) { a.cancel(); });
      p.animate({ strokeDashoffset: erase ? [0, -1.02] : [1.02, 0] }, { delay: k[0] * FRAME / speed, duration: (k[1] - k[0]) * FRAME / speed, easing: erase ? 'linear' : k[2], fill: 'both' });
    });
  }
  // avanti/indietro come nel Lottie: se è a metà, inverte il verso; se è finito, parte l'altra metà
  function toggleMono(svg, on) {
    var as = [].concat.apply([], $$('mask path', svg).map(function (p) { return p.getAnimations(); }));
    if (as.some(function (a) { return a.playState === 'running'; })) as.forEach(function (a) { a.reverse(); });
    else runMono(svg, 2, !on);
  }

  if (reduce.matches) $$('.grad').forEach(function (g) { g.pauseAnimations(); });

  // ---------- Lenis ----------
  var lenis = null;
  if (!reduce.matches && window.Lenis) { lenis = new Lenis({ lerp: .2, smoothWheel: true, syncTouch: false, autoRaf: true }); window.lenis = lenis; }

  // ---------- preloader: pronto dopo 1,4 s, via dopo altri 0,5 s ----------
  function ready() { root.classList.add('ready'); start(); }
  if (root.classList.contains('no-loader')) requestAnimationFrame(function () { requestAnimationFrame(ready); });
  else {
    runMono($('.mono-loader'), 2); try { sessionStorage.fmLoaded = 1; } catch (e) {}
    wait(1400).then(function () { ready(); return wait(500); }).then(function () { $('.loader').remove(); });
  }

  // ---------- immagini: opacità al caricamento ----------
  $$('.media-fade img').forEach(function (i) { var f = i.closest('.media-fade'), on = function () { f.classList.add('on'); }; if (i.complete && i.naturalWidth) on(); else { i.addEventListener('load', on); i.addEventListener('error', on); } });

  // ---------- video: versione leggera sui telefoni, partono solo quando sono in vista ----------
  var SRC = { 'mano-fuoco': ['540', '1080'], bracciale: ['640', '640'] };
  $$('video[data-video]').forEach(function (v) { v.closest('.media-fade').classList.add('on'); });
  var vo = new IntersectionObserver(function (es) { es.forEach(function (e) {
    var v = e.target;
    if (e.isIntersecting) {
      if (!v.src) { var s = SRC[v.dataset.video]; v.src = 'assets/video/' + v.dataset.video + '-' + s[innerWidth < 768 ? 0 : 1] + '.mp4'; }
      if (!reduce.matches) { var pr = v.play(); if (pr) pr.catch(function () {}); }
    } else if (v.src) v.pause();
  }); }, { rootMargin: '200px 0px' });
  $$('video[data-video]').forEach(function (v) { vo.observe(v); });

  function start() {
    // logo della hero: il monogramma si disegna, poi le scritte si scoprono (CSS)
    var hm = $('.mono-hero'); if (hm) runMono(hm, 1);

    // comparse HT / Lx, una volta sola
    var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }); }, { threshold: .15 });
    $$('[data-reveal]').forEach(function (r) { if (r.dataset.reveal === 'group') $$('[data-item]', r).forEach(function (x, i) { x.style.setProperty('--d', i * .1 + 's'); }); io.observe(r); });

    // MediaBlock: y ±50 in 1,6 s, scala 1.1→1 in 2,3 s, si ripete. Entra dal basso: +50 e zoom. Dall'alto: −50 senza zoom.
    if (!reduce.matches) {
      var mo = new IntersectionObserver(function (es) { es.forEach(function (e) {
        var el = e.target, z = $('.media-zoom', el);
        if (e.isIntersecting) {
          if (el._in) return; el._in = true;
          var k = el._from === undefined ? 1 : el._from;
          el._a = [el.animate({ transform: ['translateY(' + 50 * k + 'px)', 'none'] }, { duration: 1600, easing: SNAPPY, fill: 'both' }), z.animate({ transform: ['scale(' + (k === 1 ? 1.1 : 1) + ')', 'none'] }, { duration: 2300, easing: SNAPPY, fill: 'both' })];
        } else if (el._in !== undefined || el._from === undefined) { el._in = false; el._from = e.boundingClientRect.top < 0 ? -1 : 1; if (!el._a) el._a = 0; }
      }); });
      $$('[data-media]:not(.static)').forEach(function (m) { mo.observe(m); });
    }

    // monogrammi che si ridisegnano ogni volta che entrano in vista (velocità 1)
    var mi = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) runMono(e.target, 1); }); }, { threshold: .2 });
    $$('.mono-inview, .mono-orn').forEach(function (m) { mi.observe(m); });

    // parallassi
    var titles = $$('[data-title]'), prev = $('[data-preview]'), stick = $('.sticky-move');
    function onScroll() {
      var vh = innerHeight;
      if (desk.matches) titles.forEach(function (t) { var r = t.getBoundingClientRect(), p = Math.min(Math.max(-r.top / r.height, 0), 1); $('.title-in', t).style.transform = 'translateY(' + p * .75 * r.height + 'px)'; });
      else titles.forEach(function (t) { $('.title-in', t).style.transform = ''; });
      if (prev) { var b = prev.getBoundingClientRect(), p = Math.min(Math.max((vh - b.top) / (vh + b.height), 0), 1), q = Math.min(Math.max(-b.bottom / vh, 0), 1); stick.style.transform = 'translateY(' + (-vh + p * vh + q * .5 * vh) + 'px)'; }
    }
    if (!reduce.matches) { addEventListener('scroll', onScroll, { passive: true }); addEventListener('resize', onScroll); onScroll(); }
  }

  // ---------- pagina categoria: filtri, brand, ordinamento, "Mostra altri" (12 alla volta) ----------
  var col = $('[data-collezione]');
  if (col) {
    var grid = $('[data-grid]', col), cards = $$('.pcard', grid), key = col.dataset.chiave, shown = 12, qs = new URLSearchParams(location.search);
    var st = { f: qs.get('f') || 'tutti', brand: qs.get('brand') || '', sort: '', q: (qs.get('q') || '').toLowerCase().trim() };
    var segB = $$('[data-f]', col), selB = $('[data-brand]', col), selS = $('[data-sort]', col), more = $('[data-more]', col);
    if (!segB.some(function (b) { return b.dataset.f === st.f; })) st.f = 'tutti';
    if (st.brand) selB.value = st.brand;
    var dsKey = { cat: 'cat', gender: 'gender', brand: 'brand', fascia: 'fascia' }[key];
    function apply(reset) {
      if (reset) shown = 12;
      segB.forEach(function (b) { b.setAttribute('aria-pressed', String(b.dataset.f === st.f)); });
      var ok = cards.filter(function (c) {
        return (st.f === 'tutti' || c.dataset[dsKey] === st.f) && (!st.brand || c.dataset.brand === st.brand) && (!st.q || c.dataset.q.indexOf(st.q) > -1);
      });
      if (st.sort) ok.sort(function (a, b) { return st.sort === 'asc' ? a.dataset.price - b.dataset.price : st.sort === 'desc' ? b.dataset.price - a.dataset.price : b.dataset.sconto - a.dataset.sconto; });
      else ok.sort(function (a, b) { return cards.indexOf(a) - cards.indexOf(b); });
      cards.forEach(function (c) { c.classList.add('is-hidden'); });
      ok.forEach(function (c, i) { grid.appendChild(c); c.classList.remove('is-hidden'); c.classList.toggle('is-more', i >= shown); });
      $('[data-count]', col).textContent = ok.length + (ok.length === 1 ? ' pezzo' : ' pezzi') + (st.q ? ' per “' + st.q + '”' : '');
      $('[data-empty]', col).hidden = ok.length > 0; more.hidden = ok.length <= shown;
    }
    segB.forEach(function (b) { b.addEventListener('click', function () { st.f = b.dataset.f; apply(true); }); });
    selB.addEventListener('change', function () { st.brand = selB.value; apply(true); });
    selS.addEventListener('change', function () { st.sort = selS.value; apply(true); });
    more.addEventListener('click', function () { shown += 12; apply(false); });
    $$('.row--search input').forEach(function (i) { i.value = st.q; });
    apply(true);
  }

  // didascalie: tocco
  $$('.caption').forEach(function (c) { c.addEventListener('click', function () { c.classList.toggle('open'); }); });

  // ---------- menu / carrello ----------
  var header = $('[data-header]'), nav = $('.nav', header), panels = $('.nav-panels', header), cur = '', logo = $('.nav-logo', header), logoMono = $('.mono', logo), hov = false, shown = false;
  function syncLogo() { var on = !!cur || hov; if (on === shown) return; shown = on; logo.classList.toggle('mono-on', on); toggleMono(logoMono, on); }
  logo.addEventListener('mouseenter', function () { hov = true; syncLogo(); }); logo.addEventListener('mouseleave', function () { hov = false; syncLogo(); });

  function setHeight() { var p = cur && $('[data-panel="' + cur + '"]', panels); nav.style.setProperty('--h', p && !p.hidden ? Math.min(p.scrollHeight + 4.8 * parseFloat(getComputedStyle(root).fontSize), nav.clientHeight) + 'px' : '4.8rem'); }
  // indici di claudetype: righe da -1, la prima card riparte dall'indice dell'ultima riga; carrello da 1 (vuoto 0)
  function enter(p) { var k = p.dataset.panel, d = k === 'mobile', n = k === 'cart' ? (read().length ? 1 : 0) : d ? 0 : -1, card = false; $$('[data-stagger]', p).forEach(function (el) { if (el.offsetParent === null) return;
    if (!d && el.classList.contains('ncard') && !card && n > 0) { card = true; n--; } var i = n++;
    el.getAnimations().forEach(function (a) { a.cancel(); });
    if (reduce.matches) return;
    if (d) el.animate({ opacity: [0, 1] }, { duration: 600, delay: i * 50, fill: 'backwards' });
    else { el.animate({ opacity: [0, 1] }, { duration: 600, delay: 100 + i * 100, fill: 'backwards' }); el.animate({ transform: ['translateY(-50px) scale(.98)', 'none'] }, { duration: 1600, delay: 100 + i * 100, easing: SNAPPY, fill: 'backwards' }); } }); }
  function leave(p) { if (p.hidden) return; if (reduce.matches) { p.hidden = true; return; }
    $$('[data-stagger]', p).forEach(function (el) { el.getAnimations().forEach(function (a) { a.cancel(); }); el.animate({ transform: ['none', 'translateY(-50px) scale(.98)'] }, { duration: 300, easing: SNAPPY }); });
    p.animate({ opacity: [1, 0] }, { duration: 100, fill: 'forwards' }).finished.then(function (a) { if (cur !== p.dataset.panel) p.hidden = true; a.cancel(); }).catch(function () {}); }
  // pastiglia: scorre solo tra voci dello stesso lato (layoutId per lato; default Motion .45 s)
  function pill(item) { $$('[data-side]', header).forEach(function (side) { var pl = $('.nav-pill', side);
    if (!item || !side.contains(item)) { if (pl) pl.remove(); return; }
    var x = item.offsetLeft, w = item.offsetWidth;
    if (!pl) { pl = document.createElement('div'); pl.className = 'nav-pill'; side.prepend(pl); }
    else if (pl._x !== x && !reduce.matches) pl.animate({ transform: ['translateX(' + pl._x + 'px)', 'translateX(' + x + 'px)'], width: [pl._w + 'px', w + 'px'] }, { duration: 450, easing: 'cubic-bezier(.4,0,.1,1)' });
    pl._x = x; pl._w = w; pl.style.transform = 'translateX(' + x + 'px)'; pl.style.width = w + 'px'; }); }
  function setMenu(m) {
    if (m === cur) return; var old = cur; cur = m;
    if (old) { var op = $('[data-panel="' + old + '"]', panels); if (op) leave(op); }
    var p = m && $('[data-panel="' + m + '"]', panels);
    if (p) { p.getAnimations().forEach(function (a) { a.cancel(); }); p.hidden = false; panels.scrollTop = 0; enter(p); }
    root.classList.toggle('menu-open', !!m); root.classList.toggle('m-open', m === 'mobile');
    $$('[aria-expanded]', $('.nav-bar', header)).forEach(function (b) { var it = b.closest('[data-menu]'); b.setAttribute('aria-expanded', String(!!m && (b.dataset.toggle === m || !!it && it.dataset.menu === m))); });
    pill(m && desk.matches ? $('[data-menu="' + m + '"]', header) : null);
    if (lenis) m ? lenis.stop() : lenis.start();
    setHeight(); syncLogo();
  }
  var hover = function () { return desk.matches && matchMedia('(hover: hover)').matches; };
  $$('[data-menu]', header).forEach(function (it) {
    it.addEventListener('mouseenter', function () { if (hover()) setMenu(it.dataset.menu); });
    it.addEventListener('focusin', function (e) { if (desk.matches && e.target.matches(':focus-visible')) setMenu(it.dataset.menu); });
    var b = $('button', it); if (b && !b.dataset.toggle) b.addEventListener('click', function () { setMenu(!hover() && cur === it.dataset.menu ? '' : it.dataset.menu); });
  });
  $$('[data-toggle]', header).forEach(function (b) { b.addEventListener('click', function () { var m = b.dataset.toggle; setMenu(cur === m && !hover() ? '' : m); }); });
  // voci semplici (es. Chi siamo): nessun pannello, chiudono il menu aperto e mostrano solo la pastiglia
  $$('[data-plain]', header).forEach(function (it) { it.addEventListener('mouseenter', function () { if (hover()) { setMenu(''); pill(it); } }); it.addEventListener('mouseleave', function () { if (!cur) pill(null); }); });
  nav.addEventListener('mouseleave', function () { if (hover()) setMenu(''); });
  logo.addEventListener('mouseenter', function () { if (hover()) setMenu(''); });
  $('.veil').addEventListener('click', function () { setMenu(''); });
  addEventListener('keydown', function (e) { if (e.key === 'Escape') setMenu(''); });
  desk.addEventListener('change', function () { setMenu(''); }); addEventListener('resize', setHeight);
  $$('[data-tab]', header).forEach(function (t) { t.addEventListener('click', function () { $$('[data-tab]', header).forEach(function (o) { var on = o === t; o.setAttribute('aria-expanded', String(on)); o.classList.toggle('ncard--white', on); o.classList.toggle('ncard--soft', !on); var body = $('[data-tabbody="' + o.dataset.tab + '"]', header); if (body.hidden === on) { body.hidden = !on; if (on) enter(body.closest('.panel')); } }); setHeight(); }); });

  // ---------- carrello simulato (localStorage); si apre da solo quando la quantità aumenta ----------
  var box = $('[data-cart]');
  function read() { try { return JSON.parse(localStorage.fmCart) || []; } catch (e) { return []; } }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return '&#' + c.charCodeAt(0) + ';'; }); }
  var eur = function (v) { return v.toLocaleString('it-IT', { style: 'currency', currency: 'EUR' }); };
  function render() { var c = read(); $('.cart-dot').hidden = !c.length;
    box.innerHTML = c.length ? c.map(function (x, i) { return '<div class="cart-it" data-stagger><div><img src="' + esc(x.img) + '" alt=""><span>' + esc(x.name) + '<br>' + (x.q > 1 ? x.q + ' × ' : '') + eur(x.price) + '</span></div><button type="button" data-rm="' + i + '" aria-label="Rimuovi">×</button></div>'; }).join('') + '<a class="ncard ncard--brown" href="carrello.html" data-stagger><span>Vai al carrello · ' + eur(c.reduce(function (s, x) { return s + x.price * x.q; }, 0)) + '</span></a>' : '<p class="cart-empty" data-stagger>Il carrello è vuoto</p>';
    setHeight(); }
  function save(c) { localStorage.fmCart = JSON.stringify(c); render(); }
  box.addEventListener('click', function (e) { var b = e.target.closest('[data-rm]'); if (b) { var c = read(); c.splice(+b.dataset.rm, 1); save(c); } });
  window.FM = { add: function (x) { var c = read(), f = c.find(function (y) { return y.id === x.id; }); if (f) f.q++; else c.push(Object.assign({ q: 1 }, x)); save(c); setMenu('cart'); } };
  render();

  // newsletter: solo dimostrativa
  $$('[data-nl]').forEach(function (f) { f.addEventListener('submit', function (e) { e.preventDefault(); $('button', f).textContent = 'Grazie'; $('input', f).value = ''; }); });
})();
