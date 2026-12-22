"""Modelo 3D do Lacaio do Ermo: esqueleto osso por osso, capa de junco, linho e roçadoura.

    python3 personagens/lacaio-do-ermo/modelo.py                  tudo: cheia, leve, imagens, medidas
    ... modelo.py cheia | leve                                    só uma versão (sem as imagens com o dono)
    ... modelo.py alta SAIDA.blend                                malha ALTA + baixa cheia, para assar
    ... modelo.py imagens | topo                                  refaz as imagens a partir dos .glb
LACAIO_CACHE=pasta guarda as malhas prontas entre execuções; sem ela, refaz do zero.

Módulos: campo.py (campos de distância), cranio.py, ossos.py, capa.py, linho.py (formas),
baixa.py (malhas baixas), uv.py (atlas), pose.py (IK e pose parada), props.py (roçadoura).
"""
import hashlib
import json
import math
import pathlib
import sys

AQUI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI), str(AQUI.parents[1] / "estudio")]
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

import baixa as B  # noqa: E402
import blender_lib as bl  # noqa: E402
import capa as K  # noqa: E402
import cranio as CR  # noqa: E402
import humano as H  # noqa: E402
import linho as LN  # noqa: E402
import ossos as O  # noqa: E402
import pose as PO  # noqa: E402
import uv as U  # noqa: E402
from campo import liso, malhar, maiores  # noqa: E402

P = "mixamorig:"
design = bl.carregar_design(AQUI)
NOME = design["nome"]
ORDEM = ("capa_junco", "linho", "cranio", "pescoco", "costelas", "coluna", "bacia", "femures", "canelas", "pes", "umeros", "antebracos", "linha_antebraco", "maos")


# ==========================================================================
# Rig: o do Venâncio x 0,942 (52 ossos Mixamo, T-pose) + 6 ossos do Lacaio
# ==========================================================================
def criar_rig():
    dono = json.loads((AQUI.parent / "venancio-cardo" / "design.json").read_text(encoding="utf-8"))
    corpo, arm = H.criar_humano(dono["humano"], bl.material("tmp", "#808080"), altura_m=design["altura_m"])
    H.tpose(arm)
    bpy.data.objects.remove(corpo, do_unlink=True)
    bpy.data.materials.remove(bpy.data.materials["tmp"])
    for k, osso in {"quadril": "LeftUpLeg", "joelho": "LeftLeg", "tornozelo": "LeftFoot", "dedos_pe": "LeftToeBase", "ombro": "LeftArm", "cotovelo": "LeftForeArm",
                    "punho": "LeftHand", "Spine": "Spine", "Spine1": "Spine1", "Spine2": "Spine2", "Neck": "Neck", "Head": "Head"}.items():
        d = (Vector(O.J[k] / 1000) - arm.data.bones[P + osso].head_local).length * 1000
        assert d < .2, f"junta {k} longe do rig: {d:.2f} mm"
    H._ativar(arm)
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm.data.edit_bones
    X, Y = Vector((1, 0, 0)), Vector((0, 1, 0))
    for nome, pai, cab, cauda, z in (
            ("sec_capa", P + "Spine2", (0, 0, 1385), (0, 0, 1445), -Y),
            ("sec_capa_E", "sec_capa", (166, -14.8, 1298.5), (166, -14.8, 1078.5), Y), ("sec_capa_D", "sec_capa", (-166, -14.8, 1298.5), (-166, -14.8, 1078.5), Y),
            ("sec_capa_T", "sec_capa", (0, 95, 1290), (0, 175, 1090), Y), ("sec_linho", "sec_capa", (0, -105, 1325), (0, -155, 1060), Y),
            ("sec_arma", P + "RightHand", tuple(PO.PALMA["Right"] * 1000), tuple(PO.PALMA["Right"] * 1000 + Vector((0, 0, 60))), -Y)):
        b = eb.new(nome)
        b.head, b.tail = Vector(cab) / 1000, Vector(cauda) / 1000
        b.parent = eb[pai]
        b.align_roll(z)                                     # eixo X local = +X do mundo em todos
    bpy.ops.object.mode_set(mode="OBJECT")
    arm.name, arm.data.name = NOME, NOME + "_esqueleto"
    return arm


