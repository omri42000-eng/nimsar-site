import * as THREE from 'three';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import geo from '../geo.json';

const css = n => getComputedStyle(document.documentElement).getPropertyValue(n).trim();
const smooth = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
export const cityNames = geo.cities.map(c => c[0]);
const cityIx = Object.fromEntries(cityNames.map((n, i) => [n, i]));

/* ---------- height field: real coastline, real topography ---------- */
const SMALL = innerWidth < 760;
const MX0 = -64, MX1 = 80, MZ0 = -96, MZ1 = 46, MW = SMALL ? 900 : 2100, MH = Math.round(MW * (MZ1 - MZ0) / (MX1 - MX0));
let mask;
function buildMask() {
  const c = document.createElement('canvas'); c.width = MW; c.height = MH;
  const g = c.getContext('2d', { willReadFrequently: true }), s = MW / (MX1 - MX0);
  g.fillStyle = '#000'; g.fillRect(0, 0, MW, MH); g.fillStyle = '#fff';
  for (const p of geo.land) {
    g.beginPath();
    for (const r of [p.o, ...p.h]) { r.forEach(([x, z], i) => g[i ? 'lineTo' : 'moveTo']((x - MX0) * s, (z - MZ0) * s)); g.closePath(); }
    g.fill('evenodd');
  }
  const d = g.getImageData(0, 0, MW, MH).data; let a = new Float32Array(MW * MH), b = new Float32Array(MW * MH);
  for (let i = 0; i < a.length; i++) a[i] = d[i * 4] / 255;
  const R = SMALL ? 1 : 2;
  for (let k = 0; k < 2; k++) blurPass();
  function blurPass() {
    for (let y = 0; y < MH; y++) for (let x = 0; x < MW; x++) { let t = 0; for (let k = -R; k <= R; k++) t += a[y * MW + Math.min(MW - 1, Math.max(0, x + k))]; b[y * MW + x] = t / (2 * R + 1); }
    for (let y = 0; y < MH; y++) for (let x = 0; x < MW; x++) { let t = 0; for (let k = -R; k <= R; k++) t += b[Math.min(MH - 1, Math.max(0, y + k)) * MW + x]; a[y * MW + x] = t / (2 * R + 1); }
  }
  mask = a;
}
const sampleMask = (x, z) => {
  const u = Math.min(MW - 1.01, Math.max(0, (x - MX0) / (MX1 - MX0) * MW - .5)), v = Math.min(MH - 1.01, Math.max(0, (z - MZ0) / (MZ1 - MZ0) * MH - .5));
  const i = u | 0, j = v | 0, f = u - i, g = v - j, k = j * MW + i;
  return (mask[k] * (1 - f) + mask[k + 1] * f) * (1 - g) + (mask[k + MW] * (1 - f) + mask[k + MW + 1] * f) * g;
};
const H = geo.h, hd = new Float32Array(H.w * H.hh);
for (let i = 0; i < hd.length; i++) hd[i] = parseInt(H.d.substr(i * 2, 2), 16);
const cub = (a, b, c, d, t) => b + .5 * t * (c - a + t * (2 * a - 5 * b + 4 * c - d + t * (3 * (b - c) + d - a)));
const topo = (x, z) => {
  const u = Math.min(H.w - 1, Math.max(0, (x - H.x0) / (H.x1 - H.x0) * (H.w - 1))), v = Math.min(H.hh - 1, Math.max(0, (z - H.z0) / (H.z1 - H.z0) * (H.hh - 1)));
  const i = u | 0, j = v | 0, f = u - i, g = v - j, at = (a, b) => hd[Math.min(H.hh - 1, Math.max(0, b)) * H.w + Math.min(H.w - 1, Math.max(0, a))];
  const row = b => cub(at(i - 1, b), at(i, b), at(i + 1, b), at(i + 2, b), f);
  return cub(row(j - 1), row(j), row(j + 1), row(j + 2), g);
};
// fine ridges on top of the measured terrain, stronger where the land is high
const hash = (i, j) => { const n = Math.sin(i * 127.1 + j * 311.7) * 43758.5453; return n - Math.floor(n); };
const noise = (x, z) => { const i = Math.floor(x), j = Math.floor(z), f = x - i, g = z - j, u = f * f * (3 - 2 * f), v = g * g * (3 - 2 * g); return (hash(i, j) * (1 - u) + hash(i + 1, j) * u) * (1 - v) + (hash(i, j + 1) * (1 - u) + hash(i + 1, j + 1) * u) * v; };
const ridge = (x, z) => { let a = 1, t = 0, f = .62; const wx = x + 1.1 * noise(x * .5, z * .5), wz = z + 1.1 * noise(x * .5 + 9, z * .5 + 4); for (let k = 0; k < 4; k++) { t += a * (1 - Math.abs(noise(wx * f * 1.25 + k * 17, wz * f + k * 5) * 2 - 1)); a *= .5; f *= 2.03; } return t / 1.875; };
const height = (x, z) => { const L = smooth(.18, .95, sampleMask(x, z)); if (L < .001) return -.45; const t = Math.max(0, topo(x, z)); return -.45 + L * (.75 + t * .0155 + (ridge(x, z) - .5) * Math.min(1, t / 70) * .95); };

