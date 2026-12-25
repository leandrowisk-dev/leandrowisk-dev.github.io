"""Poses do Egas: parada do design (vara em pé, mão na corrente), as das ações e as de prova.

`vara` põe a haste no mundo e leva as mãos às pegas; `pedra` fica sempre a prumo por `PR.pendurar_livre`; `mangas` pendura as
folhas; `saia` abre os painéis só o que as pernas pedem."""
import numpy as np

import pecas as PE
import props as PR
from comum import pose as PO
from comum.malha import unit

X, Y, Z = np.eye(3)
EIXOS = {PE.G_ + "FE": (.42, -.907), PE.G_ + "FD": (-.42, -.907), PE.G_ + "F": (0, -1), PE.G_ + "T": (0, 1), PE.G_ + "FF": (0, -1), PE.G_ + "TT": (0, 1)}
TETO = {PE.G_ + "FE": 95, PE.G_ + "FD": 95, PE.G_ + "F": 70, PE.G_ + "T": 60, PE.G_ + "FF": 40, PE.G_ + "TT": 50}
MINIMO = {"Index": (12, 24, 14), "Middle": (20, 32, 16), "Ring": (20, 32, 16), "Pinky": (20, 32, 16), "Thumb": (20, 30, 16)}
RAIO = .0235                                 # a haste oitavada vista pelos dedos


def uni(*v):
    return unit(np.array([v], float))[0]


def base(c):
    if not hasattr(c, "palma"):
        c.palma = {k: PO.palma(c, k, PE.MEIA) for k in ("Left", "Right")}
        c.pele_palma = {k: PO.palma(c, k, -.004) for k in ("Left", "Right")}
        c.vara0 = PE.matriz_vara(c)
        E, P = (np.array(x) for x in PR.pendurar(PR.Matrix(c.vara0.tolist())))
        c.pedra0 = (c.vara0 @ E, c.vara0 @ E @ P)
    return PO.Pose(c)


def _poe(ps, o, A, A0):
    ps.matriz(o, np.asarray(A) @ np.linalg.inv(A0) @ ps.rest[o])


def pedra(ps, mt, para=(0, 0, -1)):
    """Corrente e pedra a prumo, ou encostadas à haste quando a cabeça dela tomba para trás."""
    E, P, g = PR.pendurar_livre(PR.Matrix(np.asarray(mt).tolist()), para)
    E, P = np.array(E), np.array(P)
    _poe(ps, "sec_pedra_1", mt @ E, ps.c.pedra0[0]), _poe(ps, "sec_pedra_2", mt @ E @ P, ps.c.pedra0[1])
    return g


def vara(ps, direita, direcao, s_dir=1150., braco=(0, -1, 0), s_esq=None, d_kw=None, e_kw=None, para=(0, 0, -1), sinal=(1, 1)):
    """`direita`: palma (m) em `s_dir`; `direcao`: da ponta para a cabeça de ferro. `s_esq`: pega da esquerda na mesma haste."""
    c = ps.c
    mt = np.array(PR.matriz(tuple(np.asarray(direita, float) * 1000), tuple(direcao), braco, s_dir))
    e = mt[:3, 2]
    pega = lambda s: mt[:3, 3] + e * (s - PR.ORIGEM_S) / 1000  # noqa: E731
    r = {"Right": _braco(ps, "Right", np.asarray(direita, float), e, sinal[0], d_kw)}
    if s_esq:
        r["Left"] = _braco(ps, "Left", pega(s_esq), e, sinal[1], e_kw)
    _poe(ps, "sec_arma", mt, c.vara0)
    for lado, s in (("Right", s_dir), ("Left", s_esq)):
        if s:
            r[lado + "_dedos"] = PO.fechar(ps, lado, pega(s) - e * .1, pega(s) + e * .1, RAIO, minimo=MINIMO)
    r["pedra_desvia"] = pedra(ps, mt, para)
    r["ferro"], r["pedra"] = (np.round(pega(0) * 1000).tolist(), np.round((ps.delta("sec_pedra_2") @ np.r_[c.pedra0[1][:3, 3] + [0, 0, -.104], 1])[:3] * 1000).tolist())
    return r


