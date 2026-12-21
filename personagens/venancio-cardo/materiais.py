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
4. Ferro: textura ÚNICA (T.aplicar_unico, atlas só do ferro, ~0,44 mm por texel), porque
   o desgaste segue a peça: metal claro (#8A8C90, metálico 1) nas arestas, cravos, contato
   dos elos, lábio do sino, badalo e ponta da ponteira; carepa de forja, ferrugem fina e
   terra (não metal) no resto, 50% das ferragens e 65% da campainha (ferro_por_texel).
5. Registra o "assar" do FBX (cor, rugosidade e, no ferro, o metálico) e escreve licencas.md.
"""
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

# material: (tipo do gerador, escala do ladrilho em m, opções)
#   n = px do ladrilho; rug = rugosidade média (None = a do design); biblioteca =
#   (fonte, asset, {escala_m da foto, extra, girar...}); o gerador é o plano B.
TEXTURAS = {
    # ---- lã do hábito: foto (sarja espinha-de-peixe), 27 cm por ladrilho, fio ~1 mm
    "habito": ("la_grossa", 0.03, dict(
        n=1024, biblioteca=(PH, "poly_wool_herringbone", {"escala_m": 0.27, "contraste": 1.2}),
        uso="hábito, mangas, saia, meias, capuz (lã grossa em sarja)")),
    # barra: a lã desce para 0,65–0,75 e a lama seca fica no teto (0,90–1,0, fendas mais escuras),
    # para a lama ler sem cor nova (design, materiais_notas 3)
    "habito__barra": ("la_com_lama", 0.03, dict(
        n=1024, rug=0.97, biblioteca=(PH, "poly_wool_herringbone",
                                      {"escala_m": 0.27, "contraste": 1.2, "extra": "lama",
                                       "faixas": {"base": (0.65, 0.75), "extra": (0.90, 1.0)}}),
        uso="barra da saia, ~15 cm (lã puída a 0,65–0,75 e lama seca no teto)")),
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
    # ---- ferro: textura ÚNICA (atlas próprio, ver FERRO e ferro_por_texel), não ladrilho
    # ---- pele
    "pele": ("pele", 0.04, dict(n=512, forca=3.0, uso="corpo: rosto, pescoço, mão esquerda (poros e sulcos)")),
    "necrose": ("pele_morta", 0.06, dict(n=512, forca=3.0, uso="mão e antebraço direitos (pele morta, lisa)")),
    "vermelho_rubrica": ("seda", 0.012, dict(n=512, rug=0.5, forca=2.0, uso="fita do livro (seda)")),
}
# Ferro (design, materiais_notas 1): metal claro (#8A8C90, metálico 1) só onde gasta; o resto é
# carepa de forja, ferrugem fina e terra, não metal (ORM B = 0). Fração escura por grupo:
FERRO = dict(n=1024, alvo={"campainha": 0.65, "ferragens": 0.50, "arame": 0.85},
             uso="campainha, corrente, cantoneiras, fecho, tiras, cravos, argolas, ponteira, arame, aro "
                 "(carepa de forja e ferrugem; metal exposto nas arestas, cravos, contato dos elos, "
                 "lábio do sino, badalo e ponta da ponteira)")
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
    mat = bpy.data.materials["ferro"]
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
    campos["papel"], campos["peca_texel"], campos["grupos"] = papel_t, peca_t, grupos
    return dict(exposicao=expo, alvo_escuro=alvo, grupo=grupo, terra=terra)


PAL_FERRO = 0.0  # linear da paleta (preenchido em aplicar_materiais)


def gerador_ferro(campos, **p):
    cor, rug, h, met, cob = T.ferro_gasto(campos, **p)
    nomes = {v: k for k, v in campos["grupos"].items()}
    est = {"escuro_por_grupo": {nomes[g]: v for g, v in cob.items()}}
    for chave, rot in (("peca_texel", "escuro_por_peca"), ("papel", "escuro_por_papel")):
        lab = campos[chave]
        est[rot] = {str(nm): round(float(1 - met[lab == nm].mean()), 3) for nm in sorted(set(lab.tolist()))}
    # faixas medidas fora da transição (1–2 texels de borda, onde as duas camadas se misturam)
    img = T.srgb(cor)               # detalhe como valor na imagem (a leitura do design)
    for rot, sel in (("camada_escura", met < 0.02), ("metal_exposto", met > 0.98)):
        est[rot] = {"detalhe_img": [round(float(np.percentile(img[sel], q)), 3) for q in (1, 50, 99)],
                    "efetivo_srgb": [round(float(T.srgb(np.percentile(cor[sel], q) * PAL_FERRO) * 255))
                                     for q in (1, 50, 99)],
                    "rug": [round(float(np.percentile(rug[sel], q)), 3) for q in (1, 50, 99)]}
    est["transicao_texels"] = round(float(((met >= 0.02) & (met <= 0.98)).mean()), 3)
    return cor, rug, h, met, est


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
    if "ferro" in usados:
        global PAL_FERRO
        c = bpy.data.materials["ferro"].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value
        PAL_FERRO = 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
        T.aplicar_unico(bpy.data.materials["ferro"], gerador_ferro, n=FERRO["n"], tipo="ferro_gasto",
                        uso=FERRO["uso"], por_campos=ferro_por_texel)
    for nome in PELES:
        if nome in usados:
            b = next(n for n in bpy.data.materials[nome].node_tree.nodes if n.type == "BSDF_PRINCIPLED")
            b.inputs["Specular IOR Level"].default_value = 0.35
    sem = sorted(usados - set(TEXTURAS) - set(LIMPOS) - {"ferro"})
    if sem:
        raise RuntimeError(f"Materiais sem textura definida: {sem}")
    T.registrar_no_fbx()
    escrever_licencas()
    for r in T.REGISTRO:
        print(f"[materiais] {r['material']:24s} {r['tipo']:12s} {r['origem']:12s} "
              f"{'atlas' if r.get('unico') else 'ladrilho'} {r['escala_m'] * 100:5.1f} cm  {r['n']} px  rug {r['rug']}")
        if r.get("estat"):
            print("[materiais]   ", json.dumps(r["estat"], ensure_ascii=False))
    return T.REGISTRO
