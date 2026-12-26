"""
Ações do Livro proibido (Grimório): o livro aberto na mão esquerda, palma para cima, e a direita vazia. O `acoes_novas.py` chama este
ficheiro; refaz-se com o mesmo comando:

    python3 acoes_novas.py <cena.blend> idle_book-loop walk_book-loop run_book-loop dash_book hit_book death_book \
        book_page book_command book_cast drink_book drink_run_book [--saida acoes/venancio_acoes.glb]

COMO SE ESCREVE
- O corpo dos ciclos é o dos *_light-loop; o da `dash_book`, `hit_book` e `death_book` é o de `dash`, `hit` e `death`, osso a osso. Aqui só se dizem os
  braços, as mãos, o terço e o pano sem cajado.
- LIVRO (braço esquerdo), canais `mE`, `mEy`, `mEx`, `pE`: punho, para onde apontam os dedos, para onde olha a palma e o cotovelo, no mundo, medidos
  com o tronco na guarda. `segue` 0..1 = quanto o punho acompanha o peito; `segueR` = quanto o livro se inclina com ele (o resto vai direito).
- MÃO DIREITA, dita pela anatomia, para nenhuma junta sair do que um braço faz: `braco` = (rumo e altura da linha ombro-punho, dobra do cotovelo, giro
  do cotovelo para fora); `palma` = para onde a palma olha (só conta a parte à volta do antebraço); `pulso` = (dobra para a palma, para o polegar);
  `dedos` = (curva dos quatro, do indicador, do polegar, abertura), 0 = esticado, 1 = solto, 3 = punho.
- Emenda: as que não são ciclo saem do quadro 1 do idle_book-loop e voltam a ele (`emenda_livro` = quadros para sair e para voltar).
"""
from __future__ import annotations

import math

AN = None                  # o acoes_novas.py, depois de registar()
P = "mixamorig:"

# mão esquerda por baixo da lombada: dedos abertos e assentes na capa, polegar esticado ao lado (provada em kits/provas/grimorio_pose.json)
DEDOS_LIVRO = {P + "LeftHand" + k: v for k, v in {
    "Index1": (0, -14, -23), "Index2": (0, 0, -7), "Index3": (0, 0, -9), "Middle1": (0, -5, 2), "Middle2": (0, 0, -6), "Middle3": (0, 0, -7),
    "Ring1": (0, 6, 2), "Ring2": (0, 0, -7), "Ring3": (0, 0, -6), "Pinky1": (0, 13, -29), "Pinky2": (0, 0, -7), "Pinky3": (0, 0, -7),
    "Thumb1": (0, 0, 0), "Thumb2": (0, 0, 0), "Thumb3": (0, 0, 0)}.items()}
MANGA = 0.75
LIVRO = dict(mE=(0.379, -0.325, 1.070), mEy=(-0.10, -0.97, 0.20), mEx=(-0.13, 0.20, 0.97), pE=(0.0, 0.40, -1.0))
# direita parada: cotovelo em baixo, antebraço para a frente, a mão aberta a pairar junto da beira da página
DIREITA = dict(braco=(2.0, -44.0, 78.0, 24.0), palma=(0.45, 0.10, -0.90), pulso=(6.0, 0.0), dedos=(1.0, 0.7, 1.0, 0.35))


def dedos_livres(curva, indicador, polegar, abre):
    """Dedos da mão direita vazia: 0 = esticados, 1 = soltos, 3 = fechados."""
    fk = {}
    for d, f, ab in (("Index", indicador, -5.0), ("Middle", curva, -1.0), ("Ring", curva * 1.15, 3.0), ("Pinky", curva * 1.30, 8.0)):
        fk[P + f"RightHand{d}1"] = (0, -ab * abre, min(9.0 * f, 60.0))
        fk[P + f"RightHand{d}2"] = (0, 0, min(5 + 13.0 * f, 80.0))
        fk[P + f"RightHand{d}3"] = (0, 0, min(3 + 8.0 * f, 48.0))
    fk[P + "RightHandThumb1"] = (-6.0 * polegar, 0, -8.0 * polegar)
    fk[P + "RightHandThumb2"] = (0, 0, -9.0 * polegar)
    fk[P + "RightHandThumb3"] = (0, 0, -8.0 * polegar)
    return fk


def mao_do_braco(c, S, H, K, polo, palma, pulso, dedos=None):
    """Mão direita no punho `H`, com o cotovelo em `K`: a palma olha para `palma` (a parte à volta do antebraço) e o punho dobra o pedido, nada mais."""
    from mathutils import Matrix, Vector
    f, p = (H - K).normalized(), Vector(palma)
    p = (p - f * p.dot(f)).normalized()
    fl, dv = math.radians(pulso[0]), math.radians(pulso[1])
    y, p = f * math.cos(fl) + p * math.sin(fl), p * math.cos(fl) - f * math.sin(fl)
    x = -p
    z = x.cross(y)                                   # o lado do polegar
    y, z = y * math.cos(dv) + z * math.sin(dv), z * math.cos(dv) - y * math.sin(dv)
    M = Matrix((x, y, z)).transposed().to_4x4()
    M.translation = H
    c.mao_d, c.polo_d, c.volta = M, polo, (0.0, 0.0)
    if dedos is not None:
        c.fk.update(dedos_livres(*dedos))
    return c


