/* New Year sets in «акции» on /, /kk/, /en/ (owner 18.12.2026: «в блоке акции добавить новогоднюю акцию, которая будет
   пролистываться»; «ссылка вела сразу на этот блок, там чтобы были цены, чтобы бралась гео и кнопка была, которая ведёт на
   ватсап этой точки»).
   Source of assets/promo.<hash>.js. tools/seo_jsonld.py puts the data of tools/promo_ny.json in place of __NY__, drops the
   comments and the indents, names the file by its hash and adds <script src defer> right after the promo row of the
   three home pages. Do not edit the built file: edit here → python3 tools/seo_jsonld.py → python3 tools/sw_version.py.
   Only whole-line comments: block comments start a line and end a line, // only as a whole line.

   The page has only the row <div id="novyi-god"> around the «Курица гриль» card (the direct link /#novyi-god lands on it
   even without JS and after the end). This file, while the promo runs (start/end, Almaty time, checked in the browser —
   no deploy at the end):
   - puts the set cards before the grill card and makes the row swipeable (CSS scroll snap; it never moves by itself —
     owner 17.12); dots under it; the row is focusable (arrows), the dots are buttons; computer (≥ 1024): a grid of three
     cards, the grill card under them;
   - a card: the set picture (tools/build_promo_ny.py: the dishes on the festive table with their names, amounts and the price
     drawn in, 4:5), every item with its amount in one line (the picture text is not read aloud and is only in Russian),
     the gift cake, the price, «Заказать в WhatsApp» and the branch under it with «сменить»;
   - the branch: the one the visitor chose before (localStorage dc_point, the same key as the point pill of /), else the
     nearest one if near.js already found it (window.dcPick), else on the tap: geolocation via window.dcNear (near.js; asked
     only on the tap, never on load), refused or unknown — the branch list. A list choice is saved in dc_point; the nearest is
     not (as near.js). Coordinates are never stored or sent; analytics gets ny_order {set, branch, via};
   - /#novyi-god: the page opens at «акции» with the first set in view, again after the fonts and the load (until the visitor
     scrolls by himself). After the end: no cards, and /#novyi-god shows the note «акция завершена» over the grill card. */
