"""Venâncio, lacaio, chamas e velas: o que as telas partilham. Só usa modelos que já existem no jogo."""
from base import *
V = JOGO + "elenco/venancio-cardo/"
PES = "/home/user/leandrowisk-dev.github.io/personagens/"


def posar(arm, acao, quadro, dos=None):
    a = next((x for x in (dos or bpy.data.actions) if x.name.split(".")[0] == acao), None)
    if not arm.animation_data: arm.animation_data_create()
    for t in list(arm.animation_data.nla_tracks): arm.animation_data.nla_tracks.remove(t)
    arm.animation_data.action = a
    if a and a.slots: arm.animation_data.action_slot = a.slots[0]
    bpy.context.scene.frame_set(int(quadro), subframe=quadro % 1)


def venancio(pecas, acao="idle-loop", quadro=0.0, solo=None, pasta=V, brilho=1.0):
    """Monta o corpo com as peças do kit numa pose. Devolve (raiz, malhas)."""
    raiz = bpy.data.objects.new("venancio", None); bpy.context.scene.collection.objects.link(raiz)
    antes = set(bpy.data.actions); objs = importar(pasta + "corpo.glb"); ms = []
    acoes = [a for a in bpy.data.actions if a not in antes]
    for f in pecas: objs += importar(pasta + f + ".glb")
    for o in objs:
        if o.type == "ARMATURE": posar(o, acao, quadro, acoes)
        if o.parent is None: o.parent = raiz
        if o.type == "MESH": ms.append(o)
    for m in bpy.data.materials:
        if m.node_tree:
            for n in m.node_tree.nodes:
                if n.type == "BSDF_PRINCIPLED" and n.inputs["Emission Color"].is_linked: n.inputs["Emission Strength"].default_value = brilho
    return raiz, ms


def malha_solta(o):
    """Congela a pose numa malha comum, para se poder cortar ou repetir."""
    dg = bpy.context.evaluated_depsgraph_get(); m = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); m.transform(o.matrix_world)
    n = bpy.data.objects.new(o.name + "_solto", m); bpy.context.scene.collection.objects.link(n); return n


def parte(o, grupos, minimo=0.6):
    g = {x.index for x in o.vertex_groups if any(q in x.name for q in grupos)}
    sel = {v.index for v in o.data.vertices if sum(q.weight for q in v.groups if q.group in g) > minimo}
    b = bmesh.new(); b.from_mesh(o.data); b.faces.ensure_lookup_table()
    bmesh.ops.delete(b, geom=[f for f in b.faces if not all(v.index in sel for v in f.verts)], context="FACES")
    m = bpy.data.meshes.new("parte"); b.to_mesh(m); b.free(); m.transform(o.matrix_world)
    m.materials.clear()
    for x in o.data.materials: m.materials.append(x)
    return m


def centrar(m, tam=1.0, eixo=2):
    co = np.array([v.co[:] for v in m.vertices]); lo, hi = co.min(0), co.max(0)
    m.transform(Matrix.Scale(tam / (hi[eixo] - lo[eixo]), 4) @ Matrix.Translation(-Vector((lo + hi) / 2))); return m


def lacaio():
    o = [x for x in importar(PES + "lacaio-do-ermo/lacaio-do-ermo.glb") if x.type in ("MESH", "ARMATURE")]
    return [x for x in o if x.type == "MESH"][0], [x for x in o if x.type == "ARMATURE"][0]


def m_chama(nome, base, meio, ponta, forca=6.0, z0=0.0, alt=1.0, eixo="Z"):
    k = N(nome); s = k.t.nodes.new("ShaderNodeSeparateXYZ"); tc = k.t.nodes.new("ShaderNodeTexCoord"); k.t.links.new(tc.outputs["Object"], s.inputs[0])
    h = k.conta("DIVIDE", k.conta("SUBTRACT", s.outputs[eixo], z0), alt)
    cor = k.rampa(h, (0.0, base), (0.28, meio), (1.0, ponta))
    lw = k.t.nodes.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = 0.35
    f = k.conta("SUBTRACT", 1.0, lw.outputs["Facing"]); a = k.conta("MULTIPLY", k.rampa(f, (0.05, 0.0), (0.65, 1.0)), k.rampa(h, (0.0, 0.15), (0.2, 1.0), (0.85, 0.9), (1.0, 0.35)))
    em = k.t.nodes.new("ShaderNodeEmission"); k.liga(cor, em.inputs[0]); em.inputs[1].default_value = forca
    tr = k.t.nodes.new("ShaderNodeBsdfTransparent"); mx = k.t.nodes.new("ShaderNodeMixShader")
    k.liga(a, mx.inputs[0]); k.t.links.new(tr.outputs[0], mx.inputs[1]); k.t.links.new(em.outputs[0], mx.inputs[2]); k.t.links.new(mx.outputs[0], k.saida.inputs[0]); return k.m


FOGO = ((0.05, 0.12, 0.9), (1.0, 0.42, 0.06), (1.0, 0.72, 0.22)); VERDE = ((0.02, 0.10, 0.12), (0.06, 0.75, 0.45), (0.55, 1.0, 0.80))


