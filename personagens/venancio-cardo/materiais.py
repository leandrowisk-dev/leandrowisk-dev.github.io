"""Materiais e texturas de Venâncio Cardo (setor Materiais). Ver materiais.md.

Chamado pelo modelo.py logo antes das saídas: `materiais.aplicar_materiais(AQUI)`.

A riqueza está PINTADA NA COR de cada peça (guias/tecnicas-referencia.md, 0 e 0b), num
atlas único por material (T.pintar_pecas):
1. `separar_superficies`: material próprio para cada superfície pintada.
2. `uv_em_metros`: 1 unidade = 1 m em tudo; o pano usa o próprio metro (UV do pano.py).
   Os metros ficam na 2ª camada de UV (`UV_metros`); a 1ª vira o atlas.
3. Pintores (`pinta_*`): desenho em metros do pano (faixa, pesponto, costura, bordado),
   sombra das pregas (`pano_prega` ou, na falta dele, o relevo medido na malha), AO por raio,
   quina clara, avesso escuro. Pensam na cor FINAL; o teto é a cor do material ("portador").
4. Miudezas (chifre, pena, folhas, fita, barba, linho): ladrilho, como antes (T.aplicar).
5. Registra o "assar" do FBX e escreve licencas.md.

Nada aqui depende de número de vértice nem de coordenada fixa: só dos nomes das peças e dos
atributos `pano_*`. Atributo ausente = o desenho que depende dele não aparece.
"""
import contextlib
import json
import math
import pathlib
import sys

import bpy
import numpy as np
from mathutils import Vector

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[1] / "estudio"))
import texturas as T  # noqa: E402

P = "mixamorig:"
PH = "polyhaven"
FORA, AVESSO, PAREDE = 0, 1, 2          # pano_folha (estudio/pano.py)

# Cores FINAIS (sRGB) na luz da referência. Os três panos: preto < carvão frio < cinza quente.
COR = dict(
    preto="#18171C", carvao="#3B3B43", cinza="#66635E", osso="#CBBE9C", osso_apagado="#8F8771", la="#7A7367",
    poeira="#6A645B",                       # carvão puído e poeira da barra: entre a túnica e a lã
    faixa="#7F786A", linha="#A29A86", debrum="#201E23",
    osso_fundo="#5A4E3A", couro="#211A15", couro_gasto="#5A4D3F",
    aco="#8A8C90", correia="#4A352A", linha_couro="#8C7B5E",
    # madeira: fundo do veio, meio-tom, aresta gasta; mão (polida perto da pega) e o lado claro do talho
    madeira="#0B0908", veio="#2E251D", madeira_gasta="#665944", madeira_mao="#2C2019", madeira_talho="#665E4E",
    # coluna do cajado: osso que saiu da madeira (curtido), osso amarelado, fundo de cavidade
    osso_curtido="#6A4F30", osso_amarelo="#B0955C", osso_cavidade="#241A10",
    # linho sujo da haste: fio, encardido e fiapo da beirada
    linho="#5A5347", linho_sujo="#2F271E", linho_fio="#66635E",
    # ferro do cajado e do sino: pele de forja, fio gasto, óxido das frestas (multiplicam metal)
    ferro_forja="#4B4B50", ferro_gasto="#8A8C90", ferro_oxido="#5C361F",
    # luz: núcleo, corpo (a cor da paleta) e beira da brasa
    brasa_nucleo="#EDFFF8", brasa="#3DFFC4", brasa_beira="#0A5F49")

# largura (m) da faixa da beirada de cada peça de pano (os kits trocam)
LARG = {"habito_saia": 0.046, "manga_esquerda": 0.034, "mozeta": 0.036, "capuz": 0.026}

# ---- miudezas em ladrilho: (tipo do gerador, escala do ladrilho em m, opções) ----
TEXTURAS = {
    # None = PINTADO (ver itens_pintados), não ladrilho. As chaves ficam aqui só porque o modelo.py ainda
    # consulta a tabela (setdefault dos avessos e da barra); sem lama e sem `habito__barra`.
    "habito": None,
    "habito__avesso": None,
    "cinza_mortalha__la": None,
    "cinza_mortalha__avesso": None,
    "cinza_mortalha": ("linho", 0.03, dict(
        n=512, biblioteca=(PH, "hessian_230", {"escala_m": 0.27}),
        uso="panos dos pés e faixa do braço (linho limpo, trama aberta)")),
    "tinta_preta__chifre": ("chifre", 0.05, dict(n=512, rug=0.38, uso="tinteiro (chifre polido, estrias)")),
    "tinta_preta__pele": ("pele", 0.04, dict(n=512, rug=0.75, forca=3.0, uso="pontas dos dedos (tinta seca, fosca)")),
    "osso__pergaminho": ("pergaminho", 0.15, dict(n=512, rug=0.82, forca=2.0, uso="folhas do livro")),
    "osso__pena": ("pena", 0.03, dict(n=512, rug=0.6, uso="pena de ganso")),
    "vermelho_rubrica": ("seda", 0.012, dict(n=512, rug=0.5, forca=2.0, uso="fita do livro (seda)")),
}
# Ferro (design, materiais_notas 1): metal claro (#8A8C90, metálico 1) só onde gasta; o resto é
# carepa de forja, ferrugem fina e terra, não metal (ORM B = 0). Fração escura por grupo:
# (rodada v2: o pátio escuro também é metal, ver gerador_ferro; as frações baixaram para refletir)
FERRO = dict(n=1024, alvo={"campainha": 0.45, "ferragens": 0.35, "arame": 0.70},
             uso="campainha, corrente, cantoneiras, fecho, tiras, cravos, argolas, ponteira, arame, aro "
                 "(ferro forjado: pátina escura metálica nos vales, metal claro e polido nas quinas)")
PELES = ("pele", "necrose", "tinta_preta__pele")   # specular 0,35 (F0 2,8%, guia seção 1)
# pano fosco: especular x 0,25 (KHR_materials_specular)
PANOS = ("habito", "habito__avesso", "cinza_mortalha", "osso__tunica", "osso__la",
         "cinza_mortalha__avesso", "cinza_mortalha__corda", "cinza_mortalha__linho", "osso__escapulario", "tinta_preta")
# emissão final: acima de ~1,5 o canal estoura e o verde vira ciano ou branco sem tone mapping
EMISSAO = {"olhos": 2.0, "espectral": 1.0, "espectral__alma": 1.25}


def _variante(base, nome):
    """Cópia exata do material da paleta (mesma cor), como o PR.mat do props.py."""
    m = bpy.data.materials.get(nome)
    if m is None:
        m = bpy.data.materials[base].copy()
        m.name = nome
    m.use_backface_culling = False
    return m


def _slot(ob, mat):
    nomes = [m.name if m else None for m in ob.data.materials]
    if mat.name not in nomes:
        ob.data.materials.append(mat)
        nomes.append(mat.name)
    return nomes.index(mat.name)


def _pecas(ob):
    ids = {nome: int(i) for i, nome in json.loads(ob["pecas"]).items()}
    at = ob.data.attributes["peca"].data
    vals = [0] * len(ob.data.vertices)
    at.foreach_get("value", vals)
    return ids, vals


def _faces_da_peca(ob, nome, mat=None):
    ids, vals = _pecas(ob)
    alvo = ids[nome]
    idx = None if mat is None else [i for i, m in enumerate(ob.data.materials) if m and m.name == mat]
    return [p for p in ob.data.polygons if vals[p.vertices[0]] == alvo
            and (idx is None or p.material_index in idx)]


def _trocar(ob, faces, base, nome):
    """Passa as `faces` para o material `nome` (cor da paleta de `base`)."""
    if not faces:
        return 0
    i = _slot(ob, _variante(base, nome))
    for p in faces:
        p.material_index = i
    return len(faces)


def _nomes_pecas(ob):
    return set(json.loads(ob["pecas"]).values()) if ob.get("pecas") else set()


def separar_superficies():
    """
    Material próprio para cada peça pintada. O nome segue `<cor da paleta>__<superfície>`; a
    cor da paleta é o TETO da pintura (a textura só escurece). Peça escura com desenho claro
    (escapulário preto com faixa cinza-osso, madeira e couro com quina gasta) usa por isso um
    portador mais claro: a cor que se vê é a do atlas.
    """
    roupa, acess, cajado, almas = (bpy.data.objects.get(n) for n in ("roupa", "acessorios", "cajado", "almas"))
    fo = T.attr_np(roupa, "pano_folha")
    fo = np.zeros(len(roupa.data.polygons), np.int32) if fo is None else fo
    tem = _nomes_pecas(roupa)
    rel = {}
    tun = [p for n in ("habito_saia", "manga_esquerda") if n in tem for p in _faces_da_peca(roupa, n, "habito")]
    rel["osso__tunica"] = _trocar(roupa, tun, "osso", "osso__tunica")
    la = [p for n in ("mozeta", "capuz") if n in tem for p in _faces_da_peca(roupa, n, "cinza_mortalha__la")]
    rel["osso__la"] = _trocar(roupa, la, "osso", "osso__la")
    esc = [p for n in ("escapulario_frente", "escapulario_costas") if n in tem
           for p in _faces_da_peca(roupa, n, "tinta_preta") if fo[p.index] != AVESSO]
    rel["osso__escapulario"] = _trocar(roupa, esc, "osso", "osso__escapulario")
    if "cranio_cinto" in _nomes_pecas(acess):
        rel["osso__velho"] = _trocar(acess, _faces_da_peca(acess, "cranio_cinto", "osso"), "osso", "osso__velho")
    for ob in (cajado, acess):
        for velho, novo in (("tinta_preta__madeira", "cinza_mortalha__madeira"),
                            ("tinta_preta__couro", "cinza_mortalha__couro")):
            fs = [p for n in _nomes_pecas(ob) for p in _faces_da_peca(ob, n, velho)]
            if fs:
                rel[novo] = rel.get(novo, 0) + _trocar(ob, fs, "cinza_mortalha", novo)
    arma = bpy.data.objects.get("armadura")
    if arma is not None:                    # couro com pesponto claro: o que tem desenho (carta) de correia
        va = T.attr_np(arma, "carta_a")
        i_c = [i for i, m in enumerate(arma.data.materials) if m and m.name == "couro"]
        fs = [p.index for p in arma.data.polygons if p.material_index in i_c]
        if va is not None and fs:
            _, listas = T.componentes(arma, fs)
            com = [arma.data.polygons[x] for li in listas
                   if np.ptp(va[[v for x in li for v in arma.data.polygons[x].vertices]]) > 1 for x in li]
            rel["osso__correia"] = _trocar(arma, com, "osso", "osso__correia")
    if almas is not None:
        rel["espectral__alma"] = _trocar(almas, list(almas.data.polygons), "espectral", "espectral__alma")
    for ob in (roupa, acess, cajado, almas, arma):      # tira os slots que ficaram sem face
        if ob is not None:
            _limpar_slots(ob)
    return rel


def _limpar_slots(ob):
    usados = sorted({p.material_index for p in ob.data.polygons})
    mats = [ob.data.materials[i] for i in usados]
    novo = {v: k for k, v in enumerate(usados)}
    idx = [novo[p.material_index] for p in ob.data.polygons]
    ob.data.materials.clear()
    for m in mats:
        ob.data.materials.append(m)
    ob.data.polygons.foreach_set("material_index", idx)
    ob.data.update()


def _GOMOS(perimetro_m):
    return 1 if perimetro_m < 0.6 else (2 if perimetro_m < 2.2 else 3)


def uv_em_metros():
    """1 unidade de UV = 1 m. O pano que já vem em metros (pano.py) fica como está, com o tubo
    centrado (o trapézio aberto sai simétrico); sem UV próprio, prisma de 8 lados."""
    dens = {}
    for ob in [o for o in bpy.data.objects if o.type == "MESH" and o.name != "roupa"]:
        nome = ob.name
        if ob.data.uv_layers:
            T.uv_metros(ob)
            dens[nome] = round(T.densidade_uv(ob), 3)
    roupa = bpy.data.objects["roupa"]
    me = roupa.data
    uv0 = np.zeros(len(me.loops) * 2, np.float32)
    me.uv_layers.active.data.foreach_get("uv", uv0)
    uv0 = uv0.reshape(-1, 2)
    st, per = T.attr_np(roupa, "pano_st"), T.attr_np(roupa, "pano_perim")
    pano, resto = [], []
    for p in me.polygons:
        vs, li = list(p.vertices), list(p.loop_indices)
        tem = st is not None and np.abs(st[vs]).max() > 0 and np.ptp(uv0[li], axis=0).max() > 1e-6
        (pano if tem else resto).append(p.index)
    T.uv_mundo(roupa, 1.0, resto)
    # mangas: o prisma gira em volta do braço (T-pose), para o pano correr ao longo dele
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    fora = set(resto)
    for peca, lado in (("manga_esquerda", "Left"), ("manga_direita", "Right")):
        if peca not in _nomes_pecas(roupa):
            continue
        a = arm.data.bones[P + lado + "Arm"].head_local
        b = arm.data.bones[P + lado + "Hand"].head_local
        eixo = (arm.matrix_world.to_3x3() @ (b - a)).normalized()
        fs = [p.index for p in _faces_da_peca(roupa, peca) if p.index in fora]
        if fs:
            T.uv_mundo(roupa, 1.0, fs, eixo=eixo)
    if per is not None:
        uv = me.uv_layers.active.data
        ids, vals = _pecas(roupa)
        vals = np.array(vals)
        gomos = {i: _GOMOS(float(per[vals == i].max())) for i in set(ids.values()) if (vals == i).any()}
        for f in pano:
            p = me.polygons[f]
            li, vs = list(p.loop_indices), list(p.vertices)
            if min(per[v] for v in vs) <= 0:
                continue
            # o tubo aberto é cortado em N gomos (a saia no meio das nesgas), cada um centrado no seu
            # eixo e empilhado: o atlas aproveita o dobro. O salto em V é múltiplo do ladrilho de 27 cm.
            G = gomos[int(vals[vs[0]])]
            s = [uv0[l][0] / per[v] for l, v in zip(li, vs)]
            g = int(np.clip(math.floor(sum(s) / len(s) * G), 0, G - 1))
            for l, v, x in zip(li, vs, s):
                uv[l].uv = ((x - (g + 0.5) / G) * per[v], uv0[l][1] + 2.7 * g)
    dens["roupa"] = round(T.densidade_uv(roupa), 3)
    for ob in bpy.data.objects:
        if ob.type == "MESH" and ob.data.uv_layers:
            T.guardar_uv_metros(ob)
    return dens


UV0 = {}        # objeto -> (cantos, 2): o UV em metros do pano.py, antes de abrir a malha (desenho)


def abrir_pano():
    """
    O UV do pano.py soma os metros coluna por coluna: com pregas, as linhas vizinhas escorregam e a malha
    sai cisalhada (no atlas, o bordado borra de lado). Aqui cada folha de fora é reaberta com distorção
    mínima (unwrap por ângulo, com as costuras onde o UV em metros já separa), volta à escala de 1 m e ao
    fio do pano. O UV antigo fica em UV0, para o desenho em metros.
    """
    ob = bpy.data.objects["roupa"]
    me = ob.data
    fo, st = T.attr_np(ob, "pano_folha"), T.attr_np(ob, "pano_st")
    a = np.zeros(len(me.loops) * 2, np.float32)
    me.uv_layers.active.data.foreach_get("uv", a)
    UV0[ob.name] = a.reshape(-1, 2).copy()
    if fo is None or st is None:
        return 0
    fs = [p.index for p in me.polygons if fo[p.index] == FORA and np.abs(st[list(p.vertices)]).max() > 0]
    if not fs:
        return 0
    sel = np.zeros(len(me.polygons), bool)
    sel[fs] = True
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    me.polygons.foreach_set("select", sel)
    me.edges.foreach_set("select", np.zeros(len(me.edges), bool))
    vs = np.zeros(len(me.vertices), bool)
    vs[[v for f in fs for v in me.polygons[f].vertices]] = True
    me.vertices.foreach_set("select", vs)
    cn = [tuple(n.vector) for n in me.corner_normals]
    # aberta NA POSE DE COSTURA: no descanso (T-pose) a mozeta estica e aperta em volta dos braços, e o
    # debrum e o pesponto borravam ali
    co_d = np.zeros(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co_d)
    arm = ob.find_armature()
    if arm is not None:
        import humano as H
        import pano as PN
        import simular_pano as SP
        H.posar(arm, SP.POSE_COSTURA)
        bpy.context.view_layer.update()
        co_p = PN.coords(ob)
        H.pose_descanso(arm)
        bpy.context.view_layer.update()
        me.vertices.foreach_set("co", co_p.astype(np.float32).ravel())
        me.update()
    costura = np.zeros(len(me.edges), bool)
    me.edges.foreach_get("use_seam", costura)
    bpy.context.scene.tool_settings.use_uv_select_sync = True
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_mode(type="FACE")
    bpy.ops.uv.seams_from_islands(mark_seams=True, mark_sharp=False)
    bpy.ops.uv.unwrap(method="ANGLE_BASED", margin=0.0)
    bpy.ops.object.mode_set(mode="OBJECT")
    me.edges.foreach_set("use_seam", costura)
    me.normals_split_custom_set(cn)
    ob.select_set(False)
    T.uv_metros(ob, fs)
    me.vertices.foreach_set("co", co_d)
    me.update()
    me.normals_split_custom_set(cn)
    # cada ilha gira de volta para o fio do pano (rotação que melhor casa com o UV em metros)
    uv = np.zeros(len(me.loops) * 2, np.float32)
    me.uv_layers.active.data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 2)
    for ilha in T._ilhas(ob, fs):
        li = [x for f in ilha for x in me.polygons[f].loop_indices]
        p, q = uv[li] - uv[li].mean(0), UV0[ob.name][li] - UV0[ob.name][li].mean(0)
        t = math.atan2(float((p[:, 0] * q[:, 1] - p[:, 1] * q[:, 0]).sum()), float((p * q).sum()))
        c_, s_ = math.cos(t), math.sin(t)
        uv[li] = np.stack([p[:, 0] * c_ - p[:, 1] * s_, p[:, 0] * s_ + p[:, 1] * c_], -1)
    # a parede da beirada (3 mm) repete os texels da borda da folha: aberta junto, ela dobrava por cima
    borda = {}
    for f in fs:
        p = me.polygons[f]
        vs_, li_ = list(p.vertices), list(p.loop_indices)
        for k in range(len(vs_)):
            a_, b_ = k - 1, k
            borda[frozenset((vs_[a_], vs_[b_]))] = {vs_[a_]: li_[a_], vs_[b_]: li_[b_]}
    for p in me.polygons:
        if fo[p.index] != PAREDE:
            continue
        vs_, li_ = list(p.vertices), list(p.loop_indices)
        n = len(vs_)
        for k in range(n):
            par = borda.get(frozenset((vs_[k - 1], vs_[k])))
            if par is None:
                continue
            for x in range(n):                            # cada canto copia a ponta mais perto na volta da face
                perto = vs_[k] if (x - k) % n <= (k - 1 - x) % n else vs_[k - 1]
                de = par[vs_[x]] if vs_[x] in par else par[perto]
                uv[li_[x]] = uv[de]
                UV0[ob.name][li_[x]] = UV0[ob.name][de]
            break
    me.uv_layers.active.data.foreach_set("uv", uv.ravel())
    me.update()
    T.guardar_uv_metros(ob)
    return len(fs)


