#!/usr/bin/env python3
"""Conta o dano de cada build e tenta quebrar o jogo. Lê só livro/dados/ (por classe) e os números de projeto/dados/.
  simular.py           tabela, e a procura da pior combinação
  simular.py --grava   escreve as tabelas em livro/combate.md
  simular.py --ver ID  abre a conta de uma build
  simular.py --curto   uma linha por build e a conta entre classes
  simular.py CLASSE    outra classe, quando ela tiver builds
É conta, não medida: quem confirma é o piloto. O modelo e o erro dele estão em combate.md."""
import json, math, random, statistics as st, sys
import ler
from ler import AQUI, jogo, le
PROJ = AQUI.parent / "projeto/dados"
CLASSE = next((c for c in ler.classes() if c in sys.argv), "necromante")
HAB, ARV, ARMA, ARMD, POD, UNI, CONJ, BUILD = (ler.catalogo(CLASSE, n) for n in "habilidades arvore armas armaduras poderes unicos conjuntos builds".split())
EST = ler.comum("estados")["itens"]
COMB, ATR, INV, PEC, ELE = (jogo(n) for n in "combate atributos invernos pecas elementos".split())
RPG, REG = le(PROJ / "rpg.json"), le(PROJ / "regras.json")
NIVEIS = (5, 10, 20, 30)
INVV, INVD = INV["vida_vezes"], INV["dano_vezes"]
# ---- medido no jogo (combate.md velho, partida do piloto mediano)
GOLPES_S, ALVOS, DE_PE, GOLPE = 0.49, 1.29, 5.4, 15.0
LAC_CADA = 8.5 / DE_PE            # dano por segundo de um lacaio, sem nível
LIVRE = GOLPES_S * 0.48           # parte do tempo em que ele está a bater
FOCO = 0.6                        # numa pessoa comum, esta parte do dano; o resto vai para as outras. No chefe, tudo
ORCA = 1.3                        # calor por segundo que sobra para habilidade
ULT_S = {"g": 45.0, "1": 60.0}    # uma Ultimate a cada tantos segundos: 30 pontos de barra
# etapa: nível da peça, poderes vestidos, joias do conjunto, extras por peça, Inverno, força, atributo fora de Vigor
ETAPA = {5: (1.5, 0, 0, 0.7, 0, 2), 10: (3, 3, 0, 1, 1, 3), 20: (5, 6, 2, 1.5, 3, 4), 30: (6, 6, 4, 2, 6, 4)}
# habilidade: dano por grau, pessoas em grupo, pessoas sozinho
def _d(h, f): x = HAB[h]; return [f(x, i) for i in range(3)]
_g = lambda x, c, i: x["por_grau"][c][i]
_e = lambda h: RPG["habilidades"][h]["por_grau"]["dano"]
_va = HAB["vala_comum"]
_of, _di, _os = HAB["oficio_de_trevas"], HAB["dia_de_ira"], HAB["ossario_aberto"]
GOLPES_H = {"estalar": (_e("estalar"), 2.9, 1), "sopro": (_e("sopro"), 2.6, 1),
 "estilhaco": (_d("estilhaco", lambda x, i: _g(x, "dano", i)), 1.9, 1), "mo_de_ossos": (_d("mo_de_ossos", lambda x, i: _g(x, "dano", i)), 3.0, 1),
 "corrente": (_d("corrente", lambda x, i: _g(x, "dano", i)), 3.0, 1), "bolor": (_d("bolor", lambda x, i: _g(x, "dano_por_s", i) * x["dura_s"]), 2.4, 1),
 "tirar_o_calor": (_d("tirar_o_calor", lambda x, i: _g(x, "dano_por_s", i) * x["segura_s"]), 1, 1),
 "vela_posta": (_d("vela_posta", lambda x, i: _g(x, "dano", i) * _g(x, "dura_s", i) * .5), 1.5, .9),
 "apagar": (_d("apagar", lambda x, i: x["dano"] + 5 * _g(x, "resto_vezes", i)), 3.2, 1),
 "rasto_de_cera": (_d("rasto_de_cera", lambda x, i: x["dano_por_s"] * x["arde_s"]), 2.2, .7),
 # a Ceifa ocupa o tempo de meio golpe comum
 "ceifa": (_d("ceifa", lambda x, i: 5 * (_g(x, "golpe_vezes", i) - .5) * DE_PE), 1.5, 1),
 # Ultimates: dano de um uso inteiro
 "oficio_de_trevas": ([_of["velas"] * _of["dano"] + _of["ultima"]["dano"] * .7], 2.4, 1), "dia_de_ira": ([_di["dano"] * _di["dura_s"] / _di["a_cada_s"]], 1, 1),
 "ossario_aberto": ([_os["dano"] * _os["dura_s"] / _os["a_cada_s"]], 2.0, .9), "vala_comum": ([_va["dano_por_s"] * _va["dura_s"]], 2.6, 1), "noite_branca": ([0], 1, 1), "cabido": ([0], 1, 1)}
REC_BASE = {"estalar": 10.0, "sopro": 10.0, "cortejo": 30.0, "avancar": 12.0, "vala": 18.0, "mortalha": 22.0}
CUSTO_BASE = {"sopro": 12, "cortejo": 12, "vala": 10, "estalar": 8}   # o Estalar gasta um lacaio, e erguer outro custa 8
DE_CORPO = {"estalar", "cortejo", "cova_a_cova", "ossario_aberto", "vala_comum"}
PAPEL_ESTADO = {"queimadura": "fogo", "veneno": "podridao", "sangramento": "osso"}

