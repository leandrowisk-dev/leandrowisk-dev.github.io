"""Egas Lamoso, o corregedor da balança. Peças em pecas.py, garnacha em garnacha.py, módulos em ../camponeses/comum.

    python3 personagens/egas-lamoso/modelo.py                 cheia, leve, imagens e medidas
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
import garnacha as GA  # noqa: E402
import pecas as PE  # noqa: E402
import pose as PZ  # noqa: E402
from mathutils import Vector  # noqa: E402
from comum import avental as AE, avesso as AV, corpo as C, malha as M, montar as MO, superficies as S  # noqa: E402

SLUG = "egas-lamoso"
QUADRO = ((-.12, -.06, .98), 1.90)
CLOSES = [("rosto, barba e gola", 10, 0, (0, -.12, 1.70), .40), ("corrente e mão na medalha", 14, 12, (.02, -.22, 1.36), .62), ("costas e nuca", 200, 16, (0, 0, 1.50), .74), ("ombro e manga esquerda", 60, 10, (.28, 0, 1.28), .74), ("pedra e braço da vara", -20, 6, (-.55, -.26, 1.78), .46),
          ("lado da cabeça", 80, 8, (0, -.04, 1.72), .42), ("mão direita na vara", -30, 10, (-.48, -.18, 1.16), .40), ("folha direita e forro", 24, 8, (-.36, .02, 1.18), .60), ("barra, fita e pó", 24, 8, (.05, -.30, .22), .66), ("costas, barra e folha", 160, 8, (.10, .20, .75), .95)]
_PANO = ["garnacha_ombros", "garnacha_saia", "manga_E", "manga_D"]
PARES = {"perna_x_garnacha": (["_pernas"], ["garnacha_saia"], None), "tronco_x_garnacha": (["_tronco"], ["garnacha_ombros"], None), "cota_x_manga": (["cota_E", "cota_D"], ["manga_E", "manga_D"], None)}
PROVA = ("parada", "passo", "estocada", "ajoelhado", "corrida")
CAMADAS = [("garnacha_saia", "saia_avesso", PE.CY, .030)]
LIMITE = {"cheia": 18000, "leve": 5000}
SOBRA = {"cheia": 84, "leve": 8}                             # triângulos que ficam para o verso
PX = {"cheia": 2048, "leve": 512}
RIG = ("passo", "corrida", "mede", "estocada", "pesa", "varre", "encolhe", "alerta", "ordem", "chamar", "cabeca", "cabeca_dir", "erguidos", "ajoelhado", "sentado", "deitado")
CHAO = ("ajoelhado", "sentado", "deitado")
DENS = {"forro": .35, "cabeca": 1.8, "olho_E": 2.2, "olho_D": 2.2, "mao_E": 1.3, "mao_D": 1.3, "cabelo": 1.0, "barba": 1.2, "sobrancelha": 1.3, "gola": 1.0, "cota_E": .75, "cota_D": .75, "cota_boca_E": .8, "cota_boca_D": .8, "botoes_E": 1., "botoes_D": 1., "sapato_E": .7, "sapato_D": .7, "meia_E": .4, "meia_D": .4,
        "garnacha_ombros": .85, "garnacha_saia": .75, "saia_avesso": .25, "garnacha_fita": .60, "manga_E": .75, "manga_D": .75, "manga_forro_E": .50, "manga_forro_D": .50, "manga_fita_E": .60, "manga_fita_D": .60, "corrente_de_oficio": 1.2, "vara": .80, "corrente_curta": .8, "pedra": 1.0}


def la_curta(x, y, cor):
    """Pele de cordeiro tosquiada: grão miúdo e fosco, sem fio comprido."""
    n = np.sin(x * 1900 + 2.1 * np.sin(y * 1300)) * np.sin(y * 1700 + 1.7 * np.sin(x * 1100))
    return cor * (1 + .10 * n)[:, None], .0004 * n, .97, 0


def tabela(paleta):
    """Superfícies provisórias dele por cima das comuns."""
    f = S.tabela(paleta)
    t = {"vinho": lambda x, y, c: S.sarja(x, y, c, .0030, .07, .92), "vinho__avesso": lambda x, y, c: S.sarja(x, y, c, .0030, .05, .95), "cota": lambda x, y, c: S.sarja(x, y, c, .0026), "cota__sapato": lambda x, y, c: S.couro(x, y, c, .55),
         "forro": lambda x, y, c: la_curta(x, y, c), "estanho": lambda x, y, c: S.ferro(x, y, c, .42, .95, .03), "pedra": lambda x, y, c: S.fosco(x, y, c, .88)}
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
    p = {**PE.pele(c, leve, gola), **PE.pelos(c, leve), **PE.cota(c, leve), **PE.sapatos(c, leve)}
    ps, _ = PZ.parada(c)
    ro, altas = GA.vestir(c, gola, leve, ps)
    p.update(ro)
    p["corrente_de_oficio"] = PE.oficio(c, p, versao, ps, [PZ.POSES[k](c)[0] for k in ("passo", "estocada", "varre", "alerta", "ordem", "chamar")])
    p.update(PE.balanca(c, versao))
    p["_pernas"], p["_tronco"] = prova(c)
    c.pecas = p
    inteiras = {**{k: m for k, m in p.items() if k[0] != "_"}, "garnacha_alta": altas["garnacha"]}
    print("camadas (mm que sobram):", AE.recuar_camadas(c, p, [None] + [PZ.POSES[k](c)[0] for k in PROVA], CAMADAS), flush=True)
    esconder(c, p)
    del p["_pernas"], p["_tronco"]
    return p, inteiras


def esconder(c, p):
    """Tira o que nenhuma pose mostra: pele e cota por baixo da garnacha, avessos fundos."""
    nomes = ("garnacha_ombros", "cota_E", "cota_D", "meia_E", "meia_D", "saia_avesso", "manga_forro_E", "manga_forro_D", "cabeca", "cabelo", "sapato_E", "sapato_D")
    poses = []
    for k, f in PZ.POSES.items():
        poses.append(f(c)[0])
        poses[-1].no_chao = k in ("deitado", "sentado")      # aí o que está virado para baixo encosta no chão
    recolher(p, [x for x, k in zip(poses, PZ.POSES) if k not in ("erguidos", "deitado")])
    antes = {k: p[k].n_tris() for k in nomes if k in p}
    for k in antes:
        inteira = p[k]
        p[k] = inteira.filtra(a_vista(p, k, poses))
        p[k].vistas = inteira.vistas
    print("escondido:", {k: v - p[k].n_tris() for k, v in antes.items()}, flush=True)


def recolher(p, poses, teto=.010):
    """O forro da manga afasta-se da frente dela onde, com o braço dobrado, passava por ela."""
    for k in "ED":
        a, fr = p["manga_forro_" + k], p["manga_" + k]
        f = np.maximum(a.F, 0)
        par = np.unique(np.round(a.V, 5), axis=0, return_inverse=True)[1].ravel()      # pontos da mesma costura andam juntos
        soma = np.zeros(len(a.V))
        for volta in range(6):
            s = np.zeros(len(a.V))
            n = 0
            for ps in poses:
                b = M.Malha(ps.malha(fr), fr.F, sup="?").bvh()
                A = ps.malha(a)[f]
                N = M.unit(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]))
                for t in (np.full(4, .25), np.array([.6, .2, .0, .2]), np.array([.2, .0, .2, .6]), np.array([.0, .2, .6, .2]), np.array([.2, .6, .2, .0])):
                    C_ = np.einsum("nkj,k->nj", A, t)
                    for i in range(len(C_)):
                        x = b.ray_cast(Vector(C_[i]), Vector(N[i]), .014)
                        if x[0] is not None and x[1].dot(Vector(N[i])) < -.35:
                            n += 1
                            s[f[i]] = np.maximum(s[f[i]], x[3] + .0012)
            print("forro a sair:", k, n, round(float(s.max()) * 1000, 1), flush=True)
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


def _sem_virados(f, c, p, poses, perto=.004):
    """Numa dobra apertada o verso pode passar para o lado de fora da manga: a face que o faz em alguma das poses sai."""
    from mathutils import Vector
    from comum.malha import Malha, juntar
    mau = np.zeros(len(f.F), bool)
    F = np.where(f.F >= 0, f.F, f.F[:, 2:3])
    for k in poses:
        ps, _ = PZ.POSES[k](c)
        b = juntar([Malha(ps.malha(p[n]), p[n].F, sup="?") for n in ("manga_E", "manga_D", "manga_fita_E", "manga_fita_D", "garnacha_ombros") if n in p]).bvh()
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
    ps = [(PZ.POSES[k](c)[0], w) for k, w in (("parada", 3.), ("passo", 1.5), ("estocada", 1.), ("chamar", 1.), ("ordem", 1.), ("varre", 1.), ("pesa", 1.), ("alerta", 1.), ("mede", 1.), ("sentado", .7), ("deitado", .7))]
    livre = LIMITE[versao] - sum(m.n_tris() for k, m in p.items() if k[0] != "_") - 4
    p["forro"], rel = AV.forro(p, ps, max(livre, 0), fora=("garnacha_saia", "garnacha_fita", "manga_forro_E", "manga_forro_D", "saia_avesso", "vara", "pedra", "corrente_curta", "corrente_de_oficio"))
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
    """Folgas do design, em mm: vara e pedra à garnacha, mãos à haste, barra e chão."""
    from comum import gerar as G
    pano = [p[k] for k in _PANO]
    V = np.vstack([ps.malha(p[k]) for k in ("garnacha_saia", "garnacha_fita")])
    r = dict(vara_garnacha=G.distancia(ps, [p["vara"]], pano), pedra_garnacha=G.distancia(ps, [p["pedra"]], pano), pedra_vara=G.distancia(ps, [p["pedra"]], [p["vara"]]), pedra_cabeca=G.distancia(ps, [p["pedra"]], [p["cabeca"]]),
             barra_mm=[round(float(x) * 1000) for x in (V[:, 2].min(), ps.malha(p["garnacha_fita"])[:, 2].max())], sola_chao=round(float(min(ps.malha(p["sapato_E"])[:, 2].min(), ps.malha(p["sapato_D"])[:, 2].min())) * 1000, 1))
    T = np.vstack([ps.malha(m) for k, m in p.items() if k[0] != "_"])
    r["frente_mm"] = round(float(-T[:, 1].min()) * 1000)
    if pose == "parada":
        O = np.vstack([ps.malha(p[k]) for k in ("garnacha_ombros", "manga_E", "manga_D")])
        r["ombros_mm"] = round(float(np.ptp(O[O[:, 2] > 1.52][:, 0])) * 1000)
        r["barra_larg_fundo_mm"] = [round(float(x) * 1000) for x in np.ptp(ps.malha(p["garnacha_fita"]), axis=0)[:2]]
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


def jogo(slugs=("soeiro-nogueira", "dordia-salgueiro", "martim-peres", "guiomar-nunes")):
    """tamanho_jogo.png: ele (cheia e leve), o Soeiro, a Dórdia, o Martim e a Guiomar, a 52 graus, na mesma escala; embaixo, com 64 px de altura, em cor e em cinza."""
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
    """vistas.png e rig_teste.png com as poses das ações dele."""
    from comum import gerar as G
    from PIL import Image
    t = G.pasta_tmp(SLUG)
    ab = lambda n: Image.open(t / n).convert("RGB")  # noqa: E731
    fs = [f"{k}_{v}.png" for v in ("cheia", "leve") for k in ("vistas", "closes") if (t / f"{k}_{v}.png").exists()]
    if fs:
        G._pilha([ab(f) for f in fs]).save(AQUI / "vistas.png")
    rg = [f"rig_{k}.png" for k in RIG if (t / f"rig_{k}.png").exists()]
    if rg:
        G._pilha([ab(f) for f in rg], 2).save(AQUI / "rig_teste.png")


if __name__ == "__main__":
    from comum import gerar as G, vista as VI
    foto = VI.foto

    def rapida(ca, az, el, alvo, larg, px=(800, 800), am=48, limpo=False):          # um terço das amostras, com limpeza de ruído
        if pathlib.Path(ca).stem == "tpose":                 # ele é alto e a vara sai para os lados
            alvo, larg = (0, -.05, 1.0), 2.35
        foto(ca, az, el, alvo, larg, px, max(4, am // 3), True)
    folha = VI.folha

    def com_chao(vistas, saida, *a, **k):                   # ajoelhado, sentado e deitado: com o chão, que no jogo tapa a barra que passa dele
        nome = pathlib.Path(saida).stem.replace("rig_", "")
        if nome in RIG:                                      # a vara passa de 2 m: quadro maior que o comum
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