/* ---------- geometry helpers ---------- */
function chaikin(p, n = 2) { for (; n--;) { const o = [p[0]]; for (let i = 0; i < p.length - 1; i++) { const [a, b] = p[i], [c, d] = p[i + 1]; o.push([a * .75 + c * .25, b * .75 + d * .25], [a * .25 + c * .75, b * .25 + d * .75]); } o.push(p[p.length - 1]); p = o; } return p; }
function simplify(p, tol) { if (p.length < 3) return p; const [a, b] = p[0], [c, d] = p[p.length - 1], L = Math.hypot(c - a, d - b) || 1e-6; let m = 0, k = 0; for (let i = 1; i < p.length - 1; i++) { const e = Math.abs((c - a) * (b - p[i][1]) - (a - p[i][0]) * (d - b)) / L; if (e > m) { m = e; k = i; } } return m > tol ? simplify(p.slice(0, k + 1), tol).slice(0, -1).concat(simplify(p.slice(k), tol)) : [p[0], p[p.length - 1]]; }
function resample(p, step) {
  const out = [p[0]]; let carry = 0;
  for (let i = 1; i < p.length; i++) { const [a, b] = p[i - 1], [c, d] = p[i], L = Math.hypot(c - a, d - b); if (!L) continue; let t = step - carry; while (t < L) { out.push([a + (c - a) * t / L, b + (d - b) * t / L]); t += step; } carry = L - (t - step); }
  out.push(p[p.length - 1]); return out;
}
function ribbon(pts, w, lift) {
  const pos = [], ix = [], cross = [-1, -.62, .62, 1], up = [0, 1, 1, 0], T = .07;
  pts.forEach(([x, z], i) => {
    const a = pts[Math.max(0, i - 1)], b = pts[Math.min(pts.length - 1, i + 1)], dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz) || 1, nx = -dz / l, nz = dx / l;
    cross.forEach((c, k) => { const X = x + nx * c * w, Z = z + nz * c * w; pos.push(X, height(X, Z) * .5 + height(x, z) * .5 + lift + up[k] * T * U, Z); });
    if (i) for (let k = 0; k < 3; k++) { const A = (i - 1) * 4 + k, B = i * 4 + k; ix.push(A, A + 1, B, B, A + 1, B + 1); }
  });
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(ix); g.computeVertexNormals(); return g;
}
function routePoints(a, b) {
  const rev = a > b, ids = geo.paths[rev ? `${b}-${a}` : `${a}-${b}`]; let p = [];
  for (const s of ids) { let q = SEG[Math.abs(s) - 1]; if (s < 0) q = q.slice().reverse(); p = p.concat(p.length ? q.slice(1) : q); }
  if (rev) p.reverse(); return resample(chaikin(p, 3), .09 * U);
}

// everything drawn on the map shrinks with the area it covers
const zs = geo.cities.map(c => c[2]), U = Math.min(1, Math.max(.25, (Math.max(...zs) - Math.min(...zs)) / 46));
const SEG = geo.segs.map(s => simplify(s, .09));

