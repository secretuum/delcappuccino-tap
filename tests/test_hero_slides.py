"""Hero slideshow of /, /kk/, /en/ (owner 17.12.2026: «ты сделал бегущую строку кнопок, а надо видео и изображения разные
ставить, типа чтобы менялось там регулярно»; hero-carousel-1712). The big hero media change by themselves: drink videos
and dish photos from the owner's app media, one after another, sideways, in a loop; the section pills do not move.

Guards:
- the slide list is in one place (tools/hero_slides.json): slide 1 in the markup and its poster preload, slides 2…N only as
  data in assets/hero.<hash>.js — no HTML per slide on any page;
- media: videos 720×1280 H.264 + VP9, no audio, faststart, ≤ 1.5 MB, XMP «создано ИИ» in the mp4; posters and photos webp
  1080×1920 ≤ 150 KB with XMP; the clip length in the list = the mp4;
- behaviour on a stub DOM in node: auto-advance by the clip length or 5 s, only the current video plays, only the next slide
  is made (and only the next video starts to load, 3 s before its turn), swipe, pause (finger, mouse, hero off screen,
  hidden tab, menu over the page), reduced motion (no auto-advance, no video, swipe at once), Save-Data / 2g (no video at all);
- without JS: slide 1 (its poster), no autoplay, no bars;
- contrast of the white h1 and the pills on every slide (real pixels, as TestHeroContrast measured the latte clip);
- credits in docs/LICENSES-media.md.
Run from the repository root: python3 -m pytest tests/test_hero_slides.py -q"""
import json, os, re, shutil, struct, subprocess, sys, tempfile, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import seo_jsonld as seo  # noqa: E402
import xmp_ai  # noqa: E402
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_perf import find_node  # noqa: E402

PAGES = {'ru': 'index.html', 'kk': 'kk/index.html', 'en': 'en/index.html'}
APP = os.path.join(ROOT, 'media', 'app')
MP4_MAX, WEBM_MAX, PIC_MAX = 1.5 * 1024 * 1024, 1.5 * 1024 * 1024, 150 * 1024


def read(p):
    with open(os.path.join(ROOT, p), encoding='utf-8') as f:
        return f.read()


def data():
    return json.loads(read('tools/hero_slides.json'))


def webp_size(path):
    """(width, height) of a webp: VP8 (lossy), VP8L or VP8X (extended — the files with an XMP chunk)"""
    with open(path, 'rb') as f:
        b = f.read(40)
    assert b[:4] == b'RIFF' and b[8:12] == b'WEBP', path
    kind = b[12:16]
    if kind == b'VP8X':
        return 1 + int.from_bytes(b[24:27], 'little'), 1 + int.from_bytes(b[27:30], 'little')
    if kind == b'VP8 ':
        return tuple(v & 0x3FFF for v in struct.unpack('<HH', b[26:30]))
    v = int.from_bytes(b[21:25], 'little')
    return (v & 0x3FFF) + 1, (v >> 14 & 0x3FFF) + 1


def probe(path):
    """ffprobe: streams and duration (None without ffprobe)"""
    if not shutil.which('ffprobe'):
        return None
    out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,codec_name,width,height:format=duration',
                          '-of', 'json', path], capture_output=True, text=True, check=True).stdout
    return json.loads(out)


class TestSlideList(unittest.TestCase):
    """one list of slides: tools/hero_slides.json → slide 1 in the markup, slides 2…N in assets/hero.<hash>.js"""

    @classmethod
    def setUpClass(cls):
        cls.d = data()
        cls.pages = {l: read(p) for l, p in PAGES.items()}

    def test_list(self):
        slides = self.d['slides']
        self.assertTrue(6 <= len(slides) <= 8, 'about 6–8 slides (owner 17.12)')
        self.assertEqual(self.d['photo_ms'], 5000, 'a photo stays about 5 s')
        self.assertEqual(len({s['id'] for s in slides}), len(slides))
        videos = [s for s in slides if s['src'].endswith('.mp4')]
        photos = [s for s in slides if s['src'].endswith('.jpg')]
        self.assertEqual(len(videos) + len(photos), len(slides))
        self.assertTrue(len(videos) >= 3 and 3 <= len(photos) <= 5, 'about 3 drink videos and 3–5 dish or dessert photos')
        self.assertEqual(slides[0]['src'], 'v11/latte-pechenye.mp4', 'the latte clip stays slide 1')
        for s in slides:
            self.assertTrue(s['why'].strip(), '%s: the reason is written down' % s['id'])
            src = os.path.join(APP, s['src'])
            self.assertTrue(os.path.isfile(src), s['src'])
            with open(src, 'rb') as f:
                self.assertEqual(xmp_ai.source_type(f.read()), xmp_ai.SOURCE_TYPE, '%s: the owner\'s app media, made with AI' % s['id'])
            keys = ('poster', 'webm', 'mp4', 'ms') if s in videos else ('img',)
            for k in keys:
                self.assertIn(k, s, '%s: built (tools/build_hero_video.py --slides)' % s['id'])
            for k in keys[:-1] if s in videos else keys:
                self.assertTrue(os.path.isfile(os.path.join(ROOT, s[k])), s[k])
            if s in videos:
                self.assertTrue(4000 <= s['ms'] <= 8000, '%s: a video plays once, 5–8 s: %d ms' % (s['id'], s['ms']))
        self.assertNotIn('media/app', read('tools/hero_slides.json'), 'sources as paths inside the app media folder (tests/test_app_media.py)')

    def test_data_in_the_code_file(self):
        path, text = seo.hero_js()
        want = [['/' + s['poster'], s['ms'], '/' + s['webm'], '/' + s['mp4']] if 'mp4' in s else ['/' + s['img'], self.d['photo_ms']]
                for s in self.d['slides']]
        self.assertEqual(seo.hero_data(), want)
        self.assertIn('var S = %s,' % seo.dumps(want), text, 'the list in place of __SLIDES__')
        self.assertEqual(read(os.path.relpath(path, ROOT)), text, 'python3 tools/seo_jsonld.py')
        self.assertEqual(text.split('\n', 1)[1], seo.strip_line_comments(read('tools/hero.js')).replace('__SLIDES__', seo.dumps(want))
                         .replace('__PHOTO_MS__', str(self.d['photo_ms'])))

    def test_slide_1_in_the_markup_others_only_in_js(self):
        s1 = self.d['slides'][0]
        for l, html in self.pages.items():
            root = '' if l == 'ru' else '/'
            media = re.search(r'<div class="hero-zone">\s*(?:<!--[^\n]*-->\s*)?<div class="hero-media">(.*?)</div>\s*<nav class="hero-nav"', html, re.S)
            self.assertIsNotNone(media, '%s: slide 1 inside .hero-media' % l)
            self.assertEqual(re.findall(r'<(video|img|source)\b', media.group(1)), ['video', 'source', 'source'], '%s: one video, nothing else' % l)
            self.assertIn('poster="%s%s"' % (root, s1['poster']), media.group(1), l)
            self.assertIn('<source src="%s%s" type="video/webm">' % (root, s1['webm']), media.group(1), l)
            self.assertIn('<source src="%s%s" type="video/mp4">' % (root, s1['mp4']), media.group(1), l)
            self.assertIn('<link rel="preload" href="%s%s" as="image" fetchpriority="high">' % (root, s1['poster']), html.split('</head>')[0], l)
            for s in self.d['slides'][1:]:
                for k in ('poster', 'webm', 'mp4', 'img'):
                    if k in s:
                        self.assertNotIn(os.path.basename(s[k]), html, '%s: slide %s — only as data in the JS file' % (l, s['id']))
            self.assertNotIn('hero-bars', re.sub(r'<style>.*?</style>', '', html, flags=re.S), '%s: the bars come from the script' % l)
            self.assertIn(seo.hero_tag() + '\n' + seo.site_tag(), html, '%s: the slideshow before the shared code (dcHs before the observer)' % l)
        self.assertEqual(seo.with_hero(self.pages['ru']), self.pages['ru'], 'markup = slide 1 of the list')
        for f in ('sitemap.xml', 'llms.txt', 'sw.js'):
            for s in self.d['slides'][1:]:
                self.assertNotIn('hero-' + s['id'], read(f), '%s: %s' % (f, s['id']))

    def test_generator_takes_slide_1_from_the_list(self):
        """change slide 1 in the list → the generator writes it into the markup and the preload (one place)"""
        html = self.pages['ru']
        s1 = self.d['slides'][0]
        old = seo.hero_slides
        try:
            seo.hero_slides = lambda: [dict(s1, video=True, poster='assets/x-poster.12345678.webp', webm='assets/x.12345678.webm', mp4='assets/x.12345678.mp4'),
                                       {'img': 'assets/y.12345678.webp', 'video': False, 'ms': 5000}]
            got = seo.with_hero(html)
        finally:
            seo.hero_slides = old
        self.assertIn('<video class="hero-video" poster="assets/x-poster.12345678.webp"', got)
        self.assertIn('<source src="assets/x.12345678.webm" type="video/webm">\n        <source src="assets/x.12345678.mp4" type="video/mp4">', got)
        self.assertIn('<link rel="preload" href="assets/x-poster.12345678.webp" as="image" fetchpriority="high">', got)
        self.assertNotIn(s1['poster'], got)


