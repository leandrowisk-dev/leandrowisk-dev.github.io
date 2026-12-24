// Prévias das ações novas num Chrome sem janela (three.js): o lacaio aprovado toca o .glb de ações por cima.
//   THREE_DIR=<pasta do pacote three> node previa.js folha <acoes.glb> <saida.png> <ação> [opções]
//   THREE_DIR=<...>                   node previa.js gif   <acoes.glb> <pasta>     <ação> [opções]     (frente a 45 graus e _alto a 52)
// opções: modelo=cheia|leve|var|var_leve  malha=comum|rala|remendada|elite (só nas var)  lamina=comum|elite  com=alvo|laje  dist=1  az=45  el=12  quadros=1,3,5..  lado=420x420  col=6  alvo=x,y,z (ou osso)  alt=2.4
// Precisa do playwright (NODE_PATH) e do Pillow. A ação também pode ser uma das 7 aprovadas, para comparar.
const http = require('http'), fs = require('fs'), os = require('os'), path = require('path'), { execFileSync } = require('child_process');
const { chromium } = require('playwright');
const [,, modo, acoes, saida, acao, ...resto] = process.argv;
const o = Object.fromEntries(resto.map(x => x.split('=')));
const fixo = { '/': path.join(__dirname, 'previa.html'), '/acoes.glb': path.resolve(acoes), '/cheia.glb': path.join(__dirname, '..', 'lacaio-do-ermo.glb'), '/leve.glb': path.join(__dirname, '..', 'lacaio-do-ermo_leve.glb'),
  '/var.glb': path.join(__dirname, '..', 'lacaio-do-ermo_variantes.glb'), '/var_leve.glb': path.join(__dirname, '..', 'lacaio-do-ermo_variantes_leve.glb') };
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]); let f = fixo[u]; if (u.startsWith('/three/')) f = path.join(process.env.THREE_DIR, u.slice(7));
  if (!f || !fs.existsSync(f)) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { 'Content-Type': f.endsWith('.js') ? 'text/javascript' : f.endsWith('.html') ? 'text/html' : 'application/octet-stream' }); fs.createReadStream(f).pipe(r);
});
(async () => {
  await new Promise(k => srv.listen(0, '127.0.0.1', k));
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await b.newPage(); p.on('pageerror', e => console.log('ERRO', e.message));
  await p.goto(`http://127.0.0.1:${srv.address().port}/`); await p.waitForFunction(() => document.title === 'ok', null, { timeout: 90000 });
  await p.evaluate(a => window.abre(...a), ['/' + (o.modelo || 'cheia') + '.glb', '/acoes.glb', o.lamina || 'comum', o.malha || 'comum']);
  const alvo = !o.alvo ? [0, -.35, .85] : /[a-z]/i.test(o.alvo) ? o.alvo : o.alvo.split(',').map(Number);
  const [W, H] = (o.lado || '420x420').split('x').map(Number), extra = { com: o.com, dist: +(o.dist || 1), ax: +(o.ax || 0) };
  const grava = (u, f) => fs.writeFileSync(f, Buffer.from(u.split(',')[1], 'base64'));
  if (modo === 'folha') {
    const vs = [];
    for (const v of (o.az || '45').split(',')) { const [az, el] = v.split('/'); for (const q of o.quadros.split(',')) vs.push({ ...extra, acao, t: (q - 1) / 30, az: +az, el: +(el || o.el || 12), alvo, alt: +(o.alt || 2.4), nota: `${acao} q${q} az${az} el${el || o.el || 12} ${o.modelo || ''} ${o.malha || o.lamina || ''}` }); }
    grava(await p.evaluate(a => window.folha(...a), [vs, +(o.col || 6), W, H]), saida);
  } else {
    const ult = +o.fim, ciclo = acao.endsWith('-loop'), passo = ciclo ? 3 : 1;
    for (const [suf, el, alv, alt] of [['', 12, [0, -.35, .92], +(o.alt || 2.5)], ['_alto', 52, [0, -.35, .75], +(o.alt || 2.5) * 1.05]]) {
      const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'previa-')), fs_ = [];
      for (let q = 1; q <= (ciclo ? ult - 1 : ult + 12); q += passo) {                       // a ação inteira e o parado depois, para ver a emenda
        const v = q <= ult || acao.startsWith('death') ? { acao, t: (Math.min(q, ult) - 1) / 30 } : { acao: 'idle-loop', t: (q - ult) / 30 };
        const u = await p.evaluate(a => window.folha(...a), [[{ ...v, ...extra, az: 45, el, alvo: alv, alt }], 1, 420, 420]);
        const f = path.join(tmp, String(q).padStart(3, '0') + '.png'); grava(u, f); fs_.push(f);
      }
      execFileSync('python3', ['-c', `
import sys
from PIL import Image
q=[Image.open(f).convert('RGB') for f in sys.argv[3:]]
j=[q[0],q[len(q)//5],q[len(q)//3]]
t=Image.new('RGB',(420,420*3+60),(66,214,164))                 # o verde do risco entra na paleta
for i,f in enumerate(j): t.paste(f,(0,420*i))
base=t.quantize(200,method=Image.Quantize.MEDIANCUT)
q=[f.quantize(palette=base,dither=Image.Dither.NONE) for f in q]
n=int(sys.argv[2])
d=[100]*len(q) if n==3 else [[30,30,40][i%3] for i in range(len(q)-1)]+[700]
q[0].save(sys.argv[1],save_all=True,append_images=q[1:],duration=d,loop=0,optimize=True)
`, path.join(saida, acao + suf + '.gif'), String(passo), ...fs_]);
      fs.rmSync(tmp, { recursive: true });
    }
  }
  await b.close(); srv.close();
})().catch(e => { console.error(e); process.exit(1); });
