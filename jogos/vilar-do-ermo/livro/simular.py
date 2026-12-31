#!/usr/bin/env python3
"""Conta o dano de cada build e tenta quebrar o jogo. Lê só livro/dados/ (por classe).
  Duas contas: a vida que se perde e se cura, e a mana que se ganha e se gasta.
  simular.py           tabela, e a procura da pior combinação
  simular.py --grava   escreve as tabelas em livro/combate.md
  simular.py --ver ID  abre a conta de uma build
  simular.py --etapa2  as seis builds e a pior combinação só com o que a etapa 2 tem; com --grava, escreve em lendarios-e-ultimate.md
  simular.py --curto   uma linha por build e a conta entre classes
  simular.py CLASSE    outra classe, quando ela tiver builds
É conta, não medida: quem confirma é o piloto. O modelo e o erro dele estão em combate.md."""
import json, math, random, statistics as st, sys
from multiprocessing import Pool
import ler
from ler import AQUI, jogo
CLASSE = next((c for c in ler.classes() if c in sys.argv), "necromante")
HAB, ARV, ARMA, ARMD, POD, UNI, BUILD = (ler.catalogo(CLASSE, n) for n in "habilidades arvore armas armaduras poderes unicos builds".split())
EST = ler.comum("estados")["itens"]
COMB, ATR, INV, PEC, ELE, REC = (jogo(n) for n in "combate atributos tormento pecas elementos recurso".split())
NIVEIS = (5, 10, 20, 30)
INVV, INVD = INV["vida_vezes"], INV["dano_vezes"]
# ---- medido no jogo (combate.md velho, partida do piloto mediano)
DE_PE, GOLPE = 5.4, 15.0
MAIS_MORTOS = .67                 # de 5,4 de pé em média até 9: as 7 contas cheias e os 2 do Cortejo
LAC_CADA = 8.5 / DE_PE            # dano por segundo de um lacaio, sem nível
# ---- suposto, até o piloto medir a B1a
BATE = {"perto": .45, "media": .50, "longe": .55}      # parte do tempo em que os golpes dele acertam
CORPOS_S = {"g": .25, "1": .05}                        # corpos por segundo que sobram com o exército cheio, e viram mana
QUEDAS_S = {"g": .33, "1": .03}                        # quedas por segundo em volta dele, de quem quer que seja
APANHA_S = .42                                         # golpes deles por segundo, no meio de cinco (medido antes da B1a)
MANA_S = {5: 3.1, 10: 3.2, 20: 3.45, 30: 3.75}
FOCO = 0.6                        # numa pessoa comum, esta parte do dano; o resto vai para as outras. No chefe, tudo
# nível: Poder da peça a dividir por 10, poderes vestidos, linhas por peça, Tormento, força da cidade
ETAPA = {5: (1.5, 0, 0.7, 0, 2), 10: (3, 1, 1, 1, 3), 15: (3, 2, 1.2, 2, 3), 20: (5, 4, 1.5, 3, 4), 30: (6, 6, 2, 6, 4)}
# habilidade: dano por grau, pessoas em grupo, pessoas sozinho
def _d(h, f): x = HAB[h]; return [f(x, i) for i in range(3)]
_g = lambda x, c, i: x["por_grau"][c][i]
_e = lambda h: HAB[h]["por_grau"]["dano"]
_va = HAB["vala_comum"]
_of, _di, _os = HAB["oficio_de_trevas"], HAB["dia_de_ira"], HAB["ossario_aberto"]
GOLPES_H = {"estalar": (_e("estalar"), 2.9, 1), "sopro": (_e("sopro"), 2.6, 1),
 "estilhaco": (_d("estilhaco", lambda x, i: _g(x, "dano_vezes", i) * GOLPE), 2.4, 1), "mo_de_ossos": (_d("mo_de_ossos", lambda x, i: _g(x, "dano", i)), 3.0, 1),
 "corrente": (_d("corrente", lambda x, i: _g(x, "dano_vezes", i) * GOLPE), 2.6, 1), "bolor": (_d("bolor", lambda x, i: _g(x, "dano_por_s", i) * x["dura_s"]), 2.4, 1),
 "tirar_o_calor": (_d("tirar_o_calor", lambda x, i: _g(x, "dano_por_s", i) * x["segura_s"]), 1, 1),
 "vela_posta": (_d("vela_posta", lambda x, i: _g(x, "dano", i) * _g(x, "dura_s", i) * .5), 1.5, .9),
 "apagar": (_d("apagar", lambda x, i: x["dano"] + 5 * _g(x, "resto_vezes", i)), 3.2, 1),
 "rasto_de_cera": (_d("rasto_de_cera", lambda x, i: x["dano_por_s"] * x["arde_s"]), 2.2, .7),
 # a Ceifa ocupa o tempo de meio golpe comum
 "ceifa": (_d("ceifa", lambda x, i: 5 * (_g(x, "golpe_vezes", i) - .5) * DE_PE), 1.5, 1),
 # Ultimates: dano de um uso inteiro
 "oficio_de_trevas": ([_of["velas"] * _of["dano"] + _of["ultima"]["dano"] * .7], 2.4, 1), "dia_de_ira": ([_di["dano"] * _di["dura_s"] / _di["a_cada_s"]], 1, 1),
 "ossario_aberto": ([_os["dano"] * _os["dura_s"] / _os["a_cada_s"]], 2.18, .9), "vala_comum": ([_va["dano_por_s"] * _va["dura_s"]], 2.6, 1), "noite_branca": ([0], 1, 1), "cabido": ([0], 1, 1)}
DE_CORPO = {"estalar", "cortejo", "cova_a_cova", "ossario_aberto", "vala_comum"}
DEFENDE = {h for h, x in HAB.items() if set(COMB["muitas_de_proteger"]["papel"]) & set(x["papel"]) or h in COMB["uma_protecao_de_cada_vez"]["habilidades"]}
DURA = {"vela_posta", "rasto_de_cera"}
# o Estalar gasta corpo: não há mais que um a cada tantos segundos. Os que sobram, os que a Cova dá e, na Pira, os que o exército não ergue
CORPO_DA_COVA, CORPO_DE_DOIS, CORPO_DA_PIRA = .08, .13, .08

LEVA_MAX, SO_B1B = 9, False      # na procura da B1b: só o que já existe nela
NA_ARMA = ["frio", "fogo", "raio", "podridao", None]
LIVRE_R = 4.0      # ritmo por onde se conta o efeito de uma habilidade sem recarga; o dano dela sai da mana que sobra
sem_recarga = lambda h: "recarga_s" not in HAB[h] and "recarga_s" not in HAB[h].get("por_grau", {})
SO_LIVRE = {"el", "cm", "cr", "avx", "cobra", "tg", "sempreco", "brasa", "dois", "pira"}
class Soma:
    """Junta as contas dos catálogos, já no cenário pedido: @g grupo de 5, @1 chefe sozinho.
    base = muda o próprio golpe (Caminho, habilidade, variação, preço): multiplica. vezes = mais golpes ou mais gente: soma. d = o resto; mais_x é dano, e soma no grupo 2."""
    def __init__(s, cen): s.c, s.d, s.base, s.vezes = cen, {}, {}, {}
    def poe(s, conta, peso=1.0, nivel=0.0, base=False, cad=1.0, dur=1.0):
        for k, v in conta.items():
            k, _, c = k.partition("@")
            if c and c != s.c and not (HORDA and s.c == "g" and c == str(HORDA["n"])) or k in SO_LIVRE: continue
            if k.endswith("_n"): k, v = k[:-2], v * nivel
            if k == "risco": s.d[k] = s.d.get(k, 1) * v; continue
            v *= peso
            if k in COM_RITMO or k.startswith("um_"): v *= cad * (dur if k not in ("corpos", "extra_hab") else 1)
            if k.startswith(("um_", "salva_")): s.d[k] = max(s.d.get(k, 0), v)      # do mesmo tipo não soma: vale o maior
            elif k in ("golpe", "lac", "hab") or k.startswith("h:"):
                if base and k != "lac" or v < 0: s.base[k] = s.base.get(k, 1) * max(0, 1 + v)
                else: s.vezes[k] = s.vezes.get(k, 0) + v
            else: s.d[k] = s.d.get(k, 0) + v
    def g(s, k): return s.d.get(k, 0)
    def m(s, *ks):
        p = 1
        for k in ks: p *= s.base.get(k, 1)
        return p * (1 + sum(s.vezes.get(k, 0) for k in ks))
COM_RITMO = {"evita", "guarda", "evita_t", "trava", "vuln", "extra_hab", "lac", "mais_lac", "mais_tudo", "corpos", "mortos"}   # efeito de habilidade: vem mais vezes com menos recarga

def graus_em(lista, nivel, nomes=True):
    g = {}
    for i, n in enumerate(lista):
        if i + 2 <= nivel or (nomes and nivel >= 30): g[n] = g.get(n, 0) + 1
    for n, a in ARV.items():
        if a.get("gratis") and a["nivel"] <= nivel: g[n] = g.get(n, 0) + 1
    return g

def monta(b, nivel):
    """Do que a build é no fim, tira o que já se tem neste nível."""
    il, npod, ext, inv, f = ETAPA[nivel]
    if "_e" in b: return dict(g=b["_g"], habs=list(b["habilidades"]), il=il, npod=npod, ext=ext, inv=inv, f=f, nivel=nivel, quatro=None, emenda=None)
    g = graus_em(b["arvore"], nivel)
    habs = [h for h in b["habilidades"] if g.get(h)]
    for h in ("estilhaco", "estalar", "avancar", "cortejo"):
        if len(habs) < (3 if nivel < 5 else 4) and h not in habs and g.get(h): habs.append(h)
    return dict(g=g, habs=habs, il=il, npod=npod, ext=ext, inv=inv, f=f, nivel=nivel, quatro=b.get("quatro") if nivel >= 25 else None, emenda=b.get("emenda") if nivel >= 15 else None)
def pancada(nivel, f, inv, quais=None):
    "um golpe deles, em média, com o dano_deles medido no jogo e o teto por golpe"
    D = COMB["inimigos"]; dd = D["dano_deles"]; teto = D["teto_golpe_pct"] / 100 * (100 + 6 * (nivel - 1))
    return sum(p * min(d * (1 + D["dano_por_forca"] * f) * dd[min(f, len(dd) - 1)] * INVD[inv], teto) for d, p in quais or D["golpes_para_simular"])
def grau(l, k):
    "o grau 4 dá mais um passo igual ao último. Na árvore livre há meios graus: 1 a 5 (e até 7 com peças) correm nos mesmos três números"
    i = min(int(k), len(l) - 2); return l[i] + (l[i + 1] - l[i]) * (k - i)
# ---- a árvore livre (livre.py): a build traz `_g` (graus), `_e` (escolhas de cada habilidade) e `pedras` (especializações)
LIVRE, HORDA = None, None      # o que livre.py põe: contas das especializações; e, numa horda, quantos cada golpe pega
def esc(b, h): return b["_e"].get(h, ()) if "_e" in b else ()
def esp(b, h, k): return next((e["conta"][k] for e in esc(b, h) if k in e["conta"]), 0)
def na(k, cen, v): return HORDA[k] if HORDA and cen == "g" else v

