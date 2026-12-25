"""Marinha Carreira, "a Poeira". Peças em pecas.py, capinha, canudo, correia e trança em capinha.py, arma em props.py, módulos em ../camponeses/comum.

    python3 personagens/marinha-carreira/modelo.py             cheia, leve, imagens e medidas
    ... modelo.py cheia|leve                                   só uma versão
    ... modelo.py imagens [cheia|leve]                         refaz as imagens sem exportar
    ... modelo.py jogo                                         só tamanho_jogo.png
    ... modelo.py trabalho SAIDA.blend                         peças inteiras, corpo todo e malhas altas
"""
import pathlib
import sys

AQUI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI), str(AQUI.parents[1] / "estudio"), str(AQUI.parent / "camponeses")]
import numpy as np  # noqa: E402

import blender_lib as bl  # noqa: E402
import capinha as CA  # noqa: E402
import pecas as PE  # noqa: E402
import pose as PZ  # noqa: E402
from mathutils import Vector  # noqa: E402
from comum import avental as AE, avesso as AV, corpo as C, malha as M, montar as MO, superficies as S  # noqa: E402

SLUG = "marinha-carreira"
QUADRO = ((-.04, .0, .82), 1.72)
CLOSES = [("rosto e gola", 14, 4, (0, -.10, 1.43), .40), ("peito: capinha, alfinete, correia", 10, 8, (0, -.16, 1.18), .62), ("costas: canudo, trança, pontas", 200, 14, (0, .10, 1.06), .92), ("saia e calça", 20, 8, (.0, -.10, .48), .92), ("sapatos e atadura", 34, 10, (0, -.06, .12), .50),
          ("lado", 90, 6, (0, 0, 1.06), 1.05), ("faca na mão", -30, 14, (-.29, -.26, .80), .46), ("mão na correia", 34, 10, (.06, -.20, 1.13), .40), ("pontas e nós", 170, 8, (0, .16, .72), .56), ("câmera do jogo", 14, 42, (0, 0, 1.24), .85)]
PARES = {"perna_x_saia": (["_pernas"], ["saia"], None), "calca_x_saia": (["calca_E", "calca_D"], ["saia"], None), "tronco_x_saia": (["_tronco"], ["saia_corpo"], None), "braco_x_capinha": (["manga_E", "manga_D"], ["capinha"], None),
         "corpete_x_capinha": (["saia_corpo"], ["capinha"], None)}
PROVA = ("parada", "passo", "corrida", "apoio", "golpe", "arma", "dano", "alerta")
CAMADAS = [("saia", "saia_avesso", PE.CY, .030)]
LIMITE = {"cheia": 18000, "leve": 5000}
PX = {"cheia": 2048, "leve": 512}
RIG = ("passo", "corrida", "voo", "apoio", "arma", "golpe", "segue", "dano", "alerta", "cabeca", "cabeca_dir", "erguidos", "ajoelhada", "deitada")
CHAO = ("ajoelhada", "deitada")
DENS = {"forro": .30, "cabeca": 1.7, "olho_E": 2.2, "olho_D": 2.2, "mao_E": 1.15, "mao_D": 1.15, "cabelo": 1.1, "cabelo_solto": .8, "sobrancelha": 1.3, "tranca": 1.0, "tranca_fio": 1.4, "gola": 1.0, "saia_corpo": .75, "saia_cintura": .8, "cinta": .8, "saia": .95,
        "saia_avesso": .25, "manga_E": .8, "manga_D": .8, "cordao_E": .8, "cordao_D": .8, "calca_E": .8, "calca_D": .8, "atadura_E": .8, "atadura_D": .8, "sapato_E": .75, "sapato_D": .75, "capinha": 1.05, "capinha_beira": .6, "capinha_avesso": .5, "capinha_nos": .9,
        "alfinete": .9, "canudo": 1.0, "correia": .9, "faca": 1.2}
TINGE = {"tom_capinha": ("capinha",), "tom_saia": ("saia",), "tom_cabelo": ("cabelo",), "tom_fio": ("linho__fio",)}      # superfícies de cada máscara


