"""Armas dos 6 níveis (cajado.md, seção 5; kits.json, encaixe `arma`), sobre as partes do cajado.py.

  modelar(nivel, contexto=None) -> {parte: [objetos]}

Tudo sai em metros no referencial do prop (origem na pega, +Z = ponta), com UV em metros e um material por
objeto. A parte "sino" tem a origem no ponto CJ.SINO e vai no osso `sec_campainha_1`; o resto vai na mão.
`contexto` (opcional) é um dict:
  "material": f(chave, dados) -> bpy Material; dados = {"hex", "metalico", "rugosidade", "emissao"?} do kits.json
  "paleta":   troca a paleta do nível

RASCUNHO: formas grandes e material por superfície. O que o kits.json marca como "textura" (arabesco, runas,
rachadura, sulco, talhos) sai aqui, quando muda a leitura, como tirinha acesa ou friso de malha.
SUPERFÍCIES (o que cada malha é, para a pintura). A tabela SUPERFICIE dá, por nome de objeto, a superfície do
materiais.py e o código `caj_v`. caj_p e caj_v saem em TODA malha; caj_c e caj_l, em todas as novas e, nas que vêm
do cajado.py, só onde o pintor delas os usa (igual ao cajado de hoje).
Peça que veio pronta do cajado.py guarda o código de lá (haste 41, toco 42, pega 50, tira 51, virola 71...).
  superfície                cor do nível (1 a 6)                                          peças
  cinza_mortalha__madeira   madeira                                                      haste, toco, lâmina da pá, ponta, pescoço
  cinza_mortalha__couro     couro_gasto, couro_marrom, couro_escuro                      pega, amarras, tira do queixo (1 a 3)
  cinza_mortalha__corda     corda                                                        costura da pá
  ferro                     bronze, ferro+rebite, aco+latao, aco_escurecido+ouro, prata, metal_preto   toda ferragem, pena, braços, torre, sino
  osso__velho               osso_polido, osso_limpo, osso_prateado (2 tons), osso_negro  crânio, fêmur, falange, vértebra, costela
  espectral                 luz_dele, runa, chama, luz, nucleo                           órbitas, sinais, chamas, vãos, fundo da boca
  sem pintor ainda          cera, pavio, pergaminho, cristal, esmalte, fundo_janela, sulco
Códigos novos: 21 fêmur, 22 falange, 23 costela, 24 medula, 32 a 36 luz, 74 chapa e barra forjada, 75 peça torneada.

Coordenadas de desenho: as do cajado.py (mm, z a partir do chão, -y = frente, +x = lado do corpo).
"""
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from scipy.optimize import linprog
from scipy.spatial import cKDTree

AQUI = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.dirname(AQUI), os.path.join(AQUI, "..", "..", "..", "estudio")):
    if os.path.abspath(_p) not in sys.path:
        sys.path.insert(0, os.path.abspath(_p))

import cajado as CJ  # noqa: E402
import volume as V  # noqa: E402

_m, _marca = CJ._m, CJ._marca
# chaves do cajado.py -> cor da paleta de cada nível
FAMILIA = {
    1: dict(ferro="bronze", couro="couro_gasto", osso="osso_cru", luz=None),
    2: dict(ferro="ferro", couro="couro_marrom", osso="osso", luz=None),
    3: dict(ferro="aco", couro="couro_escuro", osso="osso_polido", luz="luz_dele", vazio="sulco"),
    4: dict(ferro="aco_escurecido", couro="aco_escurecido", osso="osso_limpo", luz="luz_dele", vazio="fundo_janela"),
    5: dict(ferro="prata", couro="prata", osso="osso_prateado", luz="chama", vazio="esmalte"),
    6: dict(ferro="metal_preto", couro="metal_preto", osso="osso_negro", luz="nucleo", vazio="metal_preto"),
}


# nome do objeto -> (superfície do materiais.py, código caj_v). Código 0 = pintura genérica dessa superfície.
SUPERFICIE = {
    "ponta": ("cinza_mortalha__madeira", 40), "lamina": ("cinza_mortalha__madeira", 40), "pescoco": ("cinza_mortalha__madeira", 40),
    "amarra": ("cinza_mortalha__couro", 51), "ponta_da_correia": ("cinza_mortalha__couro", 51), "tira": ("cinza_mortalha__couro", 51), "corda": ("cinza_mortalha__corda", 0),
    "sapata": ("ferro", 74), "armacao": ("ferro", 74), "bracos": ("ferro", 74), "broto": ("ferro", 74), "folha": ("ferro", 74), "pena": ("ferro", 74), "raque": ("ferro", 74),
    "anel_do_braco": ("ferro", 74), "coxim": ("ferro", 74), "borla": ("ferro", 74), "no": ("ferro", 74), "molduras": ("ferro", 74), "aro_da_testa": ("ferro", 74), "ponteira": ("ferro", 74),
    "prato": ("ferro", 75), "anel": ("ferro", 75), "copo": ("ferro", 75), "aro": ("ferro", 75), "friso": ("ferro", 75), "colarinho": ("ferro", 75), "calice": ("ferro", 75), "base": ("ferro", 75),
    "telhado": ("ferro", 75), "corucheu": ("ferro", 75), "capa": ("ferro", 75), "arco": ("ferro", 75), "pedestal": ("ferro", 75), "elo_do_badalo": ("ferro", 75), "campainha": ("ferro", 75),
    "cravos": ("ferro", 73), "rebites": ("ferro", 73),
    "femur": ("osso__velho", 21), "falange": ("osso__velho", 22), "costela": ("osso__velho", 23), "badalo": ("osso__velho", 23), "medula": ("osso__velho", 24),
    "fundo_da_boca": ("espectral", 32), "chama": ("espectral", 33), "sinais": ("espectral", 34), "luz": ("espectral", 35), "rachadura": ("espectral", 36), "vao": ("espectral", 36),
}


def _pr():
    import props
    return props


# ==========================================================================
# Material e ferramentas
# ==========================================================================

def _lin(h):
    c = [int(h.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c] + [1.0]


def material_simples(nome, d):
    mt = bpy.data.materials.get(nome) or bpy.data.materials.new(nome)
    mt.use_nodes = True
    b = next(n for n in mt.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = _lin(d["hex"])
    b.inputs["Metallic"].default_value = d.get("metalico", 0)
    b.inputs["Roughness"].default_value = d.get("rugosidade", 0.8)
    if d.get("emissao"):
        b.inputs["Emission Color"].default_value = _lin(d["hex"])
        b.inputs["Emission Strength"].default_value = d["emissao"]
    return mt


def materiais(nivel, contexto=None):
    """Dicionário com as cores do nível e, por cima, as chaves que o cajado.py pede."""
    ctx = contexto or {}
    pal = ctx.get("paleta")
    if pal is None:
        with open(os.path.join(AQUI, "..", "kits.json"), encoding="utf-8") as fh:
            pal = next(n["paleta"] for n in json.load(fh)["niveis"] if n["nivel"] == nivel)
    faz = ctx.get("material") or (lambda chave, d: material_simples("arma_t%d_%s" % (nivel, chave), d))
    m = {k: faz(k, d) for k, d in pal.items()}
    for k in ("osso_cranio", "osso_femur"):                          # só a arma do nível 5 usa: não estão no TOM do comum.py
        if k in m:
            _gasto(m[k], pal[k]["hex"])
    f = FAMILIA[nivel]
    if "madeira" in m:
        m["cinza_mortalha__madeira"] = m["madeira"]
    m["cinza_mortalha__couro"] = m[f["couro"]]
    m["ferro"] = m[f["ferro"]]
    m["osso"] = m["osso__velho"] = m[f["osso"]]
    m["tinta_preta"] = m[f.get("vazio") or f["osso"]]
    if f["luz"]:
        m["espectral"] = m[f["luz"]]
    return m


def _gasto(mt, hexa):
    """Tom da quina e da sujeira tirado da própria cor, nas chaves que o acabamento dos kits lê."""
    c = [int(hexa[i:i + 2], 16) for i in (1, 3, 5)]
    if "quina" in mt:
        mt["quina"] = "#" + "".join("%02X" % int(x + (255 - x) * 0.45) for x in c)
        mt["sujo"] = "#" + "".join("%02X" % int(x * 0.42) for x in c)
        mt["forca"] = 0.7


def _campo(nome, f, C, tris, mat, vivo=40, alisa=0.5):
    return CJ._pronto(nome, V.malhar(f, C, alisa=alisa), tris, mat, vivo)


def _torno(nome, perfil, mat, lados=20, centro=(0, 0, 0), vivo=38, inverter=False):
    """Torno em mm: perfil [(raio, z do desenho)], de baixo para cima."""
    PR = _pr()
    ob = PR.torno(nome, [(r / 1000, z / 1000) for r, z in perfil], mat, lados=lados, inverter=inverter)
    PR.transformar(ob, Matrix.Translation(Vector(_m(centro))))
    return PR.acabar(ob, vivo, wn=True)


def _tubo(nome, pts, raio, mat, lados=6, vivo=60, macio=0, sx=1.0, sy=1.0, **kw):
    """Tubo por pontos em mm; `raio` número ou lista por ponto."""
    PR = _pr()
    p = [Vector(_m(q)) for q in (V.curva(np.array(pts, float), macio) if macio else pts)]
    if np.ndim(raio):
        r = np.interp(np.linspace(0, 1, len(p)), np.linspace(0, 1, len(raio)), raio)
    else:
        r = np.full(len(p), raio)
    return PR.acabar(PR.varrer(nome, p, PR.circulo(lados, math.pi / lados, sx, sy), mat, escala=list(r / 1000), **kw), vivo, wn=False)


def _rebites(nome, pontos, mat, raio=5.0, alto=3.2, lados=6):
    """pontos = [((x, y, z) mm, normal)]"""
    PR = _pr()
    ob = V.objeto(nome, [V.rebite(_m(p), n, raio, alto, lados) for p, n in pontos], mat)
    PR.uv_smart(ob, 80)
    return PR.acabar(ob, 45, wn=False)


def _curva_2d(C, pts, passo=1.0):
    """Para a grade (x, z): distância à curva, com sinal pelo lado (+ = à direita de quem sobe por ela),
    posição ao longo (mm), avanço além das pontas e comprimento total."""
    c = V.curva(np.array(pts, float), passo)
    t = np.gradient(c, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(c, axis=0).T))])
    X, Z = C.X[:, 0, :], C.Z[:, 0, :]
    q = np.stack([X.ravel(), Z.ravel()], 1)
    d, k = cKDTree(c).query(q)
    r = q - c[k]
    lado = (r[:, 0] * t[k, 1] - r[:, 1] * t[k, 0])
    alem = np.where(k == 0, -(r * t[k]).sum(1), np.where(k == len(c) - 1, (r * t[k]).sum(1), -9.0))
    f = lambda a: a.reshape(X.shape)[:, None, :].astype(np.float32)    # noqa: E731
    return f(np.where(lado < 0, -d, d)), f(s[k]), f(alem), float(s[-1])


