"""Pose do Lacaio: braços por IK até as palmas no cabo, dedos fechados por contato, painéis da
capa que copiam o braço. Usado pelos renders e pelas medidas; o Animador pode reaproveitar."""
import math

import bpy
import numpy as np
from mathutils import Matrix, Vector

P = "mixamorig:"
LADOS = {"Left": 1, "Right": -1}
# eixo do cabo no meio da palma, em T-pose (m): entre as cabeças dos metacarpos e o meio da mão
# a esquerda segura mais perto dos nós dos dedos, para eles darem a volta no cabo
PALMA = {"Left": Vector((.712, -.022, 1.2745)), "Right": Vector((-.700, -.022, 1.2805))}


def zerar(arm):
    for b in arm.pose.bones:
        b.rotation_mode = "QUATERNION"
        b.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()


def girar(arm, osso, eixo, graus):
    """Gira o osso em volta da própria cabeça, num eixo do MUNDO, somado à pose atual."""
    b = arm.pose.bones[osso]
    h = b.head.copy()
    b.matrix = Matrix.Translation(h) @ Matrix.Rotation(math.radians(graus), 4, Vector(eixo)) @ Matrix.Translation(-h) @ b.matrix
    bpy.context.view_layer.update()


def orientar(arm, osso, D, cabeca=None):
    """Orientação de mundo D (3x3, descanso -> pose) para o osso."""
    b = arm.pose.bones[osso]
    h = cabeca if cabeca is not None else b.head.copy()
    b.matrix = Matrix.Translation(h) @ (D @ arm.data.bones[osso].matrix_local.to_3x3()).to_4x4()
    bpy.context.view_layer.update()


def delta(arm, osso):
    """Matriz de mundo descanso -> pose do osso."""
    return arm.pose.bones[osso].matrix @ arm.data.bones[osso].matrix_local.inverted()


def _base(x, y):
    """Colunas ortonormais (x, y perto do pedido, z)."""
    x = Vector(x).normalized()
    y = Vector(y)
    y = (y - x * y.dot(x)).normalized()
    return Matrix((x, y, x.cross(y))).transposed()


def braco(arm, lado, alvo, eixo, passo=5, polegar=1, obliqua=25, frente=0.0, gordo=(25, 28)):
    """Leva a palma ao ponto `alvo` do cabo de direção `eixo` (rumo à lâmina). Procura o giro do
    cotovelo e a pega oblíqua que menos torcem o punho. Devolve um relatório."""
    s = LADOS[lado]
    ob, fb, hb = (arm.data.bones[P + lado + n] for n in ("Arm", "ForeArm", "Hand"))
    L1, L2 = (fb.head_local - ob.head_local).length, (hb.head_local - fb.head_local).length
    S = arm.pose.bones[P + lado + "Arm"].head.copy()
    peito = delta(arm, P + "Spine2").to_3x3()
    of = PALMA[lado] - hb.head_local
    R0 = _base((s, 0, 0), (0, -1, 0))                       # descanso: dedos, polegar
    r = Vector(eixo).normalized() * polegar
    melhor = None
    aux = r.orthogonal().normalized()
    for rho in range(0, 360, passo * 2):
        f0 = Matrix.Rotation(math.radians(rho), 3, r) @ aux
        for psi in range(-obliqua, obliqua + 1, 5):
            n = f0.cross(r)
            f = Matrix.Rotation(math.radians(psi), 3, n) @ f0
            t = Matrix.Rotation(math.radians(psi), 3, n) @ r
            Dh = _base(f, t) @ R0.transposed()
            W = Vector(alvo) - Dh @ of
            d = W - S
            L = d.length
            if L > L1 + L2 - .002 or L < .15:
                continue
            u = d / L
            a = (L1 * L1 - L2 * L2 + L * L) / (2 * L)
            h = math.sqrt(max(L1 * L1 - a * a, 0))
            e1 = u.orthogonal().normalized()
            e2 = u.cross(e1)
            for phi in range(0, 360, passo * 2):
                E = S + u * a + (e1 * math.cos(math.radians(phi)) + e2 * math.sin(math.radians(phi))) * h
                U, G = (E - S) / L1, (W - E) / L2
                flex = G - U * G.dot(U)
                if flex.length < 1e-4:
                    continue
                Da = _base(U, flex) @ R0.transposed()
                ang = U.angle(G)
                Df = Matrix.Rotation(ang, 3, U.cross(G).normalized()) @ Da
                q = Df.transposed() @ Dh                      # mão relativa ao antebraço, no descanso
                f2 = q @ Vector((s, 0, 0))
                dobra = math.degrees(f2.angle(Vector((s, 0, 0))))
                q2 = f2.rotation_difference(Vector((s, 0, 0))).to_matrix() @ q
                t2 = q2 @ Vector((0, -1, 0))
                torce = math.degrees(math.atan2(-t2.z, -t2.y)) * s
                # braço no referencial do peito: para o lado e para a frente
                Up = peito.transposed() @ U
                lat, fr = math.degrees(math.atan2(s * Up.x, -Up.z)), math.degrees(math.atan2(-Up.y, -Up.z))
                custo = (torce / gordo[0]) ** 2 + (dobra / gordo[1]) ** 2 + 6 * (max(0, abs(torce) - 33) / 5) ** 2
                custo += (max(0, 6 - lat) / 5) ** 2 + (max(0, lat - 42) / 5) ** 2 + (max(0, fr - 50) / 5) ** 2 + (max(0, -fr - 22) / 6) ** 2
                custo += frente * (1 + f.y)                    # nós dos dedos para a frente: a pega aparece
                custo += .25 * (max(0, lat - 24) / 10) ** 2
                if melhor is None or custo < melhor[0]:
                    melhor = (custo, Da.copy(), Df.copy(), Dh.copy(), dict(torcao_punho=round(torce, 1), dobra_punho=round(dobra, 1), cotovelo=round(math.degrees(ang), 1),
                                                                      braco_lado=round(lat, 1), braco_frente=round(fr, 1), sobra_mm=round((L1 + L2 - L) * 1000, 1), pega_obliqua=psi))
    if melhor is None:
        d = (Vector(alvo) - S).length
        raise RuntimeError(f"{lado}: alvo fora de alcance ({d * 1000:.0f} mm até a palma)")
    _, Da, Df, Dh, rel = melhor
    for n, D in (("Arm", Da), ("ForeArm", Df), ("Hand", Dh)):
        orientar(arm, P + lado + n, D)
    pal = delta(arm, P + lado + "Hand") @ PALMA[lado]
    rel["erro_palma_mm"] = round((pal - Vector(alvo)).length * 1000, 2)
    return rel