def braco_livre(ator, c, braco, palma, pulso, dedos=None, atras=0.0, alvo=None, polo_alvo=None, k=0.0):
    """Braço direito com a mão vazia. `atras` 0..1: o cotovelo de um braço que vai para trás do corpo aponta para trás, não para baixo.
    `k` 0..1 leva o punho ao ponto `alvo` do mundo, com o cotovelo para `polo_alvo` (a queda)."""
    from mathutils import Matrix, Vector
    az, el, dobra, sw = braco
    L1, L2 = AN.ossos_do_braco(ator)
    S, u = AN.ombro_d(ator, c), AN.rumo(az, el)
    n = math.sqrt(L1 * L1 + L2 * L2 + 2 * L1 * L2 * math.cos(math.radians(max(dobra, 4.0))))
    polo = AN.polo_do_braco(u, sw)
    if atras > 0:
        t = Matrix.Rotation(math.radians(-sw), 3, u) @ Vector((1, 0, 0)).cross(u).normalized()
        polo = polo.lerp(t, atras)
    H = S + u * n
    if k > 0:
        d = Vector(alvo) - S
        d = d * min(1.0, 0.985 * (L1 + L2) / d.length)
        H, polo = H.lerp(S + d, k), polo.lerp(Vector(polo_alvo).normalized(), k)
        d = H - S
        n, u = d.length, d.normalized()
    polo = (polo - u * polo.dot(u)).normalized()
    a = (L1 * L1 - L2 * L2 + n * n) / (2 * n)
    K = S + u * a + polo * math.sqrt(max(L1 * L1 - a * a, 0.0))
    return mao_do_braco(c, S, H, K, polo, palma, pulso, dedos)


def braco_com_livro(ator, c, mE, mEy, mEx, pE, manga=MANGA, punho=None):
    """Braço esquerdo por baixo do livro; o fio do terço pende do punho."""
    from mathutils import Vector
    c.mao_e, c.polo_e = AN.anim.mao_esq(Vector(mE), Vector(mEy), Vector(mEx)), Vector(pE)
    c.fk.update(DEDOS_LIVRO)
    c.terco = (0.0, 0.0)
    c.manga_k, livre = manga, AN.PUNHO_MAX
    AN.PUNHO_MAX = punho or livre
    try:
        AN.braco_do_livro(ator, c, manga)
    finally:
        AN.PUNHO_MAX = livre
    return c


# ==========================================================================
# Ciclos
# ==========================================================================
def ciclo_do_livro(fonte, move):
    """Os quadros de um *_light-loop com os dois braços trocados. `move(f, dx, dz)` diz, na fase `f` do passo, quanto o livro sai do sítio, para onde
    inclina e os quatro canais da direita; (dx, dz) é o balanço da anca nesse quadro."""
    def fn(ator):
        from mathutils import Vector
        velho, inv = AN._curto_do_ciclo, _peito_da_guarda(ator).inverted()
        dx_ = lambda c: c.quadril[0].x - AN.anim.QUADRIL_G.x

        def troca(at, c, f, tronco, *_, **__):
            velho(at, c, f, tronco)
            m = move(f, c.quadril[0].x, c.quadril[0].z - 0.957)
            k, kr = m.get("segue", (0.6, 0.3))       # o livro vai com o peito, mas mais direito do que ele
            D = peito_de(at, c) @ inv
            R, E = D.to_3x3(), Vector(m.get("mE", LIVRO["mE"]))
            v = {n: Vector(LIVRO[n]).lerp(R @ Vector(LIVRO[n]), kr) for n in ("mEy", "mEx", "pE")}
            braco_com_livro(at, c, (E + Vector((0.7 * dx_(c), 0, 0.75 * (c.quadril[0].z - 0.957)))).lerp(D @ E, k) + Vector(m["d"]),
                            v["mEy"] + Vector(m.get("dy", (0, 0, 0))), v["mEx"] + Vector(m.get("dx", (0, 0, 0))), v["pE"])
            braco_livre(at, c, m["braco"], m["palma"], m["pulso"], m["dedos"])
            return c
        AN._curto_do_ciclo = troca
        try:
            return getattr(AN, fonte)(ator)
        finally:
            AN._curto_do_ciclo = velho
    return fn


def _soma(base, *d):
    return tuple(a + b for a, b in zip(base, d))


def _parado(f, dx, dz):
    """O livro pesa: desce devagar com a expiração e, uma vez por volta (f 0,62), ele torna a ajeitá-lo com um puxão curto."""
    o = AN.anim._onda
    r, peso = o(f, (1.0, 1, 0.30)), o(f, (1.0, 1, 0.55))
    cede = AN.anim.Curva([(0.0, -0.45), (0.12, -0.60), (0.55, -1.0), (0.62, 0.75), (0.68, 0.35), (0.85, -0.10), (1.0, -0.45)])(f)
    s = 0.009 * cede + 0.003 * r
    return dict(d=(0, -0.003 * r - 0.004 * cede, s), dy=(0, 0, 0.05 * cede + 0.015 * r), dx=(0.012 * peso, 0, 0),
                braco=_soma(DIREITA["braco"], 1.6 * o(f, (1.0, 1, 0.42)), 1.5 * o(f, (1.0, 1, 0.33)), 1.5 * o(f, (1.0, 1, 0.80)), 1.2 * o(f, (1.0, 1, 0.5))),
                palma=DIREITA["palma"], pulso=(6 + 3.0 * o(f, (1.0, 1, 0.45)), 0.0),
                dedos=_soma(DIREITA["dedos"], 0.18 * o(f, (1.0, 1, 0.52)), 0.14 * o(f, (1.0, 1, 0.44)), 0, 0))


def _andar(f, dx, dz):
    """O livro vai junto do corpo e cai um pouco a seguir a cada passo; a direita balança solta, contra a perna do mesmo lado."""
    o = AN.anim._onda
    fr = o(f, (1.0, 1, 0.56))
    cai = o(f, (1.0, 2, 0.20))
    return dict(mE=(0.385, -0.330, 1.062), segue=(0.8, 0.25), d=(0, -0.008 * o(f, (1.0, 1, 0.07)), 0.011 * cai), dy=(0, 0, 0.045 * o(f, (1.0, 2, 0.26))), dx=(0.02 * o(f, (1.0, 1, 0.1)), 0, 0),
                braco=(24 - 9 * fr, -46 + 9 * fr + 1.5 * cai, 70 + 8 * fr, 38 - 10 * fr), palma=(0.80, 0.10, -0.55),
                pulso=(8 - 5 * o(f, (1.0, 1, 0.66)), 0.0), dedos=(1.25 + 0.15 * fr, 0.9, 1.0, 0.3))


