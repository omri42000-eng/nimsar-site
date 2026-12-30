import PRICES from './prices.json';
const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
const B = BUSINESS, digits = s => (s || '').replace(/\D/g, ''), intl = s => digits(s).replace(/^0/, '972');
const pretty = s => { const d = digits(s); return /^05\d{8}$/.test(d) ? `${d.slice(0, 3)}-${d.slice(3, 6)}-${d.slice(6)}` : s; };
const waNum = intl(B.whatsapp || B.phone), waUrl = t => `https://wa.me/${waNum}?text=${encodeURIComponent(t)}`;
const mailUrl = (s, t) => `mailto:${B.email}?subject=${encodeURIComponent(s)}&body=${encodeURIComponent(t)}`;

/* contact details */
$$('a[data-wa]').forEach(a => { a.href = waUrl('היי נמסר, אני רוצה להזמין משלוח.\nמאיפה: \nלאן: \nמה שולחים: '); a.target = '_blank'; a.rel = 'noopener'; });
$$('a[data-mail]').forEach(a => a.href = mailUrl('הזמנת משלוח', 'מאיפה: \nלאן: \nמה שולחים: \nטלפון: '));
const put = (sel, txt) => $$(sel).forEach(e => { e.textContent = txt; e.hidden = !txt; });
if (B.whatsapp) put('[data-wa-num]', pretty(B.whatsapp)); $$('[data-wa-num]').forEach(e => { e.dir = 'ltr'; e.style.textAlign = 'right'; });
if (B.phone) { put('[data-tel]', pretty(B.phone)); put('[data-tel-num]', pretty(B.phone)); $$('[data-tel-link]').forEach(a => a.href = 'tel:' + digits(B.phone)); $('[data-tel-row]').hidden = false; }
if (B.email) put('[data-mail-addr]', B.email);
if (B.hours) put('[data-hours]', B.hours);
if (B.businessId) put('[data-id]', 'מספר עסק ' + B.businessId);
if (B.reviews.length) {
  $('#reviews').hidden = false;
  B.reviews.forEach(r => { const f = document.createElement('figure'), q = document.createElement('blockquote'), c = document.createElement('figcaption'); q.textContent = r.text; c.textContent = [r.name, r.role].filter(Boolean).join(', '); f.append(q, c); $('#revList').append(f); });
}

/* open right now? always by Israel time */
if (B.open) {
  const p = Object.fromEntries(new Intl.DateTimeFormat('en-GB', { timeZone: 'Asia/Jerusalem', weekday: 'short', hour: '2-digit', minute: '2-digit', hour12: false }).formatToParts(new Date()).map(x => [x.type, x.value]));
  const day = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'].indexOf(p.weekday), h = +p.hour % 24 + p.minute / 60, { days, from, to } = B.open, on = days.includes(day), e = $('#now'), names = ['ראשון', 'שני', 'שלישי', 'רביעי', 'חמישי', 'שישי', 'שבת'];
  let t; if (on && h >= from && h < to) { t = `פתוח עכשיו, מקבלים הזמנות עד ${to}:00`; e.classList.add('open'); }
  else { let n = on && h < from ? 0 : 1; while (!days.includes((day + n) % 7)) n++; t = `סגור עכשיו. כתבו כבר, ונענה ${n === 0 ? 'היום' : n === 1 ? 'מחר' : 'ביום ' + names[(day + n) % 7]} ב־${from}:00`; }
  e.textContent = t; e.hidden = false;
}

/* route picker */
const TOWNS = { 'האזור שלנו': ['אשדוד', 'יבנה', 'גדרה', 'גן יבנה', 'יישובי גדרות'], 'מרכז ושרון': ['תל אביב', 'ראשון לציון', 'רחובות', 'הרצליה', 'נתניה', 'מודיעין'], 'דרום': ['אשקלון', 'קריית גת', 'באר שבע'] };
const NEAR = { 'גן יבנה': 'אשדוד', 'יישובי גדרות': 'גדרה', 'רחובות': 'יבנה' }, node = n => NEAR[n] || n;
const from = $('#pFrom'), to = $('#pTo'), h1 = $('h1'), hero = $('#hero');
for (const s of [from, to]) { for (const g in TOWNS) { const o = document.createElement('optgroup'); o.label = g; TOWNS[g].forEach(n => o.append(new Option(n, n))); s.add(o); } s.add(new Option('מקום אחר', '')); }
from.value = 'אשדוד'; to.value = 'תל אביב';
/* price range for a route: [motorbike from, to, car from, to] */
const rangeOf = (a, b) => PRICES[[a, b].sort().join('|')];
const say = r => `${r[0]} עד ${r[1]} ₪ באופנוע` + (r[2] ? `, ${r[2]} עד ${r[3]} ₪ ברכב` : '');
function price() {
  const r = from.value && to.value && rangeOf(from.value, to.value), e = $('#price'); e.hidden = !r; $('#pickGo').textContent = r ? 'להזמין את המשלוח הזה' : 'לקבל מחיר למשלוח הזה'; if (!r) return;
  const b = document.createElement('b'), s = document.createElement('span'); b.textContent = `בערך ${r[0]} עד ${r[1]} ₪ באופנוע`; s.textContent = (r[2] ? `ברכב ${r[2]} עד ${r[3]} ₪. ` : '') + 'המחיר הסופי נסגר בהודעה.'; e.replaceChildren(b, s);
}
let map = null, labels = [];
const mark = (a, b, done) => labels.forEach(e => { const n = e.dataset.city, x = n === node(a) ? a : n === node(b) ? b : ''; e.firstChild.textContent = x || n; e.classList.toggle('on', !!x); e.classList.toggle('done', done && n === node(b)); });
function route(animate = true) {
  const a = from.value, b = to.value, same = a && a === b, err = $('#pickErr'); err.hidden = !same; err.textContent = same ? 'אותו מקום? גם משלוח בתוך העיר אפשר. ממשיכים להזמנה.' : '';
  price(); if (!map) return; if (!a || !b || node(a) === node(b)) { mark(a, b, true); h1.classList.remove('going'); map.draw(); return; }
  mark(a, b, false); h1.classList.add('going'); map.show(node(a), node(b), { animate, done: () => { mark(a, b, true); h1.classList.remove('going'); map.draw(); } });
}
from.onchange = to.onchange = () => route(); price();
const boot = async () => {
  try {
    const { createMap, cityNames } = await import('./map.js');
    const left = new Set(['נתניה', 'תל אביב', 'אשדוד', 'אשקלון']);
    labels = cityNames.map(n => { const e = document.createElement('div'), s = document.createElement('span'); e.className = 'city'; e.dataset.city = n; e.dataset.side = left.has(n) ? 'l' : 'r'; s.textContent = n; e.append(s); $('#cities').append(e); return e; });
    map = await createMap({ canvas: $('#map'), hero, slot: $('#slot'), labels }); hero.classList.add('live'); window.__map = map; window.__route = route; route();
  } catch (e) { console.warn('map off', e); $('#cities').hidden = true; hero.classList.add('flat'); }
};
document.fonts.ready.then(() => setTimeout(boot, 60));

