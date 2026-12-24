"""Animações do Estêvão (setor Animador): oito ações a 30 fps, iguais nas duas versões. Código comum em
../camponeses/comum/animacao.py.

    python3 personagens/estevao-gil/animacao.py base TRAB                      # malha do modelo.py, sem exportar
    ... animacao.py resolver TRAB [ação ...]                                   # calcula as poses (TRAB/<ação>.npz)
    ... animacao.py medir TRAB [ação ...]                                      # régua em todos os quadros, nas duas versões
    ... animacao.py exportar TRAB MAPAS DESTINO                                # .glb e .fbx, cheia e leve, com as ações
    ... animacao.py gifs DESTINO TMP [ação ...]                                # animacoes/*.gif, do .glb final
    ... animacao.py imagens DESTINO TMP                                        # rig_teste.png, do .glb final
    ... animacao.py prova TRAB ação 1,8,18 35/12,90/8 saida.png [versao]       # folha de revisão
"""
import pathlib
import sys

AQUI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI), str(AQUI.parents[1] / "estudio"), str(AQUI.parent / "camponeses")]
import numpy as np  # noqa: E402

import modelo as X  # noqa: E402
import pose as PZ  # noqa: E402
import props as PR  # noqa: E402
from mathutils import Vector  # noqa: E402
from comum import animacao as A  # noqa: E402
from comum import pouso  # noqa: E402
from comum.animacao import Canais, onda, passada, quadro_arma, quat  # noqa: E402


def cabo_na_palma(gerar):
    """Depois da malha pronta, e só para as poses daqui: o cabo mais fundo na palma do que na pose do Modelador (66% do metacarpo em vez de 80%), sem vão entre ele e a mão."""
    def f(*a, **k):
        r = gerar(*a, **k)
        r[0].palma = {l: PZ.PO.palma(r[0], l, PZ.PE.RAIO_CABO, ao_longo=.66) for l in A.LADOS}
        return r
    return f


X.gerar = cabo_na_palma(X.gerar)


def pega(s):
    """Ponto do eixo curvo do cabo a s mm do pé, no referencial do machado (m)."""
    return np.array([PR.ponto(x, PR._flecha(x)) for x in np.atleast_1d(s)]) / 1000


PARADO = dict(quadril=(0, .015, -.020), sp0=(2, 0, 0), sp1=(2, 0, 0), sp2=(2, 0, 0), pesc=(6, 0, 0), cabeca=(-3, 0, 0), ombL=(0, 7, -10), ombR=(0, -7, 0),
              peL=(.262, .015), peR=(-.262, .015), girL=20, girR=20, pegaL=110, pegaR=610)
VEL = {"walk-loop": .92, "run-loop": 2.15}


def machado(C, s0, *ks):
    """Poses-chave do machado: (quadro, onde fica o ponto a s0 mm do pé, direção do cabo, direção do fio). None = parado."""
    pq, pp = C.padrao["arma_q"], C.padrao["arma_p"]
    loc = pega(s0)[0]
    R0 = A.de_quat(pq)
    qs, ps, ant = [], [], pq
    for k in ks:
        R = R0 if k[1] is None else quadro_arma(k[2], k[3])
        q = quat(R[None])[0]
        q = -q if q @ ant < 0 else q
        ant = q
        qs.append((k[0], q))
        ps.append((k[0], R0 @ loc + pp if k[1] is None else np.array(k[1], float)))
    C.chaves("arma_q", *qs)
    C.chaves("arma_p", *ps)
    C["arma_p"] = C["arma_p"] - A.vez(A.de_quat(C["arma_q"]), np.broadcast_to(loc, (C.T, 3)))


# ==========================================================================
# Ações
# ==========================================================================
def idle(c):
    """Respira pela barriga, passa o peso de um pé para o outro e, no meio, reajusta a mão direita no cabo."""
    T = 101
    C = Canais(T, c.f.parado)
    z, ar = np.zeros(T), onda(T, (2, 1, -.22))                                  # duas respirações por volta
    C.soma("quadril", np.c_[onda(T, (1, .016, 0)), onda(T, (1, .004, .25)), -.0035 - .0035 * onda(T, (2, 1, .25)) + .001 * ar])
    C.soma("quadril_r", np.c_[-.3 * ar, onda(T, (1, -1.1, 0)), onda(T, (1, .8, .1))])
    C.soma("sp0", np.c_[-.5 * ar, onda(T, (1, .5, -.03)), onda(T, (1, -.4, .05))])
    C.soma("sp1", np.c_[-.9 * onda(T, (2, 1, -.25)), onda(T, (1, .4, -.06)), z])
    C.soma("sp2", np.c_[-.6 * onda(T, (2, 1, -.28)), onda(T, (1, .3, -.08)), onda(T, (1, -.6, .02))])
    C.soma("ombL", np.c_[z, -.7 * onda(T, (2, 1, -.30)), z])
    C.soma("ombR", np.c_[z, .7 * onda(T, (2, 1, -.30)), z])
    C.soma("pesc", np.c_[.8 * onda(T, (2, 1, -.32)), z, onda(T, (1, 1.2, -.05))])
    olha = C.curva((1, 0), (28, 0), (38, 1), (56, 1), (68, -.45), (84, -.45), (96, 0), (101, 0))
    C.soma("cabeca", np.c_[.6 * onda(T, (2, 1, -.36)), z, 6 * olha])
    r = C.curva((1, 0), (47, 0), (52, 1), (56, 1), (61, 0), (101, 0))            # abre, corre dois dedos no cabo e fecha
    C["soltaR"] = 26 * r[:, None]
    C["pegaR"] = C["pegaR"] - 22 * C.curva((1, 0), (50, 0), (58, 1), (70, 1), (92, 0), (101, 0))[:, None]
    return C


def andar(c):
    """Passo pesado e aberto; o machado vai baixo, atravessado; os ombros giram contra o quadril."""
    T = 35
    C, v = Canais(T, c.f.parado), VEL["walk-loop"]
    passada(C, "R", 0, v, .64, -.035, -.170, .075, 15, -30, -36, fora=12, abre=.018)
    passada(C, "L", .5, v, .64, -.035, .170, .075, 15, -30, -36, fora=12, abre=.018)
    f, z = np.arange(T) / (T - 1), np.zeros(T)
    k = lambda n, p: np.cos(2 * np.pi * (n * f - p))  # noqa: E731               1 = um lado, 2 = cada passo
    C["quadril"] = np.c_[-.030 * k(1, .30), .004 * k(2, .1), -.048 - .017 * k(2, .13)]
    C["quadril_r"] = np.c_[3 + 1.2 * k(2, .16), 3.0 * k(1, .27), 6.5 * k(1, .02)]
    C["sp0"] = np.c_[3.5 + 1.0 * k(2, .20), -1.6 * k(1, .28), -3.5 * k(1, .05)]
    C["sp1"] = np.c_[3 + 1.2 * k(2, .24), -1.4 * k(1, .30), -4.5 * k(1, .08)]
    C["sp2"] = np.c_[3 + 1.0 * k(2, .28), -.8 * k(1, .32), -4.0 * k(1, .11)]
    C["pesc"] = np.c_[4 - 1.2 * k(2, .30), .8 * k(1, .34), 3.0 * k(1, .13)]
    C["cabeca"] = np.c_[-7 - 1.6 * k(2, .36), .9 * k(1, .38), 2.8 * k(1, .16)]
    C["ombL"] = np.c_[z, 4 + 1.4 * k(2, .30), -7 + 2.5 * k(1, .13)]
    C["ombR"] = np.c_[z, -4 - 1.4 * k(2, .30), 5 + 2.5 * k(1, .13)]
    C["pegaL"], C["pegaR"] = np.full((T, 1), 130.0), np.full((T, 1), 620.0)
    q = np.c_[-.93 + 0 * f, -.12 + .05 * k(1, .16), .30 + .035 * k(2, .42) + .03 * k(1, .16)]
    C["arma_q"] = quat(quadro_arma(q, np.c_[z - .1, z - .82, z - .55]))
    p = np.c_[.125 + .008 * k(1, .2), -.410 + .008 * k(2, .4), .875 - .012 * k(2, .24)]
    C["arma_p"] = p - A.vez(A.de_quat(C["arma_q"]), np.broadcast_to(pega(130)[0], (T, 3)))
    return c.ciclo(C, vento=np.tile([0, .9, 0.], (T, 1)))