# ==========================================================================
# Pintores
# ==========================================================================
L = T.lin_hex
sd = T.suave_degrau


def _mix(a, b, k):
    return a * (1 - k[:, None]) + b * k[:, None]


def _campos_pano(c):
    """Campos do pano por texel (atributos `pano_*`), por peça. Ausente = None/inf."""
    N = len(c["pos"])
    peca = np.empty(N, object)
    folha = np.zeros(N, np.int32)
    v = {k: {} for k in ("borda", "barra", "st", "per", "prega", "largo", "fino", "m")}
    for i, ob in enumerate(c["objs"]):
        s = c["obj"] == i
        ids, vals = _pecas(ob) if ob.get("pecas") else ({}, [0] * len(ob.data.vertices))
        de = {n: k for k, n in ids.items()}
        peca[s] = np.array([de.get(x) for x in vals], object)[c["tri"][s][:, 0]]
        fo = T.attr_np(ob, "pano_folha")
        if fo is not None:
            folha[s] = fo[c["face"][s]]
        for k, nome in (("borda", "pano_borda"), ("barra", "pano_barra"), ("st", "pano_st"),
                        ("per", "pano_perim"), ("prega", "pano_prega"), ("m", "pano_m")):
            v[k][ob.name] = T.attr_np(ob, nome)
        if v["borda"][ob.name] is not None and "capuz" in ids:
            v["borda"][ob.name] = _so_maior_borda(ob, v["borda"][ob.name], np.array(vals), ids["capuz"])
        lar, _ = T.relevo_vertice(ob, 14)
        fin, comp = T.relevo_vertice(ob, 1)
        v["largo"][ob.name], v["fino"][ob.name] = lar, fin / np.maximum(comp, 1e-5)
    r = {k: (None if all(x is None for x in d.values()) else T.no_texel(c, d)) for k, d in v.items()}
    r["peca"], r["folha"] = peca, folha
    r["uv0"] = c["uvm"].copy()                       # metros do pano.py (o uvm é o da malha reaberta)
    for i, ob in enumerate(c["objs"]):
        if ob.name in UV0:
            q = c["obj"] == i
            r["uv0"][q] = np.einsum("ij,ijk->ik", c["bar"][q], UV0[ob.name][c["loops"][q]])
    for k in ("borda", "barra"):                     # a peça sem o atributo entra com zeros na junção
        if r[k] is None:
            r[k] = np.full(N, 9.0, np.float32)
            continue
        for i, ob in enumerate(c["objs"]):           # texel cujo triângulo inteiro está a 0: não tem borda
            a = v[k][ob.name]
            if a is not None:
                s = np.nonzero(c["obj"] == i)[0]
                r[k][s[a[c["tri"][s]].max(1) <= 0]] = 9.0
    if r["st"] is None:
        r["st"] = np.zeros((N, 2), np.float32)
    else:                                            # emenda do tubo: s vai de 0,99 a 1, não a 0
        for i, ob in enumerate(c["objs"]):
            a = v["st"][ob.name]
            if a is None:
                continue
            sel = c["obj"] == i
            q = a[c["tri"][sel], 0].copy()
            em = np.ptp(q, axis=1) > 0.5
            q[em] = np.where(q[em] < 0.5, q[em] + 1.0, q[em])
            r["st"][sel, 0] = np.mod((q * c["bar"][sel]).sum(1), 1.0 + 1e-6)
    # prega: 0 = vale, 1 = crista. Do Modelador, se a peça tiver; senão, medida no relevo largo
    prega = np.full(N, 1.0, np.float32)
    origem = {}
    for nm in set(peca.tolist()):
        s = peca == nm
        if r["prega"] is not None and np.ptp(r["prega"][s]) > 0.05:
            prega[s], origem[nm] = r["prega"][s], "pano_prega"
        else:
            lar = r["largo"][s]
            A = max(float(np.percentile(np.abs(lar), 90)), 0.004)
            prega[s], origem[nm] = np.clip(0.62 + 0.5 * lar / A, 0, 1), "relevo"
    r["prega"] = prega
    print("[materiais] pregas:", origem)
    return r


def _relevo_folha(ob, vs, escala):
    """Quanto cada vértice de `vs` (a folha de fora de uma peça) fica à frente (+) ou atrás (-) do próprio pano alisado em `escala` metros.
    Só anda pela folha de fora: o relevo_vertice passa pela parede e pelo avesso, e perto da barra a dobra sumia."""
    me = ob.data
    nv = len(me.vertices)
    co, nr = np.zeros(nv * 3, np.float32), np.zeros(nv * 3, np.float32)
    me.vertices.foreach_get("co", co)
    me.vertices.foreach_get("normal", nr)
    co, nr = co.reshape(-1, 3).astype(np.float64), nr.reshape(-1, 3)
    _, un = np.unique(np.round(co, 5), axis=0, return_inverse=True)       # costura: vértices no mesmo lugar são um só
    un = un.ravel()
    e = T._arestas_np(ob)
    e = np.unique(np.sort(un[e[vs[e[:, 0]] & vs[e[:, 1]]]], axis=1), axis=0)
    e = e[e[:, 0] != e[:, 1]]
    n = un.max() + 1
    x0 = np.zeros((n, 3))
    x0[un] = co
    gr = np.bincount(e.ravel(), minlength=n)
    h = float(np.linalg.norm(x0[e[:, 0]] - x0[e[:, 1]], axis=1).mean())
    x = x0.copy()
    for _ in range(max(int(round(2 * (escala / h) ** 2)), 1)):
        s = np.stack([np.bincount(e[:, 0], x[e[:, 1], k], n) + np.bincount(e[:, 1], x[e[:, 0], k], n) for k in range(3)], -1)
        x = np.where(gr[:, None] > 0, 0.5 * x + 0.5 * s / np.maximum(gr, 1)[:, None], x)
    return np.einsum("ij,ij->i", (x0 - x)[un], nr).astype(np.float32)


# peças (ligadas = um pano só, sem emenda) -> (escala larga m, escala fina m, peso do pano_prega, da larga, da fina)
DOBRAS = {("habito_saia",): (0.090, 0.040, 0.55, 0.60, 0.25), ("manga_esquerda",): (0.050, 0.022, 0.35, 0.80, 0.55),
          ("escapulario_frente",): (0.080, 0.035, 0.60, 0.50, 0.25), ("escapulario_costas",): (0.080, 0.035, 0.60, 0.50, 0.25)}


def _dobra(c, f):
    """Dobra por texel, 0 = fundo e 1 = crista: a prega do Modelador + o relevo medido na malha em duas escalas. É forma do próprio pano,
    então continua certa com a saia em movimento. Peça fora de DOBRAS fica em NaN (usa o sombreado antigo)."""
    N = len(c["pos"])
    v, onde = np.full(N, np.nan, np.float32), {}
    for i, ob in enumerate(c["objs"]):
        if not ob.get("pecas"):
            continue
        ids, vals = _pecas(ob)
        vals, fo = np.array(vals), T.attr_np(ob, "pano_folha")
        lv = np.zeros(len(ob.data.loops), np.int32)
        ob.data.loops.foreach_get("vertex_index", lv)
        fora = np.zeros(len(vals), bool)
        fora[lv[np.repeat(fo == FORA, [p.loop_total for p in ob.data.polygons])]] = True
        for nm, (larga, fina, wp, wl, wf) in DOBRAS.items():
            s = (c["obj"] == i) & np.isin(f["peca"].astype(str), nm)
            if not s.any():
                continue
            vs = fora & np.isin(vals, [ids[x] for x in nm if x in ids])
            soma = wp * (2.2 * f["prega"][s] - 1.45)
            for esc, w, piso in ((larga, wl, 0.004), (fina, wf, 0.0015)):
                g = _relevo_folha(ob, vs, esc)
                g = np.clip(g / max(float(np.percentile(np.abs(g[vs]), 80)), piso), -1.8, 1.8)
                soma = soma + w * T.no_texel(c, {o.name: (g if o is ob else np.zeros(len(o.data.vertices), np.float32)) for o in c["objs"]})[s]
            v[s] = 0.5 + 0.5 * np.tanh(1.15 * (soma - np.median(soma) + 0.30))      # metade do pano fica no meio-tom claro, em toda peça
            onde["+".join(nm)] = [round(float(q), 2) for q in np.percentile(v[s], [5, 50, 95])]
    tem = ~np.isnan(v)
    if tem.any():                                                       # tira a faceta da malha: ~5 mm de desfoque dentro da ilha
        img, m = np.zeros(c["mask"].shape, np.float32), c["mask"].copy()
        m[c["mask"]] = tem
        img[m] = v[tem]
        v[tem] = T._borrar_mascara(img, m, 0.005 / c["texel_m"])[m]
    print("[materiais] dobra (p5, p50, p95):", onde)
    return v


def _vinco(c, f, pecas, escala, de=0.004, ate=0.016):
    """0–1: quanto o pano afunda em relação a ele mesmo alisado em `escala` m (de `de` a `ate` metros)."""
    v = np.zeros(len(c["pos"]), np.float32)
    for i, ob in enumerate(c["objs"]):
        ids, vals = _pecas(ob) if ob.get("pecas") else ({}, [])
        s = (c["obj"] == i) & np.isin(f["peca"].astype(str), pecas)
        if not s.any():
            continue
        fo = T.attr_np(ob, "pano_folha")
        lv = np.zeros(len(ob.data.loops), np.int32)
        ob.data.loops.foreach_get("vertex_index", lv)
        fora = np.zeros(len(ob.data.vertices), bool)
        fora[lv[np.repeat(fo == FORA, [p.loop_total for p in ob.data.polygons])]] = True
        g = _relevo_folha(ob, fora & np.isin(vals, [ids[x] for x in pecas if x in ids]), escala)
        v[s] = sd(de, ate, -T.no_texel(c, {o.name: (g if o is ob else np.zeros(len(o.data.vertices), np.float32)) for o in c["objs"]})[s])
        img, m = np.zeros(c["mask"].shape, np.float32), c["mask"].copy()
        m[c["mask"]] = s
        img[m] = v[s]
        v[s] = T._borrar_mascara(img, m, 0.008 / c["texel_m"])[m]
    return v


# contraste gravado na dobra: (fator no fundo, fator na crista, matiz do fundo, matiz da crista). A média do pano não muda (_pano);
# NIVEL acerta o que sobra na imagem (a parte à vista não é a média do atlas): medido no render, cada pano a menos de 5% do que era
NIVEL = {"habito_saia": 0.89}       # pela primeira peça do grupo de DOBRAS
CONTRASTE = {"tunica": (0.24, 1.75, (0.86, 0.94, 1.20), (1.04, 1.00, 0.91)),
             "preto": (0.45, 1.70, (0.92, 0.95, 1.12), (1.04, 1.00, 0.93))}


def _pano(c, f, base, tipo="tafeta", fio=0.0018, forca=0.16, prega=0.34, ao_min=0.25, dobra=None):
    """Cor do pano liso: trama fio a fio, prega na cor, AO por raio, crista e quina mais claras.
    Devolve cor, fator (para as faixas herdarem a sombra) e o relevo da trama em mm.
    `dobra` = chave de CONTRASTE: o fundo de cada dobra fica escuro e frio, a crista clara e quente, com a mesma média de antes."""
    pos = c["pos"]
    fino = 0.5 * T.ruido3(pos, 1 / 140, 31, 1) + 0.5 * T.ruido3(pos, 1 / 330, 32, 1)
    tom, alt = T.trama_fios(c["uvm"][:, 0], c["uvm"][:, 1], c["texel_m"], fio, tipo)
    t = 1 + forca * np.clip(tom, -1.6, 1.6)
    if c["lad"]:
        t = t * (1 + 0.05 * np.clip(T.amostrar(c["lad"], c["uvm"], c["texel_m"]), -2.2, 2.2))
    k = t * (0.92 + 0.08 * sd(0.2, 0.8, fino))
    kd = (1 - prega * (1 - f["prega"])) * (1 + 0.10 * sd(0.72, 1.0, f["prega"]))
    tinta, suave = np.ones((len(k), 3), np.float32), np.ones(len(k), np.float32)
    v = _dobra(c, f) if dobra else np.full(len(k), np.nan)
    f["dobra"] = v
    if dobra:
        baixo, alto, frio, quente = CONTRASTE[dobra]
        for nm in DOBRAS:
            s = np.isin(f["peca"].astype(str), nm) & ~np.isnan(v)
            if not s.any():
                continue
            novo = np.exp(np.log(baixo) + (np.log(alto) - np.log(baixo)) * v[s])
            novo = novo * float(kd[s].mean() / novo.mean()) * NIVEL.get(nm[0], 1.0)
            suave[s] = (novo / kd[s]) ** -0.45                          # a faixa clara da beirada herda só parte da dobra
            kd[s] = novo
            t_ = np.array(frio, np.float32)[None] * (1 - v[s][:, None]) + np.array(quente, np.float32)[None] * v[s][:, None]
            tinta[s] = t_ / (t_ @ np.array([0.2126, 0.7152, 0.0722], np.float32))[:, None]
    k = k * kd
    k = k * (1 + 0.35 * np.clip(f["fino"], -0.35, 0.5))
    k = k * (ao_min + (1 - ao_min) * np.clip(c["ao"] / 0.92, 0, 1) ** 1.15)
    return base[None, :] * tinta * k[:, None], k * suave, 0.22 * alt


def _faixa(cor, k, d, largura, tom):
    """Faixa costurada (debrum): outra cor até `largura` da beirada e sombra de 4 mm na costura."""
    v = 1 - sd(largura - 0.0015, largura + 0.0015, d)
    cor = _mix(cor, L(tom)[None, :] * k[:, None], v)
    return cor * (1 - 0.35 * (1 - sd(0.0, 0.004, np.abs(d - largura))))[:, None], v


def _pesponto(cor, d, onde, ao_longo, tom, k, largura=0.0011, por_m=90, cheio=0.62):
    """Pesponto tracejado a `onde` m da beirada, com linha de tom próprio e furo escuro."""
    m = 1 - sd(largura * 0.6, largura * 1.6, np.abs(d - onde))
    fr = np.mod(ao_longo * por_m, 1.0)
    cor = cor * (1 - 0.25 * (1 - sd(0.0, 0.004, np.abs(d - onde))))[:, None]
    return _mix(cor, L(tom)[None, :] * k[:, None], m * (fr < cheio))


def _costura(cor, h, d, forca=0.40, mm=0.0022):
    """Costura fechada: vinco de ~2 mm a −40% e o pano puxado em volta (±9 mm) um pouco mais escuro."""
    cor = cor * (1 - forca * (1 - sd(0.0, mm, d)))[:, None] * (1 - 0.13 * (1 - sd(0.002, 0.009, d)))[:, None]
    # as duas margens assentadas a ferro pegam luz
    cor = cor * (1 + 0.10 * np.exp(-((d - 0.0085) / 0.003) ** 2))[:, None]
    return cor, h - 0.35 * np.exp(-(d / 0.0025) ** 2)


def _s_de_tras(c, f, s):
    """s (0–1) do meio das costas de um tubo de pano: os texels a menos de 4° de +Y em volta do eixo."""
    q = c["pos"][s]
    x, y = q[:, 0] - np.median(q[:, 0]), q[:, 1] - np.median(q[:, 1])
    tras = np.abs(np.arctan2(x, y)) < math.radians(4)
    return float(np.median(f["st"][s][tras, 0])) if tras.any() else 0.5


def _dist_s(f, s, alvo):
    d = np.abs(f["st"][s, 0] - alvo)
    return np.minimum(d, 1 - d) * f["per"][s]


def _barra_pano(f, s, no_fim=True, fecha=True):
    """Distância (m) até a barra (t = 1, ou t = 0 com `no_fim` falso) medida NO PANO (coluna de cima a baixo). Nos
    cortes a faixa segue reta e termina no rasgo, em vez de dar a volta nele."""
    st, y = f["st"][s], f["m"][s, 1]
    n = 96
    i = np.clip((st[:, 0] * n).astype(int), 0, n - 1)
    fim = np.full(n, np.nan)
    for k in range(n):
        q = i == k
        if q.sum() > 3:
            fim[k] = y[q].max() if no_fim else y[q].min()
    bom = np.nonzero(~np.isnan(fim))[0]
    if not len(bom):
        return f["borda"][s]
    if fecha:                                       # tubo: a coluna 0 é vizinha da última
        fim = np.interp(np.arange(-n, 2 * n), np.concatenate([bom - n, bom, bom + n]), np.tile(fim[bom], 3))
    else:
        fim = np.interp(np.arange(-n, 2 * n), bom, fim[bom])
    fim = np.convolve(fim, np.ones(5) / 5, "same")
    return np.maximum(np.abs(np.interp(st[:, 0] * n - 0.5, np.arange(-n, 2 * n), fim) - y), 0)


def _so_maior_borda(ob, borda, ids_vals, alvo):
    """Distância só até a MAIOR beirada ligada da peça (a boca do capuz): se o `pano_borda` marcar também
    um pedaço da junção com a mozeta, a faixa não aparece solta no pescoço."""
    zero = (ids_vals == alvo) & (borda < 1e-4)
    e = T._arestas_np(ob)
    e = e[zero[e[:, 0]] & zero[e[:, 1]]]
    if not len(e):
        return borda
    lab = np.arange(len(borda))
    while True:
        m = np.minimum(lab[e[:, 0]], lab[e[:, 1]])
        novo = lab.copy()
        np.minimum.at(novo, e[:, 0], m)
        np.minimum.at(novo, e[:, 1], m)
        if (novo == lab).all():
            break
        lab = novo
    co = np.zeros(len(borda) * 3, np.float32)
    ob.data.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    comp = {}
    for k in np.unique(lab[e[:, 0]]):
        s = lab[e[:, 0]] == k
        comp[k] = float(np.linalg.norm(co[e[s, 0]] - co[e[s, 1]], axis=1).sum())
    maior = max(comp, key=comp.get)
    e = e[lab[e[:, 0]] == maior]
    A, AB = co[e[:, 0]], co[e[:, 1]] - co[e[:, 0]]
    L2 = np.maximum((AB * AB).sum(1), 1e-12)
    out = borda.copy()
    idx = np.nonzero(ids_vals == alvo)[0]
    for i0 in range(0, len(idx), 512):
        q = co[idx[i0:i0 + 512], None, :]
        t = np.clip(((q - A) * AB).sum(2) / L2, 0, 1)
        out[idx[i0:i0 + 512]] = np.linalg.norm(q - A - t[..., None] * AB, axis=2).min(1)
    return out