def _cintas_linho(nome, z0, passo, voltas, larg, elipse, mat, lados=22, esp=4.0, inclina=3.5, cy=0.0):
    """Correia em voltas montadas uma na outra: seção elíptica (rx, ry), beiço vivo em cada volta."""
    PR = _pr()
    vs, fs = [], []
    linhas = []
    for i in range(voltas):
        z = z0 + i * passo
        linhas += [(z, 0.6 if i else -3.0, i), (z + 0.6, esp, i), (z + passo * 0.96, esp * 0.62, i)]
    linhas.append((z0 + (voltas - 1) * passo + larg * 0.62, esp * 0.8, voltas - 1))
    linhas.append((z0 + (voltas - 1) * passo + larg * 0.62 + 0.6, -3.0, voltas - 1))
    for z, r, i in linhas:
        for k in range(lados):
            a = 2 * math.pi * k / lados
            dz = inclina * math.sin(a + 1.1 * i)
            e = r + 0.7 * math.sin(2 * a + 2.3 * i)
            vs.append(_m(((elipse[0] + e) * math.cos(a), cy + (elipse[1] + e) * math.sin(a), z + dz)))
    for i in range(len(linhas) - 1):
        for k in range(lados):
            q = (k + 1) % lados
            fs.append((i * lados + k, i * lados + q, (i + 1) * lados + q, (i + 1) * lados + k))
    ob = PR.malha(nome, vs, fs, mat)
    PR.uv_smart(ob, 80)
    return PR.acabar(ob, 40, wn=False)


def _sino(m, metal):
    PR = _pr()
    obs = PR.campainha(dict(m, ferro=m[metal]))
    for o in obs:
        PR.transformar(o, Matrix.Translation(Vector(_m(CJ.SINO))))
    return obs


def _pescoco(m, pts, r0, r1, mat, tris=260, semente=4):
    """Pescoço de madeira ou osso torcido entre a virola e o crânio."""
    p = V.curva(np.array(pts, float), 1.5)
    lo, hi = p.min(0) - r0 - 8, p.max(0) + r0 + 8
    C = V.Caixa(lo, hi, 1.3)
    f = CJ._rastro(C, p, CJ._raios_ao_longo(p, r0, r1))
    an = np.arctan2(C.Y - np.interp(C.Z, p[:, 2], p[:, 1]), C.X - np.interp(C.Z, p[:, 2], p[:, 0])) - 2 * math.pi * C.Z / 260
    f = f + 1.9 * np.exp(-((np.abs((an / (2 * math.pi) * 5) % 1 - 0.5) * 2) / 0.4) ** 2)
    f = np.maximum(f, p[0, 2] - C.Z)
    return _campo("pescoco", f, C, tris, mat, 40)


# nível -> (origem do crânio em mm, graus que ele ergue o rosto): a câmera do jogo vem de cima (33°) e a sobrancelha
# esconde o olho aceso do crânio reto; com o queixo erguido os dois aparecem
CRANIO = {3: ((0, -4, 1964), 15), 4: ((0, -2, 2033), 15), 5: ((0, -32, 1950), 10), 6: ((0, -4, 1990), 15)}


def _cranio(m, nivel, atado=True, tris=1900):
    centro, ergue = CRANIO[nivel]
    return CJ.cranio_atado(m, centro, CJ.CRANIO["escala"], -ergue, 0, tris, atado)


def _haste_e_pega(m, talhos=41, passo=31.0):
    return CJ.haste(m, talhos=talhos, passo=passo), CJ.pega(m)


# ==========================================================================
# 1. Pá de Coveiro
# ==========================================================================

RACHA = np.array([(-46, 2062), (-38, 2036), (-51, 2008), (-32, 1980), (-41, 1950), (-26, 1918)], float)


def _pa_y(x, z):
    """Meio da chapa: telha (as beiras vêm para a frente) e a lâmina tomba para a frente em cima, como pá de cavar."""
    return -20.0 * (x / 95) ** 2 * V.liso(1866, 1925, z) - 27.0 * np.clip((z - 1880) / 218, 0, 1) ** 1.6


def _pa_meia(x, z):
    """Meia espessura: grossa no meio, fina na beira e no fio."""
    return 13.5 - 8.6 * V.liso(14, 92, np.abs(x)) - 4.0 * V.liso(1990, 2098, z)


def _pa_campos(C):
    """Meia largura, fio de cima, espessura, linha do canto quebrado e distância à rachadura."""
    X, Z = C.X, C.Z
    larg = np.interp(Z, [1795, 1852, 1858, 1866, 1874, 1886, 1930, 2010, 2100], [18, 20, 34, 72, 88, 95, 97, 94, 88]) + 0.8 * np.sin(Z / 11.0) + 0.5 * np.sin(Z / 4.3)
    fio = 2098 - 20 * (np.abs(X) / 92) ** 2.4 + 0.9 * np.sin(X / 7.0)
    lasca = np.interp(X, [-120, -96, -86, -78, -66, -58, -52, -45, -39, -35], [2022, 2026, 2036, 2024, 2042, 2032, 2054, 2060, 2090, 2130])
    c = V.curva(RACHA, 1.0, macia=False)
    d, k = cKDTree(c).query(np.stack([X[:, 0, :].ravel(), Z[:, 0, :].ravel()], 1))
    rd = (d - np.interp(k, [0, len(c) * 0.75, len(c)], [9.5, 6.5, 1.4])).reshape(X[:, 0, :].shape)[:, None, :]
    return larg, fio, lasca, rd


def arma_1(m):
    PR = _pr()
    pau, pega = _haste_e_pega(m, 0)
    # ponta de madeira gasta, esfiapada, no lugar da ponteira
    C = V.Caixa((-30, -28, -2), (30, 30, 74), 1.1)
    tr = CJ.Tronco()
    x, y = C.X - tr.cx(np.clip(C.Z, 66, 90)), C.Y - tr.cy(np.clip(C.Z, 66, 90))
    an = np.arctan2(y, x)
    r = np.interp(C.Z, [0, 5, 14, 40, 66], [16.5, 21.5, 19.5, 18.5, 20.5]) + 1.5 * np.abs(np.sin(4.5 * an + C.Z / 38)) - 0.7
    f = np.maximum(np.hypot(x, y) - r, np.maximum(1.2 + 2.6 * V.liso(6, 22, x) + 1.2 * np.sin(5 * an) - C.Z, C.Z - 68))
    f = np.maximum(f, 1.1 - np.abs(an - 0.9 - C.Z / 90) * 14 - 40 * V.liso(26, 46, C.Z) * 0.1)
    ponta = _campo("ponta", f, C, 260, m["madeira"], 36)
    # lâmina: telha com espinha no meio, ombros quase retos
    C = V.Caixa((-104, -64, 1790), (104, 30, 2106), 1.5)
    X, Y, Z = C.X, C.Y, C.Z
    larg, fio, lasca, rd = _pa_campos(C)
    yc, meia = _pa_y(X, Z), _pa_meia(X, Z)
    f = np.maximum(np.abs(Y - yc) - meia, np.maximum((np.abs(X) - larg) * 0.80, Z - fio))
    ex = np.interp(Z, [1850, 1930, 2050], [1.0, 0.62, 0.45])
    espinha = (np.hypot(X / ex, Y - yc) - np.interp(Z, [1790, 1850, 1900, 1990, 2046], [20.0, 20.5, 24, 18, 5])) * ex
    f = V.smin(f, np.maximum(espinha, np.maximum(1792 - Z, Z - 2046)), 7)
    f = np.maximum(f, (Z - lasca) * 0.75 * (X < -33) - 60 * (X >= -33))
    f = np.maximum(f, -rd)
    veio = np.abs(np.sin(X / 6.1 + 1.3 * np.sin(Z / 70.0) + 0.6 * np.sin(X / 17)))
    f = f + 1.2 * np.exp(-(veio / 0.28) ** 2) * V.liso(1850, 1890, Z) + 0.5 * V.ruido(X.shape, (3, 3, 26), 9)
    lam = _campo("lamina", f, C, 2100, m["madeira"], 38)
    # sapata em U: abraça o fio e desce pelos dois lados, mais estreita, até acabar em língua cravada
    beira = np.minimum(larg - np.abs(X), fio - Z)
    lado = np.interp(Z, [1916, 1924, 1960, 2040], [-6, 11, 19, 25]) + 1.2 * np.sin(Z / 9.0)
    faixa = V.smin(fio - Z - 50 - 1.5 * np.sin(X / 13), larg - np.abs(X) - lado, 26)
    g = np.maximum(np.maximum(np.abs(Y - yc) - meia - 3.0, -beira - 2.8), faixa)
    g = np.maximum(g, np.where(X < -33, (Z - lasca + 7 + 2.0 * np.sin(X / 2.6)) * 0.8, -60))
    g = np.maximum(g, -(rd - 1.0))
    g = V.smax(g, -(np.abs(Y - yc) - meia + 1.2 + 60 * (beira < 4)), 0.5) + CJ._martelo(C, 15, 0.8, 3)
    sap = _campo("sapata", g, C, 1250, m["bronze"], 34)

    def frente(x, z, lado=-1, folga=0.0):
        return float(_pa_y(x, z)) + lado * (float(_pa_meia(x, z)) + folga)
    pts = [(-12, 2054), (22, 2055), (54, 2049), (81, 2014), (85, 1976), (86, 1938), (-85, 1976), (-86, 1938)]
    cravos = _rebites("cravos", [((x, frente(x, z, q, 2.4), z), (0, q, 0)) for x, z in pts for q in (-1, 1)], m["bronze"], 5.6, 3.4)
    # corda em X sobre a rachadura, com o laço pelas costas
    cordas = []
    for i, (cx, cz) in enumerate(((-42, 2004), (-36, 1968), (-33, 1936))):
        w, h = 17 - i, 11
        for s in (1, -1):
            a, b = (cx - w, cz - s * h), (cx + w, cz + s * h)
            pts = [(a[0], frente(*a) + 6, a[1]), (a[0] + 1, frente(*a, folga=3.0), a[1]),
                   (cx, frente(cx, cz, folga=5.0 + (4.5 if s < 0 else 0)), cz),
                   (b[0] - 1, frente(*b, folga=3.0), b[1]), (b[0], frente(*b) + 6, b[1])]
            cordas.append(_tubo("corda", pts, 4.5, m["corda"], 6, 70, macio=7))
        for z in (cz + h,):
            pts = [(cx - w, frente(cx - w, z, 1) - 6, z), (cx - w + 2, frente(cx - w, z, 1, 3.0), z),
                   (cx + w - 2, frente(cx + w, z, 1, 3.0), z), (cx + w, frente(cx + w, z, 1) - 6, z)]
            cordas.append(_tubo("corda", pts, 4.5, m["corda"], 6, 70, macio=14))
    amarra = [_cintas_linho("amarra", 1786, 10.5, 6, 24, (20.8, 20.8), m["couro_gasto"], esp=4.4)]
    # ponta da correia, solta para fora e colada na haste
    amarra.append(PR.acabar(PR.varrer("ponta_da_correia", [Vector(_m(q)) for q in ((23, -9, 1802), (26, -9, 1786), (25.5, -8, 1766), (27, -8, 1744), (25, -7, 1722))],
                                      [(0.0, -0.010), (0.003, -0.009), (0.003, 0.009), (0.0, 0.010)], m["couro_gasto"], ref=(0, 1, 0)), 40, wn=False))
    gancho = CJ.gancho(m, pts=((0, -16, 1806), (0, -34, 1811), (0, -50, 1810), (0, -62, 1809), (0, -72, 1808.5), (0, -82, 1812), (0, -89, 1822), (0, -90, 1835)), lado=10.0)
    return {"haste": pau + [ponta], "pega_e_amarras": pega + amarra, "lamina": [lam], "metal": [sap, cravos] + gancho,
            "costura": cordas, "sino": _sino(m, "bronze")}


