// Folhas de quadros e GIFs do Cavaleiro da Morte num Chrome sem janela (three.js): o .glb vestido, as ações de outro .glb e uma espada
// de prova feita aqui, pelas medidas de conceitos/armas.py (não é a arma do jogo).
//   THREE_DIR=<pasta do pacote three> NODE_PATH=<onde está o playwright> node previa.js folha <corpo.glb> <acoes.glb> <saida.jpg> [opções]
//   ... node previa.js gif <corpo.glb> <acoes.glb> <saida.gif> [opções]
// opções: cenas=attack_1:1,4,8.5;death:20 (uma linha por vista e ação; quadros podem ser fracionários)   vistas=0/42,45/10 (azimute/altura; 0 = de frente,
//         90 = da esquerda dele)  lado=300x320  col=8  alvo=x,y,z (Blender) ou osso (Head, RightForeArm...)  alt=2.7 (metros de alto; lente do jogo: 32 graus a 14 m)
//         passo=1 (gif)  anda=0.6 (o chão corre)  fim=600 (ms no último quadro)  depois=idle-loop:12 (gif: quadros desta ação no fim)  arma=nao  nota=nao  legenda=...
const http = require('http'), fs = require('fs'), os = require('os'), path = require('path'), { execFileSync } = require('child_process');
const { chromium } = require('playwright');
const HTML = `<!doctype html><meta charset="utf-8"><title>carregando</title><body style="margin:0;background:#222">
<script type="importmap">{"imports":{"three":"/three/build/three.module.js","three/addons/":"/three/examples/jsm/"}}</script>
<script type="module">
import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
const r = new THREE.WebGLRenderer({antialias: true, preserveDrawingBuffer: true}); document.body.appendChild(r.domElement);
r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap; r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 1.05;
const s = new THREE.Scene(); s.background = new THREE.Color(0x20252e);
s.environment = new THREE.PMREMGenerator(r).fromScene(new RoomEnvironment(), .04).texture; s.environmentIntensity = .5;
const luz = new THREE.Group(); s.add(luz); luz.add(new THREE.HemisphereLight(0xbfd0ff, 0x4a4038, 1.1));
const sol = new THREE.DirectionalLight(0xfff0dc, 3.2); sol.position.set(-3, 6, 4); sol.castShadow = true; sol.shadow.mapSize.set(2048, 2048);
Object.assign(sol.shadow.camera, {left: -2.6, right: 2.6, top: 2.6, bottom: -2.6, near: .5, far: 16}); sol.shadow.bias = -.0008; sol.shadow.normalBias = .006; luz.add(sol); luz.add(sol.target);
const contra = new THREE.DirectionalLight(0xbcd0ff, 2.0); contra.position.set(4, 3, -5); luz.add(contra); luz.add(contra.target);
const xad = document.createElement('canvas'); xad.width = xad.height = 128; const g2 = xad.getContext('2d');
g2.fillStyle = '#5c564d'; g2.fillRect(0, 0, 128, 128); g2.fillStyle = '#524c44'; g2.fillRect(0, 0, 64, 64); g2.fillRect(64, 64, 64, 64);
const tx = new THREE.CanvasTexture(xad); tx.wrapS = tx.wrapT = THREE.RepeatWrapping; tx.repeat.set(20, 20); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 8;
const chao = new THREE.Mesh(new THREE.PlaneGeometry(20, 20), new THREE.MeshStandardMaterial({map: tx, roughness: 1})); chao.rotation.x = -Math.PI / 2; chao.receiveShadow = true; s.add(chao);
const clips = {}, osso = {}; let cena, mx; const V = new THREE.Vector3();
function espada() {
  const g = new THREE.Group(), M = (c, m, a) => new THREE.MeshStandardMaterial({color: c, metalness: m, roughness: a}), poe = (geo, m, x = 0, y = 0, z = 0) => { const q = new THREE.Mesh(geo, m); q.position.set(x, y, z); q.castShadow = q.receiveShadow = true; g.add(q); return q; };
  const f = new THREE.Shape(); [[-.026, .08], [-.046, .104], [-.045, .25], [-.042, .6], [-.0385, .84], [-.030, .905], [-.017, .95], [0, .985], [.017, .95], [.030, .905], [.0385, .84], [.042, .6], [.045, .25], [.046, .104], [.026, .08]].forEach(([x, y], i) => i ? f.lineTo(x, y) : f.moveTo(x, y));
  const l = new THREE.ExtrudeGeometry(f, {depth: .004, bevelEnabled: true, bevelThickness: .0045, bevelSize: .0001, bevelSegments: 1}); l.translate(0, 0, -.002); l.rotateX(Math.PI / 2); l.scale(1, 1, 1);   // Y do desenho -> +Z da arma
  poe(l, M(0xc9d2da, .55, .35));
  const vao = new THREE.BoxGeometry(.030, .0138, .42); poe(vao, M(0x23262b, .5, .6), 0, 0, .33);
  const c = new THREE.CatmullRomCurve3([[-.064, .252], [-.086, .214], [-.092, .17], [-.078, .126], [-.044, .098], [0, .088], [.044, .098], [.078, .126], [.092, .17], [.086, .214], [.064, .252]].map(([x, z]) => new THREE.Vector3(x, 0, z)));
  poe(new THREE.TubeGeometry(c, 40, .017, 8), M(0x2c3036, .6, .5));
  const cab = new THREE.CylinderGeometry(.019, .019, .15, 14); cab.rotateX(Math.PI / 2); poe(cab, M(0x4a3626, 0, .8), 0, 0, .0);
  const po = new THREE.CylinderGeometry(.021, .033, .062, 14); po.rotateX(Math.PI / 2); poe(po, M(0x2c3036, .6, .5), 0, 0, -.107);
  return g;
}
window.abre = async arma => { const L = new GLTFLoader(), g = await L.loadAsync('/m.glb'); cena = g.scene; s.add(cena);
  cena.traverse(x => { if (x.isMesh) { x.castShadow = x.receiveShadow = true; x.frustumCulled = false; } if (x.isBone) osso[x.name.replace('mixamorig', '')] = x; });
  for (const a of (await L.loadAsync('/a.glb')).animations) clips[a.name] = a; mx = new THREE.AnimationMixer(cena);
  if (arma) { const e = espada(), k = new THREE.Group(); k.add(e); e.rotation.z = Math.PI / 2; k.position.set(-.048, .080, 0); osso.RightHand.add(k); }   // gume (X da arma) para os nós dos dedos
  return Object.values(clips).map(a => [a.name, a.duration, a.tracks.length]); };
window.foto = v => {
  mx.stopAllAction(); const a = mx.clipAction(clips[v.acao]); a.setLoop(THREE.LoopOnce); a.clampWhenFinished = true; a.reset().play(); mx.setTime(Math.min(v.t, clips[v.acao].duration)); cena.updateMatrixWorld(true);
  tx.offset.y = (v.anda || 0) * v.t;                                            // 20 m = 20 voltas
  const c = typeof v.alvo === 'string' ? osso[v.alvo].getWorldPosition(new THREE.Vector3()) : new THREE.Vector3(v.alvo[0], v.alvo[2], -v.alvo[1]), A = v.az * Math.PI / 180, B = v.el * Math.PI / 180; V.set(Math.sin(A) * Math.cos(B), Math.sin(B), Math.cos(A) * Math.cos(B));
  luz.rotation.y = A; const cam = new THREE.PerspectiveCamera(32, v.W / v.H, .5, 60); cam.zoom = 28 * Math.tan(Math.PI * 16 / 180) / v.alt; cam.updateProjectionMatrix();
  cam.position.copy(c).addScaledVector(V, 14); cam.lookAt(c); r.setSize(v.W, v.H); r.render(s, cam); };
window.folha = (vs, col, W, H) => {
  const f = document.createElement('canvas'); f.width = W * col; f.height = H * Math.ceil(vs.length / col); const g = f.getContext('2d'); g.font = 'bold 15px sans-serif';
  vs.forEach((v, i) => { foto({...v, W, H}); const x = i % col * W, y = Math.floor(i / col) * H; g.drawImage(r.domElement, x, y, W, H); if (v.nota) { g.fillStyle = '#ffd'; g.fillText(v.nota, x + 6, y + 18); } });
  return f.toDataURL('image/png'); };
document.title = 'ok';
</script>`;
async function sessao(glb, acoes, arma, faz) {
  const srv = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]);
    if (u === '/') { r.writeHead(200, { 'Content-Type': 'text/html' }); return r.end(HTML); }
    const f = u === '/m.glb' ? glb : u === '/a.glb' ? acoes : u.startsWith('/three/') ? path.join(process.env.THREE_DIR, u.slice(7)) : null;
    if (!f || !fs.existsSync(f)) { r.writeHead(404); return r.end(); }
    r.writeHead(200, { 'Content-Type': f.endsWith('.js') ? 'text/javascript' : 'application/octet-stream' }); fs.createReadStream(f).pipe(r); });
  await new Promise(k => srv.listen(0, '127.0.0.1', k));
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  try { const p = await b.newPage(); p.on('pageerror', e => console.log('ERRO', e.message));
    await p.goto(`http://127.0.0.1:${srv.address().port}/`); await p.waitForFunction(() => document.title === 'ok', null, { timeout: 60000 });
    return await faz(p, await p.evaluate(a => window.abre(a), arma));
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
    b=m.quantize(128,method=Image.Quantize.MEDIANCUT)
    q=[f.quantize(palette=b,dither=Image.Dither.NONE) for f in q]
    q[0].save(sai,save_all=True,append_images=q[1:],duration=[int(x) for x in d.split(',')],loop=0,optimize=True)`;
(async () => {
  const [,, modo, glb, acoes, saida, ...resto] = process.argv, o = Object.fromEntries(resto.map(x => [x.slice(0, x.indexOf('=')), x.slice(x.indexOf('=') + 1)]));
  const [W, H] = (o.lado || '300x320').split('x').map(Number), al = o.alvo || '0,0,0.98', alvo = /[a-z]/i.test(al) ? al : al.split(',').map(Number);
  await sessao(path.resolve(glb), path.resolve(acoes), o.arma !== 'nao', async (p, ac) => {
    if (modo === 'lista') return console.log(JSON.stringify(ac));
    const vistas = (o.vistas || '45/42').split(',').map(x => x.split('/').map(Number)), linhas = [], tempos = [];
    const v = (a, q, [az, el]) => ({ acao: a, t: (q - 1) / 30, az, el, alvo, alt: +(o.alt || 2.7), anda: +(o.anda || 0), nota: o.nota === 'nao' ? '' : `${a} ${q}` });
    if (modo === 'folha') { const col = +(o.col || 8); for (const c of o.cenas.split(';')) for (const vi of vistas) { const [a, qs] = c.split(':'), l = qs.split(',').map(q => v(a, +q, vi)); for (let i = 0; i < l.length; i += col) linhas.push([l.slice(i, i + col), col]); } }
    else { const d = +(o.passo || 1), Q = []; for (const c of [...o.cenas.split(';'), ...(o.depois ? [o.depois] : [])]) { const [a, x] = c.split(':'), [de, ate] = x.includes('-') ? x.split('-').map(Number) : [2, +x]; for (let q = de; q <= ate; q += d) Q.push([a, q]); }
      Q.forEach(([a, q], i) => { linhas.push([vistas.map(vi => v(a, q, vi)), vistas.length]); tempos.push(i === Q.length - 1 && o.fim ? +o.fim : Math.round(10 * (i + 1) * d / 3) * 10 - Math.round(10 * i * d / 3) * 10); }); }
    const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'previa-')), fs_ = [];
    for (const [i, [l, col]] of linhas.entries()) { const f = path.join(tmp, String(i).padStart(4, '0') + '.png'); const u = await p.evaluate(a => window.folha(...a), [l, col, W, H]); fs.writeFileSync(f, Buffer.from(u.split(',')[1], 'base64')); fs_.push(f); }
    execFileSync('python3', ['-c', PY, modo, saida, tempos.join(',') || '0', ...fs_], { maxBuffer: 1e8 }); fs.rmSync(tmp, { recursive: true });
  });
})().catch(e => { console.error(e); process.exit(1); });