def dura_de(h, k):
    "quanto dura, no que manda, protege ou enfraquece: em segundos de recarga mínima"
    x = HAB[h]; p = x.get("por_grau", {}).get("dura_s")
    v = max((COMB["efeito_descansa"]["recarga_minima_em_duracoes"].get(q, 0) for q in x["papel"]), default=0)
    return grau(p, k) * v if p and "fere" not in x["papel"] else 0

MORTOS_POR_GRAU = {"cova_antiga": .02, "cortejo": .02}
def conta(b, nivel, cen):
    m = monta(b, nivel); g, il = m["g"], m["il"]; S = Soma(cen); dele = lambda n: g.get(n, 0)
    livre = "_e" in b; cam = tuple(b["pedras"]) if livre else (b["caminho"],) if dele(b["caminho"]) else (); so = "voto_silencio" in cam; nlac = 0 if so else 3 if "voto_abade" in cam else DE_PE
    pecas = b["pecas"]; arma = pecas["arma"]; fam = ARMA[arma["familia"]]; tipo = ARMA[fam["tipo"]]; T = COMB["tetos"]
    # ---- junta: primeiro o que não é habilidade, para saber a recarga
    if livre:
        for p in cam: S.poe(LIVRE[p], 1, base=True)
        for h in ("golpe", "erguer"):
            for e in esc(b, h): S.poe(e["conta"])
        S.poe({"golpe": .06 * (g["golpe"] - 1)}, 1, base=True); S.poe({"arv_lac": 6 * (g["erguer"] - 1), "mortos": .015 * (g["erguer"] - 1), "evita": .5 * (g["erguer"] - 1)})
    for n, k in g.items():
        if livre: break
        a = ARV[n]
        if a["tipo"] == "passiva" and not (so and n in ("dizimo_maior", "ossos_teimosos", "passo_junto", "rocadoura_larga", "ossos_fortes")): S.poe(a["conta"], k)
        elif a["tipo"] == "caminho":
            c = a["conta"]
            if m["emenda"] == "da": c = {q: v * (1 if v < 0 or q == "custo_golpe" else 1.08 if so and q == "golpe" else 1.25) for q, v in c.items()}
            elif m["emenda"] == "custa": c = {q: v * (.5 if v > -.9 and v < 0 or q == "custo_golpe" else 1) for q, v in c.items()}
            S.poe(c, 1, base=True)
    S.poe(tipo["conta"], 1, base=True)
    ordem = [s for s in ("arma", "peito", "cabeca", "bracos", "pernas", "pes") if s in pecas]
    usados = 0
    for s in ordem:
        p = pecas[s]
        if p.get("unico"):
            if nivel >= 20: S.poe(UNI[p["unico"]]["conta"])
        elif usados < m["npod"]: S.poe(POD[p["poder"]]["conta"]); usados += 1
        if s != "arma": S.poe(ARMD[p["familia"]]["conta"], 1, il)
    mao = pecas.get("mao_esquerda")
    if mao and nivel >= 10:
        S.poe(ARMA[ARMA[mao["familia"]]["tipo"]]["conta"])
        S.d["rec"] = S.g("rec") + ARMA[mao["familia"]]["linha_por_nivel"].get("recarga_pct", 0) * il
        if mao.get("unico") and nivel >= 30: S.poe(UNI[mao["unico"]]["conta"])
    linhas = [pecas[s].get("armadura") for s in ordem if s != "arma"]
    for l in set(linhas) - {None}:
        if linhas.count(l) >= 3 and nivel >= 5: S.poe(ARMD[l]["conta"])
    # ---- atributos: o principal sobe sozinho; o resto vem das peças
    at = dict.fromkeys(ATR["lista"], 10.0); at[ATR["principal"][CLASSE]] += nivel // ATR["principal_sobe"]["a_cada_niveis"]
    if il >= 4:
        for s in ordem: at[pecas[s]["atributo"]] += sum(ATR["nas_pecas"]["faixa"][str(int(il))]) / 2
    for v in at: at[v] = min(at[v], T["atributo"])
    lim = lambda a, x: next((v for q, v in reversed([(25, x[0]), (40, x[1])]) if at[a] >= q), 0)
    # ---- extras de peça: o que a build pede, em sorteio médio; o segundo extra e as joias iguais para todos
    q = 0.6 + 0.2 * il; ex = {}
    for s in ordem:
        l = pecas[s]["linha"]
        fx = PEC["extras"].get("dano_de_elemento_pct" if l.startswith("dano_de_") else "resiste_a_pct" if l.startswith("resiste_a_") else l, {}).get("faixa", [1, 2])
        ex[l] = ex.get(l, 0) + sum(fx) / 2 * q * min(1, m["ext"])
    for s in ordem:      # família de linha comum (Couro da Cova, Manto de Finados): entra como qualquer linha de peça
        x = {} if s == "arma" else ARMD[pecas[s]["familia"]]
        if x and not x["conta"]:
            for l, v in x["por_nivel"].items(): ex[l] = ex.get(l, 0) + v * il
    ex["custo_menor_pct"] = min(ex.get("custo_menor_pct", 0), T["custo_menor_pct"])
    geral = max(0, m["ext"] - 1) * 6 * q * 6 * .45
    if nivel >= 20: ex["critico_dano_pct"] = ex.get("critico_dano_pct", 0) + 7 * q; ex["critico_chance_pct"] = ex.get("critico_chance_pct", 0) + 1.7 * q
    # ---- recarga e duração; depois as habilidades, que vêm mais vezes com menos recarga
    ln = fam["linha_por_nivel"]; rec = 1 - min(S.g("rec") + ex.get("recarga_pct", 0) + ln.get("recarga_pct", 0) * il, T["recarga_pct"]) / 100; dur = 1 + ex.get("duracao_pct", 0) / 100
    if ex.get("area_pct"): S.poe({"hab@g": ex["area_pct"] * .005})
    dura = lambda h: 1 if set(HAB[h]["papel"]) & set(COMB["efeito_descansa"]["duracao_nao_vale_em"]) else dur      # "dura mais" não vale nas ordens
    def passo(h, k, fere=1.0):
        x = HAB[h]; r = x.get("recarga_s") or (grau(x["por_grau"]["recarga_s"], k) if "recarga_s" in x.get("por_grau", {}) else None)
        r1 = r; r = r and r * (1 + esp(b, h, "cr"))
        if not r: return LIVRE_R, LIVRE_R      # sem recarga: quem manda é a mana, mais abaixo
        return max(r * rec * fere, min(r, T["recarga_minima_s"]) * fere, dura_de(h, k) * dura(h)) + 2.0, r1 + 2.0
    kk = {h: (dele(h) - 1) / 2 if livre else min(dele(h), 3) - 1 + (h == m["quatro"]) for h in m["habs"]}
    nfere = sum("fere" in HAB[h]["papel"] for h in m["habs"])
    nprot = sum(h in DEFENDE for h in m["habs"])
    para_uma = []; livre_t = S.g("evita_t"); ritmo = {}; guardas = [S.d.pop("guarda", 0)]
    for h in m["habs"]:
        r, r0 = passo(h, kk[h], max(COMB["muitas_de_ferir"]["recarga_vezes"][nfere] if "fere" in HAB[h]["papel"] else 1, COMB["muitas_de_proteger"]["recarga_vezes"][nprot] if h in DEFENDE else 1))
        if h == m["habs"][0] and S.g("dobra_1"): r *= .8
        ritmo[h] = r; cad = r0 / r
        if so and h in ("mortalha", "mandador", "avancar", "cortejo") and b["habilidades"].get(h) != "linho_repartido": continue   # sem lacaio, estas não fazem nada
        S.poe(HAB[h].get("conta", {}), 1 + .2 * kk[h], base=True, cad=cad, dur=dura(h))
        l = b["habilidades"].get(h)
        if livre:
            for e in esc(b, h): S.poe(e["conta"], 1, base=True, cad=cad, dur=dura(h))
            if h in MORTOS_POR_GRAU: S.poe({"mortos": MORTOS_POR_GRAU[h] * (dele(h) - 1)})
        elif l and dele(l): S.poe(HAB[h]["letras"][l]["conta"], 1, base=True, cad=cad, dur=dura(h))
        if h in COMB["uma_protecao_de_cada_vez"]["habilidades"]: para_uma.append(S.g("evita_t") - livre_t); S.d["evita_t"] = livre_t
        livre_t = S.g("evita_t")
        guardas.append(S.d.pop("guarda", 0) + (guardas[0] if h == "pegada_fria" else 0))      # o Passo atrás é da Pegada
        if h == "mortalha": curto = .5 if dele("linho_curto") and b["habilidades"].get(h) == "linho_curto" else 1; dm = grau(HAB[h]["por_grau"]["dura_s"], kk[h]) * dur * curto; guardas[-1] = -100 * math.log(1 - .9 * (.4 if b["habilidades"].get(h) == "linho_repartido" and dele("linho_repartido") else 1) * dm / (max((r - 2) * (.6 if curto < 1 else 1), dm * COMB["efeito_descansa"]["recarga_minima_em_duracoes"]["protege"]) + 2))
    u = next(iter(b["ultimate"])); U = dele(u)
    if U:
        S.poe(HAB[u].get("conta", {}))
        if livre:
            S.poe({"ult": .08 * (U - 1)})
            for e in esc(b, u): S.poe(e["conta"])
        elif dele(b["ultimate"][u]): S.poe(HAB[u]["letras"][b["ultimate"][u]]["conta"])
    # ---- Toque de avançar: quanto do tempo vale, e quanto soma
    av = 0
    if "avancar" in m["habs"] and not so:
        k = kk["avancar"]; p = HAB["avancar"]["por_grau"]; l1 = b["habilidades"].get("avancar"); mu = {}
        if livre:
            for e in esc(b, "avancar"): mu.update(e["muda"])
            mu["dura_vezes"] = mu.get("dura_vezes", 1) * (1 + sum(e["conta"].get(q, 0) for e in esc(b, "avancar") for q in ("avx", "avx@" + cen)))
        elif l1 and dele(l1): mu = HAB["avancar"]["letras"][l1]["muda"]
        vale = min(1, grau(p["dura_s"], k) * mu.get("dura_vezes", 1) / ritmo["avancar"]); av = vale * grau(p["dano_pct"], k) * mu.get("dano_pct_vezes", 1)
        S.d["mais_golpe"] = S.g("mais_golpe") + S.g("avanca_golpe") * vale
    if S.g("avanca_mais") and not so: av = min(max(av, 50), av + S.g("avanca_mais") * 100)      # a ordem do Grimório não passa de metade do tempo
    # ---- os tipos em que só vale o maior
    S.d["mais_lac"] = S.g("mais_lac") + S.g("um_marca") + S.g("um_animo")
    para_uma.append(0 if so else S.g("um_isca"))
    S.vezes["lac"] = S.vezes.get("lac", 0) + S.g("um_manda") + (0 if "voto_abade" in cam else S.g("um_alvos"))      # o golpe dos três do Abade já pega 3
    S.vezes["golpe"] = S.vezes.get("golpe", 0) + S.g("um_giro"); S.d["corpos"] = S.g("corpos") + S.g("um_corpo")
    # ---- crítico
    cr = COMB["critico"]
    ch = cr["chance_base_pct"] + S.g("chance") + ex.get("critico_chance_pct", 0) + ln.get("critico_chance_pct", 0) * il
    chg = min(ch + S.g("chance_golpe"), cr["chance_teto_pct"]); chh = min(ch + lim("saber", tuple(l[1]["critico_chance_habilidade"] for l in ATR["lista"]["saber"]["limiar"])), cr["chance_teto_pct"]); chl = min(ch, cr["chance_teto_pct"])
    dc = cr["dano_base_pct"] + S.g("critd") + ex.get("critico_dano_pct", 0) + ln.get("critico_dano_pct", 0) * il
    dcg = min(dc + lim("forca", tuple(l[1]["critico_dano_golpe"] for l in ATR["lista"]["forca"]["limiar"])), cr["dano_teto_pct"]); dch = min(dc, cr["dano_teto_pct"])
    vz = lambda c, d, ce=0: 1 + c / 100 * d / 100 + (1 - c / 100) * ce * cr["dano_base_pct"] / 100      # o crítico certo vale sempre o de base
    # ---- elemento
    el = arma.get("elemento") or tipo.get("elemento") or ("frio" if "voto_mao_fria" in cam else None); hel = {}
    for h in m["habs"]:
        e = esp(b, h, "el") or HAB[h]["elemento"]
        for s in pecas.values():
            if s.get("na_habilidade") == h and nivel >= 10: e = POD[s["poder"]].get("elemento", e)
        if h == "estalar" and "voto_pira" in cam and e == "osso" and not livre: e = "fogo"
        hel[h] = e
    preco = lambda e: 1 if not e or e == "osso" else COMB["preco_do_elemento"]
    dano_el = lambda e: ex.get("dano_de_" + e, 0) if e else 0
    # ---- Vulnerável: quanto do tempo, e quanto vale. O que para a pessoa só pega de novo depois de um descanso
    descanso = COMB["travas"]["parar_de_novo_s"]; teto_t = 1.8 / descanso
    trava = teto_t * (1 - math.exp(-S.g("trava") * na("presos", cen, 1) / teto_t)); up = 1 - (1 - trava) * math.exp(-(S.g("vuln") + (.12 if el == "frio" and cen == "g" else 0) + .05))
    vu = up * min(EST["vulneravel"]["leva_mais"] * 100 + S.g("em_vuln") + ex.get("em_vulneravel_pct", 0), T["vulneravel_grupo_pct"])
    # ---- sinergia: o que ele produz, e que habilidade o aproveita (crítico certo, uma vez a cada 4 s por pessoa)
    faz = set(tipo["produz"]) | {ELE["elementos"].get(el or "osso", {}).get("poe")}
    for h in m["habs"]: faz |= (set() if esp(b, h, "el") else set(HAB[h]["produz"])) | {q for e in esc(b, h) for q in e.get("produz", ())} | {ELE["elementos"][hel[h]].get("poe")}
    for s in pecas.values():
        if s.get("poder") and nivel >= 10: faz |= set(POD[s["poder"]]["produz"])
    if "voto_cova_rasa" in cam: faz.add("veneno")
    if faz & {"congelamento", "atordoamento"}: faz.add("vulneravel")
    if cen == "1": faz -= {k for k, x in EST.items() if x["grupo"] == "trava"}      # no chefe a trava só enche a barra
    aceso = min(1, ((.2 if HORDA else .35) if esp(b, "erguer", "el") == "fogo" else 0) + (.5 if esp(b, "apagar", "cobra") and hel.get("estilhaco") == "osso" else 0) + (.6 if el == "fogo" else 0) + sum(.45 for h in m["habs"] if hel[h] == "fogo" and h != "apagar"))
    certas = [h for h in m["habs"] if h in GOLPES_H and faz & set(HAB[h]["aproveita"]) - {"corpo", "lacaio"}]
    certo = .55 * min(1, 1 / COMB["sinergia"]["a_cada_s"] / max(1e-9, .55 * sum(1 / ritmo[h] for h in certas)))
    # ---- grupo 1: o que se veste. grupo 2: como se joga. Tudo soma dentro de cada um
    lv = nivel - 1; B = lambda *x: 1 + sum(x) / 100
    com = ex.get("dano_pct", 0) + geral
    pe_ = S.g("arv_pe") * nlac / DE_PE; mais = lambda k: 100 * (S.g("mais_" + k) + S.g("mais_tudo")); 
    j_g = B(S.g("arv_golpe"), pe_, .6 * (at["forca"] - 10), vu, mais("golpe")); j_h = B(S.g("arv_hab"), pe_, .6 * (at["saber"] - 10), vu, mais("hab")); j_l = B(S.g("arv_lac"), .4 * (at["comando"] - 10), vu, mais("lac"), av)
    b_g = B(6 * lv, ln.get("dano_pct", 0) * il, com, dano_el(el)) * j_g
    b_h = lambda e: B(6 * lv, ln.get("dano_pct", 0) * il * .5, ln.get("habilidade_pct", 0) * il, ex.get("habilidade_pct", 0), com, dano_el(e)) * j_h
    b_l = B(6 * lv, ln.get("lacaio_dano_pct", 0) * il, S.g("num_lac"), ex.get("lacaio_dano_pct", 0), com) * j_l
    corpos = 1 + S.g("corpos")
    # ---- mana: o que entra, o que as recargas pedem, e quantas vezes sai a principal com o resto
    pares, gasto, gesto, volta, livres = [], 0, 0, 0, []; gp = tipo["golpe"]; M = REC["mana"]
    menos_r = 1 if so else 1 + max(-1, min(0, S.g("custo")))      # o Varapau só vale nas que têm recarga
    for h in m["habs"]:
        x = HAB[h]; r = ritmo[h]; menos = 1 if sem_recarga(h) else menos_r; c = max(min(x["mana"], 5), x["mana"] + esp(b, h, "cm")) * ((1.15 if livre and nfere == 3 else COMB["muitas_de_ferir"]["principal_mana_vezes"][nfere]) if x.get("principal") else 1) * menos * (1 - ex.get("custo_menor_pct", 0) / 100)
        if not livre and h == "cortejo" and b["habilidades"].get(h) == "cortejo_de_guerra" and dele("cortejo_de_guerra"): c += x["letras"]["cortejo_de_guerra"]["muda"]["mana_mais"] * menos
        if h == "estalar": r = max(r, 1 / (na("corpos", cen, CORPOS_S[cen]) + (CORPO_DA_PIRA * (.5 if livre else 1) if "voto_pira" in cam and cen == "g" else 0) + ((CORPO_DE_DOIS if esp(b, "cova_antiga", "dois") or b["habilidades"]["cova_antiga"] == "cova_de_dois" and dele("cova_de_dois") else CORPO_DA_COVA) if "cova_antiga" in m["habs"] else 0)))      # falta corpo antes de faltar recarga
        if h == "apagar" and (livre or b["habilidades"].get(h) != "apagar_e_guardar"): volta += min(x["mana_devolvida_maximo"], x["mana_por_pessoa"] * (na("apaga", cen, 3) if cen == "g" else 1)) * aceso / r
        if h == "tirar_o_calor" and b["habilidades"].get(h) != "tirar_e_dar": volta += x["mana_por_s"] * x["segura_s"] / r * .7
        tg = (x.get("efeito_s", .45) + x.get("segura_s", 0)) * (esp(b, h, "tg") or 1)
        if sem_recarga(h) and not (so and h in ("mandador", "ceifa")): livres.append((h, c, tg)); continue
        gasto += c / r; gesto += tg / r; pares.append((h, kk[h], r, c))
    devolve = min(volta + S.g("mana_s") + S.g("mana_por_abate_s") + (0 if so else M["corpo_com_exercito_cheio"] * na("corpos", cen, CORPOS_S[cen]) * (.3 if "estalar" in m["habs"] else 1)) + ex.get("mana_por_abate", 0) * na("quedas", cen, QUEDAS_S[cen]) * .5, COMB["por_segundo"]["mana_devolvida_por_efeito"])
    gera = gp["mana"] * max(0, 1 + S.g("mana_golpe")) * (1 + min(T["geracao_de_mana_pct"], ex.get("geracao_de_mana_pct", 0) + ln.get("geracao_de_mana_pct", 0) * il + {5: 3, 10: 7}.get(nivel, 12)) / 100)
    ritmo_g = 1 + min(ex.get("velocidade_ataque_pct", 0), T["velocidade_ataque_pct"]) / 100; U_ = BATE[gp["faixa"]]
    bate = lambda ocupa: U_ * max(.25, 1 - ocupa)
    entra = lambda ocupa: MANA_S.get(nivel, 3) + S.g("mana_livre_s") + devolve + bate(ocupa) * ritmo_g / gp["ciclo_s"] * gera
    paga = 1.0; tiros = 0.0
    for _ in range(3): paga = min(1, entra(gesto * paga) / gasto) if gasto else 1
    if livres and paga >= 1:      # a conta fecha direta: cada tiro custa a mana dele e o golpe que deixa de sair
        c = st.mean(x[1] for x in livres); tg = st.mean(x[2] for x in livres); perdeu = U_ * tg * ritmo_g / gp["ciclo_s"] * gera
        tiros = max(0, min((entra(gesto) - gasto) / max(1, c + perdeu), .45 / tg))
        gesto += tiros * tg
        for h, _, _ in livres: pares.append((h, kk[h], len(livres) / max(tiros, 1e-6), 0))
    renda = entra(gesto); usada = gasto * paga + tiros * (st.mean(x[1] for x in livres) if livres else 0)
    cabecas = 1 + MAIS_MORTOS * (1 - math.exp(-(S.g("mortos") + S.g("corpos") * .5) / MAIS_MORTOS)) * (.4 if "voto_abade" in cam else 1)      # acima dos 3 do Abade, os outros são de tamanho comum
    det = {}
    for h, k, r, c in pares:
        if h not in GOLPES_H: continue
        d, ag, a1 = GOLPES_H[h]; e = hel[h]; ag = HORDA["alvos"].get(h, ag) if HORDA else ag
        dano = grau(d, k) * (ag if cen == "g" else a1) / r * (paga if c else 1) * (dur if h in DURA else 1)
        if h == "ceifa": v = dano * b_l * vz(chl, dch, .3) * S.base.get("lac", 1) * S.m("h:ceifa") * cabecas * (0 if so else 1)
        else: v = dano * b_h(e) * vz(chh, dch, certo if h in certas else 0) * (aceso if h == "apagar" else 1) * preco(e) * S.m("hab", "h:" + h) * (corpos if h in DE_CORPO and h != "estalar" else (1.17 if cen == "g" else 1.08) if livre and h == "estalar" and "voto_pira" in cam else 1)
        det[h] = v
    if S.g("extra_hab"): det["outros"] = S.g("extra_hab") * .3 * b_h(None) * vz(chh, dch)
    # ---- reações: uma explosão por pessoa em cada conjuro, e o mesmo descanso do gelo
    reage = {"gelo": .4 * .4 * na("presos", cen, 1) * (1 + S.g("h:gelo") + S.vezes.get("h:gelo", 0)) * (det.get("estalar", 0) + det.get("estilhaco", 0)) if cen == "g" and "congelamento" in faz else 0,
             "fogo_fatuo": .5 * (.5 if cen == "g" else .3) * sum(v for h, v in det.items() if hel.get(h) == "fogo" and h != "apagar") if "veneno" in faz else 0}
    det["reacao"] = max(reage.values())
    # ---- golpe
    media = st.mean(gp["combo"])
    if "velas" in tipo: media = (media * 7 + tipo["velas"]["golpe_vezes"]) / 8
    alvos = (HORDA["alvos"]["arma_" + fam["tipo"]] if HORDA else tipo["cobre_em_5"]) if cen == "g" else 1
    if "ponta" in tipo: media *= 1.2
    livre = bate(gesto * paga) * ritmo_g * (1.05 if cen == "g" else 1.15)
    golpe = GOLPE * media / gp["ciclo_s"] * livre * alvos * b_g * preco(arma.get("elemento") or tipo.get("elemento")) * vz(chg, dcg, .08 if nivel >= 10 else 0) * S.m("golpe")
    # ---- lacaios
    pe = {5: .8, 10: .9}.get(nivel, 1)     # menos contas no começo
    lac = pe * DE_PE * LAC_CADA * b_l * vz(chl, dch, {0: 0, 1: .06, 2: .1}[lim("comando", (1, 2))]) * S.m("lac") * (1 + S.g("tamanho") * {5: .3, 10: .6}.get(nivel, 1)) * cabecas
    chao = S.g("chao") * b_h("podridao") * S.m("hab") * corpos
    # ---- estados: o que se perde porque a pessoa cai antes
    vida = (45 if cen == "g" else 300) * (1 + .17 * m["f"]) * INVV[m["inv"]]
    direto = golpe + sum(det.values()) + lac + chao
    cai = vida / (direto / (na("junto", cen, 2.2) if cen == "g" else 1))
    def fica(e): d = EST[e]["dura_s"]; return cai / (cai + d * .6)
    estd = 0
    def fere(e, v):
        if e == "fogo": return v * (.3 * fica("queimadura")) * (1 + S.g("est_fogo") + S.g("est"))
        if e == "podridao": return v * (.3 * fica("veneno") + (.05 if cen == "g" else 0)) * (1 + S.g("est"))
        if e == "raio": return v * ((.3 * .6 if cen == "g" else 0) * (1 + S.g("est_raio") + S.g("est")))
        if e in (None, "osso"): return v * chh / 100 * .2 * 1.4 * fica("sangramento") * (1 + S.g("est_osso"))
        return 0
    estd += fere(el, golpe)
    if fam["tipo"] == "gadanha" or S.g("est_golpe"): estd += golpe * (.2 * 1.4 * (fam["tipo"] == "gadanha") * .6 + .2 * S.g("est_golpe")) * fica("sangramento") * (1 + S.g("est_osso"))
    for h, v in det.items():
        if h != "reacao": estd += fere(hel.get(h, "osso"), v)
    if esp(b, "erguer", "el"): e = esp(b, "erguer", "el"); estd += fere(e, lac) * (esp(b, "erguer", "brasa") or 1)
    if any(s.get("na_habilidade") == "erguer" for s in pecas.values()) and nivel >= 10:
        e = next(POD[s["poder"]]["elemento"] for s in pecas.values() if s.get("na_habilidade") == "erguer"); lac *= preco(e); estd += fere(e, lac)
        if e == "frio": lac *= 1.04
    tot = golpe + sum(det.values()) + lac + chao + estd
    # ---- Ultimate: a recarga corre sempre. Em grupo, uma por recarga; no chefe entra pronta, e volta se a luta durar
    dura_u = HAB[u].get("dura_s", 8); usa = COMB["ultimate"]; uso = 0; cada = 0
    if U:
        d, ag, a1 = GOLPES_H[u]; ag = HORDA["alvos"].get(u, ag) if HORDA else ag; e = HAB[u]["elemento"]; cresce = 1 + S.g("ultv") + S.g("ult")
        uso = d[0] * (ag if cen == "g" else a1) * b_h(e) * vz(chh, dch) * preco(e) * S.m("hab") * (corpos if u in DE_CORPO else 1) * cresce
        uso += {"cabido": lac * (1.7 / HAB["cabido"]["batida_s"] - 1) * dura_u, "noite_branca": tot * .35 * dura_u}.get(u, 0) * cresce   # o que estas duas fazem os outros ferirem
        if cen == "1": uso = min(uso, usa["teto_por_uso_em_chefe_pct"] / 100 * vida)
        cada = (usa["recarga_s"] + S.g("ult_mais_s")) * (1 if not S.g("ult_meia") else .5) + dura_u if cen == "g" else min((vida - uso) / tot, usa["recarga_s"] + dura_u)
        det["ultimate"] = uso / cada
    janela = 1 + uso / (tot * dura_u)
    sem = tot; tot += det.get("ultimate", 0)
    # ---- tempo de chefe, com a guarda
    G = COMB["guarda_do_chefe"]; t_chefe = None
    if cen == "1":
        gu = lambda p: min(p, G["acima_de_pct_da_vida_por_s"]) + max(0, p - G["acima_de_pct_da_vida_por_s"]) * G["conta"]
        a, z = gu((sem + uso / dura_u) / vida * 100), gu(sem / vida * 100); t_chefe = 100 / a if a * dura_u >= 100 else dura_u + (100 - a * dura_u) / z
    # ---- aguenta: menos dano (com teto) e o golpe que não chega (sem teto, mas parar tem descanso)
    passivas = min((S.g("red") * (1 if nivel >= 10 else .7)), T["passivas_reducao_pct"])
    arm = sum(REC["armadura"]["por_encaixe_a_cada_10_de_poder"][s] for s in ordem if s != "arma") * il + ex.get("armadura", 0); arm = arm / (arm + REC["armadura"]["meio"])
    # a Guarda dura 3 s por golpe que acerta: de perto, quase sempre
    guarda = REC["guarda"]["menos_dano_pct"] / 100 * (1 - (1 - bate(gesto)) ** (REC["guarda"]["dura_s"] / gp["ciclo_s"])) if gp["alcance_m"] <= REC["guarda"]["arma_ate_m"] else 0
    red = min(100 * (1 - (1 - passivas / 100) * (1 - arm) * (1 - guarda)), T["reducao_dano_pct"])
    para = lambda x: teto_t * (1 - math.exp(-x / 100 / teto_t)); de_h = [para(x) for x in para_uma]; solto = para(S.g("evita_t") + max(para_uma + [0])) - max(de_h + [0])      # o descanso de quem parou é um só
    junto = sorted([0, 0] + de_h + [1 - math.exp(-x / 100) for x in guardas], reverse=True); junto = 1 - (1 - junto[0] - .25 * junto[1]) * (1 - solto)      # uma proteção de cada vez: com 5 s de Mortalha e 6 de espera, a segunda só acrescenta um quarto
    mole = max(S.g("um_lento"), S.g("um_fraqueza") * max(0, 1 - red / (EST["fraqueza"]["bate_menos"] * 100)))      # numa pancada só conta a maior: Fraqueza ou menos dano
    evita = 1 - (1 - junto) * math.exp(-(S.g("evita") + mole) / 100)
    vida_ele = (100 + 6 * lv + S.g("vida") + ex.get("vida_maxima", 0)) * (1 + .006 * (at["vigor"] - 10))
    golpe_deles = pancada(nivel, m["f"], m["inv"])
    perde = golpe_deles * na("apanha", cen, APANHA_S) * (1.45 if so else 1) * S.d.get("risco", 1) * (1 - red / 100) * (1 - evita)      # vida que ele perde por segundo no meio de cinco
    P = REC["pocao"]; gole = vida_ele * P["cura_pct"] / 100 * (1 + min(ex.get("cura_da_pocao_pct", 0), COMB["tetos"]["cura_da_pocao_pct"]) / 100)
    por_atr = min(ex.get("roubo_de_vida_pct", 0) / 100 * (golpe + sum(v for h, v in det.items() if h != "ceifa")), T["cura_por_atributo_pct_da_vida_por_s"] / 100 * vida_ele)
    cura = por_atr + gole * (1 / P["volta_uma_a_cada_s"] + S.g("goles_s")) + (S.g("escudo_pct_s") + S.g("um_escudo")) / 100 * vida_ele      # o que volta por segundo, sem fim
    reserva = vida_ele * (1 + S.g("salva_vida") / 100) + gole * (P["cargas"] + S.g("salva_pocao"))
    ganha = cura; segundos = reserva / max(.05 * perde, perde - cura) + S.g("salva_s")
    # quatro goles fazem os segundos disparar: compara-se quantas vezes o dano de cinco ele suporta durante um minuto
    aguenta = (reserva / 60 + cura) / perde * (1 + S.g("salva_s") / 60); seca = (cura - gole / P["volta_uma_a_cada_s"]) / perde
    pico = GOLPE * max(gp["combo"] + [tipo.get("velas", {}).get("golpe_vezes", 0)]) * b_g * (1 + dcg / 100) * S.base.get("golpe", 1)
    for h, k, r, c in pares:
        if h in GOLPES_H and h != "ceifa": pico = max(pico, grau(GOLPES_H[h][0], k) * b_h(hel[h]) * (1 + dch / 100) * S.base.get("hab", 1) * S.base.get("h:" + h, 1))
    return dict(sd=S.d, guardas=[round(1 - math.exp(-x / 100), 3) for x in guardas], vida_ele=vida_ele, perde=perde, ganha=ganha, fica=ganha / perde, seca=seca, segundos=segundos, sem_beber=vida_ele / max(.05 * perde, perde - por_atr), ult_uso=uso, janela=janela, total=tot, golpe=golpe, hab=sum(det.values()) + chao, lac=lac, est=estd, aguenta=aguenta, pico=pico, red=red, evita=evita, paga=paga, renda=renda, gasto=usada, tiros=tiros, guarda=guarda, bate=bate(gesto), det=det, m=m, vu=vu, up=up, av=av, atr=at, chg=chg, chh=chh, dcg=dcg, dch=dch, j=(j_g, j_h, j_l), vida=vida, t_chefe=t_chefe, cada=cada, rec=rec, base=S.base, vezes=S.vezes, d=S.d)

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
LIN = {e: [l for l, x in PEC["extras"].items() if e in x["sai_em"] and not l.startswith("resiste") and l not in ("xp_e_ouro_pct", "velocidade_ao_andar_pct", "dano_de_elemento_pct")] + (["dano_de_" + x for x in ("fogo", "frio", "raio", "podridao")] if e in PEC["extras"]["dano_de_elemento_pct"]["sai_em"] else []) for e in ENC}
SOLTOS = {"golpe", "critico", "sangramento", "conjurar", "corpo_vira_mana", "erguer", "ultimate", "morte_de_lacaio", "morte", "uma_habilidade"}
def serve(p, b):
    "alguém nesta build usa o poder?"
    m = POD[p]["muda"]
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
    largo = LEVA_MAX == 2 and not b.get("_fundo")
    for i in range(pontos):
        nv = min(30, i + 2)
        vez = {}
        for n in cheia + PASS + list(b["habilidades"]):
            a = ARV[n]; vez[n] = vez.get(n, 0) + 1
            if largo and a["tipo"] == "habilidade" and tem(n, nv) >= vez[n]: continue      # primeiro um ponto em cada coisa, depois os graus
            if a["leva"] > LEVA_MAX: continue
            if a["nivel"] > nv or a["gastos"] > gastos or tem(n, nv) >= a["graus"] or any(tem(p, nv) < q for p, q in a["pede"].items()): continue
            if a["tipo"] == "variacao" and any(ARV[x].get("de") == a["de"] for x in g if x != n): continue
            g[n] = g.get(n, 0) + 1; gastos += 1; ordem.append(n); break
    return ordem
