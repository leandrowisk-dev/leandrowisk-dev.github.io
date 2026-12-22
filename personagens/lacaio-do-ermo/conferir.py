"""Medidas e imagens do Lacaio do Ermo (chamado por modelo.py)."""
import json
import math
import pathlib

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

import blender_lib as bl
import pose as PO

AQUI = pathlib.Path(__file__).resolve().parent
P = "mixamorig:"


# ==========================================================================
# Medidas (mm)
# ==========================================================================
class Corpo:
    """Triângulos de cada (peça, osso principal), no descanso, deformados aqui em numpy."""

    def __init__(self, arm, obs):
        self.arm, self.o = arm, {}
        for o in obs:
            me = o.data
            V = np.empty(len(me.vertices) * 3, np.float32)
            me.vertices.foreach_get("co", V)
            me.calc_loop_triangles()
            F = np.array([t.vertices for t in me.loop_triangles], np.int32)
            nomes = [g.name for g in o.vertex_groups]
            W = np.zeros((len(me.vertices), len(nomes)))
            for v in me.vertices:
                for g in v.groups:
                    W[v.index, g.group] = g.weight
            W /= W.sum(1, keepdims=True)
            self.o[o.name] = (V.reshape(-1, 3).astype(float), F, nomes, W)

    def posar(self, nome):
        V, F, nomes, W = self.o[nome]
        Vh = np.c_[V, np.ones(len(V))]
        out = np.zeros_like(V)
        for i, n in enumerate(nomes):
            M = np.array(PO.delta(self.arm, n))
            out += W[:, i:i + 1] * (Vh @ M.T)[:, :3]
        return out, F

    def parte(self, nome, ossos=None):
        V, F = self.posar(nome)
        if ossos:
            _, _, nomes, W = self.o[nome]
            ok = np.isin(np.array(nomes)[W.argmax(1)], ossos)
            F = F[ok[F].all(1)]
        return V, F


def arv(V, F):
    return BVHTree.FromPolygons([tuple(v) for v in V], [tuple(int(i) for i in f) for f in F])


def _comps(V, F):
    import baixa as B
    return [c for c in B._componentes(V, F) if len(c)]


def folga(A, B, pts=None):
    """Menor distância (mm) de A (vértices, meios de aresta e de face) à superfície de B, e o ponto.
    Negativa = A entra em B (testado só nas ilhas fechadas de B, por maioria de 5 raios)."""
    Va, Fa = A
    Vb, Fb = B
    t = arv(Vb, Fb)
    fech = [c for c in _comps(Vb, Fb) if _fechada(c)]
    tf = arv(Vb, np.vstack(fech)) if fech else None
    if pts is None:
        pts = np.vstack([Va[np.unique(Fa)], Va[Fa].mean(1), (Va[Fa] + np.roll(Va[Fa], 1, 1)).reshape(-1, 3) / 2])
    m, onde = 9e9, None
    raios = [Vector(x).normalized() for x in ((.12, .29, .95), (-.31, .2, -.93), (.9, .11, .42), (-.85, -.37, .37), (.21, -.94, .27))]
    for p in pts:
        d = t.find_nearest(Vector(p))[3]
        if tf and d < .015:
            votos = 0
            for q in raios:
                c, o_ = 0, Vector(p)
                for _ in range(60):
                    h = tf.ray_cast(o_, q)
                    if h[0] is None:
                        break
                    c += 1
                    o_ = h[0] + q * 1e-5
                votos += c % 2
            if votos >= 3:
                d = -d
        if d < m:
            m, onde = d, p
    return round(m * 1000, 1), [int(round(x * 1000)) for x in onde]


def pontas_fora_do_no(c):
    """Amostras das duas pontas do linho abaixo do nó (z de descanso < 1322), na pose atual."""
    V, F = c.parte("linho", ["sec_linho"])
    z = c.o["linho"][0][:, 2]
    w = np.array([(a, b, 6 - a - b) for a in range(7) for b in range(7 - a)]) / 6
    p, h = np.einsum("kq,fqi->fki", w, V[F]).reshape(-1, 3), (z[F] @ w.T).ravel()
    return p[h < 1.322]


def _fechada(F):
    e = np.sort(np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1)
    return bool((np.unique(e, axis=0, return_counts=True)[1] == 2).all())


