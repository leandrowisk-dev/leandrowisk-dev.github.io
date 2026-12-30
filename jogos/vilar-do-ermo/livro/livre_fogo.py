#!/usr/bin/env python3
"""A árvore livre da Bruxa do Fogo: mede-a sem builds prontas.
  livre_fogo.py            meio, descuido e a pior combinação nos níveis 5, 10, 20 e 30, num só e em 14, 24 e 40
  livre_fogo.py --troca    quanto vale cada escolha, trocando só ela; as armas e as especializações
  livre_fogo.py --contra   ela e o Necromante, os dois sem peça lendária
  livre_fogo.py --luta     a mesma conta contra uma luta simulada pessoa a pessoa: diz quanto a conta erra
  livre_fogo.py --grava    com qualquer delas: escreve as tabelas em revisao/arvore-bruxa-do-fogo.md
Lê os números de dados/defumadora/arvore_livre.json e armas.json, os mesmos que o jogo lerá. É conta, não medida: quem confirma é o piloto."""
import copy, json, math, os, random, re, statistics as st, sys
from functools import lru_cache
from multiprocessing import Pool
import ler
from ler import AQUI
FONTE = ler.D / "defumadora/arvore_livre.json"; A = ler.le(FONTE); ITENS, GRUPOS, ESP, R_ = A["itens"], A["grupos"], A["especializacoes"], A["regras"]
ARMAS = {k: x for k, x in ler.catalogo("defumadora", "armas").items() if x["o_que"] == "tipo"}
RAMOS = ("ajuste_1", "ajuste_2", "transformacao"); DOC = AQUI.parent / "revisao/arvore-bruxa-do-fogo.md"
Q, L_, FU, AREA = R_["queimadura"], R_["lume_no_chao"], R_["fumo"], R_["area"]
def num(v): return f"{round(v, 2):g}".replace(".", ",")
def escreve(texto, campos):
    def troca(m):
        n, _, f = m[1].partition(":"); v = campos[n]
        return {"": num, "%": lambda v: num(v * 100) + "%", "=%": lambda v: num((v - 1) * 100) + "%", "-%": lambda v: num((1 - v) * 100) + "%", "-": lambda v: num(abs(v))}[f](v)
    return re.sub(r"\{(\w+(?::[-=%]+)?)\}", troca, texto)
def abre(h, ramo=None): g = GRUPOS[ITENS[h]["grupo"]]; de = 1 if ITENS[h]["gratis"] or h == "def_lingua" else 2 if h == "def_punhado" else g["abre"]; return de if ramo is None else max(g[ramo], de)
def pontos_no(nv): return nv - 1 + sum(nv >= n for n in R_["pontos"]["um_a_mais_nos_niveis"])
ESCOLHA = {e["id"]: (h, r, e) for h, x in ITENS.items() for r, es in x["ramos"].items() for e in es}
BARRA = [h for h, x in ITENS.items() if x["tipo"] == "habilidade"]; MOLDES = [h for h, x in ITENS.items() if x["tipo"] == "molde"]; SUPREMAS = [h for h, x in ITENS.items() if x["tipo"] == "suprema"]; PRINCIPAIS = [h for h in BARRA if ITENS[h]["grupo"] == "principal"]
FERE = {"def_lingua", "def_punhado", "def_pegar_fogo", "def_fole", "def_cerca"}
def campos(h, g, feitas):
    "os números da habilidade, com o grau e as escolhas: a mesma regra de Frade._variar"
    x = ITENS[h]; o = {**x["base"], **{k: v[min(g, len(v)) - 1] for k, v in x["graus"].items()}}
    for e in feitas:
        for k, v in e["muda"].items():
            if k.endswith("_vezes") and k[:-6] in o and k not in o: o[k[:-6]] *= v
            elif k.endswith("_mais") and k[:-5] in o and k not in o: o[k[:-5]] += v
            elif k == "menos_dano_pct" and k in o: o["menos_dano_pct"] = 100 - (100 - o[k]) * (100 - v) / 100
            elif k == "menos_dano_pct": o[k] = v
            else: o[k] = v
    return o
# ================= quem apanha, numa horda: as mesmas pessoas postas em volta de horda_no_papel.py
QUANTOS = (14, 24, 40); SITUACOES = ("1", "14", "24", "40"); VIVOS = {1: 1, 14: 8, 24: 14, 40: 24}
@lru_cache(None)
def geo(n):
    import horda_no_papel as H
    r = random.Random(11); s = {}; N = 90; AN = [k * math.pi / 12 for k in range(24)]
    ch = lambda k, mais=0: min(k, 4 + mais) + max(0, k - 4 - mais) * AREA["resto_vezes"]
    for _ in range(N):
        p = H.gente(n, r); q, _v = H.puxa(p, 5.0)
        def m(k, v): s[k] = s.get(k, 0) + v / N
        for t, pp in (("", p), ("j_", q)):
            perto = [x for x in pp if math.hypot(*x) <= 7] or pp
            for rr in (1.2, 1.5, 1.8, 2.0, 2.2, 2.5, 3.0, 3.6, 4.0, 4.5, 5.0):
                k = max(len(H.roda(pp, o, rr)) for o in perto) * .92; m(f"{t}bola{rr}", max(1, k))
            for k, l, w in (("orbe", 5, .8), ("rola", 7, .9)): m(t + k, max(1, .95 * max(len(H.reta(pp, a, l, w, 9)) for a in AN)))
            for l, gr in ((4.5, 70), (4.5, 110), (6.5, 70), (6, 60), (7.5, 60)): m(f"{t}cone{l}_{gr}", max(1, .95 * max(len(H.cone(pp, a, l, gr)) for a in AN)))
            for rr in (2.0, 3.0, 3.2, 3.6, 6.0): m(f"{t}volta{rr}", len(H.roda(pp, (0, 0), rr)))
            m(t + "viz", st.mean(min(2, len(H.roda(pp, x, 2.5)) - 1) for x in pp)); m(t + "chama5", max(len(H.roda(pp, o, 5)) for o in perto)); m(t + "chama7", max(len(H.roda(pp, o, 7)) for o in perto))
            m(t + "fatuo", st.mean(ch(len(H.roda(pp, x, 2.5)) - 1) for x in pp))
    vaga = {14: .77, 24: .88, 40: .97}[n]      # quem já caiu deixa buracos: medido em luta_fogo.py
    return {k: max(1, v * vaga) if not k.endswith("viz") else v for k, v in s.items()}
def cheio(k, mais=0): c = AREA["cheia_ate"] + mais; return min(k, c) + max(0, k - c) * AREA["resto_vezes"]
def raio(T, n, r, pre=""):
    "quantos cabem num círculo de raio r, no melhor sítio: entre os raios contados"
    if n == 1: return 1
    rs = (1.2, 1.5, 1.8, 2.0, 2.2, 2.5, 3.0, 3.6, 4.0, 4.5, 5.0); r = min(max(r, 1.0), 5.0); i = next((j for j, v in enumerate(rs) if v >= r), len(rs) - 1)
    b = T[f"{pre}bola{rs[i]}"]; a = T[f"{pre}bola{rs[i-1]}"] if i else b * .85; ra = rs[i-1] if i else 1.0; return a + (b - a) * (r - ra) / max(.01, rs[i] - ra)
# ================= a conta
s = None
def liga():
    global s, CENA
    if s is None:
        import simular; s = simular
        CENA = {n: dict(apanha=a, quedas=q) for n, q, a in ((14, .8, .42), (24, 1.1, .50), (40, 1.4, .67))}
