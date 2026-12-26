// Prévias das ações novas num Chrome sem janela (three.js), vestindo as peças de kits/glb e tocando o .glb de ações por cima.
//   THREE_DIR=<pasta do pacote three> node previa.js folha <acoes.glb> <saida.png> <ação> [opções]
//   THREE_DIR=<...>                   node previa.js gif   <acoes.glb> <pasta>     <ação> [opções]     (frente a 45 graus e _alto com a câmera do jogo: 42 graus, lente de 32, a 14 m)
// opções: nivel=0  pasta=glb|glb_leve  az=45  el=10  quadros=1,3,5.. (na folha, ação, nivel, az e el aceitam listas; q_<ação>=1,2.. troca os quadros de uma)
//           arma=gadanha_t1 ou arma=<arquivo.glb> (troca só a arma; nivel=1b veste a linha Do Claustro; nivel=manto_t1 o Manto de Finados, com arma=t2 ou outra)
//           lente=jogo (na folha, com el=42: a câmera do jogo)   alto=52 (no gif, o ângulo antigo, sem perspetiva)
//           base=walk-loop,run-loop  fase=0,0.25,0.5,0.75  mascara=LeftShoulder,Neck  entra=0.08  sai=0.10: ação parcial por cima de outra (no gif, uma base só, e `nome` do arquivo)
//           extra=<arquivo.glb>  extra_t=0.07,0.50: peça de prova que só aparece entre esses segundos
//           nota=nao (folha sem legenda, para ver a 64 px)
//           lado=420x420  col=6  alvo=x,y,z (ou osso)  alt=2.4
//           seq=a:12,b:30:0.97  mistura=0.10 (encadeia no gif: ação, quadro do corte e, se não for do começo, o segundo em que entra)
// Precisa do playwright (NODE_PATH) e do Pillow. A ação também pode ser uma das 10 do corpo.glb, para comparar.
const http = require('http'), fs = require('fs'), path = require('path'), { execFileSync } = require('child_process');
const { chromium } = require('playwright');
const [,, modo, acoes, saida, acao, ...resto] = process.argv;
const o = Object.fromEntries(resto.map(x => x.split('=')));
const LIVRO = /(^|_)book/, arma_ = x => !fs.existsSync(path.join(__dirname, '..', 'kits', o.pasta || 'glb', `arma_${x}.glb`)) && fs.existsSync(path.join(__dirname, '..', 'kits', o.pasta || 'glb', `arma_${x}_t1.glb`)) ? `${x}_t1` : x;      // arma=grimorio vale por grimorio_t1
const PEC = ['cabeca', 'peito', 'bracos', 'pernas', 'pes', 'arma'];
const raiz = { '/three/': process.env.THREE_DIR + '/', '/kits/': path.join(__dirname, '..', 'kits') + '/' };
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]); let f = u === '/' ? path.join(__dirname, 'previa.html') : u === '/acoes.glb' ? path.resolve(acoes) : null;
  for (const k in raiz) if (u.startsWith(k)) f = raiz[k] + u.slice(k.length);
  if (u.endsWith('/arma_prova.glb')) f = path.resolve(o.arma);
  if (u.endsWith('/extra_prova.glb')) f = path.resolve(o.extra);
  if (!f || !fs.existsSync(f)) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { 'Content-Type': f.endsWith('.js') ? 'text/javascript' : f.endsWith('.html') ? 'text/html' : 'application/octet-stream' }); fs.createReadStream(f).pipe(r);
});
(async () => {
  await new Promise(k => srv.listen(0, '127.0.0.1', k));
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await b.newPage(); p.on('pageerror', e => console.log('ERRO', e.message));
  await p.goto(`http://127.0.0.1:${srv.address().port}/`); await p.waitForFunction(() => document.title === 'ok', null, { timeout: 60000 });
  await p.evaluate(a => window.abre(...a), ['/kits/' + (o.pasta || 'glb'), '/acoes.glb']);
  const vest = n => ['corpo', ...PEC.map(x => x === 'arma' && o.arma ? (/\.glb$/.test(o.arma) ? 'arma_prova' : `arma_${arma_(o.arma)}`) : /(^|_)t\d/.test(n) ? `${x}_${n}` : `${x}_t${n}`)];
  const DUR = { 'idle-loop': 3.2, 'walk-loop': 1.2, 'run-loop': 20 / 30, 'idle_light-loop': 3.2, 'walk_light-loop': 1.2, 'run_light-loop': 20 / 30, 'idle_book-loop': 3.2, 'walk_book-loop': 1.2, 'run_book-loop': 20 / 30 };
  // a parcial por cima do ciclo `base`, que entrou com o ciclo na fração `fase`; `dur` é a duração dela
  const parcial = (v, base, fase, dur) => {
    const D = DUR[base], en = +(o.entra || .08), sa = +(o.sai || .10), t = v.t, [e0, e1] = String(o.extra_t || '0,99').split(',').map(Number);
    if (o.extra && t >= e0 - 1e-6 && t <= e1 + 1e-6) v.pecas = [...v.pecas, 'extra_prova'];
    return { ...v, base: { acao: base, t: ((fase * D + t) % D + D) % D, peso: 1 }, mascara: o.mascara.split(','), peso: t < 0 || t > dur ? 0 : Math.max(0, Math.min(1, t / en, (dur - t) / sa)) };
  };
  const alvo = !o.alvo ? [0, -0.25, 0.95] : /[a-z]/i.test(o.alvo) ? o.alvo : o.alvo.split(',').map(Number);
  const [W, H] = (o.lado || '420x420').split('x').map(Number);
  const grava = (u, f) => fs.writeFileSync(f, Buffer.from(u.split(',')[1], 'base64'));
  if (modo === 'folha') {
    const vs = [];
    const L = (x, p) => String(x || p).split(',');
    for (const n of L(o.nivel, '0')) for (const ac of acao.split(',')) for (const ba of L(o.base, '')) for (const fa of L(o.fase, 0)) for (const el of L(o.el, 10)) for (const az of L(o.az, 45)) for (const q of L(o['q_' + ac], o.quadros))
      vs.push(((v) => ba ? parcial({ ...v, nota: o.nota === 'nao' ? '' : `${ba} f${fa} q${q} n${n} az${az}` }, ba, +fa, +(o.dur || .6)) : v)({ pecas: vest(n), acao: ac, t: (q - 1) / 30, az: +az, el: +el, alvo, alt: +(o.alt || 2.4), jogo: o.lente === 'jogo', nota: o.nota === 'nao' ? '' : `${ac} q${q} n${n} az${az}` }));
    grava(await p.evaluate(a => window.folha(...a), [vs, +(o.col || 6), W, H]), saida);
  } else {
    // seq=attack_1:12,attack_2:12,attack_3:36 encadeia: cada ação até ao quadro de emenda e a seguinte do começo dela; <ação> é só o nome do arquivo
    // mistura=0.10: a ação que sai continua por baixo e a seguinte entra em 0,10 s, como no AnimationPlayer; os -loop dão a volta e, sozinhos, saem sem o parado no fim
    const mis = +(o.mistura || 0), volta = DUR, ciclo = !o.seq && volta[acao], em = (a, t) => volta[a] ? t % volta[a] : t;
    const seq = String(o.seq || (ciclo ? `${acao}:${Math.round(ciclo * 30)}` : `${acao}:${+(o.fim || 30) + 1}`)).split(',').map(x => x.split(':')), qs = [];
    seq.forEach(([a, n, de = 0], i) => { for (let q = 1; q <= +n - (i < seq.length - 1 ? 1 : 0); q++) {
      const t = (q - 1) / 30, k = i && mis ? Math.min(1, t / mis) : 1, [x, m, d0 = 0] = seq[i - 1] || [], te = em(a, t + +de);
      qs.push({ acao: a, t: te, camadas: k < 1 ? [{ acao: x, t: em(x, (m - 1) / 30 + t + +d0), peso: 1 - k }, { acao: a, t: te, peso: k }] : null }); } });
    const dur = +(o.dur || .6), D = o.base && DUR[o.base], voltas = D && Math.max(1, Math.ceil((dur + .3) / D));      // com `base`: um número inteiro de voltas do ciclo, para o gif fechar
    if (D) { qs.length = 0; for (let q = 0; q < Math.round(voltas * D * 30); q++) qs.push({ acao, t: q / 30 - .1 }); }
    else if (!mis && !ciclo && !/^death/.test(acao)) for (let q = 1; q <= 11; q++) qs.push({ acao: LIVRO.test(acao) ? 'idle_book-loop' : 'idle-loop', t: q / 30 });
    for (const [suf, el, alv, alt] of [['', 10, [-0.15, -0.55, 1.04 + (o.alt ? (o.alt - 2.55) / 2 : 0)], +(o.alt || 2.55)], ['_alto', +(o.alto || 42), [-0.15, -0.55, 0.75], +(o.alt || 2.55) + 0.2]]) {
      const tmp = fs.mkdtempSync(path.join(require('os').tmpdir(), 'previa-')), fs_ = [];
      for (let q = 1; q <= qs.length; q++) {                       // a ação inteira e o parado depois, para ver a emenda
        const v = qs[q - 1];
        const u = await p.evaluate(a => window.folha(...a), [[((x) => D ? parcial(x, o.base, +(o.fase || 0), dur) : x)({ ...v, pecas: vest(o.nivel || '0'), az: +(o.az || 45), el, jogo: suf !== '' && !o.alto, alvo: alv, alt })], 1, 520, 460]);
        const f = path.join(tmp, String(q).padStart(3, '0') + '.png'); grava(u, f); fs_.push(f);
      }
      execFileSync('python3', ['-c', `
import sys
from PIL import Image
q=[Image.open(f).convert('RGB') for f in sys.argv[2:]]
base=q[len(q)//2].quantize(128,method=Image.Quantize.MEDIANCUT)
q=[f.quantize(palette=base,dither=Image.Dither.NONE) for f in q]
q[0].save(sys.argv[1],save_all=True,append_images=q[1:],duration=[[30,30,40][i%3] for i in range(len(q)-1)]+[${ciclo || D ? 30 : 500}],loop=0,optimize=True)
`, path.join(saida, (o.nome || acao) + suf + '.gif'), ...fs_]);
      fs.rmSync(tmp, { recursive: true });
    }
  }
  await b.close(); srv.close();
})().catch(e => { console.error(e); process.exit(1); });