/* ---------- the parcel ---------- */
function parcel() {
  const face = (w, h, kind) => {
    const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d');
    g.fillStyle = '#c0935f'; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 1600; i++) { g.fillStyle = `rgba(${Math.random() > .5 ? '255,230,190' : '80,50,20'},${Math.random() * .07})`; g.fillRect(Math.random() * w, Math.random() * h, 1 + Math.random() * 22, 1); }
    if (kind !== 'side') { g.fillStyle = 'rgba(70,45,20,.55)'; if (kind === 'top') g.fillRect(0, h / 2 - 1, w, 2); g.fillStyle = 'rgba(226,190,134,.92)'; g.fillRect(0, h / 2 - h * .09, w, kind === 'top' ? h * .18 : 0); }
    if (kind === 'top') { g.fillStyle = '#fff'; g.fillRect(w * .56, h * .12, w * .34, h * .62); g.fillStyle = '#14211d'; g.fillRect(w * .59, h * .17, w * .28, h * .12); for (let i = 0; i < 26; i++) g.fillRect(w * .59 + i * w * .0107, h * .5, (i * 7 % 3 + 1) * w * .0026, h * .18); g.fillRect(w * .59, h * .34, w * .2, h * .03); g.fillRect(w * .59, h * .41, w * .24, h * .03); }
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return new THREE.MeshStandardMaterial({ map: t, roughness: .82 });
  };
  const side = face(256, 160, 'side'), m = new THREE.Mesh(new THREE.BoxGeometry(1.5, .85, 1.1), [side, side, face(384, 280, 'top'), side, side, side]);
  m.castShadow = true; m.geometry.translate(0, .43, 0); return m;
}