# ==========================================================================
# 2. Tenebrário de Finados
# ==========================================================================

# sete velas em escada: a do meio inteira, as outras gastas, cada uma na sua altura (o jogo acende uma por golpe)
# x, prato, topo, raio, tombo do topo (x, y), semente, raio do pé de cera, triângulos
VELAS = ((-172, 1882, 1916, 16.5, 0, 0, 0, 4.0, 190), (-116, 1912, 1980, 13.5, -4, 3, 1, 5.0, 300), (-58, 1948, 2044, 14.5, 3, 2, 5, 4.5, 300),
         (0, 1975, 2140, 15.0, 0, 0, 2, 4.0, 270),
         (58, 1948, 2062, 16.0, 3, -2, 3, 7.0, 380), (116, 1912, 2004, 14.0, 5, 2, 4, 5.0, 300), (172, 1882, 1942, 15.5, -3, 1, 6, 4.5, 250))
# escorridos de cada vela: (ângulo em graus, até onde desce em fração da vela, raio em cima, raio na gota)
ESCORRE = (((-100, 0.9, 6, 7), (20, 0.5, 3.5, 4)), ((-70, 0.95, 4.5, 6), (-20, 0.45, 2.4, 3.4), (160, 0.7, 3, 4)), ((-115, 0.50, 3.6, 5), (-50, 0.85, 3.0, 4.4), (70, 0.6, 3, 4)),
           ((-55, 0.30, 2.2, 3.2),),
           ((-120, 0.62, 5.5, 7), (-85, 0.28, 2.4, 3.2), (-35, 1.0, 3.2, 5.0), (90, 0.8, 5, 6)), ((-80, 0.55, 3, 4.4), (-150, 1.0, 5.5, 6.5), (40, 0.4, 2.6, 3.6)),
           ((-60, 0.95, 4.6, 6), (-125, 0.45, 2.6, 3.6), (110, 0.6, 3, 4)))


def _vela(m, k):
    x, zb, zt, r0, tx, ty, sem, pe, tris = VELAS[k]
    inteira = x == 0
    C = V.Caixa((x - 30, -30, zb - 1), (x + 30, 30, zt + 5), 1.1)
    s = np.clip((C.Z - zb) / (zt - zb), 0, 1) ** 2
    X, Y, Z = C.X - x - tx * s, C.Y - ty * s, C.Z
    rad, an = np.hypot(X, Y), np.arctan2(Y, X)
    corpo = r0 * (1.0 - 0.10 * (Z - zb) / (zt - zb)) + 0.5 * np.sin(Z / 13 + sem)
    lado = math.radians(ESCORRE[k][0][0])                               # a beirada baixou do lado que escorreu mais
    borda = zt - (1.0 if inteira else 1.5 + 5.5 * (0.5 + 0.5 * np.cos(an - lado)) ** 2 + 1.2 * np.sin(3 * an + sem))
    f = V.smax(rad - corpo, Z - borda, 2.0)
    if inteira:                                                       # ombro de vela nova
        f = V.smax(f, (rad + (Z - zt) * 0.9) * 0.74 - 4, 3)
    else:
        f = np.maximum(f, -np.maximum(rad - corpo + 3.6, borda - 7 - Z))                          # poço da cera
    f = V.smin(f, np.hypot(np.maximum(rad - r0 + 1, 0) * 0.75, Z - zb - 1) - pe, 5)
    for i, (g, ate, a, b) in enumerate(ESCORRE[k]):
        c, q = math.cos(math.radians(g)), math.sin(math.radians(g))
        z0, z1 = zt - (8 if inteira else 5), max(zb + 3, zt - (zt - zb) * ate)
        meio = r0 + 1.0
        torto = 3.0 * math.sin(1.7 * i + sem)
        f = V.smin(f, CJ._capsula((X, Y, Z), (meio * c, meio * q, z0), ((meio + 0.6) * c - torto * q, (meio + 0.6) * q + torto * c, z1), a * 0.55, a * 0.75), 2.5)
        f = V.smin(f, CJ._capsula((X, Y, Z), ((meio + 0.6) * c - torto * q, (meio + 0.6) * q + torto * c, z1 + 5), ((meio + 1) * c - torto * q, (meio + 1) * q + torto * c, z1), b * 0.7, b), 2.0)
    f = np.maximum(f, zb - 0.5 - Z)
    ob = _campo("vela", f, C, tris, m["cera"], 44)
    pav = _tubo("pavio", [(x + tx, ty, zt - 10), (x + tx + 0.5, ty, zt), (x + tx + 2.5, ty - 1, zt), (x + tx + 5, ty - 1.5, zt + 5)], [2.6, 2.4, 2.6, 1.6], m["pavio"], 5)
    return ob, pav


def arma_2(m):
    pau, pega = _haste_e_pega(m, 0)
    tr = CJ.Tronco()
    PR = _pr()
    cintas = []
    for i, z in enumerate((1440, 1560)):
        obs = CJ.virola(m, z - 17, z + 17, 23.6, 260)
        mt = Matrix.Translation(Vector((float(tr.cx(z)) / 1000, float(tr.cy(z)) / 1000, 0))) @ Matrix.Rotation(0.8 * i, 4, "Z")
        cintas += [PR.transformar(o, mt) for o in obs]
    # armação: barra forjada quadrada, soquete no meio, orelhas nos cantos
    C = V.Caixa((-208, -30, 1802), (208, 96, 1986), 1.6)
    X, Y, Z = C.X, C.Y, C.Z
    a, b, topo = np.array([-190.0, 1835]), np.array([190.0, 1835]), np.array([0.0, 1975])

    def barra(p, q, meia=7.0, my=7.0):
        d = (q - p) / np.linalg.norm(q - p)
        s, n = (X - p[0]) * d[0] + (Z - p[1]) * d[1], (X - p[0]) * -d[1] + (Z - p[1]) * d[0]
        L = np.linalg.norm(q - p)
        return np.maximum(V.caixa2(n, Y, meia, my, 1.4), np.maximum(-s - 5, s - L - 5))
    f = np.minimum(barra(a, b), np.minimum(barra(a, topo), barra(b, topo)))
    for x, z in ((-175, 1839), (175, 1839), (0, 1965)):               # chapa de canto rebitada
        f = np.minimum(f, np.maximum(np.maximum(np.abs(X - x) * 0.72 + np.abs(Z - z) - 21, np.abs(Y) - 9.2), 1829 - Z))
    f = np.minimum(f, V.smax(np.hypot(X, Y) - 25.5, np.maximum(1826 - Z, Z - 1850), 2.0))         # soquete
    f = np.minimum(f, np.maximum(np.hypot(X, Y) - np.interp(Z, [1848, 1868], [17, 6]), np.maximum(1845 - Z, Z - 1866)))
    # 2 pés curtos para trás: barra que sai da base, dobra e pousa em garra; escora até o lado do triângulo
    for q in (1, -1):
        for a, b, r0, r1 in (((104, 0, 1835), (100, 58, 1835), 7.0, 6.6), ((100, 58, 1835), (102, 82, 1812), 6.6, 5.6), ((102, 82, 1812), (103, 90, 1812), 7.6, 6.0),
                             ((100, 54, 1838), (62, 2, 1928), 5.0, 5.0)):
            a, b = (np.array([v[0] * q, v[1], v[2]], np.float32) for v in (a, b))
            f = np.minimum(f, CJ._capsula((X, Y, Z), a, b, r0, r1))
    f = f + CJ._martelo(C, 11, 1.0, 21)
    arm = [_campo("armacao", f, C, 1900, m["ferro"], 34)]
    for x, zb in ((v[0], v[1]) for v in VELAS):                                            # espiga e prato
        zl = 1835 + 140 * (1 - abs(x) / 190) if x else 1972
        arm.append(_torno("prato", [(5.5, zl - 2), (5.0, zb - 9), (9, zb - 5), (21.5, zb - 2.5), (24.0, zb + 5), (22.0, zb + 5), (19, zb), (0, zb)], m["ferro"], 12, (x, 0, 0)))
    reb = _rebites("rebites", [((x, s * 9.0, z), (0, s, 0)) for x, z in ((-175, 1839), (175, 1839), (0, 1962), (-14, 1838), (14, 1838)) for s in (-1, 1)
                               if abs(x) != 14] + [((x, -s * 22.5, 1838), (x / 40, -s, 0)) for x in (-12, 12) for s in (1, -1)], m["rebite"], 5.0, 3.4)
    velas, pavios = [], []
    for k in range(len(VELAS)):
        v, p = _vela(m, k)
        velas.append(v)
        pavios.append(p)
    # cera que escorreu do prato e endureceu pendurada
    C = V.Caixa((-206, -28, 1800), (206, 28, 1956), 1.5)
    f = np.full(C.X.shape, 30.0, np.float32)
    for x, zb, h, dy, a in ((-190, 1882, 66, -7, 5.0), (-171, 1882, 22, -18, 3.2), (-158, 1882, 38, 11, 4.0), (-127, 1912, 28, -13, 3.2), (-106, 1912, 50, -15, 4.2),
                            (-75, 1948, 34, -9, 3.4), (-66, 1948, 14, -16, 2.6), (40, 1948, 20, -13, 3.0), (50, 1948, 72, -18, 5.4), (70, 1948, 40, 12, 4.0),
                            (105, 1912, 24, 12, 3.0), (125, 1912, 42, -14, 4.2), (160, 1882, 16, -15, 2.8), (190, 1882, 50, -4, 4.4)):
        cx = min(VELAS, key=lambda q: abs(q[0] - x))[0]
        P = (C.X, C.Y, C.Z)
        f = np.minimum(f, CJ._capsula(P, (x, dy, zb + 4), (x, dy, zb - h * 0.7), a * 1.15, a * 0.45))
        f = V.smin(f, CJ._capsula(P, (x, dy, zb - h * 0.7), (x, dy, zb - h), a * 0.45, a * 0.75), 2.0)
        f = V.smin(f, CJ._capsula(P, (x, dy, zb + 4), (cx + (x - cx) * 0.55, dy * 0.55, zb + 4), a, a), 3.0)
    velas.append(_campo("escorrido", f, C, 900, m["cera"], 48))
    ferro = CJ.ponteira(m) + CJ.virola(m) + CJ.gancho(m)
    return {"haste": pau, "pega": pega, "ferragem": ferro + cintas, "rebites": [reb], "armacao": arm, "velas": velas,
            "pavios": pavios, "sino": _sino(m, "ferro")}


