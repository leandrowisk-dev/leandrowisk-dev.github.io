"""Chapéu de palha trançada em espiral (setor Props): a parte geral, para qualquer camponês.

    from comum import chapeu as CH
    F = CH.Feitio(aba=(223, 236), copa=(93, 106), altura=95, mordida=CH.Mordida(graus=-38), ...)
    ob = CH.chapeu(F, "cheia", mats, amarra="fita")     # ou "cordao" (com `cordao=pontos`) ou None
    pintor = CH.pintor(F, cores)                        # cores: base, crista, vale (e mancha)

`Feitio()` sem nada é o chapéu da Constança Gil, vértice por vértice (o dela continua em constanca-gil/props.py).
Referencial em mm: origem = centro da copa, no plano em que ela encontra a aba; +Z para cima; -Y = frente;
ângulo `th` = 0 na frente e 90° em +X (lado esquerdo de quem veste).
`rel` na palha = (ângulo, mm do centro medidos pela trança). Uma malha só, UV sem espelho nem sobreposição.
"""
import math
import pathlib
import sys
from dataclasses import dataclass, field

import bpy  # noqa: F401  (carrega o mathutils)
import numpy as np
from mathutils import Vector

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3] / "estudio"))
import props_base as B                                                       # noqa: E402

ZONAS = {"cordao": 13, "copa": 14, "aba": 15, "aba_borda": 16, "palha_dentro": 17, "ponta_solta": 18, "no": 19, "fita": 20,
         "fiapo": 21}


@dataclass
class Mordida:
    """Pedaço que falta na borda. `perfil` = (posição de -1 a 1, fundo de 0 a 1); `leve` = o mesmo, com menos pontos."""
    graus: float = -38.0
    largura: float = 60.0
    fundo: float = 24.0
    perfil: tuple = ((-1, 0), (-.93, .20), (-.82, .55), (-.52, .86), (-.16, .70), (.10, .97), (.46, 1.0), (.74, .66), (.90, .24), (1, 0))
    leve: tuple = ((-1, 0), (-.45, .92), (.45, 1.0), (1, 0))
    # palha rasgada para fora do corte: (posição, comprimento, desvio em graus)
    fiapos: tuple = ((-.70, 13, -34), (-.40, 8, 10), (-.05, 17, 26), (.22, 10, -18), (.50, 15, 12), (.70, 9, 40))


def _cai(th):
    return 6.5 + 5.5 * math.cos(th) - 1.5 * math.cos(2 * th - 1)             # 12° na frente, 1 a 5 atrás


def _onda(th):
    return 3.6 * math.sin(3 * th + .5) + 2.0 * math.sin(5 * th + 2.1)


def _borda(th):
    fim = 1.3 * math.sin(4 * th + .7) + .9 * math.sin(7 * th + 2)
    k = math.remainder(th - 2.5, 2 * math.pi)                # onde a última volta da trança acaba
    return fim - 5.0 * float(B.suave(0, .30, k)) * float(B.suave(1.5, .30, k))


def _alto(e, z, th):
    return (1.4 * math.sin(th * 2 + .6) - .8) * float(B.suave(45, 66, z))


