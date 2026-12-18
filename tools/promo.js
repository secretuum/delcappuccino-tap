/* New Year sets in «акции» on /, /kk/, /en/ (owner 18.12.2026: «в блоке акции добавить новогоднюю акцию, которая будет
   пролистываться»; «ссылка вела сразу на этот блок»). After #112 went live, the owner changed the form (18.12,
   promo-ny-hero-1812): «на весь блок надо поставить картинку и одну кнопку которая ведет в ватсап точки, которая ближайшая по
   местоположению», pointing at the hero of the home page: «надо как это сделать».
   Source of assets/promo.<hash>.js. tools/seo_jsonld.py puts the data of tools/promo_ny.json in place of __NY__, drops the
   comments and the indents, names the file by its hash and adds <script src defer> right after the promo row of the
   three home pages. Do not edit the built file: edit here → python3 tools/seo_jsonld.py → python3 tools/sw_version.py.
   Only whole-line comments: block comments start a line and end a line, // only as a whole line.

   The page has only the row <div id="novyi-god"> around the «Курица гриль» card (the direct link /#novyi-god lands on it
   even without JS and after the end). This file, while the promo runs (start/end, Almaty time, checked in the browser —
   no deploy at the end), puts one big box over the grill card, made like the hero slideshow (tools/hero.js — the same
   pieces: put / go / start, one Web Animations clock per story bar, .hero-bars with its CSS, a swipe of 40 px):
   - the three set pictures (tools/build_promo_ny.py, «site»: the texts and the price are drawn in, the band at the bottom
     is clear for the button, the top for the bars) slide in a loop, photo_ms of the hero each (5 s); a swipe by finger
     or mouse goes next / previous, the arrows too (the box is a focusable region); a finger down or the mouse over the
     box — pause; off screen or a hidden tab — pause; prefers-reduced-motion or no Web Animations — no auto-advance, a
     swipe still works. The alt of each picture says the set, every item with its amount and the price in the page
     language (the picture text is Russian only);
   - one button «Заказать в WhatsApp» over the bottom of the box: the WhatsApp of the NEAREST branch, the text names the set
     on screen at the tap («…новогодний сет №N (price)»). The nearest: the one near.js already found (window.dcPick:
     permission given before) — then the link opens by itself; else geolocation via window.dcNear, asked only on this tap,
     never on load; refused, failed or 4 s — the branch saved before (localStorage dc_point, the point pill of /), else the
     branch list. A list choice is saved in dc_point, the nearest is not (as near.js). Coordinates are never stored or sent;
     analytics gets ny_order {set, branch, via};
   - /#novyi-god: the page opens at «акции» with the box in view, again after the fonts and the load (until the visitor
     scrolls by himself) and when the hash is set again on the open page. After the end: no box, and /#novyi-god shows the
     note «акция завершена» over the grill card. */