def _braco(ps, lado, alvo, e, sinal, kw):
    """`sinal`: +1 = polegar para a cabeça de ferro, -1 = para a ponta, 0 = o que menos torce."""
    kw = {"lat": (-60, 90), "frente": (-60, 110), "obliqua": 25, **(kw or {})}
    ops = [(PO.braco(ps, lado, alvo, e * k, ps.c.palma[lado], **kw)["custo"], k) for k in ((sinal,) if sinal else (1, -1))]
    k = min(ops)[1]
    return {**PO.braco(ps, lado, alvo, e * k, ps.c.palma[lado], **kw), "polegar": k}


def segura(ps):
    """A vara fica como nasceu na mão direita; só fecha os dedos."""
    c = ps.c
    D = ps.delta("RightHand")
    mt = D @ c.vara0
    p, e = mt[:3, 3], mt[:3, 2]
    r = {"Right_dedos": PO.fechar(ps, "Right", p - e * .1, p + e * .1, RAIO, minimo=MINIMO)}
    r["pedra_desvia"] = pedra(ps, mt)
    return r


def palma_em(ps, lado, alvo, dedos, polegar, cotovelo, prona=.55, ombro=0.):
    """Palma em `alvo`; `dedos` e `polegar`: direções do mundo; `cotovelo`: para onde ele aponta."""
    c, s = ps.c, PO.LADOS[lado]
    R0 = PO.base3((s, 0, 0), (0, -1, 0))
    Dh = PO.base3(np.asarray(dedos, float), np.asarray(polegar, float)) @ R0.T
    ob, fb, hb = (ps.rest[PO.P + lado + n] for n in ("Arm", "ForeArm", "Hand"))
    L1, L2 = np.linalg.norm(fb[:3, 3] - ob[:3, 3]), np.linalg.norm(hb[:3, 3] - fb[:3, 3])
    S = ps.cabeca(lado + "Arm")
    W = np.asarray(alvo, float) - Dh @ (c.pele_palma[lado] - hb[:3, 3])
    d = W - S
    L = np.linalg.norm(d)
    falta = max(0., L - (L1 + L2) * .9985)
    L = min(L, (L1 + L2) * .9985)
    u = unit(d[None])[0]
    a = (L1 * L1 - L2 * L2 + L * L) / (2 * L)
    h = np.sqrt(max(L1 * L1 - a * a, 0))
    e = np.asarray(cotovelo, float)
    e = unit((e - u * (e @ u))[None])[0]
    E = S + u * a + e * h
    U, G = (E - S) / L1, (S + u * L - E) / L2
    fl = G - U * (G @ U)
    if np.linalg.norm(fl) < .05:
        fl = -e - U * (-e @ U)
    ang = np.arccos(np.clip(U @ G, -1, 1))
    f0 = unit(fl[None])[0]
    Da = PO.base3(U, f0) @ R0.T
    Df = PO.base3(G, f0 * np.cos(ang) - U * np.sin(ang)) @ R0.T
    x0 = np.array([s, 0, 0.])

    def torce(D):
        q = D.T @ Dh
        f_, p_ = q @ x0, q @ np.array([0, -1., 0])
        v, k = np.cross(f_, x0), float(f_ @ x0)
        t = p_ * k + np.cross(v, p_) + v * (v @ p_) / max(1 + k, 1e-6)
        return np.degrees(np.arctan2(-t[2], -t[1])) * s
    T0 = torce(Df)
    gs = min((k * T0 for k in (1, -1)), key=lambda g: abs(torce(PO.rot(G, g * prona) @ Df)))
    if ombro:
        Da = PO.rot(U, gs * ombro) @ Da
    ps.orientar(lado + "Arm", Da), ps.orientar(lado + "ForeArm", PO.rot(G, gs * prona) @ Df), ps.orientar(lado + "Hand", Dh)
    q = ps.delta(lado + "ForeArm")[:3, :3].T @ Dh
    return dict(torcao=round(float(torce(PO.rot(G, gs * prona) @ Df)), 1), dobra=round(float(np.degrees(np.arccos(np.clip((q @ x0) @ x0, -1, 1)))), 1), cotovelo=round(float(np.degrees(ang)), 1), falta_mm=round(falta * 1000, 1), cotovelo_em=[round(float(x) * 1000) for x in E])


NA_CORRENTE = {"Index": (18, 34, 18), "Middle": (24, 38, 20), "Ring": (32, 44, 24), "Pinky": (38, 48, 26)}


