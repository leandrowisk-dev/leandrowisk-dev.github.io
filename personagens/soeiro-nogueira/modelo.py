"""Soeiro Nogueira, mestre da obra da ponte e chefe da Leva do Rio. Peças em pecas.py e capa.py, módulos em ../camponeses/comum.

    python3 personagens/soeiro-nogueira/modelo.py                  cheia, leve, imagens e medidas
    ... modelo.py cheia|leve                                       só uma versão
    ... modelo.py imagens [cheia|leve]                             refaz as imagens sem exportar
    ... modelo.py trabalho SAIDA.blend                             peças inteiras, corpo todo e malhas altas
"""
import pathlib
import sys

AQUI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI), str(AQUI.parents[1] / "estudio"), str(AQUI.parent / "camponeses")]
import numpy as np  # noqa: E402

import blender_lib as bl  # noqa: E402
import capa as CA  # noqa: E402
import pecas as PE  # noqa: E402
import pose as PZ  # noqa: E402
import props as PR  # noqa: E402
from comum import avental as AE, avesso as AV, corpo as C, malha as M, montar as MO, superficies as S  # noqa: E402

SLUG = "soeiro-nogueira"
QUADRO = ((-.10, .0, 1.31), 2.35)
CLOSES = [("rosto", 12, -4, (0, -.24, 1.70), .34), ("ombro, almofada e corda", -28, 16, (-.13, -.12, 1.42), .62), ("costas da capa", 205, 14, (-.08, 0, 1.34), .74), ("mão na vara", -20, 6, (-.13, -.28, 1.24), .40), ("polegar na corda e nó", 24, 10, (.10, -.22, 1.14), .46),
          ("gola do lado esquerdo", 70, 14, (.05, -.05, 1.60), .44), ("lado direito e corte", -80, 8, (-.22, -.05, 1.34), .66), ("cintura", 14, 4, (0, -.10, 1.02), .60), ("barra e abertura do lado", 78, 2, (.1, -.02, .70), .60), ("botas e cal", 24, 8, (0, -.08, .22), .62)]
PARES = {"perna_x_tunica": (["calca_E", "calca_D"], ["tunica_barra_F", "tunica_barra_T"], None), "corpo_x_tunica": (["_tronco"], ["tunica_corpo", "tunica_cintura"], None), "tunica_x_capa": (["tunica_corpo", "tunica_cintura"], ["capa"], None),
         "manga_x_capa": (["manga_D"], ["capa"], None), "cabeca_x_chapeu": (["cabelo"], ["chapeu"], None)}
PROVA = ("parada", "passo", "golpe", "ajoelhado", "agachado")
CAMADAS = [("tunica_barra_F", "tunica_avesso_F", PE.CY, .030), ("tunica_barra_T", "tunica_avesso_T", PE.CY, .030)]
LIMITE = {"cheia": 18000, "leve": 5000}
PX = {"cheia": 2048, "leve": 512}
DENS = {"forro": .35, "cabeca": 1.8, "olho_E": 2.2, "olho_D": 2.2, "mao_E": 1.35, "mao_D": 1.35, "cabelo": .8, "cabelo_mechas": .7, "barba": 1.4, "sobrancelha": 1.3, "tunica_corpo": .92, "tunica_cintura": .95, "tunica_barra_F": .95, "tunica_barra_T": .95,
        "tunica_avesso_F": .35, "tunica_avesso_T": .35, "manga_E": .85, "manga_D": .80, "manga_boca_E": .4, "manga_boca_D": .4, "calca_E": .60, "calca_D": .60, "bota_E": .85, "bota_D": .85, "capa": 1.15, "capa_avesso": .40, "capa_beira": 1.0, "almofada": 1.35,
        "corda": .95, "vara": 1.05, "pano_de_sinal": .85, "chapeu": .95, "gola": 1.2, "cinto": 1.2}


def tabela(paleta):
    """Superfícies provisórias dele por cima das comuns."""
    f = S.tabela(paleta)
    couro = f("couro")
    t = {"pedra": lambda x, y, c: S.sarja(x, y, c, .0026), "pedra__gola": lambda x, y, c: S.trama(x, y, c, .0014, .05, .6), "feltro__calca": lambda x, y, c: S.trama(x, y, c, .0032, .16, .95),
         "tijolo": lambda x, y, c: S.trama(x, y, c, .0014, .05, .55), "couro_cru": couro, "feltro": lambda x, y, c: S.fosco(x, y, c, .97)}
    return lambda n: t.get(n) or t.get(n.split("__")[0]) or f(n)