class TestSlideMedia(unittest.TestCase):
    """web files of the slides (tools/build_hero_video.py --slides)"""

    @classmethod
    def setUpClass(cls):
        cls.d = data()

    def test_videos(self):
        for s in self.d['slides']:
            if 'mp4' not in s:
                continue
            mp4, webm = os.path.join(ROOT, s['mp4']), os.path.join(ROOT, s['webm'])
            self.assertLessEqual(os.path.getsize(mp4), MP4_MAX, s['mp4'])
            self.assertLessEqual(os.path.getsize(webm), WEBM_MAX, s['webm'])
            with open(mp4, 'rb') as f:
                b = f.read()
            self.assertEqual(xmp_ai.source_type(b), xmp_ai.SOURCE_TYPE, '%s: XMP «создано ИИ»' % s['mp4'])
            kinds = [k for k, _, _ in xmp_ai.mp4_boxes(b)]
            self.assertLess(kinds.index('moov'), kinds.index('mdat'), '%s: faststart' % s['mp4'])
            if s is not self.d['slides'][0]:
                self.assertRegex(s['mp4'], r'^assets/hero-%s\.[0-9a-f]{8}\.mp4$' % s['id'])
                self.assertRegex(s['webm'], r'^assets/hero-%s\.[0-9a-f]{8}\.webm$' % s['id'])
                self.assertRegex(s['poster'], r'^assets/hero-%s-poster\.[0-9a-f]{8}\.webp$' % s['id'])
            for path, codec in ((mp4, 'h264'), (webm, 'vp9')):
                p = probe(path)
                if p is None:
                    continue
                v = [x for x in p['streams'] if x['codec_type'] == 'video']
                self.assertEqual([(x['codec_name'], x['width'], x['height']) for x in v], [(codec, 720, 1280)], path)
                self.assertFalse([x for x in p['streams'] if x['codec_type'] == 'audio'], '%s: no audio' % path)
                dur = float(p['format']['duration'])
                self.assertAlmostEqual(dur * 1000, s['ms'], delta=60, msg='%s: ms in the list = the clip' % path)
                if codec == 'h264':
                    self.assertLessEqual(os.path.getsize(path) * 8 / dur, 1.8e6 * 1.05, '%s: about 1.2–1.8 Mbit/s at most' % path)

    def test_pictures(self):
        for k, s in enumerate(self.d['slides']):
            pic = s.get('poster') or s['img']
            path = os.path.join(ROOT, pic)
            self.assertEqual(webp_size(path), (1080, 1920), pic)
            self.assertLessEqual(os.path.getsize(path), 30 * 1024 if k == 0 else PIC_MAX, pic)
            if k:                                   # slide 1 keeps its poster of fixes-1612 (no XMP; ffmpeg libwebp)
                self.assertRegex(pic, r'^assets/hero-%s(?:-poster)?\.[0-9a-f]{8}\.webp$' % s['id'])
                with open(path, 'rb') as f:
                    self.assertEqual(xmp_ai.source_type(f.read()), xmp_ai.SOURCE_TYPE, '%s: XMP «создано ИИ»' % pic)

    def test_not_precached_and_credits(self):
        sw = read('sw.js')
        pre = re.search(r'PRECACHE\s*=\s*\[(.*?)\]', sw, re.S).group(1)
        lic = read('docs/LICENSES-media.md')
        for s in self.d['slides']:
            for k in ('poster', 'webm', 'mp4', 'img'):
                if k in s:
                    self.assertNotIn(os.path.basename(s[k]), pre, 'media are not in the shell of the service worker')
                    self.assertIn(s[k], lic, 'docs/LICENSES-media.md: %s' % s[k])
            self.assertIn(s['src'], lic, 'docs/LICENSES-media.md: the source %s' % s['src'])
        self.assertIn("'assets/%s'" % os.path.basename(seo.hero_js()[0]), pre, 'the slideshow code is in the shell')
        for name in ('tools/hero_slides.json', 'tools/build_hero_video.py', 'tools/hero.js'):
            self.assertIn(name, lic)