def vao(A, B):
    """Vão entre duas ilhas: 0 se já se tocam ou se cruzam."""
    tb = arv(*B)
    cs = _comps(*A)
    if len(cs) > 1:                                        # cada dedo do pé, cada par de dedos da leve
        return max(vao((A[0], c), B) for c in cs)
    ta = arv(*A)
    if ta.overlap(tb):
        return 0.0
    m = min(tb.find_nearest(Vector(p))[3] for p in A[0][np.unique(A[1])])
    m = min(m, min(ta.find_nearest(Vector(p))[3] for p in B[0][np.unique(B[1])]))
    return round(m * 1000, 2)


JUNTAS = [  # nome, (peça, osso) de cima, (peça, osso) de baixo, osso que gira, eixo do mundo, ângulos
    ("cabeça", ("cranio", "Head"), ("pescoco", "Neck"), "Head", "X", (-25, -15, 15, 25)),
    ("lombar 1 (T11/T12)", ("coluna", "Spine2"), ("coluna", "Spine1"), "Spine2", "X", (-6, 6, 12)),
    ("lombar 2 (L2/L3)", ("coluna", "Spine1"), ("coluna", "Spine"), "Spine1", "X", (-6, 6, 12)),
    ("sacro (L5/S1)", ("coluna", "Spine"), ("bacia", "Hips"), "Spine", "X", (-6, 6, 12)),
    ("costelas/coluna", ("costelas", "Spine2"), ("coluna", None), "Spine2", "X", ()),
    ("quadril", ("femures", "LeftUpLeg"), ("bacia", "Hips"), "LeftUpLeg", "X", (-60, -30, 25)),
    ("quadril, para o lado", ("femures", "LeftUpLeg"), ("bacia", "Hips"), "LeftUpLeg", "Y", (-25, 12)),
    ("joelho", ("canelas", "LeftLeg"), ("femures", "LeftUpLeg"), "LeftLeg", "X", (15, 30, 60, 90)),
    ("tornozelo", ("pes", "LeftFoot"), ("canelas", "LeftLeg"), "LeftFoot", "X", (-25, -12, 15, 30)),
    ("dedos do pé", ("pes", "LeftToeBase"), ("pes", "LeftFoot"), "LeftToeBase", "X", (-30, -15, 10)),
    ("cotovelo", ("antebracos", "LeftForeArm"), ("umeros", "LeftArm"), "LeftForeArm", "Z-", (30, 60, 90, 120)),
    ("punho, dobra", ("maos", "LeftHand"), ("antebracos", "LeftForeArm"), "LeftHand", "Y", (-45, -25, 25, 45)),
    ("punho, de lado", ("maos", "LeftHand"), ("antebracos", "LeftForeArm"), "LeftHand", "Z", (-25, 25)),
    ("punho, torção", ("maos", "LeftHand"), ("antebracos", "LeftForeArm"), "LeftHand", "X", (-35, 35)),
] + [(f"dedo {d}{i}", ("maos", f"LeftHand{d}{i}"), ("maos", "LeftHand" + (f"{d}{i - 1}" if i > 1 else "")), f"LeftHand{d}{i}", "Y", (30, 60, 90) if i < 3 else (30, 60))
     for d in ("Thumb", "Index", "Middle", "Ring", "Pinky") for i in (1, 2, 3)]


def _parte(c, versao, peca, osso):
    if osso and peca == "maos" and versao == "leve":
        osso = osso.replace("Index", "Middle").replace("Pinky", "Ring")
    V, F = c.parte(peca, [P + osso] if osso else None)
    if peca == "coluna" and osso:                        # os processos dos lados são ilhas à parte
        F = max(_comps(V, F), key=len)
    return V, F