const rest = () => new Promise(r => setTimeout(r));   // lets the page answer taps between heavy steps
export async function createMap({ canvas, hero, slot, labels }) {
  const small = SMALL;
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.toneMapping = THREE.NeutralToneMapping; renderer.toneMappingExposure = 1;
  const scene = new THREE.Scene(); scene.background = new THREE.Color(css('--sea'));
  const pm = new THREE.PMREMGenerator(renderer); scene.environment = pm.fromScene(new RoomEnvironment(), .04).texture; scene.environmentIntensity = .26;
  await rest(); buildMask(); await rest();

  // terrain: dense in the middle, sparse at the edges
  const nx = small ? 210 : 400, nz = small ? 300 : 560, warp = (t, a, b, c) => { const s = t * 2 - 1; return c + Math.sign(s) * (Math.abs(s) * a + Math.pow(Math.abs(s), 5) * b); };
  const pos = new Float32Array((nx + 1) * (nz + 1) * 3), ix = [];
  for (let j = 0, k = 0; j <= nz; j++) { if (small && j % 30 === 29) await rest(); for (let i = 0; i <= nx; i++) { const x = warp(i / nx, 15, 63, 2), z = warp(j / nz, 25, 68, -1); pos[k++] = x; pos[k++] = height(x, z); pos[k++] = z; } }
  for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) { const a = j * (nx + 1) + i, b = a + nx + 1; ix.push(a, b, a + 1, b, b + 1, a + 1); }
  const tg = new THREE.BufferGeometry(); tg.setAttribute('position', new THREE.BufferAttribute(pos, 3)); tg.setIndex(ix); tg.computeVertexNormals();
  const terrain = new THREE.Mesh(tg, new THREE.MeshPhysicalMaterial({ color: css('--land'), roughness: .7, clearcoat: .22, clearcoatRoughness: .5 }));
  terrain.receiveShadow = terrain.castShadow = true; scene.add(terrain);
  await rest();
  const sea = new THREE.Mesh(new THREE.PlaneGeometry(420, 420), new THREE.MeshPhysicalMaterial({ color: css('--sea'), roughness: .55, envMapIntensity: .5 }));
  sea.rotation.x = -Math.PI / 2; sea.position.y = -.12; sea.receiveShadow = true; scene.add(sea);

  const sun = new THREE.DirectionalLight('#fff3dc', 3.6); sun.position.set(-30, 19, -17); sun.castShadow = true;
  Object.assign(sun.shadow.camera, { left: -30, right: 30, top: 30, bottom: -30, near: 1, far: 90 }); sun.shadow.mapSize.set(small ? 1024 : 2048, small ? 1024 : 2048); sun.shadow.bias = -.0006; sun.shadow.normalBias = .05; sun.shadow.radius = 4;
  scene.add(sun);

  const white = new THREE.MeshStandardMaterial({ color: '#f3f7f2', roughness: .6 }), yellow = new THREE.MeshStandardMaterial({ color: css('--line'), roughness: .5, emissive: css('--line'), emissiveIntensity: .12 });
  for (const s of SEG) { const m = new THREE.Mesh(ribbon(resample(chaikin(s), .12 * U), .085 * U, .01), white); m.receiveShadow = true; scene.add(m); }
  const studG = new THREE.CylinderGeometry(.3, .34, .16, 28), studs = geo.cities.map(([n, x, z]) => { const m = new THREE.Mesh(studG, white); m.position.set(x, height(x, z) + .1 * U, z); m.scale.setScalar(U); m.castShadow = true; scene.add(m); return m; });

  await rest();
  let route = null, pts = [], from = -1, to = -1, prog = 1; const box = parcel(); scene.add(box); box.visible = false; box.scale.setScalar(U * 1.25);
  const cam = new THREE.PerspectiveCamera(24, 1, 1, 400); let base = { d: 80, tx: 0, tz: 0 }, all = null, focus = null, glide = null, look = { x: 0, y: 0 }, goal = { x: 0, y: 0 };
  const PITCH = (small ? 46 : 41) * Math.PI / 180, YAW = (small ? 9 : 20) * Math.PI / 180;
  const v = new THREE.Vector3();
  function place(d = base.d, tx = base.tx, tz = base.tz) {
    const p = PITCH + look.y * .05, y = YAW + look.x * .1;
    cam.position.set(tx - Math.sin(y) * Math.cos(p) * d, Math.sin(p) * d, tz + Math.cos(y) * Math.cos(p) * d); cam.lookAt(tx, 0, tz); cam.updateMatrixWorld();
  }
  let W = 0, Hh = 0, SR = null;
  // camera position that frames a set of points inside the free part of the screen
  function solve(P, px, py, dmin = 0) {
    const vo = cam.view && { ...cam.view }; cam.clearViewOffset(); cam.aspect = SR.w / SR.h; cam.updateProjectionMatrix(); const kx = look.x, ky = look.y; look.x = look.y = 0;
    let hi = 260, tx = 0, tz = -2;
    const bounds = () => { let a = [9, -9, 9, -9]; for (const [x, z] of P) { v.set(x, height(x, z), z).project(cam); a = [Math.min(a[0], v.x), Math.max(a[1], v.x), Math.min(a[2], v.y), Math.max(a[3], v.y)]; } return a; };
    for (let it = 0; it < 6; it++) {
      let lo = 8; hi = 260; for (let k = 0; k < 15; k++) { const m = (lo + hi) / 2; place(m, tx, tz); const b = bounds(); ((b[1] - b[0]) / 2 > px || (b[3] - b[2]) / 2 > py) ? lo = m : hi = m; } hi = Math.max(hi, dmin);
      place(hi, tx, tz); const b = bounds(), cx = (b[0] + b[1]) / 2, cy = (b[2] + b[3]) / 2, s = hi * Math.tan(cam.fov * Math.PI / 360), ux = cx * s * cam.aspect, uz = -cy * s / Math.sin(PITCH);
      tx += ux * Math.cos(YAW) - uz * Math.sin(YAW); tz += ux * Math.sin(YAW) + uz * Math.cos(YAW);
    }
    look.x = kx; look.y = ky; if (vo) { cam.view = vo; cam.updateProjectionMatrix(); } return { d: hi, tx, tz };
  }
  const frame = () => focus ? solve(focus, small ? .56 : .6, small ? .64 : .66, all.d * (small ? .56 : .7)) : all;
  function fit() {
    const hr = hero.getBoundingClientRect(), sr = slot.getBoundingClientRect(); if (!hr.width || !sr.height) return; W = hr.width; Hh = hr.height; SR = { w: sr.width, h: sr.height, x: sr.left - hr.left, y: sr.top - hr.top };
    renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 2)); renderer.setSize(W, Hh, false);
    all = solve(geo.cities.map(c => [c[1], c[2]]), small ? .72 : .84, .86); base = frame(); glide = null;
    cam.aspect = SR.w / SR.h; cam.setViewOffset(SR.w, SR.h, -SR.x, -SR.y, W, Hh); cam.updateProjectionMatrix(); size.clear(); draw();
  }
  // city names: the chosen two always show, the rest only where there is room
  const size = new Map(), order = ['אשדוד', 'תל אביב', 'יבנה', 'באר שבע', 'נתניה', 'אשקלון', 'גדרה', 'ראשון לציון', 'הרצליה', 'קריית גת', 'מודיעין'];
  function layoutLabels() {
    if (!labels.length) return; const put = [], rank = e => e.classList.contains('on') ? -1 : (order.indexOf(e.dataset.city) + 99) % 99;
    [...labels].sort((a, b) => rank(a) - rank(b)).forEach(el => {
      const [, x, z] = geo.cities[cityIx[el.dataset.city]]; v.set(x, height(x, z) + .1, z).project(cam); const X = (v.x + 1) / 2 * W, Y = (1 - v.y) / 2 * Hh, on = el.classList.contains('on'), key = el.dataset.city + el.className + el.firstChild.textContent;
      if (!size.has(key)) size.set(key, el.firstChild.offsetWidth || 80); const w = size.get(key), g = on ? 30 : 14;
      let L = el.dataset.side === 'l'; if (L && X - w - g < 6) L = false; else if (!L && X + w + g > W - 6) L = true; el.classList.toggle('l', L);
      const r = [L ? X - g - w : X + g, Y - (on ? 17 : 10), L ? X - g : X + g + w, Y + (on ? 19 : 10)], out = r[0] < 4 || r[2] > W - 4 || Y < SR.y + 4 || Y > SR.y + SR.h - 6 || X < SR.x - 30 || X > SR.x + SR.w + 30;
      const hit = put.some(q => r[0] < q[2] + 4 && r[2] > q[0] - 4 && r[1] < q[3] + 3 && r[3] > q[1] - 3), vis = on || (!out && !hit); if (vis) put.push(r);
      el.style.visibility = vis ? '' : 'hidden'; el.style.transform = `translate(${X.toFixed(1)}px,${Y.toFixed(1)}px)`;
    });
  }
  function draw() { place(); renderer.render(scene, cam); layoutLabels(); }
  function setProgress(p) {
    prog = p; const n = Math.max(1, Math.round(p * (pts.length - 1))); route.geometry.setDrawRange(0, n * 18);
    const a = pts[n], b = pts[Math.max(0, n - 6)], c = pts[Math.min(pts.length - 1, n + 6)];
    box.position.set(a[0], height(a[0], a[1]) + .22 * U, a[1]); const ang = Math.atan2(-(c[1] - b[1]), c[0] - b[0]); let da = ang - box.rotation.y; da = Math.atan2(Math.sin(da), Math.cos(da)); box.rotation.y += p === 1 || p < .02 ? da : da * .16;
  }
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches; let raf = 0, run = null;
  function tick(t) {
    raf = 0; let busy = false;
    if (glide) { glide.t0 ??= t; const k = Math.min(1, (t - glide.t0) / glide.ms), e = k * k * (3 - 2 * k); for (const q of ['d', 'tx', 'tz']) base[q] = glide.a[q] + (glide.b[q] - glide.a[q]) * e; if (k < 1) busy = true; else glide = null; }
    if (run) { run.t0 ??= t; const k = Math.min(1, (t - run.t0) / run.ms), e = k < .5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2; setProgress(e); if (k < 1) busy = true; else { const cb = run.done; run = null; cb && cb(); } }
    const dx = goal.x - look.x, dy = goal.y - look.y; if (Math.abs(dx) + Math.abs(dy) > .002) { look.x += dx * .07; look.y += dy * .07; busy = true; }
    draw(); if (busy) kick();
  }
  const kick = () => { raf ||= requestAnimationFrame(tick); };
  function show(a, b, { animate = true, done } = {}) {
    a = cityIx[a]; b = cityIx[b]; if (a === undefined || b === undefined || a === b) return false;
    from = a; to = b; if (route) { scene.remove(route); route.geometry.dispose(); }
    pts = routePoints(a, b); focus = pts.filter((_, i) => i % 12 === 0).concat([pts[pts.length - 1]]); route = new THREE.Mesh(ribbon(pts, .21 * U, .13 * U), yellow); route.receiveShadow = true; scene.add(route);
    studs.forEach((s, i) => { s.material = i === a || i === b ? yellow : white; s.scale.setScalar(U * (i === a || i === b ? 1.7 : 1)); }); box.visible = true;
    if (!animate || reduce) { base = frame(); glide = null; setProgress(1); draw(); done && done(); return true; }
    setProgress(0); glide = { a: { ...base }, b: frame(), ms: 1500 }; run = { ms: Math.min(4600, 1700 + pts.length * 8), done }; kick(); return true;
  }
  if (!reduce && matchMedia('(hover:hover)').matches) hero.addEventListener('pointermove', e => { goal.x = e.clientX / innerWidth * 2 - 1; goal.y = e.clientY / innerHeight * 2 - 1; kick(); });
  new ResizeObserver(fit).observe(hero); fit();
  return { show, fit, draw, still: () => { cancelAnimationFrame(raf); raf = 0; run = null; } };
}
