"""Ferramentas comuns dos geradores de kit (cabeca, peito, bracos, pernas, pes, arma).

Cada gerador expõe `modelar(nivel, ctx) -> [objetos]`: malhas em T-pose, já pesadas no esqueleto, um
material por malha. `ctx` (Contexto) dá o esqueleto, as medidas da roupa, a paleta do nível e a pose.

Duas famílias de forma:
  - chapa/friso/luz: campo de distância desenhado em (a, b) mm sobre uma Carta medida no pano (estudio/volume.py);
  - varrer/torno: seção com quina viva levada por uma curva (garra, costela, espinho, cristal, vela, corda).
O tom de cada material (quina gasta, sulco sujo, sombra) vai em cor de vértice (`tingir`), sem textura.
"""
from __future__ import annotations

import math

import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from scipy import ndimage as ndi

import humano as H
import materiais as MAT
import texturas as T
import volume as V
from volume import gauss, liso, smax

P = "mixamorig:"

# material -> como a cor de vértice trabalha: quina (claro da aresta), sujo (fundo do sulco), força do gasto
TOM = {
    "couro_gasto": ("#B98A58", "#2E1D12", .75), "couro_marrom": ("#8E6242", "#23150D", .6),
    "couro_escuro": ("#6B4C38", "#170F0A", .6), "bronze": ("#C09A5E", "#33261A", .8),
    "corda": ("#B8A680", "#3E3424", .6), "osso_cru": ("#D8CBA6", "#5A4A33", .7), "madeira": ("#7E6B56", "#1C1510", .6),
    "ferro": ("#8B929B", "#1B1C1F", .8), "rebite": ("#C0C5CA", "#2C2D30", .8), "cera": ("#F0E8CE", "#9C8D68", .5),
    "pavio": ("#2A2830", "#0C0B0E", .3), "osso": ("#E6DBBC", "#6B5C42", .7),
    "aco": ("#F4F7FA", "#3E4550", .7), "latao": ("#EFCB7E", "#5C4320", .7), "osso_polido": ("#F2EAD2", "#7C6D50", .7),
    "aco_escurecido": ("#7C8592", "#121418", .7), "ouro": ("#F6D088", "#5E4218", .7), "fundo_janela": ("#22242A", "#0A0A0C", .3),
    "osso_limpo": ("#EFE5C6", "#6E6045", .7), "pergaminho": ("#E0D5B4", "#776A4E", .5),
    "prata": ("#FBFDFF", "#4A555C", .7), "esmalte": ("#2B6266", "#061416", .5), "osso_prateado": ("#EEF4F5", "#66757A", .7),
    "metal_preto": ("#A39DC4", "#08070A", 1.0), "osso_negro": ("#A9A2C2", "#0C0A10", 1.0), "quina": ("#9A8FAC", "#2C2735", .5),
}
# sem mapa de tons a emissão acima de 1 estoura para branco e a matiz do nível some: o rascunho segura aqui
LUZ_MAX = {"cristal": .26, "runa": 1.0, "luz": 1.05, "nucleo": .95}
VARIANTES = {"marfim": {"aco_escurecido": ("#DDD2B8", 0.0, 0.42, ("#F4ECD8", "#6A5836", .6)),
                        "fundo_janela": ("#3A2A1C", 0.0, 0.6, ("#4A3626", "#120C08", .3))}}


def aviso(*a):
    print("[kits]", *a, flush=True)


# ==========================================================================
# Materiais e cor de vértice
# ==========================================================================
def _liga_cor(m, base):
    """Base Color = cor do material x cor de vértice (o glTF leva os dois em separado)."""
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = [*base, 1.0]
    return b


def material(nome, base_lin, metal, rug, emissao=None, forca=0.0):
    m = bpy.data.materials.get(nome) or bpy.data.materials.new(nome)
    m.use_nodes = True
    m.use_backface_culling = False
    b = _liga_cor(m, base_lin)
    b.inputs["Metallic"].default_value, b.inputs["Roughness"].default_value = metal, rug
    if emissao is not None:
        b.inputs["Emission Color"].default_value = [*emissao, 1.0]
        b.inputs["Emission Strength"].default_value = forca
    return m


def curvatura(ob):
    """quina/cavidade por vértice da própria malha (para o que não veio de campo): média de n·aresta."""
    me = ob.data
    nv = len(me.vertices)
    co = np.empty(nv * 3)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    # a mesma posição pode ter vários vértices: junta pela posição
    _, un = np.unique(np.round(co, 5), axis=0, return_inverse=True)
    un = un.ravel()
    n = np.zeros((un.max() + 1, 3))
    for p in me.polygons:
        for i in p.vertices:
            n[un[i]] += np.array(p.normal) * math.sqrt(max(p.area, 1e-12))
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    s, c = np.zeros(len(n)), np.zeros(len(n))
    for e in me.edges:
        i, j = e.vertices
        d = co[j] - co[i]
        d /= np.linalg.norm(d) + 1e-9
        for a, k in ((un[i], d), (un[j], -d)):
            s[a] += n[a] @ k
            c[a] += 1
    k = (-s / np.maximum(c, 1))[un]                       # > 0: aresta para fora
    return np.clip(k * 2.2 - 0.15, 0, 1), np.clip(-k * 2.5 - 0.05, 0, 1)