@dataclass
class Feitio:
    """Medidas de um chapéu, em mm. Os padrões são os da Constança."""
    copa: tuple = (85.0, 98.0)                               # meia largura (x) e meio comprimento (y), por fora
    altura: float = 70.0
    aba: tuple = (168.0, 168.0)                              # raio da borda em x e em y, contado do centro
    esp: float = 4.0
    tranca: float = 12.0
    torto: tuple = (1.5, 2.0)                                # quanto o alto da copa foge do centro
    cai: object = _cai                                       # queda da aba em graus, por ângulo
    onda: object = _onda                                     # sobe e desce da borda
    borda: object = _borda                                   # irregularidade do raio da borda
    alto: object = _alto                                     # amassado da copa: (e, z, th) -> dz
    # anéis da copa (escala, z) e da aba (0 a 1), de cima para fora
    aneis: dict = field(default_factory=lambda: {"cheia": [(.42, 69.6), (.76, 67.6), (.925, 61.5), (.985, 47), (1.0, 22), (1.03, 1.5)],
                                                 "leve": [(.80, 68), (.97, 52), (1.03, 1)]})
    abas: dict = field(default_factory=lambda: {"cheia": [.30, .66, 1.0], "leve": [.5, 1.0]})
    centro_z: tuple = (68.4, 69.0)                           # ponto do meio do alto; e o que mede a trança
    dentro: dict = field(default_factory=lambda: {"cheia": [(.94, 45, 46), (.84, 63.0, 66)], "leve": [(.84, 63.0, 66)]})
    lados: dict = field(default_factory=lambda: {"cheia": 40, "leve": 18})
    disco: dict = field(default_factory=lambda: {"cheia": 3, "leve": 1})     # quantos anéis entram no UV do alto
    soltas: tuple = (.35, .9, 1.22, 1.9, 2.52, 2.62, 3.3, 3.75, 4.3, 4.8, 5.05, 5.7)
    mordida: object = None
    fita: tuple = (2.0, 24.0, 1.8)                           # da altura, à altura, espessura (só com amarra="fita")
    fita_fim: float = 1.9                                    # ângulo onde a fita se sobrepõe
    raios: tuple = ((0, 88, 160, 238, 268), (2, 90, 92, 168, 178))           # mm pela trança -> raio: espaça os colmos
    voltas: int = 21


def ponto_da_aba(F, t, th, falta=0.0):
    """(raio, z) da face de cima da aba: `t` de 0 (copa) a 1 (borda); `falta` = mm comidos da borda."""
    r0 = 1 / math.hypot(math.sin(th) / F.copa[0], math.cos(th) / F.copa[1])
    R = F.aba[0] if F.aba[0] == F.aba[1] else 1 / math.hypot(math.sin(th) / F.aba[0], math.cos(th) / F.aba[1])
    larg = R + F.borda(th) - r0
    if falta:
        t = t - falta / larg
    r = r0 + larg * t
    return r, -(r - r0) * math.tan(math.radians(F.cai(th))) + F.onda(th) * t * t


def ponto_da_copa(F, e, z, th, fora=0.0):
    """Ponto da copa: escala da elipse, altura; um pouco torta, com o alto amassado."""
    b = 1.6 * math.sin(2 * th + 1) * z / F.altura + fora
    return ((F.copa[0] * e + b) * math.sin(th) + F.torto[0] * z / F.altura, -(F.copa[1] * e + b) * math.cos(th) + F.torto[1] * z / F.altura,
            z + F.alto(e, z, th))


def _polar(r, z, th):
    return (r * math.sin(th), -r * math.cos(th), z)


def _mais(p, d):
    r = math.hypot(p[0], p[1])
    return (p[0] * (1 + d / r), p[1] * (1 + d / r))


def _colunas_da_borda(F, versao, ths):
    """[(ângulo, mm comidos)] por gomo da aba: o primeiro é a coluna, os outros são os pontos da mordida."""
    n = len(ths)
    if F.mordida is None:
        return [[(th, 0.0)] for th in ths]
    m = F.mordida
    th0 = math.radians(m.graus) % (2 * math.pi)
    meia = m.largura / 2 / ponto_da_aba(F, 1, th0)[0]
    perfil = m.perfil if versao == "cheia" else m.leve
    xs, fs = [th0 + u * meia for u, _ in perfil], [f * m.fundo for _, f in perfil]
    out = []
    for j, th in enumerate(ths):
        fim = ths[j] + 2 * math.pi / n
        extra = [(x, f) for x, f in zip(xs, fs) if th + .004 < x < fim - .004]
        out.append([(th, float(np.interp(th, xs, fs, 0, 0)))] + extra)
    return out