def cena():
    d = bl.carregar_design(AQUI)
    d["humano"] = {**d["humano"], **PE.MACROS, "alvos": {**d["humano"]["alvos"], **PE.ALVOS}}
    bl.preparar_cena()
    m = bl.materiais_da_paleta(d["paleta"], d["materiais"])
    c = C.Corpo(d, m, PE.NOMES)
    C.ossos_extras(c, PE.ossos(c))
    c.ob.hide_render = True
    c.design = d
    return c


def engrossar(m, e):
    """As duas faces das tiras do pano estão a 2 mm e na torção uma furava a outra: cada uma sai `e` para o seu lado. A barra vai junto."""
    from scipy.spatial import cKDTree
    n = np.bincount(m.ilha)
    tira = np.isin(n[m.ilha], (45, 12))                      # quatro folhas: 45 faces cada na cheia, 12 na leve
    t = M.Malha(m.V, m.F[tira], sup="?")
    v = np.unique(t.F[t.F >= 0])
    d, k = cKDTree(m.V[v]).query(m.V)
    m.V = m.V + t.normais()[v][k] * e * (d < 1e-5)[:, None]


def construir(c, versao):
    leve = versao == "leve"
    gola = PE.gola_de(c, leve)
    p = {**PE.pele(c, leve, gola), **PE.pelos(c, leve)}
    ro, altas = PE.roupa(c, leve, gola)
    p.update(ro)
    p.update(PE.chapeu(c, leve))
    c.pecas = p
    p["_pernas"], p["_tronco"] = prova(c)
    ps, _ = PZ.parada(c)
    p.update(CA.ombro(c, p, ps, gola, versao, ps.M["sec_arma"]))
    # ---- vara e pano ----
    A = c.arm.data.bones["sec_arma"].matrix_local
    p["vara"] = MO.de_prop(PR.vara(versao), c, "sec_arma", A, PR.pintor_vara)
    p["pano_de_sinal"] = MO.de_prop(PR.pano_de_sinal(versao), c, None, A, PR.pintor_pano_de_sinal)
    engrossar(p["pano_de_sinal"], .0045)
    print("vara na almofada (mm, s):", c.ombro["vara_almofada_mm"], flush=True)
    inteiras = {**{k: m for k, m in p.items() if k[0] != "_"}, "tunica_alta": altas["tunica"]}
    ps_ = [None] + [PZ.POSES[k](c)[0] for k in PROVA]
    print("camadas (mm que sobram):", AE.recuar_camadas(c, p, ps_, CAMADAS), flush=True)
    esconder(c, p)
    del p["_pernas"], p["_tronco"]
    return p, inteiras


def esconder(c, p):
    """Tira o pano que nenhuma pose de prova mostra: a túnica debaixo da capa, a calça debaixo da túnica, os avessos fundos."""
    nomes = ("tunica_corpo", "tunica_cintura", "manga_D", "calca_E", "calca_D", "tunica_avesso_F", "tunica_avesso_T", "capa_avesso", "bota_boca_E", "bota_boca_D")
    poses = [None] + [f(c)[0] for f in PZ.POSES.values()]
    antes = {k: p[k].n_tris() for k in nomes}
    for k in nomes:
        p[k] = p[k].filtra(a_vista(p, k, poses))
    print("escondido:", {k: v - p[k].n_tris() for k, v in antes.items()}, flush=True)


