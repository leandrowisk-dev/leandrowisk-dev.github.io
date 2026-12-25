"""Senhorinha Fagundes, a caseira. Peças em pecas.py, lenço de ombros em lenco.py, módulos em ../camponeses/comum.

    python3 personagens/senhorinha-fagundes/modelo.py         cheia, leve, imagens e medidas
    ... modelo.py cheia|leve                                  só uma versão
    ... modelo.py imagens [cheia|leve]                        refaz as imagens sem exportar
    ... modelo.py jogo                                        só tamanho_jogo.png
    ... modelo.py trabalho SAIDA.blend                        peças inteiras, corpo todo e malhas altas
"""
import pathlib
import sys

AQUI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI), str(AQUI.parents[1] / "estudio"), str(AQUI.parent / "camponeses")]
import numpy as np  # noqa: E402

import blender_lib as bl  # noqa: E402
import lenco as LE  # noqa: E402
import pecas as PE  # noqa: E402
import pose as PZ  # noqa: E402
from mathutils import Vector  # noqa: E402
from comum import avental as AE, avesso as AV, corpo as C, malha as M, montar as MO, superficies as S  # noqa: E402

SLUG = "senhorinha-fagundes"
QUADRO = ((-.05, -.10, .90), 1.72)
CLOSES = [("rosto, touca e gola", 10, 0, (0, -.10, 1.56), .40), ("bolsa, V e mãos na vara", 12, 10, (0, -.24, 1.22), .60), ("costas e ponta do lenço", 190, 14, (0, .05, 1.16), .90), ("ombro, manga e rolo", 60, 12, (.20, -.06, 1.20), .70), ("tamancos e barra", 24, 8, (0, -.24, .14), .62),
          ("lado da cabeça", 80, 8, (0, -.04, 1.57), .42), ("mãos", -24, 14, (-.07, -.32, 1.15), .34), ("cinto e pontas do lenço", 20, 8, (.05, -.16, 1.02), .50), ("pazinha", 20, 14, (.02, -.40, .12), .36), ("de cima", 14, 52, (0, -.10, 1.25), .95)]
PARES = {"perna_x_saia": (["_pernas"], ["vestido_saia"], None), "tronco_x_vestido": (["_tronco"], ["vestido_corpo"], None), "manga_x_lenco": (["manga_E", "manga_D"], ["lenco"], None)}
PROVA = ("parada", "passo", "golpe", "ajoelhado", "corrida")
CAMADAS = [("vestido_saia", "saia_avesso", PE.CY, .030)]
LIMITE = {"cheia": 18000, "leve": 5000}
SOBRA = {"cheia": 60, "leve": 8}                             # triângulos que ficam para o verso
PX = {"cheia": 2048, "leve": 512}
RIG = ("passo", "corrida", "recolhe", "golpe", "encolhe", "alerta", "assobio", "chama", "cabeca", "cabeca_dir", "erguidos", "ajoelhado", "sentado", "deitado")
CHAO = ("ajoelhado", "sentado", "deitado")
DENS = {"forro": .35, "cabeca": 1.8, "olho_E": 2.2, "olho_D": 2.2, "mao_E": 1.2, "mao_D": 1.2, "cabelo": 1.0, "sobrancelha": 1.3, "touca": 1.2, "touca_barra": 1.1, "touca_fita": .9, "gola": 1.0,
        "vestido_corpo": .80, "vestido_cintura": .6, "vestido_saia": .80, "saia_avesso": .25, "manga_E": .75, "manga_D": .75, "rolo_E": .85, "rolo_D": .85, "meia_E": .35, "meia_D": .35, "sapato_E": .8, "sapato_D": .8, "cinto": .8,
        "lenco": 1.0, "lenco_beira": .9, "lenco_avesso": .45, "aguilhada": .80, "bolsa": 1.5}


