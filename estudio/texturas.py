"""
Texturas do estúdio: detalhe de superfície (cor × paleta, rugosidade e normal)
para .glb e .fbx. Ver estudio/guias/materiais-pbr.md.

Três peças:
1. **Geradores procedurais** que repetem sem emenda (numpy). Cada um devolve
   `cor` (multiplicador LINEAR perto de 1, que multiplica a cor da paleta),
   `rug` (rugosidade, linear) e `h` (altura, vira o normal map).
2. **Bibliotecas CC0** (`baixar`): Poly Haven e ambientCG, com cache em
   estudio/vendor/texturas/ e o gerador por código como plano B se a rede falhar.
   A foto vira o mesmo formato do estúdio: a cor passa a detalhe em cinza
   (a paleta manda), a rugosidade é recentrada no valor do material.
3. **Blender** (`uv_mundo`, `uv_metros`, `aplicar`, `assar_fbx`): UV em metros,
   nós no formato que o exportador glTF entende e a troca para o FBX.

Convenções:
- Todo UV texturizado fica **em metros** (1 unidade = 1 m) antes de `aplicar`.
  `aplicar(mat, tipo, escala_m)` escala o UV das faces desse material por
  1/escala_m. A repetição fica no próprio UV (não há nó Mapping nem
  KHR_texture_transform): funciona igual no Godot, no Unity (FBX) e no three.js,
  e cada material tem uma escala só.
- Mapas salvos: `<nome>_cor` (cinza, sRGB), `<nome>_orm` (R = AO, G = rugosidade,
  B = metálico, linear) e `<nome>_nrm` (normal tangente OpenGL, +Y), no máximo 1024 px.
- `REGISTRO` guarda cada textura usada (fonte, licença, data, material) para o
  licencas.md do personagem.
"""
from __future__ import annotations

import datetime as _dt
import hashlib
import json
import math
import pathlib
import urllib.error
import urllib.request
import zipfile

import numpy as np
from PIL import Image, ImageFile

ImageFile.MAXBLOCK = 1 << 25   # JPEG otimizado de mapa ruidoso passa do buffer padrão

RAIZ = pathlib.Path(__file__).resolve().parent
VENDOR = RAIZ / "vendor" / "texturas"
GERADO = VENDOR / "gerado"
UA = "estudio-texturas/1.0 (texturas PBR para personagens 3D, Blender bpy)"
VERSAO_GERADORES = 5          # mude para invalidar o cache dos mapas gerados
REGISTRO: list[dict] = []     # uma entrada por (material, textura) aplicada


# ==========================================================================
# 1. Ruídos periódicos (todos repetem sem emenda: grade % c, frequências inteiras)
# ==========================================================================

def _eixo(n, c):
    t = np.arange(n, dtype=np.float32) * c / n
    i0 = np.floor(t).astype(int)
    f = t - i0
    return i0 % c, (i0 + 1) % c, f * f * (3 - 2 * f)


def ruido(n, cx, seed=0, oitavas=4, persist=0.5, cy=None):
    """Value noise periódico em [0, 1]. cx ≠ cy estica o ruído (veio, fibras)."""
    rng = np.random.default_rng(seed)
    cy = cy or cx
    out = np.zeros((n, n), np.float32)
    amp, tot = 1.0, 0.0
    for o in range(oitavas):
        a_, b_ = min(cx * 2 ** o, n), min(cy * 2 ** o, n)
        g = rng.random((b_, a_)).astype(np.float32)
        x0, x1, fx = _eixo(n, a_)
        y0, y1, fy = _eixo(n, b_)
        fy, fx = fy[:, None], fx[None, :]
        out += amp * ((g[y0][:, x0] * (1 - fx) + g[y0][:, x1] * fx) * (1 - fy)
                      + (g[y1][:, x0] * (1 - fx) + g[y1][:, x1] * fx) * fy)
        tot += amp
        amp *= persist
    return out / tot