class Soma:
    """Junta as contas dos catálogos, já no cenário pedido: @g grupo de 5, @1 uma pessoa."""
    def __init__(s, cen): s.c, s.d, s.regra = cen, {}, {}
    def poe(s, conta, peso=1.0, nivel=0.0, regra=False):
        for k, v in conta.items():
            k, _, c = k.partition("@")
            if c and c != s.c: continue
            if k.endswith("_n") : k, v = k[:-2], v * nivel
            if k == "risco": s.d[k] = s.d.get(k, 1) * v; continue
            v *= peso
            if regra and (k in ("golpe", "lac", "hab", "tudo") or k.startswith("h:")): s.regra[k] = s.regra.get(k, 1) * max(0, 1 + v)
            else: s.d[k] = s.d.get(k, 0) + v
    def g(s, k): return s.d.get(k, 0)
    def r(s, *ks, com=1.0):
        "os multiplicadores de regra, com teto; com = o que os grupos 2 a 4 já multiplicam. O que passa do joelho conta pela metade"
        p = 1
        for k in ks: p *= s.regra.get(k, 1)
        p = min(p, COMB["tetos"]["regra_habilidade_vezes" if "hab" in ks else "regra_vezes"]); j = COMB["tetos"]["joelho_vezes"]; t = p * com
        return p if t <= j else p * (j + (t - j) * .5) / t

def graus_em(lista, nivel, nomes=True):
    g = {}
    for i, n in enumerate(lista):
        if i + 2 <= nivel or (nomes and nivel >= 30): g[n] = g.get(n, 0) + 1
    for n, a in ARV.items():
        if a.get("gratis") and a["nivel"] <= nivel: g[n] = g.get(n, 0) + 1
    return g

def monta(b, nivel):
    """Do que a build é no fim, tira o que já se tem neste nível."""
    il, npod, nconj, ext, inv, f = ETAPA[nivel]
    g = graus_em(b["arvore"], nivel)
    habs = [h for h in b["habilidades"] if g.get(h)]
    for h in ("estalar", "avancar", "cortejo"):
        if len(habs) < (3 if nivel < 10 else 4) and h not in habs and g.get(h): habs.append(h)
    return dict(g=g, habs=habs, il=il, npod=npod, nconj=nconj, ext=ext, inv=inv, f=f, nivel=nivel)