def dedos(ps, lado, d, polegar=(0, 0)):
    s = PO.LADOS[lado]
    for n, g in d.items():
        for k, x in zip("123", g):
            ps.local(f"{lado}Hand{n}{k}", 0, 0, -s * x)
    ps.local(lado + "HandThumb1", polegar[0], 0, s * polegar[1])


def prumo(ps, o, quanto=1.):
    d = ps.delta(o)[:3, :3] @ np.array([0, 0, -1.])
    e = np.cross(d, [0, 0, -1.])
    n = np.linalg.norm(e)
    if n > 1e-6:
        ps.girar(o, e / n, quanto * np.degrees(np.arctan2(n, -d[2])))


SEGUE = .6


def _arestas(c, k):
    """Arestas entre faces vizinhas da manga e do ombro (costura incluída): (vértices, faces, pares, comprimento)."""
    p = c.pecas
    g = getattr(c, "_dobras", None)
    if g is None or g[0] is not p:
        g = c._dobras = (p, {})
    if k not in g[1]:
        from comum.malha import Malha, juntar
        ms = [Malha(p[n].V, p[n].F, sup="?") for n in ("manga_" + k, "garnacha_ombros")]
        W = np.vstack([p[n].W for n in ("manga_" + k, "garnacha_ombros")])
        m = juntar(ms)
        _, nome = np.unique(np.round(m.V, 5), axis=0, return_inverse=True)
        nome, ar = nome.ravel(), {}
        solta = W[:, c.i("sec_manga_" + k)] + W[:, c.i(("Left" if k == "E" else "Right") + "Arm")] > .05
        for i, f in enumerate(m.F):
            q = [x for x in f if x >= 0]
            if solta[q].any():
                for a, b in zip(q, q[1:] + q[:1]):
                    ar.setdefault((min(nome[a], nome[b]), max(nome[a], nome[b])), []).append((i, a, b))
        ar = [(x[0][0], x[1][0], np.linalg.norm(m.V[x[0][1]] - m.V[x[0][2]])) for x in ar.values() if len(x) == 2]
        m.W = W
        g[1][k] = (m, np.maximum(m.F, 0), np.array([a[:2] for a in ar]), np.array([a[2] for a in ar]))
    return g[1][k]


def _dobra(ps, k):
    """Quanto a manga está vincada (cm de aresta virada sobre si)."""
    m, F, ar, L = _arestas(ps.c, k)
    V = ps.malha(m)
    n = unit(np.cross(V[F[:, 2]] - V[F[:, 0]], V[np.where(m.F[:, 3] >= 0, F[:, 3], F[:, 2])] - V[F[:, 1]]))
    return float((L * np.maximum(0, .2 - (n[ar[:, 0]] * n[ar[:, 1]]).sum(1))).sum() * 100)


def mangas(ps, abre=(0, 0), busca=True):
    """As folhas pendem do braço a prumo, viradas com o peito; quando o braço roda, a folha vira com ele `SEGUE` do que ele virou em
    volta da vertical desde a pose parada, senão torce-se na cava. `busca`: com a manga feita, fica com o giro que menos a vinca.
    `abre`: graus para fora, de cada lado."""
    p = getattr(ps.c, "pecas", None)
    busca = busca and p and p.get("manga_E") is not None and "garnacha_ombros" in p
    rel = {}
    ref = getattr(ps.c, "braco0", None)
    S = ps.delta("Spine2")
    yaw = np.degrees(np.arctan2(S[1, 0] - S[0, 1], S[0, 0] + S[1, 1]))
    for k, lado, s in (("E", "Left", 1), ("D", "Right", -1)):
        o = "sec_manga_" + k
        M_ = ps.rest[o].copy()
        vira = 0.
        if ref:
            d = ps.delta(lado + "Arm")[:3, :3] @ ref[lado]   # para onde olha agora o que na parada olhava para trás
            h = np.hypot(d[0], d[1])
            a = (np.degrees(np.arctan2(-d[0], d[1])) - yaw + 180) % 360 - 180
            vira = float(np.clip(SEGUE * a, -24, 24)) * float(PO.liso(.35, .75, h))
        M_[:3, 3] = (ps.delta(lado + "Arm") @ np.r_[ps.rest[o][:3, 3], 1])[:3]

        def poe(g, t=0.):
            N = M_.copy()
            N[:3, :3] = PO.rot(Z, yaw + g) @ PO.rot(X, t) @ M_[:3, :3]
            ps.matriz(o, N)
        poe(vira)
        if busca and ref:
            ops = []
            for g in sorted({0., vira, *np.arange(-64., 65., 8.)}, key=lambda g: abs(g - vira)):
                for t in (0., 12., 24.):
                    poe(g, t)
                    ops.append((_dobra(ps, k) + .02 * abs(g - vira) + .06 * t, g, t))
            _, vira, t = min(ops)
            poe(vira, t)
            rel[k] = dict(giro=round(float(vira)), atras=t, vinco_cm=round(_dobra(ps, k), 1), antes=round(ops[0][0], 1))
        if abre[s < 0]:
            ps.girar(o, PO.rot(Z, yaw) @ np.array([0, -1., 0]), s * abre[s < 0])
    return rel