class _Anel:
    """Uma volta da pele: por coluna, uma lista de (ponto, ângulo, mm pela trança)."""

    def __init__(self, gomos):
        self.g = gomos

    @classmethod
    def simples(cls, pts, ths, v):
        return cls([[(p, t, v)] for p, t in zip(pts, ths)])

    def trecho(self, j):
        """Pontos da coluna j à seguinte, com o ângulo sempre a crescer."""
        n = len(self.g)
        p, t, v = self.g[(j + 1) % n][0]
        return self.g[j] + [(p, self.g[j][0][1] + 2 * math.pi / n, v)]


def chapeu(F=None, versao="cheia", mats=None, amarra=None, cordao=None, nome="chapeu"):
    """
    O chapéu inteiro. `mats` = {"palha": ..., "linho": ... (cordão), "burel": ... (fita)}.
    `amarra`: None; "cordao" = fio por baixo do queixo, com `cordao` = pontos (mm) da direita (-X) à esquerda (+X),
    onde vai o nó (ver `cordao_no_rosto`); "fita" = tira de pano em volta da copa (na leve, só cor).
    """
    F = F or Feitio()
    cheia = versao == "cheia"
    M = B.Malha()
    n = F.lados[versao]
    ths = [2 * math.pi * k / n for k in range(n)]
    e_ = F.esp
    copa, abat = F.aneis[versao], F.abas[versao]
    PA = "palha"
    # v = distância do centro medida pela superfície (na frente), para a trança
    linhas = [("copa", [ponto_da_copa(F, e, z, t) for t in ths]) for e, z in copa]
    linhas += [("aba", [_polar(*ponto_da_aba(F, t, th), th) for th in ths]) for t in abat]
    tx, ty = F.torto
    v = [B.dist(linhas[0][1][0], (tx, ty, F.centro_z[1]))]
    for a, b in zip(linhas, linhas[1:]):
        v.append(v[-1] + float(np.mean([B.dist(p, q) for p, q in zip(a[1], b[1])])))
    col = _colunas_da_borda(F, versao, ths)

    def pele(A, C, zona, grupo, ilha, uv, dens=1.0, mat=PA):
        """`uv`(ponto, ângulo, v, lado 0 ou 1). Onde a borda tem mais pontos que o anel de dentro, abre em triângulos."""
        for j in range(n):
            P, Q = A.trecho(j), C.trecho(j)
            i_ = ilha(j) if callable(ilha) else ilha
            if len(P) == len(Q):
                fs = [((P[i], 0), (P[i + 1], 0), (Q[i + 1], 1), (Q[i], 1)) for i in range(len(P) - 1)]
            else:
                L = {"P": (P, 0), "Q": (Q, 1)}
                fs = [[(L[w][0][i], L[w][1]) for w, i in t] for t in B.ziper([p[0] for p in P], [q[0] for q in Q])]
            for f in fs:
                M.f("chapeu", [c[0] for c, _ in f], [uv(*c, l_) for c, l_ in f], zona, grupo, i_, mat, [(c[1], c[2]) for c, _ in f], dens)

    plano = lambda p, t, w, l_: (p[0], p[1])                                  # noqa: E731
    disco = lambda p, t, w, l_: (w * math.sin(t), -w * math.cos(t))           # noqa: E731  achata sem encolher: raio = comprimento da pele
    rm = (F.copa[0] + F.copa[1]) / 2
    tira = lambda p, t, w, l_: (rm * t, w)                                    # noqa: E731
    metade = lambda nome_: (lambda j: f"{nome_}{2 * j // n}")                 # noqa: E731
    nt = F.disco[versao]
    centro = (tx, ty, F.centro_z[0])
    for j in range(n):
        k, t0 = (j + 1) % n, ths[j]
        q = (linhas[0][1][j], linhas[0][1][k], centro)
        t1 = t0 + 2 * math.pi / n
        M.f("chapeu", q, ((v[0] * math.sin(t0), -v[0] * math.cos(t0)), (v[0] * math.sin(t1), -v[0] * math.cos(t1)), (0, 0)),
            "copa", "copa", "alto", PA, [(t0, v[0]), (t1, v[0]), ((t0 + t1) / 2, 0)])
    nc = len(copa)
    An = [_Anel.simples(ps, ths, w) for (_, ps), w in zip(linhas, v)]
    An[-1] = _Anel([[(_polar(*ponto_da_aba(F, 1.0, t, f), t), t, v[-1] - f) for t, f in g] for g in col])
    pintada = amarra == "fita" and not cheia                 # na leve a fita é a volta de baixo da copa
    for i in range(len(An) - 1):
        uvf = disco if i + 1 < nt else tira if i + 1 < nc else plano
        fi = pintada and i + 1 == nc - 1
        pele(An[i], An[i + 1], "fita" if fi else "copa" if i + 1 < nc else "aba", "copa" if i + 1 < nc else "aba",
             "alto" if i + 1 < nt else metade("fita") if fi else metade("lado") if i + 1 < nc else metade("aba"), uvf, mat="burel" if fi else PA)
    # borda, lado de baixo e por dentro
    baixo = _Anel([[(_polar(ponto_da_aba(F, 1, t, f)[0] - 1.2, ponto_da_aba(F, 1, t, f)[1] - e_ * .8, t), t, v[-1] - f) for t, f in g] for g in col])
    grossa = _Anel([[(p, t, w + e_) for p, t, w in g] for g in baixo.g])
    pele(An[-1], grossa, "aba_borda", "aba", metade("aba"), lambda p, t, w, l_: _mais(p, (e_ + 1) * l_))
    rec = [baixo]
    vi = v[nc - 1]
    meio = [t for t in abat[:-1]] if F.mordida else [.5]     # aba larga: o avesso acompanha a onda da face de cima
    if cheia:
        for t in meio[::-1]:
            w = vi + (v[-1] - vi) * t if F.mordida else (v[-1] + vi) / 2
            rec.append(_Anel.simples([_polar(ponto_da_aba(F, t, th)[0], ponto_da_aba(F, t, th)[1] - e_, th) for th in ths], ths, w))
    rec.append(_Anel.simples([ponto_da_copa(F, .98, -e_ + 1, th) for th in ths], ths, vi))
    for a, b in zip(rec, rec[1:]):
        pele(a, b, "palha_dentro", "baixo", metade("baixo"), plano, .6)
    ant = rec[-1]
    for e, z, sobe in F.dentro[versao]:
        d = _Anel.simples([ponto_da_copa(F, e, z, th) for th in ths], ths, vi - sobe)
        pele(ant, d, "palha_dentro", "dentro", "dentro", tira, .4)
        ant = d
    pts = [g[0][0] for g in ant.g]
    M.f("chapeu", pts, [(p[0], p[1]) for p in pts], "palha_dentro", "dentro", "dentro_alto", PA, [(t, 60) for t in ths], .4)
    if cheia:
        _pontas(M, F, v[-1])
        if F.mordida:
            _fiapos(M, F, v[-1])
        if amarra == "fita":
            _fita(M, F, ths)
    if amarra == "cordao":
        por_cordao(M, cordao, cheia)
    usa = ["palha"] + {"cordao": ["linho"], "fita": ["burel"]}.get(amarra, [])
    return B.montar(M, nome, {k: mats[k] for k in usa}, ZONAS)