def _ao_longo(f, s):
    """Metros ao longo da barra (para o traço do pesponto)."""
    return f["st"][s, 0] * float(f["per"][s].max())


def pinta_tunica(c):
    """Saia, tronco, mangas e meias: carvão frio. Barra da saia e boca da manga pendente com faixa
    cinza-osso entre dois vivos pretos e pesponto (a faixa que se lê a 4 m)."""
    f = _campos_pano(c)
    cor, k, h = _pano(c, f, L(COR["carvao"]), "sarja", 0.0017, 0.24, dobra="tunica")
    # lã gasta onde a crista roça, e poeira seca subindo ~25 cm da barra: tons do próprio pano, sem lama
    pos, crista = c["pos"], np.where(np.isnan(f["dobra"]), 0, sd(0.70, 0.97, np.nan_to_num(f["dobra"])))
    m1, m2 = T.ruido3(pos, 0.045, 41, 3), T.ruido3(pos, 0.009, 42, 2)
    puido = 0.16 * crista * sd(0.30, 0.75, 0.75 * m1 + 0.25 * m2)
    s = (f["peca"] == "habito_saia") & (f["folha"] != AVESSO)
    if s.any():
        alto = np.clip(pos[s, 2] - np.percentile(pos[s, 2], 0.5), 0, None)
        puido[s] = np.clip(puido[s] + 0.24 * np.exp(-(alto / 0.13) ** 1.5) * (0.35 + 0.65 * crista[s]) * sd(0.15, 0.80, 0.75 * m1[s] + 0.25 * m2[s]), 0, 0.5)
    cor = _mix(cor, L(COR["poeira"])[None, :] * k[:, None], puido.astype(np.float32))
    for peca, larg in ((n_, LARG[n_]) for n_ in ("habito_saia", "manga_esquerda")):
        s = (f["peca"] == peca) & (f["folha"] != AVESSO)
        if not s.any():
            continue
        q, kk, hh = cor[s], k[s], h[s]
        tubo = f["per"] is not None and f["m"] is not None and f["per"][s].max() > 0
        d = _barra_pano(f, s) if tubo else np.minimum(f["borda"][s], f["barra"][s])
        if tubo and peca == "habito_saia":
            tras = _s_de_tras(c, f, s)
            q, hh = _costura(q, hh, _dist_s(f, s, tras), 0.45, 0.0026)
            for ds in (0.17, -0.17, 0.33, -0.33):                   # nesgas do godê
                q, hh = _costura(q, hh, _dist_s(f, s, (tras + ds) % 1.0), 0.30, 0.0020)
        ao_longo = _ao_longo(f, s) if tubo else f["uv0"][s, 0]
        ini = 0.007                                                  # vivo preto na beirada
        q, v = _faixa(q, kk, d, larg, COR["faixa"])
        q = _mix(q, L(COR["preto"])[None, :] * kk[:, None], 1 - sd(ini - 0.0012, ini + 0.0012, d))
        for onde in (ini + 0.006, larg - 0.006):
            q = _pesponto(q, d, onde, ao_longo, COR["preto"], kk)
        # vivos pretos: um colado na faixa, outro solto acima
        for onde, meia in ((larg + 0.004, 0.0036), (larg + 0.018, 0.0020)):
            q = _mix(q, L(COR["preto"])[None, :] * kk[:, None], 1 - sd(meia - 0.0008, meia + 0.0008, np.abs(d - onde)))
        hh = hh + 0.5 * v - 0.3 * np.exp(-((d - larg) / 0.0015) ** 2)
        cor[s], h[s] = q, hh
    return dict(cor=cor, rug=0.96, h=h)


def pinta_la(c):
    """Capuz e mozeta: cinza-osso quente e claro; debrum quase preto com pesponto claro e
    costura do meio (plano de simetria da peça)."""
    f = _campos_pano(c)
    cor, k, h = _pano(c, f, L(COR["la"]), forca=0.15, prega=0.34, ao_min=0.5)
    # vinco largo de verdade (raiz do pescoço, encontro com o capuz): sombra fraca, só onde a malha afunda. Esticada até a amplitude
    # cheia, como na saia, ela virava mancha solta no pano quase liso
    vinco = _vinco(c, f, ("mozeta", "capuz"), 0.080)
    x = 1 - 0.24 * vinco
    cor, k = cor * x[:, None] * (1 + vinco[:, None] * (np.array([0.99, 0.995, 1.04], np.float32) - 1)[None]), k * x
    todas = c["pos"][f["folha"] != AVESSO]
    xc = 0.5 * (todas[:, 0].min() + todas[:, 0].max())
    for peca, larg in ((n_, LARG[n_]) for n_ in ("mozeta", "capuz")):
        s = (f["peca"] == peca) & (f["folha"] != AVESSO)
        if not s.any():
            continue
        q, kk, hh = cor[s], k[s], h[s]
        d, pos = f["borda"][s], c["pos"][s]
        # costura do meio: o capuz inteiro; na mozeta só a metade de trás
        u = f["uv0"][s, 0]
        dm = np.abs(u) if u.min() < -0.1 and u.max() > 0.1 else np.abs(pos[:, 0] - xc)    # u = 0 é o meio das costas
        if peca == "mozeta":
            dm = np.where(pos[:, 1] > np.median(pos[:, 1]), dm, 9.0)
        corre = f["uv0"][s, 1]
        if peca == "capuz":
            # o u = 0 morre no alto da cabeça (polo do UV): dali até o debrum da testa a costura segue o plano do meio
            eixo = (np.abs(u) < 0.003) & (pos[:, 2] > np.percentile(pos[:, 2], 90))
            if eixo.any():
                y_fim, z_fim, x_fim = pos[eixo, 1].min(), pos[eixo, 2].max(), np.median(pos[eixo, 0])
                frente = (pos[:, 1] < y_fim + 0.030) & (pos[:, 2] > z_fim - 0.10)
                dm = np.where(frente, np.abs(pos[:, 0] - x_fim), dm)
                corre = np.where(frente, pos[:, 1], corre)
        q, hh = _costura(q, hh, dm, 0.45, 0.0024)
        q = _pesponto(q, dm, 0.008, corre, COR["carvao"], kk)
        if peca == "mozeta":
            ao_longo = u
        else:
            # a faixa acaba onde a boca acaba: abaixo do ponto mais baixo da beirada é o peito da mozeta
            beira = d < 0.003
            if beira.any():
                # e perto do queixo, onde o pano fecha, ela afina até sumir (cortada reta, sobrava um dente)
                afina = np.clip((pos[:, 2] - pos[beira, 2].min() - 0.012) / 0.055, 0, 1)
                afina = afina * afina * (3 - 2 * afina)
                d = np.where(afina < 0.05, 9.0, d / np.maximum(afina, 0.05))
            cz = np.median(pos, axis=0)
            ao_longo = np.arctan2(pos[:, 0] - cz[0], pos[:, 2] - cz[2]) * 0.12
        q, v = _faixa(q, kk, d, larg, COR["debrum"])
        q = _pesponto(q, d, larg - 0.007, ao_longo, COR["linha"], kk)
        q = _pesponto(q, d, larg + 0.007, ao_longo, COR["carvao"], kk)
        q = _mix(q, L(COR["carvao"])[None, :] * kk[:, None], 0.6 * (1 - sd(0.001, 0.004, d)))
        cor[s], h[s] = q, hh + 0.5 * v
    return dict(cor=cor, rug=0.96, h=h)


# Bordado do escapulário: uma lápide por nicho e um traço por irmão enterrado (roteiro: 41).
LAPIDES = {"escapulario_frente": (7, 3), "escapulario_costas": (5, 4)}   # 7 x 3 + 5 x 4 = 41


def _regua_rodape(U, P, fora, d, d_barra):
    """Régua do rodapé, reta para quem olha o painel. As dobras ondulam a UV e a coluna `st`, então: a altura sai da posição no mundo (a barra
    pendurada é reta), corrigida pela inclinação do pano; o X é medido numa seção na altura das lápides, contínuo de
    lado a lado (parte no pano, parte na vista). Devolve Y e X (m), a altura seguindo a barra e a distância à beirada lateral mais próxima (retas ajustadas na UV)."""
    b = fora & (d < 0.004) & (d_barra < 0.015)
    lx, ly = np.median(P[fora & (d_barra < 0.12)], axis=0)[:2]
    larg = np.ptp(P[b, 0])
    meio = b & (np.abs(P[:, 0] - lx) < 0.36 * larg)
    a, z0 = np.polyfit(P[meio, 0], P[meio, 2], 1)                   # barra média (pode pender de lado)
    alt_m = P[:, 2] - (a * P[:, 0] + z0)
    # metros de pano por metro de altura
    zona = fora & (alt_m > 0.02) & (alt_m < 0.14)
    e1 = np.linalg.svd(U[meio] - U[meio].mean(0), full_matrices=False)[2][0]
    e2 = np.array([-e1[1], e1[0]])
    if ((U[fora].mean(0) - U[meio].mean(0)) @ e2) < 0:
        e2 = -e2
    ux, uy = (U - U[meio].mean(0)) @ e1, (U - U[meio].mean(0)) @ e2
    Y = alt_m * float(np.clip(np.polyfit(alt_m[zona], uy[zona], 1)[0], 1.0, 1.3))
    # X: comprimento de arco da seção média, em função do x do mundo
    n = 60
    xs = np.linspace(P[zona, 0].min(), P[zona, 0].max(), n + 1)
    xs = 0.5 * (xs[1:] + xs[:-1])
    h = xs[1] - xs[0]
    ys = np.array([np.median(P[q, 1]) if (q := zona & (np.abs(P[:, 0] - x) < h)).sum() > 3 else np.nan for x in xs])
    ok = ~np.isnan(ys)
    ys = np.interp(xs, xs[ok], ys[ok])
    ys = np.convolve(np.pad(ys, 3, mode="edge"), np.ones(7) / 7, "valid")
    # nem só pano, nem só vista: a beirada das costas vira para dentro e, medida só no pano, a última lápide sumia de lado
    arco = 0.35 * np.concatenate([[0], np.cumsum(np.hypot(np.diff(xs), np.diff(ys)))]) + 0.65 * (xs - xs[0])
    X = np.interp(P[:, 0], xs, arco) + (P[:, 0] - np.clip(P[:, 0], xs[0], xs[-1]))
    # a moldura acompanha a barra de verdade; quem fica reto são as lápides
    xo = np.linspace(P[meio, 0].min(), P[meio, 0].max(), 40)
    onda = np.array([np.median(Y[meio & (np.abs(P[:, 0] - x) < 0.006)]) for x in xo])
    onda = np.convolve(np.pad(onda, 3, mode="edge"), np.ones(7) / 7, "valid")
    segue = Y - np.interp(P[:, 0], xo, onda) * (1 - sd(0.020, 0.044, Y))
    # laterais: retas ajustadas na UV entre 7 e 20 cm da barra, acima do canto redondo
    hs = np.arange(0.07, 0.20, 0.005)
    faixa = [ux[fora & (np.abs(uy - y) < 0.0025)] for y in hs]
    (bl, al), (br, ar) = np.polyfit(hs, [q.min() for q in faixa], 1), np.polyfit(hs, [q.max() for q in faixa], 1)
    lados = []
    for reta in ((ux - al - bl * uy) / math.hypot(1, bl), (ar + br * uy - ux) / math.hypot(1, br)):
        q = fora & (Y > 0.10) & (Y < 0.18) & (np.abs(reta - 0.0335) < 0.004)
        lados.append(reta - np.median((reta - d)[q]))                # emenda sem degrau com a moldura de cima, que vem da beirada
    lados = np.minimum(*lados)
    return Y, X, segue, lados


def pinta_escapulario(c):
    f = _campos_pano(c)
    cor, k, h = _pano(c, f, L(COR["preto"]), fio=0.0015, forca=0.26, prega=0.30, dobra="preto")
    fio = L(COR["osso_apagado"]) * np.array([1.0, 1.0, 1.02], np.float32)
    for peca, (nichos, tracos) in LAPIDES.items():
        s = f["peca"] == peca
        if not s.any():
            continue
        q, kk, hh = cor[s], k[s], h[s]
        u, v, d, st, z = c["uvm"][s, 0], c["uvm"][s, 1], f["borda"][s], f["st"][s], c["pos"][s][:, 2]
        # barra = a ponta de t mais baixa no mundo; largura da linha por t
        i_baixo = np.argsort(z)[: max(20, len(z) // 200)]
        d_barra = _barra_pano(f, s, bool(np.median(st[i_baixo, 1]) > np.median(st[:, 1])), False)
        # x = metros ao longo da barra, medidos na dobra do pano (a prega não aperta o desenho)
        perto = (d_barra > 0.03) & (d_barra < 0.09) & (f["folha"][s] == FORA)
        n = 48
        col = np.clip((st[:, 0] * n).astype(int), 0, n - 1)
        tem = [k for k in range(n) if (perto & (col == k)).sum() > 5]
        meio = np.array([c["pos"][s][perto & (col == k)].mean(0) for k in tem])
        arco = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(meio, axis=0), axis=1))])
        sc = (np.array(tem) + 0.5) / n
        arco = arco / (sc[-1] - sc[0])                                # as meias colunas das pontas
        W = float(arco[-1])
        x = np.interp(st[:, 0], sc, arco) + (st[:, 0] - np.clip(st[:, 0], sc[0], sc[-1])) * W
        x = x - np.interp(0.5, sc, arco)                              # 0 = eixo do painel
        linha = lambda dist, meia: 1 - sd(meia - 0.0008, meia + 0.0008, np.abs(dist))    # noqa: E731
        fk = 0.55 + 0.45 * kk
        fora = f["folha"][s] == FORA
        Y, X, segue, lados = _regua_rodape(c["uvm"][s].astype(np.float64), c["pos"][s].astype(np.float64), fora, d, d_barra)
        perto = 1 - sd(0.10, 0.16, Y)                                 # junto da barra a moldura é um retângulo; acima, a beirada
        canto = 0.045 - np.hypot(np.maximum(0.045 - lados, 0), np.maximum(0.045 - segue, 0))      # canto arredondado, como o do pano
        d = (d * (1 - perto) + np.where(canto < 0.045, canto, np.minimum(lados, segue)) * perto).astype(np.float32)
        # faixa dupla: fio largo a 2,2 cm e fio fino a 3,3 cm da beirada (contorno inteiro)
        m = np.maximum(linha(d - 0.021, 0.0052), linha(d - 0.0335, 0.0016))
        # rodapé: nichos em arco (lápides) com os traços, entre duas linhas
        y0, alt = 0.046, 0.052
        # as lápides cabem entre os fios finos, com a mesma folga dos dois lados (medida no ponto mais apertado)
        beira = fora & (Y > y0) & (Y < y0 + alt) & (np.abs(lados - 0.0335 - 0.0016) < 0.0008)
        eixo = np.median(X[fora & (Y > y0) & (Y < y0 + alt)])
        x0, x1 = np.percentile(X[beira & (X < eixo)], 98), np.percentile(X[beira & (X > eixo)], 2)
        util, xr = x1 - x0 - 2 * 0.003, X - 0.5 * (x0 + x1)
        passo = util / nichos
        print(f"[materiais] rodapé {peca}: {nichos} x {tracos} traços, passo {passo * 1000:.1f} mm, folga {(3 + passo * 500 - min(passo * 0.36, 0.019) * 1000):.1f} mm")
        i = np.floor((xr + util / 2) / passo)
        dentro = (i >= 0) & (i < nichos) & (Y < 0.2)
        xx = (xr + util / 2) - (i + 0.5) * passo                     # centrado no nicho
        yy = Y - y0
        r = min(passo * 0.36, 0.019)
        corpo = np.where(yy < alt - r, np.abs(xx) - r, np.hypot(xx, yy - (alt - r)) - r)
        arco = np.maximum(corpo, -yy)                                 # < 0 dentro da lápide
        bord = linha(arco, 0.0014)
        esp = min(0.0062, r * 1.25 / tracos)
        for j in range(tracos):
            cx = (j - (tracos - 1) / 2) * esp
            bord = np.maximum(bord, linha(xx - cx, 0.0012) * (yy > 0.009) * (yy < alt - r * 1.05))
        bord = bord * dentro
        bord = np.maximum(bord, linha(Y - y0 - alt - 0.012, 0.0015) * (lados > 0.0335))
        sombra = 1 - 0.35 * (1 - sd(0.0, 0.004, np.abs(np.minimum(np.abs(np.abs(d - 0.021) - 0.0052), np.abs(d - 0.0335)))))
        q = q * sombra[:, None]
        # ponto de bordado: fio torcido de ~3 mm, um pouco irregular
        torc = 0.86 + 0.14 * np.sin((u + v) * 2 * math.pi / 0.0032)
        m = np.maximum(m, bord * 0.92)
        q = _mix(q, fio[None, :] * (fk * torc)[:, None], m)
        if peca == "escapulario_costas":                              # costura do meio (some sob as vértebras)
            livre = 1.0 * (Y > y0 + alt + 0.014)
            q, hh = _costura(q, hh, np.where(livre > 0, np.abs(x), 9.0))
        cor[s], h[s] = q, hh + 0.35 * m
    s = (f["borda"] < 0.004) & (f["folha"] != AVESSO)                 # quina da beirada, gasta de leve
    cor[s] *= 1.5
    return dict(cor=cor, rug=0.96, h=h)


def pinta_avesso(fator, fundo=0.0):
    """Lado de dentro: x `fator`, mais escuro ainda para dentro (AO). `fundo` = AO² (boca do capuz)."""
    def f_(c):
        b = L("#%02X%02X%02X" % tuple(int(round(float(x) * 255)) for x in T.srgb(c["pal"])))
        ao = np.clip(c["ao"], 0, 1)
        t = 1 + 0.05 * np.clip(T.amostrar(c["lad"], c["uvm"], c["texel_m"]), -2, 2)
        k = fator * t * (0.35 + 0.65 * ao) * (1 - fundo * (1 - ao))
        return dict(cor=b[None, :] * k[:, None], rug=0.97)
    return f_