# ==========================================================================
# 3. Duas Penas
# ==========================================================================

RAQUE = ((20, 1832), (62, 1872), (104, 1915), (122, 1960), (134, 2050), (126, 2145))


def _pena(m, lado, inteira):
    """Pena de aço: cada barba é uma lâmina facetada que monta na de baixo; `lado` = sinal de x.
    A pena cortada acaba em bico, z 2060."""
    PR = _pr()
    c = V.curva(np.array(RAQUE, float), 1.0)
    t = np.gradient(c, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(c, axis=0).T))])
    L = s[-1]
    g20 = math.radians(20)
    vs, fs = [], []

    def em(q, d, fundo):
        """Ponto da folha: q ao longo da raque, d para fora (mm), fundo = para trás."""
        i = min(len(c) - 1, int(np.searchsorted(s, min(q, L))))
        p = c[i] + t[i] * max(0.0, q - L)
        n = np.array([t[i][1], -t[i][0]])
        y = d * math.sin(g20) + 5.0 * (max(d, 0) / 38) ** 2 + fundo
        return np.array([p[0] + n[0] * d * math.cos(g20), y, p[1] + n[1] * d * math.cos(g20)])

    def barba(q0, comp, larg, sinal, sobe, frente):
        """Lâmina de seção em losango, da raque à beira; `sobe` = avanço por mm para fora."""
        b = len(vs)
        for f, w in ((0.0, 0.85), (0.45, 1.0), (0.84, 0.92)):
            d = sinal * comp * f
            q = q0 + sobe * comp * (0.8 * f + 0.2 * f * f)
            e = 2.0 * (1 - 0.60 * f)
            vs.extend([_m(em(q - larg * w / 2, d, frente + 0.4)), _m(em(q + larg * w * 0.10, d, frente - e)),
                       _m(em(q + larg * w / 2, d, frente + 0.4)), _m(em(q + larg * w * 0.10, d, frente + e))])
        vs.append(_m(em(q0 + sobe * comp + larg * 0.34, sinal * comp, frente)))
        for i in range(2):
            for k in range(4):
                fs.append((b + 4 * i + k, b + 4 * i + (k + 1) % 4, b + 4 * i + 4 + (k + 1) % 4, b + 4 * i + 4 + k))
        fs.extend((b + 8 + k, b + 8 + (k + 1) % 4, b + 12) for k in range(4))
    passo, q, i = 14.0, 0.20 * L, 0
    fim = L - 26 if inteira else float(np.interp(2052, c[:, 1], s))
    cortes = {5, 10, 15} if inteira else {4, 8, 11}                      # onde a folha abre
    while q < fim - 8:
        u = q / L
        w = 43 * float(V.liso(0.12, 0.38, u)) ** 0.7 * (1 - 0.66 * float(V.liso(0.62, 1.02, u)))
        if not inteira:                                                 # corte na diagonal
            w = min(w, max(6.0, (fim - q) * 0.50))
        if i in cortes:
            q += 9.0
        barba(q, w * (0.93 if i + 1 in cortes else 1.0), passo * 1.75, 1, 0.80, 0.7 * (-1) ** i)
        if u > 0.22:
            barba(q + 4, 17 * (w / 43) ** 0.5, passo * 1.7, -1, 1.15, 0.7 * (-1) ** i)
        q += passo
        i += 1
    if inteira:                                                         # ponta: 3 lâminas quase a prumo
        for d, k in ((9, 1), (7, -1)):
            barba(L - 24, d, 17, k, 1.2, 0.5 * k)
    alto = max(v[2] for v in vs) * 1000 + CJ.PEGA_Z
    if alto > 2146:                                                     # nada passa do teto
        vs = [np.array([v[0], v[1], min(v[2], (2146 - CJ.PEGA_Z) / 1000)]) for v in vs]
    ob = PR.malha("pena", vs, fs, m["aco"])
    _virar(ob)
    PR.uv_smart(ob, 50)
    ob = PR.acabar(ob, 18, wn=False)
    r = V.curva(np.array(RAQUE, float), 14.0)
    if not inteira:
        r = np.vstack([r[r[:, 1] < 2040], [[133.6, 2046], [133.2, 2064]]])
    k = np.linspace(0, 1, len(r))
    raio = 7.2 - (4.9 if inteira else 2.4) * k ** 1.5
    if not inteira:
        raio[-1] = 1.2
    pts = [(12, 0, 1818)] + [(x, 0, z) for x, z in r]
    rq = _tubo("raque", pts, 1.0, m["latao"], 8, 50)
    co = rq.data.vertices
    for i, rr in enumerate([7.2] + list(raio)):                      # raio por anel
        o = Vector(_m(pts[i]))
        for j in range(8):
            co[i * 8 + j].co = o + (co[i * 8 + j].co - o) * float(rr)
    obs = [ob, rq]
    if lado < 0:
        for o in obs:
            PR.transformar(o, Matrix.Diagonal((-1, 1, 1, 1)))
            o.data.flip_normals()
    return obs


def _bico(m):
    """Ponteira em bico de pena de aço: folha curva, ombros, furo e fenda com tinta."""
    tr = CJ.Tronco()
    C = V.Caixa((-28, -28, -1), (28, 28, 134), 1.05)
    X, Y, Z = C.X - tr.cx(np.clip(C.Z, 66, 134)) * V.liso(60, 110, C.Z), C.Y - tr.cy(np.clip(C.Z, 66, 134)) * V.liso(60, 110, C.Z), C.Z
    w = np.interp(Z, [0, 8, 28, 48, 62, 74, 88, 134], [2.6, 4.6, 9.5, 16.5, 21.2, 22.4, 22.0, 22.6])
    dp = np.interp(Z, [0, 20, 60, 90, 134], [2.4, 5.5, 14, 21.5, 22.6])
    f = (np.sqrt((X / w) ** 2 + (Y / dp) ** 2) - 1) * np.minimum(w, dp) * 0.9
    f = V.smax(f, (np.abs(X) * 0.8 + np.abs(Y) * 0.55 - w * 0.98), 1.0)
    fenda = np.maximum(np.abs(X) - 1.5, np.maximum(Z - 74, Y))
    furo = np.maximum(np.hypot(X, Z - 78) - 5.0, Y)
    f = np.maximum(f, -np.minimum(fenda, furo))
    for z in (100, 126):
        f = np.minimum(f, np.hypot(np.maximum(np.hypot(X, Y) - 22.6, 0), np.maximum(np.abs(Z - z) - 2.4, 0)) - 1.7)
    f = np.maximum(f, np.maximum(0.4 - Z, Z - 130))
    ob = _campo("ponteira", f, C, 620, m["aco"], 34, alisa=0.4)
    # tinta no fundo da fenda e do furo
    pts = [(0, -float(np.interp(z, [0, 20, 60, 90], [2.4, 5.5, 14, 21.5])) + 2.0, z) for z in (3, 20, 40, 60, 73, 84)]
    tinta = _tubo("tinta", pts, [1.4, 1.9, 2.0, 2.2, 5.2, 5.2], m["sulco"], 5)
    return [ob, tinta]


def arma_3(m):
    pau, pega = _haste_e_pega(m)
    cr, arv, M = _cranio(m, 3)
    penas = [_pena(m, -1, True), _pena(m, 1, False)]
    colo = _pescoco(m, ((0, 0, 1812), (0, 2, 1850), (0, 8, 1885), (0, 14, 1930)), 17, 11, m["madeira"])
    aneis = [_torno("anel", [(24.5, z - 4), (29.5, z - 3.4), (30.5, z), (29.5, z + 3.4), (24.5, z + 4)], m["latao"], 18) for z in (1798, 1833)]
    copo = _torno("copo", [(26, 1833), (28, 1842), (21, 1852), (19, 1860), (16.5, 1862)], m["aco"], 14)
    return {"haste": pau, "pega_e_tira": pega + [o for o in cr if o.name.startswith(("tira", "no"))],
            "duas_penas": [p[0] for p in penas], "ferragem": _bico(m) + CJ.virola(m) + CJ.gancho(m) + [copo],
            "latao": [p[1] for p in penas] + aneis, "colo": [colo],
            "cranio": [o for o in cr if not o.name.startswith(("tira", "no"))], "sino": _sino(m, "latao")}


# ==========================================================================
# 4. Báculo do Abade
# ==========================================================================

TAU = ((0, 1850), (40, 1872), (76, 1886), (112, 1884), (140, 1870), (148, 1848), (138, 1823), (112, 1812), (88, 1822), (82, 1842))