def tabela(paleta):
    """Superfícies provisórias dela por cima das comuns."""
    f = S.tabela(paleta)
    sarja = lambda p, r, k: (lambda x, y, c: S.sarja(x, y, c, p, r, k))  # noqa: E731
    fosco = lambda k: (lambda x, y, c: S.fosco(x, y, c, k))  # noqa: E731
    t = {"capinha": sarja(.0030, .09, .95), "capinha__avesso": fosco(.96), "saia": sarja(.0028, .08, .94), "saia__avesso": fosco(.95), "linho": sarja(.0024, .05, .90), "linho__fio": fosco(.88), "calca": sarja(.0034, .10, .95), "cana": fosco(.42), "couro": fosco(.58)}
    return lambda n: t.get(n) or t.get(n.split("__")[0]) or f(n)


def cena():
    d = bl.carregar_design(AQUI)
    d["humano"] = {**d["humano"], "alvos": {**d["humano"]["alvos"], **PE.ALVOS}}
    bl.preparar_cena()
    m = bl.materiais_da_paleta(d["paleta"], d["materiais"])
    c = C.Corpo(d, m, PE.NOMES)
    C.ossos_extras(c, PE.ossos(c))
    c.junta_sec = {**{k: np.array(v) for k, v in PE.PIVO.items()}, "fim": np.array(PE.PIVO["sec_tranca_2"]) - [0, 0, .230]}
    c.ob.hide_render = True
    c.design = d
    return c


def construir(c, versao, esconde=True):
    leve = versao == "leve"
    gola = PE.gola_de(c, leve)
    p = {**PE.pele(c, leve, gola), **PE.pelos(c, leve)}
    ro, altas = PE.vestido(c, leve, gola)
    p.update(ro)
    p.update(PE.pernas(c, leve))
    cap = c.capinha = CA.Capinha(c, p, gola, leve)
    lugar = c.canudo = CA.assento_do_canudo(cap, p)
    p.update(cap.malhas(PE.cores(c, "capinha"), lugar, gola))
    PE.sob_a_capinha(p["saia_corpo"], gola, .0120 if leve else .0050)
    p["canudo"] = CA.canudo(c, versao, lugar)
    p["correia"] = CA.correia(c, versao, cap, p, lugar)
    print("pano recuado sob a correia:", CA.afundar(cap, p["correia"], [p[k] for k in ("capinha", "saia_corpo", "saia_cintura")]), "vértices", flush=True)
    p.update(CA.tranca(c, leve, cap, lugar, p["cabelo"]))
    p["faca"] = PE.faca(c, versao)
    p["_pernas"], p["_tronco"] = prova(c)
    c.pecas = p
    inteiras = {**{k: m for k, m in p.items() if k[0] != "_"}, "saia_corpo_alta": altas["saia_corpo"]}
    if esconde:
        poses = {k: f(c)[0] for k, f in PZ.POSES.items()}
        print("camadas (mm que sobram):", AE.recuar_camadas(c, p, [None] + [poses[k] for k in PROVA], CAMADAS), flush=True)
        esconder(c, p, poses)
    del p["_pernas"], p["_tronco"]
    return p, inteiras


def esconder(c, p, poses):
    """Tira o que nenhuma pose mostra: corpete e mangas por baixo da capinha, calça dentro da saia, couro cabeludo, fundo dos sapatos, avessos."""
    nomes = ("saia_corpo", "saia_cintura", "saia", "manga_E", "manga_D", "calca_E", "calca_D", "saia_avesso", "cabeca", "cabelo", "sapato_E", "sapato_D", "mao_E", "mao_D", "capinha", "capinha_avesso", "tranca", "canudo", "cinta")
    for k, q in poses.items():
        q.no_chao = k == "deitada"                           # aí o que está virado para baixo encosta no chão
    antes = {k: p[k].n_tris() for k in nomes if k in p}
    for k in antes:
        inteira = p[k]
        ve = a_vista(p, k, list(poses.values()))
        p[k] = inteira.filtra(ve)
        if getattr(inteira, "prop", None):
            p[k].prop = {a: v[ve] if isinstance(v, np.ndarray) and len(v) == len(ve) else v for a, v in inteira.prop.items()}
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
    return (ve > 0) | v[vc.F].any(1)