def _u(r): u = r.choice(ULTIMATES); return {u: r.choice(list(HAB[u]["letras"]))}
ARMADURAS = [k for k, x in ARMD.items() if x["o_que"] == "armadura"]
def veste_tres(b, a, r):
    "três a cinco peças da mesma armadura, com as famílias dela"
    for e in r.sample(ENC[1:], r.choice((3, 4, 5))): b["pecas"][e].update(armadura=a, familia=ARMD[a]["pecas"][e])
def nova(r):
    b = {"caminho": r.choice(CAMINHOS), "ultimate": _u(r), "habilidades": {}, "pecas": {}}
    for h in r.sample(HABS, 4): b["habilidades"][h] = r.choice(list(HAB[h]["letras"]))
    for e in ENC: b["pecas"][e] = {"familia": r.choice(FAMS[e]), "atributo": r.choice(ATR["nas_pecas"]["encaixes"][e]), "linha": r.choice(LIN[e])}
    veste_tres(b, r.choice(ARMADURAS), r); b["emenda"] = r.choice(("da", "custa")); b["quatro"] = r.choice(list(b["habilidades"]))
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
    if tipo["maos"] == 1 and b["pecas"]["mao_esquerda"]["familia"] not in MAOS: b["pecas"]["mao_esquerda"] = {"familia": r.choice(MAOS)}
    for e in ENC[1:]:
        p = b["pecas"][e]
        if ARMD.get(p.get("armadura"), {}).get("pecas", {}).get(e) != p["familia"]: p["armadura"] = r.choice([a for a in ARMADURAS if ARMD[a]["pecas"][e] == p["familia"]])
    if b["quatro"] not in b["habilidades"]: b["quatro"] = r.choice(list(b["habilidades"]))
    b["arvore"] = gasta(b, [b["caminho"]] + list(b["habilidades"]) + list(b["ultimate"]) + list(b["habilidades"].values()) + list(b["ultimate"].values()) + b["_p"][:9] + list(b["habilidades"]) * 2 + b["_p"][9:] * 2)