def _no_do_abade(m, zc=1560.0):
    """Nó de aço com 4 janelas de quatro lobos, aros e molduras de ouro, um osso da mão em cada janela."""
    PR = _pr()
    tr = CJ.Tronco()
    cx, cy = float(tr.cx(zc)), float(tr.cy(zc))
    C = V.Caixa((-44, -44, -42), (44, 44, 42), 1.05)
    X, Y, Z = C.X, C.Y, C.Z
    rad, an = np.hypot(X, Y), np.arctan2(Y, X)
    bojo = 39.0 - 14.0 * (np.abs(Z) / 35) ** 2.6
    k = np.round(an / (math.pi / 2))
    da = an - k * math.pi / 2
    u = rad * np.sin(da)
    lobos = np.min([np.hypot(u - a, Z - b) for a, b in ((8.5, 0), (-8.5, 0), (0, 8.5), (0, -8.5))], axis=0) - 9.5
    f = V.smax(rad - bojo, np.abs(Z) - 34, 2.0)
    f = np.maximum(f, -np.maximum(lobos, 27 - rad))
    corpo = _campo("no", f, C, 440, m["aco_escurecido"], 36)
    g = np.maximum(np.abs(lobos - 2.0) - 2.1, np.maximum(rad - bojo - 2.6, bojo - 3 - rad))
    mold = _campo("molduras", g, C, 480, m["ouro"], 40, alisa=0.4)
    fundo = _torno("fundo", [(28.0, zc - 20), (28.4, zc), (28.0, zc + 20)], m["fundo_janela"], 16, (cx, cy, 0))
    aros = [_torno("aro", [(21, zc + s * 34 - 5), (28, zc + s * 34 - 4), (30.5, zc + s * 34), (28, zc + s * 34 + 4), (21, zc + s * 34 + 5)], m["ouro"], 16, (cx, cy, 0)) for s in (-1, 1)]
    mt = Matrix.Translation(Vector((cx, cy, zc)) / 1000 + Vector((0, 0, 0)))
    for o in (corpo, mold):                                          # campo em torno de z 0 -> no lugar
        PR.transformar(o, mt)
    ossos = []
    for q in range(4):
        a = q * math.pi / 2
        c, s = math.cos(a), math.sin(a)
        perfil = [(1.5, -13), (4.6, -11.5), (5.0, -8.5), (2.9, -4.5), (2.5, 2), (3.4, 6), (4.3, 9), (2.6, 12)]
        o = PR.torno("falange", [(r / 1000, z / 1000) for r, z in perfil], m["osso_limpo"], lados=5)
        PR.transformar(o, Matrix.Translation(Vector(_m((cx + 31.5 * c, cy + 31.5 * s, zc)))) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(0.28 * (-1) ** q, 4, "X"))
        ossos.append(PR.acabar(o, 60, wn=False))
    return [corpo], [mold] + aros, [fundo], ossos


def _folha(p, r, mat, chata=0.55):
    """Folha ou gavinha: gota varrida que afina até a ponta."""
    q = V.curva(np.array([(x, y, z) for x, y, z in p], float), 9.0)
    k = np.linspace(0, 1, len(q))
    return _tubo("folha", q, list(r * (0.55 + 1.6 * k * (1 - k) ** 1.2 + 0.2 * k) * (1 - k ** 3) + 0.5), mat, 6, 45, sy=chata, ref=(0, 1, 0))


def _bracos(m, esc=1.0, z0=1850.0, giros=(0.0, math.pi)):
    """Os 2 braços do T: barra canelada varrida que enrola em voluta, broto na ponta, 3 folhas."""
    PR = _pr()
    grande = esc == 1.0
    tau = (np.array(TAU, float) - [0, 1850]) * esc + [0, z0]
    c = V.curva(tau, 1.0)
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(c, axis=0).T))])
    L = s[-1]
    u = np.linspace(0, 1, 20 if grande else 13)
    p = np.stack([np.interp(u * L, s, c[:, k]) for k in (0, 1)], 1)
    r = np.interp(u, [0, 0.30, 0.62, 0.94, 1.0], [15.0, 14.0, 9.0, 6.8, 5.0]) * (1 if grande else 0.70)
    #   (no plano, na fundura): quina, canelura, filete... frente e costas iguais
    face = [(1.0, 0.34), (0.70, 0.76), (0.40, 0.58), (0.0, 0.92), (-0.40, 0.58), (-0.70, 0.76), (-1.0, 0.34)]
    if not grande:
        face = [(1.0, 0.34), (0.55, 0.62), (0.0, 0.92), (-0.55, 0.62), (-1.0, 0.34)]
    sec = face + [(q, -y) for q, y in face[::-1]]
    pts = [Vector(_m((x, 0, z))) for x, z in p]
    t = np.gradient(p, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    normais = [Vector((q[1], 0, -q[0])) for q in t]
    corpo = PR.varrer("bracos", pts, sec, m["ouro"], escala=list(r / 1000), normais=normais)
    _virar(corpo)
    obs = [PR.acabar(corpo, 28, wn=False)]
    x, z = tau[-1]
    broto = _torno("broto", [(a * (1 if grande else 0.72), b * (1 if grande else 0.72)) for a, b in ((0, -13), (6.2, -9), (8.6, -2), (7.0, 6), (3.0, 13), (0, 17))], m["ouro"], 8 if grande else 6, (0, 0, CJ.PEGA_Z), vivo=50)
    PR.transformar(broto, Matrix.Translation(Vector(_m((x - 1, 0, z + 6)))) @ Matrix.Rotation(-0.25, 4, "Y"))
    obs.append(broto)
    if grande:
        obs.append(_folha([(x + 1, 0, z - 6), (x + 9, 0, z + 3), (x + 9, 0, z + 14)], 5.0, m["ouro"]))
        obs.append(_folha([(x - 3, 0, z - 6), (x - 11, 0, z + 2), (x - 12, 0, z + 12)], 5.0, m["ouro"]))
        folhas = ((((104, 0, 1890), (128, 0, 1902), (146, 0, 1903), (163, 0, 1913)), 10.0), (((146, 0, 1862), (160, 0, 1850), (165, 0, 1834), (174, 0, 1822)), 8.5))
    else:
        folhas = ((((78, 0, z0 + 18), (92, 0, z0 + 20), (100, 0, z0 + 13), (110, 0, z0 + 14)), 7.5),)
    for a, r0 in folhas:
        obs.append(_folha(a, r0, m["ouro"], 0.7))
    # anel que ata a folha maior
    for q in (8,) if grande else ():
        n = Vector(normais[q])
        obs.append(_tubo("anel_do_braco", [(p[q][0] + 1000 * n.x * r[q] / 1000 * 1.12 * math.cos(w), r[q] * 1.02 * math.sin(w), p[q][1] + n.z * r[q] * 1.12 * math.cos(w))
                                           for w in np.linspace(0, 2 * math.pi, 13)[:-1]], 2.6, m["ouro"], 5, fechado=True, tampas=False))
    out = []
    for g in giros:                                                  # um braço por direção
        for o in obs:
            e = o.copy()
            e.data = o.data.copy()
            bpy.context.scene.collection.objects.link(e)
            out.append(PR.transformar(e, Matrix.Rotation(g, 4, "Z")))
    for o in obs:
        bpy.data.objects.remove(o)
    return out


def _coxim(m, arv):
    """Almofada de ouro de 8 gomos com friso, sobre um colarinho; em cima, o cálice onde a nuca assenta."""
    PR = _pr()
    perfil = [(18, 1861, 0), (30, 1864, 0.4), (42, 1873, 0.9), (47, 1886, 1), (45, 1898, 1), (36, 1909, 0.8), (22, 1915, 0.3), (14, 1916, 0)]
    n = 32
    vs = []
    for r, z, g in perfil:
        for k in range(n):
            a = 2 * math.pi * k / n + (z - 1886) / 60
            f = (0.85, 0.96, 1.0, 0.96)[k % 4]                      # vale vivo, gomo cheio
            q = r * (1 - (1 - f) * g)
            vs.append(_m((q * math.cos(a), q * 0.95 * math.sin(a), z)))
    fs = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(perfil) - 1) for k in range(n)]
    ob = PR.malha("coxim", vs, fs, m["ouro"])
    PR.uv_smart(ob, 60)
    obs = [PR.acabar(ob, 26, wn=False)]
    obs.append(_torno("colarinho", [(27, 1836), (28, 1842), (24, 1846), (19, 1851), (19, 1856), (26, 1860), (28, 1864), (22, 1868)], m["ouro"], 16))
    # o cálice sobe até a metade da volta entrar no osso (o crânio ergue o rosto)
    toca = [arv.ray_cast(Vector(_m((31 * math.cos(a), 14 + 31 * math.sin(a), 1945))), Vector((0, 0, 1)), 0.09)[0] for a in np.linspace(0, 2 * math.pi, 24)]
    sobe = float(np.median([h.z * 1000 + CJ.PEGA_Z for h in toca if h is not None])) + 2 - 1984
    obs.append(_torno("calice", [(24, 1908), (25, 1914), (17, 1920), (13.5, 1932), (15, 1940), (19, 1944), (15, 1948), (20, 1958 + sobe * 0.5), (30, 1970 + sobe), (34, 1982 + sobe), (30, 1984 + sobe), (0, 1976 + sobe)], m["ouro"], 12, (0, 14, 0)))
    return obs


