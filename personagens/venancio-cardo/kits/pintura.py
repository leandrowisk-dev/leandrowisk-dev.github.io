"""Pintores dos kits (ouro, prata, osso tingido, luz, cristal, linho) e réguas de desenho no pano.
Todos seguem o contrato do estudio/texturas.pintar_pecas: recebem os campos por texel e devolvem cor LINEAR final."""
from __future__ import annotations

import numpy as np

import materiais as MAT
import texturas as T

L, sd, _mix = T.lin_hex, T.suave_degrau, MAT._mix


def metal(claro, fundo, sujo="#2A1C10", escuro=0.42, polido=1.0, rug=0.30, risco=0.25):
    """Metal nobre (ouro velho, prata): corpo cheio e com brilho, sulco escuro atrás da beirada, quina polida.
    `claro` = teto (pal do material), `fundo` = cor da pátina nos vales."""
    def f_(c):
        f, d, s, gasto, cav, ao = MAT._campos_placa(c, (0.35, 1.0))
        pos = c["pos"]
        m1, m2 = T.ruido3(pos, 0.030, 201, 4), T.ruido3(pos, 0.005, 202, 3)
        ris = 1 - sd(0.0, 0.07, np.abs(T.ruido3(pos @ MAT._giro(35) * np.array([1, 1, 0.08], np.float32), 0.0022, 203, 1) - 0.5))
        sulco = np.exp(-((d - 0.0062) / 0.0014) ** 2) * (d < 0.045)
        g = np.clip(gasto * (0.65 + 0.7 * m1), 0, 1)
        vale = np.clip(1.1 * cav + 0.75 * sulco + 0.9 * (1 - ao) ** 1.5, 0, 1) * (1 - g)
        k = (escuro + 0.30 * m1 + 0.10 * m2) * (1 + risco * 0.4 * ris)
        k = k * (1 - g) + polido * g
        cor = _mix(L(claro)[None, :] * k[:, None], L(fundo)[None, :] * (0.7 + 0.6 * m2)[:, None], 0.85 * vale)
        cor = _mix(cor, L(sujo)[None, :] * np.ones((len(k), 1), np.float32), 0.6 * sd(0.72, 1.0, vale))
        cor = cor * (0.30 + 0.70 * ao)[:, None]
        r = rug + 0.12 * (m1 - 0.5) + 0.22 * vale - 0.10 * g
        return dict(cor=cor, rug=np.clip(r, 0.16, 0.8), met=1 - 0.55 * sd(0.6, 1.0, vale),
                    h=0.35 * np.exp(-(d / 0.004) ** 2) - 0.35 * sulco - 0.04 * ris)
    return f_


def tingido(pintor, tom, quina=None, k_quina=0.8):
    """Reaproveita um pintor (osso, placa, madeira...) e troca a matiz: guarda a luz e a sombra dele.
    `tom` = cor no ponto médio do desenho; `quina` = cor da beirada gasta (leitura do osso negro)."""
    def f_(c):
        r = pintor(c)
        lum = r["cor"] @ np.array([0.2126, 0.7152, 0.0722], np.float32)
        lum = lum / max(float(np.percentile(lum, 60)), 1e-4)
        cor = L(tom)[None, :] * np.clip(lum, 0, 2.2)[:, None]
        if quina:
            _, d, _, gasto, cav, ao = MAT._campos_placa(c, (0.35, 1.0))
            g = np.clip(np.maximum(gasto, MAT._quina(c, c["mat"], 0.004)) * k_quina, 0, 1) * (1 - cav) * (0.3 + 0.7 * ao)
            cor = _mix(cor, L(quina)[None, :] * np.ones((len(lum), 1), np.float32), g)
        return {**r, "cor": cor}
    return f_


def linho(cor_hex, gasto_hex=None):
    """Faixas e panos de trama aberta (cinza_mortalha do nível 3, aqui pintado)."""
    def f_(c):
        f = MAT._campos_pano(c)
        cor, k, h = MAT._pano(c, f, L(cor_hex), "tafeta", 0.0022, 0.34, prega=0.0, ao_min=0.18)
        m = T.ruido3(c["pos"], 0.035, 211, 3)
        cor = cor * (0.72 + 0.50 * m)[:, None]
        if gasto_hex:
            cor = _mix(cor, L(gasto_hex)[None, :] * k[:, None], np.clip(1.6 * np.clip(f["fino"] - 0.05, 0, 0.4), 0, 1))
        return dict(cor=cor, rug=0.96, h=h)
    return f_