def prova(c):
    """Pernas e tronco do corpo inteiro, só para medir folga."""
    a = c.alta
    pe = a.W[:, [c.i(s + x) for s in ("Left", "Right") for x in ("UpLeg", "Leg")]].sum(1)
    tr = a.W[:, [c.i(x) for x in ("Spine", "Spine1", "Spine2")]].sum(1)
    f = np.maximum(a.F, 0)
    return a.filtra((pe[f] > .5).all(1)), a.filtra((tr[f] > .8).all(1))


def forrar(c, p, versao):
    """Verso das faces que alguém vê pelas costas (comum/avesso.py), com o que ainda cabe no limite."""
    c.pecas = p
    ps = [(PZ.POSES[k](c)[0], w) for k, w in (("parada", 3.), ("passo", 1.5), ("corrida", 2.), ("voo", 1.5), ("golpe", 1.), ("arma", 1.), ("alerta", 1.), ("dano", 1.), ("deitada", .7))]
    livre = min(LIMITE[versao] - sum(m.n_tris() for k, m in p.items() if k[0] != "_") - 4, 900 if versao == "cheia" else 400)
    p["forro"], rel = AV.forro(p, ps, max(livre, 0), fora=("saia", "saia_avesso", "capinha_avesso", "capinha_beira", "capinha_nos", "canudo", "correia", "faca", "tranca", "tranca_fio", "cinta"))
    if p["forro"] is None:
        del p["forro"]
    print(f"forro {versao}: cabiam {livre}", {k: round(v) if not isinstance(v, dict) else v for k, v in rel.items()}, flush=True)


def gerar(versao, exporta=True, c=None):
    c = c or cena()
    p, inteiras = construir(c, versao)
    p["_pernas"], p["_tronco"] = prova(c)
    print("triângulos antes do forro:", sum(m.n_tris() for k, m in p.items() if k[0] != "_"), {k: m.n_tris() for k, m in p.items() if k[0] != "_"}, flush=True)
    forrar(c, p, versao)
    medida = {k: p.pop(k) for k in ("_pernas", "_tronco")}
    ob, J, inf = MO.montar(c, p, SLUG, versao, PX[versao], DENS, tabela(c.paleta))
    p.update(medida)
    c.pecas = p
    if exporta:
        MO.exportar(ob, c, AQUI, SLUG, versao, PE.VOLTA)
    mascara(J, versao)
    print(f"[{SLUG}] {versao}:", {k: v for k, v in inf.items() if k != "sup"}, flush=True)
    return c, ob, J, p, inteiras, inf


def mascara(J, versao):
    """<slug>[_leve]_mascara.png: vermelho = capinha, verde = saia, azul = cabelo, os três = fio da trança. As ilhas de cada uma não têm mais nada."""
    from PIL import Image
    from comum import atlas as A
    px = PX[versao]
    dono, _, _, of, _, _ = A._raster(J, J.UV01, px)
    s = J.sup[of]
    im = np.zeros((px, px, 3), np.uint8)
    cor = {"tom_capinha": (255, 0, 0), "tom_saia": (0, 255, 0), "tom_cabelo": (0, 0, 255), "tom_fio": (255, 255, 255)}
    for k, sups in TINGE.items():
        ids = [M.SUPS.index(x) for t in sups for x in M.SUPS if x == t or x == t + "__avesso"]
        im[(dono >= 0) & np.isin(s[np.maximum(dono, 0)], ids)] = cor[k]
    vazio = dono < 0                                         # sangria: a cor passa a costura para o espaço vazio, nunca para outra peça
    for _ in range(4 if versao == "cheia" else 2):
        for eixo in (0, 1):
            for d in (1, -1):
                viz, vz = np.roll(im, d, eixo), np.roll(vazio, d, eixo)
                q = vazio & ~vz
                im[q] = viz[q]
                vazio = vazio & ~q
    Image.fromarray(im[::-1]).save(AQUI / f"{SLUG}{'' if versao == 'cheia' else '_leve'}_mascara.png")