def troca(b, r):
    b = json.loads(json.dumps(b)); q = r.random()
    if q < .22:
        h = list(b["habilidades"].items()); i = r.randrange(4); n = r.choice([x for x in HABS if x not in b["habilidades"]]); h[i] = (n, r.choice(list(HAB[n]["letras"]))); b["habilidades"] = dict(h)
    elif q < .32: h = r.choice(list(b["habilidades"])); b["habilidades"][h] = r.choice(list(HAB[h]["letras"]))
    elif q < .37: b["caminho"] = r.choice(CAMINHOS)
    elif q < .40: b["ultimate"] = _u(r)
    elif q < .46: b["pecas"]["arma"]["familia"] = r.choice(FAMS["arma"]); b["pecas"].pop("mao_esquerda", None)
    elif q < .50 and NA_ARMA: e = r.choice(NA_ARMA); b["pecas"]["arma"].pop("elemento", 0); b["pecas"]["arma"].update({"elemento": e} if e else {})
    elif q < .62: e = r.choice(ENC); b["pecas"][e].pop("unico", 0); b["pecas"][e]["poder"] = r.choice(list(POD))
    elif q < .70 and not SO_B1B:
        u = r.choice([k for k, x in UNI.items() if x["encaixe"] in ENC]); e = UNI[u]["encaixe"]
        for p in b["pecas"].values(): p.pop("unico", 0)
        b["pecas"][e].update(unico=u, familia=UNI[u]["familia"])
    elif q < .78: e = r.choice(ENC[1:]); b["pecas"][e]["familia"] = r.choice(FAMS[e])
    elif q < .82: e = r.choice(ENC); b["pecas"][e]["linha"] = r.choice(LIN[e])
    elif q < .84: e = r.choice(ENC); b["pecas"][e]["atributo"] = r.choice(ATR["nas_pecas"]["encaixes"][e])
    elif q < .85: b["emenda"] = r.choice(("da", "custa"))
    elif q < .86: b["quatro"] = r.choice(list(b["habilidades"]))
    elif q < .90: veste_tres(b, r.choice(ARMADURAS), r)
    elif q < .92 and "mao_esquerda" in b["pecas"]: b["pecas"]["mao_esquerda"] = {"familia": r.choice(MAOS)}
    elif LEVA_MAX == 2 and q < .93: b["_fundo"] = not b.get("_fundo")
    else: i, j = r.randrange(9), r.randrange(len(PASS)); b["_p"][i], b["_p"][j] = b["_p"][j], b["_p"][i]
    arruma(b, r); return b
