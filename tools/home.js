/* Код главной (tap.delcappuccino.kz/): окно выбора филиала, меню-оверлей (вкладки, разделы, поиск, языки), карточка блюда,
   «Курица гриль», хиты меню (openDish), глубокие ссылки /#menu…. Видео hero и акции — в общем файле assets/site.<хэш>.js.
   Данные — BRANCHES, MENU_*, TOGO_*, MK, LEGEND, MENU_UI, MENU_TR — остаются в index.html, во встроенном <script> прямо перед
   тегом этого файла: их правят там (точки, меню из Excel), их же читают tools/seo_jsonld.py и menu/*.py.
   Исходник общего файла assets/home.<хэш>.js (вынесен 11.11.2026: запас веса главной без подъёма пределов
   tests/test_redesign.py → test_weight). Собирает tools/seo_jsonld.py: копия байт в байт с заголовком, имя — по хэшу
   содержимого; в index.html — <script src="/assets/home.<хэш>.js" defer>. sw.js держит файл в кэше навсегда и кладёт его в
   оболочку при установке (tools/sw_version.py вписывает имя в PRECACHE) — меню офлайн работает, как раньше.
   Собранный файл руками не править: правка здесь → python3 tools/seo_jsonld.py → python3 tools/sw_version.py.
   defer: файл выполняется после разбора страницы, до DOMContentLoaded — вся разметка уже есть. До этого кнопки с onclick
   (goHome, openModal, openMenu, openGrill, openDish) — заглушки из index.html (перед <header>): вызов ждёт в window.dcQ, в конце
   файла повторяется последний — и поверх меню, открытого по #menu в адресе (клик важнее метки); не повторяется только
   уже исполненное: openMenu при открытом меню, openModal при открытом окне. */
const RM=matchMedia('(prefers-reduced-motion: reduce)');
function goHome(){try{closeMenu()}catch(e){}try{closeModal()}catch(e){}window.scrollTo({top:0,behavior:RM.matches?'auto':'smooth'})}

function waLink(phone,text){return `https://wa.me/${phone.replace(/\D/g,'')}?text=${encodeURIComponent(text)}`}
function branchWa(b){return waLink(b.phone,(b.wa||'Здравствуйте! Хочу забронировать столик в Del Cappuccino, ')+b.addr)}

/* уход: .closing до animationend или таймера; stay() — отмена */
function gone(el,done){if(!el)return;if(RM.matches){el.classList.remove('closing');done&&done();return}el._done=done;if(el._c)return;
  el._c=1;el.classList.add('closing');const fin=()=>{if(!el._c)return;el._c=0;clearTimeout(el._t);el.removeEventListener('animationend',el._ae);el.classList.remove('closing');const d=el._done;el._done=null;d&&d()};
  el._ae=e=>{if(/^(out|sink|down)$/.test(e.animationName))fin()};el.addEventListener('animationend',el._ae);el._t=setTimeout(fin,260)}
function enter(el){el.classList.add('pre','anim');const go=()=>{el.classList.remove('pre');el.classList.add('in');setTimeout(()=>el.classList.remove('anim'),320)};
  RM.matches?go():requestAnimationFrame(()=>requestAnimationFrame(go))}
/* page under the menu or the branch sheet: the grill video waits; the hero slideshow holds (dcHold, tools/hero.js; owner 17.12) */
function bg(off){const o=id=>document.getElementById(id).classList.contains('open');if(!off&&(o('menu-modal')||o('modal')))return;document.body.classList.toggle('ovl',off);window.dcHold&&dcHold(off);document.querySelectorAll('.grill-video').forEach(v=>{if(off){if(!v.paused){v._w=1;v.pause()}}else if(v._w){v._w=0;v.play().catch(()=>{})}})}
function stay(el){if(!el||!el._c)return;el._c=0;clearTimeout(el._t);el.removeEventListener('animationend',el._ae);el.classList.remove('closing');el._done=null}
function openModal(intent){
  intent=intent||'route';
  const m=document.getElementById('modal');
  if(!m.classList.contains('open')) modalOpener=document.activeElement;
  stay(m); m.classList.add('open'); enter(m); bg(1); m.querySelector('.x').focus();
  const list = document.getElementById('branch-list');
  const status = document.getElementById('modal-status');
  const hint = {book:'Забронируйте столик в WhatsApp или по телефону', wa:'Напишите нам в WhatsApp', route:'Откройте маршрут в 2GIS'}[intent]||'';
  list.innerHTML='';
  const N=window.dcNear;   /* dist и геолокация — в общем файле assets/near.*.js (tools/near.js), с карточками #locations */
  if(N&&navigator.geolocation){
    status.textContent='Определяем ваше местоположение…';
    N.locate(here=>{
      if(!here){ status.textContent='Не удалось определить геолокацию — выберите филиал вручную. '+hint; return draw(BRANCHES,false); }
      const ordered = [...BRANCHES].map(b=>({...b,d:N.dist(here,b.geo)})).sort((a,b)=>a.d-b.d);
      status.textContent = 'Ближайший к вам филиал — сверху. '+hint;
      draw(ordered,true);
    },4000);
  } else { status.textContent='Выберите филиал вручную. '+hint; draw(BRANCHES,false); }
  /* строка — точка (owner 16.12: app style, нижний лист): нажатие выбирает её — кольцо, галочка и действия под ней */
  list.onclick=e=>{const p=e.target.closest('.br-pick');if(p)list.querySelectorAll('.branch-row').forEach(r=>{const on=r===p.parentNode;r.classList.toggle('on',on);r.firstElementChild.setAttribute('aria-expanded',on)})};
  function draw(arr,showDist){
    /* выбрана первая (ближайшая); действия — главное по намерению во всю ширину (маршрут или WhatsApp), под ним остальные
       два — WhatsApp или маршрут и «позвонить»; у bakery — ещё «Меню» */
    const ic=id=>`<svg class="ic" aria-hidden="true" focusable="false"><use href="#i-${id}"/></svg>`;
    const route=(b,c)=>`<a class="btn small${c}" href="${b.route}" target="_blank" rel="noopener" onclick="track('modal_route',{branch:'${b.n}'})">${ic('pin')}Маршрут</a>`,
      wa=(b,c)=>`<a class="btn small${c} wa" href="${branchWa(b)}" target="_blank" rel="noopener" onclick="track('modal_wa',{branch:'${b.n}',intent:'${intent}'})">${ic('wa')}WhatsApp</a>`;
    list.innerHTML = arr.map((b,i)=>`
      <div class="branch-row${i?'':' on'}">
        <button class="br-pick" type="button" aria-expanded="${!i}"><span class="bn">${showDist&&!i?'<i>ближайшая</i>':''}<b>${b.n.replace(/^\d+\s*·\s*/,'')}</b><small>${b.addr} · ${b.hours}</small></span>${showDist&&b.d!==undefined?`<span class="dist ym-hide-content">${N.km(b.d)}</span>`:''}<span class="br-dot" aria-hidden="true"></span></button>
        <div class="br-acts">${intent==='route'?route(b,'')+wa(b,' secondary'):wa(b,'')}<a class="btn small secondary" href="tel:${b.phone}" onclick="track('modal_call',{branch:'${b.n}'})">${ic('phone')}Позвонить</a>${intent==='route'?'':route(b,' secondary')}${b.menu?`<button class="btn small secondary" type="button" onclick="track('modal_menu',{branch:'${b.n}'});closeModal();openMenu('${b.menu}')">Меню</button>`:''}</div>
      </div>`).join('');
  }
}
let modalOpener=null;
function closeModal(){const m=document.getElementById('modal');if(!m.classList.contains('open'))return;m.classList.remove('open','in');gone(m,()=>bg(0));if(modalOpener&&modalOpener.focus)modalOpener.focus();modalOpener=null}
/* Tab — по кругу внутри окна */
function trapTab(e,box){if(e.key!=='Tab')return;const f=[...box.querySelectorAll('a[href],button,input,summary,[tabindex="0"]')].filter(x=>x.offsetParent&&x.tabIndex>=0),n=f.length-1,i=f.indexOf(document.activeElement);if(n>=0&&(e.shiftKey?i<=0:i<0||i===n)){e.preventDefault();f[e.shiftKey?n:0].focus()}}
document.getElementById('modal').addEventListener('keydown',e=>trapTab(e,document.querySelector('#modal .sheet')));
document.addEventListener('keydown',e=>{if(e.key==='Escape'){closeMenu();closeModal()}});