def correr(c):
    """Não é corredor: tronco à frente, passo curto e batido."""
    T = 23
    C, v = Canais(T, c.f.parado), VEL["run-loop"]
    passada(C, "R", 0, v, .42, -.02, -.155, .13, 9, -32, -56, fora=14, abre=.03)
    passada(C, "L", .5, v, .42, -.02, .155, .13, 9, -32, -56, fora=14, abre=.03)
    f, z = np.arange(T) / (T - 1), np.zeros(T)
    k = lambda n, p: np.cos(2 * np.pi * (n * f - p))  # noqa: E731
    C["quadril"] = np.c_[-.022 * k(1, .20), .010 * k(2, .1), -.070 - .032 * k(2, .16)]
    C["quadril_r"] = np.c_[7 + 2.2 * k(2, .18), 3.0 * k(1, .18), 9 * k(1, .02)]
    C["sp0"] = np.c_[5.5 + 1.8 * k(2, .24), -1.6 * k(1, .20), -5 * k(1, .05)]
    C["sp1"] = np.c_[5 + 2.2 * k(2, .30), -1.4 * k(1, .23), -6 * k(1, .09)]
    C["sp2"] = np.c_[4 + 1.8 * k(2, .36), -.8 * k(1, .26), -5 * k(1, .13)]
    C["pesc"] = np.c_[-4 - 2.0 * k(2, .36), 1.0 * k(1, .3), 4 * k(1, .14)]
    C["cabeca"] = np.c_[-12 - 2.0 * k(2, .42), 1.0 * k(1, .34), 3 * k(1, .18)]
    C["ombL"] = np.c_[z, 3 + 2.4 * k(2, .36), -8 + 3 * k(1, .15)]
    C["ombR"] = np.c_[z, -3 - 2.4 * k(2, .36), 4 + 3 * k(1, .15)]
    C["pegaL"], C["pegaR"] = np.full((T, 1), 130.0), np.full((T, 1), 600.0)
    C["arma_q"] = quat(quadro_arma(np.c_[-.90 + 0 * f, -.12 + .09 * k(1, .18), .42 + .05 * k(2, .46) + .04 * k(1, .18)], np.c_[z - .1, z - .88, z - .42]))
    p = np.c_[.14 + .012 * k(1, .2), -.455 + .012 * k(2, .4), .985 - .022 * k(2, .30)]
    C["arma_p"] = p - A.vez(A.de_quat(C["arma_q"]), np.broadcast_to(pega(130)[0], (T, 3)))
    M, rel = c.ciclo(C, vento=np.tile([0, 5.0, 0.], (T, 1)), r_alto=.060)
    cunha_por_fora(c, M, ciclo=True)
    return M, rel


def cunha_por_fora(c, M, peso=None, ciclo=False, folga=-.003):
    """Último acerto da cunha: gira em volta do cordão o mínimo para a madeira ficar por fora da túnica e da coxa, nas duas versões, sem tranco. `peso` (T,): 0 nos quadros que não mudam."""
    from mathutils.bvhtree import BVHTree
    from scipy.ndimage import gaussian_filter1d, maximum_filter1d
    o, H = "sec_cunha", M["mixamorig:Hips"]
    T, modo = len(H), "wrap" if ciclo else "nearest"
    piv = A.apl(M[o], c.m.cab[o]).reshape(T, 3)
    raio = np.array(c.m.cab[o]) - np.array(c.m.cab["mixamorig:Hips"])
    raio = H[:, :3, :3] @ A.nrm(raio * (1, 1, 0))
    dados = []
    for m in (c.m, c.leve):
        v = m.verts("cunha")
        v = v[(m.W[v, m.ossos.index(o)] > .5) & (np.linalg.norm(m.V[v] - m.cab[o], axis=1) > .07)]                 # só a madeira: o cordão encosta
        fs = [m.tris(p) for p in ("tunica_saia", "calca_D", "calca_E")]
        us = [np.unique(f) for f in fs]
        dados.append((m.pele_lote(M, v), [(np.searchsorted(u, f).tolist(), m.pele_lote(M, u)) for f, u in zip(fs, us)]))
    graus, falta = np.arange(0, 46, 3.), np.zeros(T)
    eixo = np.zeros((T, 3))
    for t in range(T):
        if peso is not None and peso[t] < .01:
            continue
        eixo[t] = A.nrm(np.cross(dados[0][0][t].mean(0) - piv[t], raio[t]))
        arv = [[BVHTree.FromPolygons(X[t].tolist(), f) for f, X in pc] for _, pc in dados]
        def livre(g):
            R = A.eixo_ang(eixo[t][None], np.array([g]))[0]
            for (E, _), bs in zip(dados, arv):
                fora = 0
                for x in (piv[t] + (E[t] - piv[t]) @ R.T).tolist():
                    hs = [b.find_nearest(x, .07) for b in bs]
                    fora += any(h[0] is not None and (np.array(x) - h[0]) @ h[1] < folga for h in hs)
                if fora > .12 * E.shape[1]:
                    return False
            return True
        falta[t] = next((g for g in graus if livre(g)), graus[-1])
    g = gaussian_filter1d(maximum_filter1d(falta, 5, mode=modo), 1.3, mode=modo) * (1 if peso is None else peso)
    k = eixo if ciclo or peso is None else eixo + (np.linalg.norm(eixo, axis=1, keepdims=True) < .5) * [1., 0, 0]
    M[o] = A.em_volta(A.eixo_ang(k, g), piv) @ M[o]
    if ciclo:
        M[o][-1] = H[-1] @ np.linalg.inv(H[0]) @ M[o][0]
    print(f"   cunha por fora da túnica: até {g.max():.0f} graus no {int(g.argmax()) + 1}; pedia {falta.max():.0f}")