def _correr(f, dx, dz):
    """O livro à frente do ombro esquerdo, fora da boca do capuz do Manto; a direita bombeia curto, de mão aberta."""
    o = AN.anim._onda
    fr = o(f, (1.0, 1, 0.54))
    cai = o(f, (1.0, 2, 0.20))
    return dict(mE=(0.415, -0.360, 1.100), segue=(0.8, 0.2), d=(0, -0.010 * o(f, (1.0, 1, 0.05)), 0.014 * cai), dy=(-0.02, 0, 0.05 * o(f, (1.0, 2, 0.26))), dx=(0.02 * o(f, (1.0, 1, 0.1)), 0, 0),
                braco=(16 - 13 * fr, -42 + 14 * fr + 2 * cai, 88 + 8 * fr, 34 - 10 * fr), palma=(0.88, 0.05, -0.42),
                pulso=(8 - 6 * o(f, (1.0, 1, 0.64)), 0.0), dedos=(1.5, 1.1, 1.0, 0.25))


# ==========================================================================
# O que não é ciclo
# ==========================================================================
def guarda_livro(ator):
    """O quadro 1 do idle_book-loop, em canais."""
    m = _parado(0.0, 0.0, 0.0)
    g = AN.guarda_curta(ator)
    r = {k: g[k] for k in AN.FK_SOMA}
    r.update({k: tuple(g[k]) for k in ("q", "qr", "E", "D")})
    r.update(mE=_soma(LIVRO["mE"], *m["d"]), mEy=_soma(LIVRO["mEy"], *m["dy"]), mEx=_soma(LIVRO["mEx"], *m["dx"]), pE=LIVRO["pE"], segue=1.0, segueR=0.5, punho=28.0, atras=0.0, kD=0.0,
             alvoD=(-0.3, -0.5, 1.0), pD=(-0.5, 0.3, -0.8), braco=m["braco"], palma=m["palma"], pulso=m["pulso"], dedos=m["dedos"], manga=MANGA)
    return r


BRACOS = ("mE", "mEy", "mEx", "pE", "segue", "segueR", "punho", "manga", "braco", "palma", "pulso", "dedos", "atras", "kD", "alvoD", "pD")


def _curvas(g, N, canais, soma=()):
    ch = {}
    for k, v1 in g.items():
        ks = list(canais.pop(k, None) or [])
        if k in soma:
            ks = [(q, _soma(v, *v1)) for q, v in ks]
        if not ks or ks[0][0] > 1:
            ks = [(1, v1)] + ks
        if ks[-1][0] < N + 1:
            ks.append((N + 1, v1))
        ch[k] = [(q, tuple(v) if isinstance(v, (tuple, list)) else v) for q, v in ks]
    assert not canais, canais
    return {k: AN.anim.Curva(v) for k, v in ch.items()}


def peito_de(ator, c):
    d = AN.anim.Quadro()
    d.fk, d.quadril = c.fk, c.quadril
    return ator.esq.mundo(ator.resolver(d))[P + "Spine2"].copy()


def poe_bracos(ator, quadros, f, base):
    """Troca os dois braços de `quadros` pelos das curvas `f`. `base` = o peito na guarda do livro."""
    from mathutils import Vector
    inv = base.inverted()
    for i, c in enumerate(quadros):
        q = i + 1
        mE, mEy, mEx, pE = (Vector(f[k](q)) for k in ("mE", "mEy", "mEx", "pE"))
        D, k, kr = peito_de(ator, c) @ inv, f["segue"](q), f["segueR"](q)
        R = D.to_3x3()
        mE, pE = mE.lerp(D @ mE, k), pE.lerp(R @ pE, k)
        mEy, mEx = (v.lerp(R @ v, kr) for v in (mEy, mEx))
        braco_com_livro(ator, c, mE, mEy, mEx, pE, f["manga"](q), f["punho"](q))
        braco_livre(ator, c, f["braco"](q), f["palma"](q), f["pulso"](q), f["dedos"](q),
                    max(0.0, min(1.0, f["atras"](q))), f["alvoD"](q), f["pD"](q), max(0.0, min(1.0, f["kD"](q))))
    return quadros


def _peito_da_guarda(ator):
    g = guarda_livro(ator)
    c = AN.anim.quadro_guarda(ator)
    c.fk = AN.anim._fk(AN.anim.GUARDA, {k: g[k] for k in AN.FK_SOMA}, ator)
    return peito_de(ator, c)


def montar_livro(ator, N, **canais):
    """Gesto de pé: sai da guarda do livro e volta. O tronco soma-se à guarda; quadril e pés dizem-se como no `montar` do acoes_novas.py."""
    g = guarda_livro(ator)
    f = _curvas(g, N, canais, AN.FK_SOMA)
    quadros = AN.anim.canais(ator, N, **{k: [(q, f[k](q)) for q in range(1, N + 2)] for k in (*AN.FK_SOMA, "q", "qr", "E", "D")})
    return poe_bracos(ator, quadros, f, _peito_da_guarda(ator))


def com_o_corpo_de(ator, quadros, **canais):
    """Os braços do livro no corpo já feito de outra ação."""
    g = {k: v for k, v in guarda_livro(ator).items() if k in BRACOS}
    f = _curvas(g, len(quadros) - 1, canais)
    for c in quadros:
        c.fk = {k: v for k, v in c.fk.items() if "Hand" not in k}
        c.manga = 0.0
    return poe_bracos(ator, quadros, f, _peito_da_guarda(ator))