# ==========================================================================
# O que escapa e o que amarra
# ==========================================================================

def _colmo(M, parte, base, dire, comp, lado, zona, rel):
    """Um colmo solto: três faces que acabam em ponta."""
    ponta, up = base + dire * (comp + 1.5), Vector((0, 0, 1))
    c = [tuple(p) for p in (base + lado * 1.0 - up * .8, base - lado * 1.0 - up * .8, base + up * 1.0)]
    for q in range(3):
        M.f(parte, (c[q], c[(q + 1) % 3], tuple(ponta)), ((-1, 0), (1, 0), (0, comp + 1.5)), zona, f"{parte}{q}", f"{parte}{q}", "palha", [rel] * 3)


def _pontas(M, F, v):
    """Pontas de palha que escapam da borda."""
    for i, th in enumerate(F.soltas):
        r, z = ponto_da_aba(F, 1, th)
        comp = 8 + 8 * abs(math.sin(i * 2.3))
        d = th + (1.12 + .22 * math.sin(i * 1.7)) * (1 if i % 4 else -1)     # quase rente à borda, no sentido da trança
        _colmo(M, f"pt{i}", Vector(_polar(r - 1.5, z - 1.6, th)), Vector((math.sin(d), -math.cos(d), .25 * math.sin(i * 3.1))), comp,
               Vector((math.cos(th), math.sin(th), 0)), "ponta_solta", (th, v))


