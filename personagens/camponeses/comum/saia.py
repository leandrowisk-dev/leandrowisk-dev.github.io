"""Pano comprido simulado só com os ossos que ele tem (setor Animador).

Em vez de simular a malha e perder o resultado na exportação, a física corre direto sobre os poucos ossos `sec_*`: a cada passo,
os giros, deslocamentos e (nos ossos de ponta) as escalas são os que deixam o pano, já com os pesos da malha, na posição de menor
energia: inércia, peso, tecido que não estica, resistência a amassar, chão com atrito e pernas. O que sai já é chave de osso.

    solto = Saia([modelo_cheia, modelo_leve], ficha.saia)
    M_sec = solto.correr(M, mole=curva, ciclo=False)      # {osso: (T, 4, 4)} descanso -> pose
"""
import numpy as np
from mathutils.bvhtree import BVHTree
from scipy.optimize import minimize

P, FPS, G = "mixamorig:", 30.0, 9.8


def expm(r):
    """(..., 3) vetor de rotação em radianos -> (..., 3, 3)."""
    r = np.asarray(r, float)
    a = np.sqrt((r * r).sum(-1) + 1e-18)[..., None, None]
    K = np.zeros(r.shape[:-1] + (3, 3))
    K[..., 0, 1], K[..., 0, 2], K[..., 1, 0], K[..., 1, 2], K[..., 2, 0], K[..., 2, 1] = -r[..., 2], r[..., 1], r[..., 2], -r[..., 0], -r[..., 1], r[..., 0]
    return np.eye(3) + np.sin(a) / a * K + (1 - np.cos(a)) / a ** 2 * (K @ K)


