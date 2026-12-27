// Folhas de quadros e GIFs da Besta do Ossário num Chrome sem janela (three.js), direto do .glb com as ações.
//   THREE_DIR=<pasta do pacote three> NODE_PATH=<onde está o playwright> node previa.js folha <arquivo.glb> <saida.jpg> [opções]
//   ... node previa.js gif <arquivo.glb> <saida.gif> [opções]
// opções: cenas=stomp-loop:1,4,16;death:20 (uma linha por vista e ação)  vistas=20/42,200/42,90/8 (azimute/altura; 0 = de frente, 90 = da esquerda dela)
//         lado=300x280  col=8  alvo=x,y,z (Blender)  alt=5.6 (metros de alto no alvo; lente do jogo: 32 graus, a 14 m)  passo=2 (gif: de quantos em quantos quadros)
//         anda=1.6 (o chão corre para trás a esta velocidade)  nota=nao
const http = require('http'), fs = require('fs'), os = require('os'), path = require('path'), { execFileSync } = require('child_process');
const { chromium } = require('playwright');
const HTML = `<!doctype html><meta charset="utf-8"><title>carregando</title><body style="margin:0;background:#222">
<script type="importmap">{"imports":{"three":"/three/build/three.module.js","three/addons/":"/three/examples/jsm/"}}</script>
<script type="module">
import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
const r = new THREE.WebGLRenderer({antialias: true, preserveDrawingBuffer: true}); document.body.appendChild(r.domElement);
r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap; r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = .95;
const s = new THREE.Scene(); s.background = new THREE.Color(0x1b2029);
s.environment = new THREE.PMREMGenerator(r).fromScene(new RoomEnvironment(), .04).texture; s.environmentIntensity = .22;
const luz = new THREE.Group(); s.add(luz); luz.add(new THREE.HemisphereLight(0xbfd0ff, 0x2a2420, .55));
const sol = new THREE.DirectionalLight(0xfff0dc, 3.0); sol.position.set(-4, 8, 5); sol.castShadow = true; sol.shadow.mapSize.set(2048, 2048);
Object.assign(sol.shadow.camera, {left: -5, right: 5, top: 5, bottom: -5, near: .5, far: 22}); sol.shadow.bias = -.0015; sol.shadow.normalBias = .01; luz.add(sol); luz.add(sol.target);
const contra = new THREE.DirectionalLight(0xbcd0ff, 1.5); contra.position.set(5, 4, -6); luz.add(contra); luz.add(contra.target);
const xad = document.createElement('canvas'); xad.width = xad.height = 128; const g2 = xad.getContext('2d');
g2.fillStyle = '#4a443d'; g2.fillRect(0, 0, 128, 128); g2.fillStyle = '#413b35'; g2.fillRect(0, 0, 64, 64); g2.fillRect(64, 64, 64, 64);
const tx = new THREE.CanvasTexture(xad); tx.wrapS = tx.wrapT = THREE.RepeatWrapping; tx.repeat.set(12, 12); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 8;
const chao = new THREE.Mesh(new THREE.PlaneGeometry(24, 24), new THREE.MeshStandardMaterial({map: tx, roughness: 1})); chao.rotation.x = -Math.PI / 2; chao.receiveShadow = true; s.add(chao);
const clips = {}; let cena, mx; const V = new THREE.Vector3();
window.abre = async () => { const g = await new GLTFLoader().loadAsync('/m.glb'); cena = g.scene; s.add(cena);
  cena.traverse(x => { if (x.isMesh) { x.castShadow = x.receiveShadow = true; x.frustumCulled = false; } });
  for (const a of g.animations) clips[a.name] = a; mx = new THREE.AnimationMixer(cena); return g.animations.map(a => [a.name, a.duration, a.tracks.length]); };
window.foto = v => {
  mx.stopAllAction(); const a = mx.clipAction(clips[v.acao]); a.setLoop(THREE.LoopOnce); a.clampWhenFinished = true; a.reset().play(); mx.setTime(Math.min(v.t, clips[v.acao].duration)); cena.updateMatrixWorld(true);
  tx.offset.y = (v.anda || 0) * v.t / 2;                                        // 24 m = 12 voltas
  const c = new THREE.Vector3(v.alvo[0], v.alvo[2], -v.alvo[1]), A = v.az * Math.PI / 180, B = v.el * Math.PI / 180; V.set(Math.sin(A) * Math.cos(B), Math.sin(B), Math.cos(A) * Math.cos(B));
  luz.rotation.y = A; const cam = new THREE.PerspectiveCamera(32, v.W / v.H, .5, 80); cam.zoom = 28 * Math.tan(Math.PI * 16 / 180) / v.alt; cam.updateProjectionMatrix();
  cam.position.copy(c).addScaledVector(V, 14); cam.lookAt(c); r.setSize(v.W, v.H); r.render(s, cam); };
window.folha = (vs, col, W, H) => {
  const f = document.createElement('canvas'); f.width = W * col; f.height = H * Math.ceil(vs.length / col); const g = f.getContext('2d'); g.font = 'bold 15px sans-serif';
  vs.forEach((v, i) => { foto({...v, W, H}); const x = i % col * W, y = Math.floor(i / col) * H; g.drawImage(r.domElement, x, y, W, H); if (v.nota) { g.fillStyle = '#ffd'; g.fillText(v.nota, x + 6, y + 18); } });
  return f.toDataURL('image/png'); };
document.title = 'ok';
</script>`;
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
    return await faz(p, await p.evaluate(() => window.abre()));
  } finally { await b.close(); srv.close(); }
}
const PY = `import sys
from PIL import Image
modo,sai,d=sys.argv[1:4]
q=[Image.open(f).convert('RGB') for f in sys.argv[4:]]
if modo=='folha':
    O=Image.new('RGB',(q[0].width,sum(i.height for i in q)));y=0
    for i in q: O.paste(i,(0,y)); y+=i.height
    O.save(sai,quality=86)
else:
    m=Image.new('RGB',(q[0].width,q[0].height*4))
    for i in range(4): m.paste(q[i*(len(q)-1)//3],(0,i*q[0].height))
    b=m.quantize(160,method=Image.Quantize.MEDIANCUT)
    q=[f.quantize(palette=b,dither=Image.Dither.NONE) for f in q]
    q[0].save(sai,save_all=True,append_images=q[1:],duration=[int(x) for x in d.split(',')],loop=0,optimize=True)`;