def mira(c, C, **lados):
    """{lado: (T, 3)} para `ref`: o giro da mão em volta do cabo que põe os dedos na direção pedida. Chaves (quadro, direção pulso->dedos no mundo | None = a do parado)."""
    M, Ma, _ = c.corpo(C)
    out = {}
    for l, ks in lados.items():
        R, r0 = Ma[:, :3, :3], np.tile(np.asarray(c.ref[l], float), (C.T, 1))
        g = []
        for q, d in ks:
            a = r0[0, 0]
            if d is not None:
                v = R[q - 1].T @ np.array(d, float)
                a = np.degrees(np.arctan2(v[0], -v[1]))
            ant = g[-1][1] if g else a
            g.append((q, a + 360 * round((ant - a) / 360)))
        r0[:, 0] = C.curva(*g)
        out[l] = r0
    return out


def golpear(c):
    """O golpe: machado por cima do ombro direito, investida com o pé esquerdo e machadada de cima para baixo no peito de quem está na frente; o corpo segue o ferro, ele freia na altura da cintura e volta à guarda."""
    T = 42
    C = Canais(T, c.f.parado)
    C.chaves("quadril", (1, None), (4, (-.016, .034, -.040)), (7, (-.040, .056, -.044)), (9, (-.042, .054, -.046)), (11, (-.014, .020, -.058)), (13, (.010, -.025, -.086)), (15.5, (.020, -.050, -.118)), (18.5, (.020, -.048, -.114)), (25, (.012, -.020, -.068)), (32, (.004, .004, -.034)), (38, None), (42, None))
    C.chaves("quadril_r", (1, None), (4, (1, 0, -9)), (7, (-3, 0, -20)), (9, (-3, 0, -21)), (11, (4, 0, -9)), (13, (10, 0, 2)), (15.5, (14, 0, 8)), (18.5, (13, 0, 8)), (26, (5, 0, 4)), (34, (1, 0, 0)), (39, None), (42, None))
    for n, g, w in (("sp0", 1.0, .8), ("sp1", 1.1, 1.0), ("sp2", 1.1, 1.1)):
        C.chaves(n, (1, None), (4, (0, 0, -5 * w)), (7.2, (-5 * g, 0, -10 * w)), (9.2, (-6 * g, 0, -10.5 * w)), (11.2, (0 * g, 0, -5 * w)), (13.2, (5 * g, 0, 1 * w)), (15.8, (9 * g, 0, 4 * w)), (18.8, (8.5 * g, 0, 4 * w)), (26, (5 * g, 0, 1.5 * w)), (34, (2.5 * g, 0, 0)), (39, None), (42, None))
    # os olhos não saem do inimigo: pescoço e cabeça desfazem o giro do corpo
    C.chaves("pesc", (1, None), (4, (6, 0, 10)), (7, (8, 0, 22)), (9, (8, 0, 23)), (11.5, (2, 0, 9)), (13.5, (-6, 0, -3)), (16, (-9, 0, -9)), (19, (-9, 0, -9)), (26, (0, 0, -4)), (36, None), (42, None))
    C.chaves("cabeca", (1, None), (4, (-2, 0, 11)), (7, (4, 0, 25)), (9, (4, 0, 26)), (11.5, (-4, 0, 9)), (13.5, (-19, 0, -3)), (16, (-29, 0, -9)), (19, (-28, 0, -9)), (26, (-9, 0, -4)), (36, None), (42, None))
    C.chaves("ombL", (1, None), (8, (0, -9, -16)), (10.5, (0, -9, -18)), (13, (0, 1, -20)), (16, (0, 4, -14)), (19, (0, 4, -14)), (28, (0, 5, -10)), (38, None), (42, None))
    C.chaves("ombR", (1, None), (7.5, (0, 14, -8)), (9.2, (0, 14, -8)), (11, (0, 10, 8)), (13.5, (0, -3, 18)), (16, (0, -4, 18)), (19, (0, -4, 18)), (28, (0, -6, 10)), (38, None), (42, None))
    # o pé esquerdo entra com o golpe e volta depois dele; o direito gira na ponta e empurra
    x, y = PARADO["peL"]
    C.chaves("peL", (1, None), (8, None), (12.2, (x - .040, y - .220)), (24, (x - .040, y - .220)), (30.5, None), (42, None))
    C.chaves("altL", (1, 0), (8, 0), (10.2, .060), (12.2, 0), (24, 0), (27.2, .042), (30.5, 0), (42, 0))
    C.chaves("incL", (1, 0), (7.6, 0), (9.6, -12), (12, 14), (13.3, 0), (23.5, 0), (26, 10), (29.6, -8), (31.5, 0), (42, 0))
    C.chaves("incR", (1, 0), (8.5, 0), (12.5, -16), (16, -26), (19.5, -24), (27, 0), (42, 0))
    machado(C, 110, (1, None), (3, (.045, -.425, .930), (-.90, -.02, .44), (-.09, -.94, -.3)), (5.4, (.010, -.400, 1.17), (-.76, .34, .55), (-.30, -.86, .30)), (7.8, (-.055, -.320, 1.460), (-.46, .82, .36), (.05, -.30, .95)),
            (9.3, (-.055, -.325, 1.480), (-.45, .85, .30), (.05, -.20, .98)), (10.6, (-.035, -.475, 1.430), (-.38, .20, .90), (.02, -.98, .20)), (12, (.010, -.620, 1.190), (-.20, -.80, .56), (.10, -.56, -.82)),
            (13, (.032, -.660, 1.040), (-.09, -.95, .30), (.10, -.30, -.95)), (14.2, (.055, -.640, .910), (.02, -.998, .06), (.10, .06, -.99)), (15.8, (.070, -.590, .830), (.08, -.99, -.08), (.10, .09, -.99)), (18.8, (.070, -.585, .825), (.08, -.99, -.09), (.10, .10, -.99)),
            (24, (.070, -.520, .875), (-.22, -.97, .04), (.05, -.02, -.99)), (30, (.055, -.440, .925), (-.76, -.56, .33), (-.05, -.70, -.70)), (37, None), (42, None))
    C.chaves("segue", (1, 1), (5, 0), (34, 0), (42, 1))
    C.chaves("pegaR", (1, None), (3, 595), (6, 490), (8, 430), (9.3, 415), (11, 300), (12.4, 232), (19, 230), (31, 600), (38, None), (42, None))
    C["soltaR"] = C.curva((1, 0), (9, 0), (10.6, 6), (12.6, 0), (22, 0), (25, 8), (29, 8), (32, 0), (42, 0))[:, None]
    ref = mira(c, C, Left=GL, Right=GR)
    return c.acao(C, entra=3, sai=5, sai_panos=6, entra_panos=3, r_alto=.064, ref=ref, solto=np.array([8., 7, 60]), dobra=52, humano=4, liso=12)


GL = [(1, None), (8, None), (12, (-.25, 0, -1)), (22, (-.25, 0, -1)), (34, None), (42, None)]
GR = [(1, None), (8, None), (12, (.25, 0, -1)), (22, (.25, 0, -1)), (34, None), (42, None)]