def _pes(ps, esq, dir_, fora=(10, 10), calc=(0, 0)):
    z = ps.rest["mixamorig:LeftFoot"][2, 3]
    r = {}
    for lado, (x, y, dz), f, k in (("Left", esq, fora[0], calc[0]), ("Right", dir_, fora[1], calc[1])):
        s, g = PO.LADOS[lado], np.radians(f)
        r["Pe_" + lado] = PO.perna(ps, lado, (x, y, z + dz), f, (s * np.sin(g), -np.cos(g), 0), pe_x=k)
    return r


def _tronco(ps, frente=0., direita=0., cabeca=0.):
    for o, k in (("Spine", .35), ("Spine1", .35), ("Spine2", .30)):
        ps.girar(o, Z, -direita * k), ps.girar(o, X, frente * k)
    ps.girar("Neck", X, -frente * .35 + cabeca * .35), ps.girar("Head", X, -frente * .55 + cabeca * .65)
    ps.girar("Neck", Z, direita * .4), ps.girar("Head", Z, direita * .5)


def fim(c, ps, r, solta=True, chao=None, abre=(0, 0)):
    """Depois do corpo e dos braços: saia, medalha e mangas. `chao`: {osso da saia: graus em X}, à mão, quando ela está no chão."""
    for o, g in (chao or {}).items():
        ps.girar(PE.G_ + o, X, g)
    p = getattr(c, "pecas", None)
    if solta and not chao and p and "garnacha_saia" in p and "_pernas" in p:
        r["barra"] = PO.soltar_saia(ps, [p[k] for k in ("garnacha_saia", "garnacha_fita") if k in p], [p[k] for k in ("_pernas", "sapato_E", "sapato_D") if k in p], EIXOS, folga=.006, voltas=40, alav=.06, teto=TETO, centro=(0, PE.CY))
    r["mangas"] = mangas(ps, abre)
    if solta and p and "manga_E" in p:
        por_fora(ps, p, r)
        r["folhas_recuo"] = atras_do_cotovelo(ps, p)
    if p and "corrente_de_oficio" in p:
        r["medalha"] = medalha(ps, p)
    return ps, r


EIXOS_M = {"sec_manga_E": (.90, .43), "sec_manga_D": (-.90, .43)}


def por_fora(ps, p, r):
    """A folha da manga sai de dentro da saia: gira para fora só o que ela empurra."""
    r["folhas"] = PO.soltar_saia(ps, [p["manga_forro_E"], p["manga_forro_D"]], [p["garnacha_saia"]], EIXOS_M, folga=.006, voltas=30, alav=.16, teto=20, centro=(0, .02))


def atras_do_cotovelo(ps, p, folga=.012, teto=48):
    """O cotovelo nunca sai pelas costas da folha: ela gira para trás, em volta da cava, até passar por ele. Devolve graus por lado."""
    from mathutils import Vector
    from comum.malha import Malha
    S = ps.delta("Spine2")
    yaw = np.degrees(np.arctan2(S[1, 0] - S[0, 1], S[0, 0] + S[1, 1]))
    tras, eixo = PO.rot(Z, yaw) @ Y, PO.rot(Z, yaw) @ X
    saida = {}
    for k in "ED":
        o, g = "sec_manga_" + k, 0.
        m = p["cota_" + k]
        B = ps.malha(m)[abs(m.V[:, 0]) > .40]
        fr = p["manga_forro_" + k]
        solta = fr.filtra((fr.W[:, ps.c.i(o)] > .5)[np.maximum(fr.F, 0)].all(1))
        while g < teto:
            b = Malha(ps.malha(solta), solta.F, sup="?").bvh()
            c_ = ps.cabeca(o)
            falta = 0.
            for v in B:
                h = b.ray_cast(Vector(v + tras * folga), Vector(-tras), .16)      # a folha está à frente deste ponto?
                if h[0] is not None:
                    falta = max(falta, h[3] / max(.08, c_[2] - v[2]))
            if falta < .01:
                break
            d = min(np.degrees(falta) * .7 + .5, teto - g)
            ps.girar(o, eixo, d)
            g += d
        saida[k] = round(float(g), 1)
    return saida