def voronoi(n, c, seed=0, cy=None):
    """Voronoi periódico (1 ponto por célula). Devolve d1, d2 em px e o id da célula."""
    cy = cy or c
    p = np.random.default_rng(seed).random((cy, c, 2)).astype(np.float32)
    sx, sy = n / c, n / cy
    y, x = np.mgrid[0:n, 0:n].astype(np.float32) + 0.5
    ci, cj = (y // sy).astype(int), (x // sx).astype(int)
    d1 = np.full((n, n), 1e9, np.float32)
    d2 = d1.copy()
    ident = np.zeros((n, n), np.int32)
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            i, j = ci + di, cj + dj
            q = p[i % cy, j % c]
            d = np.hypot(x - (j + q[..., 1]) * sx, y - (i + q[..., 0]) * sy)
            novo = d < d1
            d2 = np.where(novo, d1, np.minimum(d2, d))
            ident = np.where(novo, (i % cy) * c + (j % c), ident)
            d1 = np.minimum(d1, d)
    return d1, d2, ident


def borrar(a, sigma_px):
    """Desfoque gaussiano periódico (FFT): não cria emenda."""
    if sigma_px <= 0:
        return a
    n0, n1 = a.shape
    fy = np.fft.fftfreq(n0)[:, None]
    fx = np.fft.fftfreq(n1)[None, :]
    k = np.exp(-2 * (math.pi * sigma_px) ** 2 * (fx ** 2 + fy ** 2))
    return np.real(np.fft.ifft2(np.fft.fft2(a) * k)).astype(np.float32)


def _norm01(a):
    lo, hi = float(a.min()), float(a.max())
    return (a - lo) / max(hi - lo, 1e-9)


def normal_gl(h, forca):
    """Normal tangente OpenGL (+Y = verde para cima), como o glTF pede. Linha 0 = topo."""
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.5
    v = np.stack([-dx * forca, dy * forca, np.ones_like(h)], -1)
    v /= np.linalg.norm(v, axis=-1, keepdims=True)
    return v


def _nrm_para_u8(v):
    return np.clip(v * 127.5 + 127.5, 0, 255).astype(np.uint8)


def _u8_para_nrm(a):
    v = a[..., :3].astype(np.float32) / 127.5 - 1.0
    v[..., 2] = np.maximum(v[..., 2], 0.05)
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


def misturar_normais(base, extra):
    """Soma de derivadas (UDN): o relevo `extra` por cima do `base`."""
    v = np.stack([base[..., 0] + extra[..., 0], base[..., 1] + extra[..., 1], base[..., 2]], -1)
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


def srgb(lin):
    lin = np.clip(lin, 0, 1)
    return np.where(lin <= 0.0031308, 12.92 * lin, 1.055 * np.power(lin, 1 / 2.4) - 0.055)


def linear(s):
    s = np.clip(s, 0, 1)
    return np.where(s <= 0.04045, s / 12.92, np.power((s + 0.055) / 1.055, 2.4))


def redimensionar(a, n):
    """Reduz um mapa (2D ou 3D) para n × n sem criar emenda."""
    m = a.shape[0]
    if m == n:
        return a.astype(np.float32)
    if m % n == 0:
        k = m // n
        sh = (n, k, n, k) + a.shape[2:]
        return a.reshape(sh).mean(axis=(1, 3)).astype(np.float32)
    # caso geral: ladrilha 3 × 3, reduz e recorta o centro
    t = np.concatenate([a] * 3, 0)
    t = np.concatenate([t] * 3, 1)
    canais = [t] if t.ndim == 2 else [t[..., c] for c in range(t.shape[2])]
    out = [np.asarray(Image.fromarray(c.astype(np.float32), "F").resize((3 * n, 3 * n), Image.LANCZOS))
           [n:2 * n, n:2 * n] for c in canais]
    return (out[0] if t.ndim == 2 else np.stack(out, -1)).astype(np.float32)


def emenda_ok(h):
    """Teste do guia: a diferença na emenda (coluna 0) fica dentro das outras."""
    d = np.abs(h - np.roll(h, 1, 1)).mean(0)
    e = np.abs(h - np.roll(h, 1, 0)).mean(1)
    return bool(d[0] <= d[1:].max() * 1.05 and e[0] <= e[1:].max() * 1.05)


# ==========================================================================
# 2. Geradores procedurais. Assinatura: f(n, seed, **p) -> (cor, rug, h[, metal])
#    cor: multiplicador linear (será normalizado para média ~0,9 e mínimo 0,75)
#    rug: rugosidade relativa (será recentrada no alvo do material)
#    h:   altura (só a forma importa; a força vai no normal map)
#    O eixo V do UV (vertical da imagem) é o "comprimento" (veio, estrias, fibras).
# ==========================================================================

def _fios(n, fios, seed, irregular, eixo):
    """Perfil de fios paralelos com espessura e trajeto irregulares (periódicos)."""
    x = (np.arange(n, dtype=np.float32) + 0.5) / n * fios
    X, Y = np.meshgrid(x, x)
    if eixo == "v":
        X, Y = Y, X
    j = (ruido(n, 6, seed, 3) - 0.5) * irregular
    pos = X + j
    idx = np.floor(pos).astype(int) % fios
    esp = 0.65 + 0.7 * np.random.default_rng(seed + 11).random(fios).astype(np.float32)  # fio grosso/fino
    perfil = np.abs(np.sin(np.pi * pos)) ** (0.6 / esp[idx])
    return perfil, idx


def trama(n=512, fios=32, seed=1, sarja=0, aberta=0.0, irregular=0.3, fiapos=0.15, felpa=0.0):
    """Tecido: tafetá (sarja=0) ou sarja N/1 (fios múltiplo de N+1). aberta = vãos entre fios."""
    fu, iu = _fios(n, fios, seed, irregular, "v")      # urdume: corre ao longo de V
    ft, it = _fios(n, fios, seed + 5, irregular, "u")  # trama: corre ao longo de U
    if sarja:
        cima = ((iu - it) % (sarja + 1)) != 0
    else:
        cima = ((iu + it) % 2) == 0
    h = np.where(cima, fu ** 0.5 * (0.55 + 0.45 * ft), ft ** 0.5 * (0.55 + 0.45 * fu))
    vao = np.clip((1 - fu) * (1 - ft) * 2.2, 0, 1) ** 1.5 * aberta
    h = h * (1 - vao)
    fi = ruido(n, 48, seed + 2, 2, cy=96)
    h = (1 - fiapos) * h + fiapos * fi
    if felpa:
        h = (1 - felpa) * h + felpa * borrar(ruido(n, 64, seed + 9, 3), 1.0)
    macro = ruido(n, 3, seed + 3, 3)
    cor = 0.84 + 0.12 * h + 0.07 * (macro - 0.5) - 0.25 * vao
    rug = 0.0 - 0.06 * h + 0.10 * (ruido(n, 4, seed + 5, 3) - 0.5) + 0.06 * vao
    return cor, rug, h


def la_grossa(n=512, seed=1, fios=24, **p):
    """Lã grossa cardada em sarja 2/1: fios irregulares, fiapos e felpa."""
    return trama(n, fios, seed, sarja=2, aberta=0.1, irregular=0.45, fiapos=0.22, felpa=0.12, **p)


def tecido(n=512, seed=2, fios=32, **p):
    """Tafetá simples (linho, algodão)."""
    return trama(n, fios, seed, sarja=0, aberta=0.25, irregular=0.3, fiapos=0.12, **p)


def linho(n=512, seed=3, fios=24, **p):
    """Linho de mortalha: tafetá aberto, fios grossos e irregulares."""
    return trama(n, fios, seed, sarja=0, aberta=0.55, irregular=0.5, fiapos=0.15, **p)


def seda(n=512, seed=4, fios=64, **p):
    """Seda: trama fina e regular, quase lisa."""
    cor, rug, h = trama(n, fios, seed, sarja=0, aberta=0.0, irregular=0.08, fiapos=0.04, **p)
    return 0.93 + 0.4 * (cor - cor.mean()), rug * 0.5, h * 0.5


def la_feltrada(n=512, seed=5):
    """Feltro: fibras emaranhadas sem trama, bolinhas (pilling) e manchas suaves."""
    fib = sum(ruido(n, 32, seed + k, 3, cy=8) if k % 2 else ruido(n, 8, seed + k, 3, cy=32)
              for k in range(4)) / 4
    d1, _, _ = voronoi(n, 20, seed + 7)
    bol = np.exp(-(d1 / (n / 20 * 0.18)) ** 2) * (ruido(n, 6, seed + 8, 2) > 0.55)
    h = 0.7 * fib + 0.3 * bol + 0.15 * ruido(n, 96, seed + 9, 1)
    macro = ruido(n, 3, seed + 3, 4)
    cor = 0.86 + 0.08 * fib + 0.08 * (macro - 0.5)
    rug = 0.06 * (ruido(n, 4, seed + 4, 3) - 0.5) - 0.03 * bol
    return cor, rug, h


def couro(n=512, seed=6, celulas=40):
    """Grão (sulcos nas bordas do Voronoi), vincos e riscos claros e lisos."""
    d1, d2, _ = voronoi(n, celulas, seed)
    sulco = np.clip((d2 - d1) / (n / celulas * 0.25), 0, 1)
    vinco = np.abs(ruido(n, 4, seed + 1, 4, cy=10) - 0.5) < 0.03
    h = 0.6 * sulco + 0.3 * ruido(n, 24, seed + 2, 3) - 0.4 * vinco
    gasto = ruido(n, 3, seed + 3, 4)
    cor = 0.86 + 0.08 * sulco + 0.08 * (gasto - 0.5)
    rug = 0.12 * (1 - sulco) - 0.10 * (gasto - 0.5) + 0.05 * vinco
    return cor, rug, h


def madeira(n=512, seed=7, aneis=14, rachas=0.0, carvao=0.0):
    """Veio ao longo de V (comprimento da peça). rachas: fendas no veio; carvao: escamas de queimado."""
    x = np.arange(n, dtype=np.float32) / n
    X = np.meshgrid(x, x)[0]
    fase = X * aneis + 0.6 * ruido(n, 3, seed, 3, cy=1)    # anéis cortam U, correm em V
    anel = (fase % 1) ** 3
    fibras = ruido(n, 192, seed + 3, 3, cy=4)
    poros = (ruido(n, 256, seed + 1, 1, cy=24) > 0.78).astype(np.float32)
    h = 0.5 * (1 - anel) + 0.35 * fibras - 0.3 * poros
    cor = 0.82 + 0.15 * (1 - anel) - 0.05 * poros
    rug = 0.10 * anel + 0.06 * poros
    if rachas:
        r = np.abs(ruido(n, 24, seed + 5, 2, cy=2) - 0.5)
        fenda = np.clip(1 - r / 0.012, 0, 1) * (ruido(n, 6, seed + 6, 2, cy=1) > 0.5)
        h = h - rachas * fenda
        cor = cor - 0.12 * rachas * fenda
        rug = rug + 0.15 * rachas * fenda
    if carvao:
        d1, d2, _ = voronoi(n, 10, seed + 8, cy=5)
        esc = np.clip(1 - (d2 - d1) / 3.0, 0, 1)
        h = h - carvao * 0.5 * esc
        cor = cor - carvao * 0.06 * esc
        rug = rug + carvao * 0.08 * esc
    return cor, rug, h


def metal(n=512, seed=8, riscos=220, martelo=0.0, ferrugem=0.0, metalico=1.0):
    """Riscos finos de polimento, marcas de martelo e ferrugem fina (metálico 0)."""
    rng = np.random.default_rng(seed)
    from PIL import ImageDraw
    tela = Image.new("F", (3 * n, 3 * n), 0.0)
    dr = ImageDraw.Draw(tela)
    base = rng.uniform(0, math.pi)
    for _ in range(riscos):
        cx, cy = rng.random(2) * n
        a = base + rng.normal(0, 0.25)
        comp = rng.uniform(0.03, 0.3) * n
        val = float(rng.uniform(0.3, 1.0))
        for ox in (0, n, 2 * n):
            for oy in (0, n, 2 * n):
                dx, dy = math.cos(a) * comp / 2, math.sin(a) * comp / 2
                dr.line([(cx + ox - dx, cy + oy - dy), (cx + ox + dx, cy + oy + dy)], fill=val, width=1)
    r = np.asarray(tela, np.float32)[n:2 * n, n:2 * n]
    manchas = ruido(n, 4, seed + 1, 5)
    h = -0.5 * r
    if martelo:
        d1, _, _ = voronoi(n, 7, seed + 2)
        h = h + martelo * borrar((d1 / (n / 7)) ** 2, 2)
    cor = 0.92 + 0.08 * manchas
    rug = 0.25 * (manchas - 0.5) - 0.15 * r
    met = np.full((n, n), metalico, np.float32)
    if ferrugem:
        mf = ruido(n, 6, seed + 3, 5)
        pinta = ruido(n, 48, seed + 4, 2)
        f = np.clip((mf * 0.7 + pinta * 0.5 - (1.05 - ferrugem * 0.5)) / 0.08, 0, 1)
        h = h + 0.4 * f * ruido(n, 96, seed + 5, 2)
        cor = cor * (1 - 0.18 * f)
        rug = rug + 0.45 * f
        met = met * (1 - f)
    return cor, rug, h, met


def osso(n=512, seed=9, rachas=1.0, sujeira=0.0):
    """Osso: lamelas suaves ao longo de V, poros finos quase redondos e rachaduras de idade."""
    fib = ruido(n, 24, seed, 4, cy=6)
    d1, _, ident = voronoi(n, 72, seed + 1)
    tem = (np.random.default_rng(seed + 9).random(72 * 72) < 0.35)[ident]
    poros = np.exp(-(d1 / (n / 72 * 0.12)) ** 2) * tem
    d1, d2, _ = voronoi(n, 6, seed + 2)
    racha = np.clip(1 - (d2 - d1) / 1.5, 0, 1) * (ruido(n, 8, seed + 3, 2) > 0.6) * rachas
    h = 0.25 * fib - 0.5 * poros - 0.6 * racha + 0.2 * ruido(n, 12, seed + 6, 3)
    cor = 0.90 + 0.05 * fib - 0.05 * poros - 0.10 * racha + 0.08 * (ruido(n, 3, seed + 5, 3) - 0.5)
    rug = 0.06 * (1 - fib) + 0.06 * poros + 0.2 * racha + 0.12 * (ruido(n, 4, seed + 4, 3) - 0.5)
    if sujeira:
        cav = np.clip((borrar(h, 4) - h) * 5, 0, 1)        # terra nas rachas e nos poros
        mancha = np.clip((ruido(n, 4, seed + 7, 4) - 0.4) / 0.3, 0, 1)
        s_ = np.clip(cav + 0.8 * mancha, 0, 1) * sujeira
        cor = cor * (1 - 0.30 * s_)
        rug = rug + 0.25 * s_
    return cor, rug, h


def chifre(n=512, seed=10):
    """Chifre polido: estrias finas ao longo de V, faixas de crescimento e brilho."""
    est = ruido(n, 128, seed, 3, cy=2)
    faixa = ruido(n, 1, seed + 1, 3, cy=10)
    h = 0.6 * est + 0.3 * faixa
    cor = 0.86 + 0.08 * est + 0.10 * (faixa - 0.5)
    rug = 0.06 * (1 - est) + 0.05 * (ruido(n, 4, seed + 2, 3) - 0.5)
    return cor, rug, h


def pergaminho(n=512, seed=11):
    """Pergaminho: fibras curtas, manchas de umidade e ondulação."""
    fib = ruido(n, 96, seed, 2, cy=64)
    mancha = ruido(n, 3, seed + 1, 5)
    umid = np.clip((mancha - 0.55) / 0.15, 0, 1)
    borda = np.clip(1 - np.abs(mancha - 0.55) / 0.02, 0, 1)   # aro escuro da mancha d'água
    onda = ruido(n, 2, seed + 2, 3)
    h = 0.5 * onda + 0.2 * fib
    cor = 0.90 + 0.05 * fib - 0.08 * umid - 0.06 * borda
    rug = 0.05 * (fib - 0.5) + 0.06 * umid
    return cor, rug, h


papel = pergaminho


def pena(n=512, seed=12, barbas=90):
    """Barbas paralelas inclinadas, desgrenhadas em alguns trechos."""
    x = (np.arange(n, dtype=np.float32) + 0.5) / n
    X, Y = np.meshgrid(x, x)
    desv = (ruido(n, 4, seed, 3) - 0.5) * 0.8
    fase = X * barbas + Y * barbas + desv * 6            # 45°, frequência inteira nos dois eixos
    b = np.abs(np.sin(np.pi * fase)) ** 0.7
    vao = (ruido(n, 8, seed + 1, 2) > 0.68).astype(np.float32)   # barbas separadas
    h = b * (1 - 0.6 * vao)
    cor = 0.88 + 0.10 * b - 0.08 * vao
    rug = 0.06 * (1 - b) + 0.05 * vao
    return cor, rug, h


def corda(n=512, seed=13, pernas=3, voltas=4):
    """Cânhamo torcido: pernas helicoidais ao longo de V e fibras soltas (peludo)."""
    x = (np.arange(n, dtype=np.float32) + 0.5) / n
    X, Y = np.meshgrid(x, x)
    hel = np.abs(np.sin(np.pi * (X * pernas + Y * voltas * pernas)))
    fib = ruido(n, 64, seed, 3, cy=192)
    pelo = ruido(n, 128, seed + 1, 2)
    h = 0.6 * hel ** 0.6 + 0.25 * fib + 0.15 * pelo
    cor = 0.84 + 0.10 * hel + 0.06 * fib + 0.05 * (ruido(n, 3, seed + 2, 3) - 0.5)
    rug = 0.05 * (1 - hel) + 0.04 * (pelo - 0.5)
    return cor, rug, h


def pele(n=512, seed=14, celulas=50, rugas=1.0):
    """Poros (Voronoi), microssulcos cruzados e manchas leves."""
    d1, _, _ = voronoi(n, celulas, seed)
    poro = np.exp(-(d1 / (n / celulas * 0.16)) ** 2)
    s1 = ruido(n, 8, seed + 1, 3, cy=96)
    s2 = ruido(n, 96, seed + 2, 3, cy=8)
    sulco = np.clip(1 - np.abs(s1 - 0.5) / 0.05, 0, 1) + np.clip(1 - np.abs(s2 - 0.5) / 0.05, 0, 1)
    h = -0.6 * poro - 0.35 * rugas * sulco + 0.1 * ruido(n, 24, seed + 4, 2)
    cor = 0.95 + 0.06 * (ruido(n, 6, seed + 3, 4) - 0.5) - 0.04 * poro
    rug = 0.10 * poro + 0.12 * (ruido(n, 3, seed + 5, 3) - 0.5) + 0.03 * sulco
    return cor, rug, h


def pele_morta(n=512, seed=15):
    """Pele morta: sem poros, lisa e seca; manchas largas e um craquelado raro e raso."""
    d1, d2, _ = voronoi(n, 9, seed)
    craq = np.clip(1 - (d2 - d1) / 1.0, 0, 1) * (ruido(n, 5, seed + 1, 2) > 0.62)
    mancha = ruido(n, 3, seed + 2, 5)
    rugas = np.clip(1 - np.abs(ruido(n, 6, seed + 4, 3, cy=40) - 0.5) / 0.04, 0, 1)
    h = -0.15 * craq - 0.15 * rugas + 0.35 * ruido(n, 5, seed + 3, 4)
    cor = 0.92 + 0.12 * (mancha - 0.5) - 0.03 * craq
    rug = 0.10 * (mancha - 0.5) + 0.05 * craq
    return cor, rug, h


def pelo(n=512, seed=16, densidade=70):
    """Barba por fazer: tocos de pelo (pontos alongados) sobre a base."""
    d1, _, ident = voronoi(n, densidade, seed, cy=densidade)
    tem = (np.random.default_rng(seed + 1).random(densidade * densidade) < 0.7)[ident]
    toco = np.exp(-(d1 / (n / densidade * 0.22)) ** 2) * tem
    h = 0.7 * toco + 0.2 * ruido(n, 16, seed + 2, 2)
    cor = 0.95 - 0.20 * toco + 0.05 * (ruido(n, 4, seed + 3, 3) - 0.5)
    rug = -0.08 * toco + 0.05 * (ruido(n, 4, seed + 4, 2) - 0.5)
    return cor, rug, h


def lama(n=512, seed=17):
    """Máscara de lama seca: placas craqueladas e respingos (0 = limpo, 1 = lama)."""
    base = ruido(n, 4, seed, 5)
    resp = ruido(n, 24, seed + 1, 2)
    m = np.clip((base * 0.8 + resp * 0.4 - 0.62) / 0.08, 0, 1)
    d1, d2, _ = voronoi(n, 14, seed + 2)
    craq = np.clip(1 - (d2 - d1) / 2.0, 0, 1)
    return m, craq


def la_com_lama(n=512, seed=18, lama_qtd=1.0, puido=1.0):
    """Barra do hábito: lã grossa puída (fios abertos) com placas de lama seca."""
    cor, rug, h = la_grossa(n, seed)
    m, craq = lama(n, seed + 1)
    m = m * lama_qtd
    puida = np.clip((ruido(n, 6, seed + 3, 3) - 0.6) / 0.1, 0, 1) * puido
    h = h * (1 - 0.5 * puida) + 0.3 * puida * ruido(n, 96, seed + 4, 2)
    hl = 0.6 + 0.3 * ruido(n, 32, seed + 5, 3) - 0.5 * craq
    h = h * (1 - m) + hl * m
    # na lã preta, a lama seca é o lugar mais claro (perto do fator da paleta) e o mais áspero
    cor = cor * (1 - m) + (0.97 - 0.10 * craq) * m - 0.04 * puida
    rug = rug * (1 - m) + (0.06 + 0.05 * craq) * m + 0.03 * puida
    return cor, rug, h


GERADORES = {
    "la_grossa": la_grossa, "tecido": tecido, "linho": linho, "seda": seda,
    "la_feltrada": la_feltrada, "couro": couro, "madeira": madeira, "metal": metal,
    "ferro": lambda n=512, seed=8, **p: metal(n, seed, martelo=0.6, ferrugem=0.6, **p),
    "osso": osso, "chifre": chifre, "pergaminho": pergaminho, "papel": papel, "pena": pena,
    "corda": corda, "pele": pele, "pele_morta": pele_morta, "pelo": pelo, "la_com_lama": la_com_lama,
}


# ---- extras: relevo procedural somado por cima de uma foto da biblioteca ----
# Assinatura f(n) -> (cor multiplicador ~1, rug relativa, h). O nome entra no cache.

def extra_lama(n):
    """Barra: placas de lama seca craquelada (mais clara e áspera na lã preta) e lã puída."""
    m, craq = lama(n, 31)
    puida = np.clip((ruido(n, 6, 34, 3) - 0.62) / 0.1, 0, 1)
    cor = 1.0 + 0.11 * m - 0.05 * craq * m - 0.03 * puida
    rug = 0.22 * m + 0.04 * puida
    h = m * (0.55 + 0.25 * ruido(n, 32, 35, 3) - 0.6 * craq) + 0.25 * puida * ruido(n, 96, 36, 2)
    return cor, rug, h


def extra_encardido(n):
    """Mortalha encardida: manchas largas de terra (mais escuras e ásperas)."""
    m = np.clip((ruido(n, 3, 41, 5) - 0.45) / 0.25, 0, 1)
    pinta = np.clip((ruido(n, 20, 42, 2) - 0.6) / 0.1, 0, 1)
    s = np.clip(m + 0.5 * pinta, 0, 1)
    return 1.0 - 0.12 * s, 0.08 * s, 0.15 * s * ruido(n, 48, 43, 2)


def extra_rachas(n):
    """Madeira queimada: rachas finas no veio (ao longo de V) e escamas de carvão."""
    r = np.abs(ruido(n, 24, 51, 2, cy=2) - 0.5)
    fenda = np.clip(1 - r / 0.012, 0, 1) * (ruido(n, 6, 52, 2, cy=1) > 0.5)
    d1, d2, _ = voronoi(n, 36, 53, cy=18)          # craquelado de carvão: células de ~1 × 2 cm
    esc = np.clip(1 - (d2 - d1) / 1.5, 0, 1) * (ruido(n, 5, 54, 3) > 0.55)
    cor = 1.0 - 0.12 * fenda - 0.04 * esc
    rug = 0.18 * fenda + 0.06 * esc
    h = -1.0 * fenda - 0.2 * esc
    return cor, rug, h


EXTRAS = {"lama": extra_lama, "encardido": extra_encardido, "rachas": extra_rachas}


# ==========================================================================
# 3. Normalização e gravação dos mapas
# ==========================================================================

def _ajustar(cor, rug, rug_alvo, media=0.9, minimo=0.75, var_rug=1.0, faixa_rug=(0.05, 1.0), sd_min=0.035):
    """
    Cor: média ~0,9, máximo 1 e mínimo 0,75 (a paleta manda: é o teto).
    Rugosidade em volta do alvo, com desvio de pelo menos `sd_min` (guia: ≥ 0,03).
    """
    cor = np.asarray(cor, np.float32)
    cor = cor - cor.mean()
    escala = min(1.0, (1.0 - media) / max(float(np.percentile(cor, 99.5)), 1e-6),
                 (media - minimo) / max(-float(np.percentile(cor, 0.5)), 1e-6))
    cor = np.clip(media + cor * escala, minimo, 1.0)
    rug = np.asarray(rug, np.float32)
    rug = (rug - rug.mean()) * var_rug
    sd = float(rug.std())
    if 0 < sd < sd_min:
        rug = rug * (sd_min / sd)
    rug = np.clip(rug_alvo + rug, *faixa_rug)
    return cor, rug


def _ao_de_altura(h, forca=0.35):
    """Micro-oclusão: cavidades (abaixo da média local) escurecem o canal R do ORM."""
    hn = _norm01(h)
    cav = np.clip((borrar(hn, 3) - hn) * 4, 0, 1)
    return 1.0 - forca * cav


def _salvar(cam, arr, modo, formato):
    cam.parent.mkdir(parents=True, exist_ok=True)
    img = Image.fromarray(arr, modo)
    if formato == "jpg":
        img.save(cam, quality=92, optimize=True, subsampling=0)
    else:
        img.save(cam, optimize=True)
    return cam


def _gravar_cor_nrm(base, cor, nrm, formato):
    _salvar(base["cor"], (srgb(cor) * 255 + 0.5).astype(np.uint8), "L", formato)
    _salvar(base["nrm"], _nrm_para_u8(nrm), "RGB", formato)


def _gravar_orm(cam, rug, ao=None, metal=0.0, formato="jpg"):
    ao = np.ones_like(rug) if ao is None else ao
    met = np.broadcast_to(np.asarray(metal, np.float32), rug.shape)
    orm = np.stack([ao, rug, met], -1)
    _salvar(cam, (np.clip(orm, 0, 1) * 255 + 0.5).astype(np.uint8), "RGB", formato)


def _chave(*partes):
    return hashlib.sha1(json.dumps(partes, sort_keys=True, default=str).encode()).hexdigest()[:10]


def _caminhos(prefixo, ch_base, ch_orm, formato):
    """cor e normal dependem só do relevo (compartilháveis entre variantes); o ORM, da rugosidade."""
    return {"cor": GERADO / f"{prefixo}_{ch_base}_cor.{formato}",
            "nrm": GERADO / f"{prefixo}_{ch_base}_nrm.{formato}",
            "orm": GERADO / f"{prefixo}_{ch_base}_{ch_orm}_orm.{formato}"}


def gerar(tipo, n=512, rug_alvo=0.7, forca=4.0, metalico=0.0, seed=None, formato="jpg",
          var_rug=1.0, media=0.9, minimo=0.75, ao=0.35, **p):
    """Gera (ou lê do cache) os 3 mapas de um gerador procedural. Devolve {cor, orm, nrm, n}."""
    if tipo not in GERADORES:
        raise KeyError(f"Gerador desconhecido: {tipo}. Há: {sorted(GERADORES)}")
    args = dict(p)
    if seed is not None:
        args["seed"] = seed
    if tipo in ("metal", "ferro"):
        args["metalico"] = metalico
    ch_b = _chave(VERSAO_GERADORES, tipo, n, forca, formato, media, minimo, args)
    ch_o = _chave(rug_alvo, var_rug, metalico, ao)
    cam = _caminhos(tipo, ch_b, ch_o, formato)
    if all(c.exists() for c in cam.values()):
        return {**cam, "n": n}
    res = GERADORES[tipo](n=n, **args)
    cor, rug, h = res[:3]
    met = res[3] if len(res) > 3 else metalico
    cor, rug = _ajustar(cor, rug, rug_alvo, media, minimo, var_rug)
    _gravar_cor_nrm(cam, cor, normal_gl(_norm01(h), forca * n / 512), formato)
    _gravar_orm(cam["orm"], rug, _ao_de_altura(h, ao), met, formato)
    return {**cam, "n": n}


# ==========================================================================
# 4. Bibliotecas CC0: Poly Haven e ambientCG
# ==========================================================================

FONTES = {
    "polyhaven": {"nome": "Poly Haven", "pagina": "https://polyhaven.com/a/{id}",
                  "licenca_site": "CC0 1.0 (todos os assets do Poly Haven; polyhaven.com/license)"},
    "ambientcg": {"nome": "ambientCG", "pagina": "https://ambientcg.com/a/{id}",
                  "licenca_site": "CC0 1.0 (todos os assets do ambientCG; ambientcg.com/license)"},
}


def _get(url, destino=None, timeout=60):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        dados = r.read()
    if destino is not None:
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_bytes(dados)
    return dados


def _licenca(fonte, info):
    """
    Confere a licença na resposta da API. Se a API trouxer um campo de licença,
    ele precisa ser CC0. As duas APIs (conferido em 2026-12) não têm campo por
    asset: as duas bibliotecas publicam tudo em CC0, e isso fica registrado.
    """
    for k, v in (info or {}).items():
        if "licen" in str(k).lower():
            txt = json.dumps(v).lower()
            if "cc0" not in txt and "public domain" not in txt:
                raise PermissionError(f"{fonte}: licença '{v}' não é CC0")
            return f"CC0 (campo '{k}' da API)"
    return FONTES[fonte]["licenca_site"] + "; a API não traz campo de licença por asset"


def _baixar_polyhaven(asset, res, pasta):
    info = json.loads(_get(f"https://api.polyhaven.com/info/{asset}"))
    if info.get("type") != 1:
        raise ValueError(f"Poly Haven: {asset} não é uma textura")
    lic = _licenca("polyhaven", info)
    arquivos = json.loads(_get(f"https://api.polyhaven.com/files/{asset}"))
    quer = {"cor": ("Diffuse", "jpg"), "arm": ("arm", "jpg"), "nrm": ("nor_gl", "png")}
    mapas, urls = {}, {}
    for k, (mapa, ext) in quer.items():
        try:
            url = arquivos[mapa][res][ext]["url"]
        except KeyError:
            continue
        destino = pasta / f"{asset}_{k}_{res}.{ext}"
        if not destino.exists():
            _get(url, destino)
        mapas[k], urls[k] = destino, url
    if "cor" not in mapas or "nrm" not in mapas:
        raise FileNotFoundError(f"Poly Haven: {asset} sem cor ou normal em {res}")
    dim = info.get("dimensions") or [1000, 1000]
    return mapas, {"nome": info.get("name", asset), "autores": list((info.get("authors") or {}).keys()),
                   "licenca": lic, "urls": urls, "tamanho_m": [d / 1000 for d in dim]}


def _baixar_ambientcg(asset, res, pasta):
    resp = json.loads(_get(f"https://ambientcg.com/api/v2/full_json?id={asset}&include=downloadData"))
    a = resp["foundAssets"][0]
    lic = _licenca("ambientcg", a)
    attr = res.upper() + "-JPG"
    url = None
    for pasta_dl in a["downloadFolders"].values():
        for cat in pasta_dl["downloadFiletypeCategories"].values():
            for d in cat["downloads"]:
                if d["attribute"] == attr:
                    url = d["fullDownloadPath"]
    if url is None:
        raise FileNotFoundError(f"ambientCG: {asset} sem {attr}")
    zipcam = pasta / f"{asset}_{attr}.zip"
    if not zipcam.exists():
        _get(url, zipcam, timeout=180)
    mapas = {}
    with zipfile.ZipFile(zipcam) as z:
        for nome in z.namelist():
            for k, suf in (("cor", "_Color.jpg"), ("nrm", "_NormalGL.jpg"), ("rug", "_Roughness.jpg"),
                           ("ao", "_AmbientOcclusion.jpg"), ("met", "_Metalness.jpg")):
                if nome.endswith(suf) and "/" not in nome:
                    destino = pasta / f"{asset}_{k}_{res}.jpg"
                    if not destino.exists():
                        destino.write_bytes(z.read(nome))
                    mapas[k] = destino
    dim = [a.get("dimensionX") or 100, a.get("dimensionY") or 100]
    return mapas, {"nome": a.get("displayName", asset), "autores": ["ambientCG"], "licenca": lic,
                   "urls": {"zip": url}, "tamanho_m": [d / 100 for d in dim]}


def baixar(fonte, asset, res="1k"):
    """
    Baixa (ou lê do cache em estudio/vendor/texturas/<fonte>/<asset>/) os mapas
    de um asset CC0. Devolve (mapas, info) ou None se a rede ou a licença falhar.
    info.json no cache guarda a data do download e as URLs (para o licencas.md).
    """
    if res not in ("1k", "2k"):
        raise ValueError("Use 1k ou 2k (o estúdio reduz para no máximo 1024 px)")
    pasta = VENDOR / fonte / asset
    info_cam = pasta / "info.json"
    if info_cam.exists():
        info = json.loads(info_cam.read_text(encoding="utf-8"))
        mapas = {k: pathlib.Path(v) for k, v in info["mapas"].items()}
        if all(c.exists() for c in mapas.values()):
            return mapas, info
    pasta.mkdir(parents=True, exist_ok=True)
    try:
        fn = {"polyhaven": _baixar_polyhaven, "ambientcg": _baixar_ambientcg}[fonte]
        mapas, info = fn(asset, res, pasta)
    except PermissionError:
        raise
    except Exception as e:  # rede bloqueada, asset sumiu, zip quebrado...
        print(f"[texturas] {fonte}/{asset}: download falhou ({type(e).__name__}: {e}); uso o gerador")
        return None
    info.update({"fonte": fonte, "asset": asset, "res": res,
                 "pagina": FONTES[fonte]["pagina"].format(id=asset),
                 "data_download": _dt.date.today().isoformat(),
                 "mapas": {k: str(v) for k, v in mapas.items()}})
    info_cam.write_text(json.dumps(info, ensure_ascii=False, indent=1), encoding="utf-8")
    return mapas, info


def _ler(cam, canais=None):
    im = Image.open(cam)
    im = im.convert("RGB") if canais is None else im.convert(canais)
    return np.asarray(im, np.float32) / 255.0


def _girar(a, nrm=False):
    """Gira 90° (anti-horário) um mapa; no normal map, gira também o vetor (x, y) → (−y, x)."""
    r = np.rot90(a, 1).copy()
    if nrm:
        r = np.stack([-r[..., 1], r[..., 0], r[..., 2]], -1)
    return r


def da_biblioteca(fonte, asset, n=512, rug_alvo=0.7, contraste=1.0, var_rug=1.0, forca=1.0,
                  metalico=0.0, res="1k", formato="jpg", media=0.9, minimo=0.75, extra=None, girar=False):
    """
    Converte um asset baixado para o formato do estúdio (cor de detalhe em cinza,
    ORM, normal) em n px. `extra` = nome em EXTRAS (rachas, lama, encardido) somado
    por cima. `girar` = 90°, para o veio da foto correr ao longo de V.
    Devolve ({cor, orm, nrm, n}, info) ou None (sem rede: o chamador usa o gerador).
    """
    r = baixar(fonte, asset, res)
    if r is None:
        return None
    mapas, info = r
    ch_b = _chave(VERSAO_GERADORES, fonte, asset, res, n, contraste, forca, formato, media, minimo, extra, girar)
    ch_o = _chave(rug_alvo, var_rug, metalico)
    cam = _caminhos(f"{fonte}_{asset}", ch_b, ch_o, formato)
    if all(c.exists() for c in cam.values()):
        return {**cam, "n": n}, info
    rgb = linear(redimensionar(_ler(mapas["cor"]), n))
    lum = 0.2126 * rgb[..., 0] + 0.7152 * rgb[..., 1] + 0.0722 * rgb[..., 2]
    rel = lum / max(float(lum.mean()), 1e-4) - 1.0
    cor = rel * 0.04 * contraste / max(float(rel.std()), 1e-4)
    if "arm" in mapas:
        arm = redimensionar(_ler(mapas["arm"]), n)
        ao, rug, met = arm[..., 0], arm[..., 1], arm[..., 2]
    else:
        rug = redimensionar(_ler(mapas["rug"], "L"), n) if "rug" in mapas else np.full((n, n), 0.7, np.float32)
        ao = redimensionar(_ler(mapas["ao"], "L"), n) if "ao" in mapas else np.ones((n, n), np.float32)
        met = redimensionar(_ler(mapas["met"], "L"), n) if "met" in mapas else np.zeros((n, n), np.float32)
    rug = (rug - rug.mean()) * 0.05 / max(float(rug.std()), 1e-4)
    nrm = _u8_para_nrm(redimensionar(_ler(mapas["nrm"]), n) * 255.0)
    if forca != 1.0:
        nrm = np.stack([nrm[..., 0] * forca, nrm[..., 1] * forca, nrm[..., 2]], -1)
        nrm /= np.linalg.norm(nrm, axis=-1, keepdims=True)
    if girar:
        cor, rug, ao, met, nrm = _girar(cor), _girar(rug), _girar(ao), _girar(met), _girar(nrm, True)
    met = metalico * (met if float(met.max()) > 0.05 else np.ones_like(met))
    if extra is not None:
        ec, er, eh = EXTRAS[extra](n)[:3]
        cor, rug = cor + (ec - 1.0), rug + er
        nrm = misturar_normais(nrm, normal_gl(eh, 4.0 * n / 512))
    cor, rug = _ajustar(cor + 1.0, rug, rug_alvo, media, minimo, var_rug)
    ao = 1.0 - (1.0 - ao) * 0.5          # AO da foto, suavizada (o motor faz a grande)
    if not (cam["cor"].exists() and cam["nrm"].exists()):
        _gravar_cor_nrm(cam, cor, nrm, formato)
    _gravar_orm(cam["orm"], rug, ao, met, formato)
    return {**cam, "n": n}, info


# ==========================================================================
# 5. Blender: UV em metros, nós do material e a troca para o FBX
# ==========================================================================

def _bpy():
    import bpy
    return bpy


def _faces_sel(ob, faces):
    return set(range(len(ob.data.polygons))) if faces is None else set(faces)


def uv_mundo(obj, escala_m=1.0, faces=None, lados=8, eixo=None):
    """
    UV em projeção de caixa, em metros / escala_m. A caixa é um prisma de `lados`
    lados em volta de `eixo` (padrão: Z do mundo), com três faixas de inclinação
    (paredes a 0°, rampas a ±45° e tampas) para o estiramento ficar abaixo de ~10%.
    Nas paredes, V corre ao longo do eixo: o urdume fica na vertical (ou ao longo da
    manga, com eixo = direção do braço) e não emenda entre lados. Usa a pose de descanso.
    """
    from mathutils import Vector
    me = obj.data
    if not me.uv_layers:
        me.uv_layers.new(name="UVMap")
    uv = me.uv_layers.active.data
    sel = _faces_sel(obj, faces)
    ez = Vector(eixo).normalized() if eixo is not None else Vector((0, 0, 1))
    ex = Vector((1, 0, 0)) if abs(ez.x) < 0.9 else Vector((0, 1, 0))
    ex = (ex - ex.dot(ez) * ez).normalized()
    ey = ez.cross(ex)
    passo = 2 * math.pi / lados
    for p in me.polygons:
        if p.index not in sel:
            continue
        n = p.normal
        nx, ny, nz = n.dot(ex), n.dot(ey), n.dot(ez)
        el = math.degrees(math.asin(max(-1.0, min(1.0, nz))))
        faixa = 0 if abs(el) < 22.5 else (1 if abs(el) < 67.5 else 2)
        cos_ = [(lambda co: (co.dot(ex), co.dot(ey), co.dot(ez)))(me.vertices[vi].co) for vi in p.vertices]
        if faixa == 2:                                   # tampa: U = x, V = ±y
            sinal = 1 if nz > 0 else -1
            for li, (x, y, z) in zip(p.loop_indices, cos_):
                uv[li].uv = (x / escala_m, sinal * y / escala_m)
            continue
        k = round(math.atan2(ny, nx) / passo)
        az = k * passo
        e = math.radians(45.0) * (0 if faixa == 0 else (1 if nz > 0 else -1))
        tu = (-math.sin(az), math.cos(az), 0.0)          # tangente "horizontal" do lado k
        tv = (-math.sin(e) * math.cos(az), -math.sin(e) * math.sin(az), math.cos(e))  # sobe pela parede/rampa
        for li, (x, y, z) in zip(p.loop_indices, cos_):
            uv[li].uv = ((x * tu[0] + y * tu[1]) / escala_m, (x * tv[0] + y * tv[1] + z * tv[2]) / escala_m)
    obj["uv_metros"] = True
    return obj


def _ilhas(ob, faces):
    from bpy_extras import mesh_utils
    sel = set(faces)
    out = []
    for ilha in mesh_utils.mesh_linked_uv_islands(ob.data):
        parte = [f for f in ilha if f in sel]
        if parte:
            out.append(parte)
    return out


def _area_uv(uv, p):
    pts = [uv[li].uv for li in p.loop_indices]
    a = 0.0
    for i in range(1, len(pts) - 1):
        a += abs((pts[i] - pts[0]).cross(pts[i + 1] - pts[0])) / 2
    return a


def uv_metros(obj, faces=None, minimo=1e-9):
    """
    Reescala cada ilha do UV existente (MakeHuman, props) para 1 unidade = 1 m,
    em volta do próprio centro, e a traz para perto de 0–1. A forma das ilhas e
    as costuras ficam iguais. Ilhas sem área (UV em 0,0) recebem `uv_mundo`.
    """
    me = obj.data
    uv = me.uv_layers.active.data
    sel = _faces_sel(obj, faces)
    sem_uv = []
    for ilha in _ilhas(obj, sel):
        a3 = sum(me.polygons[f].area for f in ilha)
        a2 = sum(_area_uv(uv, me.polygons[f]) for f in ilha)
        if a2 < minimo * max(a3, 1e-12) or a3 <= 0:
            sem_uv += ilha
            continue
        s = math.sqrt(a3 / a2)
        lis = [li for f in ilha for li in me.polygons[f].loop_indices]
        cu = sum(uv[li].uv.x for li in lis) / len(lis)
        cv = sum(uv[li].uv.y for li in lis) / len(lis)
        for li in lis:
            uv[li].uv = ((uv[li].uv.x - cu) * s, (uv[li].uv.y - cv) * s)
    if sem_uv:
        uv_mundo(obj, 1.0, sem_uv)
    obj["uv_metros"] = True
    return obj


def densidade_uv(obj, faces=None):
    """Unidades de UV por metro (média ponderada pela área) nas faces dadas."""
    me = obj.data
    uv = me.uv_layers.active.data
    sel = _faces_sel(obj, faces)
    a3 = sum(me.polygons[f].area for f in sel)
    a2 = sum(_area_uv(uv, me.polygons[f]) for f in sel)
    return math.sqrt(a2 / max(a3, 1e-12))


def _escalar_uv_material(mat, fator):
    """Escala o UV das faces de `mat` em todos os objetos e traz cada ilha para perto da origem."""
    bpy = _bpy()
    for ob in bpy.data.objects:
        if ob.type != "MESH" or mat.name not in [m.name for m in ob.data.materials if m]:
            continue
        if not ob.get("uv_metros"):
            raise RuntimeError(f"{ob.name}: rode uv_metros/uv_mundo antes de aplicar texturas")
        idx = [i for i, m in enumerate(ob.data.materials) if m and m.name == mat.name]
        faces = [p.index for p in ob.data.polygons if p.material_index in idx]
        uv = ob.data.uv_layers.active.data
        for ilha in _ilhas(ob, faces):
            lis = [li for f in ilha for li in ob.data.polygons[f].loop_indices]
            u0 = math.floor(min(uv[li].uv.x for li in lis) * fator)
            v0 = math.floor(min(uv[li].uv.y for li in lis) * fator)
            for li in lis:
                uv[li].uv = (uv[li].uv.x * fator - u0, uv[li].uv.y * fator - v0)


def _imagem(cam, cor_srgb):
    bpy = _bpy()
    cam = pathlib.Path(cam)
    nome = cam.name
    img = bpy.data.images.get(nome)
    if img is None or pathlib.Path(bpy.path.abspath(img.filepath)) != cam:
        img = bpy.data.images.load(str(cam), check_existing=True)
        img.name = nome
    img.colorspace_settings.name = "sRGB" if cor_srgb else "Non-Color"
    return img


def _grupo_ao():
    bpy = _bpy()
    g = bpy.data.node_groups.get("glTF Material Output")
    if g is None:
        g = bpy.data.node_groups.new("glTF Material Output", "ShaderNodeTree")
        g.interface.new_socket("Occlusion", in_out="INPUT", socket_type="NodeSocketFloat")
    return g


def ligar_mapas(mat, cam, forca_normal=1.0, ao=True):
    """Monta os nós do guia (seção 4) com os 3 mapas. A cor da paleta vira o B do Mix."""
    nt = mat.node_tree
    N, L = nt.nodes, nt.links
    b = next(n for n in N if n.type == "BSDF_PRINCIPLED")
    for n in [n for n in N if n.get("textura_estudio")]:
        N.remove(n)
    ent = b.inputs["Base Color"]
    paleta = tuple(ent.default_value) if not ent.is_linked else tuple(mat["paleta_lin"])
    mat["paleta_lin"] = list(paleta)
    mat["metalico"] = float(b.inputs["Metallic"].default_value) if not b.inputs["Metallic"].is_linked \
        else float(mat.get("metalico", 0.0))

    def novo(tipo, x, y):
        n = N.new(tipo)
        n.location = (b.location.x + x, b.location.y + y)
        n["textura_estudio"] = True
        return n

    ic = novo("ShaderNodeTexImage", -700, 250)
    ic.image = _imagem(cam["cor"], True)
    ic.label = "detalhe (cinza, sRGB)"
    mix = novo("ShaderNodeMix", -350, 250)
    mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
    mix.inputs[0].default_value = 1.0
    mix.inputs[7].default_value = paleta
    mix.label = "detalhe × paleta"
    L.new(ic.outputs["Color"], mix.inputs[6])
    L.new(mix.outputs[2], ent)
    io = novo("ShaderNodeTexImage", -700, -50)
    io.image = _imagem(cam["orm"], False)
    io.label = "ORM (R=AO G=rug B=metal)"
    sep = novo("ShaderNodeSeparateColor", -350, -50)
    L.new(io.outputs["Color"], sep.inputs[0])
    L.new(sep.outputs[1], b.inputs["Roughness"])
    L.new(sep.outputs[2], b.inputs["Metallic"])
    if ao:
        g = novo("ShaderNodeGroup", -100, -350)
        g.node_tree = _grupo_ao()
        L.new(sep.outputs[0], g.inputs[0])
    inn = novo("ShaderNodeTexImage", -700, -400)
    inn.image = _imagem(cam["nrm"], False)
    inn.label = "normal (OpenGL +Y)"
    nm = novo("ShaderNodeNormalMap", -350, -400)
    nm.inputs["Strength"].default_value = forca_normal
    L.new(inn.outputs["Color"], nm.inputs["Color"])
    L.new(nm.outputs["Normal"], b.inputs["Normal"])
    return mat


def aplicar(material, tipo, escala_m, n=512, rug=None, forca=4.0, forca_normal=1.0, metalico=None,
            biblioteca=None, uso="", **parametros):
    """
    Dá a `material` a textura `tipo` com ladrilho de `escala_m` metros.
    - Gera os mapas (procedural) ou converte da biblioteca: biblioteca=("polyhaven", "asset",
      {opções de da_biblioteca}); se o download falhar, usa o gerador `tipo`.
    - Escala o UV das faces do material (UV em metros → 1/escala_m) em todos os objetos.
    - Monta Image → Mix(MULTIPLY, paleta) → Base Color; ORM → Roughness/Metallic/AO;
      normal → Normal Map. Emissivos são recusados (ficam limpos).
    `rug` = rugosidade média (padrão: a do material, que veio do design).
    """
    bpy = _bpy()
    mat = material if not isinstance(material, str) else bpy.data.materials[material]
    b = next(n_ for n_ in mat.node_tree.nodes if n_.type == "BSDF_PRINCIPLED")
    if b.inputs["Emission Strength"].default_value > 0 and tuple(b.inputs["Emission Color"].default_value)[:3] != (0, 0, 0):
        raise ValueError(f"{mat.name} é emissivo: fica limpo, sem textura")
    if mat.get("escala_m"):
        raise RuntimeError(f"{mat.name} já tem textura (o UV já foi escalado)")
    rug_alvo = float(b.inputs["Roughness"].default_value) if rug is None else rug
    if metalico is None:
        metalico = float(b.inputs["Metallic"].default_value)
    origem, info, cam = "gerada pelo estúdio", None, None
    if biblioteca:
        fonte, asset = biblioteca[0], biblioteca[1]
        opc = dict(biblioteca[2]) if len(biblioteca) > 2 else {}
        esc_lib = opc.pop("escala_m", escala_m)
        r = da_biblioteca(fonte, asset, n=n, rug_alvo=rug_alvo, metalico=metalico, **opc)
        if r is not None:
            cam, info = r
            origem = FONTES[fonte]["nome"]
            escala_m = esc_lib
        else:
            origem = "gerada pelo estúdio (plano B: download falhou)"
    if cam is None:
        cam = gerar(tipo, n=n, rug_alvo=rug_alvo, forca=forca, metalico=metalico, **parametros)
    ligar_mapas(mat, cam, forca_normal)
    _escalar_uv_material(mat, 1.0 / escala_m)
    mat["escala_m"] = escala_m
    mat["textura"] = json.dumps({"tipo": tipo, "origem": origem, "n": cam["n"],
                                 "mapas": {k: str(cam[k]) for k in ("cor", "orm", "nrm")},
                                 "asset": info.get("asset") if info else None})
    REGISTRO.append({
        "material": mat.name, "tipo": tipo, "origem": origem, "escala_m": escala_m, "n": cam["n"],
        "rug": round(rug_alvo, 2), "uso": uso,
        "asset": info.get("nome") if info else None, "id": info.get("asset") if info else None,
        "pagina": info.get("pagina") if info else None, "licenca": info.get("licenca") if info else "CC0 (gerada pelo estúdio)",
        "autores": info.get("autores") if info else None, "data": info.get("data_download") if info else _dt.date.today().isoformat(),
        "mapas": {k: pathlib.Path(cam[k]).name for k in ("cor", "orm", "nrm")},
    })
    return mat


# ---- FBX: o exportador só leva imagens ligadas direto no Principled ----

def _assar_cor(mat, pasta):
    info = json.loads(mat["textura"])
    det = linear(_ler(info["mapas"]["cor"], "L"))
    pal = np.asarray(mat["paleta_lin"][:3], np.float32)
    rgb = srgb(det[..., None] * pal[None, None, :])
    cam_c = pasta / f"{mat.name}_fbx_cor.jpg"
    _salvar(cam_c, (rgb * 255 + 0.5).astype(np.uint8), "RGB", "jpg")
    orm = _ler(info["mapas"]["orm"])
    cam_r = pasta / f"{mat.name}_fbx_rug.jpg"
    _salvar(cam_r, (orm[..., 1] * 255 + 0.5).astype(np.uint8), "L", "jpg")
    return cam_c, cam_r


def assar_fbx(pasta=None):
    """
    Liga a cor final (paleta × detalhe, assada) direto em Base Color e a rugosidade
    em cinza direto em Roughness, em cada material texturizado. O metálico volta a
    ser constante. Devolve o estado para `restaurar_fbx`.
    """
    bpy = _bpy()
    pasta = pathlib.Path(pasta or (GERADO / "fbx"))
    estado = []
    for mat in bpy.data.materials:
        if not mat.get("textura") or not mat.users:
            continue
        nt = mat.node_tree
        b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        cam_c, cam_r = _assar_cor(mat, pasta)
        ligs = [(l.from_socket, l.to_socket) for l in nt.links
                if l.to_node == b and l.to_socket.name in ("Base Color", "Roughness", "Metallic")]
        for l in [l for l in nt.links if l.to_node == b and l.to_socket.name in ("Base Color", "Roughness", "Metallic")]:
            nt.links.remove(l)
        nc = nt.nodes.new("ShaderNodeTexImage")
        nc.image = _imagem(cam_c, True)
        nr = nt.nodes.new("ShaderNodeTexImage")
        nr.image = _imagem(cam_r, False)
        nt.links.new(nc.outputs["Color"], b.inputs["Base Color"])
        nt.links.new(nr.outputs["Color"], b.inputs["Roughness"])
        met_antes = b.inputs["Metallic"].default_value
        b.inputs["Metallic"].default_value = float(mat.get("metalico", 0.0))
        estado.append((mat.name, ligs, nc.name, nr.name, met_antes))
    return estado


def restaurar_fbx(estado):
    bpy = _bpy()
    for nome, ligs, nc, nr, met in estado:
        mat = bpy.data.materials[nome]
        nt = mat.node_tree
        for n in (nc, nr):
            nt.nodes.remove(nt.nodes[n])
        for a, b_ in ligs:
            nt.links.new(a, b_)
        next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED").inputs["Metallic"].default_value = met


def registrar_no_fbx():
    """Faz o exportar_fbx do estúdio (humano.py) assar antes e restaurar depois."""
    import humano
    par = (assar_fbx, restaurar_fbx)
    if par not in humano.GANCHOS_FBX:
        humano.GANCHOS_FBX.append(par)


def tabela_licencas(titulo):
    """Markdown do licencas.md a partir do REGISTRO (uma linha por textura)."""
    linhas = [f"# {titulo}: licenças das texturas", "",
              "Gerado pelo `materiais.py` a cada build (não edite à mão). Fontes permitidas: Poly Haven e",
              "ambientCG, as duas **CC0 1.0** (domínio público, uso comercial livre, sem crédito",
              "obrigatório), ou textura gerada por código pelo estúdio (`estudio/texturas.py`).",
              "Nenhuma textura tem logo, texto ou produto de marca.", "",
              "| Textura (asset) | Fonte | Link | Licença | Data | Material (onde foi usada) |",
              "|---|---|---|---|---|---|"]
    for r in REGISTRO:
        if r["id"]:
            nome = f"{r['asset']} (`{r['id']}`)" + (f", de {', '.join(r['autores'])}" if r.get("autores") else "")
            fonte, link, lic = r["origem"], r["pagina"], "CC0 1.0"
        else:
            nome = f"`{r['tipo']}` procedural ({r['mapas']['cor'].rsplit('_', 1)[0]})"
            fonte, link, lic = r["origem"], "`estudio/texturas.py`", "CC0 (gerada pelo estúdio)"
        linhas.append(f"| {nome} | {fonte} | {link} | {lic} | {r['data']} | `{r['material']}`: {r['uso']} |")
    linhas += ["", "Licença das bibliotecas: as APIs do Poly Haven e do ambientCG não trazem campo de licença",
               "por asset; `texturas._licenca` recusa o asset se um dia trouxerem e não for CC0. As duas",
               "bibliotecas publicam todo o acervo em CC0 1.0.", ""]
    return "\n".join(linhas)