def pontos_do_osso(malhas, osso):
    """Vértices (descanso, m) das malhas presos ao osso."""
    out = []
    for o in malhas:
        g = o.vertex_groups.get(osso)
        if g is None:
            continue
        out += [v.co.copy() for v in o.data.vertices for e in v.groups if e.group == g.index and e.weight > .5]
    return out


def fechar_por_passo(arm, malhas, a, b, raio, lados, folga=.0004):
    """Pega simples: fecha cada dedo, da base à ponta, até a falange encostar no cabo (cilindro a-b)."""
    a, b = Vector(a), Vector(b)
    u = (b - a).normalized()

    def dist(osso, pts):
        D = delta(arm, osso)
        m = 9.0
        for p in pts:
            q = D @ p - a
            m = min(m, (q - u * q.dot(u)).length)
        return m - raio
    rel = {}
    for lado in lados:
        s = LADOS[lado]
        for d in ("Index", "Middle", "Ring", "Pinky"):
            ang = []
            for i, lim in ((1, 88), (2, 100), (3, 70)):
                osso = f"{P}{lado}Hand{d}{i}"
                pts = pontos_do_osso(malhas, osso)
                pb = arm.pose.bones[osso]
                base = pb.matrix_basis.copy()
                usado = 0
                lim = lim if pts else 0                   # a leve tem dois dedos por bloco: o par fica parado
                for g in range(0, lim + 1, 4):
                    pb.matrix_basis = base @ Matrix.Rotation(math.radians(-s * g), 4, "Z")
                    bpy.context.view_layer.update()
                    if pts and dist(osso, pts) < folga:
                        break
                    usado = g
                pb.matrix_basis = base @ Matrix.Rotation(math.radians(-s * usado), 4, "Z")
                bpy.context.view_layer.update()
                ang.append(usado)
            rel[f"{lado}{d}"] = ang
        # polegar: procura a oposição que encosta sem entrar
        o1, o2, o3 = (f"{P}{lado}HandThumb{i}" for i in (1, 2, 3))
        p1, p2, p3 = (pontos_do_osso(malhas, o) for o in (o1, o2, o3))
        best = None
        for x in range(-50, 51, 10):
            for z in range(-50, 51, 10):
                arm.pose.bones[o1].matrix_basis = Matrix.Rotation(math.radians(x), 4, "X") @ Matrix.Rotation(math.radians(z), 4, "Z")
                for k in range(-60, 61, 20):
                    arm.pose.bones[o2].matrix_basis = Matrix.Rotation(math.radians(k), 4, "X")
                    arm.pose.bones[o3].matrix_basis = Matrix.Rotation(math.radians(k * .6), 4, "X")
                    bpy.context.view_layer.update()
                    d = [dist(o, p) for o, p in ((o1, p1), (o2, p2), (o3, p3))]
                    c = sum(200 * max(0, -.001 - q) for q in d) + abs(d[2]) * 20 + abs(d[1]) * 8 + (abs(x) + abs(z) + abs(k)) / 900
                    if best is None or c < best[0]:
                        best = (c, x, z, k, [round(q * 1000, 1) for q in d])
        _, x, z, k, d = best
        arm.pose.bones[o1].matrix_basis = Matrix.Rotation(math.radians(x), 4, "X") @ Matrix.Rotation(math.radians(z), 4, "Z")
        arm.pose.bones[o2].matrix_basis = Matrix.Rotation(math.radians(k), 4, "X")
        arm.pose.bones[o3].matrix_basis = Matrix.Rotation(math.radians(k * .6), 4, "X")
        bpy.context.view_layer.update()
        rel[f"{lado}Thumb"] = [x, z, k, d]
    return rel


