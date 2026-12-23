"""Colete de velo do Estêvão: couro duro que sai do tronco, velo em volume por fora e mechas que descem como
telha. Peça só dele (o resto da roupa está em camponeses/comum)."""
import numpy as np

from comum import malha as M, mechas as K, roupa as R, superficies as S
from comum.corpo import pesos_da_pele, so_tronco

CAP = .258                                   # ponta do ombro: com o velo dá o bloco de 600 mm
FILAS = (1.415, 1.310, 1.195, 1.105)         # nas costas, fileiras de mechas que quebram o contorno do pano
BRACO = .25                                  # a ponta do ombro desce com o braço (o design pedia 0: a cava ficava oca)
lin, liso, unit, mistura = M.lin, M.liso, M.unit, M.mistura


def vao(z, zc):
    """Meio vão da frente (m) por altura: 30 no cinto, 110 no peito, abre no pescoço e um pouco na barra."""
    return np.interp(z, [zc - .14, zc - .02, zc + .03, 1.31, 1.43, 1.51], [.034, .015, .017, .055, .072, .085])


def campo(V, zc, zb, cap):
    x, y, z = V.T
    ax = abs(x)
    f = z - zb - .006 * np.sin(x * 31 + 1) - .004 * np.sin(y * 47)
    f = np.minimum(f, cap + .012 * liso(.09, .0, abs(y + .02)) - ax)
    pesc = np.sqrt((x / .102) ** 2 + ((y + .035) / .108) ** 2) - 1
    plano = np.interp(y, [-.06, .015, .05], [1.41, 1.490, 1.504]) - z                  # nas costas, corte reto
    f = np.minimum(f, np.where(z > 1.40, np.maximum(pesc * .09, plano), 9))
    cava = np.sqrt(((y + .020) / .073) ** 2 + ((z - 1.330) / .100) ** 2) - 1
    f = np.minimum(f, np.where(ax > .09, cava * .10, 9))
    fr = ax - vao(z, zc)
    return np.where(y < -.0, np.minimum(f, fr), f)


def base(c, zc=1.015, zb=.880, cap=CAP, voltas=22):
    """Folha de couro (alta), já com a cintura apertada e a barra aberta."""
    dentro = lambda V: np.minimum(np.minimum(V[:, 2] - zb + .05, cap + .035 - abs(V[:, 0])), 1.56 - V[:, 2])  # noqa: E731
    m = R.casca_pano(c, dentro, .012, "couro__camurca", lin(c.paleta["couro"]["camurca"]), voltas=voltas, subdiv=1, nome="colete", campo=lambda V: np.ones(len(V)))
    # o couro não entra no vão das pernas: anel convexo abaixo do cinto e aba que abre até a barra
    from comum.corpo import Raios
    cy = -.045
    rq = Raios(c, ["tronco_pernas"], zb - .05, 1.25, (0, cy), 20)
    x, y, z = m.V.T
    th = np.arctan2(x, -(y - cy))
    r = np.hypot(x, y - cy)
    alvo = rq(th, z) + .012 + .012 * liso(zc - .02, zb, z)
    k = liso(1.24, 1.10, z)
    r2 = r * (1 - k) + np.maximum(alvo, 0) * k
    m.V[:, 0], m.V[:, 1] = np.sin(th) * r2, cy - np.cos(th) * r2
    # ombro caído: a ponta do couro pesa além do ombro
    q = liso(.17, cap, abs(m.V[:, 0])) * liso(1.36, 1.42, m.V[:, 2])
    m.V[:, 2] -= .016 * q
    m.alisar(4, .5)
    return m


def espessura_velo(V, zc):
    """Altura do velo (m) sobre o couro: 14 no cinto, estufa acima e abaixo, gasto no ombro direito."""
    z = V[:, 2]
    h = .025 + .013 * np.exp(-((z - zc - .075) / .035) ** 2) + .006 * np.exp(-((z - zc + .060) / .030) ** 2)
    h -= .026 * np.exp(-((z - zc) / .026) ** 2)
    gasto = liso(-.10, -.17, V[:, 0]) * liso(1.38, 1.43, z)
    return np.maximum(h, .001) * (1 - .5 * gasto), gasto