# --------------------------------------------------------------------------
# Os três gestos. De longe distinguem-se pelo braço direito: `book_page` curto, em frente; `book_command` horizontal, de fora para a frente;
# `book_cast` vertical, de cima para baixo.
# --------------------------------------------------------------------------
def pagina(ator, N=27):
    """book_page (0,35 s): a mão passa rente à página, da dobra para fora, e no mesmo gesto aponta em frente. Só o ombro ajuda; aos 0,60 s já está quase
    na guarda, para repetir."""
    ef = AN.seg(0.35)
    return montar_livro(
        ator, N,
        Spine=[(5, (0, 2.5, 0)), (ef, (0.5, 2.5, 0)), (14, (0.5, 2.5, 0)), (20, (0, 0, 0))],
        Spine1=[(5, (0.5, 3, 0)), (ef, (0.5, 3, 0)), (14, (0.5, 3, 0)), (20.5, (0, 0, 0))],
        Spine2=[(5, (0.5, 3, 0)), (ef, (0, 3, 0)), (14.2, (0, 3, 0)), (21, (0, 0, 0))],
        Neck=[(4.6, (2, 1, 0)), (ef, (-1, -3, 0)), (14, (-1, -3, 0)), (21, (0, 0, 0))],
        Head=[(4.8, (6, 5, 0)), (ef - 0.6, (-4, -6, 0)), (14, (-4, -6, 0)), (21, (0, 0, 0))],
        RightShoulder=[(4.8, (4, 0, -3)), (ef, (5, 0, -7)), (14, (5, 0, -7)), (20, (0, 0, 0))],
        braco=[(3.3, (-14, -16, 64, 34)), (4.9, (-37, -11, 50, 42)), (8, (-10, -12, 66, 34)), (ef, (14, 17, 24, 18)), (12.8, (16, 18, 20, 18)), (14.6, (15, 16, 24, 18)), (19, (7, -31, 66, 24))],
        palma=[(4.9, (0.20, 0.0, -1.0)), (8, (0.35, 0.1, -0.95)), (ef, (0.55, 0, -0.85)), (14.6, (0.55, 0, -0.85))],
        pulso=[(4.6, (10, 0)), (8, (16, -4)), (ef, (0, 0)), (12.6, (-3, 0)), (15, (2, 0))],
        dedos=[(4.6, (0.5, 0.4, 0.8, 0.5)), (8, (1.0, 0.8, 1.0, 0.3)), (ef, (2.0, 0.0, 1.3, 0.2)), (14.6, (2.0, 0.0, 1.3, 0.2))],
        mE=[(5, (0.335, -0.322, 1.058)), (8, (0.345, -0.322, 1.062)), (ef + 0.6, (0.376, -0.330, 1.094)), (15, (0.378, -0.328, 1.088)), (20, (0.379, -0.326, 1.069))],
    )


def ordem_do_livro(ator, N=33):
    """book_command (0,35 s): o braço abre-se todo para o lado, à altura do ombro, e varre a direito para a frente, a mandar os lacaios; o livro sobe
    um palmo na outra mão, como quem lhes mostra os nomes."""
    from mathutils import Vector
    ef, Q = AN.seg(0.35), AN.anim.QUADRIL_G
    d = lambda x, y, z: tuple(Q + Vector((x, y, z)))
    return montar_livro(
        ator, N,
        q=[(6, d(-0.022, 0.012, -0.012)), (ef + 0.5, d(0.018, -0.030, -0.016)), (17, d(0.016, -0.026, -0.014)), (26, d(0, 0, 0))],
        qr=[(6, (0, 0, -7)), (ef + 0.4, (1, 0, 7)), (17, (1, 0, 6)), (26, (0, 0, 0))],
        Spine=[(6.2, (-1, -5, 0)), (ef + 0.6, (2, 5, 0)), (17, (1.5, 5, 0)), (26, (0, 0, 0))],
        Spine1=[(6.4, (-2, -6, 0)), (ef + 0.9, (1, 6, 0)), (17.4, (1, 5.5, 0)), (27, (0, 0, 0))],
        Spine2=[(6.6, (-2, -4, 0)), (ef + 1.2, (-1, 5, 0)), (17.8, (-1, 4.5, 0)), (28, (0, 0, 0))],
        Neck=[(6.4, (-1, 5, 0)), (ef, (-2, -5, 0)), (18, (-2, -5, 0)), (27, (0, 0, 0))],
        Head=[(6.6, (-2, 8, 0)), (ef, (-6, -9, 0)), (18, (-6, -9, 0)), (27.5, (0, 0, 0))],
        RightShoulder=[(6.4, (-6, 0, -8)), (ef, (3, 0, -10)), (17, (5, 0, -9)), (25, (0, 0, 0))],
        LeftShoulder=[(6, (0, 0, 2)), (12.5, (2, 0, 8)), (17, (2, 0, 7)), (25, (0, 0, 0))],
        braco=[(3, (26, -36, 70, 34)), (6.4, (84, -8, 24, 30)), (7.4, (86, -6, 22, 30)), (ef, (18, -3, 20, 26)), (13.2, (-8, -4, 18, 24)), (17, (-9, -7, 22, 24)), (22.5, (0, -32, 58, 24)), (28, DIREITA["braco"])],
        palma=[(3, (0.5, -0.2, -0.8)), (6.4, (0.15, -0.75, -0.65)), (ef, (0.65, -0.15, -0.75)), (17, (0.65, 0, -0.75)), (26, DIREITA["palma"])],
        pulso=[(6.4, (-12, 0)), (9, (-20, 0)), (ef + 0.6, (6, 0)), (13.6, (12, 0)), (17.5, (2, 0)), (26, (6, 0))],
        dedos=[(6, (0.2, 0.2, 0.4, 0.8)), (17, (0.3, 0.2, 0.4, 0.7)), (25, DIREITA["dedos"])],
        mE=[(3.6, (0.378, -0.322, 1.055)), (ef + 0.4, (0.400, -0.375, 1.265)), (14, (0.402, -0.375, 1.275)), (17.5, (0.400, -0.372, 1.262)), (25, (0.380, -0.325, 1.066)), (30, LIVRO["mE"])],
        mEy=[(4, (-0.10, -0.97, 0.16)), (ef, (-0.10, -0.97, 0.26)), (17.5, (-0.10, -0.97, 0.24)), (26, LIVRO["mEy"])],
    )