def medalha(ps, p):
    """O arco da frente pende a prumo e pousa no peito: gira no alto até encostar no pano, sem entrar. Devolve graus."""
    from mathutils import Vector
    from comum.malha import Malha, juntar
    m = p["corrente_de_oficio"]
    i = ps.c.i("sec_medalha")
    k = np.where(m.W[:, i] > .9)[0]
    b = juntar([Malha(ps.malha(p[n]), p[n].F, sup="?") for n in ("garnacha_ombros", "garnacha_saia")]).bvh()
    S = ps.delta("Spine2")[:3, :3]
    fr, lado = S @ np.array([0, -1., 0]), S @ X
    baixo = m.V[k, 2] < 1.45

    def entra():
        V = (m.V[k] @ ps.delta("sec_medalha")[:3, :3].T + ps.delta("sec_medalha")[:3, 3])[baixo]
        d = [(np.array(h[0]) - v) @ fr for v, h in ((v, b.ray_cast(Vector(v + fr * .10), Vector(-fr), .22)) for v in V[::3]) if h[0] is not None]
        return max(d) if d else -1.
    g = 0.
    for passo in (8, 4, 2, 1, .5):                           # + = para fora do peito
        while entra() > .0035 and g < 60:
            ps.girar("sec_medalha", lado, -passo)
            g += passo
        while entra() < .0035 and g > -30:
            ps.girar("sec_medalha", lado, passo)
            g -= passo
        if entra() > .0035:
            ps.girar("sec_medalha", lado, -passo)
            g += passo
    return dict(graus=round(g, 1), entra_mm=round(entra() * 1000, 1))


FERRO, D_VARA = np.array([-.420, -.170, 0]), uni(-.08, 0, .997)
PALMA_D = FERRO + D_VARA * 1.150
PALMA_E = np.array([.075, -.262, 1.315])


def corpo_parado(c):
    ps = base(c)
    ps.mover("Hips", np.array([0, .004, -.006]))
    r = _pes(ps, (.130, -.010, 0), (-.130, .004, 0), (12, 14))
    ps.girar("Spine1", X, -1), ps.girar("Spine2", X, -1), ps.girar("Neck", X, 1), ps.girar("Head", X, 1)
    ps.girar("LeftShoulder", Y, 3), ps.girar("RightShoulder", Y, -3)
    return ps, r


def _esquerda(ps, r, alvo=PALMA_E, dz=0.):
    r["Left"] = palma_em(ps, "Left", np.asarray(alvo) + [0, 0, dz], uni(-1, .06, .42), uni(.38, -.12, .92), (1, .25, -.7))
    dedos(ps, "Left", NA_CORRENTE, (6, -6))


def parada(c):
    ps, r = corpo_parado(c)
    r.update(vara(ps, PALMA_D, D_VARA, d_kw=dict(lat=(15, 45), frente=(-20, 30), obliqua=20)))
    _esquerda(ps, r)
    if not hasattr(c, "braco0"):
        S = ps.delta("Spine2")
        t = PO.rot(Z, np.degrees(np.arctan2(S[1, 0] - S[0, 1], S[0, 0] + S[1, 1]))) @ Y
        c.braco0 = {k: ps.delta(k + "Arm")[:3, :3].T @ t for k in ("Left", "Right")}
    return fim(c, ps, r)


def passo(c):
    """`walk-loop`: contato do passo de 440; a vara em pé, com o ferro a 60 do chão."""
    ps = base(c)
    ps.mover("Hips", np.array([0, 0, -.009]))
    r = _pes(ps, (.120, -.215, .010), (-.120, .225, .088), (8, 8), (-10, 26))
    _tronco(ps, 1, 3)
    r.update(vara(ps, PALMA_D + [-.012, .010, .060], D_VARA, d_kw=dict(lat=(15, 45), frente=(-20, 30), obliqua=20)))
    _esquerda(ps, r, dz=-.012)
    return fim(c, ps, r)