# a paleta diz a cor que se VÊ; fosco sob sol + ambiente clareia, e o couro saturado mais que o osso
LUZ_DA_CENA = {"couro_gasto": .34, "couro_marrom": .40, "couro_escuro": .45, "corda": .46, "cera": .72, "osso_negro": .75}


CORTE_QUINA = {"metal_preto": .62, "osso_negro": .30}          # só a aresta viva clareia: o resto da chapa fica preto


def tingir(ob, base, quina, sujo, forca, semente=0, mancha=0.10, luz=.55, corte=.12):
    """Cor de vértice linear. Devolve a cor que vai no material (teto), e grava a razão."""
    b, q, s = (np.array(T.lin_hex(x)) * luz for x in (base, quina, sujo))
    teto = np.maximum(b, q)
    k, cav, ao = V.ler(ob, "quina"), V.ler(ob, "cavidade"), V.ler(ob, "ao")
    if not ob.data.attributes.get("ao"):
        ao = np.ones(len(k))
    co = np.empty(len(k) * 3)
    ob.data.vertices.foreach_get("co", co)
    m = T.ruido3(co.reshape(-1, 3).astype(np.float32), 0.030, 300 + semente, 3) - 0.5
    g = np.clip((k - corte) * 1.1 / (1 - corte), 0, 1) * forca * (0.75 + 0.9 * m).clip(0, 1.3)
    c = b[None] * (1 + mancha * 4 * m)[:, None]
    c = c + (s[None] - c) * np.clip(0.95 * cav + 0.55 * (1 - ao) ** 1.4, 0, 0.92)[:, None]
    c = c + (q[None] - c) * np.clip(g, 0, 1)[:, None]
    c = c * (0.30 + 0.70 * ao ** 0.9)[:, None]
    r = np.clip(c / teto[None], 0, 1)
    at = ob.data.color_attributes.get("Cor") or ob.data.color_attributes.new("Cor", "FLOAT_COLOR", "POINT")
    at.data.foreach_set("color", np.hstack([r, np.ones((len(r), 1))]).astype(np.float32).ravel())
    ob.data.color_attributes.active_color = at
    ob.data.color_attributes.render_color_index = list(ob.data.color_attributes).index(at) if hasattr(at, "name") else 0
    return teto


# ==========================================================================
# Formas de campo
# ==========================================================================
def limpar_dentro(densa, c, beira, limite=14, lado=-0.45):
    """Tira a face de dentro longe da beirada (ninguém vê)."""
    nf = np.cross(densa.V[densa.F[:, 1]] - densa.V[densa.F[:, 0]], densa.V[densa.F[:, 2]] - densa.V[densa.F[:, 0]])
    nf /= np.linalg.norm(nf, axis=1, keepdims=True) + 1e-12
    q = densa.coord[densa.F].mean(1)
    n = c.normal(q[:, 0], q[:, 1])
    d = ndi.map_coordinates(beira.astype(np.float32), [q[:, 0], q[:, 1]], order=1, mode="nearest")
    return densa.manter(~(((nf * n).sum(1) < lado) & (d > limite)))


def folha(nome, c, d2, baixo, cima, mat, tris, boleado=1.2, passo=0.8, dentro_ate=12, alisa=0.55, extra=None, vivo=40):
    """Chapa: onde o campo 2D `d2` (mm, < 0 dentro) manda, entre as alturas `baixo` e `cima` (mm, 2D ou número)."""
    baixo, cima = (np.broadcast_to(np.asarray(x, np.float32), c.a.shape) for x in (baixo, cima))
    m = d2 < 6
    if not m.any():
        return None
    H_, hs = c.eixos(float(baixo[m].min()) - 2, float(cima[m].max()) + 2 + (extra[1] if extra else 0), passo)
    f = smax(V.lamina(H_, baixo[..., None], cima[..., None]), np.asarray(d2, np.float32)[..., None], boleado)
    if extra:
        f = extra[0](f, H_)
    d = V.malhar(f, c, hs, alisa=alisa)
    if len(d.F) < 20:
        return None
    if dentro_ate is not None:
        d = limpar_dentro(d, c, -np.asarray(d2), dentro_ate)
    return V.reduzir(nome, d, tris, mat, angulo_vivo=vivo, carta=c)


def quatro_lobos(x, y, R):
    """Janela de quatro lobos de raio R (campo 2D)."""
    p, r = R * 0.46, R * 0.54
    return np.minimum(np.minimum(np.hypot(np.abs(x) - p, y) - r, np.hypot(x, np.abs(y) - p) - r), np.hypot(x, y) - r)


def ogiva(x, y, meia, base, topo):
    """Arco quebrado: paredes em ±meia, pé reto em `base`, ponta em `topo`."""
    x = np.abs(x)
    k = max(topo - base, meia * 1.05)
    alto = min(k * 0.62, 1.75 * meia)                      # altura do arco; o resto é parede
    y0 = topo - alto
    R = (meia ** 2 + alto ** 2) / (2 * meia)
    arco = np.hypot(x - meia + R, np.maximum(y - y0, 0)) - R
    return np.maximum(np.where(y > y0, arco, x - meia), base - y)


