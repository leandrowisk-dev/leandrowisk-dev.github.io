"""Dórdia Salgueiro, a que ficou no Vale (chama os mortos da ponte). Peças em pecas.py, véu em veu.py, módulos em ../camponeses/comum.

    python3 personagens/dordia-salgueiro/modelo.py                 cheia, leve, imagens e medidas
    ... modelo.py cheia|leve                                       só uma versão
    ... modelo.py imagens [cheia|leve]                             refaz as imagens sem exportar
    ... modelo.py jogo                                             só tamanho_jogo.png
    ... modelo.py trabalho SAIDA.blend                             peças inteiras, corpo todo e malhas altas
"""
import pathlib
import sys

AQUI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI), str(AQUI.parents[1] / "estudio"), str(AQUI.parent / "camponeses")]
import numpy as np  # noqa: E402

import blender_lib as bl  # noqa: E402
import pecas as PE  # noqa: E402
import pose as PZ  # noqa: E402
import props as PR  # noqa: E402
import veu as VE  # noqa: E402
from mathutils import Vector  # noqa: E402
from comum import avental as AE, avesso as AV, corpo as C, malha as M, montar as MO, superficies as S  # noqa: E402

SLUG = "dordia-salgueiro"
QUADRO = ((0, -.04, .83), 1.36)
CLOSES = [("rosto e beira", 10, -2, (0, -.14, 1.47), .32), ("mãos, prato e colar", 14, 22, (0, -.24, 1.03), .52), ("costas e nuca", 200, 14, (0, 0, 1.34), .66), ("ombro e braço direito", -48, 12, (-.16, -.08, 1.18), .60), ("vela na palma", 40, 16, (.16, -.31, 1.05), .28),
          ("lado da cabeça", 80, 8, (0, -.04, 1.44), .42), ("listas e barra do véu", 34, 6, (.20, -.12, .60), .46), ("cintura e matraca", -30, 6, (-.06, -.16, .92), .50), ("costas, barra e pó", 165, 8, (0, .16, .55), .62), ("sapatos e barra do vestido", 24, 6, (0, -.10, .16), .62)]
PARES = {"perna_x_vestido": (["_pernas"], ["vestido_saia"], None), "vestido_x_veu": (["vestido_corpo", "vestido_cintura", "vestido_saia"], ["veu"], None), "manga_x_veu": (["manga_E", "manga_D"], ["veu"], None), "cabeca_x_veu": (["cabeca", "cabelo"], ["veu"], None)}
PROVA = ("parada", "passo", "golpe", "ajoelhado", "corrida")
CAMADAS = [("vestido_saia", "saia_avesso", PE.CY, .030)]
LIMITE = {"cheia": 18000, "leve": 5000}
SOBRA = {"cheia": 84, "leve": 8}                             # triângulos que ficam para o forro
PX = {"cheia": 2048, "leve": 512}
EMISSAO = PR.EMISSAO                                         # 1,2: com os 4,0 do design a chama estoura e sai branca (props.md)
FOLGAS = ("corrida", "alerta", "golpe", "encolhe", "recolhe", "chamar", "chamou")
RIG = ("passo", "corrida", "recolhe", "golpe", "alerta", "chamar", "chamou", "encolhe", "cabeca", "cabeca_dir", "erguidos", "ajoelhado", "sentada", "deitado")
DENS = {"forro": .35, "cabeca": 1.8, "olho_E": 2.2, "olho_D": 2.2, "mao_E": 1.35, "mao_D": 1.35, "cabelo": .9, "sobrancelha": 1.3, "vestido_corpo": .85, "vestido_cintura": .85, "vestido_saia": .80, "saia_avesso": .30, "manga_E": .80, "manga_D": .80,
        "gola": 1.1, "cinto": .95, "meia_E": .5, "meia_D": .5, "tira_E": .8, "tira_D": .8, "veu": 1.10, "veu_beira": .9, "veu_avesso": .55, "colar": 1.15, "prato_e_vela": 1.2, "chama": 1.2, "matraca": 1.05}