NIVEIS = (5, 10, 20, 30); FAIXA = {5: (2, .7, 0, 2), 10: (3, 1.2, 0, 4), 20: (5, 1.5, 3, 4), 30: (6, 2, 6, 4)}   # Poder/10, linhas por peça, Tormento, força
ENC = ("arma", "cabeca", "peito", "bracos", "pernas", "pes"); COM_PECA = ("cabeca", "bracos", "pernas", "pes")
B = lambda *x: 1 + sum(x) / 100
def prepara(b):
    "gasta os pontos na ordem: primeiro aprende a barra, depois o que a ordem disser"
    nv = b["nv"]; pts = b.get("pontos", pontos_no(nv)); hs = list(b["barra"]) + MOLDES + ([b["suprema"]] if nv >= 6 else []); g = {h: 1 for h in ITENS if abre(h) == 1}; e = {h: {} for h in hs}
    for h in hs:
        if h not in g and pts > 0 and nv >= abre(h): g[h] = 1; pts -= 1
    for h, r in b["ordem"]:
        if pts <= 0: break
        if h not in hs or h not in g: continue
        if r == "grau":
            if g[h] < 5: g[h] += 1; pts -= 1
        elif nv >= abre(h, r) and r not in e[h]: e[h][r] = ITENS[h]["ramos"][r][b["lado"][h][r]]; pts -= 1
    for h in {l[5:] for l in (b["pecas"][x]["linha"] for x in COM_PECA) if l.startswith("grau:")}:
        if h in g and h in hs and h not in SUPREMAS: g[h] += 1
    b["g"] = g; b["e"] = {h: list(v.values()) for h, v in e.items()}