def corrida(c):
    """`run-loop`: passo de 680, tronco a prumo, a vara 15 graus para a frente; a esquerda ergue a saia."""
    ps = base(c)
    ps.mover("Hips", np.array([0, 0, -.012]))
    r = _pes(ps, (.110, -.310, .034), (-.110, .335, .150), (6, 6), (-14, 46))
    _tronco(ps, 3, 4)
    r.update(vara(ps, (-.510, -.230, 1.160), uni(-.05, -.26, .964), d_kw=dict(lat=(15, 50), frente=(-10, 40))))
    r["Left"] = palma_em(ps, "Left", (.330, -.250, 1.000), uni(-.10, -.55, -.85), uni(-.6, -.75, .35), (1, .5, -.2))
    dedos(ps, "Left", {k: tuple(x * 1.5 for x in v) for k, v in NA_CORRENTE.items()}, (8, -10))
    return fim(c, ps, r)


def mede(c):
    """`attack`, quadro 13: a vara deita, o ferro para a frente; o tronco abre 30 para a direita."""
    ps = base(c)
    ps.mover("Hips", np.array([0, .040, -.030]))
    r = _pes(ps, (.120, -.080, 0), (-.140, .120, 0), (6, 34))
    _tronco(ps, -2, 30)
    d = uni(-.22, .97, -.08)
    r.update(vara(ps, np.array([-.110, -.720, 1.300]) + d * .900, d, 900., (-1, 0, -.2), 400., sinal=(0, 0)))
    return fim(c, ps, r)


def estocada(c):
    """`attack`, quadro 20: o ferro no peito do outro, a pedra ainda atrás."""
    ps = base(c)
    ps.mover("Hips", np.array([0, -.200, -.060]))
    r = _pes(ps, (.110, -.340, 0), (-.150, .170, .052), (4, 34), (0, 14))
    _tronco(ps, 6, 30)
    ferro, cab = np.array([-.060, -1.000, 1.380]), np.array([-.560, .840, 1.110])
    d = uni(*(cab - ferro))
    r.update(vara(ps, ferro + d * .900, d, 900., (-1, 0, -.2), 400., sinal=(0, 0)))
    return fim(c, ps, r)


def pesa(c):
    """`attack_2`, quadro 20: 45 graus para a direita, a pedra atrás dele a subir na corrente."""
    ps = base(c)
    ps.mover("Hips", np.array([-.020, .010, -.035]))
    ps.girar("Hips", Z, -15)
    r = _pes(ps, (.130, -.080, 0), (-.140, .090, 0), (4, 36))
    _tronco(ps, 0, 30)
    ferro, cab = np.array([.567, -.975, .783]), np.array([-.630, .376, 1.458])
    d = uni(*(cab - ferro))
    r.update(vara(ps, ferro + d * 1.250 + [-.01, -.075, 0], d, 1250., (-.6, -.6, 0), 850., para=uni(-.45, .45, -.62), sinal=(0, 0)))
    return fim(c, ps, r)


def varre(c):
    """`attack_2`, quadro 31: a pedra alinha com a vara, à frente. A haste passa 90 à frente do ponto do design, senão corta a barriga."""
    ps = base(c)
    ps.mover("Hips", np.array([-.030, .020, -.050]))
    ps.girar("Hips", Z, 10)
    r = _pes(ps, (.160, .060, 0), (-.130, -.180, 0), (26, 4))
    _tronco(ps, 5, -20)
    d = uni(-.300, -.900, .309)
    r.update(vara(ps, (.140, -.480, 1.150), d, 1250., (-1, .3, 0), 850., para=uni(-.42, -.88, .10), sinal=(0, 0)))
    return fim(c, ps, r)


def encolhe(c):
    """`hit`: afunda 20 e o peito vira 15; o ferro fica no chão."""
    ps = base(c)
    ps.mover("Hips", np.array([0, .010, -.028]))
    r = _pes(ps, (.130, -.010, 0), (-.130, .004, 0), (12, 14))
    _tronco(ps, 4, 15, 8)
    r.update(vara(ps, FERRO + uni(-.08, .05, .997) * 1.150, uni(-.08, .05, .997), d_kw=dict(lat=(10, 34), frente=(-10, 30))))
    _esquerda(ps, r, PALMA_E + [.045, .010, -.020])
    return fim(c, ps, r)


