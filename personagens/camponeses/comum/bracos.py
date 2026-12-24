"""Ombro, cotovelo e punho dentro do alcance humano, quadro a quadro. Mão presa ao cabo e nada atravessado não
provam que a pose é possível: isto mede a articulação.

Tudo no referencial do peito (`Spine2`), em graus:
- `aducao`  quanto o braço passa da frente para o lado de lá do corpo (0 = reto à frente; negativo = para fora);
- `alto`    quanto o cotovelo está acima da linha do ombro (negativo = abaixo);
- `roda`    rotação do úmero no próprio eixo: + = interna (antebraço para o umbigo, depois para baixo), - = externa;
- `prona`   torção do antebraço: 0 = polegar para cima com o cotovelo dobrado;
- `flete`   punho para a palma (+) ou para o dorso (-); `desvia` para o polegar (+) ou para o mínimo (-);
- `dobra`   cotovelo: 0 = esticado.
- `torce`   torção entre o osso do antebraço e o da mão (0 = T-pose). É o que estraga a malha do punho: o antebraço tem de levar a outra metade.
E no tempo: `estalo`, quanto o giro de uma junta muda de um quadro para o outro (graus por quadro, por quadro); um golpe chega a 25. `salto`,
quanto a mão gira sobre o antebraço de um quadro para o outro.

Como usar, com as poses já resolvidas (vale para qualquer ficha de `comum/animacao.py`):
    python3 personagens/<slug>/animacao.py bracos $TRAB [ações]        # só imprime; o `medir` grava o mesmo em medida_*.json, chave "bracos"
    bracos.conferir(modelo, M)                                          # de dentro do Python: [(lado, medida, quadros, pior, quadro)]
Sai do alcance o que passa do limite em mais de 3 graus. Para o solucionador já fugir disso, ponha `humano=4, liso=12` no `op` da ficha (os dois
braços): sem eles, nada muda. Medida boa não dispensa olhar de perto: mão virada para o lado errado do cabo pode estar dentro dos limites.
"""
import numpy as np

P = "mixamorig:"
LADOS = {"Left": 1, "Right": -1}
# ativo, sem esforço de contorcionista; (mínimo, máximo)
LIMITES = dict(aducao=(-180, 45), alto=(-91, 75), alto_baixa=(-91, -5), roda=(-80, 90), prona=(-85, 85), flete=(-75, 80), desvia=(-45, 32), dobra=(-1, 145), torce=(-60, 60))
BAIXA = .12                                                                      # pegada baixa: mão a mais de 12 cm abaixo do ombro, no referencial do peito
NOMES = dict(aducao="braço cruza demais o peito", alto="cotovelo alto demais", alto_baixa="cotovelo na altura do ombro com a mão baixa", roda="ombro torcido", prona="antebraço torcido", flete="punho dobrado", desvia="punho de lado", dobra="cotovelo fechado demais", torce="mão torcida sobre o antebraço", salto="mão gira de um quadro para o outro", estalo="junta estala")