const MENU_LANGS = ['kk','ru','en'];
let menuLang = dcLang||'ru';

/* units in volumes/weights without the dictionary: «350 гр», «300 мл / 1 л» */
function trUnits(s){
  if(menuLang==='en') return s.replace(/мл/g,'ml').replace(/(\d) гр/g,'$1 g').replace(/(\d) л(?![а-яё])/g,'$1 L').replace(/\b1 шт/g,'1 pc').replace(/(\d) шт/g,'$1 pcs');
  if(menuLang==='kk') return s.replace(/(\d) гр/g,'$1 г').replace(/(\d) шт/g,'$1 дана');
  return s;
}
function T(s){
  if(menuLang==='ru' || !s) return s;
  const d=MENU_TR[menuLang];
  return d[s]!==undefined ? d[s] : trUnits(String(s));
}

function applyMenuLang(){
  const ui=MENU_UI[menuLang];
  document.querySelectorAll('#menu-modal [data-mm]').forEach(el=>{ el.innerHTML=ui[el.dataset.mm]; });
  document.getElementById('menu-modal').setAttribute('aria-label', ui.dialog);
  document.getElementById('menu-modal').lang = menuLang;
  document.getElementById('mm-x').setAttribute('aria-label', ui.close);
  document.getElementById('mm-sbtn').setAttribute('aria-label', ui.search);
  document.querySelectorAll('.mm-lang .seg-btn').forEach(b=>seg(b, b.dataset.lang===menuLang));
}
function seg(b, on){ b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); }
function switchMenuLang(lang){
  if(!MENU_LANGS.includes(lang)) return;
  menuLang=lang;
  dcSave(lang);
  applyMenuLang(); renderTabs(); renderCats(); renderFeed(); setTopH(); refreshCard();
  track('menu_lang',{lang});
}
let menuMode='cafe';
let menuTab='kitchen';
function curTabs(){return MENU_MODES[menuMode].tabs}
/* tab flavour (owner 16.12): bar — coffee, frozen — base */
const fl=t=>' mm-fl-'+({kitchen:'kitchen',bar:'coffee',dessert:'dessert'}[t]||'base');
let menuCat=0;   /* active section of the current tab (highlight, scroll-spy) */

/* dish cards: menu/cards.json, key — the Russian name as in n:; a name in several sections — «Name @ Section»,
   so try with the section first, then without; null — not loaded yet */