def conta(b, nivel, cen, base=False):
    m = monta(b, nivel); g, il = m["g"], m["il"]; S = Soma(cen); dele = lambda n: g.get(n, 0)
    pecas = b["pecas"]; arma = pecas["arma"]; fam = ARMA[arma["familia"]]; tipo = ARMA[fam["tipo"]]
    # ---- junta
    for n, k in g.items():
        a = ARV[n]
        if a["tipo"] == "passiva": S.poe(a["conta"], k)
        elif a["tipo"] == "caminho": S.poe(a["conta"], 1, regra=True)
        elif a["tipo"] == "variacao" and (a["de"] in m["habs"] or a["de"] in b["ultimate"]): S.poe(HAB[a["de"]]["letras"][n]["conta"], 1, regra=True)
        elif a["tipo"] == "habilidade" and n in m["habs"] or a["tipo"] == "ultimate" and n in b["ultimate"]:
            S.poe(HAB[n].get("conta", {}), 0.8 + 0.2 * k if a["tipo"] == "habilidade" else 1, regra=True)
    S.poe(tipo["conta"], 1, regra=True)
    ordem = [s for s in ("arma", "peito", "cabeca", "bracos", "pernas", "pes") if s in pecas]
    unico = {s for s in pecas if pecas[s].get("unico")}
    usados = 0
    for s in ordem:
        p = pecas[s]
        if s in unico:
            if nivel >= 20: S.poe(UNI[p["unico"]]["conta"], 1, regra=True)
        elif usados < m["npod"]: S.poe(POD[p["poder"]]["conta"], 1, regra=True); usados += 1
        if s != "arma": S.poe(ARMD[p["familia"]]["conta"], 1, il)
    mao = pecas.get("mao_esquerda")
    if mao and nivel >= 10:
        S.poe(ARMA[ARMA[mao["familia"]]["tipo"]]["conta"], 1, regra=True)
        if mao.get("unico") and nivel >= 30: S.poe(UNI[mao["unico"]]["conta"], 1, regra=True)
    linhas = [ARMD[pecas[s]["familia"]]["linha"] for s in ordem if s != "arma"]
    for l in set(linhas):
        if linhas.count(l) >= 3 and nivel >= 10: S.poe(ARMD[l]["conta"], 1, regra=True)
    for c, n in b["conjunto"].items():
        if m["nconj"] >= 2: S.poe(CONJ[c]["conta_2"], 1, regra=True)
        if m["nconj"] >= 4 and n == 4: S.poe(CONJ[c]["conta_4"], 1, regra=True)
    # ---- atributos: a peça dá, o cartão e o Caminho somam
    at = dict.fromkeys(ATR["lista"], 10.0)
    if nivel >= 10:
        por = {10: 0, 20: 2.5, 30: 3.5}[nivel]
        for s in ordem: at[pecas[s]["atributo"]] += por * (1.0 if s != "arma" else 1.5)
        pr = [n[5:] for n in g if n.startswith("voto_")]
        alvo = ARV["voto_" + pr[0]]["atributo"] if pr else "saber"
        at[alvo] += 3 * ((nivel - 5) // 5) + 3
        for v in at: at[v] = min(at[v], 50)
    lim = lambda a, x: next((v for q, v in reversed([(25, x[0]), (40, x[1])]) if at[a] >= q), 0)
    # ---- extras de peça: os que a build pede, em sorteio médio
    q = 0.6 + 0.2 * il; ex = {}
    for s in ordem:
        l = pecas[s]["linha"]
        fx = PEC["extras"].get("dano_de_elemento_pct" if l.startswith("dano_de_") else "resiste_a_pct" if l.startswith("resiste_a_") else l, {}).get("faixa", [1, 2])
        ex[l] = ex.get(l, 0) + sum(fx) / 2 * q * min(1, m["ext"])
    geral = max(0, m["ext"] - 1) * 6 * q * 6 * .45
    # ---- crítico
    cr = COMB["critico"]
    ch = cr["chance_base_pct"] + S.g("chance") + ex.get("critico_chance_pct", 0)
    chg = min(ch + S.g("chance_golpe"), cr["chance_teto_pct"]); chh = min(ch + lim("saber", tuple(l[1]["critico_chance_habilidade"] for l in ATR["lista"]["saber"]["limiar"])), cr["chance_teto_pct"]); chl = min(ch, cr["chance_teto_pct"])
    dc = cr["dano_base_pct"] + S.g("critd") + ex.get("critico_dano_pct", 0)
    dcg = min(dc + lim("forca", tuple(l[1]["critico_dano_golpe"] for l in ATR["lista"]["forca"]["limiar"])), cr["dano_teto_pct"]); dch = min(dc, cr["dano_teto_pct"])
    vz = lambda c, d, ce=0: 1 + (c + (100 - c) * ce) / 100 * d / 100
    # ---- vulnerável: quanto do tempo, e quanto vale
    up = 1 - math.exp(-(S.g("vuln") + (.12 if arma.get("elemento") == "frio" else 0) + .05))   # quem já está não fica duas vezes
    vu = 1 + up * min(20 + S.g("em_vuln") + ex.get("em_vulneravel_pct", 0), COMB["tetos"]["vulneravel_grupo_pct"]) / 100
    # ---- elemento
    el = arma.get("elemento") or tipo.get("elemento"); hel = {}
    for h in m["habs"]:
        e = HAB[h]["elemento"]
        for s in pecas.values():
            if s.get("na_habilidade") == h and nivel >= 10: e = POD[s["poder"]].get("elemento", e)
        if h == "estalar" and dele("voto_pira") and e == "osso": e = "fogo"
        hel[h] = e
    preco = lambda e: 1 if not e or e == "osso" else COMB["preco_do_elemento"]
    dano_el = lambda e: ex.get("dano_de_" + e, 0) if e else 0
    # ---- sinergia: o que ele produz, e que habilidade o aproveita (crítico certo)
    faz = set(tipo["produz"]) | {ELE["elementos"].get(el or "osso", {}).get("poe")}
    for h in m["habs"]: faz |= set(HAB[h]["produz"]) | {ELE["elementos"][hel[h]].get("poe")}
    for s in pecas.values():
        if s.get("poder") and nivel >= 10: faz |= set(POD[s["poder"]]["produz"])
    if faz & {"congelamento", "atordoamento"}: faz.add("vulneravel")
    if cen == "1": faz -= {k for k, x in EST.items() if x["grupo"] == "trava"}      # no chefe a trava só enche a barra
    aceso = min(1, (.6 if el == "fogo" else 0) + sum(.45 for h in m["habs"] if hel[h] == "fogo" and h != "apagar"))
    # ---- grupo 1, 2 e 3
    lv = nivel - 1; ln = fam["linha_por_nivel"]
    B = lambda *x: 1 + sum(x) / 100
    com = ex.get("dano_pct", 0) + geral
    c_g = B(S.g("arv_golpe")) * B(.6 * (at["forca"] - 10), .15 * (at["saber"] - 10)) * vu
    c_h = B(S.g("arv_hab")) * B(.6 * (at["saber"] - 10), .15 * (at["saber"] - 10)) * vu
    c_l = B(S.g("arv_lac")) * B(.4 * (at["comando"] - 10), .15 * (at["saber"] - 10)) * vu
    b_g = B(6 * lv, ln.get("dano_pct", 0) * il, com, dano_el(el)) * B(S.g("arv_golpe")) * B(.6 * (at["forca"] - 10), .15 * (at["saber"] - 10))
    b_h = lambda e: B(6 * lv, ln.get("dano_pct", 0) * il * .5, ln.get("habilidade_pct", 0) * il, ex.get("habilidade_pct", 0), com, dano_el(e)) * B(S.g("arv_hab")) * B(.6 * (at["saber"] - 10), .15 * (at["saber"] - 10))
    b_l = B(6 * lv, ln.get("lacaio_dano_pct", 0) * il, S.g("num_lac"), ex.get("lacaio_dano_pct", 0), com) * B(S.g("arv_lac")) * B(.4 * (at["comando"] - 10), .15 * (at["saber"] - 10))
    corpos = 1 + S.g("corpos")
    # ---- habilidades: recarga, calor e tempo de gesto
    rec = 1 - min(S.g("rec") + ex.get("recarga_pct", 0), COMB["tetos"]["recarga_pct"]) / 100
    pares, gasto, gesto = [], 0, 0
    peso = COMB["muitas_de_ferir"]["recarga_vezes"][sum("fere" in HAB[h]["papel"] for h in m["habs"])]
    for i, h in enumerate(m["habs"]):
        k = min(dele(h), 3) - 1; x = HAB[h]
        r = x.get("recarga_s") or x.get("por_grau", {}).get("recarga_s", [REC_BASE.get(h, 10)] * 3)[k]
        r = max(r * rec, COMB["tetos"]["recarga_minima_s"]) * peso + 2.0
        if h == next(iter(b["habilidades"])) and S.g("dobra_1"): r *= .8
        c = x.get("calor", CUSTO_BASE.get(h, 0)) * (1 + max(-1, S.g("custo")))
        gasto += c / r * (1.7 if h == 'estalar' and dele('voto_pira') else 1); gesto += (x.get("efeito_s", .55) + x.get("segura_s", 0)) / r; pares.append((h, k, r, c))
    renda = max(.3, ORCA + min(S.g("calor_s"), COMB["por_segundo"]["calor_devolvido_em_10_s"] / 10) - S.g("custo_golpe") * .5)
    paga = min(1, renda / gasto) if gasto else 1
    det = {}; H = 0
    ch_h = vz(chh, dch)
    for h, k, r, c in pares:
        if h not in GOLPES_H: continue
        d, ag, a1 = GOLPES_H[h]; e = hel[h]
        dano = d[k] * (ag if cen == "g" else a1) / r * (paga if c else 1)
        if h == "ceifa":
            v = dano * b_l * vz(chl, dch, .3) * S.r("lac", "h:ceifa", "tudo", com=c_l) * (0 if dele("voto_silencio") else 1)
        else: v = dano * b_h(e) * vz(chh, dch, .55 if faz & set(HAB[h]["aproveita"]) else 0) * (aceso if h == "apagar" else 1) * preco(e) * S.r("hab", "h:" + h, "tudo", com=c_h) * (corpos if h in DE_CORPO else 1)
        det[h] = v * vu
    u = next(iter(b["ultimate"])); ult = uso = 0
    if dele(u):
        x = HAB[u]; d, ag, a1 = GOLPES_H[u]; e = x["elemento"]; cresce = 1 + S.g("ultv") + S.g("ult")
        uso = d[0] * (ag if cen == "g" else a1) * b_h(e) * ch_h * preco(e) * S.r("hab", "tudo", com=c_h) * cresce * vu
        if cen == "1": uso = min(uso, COMB["ultimate"]["teto_por_uso_em_chefe_pct"] / 100 * 300 * (1 + .17 * m["f"]) * INVV[m["inv"]])
        ult = det["ultimate"] = uso / ULT_S[cen]
    if S.g("extra_hab"): det["outros"] = S.g("extra_hab") * .3 * b_h(None) * ch_h * S.r("tudo") * vu
    # ---- golpe
    gp = tipo["golpe"]; media = st.mean(gp["combo"])
    if "velas" in tipo: media = (media * 7 + tipo["velas"]["golpe_vezes"]) / 8
    alvos = tipo["cobre_em_5"] if cen == "g" else 1
    if fam["tipo"] == "gadanha": media *= 1.2
    livre = LIVRE * (.75 + .25 * max(0, 1 - gesto * 1.2)) * (1.05 if cen == "g" else 1.25)
    golpe = GOLPE * media / gp["ciclo_s"] * livre * alvos * b_g * preco(el) * vz(chg, dcg, .08 if nivel >= 10 else 0) * S.r("golpe", "tudo", com=c_g) * vu
    # ---- lacaios
    pe = {5: .8, 10: .9}.get(nivel, 1)     # menos contas no começo
    lac = pe * DE_PE * LAC_CADA * b_l * vz(chl, dch, {0: 0, 1: .06, 2: .1}[lim("comando", (1, 2))]) * S.r("lac", "tudo", com=c_l) * (1 + S.g("tamanho") * {5: .3, 10: .6}.get(nivel, 1)) * vu * (1 + S.g("corpos") * .5)
    chao = S.g("chao") * b_h("podridao") * S.r("hab", "tudo") * vu * (corpos)
    # ---- estados: o que se perde porque a pessoa cai antes
    vida = 45 * (1 + .17 * m["f"]) * INVV[m["inv"]] if cen == "g" else 300 * (1 + .17 * m["f"]) * INVV[m["inv"]]
    direto = golpe + sum(det.values()) + lac + chao
    cai = vida / (direto / (2.2 if cen == "g" else 1))
    def fica(e): d = EST[e]["dura_s"]; return cai / (cai + d * .6)
    estd = 0
    def fere(e, v, extra=0):
        if e == "fogo": return v * (.3 * fica("queimadura")) * (1 + S.g("est_fogo") + S.g("est"))
        if e == "podridao": return v * (.3 * fica("veneno") + (.05 if cen == "g" else 0)) * (1 + S.g("est"))
        if e == "raio": return v * ((.3 * .6 if cen == "g" else 0) * (1 + S.g("est_raio") + S.g("est")))
        if e in (None, "osso"): return v * chh / 100 * .2 * 1.4 * fica("sangramento") * (1 + S.g("est_osso"))
        return 0
    estd += fere(el, golpe)
    if fam["tipo"] == "gadanha" or S.g("est_golpe"): estd += golpe * (.2 * 1.4 * (fam["tipo"] == "gadanha") * .6 + .2 * S.g("est_golpe")) * fica("sangramento") * (1 + S.g("est_osso"))
    for h, v in det.items(): estd += fere(hel.get(h, "osso"), v)
    if any(s.get("na_habilidade") == "erguer" for s in pecas.values()) and nivel >= 10:
        e = next(POD[s["poder"]]["elemento"] for s in pecas.values() if s.get("na_habilidade") == "erguer"); lac *= preco(e); estd += fere(e, lac)
        if e == "frio": lac *= 1.04
    # ---- aguenta
    red = min(S.g("red") * (1 if nivel >= 10 else .7) , COMB["tetos"]["reducao_dano_pct"])
    vida_ele = (100 + 6 * lv + 10 * 0 + S.g("vida") * 1 + ex.get("calor_maximo", 0)) * (1 + .006 * (at["vigor"] - 10))
    soz = 1.45 if dele("voto_silencio") else 1.0
    golpe_deles = 13 * (1 + .36 * m["f"]) * INVD[m["inv"]]
    ehp = vida_ele / (1 - red / 100) * (1 + S.g("cura") * .12)
    aguenta = ehp / (golpe_deles * .42 * soz * S.d.get("risco", 1))
    tot = golpe + sum(det.values()) + lac + chao + estd
    dur = HAB[u].get("dura_s", 8); ex_l = {"cabido": lac * (1.7 / HAB["cabido"]["batida_s"] - 1) * dur, "noite_branca": tot * .35 * dur}.get(u, 0) if dele(u) else 0   # o que estas duas fazem os outros ferirem
    janela = 1 + (uso + ex_l) / ((tot - ult) * dur)
    pico = 0; ult += ex_l / ULT_S[cen]; tot += ex_l / ULT_S[cen]; det["ultimate"] = ult
    for h, k, r, c in pares:
        if h in GOLPES_H and h != "ceifa": pico = max(pico, GOLPES_H[h][0][k] * b_h(hel[h]) * (1 + dch / 100) * S.r("hab", "h:" + h, "tudo") * 1.2)
    pico = max(pico, GOLPE * max(gp["combo"] + [tipo.get("velas", {}).get("golpe_vezes", 0)]) * b_g * (1 + dcg / 100) * S.r("golpe", "tudo") * 1.2)
    return dict(ult=ult, ult_uso=min(uso + ex_l, COMB["ultimate"]["teto_por_uso_em_chefe_pct"] / 100 * vida) if cen == '1' else uso, janela=janela, total=tot, golpe=golpe, hab=sum(det.values()) + chao, lac=lac, est=estd, aguenta=aguenta, pico=pico, cai=vida / (tot / (2.2 if cen == "g" else 1)), red=red, paga=paga, det=det, m=m, vu=vu, atr=at, chg=chg, chh=chh, dcg=dcg, vida=vida, regra=S.regra, d=S.d)

# ================= a procura do que quebra
CAMINHOS = [k for k, a in ARV.items() if a["tipo"] == "caminho"]
ULTIMATES = [k for k, a in ARV.items() if a["tipo"] == "ultimate"]
HABS = [k for k, a in ARV.items() if a["tipo"] == "habilidade"]
PASS = [k for k, a in ARV.items() if a["tipo"] == "passiva"]
ENC = ("arma", "cabeca", "peito", "bracos", "pernas", "pes")
GUME, PANO = PEC["vai_em"]["gume"], PEC["vai_em"]["pano"]
FAMS = {e: [k for k, x in ARMD.items() if x["o_que"] == "familia" and x["encaixe"] == e] for e in ENC[1:]}
FAMS["arma"] = [k for k, x in ARMA.items() if x["o_que"] == "familia" and ARMA[x["tipo"]]["o_que"] == "tipo"]
MAOS = [k for k, x in ARMA.items() if x["o_que"] == "familia" and ARMA[x["tipo"]]["o_que"] == "mao_esquerda"]
LIN = {e: [l for l, x in PEC["extras"].items() if e in x["sai_em"] and not l.startswith("resiste") and l not in ("xp_pct", "estado_menos_pct", "dano_de_elemento_pct")] for e in ENC}
SOLTOS = {"golpe", "critico", "sangramento", "conjurar", "colher", "erguer", "ultimate", "morte_de_lacaio", "morte", "uma_habilidade"}
def serve(p, b):
    "alguém nesta build usa o poder?"
    m = POD[p]["muda"]; proc = b["caminho"] == "voto_procissao"
    if proc and m == "colher": return False
    if b["caminho"] == "voto_silencio" and "lacaio" in POD[p]["aproveita"] or b["caminho"] == "voto_silencio" and m in ("morte_de_lacaio", "erguer"): return False
    return m in SOLTOS or m in b["habilidades"] or m == ARMA[b["pecas"]["arma"]["familia"]]["tipo"]
def gasta(b, quer, pontos=32):
    """Põe os pontos na ordem do que se quer, abrindo antes o que cada nó pede. É a mesma regra da tela."""
    g, ordem, gastos = {}, [], 0
    tem = lambda n, nv: g.get(n, 0) + (1 if ARV[n].get("gratis") and ARV[n]["nivel"] <= nv else 0)
    cheia = []
    for n in quer:
        for p in ARV[n]["pede"]:
            if p not in cheia: cheia.append(p)
        cheia.append(n)
    for i in range(pontos):
        nv = min(30, i + 2)
        for n in cheia + PASS + list(b["habilidades"]):
            a = ARV[n]
            if a["nivel"] > nv or a["gastos"] > gastos or tem(n, nv) >= a["graus"] or any(tem(p, nv) < q for p, q in a["pede"].items()): continue
            if a["tipo"] == "variacao" and any(ARV[x].get("de") == a["de"] for x in g if x != n): continue
            g[n] = g.get(n, 0) + 1; gastos += 1; ordem.append(n); break
    return ordem
def _u(r): u = r.choice(ULTIMATES); return {u: r.choice(list(HAB[u]["letras"]))}
def nova(r):
    b = {"caminho": r.choice(CAMINHOS), "ultimate": _u(r), "habilidades": {}, "pecas": {}, "conjunto": {}}
    for h in r.sample(HABS, 4): b["habilidades"][h] = r.choice(list(HAB[h]["letras"]))
    for e in ENC: b["pecas"][e] = {"familia": r.choice(FAMS[e]), "atributo": r.choice(ATR["nas_pecas"]["encaixes"][e]), "linha": r.choice(LIN[e])}
    b["conjunto"] = {r.choice(list(CONJ)): 4}
    b["_p"] = r.sample(PASS, len(PASS)); arruma(b, r); return b
def arruma(b, r):
    "conserta o que a troca deixou impossível, e gasta os pontos"
    um = False; usados = set()
    tipo = ARMA[ARMA[b["pecas"]["arma"]["familia"]]["tipo"]]
    if tipo["maos"] == 1: b["pecas"].setdefault("mao_esquerda", {"familia": r.choice(MAOS)})
    else: b["pecas"].pop("mao_esquerda", None)
    for e in ENC:
        p = b["pecas"][e]; u = p.get("unico")
        if u and not um and UNI[u]["familia"] == p["familia"]: um = True; p.pop("poder", None); continue
        p.pop("unico", None)
        lado = "gume" if e in GUME else "pano"
        ok = lambda q: q in POD and POD[q]["vai_em"] in (lado, "qualquer") and q not in usados and serve(q, b) and not q.startswith("rubrica")
        if not ok(p.get("poder")): p["poder"] = r.choice([q for q in POD if ok(q)])
        usados.add(p["poder"])
    if b["caminho"] == "voto_procissao" and b["habilidades"].get("sopro") == "sopro_que_colhe": b["habilidades"]["sopro"] = "geada"
    b["arvore"] = gasta(b, [b["caminho"]] + list(b["habilidades"]) + list(b["ultimate"]) + list(b["habilidades"].values()) + list(b["ultimate"].values()) + b["_p"][:9] + list(b["habilidades"]) * 2 + b["_p"][9:] * 2)
def troca(b, r):
    b = json.loads(json.dumps(b)); q = r.random()
    if q < .22:
        h = list(b["habilidades"].items()); i = r.randrange(4); n = r.choice([x for x in HABS if x not in b["habilidades"]]); h[i] = (n, r.choice(list(HAB[n]["letras"]))); b["habilidades"] = dict(h)
    elif q < .32: h = r.choice(list(b["habilidades"])); b["habilidades"][h] = r.choice(list(HAB[h]["letras"]))
    elif q < .37: b["caminho"] = r.choice(CAMINHOS)
    elif q < .40: b["ultimate"] = _u(r)
    elif q < .46: b["pecas"]["arma"]["familia"] = r.choice(FAMS["arma"]); b["pecas"].pop("mao_esquerda", None)
    elif q < .50: e = r.choice(["frio", "fogo", "raio", "podridao", None]); b["pecas"]["arma"].pop("elemento", 0); b["pecas"]["arma"].update({"elemento": e} if e else {})
    elif q < .62: e = r.choice(ENC); b["pecas"][e].pop("unico", 0); b["pecas"][e]["poder"] = r.choice(list(POD))
    elif q < .70:
        u = r.choice([k for k, x in UNI.items() if x["encaixe"] in ENC]); e = UNI[u]["encaixe"]
        for p in b["pecas"].values(): p.pop("unico", 0)
        b["pecas"][e].update(unico=u, familia=UNI[u]["familia"])
    elif q < .78: e = r.choice(ENC[1:]); b["pecas"][e]["familia"] = r.choice(FAMS[e])
    elif q < .86: e = r.choice(ENC); b["pecas"][e]["linha"] = r.choice(LIN[e]); b["pecas"][e]["atributo"] = r.choice(ATR["nas_pecas"]["encaixes"][e])
    elif q < .90: c = r.sample(list(CONJ), 2); b["conjunto"] = {c[0]: 4} if r.random() < .5 else {c[0]: 2, c[1]: 2}
    elif q < .92 and "mao_esquerda" in b["pecas"]: b["pecas"]["mao_esquerda"] = {"familia": r.choice(MAOS)}
    else: i, j = r.randrange(9), r.randrange(len(PASS)); b["_p"][i], b["_p"][j] = b["_p"][j], b["_p"][i]
    arruma(b, r); return b
def quebra(nivel, alvo, voltas=14, passos=1400, semente=1):
    r = random.Random(semente); melhor = None
    nota = (lambda b: conta(b, nivel, "g")["aguenta"]) if alvo == "aguenta" else (lambda b: conta(b, nivel, alvo)["total"])
    for v in range(voltas):
        b = nova(r); n = nota(b); t = .05
        for i in range(passos):
            c = troca(b, r); m = nota(c)
            if m > n * (1 - t * (1 - i / passos) * r.random()): b, n = c, m
        if not melhor or n > melhor[0]: melhor = (n, b)
    return melhor
def diz(b):
    p = b["pecas"]
    return ", ".join([ARV[b["caminho"]]["nome"], *[f'{HAB[h]["nome"]} ({HAB[h]["letras"][v]["nome"]})' for h, v in b["habilidades"].items()], *[f'Ultimate {HAB[h]["nome"]} ({HAB[h]["letras"][v]["nome"]})' for h, v in b["ultimate"].items()]]) + "; " + ", ".join([ARMA[p["arma"]["familia"]]["nome"] + (" de " + p["arma"]["elemento"] if p["arma"].get("elemento") else "")] + [(UNI[x["unico"]] if x.get("unico") else POD[x["poder"]])["nome"] for x in p.values() if x.get("unico") or x.get("poder")]) + "; " + ", ".join(CONJ[c]["nome"] + f" {n}" for c, n in b["conjunto"].items())
# ================= tabelas
def tabela(nivel):
    r = {k: {c: conta(b, nivel, c) for c in "g1"} for k, b in BUILD.items()}
    med = {c: st.median(x[c]["total"] for x in r.values()) for c in "g1"}
    ag = st.median(x["g"]["aguenta"] for x in r.values()); return r, med, ag
def nota_geral(x, med): return (x["g"]["total"] / med["g"] + x["1"]["total"] / med["1"]) / 2
def referencia(nivel=6):
    """O herói de hoje no vale: cajado, sem Caminho nem poder. Contra o medido."""
    b = {"caminho": "voto_pira", "ultimate": {"cabido": "cabido_em_roda"}, "habilidades": {"estalar": "estouro_largo", "avancar": "cerco", "cortejo": "cortejo_curto"}, "conjunto": {}, "arvore": [], "pecas": {"arma": {"familia": "baculo", "atributo": "forca", "linha": "dano_pct"}}}
    ETAPA[1], ETAPA[6] = (0, 0, 0, 0, 0, 0), (2, 0, 0, 0, 0, 2); return conta(b, nivel, "g"), conta(b, nivel, "1")
def medidas():
    g, u = referencia(); base = u["total"]; F = 1 + .17 * 2; lin = []
    for n, v, t in (("Ajudante", 30, 2.0), ("Restolha", 30, 2.1), ("Cepo", 60, 3.6), ("Domingos (chefe)", 330, 16.0)):
        c = v * F / base / (1 if v > 200 else FOCO); lin.append((n, t, c, (c / t - 1) * 100))
    return lin
def entre_classes():
    """Cada classe nua, no nível 1: a média das armas dela, as habilidades de ferir e quem a acompanha."""
    o = {}
    for c in ler.classes():
        f = ler.ficha(c); t = {k: x for k, x in ler.catalogo(c, "armas").items() if x["o_que"] == "tipo"}
        g = lambda x, cen: GOLPE * st.mean(x["golpe"]["combo"]) / x["golpe"]["ciclo_s"] * LIVRE * (x["cobre_em_5"] * 1.05 if cen == "g" else 1.25)
        if c == "necromante": h = {"g": 30 * 2.9 / 12, "1": 30 / 12}; comp = 8.5
        else:
            hs = ler.catalogo(c, "habilidades"); e = f["esboco"]; comp = e["companheiros"]
            h = {"g": sum(d * n / (hs[k]["recarga_s"] + 2) for k, (d, n) in e["habilidades"].items()), "1": sum(d / (hs[k]["recarga_s"] + 2) for k, (d, n) in e["habilidades"].items())}
        o[c] = {cen: st.mean(g(x, cen) for x in t.values()) + h[cen] + comp for cen in "g1"}
    return o
def md_classes():
    o = entre_classes(); b = o["necromante"]
    return "| Classe | Num só | Em cinco |\n|---|---|---|\n" + "\n".join(f"| {ler.ficha(c)['nome']} | {x['1']/b['1']*100:.0f}% | {x['g']/b['g']*100:.0f}% |" for c, x in o.items())
def md_ultimate():
    o = ["| Build | Ultimate | Ela soma, em cinco | Nos segundos dela | Num uso, em chefe |", "|---|---|---|---|---|"]
    for b in BUILD.values():
        u = next(iter(b["ultimate"])); fora = {u, *b["ultimate"].values()}
        x, y = conta(b, 30, "g"), conta(b, 30, "1"); sem = conta({**b, "arvore": [n for n in b["arvore"] if n not in fora]}, 30, "g")
        o.append(f"| {b['nome']} | {HAB[u]['nome']} | {(x['total'] / sem['total'] - 1) * 100:+.0f}% | {x['janela']:.1f} vezes o normal | {y['ult_uso'] / y['vida'] * 100:.0f}% da vida |".replace("+0%", "só defesa"))
    return "\n".join(o)
def md():
    o = []; w = o.append
    for nv in NIVEIS:
        r, med, ag = tabela(nv); f = ETAPA[nv]
        w(f"\n**Nível {nv}** (peça {f[0]:g}, {'vale' if not f[4] else 'Inverno ' + str(f[4])}). Meio: {med['1']:.0f} de dano por segundo em um, {med['g']:.0f} em cinco; aguenta {ag:.1f} s.\n")
        if nv != 30:
            w("| Build | Num só | Em cinco | Aguenta | Cai comum | forte | chefe |\n|---|---|---|---|---|---|---|")
            for k, x in r.items(): w(f"| {BUILD[k]['nome']} | {x['1']['total']/med['1']*100:.0f}% | {x['g']['total']/med['g']*100:.0f}% | {x['g']['aguenta']/ag*100:.0f}% | {cai(45,nv,x)} | {cai(120,nv,x)} | {cai(300,nv,x)} |")
        else:
            w("| Build | Num só | Em cinco | Média | Aguenta | Pico | Ele / habilidades / lacaios / estados | Cai comum | forte | chefe |\n|---|---|---|---|---|---|---|---|---|---|")
            for k, x in r.items():
                g = x["g"]; t = g["total"]; w(f"| {BUILD[k]['nome']} | {x['1']['total']/med['1']*100:.0f}% | {t/med['g']*100:.0f}% | **{nota_geral(x,med)*100:.0f}%** | {g['aguenta']/ag*100:.0f}% | {x['1']['pico']:.0f} | {g['golpe']/t*100:.0f} / {g['hab']/t*100:.0f} / {g['lac']/t*100:.0f} / {g['est']/t*100:.0f}% | {cai(45,nv,x)} | {cai(120,nv,x)} | {cai(300,nv,x)} |")
    return "\n".join(o)
def cai(v, nv, x): return f"{v * (1 + .17 * ETAPA[nv][5]) * INVV[ETAPA[nv][4]] / x['1']['total'] / (1 if v > 200 else FOCO):.1f} s"
def md_quebra():
    o = ["| Nível | O que se procurou | Pior achada | Contra o meio | Num chefe, com a guarda | Teto |", "|---|---|---|---|---|---|"]; tudo = []
    for nv in (20, 30):
        r, med, ag = tabela(nv)
        for alvo, nome, m in (("1", "Dano num só", med["1"]), ("g", "Dano em cinco", med["g"]), ("aguenta", "Aguentar", ag)):
            n, b = quebra(nv, alvo); G = COMB["guarda_do_chefe"]; q = "–"; final = n / m
            if alvo == "1":
                f = ETAPA[nv]; lim = G["acima_de_pct_da_vida_por_s"] / 100 * 300 * (1 + .17 * f[5]) * INVV[f[4]]
                final = (min(n, lim) + max(0, n - lim) * G["conta"]) / m; q = f"{final*100:.0f}%"
            tudo.append(final); o.append(f"| {nv} | {nome} | {diz(b)} | {n/m*100:.0f}% | {q} | 150% |")
    return "\n".join(o), max(tudo)
if __name__ == "__main__":
    if "--ver" in sys.argv:
        k = sys.argv[-1]
        for nv in NIVEIS:
            for c in "g1":
                x = conta(BUILD[k], nv, c); print(nv, c, {a: round(x[a], 2) for a in ("total", "golpe", "hab", "lac", "est", "aguenta", "pico", "cai", "red", "paga", "vu", "chg", "chh", "dcg")}, {a: round(v, 1) for a, v in x["det"].items()}, {a: round(v, 2) for a, v in x["regra"].items()})
        sys.exit()
    g, u = referencia(1); t = g["golpe"] + g["hab"] + g["lac"]
    print("ref nível 1:", {a: round(g[a], 1) for a in ("golpe", "hab", "lac", "total")}, "num só", round(u["total"], 1))
    for n, m, c, e in medidas(): print(f"  {n}: medido {m} s, conta {c:.1f} s, erro {e:+.0f}%")
    T = md()
    if "--curto" not in sys.argv: print(T)
    ruim = [f"classe {c}: {cen} {v[cen]/entre_classes()['necromante'][cen]*100:.0f}%" for c, v in entre_classes().items() for cen in "g1" if not .85 <= v[cen] / entre_classes()["necromante"][cen] <= 1.2]
    print(md_classes()); print(md_ultimate())
    if "--curto" in sys.argv:
        R = {nv: tabela(nv) for nv in NIVEIS}
        for k in BUILD: print(f"{k:15}", "  ".join(f"{nota_geral(R[nv][0][k], R[nv][1])*100:4.0f}" for nv in NIVEIS), "| 30: um, cinco, aguenta", *(f"{v*100:4.0f}" for v in (R[30][0][k]["1"]["total"]/R[30][1]["1"], R[30][0][k]["g"]["total"]/R[30][1]["g"], R[30][0][k]["g"]["aguenta"]/R[30][2])))
    if "--quebra" in sys.argv:
        for nv in (20, 30):
            r, med, ag = tabela(nv)
            for alvo, m in (("1", med["1"]), ("g", med["g"]), ("aguenta", ag)):
                n, b = quebra(nv, alvo, 8, 1000); x = conta(b, nv, "g" if alvo == "aguenta" else alvo)
                print(f"\n{nv} {alvo} {n/m*100:.0f}%", diz(b)); print("  ", {a: round(x[a], 1) for a in ("golpe", "hab", "lac", "est", "aguenta", "red", "vu", "chg", "chh", "dcg")}, {a: round(v) for a, v in x["det"].items()}, {a: round(v, 2) for a, v in x["regra"].items()}, {a: round(v, 2) for a, v in x["d"].items()})
        sys.exit()
    for nv in NIVEIS:
        r, med, ag = tabela(nv)
        for k, x in r.items():
            z = nota_geral(x, med)
            if not .85 <= z <= 1.2: ruim.append(f"{k} no nível {nv}: média {z*100:.0f}%")
    print("\nFora de 85 a 120%:", ruim or "nenhuma")
    if "--rapido" not in sys.argv:
        Q, p = md_quebra(); print(Q); print("teto 150%:", "passou" if p <= 1.5 else "QUEBRADO")
        if "--grava" in sys.argv:
            c = AQUI / "combate.md"; s = c.read_text()
            for a, x in (("TABELA", T), ("CLASSES", md_classes()), ("ULTIMATE", md_ultimate()), ("QUEBRA", Q), ("MEDIDO", "| Quem | Medido | Conta | Erro |\n|---|---|---|---|\n" + "\n".join(f"| {n} | {m} s | {q:.1f} s | {e:+.0f}% |" for n, m, q, e in medidas()))):
                i, f = f"<!-- {a} -->", f"<!-- FIM {a} -->"; s = s[:s.index(i) + len(i)] + "\n" + x.strip() + "\n" + s[s.index(f):]
            c.write_text(s); print("combate.md escrito")
    sys.exit(1 if ruim else 0)
