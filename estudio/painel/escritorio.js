// Escritório do estúdio em pixel art isométrica, com os agentes trabalhando.
// Lê o mesmo dados.json do painel. Uso: window.escritorio(dados, elemento)
{
const AGENTES = [
  { id: 'diretor', nome: 'Diretor', faz: 'Briefing e aprovação', camisa: '#2b2d42', pele: '#8d5524', cabelo: '#d0d0d0', estilo: 'curto', objeto: 'quadro', gravata: '#e63946' },
  { id: 'roteirista', nome: 'Roteirista', faz: 'História e personalidade', camisa: '#2a9d8f', pele: '#f1c27d', cabelo: '#3b2417', estilo: 'cacheado', objeto: 'estante', oculos: true },
  { id: 'designer', nome: 'Designer', faz: 'Visual, paleta e silhueta', camisa: '#e9c46a', pele: '#c68642', cabelo: '#e76f51', estilo: 'coque', objeto: 'paleta' },
  { id: 'props', nome: 'Props e armas', faz: 'Objetos que ele carrega', camisa: '#6d597a', pele: '#a5673f', cabelo: '#2b2b2b', estilo: 'curto', objeto: 'armas', barba: true },
  { id: 'modelador', nome: 'Modelador', faz: 'Modelo 3D no Blender', camisa: '#457b9d', pele: '#e0ac69', cabelo: '#1d1d1d', estilo: 'curto', objeto: 'tela', fone: true },
  { id: 'materiais', nome: 'Materiais', faz: 'Texturas e superfícies', camisa: '#f4a261', pele: '#f1c27d', cabelo: '#7b3f00', estilo: 'rabo', objeto: 'amostras' },
  { id: 'animador', nome: 'Animador', faz: 'Movimento e ataques', camisa: '#2a6f97', pele: '#8d5524', cabelo: '#111111', estilo: 'cacheado', objeto: 'quadros', fone: true },
  { id: 'revisor', nome: 'Revisor', faz: 'Coerência entre setores', camisa: '#9b2226', pele: '#ffdbac', cabelo: '#efe9d6', estilo: 'calvo', objeto: 'checklist' },
];
const FRASES = {
  diretor: { em_andamento: 'Escrevendo o briefing…', concluido: 'Briefing entregue.', pendente: 'Aguardando pedido.' },
  roteirista: { em_andamento: 'Escrevendo a história…', concluido: 'Roteiro entregue.', pendente: 'Esperando o briefing.', correcao: 'Corrigindo o roteiro…' },
  designer: { em_andamento: 'Desenhando o visual…', concluido: 'Design entregue.', pendente: 'Esperando o roteiro.', correcao: 'Ajustando o design…' },
  props: { em_andamento: 'Modelando os props…', concluido: 'Props entregues.', pendente: 'Esperando o design.', correcao: 'Corrigindo os props…' },
  modelador: { em_andamento: 'Modelando no Blender…', concluido: 'Modelo exportado.', pendente: 'Esperando o design.', correcao: 'Corrigindo o modelo…' },
  materiais: { em_andamento: 'Pintando as texturas…', concluido: 'Texturas aplicadas.', pendente: 'Esperando o modelo.', correcao: 'Ajustando as texturas…' },
  animador: { em_andamento: 'Animando os quadros-chave…', concluido: 'Animações prontas.', pendente: 'Esperando as texturas.', correcao: 'Ajustando as animações…' },
  revisor: { em_andamento: 'Conferindo tudo…', concluido: 'Revisão feita.', pendente: 'Esperando o modelo.', correcao: 'Pediu correções.' },
};
const COR = {
  parede: '#e9e2d2', paredeTopo: '#5b5048', rodape: '#a48f74', chao: '#b07a4f', chao2: '#a06d45', borda: '#6b4630',
  tapete: '#3d5a80', tapete2: '#4f6d96', mesa: '#8a5a3b', laptop: '#9aa5ad', laptopTela: '#3a4249', cadeira: '#37474f',
  moldura: '#f7f3ea', quadro: '#fbfbf8', metal: '#90a4ae', vaso: '#c0673a', folha: '#4caf50', folha2: '#2e7d32',
};
// Sala: piso RW × RD (unidades = pixels da projeção), parede com altura H.
const RW = 204, RD = 248, H = 80, SW = 44, M = 6, TOPO = 22; // TOPO: espaço para os balões acima das paredes
const W = RW + RD + 8 + 2 * M, HT = H + 4 + (RW + RD) / 2 + 4 + 2 * M + TOPO;
const OX = RD + 4 + M, OY = H + 4 + M + TOPO;
// Estações: parede "x" (esquerda, ao longo de +y) e parede "y" (direita, ao longo de +x).
const EST = [ // na ordem de AGENTES
  { parede: 'x', o: 200 }, { parede: 'x', o: 152 }, { parede: 'x', o: 104 }, { parede: 'x', o: 56 },
  { parede: 'y', o: 14 }, { parede: 'y', o: 62 }, { parede: 'y', o: 110 }, { parede: 'y', o: 158 },
];
const reduz = matchMedia('(prefers-reduced-motion: reduce)').matches;
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

function estadoDe(p, id) {
  const e = Object.fromEntries((p?.etapas || []).map(x => [x.id, x]));
  if (id === 'diretor') {
    const ap = e.aprovacao?.estado, di = e.diretor?.estado;
    if (ap === 'em_andamento') return { estado: 'em_andamento', nota: 'Conferindo e aprovando…' };
    if (ap === 'aprovado') return { estado: 'concluido', nota: 'Personagem aprovado!' };
    return { estado: di || 'pendente', nota: e.diretor?.nota };
  }
  return { estado: e[id]?.estado || 'pendente', nota: e[id]?.nota };
}
const ativo = s => s === 'em_andamento' || s === 'correcao';

// ---------- cores ----------
function mistura(hex, alvo, k) {
  const n = parseInt(hex.slice(1), 16), a = [n >> 16, (n >> 8) & 255, n & 255];
  return '#' + a.map(v => Math.round(v + (alvo - v) * k).toString(16).padStart(2, '0')).join('');
}
const clara = (c, k) => mistura(c, 255, k), escura = (c, k) => mistura(c, 0, k);

function escritorio(dados, raiz) {
  const ps = dados.personagens || [];
  if (!ps.length) return;
  const ativoIdx = Math.max(0, ps.findIndex(p => p.etapas.some(e => ativo(e.estado))));
  let foco = ps[ativoIdx];
  raiz.innerHTML = `
    ${ps.length < 2 ? '' : `<div class="of-tabs" role="tablist" aria-label="Projeto em foco">${ps.map((p, i) => `<button type="button" role="tab" id="of-t-${i}" aria-selected="${i === ativoIdx}">${esc(p.nome)}</button>`).join('')}</div>`}
    <div class="of-cena"><canvas aria-label="Escritório do estúdio em vista isométrica, com os agentes trabalhando"></canvas><div class="of-cam"></div></div>
`;
  const cena = raiz.querySelector('.of-cena'), cv = raiz.querySelector('canvas'), cam = raiz.querySelector('.of-cam');
  const ctx = cv.getContext('2d');
  cena.style.maxWidth = `min(100%, calc(76vh * ${W} / ${HT}))`;
  cv.style.aspectRatio = `${W} / ${HT}`;
  // desenho em baixa resolução (pixels de verdade) e ampliação sem suavizar
  const buf = document.createElement('canvas'); buf.width = W; buf.height = HT;
  const b = buf.getContext('2d', { willReadFrequently: true });
  const fixo = document.createElement('canvas'); fixo.width = W; fixo.height = HT;
  // na memória comum: na da placa de vídeo o celular apaga o cenário quando o app vai para o fundo
  const fx = fixo.getContext('2d', { willReadFrequently: true });
  let S = 1, img = null, t0 = performance.now(), tEntrega = 0, quadro = 0, horaFixo = -1, rotDir = null;

  // ---------- projeção e primitivas ----------
  const P = (x, y, z) => [OX + x - y, OY + (x + y) / 2 - z];
  let g = b; // contexto atual (buf ou fixo)
  function poli(pts, cor) {
    let x0 = Infinity, x1 = -Infinity;
    for (const [x] of pts) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); }
    g.fillStyle = cor;
    for (let c = Math.floor(x0); c < Math.ceil(x1); c++) {
      const xc = c + 0.5;
      if (xc < x0 || xc > x1) continue;
      let lo = Infinity, hi = -Infinity;
      for (let i = 0; i < pts.length; i++) {
        const [ax, ay] = pts[i], [bx, by] = pts[(i + 1) % pts.length];
        if (ax === bx || xc < Math.min(ax, bx) || xc > Math.max(ax, bx)) continue;
        const y = ay + (by - ay) * (xc - ax) / (bx - ax);
        lo = Math.min(lo, y); hi = Math.max(hi, y);
      }
      if (hi > lo) { const a = Math.round(lo), z = Math.round(hi); if (z > a) g.fillRect(c, a, 1, z - a); }
    }
  }
  // caixa no mundo: topo claro, face +y na cor, face +x mais escura
  function caixa(x, y, z, w, d, h, cor, topo = true) {
    if (topo) poli([P(x, y, z + h), P(x + w, y, z + h), P(x + w, y + d, z + h), P(x, y + d, z + h)], clara(cor, 0.16));
    poli([P(x, y + d, z + h), P(x + w, y + d, z + h), P(x + w, y + d, z), P(x, y + d, z)], cor);
    poli([P(x + w, y, z + h), P(x + w, y + d, z + h), P(x + w, y + d, z), P(x + w, y, z)], escura(cor, 0.2));
  }
  // coordenadas locais da estação: u ao longo da parede (da esquerda para a direita
  // de quem olha), v saindo da parede, z para cima
  function mundo(st, u, v) { return st.parede === 'y' ? [st.o + u, v] : [v, st.o + SW - u]; }
  function cx(st, u, v, z, wu, wv, h, cor, topo) {
    if (st.parede === 'y') caixa(st.o + u, v, z, wu, wv, h, cor, topo);
    else caixa(v, st.o + SW - u - wu, z, wv, wu, h, cor, topo);
  }
  function px(st, u, v, z, cor, w = 1, h = 1) { // pixel numa face voltada para fora da parede
    const [x, y] = mundo(st, u, v), [sx, sy] = P(x, y, z);
    g.fillStyle = cor; g.fillRect(Math.round(sx), Math.round(sy), w, h);
  }
  function pxMundo(x, y, z, cor) { const [sx, sy] = P(x, y, z); g.fillStyle = cor; g.fillRect(Math.round(sx), Math.round(sy), 1, 1); }

  // ---------- cenário fixo (piso, paredes, janela) ----------
  function ceu(hora) {
    if (hora >= 8 && hora < 17) return '#8fd3ff';
    if (hora >= 6 && hora < 19) return '#f4a261';
    return '#1d3557';
  }
  function desenhaFixo(hora) {
    g = fx;
    g.clearRect(0, 0, W, HT);
    caixa(0, 0, -4, RW, RD, 4, COR.borda, false);
    for (let i = 0; i < RW; i += 8) for (let j = 0; j < RD; j += 8)
      poli([P(i, j, 0), P(i + 8, j, 0), P(i + 8, j + 8, 0), P(i, j + 8, 0)], ((i + j) / 8) % 2 ? COR.chao : COR.chao2);
    // tapete
    const t0 = 56, t1 = 176; // tapete no meio da sala
    for (let i = t0; i < t1; i += 8) for (let j = t0; j < t1; j += 8)
      poli([P(i, j, 0.2), P(i + 8, j, 0.2), P(i + 8, j + 8, 0.2), P(i, j + 8, 0.2)], (i === t0 || j === t0 || i === t1 - 8 || j === t1 - 8) ? '#e9c46a' : ((i + j) / 8) % 2 ? COR.tapete : COR.tapete2);
    // paredes (a interna da esquerda fica um pouco mais escura pela luz)
    caixa(-4, -4, 0, 4, RD + 4, H, COR.parede);
    caixa(0, -4, 0, RW, 4, H, COR.parede);
    poli([P(-4, -4, H), P(RW, -4, H), P(RW, 0, H), P(0, 0, H), P(0, RD, H), P(-4, RD, H)], COR.paredeTopo);
    caixa(0, 0, 0, 1.5, RD, 5, COR.rodape);
    caixa(0, 0, 0, RW, 1.5, 5, COR.rodape);
    // janela na parede da esquerda, com o céu da hora local
    const c = ceu(hora);
    caixa(0, 8, 26, 1, 40, 38, COR.moldura);
    caixa(1, 10, 28, 0.6, 36, 34, c);
    caixa(1.6, 27, 28, 0.6, 2, 34, COR.moldura);
    caixa(1.6, 10, 44, 0.6, 36, 2, COR.moldura);
    if (c === '#1d3557') { pxMundo(1.6, 16, 52, '#fff'); pxMundo(1.6, 38, 58, '#fff'); pxMundo(1.6, 33, 37, '#fff'); }
    else { caixa(1.6, 14, 50, 0.4, 8, 3, '#ffffff'); caixa(1.6, 34, 54, 0.4, 7, 3, '#ffffff'); }
    caixa(0, 6, 24, 4, 44, 2, COR.moldura);
    g = b;
  }

  function planta(x, y, s = 1) {
    caixa(x, y, 0, 9 * s, 9 * s, 9 * s, COR.vaso);
    caixa(x + 2 * s, y + 2 * s, 9 * s, 5 * s, 5 * s, 10 * s, COR.folha2);
    caixa(x - 1 * s, y + 3 * s, 13 * s, 4 * s, 4 * s, 6 * s, COR.folha);
    caixa(x + 6 * s, y + 1 * s, 15 * s, 4 * s, 4 * s, 7 * s, COR.folha);
    caixa(x + 3 * s, y + 5 * s, 18 * s, 4 * s, 4 * s, 6 * s, COR.folha2);
  }

  // ---------- objetos de parede ----------
  function objetoParede(a, st, est, t) {
    if (a.objeto === 'quadro') { // quadro de produção do personagem em foco
      cx(st, 3, 0, 35, 38, 1, 27, COR.metal);
      cx(st, 4, 0, 36, 36, 1.5, 25, COR.quadro);
      foco.etapas.forEach((et, i) => {
        const c = { concluido: '#2a9d8f', aprovado: '#2a9d8f', em_andamento: '#ffd400', correcao: '#d8321f' }[et.estado] || '#cfd8dc';
        cx(st, 6.5 + (i % 4) * 8, 1.5, 51 - Math.floor(i / 4) * 10, 6, 0.5, 7, c, false);
      });
    } else if (a.objeto === 'estante') {
      cx(st, 6, 0, 34, 32, 5, 30, escura(COR.mesa, 0.25));
      const livros = ['#e63946', '#457b9d', '#e9c46a', '#2a9d8f', '#8d99ae', '#f4a261', '#6d597a'];
      for (let s = 0; s < 3; s++) {
        cx(st, 6, 0, 34 + s * 10, 32, 5, 1, COR.mesa);
        for (let i = 0; i < 9; i++) cx(st, 8 + i * 3.3, 0.5, 35 + s * 10, 2.6, 4, 7 - ((i + s) % 3), livros[(i * 3 + s) % 7]);
      }
      cx(st, 6, 0, 64, 32, 5, 1, COR.mesa);
    } else if (a.objeto === 'paleta') {
      cx(st, 3, 0, 35, 38, 1, 27, COR.metal);
      cx(st, 4, 0, 36, 36, 1.5, 25, COR.quadro);
      const pal = (foco.paleta || []).slice(0, 10);
      pal.forEach((c, i) => cx(st, 7 + (i % 5) * 6.4, 1.5, 49 - Math.floor(i / 5) * 10, 5, 0.5, 8, c.hex, false));
      if (!pal.length) cx(st, 8, 1.5, 47, 28, 0.5, 2, '#cfd8dc', false);
    } else if (a.objeto === 'tela') { // telão com o render mais recente
      cx(st, 2, 0, 32, 40, 1, 32, '#263238');
      cx(st, 4, 1, 34, 36, 0.3, 28, '#0d1b2a', false);
      if (img && st.parede === 'y') {
        const [sx, sy] = P(st.o + 4, 1.3, 62);
        const k = Math.min(36 / img.width, 28 / img.height), w = img.width * k, h = img.height * k;
        g.save(); g.setTransform(1, 0.5, 0, 1, Math.round(sx), Math.round(sy));
        g.imageSmoothingEnabled = true;
        g.drawImage(img, (36 - w) / 2, (28 - h) / 2, w, h);
        g.restore();
      } else {
        for (let i = 0; i < 4; i++) cx(st, 8 + i * 7, 1.3, 38, 5, 0.3, 4 + i * 4, '#1b998b', false);
      }
      if (est === 'em_andamento' && Math.floor(t / 500) % 2) px(st, 37, 1.4, 60, '#ff595e', 2, 2);
    } else if (a.objeto === 'armas') { // suporte de parede com espada, machado e martelo
      cx(st, 4, 0, 40, 36, 2, 2, COR.mesa); cx(st, 4, 0, 56, 36, 2, 2, COR.mesa);
      cx(st, 11, 2, 34, 2, 1, 26, '#cfd8dc'); cx(st, 7, 2.2, 41, 10, 1.2, 1.6, '#b08d57'); cx(st, 11, 2, 36, 2, 1.2, 5, '#5d4037');
      cx(st, 22, 2, 33, 2, 1, 28, '#8d6e63'); cx(st, 24, 2.2, 52, 6, 1, 8, '#9aa5ad');
      cx(st, 33, 2, 34, 2, 1, 20, '#8d6e63'); cx(st, 30, 2.2, 52, 8, 1.4, 5, '#78909c');
    } else if (a.objeto === 'amostras') { // quadro de amostras de material
      cx(st, 3, 0, 35, 38, 1, 27, COR.metal);
      cx(st, 4, 0, 36, 36, 1.5, 25, '#fafafa');
      const am = [['#8d5a3b', 'veio'], ['#3d4f6b', 'trama'], ['#9aa5ad', 'metal'], ['#6d4c41', 'couro'], ['#d8cfb8', 'osso'], ['#c68642', 'pele']];
      am.forEach(([c, tipo], i) => {
        const u = 7 + (i % 3) * 11, z = 49 - Math.floor(i / 3) * 11;
        cx(st, u, 1.5, z, 8, 0.4, 8, c, false);
        const e = escura(c, 0.25), l = clara(c, 0.3);
        if (tipo === 'veio') for (let k = 0; k < 3; k++) cx(st, u, 1.9, z + 1.5 + k * 2.5, 8, 0.2, 0.8, e, false);
        if (tipo === 'trama') for (let k = 0; k < 4; k++) cx(st, u + k * 2, 1.9, z + (k % 2) * 4, 1, 0.2, 4, l, false);
        if (tipo === 'metal') cx(st, u + 1, 1.9, z + 5, 5, 0.2, 1, l, false);
        if (tipo === 'couro') { cx(st, u + 2, 1.9, z + 2, 1, 0.2, 1, e, false); cx(st, u + 5, 1.9, z + 5, 1, 0.2, 1, e, false); }
        if (tipo === 'osso') cx(st, u + 3, 1.9, z + 1, 1, 0.2, 6, e, false);
        if (tipo === 'pele') { cx(st, u + 2, 1.9, z + 5, 1, 0.2, 1, e, false); cx(st, u + 5, 1.9, z + 2, 1, 0.2, 1, e, false); }
      });
    } else if (a.objeto === 'quadros') { // tira de filme com os quadros-chave de uma caminhada
      cx(st, 3, 0, 40, 38, 1, 18, '#263238');
      for (let k = 0; k < 4; k++) {
        const u = 5 + k * 9;
        cx(st, u, 1, 42, 7, 0.4, 14, '#eceff1', false);
        const passo = (k + (est === 'em_andamento' ? Math.floor(t / 300) : 0)) % 4;
        const sw = [-2, 0, 2, 0][passo];
        cx(st, u + 3, 1.4, 50, 1.4, 0.3, 4, '#37474f', false); // tronco
        cx(st, u + 3, 1.4, 54.5, 1.4, 0.3, 1.5, '#37474f', false); // cabeça
        cx(st, u + 3 + sw / 2, 1.4, 46, 1, 0.3, 4, '#37474f', false); cx(st, u + 3 - sw / 2, 1.4, 46, 1, 0.3, 4, '#37474f', false);
      }
      for (let k = 0; k < 9; k++) { cx(st, 4 + k * 4.2, 1.2, 40.5, 1.5, 0.3, 1, '#90a4ae', false); cx(st, 4 + k * 4.2, 1.2, 56.5, 1.5, 0.3, 1, '#90a4ae', false); }
    } else if (a.objeto === 'checklist') {
      cx(st, 10, 0, 33, 24, 1, 30, '#7b5a3c');
      cx(st, 12, 1, 34, 20, 0.5, 26, '#fffbea', false);
      cx(st, 18, 1, 61, 8, 1, 3, COR.metal);
      for (let i = 0; i < 5; i++) {
        const feito = foco.revisao ? true : est === 'em_andamento' ? i < (Math.floor(t / 900) % 6) : false;
        cx(st, 14, 1.5, 55 - i * 5, 3, 0.3, 3, feito ? '#2a9d8f' : '#b0bec5', false);
        cx(st, 19, 1.5, 56 - i * 5, 11, 0.3, 1, '#90a4ae', false);
      }
      if (foco.revisao) cx(st, 26, 1.5, 36, 6, 0.3, 4, /APROVADO/.test(foco.revisao.texto) ? '#2a9d8f' : '#d8321f', false);
    }
  }

  // ---------- pessoas ----------
  function cabeloSentado(a, st, dz, dv) {
    const c = a.cabelo, z = 25 + dz, v = 3 + dv;
    if (a.estilo === 'calvo') {
      cx(st, 18, v, z + 2, 8, 1.2, 4, c); cx(st, 17.6, v + 1, z + 2, 1, 4, 3, c); cx(st, 25.4, v + 1, z + 2, 1, 4, 3, c);
      return;
    }
    if (a.estilo === 'cacheado') {
      cx(st, 17, v - 1, z + 1, 10, 2.5, 8, c); cx(st, 17, v - 1, z + 7, 10, 8, 3, c);
      cx(st, 16.5, v + 1, z + 2, 1.5, 5, 6, c); cx(st, 26, v + 1, z + 2, 1.5, 5, 6, c);
      return;
    }
    cx(st, 18, v, z + 2, 8, 1.4, 6, c); cx(st, 18, v, z + 7, 8, 6, 2, c); cx(st, 18, v + 5, z + 6.5, 8, 1, 1.5, c);
    if (a.estilo === 'coque') cx(st, 20, v + 0.5, z + 9, 4, 4, 4, c);
    if (a.estilo === 'rabo') cx(st, 20.5, v - 1.5, z - 1, 3, 2, 8, c);
  }

  function rosto(a, st, dz, dv, dormindo) {
    const z = 29 + dz, v = 9 + dv;
    if (dormindo) return;
    if (a.oculos) { px(st, 19, v, z + 1, '#1b1b1b', 3, 1); px(st, 23, v, z + 1, '#1b1b1b', 3, 1); }
    px(st, 20, v, z, '#1b1b1b'); px(st, 24, v, z, '#1b1b1b');
  }

  function sentado(a, st, est, t) {
    const trab = ativo(est), dormindo = est === 'pendente' && a.id !== 'diretor';
    const pronto = est === 'concluido' || est === 'aprovado';
    const rapido = est === 'correcao' ? 110 : 190;
    const bob = trab && !reduz ? Math.floor(t / rapido) % 2 : 0;
    // cabeça baixa quando cochila, inclinada para a tela quando trabalha
    const dz = dormindo ? -7 : 0, dv = dormindo ? 4 : trab ? 1 : 0;
    cx(st, 17, 3, 12, 10, 5, 12, a.camisa);
    if (a.gravata) { cx(st, 21, 8, 16, 2, 0.3, 8, '#f5f5f5', false); cx(st, 21.5, 8.3, 15, 1, 0.3, 8, a.gravata, false); }
    // braços
    if (trab) {
      for (const [u, f] of [[15, bob], [27, 1 - bob]]) {
        cx(st, u, 4, 17, 2, 4, 7, a.camisa);
        cx(st, u, 8, 17 + f, 2, 6, 2, a.camisa);
        cx(st, u, 14, 17 + f, 2, 1.5, 2, a.pele);
      }
    } else if (dormindo) {
      cx(st, 15, 6, 16, 14, 7, 2, a.camisa);
    } else {
      const gole = !reduz && Math.floor(t / 2600) % 3 === 0;
      cx(st, 15, 4, 17, 2, 4, 7, a.camisa);
      cx(st, 27, 4, 17, 2, 4, 7, a.camisa);
      if (pronto) { cx(st, 27, 8, gole ? 22 : 18, 2, 3, 2, a.camisa); cx(st, 27, 10, gole ? 23 : 19, 3, 3, 4, '#fafafa'); }
    }
    cx(st, 18, 3 + dv, 25 + dz, 8, 6, 8, a.pele);
    cabeloSentado(a, st, dz, dv);
    rosto(a, st, dz, dv, dormindo);
    if (a.barba) { cx(st, 18.5, 8.6 + dv, 25 + dz, 7, 1, 3, a.cabelo); cx(st, 19.5, 8.6 + dv, 24 + dz, 5, 1, 1.5, a.cabelo); }
    if (a.fone) { cx(st, 17.5, 5 + dv, 33 + dz, 9, 2, 1.5, '#ef476f'); cx(st, 16.5, 4.5 + dv, 27 + dz, 1.5, 3, 4, '#ef476f'); cx(st, 26, 4.5 + dv, 27 + dz, 1.5, 3, 4, '#ef476f'); }
    if (dormindo && !reduz) {
      const zq = Math.floor(t / 600) % 3;
      px(st, 27 + zq * 2, 7, 34 + zq * 4, '#cfd8dc', 3, 1); px(st, 28 + zq * 2, 7, 33 + zq * 4, '#cfd8dc'); px(st, 27 + zq * 2, 7, 32 + zq * 4, '#cfd8dc', 3, 1);
    }
  }

  function mesa(a, st, est, t) {
    const trab = ativo(est);
    cx(st, 2, 10, 0, 40, 12, 16, COR.mesa);
    cx(st, 2, 21.5, 2, 40, 0.5, 12, escura(COR.mesa, 0.12), false);
    // laptop (vemos a tampa por trás; o logo acende quando trabalha)
    cx(st, 17, 12, 16, 10, 6, 0.8, COR.laptop);
    cx(st, 17, 18, 16.8, 10, 0.8, 7, COR.laptopTela);
    const logo = trab ? (Math.floor(t / 400) % 2 ? '#7ae7c7' : '#4ecdc4') : est === 'concluido' || est === 'aprovado' ? '#81c784' : '#55606a';
    px(st, 21.5, 18.8, 21, logo, 2, 2);
    // objetos de cada setor
    if (a.id === 'roteirista') { cx(st, 31, 12, 16, 8, 6, 4, '#fafafa'); cx(st, 32, 13, 20, 6, 5, 2, '#457b9d'); }
    if (a.id === 'designer') { cx(st, 30, 12, 16, 10, 7, 0.8, '#263238'); cx(st, 31, 13, 16.8, 8, 5, 0.2, '#e9c46a', false); cx(st, 34, 14, 17, 1, 5, 1, '#e76f51'); }
    if (a.id === 'modelador') { cx(st, 33, 13, 16, 2, 2, 4, COR.metal); cx(st, 30, 15, 18, 10, 1.5, 12, '#263238'); }
    if (a.id === 'props') { cx(st, 30, 12, 16, 9, 6, 3, '#546e7a'); cx(st, 32, 14, 19, 2, 2, 3, '#546e7a'); cx(st, 4, 14, 16, 10, 1.5, 0.8, '#cfd8dc'); cx(st, 3, 13.5, 16, 3, 2.5, 1.2, '#5d4037'); }
    if (a.id === 'materiais') { cx(st, 30, 12, 16, 3, 3, 3, '#8d5a3b'); cx(st, 34, 13, 16, 3, 3, 3, '#9aa5ad'); cx(st, 31, 16, 16, 3, 3, 3, '#3d4f6b'); cx(st, 36, 16.5, 16, 1, 1, 5, '#e76f51'); }
    if (a.id === 'animador') { cx(st, 32, 13, 16, 4, 4, 1, '#c8a27a'); cx(st, 33.5, 14.5, 17, 1, 1, 5, '#c8a27a'); cx(st, 32, 14.5, 21, 4, 1, 1, '#c8a27a'); cx(st, 33, 14, 22, 2, 2, 2, '#c8a27a'); }
    if (a.id === 'revisor') { cx(st, 30, 12, 16, 10, 7, 1.2, '#fffbea'); cx(st, 31, 15, 17.2, 7, 1, 0.3, '#d8321f', false); }
    if (a.id === 'diretor') { cx(st, 4, 12, 16, 9, 7, 1.5, '#f4a261'); cx(st, 32, 13, 16, 4, 6, 0.8, '#212121'); }
    cx(st, 6, 13, 16, 3, 3, 4, '#fafafa');
  }

  function estacao(a, st, t, ausente) {
    const est = estadoDe(foco, a.id).estado;
    objetoParede(a, st, est, t);
    cx(st, 14, 0.5, 8, 16, 2.5, 20, COR.cadeira);
    cx(st, 13, 3, 9, 18, 8, 3, COR.cadeira);
    if (!ausente) sentado(a, st, est, t);
    mesa(a, st, ausente ? 'pendente' : est, t);
  }

  // pessoa em pé no mundo; frente: 'x+','x-','y+','y-'
  function emPe(a, x, y, frente, passo, pasta) {
    const eixoX = frente[0] === 'x';
    const W2 = 4, D2 = 2.5;
    const bx = (dx, dy, z, w, d, h, c) => eixoX ? caixa(x + dy - d / 2, y + dx - w / 2, z, d, w, h, c) : caixa(x + dx - w / 2, y + dy - d / 2, z, w, d, h, c);
    const s = frente[1] === '+' ? 1 : -1, p = passo ? 1.2 : 0;
    bx(-2, s * p, 0, 3, 3, 11, '#1b1c2b'); bx(2, -s * p, 0, 3, 3, 11, '#1b1c2b');
    bx(-W2 - 1, -s * p, 12, 2, 3, 9, a.camisa);
    bx(0, 0, 11, 2 * W2, 2 * D2, 11, a.camisa);
    if (s > 0) { bx(0, D2, 15, 2, 0.4, 7, '#f5f5f5'); bx(0, D2 + 0.3, 14, 1, 0.4, 7, a.gravata); }
    bx(0, 0, 22, 7, 6, 7, a.pele);
    bx(0, -s * 2.6, 23, 7, 1.2, 6, a.cabelo); bx(0, 0, 28, 7, 6, 2, a.cabelo);
    if (s > 0) {
      const [ex, ey] = eixoX ? [x + 3.05, y] : [x, y + 3.05];
      pxMundo(eixoX ? ex : ex - 1.6, eixoX ? ey - 1.6 : ey, 26, '#1b1b1b');
      pxMundo(eixoX ? ex : ex + 1.6, eixoX ? ey + 1.6 : ey, 26, '#1b1b1b');
    }
    bx(W2 + 1, s * p, 12, 2, 3, 9, a.camisa);
    if (pasta) bx(W2 + 2, s * p + 1, 11, 1.5, 6, 7, '#f4a261');
  }

  // ---------- Diretor levando a pasta ----------
  function diretorAndando(t) {
    const alvoI = AGENTES.findIndex(a => a.id !== 'diretor' && ativo(estadoDe(foco, a.id).estado));
    if (alvoI < 0) return null;
    const casa = EST[0], alvo = EST[alvoI];
    const A = mundo(casa, 22, 6), Bp = mundo(casa, 22, 34), C = mundo(alvo, 14, 30);
    // entrega a pasta UMA vez (ao abrir a página ou trocar de etapa) e volta para a mesa
    const ciclo = reduz ? 1 : Math.min(1, (t - tEntrega) / 16000);
    let k;
    if (ciclo < 0.3) k = ciclo / 0.3; else if (ciclo < 0.55) k = 1; else if (ciclo < 0.85) k = 1 - (ciclo - 0.55) / 0.3; else k = 0;
    const d1 = Math.hypot(Bp[0] - A[0], Bp[1] - A[1]), d2 = Math.hypot(C[0] - Bp[0], C[1] - Bp[1]);
    const s = k * (d1 + d2);
    let x, y, de, para;
    if (s < d1) { const q = s / d1; x = A[0] + (Bp[0] - A[0]) * q; y = A[1] + (Bp[1] - A[1]) * q; de = A; para = Bp; }
    else { const q = (s - d1) / d2; x = Bp[0] + (C[0] - Bp[0]) * q; y = Bp[1] + (C[1] - Bp[1]) * q; de = Bp; para = C; }
    const volta = ciclo >= 0.55 && ciclo < 0.85;
    let dx = para[0] - de[0], dy = para[1] - de[1];
    if (volta) { dx = -dx; dy = -dy; }
    const andando = !reduz && k > 0 && k < 1;
    let frente;
    if (!andando && k === 1) frente = alvo.parede === 'y' ? 'y-' : 'x-';
    else if (!andando) frente = 'y+';
    else frente = Math.abs(dx) > Math.abs(dy) ? (dx > 0 ? 'x+' : 'x-') : (dy > 0 ? 'y+' : 'y-');
    if (k === 0) return { x, y, emCasa: true, alvo: AGENTES[alvoI], entregue: ciclo >= 0.85 };
    return { x, y, frente, passo: andando && Math.floor(t / 160) % 2, alvo: AGENTES[alvoI] };
  }

  // ---------- rótulos (HTML sobre o canvas) ----------
  const pct = v => (v * 100).toFixed(2) + '%';
  // balão que passaria da borda desliza para dentro; a ponta continua em cima do agente
  function encaixa(b) {
    const larg = b.offsetWidth, x = parseFloat(b.style.left) / 100 * cam.clientWidth, m = 4;
    if (!larg) return;
    const dx = Math.max(m - (x - larg / 2), 0) - Math.max(x + larg / 2 - (cam.clientWidth - m), 0);
    b.style.setProperty('--dx', dx.toFixed(1) + 'px');
  }
  function rotulos() {
    cam.innerHTML = AGENTES.map((a, i) => {
      const st = estadoDe(foco, a.id), e = EST[i];
      const frase = ativo(st.estado) && st.nota ? st.nota : (FRASES[a.id][st.estado] || FRASES[a.id].pendente);
      const tom = { em_andamento: 'on', correcao: 'fix', concluido: 'ok', aprovado: 'ok' }[st.estado] || 'idle';
      const [bx, by] = P(...mundo(e, 22, 0), H + 3), [nx, ny] = P(...mundo(e, 22, 24), 0);
      return `<div class="of-balao of-${tom}" data-i="${i}" style="left:${pct(bx / W)};top:${pct(by / HT)};max-width:${pct(52 / W)}">${esc(frase)}</div>
        <div class="of-nome" data-i="${i}" style="left:${pct(nx / W)};top:${pct(ny / HT)}"><b>${esc(a.nome)}</b><span>${esc(a.faz)}</span></div>`;
    }).join('');
    cam.querySelectorAll('.of-balao').forEach(encaixa);
    rotDir = { balao: cam.querySelector('.of-balao[data-i="0"]'), nome: cam.querySelector('.of-nome[data-i="0"]'), texto: null };
  }
  function moveRotuloDiretor(d) {
    if (!rotDir) return;
    const st = estadoDe(foco, 'diretor');
    let bx, by, nx, ny, texto, tom;
    if (d && !d.emCasa) {
      [bx, by] = P(d.x, d.y, 36); [nx, ny] = P(d.x, d.y, -2);
      texto = `Levando a pasta ao ${d.alvo.nome}…`; tom = 'on';
    } else {
      [bx, by] = P(...mundo(EST[0], 22, 0), H + 3); [nx, ny] = P(...mundo(EST[0], 22, 24), 0);
      texto = ativo(st.estado) && st.nota ? st.nota : (FRASES.diretor[st.estado] || FRASES.diretor.pendente);
      tom = { em_andamento: 'on', correcao: 'fix', concluido: 'ok', aprovado: 'ok' }[st.estado] || 'idle';
      if (d?.entregue && !ativo(st.estado)) { texto = `Acompanhando o ${d.alvo.nome}.`; tom = 'idle'; }
    }
    Object.assign(rotDir.balao.style, { left: pct(bx / W), top: pct(by / HT) });
    Object.assign(rotDir.nome.style, { left: pct(nx / W), top: pct(ny / HT) });
    if (rotDir.texto !== texto) { rotDir.balao.textContent = texto; rotDir.balao.className = `of-balao of-${tom}`; rotDir.texto = texto; }
    encaixa(rotDir.balao);
  }

  // ---------- quadro ----------
  function carregaImagem() {
    img = null;
    const src = foco.iteracoes?.at(-1)?.img || foco.preview;
    if (!src) return;
    const im = new Image();
    im.onload = () => { img = im; };
    im.src = src;
  }

  let tConfere = 0;
  function desenha(agora) {
    const t = agora - t0, hora = new Date().getHours();
    if (agora - tConfere > 1000) { // o meio do tapete sumiu: o cenário foi apagado, desenha de novo
      tConfere = agora;
      const [mx, my] = P(116, 116, 0);
      if (!fx.getImageData(Math.round(mx), Math.round(my), 1, 1).data[3]) horaFixo = -1;
    }
    if (hora !== horaFixo) { desenhaFixo(hora); horaFixo = hora; }
    g = b;
    b.clearRect(0, 0, W, HT);
    b.drawImage(fixo, 0, 0);
    const d = diretorAndando(t);
    const fora = d && !d.emCasa;
    AGENTES.forEach((a, i) => estacao(a, EST[i], t, a.id === 'diretor' && fora));
    // o que está no chão, de trás para a frente
    const chao = [{ p: RW + RD - 48, f: () => planta(RW - 24, RD - 24, 1.2) }];
    if (fora) chao.push({ p: d.x + d.y, f: () => emPe(AGENTES[0], d.x, d.y, d.frente, d.passo, true) });
    chao.sort((p, q) => p.p - q.p).forEach(o => o.f());
    if (hora < 6 || hora >= 19) { b.fillStyle = 'rgba(16,24,58,.28)'; b.fillRect(0, 0, W, HT); }
    ctx.imageSmoothingEnabled = false;
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.clearRect(0, 0, cv.width, cv.height);
    ctx.drawImage(buf, 0, 0, W * S, HT * S);
    moveRotuloDiretor(d);
  }

  function layout() {
    const w = cena.clientWidth || 360;
    S = Math.max(1, Math.ceil(w * (devicePixelRatio || 1) / W));
    cv.width = W * S; cv.height = HT * S;
    rotulos();
  }

  function laco(agora) {
    if (agora - quadro > 80) { quadro = agora; desenha(agora); }
    if (!reduz) requestAnimationFrame(laco);
  }

  raiz.querySelector('.of-tabs')?.addEventListener('click', ev => {
    const bt = ev.target.closest('button'); if (!bt) return;
    foco = ps[+bt.id.split('-').pop()];
    raiz.querySelectorAll('.of-tabs button').forEach(x => x.setAttribute('aria-selected', x === bt));
    tEntrega = performance.now() - t0;
    carregaImagem(); rotulos(); desenha(performance.now());
  });
  new ResizeObserver(() => { layout(); desenha(performance.now()); }).observe(cena);
  document.addEventListener('visibilitychange', () => { if (!document.hidden) horaFixo = -1; });
  fixo.addEventListener('contextrestored', () => { horaFixo = -1; });
  carregaImagem();
  layout();
  requestAnimationFrame(laco);
  if (reduz) setInterval(() => desenha(performance.now()), 1000);
}
window.escritorio = escritorio;
}