def atacar(c):
    """`work-loop`, o ofício. Sobe por cima do ombro direito e racha reto; a lâmina prende, ele alavanca o cabo e não solta; solta com o pé."""
    T = 50
    C = Canais(T, c.f.parado)
    C.chaves("quadril", (1, None), (4, (0, .018, -.052)), (9, (-.026, .034, -.034)), (13.5, (-.042, .046, -.010)), (15, (-.040, .040, -.008)), (16, (-.024, .004, -.040)), (18, (.004, -.062, -.186)), (20, (.004, -.058, -.198)), (23, (0, -.018, -.146)),
             (25, (0, -.022, -.145)), (27.5, (.02, .000, -.120)), (30, (.085, -.012, -.092)), (33, (.112, -.070, -.076)), (36, (.112, -.100, -.075)), (39, (.080, .000, -.062)), (43, (.020, .032, -.048)), (47, None), (50, None))
    C.chaves("quadril_r", (1, None), (4, (3, 0, -3)), (10, (-2, 0, -13)), (13.5, (-5, 0, -20)), (15, (-5, 0, -20)), (16, (0, 0, -11)), (18, (14, 0, 5)), (20, (15, 0, 5)), (23, (4, 0, 0)), (25, (7, 0, 1)), (27.5, (2, 0, 0)), (33, (-5, -3, 6)), (36, (-9, -3, 9)), (39, (3, 0, 0)), (44, (2, 0, -2)), (48, None), (50, None))
    C.chaves("sp0", (1, None), (4, (5, 0, -2)), (13.5, (-4, 0, -8)), (15, (-5, 0, -8)), (18, (11, 0, 2)), (20, (10, 0, 2)), (23, (7, 0, 2)), (25, (9, 0, 2)), (27.5, (7, 0, 0)), (34, (6, 0, -5)), (36, (6, 0, -5)), (40, (5, 0, 0)), (47, None), (50, None))
    C.chaves("sp1", (1, None), (4, (5, 0, -2)), (13.5, (-6, 0, -10)), (15.2, (-7, 0, -10)), (18, (10.5, 0, 2)), (20, (11, 0, 3)), (23, (8, 0, 4)), (25, (11, 0, 4)), (27.5, (9, 0, 0)), (34, (6, 0, -9)), (36, (6, 0, -9)), (40, (5, 0, 0)), (47, None), (50, None))
    C.chaves("sp2", (1, None), (4, (4, 0, -2)), (13.5, (-7, 0, -11)), (15.4, (-8, 0, -11)), (18, (11, 0, 2)), (20.5, (11, 0, 3)), (23, (9, 0, 6)), (25, (12, 0, 5)), (27.5, (10, 0, 0)), (34, (6, 0, -10)), (36, (6, 0, -10)), (41, (5, 0, 0)), (47, None), (50, None))
    C.chaves("pesc", (1, None), (4, (6, 0, 2)), (13.5, (8, 0, 19)), (16, (4, 0, 14)), (18.5, (-5, 0, -4)), (21, (0, 0, -4)), (24, (-3, 0, 0)), (28, (-3, 0, 0)), (35, (4, 0, 8)), (41, (4, 0, 0)), (48, None), (50, None))
    C.chaves("cabeca", (1, None), (4, (-4, 0, 1)), (13.5, (6, 0, 20)), (16, (-2, 0, 12)), (18.5, (-15, 0, -4)), (21.5, (-6, 0, -4)), (24, (-12, 0, 0)), (28, (-10, 0, 0)), (35, (0, 0, 8)), (42, (-4, 0, 0)), (48, None), (50, None))
    C.chaves("ombL", (1, None), (14, (0, -9, -16)), (16, (0, -10, -20)), (18, (0, 2, -17)), (22, (0, -5, -12)), (28, (0, -7, -10)), (32, (0, -8, -8)), (38, (0, -6, -8)), (43, (0, 5, -10)), (48, None), (50, None))
    C.chaves("ombR", (1, None), (13.5, (0, 14, -8)), (15, (0, 14, -8)), (16, (0, 12, 10)), (18, (0, -4, 22)), (22, (0, 4, 20)), (28, (0, 4, 24)), (32, (0, 2, 28)), (38, (0, 2, 28)), (43, (0, -5, 8)), (48, None), (50, None))
    x, y = PARADO["peR"]
    C.chaves("girR", (1, None), (50, None))
    # o pé direito: sola na coisa rachada, ao lado do cabo, logo abaixo da cabeça do machado
    C["pernaR"] = C.curva((1, 0), (28, 0), (31, 1), (38, 1), (42, 0), (50, 0))[:, None]
    C.chaves("torR", (1, (x, y, .075)), (28, (x, y, .075)), (31, (-.25, -.28, .24)), (33, (-.215, -.62, .30)), (36, (-.205, -.745, .275)), (37, (-.21, -.69, .28)), (40, (-.25, -.16, .16)), (42, (x, y + .01, .080)), (50, (x, y, .075)))
    C.chaves("rpeR", (1, (0, 0, -20)), (28, (12, 0, -20)), (31, (-18, 0, -14)), (33, (-46, 0, -8)), (36, (-52, 0, -8)), (40, (-12, 0, -16)), (42, (0, 0, -20)), (50, (0, 0, -20)))
    C.chaves("jdR", (1, (-.34, -.94, 0)), (28, (-.34, -.94, 0)), (32, (-.62, -.80, .30)), (37, (-.62, -.75, .30)), (39.5, (-.55, -.85, .1)), (42, (-.34, -.94, 0)), (50, (-.34, -.94, 0)))
    C.chaves("incR", (1, 0), (26, 0), (28, -14), (30, -26), (39, 0), (40, 6), (43, 0), (50, 0))
    C.chaves("altR", (1, 0), (28, 0), (30, .05), (39, .05), (42, 0), (50, 0))
    C.chaves("incL", (1, 0), (9, 0), (13.5, -13), (15, -13), (17, 0), (50, 0))              # sobe na ponta do pé antes de cair
    # machado
    golpe = quadro_arma((-.10, -.925, -.36), (0, -.39, -.92))
    machado(C, 110, (1, None), (4, (.045, -.425, .910), (-.90, -.02, .44), (-.09, -.94, -.3)), (8.5, (.010, -.400, 1.17), (-.76, .34, .55), (-.30, -.86, .30)), (13, (-.055, -.320, 1.478), (-.46, .82, .36), (.05, -.30, .95)),
            (15, (-.055, -.325, 1.505), (-.45, .85, .28), (.05, -.20, .98)), (16, (-.022, -.415, 1.490), (-.30, .28, .91), (-.06, -.95, .28)), (17, (.010, -.520, 1.190), (-.17, -.82, .55), (-.03, -.55, -.83)), (18, (.045, -.475, .740), (-.10, -.925, -.36), (0, -.39, -.92)),
            (36.5, (.045, -.475, .740), (-.10, -.925, -.36), (0, -.39, -.92)), (39, (.02, -.565, .94), (-.16, -.96, -.02), (0, -.02, -.99)), (42, (.04, -.485, .99), (-.50, -.78, .36), (-.05, -.50, -.86)), (46, (.045, -.415, .950), (-.86, -.24, .42), (-.09, -.90, -.4)), (50, None))
    # presa: a lâmina não sai do lugar; o cabo sobe e desce em volta dela
    fio = np.array(PR.ponto(797, 118)) / 1000
    B = golpe @ (fio - pega(110)[0]) + np.array([.045, -.475, .740])
    q = np.arange(1, T + 1)
    sobe = C.curva((1, 0), (18, 0), (20, 2.5), (23, -9), (25, -2), (27.5, -12), (29.5, -11), (33, -15), (36, -14.5), (37.5, -16), (50, -16))
    R = A.eixo_ang(golpe[:, 0], -sobe) @ golpe
    w = np.where(q <= 18, 0, 1 - A.suave(36, 39, q))[:, None]
    Ra = A.de_quat(C["arma_q"])
    P0 = C["arma_p"] * (1 - w) + (B - A.vez(R, np.broadcast_to(fio, (T, 3)))) * w
    C["arma_q"], C["arma_p"] = quat(A.slerp(Ra, R, w[:, 0])), P0
    C.chaves("segue", (1, 1), (8, 0), (43, 0), (50, 1))
    C.chaves("pegaR", (1, None), (4, 600), (8.5, 535), (12, 450), (15, 430), (16, 350), (17, 265), (18, 228), (22, 222), (30, 225), (37, 235), (39, 270), (45, 600), (47, None), (50, None))
    C.chaves("pegaL", (1, None), (21, None), (27, 176), (38, 176), (43, None), (50, None))
    C["soltaR"] = C.curva((1, 0), (14, 0), (16, 9), (18, 0), (37, 0), (41, 16), (46, 0), (50, 0))[:, None]
    M, rel = c.acao(C, entra=4, sai=7, sai_panos=8, r_alto=.064)
    q = np.arange(T)
    cunha_por_fora(c, M, A.suave(8, 14, q) * (1 - A.suave(42, 48, q)))
    return M, rel


