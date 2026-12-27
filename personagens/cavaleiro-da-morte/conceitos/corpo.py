"""O homem por baixo do ferro: base humana do estúdio (dados CC0 do MakeHuman), só para proporção, pose e luvas.

`descanso()` devolve a T-pose com proporção de herói; `Pose` leva cada osso ao lugar por alvos no mundo
(tornozelos, punhos, direção do joelho e do cotovelo) e deforma a pele. Metros, frente -Y, esquerda dele +X.
"""
import math
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3] / "estudio"))

import cavalo as K  # noqa: E402  (põe campo.py no caminho)
import campo as C  # noqa: E402
from cavalo import unit  # noqa: E402

A3 = lambda *p: np.array(p, float)  # noqa: E731
HOMEM = {"gender": 1.0, "age": .60, "muscle": .88, "weight": .56, "height": .72, "proportions": .95,
         "race": {"caucasian": .9, "african": .05, "asian": .05},
         "alvos": {"neck/neck-scale-horiz-incr": .5, "torso/torso-scale-horiz-incr": .45, "torso/torso-vshape-incr": .5}}
SOLA = .026
ESTICA = 1.07                                                          # pernas de herói: osso esticado ao comprido
MAO = 1.13                                                            # escala das mãos
P = "mixamorig:"


def giro(eixo, graus):
    k = unit(eixo)
    a = math.radians(graus)
    M = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + math.sin(a) * M + (1 - math.cos(a)) * M @ M


def quadro(y, z):
    """Colunas ortonormais (x, y, z): y dado, z o mais perto do pedido."""
    y = unit(y)
    z = np.asarray(z, float)
    z = unit(z - y * (y @ z))
    return np.stack([np.cross(y, z), y, z], 1)


def descanso(altura=1.90):
    def conta():
        import bpy
        import humano as H
        m = bpy.data.materials.new("_pele")
        corpo, arm = H.criar_humano(HOMEM, m, altura_m=altura)
        H.tpose(arm)
        me = corpo.data
        V = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", V)
        me.calc_loop_triangles()
        F = np.empty(len(me.loop_triangles) * 3, np.int32)
        me.loop_triangles.foreach_get("vertices", F)
        nomes = [b.name.replace(P, "") for b in arm.data.bones]
        hd = np.array([b.head_local for b in arm.data.bones])
        tl = np.array([b.tail_local for b in arm.data.bones])
        pai = np.array([nomes.index(b.parent.name.replace(P, "")) if b.parent else -1 for b in arm.data.bones])
        W = np.zeros((len(me.vertices), len(nomes)), np.float32)
        gi = {g.index: nomes.index(g.name.replace(P, "")) for g in corpo.vertex_groups if g.name.replace(P, "") in nomes}
        for v in me.vertices:
            for g in v.groups:
                if g.group in gi:
                    W[v.index, gi[g.group]] = g.weight
        W /= W.sum(1, keepdims=True) + 1e-9
        for o in (corpo, arm):
            bpy.data.objects.remove(o, do_unlink=True)
        return V.reshape(-1, 3), F.reshape(-1, 3), np.array(nomes), hd, tl, pai, W
    return C.guardar("cav_corpo", conta, repr(HOMEM), altura)


def dois_ossos(a, alvo, L1, L2, polo):
    """IK de dois ossos: devolve o meio e a ponta (encurta o alvo se não chegar)."""
    a, alvo = np.asarray(a, float), np.asarray(alvo, float)
    v = alvo - a
    d = np.linalg.norm(v)
    m = min(d, (L1 + L2) * .996)
    u = v / d
    p = np.asarray(polo, float)
    p = unit(p - u * (u @ p))
    c = (L1 * L1 + m * m - L2 * L2) / (2 * L1 * m)
    return a + u * L1 * c + p * L1 * math.sqrt(max(0, 1 - c * c)), a + u * m