def alerta(c):
    """`alert`, quadro 13: a vara inclina 30 para o inimigo, a pedra à altura da cara dele; a esquerda fecha-se na medalha."""
    ps, r = corpo_parado(c)
    ps.girar("Neck", Z, 10), ps.girar("Head", Z, 16)
    r.update(vara(ps, (-.450, -.380, 1.350), uni(0, -.5, .866), 1200., d_kw=dict(lat=(5, 60), frente=(10, 80))))
    _esquerda(ps, r, PALMA_E + [-.020, -.012, -.060])
    dedos(ps, "Left", {k: tuple(x * 1.35 for x in v) for k, v in NA_CORRENTE.items()}, (6, -10))
    return fim(c, ps, r)


def ordem(c):
    """`order`, quadro 34: a vara deitada sobre a direita, o ferro a apontar o alvo."""
    ps, r = corpo_parado(c)
    _tronco(ps, 0, -8)
    ps.girar("RightShoulder", Z, 8)
    r.update(vara(ps, (-.300, -.480, 1.330), uni(-.05, 1, -.03), braco=(-1, 0, 0), sinal=(0, 1), d_kw=dict(lat=(-30, 60), frente=(20, 100))))
    _esquerda(ps, r)
    return fim(c, ps, r)


def chamar(c):
    """`call_group`, quadro 20: a balança erguida deitada, de lado a lado, acima da cabeça."""
    ps, r = corpo_parado(c)
    ps.girar("LeftShoulder", Y, -22), ps.girar("RightShoulder", Y, 22)
    r.update(vara(ps, (-.300, -.060, 1.950), uni(-1, 0, 0), 1400., (0, -1, 0), 800., sinal=(0, 0), d_kw=dict(lat=(90, 180), frente=(-180, 180), punho=60), e_kw=dict(lat=(90, 180), frente=(-180, 180), punho=60)))
    return fim(c, ps, r)


def cabeca(c, lado=1):
    """Prova da gola: cabeça a 40 graus para um lado e 25 para baixo."""
    ps, r = corpo_parado(c)
    ps.girar("Neck", Z, 16 * lado), ps.girar("Head", Z, 24 * lado)
    D = ps.delta("Head")[:3, :3]
    ps.girar("Neck", D @ X, 8), ps.girar("Head", D @ X, 13)
    r.update(vara(ps, PALMA_D, D_VARA, d_kw=dict(lat=(15, 45), frente=(-20, 30), obliqua=20)))
    _esquerda(ps, r)
    return fim(c, ps, r)


def erguidos(c):
    """Prova: os dois braços 48 graus acima da T-pose."""
    ps = base(c)
    ps.girar("LeftShoulder", Y, -14), ps.girar("RightShoulder", Y, 14)
    ps.girar("LeftArm", Y, -48), ps.girar("RightArm", Y, 48)
    ps.local("LeftForeArm", 25), ps.local("RightForeArm", 25)
    r = segura(ps)
    return fim(c, ps, r)


AJ = [10, 47, 51]                            # joelhos: calcanhares para dentro, painéis de trás T e TT


def ajoelhado(c):
    """Prova: de joelhos, a vara em pé ao lado."""
    ps = base(c)
    kz = ps.rest["mixamorig:LeftLeg"][2, 3]
    dz = -(kz - .062)
    ps.mover("Hips", np.array([0, 0, dz]))
    ps.girar("Spine", X, 8), ps.girar("Neck", X, 6)
    for lado, s in (("Left", 1), ("Right", -1)):
        ps.girar(lado + "UpLeg", X, -10), ps.girar(lado + "Leg", X, 99), ps.girar(lado + "Foot", X, 82), ps.girar(lado + "UpLeg", Z, AJ[0] * s)
    r = vara(ps, FERRO + [-.03, -.05, 0] + D_VARA * .720, D_VARA, 720., d_kw=dict(lat=(10, 60), frente=(-20, 50)))
    _esquerda(ps, r, PALMA_E + [0, -.055, 0], dz)
    return fim(c, ps, r, chao={"FE": -6, "FD": -6, "F": -5, "FF": 0, "T": AJ[1], "TT": AJ[2]})


