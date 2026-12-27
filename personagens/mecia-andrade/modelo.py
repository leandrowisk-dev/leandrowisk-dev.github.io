"""Mécia Andrade, "a que diz não". Peças em pecas.py, faixa com nó e pontas em faixa.py, colheres e molhos em props.py, módulos em
../camponeses/comum.

    python3 personagens/mecia-andrade/modelo.py               cheia, leve, imagens e medidas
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
import faixa as FX  # noqa: E402
import pecas as PE  # noqa: E402
import pose as PZ  # noqa: E402
from mathutils import Vector  # noqa: E402
from comum import avesso as AV, corpo as C, malha as M, montar as MO, superficies as S  # noqa: E402

SLUG = "mecia-andrade"
QUADRO = ((0, .0, .83), 1.38)
CLOSES = [("rosto e touca", 16, 4, (0, -.07, 1.52), .36), ("faixa e molhos", 8, 8, (.02, -.16, 1.13), .56), ("costas: faixa e franzido", 196, 12, (0, .10, 1.13), .66), ("mãos e colheres", 10, 14, (.02, -.20, .90), .72), ("nó e pontas", 62, 10, (.16, -.06, .82), .62),
          ("nuca, atilhos e carrapicho", 205, 10, (0, -.02, 1.50), .36), ("mão esquerda", 60, 10, (.25, -.16, .87), .34), ("mão direita", -60, 10, (-.25, -.16, .87), .34), ("lado da cabeça", 92, 6, (0, -.05, 1.52), .36), ("câmera do jogo", 14, 42, (0, 0, 1.25), .85)]
PARES = {"perna_x_saia": (["_pernas"], ["vestido_saia"], None), "tronco_x_vestido": (["_tronco"], ["vestido_corpo"], lambda V: abs(V[:, 0]) < .13), "vestido_x_faixa": (["vestido_corpo", "vestido_cintura", "vestido_saia", "cinto"], ["faixa"], None), "saia_x_pontas": (["vestido_saia"], ["faixa_pontas"], None),
         "saia_x_colheres": (["vestido_saia"], ["colheres"], None)}
LIMITE = {"cheia": 18000, "leve": 5000}
PX = {"cheia": 2048, "leve": 512}
RIG = ("passo", "passo_dir", "alerta", "pega", "aperta", "nao", "fica", "cabeca", "cabeca_dir", "erguidos")
CHAO = ()
MOLHOS = tuple(k[0] for k in FX.MOLHOS)
DENS = {"forro": .35, "cabeca": 1.8, "olho_E": 2.0, "olho_D": 2.0, "mao_E": 1.45, "mao_D": 1.45, "cabelo": 1.3, "sobrancelha": 1.3, "gola": .9, "touca": 1.0, "touca_barra": .9, "touca_no": .7, "touca_atilho": 1.2, "faixa": 1.15, "faixa_no": 1.0, "faixa_pontas": .95,
        "vestido_corpo": .80, "vestido_cintura": .75, "vestido_saia": .72, "saia_avesso": .20, "manga_E": .70, "manga_D": .70, "rolo_E": .8, "rolo_D": .8, "meia_E": .3, "meia_D": .3, "sapato_E": .55, "sapato_D": .55, "cinto": .6, "colheres": 1.0, **{k: .9 for k in MOLHOS}}


def tabela(paleta):
    """Superfícies provisórias dela por cima das comuns."""
    f = S.tabela(paleta)
    sarja = lambda p, r, k: (lambda x, y, c: S.sarja(x, y, c, p, r, k))  # noqa: E731
    fosco = lambda k: (lambda x, y, c: S.fosco(x, y, c, k))  # noqa: E731
    li = sarja(.0024, .05, .90)
    t = {"linho": li, "castanha": sarja(.0034, .08, .94), "castanha__avesso": fosco(.95), "couro": fosco(.60)}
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
    ro, altas = PE.vestido(c, leve, gola)
    p.update(ro)
    p.update(PE.sapatos(c, leve))
    to, alta = PE.touca(c, leve)
    p.update(to)
    p["_pernas"], p["_tronco"] = prova(c)
    c.pecas = p
    p.update(FX.vestir(c, p, PZ.parada(c)[0], versao))       # por cima de tudo, na pose em que o jogo a mostra
    p["colheres"] = PE.colheres(c, versao)
    inteiras = {**{k: m for k, m in p.items() if k[0] != "_"}, "vestido_alto": altas["vestido"], "touca_alta": alta}
    esconder(c, p)
    del p["_pernas"], p["_tronco"]
    return p, inteiras


def esconder(c, p):
    """Tira o que nenhuma pose mostra: vestido por baixo da faixa, couro cabeludo sob a touca, fundo dos sapatos e das meias, avessos."""
    nomes = ("vestido_corpo", "vestido_cintura", "vestido_saia", "manga_E", "manga_D", "meia_E", "meia_D", "saia_avesso", "cabeca", "cabelo", "sapato_E", "sapato_D", "touca", "mao_E", "mao_D", "cinto", "faixa", "faixa_no", "faixa_pontas", "colheres", *MOLHOS)
    poses = []
    for k, f in PZ.POSES.items():
        poses.append(f(c)[0])
        poses[-1].no_chao = False
    antes = {k: p[k].n_tris() for k in nomes if k in p}
    for k in antes:
        inteira = p[k]
        ve = a_vista(p, k, poses)
        p[k] = inteira.filtra(ve)
        if getattr(inteira, "prop", None):                   # o pintor do prop continua a saber que face é qual
            p[k].prop = {a: v[ve] if isinstance(v, np.ndarray) and len(v) == len(ve) else v for a, v in inteira.prop.items()}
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


def _sem_virados(f, c, p, poses, perto=.004, pecas=("manga_E", "manga_D", "vestido_corpo")):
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
    ps = [(PZ.POSES[k](c)[0], w) for k, w in (("parada", 3.), ("passo", 1.5), ("passo_dir", 1.5), ("alerta", 1.), ("pega", 1.), ("nao", 1.), ("fica", 1.))]
    livre = LIMITE[versao] - sum(m.n_tris() for k, m in p.items() if k[0] != "_") - 4
    p["forro"], rel = AV.forro(p, ps, max(livre, 0), fora=("vestido_saia", "saia_avesso", "faixa", "faixa_no", "faixa_pontas", "colheres", *MOLHOS))
    if p["forro"] is None:
        del p["forro"]
    else:
        n0 = p["forro"].n_tris()
        p["forro"] = _sem_virados(p["forro"], c, p, [k for k in PZ.POSES if k not in ("parada", "cabeca", "cabeca_dir", "erguidos")])
        rel["virados"] = n0 - p["forro"].n_tris()
    print(f"forro {versao}: cabiam {livre}", {k: round(v) if not isinstance(v, dict) else v for k, v in rel.items()}, flush=True)


def uv_ruins(J, px):
    """Triângulos cujo mapa se fechou (menos de meio pixel de área para mais de 3 mm2 de malha) e, desses, os que caem na ilha de outra peça."""
    T, of, oc = J.tris()
    t = J.UV01[of[:, None], oc] * px
    e = lambda a, b: a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]  # noqa: E731
    ar = e(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) / 2
    a3 = np.linalg.norm(np.cross(J.V[T[:, 1]] - J.V[T[:, 0]], J.V[T[:, 2]] - J.V[T[:, 0]]), axis=1) / 2 * 1e6
    mau = np.where((abs(ar) < .5) & (a3 > 3))[0]
    dono = np.full((px, px), -1)
    from comum import atlas as A
    d = A._raster(J, J.UV01, px)[0]
    dono[d >= 0] = J.ilha[of[d[d >= 0]]]
    q = np.clip(t[mau].mean(1).astype(int), 0, px - 1)
    o = dono[q[:, 1], q[:, 0]]
    return dict(fechados=len(mau), noutra_ilha=int(((o >= 0) & (o != J.ilha[of[mau]])).sum())), of[mau]


def gerar(versao, exporta=True, c=None):
    c = c or cena()
    p, inteiras = construir(c, versao)
    p["_pernas"], p["_tronco"] = prova(c)
    antes = sum(m.n_tris() for k, m in p.items() if k[0] != "_")
    print("triângulos antes do forro:", antes, {k: m.n_tris() for k, m in p.items() if k[0] != "_"}, flush=True)
    forrar(c, p, versao)
    medida = {k: p.pop(k) for k in ("_pernas", "_tronco")}
    ob, J, inf = MO.montar(c, p, SLUG, versao, PX[versao], DENS, tabela(c.paleta))
    if versao == "leve":                                     # depois do atlas, para a UV não mudar
        print("olho até à pálpebra (mm):", PE.olho_a_palpebra(ob), flush=True)
    p.update(medida)
    c.pecas = p
    ruins, quais = uv_ruins(J, PX[versao])
    print("uv:", ruins, {k: int(((quais >= a) & (quais < b)).sum()) for k, (a, b) in inf["fx"].items() if ((quais >= a) & (quais < b)).any()}, flush=True)
    if exporta:
        MO.exportar(ob, c, AQUI, SLUG, versao, PE.VOLTA)
    print(f"[{SLUG}] {versao}:", {k: v for k, v in inf.items() if k != "sup"}, flush=True)
    return c, ob, J, p, inteiras, inf


def medir(c, ps, p, pose):
    """Folgas do design, em mm: mão à saia, colheres à saia e ao molho, molhos à faixa, barra e chão."""
    from comum import gerar as G
    sa = [p[k] for k in ("vestido_saia", "vestido_corpo", "vestido_cintura", "faixa", "faixa_no", "faixa_pontas", *MOLHOS)]
    r = dict(mao_E_corpo=G.distancia(ps, [p["mao_E"]], sa), mao_D_corpo=G.distancia(ps, [p["mao_D"]], sa), colheres_saia=G.distancia(ps, [p["colheres"]], [p["vestido_saia"]]),
             molhos_faixa={k: G.distancia(ps, [p[k]], [p["faixa"]]) for k in MOLHOS}, barra_mm=round(float(ps.malha(p["vestido_saia"])[:, 2].min()) * 1000), sola_chao=round(float(min(ps.malha(p[k])[:, 2].min() for k in ("sapato_E", "sapato_D"))) * 1000, 1))
    T = np.vstack([ps.malha(m) for k, m in p.items() if k[0] != "_"])
    V = ps.malha(p["vestido_saia"])
    b, h = V[V[:, 2] < V[:, 2].min() + .05], V[abs(V[:, 2] - .88) < .03]
    r.update(lados_mm=[round(float(f(T[:, 0])) * 1000) for f in (np.min, np.max)], alto_mm=round(float(T[:, 2].max()) * 1000), larg_barra=round(float(np.ptp(b[:, 0])) * 1000), larg_anca=round(float(np.ptp(h[:, 0])) * 1000))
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


CAMERA = 42                                                  # graus abaixo da horizontal (personagens/fila.md, "Câmera do jogo")
LADOS_JOGO = (("0", 0), ("45", 45), ("90", 90), ("180", 180), ("270", 270), ("315", 315))


def _vizinho(slug, pasta):
    """Quem já está pronto, do .glb dele, no primeiro quadro da `idle-loop`: dos seis lados."""
    import bpy
    from comum import vista as VI
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(AQUI.parent / slug / f"{slug}.glb"))
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    a = next(a for a in bpy.data.actions if a.name.startswith("idle-loop"))
    arm.animation_data_create()
    for t in arm.animation_data.nla_tracks:
        t.mute = True
    arm.animation_data.action = a
    if len(a.slots):
        arm.animation_data.action_slot = a.slots[0]
    bpy.context.scene.frame_set(int(a.frame_range[0]))
    VI.estudio()
    r = {}
    for v, az in LADOS_JOGO:
        r[v] = pasta / f"jogo_{slug}_{v}.png"
        VI.foto(r[v], az, CAMERA, (0, -.05, .92), 2.0, (900, 1125), 40)
    return r, 2.0


def jogo(slugs=("dordia-salgueiro", "senhorinha-fagundes", "maria-afonso")):
    """tamanho_jogo.png: ela (cheia e leve), a Dórdia, a Senhorinha e a Maria, a 42 graus, na mesma escala, dos seis lados; debaixo
    de cada fila, a mesma com 64 px de altura, em cor e em cinza (ampliada duas vezes e no tamanho real)."""
    from comum import gerar as G, grupo as GR
    from PIL import Image
    t = G.pasta_tmp(SLUG)
    todos = [({v: t / f"jogo_{versao}_{v}.png" for v, _ in LADOS_JOGO}, QUADRO[1]) for versao in ("cheia", "leve")] + [_vizinho(s, t) for s in slugs]
    pm = 262                                                 # px por metro nas filas grandes
    k = 64 / ((np.cos(np.radians(CAMERA)) * 1.70 + .28) * pm)      # uma pessoa de 1,70 m ocupa 64 px
    filas = []
    for v, _ in LADOS_JOGO:
        ims = []
        for f, larg in todos:
            im = Image.open(f[v]).convert("RGB")
            q = pm / (im.width / larg)
            ims.append(im.resize((round(im.width * q), round(im.height * q)), Image.LANCZOS))
        fundo = ims[0].getpixel((3, 3))
        ims = [GR._apara(i, fundo, 40) for i in ims]
        for n, i in enumerate(ims):                          # alinha pelo ponto mais baixo de cada um
            y = np.where((np.abs(np.asarray(i, int) - fundo).max(2)[8:-8] > 24).sum(1) > 1)[0] + 8
            ims[n] = i.crop((0, max(0, y[0] - 14), i.width, min(i.height, y[-1] + 14)))
        T = Image.new("RGB", (sum(i.width for i in ims), max(i.height for i in ims)), fundo)
        x = 0
        for i in ims:
            T.paste(i, (x, T.height - i.height))
            x += i.width
        p = T.resize((round(T.width * k), round(T.height * k)), Image.LANCZOS)
        S_ = Image.new("RGB", (max(T.width, 6 * p.width + 80), T.height + 2 * p.height + 24), fundo)
        S_.paste(T, (0, 0))
        x = 10
        for q in (p, p.convert("L").convert("RGB")):
            S_.paste(q.resize((q.width * 2, q.height * 2), Image.NEAREST), (x, T.height + 12))
            S_.paste(q, (x + q.width * 2 + 10, T.height + 12))
            x += q.width * 3 + 30
        filas.append(S_)
    print("tamanho_jogo: larguras", [f.width for f in filas], flush=True)
    G._pilha(filas).save(AQUI / "tamanho_jogo.png")


def estreita(T, larg=1920):
    from PIL import Image
    return T if T.width <= larg else T.resize((larg, round(T.height * larg / T.width)), Image.LANCZOS)


def compor(X):
    """vistas.png e rig_teste.png com as poses das ações dela."""
    from comum import gerar as G
    from PIL import Image
    t = G.pasta_tmp(SLUG)
    ab = lambda n: Image.open(t / n).convert("RGB")  # noqa: E731
    fs = [f"{k}_{v}.png" for v in ("cheia", "leve") for k in ("vistas", "closes") if (t / f"{k}_{v}.png").exists()]
    if fs:
        estreita(G._pilha([ab(f) for f in fs])).save(AQUI / "vistas.png")
    rg = [f"rig_{k}.png" for k in RIG if (t / f"rig_{k}.png").exists()]
    if rg:
        estreita(G._pilha([ab(f) for f in rg], 2)).save(AQUI / "rig_teste.png")


if __name__ == "__main__":
    from comum import gerar as G, vista as VI
    foto = VI.foto

    def rapida(ca, az, el, alvo, larg, px=(800, 800), am=48, limpo=False):          # um terço das amostras, com limpeza de ruído
        nome = pathlib.Path(ca).stem
        if nome.startswith("dupla_cima_"):                   # a câmera do jogo, dos seis lados
            for v, g in LADOS_JOGO:
                foto(pathlib.Path(ca).with_name(f"jogo_{nome[11:]}_{v}.png"), g, CAMERA, (0, 0, .92), larg, px, max(4, am // 3), True)
            return
        foto(ca, az, el, alvo, larg, px, max(4, am // 3), True)
    folha = VI.folha

    def com_jogo(vistas, saida, *a, **k):                   # as poses mostram-se também na câmera do jogo
        nome = pathlib.Path(saida).stem.replace("rig_", "")
        vistas = [(az, CAMERA if el == 52 else el, al, larg) for az, el, al, larg in vistas]
        k["titulos"] = [x.replace("52 graus", f"{CAMERA} graus") for x in k["titulos"]]
        if nome in RIG:
            vistas = [*vistas, (14, CAMERA, (0, -.05, .88), 1.55)]
            k["titulos"] = [*k["titulos"], f"{nome} · {CAMERA} graus"]
        return folha(vistas, saida, *a, **k)
    VI.foto, VI.folha = rapida, com_jogo
    G.silhueta, G.compor = silhueta, compor
    if "jogo" not in sys.argv:
        G.rodar(sys.modules[__name__], PZ, sys.argv[1:])
    if "jogo" in sys.argv or not {"cheia", "leve", "trabalho"} & set(sys.argv):
        jogo()
