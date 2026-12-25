"""Quem não segura cabo nenhum: a mão vai a um ponto do mundo com a orientação pedida e o cotovelo aponta para onde a chave manda.

Substitui, em `animacao.Cena`, o otimizador dos braços (feito para mãos presas a um cabo) por conta direta: a mesma entrada dá sempre a mesma
pose, e uma chave mudada não troca o jeito do braço noutro quadro. Uso: a ficha declara `cena=MinhaCena`, filha de `Cena`, e `resumo`.

Canais dos braços, por lado (L, R): `mao` = palma no mundo (m); `maoq` = quaternion da mão (coluna X = para onde vão os dedos, Y = polegar);
`cot` = para onde aponta o cotovelo; `ded` = 15 graus dos dedos; `abre` = leque dos dedos (graus); `seg` = 0 mundo, 1 vai com o peito;
`prona` = parte da torção que o antebraço leva; `ombro` = parte dela que passa ao braço."""
import numpy as np

from . import animacao as A, bracos as BR
from .animacao import LADOS, P, afim, apl, deg, em_volta, eixo_ang, nrm, ponto, tr, vez

DEDOS = ("Index", "Middle", "Ring", "Pinky")


def dedos(d, polegar=(0, 0)):
    """{dedo: três dobras} e polegar (x, z) -> os 15 graus do canal `ded`."""
    return [x for n in DEDOS for x in d[n]] + [polegar[0], polegar[1], 0.]


def quadro(ded, pol):
    return A.quat(A.base(np.asarray(ded, float)[None], np.asarray(pol, float)[None]))[0]


