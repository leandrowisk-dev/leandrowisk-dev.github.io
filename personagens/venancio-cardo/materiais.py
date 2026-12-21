"""Materiais e texturas de Venâncio Cardo (setor Materiais). Ver materiais.md.

Chamado pelo modelo.py logo antes das saídas (gerar_saidas_rig ou o modo
VENANCIO_RAPIDO): `materiais.aplicar_materiais(AQUI)`.

O que faz, nesta ordem:
1. Variantes de desgaste (mesma cor da paleta, outra superfície):
   - `habito__barra`: os ~15 cm de baixo da saia, que seguem os dentes da barra
     (lã puída com lama seca);
   - `habito__gasto`: o hábito em volta dos cotovelos (lã lustrosa e achatada);
   - `osso__velho`: o crânio do peregrino no cinto (baço, com terra nas suturas).
2. UV em metros: o corpo e os props mantêm as ilhas (MakeHuman e props.py),
   reescaladas para 1 unidade = 1 m; a roupa recebe `uv_mundo` (prisma de 8 lados,
   V = altura).
3. Uma textura por material (tabela TEXTURAS), com a escala física do ladrilho.
   Olhos e espectral ficam limpos (emissivos, sem textura).
4. Registra o "assar" do FBX e escreve licencas.md.
"""
import json
import math
import pathlib
import sys

import bpy
from mathutils import Vector

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[1] / "estudio"))
import texturas as T  # noqa: E402

P = "mixamorig:"
PH = "polyhaven"

# material: (tipo do gerador, escala do ladrilho em m, opções)
#   n = px do ladrilho; rug = rugosidade média (None = a do design); biblioteca =
#   (fonte, asset, {escala_m da foto, extra, girar...}); o gerador é o plano B.
TEXTURAS = {
    # ---- lã do hábito: foto (sarja espinha-de-peixe), 27 cm por ladrilho, fio ~1 mm
    "habito": ("la_grossa", 0.03, dict(
        n=1024, biblioteca=(PH, "poly_wool_herringbone", {"escala_m": 0.27, "contraste": 1.2}),
        uso="hábito, mangas, saia, meias, capuz (lã grossa em sarja)")),
    "habito__barra": ("la_com_lama", 0.03, dict(
        n=1024, rug=0.97, biblioteca=(PH, "poly_wool_herringbone",
                                      {"escala_m": 0.27, "contraste": 1.2, "extra": "lama"}),
        uso="barra da saia, ~15 cm (lã puída e lama seca)")),
    "habito__gasto": ("la_grossa", 0.03, dict(
        n=1024, rug=0.72, forca_normal=0.55,
        biblioteca=(PH, "poly_wool_herringbone", {"escala_m": 0.27, "contraste": 1.2}),
        uso="cotovelos (lã lustrosa e achatada pelo uso)")),
    # ---- pano preto e lã feltrada: a mesma foto de lã batida (caban), cores e rugosidades diferentes
    "tinta_preta": ("la_feltrada", 0.05, dict(
        n=512, biblioteca=(PH, "caban", {"escala_m": 0.27}),
        uso="forro do capuz e estola (lã tingida de preto, fosca)")),
    "cinza_mortalha__la": ("la_feltrada", 0.05, dict(
        n=512, biblioteca=(PH, "caban", {"escala_m": 0.27}),
        uso="mozeta (lã feltrada)")),
    # ---- linho grosso de trama aberta, encardido de terra
    "cinza_mortalha": ("linho", 0.03, dict(
        n=512, biblioteca=(PH, "hessian_230", {"escala_m": 0.27, "extra": "encardido"}),
        uso="panos dos pés (linho de mortalha, trama aberta, encardido)")),
    "cinza_mortalha__corda": ("corda", 0.025, dict(n=512, uso="cinto e cordão do crânio (cânhamo)")),
    "cinza_mortalha__pelo": ("pelo", 0.04, dict(n=512, rug=0.7, uso="barba por fazer")),
    # ---- couro, madeira queimada e chifre
    "tinta_preta__couro": ("couro", 0.03, dict(
        n=512, rug=0.55, biblioteca=(PH, "fabric_leather_02", {"escala_m": 0.30, "contraste": 1.3}),
        uso="capa do livro, amarras do cajado, tira do tinteiro (couro gasto e riscado)")),
    "tinta_preta__madeira": ("madeira", 0.06, dict(
        n=512, rug=0.78, forca=5.0, rachas=1.0, carvao=1.0,
        biblioteca=(PH, "flamed_black_veneer", {"escala_m": 0.35, "girar": True, "extra": "rachas",
                                                "contraste": 1.3}),
        uso="haste do cajado (freixo escurecido a fogo; veio ao longo da haste, rachas)")),
    "tinta_preta__chifre": ("chifre", 0.05, dict(n=512, rug=0.38, uso="tinteiro (chifre polido, estrias)")),
    "tinta_preta__pele": ("pele", 0.04, dict(n=512, rug=0.75, forca=3.0, uso="pontas dos dedos (tinta seca, fosca)")),
    # ---- osso, pergaminho e pena
    "osso": ("osso", 0.06, dict(n=512, rug=0.55, rachas=0.6,
                                uso="crânio do abade, ossos da estola, rosário (relíquias alisadas)")),
    "osso__velho": ("osso", 0.06, dict(n=512, rug=0.8, rachas=1.0, sujeira=1.0, media=0.85,
                                       uso="crânio do peregrino no cinto (baço, terra nas suturas)")),
    "osso__pergaminho": ("pergaminho", 0.15, dict(n=512, rug=0.82, forca=2.0, uso="folhas do livro")),
    "osso__pena": ("pena", 0.03, dict(n=512, rug=0.6, uso="pena de ganso")),
    # ---- ferro: procedural (as fotos CC0 são chapa pintada ou ferrugem pesada)
    "ferro": ("ferro", 0.08, dict(n=512, forca=3.0,
                                 uso="campainha, corrente, cantoneiras, ponteira, aro (ferro fosco, ferrugem fina)")),
    # ---- pele
    "pele": ("pele", 0.04, dict(n=512, forca=3.0, uso="corpo: rosto, pescoço, mão esquerda (poros e sulcos)")),
    "necrose": ("pele_morta", 0.06, dict(n=512, forca=3.0, uso="mão e antebraço direitos (pele morta, lisa)")),
    "vermelho_rubrica": ("seda", 0.012, dict(n=512, rug=0.5, forca=2.0, uso="fita do livro (seda)")),
}
LIMPOS = ("olhos", "espectral")          # emissivos: sem textura
PELES = ("pele", "necrose", "tinta_preta__pele")   # specular 0,35 (F0 2,8%, guia seção 1)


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


