// Joga a página pronta num Chromium de celular deitado, com dedos: anda e bate ao mesmo tempo, área, deixa-se cair, recomeça, escolhe o teto.
// Uso: node tocar_web.js <pasta da página> <pasta das fotos>
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const [pasta, fotos] = process.argv.slice(2);
const TIPOS = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json' };
const L = 844, A = 390;
(async () => {
  const srv = http.createServer((q, r) => {
    const arq = path.join(pasta, path.normalize(decodeURIComponent(q.url.split('?')[0])).replace(/\/$/, '/index.html'));
    if (!fs.existsSync(arq)) { r.writeHead(404); return r.end(); }
    r.writeHead(200, { 'Content-Type': TIPOS[path.extname(arq)] || 'application/octet-stream' });
    fs.createReadStream(arq).pipe(r);
  }).listen(0, '127.0.0.1');
  await new Promise(ok => srv.once('listening', ok));
  const nav = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const erros = [], falhas = [];
  const pg = await nav.newPage({ viewport: { width: L, height: A }, hasTouch: true, isMobile: true });
  pg.on('pageerror', e => erros.push(String(e)));
  pg.on('console', m => { if (['error', 'warning'].includes(m.type()) && !/GL Driver Message|favicon/.test(m.text() + m.location().url)) erros.push(m.text()); });
  const cdp = await pg.context().newCDPSession(pg);
  const dedos = (tipo, ...ps) => cdp.send('Input.dispatchTouchEvent', { type: tipo, touchPoints: ps.map(([id, x, y]) => ({ id, x, y })) });
  const ler = () => pg.evaluate(() => JSON.parse(document.body.dataset.horda || 'null'));
  const certo = (sim, o) => { console.log((sim ? 'ok      ' : 'FALHOU  ') + o); if (!sim) falhas.push(o); };
  const ate = async (f, ms) => { const fim = Date.now() + ms; let v; while (Date.now() < fim) { v = await ler(); if (v && f(v)) return v; await pg.waitForTimeout(250); } return v; };
  const foto = n => pg.screenshot({ path: path.join(fotos, `web-${n}.png`), timeout: 90000 });
  // a tela do jogo tem 720 de alto, seja qual for o celular
  const k = A / 720, golpe = [L - 130 * k, A - 130 * k], area = [L - 290 * k, A - 104 * k], escolha = i => [L - (16 + (4 - i) * 82 - 38) * k, 82 * k];
  const t = Date.now();
  await pg.goto(`http://127.0.0.1:${srv.address().port}/`);
  let v = await ate(x => x.passo > 5, 150000);
  certo(!!v, `abriu em ${((Date.now() - t) / 1000).toFixed(1)} s: ${JSON.stringify(v)}`);
  await foto('1-abre');
  const antes = v;
  await dedos('touchStart', [0, 110, 260]);
  await dedos('touchMove', [0, 150, 230]);
  v = await ate(x => Math.hypot(x.x - antes.x, x.z - antes.z) > 1, 40000);
  certo(Math.hypot(v.x - antes.x, v.z - antes.z) > 1, `o dedo da esquerda anda: de ${antes.x.toFixed(1)}, ${antes.z.toFixed(1)} a ${v.x.toFixed(1)}, ${v.z.toFixed(1)}`);
  await dedos('touchStart', [0, 150, 230], [1, ...golpe]);
  const aqui = v;
  v = await ate(x => x.impactos > aqui.impactos + 1, 60000);
  certo(v.impactos > aqui.impactos, `dois dedos: bate enquanto anda (${v.impactos} impactos, ${v.abates} abates)`);
  await dedos('touchEnd', [0, 150, 230]);
  await dedos('touchEnd');
  const a0 = v.areas;
  await dedos('touchStart', [2, ...area]);
  await pg.waitForTimeout(500);
  await dedos('touchEnd');
  v = await ate(x => x.areas > a0, 40000);
  certo(v.areas > a0, `botão de área: ${v.areas} golpes em área`);
  await foto('2-area');
  v = await ate(x => x.teto < 40, 60000);
  certo(v.auto && v.teto < 40, `lento aqui (${v.q.toFixed(1)} por segundo): o automático desceu sozinho para ${v.teto}`);
  // com 60, parado, cai depressa mesmo a poucos quadros por segundo
  await dedos('touchStart', [4, ...escolha(3)]); await dedos('touchEnd');
  v = await ate(x => x.teto === 60 && x.vivos > 40, 60000);
  certo(v.teto === 60 && !v.auto, `escolhe 60: ${v.vivos} vivos`);
  await pg.waitForTimeout(3000);
  await foto('4-sessenta');
  v = await ate(x => x.caido, 400000);
  certo(v.caido, `parado, a horda derruba-o (vida ${v.vida.toFixed(0)})`);
  await foto('3-caiu');
  await pg.waitForTimeout(1500);
  await dedos('touchStart', [3, L / 2, A / 2]); await dedos('touchEnd');
  v = await ate(x => !x.caido, 60000);
  certo(!v.caido && v.vida > 60, `um toque recomeça (vida ${v.vida.toFixed(0)})`);
  certo(erros.length === 0, 'sem erros na página ' + [...new Set(erros)].slice(0, 5).join(' | '));
  console.log('FALHAS', falhas.length);
  await nav.close(); srv.close(); process.exit(falhas.length ? 1 : 0);
})().catch(e => { console.error('FALHOU', e); process.exit(1); });