def conjura(ator, N=33):
    """book_cast (0,45 s): a mão toca a página, sobe a direito com o que lá apanhou, para um instante no alto, e empurra-o para a frente e para baixo de
    palma aberta, com o peso do tronco. O livro cede quando a mão empurra."""
    from mathutils import Vector
    ef, Q = AN.seg(0.45), AN.anim.QUADRIL_G
    d = lambda x, y, z: tuple(Q + Vector((x, y, z)))
    return montar_livro(
        ator, N,
        q=[(4, d(0.004, 0.004, -0.010)), (8.4, d(-0.004, 0.026, 0.0)), (11, d(-0.004, 0.030, 0.0)), (ef + 0.4, d(0.010, -0.050, -0.030)), (18, d(0.010, -0.050, -0.030)), (27, d(0, 0, 0))],
        qr=[(8.4, (-2, 0, -4)), (11, (-2, 0, -5)), (ef + 0.3, (4, 0, 5)), (18, (4, 0, 5)), (27, (0, 0, 0))],
        Spine=[(4, (3, 2, 0)), (8.6, (-4, -3, 0)), (11.2, (-5, -3, 0)), (ef + 0.4, (8, 4, 0)), (18, (7, 4, 0)), (26, (0, 0, 0))],
        Spine1=[(4.2, (3, 2, 0)), (8.8, (-4, -3, 0)), (11.4, (-5, -3, 0)), (ef + 0.7, (7, 4, 0)), (18.4, (6, 4, 0)), (27, (0, 0, 0))],
        Spine2=[(4.4, (2, 1, 0)), (9, (-3, -2, 0)), (11.6, (-4, -2, 0)), (ef + 1, (4, 4, 0)), (18.8, (3, 4, 0)), (28, (0, 0, 0))],
        Neck=[(4, (3, 1, 0)), (8.6, (-3, 0, 0)), (11.5, (-3, 1, 0)), (ef + 0.5, (-5, -4, 0)), (18.5, (-4, -4, 0)), (27, (0, 0, 0))],
        Head=[(4, (6, 5, 0)), (8.8, (-6, -3, 0)), (11.6, (-6, 0, 0)), (ef + 0.4, (-9, -6, 0)), (18.5, (-8, -6, 0)), (27.5, (0, 0, 0))],
        RightShoulder=[(4, (4, 0, -2)), (8.4, (-2, 0, -14)), (11.2, (-3, 0, -15)), (ef, (6, 0, -5)), (18, (6, 0, -4)), (26, (0, 0, 0))],
        braco=[(4, (-22, -18, 66, 36)), (8.2, (30, 46, 52, 22)), (11.2, (32, 49, 54, 22)), (13, (13, 16, 44, 22)), (ef, (3, -18, 17, 22)), (15.4, (3, -24, 15, 22)), (18, (3, -25, 21, 22)), (22.5, (3, -36, 62, 24))],
        palma=[(4, (0.2, 0.0, -1.0)), (8, (0.20, -0.95, 0.10)), (11.2, (0.10, -1.0, 0.0)), (ef, (0.15, -0.5, -0.9)), (18, (0.15, -0.4, -0.9)), (25, DIREITA["palma"])],
        pulso=[(4, (12, 0)), (8.2, (-14, 0)), (11.2, (-24, 0)), (ef, (-46, 0)), (18, (-42, 0)), (23, (0, 0))],
        dedos=[(4, (0.8, 0.6, 0.9, 0.3)), (8, (1.3, 1.0, 0.9, 0.8)), (11.2, (1.5, 1.2, 0.8, 0.9)), (ef, (0.2, 0.2, 0.3, 0.9)), (18, (0.4, 0.3, 0.5, 0.8)), (25, DIREITA["dedos"])],
        segueR=[(8, 0.4), (ef, 0.15), (18, 0.15), (27, 0.5)], punho=[(11, 28.0), (ef, 30.0), (19, 30.0), (26, 28.0)],
        mE=[(4, (0.362, -0.318, 1.066)), (8.6, (0.382, -0.325, 1.115)), (11.2, (0.384, -0.325, 1.120)), (ef + 0.6, (0.405, -0.345, 1.105)), (18, (0.402, -0.345, 1.105)), (25, LIVRO["mE"])],
        mEy=[(8.6, (-0.10, -0.97, 0.30)), (11.2, (-0.10, -0.97, 0.32)), (ef + 0.6, (-0.10, -0.97, 0.18)), (18, (-0.10, -0.97, 0.18)), (26, LIVRO["mEy"])],
    )


# --------------------------------------------------------------------------
# O corpo de `dash`, `hit` e `death`, com outros braços
# --------------------------------------------------------------------------
def deslize_do_livro(ator):
    """dash_book: o livro sobe à altura do ombro, para o lado, como uma bandeja que não se entorna; a direita vai de rasto, aberta."""
    quadros = AN.feita(ator, "dash")
    for c in quadros:
        c.polo_d = None
    return com_o_corpo_de(
        ator, [_copia(c) for c in quadros],
        segue=[(1, 1.0), (27, 1.0)], segueR=[(1, 0.5), (4, 0.15), (13, 0.15), (19, 0.5)],
        pE=[(3.2, (0.2, 0.35, -1.0)), (6.5, (0.40, 0.30, -0.95)), (12.6, (0.40, 0.30, -0.95)), (16, (0.2, 0.4, -1.0)), (20, LIVRO["pE"])],
        mEx=[(4, (-0.30, 0.20, 0.93)), (13, (-0.36, 0.20, 0.91)), (18, LIVRO["mEx"])],
        mE=[(3.0, (0.420, -0.366, 1.200)), (6, (0.430, -0.435, 1.360)), (12.4, (0.430, -0.435, 1.355)), (15.4, (0.420, -0.366, 1.190)), (18.5, (0.380, -0.320, 1.060)), (23, LIVRO["mE"])],
        braco=[(2.4, (40, -40, 70, 36)), (4.6, (88, -52, 40, 24)), (7.4, (138, -30, 26, 20)), (12.4, (138, -32, 26, 20)), (15.4, (72, -48, 52, 30)), (18.6, (26, -38, 76, 34)), (22, DIREITA["braco"])],
        atras=[(2, 0.0), (4.6, 1.0), (13.4, 1.0), (17, 0.0)],
        palma=[(4.6, (0.9, 0.2, 0.2)), (7.4, (0.8, 0.1, 0.5)), (12.4, (0.8, 0.1, 0.5)), (16, (0.8, 0.1, -0.5)), (22, DIREITA["palma"])],
        pulso=[(5, (-8, 0)), (8, (4, 0)), (12.4, (6, 0)), (16, (14, 0)), (22, (6, 0))],
        dedos=[(5, (0.8, 0.5, 0.8, 0.5)), (13, (0.8, 0.5, 0.8, 0.5)), (21, DIREITA["dedos"])],
    )


