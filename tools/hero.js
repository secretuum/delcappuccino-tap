/* Hero slideshow of /, /kk/, /en/ (owner 17.12.2026: «надо видео и изображения разные ставить, типа чтобы менялось там
   регулярно» — the big hero media change by themselves; the section pills do not move any more).
   Source of assets/hero.<hash>.js: tools/seo_jsonld.py drops whole-line comments and puts the slide list of
   tools/hero_slides.json in place of __SLIDES__ — [[poster or photo, ms, webm, mp4], …], a photo has two items; slide 1
   first (it is also in the markup: <div class="hero-media"><video class="hero-video" …>, its poster is the first picture).
   - Slides move sideways one after another in a loop: a photo stays photo_ms (5 s), a video plays once (its length).
     The clock is one Web Animations animation of the current progress bar (app stories, SubStories: 3 px bars, white on
     white .32); when it ends, the next slide comes from the right (.6 s). A video that starts late pulls the clock back
     (event playing), so the slide waits for its clip.
   - Swipe by hand (finger, or mouse drag on a computer) more than 40 px sideways: next / previous; auto-advance goes on.
     Finger down or mouse over the photo — pause (as holding a story in the app); let go — on from the same place.
   - Only the current video plays. The next slide is made when the current one starts (its poster or photo loads then);
     the next video starts to load 3 s before its turn (preload auto) and only while the hero is on screen. No other
     video is touched, so never more than the current and the next one load.
   - prefers-reduced-motion or no Web Animations: no auto-advance and no video (posters and photos, as before), slide 1
     shows; a swipe still changes slides, at once (no sliding).
   - Save-Data or a 2g / slow-2g connection (navigator.connection): posters and photos only, never a video; they still
     change every 5 s or by the clip length.
   - Pause everything while the hero is off screen (the one IntersectionObserver on .hero in FAB_JS calls window.dcHs),
     the tab is hidden, or the menu or the branch sheet covers the page (bg() of tools/home.js calls window.dcHold).
   - Without JS nothing of this runs: slide 1 (its poster) stays, as before.
   ES5 on purpose (old iPhones), like the rest of the shared code. Guards: tests/test_hero_slides.py. */
(function () {
  var S = __SLIDES__, d = document, w = window, z = d.querySelector('.hero-zone'), m = z && z.querySelector('.hero-media'),
    h = d.querySelector('.hero'), n = S.length, els = [m && m.querySelector('.hero-video')], i = 0, a = 0, seen = 1, held = 0,
    pre, x0 = null, y0, c = navigator.connection || {}, still, vid, bars, fill;
  if (!els[0] || !h || n < 2) return;
  try { still = matchMedia('(prefers-reduced-motion: reduce)').matches || !z.animate } catch (e) { still = 1 }
  vid = !still && !c.saveData && !/2g/.test(c.effectiveType || '');
  // opened at /#menu: home.js ran first and the menu already covers the page (class ovl from bg())
  if (d.body.classList.contains('ovl')) held = 4;

  bars = d.createElement('div');
  bars.className = 'hero-bars';
  bars.setAttribute('aria-hidden', 'true');
  bars.innerHTML = Array(n + 1).join('<i><b></b></i>');
  z.appendChild(bars);
  fill = bars.querySelectorAll('b');

  // x: slide widths from the visible place (1 — right, −1 — left); t — slide there (.6 s), else at once
  function put(e, x, t) {
    e.style.transition = t && !still ? 'transform .6s cubic-bezier(.2,.7,.2,1)' : 'none';
    e.style.transform = 'translate3d(' + 100 * x + '%,0,0)';
  }

  // slide k: made once, waits to the right; a video only when videos are allowed, else the poster as a picture
  function el(k) {
    var e = els[k], s = S[k];
    if (e) return e;
    if (vid && s[2]) {
      e = d.createElement('video');
      e.muted = e.playsInline = true;
      e.setAttribute('muted', '');
      e.setAttribute('playsinline', '');
      e.preload = 'none';
      e.poster = s[0];
      e.innerHTML = '<source src="' + s[2] + '" type="video/webm"><source src="' + s[3] + '" type="video/mp4">';
    } else {
      e = d.createElement('img');
      e.alt = '';
      e.draggable = false;
      e.src = s[0];
    }
    e.className = 'hero-video';
    e.setAttribute('aria-hidden', 'true');
    put(e, 1);
    m.appendChild(e);
    return els[k] = e;
  }

  function sync() {
    if (!a) return;
    var on = seen && !held && !d.hidden, e = els[i], p;
    if (on) a.play(); else a.pause();
    if (vid && e.play) {
      if (on) { p = e.play(); if (p && p.catch) p.catch(function () {}) } else e.pause();
    }
  }

  function start() {
    var k, e = els[i], s = S[i], nx;
    for (k = 0; k < n; k++) fill[k].style.transform = k < i || (still && k == i) ? 'none' : 'scaleX(0)';
    if (a) a.cancel();
    a = 0;
    clearTimeout(pre);
    nx = el((i + 1) % n);
    if (still) return;
    a = fill[i].animate([{ transform: 'scaleX(0)' }, { transform: 'none' }], { duration: s[1], fill: 'forwards' });
    a.onfinish = function () { go(i + 1, 1) };
    if (vid && e.play) e.currentTime = 0;
    pre = setTimeout(function () { if (vid && nx.play && seen) nx.preload = 'auto' }, Math.max(0, s[1] - 3000));
    sync();
  }

  // to slide k from the side dir (1 — the next comes from the right, −1 — the previous from the left)
  function go(k, dir) {
    var o = els[i], e;
    k = (k + n) % n;
    if (k == i) return;
    e = el(k);
    put(e, dir);
    e.offsetWidth;
    put(o, -dir, 1);
    put(e, 0, 1);
    if (o.pause) o.pause();
    i = k;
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

  // finger: on the whole hero (the h1 lies over the photo on phones), but only when it starts on the photo
  h.addEventListener('touchstart', function (e) { if (down(e.touches[0])) hold(1, 1) }, { passive: true });
  h.addEventListener('touchend', function (e) { up(e.changedTouches[0]); hold(1, 0) });
  h.addEventListener('touchcancel', function () { x0 = null; hold(1, 0) });
  // mouse only (iOS taps send emulated mouse events that would stick)
  z.addEventListener('pointerenter', function (e) { if (e.pointerType == 'mouse') hold(2, 1) });
  z.addEventListener('pointerleave', function (e) { if (e.pointerType == 'mouse') hold(2, 0) });
  z.addEventListener('pointerdown', function (e) { if (e.pointerType == 'mouse') down(e) });
  z.addEventListener('pointerup', function (e) { if (e.pointerType == 'mouse') up(e) });
  // a video that starts late (network) pulls the clock back to its own time
  m.addEventListener('playing', function (e) { if (a && e.target == els[i]) a.currentTime = e.target.currentTime * 1000 }, true);
  d.addEventListener('visibilitychange', sync);
  w.dcHs = function (v) { seen = v; sync() };
  // the menu or the branch sheet over the page (bg() of tools/home.js on /): hold, as a finger does
  w.dcHold = function (on) { hold(4, on) };
  if (d.readyState == 'complete') start(); else w.addEventListener('load', start);
})();