def apanhar(c):
    """Não recua: o ombro direito gira para trás, o ar sai, um pé vai meio passo atrás; ele olha a mão no cabo."""
    T = 16
    C = Canais(T, c.f.parado)
    x, y = PARADO["peR"]
    C.chaves("quadril", (1, None), (3, (-.010, .038, -.045)), (6, (-.022, .052, -.062)), (9, (-.018, .042, -.052)), (14, None), (16, None))
    C.chaves("quadril_r", (1, None), (3, (-2, -2, -7)), (6, (2, -1, -8)), (9, (2, 0, -5)), (14, None), (16, None))
    C.chaves("sp0", (1, None), (3, (0, -1, -4)), (6, (5, 0, -5)), (9, (5, 0, -3)), (14, None), (16, None))
    C.chaves("sp1", (1, None), (3, (-1, -2, -6)), (6, (7, 0, -6)), (10, (6, 0, -3)), (14.5, None), (16, None))
    C.chaves("sp2", (1, None), (3, (-1, -2, -7)), (6.5, (8, 0, -6)), (10, (6, 0, -3)), (15, None), (16, None))
    C.chaves("ombR", (1, None), (3, (0, 6, -10)), (6, (0, 0, -6)), (11, (0, -5, 0)), (16, None))
    C.chaves("ombL", (1, None), (3, (0, 3, -14)), (7, (0, 4, -14)), (13, None), (16, None))
    C.chaves("pesc", (1, None), (3, (10, 2, 6)), (7, (10, 0, -6)), (10, (9, 0, -7)), (15, None), (16, None))
    C.chaves("cabeca", (1, None), (3, (6, 3, 5)), (7, (9, -2, -16)), (10, (7, -2, -16)), (15, None), (16, None))
    C.chaves("peR", (1, None), (2, None), (5.5, (x - .012, y + .135)), (9.5, (x - .012, y + .135)), (13.5, None), (16, None))
    C.chaves("altR", (1, 0), (2, 0), (3.7, .035), (5.5, 0), (9.5, 0), (11.5, .030), (13.5, 0), (16, 0))
    C.chaves("incR", (1, 0), (2, 0), (3.6, -14), (6, -10), (9, -12), (11, -10), (13, 4), (14, 0), (16, 0))
    return c.acao(C, entra=2, sai=4, sai_panos=5, entra_panos=2)


def alertar(c):
    """Avistou o inimigo: a cabeça sobe de estalo, os ombros encolhem e o peso vai para trás; planta os pés mais abertos e o machado sobe atravessado no peito, queixo para a frente. Segura e volta à guarda."""
    T = 37
    C = Canais(T, c.f.parado)
    C.chaves("quadril", (1, None), (4.5, (0, .062, -.012)), (6.5, (.006, .060, -.022)), (10, (.010, .018, -.066)), (13.5, (0, -.012, -.092)), (16, (0, -.008, -.084)), (24, (0, -.008, -.085)), (29, (.006, .006, -.052)), (34, None), (37, None))
    C.chaves("quadril_r", (1, None), (4.5, (-4, 0, -2)), (7, (-3, 0, -3)), (13, (5, 0, -5)), (24, (5, 0, -5)), (33, None), (37, None))
    for n, w in (("sp0", .8), ("sp1", 1.0), ("sp2", 1.1)):
        C.chaves(n, (1, None), (4.5, (-3.5 * w, 0, -1 * w)), (7, (-3 * w, 0, -1.5 * w)), (13, (4.5 * w, 0, -2 * w)), (16, (4 * w, 0, -2 * w)), (24, (4 * w, 0, -2 * w)), (33.5, None), (37, None))
    C.chaves("pesc", (1, None), (4, (-9, 0, 4)), (7, (-6, 0, 4)), (12.5, (14, 0, 5)), (24, (14, 0, 5)), (33, None), (37, None))
    C.chaves("cabeca", (1, None), (4, (-9, 0, 4)), (7, (-6, 0, 4)), (12.5, (-28, 0, 5)), (24, (-27, 0, 5)), (33, None), (37, None))
    C.chaves("ombL", (1, None), (4.5, (0, -7, -8)), (7.5, (0, -5, -10)), (13.5, (0, 0, -18)), (24, (0, 1, -17)), (33, None), (37, None))
    C.chaves("ombR", (1, None), (4.5, (0, 5, -4)), (7.5, (0, 3, 2)), (13.5, (0, 3, 14)), (24, (0, 2, 13)), (33, None), (37, None))
    # abre os pés, um de cada vez, e volta
    (xl, y), (xr, _) = PARADO["peL"], PARADO["peR"]
    C.chaves("peL", (1, None), (5, None), (9.5, (xl + .075, y - .100)), (25, (xl + .075, y - .100)), (30, None), (37, None))
    C.chaves("altL", (1, 0), (5, 0), (7.4, .045), (9.5, 0), (25, 0), (27.5, .030), (30, 0), (37, 0))
    C.chaves("incL", (1, 0), (5, 0), (6.8, -8), (9, 8), (10.5, 0), (24.5, 0), (26.8, -10), (29.5, 5), (31, 0), (37, 0))
    C.chaves("peR", (1, None), (8.5, None), (13, (xr - .080, y + .030)), (27.5, (xr - .080, y + .030)), (32, None), (37, None))
    C.chaves("altR", (1, 0), (8.5, 0), (10.8, .035), (13, 0), (27.5, 0), (29.8, .028), (32, 0), (37, 0))
    C.chaves("incR", (1, 0), (8.5, 0), (10.4, -8), (12.6, 5), (14, 0), (27, 0), (29.3, -9), (31.5, 4), (33, 0), (37, 0))
    machado(C, 110, (1, None), (4.5, (.095, -.375, .985), (-.88, -.06, .47), (-.09, -.95, -.28)), (7, (.120, -.385, 1.010), (-.84, -.10, .54), (-.10, -.96, -.26)), (12.5, (.200, -.470, 1.165), (-.67, -.10, .735), (-.10, -.97, -.24)), (14.5, (.198, -.485, 1.172), (-.665, -.10, .74), (-.10, -.97, -.24)),
            (24, (.197, -.480, 1.160), (-.67, -.10, .735), (-.10, -.97, -.24)), (29, (.140, -.440, 1.010), (-.84, -.08, .54), (-.09, -.95, -.28)), (34, None), (37, None))
    C.chaves("segue", (1, 1), (4, 0), (30, 0), (37, 1))
    C.chaves("pegaR", (1, None), (6, 600), (12, 540), (25, 540), (33, None), (37, None))
    C["soltaR"] = C.curva((1, 0), (6, 0), (9, 6), (12, 0), (25, 0), (28.5, 8), (33, 0), (37, 0))[:, None]
    return c.acao(C, entra=2, sai=4, sai_panos=6, entra_panos=2, humano=4, liso=8)