def so_b1b():
    "deixa na procura só o que a B1b tem: leva 1, sem lendário, sem única, sem Ultimate, sem elemento na arma, Normal, uma linha certa por peça"
    global LEVA_MAX, SO_B1B, NA_ARMA, CAMINHOS, HABS, PASS, ARMADURAS
    LEVA_MAX, SO_B1B, NA_ARMA = 1, True, []; um = lambda l, D: [k for k in l if D[k]["leva"] <= 1]
    CAMINHOS, HABS, PASS, ARMADURAS = um(CAMINHOS, ARV), um(HABS, ARV), um(PASS, ARV), um(ARMADURAS, ARMD)
    for e in ENC: FAMS[e] = um(FAMS[e], ARMA if e == "arma" else ARMD); LIN[e] = [l for l in LIN[e] if PEC["extras"].get(l, {}).get("etapa") == "B1b"]
    for nv in (5, 10): e = ETAPA[nv]; ETAPA[nv] = (e[0], 0, min(1, e[2]), 0, e[4])
def _procura_b1b(a):
    so_b1b(); nv, alvo, k = a
    if isinstance(k, int): return a, quebra(nv, alvo, 4, 2000, k)
    b = na_etapa_1(BUILD[k], nv)
    for e, p in b["pecas"].items():      # veste-a com o que já cai
        p.pop("elemento", 0)
        if p["linha"] not in LIN[e]: p["linha"] = LIN[e][0]
        if e != "arma" and p["familia"] not in FAMS[e]: p["familia"] = FAMS[e][0]
    b["habilidades"] = {h: v or next(iter(HAB[h]["letras"])) for h, v in b["habilidades"].items()}; b["quatro"], b["emenda"] = b["barra_da_etapa_1"][0], "da"
    return a, veste(b, nv, alvo, 2000)
def md_b1b():
    "a pior combinação só com o que a B1b tem, contra a melhor das três builds dela, bem vestida"
    M = COMB["metas"]; ruim = []; tres_ = [k for k, b in BUILD.items() if b["leva"] == 1]; NOME = {"1": "Dano num só", "g": "Dano em cinco", "aguenta": "Ficar de pé", "forca": "Dano e defesa ao mesmo tempo"}
    META_ = {"1": "pior_contra_a_melhor_vestida_pct", "g": "pior_contra_a_melhor_vestida_pct", "aguenta": "pior_defesa_contra_a_melhor_vestida_pct", "forca": "pior_dano_e_defesa_contra_a_melhor_vestida_pct"}
    with Pool(2) as p: Q = p.map(_procura_b1b, [(nv, c, k) for nv in (5, 10) for c in NOME for k in (1, 2, 3, *tres_)], 1)
    o = ["| Nível | O que se procurou | Pior achada | Contra a melhor das três | Menos dano, com Guarda | Cura / perda: sem poção, com poção | Passa? |", "|---|---|---|---|---|---|---|"]; antes = dict(ETAPA)
    for nv in (5, 10): e = ETAPA[nv]; ETAPA[nv] = (e[0], 0, min(1, e[2]), 0, e[4])
    for nv in (5, 10):
        for c in NOME:
            n, b = max((r for a, r in Q if a[:2] == (nv, c) and isinstance(a[2], int)), key=lambda r: r[0]); topo = max(r[0] for a, r in Q if a[:2] == (nv, c) and isinstance(a[2], str)); y = conta(b, nv, "g")
            ok = n / topo * 100 <= M[META_[c]] and y["seca"] * 100 < M["cura_sem_pocao_pct"] and y["fica"] * 100 < M["cura_com_pocao_pct"]
            if not ok: ruim.append((nv, "B1b: " + NOME[c]))
            pc = b["pecas"]; t = f"{ARV[b['caminho']]['nome']}, {', '.join(HAB[h]['nome'] for h in b['habilidades'])}; {ARMA[pc['arma']['familia']]['nome']}; " + ", ".join(PEC["extras"][x["linha"]]["nome"].lower() for x in pc.values())
            o.append(f"| {nv} | {NOME[c]} | {t} | {n/topo*100:.0f}% | {y['red']:.0f}% | {y['seca']*100:.0f}%, {y['fica']*100:.0f}% | {'sim' if ok else '**não**'} |")
    ETAPA.update(antes); return "\n".join(o), ruim
# ---- etapa 2: o mesmo, com lendários, o Ofício de trevas, fogo e frio na arma, até o nível 12
# o Poder de cada ponto é o mais alto que aquele nível já deixa cair (rpg.json, poder_por_nivel): é a pior esquina da tabela
CASOS_2 = {"Casal tomado": (3, (2, 1, .7, 0, 1)), "Vilar tomada": (6, (2.5, 3, .7, 0, 2)), "Vale tomado": (8, (3, 4, 1, 0, 4)), "Três horas depois": (12, (3, 6, 1.5, 0, 4))}      # nível, e a linha de ETAPA: Poder/10, poderes, linhas, Tormento, força
def so_etapa2(caso):
    "deixa na procura só o que a etapa 2 tem, e põe o herói nesse ponto do jogo"
    global LEVA_MAX, SO_B1B, NA_ARMA, CAMINHOS, HABS, PASS, ARMADURAS, ULTIMATES, POD
    LEVA_MAX, SO_B1B, NA_ARMA = 2, True, ["frio", "fogo", None]; um = lambda l, D: [k for k in l if D[k]["leva"] <= 2]
    CAMINHOS, HABS, PASS, ARMADURAS, ULTIMATES = um(CAMINHOS, ARV), um(HABS, ARV), um(PASS, ARV), um(ARMADURAS, ARMD), um(ULTIMATES, ARV); POD = {k: x for k, x in POD.items() if x["leva"] <= 2}
    for e in ENC: FAMS[e] = um(FAMS[e], ARMA if e == "arma" else ARMD); LIN[e] = [l for l in LIN[e] if l in ("dano_de_fogo", "dano_de_frio") or PEC["extras"].get(l, {}).get("etapa") in ("B1b", "2")]
    nv, linha = CASOS_2[caso]; ETAPA[nv] = linha; return nv
def na_etapa_2(k):
    "a build com a barra que tem nesta etapa; as peças, escolhe-as `veste`"
    b = json.loads(json.dumps(BUILD[k])); x = b["na_etapa_2"]; b["habilidades"], b["ultimate"] = x["habilidades"], x["ultimate"]; b["quatro"], b["emenda"] = next(iter(x["habilidades"])), "da"
    b["arvore"] = [n for n in b["arvore"] if ARV[n]["leva"] <= 2]; b["pecas"].pop("mao_esquerda", 0)
    for e, p in b["pecas"].items():
        for q in ("unico", "na_habilidade", "elemento", "poder"): p.pop(q, 0)
        if e == "arma": p["familia"] = x["arma"]
        elif p["familia"] not in FAMS[e]: p["familia"] = FAMS[e][0]
        if p["linha"] not in LIN[e]: p["linha"] = LIN[e][0]
    b["_p"] = list(PASS); arruma(b, random.Random(1)); return b