HARNESS = r"""
const vm = require('vm'), fs = require('fs');
const code = fs.readFileSync(process.argv[2], 'utf8'), S = JSON.parse(process.argv[3]);
function make(opt) {
  opt = opt || {};
  const log = [], timers = [], made = [], anims = []; let tid = 0, nid = 0;
  const hs = (o) => (t, f, x) => { (o.hs[t] = o.hs[t] || []).push({ f, x }); };
  function El(tag, id) {
    const cls = new Set();
    this.tag = tag; this.id = id || 'e' + (++nid); this.style = {}; this.attrs = {}; this.children = []; this.hs = {};
    this.classList = { add: c => cls.add(c), contains: c => cls.has(c), toggle: (c, on) => on ? cls.add(c) : cls.delete(c) };
    this.addEventListener = hs(this);
    this.setAttribute = (k, v) => { this.attrs[k] = v; };
    const out = c => { const p = c.parentNode, k = p ? p.children.indexOf(c) : -1; if (k >= 0) p.children.splice(k, 1); };
    this.appendChild = c => { out(c); this.children.push(c); c.parentNode = this; return c; };
    this.insertBefore = (c, r) => { out(c); this.children.splice(this.children.indexOf(r), 0, c); c.parentNode = this; return c; };
    if (tag === 'video') {
      this.paused = true; this.currentTime = 0; this.error = null;
      this.canPlayType = t => { log.push(['canPlayType', t]); return opt.vp9 || ''; };
      this.play = () => { this.paused = false; log.push(['play', this.id]);
        return opt.reject ? Promise.reject(Object.assign(new Error('refused'), { name: opt.reject })) : Promise.resolve(); };
      this.pause = () => { this.paused = true; log.push(['pause', this.id]); };
    }
    if (!opt.noWaapi) this.animate = (kf, o) => {
      const a = { el: this.id, kf, o, state: 'running', currentTime: 0, onfinish: null,
        play() { if (this.state !== 'cancelled') this.state = 'running'; }, pause() { if (this.state !== 'cancelled') this.state = 'paused'; },
        cancel() { this.state = 'cancelled'; } };
      a.effect = { updateTiming: t => { a.o.duration = t.duration; a.retimed = 1; } };
      anims.push(a); return a;
    };
  }
  Object.defineProperty(El.prototype, 'innerHTML', { set(s) {
    this._html = s; this._fills = (s.match(/<b><\/b>/g) || []).map((_, k) => new El('b', 'fill' + k));
    const im = /^<img ([^>]*)>$/.exec(s);                 // the picture of a video box
    if (im) { const e = new El('img'); e.src = /src="([^"]*)"/.exec(im[1])[1]; e.attrs.class = /class="([^"]*)"/.exec(im[1])[1];
              e.attrs.draggable = /draggable="([^"]*)"/.exec(im[1])[1]; this.children = []; this.appendChild(e); } }, get() { return this._html; } });
  Object.defineProperty(El.prototype, 'className', { set(s) { this._cn = s; this.classList.add(s); }, get() { return this._cn; } });
  Object.defineProperty(El.prototype, 'offsetWidth', { get() { log.push(['reflow', this.id]); return 390; } });
  El.prototype.querySelectorAll = function (s) { return s === 'b' ? this._fills : []; };
  const v0 = new El('video', 'v0'); v0.preload = 'none'; v0.loop = true;
  const media = new El('div', 'media'); media.querySelector = s => s === '.hero-video' ? v0 : null; media.appendChild(v0);
  const zone = new El('div', 'zone'); zone.querySelector = s => s === '.hero-media' ? media : null;
  zone.getBoundingClientRect = () => ({ left: 0, right: 390, top: 0, bottom: 540 });
  const hero = new El('section', 'hero');
  const body = new El('body', 'body'); if (opt.ovl) body.classList.add('ovl');
  const doc = { hidden: false, readyState: opt.loading ? 'loading' : 'complete', body, hs: {},
    querySelector: s => s === '.hero-zone' ? zone : s === '.hero' ? hero : null,
    createElement: t => { const e = new El(t); made.push(e); return e; } };
  doc.addEventListener = hs(doc);
  const win = { hs: {} }; win.addEventListener = hs(win);
  const ctx = Object.assign(win, { document: doc, navigator: { connection: opt.conn },
    matchMedia: q => ({ matches: !!opt.reduce && /reduce/.test(q) }),
    setTimeout: (f, ms) => { timers.push({ id: ++tid, f, ms }); return tid; },
    clearTimeout: id => { const i = timers.findIndex(x => x.id === id); if (i >= 0) timers.splice(i, 1); } });
  ctx.window = ctx; vm.createContext(ctx); vm.runInContext(code, ctx);
  const fire = (o, t, ev) => (o.hs[t] || []).forEach(h => h.f(ev || {}));
  const bars = made.find(e => e.tag === 'div');
  const slides = () => media.children;
  const cur = () => anims.filter(a => a.state !== 'cancelled').slice(-1)[0];
  const videos = () => slides().map(e => e.v).filter(Boolean);
  const inPlace = e => !e.style.transform || e.style.transform === 'translate3d(0%,0,0)';
  const shown = () => slides().filter(inPlace).map(e => e.id);
  const here = () => slides().filter(inPlace).slice(-1)[0];
  // a slide (or a video) → its picture: a photo, or the poster <img> of a video box
  const src = e => e.tag === 'img' ? e.src : e.tag === 'video' ? src(e.parentNode) : e.children[0].src;
  const plays = v => log.filter(x => x[0] === 'play' && x[1] === v.id).length;
  return { ctx, doc, win, zone, hero, media, v0, bars, made, anims, log, timers, fire, slides, cur, videos, shown, src, here, plays,
    land: () => fire(media, 'transitionend', { target: here() }),
    run: (v, t) => { v.currentTime = t; fire(media, 'timeupdate', { target: v }); },
    look: e => ({ tag: e.tag, pic: e.tag === 'img' ? e.src : e.children[0].tag === 'img' && e.children[0].src,
                  top: e.v ? [e.children.indexOf(e.v), e.children.length, e.v.style.opacity, e.v.paused] : null }),
    flush: () => { const t = timers.splice(0); t.forEach(x => x.f()); return t.map(x => x.ms); },
    playing: () => videos().filter(v => !v.paused).map(src),
    fills: () => bars._fills.map(f => f.style.transform || ''),
    touch: (x0, y0, x1, y1) => { fire(hero, 'touchstart', { touches: [{ clientX: x0, clientY: y0 }] }); const st = cur() && cur().state;
                                 fire(hero, 'touchend', { changedTouches: [{ clientX: x1, clientY: y1 }] }); return st; } };
}
(async () => {
const out = {}, tick = () => new Promise(r => setImmediate(r));
const KV = S.findIndex((s, k) => k > 0 && s.length > 2);       // the first video slide after slide 1 (matcha)
// m: to slide k by the clock — each slide in place, its video playing (time moves), then its clock ends
const to = (m, k) => { while (m.src(m.here()) !== S[k][0]) { const v = m.here().v; if (v) m.run(v, .2); m.cur().onfinish(); m.land(); } };
// normal: a full loop and back to slide 1
let m = make();
out.bars = { cls: m.bars._cn, hidden: m.bars.attrs['aria-hidden'], n: m.bars._fills.length, inZone: m.zone.children.includes(m.bars) };
const steps = [], change = [];
let mark = 0;
for (let k = 0; k <= S.length; k++) {
  // the slide change (slide 1: page load): before it is in place and before its video plays, what shows is its picture
  const e = m.here(), v = e.v, ch = m.look(e);
  if (k === S.length) out.v0time = m.v0.currentTime;
  ch.early = v ? m.log.slice(mark).filter(x => x[0] === 'play' && x[1] === v.id).length : 0;
  m.land();
  if (v) {
    ch.landed = m.plays(v);
    m.fire(m.media, 'playing', { target: v }); ch.onPlaying = v.style.opacity;    // playing alone: frames may not move yet
    m.run(v, 0); ch.atZero = v.style.opacity;
    m.run(v, .2); ch.moving = v.style.opacity;
  }
  change.push(ch);
  const a = m.cur();
  const preWaits = m.timers.map(t => t.ms);
  const before = m.videos().map(v => [m.src(v), v.preload]);
  m.flush();
  steps.push({ dur: a.o.duration, fill: a.el, kf: a.kf, playing: m.playing(), made: m.slides().map(m.src), shown: m.shown(),
               preload: m.videos().filter(v => v.preload === 'auto').map(m.src), before, preWaits, fills: m.fills(),
               trans: m.slides().map(e => e.style.transition || '') });
  if (k === S.length - 1) m.v0.currentTime = 6;      // slide 1 played before: it starts again from 0
  mark = m.log.length;
  a.onfinish();
}
out.loop = steps;
out.change = change;
// late video: the clock follows the clip, from the first moment its time moves (once a turn)
m = make(); m.cur().currentTime = 900; m.fire(m.media, 'playing', { target: m.v0 }); m.run(m.v0, 0); out.lateWait = m.cur().currentTime;
m.run(m.v0, .3); out.late = m.cur().currentTime; m.cur().currentTime = 5000; m.run(m.v0, 5.1); out.lateOnce = m.cur().currentTime;
m.cur().onfinish(); const other = m.cur(); other.currentTime = 1234; m.run(m.v0, 6); out.lateOther = other.currentTime;
// play() only when the slide is in place: not while it slides in, not on the end of other transitions
m = make(); to(m, KV - 1); m.run(m.here().v || m.v0, .2); m.cur().onfinish();
{ const e = m.here(), v = e.v, ip = {};
  ip.sliding = m.plays(v);
  m.fire(m.media, 'transitionend', { target: v }); m.fire(m.media, 'transitionend', { target: m.slides()[0] }); ip.otherEnds = m.plays(v);
  m.ctx.dcHs(true); ip.syncWhileSliding = m.plays(v);
  m.land(); ip.inPlace = m.plays(v);
  m.fire(m.media, 'canplay', { target: v }); ip.canplay = m.plays(v);
  m.run(v, .3); m.fire(m.media, 'canplay', { target: v }); ip.canplayPlaying = m.plays(v);
  ip.waits = m.timers.map(t => t.ms);
  out.inPlace = ip; }
// a video that does not start within 2 s of play(), or fails: this turn it stays its picture, for photo_ms
const fb = {};
m = make(); to(m, KV - 1); m.cur().onfinish();
{ const v = m.here().v, ids = new Set(m.timers.map(x => x.id));
  m.land();                                                    // in place: play() and its 2 s wait
  const t = m.timers.filter(x => !ids.has(x.id));
  fb.timer = t.map(x => x.ms); t.forEach(x => x.f());
  fb.noStart = { dur: m.cur().o.duration, paused: v.paused, op: v.style.opacity, plays: m.plays(v) };
  m.ctx.dcHs(true); m.fire(m.media, 'canplay', { target: v }); m.run(v, .5); fb.noStart.after = [m.plays(v), v.style.opacity];
  const KV2 = S.findIndex((s, k) => k > KV && s.length > 2);   // the next video slide: videos go on
  if (KV2 > 0) { m.cur().onfinish(); m.land(); to(m, KV2); fb.noStart.next = [m.here().tag, m.plays(m.here().v)]; } }
m = make(); to(m, KV);
{ const v = m.here().v; m.run(v, 1); m.fire(m.media, 'error', { target: v });
  fb.error = { dur: m.cur().o.duration, paused: v.paused, op: v.style.opacity, t2: m.timers.filter(x => x.ms === 2000).length }; }
m = make(); to(m, KV - 1);
{ const nx = m.slides().slice(-1)[0]; nx.v.error = { code: 2 }; m.cur().onfinish(); m.land();
  fb.preError = { dur: m.cur().o.duration, plays: m.plays(nx.v), op: nx.v.style.opacity }; }
m = make(); m.fire(m.media, 'error', { target: m.slides()[1] }); fb.otherError = m.cur().o.duration;
out.fb = fb;
// play() refused (iPhone Low Power Mode, a WebView that wants a tap): a photo at once; no other video plays or loads this visit
for (const name of ['NotAllowedError', 'NotSupportedError', 'AbortError']) {
  m = make({ reject: name });
  const r = { now: m.cur().o.duration, op: m.v0.style.opacity };
  await tick();
  r.dur = m.cur().o.duration; r.state = m.cur().state; r.pic = m.look(m.here());
  const vs = m.made.filter(e => e.tag === 'video').length, durs = [r.dur];
  for (let k = 1; k <= S.length; k++) { m.flush(); m.cur().onfinish(); m.land(); durs.push(m.cur().o.duration); }
  await tick();
  r.durs = durs; r.newVideos = m.made.filter(e => e.tag === 'video').length - vs;
  r.plays = m.log.filter(x => x[0] === 'play').length; r.auto = m.videos().filter(v => v.preload === 'auto').length;
  r.tags = m.slides().map(e => e.tag);
  out[name] = r;
}
// one file per video, set as src: webm only when the browser is sure of VP9, else mp4
out.src = {};
for (const [name, vp9] of [['none', ''], ['maybe', 'maybe'], ['probably', 'probably']]) {
  m = make({ vp9 }); to(m, KV);
  out.src[name] = { v0: m.v0.src, v: m.here().v.src, ask: m.log.filter(x => x[0] === 'canPlayType').map(x => x[1]),
                    sources: m.made.filter(e => e.tag === 'source').length + (m.v0.children.length), html: m.videos().map(v => v._html || '') };
}
// pauses
m = make(); const st = () => [m.cur().state, m.playing().length];
const p = {};
m.ctx.dcHs(false); p.off = st(); m.ctx.dcHs(true); p.on = st();
m.doc.hidden = true; m.fire(m.doc, 'visibilitychange'); p.hidden = st(); m.doc.hidden = false; m.fire(m.doc, 'visibilitychange'); p.visible = st();
m.fire(m.zone, 'pointerenter', { pointerType: 'touch' }); p.touchEnter = st();
m.fire(m.zone, 'pointerenter', { pointerType: 'mouse' }); p.mouseOver = st(); m.fire(m.zone, 'pointerleave', { pointerType: 'mouse' }); p.mouseOut = st();
m.ctx.dcHold(1); p.menu = st(); m.ctx.dcHold(0); p.menuGone = st();
p.held = m.touch(200, 300, 202, 301); p.afterTap = st(); p.slide = m.anims.filter(a => a.state !== 'cancelled').length;
m.ctx.dcHs(false); m.ctx.dcHold(1); m.ctx.dcHs(true); p.both = st(); m.ctx.dcHold(0); p.bothGone = st();
out.pause = p;
out.ovl = (m = make({ ovl: true }), [m.cur().state, m.playing().length]);
// swipe
m = make(); const sw = {};
m.touch(200, 300, 120, 310); sw.left = [m.cur().o.duration, m.shown(), m.slides().slice(0, 2).map(e => /^transform \.6s/.test(e.style.transition) ? 1 : 0)];
m.touch(100, 300, 190, 290); sw.right = [m.cur().o.duration, m.shown()];
m.touch(100, 300, 190, 290); sw.wrap = [m.cur().o.duration, m.shown(), m.slides().map(m.src).slice(-1)[0]];
m.touch(200, 300, 140, 450); sw.vertical = m.shown();     // 60 px sideways, 150 px down: a scroll
m.touch(200, 600, 100, 600); sw.outside = m.shown();
m.fire(m.hero, 'touchcancel'); sw.cancel = m.cur().state;
m.fire(m.zone, 'pointerdown', { pointerType: 'mouse', clientX: 300, clientY: 200 }); m.fire(m.zone, 'pointerup', { pointerType: 'mouse', clientX: 200, clientY: 210 });
sw.mouse = m.shown();
m.fire(m.zone, 'pointerdown', { pointerType: 'touch', clientX: 300, clientY: 200 }); m.fire(m.zone, 'pointerup', { pointerType: 'touch', clientX: 100, clientY: 200 });
sw.touchPointer = m.shown();
out.swipe = sw;
// reduced motion: no clock, no video, swipe at once
m = make({ reduce: true });
out.reduce = { anims: m.anims.length, fills: m.fills(), made: m.made.filter(e => e.tag !== 'div').map(e => e.tag) };
m.touch(200, 300, 100, 300); m.touch(200, 300, 100, 300);
out.reduce.after = { anims: m.anims.length, fills: m.fills(), shown: m.shown(), tags: m.slides().map(e => e.tag), trans: m.slides().map(e => e.style.transition),
                     plays: m.log.filter(x => x[0] === 'play').length, timers: m.timers.length };
out.noWaapi = (m = make({ noWaapi: true }), { plays: m.log.filter(x => x[0] === 'play').length, tags: m.slides().map(e => e.tag), fills: m.fills() });
// Save-Data, 2g, slow-2g: posters and photos only (a full loop); 3g / 4g — videos
for (const [name, conn] of [['saveData', { saveData: true }], ['2g', { effectiveType: '2g' }], ['slow2g', { effectiveType: 'slow-2g' }], ['3g', { effectiveType: '3g' }]]) {
  m = make({ conn }); const durs = [];
  for (let k = 0; k < S.length; k++) { durs.push(m.cur().o.duration); m.flush(); m.cur().onfinish(); }
  out[name] = { durs, tags: m.slides().map(e => e.tag), plays: m.log.filter(x => x[0] === 'play').length,
                pics: m.slides().map(m.src), auto: m.videos().filter(v => v.preload === 'auto').length, src: m.v0.src || '',
                hidden: m.videos().map(v => v.style.opacity) };
}
// before load: bars at once, nothing moves until load
m = make({ loading: true }); out.loading = { anims: m.anims.length, bars: !!m.bars, load: (m.win.hs.load || []).length };
m.fire(m.win, 'load'); out.loading.after = m.anims.length;
// slide 1 of the markup: its box at once (before load), the picture under the video
m = make({ loading: true }); out.box1 = { look: m.look(m.slides()[0]), n: m.slides().length, cls: m.slides()[0]._cn,
  hidden: m.slides()[0].attrs['aria-hidden'], muted: [m.v0.muted, m.v0.defaultMuted], drag: m.slides()[0].children[0].attrs.draggable };
console.log(JSON.stringify(out));
})().catch(e => { console.error(e); process.exit(1); });
"""