def morrer(c):
    """Crava o machado de pé e se apoia; os joelhos cedem, as mãos escorregam pelo cabo e ele tomba de bruços para a direita, rosto de lado. O machado, solto, cai para o outro lado."""
    T = 64
    C = Canais(T, c.f.parado)
    C.chaves("quadril", (1, None), (3, (.005, .020, -.050)), (8, (0, -.065, -.205)), (12, (0, -.075, -.225)), (15, (0, -.080, -.222)), (17, (0, -.085, -.232)), (20, (0, -.150, -.310)), (23, (.003, -.245, -.445)), (25, (.006, -.270, -.480)), (28, (.010, -.282, -.483)), (31, (.008, -.272, -.488)), (36, (-.015, -.300, -.500)), (40, (-.060, -.380, -.530)), (44, (-.140, -.500, -.610)), (47, (-.210, -.600, -.730)), (49.5, (-.255, -.660, -.810)), (53, (-.26, -.665, -.810)), (T, (-.26, -.665, -.810)))
    C.chaves("quadril_r", (1, None), (3, (5, 0, 0)), (9, (9, 0, 0)), (15, (12, 0, 0)), (19, (13, -1, 0)), (26, (4, -2, 0)), (31, (2, -2, 0)), (36, (9, -3, -3)), (40, (24, -4, -10)), (44, (50, -6, -24)), (47, (74, -5, -34)), (49.5, FIM["quadril_r"]), (T, FIM["quadril_r"]))
    for k, a in (("sp0", 1.0), ("sp1", 1.15), ("sp2", 1.0)):
        C.chaves(k, (1, None), (3, (6 * a, 0, 0)), (8, (11 * a, 0, 0)), (15, (11 * a, 0, 0)), (20, (10 * a, 0, 0)), (27, (13 * a, 0, 0)), (31, (10 * a, -1, 0)), (37, (16 * a, -1, -1)), (42, (14 * a, -2, -2)), (46, (7 * a, -2, -2)), (50, FIM[k]), (T, FIM[k]))
    f = FIM["pesc"], FIM["cabeca"]
    C.chaves("pesc", (1, None), (3, (10, 0, 0)), (9, (6, 0, 0)), (15, (9, 0, 0)), (27, (14, 0, 0)), (31, (10, 0, 0)), (37, (18, 0, 0)), (42, (12, 0, 4)), (47, (-14, 0, 14)), (51.5, f[0]), (53, (f[0][0] - 4, *f[0][1:])), (55.5, f[0]), (T, f[0]))
    C.chaves("cabeca", (1, None), (3, (10, 0, 0)), (9, (-6, 0, 0)), (15, (0, 0, 0)), (21, (-4, 0, 0)), (28, (14, 0, 0)), (32, (8, 0, 0)), (38, (16, 0, 0)), (42, (10, 0, 6)), (47, (-10, 0, 20)), (51.5, f[1]), (53, (f[1][0] - 3, *f[1][1:])), (55.5, f[1]), (T, f[1]))
    C.chaves("ombL", (1, None), (9, (0, -4, -14)), (20, (0, -8, -16)), (37, (0, -10, -14)), (45, (0, -8, -12)), (51, (0, -6, -6)), (T, (0, -6, -6)))
    C.chaves("ombR", (1, None), (9, (0, 4, 14)), (20, (0, 8, 16)), (37, (0, 10, 14)), (45, (0, 4, 4)), (51, (0, 0, 0)), (T, (0, 0, 0)))
    # pernas: de joelhos até o 38; quando ele tomba, os joelhos arrastam e as pernas se esticam atrás
    x, y = PARADO["peR"]
    w = C.curva((1, 0), (17, 0), (22, 1), (T, 1))[:, None]
    C["pernaL"] = C["pernaR"] = w
    C.chaves("torR", (1, (x, y, .080)), (17, (x, y, .080)), (22, (-.255, .020, .125)), (26, (-.24, .045, .150)), (31, (-.24, .040, .140)), (39, (-.22, .035, .125)), (44, (-.10, .045, .110)), (50, (.148, .078, .072)), (T, (.148, .078, .072)))
    C.chaves("torL", (1, (-x, y, .080)), (17, (-x, y, .080)), (22, (.255, .020, .125)), (26, (.25, .045, .150)), (31, (.25, .040, .140)), (39, (.26, .035, .125)), (44, (.31, -.010, .110)), (50, (.405, -.125, .072)), (T, (.405, -.125, .072)))
    C.chaves("rpeR", (1, (0, 0, -20)), (17, (0, 0, -20)), (22, (30, 0, -14)), (26, (52, 0, -8)), (31, (56, 0, -8)), (39, (60, 0, -12)), (46, (92, 0, -36)), (51, (126, 0, -56)), (T, (126, 0, -56)))
    C.chaves("rpeL", (1, (0, 0, 20)), (17, (0, 0, 20)), (22, (30, 0, 14)), (26, (52, 0, 8)), (31, (56, 0, 8)), (39, (60, 0, 2)), (46, (94, 0, -12)), (51, (128, 0, -24)), (T, (128, 0, -24)))
    C.chaves("jdR", (1, (-.34, -.94, 0)), (17, (-.34, -.94, 0)), (26, (-.22, -.9, -.35)), (39, (-.26, -.85, -.45)), (46, (-.35, -.4, -.85)), (51, (-.25, -.12, -.96)), (T, (-.25, -.12, -.96)))
    C.chaves("jdL", (1, (.34, -.94, 0)), (17, (.34, -.94, 0)), (26, (.22, -.9, -.35)), (39, (.16, -.85, -.5)), (46, (0, -.45, -.9)), (51, (.04, -.25, -.97)), (T, (.04, -.25, -.97)))
    # machado: a cabeça desce e crava; o cabo fica de pé, segura o peso e, solto, cai para a esquerda dele
    cab, em_pe = (-.02, -.745, .06), (-.02, -.32, -.947)
    machado(C, 797, (1, None), (3, (-.62, -.56, 1.08), (-.85, -.08, .12), (-.1, -.9, -.45)), (6, (-.33, -.76, .50), (-.44, -.14, -.80), (-.2, -.88, -.45)), (9, cab, em_pe, (0, -.98, .2)), (20, cab, (-.03, -.22, -.975), (0, -.975, .22)), (23, cab, (-.05, -.02, -.998), (0, -1, .02)), (28, cab, (-.06, .02, -.998), (0, -1, -.02)), (32, cab, (-.06, .04, -.998), (0, -1, -.04)), (35, cab, (-.09, .14, -.986), (0, -1, -.14)), (38, cab, (-.14, .25, -.958), (0, -1, -.25)),
            (42, (-.01, -.745, .06), (-.36, .46, -.81), (0, -.87, -.49)), (46, (.025, -.755, .06), (-.74, .36, -.57), (0, -.85, -.53)), (49, (.060, -.765, .06), (-.95, .14, -.28), (0, -.9, -.44)), (52, (.085, -.775, .06), (-.999, -.02, .018), (0, -1, 0)), (54, (.085, -.775, .06), (-.995, -.02, -.06), (0, -1, 0)), (56, (.085, -.775, .06), (-.999, -.02, .018), (0, -1, 0)), (T, (.085, -.775, .06), (-.999, -.02, .018), (0, -1, 0)))
    c.arma_no_chao(C, 9, "machado")
    C.chaves("segue", (1, 1), (7, 0), (T, 0))
    C.chaves("pegaR", (1, None), (4, 520), (7, 265), (9, 190), (16, 185), (20, 222), (27, 335), (31, 335), (37, 400), (41, 420), (T, 420))
    C.chaves("pegaL", (1, None), (4, 110), (9, 85), (16, 82), (20, 115), (27, 230), (31, 232), (37, 290), (44, 330), (T, 330))
    C["viraL"] = C.curva((1, 0), (3, 0), (8, 1), (T, 1))[:, None]                       # larga o pé do cabo e o pega de novo por cima, polegar para cima
    C["viraR"] = C.curva((1, 0), (2, 0), (9, 1), (T, 1))[:, None]
    C["livreR"], C["livreL"] = C.curva((1, 0), (37, 0), (43, 1), (T, 1))[:, None], C.curva((1, 0), (40, 0), (46, 1), (T, 1))[:, None]
    C["soltaR"] = C.curva((1, 0), (3, 0), (5.5, 16), (7.5, 20), (9, 12), (11, 0), (36, 0), (39, 30), (46, 40), (T, 44))[:, None]
    C["soltaL"] = C.curva((1, 0), (2.5, 0), (4.5, 34), (6.5, 26), (8.5, 0), (38, 2), (42, 45), (50, 50), (T, 54))[:, None]
    C.chaves("maoR", (1, (-.30, -.70, .45)), (39, (-.24, -.70, .44)), (43, (-.48, -.74, .34)), (47, (-.62, -.66, .16)), (50, (-.58, -.56, .050)), (T, (-.575, -.555, .036)))
    C.chaves("dedR", (1, (-.2, -.9, -.3)), (40, (-.3, -.9, -.3)), (46, (.2, -.2, -.9)), (50, (.62, .78, -.05)), (T, (.62, .78, 0)))
    C.chaves("palR", (1, (.9, -.2, -.2)), (40, (.9, 0, -.3)), (46, (.8, -.3, -.3)), (50, (.3, -.2, .93)), (T, (.25, -.2, .95)))
    C.chaves("maoL", (1, (-.02, -.85, .50)), (40, (.04, -.93, .52)), (43, (.05, -1.0, .46)), (46, (-.10, -1.14, .30)), (49, (-.32, -1.30, .10)), (51, (-.36, -1.36, .040)), (T, (-.362, -1.362, .034)))
    C.chaves("dedL", (1, (-.3, -.9, 0)), (44, (-.35, -.9, 0)), (50, (-.80, -.60, -.02)), (T, (-.80, -.60, 0)))
    C.chaves("palL", (1, (-.8, .2, -.3)), (44, (-.6, .2, -.7)), (49, (0, 0, -1)), (T, (0, 0, -1)))
    c.assentar(C, CORPO, 12, colar=51)
    c.fixar_joelhos(C, {"R": (25, 31, (-.305, -.372, .092), (.10, 1), .218), "L": (25, 31, (.305, -.372, .092), (-.10, 1), .218)}, entra=5, sai=6)
    M, rel = c.acao(C, entra=3, sai=-1, chao=.045, chao_pano=26, quieto=58, tetos=dict(sec_tunica_E=50, sec_tunica_D=50, sec_tunica_T=22, sec_tunica_F=62), lat=(-60, 90), largo="LR", solto=np.array([110., 14, 80]), humano=1.5, saia=SAIA(T) if SAIA else None)
    for l in A.LADOS:
        pouso.braco(c, M, l, de=48, toca=55, mao="chao", corpo=("velo", "tunica_tronco", "calca_E", "calca_D", "cabeca", "barba", "cabelo"), giros=GIROS[l])
    q = np.arange(T)
    cunha_por_fora(c, M, A.suave(8, 13, q) * (1 - A.suave(34, 40, q)))
    return M, rel