def raio_quebrado(ini, fim, semente, passo=15.0, torto=0.55, ramos=2, comp_ramo=(16, 34), meia=2.3):
    """Rachadura: tronco em ziguezague de `ini` a `fim` e ramos curtos. Devolve [(pontos densos, meia largura)]."""
    r = np.random.default_rng(semente)
    ini, fim = np.array(ini, float), np.array(fim, float)
    n = max(3, int(np.linalg.norm(fim - ini) / passo))
    t = np.linspace(0, 1, n + 1)
    lado = np.array([-(fim - ini)[1], (fim - ini)[0]]) / (np.linalg.norm(fim - ini) + 1e-9)
    des = r.uniform(-1, 1, n + 1) * passo * torto
    des[1:-1:2] = np.abs(des[1:-1:2]) + passo * 0.12
    des[2:-1:2] = -np.abs(des[2:-1:2]) - passo * 0.12
    des[0] = des[-1] = 0
    p = ini + (fim - ini) * (t + np.r_[0, r.uniform(-.25, .25, n - 1) / n, 0])[:, None] + lado * des[:, None]
    out = [(V.curva(p, 0.6, macia=False), meia)]
    for k in r.choice(np.arange(1, n), size=min(ramos, n - 1), replace=False):
        d = p[k + 1] - p[k - 1]
        g = math.atan2(d[1], d[0]) + r.choice([-1, 1]) * r.uniform(.6, 1.1)
        L = r.uniform(*comp_ramo)
        q = [p[k], p[k] + L * .5 * np.array([math.cos(g), math.sin(g)])]
        g += r.uniform(-.6, .6)
        q.append(q[1] + L * .5 * np.array([math.cos(g), math.sin(g)]))
        out.append((V.curva(q, 0.6, macia=False), 1.3))
    return out


def rachaduras(c, linhas):
    """Campo 2D (mm, < 0 dentro) das linhas de `raio_quebrado`, afinando nas pontas."""
    d = np.full(c.a.shape, 99.0, np.float32)
    for pts, meia in linhas:
        x, t = c.dist(pts, True)
        fina = np.interp(t, [0, .06, .8, 1], [.45, 1, .85, .25]) if meia < 2 else np.interp(t, [0, .08, .9, 1], [.7, 1, 1, .5])
        d = np.minimum(d, x - meia * fina)
    return d