def _faixa_no_cranio(m, osso, M, mat, larg=0.020, alto=0.040, folga=0.0028):
    """Aro rígido em volta da testa e da calota, fechado por dentro, a `folga` do osso: a medida sai da superfície
    inteira do crânio, não de raios soltos (entre um raio e outro o osso furava o ouro)."""
    PR = _pr()
    s = CJ.CRANIO["escala"]
    n, w = 32, larg / 2
    v = np.array([tuple(M.inverted() @ (osso.matrix_world @ q.co)) for q in osso.data.vertices])
    osso.data.calc_loop_triangles()
    t = v[np.array([tuple(q.vertices) for q in osso.data.loop_triangles])]
    g = [(i / 6, j / 6) for i in range(7) for j in range(7 - i)]
    q = np.concatenate([t[:, 0] * (1 - i - j) + t[:, 1] * i + t[:, 2] * j for i, j in g]) - np.array([0, 0.010 * s, 0])
    a = np.arctan2(q[:, 1], q[:, 0]) % (2 * math.pi)
    z, r = q[:, 2] - (alto + 0.012 * np.sin(a)) * s, np.hypot(q[:, 0], q[:, 1])
    # função de apoio: h(t) = quanto o aro avança na direção t. Série curta em h, com raio de curva mínimo, dá uma roda
    # sempre convexa e sem canto; a programação linear acha a menor que cobre todas as fatias do osso
    K = np.arange(8)
    base = lambda t: np.hstack([np.cos(np.outer(t, K)), np.sin(np.outer(t, K[1:]))])           # noqa: E731
    k2 = np.r_[K, K[1:]] ** 2
    ta = np.arange(128) * 2 * math.pi / 128
    B, O = base(ta), np.zeros((128, 15))
    A, lim = [np.hstack([B * (1 - k2), O]), np.hstack([O, B * (1 - k2)])], [np.full(256, 0.022)]
    px, py = r * np.cos(a), r * np.sin(a)
    for zf in np.linspace(-w - folga, w + folga, 13):
        p = np.abs(z - zf) < 0.0012
        y = float(np.clip((zf + w) / larg, 0, 1))
        A.append(np.hstack([B * (1 - y), B * y]))
        lim.append((np.cos(ta)[:, None] * px[p] + np.sin(ta)[:, None] * py[p]).max(1))
    x = linprog(np.r_[B.mean(0), B.mean(0)], -np.vstack(A), -np.concatenate(lim), bounds=(None, None)).x.reshape(2, 15)     # borda de baixo, borda de cima
    t, d1 = np.arange(n) * 2 * math.pi / n, 1e-4
    nn = np.stack([np.cos(t), np.sin(t)], 1)
    P = [(base(t) @ q)[:, None] * nn + ((base(t + d1) - base(t - d1)) @ q / (2 * d1))[:, None] * np.stack([-nn[:, 1], nn[:, 0]], 1) for q in x]
    e0 = folga
    perfil = [(-w, e0), (-w, e0 + 0.0054), (-w * 0.70, e0 + 0.0054), (-w * 0.60, e0 + 0.0036), (w * 0.60, e0 + 0.0036), (w * 0.70, e0 + 0.0054), (w, e0 + 0.0054), (w, e0)]
    vs = []
    for h, e in perfil:
        y = (h + w) / larg
        for u in P[0] * (1 - y) + P[1] * y + nn * e:
            vs.append(M @ Vector((u[0], 0.010 * s + u[1], (alto + 0.012 * u[1] / np.hypot(*u)) * s + h)))
    q = len(perfil)
    fs = [(i * n + k, i * n + (k + 1) % n, (i + 1) % q * n + (k + 1) % n, (i + 1) % q * n + k) for i in range(q) for k in range(n)]
    ob = PR.malha("aro_da_testa", vs, fs, mat)
    d = [x[3] for x in map(BVHTree.FromPolygons([tuple(x) for x in vs], fs).find_nearest, [osso.matrix_world @ p.co for p in osso.data.vertices]) if x[3] is not None]
    print(f"[kits] aro da testa: folga mínima do osso {min(d) * 1000:.1f} mm; fura {len(BVHTree.FromPolygons([tuple(x) for x in vs], fs).overlap(BVHTree.FromObject(osso, bpy.context.evaluated_depsgraph_get())))} faces")
    PR.uv_smart(ob, 66)
    return PR.acabar(ob, 35, wn=False)


def arma_4(m):
    PR = _pr()
    pau, pega = _haste_e_pega(m, passo=38.0)
    cr, arv, M = _cranio(dict(m, cinza_mortalha__couro=m["ouro"]), 4, tris=1520)
    corpo, ouro, fundo, ossos = _no_do_abade(m)
    aneis = [_torno("friso", [(24.5, z - 2.6), (29.6, z - 2), (29.6, z + 2), (24.5, z + 2.6)], m["ouro"], 14) for z in (1799, 1831)]
    tr = CJ.Tronco()
    aneis.append(_torno("friso", [(23, 62.5), (28.6, 63.5), (28.6, 68.5), (23, 69.5)], m["ouro"], 18, (float(tr.cx(66)), float(tr.cy(66)), 0)))
    sino = _sino(m, "ouro")
    # tira de pergaminho atada à asa: cai pela frente do sino
    z0 = 1790 - 41
    pts = [(9, -72 - 5, z0 + 3), (10, -72 - 16, z0 - 4), (10, -72 - 35, z0 - 12), (11, -72 - 41, z0 - 34), (12, -72 - 45, z0 - 60), (11, -72 - 51, z0 - 84), (13, -72 - 50, z0 - 106)]
    pg = PR.varrer("pergaminho", [Vector(_m(q)) for q in V.curva(np.array(pts, float), 11.0)], [(-0.0006, -0.010), (0.0006, -0.010), (0.0012, 0.0), (0.0006, 0.010), (-0.0006, 0.010)],
                   m["pergaminho"], ref=(1, 0, 0), normais=[Vector((0.1, -1, 0.35))] * len(V.curva(np.array(pts, float), 11.0)))
    laco = _tubo("laco", [(-7, -74, z0 + 1), (0, -78, z0 + 4), (9, -77, z0 + 3)], 1.8, m["pergaminho"], 5)
    sino += [PR.acabar(pg, 50, wn=False), laco]
    galao = [o for o in cr if o.name.startswith(("tira", "no"))]
    return {"haste": pau, "ferragem": pega + CJ.ponteira(m) + CJ.virola(m) + corpo, "bracos_em_t": _bracos(m) + _bracos(m, 0.62, 1868.0, (math.pi / 2, -math.pi / 2)),
            "ouro_menor": CJ.gancho(dict(m, ferro=m["ouro"])) + _coxim(m, arv) + aneis + ouro + galao + [_faixa_no_cranio(m, cr[0], M, m["ouro"])],
            "janelas_do_no": fundo, "cranio_e_ossos": [o for o in cr if o not in galao] + ossos, "sino": sino}


# ==========================================================================
# 5. Lanterna dos Mortos
# ==========================================================================

def _femur(m):
    """Fêmur de pé, de z 1830 a 2050, no eixo (0, 0): cabeça para o lado, trocânter e 2 côndilos."""
    C = V.Caixa((-24, -20, 1828), (24, 20, 2052), 1.2)
    P = (C.X, C.Y, C.Z)
    eixo = V.curva(np.array([(0, 0, 1850), (1, -3, 1900), (1, -4, 1950), (0, -1, 2015)], float), 2.0)
    f = CJ._rastro(C, eixo, 8.6 - 1.6 * np.sin(np.linspace(0, math.pi, len(eixo))))
    f = V.smin(f, CJ._capsula(P, (7, 0, 1838), (3, 0, 1858), 9.5, 6.5), 5)
    f = V.smin(f, CJ._capsula(P, (-7, 0, 1838), (-3, 0, 1858), 9.0, 6.5), 5)
    f = np.maximum(f, -(np.hypot(C.X, (C.Z - 1830) * 0.5) - 2.6))
    f = V.smin(f, CJ._capsula(P, (-2, 0, 2014), (8, 0, 2036), 6.5, 6.0), 4)
    f = V.smin(f, np.sqrt((C.X - 9) ** 2 + C.Y ** 2 + (C.Z - 2040) ** 2) - 11.0, 2.5)
    f = V.smin(f, CJ._capsula(P, (-5, 0, 2016), (-11, 0, 2034), 7.5, 5.0), 4)
    f = f - 0.0 + 0.5 * V.ruido(C.X.shape, (4, 4, 22), 5)
    return _campo("femur", f, C, 290, m["osso_prateado"], 48)


def _polar(r, g, z):
    a = math.radians(g)
    return (r * math.sin(a), -r * math.cos(a), z)


def arma_5(m):
    PR = _pr()
    pau, pega = _haste_e_pega(m)
    prata = m["prata"]
    # base: moldura larga, funda por baixo (o sino pendura no vão), cubo e virola
    base = _torno("base", [(24, 1794), (31, 1797), (33, 1804), (39, 1811), (54, 1817), (70, 1819.5), (118, 1821), (125, 1822.5), (126, 1825), (124, 1827), (113, 1827.5), (111, 1830),
                           (62, 1830), (54, 1834), (0, 1834)], prata, 30, vivo=30)
    # o mesmo gancho, mais baixo na ponta: cabe debaixo do prato
    barra = CJ.gancho(m, pts=((0, -26, 1806), (0, -36, 1811), (0, -48, 1812.5), (0, -60, 1810), (0, -72, 1808.5), (0, -80, 1810), (0, -87, 1814)), lado=9.5)[:1]
    virola = CJ.virola(m, 1756, 1798, 26.0)
    # telhado: beiral, faixa escura, agulha côncava, coruchéus sobre as colunas
    telhado = _torno("telhado", [(0, 2053), (112, 2053), (126, 2052.5), (129.5, 2054), (129.5, 2056), (126, 2057.5), (126, 2091), (129.5, 2092.5), (129.5, 2094.5), (122, 2096.5),
                                 (98, 2101), (70, 2109), (46, 2120), (28, 2133), (15, 2140), (12, 2143), (0, 2150)], prata, 30, vivo=28)
    faixa = _torno("faixa", [(126.6, 2058), (127.2, 2059), (127.2, 2090), (126.6, 2091)], m["esmalte"], 30, vivo=60)
    miudo, luzes = [], []
    for g in range(0, 360, 60):
        x, y, _ = _polar(119, g, 0)
        miudo.append(_torno("corucheu", [(5.5, 2094), (6.0, 2100), (3.6, 2103), (4.8, 2110), (0, 2132)], prata, 6, (x, y, 0), vivo=50))
    # colunas: 5 fêmures com capas; falta o da frente
    fem = _femur(dict(m, osso_prateado=m["osso_femur"]))
    cols = []
    for g in (60, 120, 180, 240, 300):
        o = fem if g == 300 else fem.copy()
        if g != 300:
            o.data = fem.data.copy()
            bpy.context.scene.collection.objects.link(o)
        cols.append(o)
        x, y, _ = _polar(108, g, 0)
        PR.transformar(o, Matrix.Translation(Vector((x, y, 0)) / 1000) @ Matrix.Rotation(math.radians(g + (90 if g < 180 else -90)), 4, "Z"))
        for a, b in ((1830, 1), (2050, -1)):
            p = [(16.5, a), (17.0, a + b * 5), (13.0, a + b * 8), (13.5, a + b * 12), (9.0, a + b * 14)]
            miudo.append(_torno("capa", p if b > 0 else p[::-1], prata, 8, (x, y, 0), vivo=40))
    # arcos ogivais entre as colunas; o da frente é o portal
    for g0, g1, zb in ((60, 120, 2006), (120, 180, 2006), (180, 240, 2006), (240, 300, 2006), (-60, 60, 1978)):
        n, pts = 7, []
        for i in range(n + 1):
            t = i / n
            h = 1 - abs(2 * t - 1) ** 1.9
            pts.append(_polar(107, g0 + (g1 - g0) * t, zb + (2044 - zb) * (0.86 * h + 0.14 * (1 - abs(2 * t - 1)))))
        miudo.append(_tubo("arco", pts, [1.5, 5.4, 5.4, 5.4, 5.4, 5.4, 1.5], prata, 4, 30))
    # velas de cristal com a chama dentro
    cristais = []
    for x, h in ((-44, 150), (0, 190), (44, 130)):
        c, e = (x, 78 if x else 83, 0), (1.0 if x else 0.78)                 # a do meio é mais fina: cabe entre a nuca e o fêmur
        cristais.append(_torno("cristal", [(13 * e, 1829), (16 * e, 1840), (15 * e, 1830 + h - 34), (9.5 * e, 1830 + h - 14), (0, 1830 + h)], m["cristal"], 6, c, vivo=20))
        luzes.append(_torno("chama", [(0, 1830 + h - 66), (5.2, 1830 + h - 54), (6.0, 1830 + h - 46), (2.6, 1830 + h - 30), (0, 1830 + h - 14)], m["chama"], 6, c, vivo=60))
    # 3 brancos que não se confundem: crânio em osso velho, fêmur azulado e fosco, prata que reflete
    cr, arv, M = _cranio(dict(m, osso=m["osso_cranio"]), 5)
    ped = _torno("pedestal", [(34, 1834), (36, 1840), (22, 1846), (13, 1858), (11, 1902), (14, 1924)], prata, 12, (0, -26, 0))
    # sinais acesos na faixa (rascunho: a forma da letra é da textura) e luz no fundo dos 41 talhos
    sinais = []
    def traco(k, u0, z0, u1, z1, e=1.5):
        """Traço reto na faixa: (u, z) em mm a partir do centro da letra k."""
        d = np.array([u1 - u0, z1 - z0], float)
        n = np.array([-d[1], d[0]]) / (np.linalg.norm(d) + 1e-9) * e
        g = lambda u, z: Vector(_polar(127.9, 9 + 18 * k + math.degrees(u / 127.9), 2075 + z))    # noqa: E731
        sinais.append([g(u0 - n[0], z0 - n[1]), g(u1 - n[0], z1 - n[1]), g(u1 + n[0], z1 + n[1]), g(u0 + n[0], z0 + n[1])])
    gota = [(0, -5.5), (4.6, -1), (4.2, 4), (0, 11), (-4.2, 4), (-4.6, -1), (0, -5.5)]
    lua = [(7.0 * math.cos(a), 3 + 9.0 * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 7)]
    fresta = [(-5, -10.5), (-5, 3), (0, 11), (5, 3), (5, -10.5), (-5, -10.5)]
    losango = [(0, -7), (5.5, 0), (0, 7), (-5.5, 0), (0, -7)]
    for k in range(20):
        tipo = (0, 1, 2, 3)[k % 4]
        linha = (gota, lua, fresta, losango)[tipo]
        for p, q in zip(linha, linha[1:]):
            traco(k, *p, *q)
        for z0, z1 in (((-11.5, -8),), ((3, 10.5),), ((-6, 3),), ((-11.5, -9.5), (9.5, 11.5)))[tipo]:
            traco(k, 0, z0, 0, z1, 1.7)
    arv_h = CJ._arvore(pau[0])
    tr = CJ.Tronco()
    for z, x, meia, alto, inc, _ in CJ.talhos_tabela():
        col = []
        for u in (-1, -0.33, 0.33, 1):
            a = -math.pi / 2 + (x + u * meia) / 19.5
            zc = z + u * meia * inc
            h = alto * (1 - 0.75 * abs(u) ** 2)
            col.append([Vector(CJ._sobre(arv_h, tr, zc + dz, a, 0.5)) * 1000 + Vector((0, 0, CJ.PEGA_Z)) for dz in (-h, h)])
        for i in range(3):
            sinais.append([col[i][0], col[i + 1][0], col[i + 1][1], col[i][1]])
    sin = PR.malha("sinais", [_m(p) for q in sinais for p in q], [tuple(range(4 * i, 4 * i + 4)) for i in range(len(sinais))], m["runa"])
    PR.uv_smart(sin, 66)
    tira = [o for o in cr if o.name.startswith(("tira", "no"))]
    orb = [o for o in cr if o.name.startswith("orb")]
    return {"haste": pau, "torre": pega + CJ.ponteira(m) + virola + [base, telhado, ped] + barra + miudo + tira, "faixa_do_telhado": [faixa],
            "runas_do_telhado": [sin], "colunas": cols, "cranio": [o for o in cr if o not in tira and o not in orb], "cristais": cristais,
            "orbitas_e_chamas": orb + luzes, "sino": _sino(m, "prata")}