def tabela(paleta):
    """Superfícies provisórias dela por cima das comuns."""
    f = S.tabela(paleta)
    t = {"linho": lambda x, y, c: S.trama(x, y, c, .0015, .05, .92), "linho__avesso": lambda x, y, c: S.trama(x, y, c, .0015, .05, .95), "burel": lambda x, y, c: S.sarja(x, y, c, .0028), "couro": f("couro")}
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
    ro, altas = PE.roupa(c, leve, gola)
    p.update(ro)
    c.pecas = p
    p["_pernas"], p["_tronco"] = prova(c)
    # ---- props ----
    p["matraca"] = PE.matraca(c, versao)
    p["colar"] = PE.colar(c, p, versao)
    A = PE.matriz_prato(c)
    B = A.copy()
    B[:3, 3] = (A @ np.r_[np.array(PR.PIVO_CHAMA) / 1000, 1])[:3]
    p["prato_e_vela"] = MO.de_prop(PR.prato_e_vela(versao), c, "sec_prato", A, PR.pintor_prato_e_vela)
    p["chama"] = MO.de_prop(PR.chama(versao), c, "sec_chama", B, PR.pintor_chama)
    # ---- véu: por cima de tudo, na pose parada ----
    ps, _ = PZ.parada(c)
    v = VE.Veu(c, p, ps)
    v.folgar([PZ.POSES[k](c)[0] for k in FOLGAS])
    v.solidos = v.roupa                                      # a matraca só empurra o pano grosso, não cada fio
    p.update(v.malhas(PE.cores(c, "linho"), PE.cores(c, "linho", "lista"), M.lin(c.paleta["linho"]["po"]), leve))
    c.veu = v
    VE.afinar_vestido(p, [PZ.POSES[k](c)[0] for k in (*FOLGAS, "erguidos")])
    inteiras = {**{k: m for k, m in p.items() if k[0] != "_"}, "saia_alta": altas["saia"]}
    print("camadas (mm que sobram):", AE.recuar_camadas(c, p, [None] + [PZ.POSES[k](c)[0] for k in PROVA], CAMADAS), flush=True)
    esconder(c, p)
    del p["_pernas"], p["_tronco"]
    return p, inteiras


def esconder(c, p):
    """Tira o que nenhuma pose mostra e o que só apareceria a furar o véu: vestido, mangas, cabelo e pele por baixo dele, avessos fundos."""
    nomes = ("vestido_corpo", "vestido_cintura", "vestido_saia", "manga_E", "manga_D", "saia_avesso", "cabeca", "cabelo", "veu_avesso")
    poses = []
    for k, f in PZ.POSES.items():
        poses.append(f(c)[0])
        poses[-1].no_chao = k in ("deitado", "sentada")      # aí o que está virado para baixo encosta no chão
        poses[-1].prova = k in ("erguidos", "ajoelhado")     # não são dela: o avesso do véu não se gasta com elas
    recolher(p, [x for x, k in zip(poses, PZ.POSES) if k not in ("erguidos", "deitado")])
    antes = {k: p[k].n_tris() for k in nomes}
    for k in nomes:
        inteira = p[k]
        p[k] = inteira.filtra(a_vista(p, k, poses))
        p[k].vistas = inteira.vistas
    print("escondido:", {k: v - p[k].n_tris() for k, v in antes.items()}, flush=True)


def recolher(p, poses, teto=.010):
    """O avesso do véu afasta-se da frente onde, com o braço erguido, passava por ela (a sombra escura que aparecia no ombro)."""
    a = p["veu_avesso"]
    f = np.maximum(a.F, 0)
    par = np.unique(np.round(a.V, 5), axis=0, return_inverse=True)[1].ravel()      # pontos da mesma costura andam juntos
    soma = np.zeros(len(a.V))
    for volta in range(6):
        s = np.zeros(len(a.V))
        n = 0
        for ps in poses:
            b = M.Malha(ps.malha(p["veu"]), p["veu"].F, sup="?").bvh()
            V = ps.malha(a)
            A = V[f]
            N = M.unit(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]))
            for t in (np.full(4, .25), np.array([.6, .2, .0, .2]), np.array([.2, .0, .2, .6]), np.array([.0, .2, .6, .2]), np.array([.2, .6, .2, .0])):
                C_ = np.einsum("nkj,k->nj", A, t)
                for i in range(len(C_)):
                    x = b.ray_cast(Vector(C_[i]), Vector(N[i]), .020)
                    if x[0] is not None and x[1].dot(Vector(N[i])) < -.35:
                        n += 1
                        s[f[i]] = np.maximum(s[f[i]], x[3] + .0012)
        print("avesso a sair:", n, round(float(s.max()) * 1000, 1), flush=True)
        if not n:
            break
        m = np.zeros(par.max() + 1)
        np.maximum.at(m, par, s)
        s = np.minimum(m[par], teto - soma)
        N = np.zeros((par.max() + 1, 3))
        np.add.at(N, par, a.normais())
        a.V += M.unit(N[par]) * s[:, None]
        soma += s


