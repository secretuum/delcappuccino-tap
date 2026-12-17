/* Hero slideshow. Built by tools/seo_jsonld.py from tools/hero.js and tools/hero_slides.json, do not edit */
(function () {
  var S = [["/assets/latte-hero-poster.e22b083b.webp",7250,"/assets/latte-hero.4aa21eb1.webm","/assets/latte-hero.982ece2e.mp4"],["/assets/hero-almatinskij-zavtrak.d8c09cc4.webp",5000],["/assets/hero-matcha-latte-poster.f251f647.webp",7000,"/assets/hero-matcha-latte.2ac22b17.webm","/assets/hero-matcha-latte.d581efcd.mp4"],["/assets/hero-stejk-lososya.905aa831.webp",5000],["/assets/hero-kofeinyi-glintvein-poster.1a7c7842.webp",5042,"/assets/hero-kofeinyi-glintvein.83d71113.webm","/assets/hero-kofeinyi-glintvein.95453642.mp4"],["/assets/hero-medovik.946d74e8.webp",5000]], P = 5000, d = document, w = window, z = d.querySelector('.hero-zone'),
    m = z && z.querySelector('.hero-media'), h = d.querySelector('.hero'), n = S.length, v0 = m && m.querySelector('.hero-video'),
    els = [], i = 0, a = 0, seen = 1, held = 0, pre, x0 = null, y0, c = navigator.connection || {}, still, vid, bars, fill, ext,
    mv = 0, ph, ok, t2;
  if (!v0 || !h || n < 2) return;
  try { still = matchMedia('(prefers-reduced-motion: reduce)').matches || !z.animate } catch (e) { still = 1 }
  vid = !still && !c.saveData && !/2g/.test(c.effectiveType || '');
  try { ext = v0.canPlayType('video/webm; codecs="vp9"') == 'probably' ? 2 : 3 } catch (e) { ext = 3 }
  if (d.body.classList.contains('ovl')) held = 4;

  bars = d.createElement('div');
  bars.className = 'hero-bars';
  bars.setAttribute('aria-hidden', 'true');
  bars.innerHTML = Array(n + 1).join('<i><b></b></i>');
  z.appendChild(bars);
  fill = bars.querySelectorAll('b');

  function put(e, x, t) {
    e.style.transition = t && !still ? 'transform .6s cubic-bezier(.2,.7,.2,1)' : 'none';
    e.style.transform = 'translate3d(' + 100 * x + '%,0,0)';
  }

  function box(s, v) {
    var e = d.createElement('div');
    e.innerHTML = '<img class="hero-video" alt="" draggable="false" src="' + s[0] + '">';
    if (v) m.insertBefore(e, v);
    else {
      v = d.createElement('video');
      v.preload = 'none';
      v.setAttribute('playsinline', '');
    }
    v.muted = v.defaultMuted = true;
    v.style.opacity = 0;
    v.style.transition = 'opacity .2s';
    if (vid) v.src = s[ext];
    e.appendChild(v);
    e.v = v;
    return e;
  }

  function el(k, v) {
    var e = els[k], s = S[k];
    if (e) return e;
    if (v || vid && s[2]) e = box(s, v);
    else {
      e = d.createElement('img');
      e.alt = '';
      e.draggable = false;
      e.src = s[0];
    }
    e.className = 'hero-video';
    e.setAttribute('aria-hidden', 'true');
    if (!v) {
      put(e, 1);
      m.appendChild(e);
    }
    return els[k] = e;
  }

  function sync() {
    if (!a) return;
    var on = seen && !held && !d.hidden, v = els[i].v, k = i, p;
    if (on) a.play(); else a.pause();
    clearTimeout(t2);
    if (ph) return;
    if (on && !mv) {
      p = v.play();
      if (p && p.catch) p.catch(function (x) { if (/NotAllowed|NotSupported/.test((x || 0).name)) { vid = 0; if (k == i) photo() } });
      if (!ok) t2 = setTimeout(photo, 2e3);
    } else v.pause();
  }

  function photo() {
    var v = els[i].v;
    clearTimeout(t2);
    if (ph) return;
    ph = 1;
    v.pause();
    v.style.opacity = 0;
    a.effect.updateTiming({ duration: P });
  }

  function start() {
    var k, e = els[i], s = S[i], v = e.v, nx, t;
    for (k = 0; k < n; k++) fill[k].style.transform = k < i || (still && k == i) ? 'none' : 'scaleX(0)';
    if (a) a.cancel();
    a = ok = 0;
    clearTimeout(pre);
    clearTimeout(t2);
    ph = !vid || !v || v.error;
    if (v) v.style.opacity = 0;
    nx = el((i + 1) % n);
    if (still) return;
    t = ph ? P : s[1];
    a = fill[i].animate([{ transform: 'scaleX(0)' }, { transform: 'none' }], { duration: t, fill: 'forwards' });
    a.onfinish = function () { go(i + 1, 1) };
    if (!ph) v.currentTime = 0;
    pre = setTimeout(function () { if (vid && nx.v && seen) nx.v.preload = 'auto' }, Math.max(0, t - 3000));
    sync();
  }

  function go(k, dir) {
    var o = els[i], e;
    k = (k + n) % n;
    if (k == i) return;
    e = el(k);
    put(e, dir);
    e.offsetWidth;
    put(o, -dir, 1);
    put(e, 0, 1);
    if (o.v) o.v.pause();
    i = k;
    mv = vid;
    start();
  }

  function hold(b, on) { held = on ? held | b : held & ~b; sync() }

  function down(p) {
    var r = z.getBoundingClientRect();
    x0 = p.clientX >= r.left && p.clientX <= r.right && p.clientY >= r.top && p.clientY <= r.bottom ? p.clientX : null;
    y0 = p.clientY;
    return x0 != null;
  }

  function up(p) {
    var dx, dy;
    if (x0 == null) return;
    dx = p.clientX - x0;
    dy = p.clientY - y0;
    x0 = null;
    if (Math.abs(dx) > 40 && Math.abs(dx) > Math.abs(dy)) go(i + (dx < 0 ? 1 : -1), dx < 0 ? 1 : -1);
  }

  el(0, v0);
  h.addEventListener('touchstart', function (e) { if (down(e.touches[0])) hold(1, 1) }, { passive: true });
  h.addEventListener('touchend', function (e) { up(e.changedTouches[0]); hold(1, 0) });
  h.addEventListener('touchcancel', function () { x0 = null; hold(1, 0) });
  z.addEventListener('pointerenter', function (e) { if (e.pointerType == 'mouse') hold(2, 1) });
  z.addEventListener('pointerleave', function (e) { if (e.pointerType == 'mouse') hold(2, 0) });
  z.addEventListener('pointerdown', function (e) { if (e.pointerType == 'mouse') down(e) });
  z.addEventListener('pointerup', function (e) { if (e.pointerType == 'mouse') up(e) });
  m.addEventListener('timeupdate', function (e) {
    var v = els[i].v;
    if (e.target != v || ph || !(v.currentTime > 0)) return;
    if (!ok) {
      ok = 1;
      clearTimeout(t2);
      a.currentTime = v.currentTime * 1000;
    }
    v.style.opacity = 1;
  }, true);
  m.addEventListener('transitionend', function (e) { if (e.target == els[i] && mv) { mv = 0; sync() } });
  m.addEventListener('canplay', function (e) { if (e.target == els[i].v && !ok && !ph) sync() }, true);
  m.addEventListener('error', function (e) { if (e.target == els[i].v) photo() }, true);
  d.addEventListener('visibilitychange', sync);
  w.dcHs = function (v) { seen = v; sync() };
  w.dcHold = function (on) { hold(4, on) };
  if (d.readyState == 'complete') start(); else w.addEventListener('load', start);
})();