def _procura_2(a):
    caso, alvo, k, tira = a; nv = so_etapa2(caso)
    for u in ULTIMATES: ARV[u]["nivel"] = 99 if tira == "sem Ultimate" else ler.catalogo(CLASSE, "arvore")[u]["nivel"]      # o processo serve para várias contas: repõe sempre
    if tira == "sem poder": e = ETAPA[nv]; ETAPA[nv] = (e[0], 0, *e[2:])
    n, b = quebra(nv, alvo, 4, 2500, k) if isinstance(k, int) else veste(na_etapa_2(k), nv, alvo, 2500)
    return a, n, b, {c: {q: v for q, v in conta(b, nv, c).items() if isinstance(v, (int, float)) or v is None} for c in "g1"}
def md_etapa_2():
    """As seis builds da etapa 2 entre elas, e a pior combinação contra a melhor das seis, bem vestida. A última tabela tira uma coisa de cada vez, para se ver quem quebra."""
    M = COMB["metas"]; ruim = []; seis = [k for k, b in BUILD.items() if "na_etapa_2" in b]; NOME = {"1": "Dano num só", "g": "Dano em cinco", "aguenta": "Ficar de pé", "forca": "Dano e defesa ao mesmo tempo"}
    META_ = {"1": "pior_contra_a_melhor_vestida_pct", "g": "pior_contra_a_melhor_vestida_pct", "aguenta": "pior_defesa_contra_a_melhor_vestida_pct", "forca": "pior_dano_e_defesa_contra_a_melhor_vestida_pct"}
    fim = "Três horas depois"; pede = [(o, c, k, "") for o in CASOS_2 for c in NOME for k in (1, 2, 3, 4, *seis)] + [(fim, c, k, t) for c in NOME for t in ("sem Ultimate", "sem poder") for k in (1, 2, 3, *seis)]
    with Pool(2) as p: Q = p.map(_procura_2, pede, 1)
    acha = lambda o, c, t, tipo: [(n, b, x, a[2]) for a, n, b, x in Q if a[0] == o and a[1] == c and a[3] == t and isinstance(a[2], tipo)]
    t1 = ["| Build | " + " | ".join(CASOS_2) + " | Num só, em cinco (no fim) | Aguenta (no fim) | Arma e poderes que a servem no fim |", "|---|" + "---|" * (len(CASOS_2) + 3)]; F = {}
    for o in CASOS_2:
        V = {c: {k: n for n, _, _, k in acha(o, c, "", str)} for c in ("1", "g", "aguenta")}; F[o] = {k: [V[c][k] / st.median(V[c].values()) for c in V] for k in seis}
    for k in seis:
        b = next(b for n, b, x, q in acha(fim, "g", "", str) if q == k); no = [(F[o][k][0] + F[o][k][1]) / 2 for o in CASOS_2]; z = F[fim][k]
        t1.append(f"| {BUILD[k]['nome']} | " + " | ".join(f"{v*100:.0f}%" for v in no) + f" | {z[0]*100:.0f}%, {z[1]*100:.0f}% | {z[2]*100:.0f}% | {ARMA[b['pecas']['arma']['familia']]['nome']}; {', '.join(POD[p['poder']]['nome'] for p in b['pecas'].values() if p.get('poder'))} |")
        ruim += [(k, o, f"{v*100:.0f}%") for v, o in zip(no, CASOS_2) if not M["build_do_meio_pct"][0] <= v * 100 <= M["build_do_meio_pct"][1]]
    t2 = ["| Ponto do jogo | O que se procurou | Pior achada | Contra a melhor das seis | Menos dano, com Guarda | Cura / perda: sem poção, com poção | Passa? |", "|---|---|---|---|---|---|---|"]; ab = {}
    for o in CASOS_2:
        for c in NOME:
            n, b, x, _ = max(acha(o, c, "", int), key=lambda r: r[0]); topo = max(r[0] for r in acha(o, c, "", str)); y = x["g"]; ab[o, c] = n / topo
            ok = n / topo * 100 <= M[META_[c]] and y["seca"] * 100 < M["cura_sem_pocao_pct"] and y["fica"] * 100 < M["cura_com_pocao_pct"]
            if c == "1": ok &= x["1"]["t_chefe"] / st.median(r[2]["1"]["t_chefe"] for r in acha(o, "1", "", str)) * 100 >= M["chefe_minimo_pct_do_tempo"]
            if not ok: ruim.append((o, "etapa 2: " + NOME[c]))
            np = CASOS_2[o][1][1]; pw = [p["poder"] for p in (b["pecas"][s] for s in ("arma", "peito", "cabeca", "bracos", "pernas", "pes"))][:np]
            t2.append(f"| {o} | {NOME[c]} | {ARV[b['caminho']]['nome']}, {', '.join(HAB[h]['nome'] for h in b['habilidades'])}; {ARMA[b['pecas']['arma']['familia']]['nome']}{' de ' + b['pecas']['arma']['elemento'] if b['pecas']['arma'].get('elemento') else ''}; {', '.join(POD[q]['nome'] for q in pw)} | {n/topo*100:.0f}% | {y['red']:.0f}% | {max(0, y['seca'])*100:.0f}%, {y['fica']*100:.0f}% | {'sim' if ok else '**não**'} |")
    cheio = {c: max(r[0] for r in acha(fim, c, "", int)) for c in NOME}; t3 = ["| No fim da etapa | Tudo | Sem a Ultimate | Sem lendários |", "|---|---|---|---|"]
    for c in NOME: t3.append(f"| {NOME[c]} | 100% | " + " | ".join(f"{max(r[0] for r in acha(fim, c, t, int))/cheio[c]*100:.0f}%" for t in ("sem Ultimate", "sem poder")) + " |")
    return "\n".join(t1), "\n".join(t2 + ["", "Quanto a pior combinação perde quando se tira cada coisa:", ""] + t3), ruim
def md_cair():
    "quantos golpes o deitam, sem beber nem esquivar, com o dano medido no jogo; só armadura, e depois com a Guarda"
    o = ["| Onde | Nível, Poder | Vida | Lenhador | Ajudante | Vizinha | Os três, com a Guarda |", "|---|---|---|---|---|---|---|"]; A_ = REC["armadura"]; G = REC["guarda"]["menos_dano_pct"] / 100
    for onde, nv, il, f, inv in (("Casal", 1, 0, 0, 0), ("Vilar", 4, 1, 1, 0), ("Pedralva", 6, 2, 2, 0), ("Última cidade, Normal", 9, 3, 4, 0), ("Tormento 6", 30, 6, 4, 6)):
        v = 100 + 6 * (nv - 1) + 10 * il; a = sum(A_["por_encaixe_a_cada_10_de_poder"].values()) * il; a = a / (a + A_["meio"])
        q = lambda d, g: math.ceil(v / (pancada(nv, f, inv, [[d, 1]]) * (1 - a) * (1 - g)) - 1e-9)
        o.append(f"| {onde} | {nv}, {il*10 or 'sem peças'} | {v} | {q(18,0)} | {q(10,0)} | {q(6,0)} | {q(18,G)} / {q(10,G)} / {q(6,G)} |")
    return "\n".join(o)
def nota_de(alvo, nivel):
    "o que se procura: dano em 1 ou em g, aguentar cinco, ou as duas coisas (a raiz de uma vezes a outra)"
    if alvo in "1g": return lambda b: conta(b, nivel, alvo)["total"]
    if alvo == "forca": return lambda b: (lambda x: (x["aguenta"] * x["total"]) ** .5)(conta(b, nivel, "g"))
    return lambda b: conta(b, nivel, "g")[alvo]
def quebra(nivel, alvo, voltas=12, passos=3000, semente=1):
    """Sobe por trocas, aceitando piorar cada vez menos; guarda o melhor que viu, e no fim volta a ele e só aceita o que sobe."""
    r = random.Random(semente * 1000 + nivel); melhor = None
    nota = nota_de(alvo, nivel)
    for v in range(voltas):
        b = nova(r); n = nota(b); topo = (n, b)
        for i in range(passos):
            fim = i > passos * .7
            if i == int(passos * .7) + 1: n, b = topo
            c = troca(b, r)
            if r.random() < .3: c = troca(c, r)
            x = nota(c)
            if x > n * (1 - (0 if fim else .12 * (1 - i / passos / .7) * r.random())): b, n = c, x
            if n > topo[0]: topo = (n, b)
        if not melhor or topo[0] > melhor[0]: melhor = topo
    return melhor
def veste(b, nivel, alvo, passos=1500, semente=1):
    "a mesma build (especialização, habilidades, arma e Ultimate) com as peças e as passivas que mais servem"
    r = random.Random(semente); b = json.loads(json.dumps(b)); fixo = {k: b[k] for k in ("caminho", "habilidades", "ultimate")}; a = b["pecas"]["arma"]["familia"]
    ja = list(dict.fromkeys(n for n in b["arvore"] if n in PASS)); b["_p"] = ja + [n for n in PASS if n not in ja]
    for x in b["pecas"].values(): x.pop("na_habilidade", 0)
    nota = nota_de(alvo, nivel); n = 0
    for i in range(passos):
        c = troca(b, r)
        if c["pecas"]["arma"]["familia"] != a or any(c[k] != v for k, v in fixo.items()): continue
        x = nota(c)
        if x > n: b, n = c, x
    return n, b
def diz(b):
    p = b["pecas"]
    return ", ".join([ARV[b["caminho"]]["nome"], *[f'{HAB[h]["nome"]} ({HAB[h]["letras"][v]["nome"]})' for h, v in b["habilidades"].items()], *[f'Ultimate {HAB[h]["nome"]} ({HAB[h]["letras"][v]["nome"]})' for h, v in b["ultimate"].items()]]) + "; " + ", ".join([ARMA[p["arma"]["familia"]]["nome"] + (" de " + p["arma"]["elemento"] if p["arma"].get("elemento") else "")] + [(UNI[x["unico"]] if x.get("unico") else POD[x["poder"]])["nome"] for x in p.values() if x.get("unico") or x.get("poder")]) + "".join(f"; 3 de {ARMD[a]['nome']}" for a in ARMADURAS if sum(x.get("armadura") == a for x in p.values()) >= 3)
# ================= tabelas
def completa(b):
    """A build não escreve o grau 4 nem a emenda da especialização: escolhe as que mais ferem, somando uma pessoa e cinco."""
    b = dict(b); nota = lambda x: sum(conta({**b, **x}, 30, c)["total"] / z[c] for c in "g1"); z = {c: conta(b, 30, c)["total"] for c in "g1"}
    b["quatro"] = max(b["habilidades"], key=lambda h: nota({"quatro": h})); b["emenda"] = max(("da", "custa"), key=lambda e: nota({"emenda": e})); return b
