/* Hero slideshow of /, /kk/, /en/ (owner 17.12.2026: «надо видео и изображения разные ставить, типа чтобы менялось там
   регулярно» — the big hero media change by themselves; the section pills do not move any more).
   Source of assets/hero.<hash>.js: tools/seo_jsonld.py drops whole-line comments and puts the slide list of
   tools/hero_slides.json in place of __SLIDES__ — [[poster or photo, ms, webm, mp4], …], a photo has two items; slide 1
   first (it is also in the markup: <div class="hero-media"><video class="hero-video" …>, its poster is the first picture)
   — and photo_ms of the list in place of __PHOTO_MS__.
   - Slides move sideways one after another in a loop: a photo stays photo_ms (5 s), a video plays once (its length).
     The clock is one Web Animations animation of the current progress bar (app stories, SubStories: 3 px bars, white on
     white .32); when it ends, the next slide comes from the right (.6 s). A video that starts late pulls the clock back
     (the first moment its time moves), so the slide waits for its clip.
   - Never an empty slide (owner 17.12, hero-video-white-1712: on his iPhone — DuckDuckGo, a WKWebView, Low Power Mode —
     slides 3 and 5 were pure white; «надо просто картинку тогда показывать, а не пустой экран»). A video slide is a box:
     its poster as an <img> (the same kind of element as the photo slides, which showed fine) and the video over it,
     invisible (opacity 0) until its time really moves (timeupdate with currentTime > 0), then it fades in (.2 s). Slide 1
     of the markup gets the same box at once (its <img> is put under the <video>). So whatever the phone does with the
     video — refuses it, still loads it, fails, stalls before the first frame — the picture is what shows.
   - play() only when the slide is in place: at the end of its .6 s slide-in (transitionend; iPhones do not start a muted
     video off screen), again on canplay. play() refused (NotAllowedError: Low Power Mode, a WebView that wants a tap) or no playable file
     (NotSupportedError) — the slide is a photo at once (photo_ms), and no other video plays or loads in this visit:
     the photos and posters go on. An error of the file, or no start within 2 s of play() — this slide stays a photo.
   - One file per video, set as src (not a <source> list, where only the <source> gets the error and a decode error does
     not fall back): VP9 webm (half the size) only when canPlayType('video/webm; codecs="vp9"') is 'probably' (Chrome,
     Android, Firefox), else H.264 mp4 (iPhone, Safari, every phone). Slide 1 too.
   - Swipe by hand (finger, or mouse drag on a computer) more than 40 px sideways: next / previous; auto-advance goes on.
     Finger down or mouse over the photo — pause (as holding a story in the app); let go — on from the same place.
   - Only the current video plays. The next slide is made when the current one starts (its poster or photo loads then);
     the next video starts to load 3 s before its turn (preload auto) and only while the hero is on screen. No other
     video is touched, so never more than the current and the next one load.
   - prefers-reduced-motion or no Web Animations: no auto-advance and no video (posters and photos, as before), slide 1
     shows; a swipe still changes slides, at once (no sliding).
   - Save-Data or a 2g / slow-2g connection (navigator.connection): posters and photos only, never a video; every slide
     then changes as a photo (photo_ms).
   - Pause everything while the hero is off screen (the one IntersectionObserver on .hero in FAB_JS calls window.dcHs),
     the tab is hidden, or the menu or the branch sheet covers the page (bg() of tools/home.js calls window.dcHold).
   - Without JS nothing of this runs: slide 1 (its poster) stays, as before.
   ES5 on purpose (old iPhones), like the rest of the shared code. Guards: tests/test_hero_slides.py. */
(function () {
  var S = __SLIDES__, P = __PHOTO_MS__, d = document, w = window, z = d.querySelector('.hero-zone'),
    m = z && z.querySelector('.hero-media'), h = d.querySelector('.hero'), n = S.length, v0 = m && m.querySelector('.hero-video'),
    els = [], i = 0, a = 0, seen = 1, held = 0, pre, x0 = null, y0, c = navigator.connection || {}, still, vid, bars, fill, ext,
    mv = 0, ph, ok, t2;
  if (!v0 || !h || n < 2) return;
  try { still = matchMedia('(prefers-reduced-motion: reduce)').matches || !z.animate } catch (e) { still = 1 }
  vid = !still && !c.saveData && !/2g/.test(c.effectiveType || '');
  // the file of every video: 2 — webm, 3 — mp4
  try { ext = v0.canPlayType('video/webm; codecs="vp9"') == 'probably' ? 2 : 3 } catch (e) { ext = 3 }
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

  // a video slide: a box with its poster as an <img> and the video over it, invisible until it plays (v — slide 1's own)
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

  // slide k: made once, waits to the right; a video box only when videos are allowed, else the poster as a picture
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

  // the current slide's video: plays only when the hero is seen and not held, and the slide is in place (mv — sliding in)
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

  // this turn the slide stays its picture, for the time of a photo: play refused, an error, or no start within 2 s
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
    // ph: this turn is a picture (a photo, no video allowed or left in this visit, or its file failed while loading)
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
    if (o.v) o.v.pause();
    i = k;
    // its video starts when the slide is in place (transitionend below; a timer can come before a late transition ends)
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
  // finger: on the whole hero (the h1 lies over the photo on phones), but only when it starts on the photo
  h.addEventListener('touchstart', function (e) { if (down(e.touches[0])) hold(1, 1) }, { passive: true });
  h.addEventListener('touchend', function (e) { up(e.changedTouches[0]); hold(1, 0) });
  h.addEventListener('touchcancel', function () { x0 = null; hold(1, 0) });
  // mouse only (iOS taps send emulated mouse events that would stick)
  z.addEventListener('pointerenter', function (e) { if (e.pointerType == 'mouse') hold(2, 1) });
  z.addEventListener('pointerleave', function (e) { if (e.pointerType == 'mouse') hold(2, 0) });
  z.addEventListener('pointerdown', function (e) { if (e.pointerType == 'mouse') down(e) });
  z.addEventListener('pointerup', function (e) { if (e.pointerType == 'mouse') up(e) });
  // the current video really plays (its time moves): it covers its picture; the first time of a turn also pulls the
  // clock to the clip's own time (a late start — network — makes the slide wait for its clip)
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
  // the new slide is in place (the end of its slide-in; the fades of the videos inside are not it): its video may start
  m.addEventListener('transitionend', function (e) { if (e.target == els[i] && mv) { mv = 0; sync() } });
  // the current video can play now: one more play() (an iPhone may have left the first one waiting)
  m.addEventListener('canplay', function (e) { if (e.target == els[i].v && !ok && !ph) sync() }, true);
  // its file fails (network, format, decoding): this slide stays its picture
  m.addEventListener('error', function (e) { if (e.target == els[i].v) photo() }, true);
  d.addEventListener('visibilitychange', sync);
  w.dcHs = function (v) { seen = v; sync() };
  // the menu or the branch sheet over the page (bg() of tools/home.js on /): hold, as a finger does
  w.dcHold = function (on) { hold(4, on) };
  if (d.readyState == 'complete') start(); else w.addEventListener('load', start);
})();