# ==========================================================================
# Malhas -> objetos
# ==========================================================================
def novo(nome, Vmm, F, N, uv, mat, cor=None):
    me = bpy.data.meshes.new(nome)
    n = len(F)
    me.vertices.add(len(Vmm))
    me.vertices.foreach_set("co", (np.asarray(Vmm, float) / 1000).astype(np.float32).ravel())
    me.loops.add(n * 3)
    me.loops.foreach_set("vertex_index", np.asarray(F, np.int32).ravel())
    me.polygons.add(n)
    me.polygons.foreach_set("loop_start", np.arange(0, 3 * n, 3, dtype=np.int32))
    me.update(calc_edges=True)
    me.polygons.foreach_set("use_smooth", np.ones(n, bool))
    if uv is not None:
        me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.asarray(uv, np.float32).ravel())
    c = np.ones((n * 3, 4), np.float32)
    if cor is not None:
        c[:, :3] = np.clip(np.asarray(cor, np.float32).reshape(-1, 3), 0, 1)
    at = me.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
    at.data.foreach_set("color", c.ravel())
    if N is not None:
        me.normals_split_custom_set([tuple(x) for x in np.asarray(N).reshape(-1, 3)])
    me.materials.append(mat)
    ob = bpy.data.objects.new(nome, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def pesar(ob, arm, pesos):
    """pesos: {osso: array por vértice}."""
    for osso, w in pesos.items():
        w = np.broadcast_to(np.asarray(w, float), (len(ob.data.vertices),))
        if w.max() < 1e-4:
            continue
        g = ob.vertex_groups.new(name=osso)
        if np.all(w > .9999):
            g.add(range(len(w)), 1.0, "REPLACE")
        else:
            for i in np.nonzero(w > 1e-4)[0]:
                g.add([int(i)], float(w[i]), "REPLACE")
    H._skin(ob, arm)


def pesos_capa(inf):
    """Regra do design: até 110 da gola, sec_capa; de 110 a 190 passa ao painel; dali em diante, painel.
    De lado para trás, a camada de cima estica entre 100 e 135 graus; a de baixo é cortada."""
    out = {k: np.zeros(len(inf)) for k in ("sec_capa", "sec_capa_E", "sec_capa_D", "sec_capa_T")}
    for i, (cam, u, s, painel) in enumerate(inf):
        w = float(liso(110, 190, s))
        out["sec_capa"][i] = 1 - w
        if painel in "ETD" and painel != "cima":
            out["sec_capa_" + painel][i] = w
            continue
        g = math.degrees(float(K.th_de(cam, u, s)))              # 0 frente, 90 esquerda, 180 costas
        e, d = 1 - float(liso(100, 135, g)), 1 - float(liso(100, 135, 360 - g))
        out["sec_capa_E"][i], out["sec_capa_D"][i] = w * e, w * d
        out["sec_capa_T"][i] = w * max(0.0, 1 - e - d)
    return out


CART = np.array([.55, .53, .47])                                  # cartilagem seca #9A8C6C sobre #CBBE9C


def cor_osso(nome, V, F):
    """Tons de trabalho por canto: cartilagem, fundo de cavidade, descida ao pé (x0,85)."""
    v = V.copy()
    v[:, 0] = np.abs(v[:, 0])
    c = np.ones((len(V), 3))
    if nome.startswith("costelas"):
        fr = np.array([liso(-86, -98, p[1]) * liso(1215, 1195, p[2]) for p in v])
        fr = np.maximum(fr, np.array([liso(112, 100, p[0]) * liso(1100, 1086, p[2]) * liso(0, -30, p[1]) for p in v]))
        c = 1 + (CART - 1) * fr[:, None] * .8
    if nome == "bacia":
        c = 1 + (CART - 1) * (liso(9, 4, v[:, 0]) * liso(-20, -34, v[:, 1]))[:, None]
    if nome.startswith(("canela", "pe", "dedos_pe")) and not nome.startswith("pescoco"):
        c = c * (1 - .15 * liso(455, 60, v[:, 2]))[:, None]
    if nome.startswith("cranio"):
        q = (V - CR.CENTRO).astype(np.float32)
        q[:, 0] = np.abs(q[:, 0])
        fundo = np.maximum(liso(0, -9, CR.orbitas(q)), liso(0, -7, CR.nariz(q)))
        c = c * (1 - .55 * fundo)[:, None]
    return np.repeat(c[F].reshape(-1, 3), 1, 0)


def risco(V, F, versao):
    """Adesivos de TRABALHO sobre o crânio (risco aceso, contorno, luz das órbitas). Na versão final
    isto é textura: 0 triângulos. Devolve [(nome, V, F, N, chave)]."""
    from mathutils.bvhtree import BVHTree
    t = BVHTree.FromPolygons([tuple(x) for x in V], [tuple(int(i) for i in f) for f in F])
    n = 12 if versao == "cheia" else 7
    c0 = CR.CENTRO + [0, -6, -4]
    zf = CR.CENTRO[2] + (-17 + 25) * .985
    zt = CR.CENTRO[2] + (-14 + 20)
    # ângulos (frente = 180) em que o risco começa e acaba
    a0 = 180 - math.degrees(math.atan2(zf - c0[2], 92))
    a1 = math.degrees(math.atan2(zt - c0[2], 92))
    ang = np.radians(np.linspace(a0, a1, n))
    rg = np.random.default_rng(3)
    osc = rg.uniform(-1.6, 1.6, (n, 2))
    ponta = np.sqrt(np.clip(1 - (np.abs(np.linspace(-1, 1, n)) ** 9), 0, 1)) * .55 + .45
    out = []

    def fita(nome, xs, chave, alt):
        P_, N_ = [], []
        for i, a in enumerate(ang):
            esc = ponta[i]
            for x in xs[i]:
                d = Vector((0, math.cos(a), math.sin(a)))
                p, nn, _, _ = t.ray_cast(Vector(c0) + Vector((x * esc, 0, 0)) + d * 160, -d)
                P_.append(np.array(p) + np.array(nn) * alt)
                N_.append(np.array(nn))
        k = len(xs[0])
        f = []
        for i in range(n - 1):
            for j in range(k - 1):
                a, b, c, d = i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j
                f += [(a, c, b), (a, d, c)]
        P_, f = np.array(P_), np.array(f)
        nf = np.cross(P_[f[:, 1]] - P_[f[:, 0]], P_[f[:, 2]] - P_[f[:, 0]])
        if (nf * (P_[f].mean(1) - c0)).sum() < 0:
            f = f[:, ::-1]
        N_ = np.array(N_)
        out.append((nome, P_, f, N_[f], chave))
    if versao == "cheia":
        fita("risco", [np.linspace(-20 + a, 20 + b, 3) for a, b in osc], "espectral", 3.0)
        fita("risco_contorno_E", [np.array([19.5 + b, 28 + b * .5]) for a, b in osc], "tinta_preta", 2.8)
        fita("risco_contorno_D", [np.array([-28 + a * .5, -19.5 + a]) for a, b in osc], "tinta_preta", 2.8)
    else:                                                   # contorno = uma fita larga por baixo da acesa
        fita("risco", [np.array([-20 + a, 20 + b]) for a, b in osc], "espectral", 8.0)
        fita("risco_contorno", [np.array([-28 + a * .5, 28 + b * .5]) for a, b in osc], "tinta_preta", 6.0)
    lados = 8 if versao == "cheia" else 4
    for s, l in ((1, "E"), (-1, "D")):
        c = CR.CENTRO + np.array([s * 22.0, -52.0, -35.0])
        h_ = t.ray_cast(Vector(CR.CENTRO + np.array([s * 26.0, -110.0, -36.0])), Vector((-s * .09, 1, .01)).normalized())
        c = np.array(h_[0]) + [0, -1.2, 0]
        p = [c + 8.0 * np.array([math.cos(a), 0, math.sin(a)]) for a in np.linspace(0, 2 * math.pi, lados, endpoint=False)]
        f = np.array([(0, i, i + 1) for i in range(1, lados - 1)])
        out.append((f"orbita_{l}", np.array(p), f, np.broadcast_to([0, -1.0, 0], (len(f), 3, 3)), "olhos"))
    return out


def montar(versao, arm, m, com_risco=True):
    """Cria todos os objetos de uma versão, com UV0 e pesos. Devolve (objetos, info)."""
    obs, info = [], {"tris": {}, "fechada": {}, "uv": {}}
    pecas = {**B.pecas_ossos(versao), **B.pecas_linho(versao)}
    # --- atlas -----------------------------------------------------------
    grupo = lambda n: "gola" if n == "capa_gola" else "cranio" if n == "cranio" else "linho" if n.startswith("linho") else "ossos"  # noqa: E731
    nomes = list(pecas)

    def atlas():
        """Peça cujos triângulos não mudaram fica onde está em uv_base.npz; só o resto é recortado e
        encaixado nos espaços livres do seu bloco."""
        base = np.load(AQUI / "uv_base.npz") if (AQUI / "uv_base.npz").exists() else {}
        rot = {n: np.zeros(len(p["F"]), np.int32) for n, p in pecas.items()}
        uv_ = {n: np.zeros((len(p["F"]), 3, 2), np.float32) for n, p in pecas.items()}
        novas, presas, q = {g: [] for g in U.GRUPOS}, {g: [] for g in U.GRUPOS}, 0
        for n in nomes:
            p = pecas[n]
            k = f"{versao}/{n}/"
            sinal = np.frombuffer(hashlib.sha1(np.asarray(p["F"], np.int32).tobytes()).digest()[:8], np.uint8)
            if k + "f" in base and np.array_equal(base[k + "f"], sinal):
                uv_[n] = base[k + "uv"].astype(np.float32) / 64 / 1024
                ids = base[k + "ilha"]
                for i in np.unique(ids):
                    rot[n][ids == i] = q
                    presas[grupo(n)].append(uv_[n][ids == i] * 1024)
                    q += 1
                continue
            info["uv"].setdefault("pecas_refeitas", []).append(n)
            # falanges são miúdas: ganham textura; o que a capa esconde perde
            peso = {"linha": 1.15, "pescoco": .7}.get(n, 1.35 if n.startswith("dedo_") else .55 if n.startswith("umero") else .8 if n.startswith("coluna_Spine2") else 1.0)
            for fs, t in U.ilhas_uv(p["V"], p["F"]):
                if n == "linho_forro":                     # por baixo ninguém vê
                    peso = 1.0 if p["N"][fs, 0, 2].mean() > .3 else .2
                novas[grupo(n)].append(((n, q), t, peso))
                rot[n][fs] = q
                q += 1
        esc = []
        for gi, (g, lista) in enumerate(novas.items()):
            e = float(base[f"{versao}/escala"][gi]) if len(base) else 0.0
            if lista:
                r, e = U.empacotar(lista, U.GRUPOS[g], 4 if versao == "cheia" else 5, presas=presas[g], teto=e if presas[g] else None)
                for (n, k), t in r.items():
                    uv_[n][rot[n] == k] = t / 1024
            esc.append(e)
        return [np.array(esc)] + [uv_[n] for n in nomes] + [rot[n] for n in nomes]
    fonte = (AQUI / "uv.py").read_text(encoding="utf-8")
    r = B.guardar(f"atlas_{versao}", atlas, fonte, *(float(np.abs(p["V"]).sum()) for p in pecas.values()), len(nomes), B._texto(montar))
    uvs = dict(zip(nomes, r[1:1 + len(nomes)]))
    rot = dict(zip(nomes, r[1 + len(nomes):]))
    info["uv"]["escala_px_por_mm"] = {g: round(float(e), 3) for g, e in zip(U.GRUPOS, r[0])}
    mapa = [(int(k), uvs[n][rot[n] == k]) for n in nomes for k in np.unique(rot[n])]
    info["uv"]["ilhas"] = len(mapa)
    # --- ossos, linho, gola ------------------------------------------------
    por_peca = {}
    for n, p in pecas.items():
        cor = cor_osso(n, p["V"], p["F"]) if p["cor"] == "osso" else None
        if n == "capa_gola":
            cor = np.broadcast_to(K.COR["amarracao"] / K.COR["meio"], (len(p["F"]) * 3, 3))
        ob = novo(n, p["V"], p["F"], p["N"], uvs[n], m[p["cor"]], cor)
        if n == "cranio":                                   # fundo das órbitas em tinta preta
            c = (p["V"][p["F"]].mean(1) - CR.CENTRO).astype(np.float32)
            c[:, 0] = np.abs(c[:, 0])
            ob.data.materials.append(m["tinta_preta"])
            dentro = (CR.orbitas(c) < (2.5 if versao == "cheia" else 6)) & (c[:, 1] > CR.ORBITA[1] + (13 if versao == "cheia" else 9)) & (c[:, 2] > -64) & (c[:, 2] < -12)
            ob.data.polygons.foreach_set("material_index", dentro.astype(np.int32))
        if versao == "leve" and n == "linho_volta":
            pass
        pesar(ob, arm, {p["osso"]: 1.0})
        a, d, vol = B.conferir(p["V"], p["F"])
        info["fechada"][n] = (a, d, round(vol / 1000, 1))
        por_peca.setdefault(p["peca"], []).append(ob)
    # --- capa --------------------------------------------------------------
    for n, malha in B.capa_baixa(versao):
        V, F = np.array(malha.V), np.array(malha.F)
        N = B.normais_capa(malha)
        cor = np.ones((len(F), 3, 3))
        r = {k: K.COR[k] / K.COR["meio"] for k in K.COR}
        for i, (f, z) in enumerate(zip(malha.F, malha.zona)):
            for q, k in enumerate(f):
                c = malha.cor[k]
                cor[i, q] = r["dentro"] if z == "avesso" else r["ponta"] if z == "corte" else r["amarracao"] * c if z == "corda" else (
                    r["vale"] * (1 - np.clip((c - .3) / .5, 0, 1)) + np.clip((c - .3) / .5, 0, 1)) * (1 if n != "capa_talos" else 1.0)
        ob = novo(n, V, F, N, U.uv_capa(malha), m["junco"], cor)
        pesar(ob, arm, pesos_capa(malha.inf))
        a, d, vol = B.conferir(V, F)
        info["fechada"][n] = (a, d, round(vol / 1000, 1))
        por_peca.setdefault("capa_junco", []).append(ob)
    # --- uma malha por peça do design -----------------------------------------
    for nome in ORDEM:
        l = por_peca.get(nome)
        if not l:
            continue
        ob = bl._juntar(l, nome) if len(l) > 1 else l[0]
        ob.name = ob.data.name = nome
        info["tris"][nome] = len(ob.data.polygons)
        obs.append(ob)
    if com_risco:
        cr = pecas["cranio"]
        l = []
        for n, V, F, N, chave in risco(cr["V"], cr["F"], versao):
            ob = novo(n, V, F, N, np.full((len(F), 3, 2), .5 / 1024), m[chave])
            pesar(ob, arm, {P + "Head": 1.0})
            l.append(ob)
        info["tris_trabalho"] = sum(len(o.data.polygons) for o in l)
        for nome, sel in (("risco", l[:-2]), ("orbitas", l[-2:])):
            ob = bl._juntar(sel, nome)
            ob["so_trabalho"] = "na versão final é textura (0 triângulos)"
            obs.append(ob)
    # --- roçadoura -------------------------------------------------------------
    try:
        import props
        x, y, _, _ = U.ROCADOURA
        rc = props.rocadoura(versao, m, uv_origem=(x / 1024, y / 1024))
        props.posicionar(rc, arm)
        rc.data.materials[0], rc.data.materials[1] = m["madeira"], m["ferro"]
        cc = rc.data.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
        cc.data.foreach_set("color", np.ones(len(rc.data.loops) * 4, np.float32))
        info["tris"]["rocadoura"] = sum(len(p.vertices) - 2 for p in rc.data.polygons)
        obs.append(rc)
    except ImportError:
        print("[lacaio] props.py ausente: sem roçadoura")
    info["total"] = sum(info["tris"].values())
    cob, dup = U.cobertura(mapa)
    info["uv"].update(px_sobrepostos=dup, cobertura_ilhas_unicas=round(cob, 3))
    return obs, info


def cor_por_vertice(m):
    """Base Color = cor da paleta (fator) x cor de vértice de trabalho."""
    for mat in m.values():
        nt = mat.node_tree
        bs = nt.nodes["Principled BSDF"]
        bs.inputs["Specular IOR Level"].default_value = .3 if mat.name not in ("ferro",) else .5
        if mat.name in ("espectral", "olhos"):
            continue
        cor = tuple(bs.inputs["Base Color"].default_value)
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type, mx.blend_type = "RGBA", "MULTIPLY"
        mx.inputs["Factor"].default_value = 1.0
        ent = [i for i in mx.inputs if i.type == "RGBA"]
        vc = nt.nodes.new("ShaderNodeVertexColor")
        vc.layer_name = "Color"
        ent[0].default_value = cor
        nt.links.new(vc.outputs["Color"], ent[1])
        nt.links.new(next(o for o in mx.outputs if o.type == "RGBA"), bs.inputs["Base Color"])


def cena(versao):
    bl.preparar_cena()
    m = bl.materiais_da_paleta(design["paleta"], design.get("materiais"))
    cor_por_vertice(m)
    arm = criar_rig()
    obs, info = montar(versao, arm, m)
    return arm, obs, info


def exportar(versao, arm):
    nome = NOME if versao == "cheia" else f"{NOME}_{versao}"
    H._limitar_influencias(arm)
    PO.zerar(arm)
    bpy.ops.object.select_all(action="DESELECT")
    bpy.ops.export_scene.gltf(filepath=str(AQUI / f"{nome}.glb"), export_format="GLB", export_apply=False, export_skins=True, export_cameras=False,
                              export_lights=False, export_yup=True, export_influence_nb=4, export_animations=False)
    H.exportar_fbx(AQUI / f"{nome}.fbx")


# ==========================================================================
# Malha alta (para o setor de Materiais assar)
# ==========================================================================
def alta(saida, fino=1.0):
    """Alta em objetos "alta_<peça baixa>" na coleção `alta`; baixa cheia na coleção `baixa`; e os
    `mestre_*`: um retângulo plano por tira repetida, com a alta plana por cima, para assar as tiras."""
    arm, obs, info = cena("cheia")
    col = {n: bpy.data.collections.new(n) for n in ("alta", "baixa", "mestres")}
    for c in col.values():
        bpy.context.scene.collection.children.link(c)

    def por(ob, c):
        for q in list(ob.users_collection):
            q.objects.unlink(ob)
        col[c].objects.link(ob)
    for o in obs:
        por(o, "baixa")
    mats = {k: bpy.data.materials[k] for k in design["paleta"]}

    def dens(nome, V, F, mat, cor=None, c="alta"):
        me = bpy.data.meshes.new(nome)
        me.vertices.add(len(V))
        me.vertices.foreach_set("co", (np.asarray(V, np.float32) / 1000).ravel())
        me.loops.add(len(F) * 3)
        me.loops.foreach_set("vertex_index", np.asarray(F, np.int32).ravel())
        me.polygons.add(len(F))
        me.polygons.foreach_set("loop_start", np.arange(0, 3 * len(F), 3, dtype=np.int32))
        me.update(calc_edges=True)
        me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
        at = me.color_attributes.new("Color", "FLOAT_COLOR", "POINT")
        q = np.ones((len(V), 4), np.float32)
        if cor is not None:
            q[:, :3] = cor
        at.data.foreach_set("color", q.ravel())
        me.materials.append(mats[mat])
        ob = bpy.data.objects.new(nome, me)
        bpy.context.scene.collection.objects.link(ob)
        por(ob, c)
        return ob
    from campo import espelhar
    I = O.ilhas()
    for n, (f, fa, cx, osso, peca, esp) in I.items():
        vox = (.8 if n in ("cranio",) else .55 if n.startswith(("dedo_", "linha", "dedos_pe")) else .9) * fino
        V, F = B.guardar(f"alta_{n}", lambda: maiores(*malhar(fa, *cx, vox)), vox, B._fonte(n))
        dens("alta_" + n, V, F, "tinta_preta" if n == "linha" else "osso")
        if esp:
            dens(f"alta_{n}_D", *espelhar(V, F), "osso")
    for n, f, cx in (("linho_volta", LN.volta, LN.CAIXA_VOLTA), ("linho_ponta_E", LN.ponta(0), LN.CAIXA_PONTA), ("linho_ponta_D", LN.ponta(1), LN.CAIXA_PONTA)):
        V, F = B.guardar(f"alta_{n}", lambda: maiores(*malhar(lambda P: f(P, True), *cx, .9 * fino)), fino, B._fonte(n))
        dens("alta_" + n, LN.assentar(n, V), F, "cinza_mortalha")
    V, F = B.guardar("alta_linho_forro", lambda: maiores(*malhar(LN.forro, *LN.CAIXA_FORRO, .9 * fino)), fino, B._fonte("linho_forro"))
    dens("alta_linho_forro", V, F, "cinza_mortalha")
    V, F = B.guardar("alta_gola", lambda: maiores(*malhar(K.gola_alta, (-95, -95, 1320), (95, 95, 1410), .8 * fino)), fino, B._fonte("capa_gola"))
    dens("alta_capa_gola", V, F, "junco", K.COR["amarracao"] / K.COR["meio"])
    V, F, C = K.alta("cheia", fino)
    dens("alta_capa_junco", V, F, "junco", C / K.COR["meio"])
    for nome, V, F, C, Vb, uvb in K.mestres(U):
        dens("alta_" + nome, V, F, "junco", C / K.COR["meio"], "mestres")
        ob = novo(nome, Vb, [(0, 1, 2), (0, 2, 3)], None, np.array(uvb)[[0, 1, 2, 0, 2, 3]], mats["junco"])
        por(ob, "mestres")
    pathlib.Path(saida).parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(saida), compress=True)
    n = {c: sum(len(o.data.polygons) for o in q.objects) for c, q in col.items()}
    print("[lacaio] alta:", n)
    return n


if __name__ == "__main__":
    import conferir as CF
    arg = sys.argv[1] if len(sys.argv) > 1 else "tudo"
    if arg == "alta":
        alta(sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 1.0)
    else:
        for v in ("cheia", "leve"):
            if arg in ("tudo", v):
                arm, obs, info = cena(v)
                exportar(v, arm)
                CF.medir(v, arm, obs, info)
                if v == "cheia":
                    CF.imagens(arm, obs)
        if arg in ("tudo", "topo"):
            CF.topo()