def sentado(c):
    """Prova: sentado no chão, pernas quase estendidas."""
    ps = base(c)
    zq = ps.cabeca("Hips")[2]
    ps.mover("Hips", np.array([0, .10, -zq + .135]))
    ps.girar("Spine", X, 12), ps.girar("Spine1", X, 6), ps.girar("Neck", X, 6)
    for lado, s in (("Left", 1), ("Right", -1)):
        ps.girar(lado + "UpLeg", X, -91), ps.girar(lado + "UpLeg", Y, 1 * s), ps.girar(lado + "Leg", X, 4), ps.girar(lado + "Foot", X, 30)
    r = vara(ps, np.array([-.470, -.120, 0]) + D_VARA * .620, D_VARA, 620., d_kw=dict(lat=(10, 70), frente=(-20, 60)))
    _esquerda(ps, r, (.070, -.180, .400))
    return fim(c, ps, r, chao={"FE": -97, "FD": -97, "F": -93, "FF": -3, "T": 62, "TT": 27})


def deitado(c):
    """`death`, quadro 76: sobre o lado direito, meio de costas; a vara caiu à frente dele. O pano assenta na animação."""
    ps = base(c)
    zq = ps.cabeca("Hips")[2]
    r = {}
    for lado, a, j in (("Left", 22, 45), ("Right", 12, 30)):
        ps.girar(lado + "UpLeg", X, -a), ps.girar(lado + "Leg", X, j), ps.girar(lado + "Foot", X, 24)
    _esquerda(ps, r, PALMA_E + [.02, .0, .0])
    dedos(ps, "Right", {k: tuple(x * .8 for x in v) for k, v in NA_CORRENTE.items()}, (4, -4))
    for o, g in (("FE", 12), ("FD", 10), ("F", 4), ("FF", -8), ("T", -6), ("TT", -10)):
        ps.girar(PE.G_ + o, X, -g if o[0] == "F" else g)
    mangas(ps, busca=False)
    ps.girar("Hips", Y, -90), ps.girar("Hips", X, -35)
    ps.girar("Neck", Y, -14), ps.girar("Head", Y, -10)
    ps.mover("Hips", np.array([0, 0, -zq + .205]))
    O = ps.cabeca("RightArm")                                # o braço de baixo fica estendido no chão, para onde a vara caiu
    r["Right"] = palma_em(ps, "Right", (O[0] - .14, O[1] - .46, .034), uni(-.35, -.93, -.05), uni(-.7, .2, .5), (-1, .2, .05))
    mangas(ps, busca=False)
    mt = np.array(PR.matriz((-300, -900, 24), (-.93, -.36, .0), (0, 0, 1)))
    _poe(ps, "sec_arma", mt, c.vara0)
    p1 = (mt @ np.array([0, .150, .780, 1]))[:3]
    A = np.eye(4)                                            # a corrente deitada, a pedra de lado com o fundo raspado à vista
    A[:3, 2] = uni(.55, .60, .75)
    A[:3, 0] = uni(*np.cross([0, 0, 1.], A[:3, 2]))
    A[:3, 1] = np.cross(A[:3, 2], A[:3, 0])
    A[:3, 3] = p1
    _poe(ps, "sec_pedra_1", A, c.pedra0[0])
    B = np.eye(4)
    B[:3, 2] = uni(.45, .85, -.28)
    B[:3, 0] = uni(*np.cross([0, 0, 1.], B[:3, 2]))
    B[:3, 1] = np.cross(B[:3, 2], B[:3, 0])
    B[:3, 3] = (A @ np.array([0, 0, -.131, 1]))[:3]
    B[2, 3] = .100 + .104 * B[2, 2]
    _poe(ps, "sec_pedra_2", B, c.pedra0[1])
    p = getattr(c, "pecas", None)
    if p and "corrente_de_oficio" in p:
        r["medalha"] = medalha(ps, p)
    return ps, r


POSES = {"parada": parada, "passo": passo, "corrida": corrida, "mede": mede, "estocada": estocada, "pesa": pesa, "varre": varre, "encolhe": encolhe, "alerta": alerta, "ordem": ordem, "chamar": chamar, "cabeca": cabeca,
         "cabeca_dir": lambda c: cabeca(c, -1), "erguidos": erguidos, "ajoelhado": ajoelhado, "sentado": sentado, "deitado": deitado}