def capsula(a, b, ra, rb, n=14, m=7):
    """Tubo com tampas entre a e b: (V, F)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = b - a
    L = np.linalg.norm(d)
    d = d / L
    x = np.cross(d, [0.3, 1, 0.2])
    x /= np.linalg.norm(x)
    y = np.cross(d, x)
    an = [(-ra * np.cos(t), ra * np.sin(t)) for t in np.linspace(.12, np.pi / 2, 4)] + [(L * k / m, ra + (rb - ra) * k / m) for k in range(1, m)] + [(L + rb * np.cos(t), rb * np.sin(t)) for t in np.linspace(np.pi / 2, .12, 4)]
    th = np.arange(n) * 2 * np.pi / n
    V = np.concatenate([a + d * h + r * (np.cos(th)[:, None] * x + np.sin(th)[:, None] * y) for h, r in an])
    F = []
    for i in range(len(an) - 1):
        for j in range(n):
            p, q, r, s = i * n + j, i * n + (j + 1) % n, (i + 1) * n + j, (i + 1) * n + (j + 1) % n
            F += [(p, q, r), (q, s, r)]
    k = len(an) - 1
    F += [(0, j + 1, j) for j in range(1, n - 1)] + [(k * n, k * n + j, k * n + j + 1) for j in range(1, n - 1)]
    return V, np.array(F)


class Saia:
    """conf: cima, baixo = ossos de cada nível (baixo pode ser vazio; os ossos sem filho recebem escala); pano = peças que
    pendem; pernas = peças que empurram; coxa, joelho, quadril = raios (m) do corpo que a malha não tem. Opcionais: junto = {osso: osso da
    saia com que ele anda} (avental solto por cima); toca = peças de `pano` que as pernas empurram (sem ela, só a primeira); ancora = osso de que nascem os do
    primeiro nível (sem ela, a bacia)."""

    def __init__(self, modelos, conf):
        self.ms, self.c = modelos, conf
        m = modelos[0]
        self.oss = list(conf["cima"]) + list(conf["baixo"])
        self.nc = len(conf["cima"])
        self.pai = [m.pai[o] for o in self.oss]
        self.piv = np.array([m.cab[o] for o in self.oss])
        self.Q = np.array([m.rest[o][:3, :3] for o in self.oss])
        self.folha = np.array([not any(p == o for p in self.pai) for o in self.oss]) & conf.get("escala", True)
        blocos, arestas, pregas, massa, col, n0 = [], [], [], [], [], 0
        self.fixos, self.Wj = [], []
        for q, md in enumerate(modelos):
            ij = [md.ossos.index(o) for o in self.oss]
            F = md.tris(*conf["pano"])
            F = F[md.W[F][:, :, ij + [md.ossos.index(o) for o in conf.get("junto", ())]].sum((1, 2)) > .05]
            v = np.unique(F)
            inv = np.full(len(md.V), -1)
            inv[v] = np.arange(len(v))
            F = inv[F]
            W, X = md.W[v], md.V[v]
            if conf.get("junto"):
                W = W.copy()
                for de, para in conf["junto"].items():
                    a, b = md.ossos.index(de), md.ossos.index(para)
                    W[:, b] += W[:, a]
                    W[:, a] = 0
            B = np.concatenate([np.c_[W[:, i, None] * (X - self.piv[k]), W[:, i]] for k, i in enumerate(ij)], 1)       # (n, 4J)
            Wf = W.copy()
            Wf[:, ij] = 0
            a = np.linalg.norm(np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]]), axis=1) / 2
            mv = np.zeros(len(v))
            np.add.at(mv, F.ravel(), np.repeat(a / 3, 3))
            e = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0)
            l0 = np.linalg.norm(X[e[:, 0]] - X[e[:, 1]], axis=1)
            ok = l0 > .004
            blocos.append(B)
            self.fixos.append((md, X, Wf))
            self.Wj.append(W[:, ij])
            massa.append(mv / mv.sum() * (1.0 if q == 0 else .5))
            arestas.append((e[ok] + n0, l0[ok]))
            pregas.append(np.abs(X[e[ok, 0], 2] - X[e[ok, 1], 2]) / l0[ok] < .5)    # na largura as pregas abrem: cede mais
            # pontos de contato: vértices, meios de aresta compridos e centros
            C = [np.c_[np.arange(len(v)), np.arange(len(v)), np.arange(len(v))]]
            if q == 0:                                                           # a peça que encosta na perna leva a malha fina de pontos
                den = np.isin(v, md.verts(*conf.get("toca", conf["pano"][:1])))
                e2 = e[(l0 > .05) & den[e].all(1)]
                C += [F[den[F].all(1)], np.c_[e2, e2[:, :1]]]
            else:
                C = [C[0][np.isin(v, md.verts(*conf.get("toca", conf["pano"][:1])))]]
            col.append(np.concatenate(C) + n0)
            n0 += len(v)
        self.B, self.m, self.C = np.concatenate(blocos), np.concatenate(massa), np.concatenate(col)
        self.m = self.m / self.m.sum()
        self.e, self.l0 = np.concatenate([a for a, _ in arestas]), np.concatenate([b for _, b in arestas])
        self.prega = np.concatenate(pregas)
        self.me = (self.m[self.e[:, 0]] + self.m[self.e[:, 1]]) / 2
        self.me = self.me / self.me.sum()
        self.mc = self.m[self.C].mean(1)
        self.mc = np.maximum(self.mc / self.mc.sum(), .3 / len(self.C))
        X = np.concatenate([x for _, x, _ in self.fixos])[self.C].mean(1)
        c0 = (m.cab[P + "LeftLeg"] + m.cab[P + "RightLeg"]) / 2
        self.fora = (X - c0) * [1, 1, 0]                                         # para que lado das pernas cada ponto fica
        self.fora /= np.linalg.norm(self.fora, axis=1, keepdims=True)
        # corpo
        V, F, W, n0 = [], [], [], 0
        ix = {o: i for i, o in enumerate(m.ossos)}
        f = m.tris(*conf["pernas"])
        v = np.unique(f)
        inv = np.full(len(m.V), -1)
        inv[v] = np.arange(len(v))
        V.append(m.V[v]), W.append(m.W[v]), F.append(inv[f])
        n0 = len(v)
        cab = lambda n: m.cab[P + n]  # noqa: E731
        extra = []
        for l in ("Left", "Right"):
            h, k = cab(l + "UpLeg"), cab(l + "Leg")
            extra.append((*capsula(h + (k - h) * .10, k, conf["coxa"], conf["joelho"]), l + "UpLeg"))
        a, b = cab("LeftUpLeg"), cab("RightUpLeg")
        extra.append((*capsula(a + [-.02, .015, .03], b + [.02, .015, .03], conf["quadril"], conf["quadril"]), "Hips"))
        for v, f, o in extra:
            w = np.zeros((len(v), len(m.ossos)))
            w[:, ix[P + o]] = 1
            V.append(v), W.append(w), F.append(f + n0)
            n0 += len(v)
        self.cV, self.cW, self.cF = np.concatenate(V), np.concatenate(W), np.concatenate(F)

    # ---- parâmetros -> transformações ------------------------------------------
    def monta(self, p, R0):
        """p: (J, 9) giro, deslocamento e log da escala; devolve A (J, 3, 3)."""
        S = np.exp(p[:, 6:9])
        return expm(p[:, :3]) @ R0 @ (self.Q * S[:, None, :]) @ np.transpose(self.Q, (0, 2, 1))

    def ancora(self, A, d, Mh):
        """Ponto de apoio de cada osso, que vai com o osso-pai."""
        o = np.empty((len(self.oss), 3))
        for j, pa in enumerate(self.pai):
            if pa in self.oss:
                i = self.oss.index(pa)
                o[j] = A[i] @ (self.piv[j] - self.piv[i]) + o[i] + d[j]
            else:
                o[j] = Mh[:3, :3] @ self.piv[j] + Mh[:3, 3] + d[j]
        return o

    def energia(self, x, est):
        J = len(self.oss)
        p = x.reshape(J, 9)
        A = self.monta(p, est["R0"])
        o = self.ancora(A, p[:, 3:6], est["Mh"])
        X = np.concatenate([np.transpose(A, (0, 2, 1)), o[:, None]], 1).reshape(4 * J, 3)                 # linhas: colunas de A, depois o
        V = self.B @ X + est["fixo"]
        k, gV = est["k"], 0.0
        D = V - est["pred"]
        E = (self.m[:, None] * D * D).sum() * k["in"]
        gV = 2 * k["in"] * self.m[:, None] * D
        E += G * (self.m * V[:, 2]).sum()
        gV[:, 2] += G * self.m
        if est["veste"] is not None:
            alvo, kv = est["veste"]
            D = V - alvo
            E += kv * (self.m[:, None] * D * D).sum()
            gV += 2 * kv * self.m[:, None] * D
        d = V[self.e[:, 0]] - V[self.e[:, 1]]
        l = np.sqrt((d * d).sum(1)) + 1e-9
        s = l / self.l0 - 1
        ks = np.where(s > 0, np.where(self.prega, k["prega"], k["estica"]), k["amassa"])
        E += (self.me * ks * s * s).sum()
        g = (2 * self.me * ks * s / self.l0 / l)[:, None] * d
        for c in range(3):
            gV[:, c] += np.bincount(self.e[:, 0], g[:, c], len(V)) - np.bincount(self.e[:, 1], g[:, c], len(V))
        S = V[self.C].mean(1)
        gS = np.zeros_like(S)
        # corpo
        i, n, h = est["cont"]
        if len(i):
            f = np.minimum((S[i] * n).sum(1) - h, 0)
            u = 1 + (f / .012) ** 2                                              # quanto mais fundo, mais duro
            E += k["toca"] * (self.mc[i] * f * f * u).sum()
            np.add.at(gS, i, (2 * k["toca"] * self.mc[i] * f * (2 * u - 1))[:, None] * n)
        # chão
        f = np.minimum(S[:, 2] - k["piso"], 0)
        u = 1 + (f / .008) ** 2
        E += k["chao"] * (self.mc * f * f * u).sum()
        gS[:, 2] += 2 * k["chao"] * self.mc * f * (2 * u - 1)
        a = est["atrito"]
        if len(a):
            f = S[a, :2] - est["Sant"][a, :2]
            E += k["atrito"] * (self.mc[a, None] * f * f).sum()
            np.add.at(gS, (a[:, None], np.array([[0, 1]])), 2 * k["atrito"] * self.mc[a, None] * f)
        for q in range(3):
            for c in range(3):
                gV[:, c] += np.bincount(self.C[:, q], gS[:, c] / 3, len(V))
        # volta para os parâmetros
        gX = (self.B.T @ gV).reshape(J, 4, 3)
        gA, go = np.transpose(gX[:, :3], (0, 2, 1)).copy(), gX[:, 3].copy()
        gp = np.zeros((J, 9))
        for j in range(J - 1, -1, -1):                                          # filhos antes dos pais
            gp[j, 3:6] = go[j]
            if self.pai[j] in self.oss:
                i = self.oss.index(self.pai[j])
                go[i] += go[j]
                gA[i] += np.outer(go[j], self.piv[j] - self.piv[i])
        h_ = 1e-5
        for c in list(range(3)) + [6, 7, 8]:
            q = p.copy()
            q[:, c] += h_
            r = p.copy()
            r[:, c] -= h_
            gp[:, c] = ((self.monta(q, est["R0"]) - self.monta(r, est["R0"])) / (2 * h_) * gA).sum((1, 2))
        # presilhas: a costura quase não anda; a escala custa pouco; os vizinhos não se torcem à toa
        E += k["desl"] * (p[:, 3:6] ** 2).sum() + k["escala"] * (p[:, 6:9] ** 2).sum()
        gp[:, 3:6] += 2 * k["desl"] * p[:, 3:6]
        gp[:, 6:9] += 2 * k["escala"] * p[:, 6:9]
        gp[~self.folha, 6:9] = 0
        return E, gp.ravel()

    def contatos(self, S, Vc, pernas, Rh, lado=True):
        """`pernas`: [(cabeça, cauda)] das coxas e canelas. O ponto que passou para o lado errado da perna
        é mandado de volta pelo lado em que o pano nasceu."""
        bv = BVHTree.FromPolygons(Vc.tolist(), self.cF.tolist())
        i, n, h, folga = [], [], [], self.c.get("folga", .010)
        ds, dirs, eixo = [], [], []
        for a, b in pernas:
            e = b - a
            f = np.clip((S - a) @ e / (e @ e), 0, 1)
            ds.append(np.linalg.norm(S - a - f[:, None] * e, axis=1)), eixo.append(a + f[:, None] * e)
            u, v = Rh @ [0, 0, -1.], e / np.linalg.norm(e)                       # giro mínimo do prumo da bacia até a perna, sem torção
            k, c = np.cross(u, v), max(u @ v, -.98)
            d = self.fora @ Rh.T
            d = d + np.cross(k, d) + np.cross(k, np.cross(k, d)) / (1 + c)
            d = d - (d @ e)[:, None] * e / (e @ e)
            dirs.append(d / (np.linalg.norm(d, axis=1, keepdims=True) + 1e-9))
        qual = np.argmin(ds, 0)
        j = np.arange(len(S))
        dirs, eixo = np.array(dirs)[qual, j], np.array(eixo)[qual, j]
        for q, x in enumerate(S.tolist()):
            loc, nor, _, d = bv.find_nearest(x, .09)
            if loc is None:
                continue
            if lado and nor[0] * dirs[q, 0] + nor[1] * dirs[q, 1] + nor[2] * dirs[q, 2] < -.3 and np.linalg.norm(S[q] - eixo[q]) < .13:
                r = bv.ray_cast((eixo[q] + dirs[q] * .13).tolist(), (-dirs[q]).tolist(), .13)
                if r[0] is not None:
                    i.append(q), n.append(dirs[q]), h.append(float(np.array(r[0]) @ dirs[q]) + folga)
                    continue
            i.append(q)
            n.append(nor[:])
            h.append(loc @ nor + folga)
        return np.array(i, int), np.array(n).reshape(-1, 3), np.array(h)

    @staticmethod
    def no_bastao(S, a, b, r, eixo, perto=.05):
        """Haste de `a` a `b` encostada ao pano: o que está à altura dela fica do lado do corpo (`eixo`: linha do meio dele)."""
        e = b - a
        f = (S - a) @ e / (e @ e)
        p = a + np.clip(f, 0, 1)[:, None] * e
        u = eixo[1] - eixo[0]
        m = eixo[0] + np.clip((p - eixo[0]) @ u / (u @ u), 0, 1)[:, None] * u
        n = m - p
        n = n - (n @ e)[:, None] * e / (e @ e)
        n = n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-9)
        d = S - p
        fundo = (d * n).sum(1)
        i = np.nonzero((f > 0) & (f < 1) & (np.linalg.norm(d - fundo[:, None] * n, axis=1) < perto) & (fundo > -.14) & (fundo < r + .01))[0]
        return i, n[i], (p[i] * n[i]).sum(1) + r

    def correr(self, M, mole=None, voltas=1, passos=3, k=None, ar=.965, ini=None, lado=None, veste=None, depois=None, alvos=None, bastao=None):
        """M: ossos do corpo (T, 4, 4) por nome. `mole` (T,): 0 = pano armado, 1 = murcho. `lado`: quadro (de 0) a partir do qual o ponto
        que atravessou a perna sai pelo lado mais perto. `veste` (T,): puxão leve do pano
        para onde as pernas o levariam se fosse uma calça larga, para a barra não subir acima do joelho no tombo. `depois`: (peso (T,), dict) troca, conforme o peso, as
        constantes de `k` pelas do dict (o pano ganha folga só no trecho que precisa). `alvos` {osso: (T, 4, 4)}: outro destino para o puxão. `bastao` (osso, a, b, raio): haste reta, no
        descanso do osso, que empurra o pano para o lado do corpo. `voltas` > 1: ciclo, devolve a última."""
        T, J = len(M[P + "Hips"]), len(self.oss)
        K = dict({"estica": 2500., "prega": 120., "amassa": 14., "murcho": 14., "toca": 20000., "chao": 40000., "atrito": 60., "desl": 200., "escala": .10, "escala_armado": 3., "lim_d": .09, "lim_e": (-1.25, .30), "piso": .010}, **(k or {}))        # piso: altura (m) abaixo da qual o chão começa a empurrar
        mole = np.zeros(T) if mole is None else mole
        h = 1 / (FPS * passos)
        def corpo(t):
            fx = np.concatenate([md.pele_lote({o: m[t:t + 1] for o, m in M.items()}, None, X, Wf)[0] if Wf.any() else np.zeros_like(X) for md, X, Wf in self.fixos])
            al = None
            if veste is not None:
                L, R = [[M[P + l + o][t] for o in ("UpLeg", "Leg")] for l in ("Left", "Right")]
                al = np.zeros_like(fx)
                n0 = 0
                for (md, X, Wf), Wj in zip(self.fixos, self.Wj):
                    w = Wj / np.maximum(Wj.sum(1, keepdims=True), 1e-9)
                    for j, o in enumerate(self.oss):
                        n = 0 if j < self.nc else 1
                        for m_, f_ in ((alvos[o][t], 1.),) if alvos and o in alvos else ((L[n], {"E": 1, "D": 0}.get(o.rstrip("12")[-1], .5)), (R[n], {"E": 0, "D": 1}.get(o.rstrip("12")[-1], .5))):
                            if f_:
                                al[n0:n0 + len(X)] += f_ * w[:, j, None] * (X @ m_[:3, :3].T + m_[:3, 3])
                    n0 += len(X)
            return fx, self.ms[0].pele_lote({o: m[t:t + 1] for o, m in M.items()}, None, self.cV, self.cW)[0], M[self.c.get("ancora", P + "Hips")][t], al
        corpos = [corpo(t) for t in range(T)]
        ini = ini or {o: M[o][0] for o in self.oss}
        R0 = np.array([ini[o][:3, :3] for o in self.oss])
        x = np.zeros((J, 9))
        A = R0.copy()
        o0 = self.ancora(A, x[:, 3:6], corpos[0][2])
        for j, o in enumerate(self.oss):
            x[j, 3:6] = ini[o][:3, :3] @ self.piv[j] + ini[o][:3, 3] - o0[j]
        def pontos(x, R0, c):
            A = self.monta(x, R0)
            o = self.ancora(A, x[:, 3:6], c[2])
            return A, o, self.B @ np.concatenate([np.transpose(A, (0, 2, 1)), o[:, None]], 1).reshape(4 * J, 3) + c[0]
        A, o, V = pontos(x, R0, corpos[0])
        vel = np.zeros_like(V)
        fora = {n: np.tile(np.eye(4), (T, 1, 1)) for n in self.oss}
        def limites(K):
            return [b for j in range(J) for b in [(None, None)] * 3 + [(-K["lim_d"], K["lim_d"])] * 3 + ([tuple(K["lim_e"])] * 3 if self.folha[j] else [(0, 0)] * 3)]
        lim, K0 = limites(K), K
        n_q = (T - 1) * voltas
        def guarda(t, A, o):
            for j, n in enumerate(self.oss):
                fora[n][t, :3, :3], fora[n][t, :3, 3] = A[j], o[j] - A[j] @ self.piv[j]
        guarda(0, A, o)
        for q in range(1, n_q + 1):
            a, b = corpos[(q - 1) % (T - 1)], corpos[(q - 1) % (T - 1) + 1]
            t1 = (q - 1) % (T - 1) + 1
            for s in range(1, passos + 1):
                f = s / passos
                fx, Vc = a[0] * (1 - f) + b[0] * f, a[1] * (1 - f) + b[1] * f
                Mh = a[2] * (1 - f) + b[2] * f
                u = np.linalg.svd(Mh[:3, :3])
                Mh = Mh.copy()
                Mh[:3, :3] = u[0] @ u[2]
                pern = []
                for l in ("Left", "Right"):
                    for o1, o2 in (("UpLeg", "Leg"), ("Leg", "Foot")):
                        N = [M[P + l + o1][t] for t in ((q - 1) % (T - 1), (q - 1) % (T - 1) + 1)]
                        p1, p2 = ([m_[:3, :3] @ self.ms[0].cab[P + l + o] + m_[:3, 3] for m_ in N] for o in (o1, o2))
                        pern.append((p1[0] * (1 - f) + p1[1] * f, p2[0] * (1 - f) + p2[1] * f))
                w = float(mole[t1 - 1] * (1 - f) + mole[t1] * f)
                if depois is not None:
                    w2 = float(depois[0][t1 - 1] * (1 - f) + depois[0][t1] * f)
                    K = dict(K0, **{c: tuple(np.array(K0[c]) * (1 - w2) + np.array(v) * w2) if c == "lim_e" else K0[c] * (1 - w2) + v * w2 for c, v in depois[1].items()})
                    lim = limites(K)
                kk = dict(K, **{"in": .5 / h ** 2, "amassa": K["amassa"] * (1 - w) + K["murcho"] * w, "atrito": K["atrito"] * (1 - .7 * w), "escala": np.exp(np.log(K["escala_armado"]) * (1 - w) + np.log(K["escala"]) * w)})
                Vant = V
                Sant = Vant[self.C].mean(1)
                R0 = expm(x[:, :3]) @ R0
                x = x.copy()
                x[:, :3] = 0
                kv = 0 if veste is None else float(veste[t1 - 1] * (1 - f) + veste[t1] * f)
                est = dict(veste=(a[3] * (1 - f) + b[3] * f, 60 * kv) if kv > 0 else None, k=kk, R0=R0, Mh=Mh, fixo=fx, pred=V + ar * vel * h, Sant=Sant, atrito=np.nonzero(Sant[:, 2] < .015)[0])
                for volta in range(2):
                    _, _, V1 = pontos(x, R0, (fx, None, Mh))
                    est["cont"] = self.contatos(V1[self.C].mean(1), Vc, pern, Mh[:3, :3], lado is None or t1 < lado)
                    if bastao is not None:
                        Mb = [M[bastao[0]][t] for t in ((q - 1) % (T - 1), (q - 1) % (T - 1) + 1)]
                        pa, pb = (sum(g * (m_[:3, :3] @ np.asarray(x_, float) + m_[:3, 3]) for g, m_ in zip((1 - f, f), Mb)) for x_ in bastao[1:3])
                        pes = (pern[1][1] + pern[3][1]) / 2
                        ext = self.no_bastao(V1[self.C].mean(1), pa, pb, bastao[3], (pes, Mh[:3, :3] @ self.ms[0].cab[P + "Hips"] + Mh[:3, 3]))
                        est["cont"] = tuple(np.concatenate([x_, y_]) if len(x_) else y_ for x_, y_ in zip(est["cont"], ext))
                    r = minimize(self.energia, x.ravel(), (est,), jac=True, method="L-BFGS-B", bounds=lim, options=dict(maxiter=40 if volta else 25, maxcor=20))
                    x = r.x.reshape(J, 9)
                A, o, V = pontos(x, R0, (fx, None, Mh))
                vel = (V - Vant) / h
            guarda(t1, A, o)
        return fora
