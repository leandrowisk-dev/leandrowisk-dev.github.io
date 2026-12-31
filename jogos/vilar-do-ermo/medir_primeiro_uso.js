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
  // Programa montado já a jogar: diz de que material é e o que o distingue do parecido que a abertura montou.
  const montados = [];
  const quem = (gl, prog) => {
    const texto = (gl.getAttachedShaders(prog) || []).map(x => gl.getShaderSource(x)).join('\n');
    const define = new Set(texto.match(/^#define \w+$/gm) || []), dele = [...new Set(texto.match(/\bm_\w+/g) || [])].sort().join(' ');
    if (window.__a_jogar) {
      const irmao = montados.filter(m => m.dele === dele), linha = v => [...v].map(d => d.slice(8)).join(' ');
      console.log('PROGRAMA novo: ' + (dele.slice(0, 300) || texto.slice(0, 200)) + ' | irmãos na abertura: ' + irmao.length + irmao.slice(0, 8).map(i => ` | a mais [${linha([...define].filter(d => !i.define.has(d)))}] a menos [${linha([...i.define].filter(d => !define.has(d)))}]`).join(''));
    }
    if (window.__a_jogar) {  // as mesmas opções e outro texto: qual é a linha
      const gemeo = montados.find(m => m.dele === dele && m.define.size === define.size && [...define].every(d => m.define.has(d)));
      if (gemeo) {
        const la = gemeo.texto.split('\n'), ca = texto.split('\n');
        const la_ = new Set(la), ca_ = new Set(ca);
        console.log('PROGRAMA gémeo: só no novo [' + ca.filter(l => !la_.has(l)).slice(0, 6).join(' / ') + '] só no da abertura [' + la.filter(l => !ca_.has(l)).slice(0, 6).join(' / ') + ']');
      }
    }
    montados.push({ dele, define, texto });
  };
  for (const [grupo, nomes] of Object.entries(GRUPOS)) for (const nome of nomes) {
    const real = WebGL2RenderingContext.prototype[nome];
    WebGL2RenderingContext.prototype[nome] = function (...a) {
      const t = performance.now(), r = real.apply(this, a);
      q[grupo] += performance.now() - t;
      if (nome === 'linkProgram') { q.programas++; window.__total++; quem(this, a[0]); }
      if (grupo === 'textura') q.texturas++;
      return r;
    };
  }
  // Que imagens estão na placa: tamanho e formato de cada uma, com os degraus menores.
  const POR_PONTO = { 0x8058: 4, 0x8C43: 4, 0x8051: 3, 0x8C41: 3, 0x8229: 1, 0x822B: 2, 0x81A5: 2, 0x81A6: 4, 0x8CAC: 4, 0x88F0: 4, 0x881A: 8, 0x8814: 16, 0x8C3A: 4, 0x8059: 4, 0x1908: 4, 0x1907: 3, 0x1903: 1, 0x8227: 2 };
  const P = WebGL2RenderingContext.prototype, imagens = new Map(), presas = new Map(); let unidade = 0;
  const embrulhar = (nome, antes) => { const real = P[nome]; P[nome] = function (...a) { antes(...a); return real.apply(this, a); }; };
  embrulhar('activeTexture', u => { unidade = u; });
  embrulhar('bindTexture', (alvo, t) => presas.set(unidade + ':' + alvo, t));
  embrulhar('deleteTexture', t => imagens.delete(t));
  const por = (alvo, nivel, formato, l, a, camadas = 1, certos = 0) => {
    const face = alvo >= 0x8515 && alvo <= 0x851A, t = presas.get(unidade + ':' + (face ? 0x8513 : alvo));
    if (!t) return;
    if (!imagens.has(t)) imagens.set(t, new Map());
    imagens.get(t).set(alvo + ':' + nivel, { l, a, camadas, formato, bytes: certos || l * a * camadas * (POR_PONTO[formato] || 4) });
  };
  embrulhar('texImage2D', (alvo, nivel, formato, l, a) => { if (typeof a === 'number') por(alvo, nivel, formato, l, a); });
  embrulhar('texImage3D', (alvo, nivel, formato, l, a, c) => por(alvo, nivel, formato, l, a, c));
  embrulhar('texStorage2D', (alvo, niveis, formato, l, a) => { for (let i = 0; i < niveis; i++) por(alvo, i, formato, Math.max(l >> i, 1), Math.max(a >> i, 1)); });
  const pedacos = new Map(); let pedaco = null;
  embrulhar('bindRenderbuffer', (_a, r) => { pedaco = r; });
  embrulhar('deleteRenderbuffer', r => pedacos.delete(r));
  embrulhar('renderbufferStorage', (_a, f, l, a) => pedacos.set(pedaco, `${l}x${a} ${f.toString(16)}|${l * a * (POR_PONTO[f] || 4)}`));
  embrulhar('renderbufferStorageMultisample', (_a, n, f, l, a) => pedacos.set(pedaco, `${l}x${a} ${f.toString(16)} ${n} amostras|${l * a * n * (POR_PONTO[f] || 4)}`));
  embrulhar('compressedTexImage2D', (alvo, nivel, formato, l, a, _b, d, _de, n) => por(alvo, nivel, formato, l, a, 1, typeof d === 'number' ? d : n || d.byteLength));
  embrulhar('compressedTexImage3D', (alvo, nivel, formato, l, a, c, _b, d, _de, n) => por(alvo, nivel, formato, l, a, c, typeof d === 'number' ? d : n || d.byteLength));
  window.__imagens = () => {
    const conta = {};
    for (const p of pedacos.values()) { const [n, b] = p.split('|'); (conta['alvo ' + n] ||= { quantas: 0, mb: 0 }); conta['alvo ' + n].quantas++; conta['alvo ' + n].mb += b / 1048576; }
    for (const n of imagens.values()) {
      const maior = [...n.values()].reduce((x, y) => y.bytes > x.bytes ? y : x), bytes = [...n.values()].reduce((x, y) => x + y.bytes, 0);
      const nome = `${maior.l}x${maior.a}${maior.camadas > 1 ? 'x' + maior.camadas : ''} ${maior.formato.toString(16)}${n.size > 1 ? ' com degraus' : ''}`;
      (conta[nome] ||= { quantas: 0, mb: 0 }); conta[nome].quantas++; conta[nome].mb += bytes / 1048576;
    }
    return Object.entries(conta).sort((x, y) => y[1].mb - x[1].mb).slice(0, 34).map(([k, v]) => `    ${v.mb.toFixed(1)} MB  ${v.quantas} x ${k}`).join('\n');
  };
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
  const pg = await nav.newPage({ viewport: { width: +(process.env.LARGO || 320), height: +(process.env.ALTO || 148) }, deviceScaleFactor: +(process.env.PONTOS || 1), hasTouch: true, isMobile: true });
  // ESCONDE=s3tc,rgtc,bptc faz de celular com ASTC; mais ,astc, um antigo só com ETC2; mais ,etc, um sem nenhum formato comprimido
  await pg.addInitScript(nomes => {
    const fora = x => nomes.some(n => x.toLowerCase().includes(n)), P = WebGL2RenderingContext.prototype;
    const todas = P.getSupportedExtensions, uma = P.getExtension;
    P.getSupportedExtensions = function () { return todas.call(this).filter(x => !fora(x)); };
    P.getExtension = function (x) { return fora(x) ? null : uma.call(this, x); };
  }, (process.env.ESCONDE || '').split(',').filter(Boolean).map(n => n === 'etc' ? 'compressed_texture_etc' : n));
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
    else if (x.startsWith('ABRIU ')) { r.abriu_s = (Date.now() - t) / 1000; r.godot_ms = +x.slice(6); r.programas_ao_abrir = await pg.evaluate(() => { window.__a_jogar = true; return window.__total; }); }
    else if (x === 'FIM') acabou();
    else if (m.type() === 'error' || m.type() === 'warning') r.erros.push(x);
    else if (x.startsWith('AQUECEU')) r.aqueceu = x;
    else if (x.startsWith('GRUPO MEMORIA')) console.log(x + '\n' + await pg.evaluate(() => window.__imagens()));
    else if (x.startsWith('GRUPO') || x.startsWith('PROGRAMA')) console.log(x);
  });
  await pg.goto(`http://127.0.0.1:${srv.address().port}/`);
  const venceu = setTimeout(() => { r.erros.push('passou do limite'); acabou(); }, 1000 * (limite || 540));
  await fim; clearTimeout(venceu);
  await pg.screenshot({ path: saida.replace('.json', '.png'), timeout: 60000 }).catch(() => {});
  fs.writeFileSync(saida, JSON.stringify(r));
  await nav.close(); srv.close(); process.exit(0);
})();