class Pose:
    def __init__(s, altura=1.90):
        s.V0, s.F, s.nomes, s.hd, s.tl, s.pai, s.W = descanso(altura)
        s.nomes = [str(n) for n in s.nomes]
        s.i = {n: k for k, n in enumerate(s.nomes)}
        for lado in ("Left", "Right"):                                  # mão de quem carrega ferro
            j = [k for k, n in enumerate(s.nomes) if n.startswith(lado + "Hand")]
            c = s.hd[s.i[lado + "Hand"]].copy()
            w = s.W[:, j].sum(1, keepdims=True)
            s.V0 = s.V0 + (s.V0 - c) * (MAO - 1) * w
            s.hd[j], s.tl[j] = c + (s.hd[j] - c) * MAO, c + (s.tl[j] - c) * MAO
        s.R = {n: np.eye(3) for n in s.nomes}                          # giro do osso no mundo
        s.p = {n: s.hd[s.i[n]].astype(float) for n in s.nomes}         # cabeça do osso no mundo
        s.E = {n: np.eye(3) for n in s.nomes}
        for l in ("Left", "Right"):
            for a, b in (("UpLeg", "Leg"), ("Leg", "Foot")):
                d = unit(s.h0(l + b) - s.h0(l + a))
                s.E[l + a] = np.eye(3) + (ESTICA - 1) * np.outer(d, d)

    def h0(s, n):
        return s.hd[s.i[n]].astype(float)

    def leva(s, n, x):
        """Ponto de descanso x -> mundo, preso ao osso n."""
        return (np.asarray(x, float) - s.h0(n)) @ s.E[n].T @ s.R[n].T + s.p[n]

    def quadro(s, n):
        """(R, cabeça no mundo, cabeça em descanso); LeftElbow e LeftKnee ficam a meio da dobra."""
        if n.endswith("Ombro"):                                        # telhas de baixo: entre o tronco e o braço
            return s.R["Spine2"], s.p[n[:-5] + "Arm"], s.h0(n[:-5] + "Arm")
        if n.endswith("Tasset"):                                       # escarcela: segue a coxa a 60%
            Q = s.R[n[:-6] + "UpLeg"] @ s.R["Hips"].T
            an = math.degrees(math.acos(np.clip((np.trace(Q) - 1) / 2, -1, 1)))
            M = giro(np.array([Q[2, 1] - Q[1, 2], Q[0, 2] - Q[2, 0], Q[1, 0] - Q[0, 1]]), an * .6) if an > .1 else np.eye(3)
            h = s.h0(n[:-6] + "UpLeg") + [0, 0, .04]
            return M @ s.R["Hips"], s.leva("Hips", h), h
        for a, b, c in (("Elbow", "Arm", "ForeArm"), ("Knee", "UpLeg", "Leg")):
            if n.endswith(a):
                l = n[:-len(a)]
                Q = s.R[l + c] @ s.R[l + b].T
                an = math.degrees(math.acos(np.clip((np.trace(Q) - 1) / 2, -1, 1)))
                e = np.array([Q[2, 1] - Q[1, 2], Q[0, 2] - Q[2, 0], Q[1, 0] - Q[0, 1]])
                M = giro(e, an / 2) if an > .1 else np.eye(3)
                return M @ s.R[l + b], s.p[l + c], s.h0(l + c)
        return s.R[n] @ s.E[n], s.p[n], s.h0(n)

    def filhos(s, n):
        for m in s.nomes:
            if s.pai[s.i[m]] == s.i[n]:
                s.p[m] = s.leva(n, s.h0(m))
                s.R[m] = s.R[n]
                s.filhos(m)

    def gira(s, n, R):
        """R no mundo, somado ao que o osso já tem."""
        s.R[n] = np.asarray(R) @ s.R[n]
        s.filhos(n)

    def poe(s, n, R):
        s.R[n] = np.asarray(R)
        s.filhos(n)

    def tronco(s, quadril=(0, 0, 0), bacia=(0, 0, 0), coluna=(0, 0, 0), cabeca=(0, 0, 0)):
        """Deslocamento do quadril (m) e giros em graus (x = para a frente, y = para o lado, z = roda para a esquerda dele)."""
        e = lambda v: giro((0, 0, 1), v[2]) @ giro((0, 1, 0), v[1]) @ giro((1, 0, 0), v[0])  # noqa: E731
        s.p["Hips"] = s.h0("Hips") + quadril
        s.poe("Hips", e(bacia))
        for n in ("Spine", "Spine1", "Spine2"):
            s.gira(n, e(np.array(coluna) / 3))
        s.gira("Neck", e(np.array(cabeca) * .4))
        s.gira("Head", e(np.array(cabeca) * .6))

    def dorso(s, coluna=(0, 0, 0), cabeca=(0, 0, 0)):
        """Giros da coluna e da cabeça. Chamar DEPOIS de `assenta`, que volta a pôr tudo o que está acima da bacia a direito."""
        e = lambda v: giro((0, 0, 1), v[2]) @ giro((0, 1, 0), v[1]) @ giro((1, 0, 0), v[0])  # noqa: E731
        for n in ("Spine", "Spine1", "Spine2"):
            s.gira(n, e(np.array(coluna) / 3))
        s.gira("Neck", e(np.array(cabeca) * .4))
        s.gira("Head", e(np.array(cabeca) * .6))

    def assenta(s, pes, estica=.988):
        """Baixa a bacia até a perna mais esticada chegar ao chão com o joelho quase direito. pes = {lado: tornozelo}."""
        L = ESTICA * (np.linalg.norm(s.h0("LeftLeg") - s.h0("LeftUpLeg")) + np.linalg.norm(s.h0("LeftFoot") - s.h0("LeftLeg")))
        d = []
        for l, t in pes.items():
            q = s.p[l + "UpLeg"]
            h = np.linalg.norm((q - t)[:2])
            d.append(t[2] + math.sqrt((L * estica) ** 2 - h * h) - q[2])
        s.p["Hips"] = s.p["Hips"] + [0, 0, min(d)]
        s.filhos("Hips")

    def ombro(s, lado, frente=0, sobe=0):
        k = 1 if lado == "Left" else -1
        s.gira(lado + "Shoulder", giro((0, 1, 0), -k * sobe) @ giro((0, 0, 1), -k * frente))

    def perna(s, lado, tornozelo, joelho=(0, -1, 0), ponta=0.0, tomba=0.0):
        """ponta = graus do pé para fora."""
        k = 1 if lado == "Left" else -1
        a, b, c = lado + "UpLeg", lado + "Leg", lado + "Foot"
        L1, L2 = np.linalg.norm(s.h0(b) - s.h0(a)) * ESTICA, np.linalg.norm(s.h0(c) - s.h0(b)) * ESTICA
        j, t = dois_ossos(s.p[a], tornozelo, L1, L2, joelho)
        for n, q0, q1, w0, w1 in ((a, s.h0(a), s.h0(b), s.p[a], j), (b, s.h0(b), s.h0(c), j, t)):
            fr = np.asarray(joelho, float)
            s.poe(n, quadro(w1 - w0, fr) @ quadro(q1 - q0, (0, -1, 0)).T)
        s.poe(c, giro((0, 0, 1), k * ponta) @ giro((1, 0, 0), tomba))
        s.p[c] = t
        s.filhos(c)

    def braco(s, lado, punho, cotovelo, mao=None, torce=.5):
        """cotovelo = direção para onde aponta; mao = giro da mão no mundo (3x3) ou None (segue o antebraço)."""
        a, b, c = lado + "Arm", lado + "ForeArm", lado + "Hand"
        L1, L2 = np.linalg.norm(s.h0(b) - s.h0(a)), np.linalg.norm(s.h0(c) - s.h0(b))
        j, t = dois_ossos(s.p[a], punho, L1, L2, cotovelo)
        # em descanso o cotovelo aponta para trás (+Y)
        n = unit(np.cross(j - s.p[a], t - j)) if np.linalg.norm(np.cross(j - s.p[a], t - j)) > 1e-5 else None
        tras = unit(np.asarray(cotovelo, float))
        s.poe(a, quadro(j - s.p[a], tras) @ quadro(s.h0(b) - s.h0(a), (0, 1, 0)).T)
        s.poe(b, quadro(t - j, tras) @ quadro(s.h0(c) - s.h0(b), (0, 1, 0)).T)
        s.p[b], s.p[c] = j, t
        if mao is not None:
            # o antebraço roda metade do que a mão roda
            d = unit(t - j)
            x0, x1 = s.R[b] @ A3(0, 1, 0), np.asarray(mao) @ A3(0, 1, 0)
            x0, x1 = unit(x0 - d * (d @ x0)), unit(x1 - d * (d @ x1))
            g = math.degrees(math.atan2(np.cross(x0, x1) @ d, x0 @ x1))
            s.torcido = g
            s.R[b] = giro(d, g * torce) @ s.R[b]
            s.p[c] = t
            s.poe(c, mao)
        else:
            s.poe(c, s.R[b])
        return n

    def dedos(s, lado, dobra, polegar=(20, 0, 25, 20), abre=0.0):
        """dobra = (3 falanges) ou {dedo: (3)}; polegar = (oposição, abre, dobra 2, dobra 3)."""
        k = 1 if lado == "Left" else -1
        H = s.R[lado + "Hand"]
        for q, d in enumerate(("Index", "Middle", "Ring", "Pinky")):
            g = dobra[d] if isinstance(dobra, dict) else dobra
            R = H @ giro((0, 0, 1), k * abre * (q - 1.5) / 1.5)
            for f in range(3):
                n = f"{lado}Hand{d}{f + 1}"
                R = R @ giro((0, k, 0), g[f])
                s.poe(n, R)
        ops, ab, d2, d3 = polegar
        n1 = f"{lado}HandThumb1"
        u = unit(s.h0(f"{lado}HandThumb2") - s.h0(n1))
        eixo = unit(np.cross(u, (0, 0, -1)))
        R = H @ giro((1, 0, 0), ops) @ giro((0, 0, 1), k * ab)
        s.poe(n1, R)
        fl = unit(A3(k * .25, .75, -.6))                                # a ponta fecha para a palma e para trás
        eixo = unit(np.cross(u, fl))
        for f, g in ((2, d2), (3, d3)):
            R = R @ giro(eixo, g)
            s.poe(f"{lado}HandThumb{f}", R)

    def segura(s, lado, ponto, eixo, cotovelo, raio=.020, obliqua=12, para=None, folga=.030, of=.078):
        """A palma no ponto da haste, com o polegar para o lado de `eixo`. O giro à volta da haste é o que dobra menos o punho."""
        k = 1 if lado == "Left" else -1
        ponto, eixo = np.asarray(ponto, float), unit(eixo)
        melhor = None
        for g in range(0, 360, 6):
            t = quadro(eixo, (0, 0, 1) if abs(eixo[2]) < .9 else (0, 1, 0))
            ded = giro(eixo, g) @ t[:, 2]                               # direção dos dedos
            # mão em descanso: dedos = k x; polegar = -y; palma = -z
            y = -eixo
            x = k * ded
            H = np.stack([x, y, np.cross(x, y)], 1) @ giro((0, 0, 1), k * obliqua)
            w = ponto - H @ A3(k * of, 0.0, -(raio + folga))
            _, tq = dois_ossos(s.p[lado + "Arm"], w, *s._l(lado), cotovelo)
            j, _ = dois_ossos(s.p[lado + "Arm"], w, *s._l(lado), cotovelo)
            fa = unit(tq - j)
            erro = math.degrees(math.acos(np.clip(fa @ (H @ A3(k, 0, 0)), -1, 1))) + 900 * np.linalg.norm(tq - w)
            tr = s.R[lado + "Shoulder"]
            del tr
            if melhor is None or erro < melhor[0]:
                melhor = (erro, H, w)
        s.erro_punho = melhor[0]
        s.braco(lado, melhor[2], cotovelo, melhor[1])
        return melhor[1]

    def _l(s, lado):
        a, b, c = (s.h0(lado + n) for n in ("Arm", "ForeArm", "Hand"))
        return np.linalg.norm(b - a), np.linalg.norm(c - b)

    def pele(s):
        M = np.stack([s.R[n] @ s.E[n] for n in s.nomes])
        t = np.stack([s.p[n] - s.R[n] @ s.E[n] @ s.h0(n) for n in s.nomes])
        Q = np.einsum("vj,jab,vb->va", s.W, M, s.V0, optimize=True) + s.W @ t
        return Q

    def seleciona(s, nomes, limite=.5):
        """Faces cujo peso nos ossos dados passa do limite -> (V, F) da pele na pose."""
        idx = [s.i[n] for n in s.nomes if any(n.startswith(q) for q in nomes)]
        w = s.W[:, idx].sum(1)
        F = s.F[(w[s.F] > limite).all(1)]
        us, inv = np.unique(F, return_inverse=True)
        return s.pele()[us], inv.reshape(-1, 3), us