def variantes_de_desgaste(arm):
    roupa, acess = bpy.data.objects["roupa"], bpy.data.objects["acessorios"]
    rel = {}
    # barra: os 15 cm de baixo da saia, medidos do dente mais baixo em cada setor (48 setores)
    barra = _variante("habito", "habito__barra")
    i_b = _slot(roupa, barra)
    saia = _faces_da_peca(roupa, "habito_saia", "habito")
    vs = {v for p in saia for v in p.vertices}
    co = roupa.data.vertices
    cx = sum(co[v].co.x for v in vs) / len(vs)
    cy = sum(co[v].co.y for v in vs) / len(vs)
    setor = lambda q: int(((math.atan2(q.y - cy, q.x - cx) + math.pi) / (2 * math.pi)) * 48) % 48  # noqa: E731
    fundo = [9.0] * 48
    for v in vs:
        s = setor(co[v].co)
        fundo[s] = min(fundo[s], co[v].co.z)
    n_b = 0
    for p in saia:
        c = p.center
        if c.z < fundo[setor(c)] + 0.15:
            p.material_index = i_b
            n_b += 1
    rel["habito__barra"] = n_b
    # cotovelos: hábito a até 8 cm da junta do cotovelo (pose de descanso)
    gasto = _variante("habito", "habito__gasto")
    i_g = _slot(roupa, gasto)
    inv = roupa.matrix_world.inverted()
    cot = [inv @ (arm.matrix_world @ arm.data.bones[P + lado + "ForeArm"].head_local) for lado in ("Left", "Right")]
    i_h = [i for i, m in enumerate(roupa.data.materials) if m and m.name == "habito"]
    n_g = 0
    for nome in ("habito_tronco", "manga_esquerda", "manga_direita"):
        for p in _faces_da_peca(roupa, nome):
            if p.material_index in i_h and min((p.center - c).length for c in cot) < 0.08:
                p.material_index = i_g
                n_g += 1
    rel["habito__gasto"] = n_g
    # crânio do peregrino: o único osso velho e sujo
    velho = _variante("osso", "osso__velho")
    i_v = _slot(acess, velho)
    n_v = 0
    for p in _faces_da_peca(acess, "cranio_cinto", "osso"):
        p.material_index = i_v
        n_v += 1
    rel["osso__velho"] = n_v
    return rel


def uv_em_metros():
    dens = {}
    for nome in ("corpo", "cajado", "acessorios"):
        ob = bpy.data.objects[nome]
        T.uv_metros(ob)
        dens[nome] = round(T.densidade_uv(ob), 3)
    roupa = bpy.data.objects["roupa"]
    T.uv_mundo(roupa, 1.0)
    # mangas: o prisma gira em volta do braço (T-pose), para o pano correr ao longo dele
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    for peca, lado in (("manga_esquerda", "Left"), ("manga_direita", "Right")):
        a = arm.data.bones[P + lado + "Arm"].head_local
        b = arm.data.bones[P + lado + "Hand"].head_local
        eixo = (arm.matrix_world.to_3x3() @ (b - a)).normalized()
        T.uv_mundo(roupa, 1.0, [p.index for p in _faces_da_peca(roupa, peca)], eixo=eixo)
    dens["roupa"] = round(T.densidade_uv(roupa), 3)
    return dens


def escrever_licencas():
    (AQUI / "licencas.md").write_text(T.tabela_licencas("Venâncio Cardo"), encoding="utf-8")


def aplicar_materiais(pasta=AQUI):
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    rel = variantes_de_desgaste(arm)
    print("[materiais] faces nas variantes de desgaste:", rel)
    print("[materiais] UV em metros (unidades/m):", uv_em_metros())
    usados = {m.name for o in bpy.data.objects if o.type == "MESH" for m in o.data.materials if m}
    for nome, (tipo, escala, opc) in TEXTURAS.items():
        if nome not in usados:
            print(f"[materiais] {nome}: sem faces no modelo, pulado")
            continue
        opc = dict(opc)
        T.aplicar(bpy.data.materials[nome], tipo, escala, **opc)
    for nome in PELES:
        if nome in usados:
            b = next(n for n in bpy.data.materials[nome].node_tree.nodes if n.type == "BSDF_PRINCIPLED")
            b.inputs["Specular IOR Level"].default_value = 0.35
    sem = sorted(usados - set(TEXTURAS) - set(LIMPOS))
    if sem:
        raise RuntimeError(f"Materiais sem textura definida: {sem}")
    T.registrar_no_fbx()
    escrever_licencas()
    for r in T.REGISTRO:
        print(f"[materiais] {r['material']:24s} {r['tipo']:12s} {r['origem']:12s} "
              f"ladrilho {r['escala_m'] * 100:5.1f} cm  {r['n']} px  rug {r['rug']}")
    return T.REGISTRO