def tabela(paleta):
    """Superfícies provisórias dela por cima das comuns."""
    f = S.tabela(paleta)
    t = {"palha": lambda x, y, c: S.sarja(x, y, c, .0032, .09, .95), "palha__avesso": lambda x, y, c: S.sarja(x, y, c, .0032, .06, .95), "azul": lambda x, y, c: S.sarja(x, y, c, .0024, .06, .93), "azul__avesso": lambda x, y, c: S.sarja(x, y, c, .0024, .04, .95),
         "branco": lambda x, y, c: S.sarja(x, y, c, .0014, .03, .88), "zambujeiro": lambda x, y, c: S.fosco(x, y, c, .60), "zambujeiro__sola": lambda x, y, c: S.fosco(x, y, c, .78), "encerado": lambda x, y, c: S.fosco(x, y, c, .34), "encerado__pergaminho": lambda x, y, c: S.fosco(x, y, c, .60)}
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


def construir(c, versao):
    leve = versao == "leve"
    gola = PE.gola_de(c, leve)
    p = {**PE.pele(c, leve, gola), **PE.pelos(c, leve)}
    ve, altas = PE.vestido(c, leve, gola)
    p.update(ve)
    p.update(PE.touca(c, leve)[0])
    p.update(PE.tamancos(c, leve))
    vestir_lenco(c, p, leve)
    p["bolsa"], p["aguilhada"] = PE.bolsa(c, versao, p["vestido_corpo"]), PE.vara(c, versao)
    LE.recolher(p["vestido_corpo"], [p["bolsa"]], [PZ.parada(c)[0]])
    p["_pernas"], p["_tronco"] = prova(c)
    c.pecas = p
    inteiras = {**{k: m for k, m in p.items() if k[0] != "_"}, "vestido_alto": altas["vestido"]}
    print("camadas (mm que sobram):", AE.recuar_camadas(c, p, [None] + [PZ.POSES[k](c)[0] for k in PROVA], CAMADAS), flush=True)
    limpar_avesso(c, p)
    esconder(c, p)
    del p["_pernas"], p["_tronco"]
    return p, inteiras


BRACOS = ("passo", "golpe", "recolhe", "alerta", "chama", "assobio", "corrida", "erguidos")      # poses em que a manga pede sobra ao lenço


def vestir_lenco(c, p, leve, poses=BRACOS):
    """O cinto passa por cima das pontas da frente e por baixo da ponta das costas: nasce já com o raio do lenço à frente."""
    fr = lambda a: M.liso(LE.A_CINTO + 7, LE.A_CINTO, np.abs(np.degrees((np.asarray(a) + np.pi) % (2 * np.pi) - np.pi)))  # noqa: E731
    p["cinto"] = p["_cinto"] = PE.cinto(c, leve, lambda a: c.rcin(a) + .0062 * fr(a))
    c.pecas = None
    p.update(LE.vestir(c, p, PZ.parada(c)[0], leve, [PZ.POSES[k](c)[0] for k in poses]))
    del p["_cinto"]


def limpar_avesso(c, p):
    """Na dobra apertada do cotovelo o avesso do lenço passava para o lado de fora: essas faces saem, por baixo fica o verso da folha."""
    a = p["lenco_avesso"]
    p["lenco_avesso"] = _sem_virados(a, c, p, [k for k in PZ.POSES if k != "erguidos"], .007, ("lenco",))
    print("avesso do lenço: saem", a.n_tris() - p["lenco_avesso"].n_tris(), "de", a.n_tris(), flush=True)


def esconder(c, p):
    """Tira o que nenhuma pose mostra: pele e vestido por baixo do lenço, avessos fundos."""
    nomes = ("vestido_corpo", "vestido_cintura", "manga_E", "manga_D", "meia_E", "meia_D", "saia_avesso", "lenco_avesso", "cabeca", "cabelo", "sapato_E", "sapato_D")
    poses = []
    for k, f in PZ.POSES.items():
        poses.append(f(c)[0])
        poses[-1].no_chao = k in ("deitado", "sentado")      # aí o que está virado para baixo encosta no chão
    antes = {k: p[k].n_tris() for k in nomes if k in p}
    for k in antes:
        inteira = p[k]
        p[k] = inteira.filtra(a_vista(p, k, poses))
        p[k].vistas = inteira.vistas
    print("escondido:", {k: v - p[k].n_tris() for k, v in antes.items()}, flush=True)