def medir(versao, arm, obs, info):
    c = Corpo(arm, obs)
    PO.zerar(arm)
    r = {"versao": versao, "triangulos": info["tris"], "total": info["total"], "triangulos_so_de_trabalho": info.get("tris_trabalho", 0), "uv": info["uv"]}
    zs = np.concatenate([c.posar(n)[0][:, 2] for n in ("cranio", "pes")])
    r["altura_mm"] = round(float(np.ptp(zs)) * 1000, 1)
    abertas = {n: v for n, v in info["fechada"].items() if v[0] or v[1]}
    r["ilhas"] = {"total": len(info["fechada"]), "com_aresta_aberta_ou_invertida": abertas, "volume_negativo": [n for n, v in info["fechada"].items() if v[2] <= 0]}
    # --- capa ------------------------------------------------------------------
    f = {}
    tem = versao == "cheia"
    casos = [("repouso (braços baixos)", 0, 0), ("30 para o lado", 30, 0), ("50 para o lado", 50, 0), ("30 para a frente", 0, 30), ("60 para a frente", 0, 60),
             ("35 lado + 45 frente", 35, 45)]
    for nome, la, fr in casos:
        PO.zerar(arm)
        PO.bracos_baixos(arm, la, fr)
        PO.paineis(arm)
        capa = c.posar("capa_junco")
        d = {"umero": folga(c.parte("umeros"), capa), "costelas": folga(c.parte("costelas"), capa), "coluna": folga(c.parte("coluna"), capa),
             "antebraco": folga(c.parte("antebracos"), capa), "pontas_do_linho_fora_do_no": folga(capa, capa, pontas_fora_do_no(c))}
        d["linho_x_costelas"] = folga(c.parte("linho", ["sec_linho"]), c.posar("costelas"))
        f[nome] = d
    r["folgas_da_capa_mm (menor distância; ponto no mundo)"] = f
    # --- juntas --------------------------------------------------------------------
    j = {}
    for nome, a, b, osso, eixo, angs in JUNTAS:
        if versao == "leve" and any(x in osso for x in ("Index", "Pinky")):
            continue
        PO.zerar(arm)
        l = {"0": vao(_parte(c, versao, *a), _parte(c, versao, *b))}
        for g in angs:
            PO.zerar(arm)
            e = {"X": (1, 0, 0), "Y": (0, 1, 0), "Z": (0, 0, 1), "Z-": (0, 0, -1)}[eixo]
            PO.girar(arm, P + osso, e, g)
            l[str(g)] = vao(_parte(c, versao, *a), _parte(c, versao, *b))
        j[nome] = l
    r["vao_das_juntas_mm"] = j
    r["pior_vao_mm"] = max((x, n, a) for n, l in j.items() for a, x in l.items())
    # --- cabeça contra a gola (pescoço 40%, cabeça 60% do ângulo) ------------------------
    k = {}
    for nome, g in {"repouso": (0, 0, 0), "15 para a frente": (15, 0, 0), "20 para a frente": (20, 0, 0), "20 para trás": (-20, 0, 0), "giro de 35": (0, 0, 35),
                    "giro de 35 com 12 à frente": (12, 0, 35), "15 de lado": (0, 15, 0)}.items():
        PO.zerar(arm)
        for osso, w in (("Neck", .4), ("Head", .6)):
            for e, x in zip(((1, 0, 0), (0, 1, 0), (0, 0, 1)), g):
                PO.girar(arm, P + osso, e, x * w)
        li = c.posar("linho")
        k[nome] = {"cranio": folga(c.parte("cranio"), li), "pescoco": folga(c.parte("pescoco"), li)}
    r["linho_x_cabeca_mm"] = k
    # --- pose parada ------------------------------------------------------------------
    try:
        import props
        r["pose_parada"] = PO.parado(arm, obs, props)
        capa = c.posar("capa_junco")
        rc = c.posar("rocadoura")
        z = np.concatenate([c.posar(n)[0][:, 2] for n in ("pes",)])
        r["pose_parada"].update(
            topo_cranio_mm=round(float(c.posar("cranio")[0][:, 2].max()) * 1000), sola_mm=round(float(z.min()) * 1000, 1), pe_do_cabo_mm=round(float(rc[0][:, 2].min()) * 1000, 1),
            capa_x_umero=folga(c.parte("umeros"), capa), capa_x_antebraco=folga(c.parte("antebracos"), capa), capa_x_costelas=folga(c.parte("costelas"), capa),
            capa_x_cranio=folga(c.parte("cranio"), capa), capa_x_cabo=folga(rc, capa), capa_x_pontas_fora_do_no=folga(capa, capa, pontas_fora_do_no(c)),
            linho_x_cranio=folga(c.parte("cranio"), c.posar("linho")), cabo_x_costelas=folga(rc, c.posar("costelas")), cabo_x_femur=folga(rc, c.posar("femures")),
            maos_no_cabo=folga(c.parte("maos"), rc), pontas_x_bacia=folga(c.parte("linho", ["sec_linho"]), c.posar("bacia")), pontas_x_cabo=folga(c.parte("linho", ["sec_linho"]), rc))
    except ImportError:
        pass
    PO.zerar(arm)
    print(f"[lacaio] medidas {versao}: " + json.dumps(r, ensure_ascii=False))
    import os
    if os.environ.get("LACAIO_MEDIDAS"):
        p = pathlib.Path(os.environ["LACAIO_MEDIDAS"])
        p.mkdir(parents=True, exist_ok=True)
        (p / f"medidas_{versao}.json").write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    return r


# ==========================================================================
# Imagens
# ==========================================================================
def _lin(h):
    return bl.hex_para_linear(h)[:3]