def _n(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def _p(a, b):
    return (a * b).sum(-1, keepdims=True)


def _vez(R, v):
    return np.einsum("...ij,...j->...i", R, v)


def _g(x):
    return np.degrees(x)


def ombro(U, Ga, s):
    """(aducao, alto, roda, dobra) do braço de direção U e antebraço Ga, já no referencial do peito; s = +1 esquerda, -1 direita."""
    adu, alto = _g(np.arcsin(np.clip(-s * U[..., 0], -1, 1))), _g(np.arcsin(np.clip(U[..., 2], -1, 1)))
    dob = _g(np.arccos(np.clip((U * Ga).sum(-1), -1, 1)))
    # neutro: o antebraço que, com o braço pendurado, apontaria para a frente, levado pelo giro mais curto até U
    d, f = np.array([0, 0, -1.]), np.array([0, -1., 0])
    v, c = np.cross(np.broadcast_to(d, U.shape), U), -U[..., 2:3]
    n = f * c + np.cross(v, np.broadcast_to(f, U.shape)) + v * _p(v, f) / np.maximum(1 + c, 1e-3)
    a = Ga - U * _p(Ga, U)
    m = np.cross(U, n) * s                                                        # interna = para o lado do corpo
    return adu, alto, _g(np.arctan2((a * m).sum(-1), (a * n).sum(-1))), dob


def medir(m, M, l):
    """{medida: (T,)} de um braço; `m` traz `cab` (cabeça dos ossos no descanso), `M` as matrizes de deformação."""
    s, c = LADOS[l], m.cab
    pt = lambda n, o: np.einsum("tij,j->ti", M[P + n][:, :3, :3], c[P + o]) + M[P + n][:, :3, 3]  # noqa: E731
    O, E, W = pt(l + "Shoulder", l + "Arm"), pt(l + "ForeArm", l + "ForeArm"), pt(l + "Hand", l + "Hand")
    tr = np.swapaxes(M[P + "Spine2"][:, :3, :3], 1, 2)
    U, Ga = _vez(tr, _n(E - O)), _vez(tr, _n(W - E))
    adu, alto, roda, dob = ombro(U, Ga, s)
    # antebraço sem torção: dobradiça do cotovelo, com a dobra para a frente em T-pose
    a = _n(Ga - U * _p(Ga, U))
    x = Ga * s
    y = -_n(a * (Ga * U).sum(-1, keepdims=True) - U * (Ga * a).sum(-1, keepdims=True))
    F = np.stack([x, y, np.cross(x, y)], -1)
    Q = np.swapaxes(F, 1, 2) @ tr @ M[P + l + "Hand"][:, :3, :3]
    e, pol = Q[..., 0] * s, -Q[..., 1]                                             # para onde vão os dedos e o polegar
    x0 = np.array([s, 0, 0.])
    v, co = np.cross(e, np.broadcast_to(x0, e.shape)), e[..., :1] * s
    t = pol * co + np.cross(v, pol) + v * _p(v, pol) / np.maximum(1 + co, 1e-3)
    prona = _g(np.arctan2(-t[..., 2], -t[..., 1]))
    L = np.einsum("tji,tj->ti", Q, np.broadcast_to(x0, e.shape))                  # o antebraço visto da mão
    flete, desvia = _g(np.arctan2(L[..., 2], L[..., 0] * s)), _g(np.arcsin(np.clip(L[..., 1], -1, 1)))
    return dict(aducao=adu, alto=alto, roda=np.where((dob < 14) | (alto > 60), 0, roda), prona=prona, flete=flete, desvia=desvia, dobra=dob, torce=punho(M, l)[0], baixa=_vez(tr, O - W)[:, 2] > BAIXA)


def excesso(r):
    """{medida: (T,)} graus além do limite."""
    f = {}
    for k, (a, b) in LIMITES.items():
        x = r["alto"] if k == "alto_baixa" else r[k]
        e = np.maximum(a - x, x - b)
        f[k] = np.maximum(np.where(r["baixa"], e, 0) if k == "alto_baixa" else e, 0)
    return f


def punho(M, l):
    """(torção da mão sobre o antebraço, giro dela de um quadro para o outro), (T,) em graus."""
    R = np.swapaxes(M[P + l + "ForeArm"][:, :3, :3], 1, 2) @ M[P + l + "Hand"][:, :3, :3]
    t = _g(2 * np.arctan2(R[:, 2, 1] - R[:, 1, 2], 1 + np.trace(R, axis1=1, axis2=2)))                     # parte do giro em volta do antebraço (X no descanso)
    D = R[1:] @ np.swapaxes(R[:-1], 1, 2)
    return (t + 180) % 360 - 180, np.r_[0, _g(np.arccos(np.clip((np.trace(D, axis1=1, axis2=2) - 1) / 2, -1, 1)))]


ESTALO = SALTO = 30.0


def estalos(M, l):
    """(T,) maior troca de velocidade entre quadros vizinhos em ombro, cotovelo e punho."""
    T, r = len(M[P + l + "Hand"]), np.zeros(len(M[P + l + "Hand"]))
    for n, pai in (("Arm", "Shoulder"), ("ForeArm", "Arm"), ("Hand", "ForeArm")):
        R = np.swapaxes(M[P + l + pai][:, :3, :3], 1, 2) @ M[P + l + n][:, :3, :3]
        D = R[1:] @ np.swapaxes(R[:-1], 1, 2)
        a = np.arccos(np.clip((np.trace(D, axis1=1, axis2=2) - 1) / 2, -1, 1))
        v = np.stack([D[:, 2, 1] - D[:, 1, 2], D[:, 0, 2] - D[:, 2, 0], D[:, 1, 0] - D[:, 0, 1]], 1)
        w = _g(a)[:, None] * _n(v)
        r[1:T - 1] = np.maximum(r[1:T - 1], np.linalg.norm(np.diff(w, axis=0), axis=1))
    return r


def faixas(q):
    q, r = list(q), []
    for x in q:
        if r and x == r[-1][1] + 1:
            r[-1][1] = x
        else:
            r.append([x, x])
    return ", ".join(f"{a}" if a == b else f"{a}-{b}" for a, b in r)


def conferir(m, M, tol=3.0):
    """Lista do que sai do alcance: (lado, medida, quadros, pior valor, quadro do pior)."""
    s = []
    for l in LADOS:
        r = medir(m, M, l)
        for k, e in excesso(r).items():
            q = np.where(e > tol)[0]
            if len(q):
                i = int(e.argmax())
                s.append((l, k, faixas(q + 1), round(float((r["alto"] if k == "alto_baixa" else r[k])[i])), i + 1))
        e = estalos(M, l)
        q = np.where(e > ESTALO)[0]
        if len(q):
            s.append((l, "estalo", faixas(q + 1), round(float(e.max())), int(e.argmax()) + 1))
        e = punho(M, l)[1]
        q = np.where(e > SALTO)[0]
        if len(q):
            s.append((l, "salto", faixas(q + 1), round(float(e.max())), int(e.argmax()) + 1))
    return s


def custo(U, Ga, s, baixa, folga=8.0, esc=6.0):
    """Punição para o solucionador (`op["humano"]`): começa `folga` graus antes do limite."""
    adu, alto, roda, dob = ombro(U, Ga, s)
    w = np.clip((dob - 10) / 15, 0, 1) * np.clip((70 - alto) / 15, 0, 1)
    x = lambda v, k: np.maximum(np.maximum(LIMITES[k][0] + folga - v, v - LIMITES[k][1] + folga), 0) / esc  # noqa: E731
    return x(adu, "aducao") ** 2 + (np.maximum(alto - LIMITES["alto"][1] + folga, 0) / esc) ** 2 + (np.maximum(alto - LIMITES["alto_baixa"][1] + 2 * folga, 0) / esc) ** 2 * baixa + w * x(roda, "roda") ** 2


def imprimir(m, M, nome, tol=3.0):
    r = conferir(m, M, tol)
    print(f"[{nome}]", "braços dentro do alcance" if not r else "")
    for l, k, q, v, p in r:
        print(f"   {'esquerdo' if l == 'Left' else 'direito'}: {NOMES[k]} ({k} {v}° no {p}, limite {ESTALO if k in ('estalo', 'salto') else LIMITES[k][1] if v > LIMITES[k][1] else LIMITES[k][0]}): {q}")
    return r
