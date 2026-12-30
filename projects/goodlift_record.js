const { chromium } = require('playwright');
const fs = require('fs');
const out = '/tmp/claude-0/s/184215576642/scratchpad/rec';
const VIDEO = process.argv[2]; const LIFT = process.argv[3] || "Squat"; const TAG = process.argv[4] || "run";
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=swiftshader','--enable-unsafe-swiftshader'] });
  const ctx = await b.newContext({ viewport: { width: 405, height: 720 }, deviceScaleFactor: 2.6667, isMobile: true, hasTouch: true });
  await ctx.addInitScript(() => {
    const css = `.cl-tap{position:fixed;width:46px;height:46px;margin:-23px 0 0 -23px;border-radius:50%;background:rgba(255,255,255,.35);border:2px solid rgba(255,255,255,.9);pointer-events:none;z-index:2147483647;transition:transform .45s ease-out,opacity .45s ease-out}`;
    const show = (x, y, keep) => { let d = document.createElement('div'); d.className = 'cl-tap'; d.style.left = x + 'px'; d.style.top = y + 'px'; document.documentElement.appendChild(d);
      if (!keep) requestAnimationFrame(() => setTimeout(() => { d.style.transform = 'scale(1.8)'; d.style.opacity = '0'; setTimeout(() => d.remove(), 500); }, 120)); return d; };
    window.__tap = show;
    addEventListener('DOMContentLoaded', () => { const s = document.createElement('style'); s.textContent = css; document.head.appendChild(s); });
  });
  const p = await ctx.newPage();
  const cdp = await ctx.newCDPSession(p);
  const log = []; let n = 0;
  cdp.on('Page.screencastFrame', async f => {
    const name = `frames_${TAG}/f${String(n++).padStart(6,'0')}.jpg`;
    fs.writeFileSync(`${out}/${name}`, Buffer.from(f.data, 'base64'));
    log.push([name, f.metadata.timestamp]);
    try { await cdp.send('Page.screencastFrameAck', { sessionId: f.sessionId }); } catch (e) {}
  });
  const marks = []; const mark = m => { marks.push([m, Date.now()/1000]); console.log(m); };
  await p.goto('https://manuelferrante.it/goodlift/?utm_source=claude&utm_medium=test', { waitUntil: 'networkidle' });
  await p.waitForTimeout(1500);
  await cdp.send('Page.startScreencast', { format: 'jpeg', quality: 92, maxWidth: 1080, maxHeight: 1920, everyNthFrame: 1 });
  mark('home'); await p.waitForTimeout(2500);
  const tapEl = async sel => { const bb = await p.locator(sel).first().boundingBox(); const x = bb.x + bb.width/2, y = bb.y + bb.height/2;
    await p.evaluate(([x, y]) => window.__tap(x, y), [x, y]); await p.waitForTimeout(150); await p.touchscreen.tap(x, y); };
  await tapEl(`#lift-grid button:has-text("${LIFT}")`); mark('tap_squat'); await p.waitForTimeout(1600);
  const [fc] = await Promise.all([p.waitForEvent('filechooser'), tapEl('#btn-upload')]);
  mark('tap_upload'); await fc.setFiles(VIDEO); mark('scan_start');
  for (let i = 0; i < 400; i++) { await p.waitForTimeout(500);
    const done = await p.evaluate(() => { const r = document.querySelector('#result'), ln = document.querySelector('#live-note');
      const v = e => e && getComputedStyle(e).display !== 'none' && e.getBoundingClientRect().height > 0; return v(r) && !v(ln); });
    if (done) break; }
  mark('result'); await p.waitForTimeout(3000);
  for (let k = 0; k < 20; k++) { await p.evaluate(() => scrollBy(0, 7)); await p.waitForTimeout(25); } await p.waitForTimeout(400);
  await tapEl('#rp-play'); mark('replay'); await p.waitForTimeout(5000);
  // cursore: trascina sul grafico
  const cb = await p.locator('#pn-chart').boundingBox();
  if (cb) { const y = cb.y + cb.height/2; let x = cb.x + cb.width*0.12; const dot = await p.evaluateHandle(([x,y]) => window.__tap(x,y,true), [x,y]);
    mark('scrub'); await p.mouse.move(x, y); await p.mouse.down();
    for (let k = 0; k <= 60; k++) { x = cb.x + cb.width*(0.12 + 0.76*k/60); await p.mouse.move(x, y); await p.evaluate(([d,x]) => d.style.left = x+'px', [dot, x]); await p.waitForTimeout(80); }
    for (let k = 60; k >= 25; k--) { x = cb.x + cb.width*(0.12 + 0.76*k/60); await p.mouse.move(x, y); await p.evaluate(([d,x]) => d.style.left = x+'px', [dot, x]); await p.waitForTimeout(60); }
    await p.mouse.up(); await p.evaluate(d => d.remove(), dot); }
  await p.waitForTimeout(1500);
  await tapEl('#rp-key'); mark('key'); await p.waitForTimeout(2500);
  mark('scroll'); for (let k = 0; k < 40; k++) { await p.evaluate(() => scrollBy(0, 12)); await p.waitForTimeout(25); }
  await p.waitForTimeout(3500); mark('end');
  await cdp.send('Page.stopScreencast');
  fs.writeFileSync(`${out}/frames_${TAG}.json`, JSON.stringify({ log, marks }));
  console.log(await p.evaluate(() => document.querySelector('#result').innerText.replace(/\n\s*\n/g,'\n').slice(0, 900)));
  await b.close();
})();