def a_vista(p, nome, poses):
    """Faces de `nome` de onde se vê a rua em alguma pose (com uma volta de tolerância). Não conta a que está a furar o véu:
    a que tem o pano dele logo atrás, virado para o mesmo lado."""
    from mathutils.bvhtree import BVHTree
    vc = p[nome]
    outros = [m for k, m in p.items() if k[0] != "_" and k not in (nome, "chama")]
    T, n = [], 0
    for m in outros:
        T.append(m.tris()[0] + n)
        n += len(m.V)
    T = [tuple(int(i) for i in t) for t in np.vstack(T)]
    g = np.arange(24) * np.pi * (3 - 5 ** .5)
    h = np.linspace(-.12, .92, 24)
    D = np.c_[np.cos(g) * np.sqrt(1 - h * h), np.sin(g) * np.sqrt(1 - h * h), h]
    ve, fura = np.zeros(len(vc.F), int), np.zeros(len(vc.F), bool)
    pano = nome != "veu_avesso"
    for ps in poses:
        pos = (lambda m: m.V) if ps is None else ps.malha
        b = BVHTree.FromPolygons([tuple(v) for v in np.vstack([pos(m) for m in outros])], T)
        bv = M.Malha(pos(p["veu"]), p["veu"].F, sup="?").bvh()
        q = M.Malha(pos(vc), vc.F, sup="?")
        A = q.V[np.maximum(q.F, 0)]
        N = M.unit(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]))
        C_ = q.centros()
        for i in range(len(C_)):
            if pano:
                x = bv.ray_cast(Vector(C_[i]), Vector(-N[i]), .046)
                if x[0] is not None and x[1].dot(Vector(N[i])) > .35:
                    fura[i] = True
                    continue
            elif (x := bv.ray_cast(Vector(C_[i]), Vector(N[i]), .020))[0] is not None and x[1].dot(Vector(N[i])) < -.35:
                fura[i] = True                               # o avesso que saiu para a rua: a frente está do lado de dentro
                continue
            if (ve[i] < 1 if pano else not ps.prova) and (N[i, 2] > -.25 or not ps.no_chao):
                o = Vector(C_[i] + N[i] * .0008)
                ve[i] += sum(b.ray_cast(o, Vector(d), 3.)[0] is None for d in D if d @ N[i] > .15)
    v = np.zeros(len(vc.V) + 1, bool)
    v[vc.F[ve > 0]] = True
    v[-1] = False
    fica = (ve > 0) | (v[vc.F].any(1) & ~fura)
    vc.vistas = ve[fica]
    return fica


def prova(c):
    """Pernas e tronco do corpo inteiro, só para medir folga."""
    a = c.alta
    pe = a.W[:, [c.i(s + x) for s in ("Left", "Right") for x in ("UpLeg", "Leg")]].sum(1)
    tr = a.W[:, [c.i(x) for x in ("Spine", "Spine1", "Spine2")]].sum(1)
    f = np.maximum(a.F, 0)
    return a.filtra((pe[f] > .5).all(1)), a.filtra((tr[f] > .8).all(1))