(function () {
  var D = __NY__, d = document, H = d.documentElement, row = d.getElementById(D.id);
  if (!row) return;
  var L = D.ui[H.lang] ? H.lang : 'ru', U = D.ui[L], sec = row.parentNode, tag = '#' + D.id, hash = location.hash === tag,
    now = Date.now(), t0 = D.start && Date.parse(D.start + 'T00:00:00+05:00'), t1 = D.end && Date.parse(D.end + 'T23:59:59+05:00'),
    RM = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches, moved = 0, cur = null, via = '', G = null;

  function track(n, p) {
    if (typeof window.track === 'function') window.track(n, p);
  }

  function style(css) {
    var st = d.createElement('style');
    st.textContent = css;
    d.head.appendChild(st);
  }

  /* /#novyi-god: «акции» at the top of the screen, the row at its first card; after the end, the «ended» note over the grill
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
    row.scrollLeft = 0;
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
  addEventListener('hashchange', function () {
    moved = 0;
    land(1);
  });

  if ((t0 && now < t0) || over) {
    if (hash) land();
    return;
  }

  function price(p) {
    return String(p).replace(/\B(?=(\d{3})+$)/g, ' ') + ' ₸';
  }

  function qty(q, u) {
    var w = D.u[u][L];
    if (w.join) w = w[q > 1 ? 1 : 0];
    return q + ' ' + w;
  }

  function find(list, k, v) {
    for (var i = 0; i < list.length; i++) if (list[i][k] === v) return list[i];
    return null;
  }

  function wa(b, n) {
    return 'https:\/\/wa.me/' + b[1].replace(/\D/g, '') + '?text=' +
      encodeURIComponent(D.o[L].replace('{n}', n).replace('{price}', price(find(D.s, 'n', n).p)));
  }

  var SNOW = '<svg class="ny-sf" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M2 12h20M12 2v20m8-6-4-4 4-4M4 8l4 4-4 4M16 4l-4 4-4-4M8 20l4-4 4 4"/></svg>',
    WA = '<svg class="ic" aria-hidden="true" focusable="false"><use href="#i-wa"/></svg>';

  function card(s, i) {
    var it = s.it.map(function (x) {
      return { name: D.it[x[0]][L], q: qty(x[1], x[2]), g: x[3] };
    });
    return '<article class="ny-card" id="ny-' + s.n + '" aria-labelledby="ny-h' + s.n + '"><div class="ny-pic">' +
      '<img src="/' + s.img + '" srcset="/' + s.img + ' ' + s.w + 'w,/' + s.img2x + ' ' + 2 * s.w + 'w" sizes="(min-width:1024px) 360px,86vw" width="' +
      s.w + '" height="' + s.h + '" alt="" decoding="async"' + (hash && !i ? ' fetchpriority="high"' : ' loading="lazy"') + '></div>' +
      '<div class="ny-b"><h3 id="ny-h' + s.n + '">' + SNOW + D.t[L] + ' ' + s.n + '</h3>' +
      '<p class="ny-by">' + s.by[L] + '</p><ul class="ny-list">' +
      it.map(function (x) {
        return '<li' + (x.g ? ' class="g"' : '') + '>' + x.name + ' <b>' + x.q + (x.g ? '\u00a0' + U.gift : '') + '</b></li>';
      }).join('') +
      '</ul><p class="ny-pr"><b>' + price(s.p) + '</b></p>' +
      '<a class="btn ny-wa" href="' + tag + '" target="_blank" rel="noopener" data-n="' + s.n + '">' + WA + U.order + '</a>' +
      '<p class="ny-br" aria-live="polite"></p></div></article>';
  }

  style(D.css);
  var grill = row.firstElementChild, box = d.createElement('div');
  box.innerHTML = D.s.map(card).join('');
  while (box.firstChild) row.insertBefore(box.firstChild, grill);
  row.className += ' ny';
  row.setAttribute('role', 'region');
  row.setAttribute('aria-label', U.row);
  row.tabIndex = 0;

  /* the branch line under every order button */
  function line(text) {
    [].forEach.call(row.querySelectorAll('.ny-br'), function (p) {
      p.innerHTML = text ? '<span>' + text + '</span>' : U.point + ' <b>' + (cur ? cur[2][L] : U.none) + '</b> <button type="button" class="ny-ch">' +
        (cur ? U.change : U.pick) + '</button>';
    });
  }

  function set(b, v) {
    if (!b) return;
    cur = b;
    via = v;
    [].forEach.call(row.querySelectorAll('.ny-wa'), function (a) { a.href = wa(b, +a.getAttribute('data-n')); });
    line();
  }

  try { set(find(D.br, 0, localStorage.getItem('dc_point')), 'saved'); } catch (e) {}
  line();
  /* near.js found the nearest branch (permission given before, or the visitor reached the addresses): show it, if no choice */
  var pick0 = window.dcPick;
  window.dcPick = function (t) {
    if (pick0) pick0(t);
    if (!cur || via === 'near') set(find(D.br, 1, t), 'near');
  };

  function go(url, n) {
    track('ny_order', { set: n, branch: cur[0], via: via });
    var w = window.open(url, '_blank');
    if (w) try { w.opener = null; } catch (e) {} else location.href = url;
  }

  function close() {
    if (G.close) G.close(); else G.removeAttribute('open');
  }

  function choose(n) {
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
        set(b, 'list');
        try { localStorage.setItem('dc_point', b[0]); } catch (e2) {}
        if (G.n) go(wa(b, G.n), G.n);
      });
      d.body.appendChild(G);
    }
    G.n = n;
    if (G.showModal) G.showModal(); else G.setAttribute('open', '');
  }

  /* order: a known branch — the link opens WhatsApp itself; unknown — geolocation now (the tap), then the list */
  row.addEventListener('click', function (e) {
    var a = e.target.closest ? e.target.closest('.ny-wa,.ny-ch') : null;
    if (!a) return;
    if (a.className === 'ny-ch') return choose(0);
    var n = +a.getAttribute('data-n'), N = window.dcNear;
    if (cur) return track('ny_order', { set: n, branch: cur[0], via: via });
    e.preventDefault();
    if (!N || !navigator.geolocation) return choose(n);
    line(U.locating);
    N.locate(function (here) {
      if (!here) { line(); return choose(n); }
      var best = null, bd = Infinity;
      D.br.forEach(function (b) {
        var x = N.dist(here, b[4]);
        if (x < bd) { bd = x; best = b; }
      });
      set(best, 'geo');
      go(wa(best, n), n);
    }, 4000);
  });

  /* dots: one per card; the row moves only by a finger, the arrows or a dot */
  var cards = [].slice.call(row.children), dots = d.createElement('div'), tick = 0;
  dots.className = 'ny-dots';
  dots.innerHTML = cards.map(function (c, i) {
    return '<button type="button" aria-label="' + (i + 1) + ' ' + U.of + ' ' + cards.length + '"' + (i ? '' : ' aria-current="true"') + '></button>';
  }).join('');
  sec.insertBefore(dots, row.nextSibling);

  function x0(i) {
    return cards[i].offsetLeft - cards[0].offsetLeft;
  }

  function at() {
    var x = row.scrollLeft, k = 0;
    if (x >= row.scrollWidth - row.clientWidth - 2) return cards.length - 1;
    cards.forEach(function (c, i) { if (Math.abs(x0(i) - x) < Math.abs(x0(k) - x)) k = i; });
    return k;
  }

  function to(i) {
    i = Math.max(0, Math.min(cards.length - 1, i));
    try { row.scrollTo({ left: x0(i), behavior: RM ? 'auto' : 'smooth' }); } catch (e) { row.scrollLeft = x0(i); }
  }

  dots.addEventListener('click', function (e) {
    var b = e.target.closest ? e.target.closest('button') : null;
    if (b) to([].indexOf.call(dots.children, b));
  });
  row.addEventListener('keydown', function (e) {
    if (e.target !== row || (e.key !== 'ArrowRight' && e.key !== 'ArrowLeft')) return;
    e.preventDefault();
    to(at() + (e.key === 'ArrowRight' ? 1 : -1));
  });
  row.addEventListener('scroll', function () {
    if (tick) return;
    tick = 1;
    requestAnimationFrame(function () {
      tick = 0;
      var k = at();
      [].forEach.call(dots.children, function (b, i) {
        if (i === k) b.setAttribute('aria-current', 'true'); else b.removeAttribute('aria-current');
      });
    });
  }, { passive: true });

  if (hash) land();
})();