(function () {
  var D = __NY__, d = document, H = d.documentElement, w = window, row = d.getElementById(D.id);
  if (!row) return;
  var L = D.ui[H.lang] ? H.lang : 'ru', U = D.ui[L], sec = row.parentNode, tag = '#' + D.id, hash = location.hash === tag,
    now = Date.now(), t0 = D.start && Date.parse(D.start + 'T00:00:00+05:00'), t1 = D.end && Date.parse(D.end + 'T23:59:59+05:00'),
    RM = w.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches, moved = 0, G = null;

  function track(n, p) {
    if (typeof w.track === 'function') w.track(n, p);
  }

  function style(css) {
    var st = d.createElement('style');
    st.textContent = css;
    d.head.appendChild(st);
  }

  /* /#novyi-god: «акции» at the top of the screen with the box in view; after the end, the «ended» note over the grill
     card. On the load, again after the fonts and the load (until the visitor scrolls by himself), and when the hash is set
     again on the open page — smoothly then, as the page scrolls (html scroll-behavior:smooth), else the browser's own smooth
     jump to the row wins over an instant one */
  var over = t1 && now > t1;
  /* place on the page by offsets, not by the box on the screen: «акции» slides in when it comes into view (MOTION_SEL), the
     box on the screen is 20 px lower until then. The browser's own jump to the row (the hash is the row's id) stops at the
     same place: «акции» 8 px under the top */
  function top(el) {
    for (var y = 0; el; el = el.offsetParent) y += el.offsetTop;
    return y;
  }
  function margin() {
    row.style.scrollMarginTop = top(row) - top(sec) + 8 + 'px';
  }
  function land(soft) {
    if (moved || location.hash !== tag) return;
    if (over && !sec.querySelector('.ny-end')) {
      style(D.css_end);
      var p = d.createElement('p');
      p.className = 'ny-end';
      p.textContent = U.ended;
      sec.insertBefore(p, row);
    }
    margin();
    var y = top(sec) - 8;
    try { scrollTo({ top: y, behavior: soft === 1 && !RM ? 'smooth' : 'instant' }); } catch (e) { scrollTo(0, y); }
  }
  if (hash) {
    ['wheel', 'touchmove', 'keydown', 'mousedown'].forEach(function (t) {
      addEventListener(t, function () { moved = 1; }, { once: true, passive: true });
    });
    if (d.fonts && d.fonts.ready) d.fonts.ready.then(land);
    addEventListener('load', land);
  }
  margin();
  /* a turned phone or a resized window: the same link again is the browser's own jump, with this margin */
  addEventListener('resize', margin);
  addEventListener('hashchange', function () {
    moved = 0;
    land(1);
  });

  if ((t0 && now < t0) || over) {
    if (hash) land();
    return;
  }

  function price(p) {
    return String(p).replace(/\B(?=(\d{3})+$)/g, '\u00a0') + '\u00a0₸';
  }

  function qty(q, u) {
    var x = D.u[u][L];
    if (x.join) x = x[q > 1 ? 1 : 0];
    return q + ' ' + x;
  }

  function find(list, k, v) {
    for (var j = 0; j < list.length; j++) if (list[j][k] === v) return list[j];
    return null;
  }

  function wa(b, s) {
    return 'https:\/\/wa.me/' + b[1].replace(/\D/g, '') + '?text=' + encodeURIComponent(D.o[L].replace('{n}', s.n).replace('{price}', price(s.p)));
  }

  /* what the picture says, in the page language */
  function alt(s) {
    return D.t[L] + ' ' + s.n + ': ' + s.it.map(function (x) {
      return D.it[x[0]][L] + ' ' + qty(x[1], x[2]) + (x[3] ? ' ' + U.gift : '');
    }).join(', ') + '. ' + price(s.p);
  }

  style(D.css);
  var S = D.s, n = S.length, z = d.createElement('div'), m, fill, btn, lab, els = [], i = 0, a = 0, seen = 0, held = 0, x0 = null, y0,
    still = RM || !z.animate, near = null, busy = 0;
  z.className = 'ny-box';
  z.setAttribute('role', 'region');
  z.setAttribute('aria-label', U.row);
  z.tabIndex = 0;
  z.innerHTML = '<div class="ny-m"></div><div class="hero-bars" aria-hidden="true">' + Array(n + 1).join('<i><b></b></i>') + '</div>' +
    '<a class="btn ny-wa" href="' + tag + '" target="_blank" rel="noopener"><svg class="ic" aria-hidden="true" focusable="false"><use href="#i-wa"/></svg><span>' +
    U.order + '</span></a>';
  row.insertBefore(z, row.firstChild);
  m = z.firstChild;
  fill = z.querySelectorAll('.hero-bars b');
  btn = z.querySelector('.ny-wa');
  lab = btn.querySelector('span');

  /* x: slide widths from the visible place (1 — right, −1 — left); t — slide there (.6 s), else at once (as tools/hero.js) */
  function put(e, x, t) {
    e.style.transition = t && !still ? 'transform .6s cubic-bezier(.2,.7,.2,1)' : 'none';
    e.style.transform = 'translate3d(' + 100 * x + '%,0,0)';
  }

  /* slide k: made once (the next one when the current starts, so it is loaded in time), waits to the right */
  function el(k) {
    var e = els[k], s = S[k];
    if (e) return e;
    e = d.createElement('img');
    e.className = 'ny-s';
    e.setAttribute('alt', alt(s));
    e.setAttribute('draggable', 'false');
    e.setAttribute('width', s.w);
    e.setAttribute('height', s.h);
    e.setAttribute('decoding', 'async');
    if (!k && hash) e.setAttribute('fetchpriority', 'high');
    e.setAttribute('sizes', '(min-width:500px) 435px,calc(100vw - 32px)');
    e.setAttribute('srcset', '/' + s.img + ' ' + s.w + 'w,/' + s.img2x + ' ' + 2 * s.w + 'w');
    e.setAttribute('src', '/' + s.img);
    if (k) {
      e.setAttribute('aria-hidden', 'true');
      put(e, 1);
    }
    m.appendChild(e);
    return els[k] = e;
  }

  function sync() {
    if (!a) return;
    if (seen && !held && !d.hidden) a.play(); else a.pause();
  }

  function start() {
    for (var k = 0; k < n; k++) {
      fill[k].style.transform = k < i || (still && k == i) ? 'none' : 'scaleX(0)';
      if (!els[k]) continue;
      if (k == i) els[k].removeAttribute('aria-hidden'); else els[k].setAttribute('aria-hidden', 'true');
    }
    if (a) a.cancel();
    a = 0;
    el((i + 1) % n);
    if (still) return;
    a = fill[i].animate([{ transform: 'scaleX(0)' }, { transform: 'none' }], { duration: D.ms, fill: 'forwards' });
    a.onfinish = function () { go(i + 1, 1); };
    sync();
  }

  /* to slide k from the side dir (1 — the next comes from the right, −1 — the previous from the left) */
  function go(k, dir) {
    var o = els[i], e;
    k = (k + n) % n;
    if (k == i) return;
    e = el(k);
    put(e, dir);
    e.offsetWidth;
    put(o, -dir, 1);
    put(e, 0, 1);
    i = k;
    start();
  }

  function hold(b, on) {
    held = on ? held | b : held & ~b;
    sync();
  }

  function down(p) {
    x0 = p.clientX;
    y0 = p.clientY;
  }

  function up(p) {
    if (x0 == null) return;
    var dx = p.clientX - x0, dy = p.clientY - y0;
    x0 = null;
    if (Math.abs(dx) > 40 && Math.abs(dx) > Math.abs(dy)) go(i + (dx < 0 ? 1 : -1), dx < 0 ? 1 : -1);
  }

  el(0);
  z.addEventListener('touchstart', function (e) { down(e.touches[0]); hold(1, 1); }, { passive: true });
  z.addEventListener('touchend', function (e) { up(e.changedTouches[0]); hold(1, 0); });
  z.addEventListener('touchcancel', function () { x0 = null; hold(1, 0); });
  /* mouse only (iOS taps send emulated mouse events that would stick) */
  z.addEventListener('pointerenter', function (e) { if (e.pointerType == 'mouse') hold(2, 1); });
  z.addEventListener('pointerleave', function (e) { if (e.pointerType == 'mouse') hold(2, 0); });
  z.addEventListener('pointerdown', function (e) { if (e.pointerType == 'mouse') down(e); });
  z.addEventListener('pointerup', function (e) { if (e.pointerType == 'mouse') up(e); });
  z.addEventListener('keydown', function (e) {
    if (e.target !== z || (e.key !== 'ArrowRight' && e.key !== 'ArrowLeft')) return;
    e.preventDefault();
    go(i + (e.key === 'ArrowRight' ? 1 : -1), e.key === 'ArrowRight' ? 1 : -1);
  });
  d.addEventListener('visibilitychange', sync);
  if (w.IntersectionObserver) new IntersectionObserver(function (es) { seen = es[es.length - 1].isIntersecting; sync(); }).observe(z);
  else seen = 1;
  if (d.readyState == 'complete') start(); else w.addEventListener('load', start);
  /* the box is in the page: land now (again after the fonts and the load, above) */
  if (hash) land();

  /* the order: the nearest branch, the set on screen */
  var pick0 = w.dcPick;
  w.dcPick = function (t) {
    if (pick0) pick0(t);
    near = find(D.br, 1, t) || near;
    /* the point pill above may change its size: land again, unless the visitor moved */
    land();
  };

  function wait(on) {
    busy = on;
    lab.textContent = on ? U.locating : U.order;
    if (on) btn.setAttribute('aria-busy', 'true'); else btn.removeAttribute('aria-busy');
  }

  function send(b, s, via) {
    track('ny_order', { set: s.n, branch: b[0], via: via });
    var u = wa(b, s), x = w.open(u, '_blank');
    if (x) try { x.opener = null; } catch (e) {} else location.href = u;
  }

  function close() {
    if (G.close) G.close(); else G.removeAttribute('open');
    hold(4, 0);
  }

  /* the branch list: only when the place is unknown and no branch was chosen before */
  function choose(s) {
    if (!G) {
      G = d.createElement('dialog');
      G.className = 'ny-dlg';
      G.setAttribute('aria-labelledby', 'ny-dh');
      G.innerHTML = '<div><h3 id="ny-dh">' + U.choose + '</h3>' + D.br.map(function (b) {
        return '<button class="btn secondary" type="button" data-b="' + b[0] + '"><b>' + b[2][L] + '</b><small>' + b[3][L] + '</small></button>';
      }).join('') + '<button class="btn ghost" type="button">' + U.close + '</button></div>';
      G.addEventListener('click', function (e) {
        var x = e.target.closest ? e.target.closest('button') : null;
        if (e.target !== G && !x) return;
        close();
        var b = x && find(D.br, 0, x.getAttribute('data-b'));
        if (!b) return;
        try { localStorage.setItem('dc_point', b[0]); } catch (e2) {}
        send(b, G.s, 'list');
      });
      d.body.appendChild(G);
    }
    G.s = s;
    hold(4, 1);
    if (G.showModal) G.showModal(); else G.setAttribute('open', '');
  }

  btn.addEventListener('click', function (e) {
    var s = S[i], N = w.dcNear, saved = null;
    if (near && !busy) {
      btn.href = wa(near, s);
      return track('ny_order', { set: s.n, branch: near[0], via: 'near' });
    }
    e.preventDefault();
    if (busy) return;
    try { saved = find(D.br, 0, localStorage.getItem('dc_point')); } catch (x) {}
    function fail() {
      wait(0);
      if (saved) send(saved, s, 'saved'); else choose(s);
    }
    if (!N || !navigator.geolocation) return fail();
    wait(1);
    N.locate(function (here) {
      if (!here) return fail();
      var best = null, bd = Infinity;
      D.br.forEach(function (b) {
        var x = N.dist(here, b[4]);
        if (x < bd) { bd = x; best = b; }
      });
      wait(0);
      near = best;
      send(best, s, 'geo');
    }, 4000);
  });
})();