def estudio(fundo="#2A2D38", forca=.60, chao=None):
    """Luz do estúdio: principal quente da frente-esquerda-alto, contraluz fria, ambiente fraco."""
    s = bpy.context.scene
    w = bpy.data.worlds.new("estudio")
    w.use_nodes = True
    s.world = w
    nt = w.node_tree
    bg = nt.nodes["Background"]
    lp, mx = nt.nodes.new("ShaderNodeLightPath"), nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    c = [i for i in mx.inputs if i.type == "RGBA"]
    c[0].default_value = (*[x * forca for x in _lin("#DFE6FF")], 1)
    c[1].default_value = (*_lin(fundo), 1)
    nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs["Factor"])
    nt.links.new(next(o for o in mx.outputs if o.type == "RGBA"), bg.inputs[0])
    out = []
    for rot, e, cor in (((48, 0, -38), 3.2, "#FFF1DD"), ((62, 0, 55), .8, "#DFE6FF"), ((-55, 0, 25), 2.0, "#DFE6FF"), ((-60, 0, -35), 1.0, "#DFE6FF")):
        l = bpy.data.lights.new("_luz", "SUN")
        l.energy, l.color, l.angle = e, _lin(cor), .05
        o = bpy.data.objects.new("_luz", l)
        o.rotation_euler = [math.radians(x) for x in rot]
        s.collection.objects.link(o)
        out.append(o)
    if chao:
        me = bpy.data.meshes.new("_chao")
        me.from_pydata([(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [], [(0, 1, 2, 3)])
        o = bpy.data.objects.new("_chao", me)
        m = bpy.data.materials.new("_chao")
        m.use_nodes = True
        m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*_lin(chao), 1)
        m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .95
        m.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = .1
        me.materials.append(m)
        s.collection.objects.link(o)
        out.append(o)
    return out


def foto(caminho, az, el, alvo, larg, px=(900, 900), am=140):
    s = bpy.context.scene
    c = bpy.data.cameras.new("_cam")
    c.type, c.clip_end = "ORTHO", 60
    o = bpy.data.objects.new("_cam", c)
    s.collection.objects.link(o)
    a, e = math.radians(az), math.radians(el)
    d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    o.location, o.rotation_euler = Vector(alvo) + d * 8, d.to_track_quat("Z", "Y").to_euler()
    c.ortho_scale = larg * max(1.0, px[1] / px[0])
    s.camera = o
    r = s.render
    r.engine = "CYCLES"
    r.threads_mode, r.threads = "FIXED", 3
    s.cycles.device, s.cycles.samples, s.cycles.use_denoising, s.cycles.max_bounces = "CPU", am, False, 4
    r.resolution_x, r.resolution_y = px
    r.image_settings.file_format = "PNG"
    s.view_settings.view_transform, s.view_settings.look = "Standard", "None"
    for m in ("filename", "date", "time", "render_time", "camera", "scene", "frame", "hostname", "memory"):
        if hasattr(r, "use_stamp_" + m):
            setattr(r, "use_stamp_" + m, False)
    r.filepath = str(caminho)
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(o, do_unlink=True)


def imagens(arm, obs):
    import props
    # T-pose com os painéis subidos 70 graus, só nesta imagem
    luz = estudio()
    PO.zerar(arm)
    for osso, s in (("sec_capa_E", 1), ("sec_capa_D", -1)):
        PO.girar(arm, osso, (0, 1, 0), -70 * s)
    foto(AQUI / "tpose.png", 20, 12, (0, 0, .80), 1.95)
    PO.parado(arm, obs, props)
    foto(AQUI / "preview.png", 28, 12, (.05, -.05, .80), 1.85)
    for o in luz:
        bpy.data.objects.remove(o, do_unlink=True)
    bl.renderizar_silhueta(AQUI / "silhueta.png")
    tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in obs)
    bl._registrar_iteracao(AQUI, {"altura_m": 1.62, "malhas": len(obs), "triangulos": tris})
    # teste do rig: braços e pernas nos limites do design
    luz = estudio()
    PO.zerar(arm)
    X = (1, 0, 0)
    for n, e, g in (("LeftUpLeg", X, -60), ("LeftLeg", X, 90), ("LeftFoot", X, 15), ("RightUpLeg", X, 20), ("RightLeg", X, 30), ("Spine", X, 6), ("Spine1", X, 8), ("Spine2", X, 8),
                    ("Spine1", (0, 0, 1), 12), ("Head", (0, 0, 1), 20)):
        PO.girar(arm, P + n, e, g)
    PO.bracos_baixos(arm, 50, 0, "Left")
    pai = PO.delta(arm, "sec_capa").to_3x3()
    PO.girar(arm, P + "LeftForeArm", pai @ Vector((0, 1, 0)), -70)
    d = (pai @ Vector((-.35, -.80, -.48))).normalized()
    D = PO._base(d, pai @ Vector((0, 0, 1))) @ PO._base((-1, 0, 0), (0, -1, 0)).transposed()
    for n in ("Arm", "ForeArm", "Hand"):
        PO.orientar(arm, P + "Right" + n, D)
    PO.girar(arm, P + "RightForeArm", pai @ Vector((1, 0, 0)), -60)
    PO.paineis(arm)
    # a roçadoura fica no chão do teste, solta, como na morte
    b = arm.pose.bones["sec_arma"]
    b.matrix = Matrix.Translation((-.10, .55, .03)) @ Matrix.Rotation(math.radians(90), 4, "Y") @ Matrix.Rotation(math.radians(90), 4, "Z")
    bpy.context.view_layer.update()
    foto(AQUI / "rig_teste.png", 35, 12, (0, 0, .85), 1.85)
    for o in luz:
        bpy.data.objects.remove(o, do_unlink=True)
    PO.zerar(arm)