def medir(c, ps, p, pose):
    """Folgas do design, em mm: pontas e trança ao que têm por baixo, faca ao corpo, cotovelo ao canudo, chão."""
    from comum import gerar as G
    ca = p["capinha"]
    pw = ca.W[:, [c.i(k) for k in PE.PONTAS]].sum(1)
    pontas = ca.filtra((pw[np.maximum(ca.F, 0)] > .95).all(1))
    pontas.nome = "pontas"
    nos = p["capinha_nos"]
    corpo = [p[k] for k in ("saia_corpo", "saia_cintura", "cinta", "saia", "manga_E", "manga_D", "cabeca", "calca_E", "calca_D")]
    lam = p["faca"].filtra(p["faca"].prop["zona"] < 14)
    r = dict(faca_corpo=G.distancia(ps, [lam], corpo + [ca]), pontas_x_saia=G.folga(ps, [p[k] for k in ("saia", "cinta", "saia_corpo")], [pontas, nos]), pontas_canudo=G.distancia(ps, [pontas], [p["canudo"]]), pontas_pernas=G.distancia(ps, [pontas, nos], [p["calca_E"], p["calca_D"]]),
             tranca_x_capinha=G.folga(ps, [ca], [p["tranca"]]), tranca_x_canudo=G.folga(ps, [p["canudo"]], [p["tranca"]]), canudo_x_capinha=G.folga(ps, [ca], [p["canudo"]]), canudo_x_saia=G.folga(ps, [p["saia"], p["cinta"]], [p["canudo"]]), mangaD_canudo=G.distancia(ps, [p["manga_D"]], [p["canudo"]]),
             cotovelo_dir_x=round(float(ps.cabeca("RightForeArm")[0]) * 1000), correia_x_pano=G.folga(ps, [ca, p["saia_corpo"]], [p["correia"]]))
    baixo = {k: round(float(ps.malha(m)[:, 2].min()) * 1000) for k, m in p.items() if k[0] != "_"}
    T = np.vstack([ps.malha(m) for k, m in p.items() if k[0] != "_"])
    r.update(solas=[round(float(ps.malha(p[k])[:, 2].min()) * 1000, 1) for k in ("sapato_E", "sapato_D")], barra_mm=round(float(ps.malha(p["saia"])[:, 2].min()) * 1000), frente_mm=round(float(-T[:, 1].min()) * 1000), tras_mm=round(float(T[:, 1].max()) * 1000),
             lados_mm=[round(float(f(T[:, 0])) * 1000) for f in (np.min, np.max)], alto_mm=round(float(T[:, 2].max()) * 1000))
    if pose in CHAO:
        r["mais_baixo"] = dict(sorted(baixo.items(), key=lambda x: x[1])[:8])
    return r


# ==========================================================================
# Imagens
# ==========================================================================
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


def _vizinho(slug, pasta, acao="idle-loop"):
    """Quem já está pronto, do .glb dele, no primeiro quadro da ação: frente, lado e costas."""
    import bpy
    from comum import vista as VI
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(AQUI.parent / slug / f"{slug}.glb"))
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    a = next(a for a in bpy.data.actions if a.name.startswith(acao))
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