# braços no chão, achados por pouso.braco e fixados na pose aprovada
GIROS = dict(Left=(5.62, 29.47, 4.04, .04, 13.26, -.5, .82), Right=(-1.58, -63.36, 52.3, -4.78, 11.39, -5.45, -2.79))
# de bruços, achado com o chão: cabeça, peito, barriga e coxas apoiados
SAIA = lambda T: dict(passos=5, mole=A.suave(38, 46, np.arange(T)), k=dict(toca=60000., escala=4., escala_armado=4., lim_e=(-.03, .45), lim_d=.05, desl=600.))  # noqa: E731
FIM = dict(quadril_r=(99.6, 0.4, -40), sp0=(-.8, .3, 0), sp1=(2.7, -.4, 0), sp2=(.2, -.4, 0), pesc=(-9.6, -18, 30.3), cabeca=(-4.3, -.4, 33.8))


def ombro_junto(ob, versao, fx):
    """Com o braço à frente, a boca da manga saía por baixo do velo em dentes escuros, cruzada com o ombro da túnica. As duas passam a andar juntas ali (mesmos pesos, lisos), o toco da
    túnica fica por dentro da manga, e a emenda vira uma linha só. Só vértices e pesos: contagem, UV e faces ficam iguais."""
    faixa = lambda x, a, b, c_, d: float(A.suave(a, b, x) * (1 - A.suave(c_, d, x)))  # noqa: E731
    perto = lambda co: faixa(abs(co[0]), .160, .185, .245, .285) * float(1 - A.suave(.115, .150, np.hypot(co[1], co[2] - 1.40)))  # noqa: E731
    A.alisa_pesos(ob, fx, ["tunica_tronco", "manga_E", "manga_D"], raio=.022, voltas=2, onde=perto)
    A.pesos_de(ob, fx, ["tunica_tampa"], ["tunica_saia"], perto=.03, longe=.07)                 # a tampa escura de dentro acompanha a túnica: não a fura quando ela cai (death 52-64)
    me = ob.data
    V = np.array([v.co for v in me.vertices])
    ids = lambda q: np.array(sorted({v for i in range(*map(int, fx[q])) for v in me.polygons[i].vertices}))  # noqa: E731
    if versao == "leve":
        # beirada de cima da túnica, por baixo do velo: sobe com o velo quando a coxa o empurra (abria uma fresta escura abaixo do cinto no attack 11-24)
        A.pesos_de(ob, fx, ["tunica_saia"], ["velo"], perto=.03, longe=.045, onde=lambda co: float(.86 < co[2] < .94))
        t = ids("tunica_tronco")                                                              # faces grandes do peito, escondidas: um pouco para dentro, para não furarem o velo com o braço levantado
        for i in t[(np.abs(V[t, 0]) > .13) & (np.abs(V[t, 0]) < .20) & (V[t, 1] < -.07) & (V[t, 2] > 1.33) & (V[t, 2] < 1.43)]:
            me.vertices[int(i)].co.y += .014
        r, k = ids("remendo"), ids("calca_E")                                                  # o joelho dobrado não fura o remendo
        for i in k:
            j = r[np.argmin(np.linalg.norm(V[r] - V[i], axis=1))]
            if np.linalg.norm(V[j] - V[i]) < .013 and .44 < V[i, 2] < .50:
                me.vertices[int(i)].co -= me.vertices[int(i)].normal * .006
        c_ = V[r].mean(0) + (0, .02, 0)
        for i in r[np.abs(V[r, 2] - .468) < .02]:
            me.vertices[int(i)].co += Vector(A.nrm((V[i] - c_) * (1, 1, 0)) * .0015)
        return
    t = ids("tunica_tronco")
    for l, s_ in (("E", 1), ("D", -1)):
        g, k = ids("manga_" + l), t[(s_ * V[t, 0] > .172) & (np.hypot(V[t, 1], V[t, 2] - 1.40) < .125)]
        pol = lambda i: (s_ * V[i, 0], np.arctan2(V[i, 1], V[i, 2] - 1.40), np.hypot(V[i, 1], V[i, 2] - 1.40))  # noqa: E731
        (xg, ag, rg), (xk, ak, rk) = pol(g), pol(k)
        d = np.angle(np.exp(1j * (ak[:, None] - ag[None]))) * .09
        q = np.exp(-(d ** 2 + (np.maximum(xk, xg.min())[:, None] - xg[None]) ** 2) / (2 * .010 ** 2)) + 1e-12
        alvo = (q * rg[None]).sum(1) / q.sum(1) + .003 - .009 * A.suave(.182, .206, xk)          # por fora no pé da manga, por dentro dali em diante
        r = rk + (alvo - rk) * A.suave(.172, .184, xk) * (np.abs(alvo - rk) < .03)
        V[k, 1], V[k, 2] = V[k, 1] * r / rk, 1.40 + (V[k, 2] - 1.40) * r / rk
        for i in k:
            me.vertices[int(i)].co = V[i]