def montar(c, versao, zc=1.015, zb=.880):
    leve = versao == "leve"
    p = c.paleta
    raiz, meio, ponta = (lin(p["velo"][k]) for k in ("raiz", "meio", "ponta"))
    gasto_c = lin(p["velo"]["gasto_no_ombro"])
    m0 = base(c, zc, zb)
    m0.W = so_tronco(c, m0.W)
    # ---- massa do velo: almofada que nasce na beirada, com tufos grandes ----
    v = M.subdividir(m0, 1)
    cp = campo(v.V, zc, zb, CAP)
    v = M.recortar(v, cp - .002)
    v = M.desdobrar(v, (v.centros()[:, 1] > -.02).astype(int))
    N0 = v.normais(4)
    h, gasto = espessura_velo(v.V, zc)
    d = np.clip(campo(v.V, zc, zb, CAP), 0, None)
    # UV por vértice (qualquer canto serve: só decide onde cai o tufo)
    uv = np.zeros((len(v.V), 2))
    q = v.F >= 0
    uv[v.F[q]] = v.UV[q]
    tf, _, _ = S.telha(uv[:, 0], uv[:, 1], .052, .105, .040, onda=.14, semente=3)
    almofada = np.sqrt(liso(-.004, .030, d))
    aperto = 1 - .75 * np.exp(-((v.V[:, 2] - zc) / .030) ** 2)
    v.V = v.V + N0 * ((h + .020 * (tf - .45) * aperto * (1 - .5 * gasto)) * almofada)[:, None]
    v.alisar(2, .4)
    v.sup[:] = M.sup_id("velo")
    sombra = .62 + .42 * liso(.25, .75, tf)
    v.cor = mistura(np.tile(meio, (len(v.V), 1)), np.tile(gasto_c, (len(v.V), 1)), gasto) * sombra[:, None]
    v.nome = "velo"
    chao = v.bvh()
    alta = v
    borda = liso(.05, .01, np.clip(campo(v.V, zc, zb, CAP), 0, None))
    velo = M.reduzir(v, 520 if leve else 1400, .35 + .3 * borda)
    velo.Nc = None
    # ---- mechas soltas, só onde fazem contorno ----
    r = np.random.default_rng(11)

    def onde(Q):
        z, ax = Q[:, 2], abs(Q[:, 0])
        cb = campo(Q, zc, zb, CAP)
        barra = z < zb + .050
        cinto = (z > zc + .050) & (z < zc + .085)
        ombro = (ax > .205) & (z > 1.375)
        cava = (cb < .028) & (ax > .10) & (z > 1.10)
        frente = (cb < .022) & (Q[:, 1] < 0) & (z > zc + .06)
        costas = (Q[:, 1] > .0) & (np.min([abs(z - k - .024 * np.sin(Q[:, 0] * 23 + k * 40)) for k in FILAS], 0) < .022) & (ax < .20)
        return barra | cinto | ombro | cava | frente | costas
    Q, N = K.semear(v, .058 if leve else .032, 7, onde)
    # a barra e a ponta do ombro ficam cheias; no resto, mechas espaçadas e sem repetir passo
    s = r.random(len(Q))
    z, ax = Q[:, 2], abs(Q[:, 0])
    fica = (z < zb + .050) | ((ax > .205) & (z > 1.375) & (s < .55)) | ((z > zc) & (z < zc + .09) & (s < .50)) | ((z > zc) & (z < zc + .09) & (Q[:, 1] > 0)) | ((Q[:, 1] > .0) & (z > zc + .09) & (z < 1.45) & (ax < .20) & (s < .52)) | (s < .20)
    Q, N = Q[fica], N[fica]
    if leve:
        k = r.permutation(len(Q))[:40]
        Q, N = Q[k], N[k]
    ru, rw = M.Ruido(4, .20), M.Ruido(9, .11)
    ms = []
    for i in range(len(Q)):
        q, n = Q[i], N[i]
        rad = unit(np.array([q[0], q[1] * .8, 0]))
        d = np.array([0, 0, -1]) + 1.1 * rad * max(n[2], 0)
        lat = unit(np.cross(n, d))
        d = unit(d - n * (d @ n)) + lat * .40 * ru(q[None])[0]
        g = float(liso(-.10, -.17, q[0]) * liso(1.37, 1.42, q[2]))
        L = r.uniform(.060, .088) * (1 - .3 * g) * (1.15 if leve else 1)
        larg = r.uniform(.026, .038) * (1.5 if leve else 1)
        costas = q[1] > 0 and zc + .09 < q[2] < 1.45 and abs(q[0]) < .20
        if costas:                                           # nas costas: fio fino e comprido, deitado, sem virar folha
            L, larg = r.uniform(.075, .115), r.uniform(.017, .027)
        if zc < q[2] < zc + .10:
            L = min(L, (q[2] - zc - .004) / max(.4, -unit(d)[2]))
        sobe = r.uniform(.001, .009) * (1 - g)
        fase, amp = 3 * rw(q[None])[0] + r.normal(0, .6), r.uniform(.004, .009)
        k = 3
        P_, NN = K.pentear(chao, q, d, L, k, lambda t: -.007 + .009 * float(liso(0, .5, t)) + sobe * t ** 2, queda=.15, onda=lambda t: amp * np.sin(fase + t * 4.6) * (.2 + t))
        f = lambda t: larg * (1 - .55 * float(liso(.35, 1, t)))  # noqa: E731
        tom = (1 + .07 * r.normal())
        if costas:
            tom = 1 + .035 * r.normal()
        cm = (meio * (.90 if costas else .72) * tom, (meio * (1 - g) + gasto_c * g) * tom, (ponta * (1 - g) + gasto_c * g) * tom)
        livre = q[2] < zb + .055 or campo(q[None], zc, zb, CAP)[0] < .03
        t = K.tira(P_, NN, f, "velo__mecha", cm, crista=r.uniform(.12, .18) if costas else r.uniform(.16, .26), giro=r.normal(0, .5 if livre else .15), fecha=livre and not leve, afunda=.003, massa=.92 if costas else .75, lado=.97 if costas else .88)
        t.UV[:, :, 0] += 3 + .021 * i                         # outra parte do desenho do velo, sem emendar
        ms.append(t)
    mechas = M.juntar(ms, "mechas")
    for x in (velo, mechas):
        x.W = so_tronco(c, pesos_da_pele(c, x.V, 24), .25, x.V, BRACO)
    # ---- couro: beirada virada para fora na frente e na gola; por dentro, uma faixa ----
    couro = M.recortar(m0, campo(m0.V, zc, zb, CAP))
    faixa = M.recortar(couro, np.where((abs(couro.V[:, 0]) > .125) & (couro.V[:, 2] > 1.17), -.02, .050) - campo(couro.V, zc, zb, CAP))      # a cava tem forro próprio
    faixa.V -= faixa.normais() * (.009 if leve else .002)
    faixa.inverter()
    faixa.cor[:] = lin(p["couro"]["camurca"]) * .55
    faixa.UV[:] = 0
    faixa = M.reduzir(faixa, 60 if leve else 110, uv=False)
    faixa = M.desdobrar(faixa, np.floor((np.arctan2(faixa.centros()[:, 0], -faixa.centros()[:, 1]) + np.pi) / (np.pi / 2)).astype(int))
    faixa.W = so_tronco(c, pesos_da_pele(c, faixa.V, 24), .25, faixa.V, BRACO)
    bs = []
    for ct in M.contornos(couro):
        if len(ct) < 20:
            continue
        P_ = couro.V[ct]
        NN = couro.normais(3)[ct]
        # só frente e gola: o trecho que não é barra nem cava
        z, x, y = P_[:, 2], abs(P_[:, 0]), P_[:, 1]
        fr = abs(x - vao(z, zc)) < .004
        ok = (fr & (y < 0)) | ((z > 1.40) & (x < .125))
        if ok.sum() < 12:
            continue
        i0 = int(np.where(~ok)[0][0])
        ordem = np.r_[i0: len(ct), 0: i0]
        ok = ok[ordem]
        lig = np.where(ok)[0]
        seg = ordem[lig[0]: lig[-1] + 1]
        C_ = P_[seg]
        for _k in range(4):
            C_[1:-1] = (C_[:-2] + C_[2:] + 2 * C_[1:-1]) / 4
        C_, NN = M.reamostrar(C_, .080 if leve else .057, fechada=False, extra=[NN[seg]])
        NN = unit(NN)
        w = .016 + .0022 * np.sin(np.arange(len(C_)) * 1.7)
        # perfil: sai por baixo, faz o lábio na borda e deita por fora do velo
        pf = np.array([(-.001, -.002), (-.0045, .003), (-.004, .011), (.001, .0150), (.0145, .0165), (.0175, .0135), (.015, .008)]) if not leve else np.array([(-.003, -.002), (-.004, .012), (.006, .0165), (.0175, .010)])
        lado = np.cross(NN, unit(np.gradient(C_, axis=0)))
        meio_c = np.array([0, 0, 0])
        dentro = campo(C_ + lado * .01, zc, zb, CAP) - campo(C_ - lado * .01, zc, zb, CAP)
        s = 1 if np.median(dentro) > 0 else -1
        pp = np.stack([pf * [s * a / .016, 1] for a in w])
        cam = lin(p["couro"]["camurca"])
        b = M.varrer(C_, pp, NN, "couro__camurca", cam, tampas=True, nome="beirada")
        k = pf.shape[0]
        cc = np.array([.6, .8, 1.0, 1.12, 1.08, .8, .5])[:k] if not leve else np.array([.6, .9, 1.1, .7])
        b.cor = cam * np.tile(cc, len(C_))[: len(b.V), None]
        bs.append(b)
        del meio_c
    beirada = M.juntar(bs, "beirada")
    beirada.W = so_tronco(c, pesos_da_pele(c, beirada.V, 24), .25, beirada.V, BRACO)
    return {"velo": velo, "mechas": mechas, "couro_dentro": faixa, "beirada": beirada, "_alta": alta, "_n_mechas": len(ms)}