class Cena(A.Cena):
    def __init__(self, ficha, trab):
        import pathlib
        self.f, self.trab = ficha, pathlib.Path(trab)
        self.leve, self.m = A.Modelo(trab, "leve"), A.Modelo(trab, "cheia")
        z = np.load(self.trab / "base.npz", allow_pickle=True)
        self.base = {k: z[k] for k in z.files}
        self.K = A.Corpo(self.m, {l: z["palma_" + l] for l in LADOS}, lambda s: np.zeros((len(np.atleast_1d(s)), 3)))
        self.parada = {k[2:]: z[k][None] for k in z.files if k.startswith("M_")}
        d = {k: v for k, v in A.zero().items() if k[:-1] not in ("mao_peso", "mao_de", "solta", "polegar", "livre", "vira", "mao", "ded", "pal", "pega") and k not in ("segue", "arma_p", "arma_q")}
        for k in "LR":
            d |= {"mao" + k: (0, 0, 0), "maoq" + k: (1, 0, 0, 0), "cot" + k: (1, .5, -.5), "ded" + k: [0] * 15, "abre" + k: 0, "seg" + k: 0, "prona" + k: .55, "ombro" + k: 0}
        falta = set(ficha.parado) - set(d) - set(getattr(ficha, "canais", ()))
        assert not falta, f"canais desconhecidos: {falta}"
        ficha.parado = d | ficha.parado
        self.C = {}
        self.K.peito0 = self.K.tronco(A.Canais(1, ficha.parado))[P + "Spine2"][0]

    # ---- braços ------------------------------------------------------------------------
    def alvo(self, M, C, l):
        """Palma (T, 3), mão (T, 3, 3) e cotovelo (T, 3) no mundo."""
        k = l[0]
        w = C["seg" + k]
        D = M[P + "Spine2"] @ np.linalg.inv(self.K.peito0)
        R = A.slerp(np.broadcast_to(np.eye(3), D[:, :3, :3].shape), D[:, :3, :3], w[:, 0]) if w.any() else np.broadcast_to(np.eye(3), D[:, :3, :3].shape)
        p = C["mao" + k]
        p = p * (1 - w) + (vez(D[:, :3, :3], p) + D[:, :3, 3]) * w
        return p, R @ A.de_quat(C["maoq" + k]), nrm(vez(R, C["cot" + k]))

    def braco(self, M, C, l, rel):
        s, k, c = LADOS[l], l[0], self.m.cab
        x0, y0 = np.array([s, 0, 0.]), np.array([0, -1., 0])
        R0 = tr(A.base(x0[None], y0[None]))[0]
        a, f, h = (P + l + n for n in ("Arm", "ForeArm", "Hand"))
        p, Q, e = self.alvo(M, C, l)
        Dh = Q @ R0
        W = p - vez(Dh, self.K.palma[l] - c[h])
        S = apl(M[P + l + "Shoulder"], c[a])[:, 0]
        L1, L2 = np.linalg.norm(c[f] - c[a]), np.linalg.norm(c[h] - c[f])
        d = W - S
        L = np.linalg.norm(d, axis=1)
        falta = np.maximum(L - (L1 + L2) * .9975, 0)
        L = L - falta
        u = nrm(d)
        q = (L1 ** 2 - L2 ** 2 + L ** 2) / (2 * L)
        g = np.sqrt(np.maximum(L1 ** 2 - q ** 2, 0))
        e = nrm(e - u * ponto(e, u))
        E = S + u * q[:, None] + e * g[:, None]
        U, G = (E - S) / L1, (S + u * L[:, None] - E) / L2
        fl = nrm(-e + 0 * u)                                                    # para onde o cotovelo dobra, sempre no plano do braço
        f0 = nrm(fl - U * ponto(fl, U))
        an = np.arccos(np.clip(ponto(U, G)[:, 0], -1, 1))
        Da = A.base(U, f0) @ R0
        Df = A.base(G, f0 * np.cos(an)[:, None] - U * np.sin(an)[:, None]) @ R0

        def torce(D):
            q_ = tr(D) @ Dh
            f_, p_ = vez(q_, x0), vez(q_, y0)
            v, co = np.cross(f_, np.broadcast_to(x0, f_.shape)), f_[:, :1] * s
            t = p_ * co + np.cross(v, p_) + v * ponto(v, p_) / np.maximum(1 + co, 1e-3)
            return deg(np.arctan2(-t[:, 2], -t[:, 1])) * s
        T0 = deg(np.unwrap(A.rad(torce(Df))))
        sinal = 1 if abs(torce(eixo_ang(G, .2 * T0) @ Df)).sum() < abs(torce(eixo_ang(G, -.2 * T0) @ Df)).sum() else -1
        gs = sinal * T0
        if C["ombro" + k].any():
            Da = eixo_ang(U, gs * C["ombro" + k][:, 0]) @ Da
        Df = eixo_ang(G, gs * C["prona" + k][:, 0]) @ Df
        M[a] = afim(Da, S - vez(Da, c[a]))
        M[f] = afim(Df, E - vez(Df, c[f]))
        w = S + u * L[:, None]
        M[h] = afim(Dh, w - vez(Dh, c[h]))
        self.K.dedos(l, M, C["ded" + k] * ([1] * 13 + [s, 1]))
        if C["abre" + k].any():
            for n, z in (("Index", 1), ("Middle", .3), ("Ring", -.4), ("Pinky", -1.)):
                Z = M[h] @ em_volta(eixo_ang((0, 0, 1), -s * z * C["abre" + k][:, 0]), c[f"{h}{n}1"]) @ np.linalg.inv(M[h])
                for j in "123":
                    M[f"{h}{n}{j}"] = Z @ M[f"{h}{n}{j}"]
        rel[l] |= dict(falta=falta * 1000, sobra=(L1 + L2 - L) * 1000, cotovelo=deg(an), torce=torce(Df), E=E)

    def corpo(self, C):
        rel = {l: {} for l in LADOS}
        M = self.K.tronco(C)
        for l in LADOS:
            self.K.perna(l, M, C, rel)
            self.braco(M, C, l, rel)
        return M, rel

    def ombro_atras(self, C, minimo=9., teto=16., voltas=3, w=1.):
        """Onde o braço chega ao limite, o ombro vai atrás da mão, até `teto` graus."""
        c = self.m.cab
        for volta in range(voltas):
            M, rel = self.corpo(C)
            mexeu = 0
            for l in LADOS:
                falta = A.envelope(np.maximum(minimo - rel[l]["sobra"] + rel[l]["falta"], 0), 2, 1.4, C.T in getattr(C, "volta", ())) * w * 1.1
                if falta.max() < .8:
                    continue
                mexeu = 1
                R2 = M[P + "Spine2"][:, :3, :3]
                o, S = (apl(M[P + l + "Shoulder"], c[P + l + n])[:, 0] for n in ("Shoulder", "Arm"))
                W = apl(M[P + l + "Hand"], c[P + l + "Hand"])[:, 0]
                eixo = np.cross(vez(tr(R2), S - o), vez(tr(R2), nrm(W - S)))
                v = C["est" + l[0]] + nrm(eixo) * deg(falta / 1000 / np.maximum(np.linalg.norm(eixo, axis=1), .05))[:, None]
                n = np.linalg.norm(v, axis=1, keepdims=True)
                C["est" + l[0]] = v * np.minimum(1, teto / np.maximum(n, 1e-6))
            if not mexeu:
                break
        return C


def resumo(nome, cena, M, rel):
    """Braço no limite, braço e punho fora do alcance humano, joelho e pé que não chega."""
    r = cena.m
    print(f"[{nome}] {len(M[P + 'Hips'])} quadros", getattr(cena, "rel_panos", ""))
    for l in LADOS:
        x = rel[l]
        f = lambda k: f"{x[k].min():.0f}@{int(x[k].argmin()) + 1}..{x[k].max():.0f}@{int(x[k].argmax()) + 1}"  # noqa: E731,B023
        print(f"   {l:5s} mão falha {x['falta'].max():.1f} mm@{int(x['falta'].argmax()) + 1}  sobra {f('sobra')}  cotovelo {f('cotovelo')}  joelho {f('joelho')}  perna {x['perna'].max():.3f}@{int(x['perna'].argmax()) + 1}  falta pé {x['falta_pe'].max():.1f}@{int(x['falta_pe'].argmax()) + 1}")
    BR.imprimir(r, M, nome)