def _fiapos(M, F, v):
    """Colmos rasgados na mordida: saem do corte para fora, cada um para o seu lado."""
    m = F.mordida
    th0 = math.radians(m.graus)
    meia = m.largura / 2 / ponto_da_aba(F, 1, th0)[0]
    us, fs = zip(*m.perfil)
    for i, (u, comp, desvio) in enumerate(m.fiapos):
        th = th0 + u * meia
        r, z = ponto_da_aba(F, 1, th, float(np.interp(u, us, fs)) * m.fundo)
        d = th + math.radians(desvio)
        _colmo(M, f"fi{i}", Vector(_polar(r - 2, z - 1.6, th)), Vector((math.sin(d), -math.cos(d), -.10 - .22 * (i % 3))).normalized(), comp,
               Vector((math.cos(th), math.sin(th), 0)), "fiapo", (th, v - m.fundo))


def _fita(M, F, ths):
    """Tira de pano em volta da copa, com espessura em cima e uma ponta sobreposta, costurada."""
    z0, z1, esp = F.fita
    ez, zz = zip(*sorted(((z, e) for e, z in F.aneis["cheia"])))              # escala da copa em cada altura
    n = len(ths)
    q = lambda z, th, fora: ponto_da_copa(F, float(np.interp(z, ez, zz)), z, th, fora)        # noqa: E731
    onda = lambda th: .8 * math.sin(3 * th + 1) + .6 * math.sin(5 * th)       # noqa: E731  nunca assenta a direito
    R = [[q(z0 + onda(t) * .3, t, esp + .5) for t in ths], [q(z1 + onda(t), t, esp) for t in ths], [q(z1 + onda(t) - .4, t, -.8) for t in ths]]
    rm = (F.copa[0] + F.copa[1]) / 2 + esp
    h = (0, z1 - z0, z1 - z0 + esp + .8)
    for i in range(2):
        for j in range(n):
            k, t0 = (j + 1) % n, ths[j]
            t1 = t0 + 2 * math.pi / n
            uv = [(rm * t0, h[i]), (rm * t1, h[i]), (rm * t1, h[i + 1]), (rm * t0, h[i + 1])]
            M.f("fita", (R[i][j], R[i][k], R[i + 1][k], R[i + 1][j]), uv, "fita", "fita" if i == 0 else "fita_alto", f"fita{2 * j // n}", "burel")
    # a ponta: 34 mm de pano dobrado por cima do começo, um pouco torta
    a0, a1 = F.fita_fim, F.fita_fim + 34 / rm
    C = lambda t, s, fora: q(z0 + (z1 - z0) * s + onda(t) + (1.6 if s else 1.2) * (t - a0) / (a1 - a0), t, fora)      # noqa: E731
    am = (a0 + a1) / 2
    frente = [[C(t, s, f) for t, f in ((a0, esp + .1), (am, 2 * esp + .5), (a1, 2 * esp + .5))] for s in (0, 1)]
    fundo = [C(a1, s, esp - .4) for s in (0, 1)]
    for i in range(2):
        p = (frente[0][i], frente[0][i + 1], frente[1][i + 1], frente[1][i])
        M.f("fponta", p, [(17 * (i + a), 22 * b) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))], "fita", "fponta", "fponta", "burel")
    M.f("fponta", (frente[0][2], fundo[0], fundo[1], frente[1][2]), [(34, 0), (38, 0), (38, 22), (34, 22)], "fita", "fpontab", "fponta", "burel")
    alto = [C(t, 1, f) for t, f in ((a0, esp - .6), (am, esp - .4), (a1, esp - .4))]
    for i in range(2):
        M.f("fponta", (frente[1][i], frente[1][i + 1], alto[i + 1], alto[i]), [(17 * (i + a), 22 + 2 * b) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))],
            "fita", "fpontac", "fponta", "burel")