def pinta_corda(c):
    f = _campos_pano(c)
    t = T.amostrar(c["lad"], c["uvm"], c["texel_m"])
    vale = np.clip(0.5 + 1.6 * f["fino"], 0, 1)                      # entre as pernas torcidas
    k = (0.42 + 0.58 * vale) * (0.25 + 0.75 * c["ao"]) * (1 + 0.10 * np.clip(t, -2, 2)) * 1.12
    return dict(cor=L(COR["cinza"])[None, :] * np.array([1.0, 0.97, 0.88], np.float32) * k[:, None], rug=0.95)


def _quina(c, mat, alcance, angulo=30.0):
    """1 na aresta viva, 0 a `alcance` m dela (com ruído que quebra a linha)."""
    from scipy.spatial import cKDTree
    out = np.zeros(len(c["pos"]), np.float32)
    for i, ob in enumerate(c["objs"]):
        s = c["obj"] == i
        idx = {j for j, m in enumerate(ob.data.materials) if m and m.name == mat}
        fs = [p.index for p in ob.data.polygons if p.material_index in idx]
        pts = T.arestas_vivas(ob, fs, angulo, 0.001)
        if not pts or not s.any():
            continue
        d = cKDTree(np.array(pts, np.float32)).query(c["pos"][s], distance_upper_bound=0.05)[0].clip(0, 0.05)
        out[s] = np.exp(-(d / alcance) ** 1.3)
    r = T.ruido3(c["pos"], 0.012, 61, 3)
    return np.clip(out * (0.35 + 1.3 * r), 0, 1)


# ---- cajado: posição de desenho por texel (atributos caj_* do cajado.py) ----
def _caj(c):
    """Campos `caj_*` por texel: p (mm de desenho), c (m, na própria peça), l (ao longo), v (que peça é; 0 =
    não é do cajado). O desenho sai das MESMAS fórmulas da forma, e não de coordenada fixa."""
    def ler(ob, nome, k):
        at = ob.data.attributes.get(nome)
        if at is None:
            return None
        a = np.zeros(len(at.data) * k, np.float32)
        at.data.foreach_get("value" if k == 1 else "vector", a)
        return a.reshape(-1, k)
    out = {}
    for ch, nome, k in (("p", "caj_p", 3), ("c", "caj_c", 3), ("l", "caj_l", 2), ("v", "caj_v", 1)):
        d = {ob.name: ler(ob, nome, k) for ob in c["objs"]}
        out[ch] = np.zeros((len(c["pos"]), k), np.float32) if all(x is None for x in d.values()) else T.no_texel(c, d)
    out["p"] = out["p"] * 1000
    out["v"] = np.rint(out["v"][:, 0]).astype(int)
    return out


def _perto_de(c, trechos, maximo=0.05):
    """Distância (m) de cada texel às faces dos materiais cujo nome acaba em `trechos` (contato: raiz no osso)."""
    from scipy.spatial import cKDTree
    pts = []
    rg = np.random.default_rng(7)
    for ob in c["objs"]:
        idx = {j for j, m in enumerate(ob.data.materials) if m and m.name.endswith(trechos)}
        me = ob.data
        me.calc_loop_triangles()
        cod = T.attr_np(ob, "caj_v")
        co = np.array([ob.matrix_world @ v.co for v in me.vertices], np.float32)
        tr = np.array([t.vertices[:] for t in me.loop_triangles
                       if t.material_index in idx and (cod is None or round(cod[t.vertices[0]]) != 43)], np.int64)   # 43: tutano
        if not len(tr):
            continue
        A, B, C_ = co[tr[:, 0]], co[tr[:, 1]], co[tr[:, 2]]
        n = np.clip(np.linalg.norm(np.cross(B - A, C_ - A), axis=1) / 2 / 2.5e-6, 3, 4000).astype(int)
        k = np.repeat(np.arange(len(tr)), n)
        u, v = rg.random((2, len(k), 1)).astype(np.float32)
        fl = (u + v) > 1
        u, v = np.where(fl, 1 - u, u), np.where(fl, 1 - v, v)
        pts.append(A[k] + (B[k] - A[k]) * u + (C_[k] - A[k]) * v)
    if not pts:
        return np.full(len(c["pos"]), maximo, np.float32)
    return cKDTree(np.vstack(pts)).query(c["pos"], distance_upper_bound=maximo)[0].clip(0, maximo).astype(np.float32)


def _fosco(c, nivel=0.25):
    """Especular do material sendo pintado (0,5 = 4% de reflexo): carvão e fresta não podem brilhar em cinza."""
    _bsdf(c["mat"]).inputs["Specular IOR Level"].default_value = nivel


def _acender(c, forca):
    """Liga a emissão do material que está sendo pintado (o mapa de emissão diz onde)."""
    _bsdf(c["mat"]).inputs["Emission Strength"].default_value = forca


def _rampa(t, *cores):
    """Tom 0–1 pela lista [(posição, cor)], em linear."""
    x = np.array([p for p, _ in cores], np.float32)
    y = np.stack([L(h) for _, h in cores])
    return np.stack([np.interp(t, x, y[:, k]) for k in range(3)], -1).astype(np.float32)


def _fibra(q, s, semente=51):
    """Veio, fibra fina e racha de seca em volta de um eixo: `q` (m) = ponto na seção, `s` (m) ao longo."""
    p = lambda k: np.concatenate([q[:, :2], (q[:, 2] + s * k)[:, None]], 1).astype(np.float32)       # noqa: E731
    largo = T.ruido3(p(0.05), 0.0070, semente, 2)
    linha = np.abs(np.mod(largo * 5.0 + 0.5 * T.ruido3(p(0.05), 0.0030, semente + 4, 2), 1.0) - 0.5) * 2      # anéis cortados ao comprido
    veio = 0.30 * largo + 0.42 * linha + 0.28 * T.ruido3(p(0.045), 0.0030, semente + 5, 2)
    fibra = T.ruido3(p(0.035), 0.0013, semente + 1, 2)
    racha = (1 - sd(0.0, 0.035, np.abs(T.ruido3(p(0.09), 0.0105, semente + 2, 2) - 0.5))) * sd(0.42, 0.58, T.ruido3(p(0.5), 0.030, semente + 3, 2))
    return veio, fibra, racha


def _madeira_haste(c, cj, sel, tom, h, cor2):
    """Haste: o veio segue a fase torcida da forma, o relevo da madeira densa desce para a textura, e os nós,
    os anéis e os talhos entram no lugar exato. Muda tom, h e cor2 (camada por cima) nos texels `sel`."""
    import cajado as CJ
    from scipy import ndimage as ndi
    x, y, z = cj["p"][sel].T
    pos_s = cj["p"][sel] / 1000
    tr = CJ.Tronco()
    zc = np.clip(z, 66, 1800)
    dx, dy = x - tr.cx(zc), y - tr.cy(zc)
    A = np.arctan2(dy, dx)
    F = CJ._fase(z, A)
    q = np.stack([0.020 * np.cos(F), 0.020 * np.sin(F), np.zeros_like(F)], -1)
    veio, fibra, racha = _fibra(q, z / 1000)
    zd = np.arange(62.0, 1801.0, 3.0)
    R = CJ.raio_haste(zd)
    k = R - ndi.gaussian_filter(R, (3.0, 3.0), mode=("nearest", "wrap"))
    ij = [(z - 62) / 3.0, (A / (2 * math.pi) * R.shape[1]) % R.shape[1]]
    em = lambda a: ndi.map_coordinates(a, ij, order=1, mode="grid-wrap")                              # noqa: E731
    k, alto = em(k), em(R)
    fundo, crista = np.clip(-k / 1.0, 0, 1), np.clip((k - 0.30) / 0.9, 0, 1)
    no_anel = np.max([1 - sd(7.0, 10.0, np.abs(z - za)) for za in CJ.ANEIS], axis=0)          # o anel tem sombra própria
    fundo, crista = fundo * (1 - no_anel), crista * (1 - no_anel) * sd(12.0, 34.0, np.abs(z - 1606))
    queima = T.ruido3(np.stack([dx, dy, z * 0.35], -1).astype(np.float32) / 1000, 0.045, 57, 3)          # fogo desigual
    pelo = T.ruido3(np.stack([20 * np.cos(F), 20 * np.sin(F), z * 0.022], -1).astype(np.float32) / 1000, 0.0021, 59, 2)
    t = 0.27 + 0.62 * (veio - 0.5) + 0.55 * (fibra - 0.5) + 0.55 * (pelo - 0.5) + 0.50 * (queima - 0.5) - 0.62 * fundo - 0.55 * racha
    gasto = crista * (0.35 + 1.1 * T.ruido3(np.stack([dx, dy, z * 0.3], -1).astype(np.float32) / 1000, 0.012, 58, 3))
    t = t + 0.70 * gasto * (0.5 + pelo)
    hh = 0.9 * (alto - np.hypot(dx, dy)).clip(-1.5, 1.5) + 0.30 * (veio - 0.5) + 0.10 * fibra - 0.45 * racha
    for zn, an, _, alt in CJ.NOS:                                       # nó: anéis em volta de um olho queimado
        da = (A - math.radians(an) + math.pi) % (2 * math.pi) - math.pi
        d = np.hypot((z - zn) / alt, da * tr.d(np.clip(z, 66, 1800)) / 2 / 17.0) + 0.10 * (veio - 0.5)
        dentro = 1 - sd(0.95, 1.35, d)
        anel = 0.5 + 0.5 * np.cos(2 * math.pi * d * 5.5)
        tn = 0.30 + 0.34 * anel * sd(0.30, 0.5, d) + 0.5 * (fibra - 0.5) - 0.6 * (1 - sd(0.26, 0.46, d)) + 0.55 * np.exp(-((d - 0.62) / 0.12) ** 2) * gasto.clip(0.3, 1)
        t = t * (1 - dentro) + tn * dentro - 0.35 * np.exp(-((d - 1.18) / 0.12) ** 2)
        hh = hh - 0.35 * dentro * (1 - anel)
    for za in CJ.ANEIS:                                                 # anel cavado a faca: fundo preto, dois fios claros
        w = np.abs(z - za)
        t = t - 0.08 * (1 - sd(3.6, 6.8, w)) - 0.40 * np.exp(-((z - za - 5.2) / 1.5) ** 2) - 0.22 * np.exp(-((z - za + 5.8) / 1.0) ** 2) \
            + 0.50 * np.exp(-((w - 7.8) / 1.1) ** 2) * np.clip(3.0 * T.ruido3(pos_s, 0.009, 60, 2) - 1.15, 0, 1)
    # polida pela mão: tom igual, quente, quase sem fibra
    mao = np.exp(-(np.maximum(np.maximum(z - 1262, 1050 - z), 0) / 62.0) ** 1.6)
    t = t * (1 - 0.55 * mao) + (0.40 + 0.35 * (veio - 0.5)) * 0.55 * mao
    c2 = np.concatenate([np.broadcast_to(L(COR["madeira_mao"]), (len(z), 3)), (0.55 * mao * (1 - 0.6 * fundo))[:, None]], 1)
    n = int(round(float(cj["l"][sel][:, 0].max())))
    if n:                                                               # a face foi aplainada antes de cortar: mais clara
        face = np.exp(-(((A + math.pi / 2 + math.pi) % (2 * math.pi) - math.pi) / 0.70) ** 6) * sd(545, 560, z) * sd(1052, 1040, z)
        t = t + 0.13 * face * (1 - no_anel)
    if n:                                                               # talhos: V de faca, um lado claro
        s0 = ((A + math.pi / 2 + math.pi) % (2 * math.pi) - math.pi) * tr.d(np.clip(z, 66, 1800)) / 2
        for zt, xm, meia, alt, inc, prof in CJ.talhos_tabela(n):
            i = np.nonzero((np.abs(s0 - xm) < meia + 3) & (np.abs(z - zt) < alt + 7))[0]
            if not len(i):
                continue
            u = (s0[i] - xm) / meia
            w = z[i] - zt - inc * (s0[i] - xm) - 0.5 * np.sin(s0[i] / 3.1 + zt)
            m = alt * np.sqrt(np.clip(1 - np.abs(u) ** 2.4, 0, 1)) * (1 - 0.22 * u)         # entra fundo, sai raspando
            q_ = w / np.maximum(m, 0.05)
            corte = 1 - sd(0.82, 1.12, np.abs(q_))
            corte = corte * (np.abs(u) < 1)
            fio = -0.15                                                 # o fundo fica abaixo do meio
            sobe = np.clip((q_ - fio) / (1 - fio), 0, 1)                 # face de cima, comprida: madeira clara
            claro = sd(0.30, 0.52, sobe) * (0.85 + 0.6 * fibra[i])
            preto = np.exp(-((q_ - fio) / 0.40) ** 4)
            t[i] = t[i] * (1 - corte) + (0.0 + 0.10 * claro) * corte - 0.30 * np.exp(-((np.abs(w) - m - 0.7) / 1.0) ** 2) * (np.abs(u) < 1.0)
            c2[i, :3] = c2[i, :3] * (1 - corte)[:, None] + L(COR["madeira_talho"])[None, :] * corte[:, None]
            c2[i, 3] = c2[i, 3] * (1 - corte) + corte * np.clip(1.15 * claro, 0, 1) * (1 - preto)
            hh[i] = hh[i] - 0.6 * prof * corte * np.clip(1 - np.where(q_ > fio, sobe, np.clip((fio - q_) / (1 + fio), 0, 1)), 0, 1)
    tom[sel], h[sel], cor2[sel] = t, hh, c2
    return mao, gasto