def chama(loc, alt=0.4, cores=FOGO, forca=9.0, luzw=0.0, sem=0, corluz=None):
    r0 = random.Random(sem); fs = r0.uniform(0, 6); v = []
    prof = [(0.0, 0.0), (0.10, 0.02), (0.165, 0.10), (0.185, 0.20), (0.165, 0.34), (0.115, 0.52), (0.060, 0.72), (0.022, 0.90), (0.0, 1.0)]
    prof = [tuple(p) for p in suave(prof, 4)]
    o = torno([(max(r, 0) * alt, z * alt) for r, z in prof], (0, 0, 0), m_chama("chama", *cores, forca, 0, alt), 24, quina=180)
    for q in o.data.vertices:
        t = q.co.z / alt; q.co.x += 0.07 * alt * math.sin(fs + t * 4) * t; q.co.y += 0.05 * alt * math.cos(fs + t * 3) * t
    o.location = loc; o.visible_shadow = False
    if luzw: luz("POINT", Vector(loc) + Vector((0, 0, alt * 0.5)), forca=luzw, cor=corluz or (1.0, 0.55, 0.22), tam=alt * 0.25)
    return o


def vela(loc, raio=0.12, alt=0.6, mat=None, sem=0, cores=FOGO, acesa=True, luzw=0.0, alt_chama=None, corluz=None):
    """Vela gasta, com pingos e poça de cera."""
    r0 = random.Random(sem); L = 40; ang = [2 * math.pi * i / L for i in range(L)]
    fz = [r0.uniform(0, 6.28) for _ in range(4)]
    beira = [alt * (1 + 0.05 * math.sin(a * 2 + fz[0]) + 0.03 * math.sin(a * 5 + fz[1])) for a in ang]
    v, f = [], []; niveis = 9
    for i, a in enumerate(ang):
        for j in range(niveis):
            t = j / (niveis - 1); z = beira[i] * t; r = raio * (1 + 0.05 * math.sin(3 * a + fz[2] + t * 3)) * (1.0 + 0.55 * max(0, 0.12 - t) / 0.12)
            v.append((math.cos(a) * r, math.sin(a) * r, z))
        v.append((math.cos(a) * raio * 0.80, math.sin(a) * raio * 0.80, beira[i] * 1.0)); v.append((math.cos(a) * raio * 0.55, math.sin(a) * raio * 0.55, alt * 0.90)); v.append((0, 0, alt * 0.88))
    n = niveis + 3
    for i in range(L):
        for j in range(n - 1): q = (i + 1) % L; f.append((i * n + j, q * n + j, q * n + j + 1, i * n + j + 1))
    o = malha("vela", v, f, mat); o.location = loc
    for _ in range(6):
        i = r0.randrange(L); a = ang[i]; c = r0.uniform(0.25, 0.85) * alt; r = raio * 1.02
        pts = [(math.cos(a + 0.05 * math.sin(t * 5)) * r, math.sin(a + 0.05 * math.sin(t * 5)) * r, beira[i] - c * t) for t in np.linspace(0, 1, 9)]
        w = r0.uniform(0.09, 0.17) * raio
        p = tubo(pts, [w * (0.8 + 0.6 * t ** 3) for t in np.linspace(0, 1, 9)], mat, 8); p.location = loc
    b = Vector(loc) + Vector((0, 0, alt * 0.88)); pv = N("pavio").poe(cor=(0.01, 0.008, 0.006), rug=1.0)
    tubo([b, b + Vector((0.01, 0, 0.10 * raio / 0.12)), b + Vector((0.03, 0, 0.16 * raio / 0.12)) * 1.0], raio * 0.07, pv, 6)
    if acesa: chama(b + Vector((0.015, 0, raio * 0.55)), alt_chama or raio * 3.6, cores, sem=sem, luzw=luzw, corluz=corluz)
    return o


def m_cera_clara(nome="cera_clara", luzd=0.0):
    k = N(nome); man = k.ruido(5, 6); s = k.t.nodes.new("ShaderNodeSeparateXYZ"); tc = k.t.nodes.new("ShaderNodeTexCoord"); k.t.links.new(tc.outputs["Generated"], s.inputs[0])
    c = k.mistura(k.rampa(man, (0.35, 0.0), (0.7, 1.0)), (0.50, 0.42, 0.27), (0.72, 0.64, 0.46)); fr = k.fresta(0.15); c = k.mistura(k.rampa(fr, (0.2, 0.7), (0.9, 0.0)), c, (0.16, 0.09, 0.04))
    e = k.conta("MULTIPLY", k.rampa(s.outputs["Z"], (0.45, 0.0), (1.0, 1.0)), luzd)
    return k.poe(cor=c, rug=0.45, sss=0.22, sss_raio=(0.4, 0.25, 0.12), sss_esc=0.15, brilho=(1.0, 0.50, 0.16), forca=e, nrm=k.relevo(k.ruido(9, 5), 0.2, 0.02))