def topo():
    """leitura_topo.png: câmera a 52 graus, piso #2A2D38, 100 e 64 px de altura, sem suavizar a ampliação."""
    import tempfile

    import props
    from PIL import Image, ImageDraw
    import modelo as MO
    tmp = pathlib.Path(tempfile.mkdtemp())
    quadros = {}
    for versao, alturas in (("cheia", (100, 64)), ("leve", (64,))):
        arm, obs, _ = MO.cena(versao)
        PO.parado(arm, obs, props)
        luz = estudio(chao="#2A2D38")
        for h in alturas:
            esc = 1.07 / h                                   # m por px
            for i, az in enumerate((0, 90, 180)):
                n = (int(1.55 / esc), int(1.75 / esc))
                foto(tmp / "q.png", az, 52, (.16 if az == 90 else 0, -.05, .72), n[0] * esc, n, 96)
                quadros[versao, h, i] = Image.open(tmp / "q.png").convert("RGB")
        if versao == "leve":
            continue
        for o in obs:
            o.hide_render = True
        antes = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=str(AQUI.parent / "venancio-cardo" / "venancio-cardo.glb"))
        novos = [o for o in bpy.data.objects if o not in antes]
        a2 = next(o for o in novos if o.type == "ARMATURE")
        for t in list(a2.animation_data.nla_tracks) if a2.animation_data else []:
            t.mute = True
        ac = next((a for a in bpy.data.actions if a.name.startswith("idle-loop")), None)
        if ac:
            ad = a2.animation_data or a2.animation_data_create()
            ad.action = ac
            if ad.action_slot is None and ac.slots:
                ad.action_slot = ac.slots[0]
            bpy.context.scene.frame_set(int(ac.frame_range[0]))
        for o in novos:
            if o.type == "MESH" and not any(m.type == "ARMATURE" for m in o.modifiers):
                o.hide_render = True
        for h in alturas:
            esc = 1.07 / h
            n = (int(1.55 / esc), int(1.75 / esc))
            foto(tmp / "q.png", 0, 52, (0, -.05, .82), n[0] * esc, n, 96)
            quadros["dono", h, 0] = Image.open(tmp / "q.png").convert("RGB")
    k = 5
    linhas = [("cheia", 100, 4), ("cheia", 64, 4), ("leve", 64, 4)]
    larg = max(sum(quadros[v, h, i].width * k for i in range(3)) + quadros["dono", h, 0].width * k for v, h, k in linhas)
    alt = sum(quadros[v, h, 0].height * k + 26 for v, h, k in linhas)
    T = Image.new("RGB", (larg, alt), "#15171D")
    d = ImageDraw.Draw(T)
    y = 0
    for v, h, k in linhas:
        d.text((8, y + 7), f"{v}, {h} px de altura, ampliado {k}x sem suavizar: frente, lado, costas, e o Venancio na mesma escala", fill="#C8CCD8")
        y += 26
        x = 0
        for q in [quadros[v, h, i] for i in range(3)] + [quadros["dono", h, 0]]:
            T.paste(q.resize((q.width * k, q.height * k), Image.NEAREST), (x, y))
            x += q.width * k
        y += quadros[v, h, 0].height * k
    T.save(AQUI / "leitura_topo.png")