def dano_do_livro(ator):
    """hit_book: o golpe atira o livro para cima e para fora; o peso dele cai quando o tronco dobra, e a direita abre-se e vem proteger a página."""
    return com_o_corpo_de(
        ator, AN.anim.dano(ator),
        segue=[(1, 1.0), (19, 1.0)], segueR=[(1, 0.5), (4, 0.2), (10, 0.2), (18, 0.5)], punho=[(3, 30.0), (6, 31.0), (9, 31.0), (15, 28.0)],
        mE=[(2.8, (0.395, -0.322, 1.105)), (4.6, (0.408, -0.350, 1.120)), (7.6, (0.402, -0.360, 1.110)), (11, (0.388, -0.340, 1.090)), (14.5, (0.378, -0.318, 1.066)), (18, LIVRO["mE"])],
        mEx=[(3, (-0.10, 0.12, 0.98)), (5, (-0.30, 0.24, 0.93)), (8, (-0.28, 0.16, 0.95)), (13, LIVRO["mEx"])],
        braco=[(2.8, (30, -34, 48, 32)), (4.6, (22, -36, 62, 32)), (7.6, (-6, -39, 92, 34)), (10.5, (-4, -42, 90, 32)), (17, DIREITA["braco"])],
        palma=[(3, (0.3, -0.5, -0.7)), (7.6, (0.75, 0.2, -0.6)), (16, DIREITA["palma"])],
        pulso=[(3, (-16, 0)), (7.6, (10, 0)), (16, (6, 0))],
        dedos=[(2.8, (0.1, 0.1, 0.2, 1.0)), (7.6, (1.4, 1.1, 1.0, 0.3)), (16, DIREITA["dedos"])],
    )


def morte_do_livro(ator):
    """death_book: a direita agarra o peito; o livro desce com o braço que já não o aguenta, pousa-lhe diante dos joelhos, e quando ele tomba vai à frente
    do ombro e acaba deitado no chão, aberto, com a mão por baixo."""
    return com_o_corpo_de(
        ator, AN.anim.morte(ator),
        segue=[(1, 1.0), (30, 1.0), (42, 0.0), (101, 0.0)], segueR=[(1, 0.5), (4, 0.2), (30, 0.1), (42, 0.0), (101, 0.0)],
        manga=[(3, 0.9), (30, 0.9), (44, 0.75)],
        mE=[(3, (0.402, -0.350, 1.135)), (7, (0.408, -0.362, 1.150)), (16, (0.392, -0.345, 1.075)), (31, (0.392, -0.350, 1.050)), (35, (0.400, -0.400, 0.940)),
            (42, (0.375, -0.460, 0.675)), (47, (0.420, -0.500, 0.612)), (56, (0.390, -0.470, 0.615)), (66, (0.410, -0.460, 0.600)), (71, (0.500, -0.500, 0.570)),
            (75, (0.590, -0.620, 0.430)), (78, (0.625, -0.760, 0.270)), (80.6, (0.620, -0.800, 0.160)), (82.6, (0.620, -0.800, 0.165)), (85, (0.620, -0.800, 0.153)), (101, (0.620, -0.800, 0.153))],
        mEy=[(8, (-0.10, -0.97, 0.16)), (30, (-0.08, -0.98, 0.10)), (44, (0.05, -0.98, 0.0)), (66, (0.10, -0.98, -0.05)), (75, (0.45, -0.88, -0.08)), (80.5, (0.71, -0.71, 0.0)), (101, (0.71, -0.71, 0.0))],
        mEx=[(8, (-0.06, 0.12, 0.98)), (44, (0.0, 0.05, 1.0)), (65, (-0.05, 0.05, 1.0)), (71, (-0.62, 0.0, 0.78)), (75, (-0.98, 0.0, 0.10)), (77.6, (-0.62, 0.0, -0.78)), (79.8, (0.0, 0.0, -1.0)), (82.4, (0.02, 0.02, -1.0)), (85, (0.0, 0.0, -1.0)), (101, (0.0, 0.0, -1.0))],
        punho=[(3, 30.0), (7, 32.0), (34, 34.0), (60, 32.0), (76, 45.0), (101, 45.0)],
        pE=[(30, LIVRO["pE"]), (46, (0.15, 0.5, -0.95)), (62, (0.2, 0.5, -0.9)), (70, (0.7, 0.5, -0.6)), (78, (0.7, 0.7, 0.0)), (81, (0.7, 0.7, 0.15)), (101, (0.7, 0.7, 0.15))],
        braco=[(3, (30, -34, 46, 32)), (8, (-12, -39, 100, 38)), (30, (-14, -36, 101, 38)), (37, (-10, -36, 95, 40)), (47, (-6, -48, 96, 40)), (58, (6, -48, 86, 40)), (68, (24, -46, 70, 40)), (101, (0, -30, 40, 30))],
        kD=[(66, 0.0), (77, 1.0), (101, 1.0)],
        alvoD=[(1, (-0.300, -0.700, 0.300)), (70, (-0.300, -0.700, 0.350)), (77, (-0.320, -0.860, 0.100)), (82, (-0.330, -0.930, 0.045)), (101, (-0.330, -0.930, 0.040))],
        pD=[(1, (-0.8, 0.4, 0.2)), (101, (-0.8, 0.5, 0.3))],
        palma=[(3, (0.3, -0.5, -0.7)), (8, (0.35, 0.9, 0.0)), (50, (0.35, 0.9, 0.0)), (66, (0.5, 0.2, -0.8)), (78, (0.0, 0.0, -1.0)), (101, (0.0, 0.0, -1.0))],
        pulso=[(3, (-16, 0)), (8, (14, 0)), (50, (14, 0)), (66, (10, 0)), (76, (-30, 0)), (83, (0, 0)), (101, (4, 0))],
        dedos=[(3, (0.1, 0.1, 0.2, 1.0)), (8, (1.9, 1.6, 1.0, 0.2)), (50, (1.9, 1.6, 1.0, 0.2)), (66, (1.2, 0.9, 0.8, 0.4)), (78, (0.2, 0.2, 0.3, 0.8)), (88, (0.8, 0.6, 0.6, 0.5)), (101, (0.9, 0.7, 0.6, 0.5))],
    )