def jogo(slugs=("maria-afonso", "guiomar-nunes", "martim-peres")):
    """tamanho_jogo.png: ela parada (cheia e leve) e a correr, a Maria, a Guiomar e o Martim, a 42 graus, na mesma escala, de frente, de lado e de costas;
    debaixo de cada fila, a mesma com 64 px de altura, em cor, em cinza e só o contorno (ampliada duas vezes e no tamanho real)."""
    from comum import gerar as G, grupo as GR
    from PIL import Image
    t = G.pasta_tmp(SLUG)
    todos = [({v: t / f"jogo_{q}_{v}.png" for v, _ in LADOS_JOGO}, QUADRO[1]) for q in ("cheia", "leve", "corrida")]
    for s in slugs:
        feito = {v: t / f"jogo_{s}_{v}.png" for v, _ in LADOS_JOGO}
        todos.append((feito, 2.0) if all(f.exists() for f in feito.values()) else _vizinho(s, t))
    pm = 262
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
        for n, i in enumerate(ims):
            y = np.where((np.abs(np.asarray(i, int) - fundo).max(2)[8:-8] > 24).sum(1) > 1)[0] + 8
            ims[n] = i.crop((0, max(0, y[0] - 14), i.width, min(i.height, y[-1] + 14)))
        T = Image.new("RGB", (sum(i.width for i in ims), max(i.height for i in ims)), fundo)
        x = 0
        for i in ims:
            T.paste(i, (x, T.height - i.height))
            x += i.width
        p = T.resize((round(T.width * k), round(T.height * k)), Image.LANCZOS)
        so = Image.fromarray(np.where((np.abs(np.asarray(T, int) - fundo).max(2) > 11)[..., None], 14, 214).astype(np.uint8).repeat(3, 2)).resize(p.size, Image.LANCZOS)
        S_ = Image.new("RGB", (max(T.width, 6 * p.width + 80), T.height + 4 * p.height + 36), fundo)
        S_.paste(T, (0, 0))
        x = 10
        for q in (p, p.convert("L").convert("RGB")):
            S_.paste(q.resize((q.width * 2, q.height * 2), Image.NEAREST), (x, T.height + 12))
            S_.paste(q, (x + q.width * 2 + 10, T.height + 12))
            x += q.width * 3 + 30
        S_.paste(so.resize((so.width * 2, so.height * 2), Image.NEAREST), (10, T.height + 2 * p.height + 24))
        S_.paste(so, (so.width * 2 + 20, T.height + 2 * p.height + 24))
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
        if pathlib.Path(ca).stem == "tpose":
            alvo, larg = (0, -.05, .84), 1.85
        nome = pathlib.Path(ca).stem
        if nome.startswith("dupla_cima_"):                   # a câmera do jogo, de frente, de lado e de costas
            for v, g in LADOS_JOGO:
                foto(pathlib.Path(ca).with_name(f"jogo_{nome[11:]}_{v}.png"), g, CAMERA, (0, 0, .86), larg, px, max(4, am // 3), True)
            return
        foto(ca, az, el, alvo, larg, px, max(4, am // 3), True)
    folha = VI.folha

    def com_chao(vistas, saida, *a, **k):                   # quem está no chão: com o chão, que no jogo tapa o que passa dele
        nome = pathlib.Path(saida).stem.replace("rig_", "")
        vistas = [(az, CAMERA if el == 52 else el, al, larg) for az, el, al, larg in vistas]
        k["titulos"] = [x.replace("52 graus", f"{CAMERA} graus") for x in k["titulos"]]
        if nome in RIG:
            vistas = [(az, el, (.0, .0, .84), 1.72) for az, el, _, _ in vistas] + [(14, CAMERA, (.0, .0, .80), 1.72), (194, CAMERA, (.0, .0, .80), 1.72)]
            k["titulos"] = [*k["titulos"], f"{nome} · {CAMERA} graus", f"{nome} · {CAMERA} graus, costas"]
        if nome == "corrida":                                # serve também à folha do tamanho de jogo
            for v, g in LADOS_JOGO:
                foto(G.pasta_tmp(SLUG) / f"jogo_corrida_{v}.png", g, CAMERA, (0, 0, .86), QUADRO[1], (900, 1125), 16, True)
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
        folha([(az, el + (8 if el < 30 else 0), (al[0], al[1] - .25, .30), larg) for az, el, al, larg in vistas], saida, *a, **k)
        bpy.data.objects.remove(ob)
    VI.foto, VI.folha = rapida, com_chao
    G.silhueta, G.compor = silhueta, compor
    if "jogo" not in sys.argv:
        G.rodar(sys.modules[__name__], PZ, sys.argv[1:])
    if "jogo" in sys.argv or not {"cheia", "leve", "trabalho"} & set(sys.argv):
        jogo()