(async () => {
  const [,, modo, glb, saida, ...resto] = process.argv, o = Object.fromEntries(resto.map(x => [x.slice(0, x.indexOf('=')), x.slice(x.indexOf('=') + 1)]));
  const [W, H] = (o.lado || '300x280').split('x').map(Number), alvo = (o.alvo || '0,-0.3,1.8').split(',').map(Number);
  await sessao(path.resolve(glb), async (p, ac) => {
    if (modo === 'lista') return console.log(JSON.stringify(ac));
    const vistas = (o.vistas || '20/42').split(',').map(x => x.split('/').map(Number)), linhas = [], tempos = [];
    const v = (a, q, [az, el]) => ({ acao: a, t: (q - 1) / 30, az, el, alvo, alt: +(o.alt || 5.6), anda: +(o.anda || 0), nota: o.nota === 'nao' ? '' : `${a} ${q}` });
    if (modo === 'folha') { const col = +(o.col || 8); for (const vi of vistas) for (const c of o.cenas.split(';')) { const [a, qs] = c.split(':'), l = qs.split(',').map(q => v(a, +q, vi)); for (let i = 0; i < l.length; i += col) linhas.push([l.slice(i, i + col), col]); } }
    else { const d = +(o.passo || 2); for (const c of o.cenas.split(';')) { const [a, x] = c.split(':'), [de, ate] = x.split('-').map(Number); for (let q = de; q <= ate; q += d) { linhas.push([vistas.map(vi => v(a, q, vi)), vistas.length]); tempos.push(q + d > ate && o.fim ? +o.fim : Math.round(100 * q / 30) * 10 - Math.round(100 * (q - d) / 30) * 10); } } }
    const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'previa-')), fs_ = [];
    for (const [i, [l, col]] of linhas.entries()) { const f = path.join(tmp, String(i).padStart(4, '0') + '.png'); const u = await p.evaluate(a => window.folha(...a), [l, col, W, H]); fs.writeFileSync(f, Buffer.from(u.split(',')[1], 'base64')); fs_.push(f); }
    execFileSync('python3', ['-c', PY, modo, saida, tempos.join(',') || '0', ...fs_], { maxBuffer: 1e8 }); fs.rmSync(tmp, { recursive: true });
  });
})().catch(e => { console.error(e); process.exit(1); });