def a_vista(p, nome, poses):
    """Faces de `nome` de onde se vê a rua em alguma pose, com uma volta de tolerância."""
    from mathutils.bvhtree import BVHTree
    vc = p[nome]
    outros = [m for k, m in p.items() if k[0] != "_" and k != nome]
    T, n = [], 0
    for m in outros:
        T.append(m.tris()[0] + n)
        n += len(m.V)
    T = [tuple(int(i) for i in t) for t in np.vstack(T)]
    g = np.arange(24) * np.pi * (3 - 5 ** .5)
    h = np.linspace(-.12, .92, 24)
    D = np.c_[np.cos(g) * np.sqrt(1 - h * h), np.sin(g) * np.sqrt(1 - h * h), h]
    ve = np.zeros(len(vc.F), int)
    for ps in poses:
        b = BVHTree.FromPolygons([tuple(v) for v in np.vstack([ps.malha(m) for m in outros])], T)
        q = M.Malha(ps.malha(vc), vc.F, sup="?")
        A = q.V[np.maximum(q.F, 0)]
        N = M.unit(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]))
        C_ = q.centros()
        for i in range(len(C_)):
            if ve[i] < 1 and (N[i, 2] > -.25 or not ps.no_chao):
                o = Vector(C_[i] + N[i] * .0008)
                ve[i] += sum(b.ray_cast(o, Vector(d), 3.)[0] is None for d in D if d @ N[i] > .15)
    v = np.zeros(len(vc.V) + 1, bool)
    v[vc.F[ve > 0]] = True
    v[-1] = False
    vc.vistas = ve
    return (ve > 0) | v[vc.F].any(1)


def prova(c):
    """Pernas e tronco do corpo inteiro, só para medir folga."""
    a = c.alta
    pe = a.W[:, [c.i(s + x) for s in ("Left", "Right") for x in ("UpLeg", "Leg")]].sum(1)
    tr = a.W[:, [c.i(x) for x in ("Spine", "Spine1", "Spine2")]].sum(1)
    f = np.maximum(a.F, 0)
    return a.filtra((pe[f] > .5).all(1)), a.filtra((tr[f] > .8).all(1))


def _sem_virados(f, c, p, poses, perto=.004, pecas=("manga_E", "manga_D", "rolo_E", "rolo_D", "lenco", "vestido_corpo")):
    """Numa dobra apertada o verso pode passar para o lado de fora da manga: a face que o faz em alguma das poses sai."""
    from mathutils import Vector
    from comum.malha import Malha, juntar
    mau = np.zeros(len(f.F), bool)
    F = np.where(f.F >= 0, f.F, f.F[:, 2:3])
    for k in poses:
        ps, _ = PZ.POSES[k](c)
        b = juntar([Malha(ps.malha(p[n]), p[n].F, sup="?") for n in pecas if n in p]).bvh()
        V = ps.malha(f)[F]
        N = np.cross(V[:, 2] - V[:, 0], V[:, 3] - V[:, 1])
        N /= np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]
        for W in ((.25, .25, .25, .25), (.7, .1, .1, .1), (.1, .7, .1, .1), (.1, .1, .7, .1), (.1, .1, .1, .7)):
            for i, (q, n) in enumerate(zip(np.einsum("k,nkj->nj", W, V), N)):
                if not mau[i]:                               # a face de fora tem de estar atrás do verso, nunca à frente
                    h = b.ray_cast(Vector(q - n * perto), Vector(n), 2 * perto)
                    mau[i] = h[0] is not None and h[3] > perto + 1e-5 and h[1].dot(n) < 0
    return f.filtra(~mau)