def fechar_dedos(arm, malhas, a, b, raio, passo=6, lados=("Left", "Right")):
    """Punho fechado em volta do cabo (cilindro a-b). Cada dedo procura as três dobras que encostam mais
    falanges sem entrar no cabo; o polegar vem pelo outro lado, até perto da ponta do indicador."""
    a, b = Vector(a), Vector(b)
    u = (b - a).normalized()
    e1 = u.orthogonal().normalized()
    e2 = u.cross(e1)
    U_ = np.array([e1, e2])
    U3 = np.array([e1, e2, u])
    ab = arm.data.bones

    def cadeia(lado, d):
        os_ = [f"{P}{lado}Hand{d}{i}" for i in (1, 2, 3)]
        pai = ab[os_[0]].parent
        rel_ = [(ab[o].parent.matrix_local.inverted() @ ab[o].matrix_local) for o in os_]
        pts = []
        for o in os_:
            p = pontos_do_osso(malhas, o)
            inv = ab[o].matrix_local.inverted()
            pts.append(np.array([[*(inv @ q), 1.0] for q in p]) if p else np.zeros((0, 4)))
        return os_, arm.pose.bones[pai.name].matrix.copy(), rel_, pts

    def poe(base, rel_, pts, rots):
        M, out = base, []
        for r, R, p in zip(rel_, rots, pts):
            M = M @ r @ R
            if len(p):
                q = (p @ np.array(M).T)[:, :3] - np.array(a)
                out.append(q @ U3.T)                          # (plano do cabo, ao longo dele)
            else:
                out.append(np.zeros((0, 3)))
        return out
    rad = math.radians
    rel = {}
    for lado in lados:
        s = LADOS[lado]
        pontas = []
        for d in ("Index", "Middle", "Ring", "Pinky"):
            os_, base, rel_, pts = cadeia(lado, d)
            if not len(pts[0]):                               # a leve tem dois dedos por bloco: o par copia o vizinho
                continue
            best = None
            for g1 in range(12, 97, passo):
                for g2 in range(20, 107, passo):
                    for f3 in (.45, .7, .9):
                        g = (g1, g2, g2 * f3)
                        q = poe(base, rel_, pts, [Matrix.Rotation(rad(-s * x), 4, "Z") for x in g])
                        D = [np.linalg.norm(x[:, :2], axis=1).min() - raio for x in q]
                        c = sum(abs(x) * w + max(0, -x - .0008) * 14 for x, w in zip(D, (.8, 1.0, 1.2)))
                        c += .0011 * abs(g2 - g1 * .95) / 20
                        if best is None or c < best[0]:
                            best = (c, g, [round(float(x) * 1000, 1) for x in D], q[2][:, :2].mean(0))
            _, g, D, pt = best
            pontas.append(pt)
            for o, x in zip(os_, g):
                arm.pose.bones[o].matrix_basis = Matrix.Rotation(rad(-s * x), 4, "Z")
            rel[f"{lado}{d}"] = [round(x) for x in g] + [D]
        for vaz, che in (("Index", "Middle"), ("Pinky", "Ring")):
            if f"{lado}{vaz}" not in rel:
                for i in (1, 2, 3):
                    arm.pose.bones[f"{P}{lado}Hand{vaz}{i}"].matrix_basis = arm.pose.bones[f"{P}{lado}Hand{che}{i}"].matrix_basis.copy()
        os_, base, rel_, pts = cadeia(lado, "Thumb")
        alvo = pontas[0] / np.linalg.norm(pontas[0])
        # o polegar não pode atravessar a própria mão nem o indicador
        ind = [f"{P}{lado}Hand"] + [f"{P}{lado}HandIndex{i}" for i in (1, 2, 3)]
        bpy.context.view_layer.update()
        viz = []
        for o in ind:
            D_ = delta(arm, o)
            viz += [np.array(D_ @ v) - np.array(a) for v in pontos_do_osso(malhas, o)]
        viz = np.array(viz)
        longe = np.linalg.norm(viz - (np.array(base @ rel_[0].translation) - np.array(a)), axis=1) > .024
        viz3 = viz[longe]
        meta = np.c_[viz3 @ U_.T, viz3 @ np.array(u)]
        q3 = lambda q: q[1:]  # noqa: E731
        best = None
        for x in range(-60, 61, 10):
            for z in range(-60, 61, 10):
                for y in (-30, 0, 30):
                    R1 = Matrix.Rotation(rad(y), 4, "Y") @ Matrix.Rotation(rad(x), 4, "X") @ Matrix.Rotation(rad(z), 4, "Z")
                    for k in range(-60, 61, 15):
                        q = poe(base, rel_, pts, [R1, Matrix.Rotation(rad(k), 4, "X"), Matrix.Rotation(rad(k * .8), 4, "X")])
                        D = [np.linalg.norm(w[:, :2], axis=1).min() - raio for w in q]
                        t = q[2][:, :2].mean(0)
                        c = abs(D[1]) + 1.3 * abs(D[2]) + sum(max(0, -w - .0008) * 14 for w in D)
                        c += .006 * (1 - float(t @ alvo) / np.linalg.norm(t))
                        c += sum(max(0, .0125 - np.linalg.norm(w[:, None] - meta[None], axis=2).min()) for w in q3(q)) * 3 + (abs(x) + abs(z) + abs(y)) * 1.2e-5 + abs(k) * 1e-5
                        if best is None or c < best[0]:
                            best = (c, x, y, z, k, [round(float(w) * 1000, 1) for w in D])
        _, x, y, z, k, D = best
        arm.pose.bones[os_[0]].matrix_basis = Matrix.Rotation(rad(y), 4, "Y") @ Matrix.Rotation(rad(x), 4, "X") @ Matrix.Rotation(rad(z), 4, "Z")
        arm.pose.bones[os_[1]].matrix_basis = Matrix.Rotation(rad(k), 4, "X")
        arm.pose.bones[os_[2]].matrix_basis = Matrix.Rotation(rad(k * .8), 4, "X")
        rel[f"{lado}Thumb"] = [x, y, z, k, D]
    bpy.context.view_layer.update()
    return rel


