"""Elvira Moreiras, "a Espreita". Peças em pecas.py, avental em avental_tear.py, rodilha e vassoura em props.py, módulos em ../camponeses/comum.

    python3 personagens/elvira-moreiras/modelo.py             cheia, leve, imagens e medidas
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
import avental_tear as AT  # noqa: E402
import pecas as PE  # noqa: E402
import pose as PZ  # noqa: E402
from mathutils import Vector  # noqa: E402
from comum import avental as AE, avesso as AV, corpo as C, malha as M, montar as MO, superficies as S  # noqa: E402

SLUG = "elvira-moreiras"
QUADRO = ((-.06, .02, .86), 1.80)
CLOSES = [("rosto, lenço e rodilha", 14, 4, (0, -.09, 1.47), .42), ("peito: corpete e gola", 10, 8, (0, -.16, 1.14), .60), ("costas: laço e ponta do lenço", 200, 14, (0, .10, 1.14), .80), ("avental e barras", 20, 10, (.0, -.24, .60), .92), ("sapatos e barra", 24, 8, (0, -.16, .20), .72),
          ("lado", 90, 6, (0, 0, 1.12), 1.00), ("mãos no cabo", -10, 14, (.02, -.26, 1.06), .52), ("lado da cabeça", 100, 8, (0, -.04, 1.47), .46), ("molho", -14, 14, (-.36, -.42, .24), .62), ("câmera do jogo", 14, 42, (0, 0, 1.30), .85)]
PARES = {"perna_x_saia": (["_pernas"], ["saia"], None), "perna_x_avental": (["_pernas"], ["avental"], None), "saia_x_avental": (["saia"], ["avental"], None), "tronco_x_saia": (["_tronco"], ["saia_corpo"], None)}
PROVA = ("parada", "passo", "corrida", "golpe", "ajoelhada", "dano")
CAMADAS = [("avental", "saia", PE.CY, .014), ("saia", "saia_avesso", PE.CY, .030)]
LIMITE = {"cheia": 18000, "leve": 5000}
PX = {"cheia": 2048, "leve": 512}
RIG = ("passo", "corrida", "arma", "golpe", "remata", "dano", "alerta", "cabeca", "cabeca_dir", "erguidos", "ajoelhada", "sentada", "deitada")
CHAO = ("ajoelhada", "sentada", "deitada")
DENS = {"forro": .35, "cabeca": 1.8, "olho_E": 2.2, "olho_D": 2.2, "mao_E": 1.2, "mao_D": 1.2, "cabelo": 1.1, "sobrancelha": 1.3, "gola": 1.0, "lenco": 1.0, "lenco_barra": .9, "lenco_no": .8, "lenco_ponta": .8, "rodilha": 1.2, "saia_corpo": .95, "saia_cintura": .8, "saia": .75,
        "saia_avesso": .22, "manga_E": .8, "manga_D": .8, "cava_E": .8, "cava_D": .8, "rolo_E": .8, "rolo_D": .8, "meia_E": .4, "meia_D": .4, "sapato_E": .7, "sapato_D": .7, "avental": 1.10, "avental_beirada": .6, "fita": .8, "vassoura": .75}


def tabela(paleta):
    """Superfícies provisórias dela por cima das comuns."""
    f = S.tabela(paleta)
    sarja = lambda p, r, k: (lambda x, y, c: S.sarja(x, y, c, p, r, k))  # noqa: E731
    fosco = lambda k: (lambda x, y, c: S.fosco(x, y, c, k))  # noqa: E731
    li = sarja(.0024, .05, .87)
    t = {"avental": li, "avental__palha": li, "avental__castanho": li, "avental__avesso": li, "saia": sarja(.0032, .08, .94), "saia__avesso": fosco(.95), "linho": sarja(.0024, .05, .90), "lenco": sarja(.0020, .04, .90), "lenco__avesso": fosco(.92), "lenco__fundo": fosco(.95),
         "giesta": fosco(.80), "madeira": fosco(.56), "couro": fosco(.60)}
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
    p.update(AT.vestir(c, p, leve))
    p.update(PE.sapatos(c, leve))
    le, alta = PE.lenco(c, leve)
    p.update(le)
    p["lenco_ponta"] = PE.ponta_do_lenco(c, M.juntar([M.Malha(m.V, m.F, sup="?") for m in (altas["saia_corpo"], p["gola"])]).bvh(), leve)
    p["rodilha"], p["vassoura"] = PE.rodilha(c, versao, alta), PE.vassoura(c, versao)
    p["_pernas"], p["_tronco"] = prova(c)
    c.pecas = p
    inteiras = {**{k: m for k, m in p.items() if k[0] != "_"}, "saia_corpo_alta": altas["saia_corpo"], "lenco_alto": alta}
    print("camadas (mm que sobram):", AE.recuar_camadas(c, p, [None] + [PZ.POSES[k](c)[0] for k in PROVA], CAMADAS), flush=True)
    esconder(c, p)
    del p["_pernas"], p["_tronco"]
    return p, inteiras


def esconder(c, p):
    """Tira o que nenhuma pose mostra: saia por baixo do avental, couro cabeludo sob o lenço, fundo dos sapatos e das meias, avessos."""
    nomes = ("saia_corpo", "saia_cintura", "saia", "manga_E", "manga_D", "meia_E", "meia_D", "saia_avesso", "cabeca", "cabelo", "sapato_E", "sapato_D", "lenco", "mao_E", "mao_D")
    poses = []
    for k, f in PZ.POSES.items():
        poses.append(f(c)[0])
        poses[-1].no_chao = k in ("deitada", "sentada")      # aí o que está virado para baixo encosta no chão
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


def _sem_virados(f, c, p, poses, perto=.004, pecas=("manga_E", "manga_D", "saia_corpo")):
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
    ps = [(PZ.POSES[k](c)[0], w) for k, w in (("parada", 3.), ("passo", 1.5), ("corrida", 1.5), ("golpe", 1.), ("arma", 1.), ("alerta", 1.), ("dano", 1.), ("sentada", .7), ("deitada", .7))]
    livre = LIMITE[versao] - sum(m.n_tris() for k, m in p.items() if k[0] != "_") - 4
    p["forro"], rel = AV.forro(p, ps, max(livre, 0), fora=("lenco_ponta", "lenco_no", "fita", "saia", "saia_avesso", "avental", "avental_beirada", "vassoura", "rodilha"))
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
    """Folgas do design, em mm: cabo ao pano e à cara, molho à cabeça, ponta do lenço às costas, barra e chão."""
    from comum import gerar as G
    va = p["vassoura"]
    ce = va.V[np.maximum(va.F, 0)].mean(1)
    s_ = (PE.matriz_vassoura(c)[:3, 2] @ (ce - PE.matriz_vassoura(c)[:3, 3]).T) * 1000 + 470
    cabo, molho = va.filtra(s_ < 980), va.filtra(s_ >= 980)
    cabo.nome, molho.nome = "cabo", "molho"
    tr, ba = [p[k] for k in ("saia_corpo", "saia_cintura", "fita")], [p["avental"], p["saia"]]
    cab = [p[k] for k in ("cabeca", "lenco", "rodilha")]
    V = ps.malha(p["saia"])
    r = dict(cabo_tronco=G.distancia(ps, [cabo], tr), cabo_saia=G.distancia(ps, [cabo], ba), cabo_cabeca=G.distancia(ps, [cabo], cab), molho_corpo=G.distancia(ps, [molho], tr + ba + cab + [p["manga_D"], p["manga_E"]]), ponta_costas=G.distancia(ps, [p["lenco_ponta"]], [p["saia_corpo"]]),
             barra_mm=round(float(V[:, 2].min()) * 1000), sola_chao=round(float(min(ps.malha(p[k])[:, 2].min() for k in ("sapato_E", "sapato_D"))) * 1000, 1), molho_chao=round(float(ps.malha(molho)[:, 2].min()) * 1000))
    baixo = {k: round(float(ps.malha(m)[:, 2].min()) * 1000) for k, m in p.items() if k[0] != "_"}
    T = np.vstack([ps.malha(m) for k, m in p.items() if k[0] != "_"])
    r.update(frente_mm=round(float(-T[:, 1].min()) * 1000), tras_mm=round(float(T[:, 1].max()) * 1000), lados_mm=[round(float(f(T[:, 0])) * 1000) for f in (np.min, np.max)], alto_mm=round(float(T[:, 2].max()) * 1000))
    if pose in CHAO:
        r["mais_baixo"] = dict(sorted(baixo.items(), key=lambda x: x[1])[:7])
        r["corpo_alto"] = round(max(float(ps.malha(m)[:, 2].max()) for k, m in p.items() if k[0] != "_" and k != "vassoura") * 1000)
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
LADOS_JOGO = (("frente", 0), ("lado", 90), ("costas", 180))


def _vizinho(slug, pasta):
    """Quem já está pronto, do .glb dele, no primeiro quadro da `idle-loop`: frente, lado e costas."""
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


def jogo(slugs=("maria-afonso", "guiomar-nunes", "senhorinha-fagundes")):
    """tamanho_jogo.png: ela (cheia e leve), a Maria, a Guiomar e a Senhorinha, a 42 graus, na mesma escala, de frente, de lado e de costas; debaixo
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
        if pathlib.Path(ca).stem == "tpose":                 # a vassoura deitada na mão sai para a frente
            alvo, larg = (0, -.05, .88), 2.05
        nome = pathlib.Path(ca).stem
        if nome.startswith("dupla_cima_"):                   # a câmera do jogo, de frente, de lado e de costas
            for v, g in LADOS_JOGO:
                foto(pathlib.Path(ca).with_name(f"jogo_{nome[11:]}_{v}.png"), g, CAMERA, (0, 0, .92), larg, px, max(4, am // 3), True)
            return
        foto(ca, az, el, alvo, larg, px, max(4, am // 3), True)
    folha = VI.folha

    def com_chao(vistas, saida, *a, **k):                   # quem está no chão: com o chão, que no jogo tapa a barra que passa dele
        nome = pathlib.Path(saida).stem.replace("rig_", "")
        vistas = [(az, CAMERA if el == 52 else el, al, larg) for az, el, al, larg in vistas]
        k["titulos"] = [x.replace("52 graus", f"{CAMERA} graus") for x in k["titulos"]]
        if nome in RIG:                                      # com a vassoura: quadro maior que o comum
            vistas = [(az, el, (.02, .0, 1.02), 1.95) for az, el, _, _ in vistas] + [(14, CAMERA - (8 if nome in CHAO else 0), (.02, .0, .90), 1.95)]
            k["titulos"] = [*k["titulos"], f"{nome} · {CAMERA} graus"]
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