def forro_cava(c, velo, tunica, fundo=.085):
    """Fecha a cava: nasce na própria borda do velo e vai até afundar na túnica. Sem fresta e sem fundo aberto."""
    b, bv = tunica.bvh(), velo.bvh()
    n = velo.normais(2)
    ms = []
    for ct in M.contornos(velo):
        P_ = velo.V[ct]
        if abs(P_[:, 0]).min() < .10 or not 1.10 < P_[:, 2].mean() < 1.45:
            continue
        s, meio = np.sign(P_[0, 0]), P_.mean(0)
        r = unit((P_ - meio) * [0, 1, 1])                    # para longe do furo, no plano da cava
        L = [P_]
        for k, (d, h) in enumerate(((.022, .004), (fundo, -.004))):
            q = P_ + r * d - n[ct] * .012 - np.array([s, 0, 0]) * d * .55
            if k == 1:
                q = np.array([M.perto(b, x)[0] + M.perto(b, x)[1] * h for x in q])
            else:                                            # sempre 11 mm por baixo do velo: na leve o ombro furava
                q = np.array([M.perto(bv, x)[0] - M.perto(bv, x)[1] * .011 for x in q])
            L.append(q)
        cam = lin(c.paleta["couro"]["camurca"])
        g = M.grade(np.array(L), "couro__camurca", np.array([.62, .42, .25])[:, None, None] * np.ones((3, len(ct), 1)) * cam, fechada=True, nome="couro_dentro", ilha=int(s > 0) + 8)
        nf = g.normais()
        if (nf * np.tile(n[ct], (3, 1))).sum() > 0:           # olha para o corpo
            g.inverter()
        ms.append(g)
    m = M.juntar(ms, "couro_dentro")
    m.W = so_tronco(c, pesos_da_pele(c, m.V, 24), .25, m.V, BRACO)
    k = len(ms) and np.concatenate([np.repeat([1, 1, 0], len(g.V) // 3) for g in ms]).astype(bool)
    m.W[k] = velo.W[[int(np.argmin(np.linalg.norm(velo.V - x, axis=1))) for x in m.V[k]]]
    return m