def conta(b, cen):
    n = int(cen); so = n == 1; nv = b["nv"]; il, ext, inv, f = FAIXA[nv]; V = VIVOS[n]; T = geo(n) if not so else None; C = s.COMB; TE = C["tetos"]
    ap, qd = (.42, .03) if so else (CENA[n]["apanha"], CENA[n]["quedas"]); W = ARMAS[b["arma"]]; gp = W["golpe"]
    P = {h: campos(h, b["g"][h], b["e"][h]) for h in b["e"] if h in b["g"]}; go, fe = P["golpe_de_fogo"], P["fechados"]; es = {}
    for k in b["pedras"]: es.update(ESP[k]["muda"])
    # ---- peças: as linhas que qualquer classe usa. Lendárias dela ainda não há
    q = .6 + .2 * il; ex = {}; at = dict(forca=10, saber=10, vigor=10 + nv // s.ATR["principal_sobe"]["a_cada_niveis"], comando=10)
    for c in ENC:
        l = b["pecas"][c]["linha"]
        if not l.startswith("grau:"): fx = s.PEC["extras"].get("dano_de_elemento_pct" if l == "dano_de_fogo" else l, {}).get("faixa", (0, 0)); ex[l] = ex.get(l, 0) + sum(fx) / 2 * q * min(1, ext)
        if il >= 4: at[b["pecas"][c]["atributo"]] += sum(s.ATR["nas_pecas"]["faixa"][str(int(il))]) / 2
    E = lambda k, teto=1e9: min(ex.get(k, 0), teto); geral = max(0, ext - 1) * 6 * q * 6 * .45; lv = nv - 1; arma_pct = (12 if W["maos"] == 2 else 8) * il
    ch = min(TE["critico_chance_pct"] if "critico_chance_pct" in TE else 50, 5 + go["critico_pct"] + E("critico_chance_pct") + (1.7 * q if nv >= 20 else 0)); cd = min(150, 50 + E("critico_dano_pct") + (7 * q if nv >= 20 else 0)); crit = 1 + ch * cd / 1e4
    rec = 1 - min(E("recarga_pct"), TE["recarga_pct"]) / 100; dur = 1 + E("duracao_pct") / 100; U = s.BATE[gp["faixa"]]; vel = 1 + min(E("velocidade_ataque_pct"), 30) / 100
    nfere = sum(h in FERE for h in b["barra"] if h in P); demora = C["muitas_de_ferir"]["recarga_vezes"][min(nfere, 4)]
    ritmo = {h: 1 / (max(P[h]["recarga_s"] * rec * (demora if h in FERE else 1), 2.5) + 2) for h in b["barra"] if h in P and "recarga_s" in P[h]}
    if "def_capa_de_cinza" in ritmo: ritmo["def_capa_de_cinza"] = min(ritmo["def_capa_de_cinza"], 1 / (P["def_capa_de_cinza"]["dura_s"] * 2.6))
    if "def_cheiro_de_casa" in ritmo: ritmo["def_cheiro_de_casa"] = min(ritmo["def_cheiro_de_casa"], 1 / 6)
    # ---- mana
    renova = 1 / (C["ultimate"]["recarga_s"] + 8); custo = 1 - E("custo_menor_pct", 25) / 100; gm = gp["mana"] * (1 - es.get("mana_menos_pct", 0) / 100) * (1 + go["mana_pct"] / 100 * .8) * (1 + min(40, E("geracao_de_mana_pct") + {5: 3, 10: 7}.get(nv, 12)) / 100)
    volta = E("mana_por_abate") * qd * .5
    for h, r in ritmo.items():
        if "mana_volta" in P[h]: volta += P[h]["mana_volta"] * r * (0 if so else .9)
    su = P.get(b["suprema"]); sr = renova if su else 0
    if su: volta += (su.get("mana_por_s", 0) * su["dura_s"] + su.get("mana_por_sopro", 0) * su.get("sopros", 0)) * sr
    volta = min(volta, C["por_segundo"]["mana_devolvida_por_efeito"]); gasto = sum(P[h]["mana"] * custo * r for h, r in ritmo.items()); gesto = sum(P[h]["gesto_s"] * r for h, r in ritmo.items())
    bate = lambda o: U * max(.25, 1 - o); entra = lambda o: s.MANA_S[nv] + volta + bate(o) * vel / gp["ciclo_s"] * gm
    paga = min(1, entra(gesto) / gasto) if gasto else 1; pr = [h for h in b["barra"] if h in PRINCIPAIS and h in P]; tiros = 0
    if pr and paga >= 1:
        c = st.mean(P[h]["mana"] for h in pr) * custo * (1.15 if nfere == 3 else 1.25 if nfere >= 4 else 1); perdeu = U * .45 * vel / gp["ciclo_s"] * gm; tiros = max(0, min((entra(gesto) - gasto) / (c + perdeu), 1.0)); gesto += tiros * .45
    for h in ritmo: ritmo[h] *= paga
    for h in pr: ritmo[h] = tiros / len(pr)
    # ---- quanto o fumo e o ajuntamento cobrem
    nu = P.get("def_nuvem"); mult_dur = 1 + es.get("fumo_dura_pct", 0) / 100; cob = 0; nr = 0; pessoas_n = 0; guarda = 1 - ritmo.get("def_pegar_fogo", 0) / max(1e-9, ritmo.get("def_nuvem", 1)) * .55 * (1 - .8 * P["def_pegar_fogo"].get("resta_vezes", 0)) if nu and "def_pegar_fogo" in P else 1
    if nu: nr = nu["raio_m"]; cob = min(1, nu["dura_s"] * mult_dur * dur * ritmo["def_nuvem"]) * max(.3, min(1, guarda)); pessoas_n = 1 if so else min(V, raio(T, n, nr) * (.75 if nu.get("segue") else 1)) * (.8)
    fumo_p = min(1, (.10 if so else .45) * (1 + .1 * (fe["limite"] - 4))) * .5      # os fumos pequenos, de quem cai a arder
    if "def_cheiro_de_casa" in ritmo: fumo_p = min(.8, fumo_p + P["def_cheiro_de_casa"]["fumo_s"] * mult_dur * ritmo["def_cheiro_de_casa"] * .5)
    no_fumo = 1 - (1 - cob * min(1, pessoas_n / V)) * (1 - fumo_p * (.5 if so else min(1, 2.5 / V)))
    junta = 0
    if not so:
        if "def_cheiro_de_casa" in ritmo: x = P["def_cheiro_de_casa"]; junta += min(.6, ritmo["def_cheiro_de_casa"] * (x["dura_s"] + 1.5)) * (1 if x["chama_m"] < 6 else 1.25)
        if "def_fole" in ritmo: x = P["def_fole"]; junta += ritmo["def_fole"] * ((2.0 + x["empurra_m"] / 3 * .5) if not x.get("puxa") else 4.2) * .8 * (1.3 if x["longe_m"] > 7 else 1)
        if "def_cerca" in ritmo: x = P["def_cerca"]; junta += ritmo["def_cerca"] * x["dura_s"] * .30 * min(1.4, x["comprida_m"] / 6) * (.4 if "roda_m" in x else 1)
        if su and "puxa_m" in su: junta += sr * su["dura_s"]
        junta = min(.7, junta)
    J = lambda k: 1 if so else T[k] + junta * max(0, T["j_" + k] - T[k])
    RA = lambda r: 1 if so else raio(T, n, r) + junta * max(0, raio(T, n, r, "j_") - raio(T, n, r))
    fica = .55 if so else .52      # quanto do tempo alguém fica em cima do lume
    # ---- quem fere quanto: (nome, base por uso, pessoas em cheio, pessoas tocadas, usos por segundo, Queimaduras, tipo)
    X = []; chao = []; livre = bate(gesto) * vel; tg = livre / gp["ciclo_s"]; G0 = s.GOLPE; cb = gp["combo"]; br = es.get("brasas_do_golpe", 1); gd = (1 + go["dano_pct"] / 100) * (1 - es.get("golpe_menos_pct", 0) / 100) * (1 + go.get("andar_dano_pct", 0) / 100 * min(1, .30 * gp["ciclo_s"] / .9 / U))
    a = b["arma"]; mira = 1.15 if so else 1.0
    if a == "varinha_de_lume": X.append(["golpe", G0 * st.mean(cb) * gd * mira, 1, 1, tg, br, "g"]); so or X.append(["golpe", G0 * W["faisca"]["dano_vezes"] * gd, T["viz"] * .45, 0, tg, 0, "g"])
    elif a == "orbe_de_brasa": k = min(4, J("orbe")); X.append(["golpe", G0 * cb[0] * gd * (.92 if so else 1), k, k, tg, 2 * br, "g"])
    elif a == "livro_de_lume": k = min(4, RA(1.2)); X.append(["golpe", G0 * cb[0] * gd, k, k, tg, br, "g"]); y = W["coluna"]; chao.append(["golpe", y["lume_vezes"] * G0, min(2, tg * y["lume_s"]) * .75, y["raio_m"]])
    else: k = min(5, J("rola")); kf = RA(W["bola"]["fim_raio_m"]); X.append(["golpe", G0 * cb[0] * gd, 0 if so else k * .8, 0 if so else k * .8, tg, br, "g"]); X.append(["golpe", G0 * cb[1] * gd * (1.1 if so else 1), cheio(kf), kf, tg, br, "g"])
    if go.get("lume_raio_m"): chao.append(["golpe", L_["por_s_vezes"] * G0, min(2, tg / go["a_cada"] * go["lume_s"] * (.45 if a == "varinha_de_lume" else 1)), go["lume_raio_m"]])
    fogo_area = 1
    if "def_lingua" in ritmo:
        x = P["def_lingua"]; r = ritmo["def_lingua"]; k = 1 if so or x["alvos"] == 1 else min(x["alvos"], T["volta3.2"] * 1.15 if "em_roda_m" in x else J("cone4.5_110" if x["graus_abre"] > 80 else "cone6.5_70" if x["longe_m"] > 5 else "cone4.5_70"))
        X.append(["def_lingua", G0 * x["dano_vezes"] * x.get("num_so_vezes", 1), k, k, r, x["brasas"], "h", x.get("por_brasa_pct", 0)])
        if "lume_raio_m" in x: chao.append(["def_lingua", L_["por_s_vezes"] * G0, min(2, r * x["lume_s"]), x["lume_raio_m"]])
    if "def_punhado" in ritmo:
        x = P["def_punhado"]; r = ritmo["def_punhado"]; k = RA(x["raio_m"]); m = x.get("quantos", 1); z = x.get("parte_vezes", 1); km = min(V, k * m * (.8 if m > 1 else 1)) if not so else 1.4 if m > 1 else 1
        X.append(["def_punhado", G0 * x["dano_vezes"] * z, (cheio(k, x.get("cheia_mais", 0)) * m * (.75 if m > 1 else 1)) if not so else km, km, r, 1, "h"])
        chao.append(["def_punhado", x["lume_vezes"] * G0 * z * (1 if not x.get("segue") else 1.45 if so else 1.0), min(3, r * x["lume_s"] * dur) * (m * .8 if m > 1 and not so else 1), x["raio_m"]])
        if "fim_vezes" in x: X.append(["def_punhado", G0 * x["fim_vezes"], cheio(k, x.get("cheia_mais", 0)) * .8, k * .8, r, 1, "h"])
    if "def_fole" in ritmo:
        x = P["def_fole"]; r = ritmo["def_fole"]; k = J("cone7.5_60" if x["longe_m"] > 7 else "cone6_60"); X.append(["def_fole", x["dano"], cheio(k), k, r, x["brasas"], "h", 0, x.get("com_cinco_vezes", 0) and x["com_cinco_vezes"] - 1])
    pf = P.get("def_pegar_fogo")
    if pf:
        r = ritmo["def_pegar_fogo"]; na_n = min(1, cob * 1.2) if nu else 0; lg = pf.get("largo_vezes", 1); cm = pf.get("cheia_mais", 0); dz = 1 + (pf.get("segundo_vezes", 0) * (.95 if so else .8))
        kn = RA(nr * lg) if nu else 0; kv = 1 if so else min(V, T["volta3.0"] * (1 + 1.25 * (lg - 1))) or .5
        for w, k, v in ((na_n, kn, 1), (1 - na_n, kv * (.8 if so else 1), pf["sem_nuvem_vezes"])):
            if w > 0: X.append(["def_pegar_fogo", pf["dano"] * pf.get("dano_vezes", 1) * v * dz, cheio(k, cm), k, r * w, pf["brasas"], "h"])
        if "lume_raio_m" in pf: chao.append(["def_pegar_fogo", L_["por_s_vezes"] * G0, r * pf["lume_s"], pf["lume_raio_m"]])
    if "def_cerca" in ritmo:
        x = P["def_cerca"]; r = ritmo["def_cerca"]; m = 2 if "meio_dano" in x else 1; k = .9 if so else min(V, (1.6 + .11 * V) * x["comprida_m"] / 6 * (1 + .06 * (x["dura_s"] - 5)) * (1.4 if m == 2 else 1) * (2.0 if "avanca_m" in x else 1) * (.9 if "roda_m" in x else 1))
        X.append(["def_cerca", x["dano"] * x.get("dano_vezes", 1), cheio(k), k, r, x["brasas"], "h"])
        if m == 2: chao.append(["def_cerca", x["meio_dano"], r * x["dura_s"], 1.8, 0])
    if "def_cheiro_de_casa" in ritmo:
        x = P["def_cheiro_de_casa"]; r = ritmo["def_cheiro_de_casa"]; k = 1 if so else T["chama7" if x["chama_m"] > 6 else "chama5"] * .7
        if "fim_dano" in x: kk = 1 if so else raio(T, n, 3.0, "j_"); X.append(["def_cheiro_de_casa", x["fim_dano"], cheio(kk), kk, r, 1, "h"])
        if x.get("brasas"): X.append(["def_cheiro_de_casa", 0, 0, k, r, x["brasas"], "h"])
    ca = P.get("def_capa_de_cinza"); capa = min(1, ca["dura_s"] * ritmo["def_capa_de_cinza"]) if ca else 0
    if ca:
        r = ritmo["def_capa_de_cinza"]; X.append(["def_capa_de_cinza", 0, 0, 1, capa * ap * .6, ca["brasas"], "h"])
        if "volta_dano" in ca: X.append(["def_capa_de_cinza", ca["volta_dano"], 1, 1, capa * ap * .6, 0, "h"])
        if "a_cada_s" in ca: k = .7 if so else T["volta2.0"] * 1.2; X.append(["def_capa_de_cinza", 0, 0, k, capa / ca["a_cada_s"], 1, "h"])
        if "fim_dano" in ca: k = .8 if so else T["volta3.0"]; X.append(["def_capa_de_cinza", ca["fim_dano"], cheio(k), k, r, 1, "h"])
    if nu and nu.get("brasa_a_cada_s"): X.append(["def_nuvem", 0, 0, pessoas_n, cob / nu["brasa_a_cada_s"], 1, "h"])
    # ---- suprema: um uso por recarga; no chefe entra pronta
    vida = (300 if so else 45) * (1 + .17 * f) * s.INVV[inv]; ult = []
    if su:
        if "ultimo_dano" in su:
            k = 1 if so else min(V, raio(T, n, 5.0, "j_") * (1.12 if su["raio_m"] > 6 else 1)); cm = su.get("cheia_mais", 0); ult.append((su["ultimo_dano"], cheio(k, cm), su.get("por_brasa_pct", 0))); ult.append((su.get("sopro_dano", 0) * su["sopros"], cheio(k, cm), 0)); X.append(["suprema", 0, 0, k, sr * su["sopros"], su["brasas_por_sopro"], "h"])
            if "lume_raio_m" in su: chao.append(["suprema", L_["por_s_vezes"] * G0 * su["lume_forca"], sr * su["lume_s"], su["lume_raio_m"]])
        else:
            k = V; ult.append((su["dano"] * su["dura_s"], cheio(k), 0)); ult.append((su.get("fim_dano", 0), cheio(1 if so else T["volta6.0"] * 1.2), 0))
            if "brasa_a_cada_s" in su: X.append(["suprema", 0, 0, k, sr * su["dura_s"], 1, "h"])
    # ---- Fechados: só batem no fumo
    lim = fe["limite"] + es.get("limite_mais", 0); nasce = min(qd * .6, 1 / fe["nasce_a_cada_s"]); cheios = min(lim, nasce * fe["dura_s"] * mult_dur * (1 + .058 * fe["fora_s"])); dn = 0
    if nu: dn = cob * min(nu["limite_na_nuvem"] + lim - cheios, nu["saem"] + (.05 if so else qd * .5) * nu["dura_s"] * .5)
    if su and "saem" in su: dn += sr * su["dura_s"] * su["saem"] * su.get("ferem_vezes", 1)
    fech = cheios + dn; alc = min(1, (.55 if so else .62) * (1 + .058 * fe["fora_s"]) * (1.15 if nu and nu.get("segue") else 1))
    # ---- Vulnerável
    vu = 0
    if nu and nu.get("vulneravel"): vu = cob * (.7 if so else .12)
    if "def_cheiro_de_casa" in P and "vulneravel_s" in P["def_cheiro_de_casa"]: vu = max(vu, 1 - (1 - vu) * (1 - min(1, 6 * ritmo["def_cheiro_de_casa"]) * (.9 if so else min(1, T["chama5"] * .7 / V))))
    if su and su.get("vulneravel"): vu = 1 - (1 - vu) * (1 - min(1, sr * (su["dura_s"] + su["depois_s"])))
    if so: vu = min(vu, R_["vulneravel_no_chefe"]["em_cada_10_s"] / 10)
    vul = vu * min(20 + E("em_vulneravel_pct"), 50); mais = (ca.get("fere_mais_pct", 0) * capa if ca else 0) + (P["def_cerca"].get("atraves_pct", 0) * min(1, ritmo["def_cerca"] * P["def_cerca"]["dura_s"]) * (.55 if so else .7) if "def_cerca" in ritmo else 0)
    com = E("dano_pct") + geral; fogo = E("dano_de_fogo"); fora = 1 - es.get("fora_menos_pct", 0) / 100 * (1 - no_fumo); PR = C["preco_do_elemento"]
    bg = B(6 * lv, arma_pct, com, fogo) * B(.6 * (at["forca"] - 10), vul, mais) * crit * PR * fora; bh0 = B(6 * lv, arma_pct * .5, com, E("habilidade_pct"), fogo) * B(.6 * (at["saber"] - 10), vul, mais) * PR * fora; bh = bh0 * crit
    bl = B(6 * lv, com, E("lacaio_dano_pct")) * B(.4 * (at["comando"] - 10), vul) * crit; area = 1 + E("area_pct") * .005
    batem = fech * alc; batem = min(batem, fe["na_mesma_pessoa"] * (1 if so else V)); lac = batem * fe["golpe_dano"] / 1.5 * bl
    # ---- chão: no máximo tantos lumes
    tot = sum(c[2] for c in chao); corta = min(1, L_["ao_todo"] / tot) if tot else 1; dch = 0; det = {}
    for c in chao:
        k = RA(c[3]) * fica; v = c[1] * c[2] * corta * cheio(k) * bh * area; dch += v; det[c[0]] = det.get(c[0], 0) + v
        if len(c) < 5: X.append([c[0], 0, 0, k, min(1, c[2] * corta), 1, "h"])
    # ---- Queimadura: quantas pessoas ardem, e com quantas cada uma, enquanto dura a vida delas
    lumes = es.get("lumes", Q["lumes"]);  lumes += (su.get("lumes", lumes) - lumes) * min(1, sr * su["dura_s"]) if su else 0
    if fe.get("brasa_deles"): X.append(["fechados", 0, 0, min(fech, V), alc / 1.5 * min(1, fech / max(1, min(fech, V))), 1, "l"])
    D = Q["dura_s"] * dur; falta = 1; flui = 0; atica = P["def_fole"]["brasas"] - 1 if "def_fole" in P else 0
    for x in X:
        toca = min(1, x[3] / V); falta *= 1 - toca * (1 - math.exp(-x[4] * D)); flui += min(x[3], V) * x[4] * x[5]
    if go.get("brasas_na_primeira"): flui *= 1.12 if not so else 1.02
    alvo = V * (1 - falta); ardem = min(lumes, max(alvo, 1e-6)) * (1 if so else .8); fl = flui / max(alvo, 1e-6)
    direto = sum(x[1] * x[2] * x[4] * (bg if x[6] == "g" else bh * area) for x in X) + dch + lac; mq = 2.0; por = Q["por_s_vezes"] * G0 * (1 - es.get("queimadura_menos_pct", 0) / 100) * bh0; topo = Q["junta_ate"]
    if a == "varinha_de_lume" and not so: x0 = tg * T["viz"] * .45; fl_v = x0 / max(alvo, 1); fl += fl_v; ardem = min(lumes, ardem * .75 + min(2, T["viz"]) * .3)
    for _ in range(4):
        vive = max(1.0, vida / max(1e-6, (direto / min(V, 3.5 if not so else 1) + por * mq)))      # cada pessoa, enquanto a luta passa por ela
        sobe = topo / max(fl, 1e-6); seg = fl * D; cheia = topo * (1 - math.exp(-seg / topo * 3.4)) if so else min(topo, 1.0 * seg / (1 - math.exp(-seg))); mq = max(1.0, cheia * (1 - min(.5, sobe / (3 * vive)) if seg >= 1 else 1))
    rb = 0
    if go.get("rebenta_vezes"): k = RA(go["raio_m"]); rr = min(tg, flui / topo * .55, ardem * .35); v = rr * go["rebenta_vezes"] * G0 * cheio(k) * bg; rb = v; mq *= .75
    qd_ = ardem * mq * por; quente = mq / topo
    # ---- o que se paga por Queimadura
    for i, x in enumerate(X):
        v = x[1] * x[2] * x[4] * (bg if x[6] == "g" else bh * area)
        if len(x) > 7 and x[7]: v *= 1 + x[7] / 100 * mq
        if len(x) > 8 and x[8]: v *= 1 + x[8] * quente ** (1 if so else 2)
        det[x[0]] = det.get(x[0], 0) + v
    det["golpe"] = det.get("golpe", 0) + rb
    hits = sum(x[4] * min(1, x[3]) for x in X if x[1])
    fat = min(FU["fogo_fatuo_por_s"], hits * no_fumo) * FU["fogo_fatuo_vezes"] * G0 * (1 if so else 1 + T["fatuo"]) * bh; ful = FU["fuligem_por_s_vezes"] * G0 * no_fumo * V * bh0
    if "fim_dano" in fe: fat += min(2, (cheios / max(4, fe["dura_s"] * mult_dur) + (dn / 9))) * fe["fim_dano"] * cheio(RA(fe["fim_raio_m"]) * .7) * bl
    cinco = quente if so else quente ** 2.5; pool = B(.6 * (at["saber"] - 10), vul, mais); f5 = 1 + Q["nas_cinco_leva_mais_pct"] / 100 * cinco / pool      # quem tem as cinco leva mais de tudo
    det = {k: v * f5 for k, v in det.items()}; lac *= f5; qd_ *= f5; fat *= f5; ful *= f5
    total = sum(det.values()) + lac + qd_ + fat + ful; u = 0
    if su:
        u = sum(d * k * (1 + pb / 100 * min(topo, mq + 1.5)) for d, k, pb in ult) * bh * area * f5
        if so: u = min(u, .2 * vida); cada = min((vida - u) / total, 68)
        else: cada = 68
        total += u / cada; det["suprema"] = det.get("suprema", 0) + u / cada
    # ---- aguentar
    # três sortes de defesa, com as regras de combate.md: o que protege a ela tem o teto de 50% com a armadura; de golpe fraco conta só o maior; de quem não chega a bater, uma proteção de cada vez
    arm = sum(s.REC["armadura"]["por_encaixe_a_cada_10_de_poder"][c] for c in ENC if c != "arma") * il + E("armadura"); arm = arm / (arm + 400); seu = []; fraco = [0, 0]; longe = [0, 0]
    if "andar_dano_pct" in go: seu.append(go["menos_dano_pct"])
    elif "menos_dano_pct" in go: fraco.append(go["menos_dano_pct"] * min(1, ardem / max(1, min(V, 5))))
    if fe.get("menos_dano_pct"): fraco.append(fe["menos_dano_pct"] * min(1, fech / 2.5))
    if fe.get("por_um_menos_pct"): seu.append(min(fe["ate_pct"], fe["por_um_menos_pct"] * fech))
    if nu: x = nu.get("menos_dano_pct", 0) * cob; (seu if nu.get("segue") else fraco).append(x * (.95 if nu.get("segue") else .7))
    if "def_cerca" in P: x = min(1, ritmo["def_cerca"] * P["def_cerca"]["dura_s"]); longe.append(x * (P["def_cerca"].get("menos_dano_pct", 0) + (0 if so else 14)))
    if "def_lingua" in P: longe.append(P["def_lingua"].get("menos_dano_pct", 0))
    if pf and not so: longe.append(pf.get("menos_dano_pct", 0))
    if "def_fole" in P: x = P["def_fole"]; longe.append(ritmo["def_fole"] * 12 * x["empurra_m"]); seu.append(ritmo["def_fole"] * x.get("menos_dano_no_salto_pct", 0) * 3)
    if "def_cheiro_de_casa" in P: x = P["def_cheiro_de_casa"]; r = ritmo["def_cheiro_de_casa"]; longe.append(0 if so else 60 * r * x["dura_s"] * (1.12 if x["chama_m"] > 6 else 1)); fraco.append(20 * min(1, r * x.get("fraqueza_s", 0)) * .85)
    if su: x = sr * su["dura_s"] * su.get("menos_dano_pct", 0); seu.append(x)
    TR = TE["reducao_dano_pct"] / 100; passa = 1 - arm
    for x in seu: passa *= 1 - x / 100
    na_capa = passa * (1 - (ca["menos_dano_pct"] / 100)) * (1 - ca.get("menos_dano_na_capa_pct", 0) / 100 * .7) if ca else passa; passa = (1 - capa) * max(1 - TR, passa) + capa * max(1 - TR, na_capa)
    junto = lambda l: 1 - (sorted(l)[-1] + .25 * sorted(l)[-2]) / 100
    red = 1 - passa; ev = (1 - max(fraco) / 100) * junto(longe)
    vele = (100 + 6 * lv + E("vida_maxima")) * (1 + .006 * (at["vigor"] - 10)); gole = vele * .35 * (1 + min(15, E("cura_da_pocao_pct")) / 100); perde = s.pancada(nv, f, inv) * ap * (1 - red) * ev
    rouba = min(E("roubo_de_vida_pct") / 100 * (sum(det.values())), .01 * vele); esc = ca.get("escudo_pct", 0) / 100 * vele * ritmo["def_capa_de_cinza"] * .8 if ca else 0
    reserva = vele + gole * 4; cura = rouba + gole / 30 + esc
    return dict(total=total, aguenta=(reserva / 60 + cura) / perde, det=det, golpe=det.get("golpe", 0), lac=lac, queima=qd_, fatuo=fat + ful, mq=mq, ardem=ardem, red=100 * (1 - (1 - red) * ev), seca=(cura - gole / 30) / perde, fica=cura / perde, chefe=vida / total, paga=paga, tiros=tiros, junta=junta, no_fumo=no_fumo, fech=fech, alc=alc, pool=pool, mult=(bg, bh, bh0, bl), vida=vida, ritmo=ritmo, tg=tg)
# ================= a procura
ATRS = ("forca", "saber", "vigor", "comando"); LIN = None
def linha(c, nv, r, b):
    global LIN
    if LIN is None: LIN = {e: [l for l, x in s.PEC["extras"].items() if e in x["sai_em"] and not l.startswith("resiste") and l not in ("xp_e_ouro_pct", "velocidade_ao_andar_pct", "lacaio_vida_pct", "dano_de_elemento_pct")] + (["dano_de_fogo"] if e in s.PEC["extras"]["dano_de_elemento_pct"]["sai_em"] else []) for e in ENC}
    return "grau:" + r.choice(list(b["barra"]) + MOLDES) if nv >= 20 and c in COM_PECA and r.random() < .3 else r.choice(LIN[c])
def pedras(r, nv): n = 0 if nv < 5 else 1 if nv < 10 else 2; return r.sample(list(ESP), min(n, r.choice((n, n, n, max(0, n - 1)))))
def barra(r): p = [r.choice(PRINCIPAIS)] if r.random() < .85 else []; return p + r.sample([h for h in BARRA if h not in PRINCIPAIS], 4 - len(p))
def nova(r, nv, bar=None, arma=None, esp=None):
    b = dict(nv=nv, barra=bar or barra(r), arma=arma or r.choice(list(ARMAS)), pedras=pedras(r, nv) if esp is None else list(esp), suprema=r.choice(SUPREMAS), pecas={}, lado={h: {q: r.randrange(len(ITENS[h]["ramos"][q])) for q in RAMOS} for h in ITENS})
    o = [(h, q) for h in ITENS for q in (*RAMOS, *["grau"] * 4)]; r.shuffle(o); b["ordem"] = o
    for c in ENC: b["pecas"][c] = dict(linha=linha(c, nv, r, b), atributo=r.choice(ATRS))
    prepara(b); return b
def muda(b, r, livre, so_pecas):
    b = {**b, "barra": list(b["barra"]), "ordem": list(b["ordem"]), "pecas": {k: dict(v) for k, v in b["pecas"].items()}, "lado": {h: dict(v) for h, v in b["lado"].items()}}; nv = b["nv"]; q = r.random()
    if so_pecas: q = .7 + r.random() * .3
    if q < .25: h = r.choice(list(b["lado"])); t = r.choice(RAMOS); b["lado"][h][t] = r.randrange(len(ITENS[h]["ramos"][t]))
    elif q < .55: i, j = r.randrange(24), r.randrange(len(b["ordem"])); b["ordem"].insert(i, b["ordem"].pop(j))
    elif q < .70:
        if livre:
            z = r.random()
            if z < .5: b["barra"][r.randrange(4)] = r.choice([x for x in BARRA if x not in b["barra"]])
            elif z < .7: b["pedras"] = pedras(r, nv)
            elif z < .85: b["arma"] = r.choice(list(ARMAS))
            else: b["suprema"] = r.choice(SUPREMAS)
        else: h = r.choice(b["barra"]); t = r.choice(RAMOS); b["lado"][h][t] = r.randrange(len(ITENS[h]["ramos"][t]))
    elif q < .90: c = r.choice(ENC); b["pecas"][c]["linha"] = linha(c, nv, r, b)
    else: b["pecas"][r.choice(ENC)]["atributo"] = r.choice(ATRS)
    prepara(b); return b
def nota(b, alvo):
    if alvo in SITUACOES: return conta(b, alvo)["total"]
    x = conta(b, "24"); return x["aguenta"] if alvo == "aguenta" else (x["aguenta"] * x["total"]) ** .5 if alvo == "forca" else (x["total"] * conta(b, "1")["total"]) ** .5
def sobe(b, alvo, passos, r, livre=False, so_pecas=False):
    n = nota(b, alvo); topo = (n, b)
    for i in range(passos):
        c = muda(b, r, livre, so_pecas)
        if r.random() < .3: c = muda(c, r, livre, so_pecas)
        x = nota(c, alvo)
        if i == int(passos * .7): n, b = topo
        if x > n * (1 - (.10 * (1 - i / passos / .7) * r.random() if livre and i < passos * .7 else 0)): b, n = c, x
        if n > topo[0]: topo = (n, b)
    return topo[1]
def resumo(b): x = {c: conta(b, c) for c in SITUACOES}; g = x["24"]; return {**{c: x[c]["total"] for c in SITUACOES}, "aguenta": g["aguenta"], "forca": (g["aguenta"] * g["total"]) ** .5, "red": g["red"], "seca": g["seca"], "fica": g["fica"], "chefe": x["1"]["chefe"]}
def _uma(a):
    liga(); nv, modo, alvo, k = a; r = random.Random(f"{a}")
    b = sobe(nova(r, nv), alvo, 4000, r, True) if modo == "pior" else sobe(nova(r, nv), "mistura", 100, r, so_pecas=True) if modo == "acaso" else sobe(nova(r, nv), alvo, 700, r)
    return a, b, resumo(b)
def nome(b):
    o = [f"{ITENS[h]['nome']} {b['g'][h]}" + (f" ({', '.join(e['nome'] for e in b['e'][h])})" if b["e"][h] else "") for h in MOLDES + b["barra"] + [b["suprema"]] if b["g"].get(h) and h in b["e"]]
    return f"{ARMAS[b['arma']]['nome']}; {' e '.join(ESP[k]['nome'] for k in b['pedras']) or 'sem especialização'}; " + ", ".join(o)
BUSCA = {"1": "Num só", "14": "Em 14", "24": "Em 24", "40": "Em 40", "aguenta": "Aguentar", "forca": "Dano e defesa"}; FUNDO = int(os.environ.get("FUNDO", 8))
def mede():
    ped = [(nv, "pior", c, k) for nv in NIVEIS for c in BUSCA for k in range(FUNDO)] + [(nv, "atento", c, k) for nv in NIVEIS for c in BUSCA for k in range(36)] + [(nv, "atento", "mistura", k) for nv in NIVEIS for k in range(40)] + [(nv, "acaso", "mistura", k) for nv in NIVEIS for k in range(60)]
    with Pool(2) as p: return p.map(_uma, ped, 3)
def tabelas(R):
    de = lambda nv, modo, c: [(b, x) for a, b, x in R if a[:3] == (nv, modo, c)]; ruim = []; M = s.COMB["metas"]; cab = " | ".join(f"Nível {n}" for n in NIVEIS) + " |\n|---|" + "---|" * 4; t1 = ["| Pior combinação, contra o meio | " + cab]; t2 = ["| Nível | O que procurou | Contra o meio | A combinação |", "|---|---|---|---|"]
    for c, n in BUSCA.items():
        l = []
        for nv in NIVEIS:
            meio = st.median(x[c] for _, x in de(nv, "atento", c)); b, x = max(de(nv, "pior", c), key=lambda z: z[1][c]); v = x[c] / meio * 100; l.append(f"{v:.0f}%"); t2.append(f"| {nv} | {n} | {v:.0f}% | {nome(b)} |")
            if v > 150 or x["seca"] * 100 >= M["cura_sem_pocao_pct"] or x["fica"] * 100 >= M["cura_com_pocao_pct"]: ruim.append(f"nível {nv}, {n}: {v:.0f}%, cura {x['seca']*100:.0f}/{x['fica']*100:.0f}%")
            if c == "1" and x["chefe"] < .6 * st.median(y["chefe"] for _, y in de(nv, "atento", "1")): ruim.append(f"nível {nv}: chefe depressa demais")
        t1.append(f"| {n} | " + " | ".join(l) + " |")
    q = {}
    for nv in NIVEIS:
        A_ = de(nv, "atento", "mistura"); med = {c: st.median(x[c] for _, x in A_) for c in SITUACOES}; m = lambda x: 50 * (x["1"] / med["1"] + x["24"] / med["24"]); q[nv] = (med, sorted(m(x) for _, x in A_), sorted(m(x) for _, x in de(nv, "acaso", "mistura")))
        if q[nv][2][len(q[nv][2]) // 10] < 70: ruim.append(f"nível {nv}: o descuido perde demais")
    t3 = ["| O resto | " + cab, "| Oito em cada dez, com atenção | " + " | ".join(f"{z[len(z)//10]:.0f} a {z[-1-len(z)//10]:.0f}%" for _, z, _ in q.values()) + " |", "| Tudo ao acaso: a do meio | " + " | ".join(f"{st.median(z):.0f}%" for _, _, z in q.values()) + " |", "| Tudo ao acaso: uma em dez fica abaixo de | " + " | ".join(f"{z[len(z)//10]:.0f}%" for _, _, z in q.values()) + " |", "| Dano do meio por segundo, num só / 14 / 24 / 40 | " + " | ".join(" / ".join(f"{m[c]:.0f}" for c in SITUACOES) for m, _, _ in q.values()) + " |"]
    P = [b for a, b, _ in R if a[1] == "pior"]; n = {}
    for b in P:
        for h in [b["arma"], *b["barra"], *b["pedras"], *(e["id"] for v in b["e"].values() for e in v)]: n[h] = n.get(h, 0) + 1
    usa = sorted(((v / len(P) * 100, k) for k, v in n.items()), reverse=True); ruim += [f"{k} em {v:.0f}% das piores" for v, k in usa if v > 80]
    return "\n".join(t1), "\n".join(t3), "\n".join(t2), usa, ruim
def _troca(a):
    liga(); h, q, nv, n = a; r = random.Random(f"{a}"); es = ITENS[h]["ramos"][q]; o = [[] for _ in es]
    for k in range(n):
        bar = [h] + r.sample([x for x in BARRA if x != h and not (h in PRINCIPAIS and x in PRINCIPAIS)], 3) if h in BARRA else None; b = nova(r, nv, bar)
        if h in SUPREMAS: b["suprema"] = h; prepara(b)
        b = sobe(b, "mistura", 50, r, so_pecas=True); b["ordem"] = [x for x in b["ordem"] if x != (h, q)]; v = []
        for lado in range(-1, len(es)):
            c = json.loads(json.dumps({k: x for k, x in b.items() if k not in "ge"})); c["ordem"] = [tuple(x) for x in c["ordem"]]; c["pontos"] = pontos_no(nv) - (lado < 0)
            if lado >= 0: c["ordem"].insert(0, (h, q)); c["lado"][h][q] = lado
            prepara(c); x = resumo(c); v.append([x[z] for z in (*SITUACOES, "aguenta")])
        for i in range(len(es)): o[i].append([v[i + 1][j] / v[0][j] for j in range(5)])
    return h, q, [[100 * (st.mean(x[j] for x in l) - 1) for j in range(5)] for l in o]
def troca(nv=20, n=80):
    with Pool(2) as p: R = p.map(_troca, [(h, q, nv, n) for h in ITENS for q in RAMOS], 1)
    o = ["| Habilidade | Escolha | Num só | Em 14 | Em 24 | Em 40 | Aguenta | Ganha em |", "|---|---|---|---|---|---|---|---|"]; ruim = []; EIXO = ("um só", "14", "24", "40", "defesa")
    for h, q, V in R:
        for i, v in enumerate(V):
            e = ITENS[h]["ramos"][q][i]; ganha = [k for j, k in enumerate(EIXO) if v[j] >= 1 and v[j] >= max(w[j] for z, w in enumerate(V) if z != i) - .3]; w = f"{e['nome']} ({ITENS[h]['nome']})"
            if max(v) < 1: ruim.append(w + ": menos de 1% em tudo")
            elif not ganha: ruim.append(w + ": perde sempre das irmãs")
            if max(v) > 12: ruim.append(w + f": forte demais, {max(v):.0f}%")
            o.append(f"| {ITENS[h]['nome'] if i == 0 and q == RAMOS[0] else ''} | {e['nome']} | " + " | ".join(f"{x:+.1f}" for x in v) + f" | {', '.join(ganha) or '**nada**'} |")
    return "\n".join(o), ruim
def _lado(a):
    "as mesmas árvores, mudando só a arma, ou só as especializações, ou só a suprema"
    liga(); nv, k = a; r = random.Random(f"lado{a}"); b = sobe(nova(r, nv), "mistura", 120, r, so_pecas=True); o = {}
    def v(**m): c = {**b, **m}; prepara(c); x = resumo(c); return [x[z] for z in (*SITUACOES, "aguenta")]
    for w in ARMAS: o["arma", w] = v(arma=w)
    ks = list(ESP); o["esp", ()] = v(pedras=[])
    for p in [*((x,) for x in ks), *((x, y) for i, x in enumerate(ks) for y in ks[i + 1:])]: o["esp", p] = v(pedras=list(p))
    for u in SUPREMAS: o["sup", u] = v(suprema=u)
    for h in BARRA: o["hab", h] = v() if h in b["barra"] else v(barra=[h, *b["barra"][1:]] if h in PRINCIPAIS or b["barra"][0] not in PRINCIPAIS else [b["barra"][0], h, *b["barra"][2:]])
    return o
def lados(nv=20, n=160):
    with Pool(2) as p: R = p.map(_lado, [(nv, k) for k in range(n)], 4)
    z = {q: [st.mean(x[q][j] for x in R) for j in range(5)] for q in R[0]}; t = {}; ruim = []
    for g, tit, nm in (("arma", "Arma", lambda k: ARMAS[k]["nome"]), ("esp", "Especialização", lambda k: " e ".join(ESP[x]["nome"] for x in k) or "Nenhuma"), ("sup", "Suprema", lambda k: ITENS[k]["nome"]), ("hab", "Habilidade no lugar de outra", lambda k: ITENS[k]["nome"])):
        l = {k: v for (q, k), v in z.items() if q == g}; ref = l[()] if g == "esp" else [st.mean(v[j] for v in l.values()) for j in range(5)]
        t[g] = "\n".join([f"| {tit} | Num só | Em 14 | Em 24 | Em 40 | Aguenta |", "|---|---|---|---|---|---|"] + [f"| {nm(k)} | " + " | ".join(f"{100*v[j]/ref[j]:.0f}%" for j in range(5)) + " |" for k, v in l.items()])
        if g == "arma":
            for k, v in l.items():
                if not any(v[j] >= max(w[j] for w in l.values()) for j in range(5)): ruim.append(f"arma {k}: nunca é a melhor")
                if not .85 <= st.mean(v[j] / ref[j] for j in range(4)) <= 1.15: ruim.append(f"arma {k}: fora de 85 a 115%")
    return t, ruim
def _nec(a):
    "o Necromante de livre.py, sem peça lendária nem única: ela ainda não tem nenhuma, e sem isto não se compara"
    sys.modules.setdefault("livre_mede", sys); import livre as N
    if not hasattr(N, "s"): import simular; N.s = simular
    nv, k = a; x = list(N.s_linha[nv]); x[1] = 0; N.s_linha[nv] = tuple(x); velho = N.arruma if not hasattr(N, "_velho") else N._velho; N._velho = velho; N.prepara()
    def arruma(b, r): [p.pop("unico", 0) for p in b["pecas"].values()]; velho(b, r)
    N.arruma = arruma; return a, N._uma((nv, "atento", "mistura", k))[2]
def contra():
    with Pool(2) as p: E = p.map(_uma, [(nv, "atento", "mistura", k) for nv in NIVEIS for k in range(28)], 2); V = p.map(_nec, [(nv, k) for nv in NIVEIS for k in range(28)], 2)
    o = ["| Os dois sem lendárias, com atenção | Num só | Em 14 | Em 24 | Em 40 | Aguenta |", "|---|---|---|---|---|---|"]; ruim = []
    for nv in NIVEIS:
        a = {c: st.median(x[c] for y, _, x in E if y[0] == nv) for c in (*SITUACOES, "aguenta")}; b = {c: st.median(x[c] for y, x in V if y[0] == nv) for c in a}
        o.append(f"| Nível {nv}: ela contra ele | " + " | ".join(f"{100 * a[c] / b[c]:.0f}%" + (f" ({a[c]:.0f} e {b[c]:.0f})" if c != "aguenta" else "") for c in a) + " |")
        ruim += [f"nível {nv}, {c}: {100 * a[c] / b[c]:.0f}% do Necromante" for c in a if not .7 <= a[c] / b[c] <= 1.3]
    return "\n".join(o), ruim
def partes(nv=20):
    "de onde vem o dano de quem joga com atenção"
    with Pool(2) as p: R = p.map(_uma, [(nv, "atento", "mistura", k) for k in range(40)], 2)
    o = ["| De onde vem o dano, nível 20 | Num só | Em 24 |", "|---|---|---|"]; x = {c: [conta(b, c) for _, b, _ in R] for c in ("1", "24")}
    for n, f in (("Golpe da arma, e o lume dele", lambda y: y["golpe"]), ("Queimadura", lambda y: y["queima"]), ("Habilidades e lume no chão", lambda y: sum(v for k, v in y["det"].items() if k not in ("golpe", "suprema"))), ("Os Fechados", lambda y: y["lac"]), ("Fogo no fumo, e Fuligem", lambda y: y["fatuo"]), ("Suprema", lambda y: y["det"].get("suprema", 0))): o.append(f"| {n} | " + " | ".join(f"{100 * st.mean(f(y) / y['total'] for y in x[c]):.0f}%" for c in ("1", "24")) + " |")
    return "\n".join(o)
def confere(ver):
    "o que conferir.py pergunta à árvore dela"
    folha = (AQUI.parent / "projeto/interface/pecas/folhas.json").read_text(); pal = set(re.findall(r'"(\w+)":', re.search(r"const PALAVRAS := \{(.*?)\}", (AQUI.parent / "projeto/interface/paginas_da_arvore.gd").read_text(), re.S)[1])); o = "arvore_livre da Bruxa do Fogo:"; vistos = set(); H = ler.bruto("defumadora", "habilidades")["itens"]
    ver(len(ITENS) == 12 and sum(len(v) for x in ITENS.values() for v in x["ramos"].values()) == 84 and pontos_no(R_["nivel_maximo"]) == 32, o, "são 12 itens, 84 escolhas e 32 pontos"); ver({h for h, x in ITENS.items() if x["tipo"] != "molde"} == set(H), o, "não tem as mesmas habilidades de habilidades.json"); nec = ler.le(ler.D / "necromante/arvore_livre.json"); dele = {e["id"] for x in nec["itens"].values() for es in x["ramos"].values() for e in es} | set(nec["itens"]) | set(nec["especializacoes"])
    for h, x in ITENS.items():
        ver([len(x["ramos"][r]) for r in RAMOS] == [2, 2, 3], h, "não tem 2 + 2 + 3"); ver(f'"{x["simbolo"]}"' in folha or x["simbolo"] in A["desenhos_por_fazer"], h, "ícone que não existe:", x["simbolo"]); ver(x["grupo"] in GRUPOS and set(x["funcoes"]) <= set(A["funcoes"]), h, "grupo ou função que não existe"); escreve(x["diz"], campos(h, 1, []))
        if h in H: ver(H[h]["nome"] == x["nome"] and H[h].get("recarga_s") == x["base"].get("recarga_s") and H[h].get("mana") == x["base"].get("mana"), h, "nome, mana ou recarga diferentes em habilidades.json")
        for k, v in x["graus"].items(): ver(all(b > a for a, b in zip(v, v[1:])) and len(v) >= 5, h, "graus que não sobem:", k)
        for es in x["ramos"].values():
            for e in es:
                i = e["id"]; t = escreve(e["texto"], e["muda"]) if all(c.partition(":")[0] in e["muda"] for c in re.findall(r"\{([^}]+)\}", e["texto"])) else None; ver(t, i, "o texto pede um número que não está em muda")
                ver(i not in vistos and i not in dele and i not in ITENS, i, "id repetido"); vistos.add(i); ver(t is None or len(t) <= 125, i, "texto comprido demais"); ver(not re.search(r"\d", re.sub(r"\{.*?\}", "", e["texto"])), i, "número escrito à mão no texto"); ver(e["simbolo"] in pal, i, "símbolo sem palavra:", e["simbolo"]); ver(set(e["etiquetas"]) <= set(A["etiquetas"]), i, "etiqueta que não existe")
    fam = [e["familia"] for e in ESP.values()]; ver(len(set(fam)) == 3 and not set(ESP) & dele, o, "especializações repetidas"); ver(all(e["texto"] and e["custa"] for e in ESP.values()), o, "especialização sem preço")
    if DOC.exists(): ver(f"<!-- ESCOLHAS -->\n{md_escolhas().strip()}\n<!-- FIM ESCOLHAS -->" in DOC.read_text(), o, "tabela velha. Rode livro/livre_fogo.py --textos")
def md_escolhas():
    o = []
    for h, x in ITENS.items():
        g1 = campos(h, 1, []); t = re.sub(r"\{(\w+)(:%)?\}", lambda m: f"{num(x['graus'][m[1]][0])} a {num(x['graus'][m[1]][4])}" if m[1] in x["graus"] else num(g1[m[1]] * (100 if m[2] else 1)) + ("%" if m[2] else ""), x["diz"]); c = [f"{num(x['base'].get('mana', 0))} de mana"] * ("mana" in x["base"]) + [f"recarga de {num(x['base'].get('recarga_s', 0))} s"] * ("recarga_s" in x["base"])
        o.append(f"#### {x['nome']}\n**{GRUPOS[x['grupo']]['nome']}, abre no nível {abre(h)}" + (f"; {', '.join(c)}" if c else "") + f".** {t}.\n\n| Quando | Escolha uma | O que faz | id |\n|---|---|---|---|")
        for q, es in x["ramos"].items():
            for i, e in enumerate(es): o.append(f"| {('**' + {'ajuste_1': 'Ajuste 1', 'ajuste_2': 'Ajuste 2', 'transformacao': 'Transformação'}[q] + f'**, nível {abre(h, q)}') if not i else ''} | {e['nome']} | {escreve(e['texto'], e['muda'])} | `{e['id']}` |")
        o.append("")
    return "\n".join(o)
def grava(**t):
    x = DOC.read_text()
    for a, v in t.items(): i, z = f"<!-- {a} -->", f"<!-- FIM {a} -->"; x = x[:x.index(i) + len(i)] + "\n" + v.strip() + "\n" + x[x.index(z):]
    DOC.write_text(x)
if __name__ == "__main__":
    v = sys.argv[1:]; g = "--grava" in v; ruim = []
    if "--textos" in v: grava(ESCOLHAS=md_escolhas()); sys.exit(0)
    liga()
    if "--troca" in v: t, r = troca(); print(t); ruim += r; g and grava(TROCA=t)
    elif "--lados" in v: t, r = lados(); print(*t.values(), sep="\n\n"); p = partes(); print(p); ruim += r; g and grava(ARMAS=t["arma"], ESPECS=t["esp"], SUPREMAS=t["sup"], HABS=t["hab"], PARTES=p)
    elif "--contra" in v: t, r = contra(); print(t); ruim += r; g and grava(CONTRA=t)
    elif "--luta" in v: import luta_fogo; t, r = luta_fogo.tabela(); print(t); ruim += r; g and grava(LUTA=t)
    else: R = mede(); a, b, c, usa, r = tabelas(R); ruim += r; print(a, b, c, [(round(x), k) for x, k in usa[:22]], sep="\n"); g and grava(PIOR=a, MEIO=b, QUAIS=c)
    if g: grava(ESCOLHAS=md_escolhas())
    print("PASSOU" if not ruim else "\n".join(["POR CORRIGIR:"] + ruim)); sys.exit(bool(ruim))