def luz(cor_hex, nucleo_hex, borda=0.004):
    """Superfície que é só luz: núcleo claro no meio e a cor cheia na beirada. Usar com emissao=1,5 a 3."""
    def f_(c):
        d, _ = T.beirada(c, c["mat"])
        k = sd(0.0, borda, d)
        e = _mix(np.broadcast_to(L(cor_hex), (len(d), 3)), L(nucleo_hex)[None, :], 0.75 * k)
        return dict(cor=e * 0.25, rug=0.6, emi=e)
    return f_


def cristal(cor_hex="#DCE7E1", fundo="#6E7F80"):
    """Cristal de rocha lapidado: claro, liso, com facetas e véus dentro."""
    def f_(c):
        pos, n = c["pos"], c["nrm"]
        veu = T.ruido3(pos, 0.012, 221, 4)
        fac = 0.5 + 0.5 * np.abs(n @ np.array([0.5, -0.6, 0.62], np.float32))
        cor = _mix(np.broadcast_to(L(fundo), pos.shape), L(cor_hex)[None, :], np.clip(0.75 * fac + 0.5 * (veu - 0.4), 0, 1))
        return dict(cor=cor * (0.4 + 0.6 * c["ao"])[:, None], rug=np.full(len(pos), 0.08, np.float32), h=None)
    return f_


# ==========================================================================
# Réguas do desenho no pano
# ==========================================================================
def linha(dist, meia, macio=0.0008):
    """1 no traço de meia largura `meia` (m) em volta de dist = 0."""
    return 1 - sd(meia - macio, meia + macio, np.abs(dist))


def painel(c, f, s):
    """Régua do escapulário para os texels `s`: x (m, 0 = eixo), y (m desde a barra), d (m até a beirada), W (largura)."""
    st, z, d = f["st"][s], c["pos"][s][:, 2], f["borda"][s]
    i_b = np.argsort(z)[: max(20, len(z) // 200)]
    y = MAT._barra_pano(f, s, bool(np.median(st[i_b, 1]) > np.median(st[:, 1])), False)
    perto = (y > 0.03) & (y < 0.09) & (f["folha"][s] == MAT.FORA)
    n = 48
    col = np.clip((st[:, 0] * n).astype(int), 0, n - 1)
    tem = [k for k in range(n) if (perto & (col == k)).sum() > 5]
    meio = np.array([c["pos"][s][perto & (col == k)].mean(0) for k in tem])
    arco = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(meio, axis=0), axis=1))])
    sc = (np.array(tem) + 0.5) / n
    arco = arco / (sc[-1] - sc[0])
    W = float(arco[-1])
    x = np.interp(st[:, 0], sc, arco) + (st[:, 0] - np.clip(st[:, 0], sc[0], sc[-1])) * W
    return x - np.interp(0.5, sc, arco), y, d, W


def barra(c, f, peca="habito_saia"):
    """Régua da barra da saia ou da manga: (máscara, d até a barra, u ao longo da barra em m, t 0 a 1 em volta)."""
    s = (f["peca"] == peca) & (f["folha"] != MAT.AVESSO)
    if not s.any():
        return s, None, None, None
    return s, MAT._barra_pano(f, s), MAT._ao_longo(f, s), f["st"][s, 0]


def curva(x, y, pts, fechada=False):
    """Distância (m) de cada texel a uma linha quebrada (use muitos pontos para a curva sair lisa)."""
    p = np.asarray(pts, np.float32)
    if fechada:
        p = np.vstack([p, p[:1]])
    d = np.full(len(x), 9.0, np.float32)
    for a, b in zip(p[:-1], p[1:]):
        v = b - a
        t = np.clip(((x - a[0]) * v[0] + (y - a[1]) * v[1]) / max(float(v @ v), 1e-12), 0, 1)
        d = np.minimum(d, np.hypot(x - a[0] - t * v[0], y - a[1] - t * v[1]))
    return d


def bordar(cor, k, m, tom, torcido=None):
    """Põe o desenho `m` (0 a 1) na cor `tom`, com fio torcido e a sombra do pano por baixo."""
    t = 1.0 if torcido is None else 0.84 + 0.16 * np.sin(torcido * 2 * np.pi / 0.0032)
    return _mix(cor, L(tom)[None, :] * ((0.55 + 0.45 * k) * t)[:, None], m)