class TestSlideshowBehaviour(unittest.TestCase):
    """tools/hero.js (as built into assets/hero.<hash>.js) on a stub DOM in node"""

    @classmethod
    def setUpClass(cls):
        node = find_node()
        if not node:
            raise unittest.SkipTest('нет node')
        cls.S = seo.hero_data()
        with tempfile.TemporaryDirectory() as d:
            h, f = os.path.join(d, 'h.js'), os.path.join(d, 'code.js')
            with open(h, 'w', encoding='utf-8') as fh:
                fh.write(HARNESS)
            with open(f, 'w', encoding='utf-8') as fh:
                fh.write(seo.hero_js()[1])
            r = subprocess.run([node, h, f, json.dumps(cls.S)], capture_output=True, text=True, timeout=60)
        if r.returncode:
            raise AssertionError(r.stderr[-2000:])
        cls.got = json.loads(r.stdout.strip().splitlines()[-1])

    def test_bars(self):
        self.assertEqual(self.got['bars'], {'cls': 'hero-bars', 'hidden': 'true', 'n': len(self.S), 'inZone': True})

    def test_auto_advance_loop(self):
        S, loop = self.S, self.got['loop']
        n = len(S)
        self.assertEqual([x['dur'] for x in loop], [s[1] for s in S] + [S[0][1]], 'a photo 5 s, a video its own length; then slide 1 again')
        self.assertEqual([x['fill'] for x in loop], ['fill%d' % k for k in range(n)] + ['fill0'], 'the clock is the bar of the current slide')
        self.assertEqual(loop[0]['kf'], [{'transform': 'scaleX(0)'}, {'transform': 'none'}])
        for k, x in enumerate(loop):
            i = k % n
            want = ['none'] * i + ['scaleX(0)'] * (n - i)
            self.assertEqual(x['fills'], want, 'slide %d: bars before it full, the rest empty (its own one is animated)' % (i + 1))
            self.assertEqual(x['playing'], [S[i][0]] if len(S[i]) > 2 else [], 'slide %d: only the current video plays' % (i + 1))
        self.assertEqual(self.got['v0time'], 0, 'slide 1 starts from the beginning again')

    def test_next_only(self):
        S, loop, n = self.S, self.got['loop'], len(self.S)
        for k, x in enumerate(loop[:n]):
            self.assertEqual(x['made'], [s[0] for s in S[:min(n, k + 2)]], 'slide %d: only the next slide is made' % (k + 1))
            nxt = S[(k + 1) % n]
            # the next video loads 3 s before its turn — and no other one starts to load
            new_auto = [p for p in x['preload'] if [p, 'auto'] not in x['before']]
            self.assertEqual(new_auto, [nxt[0]] if len(nxt) > 2 else [], 'slide %d: only the next video starts to load' % (k + 1))
            self.assertEqual(x['preWaits'], [max(0, S[k][1] - 3000)], 'slide %d: 3 s before the end' % (k + 1))
            before = dict(map(tuple, x['before']))
            if len(nxt) > 2 and k + 1 < n:
                self.assertEqual(before[nxt[0]], 'none', 'slide %d: the next video waits (preload none) until 3 s before' % (k + 1))
        self.assertEqual(self.got['loop'][0]['trans'][0], '', 'slide 1 starts in place')
        self.assertTrue(all('transform .6s' in t for t in self.got['loop'][1]['trans'][:2]), 'slides move sideways, .6 s')

    def test_late_video_pulls_the_clock(self):
        self.assertEqual(self.got['lateWait'], 900, 'the event playing or a time of 0 is not a start yet')
        self.assertEqual(self.got['late'], 300, 'the first moment its time moves: the clock = the clip\'s time')
        self.assertEqual(self.got['lateOnce'], 5000, 'once a turn (slide 1 loops: its wrap to 0 must not pull the clock back)')
        self.assertEqual(self.got['lateOther'], 1234, 'an old slide\'s video does not touch the clock')

    def test_picture_at_every_change(self):
        """owner 17.12 (hero-video-white-1712): «надо просто картинку тогда показывать, а не пустой экран» — at every slide
        change, before the video plays, what shows is the poster <img>; the video covers it only when its time moves"""
        S, ch = self.S, self.got['change']
        self.assertEqual(len(ch), len(S) + 1)
        for k, c in enumerate(ch):
            s = S[k % len(S)]
            self.assertEqual(c['pic'], s[0], 'slide %d: its picture (poster or photo) is an <img> in the slide' % (k % len(S) + 1))
            if len(s) == 2:
                self.assertEqual((c['tag'], c['top']), ('img', None), 'slide %d: a photo' % (k % len(S) + 1))
                continue
            n = k % len(S) + 1
            self.assertEqual(c['tag'], 'div', 'slide %d: a box — the <img> and the <video>' % n)
            self.assertEqual(c['top'][:3], [1, 2, 0], 'slide %d: the video over the <img>, invisible (opacity 0) at the change' % n)
            if k:
                self.assertEqual(c['early'], 0, 'slide %d: no play() while it slides in' % n)
            self.assertGreaterEqual(c['landed'], 1, 'slide %d: play() once in place' % n)
            self.assertEqual((c['onPlaying'], c['atZero']), (0, 0), 'slide %d: the event playing or time 0 — still the picture' % n)
            self.assertEqual(c['moving'], 1, 'slide %d: its time moves — the video covers the picture' % n)

    def test_slide_1_box(self):
        b = self.got['box1']
        self.assertEqual(b['look'], {'tag': 'div', 'pic': self.S[0][0], 'top': [1, 2, 0, True]},
                         'slide 1 of the markup: its poster as an <img> under the <video> at once (before load), the video hidden')
        self.assertEqual((b['n'], b['cls'], b['hidden'], b['muted'], b['drag']), (1, 'hero-video', 'true', [True, True], 'false'))

    def test_play_only_in_place(self):
        ip = self.got['inPlace']
        self.assertEqual((ip['sliding'], ip['otherEnds'], ip['syncWhileSliding']), (0, 0, 0),
                         'no play() while the slide comes in (an iPhone does not start a muted video off screen)')
        self.assertEqual(ip['inPlace'], 1, 'transitionend of the slide itself — play()')
        self.assertEqual((ip['canplay'], ip['canplayPlaying']), (2, 2), 'canplay — one more play(), only while it has not started')

    def test_photo_when_no_start_or_error(self):
        fb, P = self.got['fb'], seo.hero_photo_ms()
        self.assertEqual(fb['timer'], [2000], 'play() and a 2 s wait for the first frames')
        self.assertEqual(fb['noStart'], {'dur': P, 'paused': True, 'op': 0, 'plays': 1, 'after': [1, 0], 'next': fb['noStart'].get('next')},
                         'no start within 2 s — the picture for photo_ms; no new play() in this turn, not even on canplay')
        if 'next' in fb['noStart']:
            self.assertEqual(fb['noStart']['next'][0], 'div', 'the next video slide is still a video (a slow start is not a refusal)')
            self.assertGreaterEqual(fb['noStart']['next'][1], 1)
        self.assertEqual(fb['error'], {'dur': P, 'paused': True, 'op': 0, 't2': 0}, 'its file fails while it plays — the picture')
        self.assertEqual(fb['preError'], {'dur': P, 'plays': 0, 'op': 0}, 'the next video failed while loading — a photo from its start')
        self.assertEqual(fb['otherError'], self.S[0][1], 'an error of another element does not touch the current slide')

    def test_refused_play(self):
        """owner 17.12: iPhone, DuckDuckGo (WKWebView), Low Power Mode — play() rejects with NotAllowedError"""
        S, P = self.S, seo.hero_photo_ms()
        for name in ('NotAllowedError', 'NotSupportedError'):
            r = self.got[name]
            self.assertEqual(r['now'], S[0][1])
            self.assertEqual((r['dur'], r['state']), (P, 'running'), '%s: slide 1 is a photo at once, the slides go on' % name)
            self.assertEqual(r['pic'], {'tag': 'div', 'pic': S[0][0], 'top': [1, 2, 0, True]}, '%s: slide 1 shows its poster <img>' % name)
            self.assertEqual(r['durs'], [P] * (len(S) + 1), '%s: every slide then changes as a photo' % name)
            self.assertEqual((r['newVideos'], r['plays'], r['auto']), (0, 1, 0), '%s: no other video plays or loads in this visit' % name)
            self.assertEqual(r['tags'], ['div'] + ['img'] * (len(S) - 1), '%s: posters and photos' % name)
        r = self.got['AbortError']
        self.assertEqual(r['dur'], S[0][1], 'AbortError (our own pause() during play()) is not a refusal')
        self.assertGreater(r['newVideos'], 0)

    def test_one_file_per_video(self):
        src, S, k = self.got['src'], self.S, next(k for k, s in enumerate(self.S) if k and len(s) > 2)
        for name, ext in (('none', 3), ('maybe', 3), ('probably', 2)):
            g = src[name]
            self.assertEqual(g['ask'], ['video/webm; codecs="vp9"'], 'asked once, with the codec')
            self.assertEqual((g['v0'], g['v']), (S[0][ext], S[k][ext]), 'canPlayType %s → %s for slide 1 and the others' % (name, S[0][ext][-4:]))
            self.assertFalse(any(g['html']), 'one src, no <source> list')

    def test_pauses(self):
        p = self.got['pause']
        run, stop = ['running', 1], ['paused', 0]
        self.assertEqual((p['off'], p['on']), (stop, run), 'hero off screen (FAB observer → dcHs) — everything stops')
        self.assertEqual((p['hidden'], p['visible']), (stop, run), 'hidden tab')
        self.assertEqual(p['touchEnter'], run, 'touch pointerenter does not stick (iOS)')
        self.assertEqual((p['mouseOver'], p['mouseOut']), (stop, run), 'mouse over the photo')
        self.assertEqual((p['menu'], p['menuGone']), (stop, run), 'menu or branch sheet over the page (bg() → dcHold)')
        self.assertEqual((p['held'], p['afterTap'], p['slide']), ('paused', run, 1), 'finger down — pause, let go — on, same slide')
        self.assertEqual((p['both'], p['bothGone']), (stop, run))
        self.assertEqual(self.got['ovl'], stop, 'opened at /#menu — held from the start')

    def test_swipe(self):
        S, sw, n = self.S, self.got['swipe'], len(self.S)
        self.assertEqual(sw['left'][0], S[1][1], 'swipe left — the next slide')
        self.assertEqual(sw['left'][2], [1, 1], 'both slide sideways')
        self.assertEqual(sw['right'][0], S[0][1], 'swipe right — back')
        self.assertEqual((sw['wrap'][0], sw['wrap'][2]), (S[n - 1][1], S[n - 1][0]), 'back from slide 1 — the last one, from the left')
        self.assertEqual(sw['vertical'], sw['wrap'][1], 'a vertical move is a page scroll, not a swipe')
        self.assertEqual(sw['outside'], sw['wrap'][1], 'a swipe that starts below the photo (text, buttons) does nothing')
        self.assertEqual(sw['cancel'], 'running')
        self.assertNotEqual(sw['mouse'], sw['wrap'][1], 'mouse drag on a computer')
        self.assertEqual(sw['touchPointer'], sw['mouse'], 'touch pointer events are not counted twice')

    def test_reduced_motion(self):
        r = self.got['reduce']
        self.assertEqual(r['anims'], 0, 'no auto-advance')
        self.assertEqual(r['fills'][0], 'none', 'the bar of slide 1 shows where we are')
        self.assertNotIn('video', r['made'])
        a = r['after']
        self.assertEqual((a['anims'], a['plays'], a['timers']), (0, 0, 0), 'no clock, no video, no preload')
        self.assertEqual(a['fills'][:3], ['none', 'none', 'none'], 'swipe still works')
        self.assertEqual(a['tags'][1:], ['img', 'img', 'img'], 'posters and photos')
        self.assertTrue(all(t == 'none' for t in a['trans']), 'at once, no sliding')
        self.assertEqual(self.got['noWaapi']['plays'], 0, 'no Web Animations — as reduced motion')
        self.assertEqual(self.got['noWaapi']['fills'][0], 'none')

    def test_save_data_and_slow_network(self):
        S = self.S
        for name in ('saveData', '2g', 'slow2g'):
            g = self.got[name]
            self.assertEqual(g['plays'], 0, '%s: no video plays' % name)
            self.assertEqual(g['tags'], ['div'] + ['img'] * (len(S) - 1), '%s: no video element is made (slide 1 — its poster box)' % name)
            self.assertEqual((g['src'], g['hidden']), ('', [0]), '%s: slide 1\'s video gets no file and stays hidden' % name)
            self.assertEqual(g['pics'], [s[0] for s in S], '%s: posters and photos' % name)
            self.assertEqual(g['auto'], 0, '%s: nothing preloads video' % name)
            self.assertEqual(g['durs'], [seo.hero_photo_ms()] * len(S), '%s: they still change, each as a photo (photo_ms)' % name)
        g = self.got['3g']
        self.assertEqual(g['tags'], ['div' if len(s) > 2 else 'img' for s in S], '3g — videos (boxes)')
        self.assertGreater(g['plays'], 0)

    def test_waits_for_load(self):
        self.assertEqual(self.got['loading'], {'anims': 0, 'bars': True, 'load': 1, 'after': 1})

    def test_source(self):
        src = read('tools/hero.js')
        code = seo.strip_line_comments(src)
        self.assertNotIn('IntersectionObserver', code, 'the one observer on .hero (FAB_JS) is reused')
        self.assertNotRegex(code, r'requestAnimationFrame|setInterval', 'the clock is a Web Animation, no per-frame code')
        self.assertNotRegex(code, r'=>|\blet\b|\bconst\b|`', 'ES5, like the rest of the shared code')
        self.assertLess(code.index('prefers-reduced-motion: reduce'), code.index('.animate('))
        self.assertIn("/2g/.test(c.effectiveType || '')", code)
        self.assertIn('c.saveData', code)
        self.assertIn("canPlayType('video/webm; codecs=\"vp9\"') == 'probably' ? 2 : 3", code, 'one file: webm only when sure, else mp4')
        self.assertNotIn('<source', code, 'one src, not a <source> list (an error goes to the <source>, a decode error has no fallback)')
        self.assertIn("addEventListener('transitionend'", code, 'play() when the slide is in place')
        self.assertIn("addEventListener('timeupdate'", code, 'the video covers its picture when its time moves')
        self.assertNotIn("addEventListener('playing'", code, 'playing alone is not frames on the screen')
        self.assertIn('/NotAllowed|NotSupported/', code, 'a refused play() — photos for the rest of the visit')
        self.assertIn("a.effect.updateTiming({ duration: P })", code)
        self.assertEqual(code.count('__PHOTO_MS__'), 1)
        self.assertIn('P = %d,' % seo.hero_photo_ms(), seo.hero_js()[1], 'photo_ms of the list in the built file')
        self.assertIn("window.dcHold&&dcHold(off)", read('tools/home.js'), 'the menu over the page holds the slides')
        self.assertNotIn(".hero-video,.grill-video", read('tools/home.js'), 'bg() does not touch slide elements (img has no pause)')