# --------------------------------------------------------------------------
# Beber com a direita (parciais)
# --------------------------------------------------------------------------
BEBE = ("RightShoulder", "Neck")
FRASCO = (-0.066, 0.085, 0.0)                        # meio do bojo na mão direita: o espelho do da `drink`; a boca do vidro aponta para +Z


def frasco_na_boca(W, vira=0.0):
    """O espelho do frasco_na_boca do acoes_novas.py."""
    from mathutils import Matrix, Vector
    H = W[P + "Head"]
    R, t = H.to_3x3(), math.radians(8 + vira)
    fundo = Vector((0, math.sin(t), math.cos(t)))
    a, y = -fundo, Vector((0.42, 0.90, 0.0))
    y = (y - a * y.dot(a)).normalized()
    x = y.cross(a)
    pulso = Vector((0.0, 0.012, 0.142)) + fundo * (AN.FRASCO_BOCA + 0.012) - x * FRASCO[0] - y * FRASCO[1]
    M = (R @ Matrix((x, y, a)).transposed()).to_4x4()
    M.translation = H @ pulso
    return M


def beber_com_a_direita(ciclo, fase, move, sobre):
    """drink_book e drink_run_book (0,25 s): a direita vai ao cinto, sobe por fora do livro e vira o frasco na boca, com o cotovelo aberto para o lado
    e a cabeça para trás. O livro não se mexe."""
    def fn(ator, N=18):
        from mathutils import Vector
        ef, m = AN.seg(0.25), move(fase, 0.0, 0.0)
        c0, e0 = getattr(AN, ciclo)(ator)[0], AN.feita(ator, sobre)[0]
        g = {k: v for k, v in guarda_livro(ator).items() if k in BRACOS}
        g.update({k: m[k] for k in ("braco", "palma", "pulso", "dedos")}, Neck=(0, 0, 0), Head=(0, 0, 0), RightShoulder=(0, 0, 0))
        pega = (3.0, 2.6, 0.6, 0.0)
        f = _curvas(g, N, dict(
            Neck=[(3, (3, 0, 0)), (ef, (-16, 0, 0)), (11, (-20, 0, 0)), (12.6, (-20, 0, 0)), (17, (1, 0, 0))],
            Head=[(3.4, (6, -2, 0)), (ef, (-30, 0, 0)), (11, (-36, 0, 0)), (12.8, (-35, 0, 0)), (17.4, (2, 0, 0))],
            RightShoulder=[(3, (0, 0, 2)), (ef, (4, 0, -8)), (12.6, (4, 0, -9)), (17, (0, 0, 0))],
            braco=[(2.6, (20, -47, 88, 32)), (5.0, (30, -24, 90, 38)), (ef, (10, 0, 110, 50)), (13, (10, 0, 110, 50)), (15.6, (28, -26, 84, 38)), (17.4, (10, -48, 78, 26))],
            palma=[(2.6, (0.9, 0.1, -0.2)), (5.0, (0.8, 0.5, 0.0)), (13, (0.8, 0.5, 0.0)), (16, (0.8, 0.2, -0.4))],
            pulso=[(3, (8, 0)), (13, (8, 0))],
            dedos=[(1.4, (0.5, 0.4, 0.2, 0.4)), (3.0, pega), (15.2, pega), (16.6, (0.8, 0.6, 0.6, 0.3))]), ())
        k = AN.anim.Curva([(1, 0.0), (3.2, 0.0), (8.2, 1.0), (12.4, 1.0), (16.6, 0.0), (N + 1, 0.0)])
        vira = AN.anim.Curva([(1, 0.0), (7.5, 0.0), (11, 8.0), (12.6, 8.0), (15, 0.0), (N + 1, 0.0)])
        out = []
        for q in range(1, N + 2):
            c = _copia(c0)
            for o in ("Neck", "Head", "RightShoulder"):
                c.fk[P + o] = _soma(c.fk[P + o], *f[o](q))
            out.append(c)
        poe_bracos(ator, out, f, _peito_da_guarda(ator))
        for q, c in enumerate(out, 1):
            c.mao_e, c.polo_e, c.manga = e0.mao_e, e0.polo_e, e0.manga
            c.fk.update({o: v for o, v in e0.fk.items() if "Left" in o})
            w = max(0.0, min(1.0, k(q)))
            if w > 0:
                M = frasco_na_boca(ator.esq.mundo(ator.resolver(c)), vira(q))
                R = c.mao_d.to_quaternion().slerp(M.to_quaternion(), w).to_matrix().to_4x4()
                R.translation = c.mao_d.translation.lerp(M.translation, w)
                c.mao_d, c.polo_d = R, c.polo_d.lerp(Vector((-0.45, 0.0, -1.0)).normalized(), w)
        return out
    return fn


def _copia(c):
    import copy
    n = copy.copy(c)
    n.fk, n.pes = dict(c.fk), dict(c.pes)
    return n


def _como(nome, **kw):
    """A ficha de uma ação do acoes_novas.py, sem cajado e com o que muda."""
    v = {k: x for k, x in AN.NOVAS[nome].items() if k not in ("emenda", "cabeca", "vem", "gume")}
    return dict(v, curta=True, **kw)