def paineis(arm):
    """sec_capa_E/D copiam o balanço do braço, sem torção: o maior entre o repouso e o do braço."""
    pai = delta(arm, "sec_capa").to_3x3()
    out = {}
    for lado, s, osso in (("Left", 1, "sec_capa_E"), ("Right", -1, "sec_capa_D")):
        d = pai.transposed() @ (delta(arm, P + lado + "Arm").to_3x3() @ Vector((s, 0, 0)))
        d.x = s * max(0.0, s * d.x)                             # nunca para dentro do corpo
        d.y = min(d.y, max(0.0, -d.z) * math.tan(math.radians(20)))
        q = Vector((0, 0, -1)).rotation_difference(d.normalized())
        orientar(arm, osso, pai @ q.to_matrix())
        out[osso] = round(math.degrees(q.angle), 1)
    return out


def bracos_baixos(arm, lateral=0.0, frente=0.0, so=None):
    """Braços pendurados, com abdução/elevação em graus (para medir folgas)."""
    for lado, s in LADOS.items():
        if so and lado != so:
            la, fr = 0.0, 0.0
        else:
            la, fr = lateral, frente
        d = Vector((s * math.sin(math.radians(la)), 0, -math.cos(math.radians(la))))
        d = Matrix.Rotation(math.radians(-fr), 3, "X") @ d if fr else d
        if fr and d.y > 0:
            d.y = -d.y
        pai = delta(arm, "sec_capa").to_3x3()
        D = _base(pai @ d, pai @ Vector((0, -1, 0)) if abs(d.y) < .95 else pai @ Vector((0, 0, 1))) @ _base((s, 0, 0), (0, -1, 0)).transposed()
        for n in ("Arm", "ForeArm", "Hand"):
            orientar(arm, P + lado + n, D)