# ==========================================================================
# Formas varridas (poucos triângulos, quina viva)
# ==========================================================================
def _quadros(p, ref):
    t = np.gradient(p, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-12
    r = np.broadcast_to(np.asarray(ref, float), p.shape).copy()
    n = r - t * (r * t).sum(1, keepdims=True)
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    return t, n, np.cross(t, n)


def varrer(pts, meias, perfil, ref=(0, 0, 1), giro=None, ponta=True):
    """Leva o `perfil` [(x, y)] (unitário; y segue `ref`, x é o lado) pela curva `pts` (m) com meias medidas
    `meias` [(largura, altura) mm] por ponto. ponta=True fecha num bico. Devolve (V, F)."""
    p = np.asarray(pts, float)
    m = np.asarray(meias, float)
    if m.ndim == 1:
        m = np.stack([m, m], 1)
    t, n, l_ = _quadros(p, ref)
    q = np.asarray(perfil, float)
    k, N = len(q), len(p)
    g = np.zeros(N) if giro is None else np.asarray(giro, float)
    cg, sg = np.cos(g)[:, None], np.sin(g)[:, None]
    x = q[None, :, 0] * m[:, :1] * cg - q[None, :, 1] * m[:, 1:] * sg
    y = q[None, :, 0] * m[:, :1] * sg + q[None, :, 1] * m[:, 1:] * cg
    Vv = (p[:, None] + (l_[:, None] * x[..., None] + n[:, None] * y[..., None]) / 1000).reshape(-1, 3)
    F = []
    for i in range(N - 1):
        for a in range(k):
            b = (a + 1) % k
            F += [(i * k + a, i * k + b, (i + 1) * k + b), (i * k + a, (i + 1) * k + b, (i + 1) * k + a)]
    base = len(Vv)
    Vv = np.vstack([Vv, p[:1], p[-1:] + (t[-1:] * float(m[-1].mean()) / 1000 * (1.2 if ponta else 0))])
    for a in range(k):
        b = (a + 1) % k
        F += [(base, b, a), ((N - 1) * k + a, (N - 1) * k + b, base + 1)]
    F = np.array(F)
    cen = p[np.minimum(F[:, 0] // k, N - 1)]
    nf = np.cross(Vv[F[:, 1]] - Vv[F[:, 0]], Vv[F[:, 2]] - Vv[F[:, 0]])
    if (nf * (Vv[F].mean(1) - cen)).sum() < 0:
        F = F[:, ::-1]
    return Vv, F


OSSO_CHATO = [(1, .05), (.62, .80), (-.62, .80), (-1, .05), (-.6, -.65), (.6, -.65)]          # costela: lombo e canto
LOSANGO = [(1, -.1), (0, 1), (-1, -.1), (0, -.7)]                                         # garra e espinho: aresta em cima
HEXA = [(math.cos(a), math.sin(a)) for a in np.arange(6) * math.pi / 3]


def circulo(n):
    return [(math.cos(a), math.sin(a)) for a in np.arange(n) * 2 * math.pi / n]


def solido(nome, partes, mat, vivo=34):
    """Objeto de malha direta: suave, com quina viva acima de `vivo` graus; quina e cavidade pela curvatura."""
    ob = V.objeto(nome, partes, mat)
    me = ob.data
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bm.to_mesh(me)
    bm.free()
    me.set_sharp_from_angle(angle=math.radians(vivo))
    q, cv = curvatura(ob)
    V.atributo(ob, "quina", q)
    V.atributo(ob, "cavidade", cv)
    me.normals_split_custom_set([tuple(c.vector) for c in me.corner_normals])
    return ob


def pena(pts, larg, ref, alto=3.4, giro=0.0, curta=False):
    """Pena de aço: lâmina de folha com a raque em aresta viva e as barbas caídas. pts (m) da raiz à ponta; larg em mm.
    `curta`: 7 estações e seção de 4 cantos, para filas telhadas (metade dos triângulos)."""
    p = V.curva(np.asarray(pts, float), .004)
    if curta:
        p = p[np.round(np.linspace(0, len(p) - 1, 7)).astype(int)]
        w, h = larg / 2 * np.array([.66, .92, 1.0, 1.0, .94, .68, .06]), alto * np.array([1.2, 1.1, 1, .95, .85, .6, .15])
        return varrer(p, np.stack([w, h], 1), [(1, -.5), (0, 1), (-1, -.5), (0, -.3)], ref=ref, giro=np.full(7, giro), ponta=False)
    s = np.linspace(0, 1, 9)
    p = p[np.round(np.interp(s, [0, 1], [0, len(p) - 1])).astype(int)]
    w = larg / 2 * np.array([.26, .60, .86, .98, 1.0, .97, .86, .58, .06])
    h = alto * np.array([1.2, 1.1, 1, .95, .9, .8, .7, .5, .15])
    return varrer(p, np.stack([w, h], 1), [(1, -.55), (.12, .45), (0, 1), (-.12, .45), (-1, -.55), (0, -.35)], ref=ref, giro=np.full(9, giro), ponta=False)


def friso(nome, c, pts, meia, alto, base, mat, fechada=True, n=40, saia=3.0, perfil=None, macio=2.0):
    """Moldura de seção constante levada pela linha `pts` (a, b mm). `base`: altura (campo 2D da carta ou número);
    é alisada ao longo da linha, então o friso não copia o relevo da chapa."""
    p = np.asarray(pts, float)
    q = np.vstack([p, p[:1]]) if fechada else p
    t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    u = np.linspace(0, t[-1], n + 1)[:-1] if fechada else np.linspace(0, t[-1], n)
    q = np.stack([np.interp(u, t, q[:, k]) for k in (0, 1)], 1)
    modo = "wrap" if fechada else "nearest"
    if fechada:
        tg = np.roll(q, -1, 0) - np.roll(q, 1, 0)
    else:
        tg = np.gradient(q, axis=0)
    tg /= np.linalg.norm(tg, axis=1, keepdims=True) + 1e-9
    nn = np.stack([-tg[:, 1], tg[:, 0]], 1)
    if np.ndim(base):
        i, j = c.ij(q[:, 0], q[:, 1])
        base = ndi.gaussian_filter1d(ndi.maximum_filter1d(ndi.map_coordinates(np.asarray(base, float), [i, j], order=1, mode="nearest"), 3, mode=modo), macio, mode=modo)
    h0 = np.broadcast_to(np.asarray(base, float), (n,))
    alto = np.asarray(alto, float)                                    # número, ou um valor por ponto (altura que varia)
    pf = perfil or [(-1, None), (-1, .55), (-.45, 1), (.45, 1), (1, .55), (1, None)]
    k = len(pf)
    A = np.stack([q + nn * meia * x for x, _ in pf], 1)
    Hh = np.stack([h0 - saia if y is None else h0 + alto * y for _, y in pf], 1)
    i, j = c.ij(A[..., 0].ravel(), A[..., 1].ravel())
    Vv = c.mundo(i, j, Hh.ravel())
    F = []
    for x in range(n if fechada else n - 1):
        y = (x + 1) % n
        for m in range(k - 1):
            F += [(x * k + m, x * k + m + 1, y * k + m + 1), (x * k + m, y * k + m + 1, y * k + m)]
    F = np.array(F)
    nf = np.cross(Vv[F[:, 1]] - Vv[F[:, 0]], Vv[F[:, 2]] - Vv[F[:, 0]])
    cen = Vv.reshape(n, k, 3).mean(1)[F[:, 0] // k]
    if (nf * (Vv[F].mean(1) - cen)).sum() < 0:
        F = F[:, ::-1]
    return solido(nome, [(Vv, F)], mat, 40)


def recuar(pts, r):
    """Contorno fechado (a, b) recuado `r` mm para dentro."""
    from scipy.spatial import cKDTree
    p = V.curva(np.asarray(pts, float), .8, fechada=True, macia=False)
    t = np.roll(p, -2, 0) - np.roll(p, 2, 0)
    t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9
    area = (p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]).sum()
    q = p + np.stack([-t[:, 1], t[:, 0]], 1) * r * (1 if area > 0 else -1)
    return q[cKDTree(p).query(q)[0] > r * .93]                         # nos cantos de dentro as normais se cruzam: fora


def linha_quatro_lobos(R, x0=0.0, y0=0.0, n=160):
    """Contorno (a, b) da janela de quatro lobos."""
    p, r = R * .46, R * .54
    t = np.arange(n) * 2 * math.pi / n
    q = (t + math.pi / 4) % (math.pi / 2) - math.pi / 4                 # ângulo dentro do lobo
    s = p * np.cos(q) + np.sqrt(np.maximum(r * r - (p * np.sin(q)) ** 2, 0))
    return np.stack([x0 + s * np.cos(t), y0 + s * np.sin(t)], 1)


def espinho(p, dirc, comp, base, cima=(0, 0, 1), curva=0.25, n=6, afunda=5.0):
    """Espinho/garra curva de quina viva: nasce em p (m), aponta para `dirc`, dobra para `cima` em `curva`."""
    p, d, u = np.array(p, float), np.array(dirc, float), np.array(cima, float)
    d /= np.linalg.norm(d)
    u = u - d * (u @ d)
    u /= np.linalg.norm(u) + 1e-9
    s = np.linspace(0, 1, n)
    L = comp / 1000
    pts = p - d * afunda / 1000 + d[None] * (s * (L + afunda / 1000))[:, None] + u[None] * (curva * L * s ** 2)[:, None]
    r = base / 2 * (1 - s) ** 0.72 * (1 + .10 * np.sin(s * 9))
    r[-1] = base * 0.025
    return varrer(pts, np.stack([r, r * .86], 1), LOSANGO, ref=u)


def cristal(p, dirc, alt, diam, afunda=6.0, giro=0.3):
    """Vela de cristal: prisma de seis lados que engorda um pouco e fecha em ponta torta."""
    p, d = np.array(p, float), np.array(dirc, float)
    d /= np.linalg.norm(d)
    u = np.cross(d, [0.31, 0.77, 0.21])
    s = np.array([-afunda, 0, alt * .55, alt * .72, alt]) / 1000
    pts = p + d[None] * s[:, None]
    r = np.array([.80, .84, 1.0, .92, .05]) * diam / 2
    pts[-1] += u / np.linalg.norm(u) * diam * .12 / 1000
    return varrer(pts, r, HEXA, ref=u, giro=np.full(5, giro))


def vela(p, alt, diam, eixo=(0, 0, 1), semente=0, lados=12, afunda=6.0):
    """Toco de vela: corpo irregular, borda derretida mais alta de um lado e poça funda no meio. (V, F) e base do pavio."""
    r = np.random.default_rng(semente)
    p, d = np.array(p, float), np.array(eixo, float)
    d /= np.linalg.norm(d)
    x = np.cross(d, [0, 1, 0.01])
    x /= np.linalg.norm(x)
    y = np.cross(d, x)
    a = np.arange(lados) * 2 * math.pi / lados
    R = diam / 2
    ond = 1 + .05 * np.sin(a * 2 + r.uniform(0, 6)) + .04 * np.sin(a * 5 + r.uniform(0, 6))
    topo = alt * .97 + 2.4 * np.sin(a + r.uniform(0, 6)) + .9 * np.sin(a * 3 + r.uniform(0, 6))
    an = []
    for rr, h in ((1.06, -afunda), (1.0, alt * .35), (1.03, None), (.93, "b"), (.62, "f"), (.12, "f")):
        if h is None:
            z = topo - R * .22
        elif h == "b":
            z = topo + R * .02
        elif h == "f":
            z = np.full(lados, alt * .97 - 5.0 - (R * .10 if rr < .3 else 0))
        else:
            z = np.full(lados, h)
        q = R * rr * ond
        an.append(p + (x[None] * (np.cos(a) * q)[:, None] + y[None] * (np.sin(a) * q)[:, None] + d[None] * z[:, None]) / 1000)
    Vv = np.vstack(an + [p[None] + d[None] * (alt * .97 - 5.0 - R * .10) / 1000])
    F, k = [], lados
    for i in range(len(an) - 1):
        for j in range(k):
            w = (j + 1) % k
            F += [(i * k + j, i * k + w, (i + 1) * k + w), (i * k + j, (i + 1) * k + w, (i + 1) * k + j)]
    F += [((len(an) - 1) * k + j, (len(an) - 1) * k + (j + 1) % k, len(Vv) - 1) for j in range(k)]
    F = np.array(F)
    n0 = np.cross(Vv[F[0, 1]] - Vv[F[0, 0]], Vv[F[0, 2]] - Vv[F[0, 0]])
    if n0 @ (Vv[F[0]].mean(0) - p) < 0:
        F = F[:, ::-1]
    return (Vv, F), p + d * alt * .80 / 1000


def pavio(p, alt=9, diam=4, eixo=(0, 0, 1)):
    d = np.array(eixo, float) / np.linalg.norm(eixo)
    u = np.cross(d, [0.6, 0.8, 0])
    pts = np.array([p, p + d * alt * .6 / 1000, p + d * alt / 1000 + u * .003])
    return varrer(pts, np.array([1, .9, .6]) * diam / 2, circulo(5), ref=u)


def _estacoes(p, tol):
    """Índices que bastam para a polilinha densa `p` não se afastar mais que `tol` (Douglas-Peucker)."""
    fica, pilha = {0, len(p) - 1}, [(0, len(p) - 1)]
    while pilha:
        i, j = pilha.pop()
        if j - i < 2:
            continue
        d = p[j] - p[i]
        q = p[i + 1:j] - p[i]
        e = np.linalg.norm(q - np.clip(q @ d / max(d @ d, 1e-12), 0, 1)[:, None] * d, axis=1)
        k = int(e.argmax())
        if e[k] > tol:
            k += i + 1
            fica.add(k)
            pilha += [(i, k), (k, j)]
    return sorted(fica)


def corda(pts, diam=8, lados=5, tol=.10):
    """Cordão: tubo liso pela curva `pts` (m), aberto nas pontas (elas ficam dentro do furo). O fio enviesado é da pintura."""
    p = V.curva(np.asarray(pts, float), diam / 4000)
    p = p[_estacoes(p, tol * diam / 1000)]
    s = np.diff(p, axis=0)
    s /= np.linalg.norm(s, axis=1, keepdims=True) + 1e-12
    t = np.vstack([s[:1], s[:-1] + s[1:], s[-1:]])
    t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-12
    u = np.cross(t[0], np.eye(3)[np.abs(t[0]).argmin()])
    ang = np.arange(lados) * 2 * math.pi / lados
    A = []
    for q, ti in zip(p, t):                                 # o quadro anda com a curva: não torce
        u = u - ti * (u @ ti)
        u /= np.linalg.norm(u) + 1e-12
        A.append(q + diam / 2000 * (np.cos(ang)[:, None] * u + np.sin(ang)[:, None] * np.cross(ti, u)))
    k = lados
    F = [f for i in range(len(p) - 1) for x in range(k) for y in [(x + 1) % k]
         for f in ((i * k + x, i * k + y, (i + 1) * k + y), (i * k + x, (i + 1) * k + y, (i + 1) * k + x))]
    return np.concatenate(A), np.array(F)


def cordas(nome, partes, mat):
    """Objeto dos cordões, todo em normal suave."""
    return solido(nome, partes, mat, 120)


def _pontas_do_x(larg, alt):
    return [(i * larg / 2, j * alt / 2) for i in (-1, 1) for j in (-1, 1)]


def furos(c, top, onde, diam, fundo=2.6):
    """Afunda o couro em volta de onde o cordão entra: `onde` [(a, b)] mm na carta."""
    top = np.array(np.broadcast_to(np.asarray(top, np.float32), c.a.shape))
    for x, y in onde:
        d = np.hypot(c.a - x, c.b - y)
        top -= fundo * liso(diam * .95, diam * .50, d) - .5 * gauss(d - diam * 1.15, diam * .22)          # beiço repuxado
    return top.astype(np.float32)


def furos_x(c, top, centros, larg, alt, diam, fundo=2.6):
    return furos(c, top, [(a + x, b + y) for a, b in centros for x, y in _pontas_do_x(larg, alt)], diam, fundo)


def ponto_x(c, a, b, larg, alt, h, diam=7, lados=5):
    """Costura em X sobre a carta: dois cordões que saem de um furo, passam rente ao couro e entram no outro. `h` = couro sem os furos."""
    out = []
    r = diam / 2
    for s in (-1, 1):
        alto = r * .7 + (diam * .72 if s > 0 else 0)        # o segundo passa por cima do primeiro
        q = np.array([[-1, -r - 3], [-.93, r * .1], [-.62, r * .75], [0, alto], [.62, r * .75], [.93, r * .1], [1, -r - 3]])
        i, j = c.ij(a + q[:, 0] * larg / 2, b + s * q[:, 0] * alt / 2)
        hh = ndi.map_coordinates(np.broadcast_to(np.asarray(h, float), c.a.shape), [i, j], order=1, mode="nearest")
        out.append(corda(c.mundo(i, j, hh + q[:, 1]), diam, lados))
    return out


def cinta(nome, c, perfil, mat, n=64):
    """Aro fechado em volta de uma carta circular, em malha estruturada: perfil [(b, h)] mm, de baixo para cima pela frente.
    Camadas com o mesmo `n` não se atravessam, porque dobram nos mesmos lugares."""
    L = float(-c.a.min() + c.a.max()) * (1 + 1 / len(c.a))
    aa = c.a.min() + np.arange(n) * L / n
    aa = np.minimum(aa, c.a.max())
    P_ = np.array([[no_carta(c, a, b, h)[0] for b, h in perfil] for a in aa])
    k = len(perfil)
    F = []
    for i in range(n):
        j = (i + 1) % n
        for q in range(k - 1):
            F += [(i * k + q, j * k + q, j * k + q + 1), (i * k + q, j * k + q + 1, i * k + q + 1)]
    F = np.array(F)
    Vv = P_.reshape(-1, 3)
    nn = np.cross(Vv[F[:, 1]] - Vv[F[:, 0]], Vv[F[:, 2]] - Vv[F[:, 0]])
    fora = Vv[F].mean(1) - Vv.mean(0)
    if (nn * fora).sum() < 0:
        F = F[:, ::-1]
    return solido(nome, [(Vv, F)], mat, 30)


def rebites(nome, c, ab, h, mat, diam=10, alto=None, lados=8):
    ab = np.atleast_2d(np.asarray(ab, float))
    i, j = c.ij(ab[:, 0], ab[:, 1])
    hh = ndi.map_coordinates(np.broadcast_to(np.asarray(h, float), c.a.shape), [i, j], order=1, mode="nearest")
    p, n = c.mundo(i, j, hh - .4), c.normal(i, j)
    ob = V.objeto(nome, [V.rebite(x, y, diam / 2, alto or diam * .34, lados) for x, y in zip(p, n)], mat, quina=.7)
    return ob


def no_carta(c, a, b, h):
    """(ponto, normal) em metros."""
    i, j = c.ij([a], [b])
    hh = h if np.isscalar(h) else float(ndi.map_coordinates(np.asarray(h, float), [i, j], order=1, mode="nearest")[0])
    return c.mundo(i, j, np.array([hh]))[0], c.normal(i, j)[0]


# ==========================================================================
# Cartas medidas
# ==========================================================================
def no_campo(c, campo, a, b):
    """Valor de um campo 2D da carta no ponto (a, b) mm."""
    i, j = c.ij([a], [b])
    return ndi.map_coordinates(np.asarray(campo, float), [i, j], order=1, mode="nearest")[0]


def carta_plana(t, origem, X, Y, xs, ys, dentro=0.14, alcance=0.34, alisa=3.0, passo=1.2):
    """Superfície vista de frente: grade (a em X, b em Y, mm) em volta de `origem` (m), medida por raios que saem
    de `dentro` m atrás do plano. O que os raios não acham toma o vizinho."""
    o, X, Y = np.array(origem, float), np.array(X, float), np.array(Y, float)
    Z = np.cross(X, Y)
    g = 6.0
    A, B = np.arange(xs[0] - g, xs[1] + 2 * g, g), np.arange(ys[0] - g, ys[1] + 2 * g, g)
    R = np.full((len(A), len(B)), np.nan)
    for i, a in enumerate(A):
        for j, b in enumerate(B):
            q = o + X * a / 1000 + Y * b / 1000 - Z * dentro
            r = V.raio_max(t, q, Z, alcance)
            if r is not None:
                R[i, j] = r - dentro
    R = V.molde(R, subir=5, alisa=alisa)
    fa, fb = np.arange(xs[0], xs[1] + passo, passo), np.arange(ys[0], ys[1] + passo, passo)
    I, J = np.meshgrid((fa - A[0]) / g, (fb - B[0]) / g, indexing="ij")
    Rf = ndi.map_coordinates(R, [I, J], order=3, mode="nearest")
    AA, BB = np.meshgrid(fa, fb, indexing="ij")
    S = o + X * AA[..., None] / 1000 + Y * BB[..., None] / 1000 + Z * Rf[..., None]
    return V.Carta(S, AA, BB, fora=o - Z * 3, alisar_normal=5)


def carta_fita(p, N, bs, t=None, fundo=0.045, alcance=0.09, alisa=1.4, passo=None, circular=False):
    """Faixa ao longo da curva `p` (m, já densa) com normais N: b = para o lado, a = ao longo (mm)."""
    Tn = np.gradient(p, axis=0) if not circular else (np.roll(p, -1, 0) - np.roll(p, 1, 0))
    Tn /= np.linalg.norm(Tn, axis=1, keepdims=True)
    N = N - Tn * (N * Tn).sum(1, keepdims=True)
    N /= np.linalg.norm(N, axis=1, keepdims=True)
    B = np.cross(N, Tn)
    base = p[:, None] + B[:, None] * (bs / 1000)[None, :, None]
    S = base
    if t is not None:
        R = np.full(base.shape[:2], np.nan)
        for i in range(len(p)):
            for j in range(len(bs)):
                r = V.raio_max(t, base[i, j] - N[i] * fundo, N[i], alcance)
                if r is not None:
                    R[i, j] = r - fundo
        R = V.molde(R, subir=4, alisa=alisa, circular=circular)
        S = base + N[:, None] * R[..., None]
    if circular:
        S = np.concatenate([S, S[:1]])
        p = np.concatenate([p, p[:1]])
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]) * 1000
    c = V.Carta(S, np.repeat(s[:, None], len(bs), 1), np.repeat(bs[None], len(p), 0), alisar_normal=2)
    if (c.N * (np.concatenate([N, N[:1]]) if circular else N)[:, None]).sum(2).mean() < 0:
        c.N = -c.N
    return c


# ==========================================================================
# Pesos e volta ao descanso
# ==========================================================================
def transformar(ob, mt):
    me = ob.data
    r = mt.to_3x3().inverted().transposed()
    ns = [tuple((r @ c.vector).normalized()) for c in me.corner_normals]
    me.transform(mt)
    me.normals_split_custom_set(ns)
    me.update()


def matriz_osso(arm, nome):
    return arm.pose.bones[nome].matrix @ arm.data.bones[nome].matrix_local.inverted()


def prender_na_pose(obs, arm, osso):
    """Peça rígida modelada na pose atual -> descanso, 100% no osso."""
    mt = matriz_osso(arm, osso).inverted()
    for o in obs:
        transformar(o, mt)
        H.prender(o, arm, osso)
    return obs


def pesos_do_ponto(fonte, p):
    """{osso: peso} do ponto da malha `fonte` (posada como está) mais perto de p (até 4)."""
    Vp, Fp = V.malha_avaliada(fonte)
    t = BVHTree.FromPolygons(Vp, Fp)
    loc, _, fi, _ = t.find_nearest(Vector(p))
    nomes = {g.index: g.name for g in fonte.vertex_groups}
    w = {}
    for i in Fp[fi]:
        k = 1 / ((Vector(Vp[i]) - loc).length + 1e-4)
        for e in fonte.data.vertices[i].groups:
            w[nomes[e.group]] = w.get(nomes[e.group], 0) + k * e.weight
    w = dict(sorted(w.items(), key=lambda q: -q[1])[:4])
    s = sum(w.values())
    return {n: x / s for n, x in w.items() if x / s > 1e-3}


def prender_ponto(obs, arm, pesos, posado=True):
    """Peça rígida com os pesos de UM ponto do pano (todos os vértices iguais): anda junto, sem dobrar."""
    if posado:
        mt = Matrix(((0,) * 4,) * 4)
        for n, x in pesos.items():
            mt = mt + matriz_osso(arm, n) * x
        mt[3][3] = 1
        mt = mt.inverted()
    for o in obs:
        if posado:
            transformar(o, mt)
        o.vertex_groups.clear()
        ids = [v.index for v in o.data.vertices]
        for n, x in pesos.items():
            o.vertex_groups.new(name=n).add(ids, x, "REPLACE")
        H._skin(o, arm)
    return obs


def espelhar(obs, arm, troca=("Right", "Left")):
    """Cópia espelhada em x, com o osso do outro lado."""
    out = []
    for o in obs:
        k = o.copy()
        k.data = o.data.copy()
        k.name = o.name + "_esp"
        bpy.context.scene.collection.objects.link(k)
        me = k.data
        ns = np.array([tuple(c.vector) for c in me.corner_normals]) * [-1, 1, 1]
        me.transform(Matrix.Scale(-1, 4, (1, 0, 0)))
        ls = [list(p.loop_indices) for p in me.polygons]
        me.flip_normals()
        novo = ns.copy()
        for li in ls:                                       # flip_normals inverte a ordem dos cantos, mantendo o 1º
            r = [li[0]] + li[1:][::-1]
            novo[li] = ns[r]
        me.normals_split_custom_set([tuple(x) for x in novo])
        for g in k.vertex_groups:
            g.name = g.name.replace(troca[0], troca[1])
        out.append(k)
    return out


# ==========================================================================
class Contexto:
    """O que o gerador recebe."""

    def __init__(self, arm, por, dados, nivel, variante=None):
        self.arm, self.por, self.dados, self.nivel, self.variante = arm, por, dados, nivel, variante
        self.paleta = {} if not nivel else dict(dados["niveis"][nivel - 1]["paleta"])
        self._solta, self._arv = {}, {}
        self.cache = {}

    # ---- medidas
    def solta(self, nome):
        """Cópia só dessa peça (pesada), para medir ou vestir algo nela."""
        if nome not in self._solta:
            for o in [x for v in self.por.values() for x in v]:
                ids, vals = MAT._pecas(o)
                if nome in ids and ids[nome] in set(vals):
                    k = o.copy()
                    k.data = o.data.copy()
                    bpy.context.scene.collection.objects.link(k)
                    bm = bmesh.new()
                    bm.from_mesh(k.data)
                    lay = bm.verts.layers.int["peca"]
                    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v[lay] != ids[nome]], context="VERTS")
                    bm.to_mesh(k.data)
                    bm.free()
                    k.name = "medida_" + nome
                    self._solta[nome] = k
                    break
        return self._solta.get(nome)

    def arvore(self, *nomes, filtro=None):
        """BVH das peças na pose atual."""
        return V.arvore(*[self.solta(n) for n in nomes if self.solta(n)], filtro_face=filtro)

    def posar(self, pose=None):
        H.pose_descanso(self.arm)
        if pose:
            H.posar(self.arm, pose)
        bpy.context.view_layer.update()

    # ---- material do nível
    def mat(self, nome):
        """Material da paleta do nível. A cor de vértice entra em `acabar`."""
        n = f"kit{self.nivel}{self.variante or ''}_{nome}"
        m = bpy.data.materials.get(n)
        if m is None:
            q = self.paleta[nome]
            hexa, me_, ru = q["hex"], q["metalico"], q["rugosidade"]
            tom = TOM.get(nome, ("#FFFFFF", "#000000", .3))
            v = VARIANTES.get(self.variante or "", {}).get(nome)
            if v:
                hexa, me_, ru, tom = v
            em = q.get("emissao")
            cor = np.array(T.lin_hex(hexa))
            m = material(n, cor if not em else cor * (.62 if nome == "cristal" else .15), me_, ru, cor if em else None, min(em or 0, LUZ_MAX.get(nome, 1.0)))
            m["kit"], m["hex"], m["quina"], m["sujo"], m["forca"] = nome, hexa, tom[0], tom[1], tom[2]
            m["aceso"], m["metal"] = bool(em), float(me_)
        return m

    def tem(self, nome):
        return nome in self.paleta


def acabar(obs, semente=0):
    """Cor de vértice em todas as malhas (quina clara, sulco e sombra), por material."""
    tetos = {}
    for o in obs:
        m = o.data.materials[0]
        if "kit" not in m:
            continue
        if m["aceso"]:
            at = o.data.color_attributes.get("Cor") or o.data.color_attributes.new("Cor", "FLOAT_COLOR", "POINT")
            at.data.foreach_set("color", np.ones(len(o.data.vertices) * 4, np.float32))
            o.data.color_attributes.active_color = at
            continue
        tetos[m.name] = (m, tingir(o, m["hex"], m["quina"], m["sujo"], m["forca"], semente, luz=1.0 if m["metal"] > .5 else LUZ_DA_CENA.get(m["kit"], .55),
                                      corte=CORTE_QUINA.get(m["kit"], .12)))
    for m, t in tetos.values():
        next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = [*t, 1.0]
    return obs