def na_etapa_1(b, nivel):
    """A build como se joga já na etapa 1: só nós, habilidades e peças da leva 1, sem poder, sem Ultimate, sem elemento que ainda não existe."""
    b = json.loads(json.dumps(b)); L = b["barra_da_etapa_1"]; v = b["habilidades"]
    b["habilidades"] = {h: v.get(h) for h in L}; b["arvore"] = [n for n in b["arvore"] if ARV[n]["leva"] <= 1]; b["ultimate"] = {next(iter(b["ultimate"])): next(iter(b["ultimate"].values()))}
    for p in b["pecas"].values(): p.pop("unico", 0); p.pop("na_habilidade", 0); p["poder"] = p.get("poder", "terceira_badalada")
    return b
def etapa_1():
    "as três builds da etapa 1 entre elas, sem o que ainda não existe"
    o = {}; g = {n: e for n, e in ETAPA.items()}
    for nv in (5, 10, 15):
        e = g[nv]; ETAPA[nv] = (e[0], 0, min(1, e[2]), 0, e[4]); q = {k: {c: conta(na_etapa_1(b, nv), nv, c) for c in "g1"} for k, b in BUILD.items() if b["leva"] == 1}; ETAPA[nv] = e
        z = {c: st.mean(x[c]["total"] for x in q.values()) for c in "g1"}; a = st.mean(x["g"]["aguenta"] for x in q.values())
        o[nv] = {k: dict(nota=(x["g"]["total"] / z["g"] + x["1"]["total"] / z["1"]) / 2, um=x["1"]["total"] / z["1"], cinco=x["g"]["total"] / z["g"], aguenta=x["g"]["aguenta"] / a, x=x) for k, x in q.items()}
    return o
def md_etapa_1():
    o = ["| Build | Nível 5 | 10 | 15 | Num só, em cinco (15) | Aguenta (15) | Mana: entra, gasta (15) | Estilhaço a cada |", "|---|---|---|---|---|---|---|---|"]; q = etapa_1()
    for k in q[15]: x = q[15][k]; g = x["x"]["g"]; o.append(f"| {BUILD[k]['nome']} | {q[5][k]['nota']*100:.0f}% | {q[10][k]['nota']*100:.0f}% | {x['nota']*100:.0f}% | {x['um']*100:.0f}%, {x['cinco']*100:.0f}% | {x['aguenta']*100:.0f}% | {g['renda']:.1f}, {g['gasto']:.1f} por segundo | {1/max(g['tiros'],1e-3):.1f} s |")
    return "\n".join(o)
def tabela(nivel):
    if "quatro" not in next(iter(BUILD.values())): BUILD.update({k: completa(b) for k, b in BUILD.items()})
    r = {k: {c: conta(b, nivel, c) for c in "g1"} for k, b in BUILD.items()}
    med = {c: st.median(x[c]["total"] for x in r.values()) for c in "g1"}
    ag = st.median(x["g"]["aguenta"] for x in r.values()); return r, med, ag
def nota_geral(x, med): return (x["g"]["total"] / med["g"] + x["1"]["total"] / med["1"]) / 2
def referencia(nivel=6):
    """O herói da B1a no Normal: cajado, quatro habilidades, sem especialização nem poder."""
    b = {"caminho": "voto_pira", "ultimate": {"cabido": "cabido_em_roda"}, "habilidades": {"estilhaco": None, "estalar": None, "avancar": None, "cortejo": None}, "arvore": [], "pecas": {"arma": {"familia": "baculo", "atributo": "forca", "linha": "dano_pct"}}}
    ETAPA[1], ETAPA[6] = (0, 0, 0, 0, 0), (2, 0, 0, 0, 2); return conta(b, nivel, "g"), conta(b, nivel, "1")
def medidas():
    "o tempo medido é de antes da B1a (cajado de perto, calor); a conta é do jogo novo. Falta medir outra vez"
    g, u = referencia(); base = u["total"]; F = 1 + .17 * 2; lin = []
    for n, v, t in (("Ajudante", 30, 2.0), ("Restolha", 30, 2.1), ("Cepo", 60, 3.6), ("Domingos (chefe)", 330, 16.0)):
        c = v * F / base / (1 if v > 200 else FOCO); lin.append((n, t, c, (c / t - 1) * 100))
    return lin
def entre_classes():
    """Cada classe nua, no nível 1: a média das armas dela, as habilidades de ferir e quem a acompanha."""
    o = {}
    for c in ler.classes():
        f = ler.ficha(c); t = {k: x for k, x in ler.catalogo(c, "armas").items() if x["o_que"] == "tipo"}
        g = lambda x, cen: GOLPE * st.mean(x["golpe"]["combo"]) / x["golpe"]["ciclo_s"] * BATE[x["golpe"]["faixa"]] * (x["cobre_em_5"] * 1.05 if cen == "g" else 1.15)
        if c == "necromante": h = {"g": 30 * 2.9 / 12 + 27 * 1.7 / 8, "1": 30 / 12 + 27 / 8}; comp = 8.5
        else:
            hs = ler.catalogo(c, "habilidades"); e = f["esboco"]; comp = e["companheiros"]
            h = {"g": sum(d * n / (hs[k]["recarga_s"] + 2) for k, (d, n) in e["habilidades"].items()), "1": sum(d / (hs[k]["recarga_s"] + 2) for k, (d, n) in e["habilidades"].items())}
        o[c] = {cen: st.mean(g(x, cen) for x in t.values()) + h[cen] + comp + f.get("esboco", {}).get("queimaduras", {}).get(cen, 0) for cen in "g1"}
    return o
def armas_iguais(nivel=30):
    """Cada arma nas mesmas builds: troca-se só ela, com um poder comum e sem peça única na mão. O que sobra é a arma."""
    tabela(nivel); o = {}
    for k, t in ARMA.items():
        if t["o_que"] != "tipo": continue
        v = []
        for b in BUILD.values():
            b = json.loads(json.dumps(b)); a = b["pecas"]["arma"]; a.pop("unico", 0); a.update(familia=next(f for f, x in ARMA.items() if x["o_que"] == "familia" and x["tipo"] == k), poder="terceira_badalada"); b["pecas"].pop("mao_esquerda", 0)
            for p in b["pecas"].values():
                if p.get("poder") and POD[p["poder"]]["muda"] in ARMA and p is not a: p["poder"] = "vespera"
            if t["maos"] == 1: b["pecas"]["mao_esquerda"] = {"familia": "rolo_dos_mortos"}
            v.append({c: conta(b, nivel, c) for c in "g1"})
        o[k] = {(q, c): st.median(x[c][q] for x in v) for q in ("golpe", "total", "aguenta") for c in "g1"}
    z = {c: st.median(x[c] for x in o.values()) for c in next(iter(o.values()))}
    for x in o.values(): x["nota"] = (x["total", "1"] / z["total", "1"] + x["total", "g"] / z["total", "g"]) / 2; x["pct"] = {c: x[c] / z[c] for c in z}
    return o
def md_armas():
    o = ["| Arma | Golpe dele, num só | Golpe dele, em cinco | A build inteira, num só | Em cinco | Média | Aguenta | Mana por segundo, sem falhar |", "|---|---|---|---|---|---|---|---|"]
    for k, x in armas_iguais().items(): o.append(f"| {ARMA[k]['nome']} | {x['golpe', '1']:.0f} | {x['golpe', 'g']:.0f} | {x['pct']['total', '1']*100:.0f}% | {x['pct']['total', 'g']*100:.0f}% | **{x['nota']*100:.0f}%** | {x['pct']['aguenta', 'g']*100:.0f}% | {ARMA[k]['golpe']['mana'] / ARMA[k]['golpe']['ciclo_s']:.1f} |")
    return "\n".join(o)
def preco_de_longe():
    "quem bate de longe tem de perder para a Foice em grupo, em aguentar e em mana; e para a Pá num só e em aguentar"
    a = armas_iguais(); c, f, p = a["cajado"], a["gadanha"], a["pa"]; mana = lambda k: ARMA[k]["golpe"]["mana"] / ARMA[k]["golpe"]["ciclo_s"]
    prova = {"Foice, golpe em cinco": c["golpe", "g"] < f["golpe", "g"] * .8, "Foice, build em cinco": c["total", "g"] < f["total", "g"], "Foice, aguenta": c["aguenta", "g"] < f["aguenta", "g"], "Foice, mana": mana("cajado") < mana("gadanha"), "Pá, num só": c["total", "1"] < p["total", "1"], "Pá, aguenta": c["aguenta", "g"] < p["aguenta", "g"]}
    return [f"o Cajado não paga a distância: {k}" for k, v in prova.items() if not v]
def md_nuas():
    "cada arma de cada classe, nua, contra o meio das armas da classe dela"
    o = ["| Classe | Arma | Num só, por segundo | Em cinco | Contra o meio da classe | Alcance |", "|---|---|---|---|---|---|"]
    for c in ler.classes():
        t = [x for x in ler.catalogo(c, "armas").values() if x["o_que"] == "tipo"]; g = lambda x, cen: GOLPE * st.mean(x["golpe"]["combo"]) / x["golpe"]["ciclo_s"] * BATE[x["golpe"]["faixa"]] * (x["cobre_em_5"] * 1.05 if cen == "g" else 1.15)
        z = {cen: st.mean(g(x, cen) for x in t) for cen in "g1"}
        for i, x in enumerate(t): o.append(f"| {'**' + ler.ficha(c)['nome'] + '**' if not i else ''} | {x['nome']} | {g(x, '1'):.1f} | {g(x, 'g'):.1f} | {(g(x, '1') / z['1'] + g(x, 'g') / z['g']) * 50:.0f}% | {x['golpe']['alcance_m']:g} m |")
    return "\n".join(o + ["", "Só vê o acerto. Na Bruxa do Fogo faltam a Queimadura, o lume do Livro e a bola do Cajado, que passa e rebenta: as armas dela comparam-se na [árvore dela](../revisao/arvore-bruxa-do-fogo.md)."])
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
        w(f"\n**Nível {nv}** (Poder {f[0]*10:g}, {'Normal' if not f[3] else 'Tormento ' + str(f[3])}). Meio: {med['1']:.0f} de dano por segundo em um, {med['g']:.0f} em cinco; parado no meio de cinco, cai em {st.median(x['g']['segundos'] for x in r.values()):.0f} s a beber e {st.median(x['g']['sem_beber'] for x in r.values()):.0f} s sem beber.\n")
        if nv != 30:
            w("| Build | Num só | Em cinco | Aguenta | Cai comum | forte | chefe |\n|---|---|---|---|---|---|---|")
            for k, x in r.items(): w(f"| {BUILD[k]['nome']} | {x['1']['total']/med['1']*100:.0f}% | {x['g']['total']/med['g']*100:.0f}% | {x['g']['aguenta']/ag*100:.0f}% | {cai(45,nv,x)} | {cai(120,nv,x)} | {cai(300,nv,x)} |")
        else:
            w("| Build | Num só | Em cinco | Média | Aguenta | Pico | Ele / habilidades / lacaios / estados | Cai comum | forte | chefe |\n|---|---|---|---|---|---|---|---|---|---|")
            for k, x in r.items():
                g = x["g"]; t = g["total"]; w(f"| {BUILD[k]['nome']} | {x['1']['total']/med['1']*100:.0f}% | {t/med['g']*100:.0f}% | **{nota_geral(x,med)*100:.0f}%** | {g['aguenta']/ag*100:.0f}% | {x['1']['pico']:.0f} | {g['golpe']/t*100:.0f} / {g['hab']/t*100:.0f} / {g['lac']/t*100:.0f} / {g['est']/t*100:.0f}% | {cai(45,nv,x)} | {cai(120,nv,x)} | {cai(300,nv,x)} |")
    return "\n".join(o)
