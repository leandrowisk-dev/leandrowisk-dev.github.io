// Abre a página de medida, deixa `testes/primeiros_usos.gd` jogar e anota, por passo, o quadro mais demorado e o que ele pediu à placa de vídeo.
// Uso: node medir_primeiro_uso.js <pasta da página> <saida.json> [limite em s] [começo do nome das fotos, uma por passo]
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const [pasta, saida, limite, foto = ''] = process.argv.slice(2);
const TIPOS = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json' };

// Roda na página antes do jogo: embrulha o WebGL e cada quadro.
function espiar() {
  const GRUPOS = { sombreador: ['compileShader', 'linkProgram', 'getProgramParameter', 'getShaderParameter', 'getProgramInfoLog', 'getUniformBlockIndex', 'getUniformLocation'],
    textura: ['texImage2D', 'texImage3D', 'texSubImage2D', 'texSubImage3D', 'compressedTexImage2D', 'compressedTexSubImage2D', 'compressedTexImage3D', 'compressedTexSubImage3D', 'texStorage2D', 'texStorage3D', 'generateMipmap'],
    malha: ['bufferData', 'bufferSubData'] };
  const vazio = () => ({ ms: 0, programas: 0, sombreador: 0, textura: 0, malha: 0, texturas: 0, desenhos: 0, triangulos: 0, ossos: 0 });
  let q = vazio(), pior = vazio(), soma = vazio(), n = 0, tempos = [];
  window.__total = 0;
  for (const [grupo, nomes] of Object.entries(GRUPOS)) for (const nome of nomes) {
    const real = WebGL2RenderingContext.prototype[nome];
    WebGL2RenderingContext.prototype[nome] = function (...a) {
      const t = performance.now(), r = real.apply(this, a);
      q[grupo] += performance.now() - t;
      if (nome === 'linkProgram') { q.programas++; window.__total++; }
      if (grupo === 'textura') q.texturas++;
      return r;
    };
  }
  // O que chega mesmo à placa. piorDes e piorTri: o quadro mais cheio, que não é o mais demorado.
  // Os pontos (modo 0) não se veem: é a Godot a dobrar cada malha com ossos, uma chamada por malha.
  let piorDes = 0, piorTri = 0, piorOssos = 0;
  for (const [nome, qn, qi] of [['drawArrays', 2, 0], ['drawElements', 1, 0], ['drawArraysInstanced', 2, 3], ['drawElementsInstanced', 1, 4]]) {
    const real = WebGL2RenderingContext.prototype[nome];
    WebGL2RenderingContext.prototype[nome] = function (...a) { if (a[0] === 0) q.ossos++; else { q.desenhos++; q.triangulos += a[qn] * (qi ? a[qi] : 1) / 3; } return real.apply(this, a); };
  }
  const raf = window.requestAnimationFrame.bind(window);
  window.requestAnimationFrame = f => raf(t => {
    const de = performance.now(); f(t); q.ms = performance.now() - de;
    n++; tempos.push(q.ms);
    for (const k in q) soma[k] += q[k];
    piorDes = Math.max(piorDes, q.desenhos); piorTri = Math.max(piorTri, q.triangulos); piorOssos = Math.max(piorOssos, q.ossos);
    if (q.ms > pior.ms) pior = q;
    q = vazio();
  });
  window.__zerar = () => { pior = vazio(); soma = vazio(); n = piorDes = piorTri = piorOssos = 0; tempos = []; };
  window.__ler = () => { const o = [...tempos].sort((a, b) => a - b); return { pior, soma, desenhos: piorDes, ossos: piorOssos, triangulos: Math.round(piorTri), n, meio: o[o.length >> 1] || 0, total: window.__total }; };
}

(async () => {
  const srv = http.createServer((q, r) => {
    const arq = path.join(pasta, path.normalize(decodeURIComponent(q.url.split('?')[0])).replace(/\/$/, '/index.html'));
    if (!fs.existsSync(arq)) { r.writeHead(404); return r.end(); }
    r.writeHead(200, { 'Content-Type': TIPOS[path.extname(arq)] || 'application/octet-stream' });
    fs.createReadStream(arq).pipe(r);
  }).listen(0, '127.0.0.1');
  await new Promise(ok => srv.once('listening', ok));
  const nav = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required'] });
  const r = { medidas: [], erros: [], abriu_s: 0, godot_ms: 0, programas_ao_abrir: 0 };
  // tela pequena: aqui quem desenha é o processador, e o que interessa é o trabalho do primeiro uso
  const pg = await nav.newPage({ viewport: { width: 320, height: 148 }, hasTouch: true, isMobile: true });
  await pg.addInitScript(espiar);
  let acabou;
  const fim = new Promise(ok => { acabou = ok; });
  const t = Date.now();
  pg.on('pageerror', e => { r.erros.push(String(e)); acabou(); });
  pg.on('console', async m => {
    const x = m.text();
    if (x.startsWith('MEDIDA ')) {
      const m = JSON.parse(x.slice(7)); r.medidas.push(m);
      if (foto) await pg.screenshot({ path: `${foto}-${r.medidas.length}.png`, timeout: 60000 }).catch(() => {});
    }
    else if (x.startsWith('ABRIU ')) { r.abriu_s = (Date.now() - t) / 1000; r.godot_ms = +x.slice(6); r.programas_ao_abrir = await pg.evaluate(() => window.__total); }
    else if (x === 'FIM') acabou();
    else if (m.type() === 'error' || m.type() === 'warning') r.erros.push(x);
    else if (x.startsWith('AQUECEU')) r.aqueceu = x;
    else if (x.startsWith('GRUPO')) console.log(x);
  });
  await pg.goto(`http://127.0.0.1:${srv.address().port}/`);
  const venceu = setTimeout(() => { r.erros.push('passou do limite'); acabou(); }, 1000 * (limite || 540));
  await fim; clearTimeout(venceu);
  await pg.screenshot({ path: saida.replace('.json', '.png'), timeout: 60000 }).catch(() => {});
  fs.writeFileSync(saida, JSON.stringify(r));
  await nav.close(); srv.close(); process.exit(0);
})();
