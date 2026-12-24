"""O que pende por um fio ou por um elo (setor Animador): pontas de fita, pau de mangual. Pêndulo no espaço, com peso, atraso, chão e corpo.

    d = pendular(piv, L, ciclo=True, ...)        # (T, 3): para onde o pendurado aponta, no mundo
    M = apontar(Mpai, cabeca, eixo, d)           # (T, 4, 4) descanso -> pose do osso, com o giro mínimo a partir do osso-pai
"""
import numpy as np
from scipy.interpolate import CubicSpline

FPS, G = 30.0, 9.8


def _n(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def _perto(a, b, p, q):
    """Pontos mais próximos de dois segmentos: (parte em a-b, ponto em a-b, ponto em p-q)."""
    u, v, w = b - a, q - p, a - p
    A, B, C, D, E = u @ u, u @ v, v @ v, u @ w, v @ w
    k = A * C - B * B
    s = np.clip((B * E - C * D) / k, 0, 1) if k > 1e-12 else 0.0
    t = np.clip((B * s + E) / max(C, 1e-12), 0, 1)
    s = np.clip((B * t - D) / max(A, 1e-12), 0, 1)
    return s, a + u * s, p + v * t


def pendular(piv, L, ciclo=False, amort=1.2, passos=24, voltas=5, corpo=(), raio=0.0, chao=None, raio_chao=None, salto=.25, atrito=.6, ini=None, vento=None, puxa=None, comp=None, lim=None, elo=0.0):
    """piv (T, 3): por onde passa o pino. L: comprimento do pêndulo simples equivalente (m). `comp`: comprimento do objeto, para os contatos
    (padrão L). `amort` (1/s). `corpo`: [(A (T, 3), B (T, 3), raio)], cápsulas que ele não atravessa. `chao`: altura do piso. `ini` = (direção, velocidade da
    direção por segundo) no quadro 1. `puxa` = (peso (T,), direção (T, 3)): conduz o pêndulo por poses-chave onde o peso é maior que 0; 1 = só as chaves.
    `lim` = (eixo (T, 3), graus): o maior ângulo com a haste de onde pende. `elo`: a parte do `comp`
    (m) que é elo e só dobra metade do ângulo; conta na altura da ponta sobre o chão."""
    T, comp = len(piv), comp or L
    raio_chao = raio if raio_chao is None else raio_chao
    x = np.arange(T)
    if ciclo:
        piv = np.concatenate([piv[:-1], piv[:1]])
    sp = CubicSpline(x, piv, bc_type="periodic" if ciclo else "natural")
    co = [(np.asarray(a, float), np.asarray(b, float), r) for a, b, r in corpo]
    d = np.array([0, 0, -1.]) if ini is None else np.asarray(ini[0], float)
    v = np.zeros(3) if ini is None else np.asarray(ini[1], float)
    h = 1 / FPS / passos
    out, vel = np.zeros((T, 3)), np.zeros((T, 3))
    seq = [(q, q + 1) for _ in range(voltas) for q in range(T - 1)] if ciclo else [(q, q + 1) for q in range(T - 1)]
    out[0], vel[0] = d, v
    for t0, t1 in seq:
        for s in range(1, passos + 1):
            f = s / passos
            tq = t0 + f
            ac = sp(tq, 2) * FPS ** 2
            g = np.array([0, 0, -G]) - ac
            if vento is not None:
                g = g + vento[t0] * (1 - f) + vento[t1] * f
            g = g / L
            v = v + (g - d * (g @ d) - amort * v) * h
            d2 = _n(d + v * h)
            w = 0.0
            if puxa is not None:
                w = puxa[0][t0] * (1 - f) + puxa[0][t1] * f
                if w > 0:
                    alvo = _n(puxa[1][t0] * (1 - f) + puxa[1][t1] * f)
                    k = 1 - (1 - min(w, .999)) ** (12.0 / passos) if w < .999 else 1.0
                    d2 = _n(d2 * (1 - k) + alvo * k)
            P0 = sp(tq)
            if w < .999:
                for a, b, r in co:
                    A, B = a[t0] * (1 - f) + a[t1] * f, b[t0] * (1 - f) + b[t1] * f
                    for _ in range(2):
                        fr, X, Y = _perto(P0, P0 + d2 * comp, A, B)
                        e = X - Y
                        n = np.linalg.norm(e)
                        if n < r + raio and fr > .04:
                            d2 = _n(d2 + e / max(n, 1e-6) * (r + raio - n) / (fr * comp))
            if lim is not None:
                e = _n(lim[0][t0] * (1 - f) + lim[0][t1] * f)
                c, m = d2 @ e, np.cos(np.radians(lim[1]))
                if c < m:
                    d2 = e * m + _n(d2 - e * c) * np.sqrt(1 - m * m)
            if chao is not None:
                ze = P0[2] + (elo * _n(d2 + e)[2] if elo else 0.0)                # altura de onde sai a madeira
                rc = raio_chao * np.sqrt(max(1 - d2[2] ** 2, .02))                  # de pé, quem toca é a ponta; deitado, o lado
                z = ze + d2[2] * (comp - elo) - rc - chao
                if z < 0:
                    dz = np.clip((chao + rc - ze) / (comp - elo), -1, 1)
                    hz = d2[:2] / max(np.linalg.norm(d2[:2]), 1e-6) * np.sqrt(1 - dz ** 2)
                    d2 = np.array([*hz, dz])
                    vn = (d2 - d) / h
                    if v[2] < -.3:                                              # bate e salta
                        vn[2] = -v[2] * salto
                    vn[:2] *= 1 - atrito * h * 8
                    d, v = d2, vn - d2 * (vn @ d2)
                    continue
            v = (d2 - d) / h
            v = v - d2 * (v @ d2)
            d = d2
        out[t1], vel[t1] = d, v
    if ciclo:
        out[0], vel[0] = out[-1], vel[-1]
    pendular.vel = vel
    return out


def giro_minimo(a, b):
    """(..., 3, 3) que leva a direção a na b sem torcer."""
    a, b = np.broadcast_arrays(_n(np.asarray(a, float)), _n(np.asarray(b, float)))
    v, c = np.cross(a, b), (a * b).sum(-1)[..., None, None]
    K = np.zeros(v.shape[:-1] + (3, 3))
    K[..., 0, 1], K[..., 0, 2], K[..., 1, 2] = -v[..., 2], v[..., 1], -v[..., 0]
    K[..., 1, 0], K[..., 2, 0], K[..., 2, 1] = v[..., 2], -v[..., 1], v[..., 0]
    return np.eye(3) + K + K @ K / np.maximum(1 + c, 1e-4)


def apontar(Mpai, cabeca, eixo, d):
    """Osso filho de `Mpai` (T, 4, 4), com pivô `cabeca` e direção `eixo` no descanso, apontado para d (T, 3) no mundo."""
    R0 = Mpai[:, :3, :3]
    p = np.einsum("tij,j->ti", R0, cabeca) + Mpai[:, :3, 3]
    R = giro_minimo(np.einsum("tij,j->ti", R0, _n(np.asarray(eixo, float))), d) @ R0
    M = np.tile(np.eye(4), (len(d), 1, 1))
    M[:, :3, :3], M[:, :3, 3] = R, p - np.einsum("tij,j->ti", R, cabeca)
    return M


def com_a_perna(M, rest, cab, par, w):
    """Aba curta que se deita na coxa quando o corpo dobra: leva cada osso de pano, com peso `w` (T,), até o movimento da perna dele (`par` =
    {osso da aba: osso da coxa}), giro, posição da costura e escala. A ponta não sobra em pé nem entra no tronco dobrado."""
    from .animacao import afim, apl, slerp, vez
    w = np.asarray(w, float)
    for o, p in par.items():
        Q = rest[o][:3, :3]
        B = M[o][:, :3, :3] @ Q
        S = np.linalg.norm(B, axis=1)
        U = np.linalg.svd(B / S[:, None])
        R = slerp(U[0] @ U[2], M[p][:, :3, :3] @ Q, w[:, None])
        A = (R * np.exp(np.log(S) * (1 - w[:, None]))[:, None]) @ Q.T
        t = apl(M[o], cab[o])[:, 0] * (1 - w[:, None]) + apl(M[p], cab[o])[:, 0] * w[:, None]
        M[o] = afim(A, t - vez(A, cab[o]))
    return M