def forrar(c, p, versao):
    """Verso das faces que alguém vê pelas costas (comum/avesso.py), com o que ainda cabe no limite."""
    c.pecas = p
    ps = [(PZ.POSES[k](c)[0], w) for k, w in (("parada", 3.), ("passo", 1.5), ("corrida", 1.), ("golpe", 1.), ("chama", 1.), ("alerta", 1.), ("recolhe", 1.), ("assobio", 1.), ("sentado", .7), ("deitado", .7))]
    livre = LIMITE[versao] - sum(m.n_tris() for k, m in p.items() if k[0] != "_") - 4
    p["forro"], rel = AV.forro(p, ps, max(livre, 0), fora=("vestido_saia", "saia_avesso", "lenco", "lenco_beira", "lenco_avesso", "aguilhada", "bolsa"))
    if p["forro"] is None:
        del p["forro"]
    else:
        n0 = p["forro"].n_tris()
        p["forro"] = _sem_virados(p["forro"], c, p, [k for k in PZ.POSES if k not in ("parada", "cabeca", "cabeca_dir", "erguidos")])
        rel["virados"] = n0 - p["forro"].n_tris()
    print(f"forro {versao}: cabiam {livre}", {k: round(v) if not isinstance(v, dict) else v for k, v in rel.items()}, flush=True)


def gerar(versao, exporta=True, c=None):
    c = c or cena()
    p, inteiras = construir(c, versao)
    p["_pernas"], p["_tronco"] = prova(c)
    antes = sum(m.n_tris() for k, m in p.items() if k[0] != "_")
    print("triângulos antes do forro:", antes, {k: m.n_tris() for k, m in p.items() if k[0] != "_"}, flush=True)
    forrar(c, p, versao)
    medida = {k: p.pop(k) for k in ("_pernas", "_tronco")}
    ob, J, inf = MO.montar(c, p, SLUG, versao, PX[versao], DENS, tabela(c.paleta))
    p.update(medida)
    c.pecas = p
    if exporta:
        MO.exportar(ob, c, AQUI, SLUG, versao, PE.VOLTA)
    print(f"[{SLUG}] {versao}:", {k: v for k, v in inf.items() if k != "sup"}, flush=True)
    return c, ob, J, p, inteiras, inf


def medir(c, ps, p, pose):
    """Folgas do design, em mm: vara ao pano e à cara, mãos à haste, barra e chão."""
    from comum import gerar as G
    pano = [p[k] for k in ("vestido_saia", "lenco", "lenco_beira", "vestido_corpo") if k in p]
    V = ps.malha(p["vestido_saia"])
    r = dict(vara_pano=G.distancia(ps, [p["aguilhada"]], pano), vara_cabeca=G.distancia(ps, [p["aguilhada"]], [p["cabeca"]]), barra_mm=round(float(V[:, 2].min()) * 1000), lenco_barra_mm=round(float(ps.malha(p["lenco_beira"])[:, 2].min()) * 1000),
             sola_chao=round(float(min(ps.malha(p["sapato_E"])[:, 2].min(), ps.malha(p["sapato_D"])[:, 2].min())) * 1000, 1))
    T = np.vstack([ps.malha(m) for k, m in p.items() if k[0] != "_"])
    r["frente_mm"] = round(float(-T[:, 1].min()) * 1000)
    if pose == "parada":
        O = ps.malha(p["lenco"])
        r["ombros_mm"] = round(float(np.ptp(O[:, 0])) * 1000)
        r["ponta_mm"] = round(float(O[:, 2].min()) * 1000)
        r["barra_larg_fundo_mm"] = [round(float(x) * 1000) for x in np.ptp(V, axis=0)[:2]]
    if pose == "deitado":
        r["alto_mm"] = round(float(T[:, 2].max()) * 1000)
    return r


def silhueta(ob, caminho, larg=QUADRO[1], alvo=QUADRO[0], **_):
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