def _solta(n, T):
    """1 nos quadros em que a mão está fora do cabo de propósito: a régua não cobra contato."""
    q = np.arange(1, T + 1)
    d = {"death": {"Left": ((q > 2) & (q < 9)) | (q > 41), "Right": ((q > 6) & (q < 13)) | (q > 36)}}.get(n, {})
    return {l: d.get(l, np.zeros(T)) * 1.0 for l in A.LADOS}


CORPO = ["cabeca", "cabelo", "barba", "velo", "tunica_tronco", "calca_E", "calca_D", "cinto"]
FICHA = A.Ficha(
    slug="estevao-gil", arquivo=pathlib.Path(__file__).resolve(), X=X, PZ=PZ, raio=.0165, minimo=(24, 36, 18), pega=pega, prona=.56, parado=PARADO, vel=VEL,
    acoes={"idle-loop": idle, "walk-loop": andar, "run-loop": correr, "attack": golpear, "hit": apanhar, "alert": alertar, "death": morrer, "work-loop": atacar},
    obst={"Head": ("cabeca", "cabelo", "barba"), "Spine2": ("velo", "mechas", "tunica_tronco"), "Spine1": ("velo", "mechas"), "Hips": ("velo", "mechas", "tunica_saia")}, obst_alto={"Spine2": ("velo",), "Spine1": ("velo",)}, r_alto=.062, r_ante=.050, r_mao=.052,
    polegares={"Left": "abraca", "Right": "abraca"},
    op={"Right": dict(torce=60, dobra=34, lat=(12, 66)), "Left": dict(torce=48, dobra=36, lat=(4, 60))},
    grupos=lambda: [
        A.Grupo([A.Painel("sec_tunica_F", (0, -1), 60), A.Painel("sec_tunica_T", (0, 1), 45), A.Painel("sec_tunica_E", (1, 0), 78, lado=4, coxa="Left", copia=1.2), A.Painel("sec_tunica_D", (-1, 0), 78, lado=4, coxa="Right", copia=1.2)], ["tunica_saia"], ["calca_E", "calca_D"], .003),
        A.Grupo([A.Painel("sec_cunha", (-.64, -.77), 40, w=7.2, z=.10, lado=22, prumo=1.0)], ["cunha"], ["velo", "tunica_saia", "calca_E", "calca_D"], .002, alav=.05, minimo_w=.5)],
    brisa=lambda T: np.c_[onda(T, (1, .5, .1), (3, .3, .4)), onda(T, (1, .4, 0), (2, .3, .2)), np.zeros(T)],
    sem_mao=lambda n, T: _solta(n, T), acerto_depois=ombro_junto,
    poses_rig=[("idle-loop", 1), ("walk-loop", 6), ("run-loop", 5), ("attack", 9), ("attack", 13), ("attack", 16), ("alert", 15), ("work-loop", 18), ("death", 64)],
    quadro={"alert": (2.5, (-.04, -.15, .98)), "attack": (2.9, (-.02, -.40, 1.05)), "work-loop": (2.7, (-.02, -.45, .92)), "death": (2.6, (-.18, -.36, .75))},
    saia=dict(cima=[f"sec_tunica_{k}" for k in "FTED"], baixo=[], pano=["tunica_saia"], pernas=["calca_E", "calca_D"], coxa=.05, joelho=.04, quadril=.08, folga=.018),
    medir=dict(apoios=dict(pe_D=(["bota_D"], ["RightFoot", "RightToeBase"], 1, 17), pe_E=(["bota_E"], ["LeftFoot", "LeftToeBase"], 1, 17), joelho_D=(["calca_D"], ["RightLeg"], 25, 31), quadril_D=(["calca_D"], ["RightUpLeg"], 40, 43), joelho_E=(["calca_E"], ["LeftLeg"], 25, 31)),
               arma=["machado"], pano=["tunica_saia", "tunica_avesso", "velo", "mechas", "cunha"], mao={"Left": ["mao_E"], "Right": ["mao_D"]}, sola={"Left": ["bota_E"], "Right": ["bota_D"]},
               corpo_todo=["cabeca", "cabelo", "barba", "mao_E", "mao_D", "manga_E", "manga_D", "rolo_E", "rolo_D", "tunica_tronco", "tunica_saia", "calca_E", "calca_D", "bota_E", "bota_D", "velo", "mechas", "cunha", "cinto"],
               pares={"braco_velo": (["mao_E", "mao_D"], ["velo"]), "cunha_velo": (["cunha"], ["velo"])}, cobre={"perna_tunica": (["calca_E", "calca_D"], ["tunica_saia"], .90)}))

if __name__ == "__main__":
    A.principal(FICHA, sys.argv[1:])