def fichas():
    firme = dict(k=260.0, c=30.0)
    de_pe = dict(curta=True, pano={}, terco=firme)
    return {
        "idle_book-loop": dict(fn=ciclo_do_livro("parado_curto", _parado), curta=True, ciclo=True, vel=0.0, como="idle-loop", pano={}),
        "walk_book-loop": dict(fn=ciclo_do_livro("andar_curto", _andar), curta=True, ciclo=True, vel=0.60, como="walk-loop", pano={}, terco=dict(k=120.0, c=18.0)),
        "run_book-loop": dict(fn=ciclo_do_livro("correr_curto", _correr), curta=True, ciclo=True, vel=2.40, como="run-loop", pano={}, terco=firme),
        "dash_book": _como("dash", fn=deslize_do_livro, emenda_livro=(2, 7)),
        "hit_book": dict(de_pe, fn=dano_do_livro, emenda_livro=(1, 7)),
        "death_book": dict(de_pe, fn=morte_do_livro, emenda_livro=(2, 0), no_lugar_de="death", na_capa=(70, 77)),
        "book_page": dict(de_pe, fn=pagina, efeito=0.35, ponto="mao_direita", cancela=0.60, emenda_livro=(1, 5)),
        "book_command": dict(de_pe, fn=ordem_do_livro, efeito=0.35, ponto="mao_direita", cancela=0.60, emenda_livro=(1, 6)),
        "book_cast": dict(de_pe, fn=conjura, efeito=0.45, ponto="mao_direita", cancela=0.70, emenda_livro=(1, 6)),
        "drink_book": dict(fn=beber_com_a_direita("parado_curto", 0.0, _parado, "idle_book-loop"), mascara=BEBE, sobre="idle_book-loop", efeito=0.25, ponto="boca", cancela=0.40, pano={}),
        "drink_run_book": dict(fn=beber_com_a_direita("correr_curto", 13 / 20, _correr, "run_book-loop"), mascara=BEBE, sobre="run_book-loop", efeito=0.25, ponto="boca", cancela=0.40, pano={}),
    }


def sem_torcer_o_fio(ator, basis_q):
    """Com a palma para cima, a posição de descanso do fio aponta quase para cima e o caminho mais curto até ao prumo salta de lado: o fio dava meia
    volta sobre si num quadro. Aqui o giro dele sai da direção dos dedos, que é sempre quase horizontal."""
    from mathutils import Matrix
    esq, o, m = ator.esq, "sec_rosario_1", P + "LeftHand"

    def lado(y, dedos):
        return (dedos - y * dedos.dot(y)).normalized()
    R0, D0 = esq.rest[o].to_3x3(), esq.rest[m].to_3x3().col[1]
    u, y0 = lado(R0.col[1].normalized(), D0), R0.col[1].normalized()
    x0 = R0.col[0].normalized()
    ang = math.atan2(u.cross(x0).dot(y0), u.dot(x0))
    for b in basis_q:
        W = esq.mundo(b)
        y = W[o].to_3x3().col[1].normalized()
        u = lado(y, W[m].to_3x3().col[1])
        x = Matrix.Rotation(ang, 3, y) @ u
        M = Matrix((x, y, x.cross(y))).transposed()
        L = (W[o].to_3x3().normalized().inverted() @ M).to_4x4()
        b[o] = b[o] @ L
    return basis_q


def terco_na_capa(ator, basis_q, de, ate, dire=(0.03, 0.13, -0.30)):
    """death_book: ao virar o livro, o fio que pende do punho encosta à capa (do lado do mínimo) e fica deitado nela, em vez de espetado no ar.
    `dire` é a direção dele no osso da mão."""
    from mathutils import Vector
    esq, o, m = ator.esq, "sec_rosario_1", P + "LeftHand"
    for i, b in enumerate(basis_q):
        w = max(0.0, min(1.0, (i + 1 - de) / (ate - de)))
        w = w * w * (3 - 2 * w)
        if w <= 0:
            continue
        W = esq.mundo(b)
        R = W[o].to_3x3().normalized()
        y = R.col[1].lerp((W[m].to_3x3() @ Vector(dire)).normalized(), w).normalized()
        q = R.col[1].rotation_difference(y).to_matrix()
        b[o] = b[o] @ (R.inverted() @ q @ R).to_4x4()
    return basis_q


def registar(an):
    """Junta estas ações às do acoes_novas.py e ensina-lhe a emenda com o idle_book-loop."""
    global AN
    AN = an
    NOSSAS = fichas()
    an.NOVAS.update(NOSSAS)
    abrir = an.abrir

    def abrir_com_livro(cena):
        ator = abrir(cena)
        anim = an.anim
        resolver, terco, vara = anim.resolver_acao, anim.terco_pendente, anim.cajado_no_pano
        agora = [None]

        def fio(at, b, ciclo, **kw):                 # nos ciclos o acoes_novas.py não muda a mola do terço; aqui sim
            v = NOSSAS.get(agora[0], {})
            b = terco(at, b, ciclo, **(dict(kw, **v.get("terco", {})) if ciclo and v.get("ciclo") else kw))
            if v.get("na_capa"):
                b = terco_na_capa(at, b, *v["na_capa"])
            return sem_torcer_o_fio(at, b) if v else b
        anim.terco_pendente = fio
        anim.cajado_no_pano = lambda at, caido=None: None if agora[0] in NOSSAS else vara(at, caido)

        def resolver_acao(at, nome):
            if nome not in NOSSAS:
                return resolver(at, nome)
            v = NOSSAS[nome]
            if "emenda_livro" not in v:
                if "sobre" in v:
                    an.pronta(at, v["sobre"]) if v["sobre"] in an.PRONTAS else anim.resolver_acao(at, v["sobre"])
                agora[0] = nome
                b = resolver(at, nome)
                agora[0] = None
                return b
            pronto = an.PRONTAS.get("idle_book-loop") or anim.resolver_acao(at, "idle_book-loop")
            agora[0] = nome
            outra = v.get("no_lugar_de")
            if outra:                                # pano e pendentes afinados para essa ação, pelo nome dela
                guarda = anim.ACOES[outra]
                anim.ACOES[outra] = (lambda a: an.feita(a, nome), *guarda[1:])
                try:
                    b = resolver(at, outra)
                finally:
                    anim.ACOES[outra] = guarda
                b = an.amaciar_capa(b)
                for bq in b:
                    bq["sec_campainha_1"] = b[0]["sec_campainha_1"].copy()
            else:
                b = resolver(at, nome)
            agora[0] = None
            anim.costurar(at, b, pronto, *v["emenda_livro"], 0)
            if v["emenda_livro"][1]:
                print(f"[livro] {nome} -> idle_book-loop: {anim.medir_emenda(at, b, pronto)}")
            an.PRONTAS[nome] = b
            return b
        anim.resolver_acao = resolver_acao
        return ator
    an.abrir = abrir_com_livro
