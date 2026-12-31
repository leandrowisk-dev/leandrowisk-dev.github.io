// Folhas de quadros e GIFs da Bruxa do Fogo num Chrome sem janela (three.js): o .glb vestido, as ações de outro .glb e um fogo de prova
// (chama da mão, fogo dos pés, pegadas, brasa) guiado por acoes/bruxa_efeitos.json, com os encaixes da secção 8 do design.
//   THREE_DIR=<pasta do pacote three> NODE_PATH=<onde está o playwright> node previa.js folha <corpo.glb> <acoes.glb> <saida.jpg> [opções]
//   ... node previa.js gif <corpo.glb> <acoes.glb> <saida.gif> [opções]
//   ... node previa.js quadros <corpo.glb> <acoes.glb> <pasta> [opções do gif]                                        (um .png por quadro)
// opções: cenas=attack_1:1,4,8.5;death:20 (uma linha por vista e ação; quadros podem ser fracionários)   vistas=0/42,45/10 (azimute/altura; 0 = de frente,
//         90 = da esquerda dela)  lado=300x320  col=8  alvo=x,y,z (Blender) ou osso (Head, RightForeArm...)  alt=2.7 (metros de alto; lente do jogo: 32 graus a 14 m)
//         passo=1 (gif)  fim=600 (ms no último quadro)  depois=idle-loop:12 (gif: quadros desta ação no fim)  arma=varinha|orbe|livro|cajado (a de cada ação sai do nome; com `hit`, `dash` ou `death` diz-se aqui)  fogo=nao  nota=nao  plano=1 (todas as vistas de seguida, `col` por linha)  efeitos=<outro .json>  poste=x,y (um poste a fazer de alvo)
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
const s = new THREE.Scene(); s.background = new THREE.Color(0x171b22);
s.environment = new THREE.PMREMGenerator(r).fromScene(new RoomEnvironment(), .04).texture; s.environmentIntensity = .42;
const luz = new THREE.Group(); s.add(luz); luz.add(new THREE.HemisphereLight(0xbfd0ff, 0x4a4038, .8));
const sol = new THREE.DirectionalLight(0xfff0dc, 2.7); sol.position.set(-3, 6, 4); sol.castShadow = true; sol.shadow.mapSize.set(2048, 2048);
Object.assign(sol.shadow.camera, {left: -2.6, right: 2.6, top: 2.6, bottom: -2.6, near: .5, far: 16}); sol.shadow.bias = -.0008; sol.shadow.normalBias = .006; luz.add(sol); luz.add(sol.target);
const contra = new THREE.DirectionalLight(0xbcd0ff, 2.0); contra.position.set(4, 3, -5); luz.add(contra); luz.add(contra.target);
const xad = document.createElement('canvas'); xad.width = xad.height = 128; const g2 = xad.getContext('2d');
g2.fillStyle = '#4a4540'; g2.fillRect(0, 0, 128, 128); g2.fillStyle = '#413c37'; g2.fillRect(0, 0, 64, 64); g2.fillRect(64, 64, 64, 64);
const tx = new THREE.CanvasTexture(xad); tx.wrapS = tx.wrapT = THREE.RepeatWrapping; tx.repeat.set(20, 20); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 8;
const chao = new THREE.Mesh(new THREE.PlaneGeometry(20, 20), new THREE.MeshStandardMaterial({map: tx, roughness: 1})); chao.rotation.x = -Math.PI / 2; chao.receiveShadow = true; s.add(chao);
const clips = {}, osso = {}; let cena, mx; const V = new THREE.Vector3();
let FX = {}, mats = [], usa = true;
// fogo de prova: folhas viradas para a câmera, com ruído a subir
const FV = 'varying vec2 u0; void main(){ u0 = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }';
const FF = \`varying vec2 u0; uniform float t, k, sem, tomba; float h(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5); }
float n(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h(i), h(i + vec2(1, 0)), f.x), mix(h(i + vec2(0, 1)), h(i + vec2(1, 1)), f.x), f.y); }
void main(){ vec2 u = u0; float y = u.y; float f = t * 1.7;
 float g1 = n(vec2(u.x * 2.2 + sem, y * 2.0 - f)), g2 = n(vec2(u.x * 5. - sem, y * 4.4 - f * 1.9)), g3 = n(vec2(u.x * 11. + sem, y * 8. - f * 3.1)); float x = (u.x - .5) * 2. + tomba * y * y + (g1 - .5) * 1.7 * y + (g2 - .5) * .7 * y;
 float larg = .20 + .46 * sin(3.1416 * pow(clamp(y * .92 + .10, 0., 1.), .62)); float c = 1. - abs(x) / larg; c -= (g2 * .75 + g3 * .55 + .1) * (y * 1.55 + .05); c = c * smoothstep(-.02, .10, y) - smoothstep(.75, 1., y) * .5;
 float a = smoothstep(.0, .16, c) * k; vec3 cor = mix(vec3(.45, .03, .003), vec3(.95, .20, .01), smoothstep(.0, .22, c)); cor = mix(cor, vec3(1., .42, .035), smoothstep(.22, .55, c)); cor = mix(cor, vec3(1., .66, .16), smoothstep(.6, 1., c));
 gl_FragColor = vec4(cor * a * 1.25, a * .8);
#include <tonemapping_fragment>
#include <colorspace_fragment>
 }\`;
const fogo = new THREE.Group(); s.add(fogo); const luzes = [new THREE.PointLight(0xff9a3c, 0, 2.4, 1.6), new THREE.PointLight(0xff9a3c, 0, 1.3, 1.6)]; luzes.forEach(l => s.add(l));
const lab = (K, t) => { if (!K || !K.length) return 1; if (t <= K[0][0]) return K[0][1]; for (let i = 1; i < K.length; i++) if (t <= K[i][0]) return K[i - 1][1] + (K[i][1] - K[i - 1][1]) * (t - K[i - 1][0]) / Math.max(1e-6, K[i][0] - K[i - 1][0]); return K[K.length - 1][1]; };
function chama(p, alto, larg, k, tempo, sem, cam, tomba = 0) { if (k <= .02 || larg <= .001 || alto <= .01) return;
  const m = new THREE.ShaderMaterial({vertexShader: FV, fragmentShader: FF, transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, uniforms: {t: {value: tempo}, k: {value: Math.min(1, k)}, sem: {value: sem}, tomba: {value: tomba}}});
  const g = new THREE.PlaneGeometry(larg, alto); g.translate(0, alto * .46, 0); const o = new THREE.Mesh(g, m); o.position.copy(p); o.rotation.y = Math.atan2(cam.position.x - p.x, cam.position.z - p.z); o.scale.y = 1; o.renderOrder = 5; fogo.add(o); }
function marca(p, rumo, vida) { const m = new THREE.MeshBasicMaterial({color: new THREE.Color(0x6e1504).multiplyScalar(.2 + .8 * vida), transparent: true, opacity: .6 * Math.min(1, vida * 2), depthWrite: false}); const g = new THREE.CircleGeometry(.5, 20); g.scale(.09, .26, 1);
  for (const [mm, e, y] of [[new THREE.MeshBasicMaterial({color: 0x0b0806, transparent: true, opacity: .55 * Math.min(1, vida * 3), depthWrite: false}), 1.45, .002], [m, 1, .004]]) { const o = new THREE.Mesh(g, mm); o.rotation.set(-Math.PI / 2, 0, rumo); o.scale.setScalar(e); o.position.set(p.x, y, p.z); fogo.add(o); } }
window.abre = async fx => { const L = new GLTFLoader(), g = await L.loadAsync('/m.glb'); cena = g.scene; s.add(cena); FX = fx; usa = !!fx;
  cena.traverse(x => { if (x.isMesh) { x.castShadow = x.receiveShadow = true; x.frustumCulled = false; mats.push(x.material); x.material.userData.e0 = x.material.emissiveIntensity; } if (x.isBone) osso[x.name.replace('mixamorig', '')] = x; });
  for (const a of (await L.loadAsync('/a.glb')).animations) clips[a.name] = a; mx = new THREE.AnimationMixer(cena);
  return Object.values(clips).map(a => [a.name, a.duration, a.tracks.length]); };
// a arma: filha do osso, com o encaixe de armas.json; o orbe anda no mundo, pela palma ou pela curva da ação
const armas = {}; let AJ = null; window.arma = async (nome, aj) => { AJ = aj; const g = (await new GLTFLoader().loadAsync('/arma/' + nome + '.glb')).scene; g.traverse(x => { if (x.isMesh) { x.castShadow = true; x.frustumCulled = false; mats.push(x.material); x.material.userData.e0 = x.material.emissiveIntensity; } }); g.visible = false; s.add(g); armas[nome] = g; };
const qual = v => v.arma || (/2h|staff/.test(v.acao) ? 'cajado' : /book/.test(v.acao) ? 'livro' : /orb/.test(v.acao) ? 'orbe' : /wand/.test(v.acao) ? 'varinha' : '');
const curva = (K, t) => { let i = 1; while (i < K.length - 1 && K[i][0] < t) i++; const a = K[i - 1], b = K[i], f = Math.max(0, Math.min(1, (t - a[0]) / (b[0] - a[0]))); const p = new THREE.Vector3(a[1], a[3], -a[2]).lerp(new THREE.Vector3(b[1], b[3], -b[2]), f); const q = a.length > 4 ? new THREE.Quaternion(...a.slice(4)).slerp(new THREE.Quaternion(...b.slice(4)), f) : null; return [p, q]; };
function poeArma(v) { for (const g of Object.values(armas)) g.visible = false; const n = qual(v), g = armas[n]; if (!g) return null; const e = AJ.armas[n].encaixe, F = (FX || {})[v.acao] || {}, o = osso[e.osso.replace('mixamorig:', '')], p = o.localToWorld(new THREE.Vector3(...e.posicao)); g.visible = true;
  const L = F.larga && F.larga[n] ? F.larga[n] : F.larga && F.larga.curva ? F.larga : null;
  if (n === 'orbe') { g.position.copy(F.orbe ? curva(F.orbe.centro, v.t)[0] : p.add(new THREE.Vector3(...e.flutua.acima))); g.rotation.set(0, v.t * 2, 0); }
  else if (L && v.t >= L.curva[0][0]) { const [a, q] = curva(L.curva, v.t); g.position.copy(a); g.quaternion.copy(q); }
  else { g.position.copy(p); g.quaternion.copy(o.getWorldQuaternion(new THREE.Quaternion())).multiply(new THREE.Quaternion(...e.rotacao)); }
  g.updateMatrixWorld(true); const c = AJ.armas[n].chama; return { n, c, p: g.localToWorld(c.eixo === '+Z' ? new THREE.Vector3(c.x || 0, c.y || 0, c.metros) : new THREE.Vector3(0, c.metros, 0)) }; }
const poe = (n, t) => { mx.stopAllAction(); const a = mx.clipAction(clips[n]); a.setLoop(THREE.LoopOnce); a.clampWhenFinished = true; a.reset().play(); mx.setTime(Math.max(0, Math.min(t, clips[n].duration))); cena.updateMatrixWorld(true); };
const local = (o, x, y, z) => osso[o].localToWorld(new THREE.Vector3(x, y, z));
function acende(v, cam) {
  fogo.clear(); luzes.forEach(l => l.intensity = 0); const F = (FX || {})[v.acao] || {}, t = v.t, T = v.relogio ?? t; mats.forEach(m => m.emissiveIntensity = m.userData.e0 * lab(F.emissao, t)); if (!usa) return;
  const marcas = [], dur = clips[v.acao].duration, vel = F.vel || 0, ciclo = v.acao.endsWith('-loop');
  for (const [te, l] of F.passos || []) for (let c = 0; c < (ciclo ? 4 : 1); c++) { const idade = t - te + c * dur; if (idade < 0 || idade > 2.4) continue; poe(v.acao, te); const o = l === 'E' ? 'LeftFoot' : 'RightFoot', p = local(o, 0, 0, 0), q = local(l === 'E' ? 'LeftToeBase' : 'RightToeBase', 0, 0, 0); const d = q.clone().sub(p); d.y = 0; d.normalize(); const m = p.clone().addScaledVector(d, .055); m.z -= vel * idade; marcas.push([m, Math.atan2(-d.x, -d.z), idade, te * 7 + c]); }
  poe(v.acao, t);
  for (const [m, r, i, se] of marcas) { marca(m, r, Math.max(0, 1 - i / 2.4)); const a = .20 * Math.max(0, 1 - i / 1.6); m.y = .004; chama(m, a * 1.7, .30, a * 9, T, se, cam); }
  const W = poeArma(v); if (W) { const k = lab(F.arma, t); if (k > 0) { chama(W.p, W.c.altura * 1.5 * k, W.c.largura * 2.2, Math.min(1, k * 2.5), T, 5, cam); if (W.n !== 'varinha') { luzes[0].position.copy(W.p).y += .1; luzes[0].intensity = 2 * W.c.forca * k; } } }
  const km = W && !F.mao && /varinha|cajado|orbe/.test(W.n) ? 0 : lab(F.mao, t); if (km > 0) { const p = local('RightHand', -.045, .095, 0); chama(p, .62 * km, .34 * Math.min(1.15, .45 + .55 * km), Math.min(1, km * 2.5), T, 3, cam); luzes[0].position.copy(p).y += .15; luzes[0].intensity = 1.6 * km; }
  const kp = lab(F.pes, t); if (kp > 0) for (const l of ['Left', 'Right']) { const p = local(l + 'Foot', 0, 0, 0), q = local(l + 'ToeBase', 0, 0, 0), d = p.clone().sub(q).setY(0).normalize(); const alto = p.y > .125 ? .27 : .17; p.addScaledVector(d, .06); p.y = Math.max(.004, p.y - .09); chama(p, alto * 1.5 * kp, .27, 1, T, l === 'Left' ? 11 : 17, cam); const p2 = p.clone().addScaledVector(d, .07); chama(p2, alto * 1.1 * kp, .24, .9, T, l === 'Left' ? 23 : 29, cam); luzes[1].position.copy(p).y = .2; luzes[1].intensity = .5 * kp; }
  for (const b of F.bolas || []) { const i = t - b.t; if (i < 0 || i > .5) continue; poe(v.acao, b.t); const p = local('RightHand', -.045, .12, 0); poe(v.acao, t); p.addScaledVector(new THREE.Vector3(b.dir[0], b.dir[2], -b.dir[1]), i * b.vel); for (let j = 0; j < 4; j++) { const q = p.clone().addScaledVector(new THREE.Vector3(b.dir[0], b.dir[2], -b.dir[1]), -.11 * j); q.y -= .13; chama(q, .52 - .07 * j, .50 - .06 * j, 1 - .2 * j, T, j * 5, cam); } }
  for (const b of F.explosao ? [] : F.tiros || []) { const i = t - b.t; if (i < 0 || i > .5) continue; const p = new THREE.Vector3(b.em[0], b.em[2], -b.em[1]), d = new THREE.Vector3(b.dir[0], b.dir[2], -b.dir[1]), e = b.tamanho || .3; p.addScaledVector(d, i * b.vel); for (let j = 0; j < 4; j++) { const q = p.clone().addScaledVector(d, -.22 * e * j); q.y -= .3 * e; chama(q, e * (1.2 - .15 * j), e * (1.1 - .13 * j), 1 - .2 * j, T, j * 5, cam); } }
  for (const a of F.coluna || []) { const i = t - a.t; if (i < 0 || i > a.dura) continue; const f = i / a.dura, k = Math.min(1, i / .1) * Math.min(1, (1 - f) * 2.5); for (let j = 0; j < 7; j++) { const g = j / 7 * 6.283, r = j ? a.raio * .6 : 0; chama(new THREE.Vector3(a.em[0] + r * Math.cos(g), 0, -a.em[1] + r * Math.sin(g)), a.alto * 1.2 * k * (j ? .75 : 1), a.raio * 1.5, k, T, j * 3.1, cam); } }
  for (const a of F.onda || []) onda(a, (t - a.t) / a.dura, T); }
const RU = \`float h(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5); } float n(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h(i), h(i + vec2(1, 0)), f.x), mix(h(i + vec2(0, 1)), h(i + vec2(1, 1)), f.x), f.y); } float fb(vec2 p){ return n(p) * .55 + n(p * 2.1 + 7.) * .3 + n(p * 4.3 + 3.) * .15; }
vec3 lume(float c){ vec3 k = mix(vec3(.30, .012, .0), vec3(.95, .13, .004), smoothstep(0., .30, c)); k = mix(k, vec3(1.25, .42, .03), smoothstep(.28, .58, c)); k = mix(k, vec3(1.7, 1.05, .30), smoothstep(.58, .82, c)); return mix(k, vec3(2.6, 2.3, 1.6), smoothstep(.82, 1., c)); }\`;
const FIM = '\\n#include <tonemapping_fragment>\\n#include <colorspace_fragment>\\n}';
function quadro(geo, corpo, U, soma, ordem = 8, fundo = true) { const u = {}; for (const [k, x] of Object.entries(U)) u[k] = {value: x};
  const m = new THREE.ShaderMaterial({vertexShader: FV, fragmentShader: 'varying vec2 u0; uniform float t, k, f, sem;' + RU + corpo + FIM, transparent: true, depthWrite: false, depthTest: fundo, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: soma ? THREE.OneFactor : THREE.OneMinusSrcAlphaFactor, uniforms: u});
  const o = new THREE.Mesh(geo, m); o.renderOrder = ordem; o.frustumCulled = false; fogo.add(o); return o; }
const vira = (p, tam, cam) => { const g = new THREE.PlaneGeometry(tam, tam); g.applyQuaternion(cam.quaternion); g.translate(p.x, p.y, p.z); return g; };
function clarao(p, tam, k, cam, ordem = 7, fundo = true) { if (k > .01) quadro(vira(p, tam, cam), 'void main(){ float r = length(u0 - .5) * 2.; float a = pow(max(0., 1. - r), 2.2) * k; gl_FragColor = vec4(mix(vec3(1., .20, .01), vec3(1.5, .85, .30), pow(max(0., 1. - r), 5.)) * a, 0.);', {k}, true, ordem, fundo); }
function bolaDeFogo(p, tam, d, cauda, k, T, cam, perto) {
  const ver = cam.position.clone().sub(p).normalize(), lado = new THREE.Vector3().crossVectors(d, ver).normalize(), L = tam * .62, a = p.clone().addScaledVector(d, tam * .30), b = p.clone().addScaledVector(d, -cauda);
  if (cauda > .05) { const g = new THREE.BufferGeometry(), q = [a.clone().addScaledVector(lado, L), a.clone().addScaledVector(lado, -L), b.clone().addScaledVector(lado, L), b.clone().addScaledVector(lado, -L)];
    g.setAttribute('position', new THREE.Float32BufferAttribute(q.flatMap(v => [v.x, v.y, v.z]), 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute([0, 0, 1, 0, 0, 1, 1, 1], 2)); g.setIndex([0, 1, 2, 2, 1, 3]);
    quadro(g, 'void main(){ float y = u0.y, x = (u0.x - .5) * 2.; x += (fb(vec2(u0.x * 2. + sem, y * 3. - t * 5.)) - .5) * 1.1 * y; float l = .78 * pow(1. - y, .75) * smoothstep(-.02, .16, y + .04); float c = 1. - abs(x) / max(l, .001); c -= (fb(vec2(u0.x * 5., y * 6. - t * 9.)) - .25) * y * 1.5; float a = smoothstep(0., .22, c) * k * (1. - smoothstep(.7, 1., y)); gl_FragColor = vec4(lume(clamp(c * 1.05 - y * .45, 0., .97)) * a, a * .85);', {t: T, k, sem: 3}, false, 9, perto); }
  quadro(vira(p, tam * 1.9, cam), 'void main(){ vec2 v = (u0 - .5) * 2.; float g = atan(v.y, v.x), r = length(v); r += (fb(v * 2.6 + vec2(t * 3., sem)) - .5) * .30; float c = 1. - r / .62; float a = smoothstep(0., .14, c) * k; gl_FragColor = vec4(lume(clamp(c * 1.55 + .10, 0., .97)) * a, a);', {t: T, k, sem: 9}, false, 10, perto);
  clarao(p, tam * 2.7, .3 * k, cam, 11, perto); }
function estoura(p, raio, f, T, cam) { if (f < 0 || f >= 1) return; const abre = 1 - Math.pow(1 - Math.min(1, f * 2.6), 3), R = raio * (.35 + .65 * abre) * (1 + .12 * f);
  quadro(vira(p, R * 2.5, cam), 'void main(){ vec2 v = (u0 - .5) * 2.5; float r = length(v); float w = fb(v * 1.9 + vec2(sem, -t * .8)), w2 = fb(v * 4.6 - vec2(t * 1.1, sem)); r += (w - .5) * .55 + (w2 - .5) * .22; float c = 1. - r; float apaga = smoothstep(.30, 1., f); c -= apaga * (.10 + w2 * .95); float quente = mix(1.6, .72, smoothstep(0., .45, f)); float a = smoothstep(0., .10 + apaga * .25, c) * (1. - smoothstep(.62, 1., f)); gl_FragColor = vec4(lume(clamp(c * quente + .10 - apaga * .25, 0., 1.)) * a, a * (1. - .3 * apaga));', {t: T, f, sem: 21, k: 1}, false, 12, false);
  clarao(p, raio * 3.0, .34 * Math.pow(1 - f, 2.2), cam, 13, false);
  const g = new THREE.CircleGeometry(raio * (.7 + 1.1 * abre), 40); g.rotateX(-Math.PI / 2); g.translate(p.x, .006, p.z); quadro(g, 'void main(){ float r = length(u0 - .5) * 2.; gl_FragColor = vec4(vec3(1., .30, .03) * pow(max(0., 1. - r), 1.6) * k, 0.);', {k: .55 * (1 - f)}, true, 4); }
const poste = new THREE.Group(); { const m = new THREE.MeshStandardMaterial({color: 0x6f7278, roughness: .95}); const c = new THREE.Mesh(new THREE.CylinderGeometry(.13, .17, 1.35, 8), m); c.position.y = .675; const b = new THREE.Mesh(new THREE.CylinderGeometry(.24, .27, .12, 8), m); b.position.y = .06; poste.add(c, b); poste.traverse(x => { x.castShadow = x.receiveShadow = true; }); poste.visible = false; s.add(poste); }
// onda de fogo rente ao chão: uma parede só, contínua, que abre a partir do ponto do choque, com o rasto de brasa por dentro, e se apaga
function onda(a, f, T) { if (f < 0 || f >= 1) return; const abre = 1 - Math.pow(1 - f, 2.4), r = .16 + (a.raio - .16) * abre, h = a.alto * (.55 + .45 * Math.min(1, f * 6)) * (1 - .55 * f), N = 120, X = [], U = [], I = [], x0 = a.em[0], z0 = -a.em[1];
  for (let i = 0; i <= N; i++) { const g = i / N * 2 * Math.PI, c = Math.cos(g), d = Math.sin(g); X.push(x0 + r * c, .004, z0 + r * d, x0 + (r + .20 * h) * c, h, z0 + (r + .20 * h) * d); U.push(i / N, 0, i / N, 1); if (i < N) I.push(2 * i, 2 * i + 1, 2 * i + 2, 2 * i + 2, 2 * i + 1, 2 * i + 3); }
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(X, 3)); geo.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); geo.setIndex(I);
  quadro(geo, 'float m(vec2 p, float P){ vec2 i = floor(p), q = fract(p); q = q * q * (3. - 2. * q); float a = mod(i.x, P), b = mod(i.x + 1., P); return mix(mix(h(vec2(a, i.y)), h(vec2(b, i.y)), q.x), mix(h(vec2(a, i.y + 1.)), h(vec2(b, i.y + 1.)), q.x), q.y); } void main(){ float y = u0.y, g1 = m(vec2(u0.x * 18., y * .8 - t * 2.2), 18.), g2 = m(vec2(u0.x * 44., y * 2. - t * 4.5), 44.), g3 = m(vec2(u0.x * 90., y * 4. - t * 7.), 90.); float topo = .42 + .42 * g1 + .22 * g2; float c = 1. - y / topo - (g3 - .5) * .35 * y; c -= smoothstep(.45, 1., f) * (.25 + .9 * g2); float a = smoothstep(0., .16, c) * (1. - smoothstep(.72, 1., f)); gl_FragColor = vec4(lume(clamp(c * mix(1.15, .75, f) + .08, 0., .93)) * a, a * .92);', {t: T, f}, false, 5);
  const R = r + .10, g = new THREE.PlaneGeometry(2 * R, 2 * R); g.rotateX(-Math.PI / 2); g.translate(x0, .008, z0); quadro(g, 'void main(){ vec2 v = (u0 - .5) * 2.; float r = length(v); float w = fb(v * 7. + sem); r += (fb(v * 5. - sem) - .5) * .16; float beira = smoothstep(.62 + .20 * w, .93, r) * (1. - smoothstep(.90, 1., r)); float dentro = smoothstep(.0, .9, r) * .22 * (.4 + w); float a = (beira + dentro * step(r, .95)) * k; gl_FragColor = vec4(lume(clamp(beira * .50 + .10, 0., .62)) * a, a * .55); }'.replace(/}$/, ''), {k: Math.pow(1 - f, 1.3), sem: 4}, false, 4);
  luzes[1].position.set(x0, .35, z0); luzes[1].distance = 2 + 1.5 * r; luzes[1].intensity = 7 * Math.pow(1 - f, 1.5); }
function fogoDoOrbe(F, t, T, cam, comPoste) {
  const W = armas.orbe && armas.orbe.visible ? armas.orbe.position : null, k = F.orbe ? lab(F.orbe.brilho, t) : 0;
  if (W && k > 0) { clarao(W, .6 + .5 * k, .6 * k, cam, 7); clarao(W.clone().addScaledVector(cam.position.clone().sub(W).normalize(), .16), .30 + .16 * k, 1.5 * Math.min(1.1, k), cam, 7); luzes[0].position.copy(W); luzes[0].distance = 3.2; luzes[0].intensity = 3.2 * k; armas.orbe.traverse(x => { if (x.isMesh) x.material.emissiveIntensity = x.material.userData.e0 * (1 + 1.6 * k); }); }
  poste.visible = !!comPoste; if (comPoste) poste.position.set(comPoste[0], 0, -comPoste[1] + .28);
  for (const [n, e] of (F.explosao || []).entries()) { const ate = new THREE.Vector3(e.em[0], e.em[2], -e.em[1]), b = F.tiros && F.tiros[n];
    if (b && t >= b.t && t < e.t) { const i = t - b.t, d = new THREE.Vector3(b.dir[0], b.dir[2], -b.dir[1]), de = new THREE.Vector3(b.em[0], b.em[2], -b.em[1]), p = de.clone().addScaledVector(d, .16 + i * b.vel); bolaDeFogo(p, b.tamanho * Math.min(1, .72 + i / .05 * .28), d, Math.min(1.25, .28 + i * b.vel * .75), 1, T, cam, i < .05); luzes[1].position.copy(p); luzes[1].distance = 3; luzes[1].intensity = 4; if (i < .05) clarao(de.clone().addScaledVector(d, .1), 1.1, .7 * (1 - i / .07), cam, 11); }
    const f = (t - e.t) / e.dura; if (f >= 0 && f < 1) { estoura(ate, e.raio, f, T, cam); luzes[1].position.copy(ate).add(new THREE.Vector3(0, .1, -.3)); luzes[1].distance = 4; luzes[1].intensity = 8 * Math.pow(1 - f, 1.8); } } }
window.foto = v => {
  poe(v.acao, v.t); poeArma(v); const F = (FX || {})[v.acao] || {}; tx.offset.y = (F.vel || 0) * v.t;                  // 20 m = 20 voltas
  const c = typeof v.alvo === 'string' ? osso[v.alvo].getWorldPosition(new THREE.Vector3()) : new THREE.Vector3(v.alvo[0], v.alvo[2], -v.alvo[1]), A = v.az * Math.PI / 180, B = v.el * Math.PI / 180; V.set(Math.sin(A) * Math.cos(B), Math.sin(B), Math.cos(A) * Math.cos(B));
  luz.rotation.y = A; const cam = new THREE.PerspectiveCamera(32, v.W / v.H, .5, 60); cam.zoom = 28 * Math.tan(Math.PI * 16 / 180) / v.alt; cam.updateProjectionMatrix();
  cam.position.copy(c).addScaledVector(V, 14); cam.lookAt(c); luzes[0].distance = 2.4; luzes[1].distance = 1.3; acende(v, cam); fogoDoOrbe(F, v.t, v.relogio ?? v.t, cam, v.poste); r.setSize(v.W, v.H); r.render(s, cam); };
window.folha = (vs, col, W, H) => {
  const f = document.createElement('canvas'); f.width = W * col; f.height = H * Math.ceil(vs.length / col); const g = f.getContext('2d'); g.font = 'bold 15px sans-serif';
  vs.forEach((v, i) => { foto({...v, W, H}); const x = i % col * W, y = Math.floor(i / col) * H; g.drawImage(r.domElement, x, y, W, H); if (v.nota) { g.fillStyle = '#ffd'; g.fillText(v.nota, x + 6, y + 18); } });
  return f.toDataURL('image/png'); };
document.title = 'ok';
</script>`;
const EU = __dirname, aj = JSON.parse(fs.readFileSync(path.join(EU, '..', 'armas.json')));
async function sessao(glb, acoes, fx, faz) {
  const srv = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]);
    if (u === '/') { r.writeHead(200, { 'Content-Type': 'text/html' }); return r.end(HTML); }
    const f = u === '/m.glb' ? glb : u === '/a.glb' ? acoes : u.startsWith('/arma/') ? path.join(EU, '..', 'pecas_leve', 'arma_' + path.basename(u)) : u.startsWith('/three/') ? path.join(process.env.THREE_DIR, u.slice(7)) : null;
    if (!f || !fs.existsSync(f)) { r.writeHead(404); return r.end(); }
    r.writeHead(200, { 'Content-Type': f.endsWith('.js') ? 'text/javascript' : 'application/octet-stream' }); fs.createReadStream(f).pipe(r); });
  await new Promise(k => srv.listen(0, '127.0.0.1', k));
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  try { const p = await b.newPage(); p.on('console', m => m.type() === 'error' && console.log('ERRO', m.text().slice(0, 900))); p.on('pageerror', e => console.log('ERRO', e.message));
    await p.goto(`http://127.0.0.1:${srv.address().port}/`); await p.waitForFunction(() => document.title === 'ok', null, { timeout: 60000 });
    const ac = await p.evaluate(a => window.abre(a), fx); for (const n of Object.keys(aj.armas)) await p.evaluate(a => window.arma(...a), [n, aj]);
    return await faz(p, ac);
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
elif modo=='quadros':
    import os
    os.makedirs(sai,exist_ok=True)
    [i.save(os.path.join(sai,'%04d.png'%k),compress_level=1) for k,i in enumerate(q)]
else:
    m=Image.new('RGB',(q[0].width,q[0].height*4))
    for i in range(4): m.paste(q[i*(len(q)-1)//3],(0,i*q[0].height))
    b=m.quantize(128,method=Image.Quantize.MEDIANCUT)
    q=[f.quantize(palette=b,dither=Image.Dither.NONE) for f in q]
    q[0].save(sai,save_all=True,append_images=q[1:],duration=[int(x) for x in d.split(',')],loop=0,optimize=True)`;
(async () => {
  const [,, modo, glb, acoes, saida, ...resto] = process.argv, o = Object.fromEntries(resto.map(x => [x.slice(0, x.indexOf('=')), x.slice(x.indexOf('=') + 1)]));
  const [W, H] = (o.lado || '300x320').split('x').map(Number), al = o.alvo || '0,0,0.98', alvo = /[a-z]/i.test(al) ? al : al.split(',').map(Number);
  const efe = o.efeitos || path.join(__dirname, '..', 'acoes', 'bruxa_efeitos.json'), fx = o.fogo === 'nao' || !fs.existsSync(efe) ? null : JSON.parse(fs.readFileSync(efe)).acoes;
  await sessao(path.resolve(glb), path.resolve(acoes), fx, async (p, ac) => {
    if (modo === 'lista') return console.log(JSON.stringify(ac));
    const vistas = (o.vistas || '45/42').split(',').map(x => x.split('/').map(Number)), linhas = [], tempos = [];
    const v = (a, q, [az, el]) => ({ acao: a, arma: o.arma || '', t: (q - 1) / 30, az, el, alvo, alt: +(o.alt || 2.7), poste: o.poste ? o.poste.split(',').map(Number) : null, nota: o.nota === 'nao' ? '' : `${a} ${q}` });
    if (modo === 'folha') { const col = +(o.col || 8); for (const c of o.cenas.split(';')) for (const vi of vistas) { const [a, qs] = c.split(':'), l = qs.split(',').map(q => v(a, +q, vi)); for (let i = 0; i < l.length; i += col) linhas.push([l.slice(i, i + col), col]); }
      if (o.plano) { const l = linhas.flatMap(x => x[0]); linhas.length = 0; for (let i = 0; i < l.length; i += col) linhas.push([l.slice(i, i + col), col]); } }
    else { const d = +(o.passo || 1), Q = []; for (const c of [...o.cenas.split(';'), ...(o.depois ? [o.depois] : [])]) { const [a, x] = c.split(':'), [de, ate] = x.includes('-') ? x.split('-').map(Number) : [2, +x]; for (let q = de; q <= ate; q += d) Q.push([a, q]); }
      Q.forEach(([a, q], i) => { linhas.push([vistas.map(vi => ({ ...v(a, q, vi), relogio: i * d / 30 })), vistas.length]); tempos.push(i === Q.length - 1 && o.fim ? +o.fim : Math.round(10 * (i + 1) * d / 3) * 10 - Math.round(10 * i * d / 3) * 10); }); }
    const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'previa-')), fs_ = [];
    for (const [i, [l, col]] of linhas.entries()) { const f = path.join(tmp, String(i).padStart(4, '0') + '.png'); const u = await p.evaluate(a => window.folha(...a), [l, col, W, H]); fs.writeFileSync(f, Buffer.from(u.split(',')[1], 'base64')); fs_.push(f); }
    execFileSync('python3', ['-c', PY, modo, saida, tempos.join(',') || '0', ...fs_], { maxBuffer: 1e8 }); fs.rmSync(tmp, { recursive: true });
  });
})().catch(e => { console.error(e); process.exit(1); });