def cordao_no_rosto(rosto, queixo):
    """Cordão justo: `rosto` = [(mm do chapéu ao queixo, meia largura)], `queixo` = direção para baixo.
    Do lado direito (-X), por baixo do queixo, ao esquerdo."""
    P = [(-x, d) for d, x in rosto] + [(x, d) for d, x in reversed(rosto[:-1])]
    return [tuple(Vector((x, 0, -2)) + Vector(queixo) * d) for x, d in P]


def por_cordao(M, pts, cheia, altura_no=145.0, raio=2.0):
    """Cordão de linho por baixo do queixo; na cheia, com nó à esquerda e duas pontas que caem a prumo."""
    r = raio
    if not cheia:
        k = [0, 3, 6, len(pts) // 2, len(pts) - 7, len(pts) - 4, len(pts) - 1]
        A = B.tubo_no_caminho([pts[i] for i in k], r * 1.2, 3)
        B.loft(M, "cordao", A, "cordao", "cordao", "cordao", "linho")
        return
    A = B.tubo_no_caminho(pts, r, 4)
    B.loft(M, "cordao", A, "cordao", "cordao", lambda i, j: f"cordao{i * 2 // (len(A) - 1)}", "linho")
    i = next(k for k in range(len(pts) - 1, 0, -1) if pts[k][2] < pts[-1][2] - altura_no)
    c = Vector(pts[i])
    t = (Vector(pts[i + 1]) - Vector(pts[i - 1])).normalized()
    f = Vector((1, -.55, 0)).normalized()
    f = (f - f.dot(t) * t).normalized()
    q = t.cross(f)
    volta = [c + q * (4.4 * math.cos(a)) + f * (1.2 + 3.2 * math.sin(a)) + t * (2.2 * math.sin(a * .5)) for a in (2 * math.pi * k / 7 for k in range(8))]
    A = B.tubo_no_caminho([tuple(p) for p in volta], 2.1, 4)
    B.loft(M, "no", A, "no", "no", "no", "linho")
    for s, comp, ab in ((1, 34, .30), (-1, 26, -.22)):
        p0 = c + f * 3.0
        cam = [p0, p0 + f * 3.4 + Vector((0, ab * 14, -5)), p0 + f * 3.6 + Vector((0, ab * 26, -comp * .55)), p0 + f * 2.2 + Vector((0, ab * 28, -comp))]
        A = B.tubo_no_caminho([tuple(p) for p in cam], [1.9, 1.9, 1.8, 2.5], 4)
        nome = f"ponta{s}"
        B.loft(M, nome, A, "cordao", "cordao", nome, "linho")
        B.tampa(M, nome, A[-1], "cordao", "fim", nome + "f", "linho", (1, 0, 0), (0, 1, 0))


# ==========================================================================
# Pintura: por texel, com os campos de props_base.campos
# ==========================================================================

def trama_palha(F, th, v, loc):
    """Trança costurada em espiral: (tom -1 a 1, altura mm, sombra 0–1 da emenda entre voltas, lugar na trança 0-1)."""
    x = v / F.tranca - th / (2 * np.pi)
    volta = np.floor(x)
    f = x - volta                                            # 0 = lado de dentro da trança, 1 = de fora
    phi = 2 * np.pi * volta + th
    # comprimento ao longo da espiral; o raio cresce no disco, para na copa e volta a crescer na aba
    tab_phi = np.linspace(-7, 2 * np.pi * F.voltas, 5000)
    vc = (tab_phi / (2 * np.pi) + .5) * F.tranca
    r = np.interp(vc, *F.raios)
    s = np.interp(phi, tab_phi, np.cumsum(r) * (tab_phi[1] - tab_phi[0]))
    y = np.abs(2 * f - 1)
    lado = f > .5
    a = s / 6.2 + .95 * y + .5 * lado                        # espinha: os cinco colmos dobram na beira
    q = np.floor(a)
    g = a - q
    colmo = np.sin(np.pi * np.clip(g, 0, 1)) ** .6
    acaso = np.modf(np.abs(np.sin(q * 12.9898 + volta * 78.233 + lado * 37.7)) * 43758.5453)[0]
    fibra = B.ruido(np.stack([a * 6.2, y * 6, volta * 5], -1), .8, 91, 2, (1, 8, 1))
    # cada volta entra por baixo da anterior: desce em rampa e cai no fim
    degrau = 1.7 * (1 - f) * 1.0 + .3
    cai = B.suave(.0, .09, f)
    alt = degrau * cai + .55 * colmo * B.suave(1.0, .82, y) + .05 * fibra
    sombra = 1 - B.suave(.0, .16, f) * B.suave(1.0, .93, f)
    return .8 * (acaso - .5) * 2 + .25 * fibra, alt, np.clip(.85 * sombra + .55 * (1 - colmo), 0, 1), f


def pintar_palha(F, cores, loc, zona, rel, velha=0.0):
    """(cor, rugosidade, altura) da palha. `cores` = base, crista, vale (lineares; `mancha` se `velha` > 0)."""
    tom, alt, sombra, _ = trama_palha(F, rel[:, 0], rel[:, 1], loc)
    m = B.ruido(loc, 60, 5, 3)
    base = B.tinta(np.broadcast_to(cores["base"], (len(loc), 3)), cores["crista"], np.clip(.35 + .55 * tom + .3 * m, 0, 1))
    base = base * (1 + .10 * np.minimum(tom, 0))[:, None]
    r = np.hypot(loc[:, 0], loc[:, 1])
    if velha:                                                # manchas de chuva e suor na copa; pó e sol na aba
        n_ = B.ruido(loc, 46, 61, 3)
        na_copa = B.suave(130, 104, r)
        base = B.tinta(base, cores["mancha"] * .93, velha * na_copa * (.45 + .55 * B.suave(-.05, .30, n_)))
        beira = np.exp(-((n_ - .06) / .045) ** 2) * na_copa  # a água para e deixa risca
        base = B.tinta(base, cores["vale"], velha * (.34 * beira + .30 * B.suave(.10, .45, n_) * na_copa))
        base = B.tinta(base, cores["mancha"] * .82, .60 * velha * B.suave(-.10, .40, B.ruido(loc, 85, 62, 3)) * B.suave(110, 170, r))
        base = B.tinta(base, cores["vale"] * .55, .80 * velha * B.suave(.72, .95, tom) * B.suave(.0, .35, B.ruido(loc, 40, 63, 2)))      # colmo podre
    base = B.tinta(base, cores["vale"], np.clip(.80 * sombra + .25 * np.clip(-m, 0, 1), 0, 1))
    pe = sum(F.copa) / 2 + 3.5
    base *= (1 - .22 * np.exp(-((r - pe) / 9) ** 2) * (loc[:, 2] < 14))[:, None]              # suor e pó no pé da copa
    base[zona == ZONAS["palha_dentro"]] *= .80
    bd = (zona == ZONAS["aba_borda"]) | (zona == ZONAS["ponta_solta"]) | (zona == ZONAS["fiapo"])
    base[bd] = B.tinta(base, cores["crista"], .45)[bd]
    alt = np.where(bd, .5 * alt, alt)
    if F.mordida:                                            # o corte: palha partida, mais escura e esfiapada
        a = np.degrees(np.arctan2(loc[:, 0], -loc[:, 1])) - F.mordida.graus
        a = (a + 180) % 360 - 180
        r0 = ponto_da_aba(F, 1, math.radians(F.mordida.graus))[0]
        perto = B.suave(.62 * F.mordida.largura, .42 * F.mordida.largura, np.abs(np.radians(a)) * r0) * B.suave(r0 - 42, r0 - 26, r)
        rasgo = perto * B.suave(-.1, .5, B.ruido(loc, 4.5, 64, 3))
        base = B.tinta(base, cores["vale"] * .8, .60 * rasgo * (zona != ZONAS["fiapo"]))
        alt = alt - .5 * rasgo
    return base, np.clip(.60 + .22 * sombra - .03 * tom, .5, .9), alt


def pintar_cordao(rel, loc, base, vale):
    """Cordão de linho torcido: `rel` = (perímetro, comprimento)."""
    t = ((rel[:, 1] * .55 + rel[:, 0]) / 2.6) % 1
    perna = np.sin(np.pi * t)
    m = B.ruido(loc, 9, 81, 3)
    cor = B.tinta(np.broadcast_to(base, (len(rel), 3)), vale * .8, np.clip(.9 - 1.1 * perna + .2 * m, 0, 1))
    return cor, np.full(len(rel), .92, np.float32), .5 * perna


def pintar_fita(F, loc, base, crista, vale):
    """Tira de lã grossa em volta da copa: trama aberta, beira puída, ponto cru na sobra."""
    th = np.arctan2(loc[:, 0], -loc[:, 1]) % (2 * np.pi)
    rm = (F.copa[0] + F.copa[1]) / 2
    x, z = th * rm, loc[:, 2]
    x = x + .5 * B.ruido(loc, 9, 71, 2)
    a, b = np.sin(np.pi * x / 1.25), np.sin(np.pi * z / 1.25)
    par = (np.floor(x / 1.25) + np.floor(z / 1.25)) % 2
    fio = np.where(par > .5, np.abs(a) ** .7, np.abs(b) ** .7)
    m = B.ruido(loc, 22, 72, 3)
    cor = B.tinta(np.broadcast_to(vale, (len(loc), 3)), base, B.suave(.05, .75, fio + .25 * m))
    cor = B.tinta(cor, crista, np.clip(.45 * B.suave(.55, 1, fio) + .5 * np.clip(m, 0, 1), 0, 1))
    z0, z1, _ = F.fita
    beira = np.maximum(B.suave(z1 - 3.4, z1 - .5, z), B.suave(z0 + 5, z0, z))
    cor = B.tinta(cor, vale, .55 * beira * (.6 + .4 * m))
    # costura da ponta: cinco pontos de linha crua
    d = (th - F.fita_fim) * rm
    s = np.abs(d - 29) < .9
    s = s & (np.abs((z - z0) % 4.4 - 2.2) < 1.35) & (z < z1 + 1)
    cor[s] = crista * 1.9
    return np.clip(cor, 0, 1), np.full(len(loc), .95, np.float32), .32 * fio + .35 * s


def pintor(F, cores, velha=0.0, cordao=None, fita=None):
    """Pintor do chapéu para `props_base.aplicar_pintura` e `montar.de_prop`. Cores em hexa:
    `cores` = {base, crista, vale[, mancha]}; `cordao` = {base, vale}; `fita` = {base, crista, vale}."""
    li = lambda d: {k: B.lin(x) for k, x in d.items()}                        # noqa: E731
    pal = li(cores)

    def f(c):
        loc, zona, rel, mat = c["loc"], c["zona"], c["rel"], c["mat"]
        N = len(loc)
        cor, rug, met, h = np.zeros((N, 3), np.float32), np.zeros(N, np.float32), np.zeros(N, np.float32), np.zeros(N, np.float32)
        for nome in set(mat):
            w = mat == nome
            if nome.startswith("linho"):
                d = li(cordao)
                r = pintar_cordao(rel[w], loc[w], d["base"], d["vale"])
            elif nome.startswith("burel"):
                d = li(fita)
                r = pintar_fita(F, loc[w], d["base"], d["crista"], d["vale"])
            else:
                r = pintar_palha(F, pal, loc[w], zona[w], rel[w], velha)
            cor[w], rug[w], h[w] = r
        return np.clip(cor, 0, 1), rug, met, h
    return f
