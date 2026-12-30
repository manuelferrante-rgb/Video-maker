// GoodLift: cattura "fotogramma per fotogramma" del replay dell'app (niente scatti, linee sempre presenti).
// Uso: node goodlift_capture.js <video> <Alzata> <tag> <rep(1..)> <pre_s> <post_s> [home]
// 1) carica il video nell'app (Chromium headless, viewport 405x720 @4 = 1620x2880) e aspetta il giudizio completo;
// 2) per ogni inquadratura sposta il video del replay a passi di 1/30 s, aspetta che l'app ridisegni e salva
//    uno screenshot JPEG: verdict (in alto), scrub (cursore avanti/indietro con il dito), path (replay con
//    traiettoria), key (punto chiave), stats (punteggio + velocita'/RPE). Con "home" salva anche home, tocchi e analisi.
// Uscita: <OUT>/<tag>/<shot>/f00000.jpg + <tag>/meta.json (rettangoli degli elementi, tempi, testo del risultato).
const { chromium } = require('playwright');
const fs = require('fs');
const OUT = '/tmp/claude-0/s/184215576642/scratchpad/cap';
const [VIDEO, LIFT, TAG, REP = '1', PRE = '1.2', POST = '1.2', HOME = ''] = process.argv.slice(2);
const DPR = 4, FPS = 30;
const dir = `${OUT}/${TAG}`; fs.mkdirSync(dir, { recursive: true });
const meta = { shots: {} };
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader'] });
  const ctx = await b.newContext({ viewport: { width: 405, height: 720 }, deviceScaleFactor: DPR, isMobile: true, hasTouch: true });
  const p = await ctx.newPage();
  const cdp = await ctx.newCDPSession(p);
  const shot = async (name, k) => {
    fs.mkdirSync(`${dir}/${name}`, { recursive: true });
    await p.screenshot({ path: `${dir}/${name}/f${String(k).padStart(5, '0')}.jpg`, type: 'jpeg', quality: 93, animations: 'allow', caret: 'initial' });
  };
  const rects = async () => p.evaluate(() => {
    const o = {}; for (const id of ['verdict', 'replay-stage', 'pn-chart', 'panel', 'pn-stats', 'pn-score', 'reps', 'tips', 'checks', 'lift-grid', 'btn-upload', 'scan-stage'])
    { const e = document.getElementById(id); if (e) { const r = e.getBoundingClientRect(); o[id] = [r.x, r.y, r.width, r.height]; } }
    return o; });
  const tapPos = async sel => { const bb = await p.locator(sel).first().boundingBox(); return [bb.x + bb.width / 2, bb.y + bb.height / 2]; };
  await p.goto('https://manuelferrante.it/goodlift/?utm_source=claude&utm_medium=test', { waitUntil: 'networkidle' });
  await p.waitForTimeout(1500);
  if (HOME) {
    meta.home = { rects: await rects() };
    await shot('home', 0);
    meta.home.squat = await tapPos(`#lift-grid button:has-text("${LIFT}")`);
  }
  await p.locator(`#lift-grid button:has-text("${LIFT}")`).first().tap();
  await p.waitForTimeout(600);
  if (HOME) { await shot('home_sel', 0); meta.home.upload = await tapPos('#btn-upload'); }
  const [fc] = await Promise.all([p.waitForEvent('filechooser'), p.locator('#btn-upload').tap()]);
  await fc.setFiles(VIDEO);
  const t0 = Date.now(); let k = 0;
  for (;;) {
    await p.waitForTimeout(HOME ? 1500 : 3000);
    const done = await p.evaluate(() => { const r = document.querySelector('#result'), ln = document.querySelector('#live-note');
      const v = e => e && getComputedStyle(e).display !== 'none' && e.getBoundingClientRect().height > 0; return v(r) && !v(ln); });
    if (done) break;
    if (HOME && k < 80 && await p.evaluate(() => getComputedStyle(document.querySelector('#scan')).display !== 'none')) await shot('scan', k++);
    if (Date.now() - t0 > 30 * 60e3) throw new Error('timeout analisi');
  }
  await p.waitForTimeout(2500);
  meta.text = await p.evaluate(() => document.querySelector('#result').innerText.replace(/\n\s*\n/g, '\n').slice(0, 1500));
  // replay fermo; ripetizione scelta e suo punto chiave
  await p.evaluate(() => { const v = document.getElementById('replay-video'); v.pause(); });
  const chips = await p.$$('#reps button, #reps .rep');
  if (chips.length >= +REP && +REP > 1) { await chips[+REP - 1].click(); await p.waitForTimeout(400); }
  await p.locator('#rp-key').click(); await p.waitForTimeout(800);
  const focus = await p.evaluate(() => document.getElementById('replay-video').currentTime);
  const dur = await p.evaluate(() => document.getElementById('replay-video').duration);
  const a = Math.max(0.02, focus - +PRE), z = Math.min(dur - 0.05, focus + +POST);
  meta.focus = focus; meta.win = [a, z]; meta.dur = dur;
  const seek = t => p.evaluate(t => new Promise(res => {
    const v = document.getElementById('replay-video');
    const fin = () => requestAnimationFrame(() => requestAnimationFrame(() => setTimeout(res, 30)));
    if (Math.abs(v.currentTime - t) < 1e-4) return fin();
    v.addEventListener('seeked', fin, { once: true }); v.currentTime = t;
  }), t);
  const steps = (from, to) => { const n = Math.max(1, Math.round(Math.abs(to - from) * FPS)); return Array.from({ length: n + 1 }, (_, i) => from + (to - from) * i / n); };
  // assicura traiettoria accesa
  const pathOn = await p.evaluate(() => document.getElementById('rp-path').classList.contains('on'));
  if (!pathOn) { await p.locator('#rp-path').click(); await p.waitForTimeout(200); }

  // 1) verdict: in alto, replay della ripetizione a 1x
  await p.evaluate(() => scrollTo(0, 0)); await p.waitForTimeout(400);
  meta.shots.verdict = { rects: await rects(), times: [] }; k = 0;
  for (const t of steps(a, z)) { await seek(t); await shot('verdict', k++); meta.shots.verdict.times.push(t); }
  // 2) scrub: video + grafico in vista, dito che trascina avanti e indietro
  const sc = await p.evaluate(() => { const s = document.getElementById('replay-stage').getBoundingClientRect(),
    c = document.getElementById('pn-chart').getBoundingClientRect();
    const top = s.top + scrollY, bot = c.bottom + scrollY; const y = Math.max(0, Math.min(top - 8, bot - innerHeight + 16)); scrollTo(0, y); return y; });
  await p.waitForTimeout(400);
  const rr = await rects(); meta.shots.scrub = { rects: rr, times: [], finger: [] };
  const R = await p.evaluate(() => { const v = document.getElementById('replay-video'); return [0, v.duration]; });
  // posizione x del cursore sul grafico per il tempo t: si legge dal grafico (linea bianca) dopo il seek
  const cursorX = () => p.evaluate(() => { const c = document.getElementById('pn-chart'); const g = c.getContext('2d');
    const { width: W, height: H } = c; const d = g.getImageData(0, 0, W, H).data; let best = -1, bx = -1;
    for (let x = 0; x < W; x++) { let s = 0; for (let y = 0; y < H; y += 2) { const i = (y * W + x) * 4; if (d[i] > 230 && d[i + 1] > 230 && d[i + 2] > 230) s++; } if (s > best) { best = s; bx = x; } }
    const r = c.getBoundingClientRect(); return r.left + bx * r.width / W; });
  const path = [...steps(a, z), ...steps(z, a + (z - a) * 0.15), ...steps(a + (z - a) * 0.15, a + (z - a) * 0.6)];
  k = 0;
  for (const t of path) { await seek(t); const x = await cursorX(); meta.shots.scrub.finger.push(x); meta.shots.scrub.times.push(t); await shot('scrub', k++); }
  // 3) path: stessa inquadratura, replay della ripetizione a 1x con traiettoria
  meta.shots.path = { rects: rr, times: [] }; k = 0;
  for (const t of steps(a, z)) { await seek(t); await shot('path', k++); meta.shots.path.times.push(t); }
  // 4) key: punto chiave
  await seek(focus); meta.shots.key = { rects: rr, times: [focus] }; await shot('key', 0);
  // 5) stats: punteggio e velocita'/RPE in vista, video che continua sopra se c'e' spazio
  await p.evaluate(() => { const e = document.getElementById('panel'); const r = e.getBoundingClientRect(); scrollTo(0, Math.max(0, r.top + scrollY - 200)); });
  await p.waitForTimeout(400);
  meta.shots.stats = { rects: await rects(), times: [] }; k = 0;
  for (const t of steps(a, z)) { await seek(t); await shot('stats', k++); meta.shots.stats.times.push(t); }
  meta.scrollStats = await p.evaluate(() => scrollY);
  fs.writeFileSync(`${dir}/meta.json`, JSON.stringify(meta, null, 1));
  console.log('OK', TAG, JSON.stringify({ focus, win: meta.win }), '\n' + meta.text);
  await b.close();
})().catch(e => { console.error('ERR', e); process.exit(1); });
