// Prévias da gente do mosteiro num Chrome sem janela (three.js), direto do .glb com as ações.
//   THREE_DIR=<pasta do pacote three> node previa.js folha <arquivo.glb> <saida.png> [opções]
//   THREE_DIR=<...>                   node previa.js gif   <arquivo.glb> <saida.gif> [opções]
//   THREE_DIR=<...>                   node previa.js tudo  <leve.glb> <cheia.glb> <pasta> <nome>     (os quatro GIFs, a folha grande e os extremos do parado a 42 graus)
// opções: acao=talk  quadros=1,8,15  az=0,45,90,180  el=10  lente=jogo (32 graus de campo, a 14 m)  alt=2.3 (altura do quadro, m)
//         alvo=x,y,z (Blender) ou osso  lado=420x460  col=4  cinza=sim  nota=sim  zoom=2 (amplia sem suavizar)
//         cenas=idle-loop:1,31;talk:8,14 (várias ações na mesma folha, uma linha por ângulo)
// az 0 = de frente, 90 = da esquerda dele, 180 = de costas. Precisa do playwright (NODE_PATH) e do Pillow.
const http = require('http'), fs = require('fs'), os = require('os'), path = require('path'), { execFileSync } = require('child_process');
const { chromium } = require('playwright');
const HTML = `<!doctype html><meta charset="utf-8"><title>carregando</title><body style="margin:0;background:#222">
<script type="importmap">{"imports":{"three":"/three/build/three.module.js","three/addons/":"/three/examples/jsm/"}}</script>
<script type="module">
import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
const r = new THREE.WebGLRenderer({antialias: true, preserveDrawingBuffer: true}); document.body.appendChild(r.domElement);
r.toneMapping = THREE.NoToneMapping; r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap;
const s = new THREE.Scene(); s.background = new THREE.Color(0x3b3f4c);
s.environment = new THREE.PMREMGenerator(r).fromScene(new RoomEnvironment(), .04).texture; s.environmentIntensity = .6;
s.add(new THREE.HemisphereLight(0xdfe6ff, 0x3a3530, 1.0));
const sol = new THREE.DirectionalLight(0xfff1dd, 2.4); sol.position.set(-2, 4, 3); sol.castShadow = true; sol.shadow.mapSize.set(2048, 2048);
Object.assign(sol.shadow.camera, {left: -3, right: 3, top: 3, bottom: -3, near: .5, far: 12}); sol.shadow.bias = -.002; sol.shadow.normalBias = .006; s.add(sol);
const contra = new THREE.DirectionalLight(0xdfe6ff, 1.6); contra.position.set(2.5, 2.5, -3); s.add(contra);
const xad = document.createElement('canvas'); xad.width = xad.height = 64; const g2 = xad.getContext('2d');
g2.fillStyle = '#5a5f6e'; g2.fillRect(0, 0, 64, 64); g2.fillStyle = '#50555f'; g2.fillRect(0, 0, 32, 32); g2.fillRect(32, 32, 32, 32);
const tx = new THREE.CanvasTexture(xad); tx.wrapS = tx.wrapT = THREE.RepeatWrapping; tx.repeat.set(12, 12); tx.colorSpace = THREE.SRGBColorSpace;
const chao = new THREE.Mesh(new THREE.PlaneGeometry(12, 12), new THREE.MeshStandardMaterial({map: tx, roughness: 1})); chao.rotation.x = -Math.PI / 2; chao.position.y = -.002; chao.receiveShadow = true; s.add(chao);
const osso = {}, clips = {}; let cena, mx; const V = new THREE.Vector3();
window.abre = async () => { const g = await new GLTFLoader().loadAsync('/m.glb'); cena = g.scene; s.add(cena);
  cena.traverse(x => { if (x.isBone) osso[x.name] = x; if (x.isMesh) { x.castShadow = x.receiveShadow = true; x.frustumCulled = false; } });
  for (const a of g.animations) clips[a.name] = a; mx = new THREE.AnimationMixer(cena); return Object.keys(clips); };
window.foto = v => {
  mx.stopAllAction(); const a = mx.clipAction(clips[v.acao]); a.setLoop(THREE.LoopOnce); a.clampWhenFinished = true; a.reset().play(); mx.setTime(Math.min(v.t, clips[v.acao].duration)); cena.updateMatrixWorld(true);
  const c = typeof v.alvo === 'string' ? osso[v.alvo].getWorldPosition(new THREE.Vector3()) : new THREE.Vector3(v.alvo[0], v.alvo[2], -v.alvo[1]);
  const A = v.az * Math.PI / 180, B = v.el * Math.PI / 180; V.set(Math.sin(A) * Math.cos(B), Math.sin(B), Math.cos(A) * Math.cos(B));
  let cam = new THREE.OrthographicCamera(-v.alt * v.W / v.H / 2, v.alt * v.W / v.H / 2, v.alt / 2, -v.alt / 2, .05, 30);
  if (v.jogo) { cam = new THREE.PerspectiveCamera(32, v.W / v.H, .5, 60); cam.zoom = 28 * Math.tan(Math.PI * 16 / 180) / v.alt; cam.updateProjectionMatrix(); }
  cam.position.copy(c).addScaledVector(V, v.jogo ? 14 : 8); cam.lookAt(c); chao.visible = v.el > 0; r.setSize(v.W, v.H); r.render(s, cam); };
window.folha = (vs, col, W, H, zoom, cinza) => {
  const f = document.createElement('canvas'); f.width = W * zoom * col; f.height = H * zoom * Math.ceil(vs.length / col); const g = f.getContext('2d'); g.font = '13px sans-serif'; g.imageSmoothingEnabled = false; if (cinza) g.filter = 'grayscale(1)';
  vs.forEach((v, i) => { foto({...v, W, H}); const x = i % col * W * zoom, y = Math.floor(i / col) * H * zoom; g.drawImage(r.domElement, x, y, W * zoom, H * zoom); if (v.nota) { g.fillStyle = '#ffa'; g.fillText(v.nota, x + 5, y + 15); } });
  return f.toDataURL('image/png'); };
document.title = 'ok';
</script>`;
const L = (x, p) => String(x ?? p).split(',');
async function sessao(glb, faz) {
  const srv = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]);
    if (u === '/') { r.writeHead(200, { 'Content-Type': 'text/html' }); return r.end(HTML); }
    const f = u === '/m.glb' ? glb : u.startsWith('/three/') ? path.join(process.env.THREE_DIR, u.slice(7)) : null;
    if (!f || !fs.existsSync(f)) { r.writeHead(404); return r.end(); }
    r.writeHead(200, { 'Content-Type': f.endsWith('.js') ? 'text/javascript' : 'application/octet-stream' }); fs.createReadStream(f).pipe(r); });
  await new Promise(k => srv.listen(0, '127.0.0.1', k));
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  try { const p = await b.newPage(); p.on('pageerror', e => console.log('ERRO', e.message));
    await p.goto(`http://127.0.0.1:${srv.address().port}/`); await p.waitForFunction(() => document.title === 'ok', null, { timeout: 60000 });
    const acoes = await p.evaluate(() => window.abre()); return await faz(p, acoes);
  } finally { await b.close(); srv.close(); }
}
const grava = (u, f) => fs.writeFileSync(f, Buffer.from(u.split(',')[1], 'base64'));
const alvoDe = x => /[a-z]/i.test(x) ? x : x.split(',').map(Number);
async function folha(p, saida, o) {
  const [W, H] = (o.lado || '420x460').split('x').map(Number), vs = [];
  const cenas = o.cenas ? o.cenas.split(';').map(c => c.split(':')) : L(o.acao, 'talk').map(a => [a, o.quadros || '1']);
  for (const el of L(o.el, 10)) for (const az of L(o.az, 45)) for (const [ac, qs] of cenas) for (const q of qs.split(','))
    vs.push({ acao: ac, t: (q - 1) / 30, az: +az, el: +el, jogo: o.lente === 'jogo', alvo: alvoDe(o.alvo || '0,-0.15,0.95'), alt: +(o.alt || 2.3), nota: o.nota ? `${ac} ${q} az${az}` : '' });
  const col = +(o.col || cenas.reduce((n, c) => n + c[1].split(',').length, 0));
  // blocos pequenos: uma folha grande de uma vez não cabe na memória
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'previa-')), fsz = [];
  for (let i = 0; i < vs.length; i += col) { const f = path.join(tmp, `${String(i).padStart(4, '0')}.png`); grava(await p.evaluate(a => window.folha(...a), [vs.slice(i, i + col), col, W, H, +(o.zoom || 1), !!o.cinza]), f); fsz.push(f); }
  execFileSync('python3', ['-c', `import sys
from PIL import Image
q=[Image.open(f).convert('RGB') for f in sys.argv[2:]]
O=Image.new('RGB',(q[0].width,sum(i.height for i in q)));y=0
for i in q: O.paste(i,(0,y)); y+=i.height
O.save(sys.argv[1],optimize=True)`, saida, ...fsz]);
  fs.rmSync(tmp, { recursive: true });
}
async function gif(p, acoes, saida, o) {
  const [W, H] = (o.lado || '480x500').split('x').map(Number), dur = { 'idle-loop': +o.ciclo }, qs = [];
  if (o.acao === 'talk') { for (let q = 0; q < 10; q++) qs.push(['idle-loop', q]); for (let q = 0; q < +o.fim; q++) qs.push(['talk', q]); for (let q = 1; q < 14; q++) qs.push(['idle-loop', q]); }
  else for (let q = 0; q < +o.fim - 1; q += 2) qs.push([o.acao, q]);
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'previa-')), fsz = [], azs = L(o.az, 45);
  for (const [i, [a, q]] of qs.entries()) { const f = path.join(tmp, String(i).padStart(4, '0') + '.png');
    grava(await p.evaluate(a => window.folha(...a), [azs.map(az => ({ acao: a, t: q / 30, az: +az, el: +(o.el || 10), jogo: o.lente === 'jogo', alvo: alvoDe(o.alvo || '0,-0.15,0.95'), alt: +(o.alt || 2.3) })), azs.length, W, H, +(o.zoom || 1), false]), f); fsz.push(f); }
  execFileSync('python3', ['-c', `import sys
from PIL import Image
q=[Image.open(f).convert('RGB') for f in sys.argv[3:]]
m=Image.new('RGB',(q[0].width,q[0].height*3))
for i,k in enumerate((0,len(q)//2,len(q)-1)): m.paste(q[k],(0,i*q[0].height))
b=m.quantize(200,method=Image.Quantize.MEDIANCUT)
q=[f.quantize(palette=b,dither=Image.Dither.NONE) for f in q]
d=[[30,30,40][i%3]*int(sys.argv[2]) for i in range(len(q))]
q[0].save(sys.argv[1],save_all=True,append_images=q[1:],duration=d,loop=0,optimize=True)`, saida, o.acao === 'talk' ? '1' : '2', ...fsz]);
  fs.rmSync(tmp, { recursive: true });
}
const FIM = { 'aldara-tourem': [121, 46, '1,30,72', '6,12,18,27', '30,72'], 'telo-alvao': [91, 45, '1,18,62', '6,10,20,34', '18,62'], 'rui-fragoso': [106, 43, '1,45,88', '8,14,20,27', '88,45'] };
(async () => {
  const [,, modo, glb, saida, ...resto] = process.argv;
  if (modo === 'tudo') {
    const [pasta, nome] = resto, [ti, tt, qi, qt, qx] = FIM[nome];
    await sessao(path.resolve(glb), async (p, ac) => { for (const [a, fim] of [['idle-loop', ti], ['talk', tt]]) {
      await gif(p, ac, path.join(pasta, `${nome}_${a}_alto.gif`), { acao: a, fim, el: 42, lente: 'jogo', lado: '190x210', alt: 2.31, zoom: 2, az: '0,45,90,180', alvo: '0,-0.1,0.85' }); }
      await folha(p, path.join(pasta, `${nome}_parado_alto.png`), { cenas: `idle-loop:${qx}`, az: '0,45,90,180', el: 42, lente: 'jogo', lado: '190x210', alt: 2.31, zoom: 3, col: 4, alvo: '0,-0.1,0.85' }); });
    await sessao(path.resolve(saida), async (p, ac) => {
      for (const [a, fim] of [['idle-loop', ti], ['talk', tt]]) await gif(p, ac, path.join(pasta, `${nome}_${a}.gif`), { acao: a, fim, lado: '440x500', az: nome === 'rui-fragoso' && a === 'talk' ? '340' : '45' });
      await folha(p, path.join(pasta, `${nome}_folha.png`), { cenas: `idle-loop:${qi};talk:${qt}`, az: '0,45,90,180', lado: '400x470', alt: 2.25, el: 12 }); });
    return;
  }
  const o = Object.fromEntries(resto.map(x => x.split('=')));
  await sessao(path.resolve(glb), (p, ac) => modo === 'gif' ? gif(p, ac, saida, o) : folha(p, saida, o));
})().catch(e => { console.error(e); process.exit(1); });