let CARDS=null;
function escA(s){return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/"/g,'&quot;')}
function cardKey(name, sec){
  if(!CARDS) return null;
  if(sec && CARDS[name+' @ '+sec]) return name+' @ '+sec;
  return CARDS[name] ? name : null;
}
function nameHTML(it, sec){
  if(cardKey(it.n, sec)) return `<span class="nm-t has-card" role="button" tabindex="0" aria-haspopup="dialog" aria-label="${escA(T(it.n))} — ${MENU_UI[menuLang].card_aria}" data-n="${escA(it.n)}" data-sec="${escA(sec||'')}">${T(it.n)}</span>`;
  return `<span class="nm-t">${T(it.n)}</span>`;
}

function fmtP(p){return String(p).split('/').map(x=>(+String(x).trim()).toLocaleString('ru-RU')).join(' / ')}

function secHTML(s, tab, i){
  /* no section title when it equals the tab title («Полуфабрикаты»); compare Russian keys so every language hides the same */
  /* owner 16.12: photo items — tiles (a hit — a big card first), the rest — rows */
  const dupT = s.t === MENU_UI.ru['tab_'+tab] && s.badge==null && s.p==null,
    pic=it=>{ const k=cardKey(it.n, s.t); return k&&CARDS[k].img; }, ph=s.items.filter(pic), rows=s.items.filter(it=>!pic(it)),
    hit=ph.find(it=>(it.m||[]).includes('hit'));
  return `<section class="mm-sec${dupT?' mm-sec-notitle':''}" id="mm-sec-${tab}-${i}" data-i="${i}">${dupT?'':`<h4>${T(s.t)}${s.badge?` <span class="mm-badge">${T(s.badge)}</span>`:''}${s.p!=null?`<span class="mm-secp">${fmtP(s.p)}&nbsp;₸</span>`:''}</h4>`}${s.note?`<p class="mm-note">${T(s.note)}</p>`:''}${ph.length?`<div class="mm-grid">${hit?tileHTML(hit, s, 1):''}${ph.filter(it=>it!==hit).map(it=>tileHTML(it, s)).join('')}</div>`:''}${rows.length?`<div class="mm-rows">${rows.map(it=>itemHTML(it, s.t)).join('')}</div>`:''}</section>`;
}
/* photo tile; big — the section hit */
function tileHTML(it, s, big){
  const c=CARDS[cardKey(it.n, s.t)], ui=MENU_UI[menuLang], m=it.m||[], v=it.vol||sizes(it, s)&&s.note,
    st=m.filter(k=>k=='hit'||k=='new').map(k=>`<span class="sticker">${ui[k]}</span>`).join('');
  return `<div class="${big?'mm-hit':'mm-pc'}" data-n="${escA(it.n)}" data-sec="${escA(s.t)}"><div class="ph"><img src="${escA(c.img480||c.img)}"${c.img480?` srcset="${escA(cardSrcset(c))}" sizes="(max-width:680px) ${big?100:50}vw, ${big?540:260}px"`:''} alt="" loading="lazy" decoding="async">${st?`<span class="mm-st">${st}</span>`:''}</div>` +
    `<div class="mm-tx"><span class="nm ${big?'t-big':'t-name'}">${m.filter(k=>k!='hit'&&k!='new').map(k=>MK[k]).join('')} ${nameHTML(it, s.t)}${onlyBtn(it)}</span>${v?`<span class="vol">${T(v).split('/').map(x=>x.trim()).join(' · ')}</span>`:''}${it.p!=null?`<b class="pr t-price">${prHTML(it, 1)}</b>`:''}</div></div>`;
}
/* price with ₸ (sale: old struck); from — «от» the first tier */
function prHTML(it, from){
  const t=String(it.p).split('/'), p=fmtP(from?t[0]:it.p)+'&nbsp;₸';
  return it.old?`<span class="old">${fmtP(it.old)}</span> <span class="sale">${fmtP(it.p)}</span>&nbsp;₸`:from&&t[1]?MENU_UI[menuLang].from.replace('%', p):p;
}
/* price tiers: labels from the volume or the section note («чашка 330 мл / чайник 1 л»); k — ru «number+unit» to match card w */
function sizes(it, s){
  const ps=String(it.p).split('/'), src=it.vol||s.note,
    lab=v=>{ const a=String(v||'').split('/').map(x=>x.trim()), u=a[a.length-1].replace(/^[\d.,]+/,''); return a.length==ps.length&&a.map(x=>/^[\d.,]+$/.test(x)?x+u:x); };
  if(!ps[1]) return null;
  const ru=lab(src), tr=lab(T(src));
  return ps.map((p,i)=>({p, l:tr?tr[i]:fmtP(p)+'&nbsp;₸', k:ru&&qty(ru[i])}));
}
const qty=x=>(String(x).match(/\d+(?:[.,]\d+)?\s*(?:мл|л|г)/)||[''])[0].replace(/\s/g,'');
/* item row «name … price» (owner 1.11; 16.12 — only items without a photo): marks, name (has a card — a tap on the row
   opens it), «!», small volume; price on the right */
function itemHTML(it, sec, secLabel){
  const key=cardKey(it.n, sec);
  return `<div class="mm-it${key?' has-card':''}"${key?` data-n="${escA(it.n)}" data-sec="${escA(sec||'')}"`:''}><span class="nm">${(it.m||[]).map(k=>MK[k]).join('')} ${nameHTML(it, sec)}${onlyBtn(it)}${it.vol?` <span class="vol">${T(it.vol)}</span>`:''}${it.note?`<span class="itnote">${T(it.note)}</span>`:''}${secLabel?`<span class="mm-it-sec">${secLabel}</span>`:''}</span><span class="sp"></span>${it.p!=null?`<span class="pr">${prHTML(it)}</span>`:''}</div>`;
}

/* the whole menu of the mode as one feed: notice → legend → parts by tab (columns inside) */
function legendLine(){
  const L=MENU_MODES[menuMode].legend, seen=new Set(), out=[];
  Object.keys(curTabs()).forEach(t=>(L[t]||[]).forEach(l=>{ if(!seen.has(l)){ seen.add(l); out.push(l); } }));
  return out.length ? `<div class="mm-legend-row">${out.map(l=>`<span>${T(l)}</span>`).join('')}</div>` : '';
}
function renderFeed(){
  hidePop();
  const ui=MENU_UI[menuLang], tabs=curTabs(), m=document.getElementById('menu-modal');
  if(menuQ!==null){ document.getElementById('mm-cols').innerHTML = searchHTML(); return; }
  document.getElementById('mm-cols').innerHTML =
    `<div class="mm-intro">${noticeHTML()}</div>` + legendLine() +
    Object.keys(tabs).map(t=>`<section class="mm-part${fl(t)}" id="mm-part-${t}" data-tab="${t}"><h3 class="mm-part-h">${ui['tab_'+t]}</h3><div class="mm-cols">${tabs[t].map((s,i)=>secHTML(s,t,i)).join('')}</div></section>`).join('');
  if(window.revealMenu) revealMenu();   /* sections fade in on menu scroll (motion script) */
  /* tiles change heights: keep the current section */
  if(m.scrollTop>0) scrollToMenuEl(document.getElementById(`mm-sec-${menuTab}-${menuCat}`), false);
}

function renderCats(){
  const cats=document.getElementById('mm-cats');
  cats.className='mm-cats'+fl(menuTab);
  cats.innerHTML = curTabs()[menuTab].map((s,i)=>
    `<button class="mm-cat${menuCat===i?' on':''}" type="button" onclick="goMenuCat(${i})">${T(s.t)}</button>`).join('');
  centerCat(false);
}
function centerCat(smooth){
  const cats=document.getElementById('mm-cats'), on=cats.querySelector('.mm-cat.on');
  if(on) cats.scrollTo({left:Math.max(0, on.offsetLeft-(cats.clientWidth-on.offsetWidth)/2), behavior:smooth&&!RM.matches?'smooth':'auto'});
}

function renderTabs(){
  const ui=MENU_UI[menuLang], tabs=document.getElementById('mm-tabs');
  if(menuQ!==null){
    tabs.innerHTML = `<div class="mm-search"><svg class="ic" aria-hidden="true" focusable="false"><use href="#i-search"/></svg>` +
      `<input id="mm-q" type="search" enterkeyhint="search" autocomplete="off" placeholder="${ui.search}" aria-label="${ui.search}" value="${escA(menuQ)}" oninput="menuSearch(this.value)">` +
      `<button type="button" class="mm-search-x" aria-label="${ui.close}" onclick="closeSearch()">×</button></div>`;
    return;
  }
  tabs.innerHTML = Object.keys(curTabs()).map(t=>
    `<button class="mm-tab${fl(t)}${t===menuTab?' on':''}" type="button" onclick="switchMenuTab('${t}')">${ui['tab_'+t]}</button>`).join('');
}

/* ── Menu search (owner 1.11; 16.12 — the lens is in the head): a field instead of the tabs. Searches every tab of the current
   mode by the name in the current language and in Russian, case- and ё/е-insensitive. Results — the same rows with the
   section label; Esc or × — back to the tabs. Analytics gets only the query length. ── */
let menuQ=null, searchTimer=0;
const normQ=s=>String(s).toLowerCase().replace(/ё/g,'е').replace(/\s+/g,' ').trim();
function openSearch(){
  if(menuQ===null){ menuQ=''; hidePop(); renderTabs(); document.getElementById('mm-cats').hidden=true; renderFeed(); }
  const q=document.getElementById('mm-q'); if(q&&q.focus) q.focus();
}
function closeSearch(){
  if(menuQ===null) return false;
  menuQ=null; clearTimeout(searchTimer);
  const f=document.querySelector('#mm-tabs .mm-search'), q=document.getElementById('mm-q'); if(q&&q.blur) q.blur();
  const back=()=>{ if(menuQ!==null) return;
    document.getElementById('mm-cats').hidden=false;
    const c=document.getElementById('mm-cols'); c.classList.remove('in'); renderTabs(); renderFeed(); renderCats(); lockSpy(); document.getElementById('menu-modal').scrollTop=0; enter(c); };
  f ? gone(f, back) : back();
  return true;
}
function searchHits(q){
  const n=normQ(q), out=[];
  if(!n) return out;
  const tabs=curTabs();
  Object.keys(tabs).forEach(t=>tabs[t].forEach(s=>s.items.forEach(it=>{
    if(normQ(it.n).includes(n) || normQ(T(it.n)).includes(n)) out.push({it, s});
  })));
  return out;
}
function searchHTML(){
  const ui=MENU_UI[menuLang];
  if(!normQ(menuQ)) return '';
  const hits=searchHits(menuQ);
  if(!hits.length) return `<p class="mm-search-none">${ui.search_none}</p>`;
  return `<section class="mm-sec mm-results">${hits.map(h=>itemHTML(h.it, h.s.t, T(h.s.t))).join('')}</section>`;
}
function menuSearch(q){
  menuQ=q;
  renderFeed();
  document.getElementById('menu-modal').scrollTop=0;
  clearTimeout(searchTimer);
  if(normQ(q)) searchTimer=setTimeout(()=>track('menu_search',{len:normQ(q).length, found:searchHits(q).length}), 800);
}

/* highlight tab and section; a new tab puts its sections into the strip */
function setActive(tab, cat){
  if(tab!==menuTab){ menuTab=tab; menuCat=cat; renderTabs(); renderCats(); return; }
  if(cat===menuCat) return;
  menuCat=cat;
  document.querySelectorAll('#mm-cats .mm-cat').forEach((b,i)=>b.classList.toggle('on', i===cat));
  centerCat(true);
}

/* scroll to a place below the sticky head (on phones its top slides away while scrolling down) */
let spyLock=false, spyTimer=0;
function lockSpy(){ spyLock=true; clearTimeout(spyTimer); spyTimer=setTimeout(()=>{ spyLock=false; }, 900); }
function scrollToMenuEl(el, smooth){
  if(!el) return;
  const modal=document.getElementById('menu-modal'), head=modal.querySelector('.mm-head');
  const y=el.getBoundingClientRect().top - modal.getBoundingClientRect().top + modal.scrollTop;
  const down = y > modal.scrollTop;
  const off = (mmMobile.matches && down ? head.offsetHeight - modal.querySelector('.mm-top').offsetHeight : head.offsetHeight) + 10;
  lockSpy();
  modal.scrollTo({top:Math.max(0, y-off), behavior:smooth===false||RM.matches?'auto':'smooth'});
}
function menuSpy(){
  if(spyLock) return;
  const modal=document.getElementById('menu-modal'), feed=document.getElementById('mm-cols');
  const probe=modal.querySelector('.mm-head').getBoundingClientRect().bottom + 16;
  const parts=[...feed.querySelectorAll('.mm-part')]; if(!parts.length) return;
  let part=parts[0];
  const atEnd = modal.scrollTop + modal.clientHeight >= modal.scrollHeight - 4;
  if(atEnd) part=parts[parts.length-1];
  else parts.forEach(p=>{ if(p.getBoundingClientRect().top<=probe) part=p; });
  let cat=0, best=-Infinity;
  part.querySelectorAll('.mm-sec').forEach(sec=>{ const t=sec.getBoundingClientRect().top; if(t<=probe && t>=best){ best=t; cat=+sec.dataset.i; } });
  setActive(part.dataset.tab, cat);
}

function menuJump(id){
  const c=document.getElementById('mm-cols');
  c.classList.remove('in');
  gone(c, ()=>{ c.classList.add('pre'); scrollToMenuEl(document.getElementById(id), false); enter(c); });
}
function switchMenuTab(tab){
  setActive(tab, 0);
  menuJump('mm-part-'+tab);
  track('menu_tab',{mode:menuMode, tab});
}
function goMenuCat(i, now){
  setActive(menuTab, i);
  if(now) scrollToMenuEl(document.getElementById(`mm-sec-${menuTab}-${i}`), false);
  else menuJump(`mm-sec-${menuTab}-${i}`);
  track('menu_cat',{mode:menuMode, tab:menuTab, cat:curTabs()[menuTab][i].t});
}

/* a new mode feed — from the start */
function renderMenuStart(){
  menuTab=Object.keys(curTabs())[0]; menuCat=0;
  renderFeed(); renderTabs(); renderCats();
  lockSpy(); document.getElementById('menu-modal').scrollTop=0;
}

function setMenuMode(mode){
  const next = mode==='togo' ? 'togo' : 'cafe';
  menuMode = next;
  document.querySelectorAll('.mm-mode .seg-btn').forEach(b=>seg(b, b.dataset.mode===menuMode));
}
function switchMenuMode(mode){ setMenuMode(mode); renderMenuStart(); track('menu_mode',{mode:menuMode}); }

/* openMenu() — the cafés menu; openMenu('togo') — point 05 Bakery to go */
let menuOpener=null;
function openMenu(mode){
  const m=document.getElementById('menu-modal');
  if(!m.classList.contains('open')) menuOpener=document.activeElement;
  stay(m);
  applyMenuLang();
  setMenuMode(mode);
  m.classList.add('open'); bg(1);
  renderMenuStart(); enter(m);
  loadCards(); scheduleIdlePrefetch();
  document.body.style.overflow='hidden';
  document.querySelector('#menu-modal .mm-head').classList.remove('compact');
  setTopH(); syncLangAria();
  document.getElementById('mm-x').focus({preventScroll:true});
  track('menu_open',{mode:menuMode});
}
/* a menu closed not in РУС — to the home page of its language */
function closeMenu(){
  const m=document.getElementById('menu-modal'), was=m.classList.contains('open');
  if(was&&menuLang!='ru'){ location.replace('/'+menuLang+'/'); return; }
  closeCard(); hidePop(); closeLangMenu();
  if(menuQ!==null){ menuQ=null; clearTimeout(searchTimer); document.getElementById('mm-cats').hidden=false; }
  m.classList.remove('open','in'); if(was) gone(m,()=>bg(0));   /* videos — once the menu has gone */
  document.body.style.overflow='';
  if(MENU_HASH.test(location.hash)||DISH_HASH.test(location.hash))history.replaceState(null,'',location.pathname+location.search);
  if(was&&menuOpener&&menuOpener.focus) menuOpener.focus();
  menuOpener=null;
}
/* Deep links (hasMenu in JSON-LD): /#menu — cafés, /#menu-togo — point 05 Bakery to go */
/* -kk / -en at the end (/#menu-kk, /#menu-togo-en) — the menu in that language, like its own language button (links from /kk/, /en/);
   /#menu-grill(-kk|-en) — cafés at «Блюда на гриле» (the «Курица гриль» tile on /kk/ and /en/) */
const MENU_HASH=/^#menu(-togo|-grill)?(?:-(kk|ru|en))?$/;
/* /#menu-kk/<name>[/<section>] — the dish card in that language (the «хиты меню» tiles on /kk/ and /en/, owner 16.12: app style);
   name and section — as in the menu data, percent-encoded (tools/seo_jsonld.py dish_href) */
const DISH_HASH=/^#menu-(kk|ru|en)\/([^/]+)(?:\/([^/]+))?$/;
function unHash(s){ try{ return decodeURIComponent(s||''); }catch(e){ return s; } }
function menuFromHash(){
  const d=DISH_HASH.exec(location.hash);
  if(d){ dcSave(menuLang=d[1]); openDish(unHash(d[2]),unHash(d[3])); return; }
  const m=MENU_HASH.exec(location.hash);
  if(!m)return;
  if(m[2]) dcSave(menuLang=m[2]);
  if(m[1]==='-grill'){ showGrill(); return; }
  openMenu(m[1]?'togo':undefined);
}

/* one line above the menu: allergy always, service fee only in modes with fee:true. No «Меню Жандосова / Меню кофеен»
   buttons and no addresses (owner 31.10): the mode is switched in the head, addresses are on the home page */
function noticeHTML(){
  const ui=MENU_UI[menuLang];
  return `<p class="mm-notice">${ui.allergy.replace(/\s*<br>\s*/g,' ')}${MENU_MODES[menuMode].fee?` · ${ui.fee}`:''}</p>`;
}

/* ── «not in every café»: «!» at an item with only:['03','01'] (point numbers from BRANCHES) ── */
const mmMobile = window.matchMedia('(max-width:680px)');
const mmHover = window.matchMedia('(hover:hover)');
function branchLabel(id){
  const b = BRANCHES.find(b=>b.n.startsWith(id+' '));
  if(!b) return id;
  return `${T(b.n.slice(b.n.indexOf(' · ')+3))} (${T(b.addr)})`;
}
function onlyBtn(it){
  return it.only ? `<button type="button" class="mm-only" data-only="${it.only.join(',')}" aria-label="${MENU_UI[menuLang].only_aria}" aria-expanded="false" aria-controls="mm-pop">!</button>` : '';
}
let popBtn=null, popPinned=false;
function showPop(btn, pin){
  const pop=document.getElementById('mm-pop');
  if(popBtn && popBtn!==btn){ popBtn.setAttribute('aria-expanded','false'); popBtn.removeAttribute('aria-describedby'); }
  popBtn=btn; popPinned=pin;
  pop.innerHTML = `<b>${MENU_UI[menuLang].only}</b>` + btn.dataset.only.split(',').map(id=>`<div>${branchLabel(id)}</div>`).join('');
  stay(pop); pop.hidden=false;
  btn.setAttribute('aria-expanded','true'); btn.setAttribute('aria-describedby','mm-pop');
  const r=btn.getBoundingClientRect(), w=pop.offsetWidth, h=pop.offsetHeight;
  const vw=document.documentElement.clientWidth, vh=window.innerHeight;
  let top=r.bottom+8; if(top+h>vh-8) top=Math.max(8, r.top-h-8);
  pop.style.left = Math.max(8, Math.min(r.left+r.width/2-w/2, vw-w-8))+'px';
  pop.style.top = top+'px';
}
function hidePop(){
  const pop=document.getElementById('mm-pop');
  if(!pop || pop.hidden) return false;
  pop.hidden=true; gone(pop);
  if(popBtn){ popBtn.setAttribute('aria-expanded','false'); popBtn.removeAttribute('aria-describedby'); }
  popBtn=null; popPinned=false;
  return true;
}

/* ── Dish card: photo / description / composition / KBJU from menu/cards.json. Loaded once, on the first menu open
   (else we cannot know which names are clickable), cached in CARDS; no entry — a plain name, never an empty card. ── */
const CARDS_URL='menu/cards.json';
let cardsReq=null, cardName=null, cardOpener=null, cardSize=0;
function loadCards(){
  if(cardsReq) return cardsReq;
  cardsReq = fetch(CARDS_URL).then(r=>r.ok?r.json():{}).catch(()=>({})).then(j=>{
    CARDS = (j && typeof j==='object' && !Array.isArray(j)) ? j : {};
    const m=document.getElementById('menu-modal');
    if(Object.keys(CARDS).length && m.classList.contains('open')) setTimeout(()=>{ if(m.classList.contains('open')){ renderFeed(); scheduleIdlePrefetch(); } }, 320);
    return CARDS;
  });
  return cardsReq;
}
function cardLang(o){ return o ? (o[menuLang] || o.ru || '') : ''; }
/* ── card photo prefetch: on idle — the visible ones and the next ~10, on a touch of a name — at once ── */
const prefetched = new Set();
/* card photo: 480 and full (w — its real width: Kaspi ones are 768); sizes: phone — full width, desktop — cover on a column
   up to 640 px high, i.e. a square up to 640 px (the full one, not 480) */
const CARD_SIZES='(max-width:680px) 100vw, 640px';
function cardSrcset(c){ return c.img480 ? `${c.img480} 480w, ${c.img} ${c.ar?c.ar[0]:960}w` : ''; }
function prefetchCard(key){
  const c = CARDS && CARDS[key]; if(!c || !c.img || prefetched.has(c.img)) return;
  prefetched.add(c.img);
  const im = new Image(); im.decoding = 'async'; im.sizes = CARD_SIZES; im.srcset = cardSrcset(c); im.src = c.img;   /* the same choice as the card <img> */
}
let idleHandle = 0;
function scheduleIdlePrefetch(){
  if(!CARDS || idleHandle) return;
  const run = () => { idleHandle = 0; prefetchVisible(); };
  idleHandle = window.requestIdleCallback ? requestIdleCallback(run, {timeout: 1500}) : setTimeout(run, 300);
}
function prefetchVisible(){
  const modal = document.getElementById('menu-modal');
  if(!modal.classList.contains('open')) return;
  const els = [...document.querySelectorAll('#mm-cols .nm-t.has-card')];
  const vh = window.innerHeight; let after = 0;
  for(const el of els){
    const r = el.getBoundingClientRect();
    const visible = r.bottom > 0 && r.top < vh;
    if(visible || (r.top >= vh && after < 10)){ prefetchCard(cardKey(el.dataset.n, el.dataset.sec)); if(!visible) after++; }
    if(after >= 10) break;
  }
}
function cardW(w){
  if(menuLang==='en') return w.replace(/(\d)\s*гр?(?![а-яё])/g,'$1 g').replace(/мл/g,'ml');
  if(menuLang==='kk') return w.replace(/(\d)\s*гр(?![а-яё])/g,'$1 г');
  return w;
}
/* the menu item of a card: «Name @ Section» — in that section; the current mode first, then the others */
function findItem(key){
  const [name, sec]=key.split(' @ ');
  const modes=[menuMode].concat(Object.keys(MENU_MODES).filter(m=>m!==menuMode));
  for(const m of modes) for(const arr of Object.values(MENU_MODES[m].tabs)) for(const s of arr){
    if(sec && s.t!==sec) continue;
    const it=s.items.find(x=>x.n===name); if(it) return {it, s};
  }
  return null;
}
/* Dish card (owner 16.12: app style) — layout and rules: the .mm-card CSS comment in index.html */
function markChip(k){
  const s=(MK[k]||'').replace(/<[^>]+>/g,''), l=Object.values(LEGEND).flat().find(x=>x.startsWith(s+' — '));
  return l ? `<span class="mm-chip${k==='new'?' new':''}">${k==='new'?'':s+' '}${escA(T(l).split(' — ')[1])}</span>` : '';
}
function kbjuHTML(c, z){
  const k=c.kbju, ui=MENU_UI[menuLang], w=c.w?escA(cardW(String(c.w))):'';
  if(!k || z&&(!z[cardSize].k||z[cardSize].k!=qty(c.w))) return '';
  return `<div class="mm-card-k">${[[k.kcal,ui.kcal],[k.p,ui.prot],[k.f,ui.fat],[k.c,ui.carb]].map(([v,l],i)=>`<div><b>${v==null?'—':i?escA(cardW(v+'\u00a0г')):v}</b><span>${l}</span></div>`).join('')}</div>` +
    `<p class="mm-card-kn">${[w&&ui.card_per.replace('%',w), c.est&&ui.est].filter(Boolean).join(' · ')}</p>`;
}
function buyP(f, z){
  const p=z?z[cardSize].p:f.it.p!=null?f.it.p:f.s.p;
  return p==null?'':`${!z&&f.it.old?`<s>${fmtP(f.it.old)}</s> `:''}<b>${fmtP(p)}&nbsp;₸</b>`;
}
/* order in the app: owner 16.12: inactive until the iPhone app; to turn on: ORDER_ON=1 */
const ORDER_ON=0, ORDER_APP='https://delcappuccino.kz/';
function cardHTML(key){
  const c=CARDS[key], name=key.split(' @ ')[0], ui=MENU_UI[menuLang], d=cardLang(c.d), ing=cardLang(c.ing),
    f=findItem(key), z=f&&sizes(f.it, f.s), m=f&&f.it.m||[], st=c.img?m.filter(k=>k=='hit'||k=='new'):[], ch=m.filter(k=>!st.includes(k));
  return `<button type="button" class="mm-card-x${c.img?' glass':''}" aria-label="${ui.close}">×</button><div class="mm-card-sc">` +
    (c.img ? `<div class="mm-card-pic"><img class="mm-card-img" src="${escA(c.img)}"${c.img480?` srcset="${escA(cardSrcset(c))}" sizes="${CARD_SIZES}"`:''}${c.ar?` width="${c.ar[0]}" height="${c.ar[1]}"`:''} alt="" fetchpriority="high" decoding="async">` +
      (st.length ? `<span class="mm-st">${st.map(k=>`<span class="sticker">${ui[k]}</span>`).join('')}</span>` : '') + `</div>` : '') +
    `<div class="mm-card-info"><h3 class="mm-card-t" id="mm-card-t">${T(name)}</h3>` +
    (d ? `<p class="mm-card-d">${escA(d)}</p>` : '') +
    (ch.length ? `<div class="mm-card-chips">${ch.map(markChip).join('')}</div>` : '') +
    (z ? `<div class="seg mm-sizes" role="group" aria-label="${ui.size}">${z.map((x,i)=>`<button type="button" class="seg-btn${i==cardSize?' on':''}" aria-pressed="${i==cardSize}" data-size="${i}">${x.l}</button>`).join('')}</div>` : '') +
    `<div id="mm-card-k">${kbjuHTML(c, z)}</div>` +
    (ing ? `<div class="mm-card-sec"><h4>${ui.card_ing}</h4><p>${escA(ing)}</p></div>` : '') +
    `</div></div><div class="mm-card-bar"><span class="mm-card-p" id="mm-card-pr">${f?buyP(f, z):''}</span>${ORDER_ON?`<a class="btn mm-buy" href="${ORDER_APP}" target="_blank" rel="noopener" onclick="track('cta_order',{src:'menu_card'})">${ui.order}</a>`:`<button type="button" class="btn secondary mm-buy" disabled>${ui.order} <small>${ui.soon}</small></button>`}</div>`;
}
function pickSize(i){
  const f=findItem(cardName), z=f&&sizes(f.it, f.s);
  if(!z) return;
  cardSize=i;
  document.querySelectorAll('.mm-sizes .seg-btn').forEach((b,j)=>seg(b, j==i));
  document.getElementById('mm-card-k').innerHTML=kbjuHTML(CARDS[cardName], z);
  document.getElementById('mm-card-pr').innerHTML=buyP(f, z);
}
/* redraw the card (also on a language change): class .pic — the layout with a photo */
function fillCard(key){
  const box=document.getElementById('mm-card-box');
  box.innerHTML=cardHTML(key); box.classList.toggle('pic', !!CARDS[key].img);
}
function openCard(name, opener, sec){
  const key=cardKey(name, sec);
  if(!key) return false;
  hidePop(); closeLangMenu();
  const wrap=document.getElementById('mm-card'), box=document.getElementById('mm-card-box');
  cardName=null; cardOpener=opener||document.activeElement;
  const f=findItem(key), z=f&&sizes(f.it, f.s);
  cardSize=z?Math.max(0, z.findIndex(x=>x.k&&x.k==qty(CARDS[key].w))):0;
  fillCard(key); cardName=key;
  stay(wrap); wrap.hidden=false; enter(wrap);
  document.getElementById('menu-modal').style.overflow='hidden';
  box.scrollTop=0; box.focus();
  track('menu_card',{name:key});
  return true;
}
function closeCard(){
  const wrap=document.getElementById('mm-card');
  if(!wrap || wrap.hidden) return false;
  wrap.hidden=true; wrap.classList.remove('in'); gone(wrap); cardName=null;
  document.getElementById('menu-modal').style.overflow='';
  if(cardOpener && cardOpener.focus) cardOpener.focus();
  cardOpener=null;
  return true;
}
/* language change with an open card — redraw it */
function refreshCard(){
  if(!cardName) return;
  if(CARDS && CARDS[cardName]) fillCard(cardName);
  else closeCard();
}

/* language on phones: only the current button shows, a tap opens the list */
function syncLangAria(){
  document.querySelectorAll('.mm-lang .seg-btn').forEach(b=>{
    if(mmMobile.matches && b.classList.contains('on')) b.setAttribute('aria-expanded', document.querySelector('.mm-lang').classList.contains('open'));
    else b.removeAttribute('aria-expanded');
  });
}
function closeLangMenu(){
  const l=document.querySelector('.mm-lang');
  if(!l.classList.contains('open')) return false;
  l.classList.remove('open'); gone(l); syncLangAria(); return true;
}
function menuLangClick(lang){
  const l=document.querySelector('.mm-lang');
  if(mmMobile.matches && lang===menuLang && !l.classList.contains('open')){ stay(l); l.classList.add('open'); syncLangAria(); return; }
  if(l.classList.contains('open')){ l.classList.remove('open'); gone(l); }
  if(lang!==menuLang) switchMenuLang(lang);
  syncLangAria();
}

/* height of the head top row — on phones it slides away on scroll down, the sections strip stays */
function setTopH(){
  const m=document.getElementById('menu-modal');
  m.style.setProperty('--mm-top-h', m.querySelector('.mm-top').offsetHeight+'px');
}

(function(){
  const modal=document.getElementById('menu-modal'), head=modal.querySelector('.mm-head'), cols=document.getElementById('mm-cols');
  cols.addEventListener('click', e=>{
    const b=e.target.closest('.mm-only');
    if(b){ if(popBtn===b && popPinned) hidePop(); else showPop(b, true); return; }
    const row=e.target.closest('[data-n]');
    if(row) openCard(row.dataset.n, row.querySelector('.nm-t.has-card')||row, row.dataset.sec);
  });
  cols.addEventListener('mouseover', e=>{
    const b=e.target.closest('.mm-only');
    if(b && mmHover.matches && !popPinned) showPop(b, false);
  });
  cols.addEventListener('mouseout', e=>{
    const b=e.target.closest('.mm-only');
    if(b && mmHover.matches && !popPinned && !b.contains(e.relatedTarget)) hidePop();
  });
  /* touch/press on a name — request the card photo before the click */
  const touchPrefetch = e=>{ const nb=e.target.closest('[data-n]'); if(nb) prefetchCard(cardKey(nb.dataset.n, nb.dataset.sec)); };
  cols.addEventListener('pointerdown', touchPrefetch, {passive:true});
  cols.addEventListener('touchstart', touchPrefetch, {passive:true});
  cols.addEventListener('keydown', e=>{
    if(e.key!=='Enter' && e.key!==' ') return;
    const nb=e.target.closest('.nm-t.has-card'); if(!nb) return;
    e.preventDefault(); openCard(nb.dataset.n, nb, nb.dataset.sec);
  });
  /* dish card: ×, backdrop; Tab does not leave the card (or the menu) */
  const card=document.getElementById('mm-card'), cardBox=document.getElementById('mm-card-box');
  card.addEventListener('click', e=>{ if(e.target.closest('.mm-card-x, .mm-card-bg')) closeCard(); const b=e.target.closest('[data-size]'); if(b) pickSize(+b.dataset.size); });
  modal.addEventListener('keydown', e=>trapTab(e, cardName?cardBox:modal));
  modal.addEventListener('click', e=>{
    if(e.target===modal) closeMenu();   /* desktop: a click on the dimmed page */
    if(!e.target.closest('.mm-only, #mm-pop')) hidePop();
    if(!e.target.closest('.mm-lang')) closeLangMenu();
  });
  /* Esc closes the card / popup / language list first, not the whole menu */
  window.addEventListener('keydown', e=>{
    if(e.key!=='Escape' || !modal.classList.contains('open')) return;
    if(closeCard()){ e.stopPropagation(); return; }
    const b=popBtn;
    if(hidePop()){ e.stopPropagation(); if(b) b.focus(); }
    else if(closeLangMenu()){ e.stopPropagation(); modal.querySelector('.mm-lang .on').focus(); }
    else if(closeSearch()){ e.stopPropagation(); }
  }, true);
  let lastY=0, spyRaf=0;
  modal.addEventListener('scroll', ()=>{
    const y=modal.scrollTop;
    hidePop();
    closeLangMenu();
    if(!mmMobile.matches || y<120) head.classList.remove('compact');
    else if(y>lastY+6) head.classList.add('compact');
    else if(y<lastY-6) head.classList.remove('compact');
    lastY=y;
    if(spyLock){ clearTimeout(spyTimer); spyTimer=setTimeout(()=>{ spyLock=false; menuSpy(); }, 150); }
    else if(!spyRaf) spyRaf=requestAnimationFrame(()=>{ spyRaf=0; menuSpy(); });
    scheduleIdlePrefetch();
  }, {passive:true});
  window.addEventListener('resize', ()=>{
    hidePop();
    if(modal.classList.contains('open')){ setTopH(); syncLangAria(); }
    if(!mmMobile.matches) head.classList.remove('compact');
  });
})();

/* Акция «Курица гриль»: открыть меню на разделе «Блюда на гриле» (функции меню — зона menu-i18n, здесь только вызовы) */
function openGrill(){ track('cta_grill'); showGrill(); }
/* Хиты меню на главной (owner 16.12: app style): карточка блюда поверх меню; n — название как в n:, s — раздел (t секции),
   o — плитка (фокус вернётся к ней). Нет карточки — просто меню */
function openDish(n,s,o){ openMenu(); loadCards().then(()=>openCard(n,o,s)); }
/* раздел — по индексу в данных: и в меню ҚАЗ / ENG. Меню уже открыто (по #menu в адресе, а «Курицу гриль» нажали, пока грузился
   этот файл) — лента кофеен с начала и к грилю, без повторного входа и второго menu_open.
   owner 17.12 («нажал на рекламную курицу гриль и попадаю в отдел блюда на гриле, надо чтобы сразу на курицу шло»): one tap —
   the «Курица гриль» card over the menu at «Блюда на гриле» (the tile, the hero pill, /#menu-grill(-kk|-en) — all come here);
   closing the card leaves the grill section; no cards.json — just the section */
function showGrill(){
  var m=document.getElementById('menu-modal');
  if(m.classList.contains('open')){ applyMenuLang(); setMenuMode('cafe'); renderMenuStart(); setTopH(); syncLangAria(); }
  else openMenu();
  var i=MENU_KITCHEN.findIndex(function(s){return s.t==='Блюда на гриле'});
  requestAnimationFrame(function(){ if(i>=0)goMenuCat(i,true);
    loadCards().then(function(){ if(m.classList.contains('open'))openCard('Курица гриль',null,'Блюда на гриле') }) });
}
menuFromHash(); addEventListener('hashchange',menuFromHash);
/* Ранний клик: пока файл грузился, заглушки из index.html складывали вызовы в window.dcQ — повторить последний. Клик —
   последнее намерение человека, он важнее метки #menu в адресе (меню по ней уже открыл menuFromHash выше): не повторяем
   только уже исполненное — openMenu при открытом меню, openModal при открытом окне. goHome закроет меню, openGrill перейдёт
   к грилю (showGrill), окно филиалов — после закрытия меню (иначе оно оказалось бы под меню) */
(function(){
  const q=window.dcQ||[], c=q[q.length-1], open=id=>document.getElementById(id).classList.contains('open');
  window.dcQ=null;
  if(!c||(c[0]==='openMenu'&&open('menu-modal'))||(c[0]==='openModal'&&open('modal'))) return;
  if(c[0]==='openModal'&&open('menu-modal')) closeMenu();
  window[c[0]].apply(window,c[1]);
})();