class TestWithoutJs(unittest.TestCase):
    def test_slide_1_poster_stays(self):
        for l, p in PAGES.items():
            html = read(p)
            vid = re.search(r'<video class="hero-video" ([^>]*)>', html).group(1)
            self.assertNotIn('autoplay', vid, l)
            self.assertIn('preload="none"', vid, l)
            self.assertEqual(html.count('class="hero-video"'), 1, '%s: one slide in the markup' % l)

    def test_css(self):
        for l, p in PAGES.items():
            html = read(p)
            css = re.sub(r'/\*.*?\*/', '', html[html.index('<style>'):html.index('</style>')], flags=re.S)
            rule = lambda sel: re.search(r'\n' + re.escape(sel) + r'\{([^}]*)\}', css).group(1)
            self.assertEqual(rule('.hero-media'), 'position:absolute;inset:0', l)
            self.assertIn('pointer-events:none', rule('.hero-bars'), l)
            self.assertIn('z-index:3', rule('.hero-bars'), '%s: above the caption shade (.hero-cap z 2)' % l)
            self.assertIn('bottom:64px', rule('.hero-bars'), '%s: phone — between the h1 (76 px) and the pills (56 px)' % l)
            self.assertIn('height:3px;border-radius:2px;background:var(--c-glass-dark-line)', rule('.hero-bars i'), l)
            self.assertIn('background:#FFFFFF;transform:scaleX(0);transform-origin:0 0', rule('.hero-bars b'), l)
            desk = css.split('@media(min-width:1024px){', 1)[1]
            self.assertIn('.hero-bars{left:20px;right:20px;bottom:76px}', desk[:desk.index('\n}\n')], '%s: computer — above the chips' % l)
            self.assertIn('.px-on .hero-media{transform:translate3d(0,var(--py,0px),0) scale(1.12)', css, '%s: parallax moves all slides' % l)
            self.assertIn('.px-on .hero-media{transform:none!important}', css, l)
            self.assertNotIn('.px-on .hero-video', css, l)