def acender(ob, J, faixa, px, versao):
    """Mapa de emissão no mesmo material: a cor da chama onde ela está no atlas, preto no resto; a cor de base dela apaga-se (não recebe luz, dá)."""
    import bpy
    mt = ob.data.materials[0]
    N, L = mt.node_tree.nodes, mt.node_tree.links
    b = N["Principled BSDF"]
    im = b.inputs["Base Color"].links[0].from_node.image
    a = np.empty(px * px * 4, np.float32)
    im.pixels.foreach_get(a)
    a = a.reshape(px, px, 4)
    uv = J.UV01[faixa[0]: faixa[1]]
    usa = np.repeat((J.F[faixa[0]: faixa[1], 3] >= 0)[:, None], 4, 1)
    usa[:, :3] = True
    m = np.zeros((px, px), bool)
    for i in np.unique(J.ilha[faixa[0]: faixa[1]]):
        s = J.ilha[faixa[0]: faixa[1]] == i
        q = uv[s][usa[s]] * px
        (x0, y0), (x1, y1) = np.floor(q.min(0) - 1).astype(int), np.ceil(q.max(0) + 1).astype(int)
        m[max(y0, 0):y1, max(x0, 0):x1] = True
    e = np.zeros_like(a)
    e[..., 3] = 1
    e[m] = a[m]
    ie = bpy.data.images.new(im.name.replace("_cor", "_emissao"), px, px)
    ie.colorspace_settings.name = "sRGB"
    ie.pixels.foreach_set(e.ravel())
    ie.pack()
    a[m, :3] = 0
    im.pixels.foreach_set(a.ravel())
    im.pack()
    t = N.new("ShaderNodeTexImage")
    t.image = ie
    L.new(t.outputs[0], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = EMISSAO
    print("emissão: texels", int(m.sum()), flush=True)


def forrar(c, p, versao):
    """Verso das faces que alguém vê pelas costas (comum/avesso.py), com o que ainda cabe no limite. O avesso do véu fica de fora: atrás dele está sempre a frente."""
    c.pecas = p
    ps = [(PZ.POSES[k](c)[0], w) for k, w in (("parada", 3.), ("passo", 1.5), ("golpe", 1.), ("chamar", 1.), ("deitado", .7))]
    livre = LIMITE[versao] - sum(m.n_tris() for k, m in p.items() if k[0] != "_") - 4
    a = p["veu_avesso"]
    if livre < SOBRA[versao]:                                # cede o avesso do véu que menos se vê
        q = np.argsort(a.vistas, kind="stable")
        q = q[:np.searchsorted(np.cumsum(1 + (a.F[q, 3] >= 0)), SOBRA[versao] - livre) + 1]
        print("avesso que cede:", len(q), "faces, vistas até", int(a.vistas[q].max()), "vezes; mediana", int(np.median(a.vistas)), flush=True)
        fica = np.ones(len(a.F), bool)
        fica[q] = False
        p["veu_avesso"] = a.filtra(fica)
        livre = LIMITE[versao] - sum(m.n_tris() for k, m in p.items() if k[0] != "_") - 4
    p["forro"], rel = AV.forro(p, ps, livre, fora=("veu_avesso",))
    if p["forro"] is None:
        del p["forro"]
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
    acender(ob, J, inf["fx"]["chama"], PX[versao], versao)
    p.update(medida)
    c.pecas = p
    if exporta:
        MO.exportar(ob, c, AQUI, SLUG, versao, PE.VOLTA)
    print(f"[{SLUG}] {versao}:", {k: v for k, v in inf.items() if k != "sup"}, flush=True)
    return c, ob, J, p, inteiras, inf


def medir(c, ps, p, pose):
    """Folgas do design, em mm: chama ao linho 90, mão direita à matraca 20, chama ao rosto; esticamento do véu até 1,6; barra e chão."""
    from comum import gerar as G
    so_mao = lambda m: m.filtra(abs(m.centros()[:, 0]) > c.junta["LeftHand"][0])  # noqa: E731
    r = dict(chama_linho=G.distancia(ps, [p["chama"]], [p["veu"]]), chama_rosto=G.distancia(ps, [p["chama"]], [p["cabeca"]]), mao_matraca=G.distancia(ps, [so_mao(p["mao_D"])], [p["matraca"]]), mao_prato=G.distancia(ps, [p["prato_e_vela"]], [so_mao(p["mao_E"])]),
             veu_estica=c.veu.esticou(ps), sola_chao=round(float(min(ps.malha(p["sapato_E"])[:, 2].min(), ps.malha(p["sapato_D"])[:, 2].min())) * 1000, 1))
    V = ps.malha(p["veu"])
    r["veu_mm"] = [round(float(x) * 1000) for x in (*np.ptp(V, axis=0), V[:, 2].min(), V[:, 2].max())]
    if pose == "parada":
        r["abertura_mm"] = {z: _vao(c.veu.P, z / 1000) for z in (1350, 1200, 1000, 700, 500)}
    return r


def _vao(P, z):
    """Fenda da frente: largura entre as duas beiras à altura z."""
    x = [np.interp(-z, -np.maximum.accumulate(P[::-1, j, 2])[::-1], P[:, j, 0]) for j in (0, -1)]
    return round(float(x[0] - x[1]) * 1000)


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


def jogo(slugs=("soeiro-nogueira", "martim-peres")):
    """tamanho_jogo.png: ela (cheia e leve), o Soeiro e o Martim, a 52 graus, na mesma escala; embaixo, com 64 px de altura, em cor e em cinza."""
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
        G._pilha([ab(f) for f in rg], 3).save(AQUI / "rig_teste.png")


if __name__ == "__main__":
    from comum import gerar as G, vista as VI
    foto = VI.foto

    def rapida(ca, az, el, alvo, larg, px=(800, 800), am=48, limpo=False):          # um terço das amostras, com limpeza de ruído
        foto(ca, az, el, alvo, larg, px, max(4, am // 3), True)
    folha = VI.folha

    def com_chao(vistas, saida, *a, **k):                   # ajoelhada, sentada e deitada: com o chão, que no jogo tapa a barra que passa dele
        if pathlib.Path(saida).stem not in ("rig_ajoelhado", "rig_sentada", "rig_deitado"):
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