def cai(v, nv, x):
    if v == 300: return f"{x['1']['t_chefe']:.1f} s"
    return f"{v * (1 + .17 * ETAPA[nv][4]) * INVV[ETAPA[nv][3]] / x['1']['total'] / (1 if v > 200 else FOCO):.1f} s"
def valores(k): return [round(nota_geral(R[0][k], R[1]) * 100) for R in map(tabela, NIVEIS)]
def md_rever():
    f = lambda v: f"{v}%" if 85 <= v <= 120 else f"**{v}%**"
    return "| Build | Se revê na etapa | Nível 5 | 10 | 20 | 30 |\n|---|---|---|---|---|---|\n" + "\n".join(f"| {b['nome']} | {b['rever']} | " + " | ".join(map(f, valores(k))) + " |" for k, b in BUILD.items() if b.get("rever"))
def grava_valor():
    "escreve em builds.json o valor de hoje das que ainda se vão rever"
    import re
    p = ler.D / CLASSE / "builds.json"; s = p.read_text()
    for k, b in BUILD.items():
        if b.get("rever"): s = re.sub(rf'(\n  "{k}": .*?"rever": "[^"]*")(, "valor_hoje": \[[^\]]*\])?', lambda m: m.group(1) + f', "valor_hoje": {valores(k)}', s, count=1)
    p.write_text(s)
def _vestir(a): return a, veste(BUILD[a[0]], a[1], a[2], 2000)[0]
def _quebrar(a): return a, quebra(*a)
def md_quebra(sementes=(1, 2, 3, 4, 5)):
    """A pior combinação, contra o meio das builds e contra as mesmas builds bem vestidas. Uma quebra é o que passa da melhor delas, e não o que tem peça boa."""
    M = COMB["metas"]; R = {nv: tabela(nv) for nv in NIVEIS}; ruim = []; alvos = ("1", "g", "aguenta", "forca")
    o = ["| Nível | O que se procurou | Pior achada | Contra o meio | Contra a melhor build bem vestida | Chefe cai em | Passa? |", "|---|---|---|---|---|---|---|"]
    d = ["| Nível | O que se procurou | Pior achada | Aguenta cinco | Contra o meio | Dano em cinco | Contra a melhor build bem vestida | Cura / perda: sem poção, com poção | Passa? |", "|---|---|---|---|---|---|---|---|---|"]
    with Pool(2) as p:
        V = dict(p.map(_vestir, [(k, nv, c) for k in BUILD for nv in NIVEIS for c in alvos], 4))
        Q = {}
        for (nv, alvo, *_), (n, b) in p.imap_unordered(_quebrar, [(nv, alvo, 6, 2500, e) for e in sementes for nv in NIVEIS for alvo in alvos]):
            if n > Q.get((nv, alvo), (0,))[0]: Q[nv, alvo] = (n, b)
    for nv in NIVEIS:
        r, med, ag = R[nv]
        for alvo, nome in (("1", "Dano num só, em chefe"), ("g", "Dano em cinco")):
            n, b = Q[nv, alvo]; topo = max(V[k, nv, alvo] for k in BUILD); ok = n / topo * 100 <= M["pior_contra_a_melhor_vestida_pct"]; x = [f"{n/med[alvo]*100:.0f}%", f"{n/topo*100:.0f}%", "–"]
            if alvo == "1": t, tm = conta(b, nv, "1")["t_chefe"], st.median(z["1"]["t_chefe"] for z in r.values()); ok &= t / tm * 100 >= M["chefe_minimo_pct_do_tempo"]; x[2] = f"{t:.1f} s; no meio, {tm:.1f} s"
            if not ok: ruim.append((nv, nome))
            o.append(f"| {nv} | {nome} | {diz(b)} | {' | '.join(x)} | {'sim' if ok else '**não**'} |")
        for alvo, nome, meta in (("aguenta", "Ficar de pé", "pior_defesa_contra_a_melhor_vestida_pct"), ("forca", "Dano e defesa ao mesmo tempo", "pior_dano_e_defesa_contra_a_melhor_vestida_pct")):
            n, b = Q[nv, alvo]; topo = max(V[k, nv, alvo] for k in BUILD); y = conta(b, nv, "g"); ok = n / topo * 100 <= M[meta] and y["fica"] * 100 < M["cura_com_pocao_pct"] and y["seca"] * 100 < M["cura_sem_pocao_pct"]
            if not ok: ruim.append((nv, nome))
            d.append(f"| {nv} | {nome} | {diz(b)} | {y['segundos']:.0f} s; no meio, {st.median(z['g']['segundos'] for z in r.values()):.0f} s | {y['aguenta']/ag*100:.0f}% | {y['total']/med['g']*100:.0f}% | {n/topo*100:.0f}% | {y['seca']*100:.0f}%, {y['fica']*100:.0f}% | {'sim' if ok else '**não**'} |")
        k = min(BUILD, key=lambda k: r[k]["g"]["aguenta"]); f = r[k]["g"]["aguenta"] / ag * 100
        if f < M["build_defesa_minima_pct"]: ruim.append((nv, f"{k} aguenta {f:.0f}%"))
    def linha(c, z): return "; ".join(f"nível {nv}, {st.median(V[k, nv, c] for k in BUILD)/z(nv)*100:.0f}% (a melhor, {max(V[k, nv, c] for k in BUILD)/z(nv)*100:.0f}%)" for nv in NIVEIS)
    o += ["", f"**As mesmas 17 builds com as melhores peças, contra o meio de hoje.** Num só: {linha('1', lambda n: R[n][1]['1'])}. Em cinco: {linha('g', lambda n: R[n][1]['g'])}."]
    d += ["", f"**As mesmas 17 builds vestidas para aguentar, contra o meio de hoje:** {linha('aguenta', lambda n: R[n][2])}.", "",
          "**A que menos aguenta, das 17:** " + "; ".join((lambda k: f"nível {nv}, {BUILD[k]['nome']}, {R[nv][0][k]['g']['aguenta']/R[nv][2]*100:.0f}%")(min(BUILD, key=lambda k: R[nv][0][k]["g"]["aguenta"])) for nv in NIVEIS) + "."]
    return "\n".join(o + ["", "**Defesa: parado no meio de cinco pessoas comuns**", ""] + d), ruim
def grava_no(cap, T):
    p = AQUI / cap; s = p.read_text()
    for a, x in T.items(): i, f = f"<!-- {a} -->", f"<!-- FIM {a} -->"; s = s[:s.index(i) + len(i)] + "\n" + x.strip() + "\n" + s[s.index(f):]
    p.write_text(s); print(cap, "escrito")
if __name__ == "__main__":
    if "--etapa2" in sys.argv:
        a, b, ruim = md_etapa_2(); print(a + "\n\n" + b); print("metas da etapa 2:", "passou" if not ruim else f"QUEBRADO {ruim}")
        if "--grava" in sys.argv: grava_no("lendarios-e-ultimate.md", {"BUILDS2": a, "PIOR2": b})
        sys.exit(1 if ruim else 0)
    if "--ver" in sys.argv:
        k = sys.argv[-1]
        for nv in NIVEIS:
            for c in "g1":
                x = tabela(nv)[0][k][c]; print(nv, c, {a: round(x[a], 2) for a in ("total", "golpe", "hab", "lac", "est", "aguenta", "pico", "red", "evita", "paga", "vu", "chg", "chh", "dcg")}, {a: round(v, 1) for a, v in x["det"].items()}, "base", {a: round(v, 2) for a, v in x["base"].items()}, "vezes", {a: round(v, 2) for a, v in x["vezes"].items()})
        sys.exit()
    g, u = referencia(1); t = g["golpe"] + g["hab"] + g["lac"]
    print("ref nível 1:", {a: round(g[a], 1) for a in ("golpe", "hab", "lac", "total")}, "num só", round(u["total"], 1))
    for n, m, c, e in medidas(): print(f"  {n}: medido {m} s, conta {c:.1f} s, erro {e:+.0f}%")
    T = md()
    if "--curto" not in sys.argv: print(T)
    ruim = [f"classe {c}: {cen} {v[cen]/entre_classes()['necromante'][cen]*100:.0f}%" for c, v in entre_classes().items() for cen in "g1" if not .85 <= v[cen] / entre_classes()["necromante"][cen] <= 1.2]
    print(md_classes()); print(md_ultimate())
    if CLASSE == "necromante":
        print(md_armas()); ruim += [f"arma {k}: média {x['nota']*100:.0f}%" for k, x in armas_iguais().items() if not .85 <= x["nota"] <= 1.2] + preco_de_longe(); print(md_cair())
    print(md_nuas()); rever = []
    if "--curto" in sys.argv:
        R = {nv: tabela(nv) for nv in NIVEIS}
        for k in BUILD: print(f"{k:15}", "  ".join(f"{nota_geral(R[nv][0][k], R[nv][1])*100:4.0f}" for nv in NIVEIS), "| 30: um, cinco, aguenta", *(f"{v*100:4.0f}" for v in (R[30][0][k]["1"]["total"]/R[30][1]["1"], R[30][0][k]["g"]["total"]/R[30][1]["g"], R[30][0][k]["g"]["aguenta"]/R[30][2])))
    for nv in NIVEIS:
        r, med, ag = tabela(nv)
        for k, x in r.items():
            z = nota_geral(x, med)
            if not .85 <= z <= 1.2: (rever if BUILD[k].get("rever") else ruim).append(f"{k} no nível {nv}: média {z*100:.0f}%")
    if CLASSE == "necromante":
        print(md_etapa_1())
        for nv, q in etapa_1().items(): ruim += [f"{k} na etapa 1, nível {nv}: {x['nota']*100:.0f}%" for k, x in q.items() if not .85 <= x["nota"] <= 1.2]
    print("\nFora de 85 a 120%:", ruim or "nenhuma"); print("A rever na etapa delas:", rever or "nenhuma")
    if "--rapido" not in sys.argv:
        Q, p = md_quebra(); QB, pb = md_b1b(); p += pb; print(Q); print(QB); print("metas:", "passou" if not p else f"QUEBRADO {p}"); ruim += p
        if "--grava" in sys.argv:
            grava_valor(); c = AQUI / "combate.md"; s = c.read_text()
            for a, x in (("TABELA", T), ("ETAPA1", md_etapa_1()), ("REVER", md_rever()), ("CLASSES", md_classes()), ("ARMAS", md_armas()), ("NUAS", md_nuas()), ("ULTIMATE", md_ultimate()), ("QUEBRA", Q), ("B1B", QB), ("CAIR", md_cair()), ("MEDIDO", "| Quem | Medido, antes da B1a | Conta, com a B1a | Diferença |\n|---|---|---|---|\n" + "\n".join(f"| {n} | {m} s | {q:.1f} s | {e:+.0f}% |" for n, m, q, e in medidas()))):
                i, f = f"<!-- {a} -->", f"<!-- FIM {a} -->"; s = s[:s.index(i) + len(i)] + "\n" + x.strip() + "\n" + s[s.index(f):]
            c.write_text(s); print("combate.md escrito")
    sys.exit(1 if ruim else 0)
