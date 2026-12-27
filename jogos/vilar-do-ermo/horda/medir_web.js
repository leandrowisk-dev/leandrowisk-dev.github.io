// Abre a prova exportada no Chromium e anota o que ela imprime, mais o custo de cada quadro na linha principal e os programas montados.
// Uso: node medir_web.js <pasta da página> <saida.json> "<parâmetros>" [largura altura] [foto.png espera_ms] [freio de CPU]
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const [pasta, saida, params, w = 320, h = 148, foto = '', espera = 8000, freio = 1] = process.argv.slice(2);
const TIPOS = { '.html': 'text/html', '.js': 'text/javascript', '.wasm': 'application/wasm', '.json': 'application/json' };

function espiar() {
  let n = 0, tempos = [], programas = 0, erros = [];
  window.__total = 0;
  const lp = WebGL2RenderingContext.prototype.linkProgram;
  WebGL2RenderingContext.prototype.linkProgram = function (p) { programas++; window.__total++; const r = lp.call(this, p); return r; };
  // Conta o que chega mesmo à placa: o contador da Godot não soma a segunda passada do sol.
  let des = 0, tri = 0, piorDes = 0, piorTri = 0;
  const conta = (n, i) => { des++; tri += n * i / 3; };
  const g = WebGL2RenderingContext.prototype;
  for (const [nome, qn, qi] of [['drawArrays', 2, 0], ['drawElements', 1, 0], ['drawArraysInstanced', 2, 3], ['drawElementsInstanced', 1, 4]]) {
    const real = g[nome];
    g[nome] = function (...a) { conta(a[qn], qi ? a[qi] : 1); return real.apply(this, a); };
  }
  const raf = window.requestAnimationFrame.bind(window);
  window.requestAnimationFrame = f => raf(t => { const de = performance.now(); des = tri = 0; f(t); n++; piorDes = Math.max(piorDes, des); piorTri = Math.max(piorTri, tri); tempos.push(performance.now() - de); });
  window.__zerar = () => { n = 0; tempos = []; programas = 0; piorDes = piorTri = 0; };
  window.__ler = () => { const o = [...tempos].sort((a, b) => a - b), q = x => +(o[Math.min(o.length - 1, Math.floor(o.length * x))] || 0).toFixed(3);
    return { n, meio: q(0.5), p95: q(0.95), pior: q(1), programas, total: window.__total, desenhos: piorDes, triangulos: Math.round(piorTri) }; };
}

(async () => {
  const srv = http.createServer((q, r) => {
    const arq = path.join(pasta, path.normalize(decodeURIComponent(q.url.split('?')[0])).replace(/\/$/, '/index.html'));
    if (!fs.existsSync(arq)) { r.writeHead(404); return r.end(); }
    r.writeHead(200, { 'Content-Type': TIPOS[path.extname(arq)] || 'application/octet-stream' });
    fs.createReadStream(arq).pipe(r);
  }).listen(0, '127.0.0.1');
  await new Promise(ok => srv.once('listening', ok));
  const nav = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const r = { params, freio: +freio, medidas: [], erros: [] };
  const pg = await nav.newPage({ viewport: { width: +w, height: +h } });
  await pg.addInitScript(espiar);
  let acabou; const fim = new Promise(ok => { acabou = ok; });
  pg.on('pageerror', e => { r.erros.push(String(e)); acabou(); });
  pg.on('console', async m => {
    const x = m.text();
    if (x.startsWith('MEDIDA ')) { r.medidas.push(JSON.parse(x.slice(7))); console.log(x.slice(7, 60)); }
    else if (x === 'FIM') acabou();
    else if (x.startsWith('ABRIU')) { r.abriu = x; if (foto) setTimeout(acabou, +espera); }
    else if (m.type() === 'error' || m.type() === 'warning') r.erros.push(x);
  });
  if (+freio > 1) { const c = await pg.context().newCDPSession(pg); await c.send('Emulation.setCPUThrottlingRate', { rate: +freio }); }
  await pg.goto(`http://127.0.0.1:${srv.address().port}/?${params}`);
  const venceu = setTimeout(() => { r.erros.push('passou do limite'); acabou(); }, 540000);
  await fim; clearTimeout(venceu);
  r.webgl = await pg.evaluate(() => { const c = document.createElement('canvas').getContext('webgl2'); return c.getParameter(c.VERSION) + ' ' + c.getParameter(c.MAX_VERTEX_TEXTURE_IMAGE_UNITS); });
  r.programas = await pg.evaluate(() => window.__ler());
  if (foto) await pg.screenshot({ path: foto, timeout: 60000 });
  fs.writeFileSync(saida, JSON.stringify(r, null, 1));
  console.log(r.webgl, 'erros:', [...new Set(r.erros)].filter(e => !/GL Driver Message/.test(e)).slice(0, 8));
  await nav.close(); srv.close(); process.exit(0);
})();