# ==========================================================================
# 6. Voz do Abismo
# ==========================================================================

GARRA = ((22, 1805), (88, 1835), (140, 1895), (161, 1970), (156, 2050), (128, 2112), (106, 2145))
COSTELAS = ((-55, 2080), (-110, 2145), (-160, 2120), (160, 2090), (110, 2040), (55, 1980))


def _costela(m, g, topo, partida=False):
    """Costela varrida: lombo em quina, 2 fios, canal aceso na face de dentro."""
    PR = _pr()
    c = V.curva(np.array(GARRA, float), 1.0)
    c = c[:int(np.argmin(np.abs(c[:, 1] - topo) + 1e3 * (c[:, 1] > topo)))+1]
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(c, axis=0).T))])
    n = max(9, int(s[-1] / 23))
    u = np.linspace(0, 1, n + 1)
    p = np.stack([np.interp(u * s[-1], s, c[:, k]) for k in (0, 1)], 1)
    t = np.gradient(p, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    fora = np.stack([t[:, 1], -t[:, 0]], 1)                          # no plano do raio, para fora
    a = math.radians(g)
    er, et, ez = np.array([math.sin(a), -math.cos(a), 0]), np.array([math.cos(a), math.sin(a), 0]), np.array([0, 0, 1.0])
    comp = s[-1] / 480                                               # a que para antes afina menos
    w = 13 - 7.0 * (u * comp) ** 1.3 if partida else 13 - 7.0 * u ** 1.3
    h = 10.0 - 3.6 * u
    no = 1 + 0.10 * np.sin(u * s[-1] / 26 + g) + 0.06 * np.sin(u * s[-1] / 9.5 + 2 * g)
    if not partida:
        w[-1], h[-1] = 3.2, 3.0
        w[-2] *= 0.86
    #   (ao lado, para fora): fio, lombo, fio, beiço, canal, beiço
    sec = [(-1.0, -0.30), (-0.42, 0.42), (0.0, 1.25), (0.42, 0.42), (1.0, -0.30), (0.60, -0.95), (0.38, -0.45), (-0.38, -0.45), (-0.60, -0.95)]
    esporas = {round(n * q) for q in (0.34, 0.60)}                   # o lombo levanta em 2 esporas viradas para cima
    rg = np.random.default_rng(int(g) + 400)
    vs, luz = [], []
    for i in range(n + 1):
        o = er * p[i, 0] + ez * p[i, 1] + et * (3.0 * math.sin(u[i] * 5 + g))
        nf = er * fora[i, 0] + ez * fora[i, 1]
        tg = er * t[i, 0] + ez * t[i, 1]
        for q, r in sec:
            x = o + et * (q * w[i] * no[i]) + nf * (r * h[i] * no[i])
            if q == 0.0 and i in esporas:
                x = x + nf * min(10.0, 170.0 - p[i, 0] - 1.25 * h[i]) + tg * 13.0
            if partida and i == n:
                x = x + tg * (rg.uniform(-9, 9) + 11 * q)
            vs.append(_m(x))
        e = 0.30 + 0.09 * (-1) ** i
        k = min(1.0, (1 - u[i]) * 7 + (0.55 if partida else 0.0))
        for q in (-e * k - 0.05, e * k + 0.05):
            luz.append(_m(o + et * (q * w[i] * no[i] + 1.4 * math.sin(i * 2.4)) - nf * (0.62 * h[i] * no[i])))
    L = len(sec)
    fs = [(i * L + k, (i + 1) * L + k, (i + 1) * L + (k + 1) % L, i * L + (k + 1) % L) for i in range(n) for k in range(L)]
    fs += [tuple(range(L)), tuple(n * L + k for k in range(L))[::-1]]
    ob = PR.malha("costela", vs, fs, m["osso_negro"])
    _virar(ob)
    PR.uv_smart(ob, 60)
    fl = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(1, n - (0 if partida else 1))]
    lz = PR.malha("luz", luz, fl, m["luz"])
    PR.uv_smart(lz, 80)
    return PR.acabar(ob, 16, wn=False), lz


def _virar(ob):
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()


def _boca_aberta(ob, M, graus=17):
    """Gira a mandíbula (ilha de baixo) na dobra: a base da forma-chave `fala`."""
    import bmesh
    inv = M.inverted()
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    falta, ilhas = set(bm.verts), []
    while falta:
        pilha, il = [falta.pop()], []
        while pilha:
            v = pilha.pop()
            il.append(v)
            for e in v.link_edges:
                w = e.other_vert(v)
                if w in falta:
                    falta.discard(w)
                    pilha.append(w)
        ilhas.append(il)
    s = CJ.CRANIO["escala"]
    dobra = Vector((0, 0.004, -0.040)) * s
    R = Matrix.Translation(dobra) @ Matrix.Rotation(math.radians(graus), 4, "X") @ Matrix.Translation(-dobra)
    n = 0
    for il in ilhas:
        z = [(inv @ v.co).z / s for v in il]
        if min(z) < -0.088 and max(z) < 0.0:
            n += len(il)
            for v in il:
                v.co = M @ (R @ (inv @ v.co))
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()
    return n