# Ajuste sobre o design (os braços do rig são ~65 mm mais curtos que os supostos): a roçadoura fica a
# 220 mm do corpo (era 240) e a 48 graus (era 46); a mão esquerda pega em 1040 e a direita em 1150.
PONTA, LAMINA, PEGA_E, PEGA_D = (680, -220, 0), (-420, -220, 1230), 1040, 1150


def parado(arm, malhas, props, inclina=(5, 5, 4), coxa=-14, joelho=26, tornozelo=-12, pes=.420, raio_cabo=.0165):
    """Pose de apresentação (design, seção 8). Devolve o relatório."""
    zerar(arm)
    X = (1, 0, 0)
    abre = math.degrees(math.atan2(pes / 2 - abs(arm.data.bones[P + "LeftFoot"].head_local.x), .80))
    for lado, s in LADOS.items():
        girar(arm, P + lado + "UpLeg", X, coxa)
        girar(arm, P + lado + "UpLeg", (0, 1, 0), -s * abre)
        girar(arm, P + lado + "Leg", X, joelho)
        girar(arm, P + lado + "Foot", X, tornozelo)
        girar(arm, P + lado + "Foot", (0, 1, 0), s * abre)
    # quadril um pouco para trás e para baixo, até a sola pousar
    solas = [(P + l + n, pontos_do_osso(malhas, P + l + n)) for l in LADOS for n in ("Foot", "ToeBase")]
    chao = min((delta(arm, o) @ p).z for o, pts in solas for p in pts)
    b = arm.pose.bones[P + "Hips"]
    b.matrix = Matrix.Translation((0, 0, -chao)) @ b.matrix
    bpy.context.view_layer.update()
    for n, g in zip(("Spine", "Spine1", "Spine2"), inclina):
        girar(arm, P + n, X, g)
    for n in ("Spine1", "Spine2"):                          # ombro esquerdo vai à frente, para alcançar o cabo
        girar(arm, P + n, (0, 0, 1), -3)
    girar(arm, P + "LeftShoulder", (0, 1, 0), 8)
    girar(arm, P + "LeftShoulder", (0, 0, 1), -8)
    girar(arm, P + "Neck", (0, 0, 1), 6)
    girar(arm, P + "Neck", X, 6)
    girar(arm, P + "Head", X, -8)
    # roçadoura nos alvos, com a borda do pé do cabo só encostando no chão
    M = props.matriz_na_pose(PONTA, LAMINA)
    seno = math.sqrt(max(0, 1 - M.col[2].z ** 2))
    M = Matrix.Translation((0, 0, .015 * seno)) @ M
    ob = next((o for o in malhas if o.name.startswith("rocadoura")), None)
    if ob is not None:
        inv = arm.data.bones["sec_arma"].matrix_local.inverted()
        baixo = min((M @ inv @ v.co).z for v in ob.data.vertices)
        M = Matrix.Translation((0, 0, -baixo)) @ M
    eixo = M.to_3x3() @ Vector((0, 0, 1))
    ori = M.translation.copy()
    na = lambda s: M @ Vector(props.ponto(s, props._flecha(s)))  # noqa: E731
    rel = {"Direito": braco(arm, "Right", na(PEGA_D), eixo), "Esquerdo": braco(arm, "Left", na(PEGA_E), eixo, frente=14)}
    arm.pose.bones["sec_arma"].matrix = M
    bpy.context.view_layer.update()
    rel["dedos"] = {**fechar_dedos(arm, malhas, na(1000), na(1180), raio_cabo, lados=("Left",)), **fechar_por_passo(arm, malhas, na(1000), na(1180), raio_cabo, ("Right",))}
    arm.pose.bones["sec_arma"].matrix = M
    bpy.context.view_layer.update()
    rel["paineis"] = paineis(arm)
    # as pontas do linho caem a prumo, até 12 graus
    q = min(12, sum(inclina))
    girar(arm, "sec_linho", X, -q)
    rel["pes_mm"] = round(1000 * (arm.pose.bones[P + "LeftFoot"].head.x - arm.pose.bones[P + "RightFoot"].head.x))
    return rel