def _vizinho(slug, GR, G):
    """Foto de cima de quem já está pronto: do .glb, se já tem `idle-loop`; senão, a que a ferramenta dele deixou na pose parada."""
    if b"idle-loop" in (AQUI.parent / slug / f"{slug}.glb").read_bytes()[:4000000]:
        return GR._do_glb(slug, G.pasta_tmp(slug))[1]
    return GR._da_pasta(slug, G.pasta_tmp(slug))[1]


def jogo(slugs=("guiomar-nunes", "maria-afonso", "egas-lamoso")):
    """tamanho_jogo.png: ela (cheia e leve), a Guiomar, a Maria e o Egas, a 52 graus, na mesma escala; embaixo, com 64 px de altura, em cor e em cinza."""
    from comum import gerar as G, grupo as GR
    from PIL import Image
    t = G.pasta_tmp(SLUG)
    fs = [(t / f"dupla_cima_{v}.png", QUADRO[1]) for v in ("cheia", "leve")] + [_vizinho(s, GR, G) for s in slugs]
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


def compor(X):
    """vistas.png e rig_teste.png com as poses das ações dela."""
    from comum import gerar as G
    from PIL import Image
    t = G.pasta_tmp(SLUG)
    ab = lambda n: Image.open(t / n).convert("RGB")  # noqa: E731
    fs = [f"{k}_{v}.png" for v in ("cheia", "leve") for k in ("vistas", "closes") if (t / f"{k}_{v}.png").exists()]
    if fs:
        G._pilha([ab(f) for f in fs]).save(AQUI / "vistas.png")
    rg = [f"rig_{k}.png" for k in RIG if (t / f"rig_{k}.png").exists()]
    if rg:
        T = G._pilha([ab(f) for f in rg], 2)
        if T.width > 1920:
            T = T.resize((1920, round(T.height * 1920 / T.width)), Image.LANCZOS)
        T.save(AQUI / "rig_teste.png")


if __name__ == "__main__":
    from comum import gerar as G, vista as VI
    foto = VI.foto

    def rapida(ca, az, el, alvo, larg, px=(800, 800), am=48, limpo=False):          # um terço das amostras, com limpeza de ruído
        if pathlib.Path(ca).stem == "tpose":                 # a vara deitada na mão sai para a frente
            alvo, larg = (0, -.05, .88), 2.05
        foto(ca, az, el, alvo, larg, px, max(4, am // 3), True)
    folha = VI.folha

    def com_chao(vistas, saida, *a, **k):                   # ajoelhado, sentado e deitado: com o chão, que no jogo tapa a barra que passa dele
        nome = pathlib.Path(saida).stem.replace("rig_", "")
        if nome in RIG:                                      # a vara tem 1,85 m: quadro maior que o comum
            vistas = [(az, el, (-.04, -.10, 1.00), 1.72) for az, el, _, _ in vistas] + [(14, 44 if nome in CHAO else 52, (-.04, -.10, .90), 1.72)]
            k["titulos"] = [*k["titulos"], nome + " · 52 graus"]
        if nome not in CHAO:
            return folha(vistas, saida, *a, **k)
        import bpy
        bpy.ops.mesh.primitive_plane_add(size=9)
        ob = bpy.context.object
        mt = bpy.data.materials.new("_chao")
        mt.use_nodes = True
        mt.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.035, .037, .05, 1)
        mt.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 1
        ob.data.materials.append(mt)
        folha([(az, el + 8, (al[0], al[1], .52), larg) for az, el, al, larg in vistas], saida, *a, **k)
        bpy.data.objects.remove(ob)
    VI.foto, VI.folha = rapida, com_chao
    G.silhueta, G.compor = silhueta, compor
    if "jogo" not in sys.argv:
        G.rodar(sys.modules[__name__], PZ, sys.argv[1:])
    if "jogo" in sys.argv or not {"cheia", "leve", "trabalho"} & set(sys.argv):
        jogo()