def pinta_madeira(c):
    """Freixo escurecido a fogo: fundo do veio e dos nós quase preto, meio-tom pardo, aresta gasta clara. Perto da
    pega, polida pela mão. Fora do cajado (sem `caj_v`), o veio corre no eixo comprido da peça."""
    import cajado as CJ
    f, cj, K = _campos_pano(c), _caj(c), CJ.CODIGO
    _fosco(c)
    pos, ao, v = c["pos"], c["ao"], cj["v"]
    N = len(pos)
    tom, h = np.zeros(N, np.float32), np.zeros(N, np.float32)
    cor2 = np.zeros((N, 4), np.float32)
    mao, gasto = np.zeros(N, np.float32), np.zeros(N, np.float32)
    s = v == K["haste"]
    if s.any():
        mao[s], gasto[s] = _madeira_haste(c, cj, s, tom, h, cor2)
    s = v == K["toco"]
    if s.any():                                                          # galho cortado: casca queimada, topo com anéis
        p = cj["p"][s] - np.array([-14, 10, 1398], np.float32)
        d = np.array([math.cos(math.radians(125)), math.sin(math.radians(125)), 0.42], np.float32)
        d /= np.linalg.norm(d)
        t_ = p @ d
        rad = np.linalg.norm(p - t_[:, None] * d, axis=1)
        veio, fibra, racha = _fibra((p - t_[:, None] * d) / 1000, t_ / 1000)
        topo = sd(0.35, 0.8, c["nrm"][s] @ _dir_mundo(pos[s], p, d))
        aneis = 0.5 + 0.5 * np.cos(2 * math.pi * rad / 2.1 + 2 * veio)
        tom[s] = (0.34 + 1.0 * (veio - 0.5) + 0.4 * (fibra - 0.5) - 0.5 * racha) * (1 - topo) + topo * (0.38 + 0.30 * aneis - 0.4 * (rad < 2.2) + 0.3 * (fibra - 0.5))
        h[s] = 0.3 * veio - 0.3 * racha + 0.15 * topo * aneis
    s = v == K["raiz"]
    if s.any():                                                          # raiz: fibra ao longo do ramo, ponta queimada
        q, (ao_longo, t_) = cj["c"][s], cj["l"][s].T
        veio, fibra, racha = _fibra(q * 1.15, ao_longo, 151)
        fino = f["fino"][s]
        cr, va = np.clip((fino - 0.03) * 4.5, 0, 1), np.clip(-(fino + 0.02) * 4.5, 0, 1)
        gasto[s] = cr * (0.4 + 1.0 * T.ruido3(pos[s], 0.010, 58, 3))
        queima = T.ruido3(pos[s], 0.040, 57, 3)
        tom[s] = 0.28 + 0.85 * (veio - 0.5) + 0.55 * (fibra - 0.5) + 0.5 * (queima - 0.5) - 0.55 * racha - 0.45 * va + 0.85 * gasto[s] - 0.16 * sd(0.45, 1.0, t_)
        h[s] = 0.45 * (veio - 0.5) + 0.15 * fibra - 0.6 * racha
    s = v == K["tutano"]
    if s.any():                                                          # por dentro das vértebras: a mesma madeira, carvão
        veio, fibra, _ = _fibra(cj["c"][s], cj["l"][s][:, 0], 181)
        tom[s] = 0.10 + 0.35 * (veio - 0.5) + 0.2 * (fibra - 0.5)
        h[s] = 0.3 * veio
    s = v == 0
    if s.any():
        pts = pos[s] - pos[s].mean(0)
        eixo = np.linalg.svd(pts[:: max(1, len(pts) // 4000)], full_matrices=False)[2][0]
        t_ = pts @ eixo
        p2 = pts - t_[:, None] * eixo[None, :] * 0.955
        veio, fibra = T.ruido3(p2, 0.0046, 51, 3), T.ruido3(p2, 0.0016, 52, 2)
        racha = (1 - sd(0.0, 0.035, np.abs(T.ruido3(p2, 0.0100, 53, 2) - 0.5))) * sd(0.42, 0.58, T.ruido3(pts, 0.030, 54, 2))
        fibra = fibra + 0.04 * np.clip(T.amostrar(c["lad"], c["uvm"][s], c["texel_m"]), -2, 2)
        g = np.clip(_quina(c, c["mat"], 0.005)[s] + 1.8 * np.clip(f["fino"][s] - 0.10, 0, 0.4), 0, 1)
        gasto[s] = g
        tom[s] = 0.36 + 1.05 * (veio - 0.5) + 0.4 * (fibra - 0.5) + 0.5 * (T.ruido3(pos[s], 0.05, 57, 3) - 0.5) - 0.5 * racha + 0.6 * g
        h[s] = 0.3 * (veio - 0.5) + 0.1 * fibra - 0.45 * racha
    cor = _rampa(np.clip(tom, 0, 1), (0.0, COR["madeira"]), (0.42, COR["veio"]), (0.95, COR["madeira_gasta"]))
    cor = _mix(cor, cor2[:, :3], cor2[:, 3])
    cor = cor * (0.16 + 0.84 * np.clip(ao / 0.92, 0, 1) ** 1.3)[:, None]
    rug = 0.84 - 0.16 * gasto - 0.40 * mao + 0.10 * (tom < 0.12) + 0.10 * (tom - 0.4)
    return dict(cor=cor, rug=np.clip(rug, 0.38, 0.95), h=h, met=np.zeros(N, np.float32))      # met: liga o AO no mapa ORM


def _dir_mundo(pos, p, d):
    """Direção `d` do desenho (mm) no mundo, pela relação entre os texels (a peça já foi girada pela pose)."""
    M = np.linalg.lstsq(np.c_[p / 1000, np.ones(len(p))], pos, rcond=None)[0]
    w = np.asarray(d, np.float32) @ M[:3]
    return (w / np.linalg.norm(w)).astype(np.float32)


def pinta_couro(c):
    """Couro do livro e das amarras: castanho quase preto, vinco escuro e quina gasta clara."""
    f = _campos_pano(c)
    _fosco(c, 0.13)                                                     # couro seco: com 4% de reflexo a capa quase preta clareia para cinza
    foto = np.clip(T.amostrar(c["lad"], c["uvm"], c["texel_m"]), -2.5, 2.5)
    m1 = T.ruido3(c["pos"], 0.03, 41, 3)
    m2 = T.ruido3(c["pos"], 0.0022, 42, 2)
    k = (1 + 0.13 * foto) * (0.72 + 0.56 * m1) * (0.92 + 0.16 * m2)
    cor = L(COR["couro"])[None, :] * k[:, None]
    gasto = np.clip(_quina(c, "cinza_mortalha__couro", 0.0055) + 1.2 * np.clip(f["fino"] - 0.12, 0, 0.4), 0, 1)
    livro = 1.0 * (f["peca"] == "livro_capa")                          # capa quase preta; o relevo fica no brilho e na normal, e a quina gasta menos
    cor = _mix(cor * (1 - 0.65 * livro)[:, None], L(COR["couro_gasto"])[None, :] * (1 - 0.35 * livro)[:, None], (0.8 - 0.25 * livro) * gasto)
    cor = cor * (0.28 + 0.72 * c["ao"])[:, None]
    return dict(cor=cor, rug=np.clip(0.60 - 0.12 * (m1 - 0.5) + 0.12 * gasto - 0.03 * foto, 0.4, 0.85),
                h=(0.10 * foto + 0.10 * m2) * (1 + 0.5 * livro))


def _dentes(c, s, l):
    """Pedaços soltos pequenos do crânio (os dentes): [(máscara em `s`, 1 na gengiva a 0 no fio)]."""
    out = []
    for k, ob in enumerate(c["objs"]):
        idx = {j for j, m in enumerate(ob.data.materials) if m and m.name == c["mat"]}
        de_face, listas = T.componentes(ob, [p.index for p in ob.data.polygons if p.material_index in idx])
        area = np.array([sum(ob.data.polygons[f].area for f in li) for li in listas])
        meu = c["obj"][s] == k
        comp = np.full(len(s), -1)
        comp[meu] = [de_face[x] for x in c["face"][s][meu]]
        for j in np.unique(comp[meu]):
            g = comp == j
            z = l[g][:, 2]
            if area[j] < 6e-4 and np.ptp(z) < 0.02 and -0.095 < z.mean() < -0.050:
                t = (z - z.min()) / max(np.ptp(z), 1e-5)
                out.append((g, sd(0.35, 0.95, t if z.mean() > -0.071 else 1 - t)))
    print("[materiais] dentes do crânio:", len(out))
    return out


# quanto cada vértebra já é osso (1 = a que sai da haste)
OSSO_DA_VERTEBRA = (0.10, 0.34, 0.58, 0.80, 0.95, 1.0, 1.0, 1.0, 1.0, 1.0)
RACHADAS = (4, 6, 9)                      # só estas têm trinca grande


def _osso_cajado(c, f, cj, r, emi):
    """Coluna, anel do Tomé e crânio do abade. A madeira sobe pela coluna: a 1ª vértebra é quase só freixo
    queimado, com o preto nas cavidades; a 5ª já é osso. Cada uma tem o seu amarelo e a sua sujeira. A luz das
    órbitas e do anel derrama no osso em volta (emissão)."""
    import cajado as CJ
    K = CJ.CODIGO
    v, pos, ao, q = cj["v"], c["pos"], np.clip(c["ao"] / 0.92, 0, 1), cj["c"]
    vals = lambda nome: np.clip(T.no_texel(c, {ob.name: T.attr_np(ob, nome) for ob in c["objs"]}), 0, 1)     # noqa: E731
    tem = [ob for ob in c["objs"] if ob.data.attributes.get("quina")]
    qn, cv = (vals("quina"), vals("cavidade")) if tem else (np.zeros(len(v)), np.zeros(len(v)))
    raiz = _perto_de(c, "__madeira", 0.03)
    rg = np.random.default_rng(12)
    verde = L(COR["brasa"])
    for i in sorted(set(v[v > 0].tolist())):
        s = np.nonzero(v == i)[0]
        l, p, a = q[s], pos[s], ao[s]
        fino, largo = f["fino"][s], np.clip(0.5 + f["largo"][s] / 0.006, 0, 1)
        cav = np.clip(0.75 * cv[s] + np.clip(-(fino + 0.02) * 2.6, 0, 1), 0, 1)
        gasto = np.clip(sd(0.30, 0.85, qn[s]) + np.clip((fino - 0.10) * 1.8, 0, 0.8), 0, 1)
        p_ = p @ _giro(38) + 0.010 * (T.ruido3(p, 0.012, 170, 2)[:, None] - 0.5)          # sem a grade do ruído
        m1, m2 = T.ruido3(p_, 0.021, 171 + i, 4, 0.62), T.ruido3(p_, 0.005, 172 + i, 3)
        poro = 1 - sd(0.27, 0.40, T.ruido3(p, 0.0013, 173, 2))
        amar, sujo = rg.uniform(0.05, 0.95), rg.uniform(0.25, 1.0)
        oss, ponta, racha, tom_m, lam, pen = 1.0, 0.0, np.zeros(len(s)), None, np.full(len(s), 0.5), np.zeros(len(s))
        if i <= 10:                                                      # vértebra: Y = eixo, Z = para fora
            hy = max(np.abs(l[:, 1]).max(), 1e-4)
            cz, cx_ = np.percentile(l[:, 2], 99.5), np.percentile(np.abs(l[:, 0]), 99.5)
            ponta = sd(0.55, 1.0, np.maximum(l[:, 2] / cz, np.abs(l[:, 0]) / cx_))
            lam = T.ruido3((l * np.array([1, 0.10, 1], np.float32)), 0.0022, 174 + i, 3)      # lamela ao longo do corpo
            oss = OSSO_DA_VERTEBRA[min(i, len(OSSO_DA_VERTEBRA)) - 1]
            veio, fibra, rch = _fibra(l[:, [0, 2, 1]] * np.array([1, 1, 0], np.float32), l[:, 1] + 0.07 * i, 151)
            # o preto entra em línguas ao longo do osso, pelas cavidades e pelo lado da haste
            lingua = T.ruido3(l * np.array([1, 0.16, 1], np.float32) + 0.05 * i, 0.0085, 176, 3)
            w = (1 - oss) * 1.18 + 1.25 * (lingua - 0.5) + 0.55 * cav + 0.50 * (1 - a) - (0.20 + 0.25 * oss) * gasto - 0.24 * oss * ponta - 0.14 * l[:, 1] / hy - 0.20
            w = w - 0.75 * max(oss - 0.8, 0) / 0.2                       # da 5ª em diante quase nada
            pen = sd(0.22, 0.62, w)
            tom_m = 0.30 + 0.95 * (veio - 0.5) + 0.5 * (fibra - 0.5) - 0.5 * rch - 0.5 * cav + 0.55 * gasto + 0.10 * ponta
            if i in RACHADAS:
                d1, d2, _ = T.voronoi3(l + 0.007 * (T.ruido3(l, 0.009, 74, 2)[:, None] - 0.5), 0.030, 73 + i)
                racha = (1 - sd(0.004, 0.030, d2 - d1)) * (T.ruido3(l, 0.03, 75 + i, 2) > 0.47)
        elif i == K["cranio"]:
            amar, sujo = 0.45, 0.50
            import props as PR
            furo = sd(-0.0030, -0.0095, PR._campo_cranio(l.astype(float), False))                      # dentro dos furos
            a = a * (1 - 0.92 * furo)
            a = a ** 1.20                                                 # fundo do nariz e das órbitas quase preto
            poro = 0.35 * poro
            d1, d2, _ = T.voronoi3(l + 0.010 * (T.ruido3(l, 0.014, 74, 2)[:, None] - 0.5), 0.052, 79)
            racha = (1 - sd(0.002, 0.016, d2 - d1)) * (T.ruido3(l, 0.05, 78, 2) > 0.56)
            lam = m2
        else:
            amar, sujo = 0.55, 0.8
        # osso limpo -> amarelado -> cavidade
        cor = _mix(np.broadcast_to(L(COR["osso"]) * 0.90, (len(s), 3)), L(COR["osso_amarelo"])[None, :] * 0.86,
                   np.clip(amar * (0.35 + 1.1 * m1) + 0.25 * (1 - largo), 0, 1))
        cor = cor * (0.80 + 0.26 * lam)[:, None] * (1 - 0.30 * poro * (0.4 + m2))[:, None]
        cor = _mix(cor, L(COR["osso_curtido"])[None, :], np.full(len(s), 0.95 * (1 - oss) ** 0.7, np.float32) * (1 - 0.35 * oss * gasto))
        enc = np.clip(sujo * (1.0 * sd(0.45, 0.80, m1) * (0.3 + m2) + 0.55 * (1 - largo) + 0.8 * sd(0.92, 0.55, a)), 0, 0.85) * (1 - 0.7 * gasto)
        cor = _mix(cor, L(COR["osso_curtido"])[None, :], enc)
        fundo = np.clip(1.15 * cav + 1.25 * sd(0.80, 0.25, a) + 0.55 * racha, 0, 0.96) * (1 - 0.6 * gasto)
        cor = _mix(cor, L(COR["osso_cavidade"])[None, :], fundo)
        cor = _mix(cor, L(COR["osso"])[None, :], np.clip(0.80 * gasto * (0.35 + 0.9 * m2) + 0.30 * ponta * (1 - cav), 0, 0.9) * (0.25 + 0.75 * oss))
        rug = 0.66 + 0.14 * fundo - 0.18 * gasto
        h = 0.10 * lam - 0.14 * poro - 0.55 * racha
        if tom_m is not None:                                            # a madeira por cima
            mad = _rampa(np.clip(tom_m, 0, 1), (0.0, COR["madeira"]), (0.42, COR["veio"]), (0.95, COR["madeira_gasta"]))
            cor = _mix(cor, mad, pen)
            borda = np.exp(-((w - 0.24) / 0.10) ** 2) * (1 - pen)          # tanino na frente da mancha
            cor = cor * (1 - 0.45 * borda)[:, None]
            rug = rug * (1 - pen) + 0.82 * pen
            h = h * (1 - pen) + (0.45 * (veio - 0.5) - 0.5 * rch) * pen
        # raiz encostada: tanino escorrido e sombra de contato
        d = raiz[s]
        cor = cor * (1 - 0.72 * np.exp(-(d / 0.0032) ** 1.5))[:, None]
        cor = _mix(cor, L(COR["osso_curtido"])[None, :] * 0.6, 0.65 * np.exp(-(d / 0.008) ** 2) * (0.4 + 1.1 * m2))
        cor = cor * (0.10 + 0.90 * a ** 1.35)[:, None]
        r["cor"][s], r["rug"][s], r["h"][s] = cor, np.clip(rug, 0.42, 0.92), h
        if i == K["cranio"]:
            r["rug"][s] = np.maximum(r["rug"][s], 0.98 * furo)
            for g, gengiva in _dentes(c, s, l):                              # dente: raiz escura, coroa amarela e lisa
                r["cor"][s[g]] *= _mix(np.broadcast_to(np.array([1.0, 0.93, 0.76], np.float32), (g.sum(), 3)), np.array([[0.30, 0.20, 0.12]], np.float32), gengiva)
                r["rug"][s[g]] = 0.46 + 0.3 * gengiva
        # luz derramada: cada lente ilumina o osso virado para ela
        if i in (K["cranio"], K["anel"]):
            M = np.linalg.lstsq(np.c_[l, np.ones(len(l))], p, rcond=None)[0]
            lentes = [(-CJ.OLHO[0], CJ.OLHO[1], CJ.OLHO[2]), CJ.OLHO] if i == K["cranio"] else [(0, 0, 0)]
            R0 = 0.0095
            for o in lentes:
                oq = np.array([*o, 1.0]) @ M
                vet = oq[None, :] - p
                d = np.linalg.norm(vet, axis=1)
                frente = np.clip((np.einsum("ij,ij->i", vet / np.maximum(d, 1e-5)[:, None], c["nrm"][s]) + 0.25) / 1.25, 0, 1)
                alc = 0.0052 if i == K["cranio"] else 0.0036
                luz = frente * np.exp(-np.maximum(d - R0, 0) / alc) * sd(0.030, 0.020, d)
                emi[s] += verde[None, :] * (0.40 * luz * (0.75 + 0.5 * m2))[:, None]
    np.clip(emi, 0, 0.9, out=emi)


def pinta_osso(escuro=1.0, fendas=1.0):
    """Osso: cavidade e poro escuros na cor, crista polida clara; `escuro` baixa o tom (relíquia velha).
    As peças do cajado (coluna, anel e crânio do abade) têm pintura própria: _osso_cajado."""
    def f_(c):
        f, cj = _campos_pano(c), _caj(c)
        if not cj["v"].any():
            return comum(c, f)
        r = comum(c, f)
        emi = np.zeros((len(c["pos"]), 3), np.float32)
        _osso_cajado(c, f, cj, r, emi)
        _fosco(c, 0.30)
        r["met"] = np.zeros(len(emi), np.float32)                       # não é metal: liga o AO no mapa ORM
        if emi.max() > 0.02:
            r["emi"] = emi
            _acender(c, 1.0)
        return r

    def comum(c, f):
        pos, ao = c["pos"], c["ao"]
        cav = np.clip(-(f["fino"] - 0.02) * 2.2, 0, 1)
        cri = np.clip((f["fino"] - 0.06) * 2.0, 0, 1)
        largo = np.clip(0.5 + f["largo"] / 0.006, 0, 1)
        m1 = T.ruido3(pos, 0.022, 71, 3)
        poro = 1 - sd(0.30, 0.42, T.ruido3(pos, 0.0014, 72, 2))
        d1, d2, _ = T.voronoi3(pos + 0.006 * (T.ruido3(pos, 0.01, 74, 2)[:, None] - 0.5), 0.030, 73)
        fenda = (1 - sd(0.004, 0.022, d2 - d1)) * (T.ruido3(pos, 0.03, 75, 2) > 0.52)
        sujo = np.clip(1.35 * (1 - ao) ** 0.8 + 0.85 * cav + 0.22 * poro * fendas + 0.7 * fendas * fenda + 0.30 * (1 - largo)
                       + 0.5 * (m1 - 0.55), 0, 0.95)
        cor = _mix(np.broadcast_to(L(COR["osso"]), (len(ao), 3)) * escuro, L(COR["osso_fundo"])[None, :], sujo)
        cor = cor * (1 + 0.18 * cri)[:, None] * (0.16 + 0.84 * ao ** 1.3)[:, None]
        return dict(cor=cor, rug=np.clip(0.70 + 0.12 * sujo - 0.14 * cri, 0.4, 0.95),
                    h=-0.12 * poro - 0.25 * fendas * fenda)
    return f_


def pinta_pele(c):
    """Rosto, pescoço e mão: fosca, com a sombra do capuz pintada (AO² e queda para a testa)."""
    f = _campos_pano(c)
    pos, ao = c["pos"], c["ao"]
    lad = np.clip(T.amostrar(c["lad"], c["uvm"], c["texel_m"]), -2, 2)
    tom = 1 + 0.18 * (T.ruido3(pos, 0.025, 81, 3) - 0.5) + 0.02 * lad
    senil = sd(0.66, 0.74, T.ruido3(pos, 0.007, 82, 2)) * sd(0.45, 0.6, T.ruido3(pos, 0.03, 83, 2))
    rel = np.clip(f["fino"], -0.3, 0.3)
    k = tom * (1 - 0.22 * senil) * (1 + 1.1 * rel)
    # cabeça: tudo o que está acima do ombro do capuz (o osso da cabeça dá a altura, não um número)
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    hb = arm.matrix_world @ arm.data.bones[P + "Head"].head_local
    ht = arm.matrix_world @ arm.data.bones[P + "Head"].tail_local
    na_cab = (np.abs(pos[:, 0] - hb.x) < 0.14) & (pos[:, 2] > hb.z - 0.10)
    alto = np.clip((pos[:, 2] - hb.z) / max(ht.z - hb.z, 0.05), 0, 1)
    sombra = np.where(na_cab, 0.27 * (1 - 0.65 * sd(0.10, 0.65, alto)), 0.72)
    k = k * sombra * (0.20 + 0.80 * ao ** 1.3)
    cor = L("#8C8580")[None, :] * k[:, None]
    roxo = np.clip(1.6 * (1 - ao), 0, 1) * 0.35                        # sombra puxa para o frio
    cor = cor * (1 - roxo[:, None] * np.array([0.10, 0.18, 0.0], np.float32))
    return dict(cor=cor, rug=np.where(na_cab, 0.88, 0.74), h=0.02 * lad)


def pinta_necrose(c):
    """Pele morta: azul-cinza que escurece para os dedos, manchas e AO (não um tubo azul liso)."""
    f = _campos_pano(c)
    pos, ao = c["pos"], c["ao"]
    m1, m2 = T.ruido3(pos, 0.035, 91, 4), T.ruido3(pos, 0.009, 92, 3)
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    a = np.array(arm.matrix_world @ arm.data.bones[P + "RightForeArm"].head_local)
    b = np.array(arm.matrix_world @ arm.data.bones[P + "RightHandMiddle1"].head_local)
    t = np.clip((pos - a) @ (b - a) / float((b - a) @ (b - a)), 0, 1.4)
    k = (0.30 + 1.15 * m1) * (0.70 + 0.60 * m2) * (1 - 0.42 * sd(0.35, 1.1, t)) * (1 + 1.2 * np.clip(f["fino"], -0.3, 0.3))
    k = k * (0.25 + 0.75 * ao) * 0.80
    cor = L("#5B6C7E")[None, :] * k[:, None]
    roxo = sd(0.46, 0.62, 0.5 * m1 + 0.5 * m2)
    cor = cor * (1 - roxo[:, None] * np.array([0.05, 0.24, 0.22], np.float32)) * np.array([1.0, 0.95, 0.86], np.float32)
    return dict(cor=cor, rug=np.clip(0.66 + 0.1 * (m2 - 0.5), 0.5, 0.9), h=0.05 * m2)


def pinta_barba(c):
    """Barba por fazer: cinza escuro, na mesma sombra do capuz que a pele."""
    pelo = np.clip(T.amostrar(c["lad"], c["uvm"], c["texel_m"]), -2, 2)
    k = 0.30 * (1 + 0.28 * pelo) * (0.15 + 0.85 * c["ao"])
    return dict(cor=L(COR["cinza"])[None, :] * k[:, None], rug=0.9)


def _olho(ob, mat):
    idx = {j for j, m in enumerate(ob.data.materials) if m and m.name == mat}
    fs = [p.index for p in ob.data.polygons if p.material_index in idx]
    return T.componentes(ob, fs)


def pinta_olhos(c):
    """Só a íris acende; o branco fica quase preto e úmido. Um globo por peça solta."""
    N = len(c["pos"])
    ang = np.full(N, 180.0, np.float32)
    for i, ob in enumerate(c["objs"]):
        s = c["obj"] == i
        de_face, listas = _olho(ob, c["mat"])
        comp = np.array([de_face[x] for x in c["face"][s]])
        pos = c["pos"][s]
        a = np.full(len(pos), 180.0, np.float32)
        for j, fs in enumerate(listas):
            q = np.array([ob.matrix_world @ ob.data.vertices[v].co for v in {v for x in fs for v in ob.data.polygons[x].vertices}])
            ce = (q.max(0) + q.min(0)) / 2
            sel = comp == j
            r = pos[sel] - ce
            r /= np.maximum(np.linalg.norm(r, axis=1, keepdims=True), 1e-6)
            a[sel] = np.degrees(np.arccos(np.clip(-r[:, 1], -1, 1)))   # frente do rosto = −Y na T-pose
        ang[s] = a
    ris = 0.88 + 0.12 * T.ruido3(c["pos"], 0.0011, 95, 2)
    iris = 1 - sd(19.0, 22.5, ang)
    pupila = 1 - sd(5.0, 7.5, ang)
    halo = 0.07 * np.exp(-np.clip(ang - 20, 0, 90) / 8.0)
    nuc, verde = L("#B4FFE8"), L("#3DFFC4")
    tom = _mix(np.broadcast_to(nuc, (N, 3)), verde[None, :], sd(7.0, 20.0, ang))
    emi = tom * (iris * ris * (1 - 0.75 * pupila))[:, None] + verde[None, :] * halo[:, None]
    cor = np.broadcast_to(L("#B4FFE8"), (N, 3)) * (0.035 * (1 - iris) + 0.10 * iris)[:, None]
    return dict(cor=cor, emi=emi, rug=0.45)


def pinta_alma(c):
    """Chama: núcleo claro, corpo no verde da paleta, pontas que somem (alfa)."""
    f = _campos_pano(c)
    N = len(c["pos"])
    e = np.zeros(N, np.float32)
    for nm in set(f["peca"].tolist()):
        s = f["peca"] == nm
        q = c["pos"][s]
        ce = q.mean(0)
        ex = np.linalg.svd((q - ce)[:: max(1, len(q) // 2000)], full_matrices=False)[2][0]
        t = (q - ce) @ ex
        rad = np.linalg.norm(q - ce - t[:, None] * ex, axis=1)
        n = 24
        b = np.clip(((t - t.min()) / max(np.ptp(t), 1e-6) * n).astype(int), 0, n - 1)
        larg = np.bincount(b, rad, n) / np.maximum(np.bincount(b, minlength=n), 1)
        t0 = t.min() + (np.argmax(larg) + 0.5) / n * np.ptp(t)        # o bojo é o núcleo
        dd = t - t0
        e[s] = np.where(dd > 0, dd / max(dd.max(), 1e-6), -dd / max(-dd.min(), 1e-6))
    lingua = T.ruido3(c["pos"] * np.array([1, 1, 0.35], np.float32), 0.010, 97, 3)
    e = np.clip(e + 0.35 * (lingua - 0.5), 0, 1)
    nuc, verde, fim = L("#C8FFEE"), L("#3DFFC4"), L("#0E7F66")
    cor = _mix(np.broadcast_to(nuc, (N, 3)), verde[None, :], sd(0.02, 0.38, e))
    cor = _mix(cor, fim[None, :], sd(0.45, 0.95, e))
    return dict(cor=np.broadcast_to(verde * 0.06, (N, 3)), emi=cor, alfa=0.94 - 0.90 * sd(0.25, 0.97, e), rug=0.9)


def pinta_brilho(c):
    """Veias, órbitas, runa, tinteiro: o verde da paleta na emissão e quase nada na cor difusa (a luz
    da cena somava com a emissão, estourava dois canais e virava ciano)."""
    N = len(c["pos"])
    verde = L(COR["brasa"])
    v = 0.86 + 0.14 * T.ruido3(c["pos"], 0.004, 98, 2)
    emi = verde[None, :] * v[:, None]
    cj = _caj(c)
    s = (cj["v"] == 30) | (cj["v"] == 31)                             # órbitas e anel do cajado: brasa no fundo do buraco
    if s.any():
        q = cj["c"][s]
        rad = np.hypot(q[:, 0], q[:, 1]) + 0.22 * (T.ruido3(c["pos"][s], 0.0035, 99, 3) - 0.5)
        emi[s] = _rampa(rad, (0.0, COR["brasa_nucleo"]), (0.32, COR["brasa_nucleo"]), (0.60, COR["brasa"]), (0.98, COR["brasa_beira"]))
    return dict(cor=np.broadcast_to(verde * 0.05, (N, 3)), emi=emi, rug=0.6)


def pinta_linho(c):
    """Tira de mortalha na haste: tafetá fino e irregular, encardida, com a beirada de cada volta puída, fiapos
    e a sombra na volta de baixo. Mais escura que o osso."""
    import cajado as CJ
    cj, K = _caj(c), CJ.CODIGO
    pos, ao, v = c["pos"], c["ao"], cj["v"]
    N = len(pos)
    ao = np.where(v == K["ponta"], 0.55 + 0.45 * ao, ao)               # colada na madeira: o raio não enxerga a folga
    u, w = c["uvm"][:, 0].copy(), c["uvm"][:, 1].copy()                 # m: u na volta, w atravessa a tira
    beira = np.full(N, 9.0, np.float32)                                # mm até a beirada da tira
    sombra = np.zeros(N, np.float32)
    fim = np.full(N, 99.0, np.float32)                                 # mm até a ponta rasgada
    s = v == K["linho"]
    if s.any():
        x, y, z = cj["p"][s].T
        tr = CJ.Tronco()
        A = np.arctan2(y - tr.cy(z), x - tr.cx(z))
        z0, z1 = CJ.Z_LINHO
        be, so = np.full(len(z), 9.0), np.zeros(len(z))
        ww = z.copy()
        for t, meia, fase, inc in CJ.VOLTAS_LINHO:
            d = np.abs(z - (z0 + t * (z1 - z0) + inc * np.sin(A + fase))) - meia
            d = d + 1.1 * (T.ruido3(pos[s], 0.0030, 141, 2) - 0.5)
            dentro = d < 0
            be, so = np.where(dentro, -d, be), np.where(dentro, 0, np.maximum(so, np.exp(-np.maximum(d, 0) / 2.2)))
            ww = np.where(dentro, z - (z0 + t * (z1 - z0) + inc * np.sin(A + fase)), ww)
        beira[s], sombra[s] = np.minimum(be, np.minimum(z - z0, z1 - z) + 0.5), so
        u[s], w[s] = A * 0.0225, ww / 1000
    s = v == K["ponta"]
    if s.any():
        l = cj["l"][s]
        beira[s] = (1 - np.abs(l[:, 0])) * 9.5
        fim[s] = (1 - l[:, 1]) * 110
        u[s], w[s] = l[:, 1] * 0.11, l[:, 0] * 0.0095
    irr = 0.0016 * (T.ruido3(pos, 0.012, 142, 2) - 0.5)
    tom, alt = T.trama_fios(u + irr, w + irr, c["texel_m"], 0.0011, "tafeta")
    m1, m2, m3 = T.ruido3(pos, 0.028, 143, 3), T.ruido3(pos, 0.006, 144, 3), T.ruido3(pos, 0.0014, 145, 2)
    k = (1 + 0.22 * np.clip(tom, -1.6, 1.6)) * (0.80 + 0.40 * m2)
    cor = L(COR["linho"])[None, :] * k[:, None]
    f = _campos_pano(c)
    sujo = np.clip(1.5 * sd(0.40, 0.70, m1) * (0.5 + m2) + 1.0 * (1 - ao) + 1.6 * np.clip(-f["fino"], 0, 0.4), 0, 0.9)
    cor = _mix(cor, L(COR["linho_sujo"])[None, :] * (0.7 + 0.6 * m3)[:, None], 0.85 * sujo)
    # beirada puída: 2 mm sem trama fechada, fiapo claro e buraco escuro alternados
    puido = (1 - sd(0.3, 2.4, beira + 2.2 * (m2 - 0.5))) * 0.8
    fio = T.ruido3(pos, 0.0022, 146, 2)
    cor = _mix(cor, _mix(np.broadcast_to(L(COR["linho_sujo"]) * 0.55, (N, 3)), L(COR["linho_fio"])[None, :] * 0.85, sd(0.35, 0.70, fio)), puido)
    parede = (v == K["ponta"]) & (beira < 0.35)                          # espessura da tira: linho encardido, sem desenho
    cor[parede] = L(COR["linho_sujo"]) * 0.9
    # ponta rasgada: só fios ao comprido nos últimos 12 mm
    rasgo = 1 - sd(5.0, 15.0, fim + 9 * (m2 - 0.5))
    fio2 = T.ruido3(np.stack([w / 0.0009, u / 0.014, 0 * u], -1).astype(np.float32), 1.0, 147, 1)
    cor = _mix(cor, _mix(np.broadcast_to(L(COR["linho_sujo"]) * 0.30, (N, 3)), L(COR["linho_fio"])[None, :], sd(0.40, 0.58, fio2)), 0.9 * rasgo)
    cor = cor * (1 - 0.62 * sombra)[:, None] * (0.14 + 0.86 * np.clip(ao / 0.92, 0, 1) ** 1.3)[:, None]
    return dict(cor=cor, rug=0.96, h=0.10 * alt - 0.35 * puido * (1 - fio) - 0.5 * rasgo * (1 - sd(0.35, 0.6, fio2)) + 0.3 * (m2 - 0.5))


def pinta_ferro(c):
    """Ferragem miúda em RGB: pátina escura (queimada de castanho nos vales), aresta polida, riscos e
    AO. Metálico em toda parte: é o ambiente que o faz ler como metal."""
    cor, rug, h, met, est = gerador_ferro(c, **ferro_por_texel(c))
    pos, ao = c["pos"], c["ao"]
    quente = sd(0.50, 0.70, T.ruido3(pos, 0.010, 25, 3)) * (1 - sd(0.35, 0.6, cor))
    risco = 1 - sd(0.0, 0.10, np.abs(T.ruido3(pos * np.array([1, 1, 0.12], np.float32), 0.0022, 26, 1) - 0.5))
    mult = (cor * (1 + 0.22 * risco) * (0.25 + 0.75 * ao))[:, None] * (
        1 - quente[:, None] * np.array([0.05, 0.24, 0.42], np.float32))
    print("[materiais] ferro:", json.dumps(est["escuro_por_grupo"], ensure_ascii=False))
    r = dict(cor=L("#8A8C90")[None, :] * mult, rug=np.clip(rug + 0.10 * quente - 0.05 * risco, 0.2, 0.8), met=met, h=h)
    _ferro_forjado(c, r)
    return r


def _ferro_forjado(c, r):
    """Ponteira, virola, gancho, cravos e sino: ferro batido escuro e contínuo (sem mancha recortada). Tom por
    pancada de martelo, óxido castanho só nas frestas, fio e lábio gastos até o metal."""
    f, cj = _campos_pano(c), _caj(c)
    v = cj["v"]
    papel, sino = c.get("papel"), f["peca"] == "campainha"
    s = np.nonzero((v >= 70) | sino)[0]
    if not len(s):
        return
    p, ao = c["pos"][s], np.clip(c["ao"][s] / 0.92, 0, 1)
    fino = f["fino"][s]
    vals = lambda nome: np.clip(T.no_texel(c, {ob.name: T.attr_np(ob, nome) for ob in c["objs"]}), 0, 1)[s]     # noqa: E731
    tem = any(ob.data.attributes.get("quina") for ob in c["objs"])
    qn, cv = (vals("quina"), vals("cavidade")) if tem else (0 * ao, 0 * ao)
    qa = _quina(c, c["mat"], 0.0022, 32.0)[s]
    m1, m2, m3 = T.ruido3(p, 0.030, 191, 3), T.ruido3(p, 0.007, 192, 3), T.ruido3(p, 0.0018, 193, 2)
    d1, _, cel = T.voronoi3(p + 0.003 * (m2[:, None] - 0.5), 0.0095, 194)                    # pancadas de ~9 mm
    risco = 1 - sd(0.0, 0.06, np.abs(T.ruido3(p @ _giro(35) * np.array([1, 1, 0.08], np.float32), 0.0022, 195, 1) - 0.5))
    g = np.clip(0.95 * qa + 0.75 * sd(0.45, 1.0, qn) + 1.4 * np.clip(fino - 0.12, 0, 0.4), 0, 1) * (0.45 + 0.9 * m2)
    vs, z = v[s], cj["p"][s][:, 2]
    fio = (vs == 70) * (1 - sd(7.0, 15.0, z + 8 * (m2 - 0.5)))                                  # a sapata raspa no chão
    if papel is not None:
        pp = papel[s]
        roca = np.isin(pp, ("elo", "badalo")) * 0.55
        g = np.maximum(g, roca * sd(0.35, 0.75, 0.5 * m1 + 0.5 * m2 + 0.4 * np.clip(fino, 0, 0.4)))
    ex = c.get("exposto")
    if ex is not None:
        g = np.maximum(g, 0.9 * sd(0.45, 0.85, ex[s]) * sino[s] * (0.55 + 0.6 * m2))              # lábio do sino
    raspa = T.ruido3(p * np.array([1, 1, 0.12], np.float32), 0.0024, 196, 2)                   # riscos para cima, do chão
    g = np.clip(np.maximum(g, np.maximum(fio * (0.45 + 0.9 * raspa), (vs == 70) * 0.8 * sd(34.0, 8.0, z) * sd(0.56, 0.72, raspa))), 0, 1)
    cav = np.clip(1.1 * cv + np.clip(-(fino + 0.04) * 2.2, 0, 1) + 1.1 * sd(0.75, 0.25, ao), 0, 1) * (1 - g)
    cor = L(COR["ferro_forja"])[None, :] * ((0.92 + 0.16 * cel) * (0.55 + 0.9 * m1) * (0.85 + 0.3 * m2) * (1 + 0.08 * risco))[:, None]
    ox = np.clip(sd(0.10, 0.60, cav * (0.55 + 0.9 * m2)) + 0.45 * sd(0.60, 0.80, 0.6 * m1 + 0.4 * m2), 0, 0.92) * (1 - g)
    cor = _mix(cor, L(COR["ferro_oxido"])[None, :] * (0.45 + 0.9 * m3)[:, None], 0.85 * ox)
    cor = _mix(cor, L(COR["ferro_gasto"])[None, :] * (0.78 + 0.22 * m3)[:, None], 0.92 * g)
    cor = cor * (0.20 + 0.80 * ao ** 1.2)[:, None]
    r["cor"][s] = cor
    r["rug"][s] = np.clip(0.38 + 0.16 * (m1 - 0.5) + 0.10 * (m2 - 0.5) + 0.30 * ox - 0.16 * g, 0.22, 0.85)
    r["met"][s] = np.clip(1 - 0.85 * sd(0.35, 0.8, ox), 0, 1)
    r["h"][s] = -0.42 * np.exp(-(d1 / 0.42) ** 2) + 0.05 * m3 - 0.12 * ox * m3


# ---- armadura (armadura.py, armadura-v3.md seção 4): ferro__negro, osso__placa, couro ----
def _campos_placa(c, faixa_quina=(0.0, 1.0)):
    """Quina, cavidade e AO por texel (0–1). Usa os atributos por vértice `quina`, `cavidade` e `ao`
    quando a peça os traz; soma sempre o medido na malha (relevo fino) e o AO por raio. A distância à
    beirada `d` e a posição ao longo dela `s` vêm de T.beirada (ou de `placa_borda`/`placa_s`)."""
    f = _campos_pano(c)
    d, s = T.beirada(c, c["mat"])
    gasto = np.clip(1.15 * np.exp(-(d / 0.0038) ** 1.4) + 1.6 * np.clip(f["fino"] - 0.10, 0, 0.4), 0, 1)
    cav = np.clip(-2.0 * f["fino"], 0, 1)
    ao = np.clip(c["ao"], 0, 1)
    usados = []
    for nome in ("quina", "cavidade", "ao"):
        vals = {ob.name: T.attr_np(ob, nome) for ob in c["objs"]}
        if all(v is None for v in vals.values()):
            continue
        t = np.clip(T.no_texel(c, vals), 0, 1)
        for k, ob in enumerate(c["objs"]):
            for pc in set(f["peca"][c["obj"] == k].tolist()):       # quem não tem o atributo entra com zeros
                q = (c["obj"] == k) & (f["peca"] == pc)
                if vals[ob.name] is None or np.ptp(t[q]) < 0.05:
                    continue
                usados.append(f"{pc}.{nome}")
                if nome == "quina":
                    gasto[q] = np.maximum(0.25 * gasto[q], sd(*faixa_quina, t[q]))
                elif nome == "cavidade":
                    cav[q] = np.maximum(cav[q], t[q])
                else:                       # medido na pose de costura; na T-pose a mozeta engole a placa
                    ao[q] = t[q]
    if usados:
        print("[materiais] placa: atributos", usados)
    return f, d, s, gasto, cav, ao


def _carta(c):
    """Desenho da peça em metros, por pedaço solto: a (ao longo), b, d = distância à beirada comprida,
    larg e comp do pedaço. Vem de `carta_a`/`carta_b` (mm, volume.marcar_carta). Sem carta: nan."""
    N = len(c["pos"])
    out = {k: np.full(N, np.nan, np.float32) for k in ("a", "b", "d", "larg", "comp", "a0")}
    va = {ob.name: T.attr_np(ob, "carta_a") for ob in c["objs"]}
    vb = {ob.name: T.attr_np(ob, "carta_b") for ob in c["objs"]}
    if any(v is None for v in list(va.values()) + list(vb.values())):
        return out
    ta, tb = T.no_texel(c, va), T.no_texel(c, vb)
    for k, ob in enumerate(c["objs"]):
        st = np.nonzero(c["obj"] == k)[0]
        de_face, listas = T.componentes(ob, [p.index for p in ob.data.polygons
                                             if ob.data.materials[p.material_index].name == c["mat"]])
        comp = np.array([de_face[x] for x in c["face"][st]])
        for j in np.unique(comp):
            q = st[comp == j]
            A, B = ta[q] / 1000, tb[q] / 1000
            la, lb = float(np.ptp(A)), float(np.ptp(B))
            if la < 1e-3 or lb < 1e-3:
                continue
            out["a"][q], out["b"][q] = A, B
            out["d"][q] = np.minimum(B - B.min(), B.max() - B)
            out["larg"][q], out["comp"][q], out["a0"][q] = lb, la, A.min()
    return out


def _giro(graus):
    a = math.radians(graus)
    return np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]], np.float32)


def _rebites(d, s, onde, passo, raio):
    """Cabeças de rebite a `onde` m da beirada, a cada `passo` m. Devolve calota 0–1 e anel de sombra."""
    x = (np.mod(s, passo) - passo / 2)
    r = np.hypot(x, d - onde)
    return np.sqrt(np.clip(1 - (r / raio) ** 2, 0, 1)), np.exp(-((r - raio * 1.15) / (raio * 0.35)) ** 2)


def pinta_ferro_negro(rebite=False):
    """Ferro enegrecido a óleo: metal em toda a peça. Corpo x ~0,25 (com marca de martelo e riscos),
    sulco escuro atrás da beirada, quina clara x 0,6–0,9 e mais lisa, ferrugem não metálica <= 10% só nas
    juntas. `rebite=True` pinta rebites na beirada (para chapa sem rebite modelado)."""
    def f_(c):
        f, d, s, gasto, cav, ao = _campos_placa(c, (0.45, 1.05))
        pos, pal = c["pos"], c["pal"]
        m1, m2 = T.ruido3(pos, 0.030, 101, 4), T.ruido3(pos, 0.006, 102, 3)
        m3 = T.ruido3(pos, 0.0022, 106, 2)
        mart, _, _ = T.voronoi3(pos, 0.013, 103)
        risco = 1 - sd(0.0, 0.07, np.abs(T.ruido3(pos @ _giro(35) * np.array([1, 1, 0.08], np.float32), 0.0025, 104, 1) - 0.5))
        lasca = sd(0.50, 0.85, 0.6 * m2 + 0.4 * m3) * np.exp(-d / 0.007)
        g = np.clip(gasto * (0.60 + 0.9 * m1) + 0.5 * lasca, 0, 1)
        sulco = np.exp(-((d - 0.0075) / 0.0016) ** 2) * (d < 0.045)
        k = 0.25 * (0.55 + 0.80 * m1) * (0.88 + 0.24 * m2) * (1 + 0.40 * risco) * (1 - 0.60 * sulco) * (1 - 0.6 * cav)
        k = k * (1 - g) + (0.62 + 0.30 * m2) * g
        # ferrugem: só na junta (cavidade, sulco, sombra), limitada a 10% da área pelo quantil
        junta = np.clip(cav + 0.8 * sulco + 1.2 * (1 - ao), 0, 1) * (1 - g) * (0.4 + 1.2 * T.ruido3(pos, 0.010, 105, 3))
        lim = max(float(np.quantile(junta, 0.92)), 0.45)
        fe = sd(lim, lim + 0.12, junta)
        cor = pal[None, :] * k[:, None]
        cor = _mix(cor, L("#3E2A1E")[None, :] * (0.7 + 0.6 * m3)[:, None], fe)
        h = 0.5 * np.exp(-(d / 0.004) ** 2) - 0.40 * sulco - 0.10 * mart ** 2 - 0.05 * risco
        rug = 0.38 + 0.14 * (m1 - 0.5) + 0.12 * np.maximum(cav, sulco) - 0.10 * g
        if rebite:
            cal, anel = _rebites(d, s, 0.0155, 0.032, 0.0034)
            tem = (cal > 0) & (d < 0.045)
            cor = cor * (1 - 0.6 * anel)[:, None]
            cor = _mix(cor, pal[None, :] * (0.35 + 0.65 * cal ** 2)[:, None], np.where(tem, 0.85, 0.0))
            h = h + 1.5 * cal
            rug = np.where(tem, 0.30, rug)
        cor = cor * (0.25 + 0.75 * ao)[:, None]
        print(f"[materiais] ferro negro: ferrugem {100 * float((fe > 0.5).mean()):.1f}% da área")
        return dict(cor=cor, rug=np.clip(rug * (1 - fe) + 0.85 * fe, 0.24, 0.90), met=1 - fe, h=h)
    return f_


def pinta_osso_placa(c):
    """Placa de osso envelhecido: tom de osso seco (menos amarelo que o teto), veios finos no sentido do
    osso, poros, manchas, quebra porosa e fossa escuras, crista polida clara e sombra forte sob a telha."""
    f, d, _, gasto, cav, ao = _campos_placa(c, (0.35, 1.0))
    pos, pal = c["pos"], c["pal"]
    k_ = _carta(c)
    com = ~np.isnan(k_["a"])
    # veio: a omoplata corre em b; as telhas (peças baixas) correm em a
    a, b = np.where(com, k_["a"], pos[:, 0]), np.where(com, k_["b"], pos[:, 2])
    longo_a = np.where(com, k_["larg"] < 0.075, False)
    p2 = np.stack([np.where(longo_a, a * 0.07, a), np.where(longo_a, b, b * 0.07), 0.13 * longo_a], -1).astype(np.float32)
    veio, fibra = T.ruido3(p2, 0.0032, 111, 3), T.ruido3(p2, 0.0011, 112, 2)
    fio = 1 - sd(0.0, 0.055, np.abs(T.ruido3(p2, 0.0055, 113, 3) - 0.5))            # veio fino e escuro
    m1, m2 = T.ruido3(pos, 0.028, 114, 4), T.ruido3(pos, 0.006, 115, 3)
    por = T.ruido3(pos, 0.0015, 116, 2)
    poro = 1 - sd(0.26, 0.40, por)
    esponja = 1 - sd(0.35, 0.60, T.ruido3(pos, 0.0021, 117, 2))                      # osso esponjoso da quebra
    g = np.clip(gasto * (0.45 + 0.9 * m2), 0, 1)
    seco = pal * np.array([0.76, 0.79, 0.86], np.float32)
    k = (0.50 + 0.34 * m1) * (0.80 + 0.40 * veio) * (0.90 + 0.20 * fibra) * (1 - 0.30 * fio * sd(0.35, 0.6, m1)) * (1 - 0.32 * poro)
    cor = np.minimum(seco, pal)[None, :] * k[:, None]
    cor = _mix(cor, np.minimum(seco, pal)[None, :] * (0.88 + 0.12 * m2)[:, None], 0.75 * g * (1 - cav))
    # mancha de idade e fundo da fossa: castanho-cinza
    sujo = np.clip(1.10 * cav + 1.15 * (1 - ao) + 0.55 * sd(0.50, 0.30, m1), 0, 0.92) * (1 - 0.6 * g)
    cor = _mix(cor, L("#574C3C")[None, :] * (0.65 + 0.7 * m2)[:, None], 0.80 * sujo)
    cor = cor * (1 - 0.55 * sd(0.45, 0.9, cav) * esponja)[:, None]
    cor = cor * (0.10 + 0.90 * ao ** 2.0)[:, None]
    return dict(cor=cor, rug=np.clip(0.64 - 0.10 * g + 0.10 * sujo + 0.06 * (fibra - 0.5), 0.48, 0.80),
                h=0.16 * veio + 0.05 * fibra - 0.14 * fio - 0.14 * poro - 0.5 * esponja * sd(0.45, 0.9, cav))


FUROS_CINTO = (-0.006, 0.018, 0.042, 0.066, 0.090)       # a (m) na ponta do cinto: 5 a cada 24 mm


def pinta_couro_cinto(c):
    """Couro castanho escuro: granulado, dois sulcos com pesponto claro no meio, vinco, borda gasta e furos
    da ponta do cinto. Trabalha na cor `couro` da paleta: corpo ~x 0,6,
    borda gasta ~x 1,3; no `osso__correia` o portador claro deixa a linha sair cor de linho."""
    f, d, s, gasto, cav, ao = _campos_placa(c, (0.40, 1.0))
    pos, pal = c["pos"], L(COR["correia"])
    foto = np.clip(T.amostrar(c["lad"], c["uvm"], c["texel_m"]), -2.5, 2.5)
    m1, m2 = T.ruido3(pos, 0.025, 121, 3), T.ruido3(pos, 0.0020, 122, 2)
    k_ = _carta(c)
    com = ~np.isnan(k_["a"])
    braco = f["peca"] == "bracadeira"
    fita = com & ~braco & (k_["comp"] > 0.05) & (k_["larg"] > 0.016)        # correia, cinto e ponta
    onde = np.where(fita & (k_["larg"] > 0.035), 0.0060, 0.0042)
    db, ss = np.where(fita, k_["d"], 9.0), np.where(com, k_["a"], s)
    if braco.any():                                                         # volta das bocas e da janela
        a, b = np.where(com, k_["a"], 0), np.where(com, k_["b"], 0)
        jan = np.hypot(np.maximum(np.abs(a) - 0.003, 0), np.maximum(np.abs(b - 0.050) - 0.033, 0)) - 0.009
        boca = np.minimum(b, 0.100 - b)
        db = np.where(braco & com, np.minimum(np.maximum(jan, 0), np.maximum(boca, 0)), db)
        ss = np.where(braco & com & (jan < boca) & (np.abs(b - 0.050) < 0.038), b, ss)
    sulco = np.exp(-((db - onde + 0.0019) / 0.0008) ** 2) + np.exp(-((db - onde - 0.0019) / 0.0008) ** 2)
    canal = np.exp(-((db - onde) / 0.0022) ** 2)
    vinco = np.maximum((1 - sd(0.0, 0.03, np.abs(T.ruido3(pos, 0.012, 123, 2) - 0.5))) * sd(0.54, 0.64, m1), cav)
    k = 0.60 * (1 + 0.13 * foto) * (0.70 + 0.60 * m1) * (0.86 + 0.28 * m2) * (1 - 0.45 * vinco)
    k = k * (1 - 0.55 * np.clip(sulco, 0, 1)) * (1 - 0.25 * canal)
    g = np.clip(gasto * (0.35 + 1.0 * m1), 0, 1) * (1 - np.clip(canal, 0, 1))
    k = k * (1 - 0.85 * g) + 1.35 * 0.85 * g
    ponto = (1 - sd(0.00055, 0.0010, np.abs(db - onde))) * (np.mod(ss / 0.0058, 1.0) < 0.64)
    h = 0.10 * foto + 0.12 * m2 - 0.25 * vinco - 0.35 * np.clip(sulco, 0, 1) + 0.40 * ponto
    # furos da ponta do cinto (o pedaço de ~44 mm que cruza a fivela)
    pta = fita & (f["peca"] == "cinto_couro") & (k_["comp"] < 0.25) & (k_["larg"] > 0.035) & (k_["a0"] < 0)
    if pta.any():
        r = np.min([np.hypot(ss - x, np.where(com, k_["b"], 9.0)) for x in FUROS_CINTO], axis=0)
        fu, anel = pta * (1 - sd(0.0022, 0.0028, r)), pta * np.exp(-((r - 0.0040) / 0.0012) ** 2)
        k = (k * (1 - 0.45 * anel)) * (1 - 0.95 * fu)
        h = h - 1.2 * fu
    cor = _mix(pal[None, :] * k[:, None], L(COR["linha_couro"])[None, :] * (0.8 + 0.4 * m2)[:, None], ponto)
    cor = cor * (0.18 + 0.82 * ao ** 1.2)[:, None]
    return dict(cor=cor, rug=np.clip(0.62 + 0.08 * (m1 - 0.5) - 0.14 * g + 0.1 * np.clip(sulco, 0, 1) - 0.03 * foto, 0.40, 0.85),
                h=h)


# nomes provisórios ainda aceitos -> nome final
APELIDOS = {"ferro_negro": ("ferro", "ferro__negro"), "osso_placa": ("osso", "osso__placa"),
            "couro_cinto": ("couro", "couro")}


def adotar_armadura():
    """Troca os nomes provisórios pelos finais. A cor é sempre a da paleta."""
    rel = {}
    for ob in [o for o in bpy.data.objects if o.type == "MESH"]:
        for i, m in enumerate(ob.data.materials):
            if m and m.name.split(".")[0] in APELIDOS:
                base, novo = APELIDOS[m.name.split(".")[0]]
                ob.data.materials[i] = _variante(base, novo)
                rel[novo] = rel.get(novo, 0) + sum(p.material_index == i for p in ob.data.polygons)
    return rel


def itens_armadura(couro):
    return [
        dict(mat="ferro__negro", n=1024, n_nrm=1024, pintor=pinta_ferro_negro(), tipo="ferro negro pintado",
             uso="ferragem da armadura: ferro enegrecido a óleo, sulco escuro, quina clara"),
        dict(mat="osso__placa", n=1024, n_nrm=1024, pintor=pinta_osso_placa, tipo="osso pintado",
             uso="placas de osso das ombreiras e da braçadeira"),
        dict(mat="osso__correia", n=1024, n_nrm=1024, pintor=pinta_couro_cinto, ladrilho=couro,
             tipo="couro pintado", uso="cinto, correias e braçadeira em COURO castanho: sulcos, pesponto de linho, borda gasta"),
        dict(mat="couro", n=256, n_nrm=0, pintor=pinta_couro_cinto, ladrilho=couro,
             tipo="couro pintado", uso="cordão da braçadeira e couro sem desenho próprio"),
    ]


def itens_pintados(usados):
    sarja = T.ladrilho("la_grossa", 0.03, 1024, (PH, "poly_wool_herringbone", {"escala_m": 0.27, "contraste": 1.2}))
    feltro = T.ladrilho("la_feltrada", 0.05, 512, (PH, "caban", {"escala_m": 0.27}))
    corda = T.ladrilho("corda", 0.025, 512)
    couro = T.ladrilho("couro", 0.03, 512, (PH, "fabric_leather_02", {"escala_m": 0.30, "contraste": 1.3}))
    mad = T.ladrilho("madeira", 0.06, 512, (PH, "flamed_black_veneer", {"escala_m": 0.35, "girar": True, "extra": "rachas",
                                                                       "contraste": 1.3}), rachas=1.0, carvao=1.0)
    pele = T.ladrilho("pele", 0.04, 512, forca=3.0)
    pelo = T.ladrilho("pelo", 0.04, 512)
    it = [
        dict(mat="osso__tunica", n=2048, n_nrm=2048, pintor=pinta_tunica, tipo="pano pintado",
             uso="saia e manga pendente em CARVÃO: sarja espinha-de-peixe, nesgas, faixa cinza-osso com pesponto"),
        dict(mat="habito", n=1024, n_nrm=1024, pintor=pinta_tunica, tipo="pano pintado",
             uso="tronco, manga direita e meias (sarja carvão)"),
        dict(mat="habito__avesso", n=512, n_nrm=0, pintor=pinta_avesso(0.45), ladrilho=sarja, tipo="avesso",
             uso="lado de dentro da saia e da manga (x 0,45 e AO)"),
        dict(mat="osso__escapulario", n=2048, n_nrm=2048, pintor=pinta_escapulario, ladrilho=feltro, tipo="pano pintado",
             uso="escapulário PRETO: faixa dupla cinza-osso e rodapé de 41 traços em lápides"),
        dict(mat="tinta_preta", n=512, n_nrm=0, pintor=pinta_avesso(0.34, 0.80), ladrilho=feltro, tipo="avesso",
             uso="forro do capuz (quase preto) e avesso do escapulário"),
        dict(mat="osso__la", n=2048, n_nrm=2048, pintor=pinta_la, ladrilho=feltro, tipo="pano pintado",
             uso="capuz e mozeta em CINZA-OSSO: tafetá de lã, debrum preto com pesponto claro"),
        dict(mat="cinza_mortalha__avesso", n=512, n_nrm=0, pintor=pinta_avesso(0.42), ladrilho=feltro, tipo="avesso",
             uso="lado de dentro da mozeta (x 0,42 e AO)"),
        dict(mat="cinza_mortalha__corda", n=512, n_nrm=0, pintor=pinta_corda, ladrilho=corda, tipo="corda pintada",
             uso="cinto e cordão do crânio (cânhamo, fundo escuro entre as pernas)"),
        dict(mat="cinza_mortalha__madeira", n=1024, n_nrm=1024, pintor=pinta_madeira, ladrilho=mad, tipo="madeira pintada",
             uso="haste e raízes do cajado: freixo queimado, veio torcido, nós, 41 talhos a faca, polida perto da pega"),
        dict(mat="cinza_mortalha__linho", n=512, n_nrm=512, pintor=pinta_linho, tipo="linho pintado",
             uso="tira de mortalha do cajado: trama fina, encardida, beirada puída"),
        dict(mat="cinza_mortalha__couro", n=1024, n_nrm=512, pintor=pinta_couro, ladrilho=couro, tipo="couro pintado",
             uso="capa do livro, amarras, tiras (couro escuro, quina gasta)"),
        dict(mat="ferro", n=1024, n_nrm=1024, pintor=pinta_ferro, tipo="ferro pintado", uso=FERRO["uso"]),
        dict(mat="osso", n=1024, n_nrm=512, pintor=pinta_osso(0.86), tipo="osso pintado",
             uso="crânio do abade e anel (com a luz das órbitas derramada), rosário e ossos do escapulário"),
        dict(mat="osso__velho", n=1024, n_nrm=1024, pintor=pinta_osso(0.62), tipo="osso pintado",
             uso="coluna do cajado (madeira que vira osso, vértebras 1 a 5) e crânio do peregrino no cinto"),
        dict(mat="pele", n=1024, n_nrm=512, pintor=pinta_pele, ladrilho=pele, tipo="pele pintada",
             uso="rosto na sombra do capuz, pescoço, mão esquerda"),
        dict(mat="cinza_mortalha__pelo", n=512, n_nrm=0, pintor=pinta_barba, ladrilho=pelo, tipo="pelo pintado",
             uso="barba por fazer, na sombra do capuz"),
        dict(mat="necrose", n=512, n_nrm=0, pintor=pinta_necrose, tipo="pele pintada", uso="mão e antebraço direitos"),
        dict(mat="olhos", n=256, n_nrm=0, pintor=pinta_olhos, tipo="olho pintado", uso="íris acesa, branco escuro"),
        dict(mat="espectral", n=512, n_nrm=0, pintor=pinta_brilho, tipo="brilho", uso="veias, órbitas, runa, tinteiro"),
        dict(mat="espectral__alma", n=256, n_nrm=0, pintor=pinta_alma, tipo="chama pintada",
             uso="almas: núcleo claro, pontas transparentes"),
    ]
    it += itens_armadura(couro)
    return [i for i in it if i["mat"] in usados]


def _papeis(ob, listas, peca_de_vertice):
    """
    Papel de cada peça solta de ferro, pela peça do design e pela forma:
      campainha: sino (a maior), badalo e haste dele (dentro do sino), elos/argola/asa (o resto);
      cajado_haste: ponteira (a maior), cravos (< 1 cm²), arame (o resto);
      livro_capa: cravos (< 1 cm²), argola (toro de 40 faces), placas (cantoneiras, tiras, fecho...);
      corrente: elos; tinteiro_chifre: placas (aro e bocal).
    Devolve [papel] e a geometria de apoio (eixo do sino, ponta da ponteira).
    """
    me, mw = ob.data, ob.matrix_world
    info = []
    for faces in listas:
        vs = {v for f in faces for v in me.polygons[f].vertices}
        pts = [mw @ me.vertices[v].co for v in vs]
        peca = max(set(peca_de_vertice[v] for v in vs), key=lambda nm: sum(peca_de_vertice[v] == nm for v in vs))
        info.append(dict(peca=peca, nf=len(faces), area=sum(me.polygons[f].area for f in faces),
                         c=sum(pts, Vector()) / len(pts), pts=pts))
    papeis = [None] * len(listas)
    apoio = {}
    por_peca = {}
    for i, d in enumerate(info):
        por_peca.setdefault(d["peca"], []).append(i)
    for peca, ids in por_peca.items():
        maior = max(ids, key=lambda i: info[i]["area"])
        if peca == "campainha":
            sino = info[maior]
            mn = Vector([min(p[k] for p in sino["pts"]) for k in range(3)])
            mx = Vector([max(p[k] for p in sino["pts"]) for k in range(3)])
            dentro = lambda c: all(mn[k] + 0.003 < c[k] < mx[k] - 0.003 for k in range(3))  # noqa: E731
            fora = [i for i in ids if i != maior and not dentro(info[i]["c"])]
            topo = sum((info[i]["c"] for i in fora), Vector()) / max(len(fora), 1)
            eixo = (sino["c"] - topo).normalized()
            t = [(p - sino["c"]).dot(eixo) for p in sino["pts"]]
            apoio["sino"] = (sino["c"], eixo, max(t))
            for i in ids:
                papeis[i] = ("sino" if i == maior else
                             ("badalo" if info[i]["nf"] >= 20 else "badalo_haste") if dentro(info[i]["c"]) else "elo")
        elif peca == "cajado_haste":
            todos = [mw @ v.co for v in me.vertices]
            centro = sum(todos, Vector()) / len(todos)
            apoio["ponta"] = max(info[maior]["pts"], key=lambda p: (p - centro).length)
            for i in ids:
                papeis[i] = "ponteira" if i == maior else ("cravo" if info[i]["area"] < 1e-4 else "arame")
        elif peca == "livro_capa":
            for i in ids:
                papeis[i] = "cravo" if info[i]["area"] < 1e-4 else ("elo" if info[i]["nf"] == 40 else "placa")
        elif peca == "corrente":
            for i in ids:
                papeis[i] = "elo"
        else:
            for i in ids:
                papeis[i] = "placa"
    return papeis, info, apoio


def ferro_por_texel(campos):
    """Exposição (onde o metal aparece), fração escura, grupo e terra por texel (para T.ferro_gasto)."""
    N = len(campos["pos"])
    expo = np.full(N, 0.3, np.float32)
    terra = np.zeros(N, np.float32)
    grupo = np.zeros(N, np.int32)
    alvo = np.full(N, FERRO["alvo"]["ferragens"], np.float32)
    papel_t = np.empty(N, object)
    peca_t = np.empty(N, object)
    mat = bpy.data.materials[campos["mat"]]
    for k, ob in enumerate(campos["objs"]):
        st = campos["obj"] == k
        if not st.any():
            continue
        idx = {i for i, m in enumerate(ob.data.materials) if m and m.name == mat.name}
        faces = [p.index for p in ob.data.polygons if p.material_index in idx]
        de_face, listas = T.componentes(ob, faces)
        ids, vals = _pecas(ob)
        nome_id = {v: n for n, v in ids.items()}
        papeis, info, apoio = _papeis(ob, listas, [nome_id.get(v) for v in vals])
        comp = np.array([de_face[f] for f in campos["face"][st]])
        pos = campos["pos"][st]
        pap = np.array(papeis, object)[comp]
        pec = np.array([d["peca"] for d in info], object)[comp]
        e = np.full(len(pos), 0.3, np.float32)
        tr = np.zeros(len(pos), np.float32)
        # arestas vivas (placas e ponteira): o metal aparece primeiro na quina e some em ~4 mm
        sel = (pap == "placa") | (pap == "ponteira")
        if sel.any():
            d = T.dist_pontos(pos[sel], T.arestas_vivas(ob, faces), 0.05)
            e[sel] = 0.15 + 0.85 * np.exp(-d / 0.004)
        # elos, argolas e asa: polidos onde roçam uns nos outros
        sel = pap == "elo"
        if sel.any():
            d = T.dist_outras_pecas(pos[sel], comp[sel], ob, faces, de_face, 0.008)
            e[sel] = 0.25 + 0.75 * np.exp(-(d / 0.003) ** 2)
        e[pap == "cravo"] = 0.95
        e[pap == "badalo"] = 0.95
        e[pap == "badalo_haste"] = 0.55
        e[pap == "arame"] = 0.10
        if "sino" in apoio:
            # lábio: o ~1,5 cm de baixo por fora; por dentro, a faixa onde o badalo bate (até ~3,5 cm).
            # O resto do sino fica com a crosta de terra das covas por cima da carepa.
            c, eixo, tmax = apoio["sino"]
            sel = pap == "sino"
            rel = pos[sel] - np.array(c)
            t = rel @ np.array(eixo)
            radial = rel - t[:, None] * np.array(eixo)[None, :]
            dentro = np.einsum("ij,ij->i", campos["nrm"][st][sel], radial) < 0
            labio = np.where(dentro, T.suave_degrau(tmax - 0.035, tmax - 0.015, t),
                             T.suave_degrau(tmax - 0.020, tmax - 0.006, t))
            e[sel] = 0.10 + 0.75 * labio
            tr[sel] = 0.85 * (1 - labio)
        if "ponta" in apoio:                    # ponteira: raspada no chão na ponta, terra logo acima
            sel = pap == "ponteira"
            d = np.linalg.norm(pos[sel] - np.array(apoio["ponta"]), axis=1)
            e[sel] = np.maximum(e[sel], T.suave_degrau(0.014, 0.006, d))
            tr[sel] = np.exp(-d / 0.03)
        expo[st], terra[st], papel_t[st], peca_t[st] = e, tr, pap, pec
    # a fração escura é calibrada por peça do design (corrente, livro, cajado, tinteiro: 50%;
    # campainha: 65%). O arame fica à parte: preso sob as amarras, quase todo coberto (85%).
    grupos = {}
    for i, (pc, pp) in enumerate(zip(peca_t.tolist(), papel_t.tolist())):
        chave = "arame" if pp == "arame" else pc
        grupo[i] = grupos.setdefault(chave, len(grupos))
        alvo[i] = FERRO["alvo"].get(chave, FERRO["alvo"]["ferragens"])
    campos["papel"], campos["peca_texel"], campos["grupos"], campos["exposto"] = papel_t, peca_t, grupos, expo
    return dict(exposicao=expo, alvo_escuro=alvo, grupo=grupo, terra=terra)


PAL_FERRO = 0.0  # linear da paleta (preenchido em aplicar_materiais)


def gerador_ferro(campos, **p):
    cor, rug, h, met, cob = T.ferro_gasto(campos, **p)
    # v2: o ferro tem que refletir. A camada escura vira pátina METÁLICA (escura nos vales da
    # lasca), e o exposto, metal polido claro; só o fundo da fresta perde o brilho.
    ex = met.copy()
    grao = T.ruido3(campos["pos"], 0.004, 23, 3)
    esc = 0.13 + 0.16 * grao + 0.9 * (cor - float(np.median(cor[ex < 0.5])) if (ex < 0.5).any() else 0.0)
    cor = np.clip(esc, 0.07, 0.36) * (1 - ex) + np.clip(0.86 + 0.14 * grao, 0, 1) * ex
    rug = (0.44 + 0.14 * grao) * (1 - ex) + (0.24 + 0.10 * grao) * ex
    met = 0.88 * (1 - ex) + 1.0 * ex
    h = 0.35 * h
    nomes = {v: k for k, v in campos["grupos"].items()}
    est = {"escuro_por_grupo": {nomes[g]: v for g, v in cob.items()}}
    for chave, rot in (("peca_texel", "escuro_por_peca"), ("papel", "escuro_por_papel")):
        lab = campos[chave]
        est[rot] = {str(nm): round(float(1 - ex[lab == nm].mean()), 3) for nm in sorted(set(lab.tolist()))}
    # faixas medidas fora da transição (1–2 texels de borda, onde as duas camadas se misturam)
    img = T.srgb(cor)               # detalhe como valor na imagem (a leitura do design)
    for rot, sel in (("camada_escura", ex < 0.02), ("metal_exposto", ex > 0.98)):
        est[rot] = {"detalhe_img": [round(float(np.percentile(img[sel], q)), 3) for q in (1, 50, 99)],
                    "efetivo_srgb": [round(float(T.srgb(np.percentile(cor[sel], q) * PAL_FERRO) * 255))
                                     for q in (1, 50, 99)],
                    "rug": [round(float(np.percentile(rug[sel], q)), 3) for q in (1, 50, 99)]}
    est["transicao_texels"] = round(float(((ex >= 0.02) & (ex <= 0.98)).mean()), 3)
    return cor, rug, h, met, est


# o que não passa por `texturas.py`: a pintura dos kits (kits/pintura.py) e a malha do corpo (estudio/setup.sh)
LINHA_KITS = ("| pintura dos kits 1 a 6 (couro, corda, madeira, ferro, cera, aço, latão, bronze, ouro, prata, esmalte e letras, cristal, trepadeira, ossos) "
              "| gerada pelo estúdio | `kits/pintura.py` | CC0 (gerada pelo estúdio) | 2026-12-22 | `kit<nível>_<encaixe>` nos `.glb` de `kits/glb/` |\n")
BASE_HUMANA = """
## Base humana (malha, não textura)

| Asset | Fonte | Link | Licença | Onde foi usada |
|---|---|---|---|---|
| Base humana do MakeHuman: malha, alvos de anatomia, esqueleto e pesos (pacote de dados do MPFB2) | MakeHuman Community | http://www.makehumancommunity.org (projeto) e https://github.com/makehumancommunity/mpfb2 (dados, versão `30c159e4`) | CC0 1.0 (`LICENSE.ASSETS.md` do repositório) | corpo, rosto, mãos e esqueleto do personagem |

Só os dados são usados: o código do MPFB2, que tem outra licença, não roda nem é distribuído aqui.
"""


def escrever_licencas():
    t = T.tabela_licencas("Venâncio Cardo")
    corte = t.index("\nLicença das bibliotecas")
    (AQUI / "licencas.md").write_text(t[:corte] + LINHA_KITS + t[corte:].rstrip("\n") + "\n" + BASE_HUMANA, encoding="utf-8")


def _bsdf(nome):
    return next(n for n in bpy.data.materials[nome].node_tree.nodes if n.type == "BSDF_PRINCIPLED")


# peças que trocam com o kit (kits/kits.py, DE_PECA): a sombra delas não pode ficar pintada no pano, que é de todos os níveis
TROCAVEIS = ("ombreira_esquerda", "ombreira_direita", "ombreira_correias", "escapulario_coluna", "bracadeira", "cajado_haste", "campainha")
# panos soltos: o AO é o do próprio pano (dobra, raiz do pescoço). O que balança por cima (escapulário, livro, crânio, mão) deixava blocos escuros
# de borda reta na saia, errados assim que ela se mexe; fica só `CONTATO_SOLTO` disso, bem borrado
# (a manga fica junto da mozeta: a sombra sob a barra dela é de peça que anda junto)
SOLTOS = {"osso__tunica": ("habito_saia",), "osso__la": ("manga_esquerda", "capuz", "capuz_forro", "mozeta")}
CONTATO_SOLTO = 0.35
CONTATO = 0.30          # quanto da sombra delas fica no pano: uma oclusão suave de contato, comum aos 6 níveis


@contextlib.contextmanager
def ao_sem_trocaveis():
    """Nos PANOS, o AO é assado de novo sem as peças trocáveis; a diferença volta só em parte (`CONTATO`) e borrada."""
    assar = T.assar_ao

    def f_(ns, distancia=0.20, amostras=48, ocultar=()):
        com = assar(ns, distancia, amostras, ocultar)
        panos = {k: v for k, v in ns.items() if k in PANOS}
        volta = []
        for ob in [o for o in bpy.data.objects if o.type == "MESH" and o.get("pecas")]:
            ids, vals = _pecas(ob)
            m = np.isin(vals, [i for n, i in ids.items() if n in TROCAVEIS])
            if m.any():
                co = np.zeros(len(m) * 3, np.float32)
                ob.data.vertices.foreach_get("co", co)
                longe = co.reshape(-1, 3).copy()
                longe[m] += 50.0                                         # sai do alcance do raio sem mexer na malha
                ob.data.vertices.foreach_set("co", longe.ravel())
                ob.data.update()
                volta.append((ob, co))
        if not (panos and volta):
            return com
        sem = assar(panos, distancia, amostras, ocultar)
        for ob, co in volta:
            ob.data.vertices.foreach_set("co", co)
            ob.data.update()
        for k, a in sem.items():
            m = a > 0.02                                                 # fora das ilhas o assado é zero
            x, y = (T._borrar_mascara(q, m, 2.0) for q in (com[k], a))
            perda = np.where(m, np.clip(1.05 * (1 - x / np.maximum(y, 0.05)) - 0.05, 0, 1), 0)
            com[k] = a * (1 - CONTATO * perda)
            print("[materiais] sombra de peça trocável tirada do pano:", k, "texels", round(float((perda[m] > 0.1).mean()), 3))
        soltos = {k: v for k, v in ns.items() if k in SOLTOS}
        roupa = bpy.data.objects.get("roupa")
        if not soltos or roupa is None:
            return com
        ids, vals = _pecas(roupa)
        co = np.zeros(len(vals) * 3, np.float32)
        roupa.data.vertices.foreach_get("co", co)
        so = co.reshape(-1, 3).copy()
        grupo = {ids[n]: 1 + i for i, g in enumerate(SOLTOS.values()) for n in g if n in ids}
        so[:, 0] += 50.0 * np.array([grupo.get(x, 0) for x in vals], np.float32)              # cada grupo longe dos outros
        roupa.data.vertices.foreach_set("co", so.ravel())
        roupa.data.update()
        proprio = assar(soltos, distancia, amostras, tuple(o.name for o in bpy.data.objects if o.type == "MESH" and o is not roupa))
        roupa.data.vertices.foreach_set("co", co)
        roupa.data.update()
        for k, a in proprio.items():
            m = a > 0.02
            x, y = (T._borrar_mascara(q, m, 2.0) for q in (com[k], a))
            perda = T._borrar_mascara(np.where(m, np.clip(1 - x / np.maximum(y, 0.05), 0, 1), 0).astype(np.float32), m, 0.012 * a.shape[0])
            com[k] = a * (1 - CONTATO_SOLTO * perda)
        return com
    T.assar_ao = f_
    try:
        yield
    finally:
        T.assar_ao = assar


def aplicar_materiais(pasta=AQUI):
    global PAL_FERRO
    print("[materiais] superfícies (faces):", {**separar_superficies(), **adotar_armadura()})
    print("[materiais] UV em metros (unidades/m):", uv_em_metros())
    usados = {m.name for o in bpy.data.objects if o.type == "MESH" for m in o.data.materials if m}
    for nome in ("olhos", "espectral", "espectral__alma"):
        if nome in usados:
            _bsdf(nome).inputs["Emission Strength"].default_value = EMISSAO[nome]
    if "ferro" in usados:
        c = _bsdf("ferro").inputs["Base Color"].default_value
        PAL_FERRO = 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
    print("[materiais] pano reaberto sem cisalhar (faces):", abrir_pano())
    itens = itens_pintados(usados)
    pintados = {i["mat"] for i in itens}
    with ao_sem_trocaveis():
        T.pintar_pecas(itens, ocultar_ao=("almas",))
    for nome, cfg in TEXTURAS.items():
        if nome not in usados or nome in pintados or cfg is None:
            continue
        tipo, escala, opc = cfg
        T.aplicar(bpy.data.materials[nome], tipo, escala, **dict(opc))
    for nome in PELES:
        if nome in usados:
            _bsdf(nome).inputs["Specular IOR Level"].default_value = 0.35
    for nome in PANOS:
        if nome in usados:
            b = _bsdf(nome)
            b.inputs["Specular IOR Level"].default_value = 0.125      # = specularFactor 0,25 no glTF
            if not b.inputs["Roughness"].is_linked:
                b.inputs["Roughness"].default_value = 0.96
    if "espectral__alma" in usados:                                   # uma camada só: sem ordenar frente e fundo
        bpy.data.materials["espectral__alma"].use_backface_culling = True
    sem = sorted(usados - set(TEXTURAS) - pintados)
    if sem:
        raise RuntimeError(f"Materiais sem textura definida: {sem}")
    # O modelo.py reescreve o UV ATIVO do pano em metros depois daqui: a camada ativa passa a ser
    # a de metros e o atlas (1ª camada, a de render) fica intacto.
    for ob in bpy.data.objects:
        if ob.type == "MESH" and T.UV_M in ob.data.uv_layers:
            ob.data.uv_layers.active = ob.data.uv_layers[T.UV_M]
    T.registrar_no_fbx()
    escrever_licencas()
    for r in T.REGISTRO:
        print(f"[materiais] {r['material']:24s} {r['tipo']:12s} {r['origem']:12s} "
              f"{'atlas' if r.get('unico') else 'ladrilho'} {r['escala_m'] * 100:5.1f} cm  {r['n']} px  rug {r['rug']}")
        if r.get("estat"):
            print("[materiais]   ", json.dumps(r["estat"], ensure_ascii=False))
    return T.REGISTRO