def _lin(c):
    c /= 255
    return c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4


def ratio(a, b):
    la, lb = sorted((.2126 * _lin(x[0]) + .7152 * _lin(x[1]) + .0722 * _lin(x[2]) for x in (a, b)), reverse=True)
    return (la + .05) / (lb + .05)


class TestSlideContrast(unittest.TestCase):
    """the white h1 and the section pills on the phone, the glass chips on the computer — readable on every slide: real
    pixels of every poster and photo and of the video frames (2 per second), the box as the browser shows it (object-fit
    cover, object-position 42% 50%; phone 320–430×540, computer 536×580 with the parallax: scale 1.12, ±35 px), the shade
    --shade-hero as the CSS lays it (TestHeroContrast in test_redesign_home.py). Measured 17.12: h1 ≥ 4.84, pills ≥ 5.14,
    computer chips ≥ 4.55 — the bound is 4.5 (small text) for all three."""
    SH = (10, 12, 10)

    @classmethod
    def setUpClass(cls):
        try:
            from PIL import Image
        except ImportError:
            raise unittest.SkipTest('нет Pillow')
        cls.Image = Image

    def frames(self, s, d):
        Image = self.Image
        pics = [Image.open(os.path.join(ROOT, s.get('poster') or s['img'])).convert('RGB')]
        if 'mp4' in s and shutil.which('ffmpeg'):
            sub = os.path.join(d, s['id'])
            os.makedirs(sub)
            subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(ROOT, s['mp4']), '-vf', 'fps=2', os.path.join(sub, 'f%03d.png')], check=True)
            pics += [Image.open(os.path.join(sub, f)).convert('RGB') for f in sorted(os.listdir(sub))]
        return pics

    def box(self, im, bw, bh, zoom=1.0, dy=0):
        W, H = im.size
        s = max(bw / W, bh / H) * zoom
        sw, sh = round(W * s), round(H * s)
        out = self.Image.new('RGB', (bw, bh))
        out.paste(im.resize((sw, sh), self.Image.LANCZOS), (round((bw - sw) * .42), round((bh - sh) * .5 + dy)))
        return out

    def worst(self, box, rows, x0, x1, alpha, glass=0.0):
        px, w = box.load(), 99.0
        for y in rows:
            a = alpha(y)
            for x in range(x0, x1, 2):
                q = [c * (1 - a) + s * a for c, s in zip(px[x, y], self.SH)]
                if glass:
                    q = [c * (1 - glass) + 255 * glass for c in q]
                w = min(w, ratio((255, 255, 255), q))
        return w

    def test_every_slide(self):
        shade = lambda y, top, full, bottom: .58 * max(0, (y - top) / (full - top)) if y < full else .58 + .14 * (y - full) / (bottom - full)
        css = read('index.html')
        self.assertIn('--shade-hero:linear-gradient(180deg,rgba(10,12,10,0),rgba(10,12,10,.58) 96px,rgba(10,12,10,.72));', css)
        with tempfile.TemporaryDirectory() as d:
            for s in data()['slides']:
                res = {'h1': 99, 'pills': 99, 'chips': 99}
                for im in self.frames(s, d):
                    for bw in (320, 390, 430):
                        b, bh = self.box(im, bw, 540), 540
                        h1t = bh - 76 - 3 * 38                       # h1: 3 lines of 38 px, 76 px above the bottom
                        al = lambda y: shade(y, h1t - 96, h1t, bh)
                        res['h1'] = min(res['h1'], self.worst(b, range(h1t, bh - 76, 3), 16, bw - 16, al))
                        res['pills'] = min(res['pills'], self.worst(b, range(bh - 56, bh - 16, 3), 16, bw - 16, al, .12))
                    for zoom, dy in ((1, 0), (1.12, -35), (1.12, 35)):
                        b, bh = self.box(im, 536, 580, zoom, dy), 580
                        res['chips'] = min(res['chips'], self.worst(b, range(bh - 64, bh - 20, 3), 20, 400,
                                                                     lambda y: shade(y, bh - 200, bh - 104, bh), .12))
                for k, v in res.items():
                    self.assertGreaterEqual(v, 4.5, '%s: %s %.2f' % (s['id'], k, v))


if __name__ == '__main__':
    unittest.main()