def a_vista(p, nome, poses):
    """Faces de `nome` de onde se vê a rua em alguma pose (com uma volta de tolerância)."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    vc = p[nome]
    outros = [m for k, m in p.items() if k[0] != "_" and k != nome]
    T, n = [], 0
    for m in outros:
        T.append(m.tris()[0] + n)
        n += len(m.V)
    T = [tuple(int(i) for i in t) for t in np.vstack(T)]
    g = np.arange(24) * np.pi * (3 - 5 ** .5)
    h = np.linspace(-.35, .85, 24)
    D = np.c_[np.cos(g) * np.sqrt(1 - h * h), np.sin(g) * np.sqrt(1 - h * h), h]
    ve = np.zeros(len(vc.F), int)
    for ps in poses:
        pos = (lambda m: m.V) if ps is None else ps.malha
        b = BVHTree.FromPolygons([tuple(v) for v in np.vstack([pos(m) for m in outros])], T)
        q = M.Malha(pos(vc), vc.F, sup="?")
        A = q.V[np.maximum(q.F, 0)]
        N = M.unit(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]))
        C_ = q.centros()
        for i in range(len(C_)):
            if ve[i] < 1:
                o = Vector(C_[i] + N[i] * .0008)
                ve[i] += sum(b.ray_cast(o, Vector(d), 3.)[0] is None for d in D if d @ N[i] > .15)
    v = np.zeros(len(vc.V) + 1, bool)
    v[vc.F[ve > 0]] = True
    v[-1] = False
    return (ve > 0) | v[vc.F].any(1)


def prova(c):
    """Pernas e tronco do corpo inteiro, só para medir folga."""
    a = c.alta
    pe = a.W[:, [c.i(s + x) for s in ("Left", "Right") for x in ("UpLeg", "Leg")]].sum(1)
    tr = a.W[:, [c.i(x) for x in ("Spine", "Spine1", "Spine2")]].sum(1)
    f = np.maximum(a.F, 0)
    return a.filtra((pe[f] > .5).all(1)), a.filtra((tr[f] > .8).all(1))


def gerar(versao, exporta=True, c=None):
    c = c or cena()
    p, inteiras = construir(c, versao)
    p["_pernas"], p["_tronco"] = prova(c)
    AV.fechar(c, p, PZ.POSES, versao, LIMITE[versao])
    if "forro" in p:                                         # o verso do pano é o mesmo tijolo, à sombra
        f = p["forro"]
        ti = np.array([M.SUPS[s] == "tijolo" for s in f.sup])
        f.cor[np.unique(f.F[ti][f.F[ti] >= 0])] = M.lin(c.design["paleta"]["tijolo"]) * .72
    medida = {k: p.pop(k) for k in ("_pernas", "_tronco")}
    ob, J, inf = MO.montar(c, p, SLUG, versao, PX[versao], DENS, tabela(c.paleta))
    p.update(medida)
    c.pecas = p
    if exporta:
        MO.exportar(ob, c, AQUI, SLUG, versao, PE.VOLTA)
    print(f"[{SLUG}] {versao}:", {k: v for k, v in inf.items() if k != "sup"}, flush=True)
    return c, ob, J, p, inteiras, inf


def medir(c, ps, p, pose):
    """Folgas do design, em mm: vara à aba 60, pano à aba 260, corda ao pano 0 a 4, dedos à túnica, pé da vara até 600 à frente."""
    from comum import gerar as G
    so_mao = lambda m: m.filtra(abs(m.centros()[:, 0]) > c.junta["LeftHand"][0])  # noqa: E731
    pano = [p[k] for k in ("tunica_corpo", "tunica_cintura", "tunica_barra_F", "tunica_barra_T", "capa")]
    b = G.posta(ps, p["tunica_corpo"], p["tunica_cintura"], p["capa"], p["almofada"]).bvh()
    D = ps.deltas()
    v = c.ombro["voltas"]
    base = M.juntar([M.Malha(p[k].V, p[k].F, sup="?", W=p[k].W) for k in ("tunica_corpo", "tunica_cintura", "capa", "almofada")])
    # fundo da corda ao pano: eixo de cada volta em T-pose, posto, menos o raio
    X = np.vstack(v)
    if not hasattr(c, "corda_eixo"):
        p0 = PZ.parada(c)[0]
        W = AE.pesos_de(M.Malha(p0.malha(base), base.F, sup="?", W=base.W), X, 24)
        c.corda_eixo = (CA.despor(c, p0, X, W), W)
    E = C.deformar(*c.corda_eixo, D)
    f = np.array([M.perto(b, q)[2] for q in E]) * 1000 - 17
    V = ps.malha(p["vara"])
    return dict(vara_aba=G.distancia(ps, [p["vara"]], [p["chapeu"]]), pano_aba=G.distancia(ps, [p["pano_de_sinal"]], [p["chapeu"]]), vara_almofada=G.distancia(ps, [p["almofada"]], [p["vara"]]), vara_frente=round(float(-V[:, 1].min()) * 1000),
                mao_direita_pano=G.distancia(ps, [so_mao(p["mao_D"])], pano), mao_esquerda_corda=G.distancia(ps, [so_mao(p["mao_E"])], [p["corda"]]), corda_ao_pano=[round(float(x), 1) for x in np.percentile(f, (0, 5, 50, 95, 100))],
                chapeu_ombros=G.distancia(ps, [p["chapeu"]], [p["tunica_corpo"], p["gola"], p["almofada"], p["corda"]]), sola_chao=round(float(min(ps.malha(p["bota_E"])[:, 2].min(), ps.malha(p["bota_D"])[:, 2].min())) * 1000, 1))


def silhueta(ob, caminho, larg=2.35, alvo=(0, 0, 1.31), **_):
    """As quatro vistas da pose parada em sombra: frente, lado direito, costas, lado esquerdo."""
    import bpy
    import tempfile
    from PIL import Image
    s = bpy.context.scene
    s.render.film_transparent = True
    ims = []
    with tempfile.TemporaryDirectory() as t:
        for az in (0, -90, 180, 90):
            f = pathlib.Path(t) / f"{az % 360}.png"
            VI.foto(f, az, 5, (alvo[0] if az in (0, 180) else 0, 0, alvo[2]), larg, (600, 860), 10)
            a = np.array(Image.open(f).convert("RGBA"))[..., 3] / 255.
            ims.append(Image.fromarray((235 - 217 * a).astype(np.uint8)))
    s.render.film_transparent = False
    T = Image.new("L", (sum(i.width for i in ims), ims[0].height), 235)
    for k, i in enumerate(ims):
        T.paste(i, (k * i.width, 0))
    T.convert("RGB").save(caminho)


def jogo(slug="martim-peres"):
    """tamanho_jogo.png: ele (cheia e leve) e um camponês pronto, a 52 graus, na mesma escala; embaixo, com 64 px de altura, em cor e em cinza."""
    from comum import gerar as G, grupo as GR
    from PIL import Image
    t = G.pasta_tmp(SLUG)
    fs = [(t / f"dupla_cima_{v}.png", QUADRO[1]) for v in ("cheia", "leve")] + [GR._do_glb(slug, G.pasta_tmp(slug))[1]]
    ims = []
    for f, larg in fs:
        im = Image.open(f).convert("RGB")
        k = 400 / (im.width / larg if im.height <= im.width else im.height / (larg * im.height / im.width))         # 400 px por metro
        ims.append(im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS))
    fundo = ims[0].getpixel((3, 3))
    ims = [GR._apara(i, fundo, 60) for i in ims]
    for n, i in enumerate(ims):                              # alinha pelo ponto mais baixo de cada um
        y = np.where((np.abs(np.asarray(i, int) - fundo).max(2)[8:-8] > 24).sum(1) > 1)[0] + 8
        ims[n] = i.crop((0, max(0, y[0] - 30), i.width, min(i.height, y[-1] + 30)))
    alto = max(i.height for i in ims)
    T = Image.new("RGB", (sum(i.width for i in ims), alto), fundo)
    x = 0
    for i in ims:
        T.paste(i, (x, alto - i.height))
        x += i.width
    k = 64 / GR.CIMA / 400                                   # uma pessoa de 1,70 m ocupa 64 px
    p = T.resize((round(T.width * k), round(T.height * k)), Image.LANCZOS)
    tiras = [p, p.convert("L").convert("RGB")]
    g = 3
    S_ = Image.new("RGB", (max(T.width, 2 * p.width * (g + 1) + 60), T.height + p.height * g + 40), fundo)
    S_.paste(T, (0, 0))
    x = 10
    for q in tiras:                                          # ampliado 3 vezes sem alisar e, ao lado, no tamanho real
        S_.paste(q.resize((q.width * g, q.height * g), Image.NEAREST), (x, T.height + 20))
        S_.paste(q, (x + q.width * g + 10, T.height + 20))
        x += q.width * (g + 1) + 30
    S_.save(AQUI / "tamanho_jogo.png")


if __name__ == "__main__":
    from comum import gerar as G, vista as VI
    foto = VI.foto

    def rapida(ca, az, el, alvo, larg, px=(800, 800), am=48, limpo=False):          # um terço das amostras, com limpeza de ruído
        if pathlib.Path(ca).name == "tpose.png":             # o chapéu e as mãos não cabiam no quadro comum
            alvo, larg = (0, -.05, .955), 2.12
        elif larg == QUADRO[1] and alvo[2] < 1:              # a vara passa de 2,6 m: a câmera sobe
            alvo = (alvo[0], alvo[1], 1.31 if el < 30 else 1.26)
        foto(ca, az, el, alvo, larg, px, max(4, am // 3), True)
    VI.foto = rapida
    G.silhueta = silhueta
    if "jogo" not in sys.argv:
        G.rodar(sys.modules[__name__], PZ, sys.argv[1:])
    if "jogo" in sys.argv or not {"cheia", "leve", "trabalho"} & set(sys.argv):
        jogo()