def arma_6(m):
    PR = _pr()
    osso = m["osso_negro"]
    haste = []
    # medula: enche o vão entre as vértebras e segue lisa e torcida até a virola
    alturas = [148 + 107 * i for i in range(9)] + [1364, 1512]              # 9 embaixo, 2 maiores em cima
    comp = [84] * 9 + [112, 128]
    juntas = [(z + h / 2, z2 - h2 / 2) for z, h, z2, h2 in zip(alturas, comp, alturas[1:], comp[1:]) if z2 - z < 200] + [(98, 106), (1576, 1592)]
    zs = sorted(set([60, 100] + [round(q, 1) for j in juntas for q in (j[0] - 6, j[1] + 6)] + [1050, 1058, 1066, 1246, 1254, 1272, 1300] + list(np.linspace(1594, 1800, 9))))
    tr = CJ.Tronco()
    lados, vs = 16, []
    for z in zs:
        r = np.interp(z, [60, 100, 1030, 1050, 1066, 1246, 1280, 1310, 1570, 1600, 1800], [17, 12, 12, 19, 17, 17, 19, 13, 14, 20, 20])
        q = float(V.liso(1590, 1620, z)) * 1.5 + 0.6 * float(1066 < z < 1300)
        for k in range(lados):
            a = 2 * math.pi * k / lados
            vs.append(_m(tr.ponto(z, a, r + q * (math.cos(4 * (a - z / 90)) - 0.3))))
    fs = [(i * lados + k, i * lados + (k + 1) % lados, (i + 1) * lados + (k + 1) % lados, (i + 1) * lados + k)
          for i in range(len(zs) - 1) if not 1066 <= zs[i] < 1246 for k in range(lados)]
    ob = PR.malha("medula", vs, fs, osso)
    PR.uv_smart(ob, 70)
    haste.append(PR.acabar(ob, 40, wn=False))
    # vértebras: eixo para cima, espinho para trás, uma um pouco girada da outra
    giros = np.random.default_rng(6).uniform(-9, 9, len(alturas))
    base = {}
    for i, z in enumerate(alturas):
        cima = i >= 9
        q = i if cima else i % 3
        if q not in base:
            W = {9: 52, 10: 56}.get(i, 48 + (i % 3))
            base[q] = CJ.vertebra(m, comp[i], W, 44 if cima else 40, 24 if cima else 19, 92 if cima else 80, semente=q % 5, quebra={1: ("t", 1), 9: "e"}.get(q), tris=400 if cima else 320,
                                  osso="osso", ordem=8)
        o = base[q]
        o2 = o.copy()
        o2.data = o.data.copy()
        bpy.context.scene.collection.objects.link(o2)
        # local: Y = eixo, Z = espinho -> mundo: Z = eixo, +y = costas
        rot = Matrix(((-1, 0, 0), (0, 0, 1), (0, 1, 0))).to_4x4()
        PR.transformar(o2, Matrix.Translation(Vector(_m((float(tr.cx(z)), float(tr.cy(z)), z)))) @ Matrix.Rotation(math.radians(float(giros[i])), 4, "Z") @ rot)
        haste.append(o2)
    for b in base.values():
        bpy.data.objects.remove(b)
    # garra
    pares = [_costela(m, g, z, g == 55) for g, z in COSTELAS]
    # crânio de boca aberta sobre 2 vértebras pequenas
    cr, arv, M = _cranio(m, 6, atado=False)
    _boca_aberta(cr[0], M)
    for k, z in enumerate((1850, 1884, 1917)):
        v = CJ.vertebra(m, 32, 34 - 2 * k, 28, 10, 48 - 4 * k, semente=8 + k, tris=170, osso="osso", ordem=8)
        PR.transformar(v, Matrix.Translation(Vector(_m((0, 2 + 3 * k, z)))) @ Matrix(((-1, 0, 0), (0, 0, 1), (0, 1, 0))).to_4x4())
        cr.append(v)
    cr.append(_tubo("medula", [(0, 0, 1830), (0, 4, 1880), (0, 10, 1925), (0, 14, 1955)], 11, osso, 8))
    s = CJ.CRANIO["escala"]
    boca = PR.esfera("fundo_da_boca", (0, 0.010 * s, -0.078 * s), (0.013 * s, 0.007 * s, 0.034 * s), m["luz"], 10, 6)
    PR.transformar(boca, M)
    orb = [o for o in cr if o.name.startswith("orb")] + [PR.acabar(boca, 80, wn=False)]
    # tira arrebentada: passa pelo alto da cabeça e as 2 pontas pendem
    pp, nn = [], []
    for x, y, z in ((-0.076, -0.004, 0.018), (-0.066, 0.004, 0.062), (-0.036, 0.010, 0.098), (0, 0.012, 0.108), (0.036, 0.010, 0.098), (0.066, 0.004, 0.062), (0.076, -0.004, 0.018)):
        q = M @ (Vector((x, y, z)) * s)
        fora = (M.to_3x3() @ Vector((x, 0, z + 0.01))).normalized()
        h = arv.ray_cast(q + fora * 0.05, -fora, 0.1)
        pp.append((h[0] if h[0] is not None else q) + fora * 0.0008)
        nn.append(fora)
    ini = [pp[0] + Vector((-0.004, -0.001, -0.030)), pp[0] + Vector((-0.006, -0.004, -0.060))][::-1]
    fim = [pp[-1] + Vector((0.004, -0.001, -0.022)), pp[-1] + Vector((0.009, 0.002, -0.040))]
    tira = CJ._fita(PR, "tira", PR.suavizar_caminho(ini + pp + fim, 2),
                    [Vector(v) for v in np.repeat(np.array([[-1, 0, 0]] * 2 + [list(v) for v in nn] + [[1, 0, 0]] * 2, float), 2, axis=0)[:-1]], 0.021, 0.0032, m["metal_preto"])
    # luz: um anel aceso em cada vão, com línguas que racham a beira das vértebras; na madeira lisa, um raio que sobe
    arvs = [CJ._arvore(o) for o in haste]
    rg = np.random.default_rng(66)
    fitas, vao = [], []
    for z0, z1 in juntas:
        zm = (z0 + z1) / 2
        vao.append(_torno("vao", [(9, z0 - 7), (15.5, z0 - 1), (17, zm), (15.5, z1 + 1), (9, z1 + 7)], m["luz"], 8, (float(tr.cx(zm)), float(tr.cy(zm)), 0), vivo=70))
    linhas = [(1600, 1794, 0.0, 3.2)]
    for z0, z1 in juntas:
        for z, sobe in ((z1, 1), (z0, -1)):
            linhas += [(z, z + sobe * rg.uniform(20, 42), float(x), 2.7) for x in rg.permutation([-12, 0, 11])[:2]]
    for z0, z1, x, larga in linhas:
        lin, zz = [], np.linspace(z0, z1, max(4, int(abs(z1 - z0) / 10) + 1))
        for i, z in enumerate(zz):
            t = i / (len(zz) - 1)
            x = float(np.clip(x + rg.uniform(-5, 5), -13, 13))
            meia = larga * (1 - 0.85 * t if larga < 3 else 0.55 + 0.45 * abs(math.sin(i * 0.9))) + 0.2
            linha = []
            for u in (-meia, meia):
                o = Vector(_m((float(tr.cx(z)) + x + u, -80, z)))
                h = min((a.ray_cast(o, Vector((0, 1, 0)), 0.12)[0] or Vector((0, 9, 0)) for a in arvs), key=lambda q: q.y)
                linha.append(h + Vector((0, -0.0007, 0)) if h.y < 1 else None)
            lin.append(linha if z1 > z0 else linha[::-1])
        for a, b in zip(lin, lin[1:]):
            if None not in a + b and max(abs(p.y - q.y) for p, q in zip(a, b)) < 0.014:
                fitas.append((a[0], a[1], b[1], b[0]))
    racha = PR.malha("rachadura", [p for f in fitas for p in f], [tuple(range(4 * i, 4 * i + 4)) for i in range(len(fitas))], m["luz"])
    PR.uv_smart(racha, 66)
    # ponteira em espinho
    C = V.Caixa((-30, -28, -1), (30, 28, 130), 1.1)
    X, Y, Z = C.X - tr.cx(np.clip(C.Z, 66, 130)) * V.liso(40, 100, C.Z), C.Y - tr.cy(np.clip(C.Z, 66, 130)) * V.liso(40, 100, C.Z), C.Z
    an = np.arctan2(Y, X)
    r = np.interp(Z, [0, 20, 60, 88, 96, 130], [2.2, 8, 16, 25, 22.5, 23.5])
    f = (np.hypot(X, Y) - r * (1 - 0.13 * np.abs(np.cos(2 * (an + Z / 120))) ** 0.6)) * 0.85
    f = np.maximum(f, np.maximum(0.5 - Z, Z - 112 - 14 * np.abs(np.sin(2 * an))))
    esp = _campo("ponteira", f, C, 420, m["metal_preto"], 34)
    # sino: o badalo é a ponta da costela partida, numa corrente curta
    sino = _sino(m, "metal_preto")
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(sino[0].data)
    zi = min(v.co.z for v in bm.verts)
    x0, y0, _ = _m(CJ.SINO)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if math.hypot(v.co.x - x0, v.co.y - y0) < 0.012 and v.co.z < zi + 0.027], context="VERTS")
    bm.to_mesh(sino[0].data)
    bm.free()
    zb = zi * 1000 + CJ.PEGA_Z
    for k in range(4):                                               # corrente de 4 elos, um virado do outro
        rot = Matrix.Rotation(math.pi / 2, 4, "Y") @ (Matrix.Rotation(math.pi / 2, 4, "X") if k % 2 else Matrix())
        sino.append(PR.acabar(PR.toro("elo_do_badalo", 0.0068, 0.0020, m["metal_preto"], seg=8, lados=4, alongar=1.5,
                                      mt=Matrix.Translation(Vector(_m((0, -72, zb + 76 - 15.8 * k)))) @ rot), 80, wn=False))
    sino.append(_tubo("badalo", [(0, -72, zb + 21), (1, -72, zb + 13), (0, -73, zb + 1), (-3, -75, zb - 16), (-9, -78, zb - 37)], [2.4, 6.5, 7.0, 5.0, 1.4], osso, 6, 40))
    ferragem = CJ.pega(m) + [esp] + CJ.virola(m) + CJ.gancho(m)
    return {"haste_de_vertebras": haste, "rachaduras": [racha] + vao, "ferragem": ferragem + [tira], "garra": [p[0] for p in pares], "luz": [p[1] for p in pares],
            "cranio": [o for o in cr if not o.name.startswith("orb")], "orbitas_e_boca": orb, "sino": sino}


# ==========================================================================

def _marcar(ob):
    """Grava caj_p, caj_c, caj_l e caj_v (os mesmos do cajado.py): o que veio de lá já tem código; o resto sai de
    SUPERFICIE. caj_p é refeito em todos, porque a peça pode ter sido copiada ou girada depois."""
    P = CJ._coords(ob)
    if ob.data.attributes.get("caj_v") is None:
        cod = SUPERFICIE.get(ob.name.split(".")[0], ("", 0))[1]
        c = P - P.mean(0)
        e = np.array([0, 0, 1.0]) if ob.name.startswith(("lamina", "ponta", "pescoco", "medula")) else np.linalg.svd(c, full_matrices=False)[2][0]
        s = c @ e
        # x, y = afastamento do eixo da peça; z fica no caj_l (m ao longo, 0 a 1), como na raiz
        a = np.cross(e, [0, 1.0, 0] if abs(e[1]) < 0.9 else [1.0, 0, 0])
        a /= np.linalg.norm(a)
        q = np.stack([c @ a, c @ np.cross(e, a), 0 * s if cod == CJ.CODIGO["raiz"] else s], 1)
        _marca(ob, cod, c=q, l=np.stack([s - s.min(), (s - s.min()) / max(np.ptp(s), 1e-6)], 1), p=P)
    else:
        ob.data.attributes["caj_p"].data.foreach_set("vector", (P + np.array([0, 0, CJ.PEGA_Z / 1000], np.float32)).astype(np.float32).ravel())


def modelar(nivel, contexto=None):
    """{parte do kits.json: [objetos]} da arma do nível, no referencial do prop."""
    partes = globals()["arma_%d" % nivel](materiais(nivel, contexto))
    for obs in partes.values():
        for ob in obs:
            _marcar(ob)
    return partes
