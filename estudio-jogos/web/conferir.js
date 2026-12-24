// Abre a versão web num Chromium, espera o jogo, toca na tela e falha se houver erro.
// Uso: node conferir.js <pasta da página> <foto.png>
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const [pasta, foto] = process.argv.slice(2);
const TIPOS = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json' };
(async () => {
  const srv = http.createServer((q, r) => {
    const arq = path.join(pasta, path.normalize(decodeURIComponent(q.url.split('?')[0])).replace(/\/$/, '/index.html'));
    if (!arq.startsWith(path.resolve(pasta)) || !fs.existsSync(arq)) { r.writeHead(404); return r.end(); }
    r.writeHead(200, { 'Content-Type': TIPOS[path.extname(arq)] || 'application/octet-stream' });
    fs.createReadStream(arq).pipe(r);
  }).listen(0, '127.0.0.1');
  await new Promise(ok => srv.once('listening', ok));
  const nav = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const erros = [];
  let codigo = 0;
  try {
    const pg = await nav.newPage({ viewport: { width: 740, height: 342 }, hasTouch: true, isMobile: true });
    pg.on('pageerror', e => erros.push(String(e)));
    pg.on('console', m => { if (m.type() === 'error' && !/favicon/.test(m.location().url)) erros.push(m.text()); });
    const t = Date.now();
    await pg.goto(`http://127.0.0.1:${srv.address().port}/`);
    await pg.waitForFunction(() => document.body.dataset.pronto || /Não abriu/.test(document.getElementById('aviso').textContent), null, { timeout: 80000 });
    if (!(await pg.evaluate(() => document.body.dataset.pronto))) erros.push(await pg.textContent('#aviso'));
    // jogo com tela de carregamento própria marca data-carregando na página: espera ela sair
    await pg.waitForFunction(() => !document.body.dataset.carregando, null, { timeout: 60000 });
    await pg.waitForTimeout(3000);
    await pg.touchscreen.tap(150, 200);
    await pg.waitForTimeout(1500);
    await pg.screenshot({ path: foto, timeout: 60000 });
    console.log(`abriu em ${((Date.now() - t - 4500) / 1000).toFixed(1)} s`);
  } catch (e) { erros.push(String(e)); }
  if (erros.length) { console.log('ERROS\n  ' + [...new Set(erros)].join('\n  ')); codigo = 1; }
  await nav.close(); srv.close(); process.exit(codigo);
})();
