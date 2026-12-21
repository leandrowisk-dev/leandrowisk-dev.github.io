// Escritório do estúdio: cena em pixel art com os agentes trabalhando.
// Lê o mesmo dados.json do painel. Uso: window.escritorio(dados, elemento)
{
const AGENTES = [
  { id: 'diretor', nome: 'Diretor', faz: 'Briefing e aprovação', camisa: '#2b2d42', calca: '#1b1c2b', pele: '#8d5524', cabelo: '#c9c9c9', estilo: 'curto', objeto: 'quadro' },
  { id: 'roteirista', nome: 'Roteirista', faz: 'História e personalidade', camisa: '#2a9d8f', calca: '#264653', pele: '#f1c27d', cabelo: '#3b2417', estilo: 'cacheado', objeto: 'estante', oculos: true },
  { id: 'designer', nome: 'Designer', faz: 'Visual, paleta e silhueta', camisa: '#e9c46a', calca: '#5c4d7d', pele: '#c68642', cabelo: '#e76f51', estilo: 'coque', objeto: 'paleta' },
  { id: 'modelador', nome: 'Modelador', faz: 'Modelo 3D no Blender', camisa: '#457b9d', calca: '#2b2d42', pele: '#e0ac69', cabelo: '#1d1d1d', estilo: 'curto', objeto: 'tela', fone: true },
  { id: 'revisor', nome: 'Revisor', faz: 'Coerência entre setores', camisa: '#9b2226', calca: '#3d405b', pele: '#ffdbac', cabelo: '#f4f1de', estilo: 'calvo', objeto: 'checklist' },
];
const FRASES = {
  diretor: { em_andamento: 'Escrevendo o briefing…', concluido: 'Briefing entregue.', pendente: 'Aguardando pedido.' },
  roteirista: { em_andamento: 'Escrevendo a história…', concluido: 'Roteiro entregue.', pendente: 'Esperando o briefing.', correcao: 'Corrigindo o roteiro…' },
  designer: { em_andamento: 'Desenhando o visual…', concluido: 'Design entregue.', pendente: 'Esperando o roteiro.', correcao: 'Ajustando o design…' },
  modelador: { em_andamento: 'Modelando no Blender…', concluido: 'Modelo exportado.', pendente: 'Esperando o design.', correcao: 'Corrigindo o modelo…' },
  revisor: { em_andamento: 'Conferindo tudo…', concluido: 'Revisão feita.', pendente: 'Esperando o modelo.', correcao: 'Pediu correções.' },
};
const COR = { parede: '#e8e1d3', rodape: '#b9ab92', chao: '#a47148', chao2: '#8f5f3a', mesa: '#6d4c41', mesa2: '#5a3d33', cadeira: '#37474f', metal: '#90a4ae', tela: '#101820', janela: '#7ec8e3', moldura: '#f7f3ea', planta: '#4caf50', vaso: '#bf6d3a' };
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

function escritorio(dados, raiz) {
  const ps = dados.personagens || [];
  if (!ps.length) return;
  const ativoIdx = Math.max(0, ps.findIndex(p => p.etapas.some(e => e.estado === 'em_andamento' || e.estado === 'correcao')));
  let foco = ps[ativoIdx];
  raiz.innerHTML = `
    <div class="of-tabs" role="tablist" aria-label="Projeto em foco">${ps.map((p, i) => `<button type="button" role="tab" id="of-t-${i}" aria-selected="${i === ativoIdx}">${esc(p.nome)}</button>`).join('')}</div>
    <div class="of-cena"><canvas aria-label="Escritório do estúdio com os agentes trabalhando"></canvas><div class="of-cam"></div></div>
    <p class="of-log" aria-live="polite"></p>`;
  const cena = raiz.querySelector('.of-cena'), cv = raiz.querySelector('canvas'), cam = raiz.querySelector('.of-cam');
  const ctx = cv.getContext('2d');
  let L = null, S = 1, img = null, t0 = performance.now(), quadro = 0;
  const dir = { x: 0, alvo: 0, ida: 0, linha: 0 };

  function carregaImagem() {
    img = null;
    const src = foco.iteracoes?.at(-1)?.img || foco.preview;
    if (!src) return;
    const im = new Image();
    im.onload = () => { img = im; };
    im.src = src;
  }

  function layout() {
    const w = cena.clientWidth || 360;
    const estreito = w < 640;
    if (estreito) {
      const pos = [[0, 0], [1, 0], [2, 0], [0.5, 1], [1.5, 1]];
      L = { W: 204, H: 322, est: pos.map(([c, r]) => ({ x: 2 + c * 67, chao: 140 + r * 166, linha: r })), linhas: [140, 306] };
    } else {
      L = { W: 340, H: 178, est: AGENTES.map((_, i) => ({ x: 4 + i * 67, chao: 154, linha: 0 })), linhas: [154] };
    }
    S = Math.max(1, Math.round(w * (devicePixelRatio || 1) / L.W));
    cv.width = L.W * S; cv.height = L.H * S;
    cv.style.aspectRatio = `${L.W} / ${L.H}`;
    rotulos();
  }

  function rotulos() {
    cam.innerHTML = AGENTES.map((a, i) => {
      const st = estadoDe(foco, a.id), e = L.est[i];
      const frase = (st.estado === 'em_andamento' || st.estado === 'correcao') && st.nota ? st.nota : (FRASES[a.id][st.estado] || FRASES[a.id].pendente);
      const pct = v => (v * 100).toFixed(2) + '%';
      const tom = { em_andamento: 'on', correcao: 'fix', concluido: 'ok', aprovado: 'ok' }[st.estado] || 'idle';
      return `<div class="of-balao of-${tom}" style="left:${pct((e.x + 3) / L.W)};top:${pct((e.chao - 60) / L.H)};max-width:${pct(64 / L.W)}">${esc(frase)}</div>
        <div class="of-nome" style="left:${pct((e.x + 33) / L.W)};top:${pct((e.chao + 2) / L.H)}"><b>${esc(a.nome)}</b><span>${esc(a.faz)}</span></div>`;
    }).join('');
    const ult = (foco.log || []).slice(-1)[0];
    raiz.querySelector('.of-log').textContent = ult ? 'Último registro: ' + ult : '';
  }

  // ---------- desenho ----------
  const r = (x, y, w, h, c) => { ctx.fillStyle = c; ctx.fillRect(Math.round(x), Math.round(y), w, h); };

  function fundo(chao, hora) {
    const topo = chao - 140;
    const ini = chao === L.linhas[0] ? 0 : topo;
    r(0, ini, L.W, chao - ini, COR.parede);
    // janelas com o céu da hora local
    const ceu = hora >= 6 && hora < 18 ? (hora < 8 || hora >= 17 ? '#f4a261' : COR.janela) : '#1d3557';
    for (let x = 30; x < L.W - 20; x += 95) {
      r(x, topo + 4, 30, 22, COR.moldura); r(x + 2, topo + 6, 26, 18, ceu);
      r(x + 14, topo + 6, 2, 18, COR.moldura);
      if (ceu === '#1d3557') { r(x + 6, topo + 9, 1, 1, '#fff'); r(x + 21, topo + 14, 1, 1, '#fff'); }
    }
    r(0, chao - 4, L.W, 4, COR.rodape);
    for (let x = 0; x < L.W; x += 12) r(x, chao, 12, 16, (x / 12) % 2 ? COR.chao : COR.chao2);
  }

  function objetoParede(a, e, st, t) {
    const x = e.x, y = e.chao - 104;
    if (a.objeto === 'quadro') { // quadro de produção do personagem em foco
      r(x + 4, y, 40, 26, '#fafafa'); r(x + 4, y + 26, 40, 2, COR.metal);
      foco.etapas.forEach((et, i) => {
        const c = { concluido: '#2a9d8f', aprovado: '#2a9d8f', em_andamento: '#ffd400', correcao: '#d8321f' }[et.estado] || '#cfd8dc';
        r(x + 7 + (i % 3) * 12, y + 4 + Math.floor(i / 3) * 11, 9, 8, c);
      });
    } else if (a.objeto === 'estante') {
      r(x + 2, y - 4, 26, 34, COR.mesa2);
      const livros = ['#e63946', '#457b9d', '#e9c46a', '#2a9d8f', '#8d99ae', '#f4a261'];
      for (let s = 0; s < 3; s++) for (let i = 0; i < 6; i++) r(x + 4 + i * 4, y - 1 + s * 11, 3, 8 - ((i + s) % 3), livros[(i + s) % 6]);
    } else if (a.objeto === 'paleta') {
      r(x + 2, y, 34, 26, '#fafafa'); r(x + 2, y + 26, 34, 2, COR.metal);
      const pal = (foco.paleta || []).slice(0, 10);
      pal.forEach((c, i) => r(x + 5 + (i % 5) * 6, y + 4 + Math.floor(i / 5) * 9, 5, 7, c.hex));
      if (!pal.length) r(x + 6, y + 10, 26, 2, '#cfd8dc');
    } else if (a.objeto === 'tela') { // telão com o render mais recente
      r(x, y - 6, 40, 34, '#263238'); r(x + 2, y - 4, 36, 30, '#0d1b2a');
      if (img) {
        ctx.imageSmoothingEnabled = false;
        const k = Math.min(36 / img.width, 30 / img.height), w = img.width * k, h = img.height * k;
        ctx.drawImage(img, x + 2 + (36 - w) / 2, y - 4 + (30 - h) / 2, w, h);
      } else {
        for (let i = 0; i < 4; i++) r(x + 6 + i * 7, y + 18 - i * 3, 5, 4 + i * 3, '#1b998b');
      }
      if (st.estado === 'em_andamento' && Math.floor(t / 500) % 2) r(x + 34, y - 3, 2, 2, '#ff595e');
    } else if (a.objeto === 'checklist') {
      r(x + 4, y - 2, 26, 32, '#fffbea');
      for (let i = 0; i < 5; i++) {
        const feito = foco.revisao ? true : st.estado === 'em_andamento' ? i < (Math.floor(t / 900) % 6) : false;
        r(x + 7, y + 3 + i * 6, 3, 3, feito ? '#2a9d8f' : '#b0bec5'); r(x + 12, y + 4 + i * 6, 14, 1, '#90a4ae');
      }
      if (foco.revisao) r(x + 20, y + 22, 8, 6, /APROVADO/.test(foco.revisao.texto) ? '#2a9d8f' : '#d8321f');
    }
  }

  function cabelo(a, hx, hy) {
    const c = a.cabelo;
    if (a.estilo === 'calvo') { r(hx, hy + 3, 2, 4, c); r(hx + 8, hy + 4, 2, 3, c); return; }
    r(hx - 1, hy - 1, 12, 4, c); r(hx - 1, hy + 2, 3, 5, c);
    if (a.estilo === 'cacheado') { r(hx - 2, hy - 2, 4, 4, c); r(hx + 3, hy - 3, 4, 3, c); r(hx + 8, hy - 2, 4, 4, c); r(hx - 2, hy + 4, 3, 5, c); }
    if (a.estilo === 'coque') r(hx + 1, hy - 5, 5, 4, c);
  }

  function estacao(a, e, st, t) {
    const x = e.x, f = e.chao;
    const trabalhando = st.estado === 'em_andamento' || st.estado === 'correcao';
    const dormindo = st.estado === 'pendente' && a.id !== 'diretor';
    const bob = trabalhando && !reduz ? (Math.floor(t / (st.estado === 'correcao' ? 110 : 180)) % 2) : 0;
    objetoParede(a, e, st, t);
    // cadeira
    r(x + 6, f - 44, 3, 23, COR.cadeira); r(x + 6, f - 22, 17, 3, COR.cadeira); r(x + 13, f - 19, 2, 14, COR.metal); r(x + 8, f - 5, 13, 2, COR.metal);
    // pernas da pessoa
    r(x + 12, f - 27, 15, 5, a.calca); r(x + 24, f - 27, 4, 22, a.calca); r(x + 24, f - 5, 7, 3, '#212121');
    // tronco e cabeça (inclina para a tela quando trabalha; cai quando cochila)
    const inc = trabalhando ? 1 : 0, cai = dormindo ? 2 : 0;
    r(x + 10 + inc, f - 43, 10, 17, a.camisa);
    const hx = x + 10 + inc * 2, hy = f - 53 + cai;
    r(hx, hy, 10, 10, a.pele);
    cabelo(a, hx, hy);
    if (dormindo) r(hx + 7, hy + 5, 2, 1, '#3e2723'); else r(hx + 7, hy + 4, 1, 2, '#1b1b1b');
    if (a.oculos) { r(hx + 6, hy + 3, 4, 1, '#212121'); r(hx + 6, hy + 3, 1, 3, '#212121'); }
    if (a.fone) { r(hx + 2, hy - 2, 6, 2, '#ef476f'); r(hx + 2, hy + 3, 3, 4, '#ef476f'); }
    // mesa, teclado e monitor
    r(x + 26, f - 25, 38, 3, COR.mesa); r(x + 28, f - 22, 2, 22, COR.mesa2); r(x + 61, f - 22, 2, 22, COR.mesa2);
    r(x + 34, f - 27, 11, 2, '#455a64');
    r(x + 51, f - 29, 2, 4, COR.metal); r(x + 45, f - 45, 15, 16, '#263238');
    const brilho = trabalhando ? '#1b998b' : st.estado === 'concluido' || st.estado === 'aprovado' ? '#2e7d32' : '#37474f';
    r(x + 46, f - 44, 13, 14, COR.tela);
    if (trabalhando) {
      for (let i = 0; i < 5; i++) { const w = 3 + ((i * 7 + Math.floor(t / 300)) % 8); r(x + 47, f - 42 + i * 3, w, 1, brilho); }
    } else r(x + 47, f - 42, 11, 12, brilho === '#37474f' ? '#1c262b' : '#1e3d2a');
    if (st.estado === 'concluido' || st.estado === 'aprovado') { r(x + 50, f - 38, 2, 2, '#b9f6ca'); r(x + 52, f - 36, 2, 2, '#b9f6ca'); r(x + 54, f - 40, 2, 4, '#b9f6ca'); }
    // braço: digitando, segurando caneca ou apoiado
    if (trabalhando) {
      r(x + 15 + inc, f - 41, 3, 9, a.camisa); r(x + 17 + inc, f - 33, 15, 3, a.camisa); r(x + 32 + inc, f - 32 - bob, 3, 2, a.pele);
    } else if (!dormindo) {
      const gole = !reduz && Math.floor(t / 2600) % 3 === 0;
      r(x + 15, f - 41, 3, 9, a.camisa); r(x + 17, f - (gole ? 41 : 34), 7, 3, a.camisa);
      r(x + 23, f - (gole ? 44 : 37), 4, 5, '#fafafa'); r(x + 27, f - (gole ? 43 : 36), 1, 3, '#fafafa');
    } else {
      r(x + 15, f - 39, 3, 8, a.camisa); r(x + 17, f - 31, 11, 3, a.camisa);
      if (!reduz) { const z = Math.floor(t / 600) % 3; r(hx + 12 + z * 2, hy - 4 - z * 3, 3, 1, '#78909c'); r(hx + 14 + z * 2, hy - 3 - z * 3, 1, 1, '#78909c'); r(hx + 12 + z * 2, hy - 2 - z * 3, 3, 1, '#78909c'); }
    }
    // planta no canto
    if (a.id === 'revisor' || a.id === 'diretor') { r(x + 1, f - 10, 6, 10, COR.vaso); r(x, f - 18, 3, 8, COR.planta); r(x + 3, f - 22, 3, 12, COR.planta); r(x + 5, f - 16, 3, 6, COR.planta); }
  }

  function diretorAndando(t) {
    const ativo = AGENTES.findIndex(a => a.id !== 'diretor' && ['em_andamento', 'correcao'].includes(estadoDe(foco, a.id).estado));
    const casa = L.est[0];
    if (ativo < 0) return false;
    const alvo = L.est[ativo];
    const ciclo = reduz ? 0.5 : ((t / 1000) % 14) / 14; // vai, fica, volta, fica
    let k;
    if (ciclo < 0.3) k = ciclo / 0.3; else if (ciclo < 0.55) k = 1; else if (ciclo < 0.85) k = 1 - (ciclo - 0.55) / 0.3; else k = 0;
    const mesmaLinha = alvo.linha === casa.linha;
    const xa = casa.x + 2, xb = alvo.x - 6;
    let x = xa + (xb - xa) * (mesmaLinha ? k : Math.min(1, k * 1.0));
    let f = mesmaLinha || k < 0.5 ? casa.chao : alvo.chao;
    if (!mesmaLinha && k >= 0.5) x = alvo.x - 6 - (1 - k) * 20;
    const andando = !reduz && k > 0 && k < 1;
    const vira = ciclo >= 0.55 && ciclo < 0.85 ? -1 : 1;
    const passo = andando ? Math.floor(t / 150) % 2 : 0;
    const a = AGENTES[0];
    // pessoa em pé
    r(x + 2, f - 14, 3, 14 - passo, a.calca); r(x + 6, f - 14, 3, 14 - (1 - passo), a.calca);
    r(x + 1, f - 30, 9, 17, a.camisa); r(x + 4, f - 30, 3, 6, '#f5f5f5');
    r(x + 1, f - 40, 9, 10, a.pele); cabelo(a, x + 1, f - 40);
    r(x + (vira > 0 ? 7 : 2), f - 36, 1, 2, '#1b1b1b');
    // pasta do personagem
    r(x + (vira > 0 ? 9 : -4), f - 24, 5, 7, '#f4a261');
    return true;
  }

  function desenha(agora) {
    const t = agora - t0, hora = new Date().getHours();
    ctx.setTransform(S, 0, 0, S, 0, 0);
    ctx.clearRect(0, 0, L.W, L.H);
    L.linhas.forEach(ch => fundo(ch, hora));
    const fora = diretorFora();
    AGENTES.forEach((a, i) => {
      const st = estadoDe(foco, a.id);
      if (a.id === 'diretor' && fora) { objetoParede(a, L.est[0], st, t); cadeiraVazia(L.est[0]); return; }
      estacao(a, L.est[i], st, t);
    });
    if (fora) diretorAndando(t);
  }

  function cadeiraVazia(e) {
    const x = e.x, f = e.chao;
    r(x + 6, f - 44, 3, 23, COR.cadeira); r(x + 6, f - 22, 17, 3, COR.cadeira); r(x + 13, f - 19, 2, 14, COR.metal); r(x + 8, f - 5, 13, 2, COR.metal);
    r(x + 26, f - 25, 38, 3, COR.mesa); r(x + 28, f - 22, 2, 22, COR.mesa2); r(x + 61, f - 22, 2, 22, COR.mesa2);
    r(x + 51, f - 29, 2, 4, COR.metal); r(x + 45, f - 45, 15, 16, '#263238'); r(x + 46, f - 44, 13, 14, '#1c262b');
  }

  function diretorFora() {
    return AGENTES.some(a => a.id !== 'diretor' && ['em_andamento', 'correcao'].includes(estadoDe(foco, a.id).estado));
  }

  function laco(agora) {
    if (agora - quadro > 80) { quadro = agora; desenha(agora); }
    if (!reduz) requestAnimationFrame(laco);
  }

  raiz.querySelector('.of-tabs').addEventListener('click', ev => {
    const b = ev.target.closest('button'); if (!b) return;
    const i = +b.id.split('-').pop();
    foco = ps[i];
    raiz.querySelectorAll('.of-tabs button').forEach(x => x.setAttribute('aria-selected', x === b));
    carregaImagem(); rotulos(); desenha(performance.now());
  });
  const ro = new ResizeObserver(() => { layout(); desenha(performance.now()); });
  ro.observe(cena);
  carregaImagem();
  layout();
  requestAnimationFrame(laco);
  if (reduz) setInterval(() => desenha(performance.now()), 1000);
}
window.escritorio = escritorio;
}