/* order form */
const form = $('#form'), out = $('#routeOut'), town = s => s.split(',')[0].trim();
const sync = () => { const a = town(form.from.value), b = town(form.to.value); out.textContent = a && b ? `מ${a} ל${b}` : ''; };
const go = (a, b) => {
  if (a) form.from.value = a + ', '; if (b) form.to.value = b + ', '; sync(); clear(form.from); clear(form.to);
  $('#order').scrollIntoView(); setTimeout(() => { const f = form.from; f.focus({ preventScroll: true }); f.setSelectionRange(f.value.length, f.value.length); }, 500);
};
$('#pick').onsubmit = e => { e.preventDefault(); const f = v => v === 'יישובי גדרות' ? '' : v; go(f(from.value), f(to.value)); };
$$('[data-from]').forEach(b => b.onclick = () => go(b.dataset.from, ''));
const msgs = { from: 'כתבו מאיפה לאסוף', to: 'כתבו לאן למסור', name: 'כתבו שם, כדי שנדע עם מי לדבר', tel: 'כתבו מספר טלפון מלא, למשל 050-1234567' };
function clear(i) { const c = i.closest('.cell'); c.classList.remove('bad'); c.querySelector('.err')?.remove(); i.removeAttribute('aria-invalid'); i.removeAttribute('aria-describedby'); }
function bad(i) { clear(i); const c = i.closest('.cell'), p = document.createElement('p'); p.className = 'err'; p.id = 'err-' + i.name; p.textContent = msgs[i.name]; c.classList.add('bad'); c.append(p); i.setAttribute('aria-invalid', 'true'); i.setAttribute('aria-describedby', p.id); }
form.addEventListener('input', e => { if (e.target.closest('.bad')) clear(e.target); sync(); if (e.target.name === 'what') { e.target.style.height = 'auto'; e.target.style.height = e.target.scrollHeight + 'px'; } });
form.onsubmit = e => {
  e.preventDefault(); const f = form, wrong = [f.from, f.to, f.elements.name, f.tel].filter(i => i === f.tel ? !/^0\d{8,9}$/.test(digits(i.value).replace(/^972/, '0')) : !i.value.trim());
  wrong.forEach(bad); if (wrong.length) { wrong[0].focus(); return; }
  const t = v => v.trim().replace(/,\s*$/, ''), what = t(f.what.value);
  const body = ['היי נמסר, אני רוצה להזמין משלוח:', '', 'מאיפה: ' + t(f.from.value), 'לאן: ' + t(f.to.value), ...(what ? ['מה שולחים: ' + what] : []), 'איך: ' + f.how.value, 'מתי: ' + f.when.value, '', 'שם: ' + t(f.elements.name.value), 'טלפון: ' + f.tel.value.trim()].join('\n');
  const est = rangeOf(town(f.from.value), town(f.to.value)); const full = est ? body + `\n\nמחיר משוער שראיתי באתר: ${say(est)}` : body;
  const mail = e.submitter?.value === 'mail', s = $('#sent'), a = document.createElement('a');
  a.href = mail ? mailUrl(`הזמנת משלוח: ${town(f.from.value)} אל ${town(f.to.value)}`, full) : waUrl(full); a.target = '_blank'; a.rel = 'noopener'; a.textContent = mail ? 'לפתוח את המייל' : 'לפתוח את וואטסאפ';
  s.hidden = false; s.textContent = mail ? `ההזמנה מוכנה. במייל שנפתח נשאר ללחוץ על שליחה. לא נפתח? כתבו אל ${B.email} או` : 'ההזמנה מוכנה. בוואטסאפ שנפתח נשאר ללחוץ על שליחה. לא נפתח?';
  s.append(' ', a); a.click();
};

/* phone: quick bar, only while neither the hero nor the form is on screen */
const seen = new Set(), bar = $('#bar'), io = new IntersectionObserver(l => { l.forEach(x => x.isIntersecting ? seen.add(x.target) : seen.delete(x.target)); bar.classList.toggle('up', !seen.size); }, { threshold: .08 });
[hero, $('#order'), $('.end')].forEach(e => io.observe(e));
