import { createMap, cityNames } from './map.js';
const Q = new URLSearchParams(location.search), a = Q.get('a'), b = Q.get('b'), left = new Set(['נתניה', 'תל אביב', 'אשדוד', 'אשקלון']), $ = s => document.querySelector(s);
const labels = cityNames.map(n => { const e = document.createElement('div'), s = document.createElement('span'); e.className = 'city' + (n === a || n === b ? ' on' : '') + (n === b ? ' done' : ''); e.dataset.city = n; e.dataset.side = left.has(n) ? 'l' : 'r'; s.textContent = n; e.append(s); $('#cities').append(e); return e; });
document.fonts.load('700 30px "Miriam Libre"').then(async () => { const m = await createMap({ canvas: $('#map'), hero: $('#hero'), slot: $('#slot'), labels }); m.show(a, b, { animate: false }); m.fit(); document.title = 'ok'; });
