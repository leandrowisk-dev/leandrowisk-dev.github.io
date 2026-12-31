#!/usr/bin/env python3
"""A árvore livre: mede-a sem builds prontas, escreve as tabelas e copia-a para o jogo.
  livre.py            meio, descuido e a pior combinação nos níveis 5, 10, 20 e 30, num só e em 14, 24 e 40
  livre.py --troca    quanto vale cada escolha, trocando só ela
  livre.py --pilotos  as quatro árvores dos pilotos
  livre.py --grava    com as duas primeiras: escreve as tabelas em revisao/arvore-livre.md
  livre.py --copia    só copia para projeto/dados/arvore_livre.json e projeto/testes/arvores_de_piloto.json
É conta, não medida: quem confirma é o piloto."""
import copy, json, os, random, re, statistics as st, sys
from multiprocessing import Pool
import ler
from ler import AQUI
FONTE, PILOTOS = ler.D / "necromante/arvore_livre.json", ler.D / "necromante/arvores_de_piloto.json"
JOGO, JOGO_PILOTOS = AQUI.parent / "projeto/dados/arvore_livre.json", AQUI.parent / "projeto/testes/arvores_de_piloto.json"
A = ler.le(FONTE); ITENS, GRUPOS, ESP = A["itens"], A["grupos"], A["especializacoes"]
RAMOS = ("ajuste_1", "ajuste_2", "transformacao")
# ================= textos: o número vem sempre de `muda`
def num(v): return f"{round(v, 2):g}".replace(".", ",")
def escreve(texto, campos, resta=()):
    def troca(m):
        nome, _, f = m[1].partition(":"); v = campos
        if nome in resta: return m[0]
        for p in nome.split("."): v = v[p]
        return {"": num, "%": lambda v: num(v * 100) + "%", "+%": lambda v: "+" + num((v - 1) * 100) + "%", "=%": lambda v: num((v - 1) * 100) + "%", "-%": lambda v: num((1 - v) * 100) + "%", "-": lambda v: num(abs(v))}[f](v)
    return re.sub(r"\{([\w.]+(?::[-+=%]+)?)\}", troca, texto)
def abre(h, ramo=None): x = ITENS[h]; return x.get("abre", 1 if x["gratis"] else GRUPOS[x["grupo"]]["abre"]) if ramo is None else max(GRUPOS[x["grupo"]][ramo], abre(h))
def pontos_no(nivel): return nivel - 1 + sum(nivel >= n for n in A["regras"]["pontos"]["um_a_mais_nos_niveis"])
def para_o_jogo():
    "o que o jogo lê: sem a conta do simulador, com os textos já escritos e o nível em que cada coisa abre"
    d = copy.deepcopy(A); d["_leia"] = "Copiado de livro/dados/necromante/arvore_livre.json por livro/livre.py --copia: mude lá. abre = nível. graus = o valor de cada grau: comprados até graus_comprados, o resto só com peça. muda segue a regra de Frade._variar (x_vezes, x_mais); o que ela não conhece está em revisao/arvore-livre.md, por id. novo = o jogo ainda não sabe fazer."
    for h, x in d["itens"].items():
        x["abre"] = abre(h)
        for r, es in x["ramos"].items(): x["ramos"][r] = {"abre": abre(h, r), "escolhas": [{**{k: v for k, v in e.items() if k != "conta"}, "texto": escreve(e["texto"], e["muda"])} for e in es]}
    for e in d["especializacoes"].values(): e.pop("conta"); e["texto"], e["custa"] = (escreve(e[k], e["muda"]) for k in ("texto", "custa"))
    return d
def copia():
    JOGO.write_text(json.dumps(para_o_jogo(), ensure_ascii=False, indent=1) + "\n")
    if PILOTOS.exists(): JOGO_PILOTOS.write_text(PILOTOS.read_text())
ESCOLHA = {e["id"]: (h, r, e) for h, x in ITENS.items() for r, es in x["ramos"].items() for e in es}
def anda(b, nivel=30):
    "gasta os pontos de uma árvore pela ordem, nível a nível. Devolve os graus, as escolhas e o que a tela não deixaria"
    g, feitas, ruim, i = {h: 1 for h, x in ITENS.items() if x["gratis"]}, {}, [], 0
    for nv in range(2, nivel + 1):
        while i < min(len(b["ordem"]), pontos_no(nv)):
            n = b["ordem"][i]; i += 1
            if n.endswith("+"):
                h = n[:-1]
                if h not in g or g[h] >= A["regras"]["graus_comprados"]: ruim.append(f"ponto {i}: não há grau para comprar em {h}")
                else: g[h] += 1
            elif n in ITENS:
                if n in g or nv < abre(n): ruim.append(f"ponto {i}: {n} abre no nível {abre(n)}, e ele está no {nv}")
                g[n] = 1
            elif n not in ESCOLHA: ruim.append(f"ponto {i}: {n} não existe")
            else:
                h, r, _ = ESCOLHA[n]
                if h not in g or nv < abre(h, r) or (h, r) in feitas: ruim.append(f"ponto {i}: {n} pede {h} e nível {abre(h, r)}, e ele está no {nv}")
                feitas[h, r] = n
    return g, feitas, ruim
# ================= a conta
if __name__ == "__main__" or "livre_mede" in sys.modules: import simular as s
import horda_no_papel as H
QUANTOS = (14, 24, 40); SITUACOES = ("1", "14", "24", "40")
VIVOS_ = H.VIVOS
elo = lambda k: (1 - .75 ** k) / .25      # a Corrente perde um quarto a cada salto
CENA = {n: dict(n=n, junto=j, corpos=c, quedas=q, apanha=a, apaga=p) for n, j, c, q, a, p in ((14, 3, .5, .8, .42, 4), (24, 4, .7, 1.1, .50, 5.5), (40, 5, .9, 1.4, .67, 7))}
CONTA = {}
def prepara():
    "as contas que dependem do tamanho da horda saem de horda_no_papel.py, e não de palpite"
    for h, x in ITENS.items():
        for es in x["ramos"].values():
            for e in es: CONTA[e["id"]] = dict(e["conta"])
    for n in QUANTOS:
        t = H.tabela(n); c = CENA[n]
        c["presos"] = min(1, t["sopro"] / (.75 * VIVOS_ * n) / .52)      # numa horda, o Sopro não chega a todos: menos gente presa em cada momento
        c["alvos"] = {"estilhaco": t["estilhaco"], "corrente": elo(t["corrente"]), "estalar": t["estalar"], "sopro": t["sopro"], "apagar": c["apaga"], "vela_posta": 2.7, **{k: v for k, v in t.items() if k.startswith("arma_")},
                      "oficio_de_trevas": (98 * t["trevas"] + 35 * t["trevas_fim"]) / 133}
        def p(id, k, v): CONTA[id][f"{k}@{n}"] = round(v, 3)
        p("estilhaco_fura", "h:estilhaco", t["estilhaco_largo"] / t["estilhaco"] - 1); p("estilhaco_em_leque", "h:estilhaco", ITENS["estilhaco"]["ramos"]["transformacao"][0]["muda"]["dano_vezes"] * t["leque"] / t["estilhaco"] - 1)
        p("corrente_longa", "h:corrente", elo(t["corrente_mais"]) / elo(t["corrente"]) - 1); p("corrente_no_osso", "h:corrente", elo(t["corrente_osso"]) / elo(t["corrente"]) - 1)
        p("estouro_largo", "h:estalar", t["estalar_largo"] / t["estalar"] - 1); p("estouro_seco", "h:estalar", (ESCOLHA["estouro_seco"][2]["muda"]["centro_dano_vezes"] - 1) * t["estalar_centro"] / t["estalar"])
        p("sopro_alcance", "h:sopro", t["sopro_longe"] / t["sopro"] - 1); p("sopro_de_perto", "h:sopro", .35 * min(1, t["sopro_perto"] / t["sopro"])); p("sopro_longo", "h:sopro", 1.3 * t["sopro_faixa"] / t["sopro"] - 1)
        p("vela_acende", "h:vela_posta", t["vela_volta"] / 13.5); p("vela_que_cai", "h:vela_posta", 14 / 9 * t["vela_tomba"] / 13.5)
        p("trevas_largas", "ult", (98 * t["trevas_largas"] + 35 * t["trevas_fim"]) / (98 * t["trevas"] + 35 * t["trevas_fim"]) - 1)
        peso = 98 * t["trevas"] + 35 * t["trevas_fim"]; p("trevas_lentas", "ult", (140 * t["trevas"] + 35 * t["trevas_fim"]) / peso - 1); p("trevas_por_ele", "ult", min(1.26, .14 * 7 * c["quedas"]) * 35 * t["trevas_fim"] / peso)
        junta = lambda a: .25 * .5 * ((t[a] / t["estalar"] - 1) + (t["estilhaco_puxado"] / t["estilhaco"] - 1)); b = c["cova"] = junta("estalar_puxado"); m = junta("estalar_puxado5") - b
        for id, v in (("cova_longe", m), ("cova_de_dois", b * .4)): p(id, "hab", v); p(id, "golpe", v * .5)
    s.LIVRE = {k: e["conta"] for k, e in ESP.items()}
    v = lambda h, k, f=1: [ITENS[h]["graus"][k][i] * f for i in (0, 2, 4)]
    for h, k, f in (("estalar", "dano", 1), ("sopro", "dano", 1), ("estilhaco", "dano_vezes", s.GOLPE), ("corrente", "dano_vezes", s.GOLPE)): s.GOLPES_H[h] = (v(h, k, f), *s.GOLPES_H[h][1:])
    s.HAB["avancar"]["por_grau"].update({k: v("avancar", k) for k in ("dura_s", "dano_pct")})
    s.GOLPES_H["vela_posta"] = ([a * b * .5 for a, b in zip(v("vela_posta", "dano"), v("vela_posta", "dura_s"))], 2.7, .9)
    s.GOLPES_H["apagar"] = ([a + 5 * b for a, b in zip(v("apagar", "dano"), v("apagar", "resto_vezes"))], 3.2, 1); s.HAB["cova_antiga"]["conta"] = {"corpos": .1, "hab@g": .05, "golpe@g": .03}
if "s" in globals(): prepara()
BARRA = [h for h, x in ITENS.items() if x["tipo"] == "habilidade"]; MOLDES = [h for h, x in ITENS.items() if x["tipo"] == "molde"]; SUPREMA = next(h for h, x in ITENS.items() if x["tipo"] == "suprema")
PRINCIPAIS = [h for h in BARRA if ITENS[h]["grupo"] == "principal"]; COM_PECA = ("cabeca", "bracos", "pernas", "pes")
NIVEIS = (5, 10, 20, 30)
# Poder/10, poderes, linhas, Tormento, força. 20 e 30: tudo o que o livro já desenhou para as peças, exista ou não no jogo
s_linha = {5: (2, 2, .7, 0, 2), 10: (3, 5, 1.2, 0, 4), 20: (5, 4, 1.5, 3, 4), 30: (6, 6, 2, 6, 4)}
_tudo = {}
def poe_nivel(nv):
    "nos níveis 5 e 10, só as peças que o jogo tem; em 20 e 30, todas as que o livro tem"
    if not _tudo: _tudo.update(FAMS=dict(s.FAMS), LIN=dict(s.LIN), POD=dict(s.POD), ARMADURAS=list(s.ARMADURAS))
    ha = (lambda k, D: D[k]["leva"] <= 2) if nv <= 12 else (lambda k, D: True)
    for e in s.ENC:
        s.FAMS[e] = [k for k in _tudo["FAMS"][e] if ha(k, s.ARMA if e == "arma" else s.ARMD)]
        s.LIN[e] = [l for l in _tudo["LIN"][e] if nv > 12 or l in ("dano_de_fogo", "dano_de_frio") or s.PEC["extras"].get(l, {}).get("etapa") in ("B1b", "2")]
    s.POD = {k: x for k, x in _tudo["POD"].items() if ha(k, _tudo["POD"])}; s.ARMADURAS = [k for k in _tudo["ARMADURAS"] if ha(k, s.ARMD)]
    s.NA_ARMA = ["frio", "fogo", None] if nv <= 12 else ["frio", "fogo", "raio", "podridao", None]; s.ETAPA[nv] = s_linha[nv]
def pontua(b):
    if "_lista" in b:
        g, feitas, _ = anda(b["_lista"], b["_nivel"]); b["_g"] = g; b["_sobra"] = 0; b["_e"] = {h: [] for h in ITENS if h in g}
        for (h, _), n in feitas.items(): x = ESCOLHA[n][2]; b["_e"][h].append({"id": n, "conta": CONTA[n], "muda": x["muda"], "produz": x.get("produz", [])})
        return
    "gasta os pontos na ordem da build: primeiro aprende o que está na barra, depois o que a ordem disser"
    nv = b["_nivel"]; pts = b.get("_pontos", pontos_no(nv)); hs = list(b["habilidades"]) + MOLDES + ([SUPREMA] if nv >= abre(SUPREMA) else [])
    g = {h: 1 for h in ITENS if ITENS[h]["gratis"]}; e = {h: {} for h in hs}
    for h in hs:
        if h not in g and pts > 0: g[h] = 1; pts -= 1
    for h, r in b["_ordem"]:
        if pts <= 0: break
        if h not in hs or h not in g: continue
        if r == "grau":
            if g[h] < 5: g[h] += 1; pts -= 1
        elif nv >= abre(h, r) and r not in e[h]: e[h][r] = ITENS[h]["ramos"][r][b["_lado"][h][r]]; pts -= 1
    mais = {}
    for x in COM_PECA:
        l = b["pecas"][x]["linha"]; h = l[5:]
        if l.startswith("grau:") and h in g and h in hs: mais[h] = min(mais.get(h, 0) + 1, ITENS[h].get("graus_de_peca", A["regras"]["graus_de_peca"]))
    for h, k in mais.items(): g[h] += k
    b["_e"] = {h: [{"id": x["id"], "conta": CONTA[x["id"]], "muda": x["muda"], "produz": x.get("produz", [])} for x in v.values()] for h, v in e.items()}
    b["_g"] = g; b["_sobra"] = pts; b["ultimate"] = {SUPREMA: None}; b["caminho"] = "voto_pira"
def arruma(b, r):
    b["pecas"]["arma"].setdefault("poder", None); b["quatro"], b["emenda"], b["_p"] = next(iter(b["habilidades"])), None, []
    linhas = {e: p["linha"] for e, p in b["pecas"].items() if "linha" in p}
    _gasta, s.gasta = s.gasta, lambda *x: []; s.arruma(b, r); s.gasta = _gasta
    for e, l in linhas.items():
        if e in b["pecas"]: b["pecas"][e]["linha"] = l
    if "mao_esquerda" in b["pecas"] and "linha" not in b["pecas"]["mao_esquerda"]: b["pecas"]["mao_esquerda"]["linha"] = "nada"
    pontua(b)
def linha(e, nv, r, b): return "grau:" + r.choice(list(b["habilidades"]) + MOLDES) if nv >= 20 and e in COM_PECA and r.random() < .3 else r.choice(s.LIN[e])
def pedras(r, nv):
    n = (0 if nv < 5 else 1 if nv < 10 else 2); return r.sample(list(ESP), min(n, r.choice((n, n, n, max(0, n - 1)))))
def barra_ao_acaso(r):
    "uma Principal, quase sempre; o resto ao acaso"
    p = [r.choice(PRINCIPAIS)] if r.random() < .85 else []; return p + r.sample([h for h in BARRA if h not in PRINCIPAIS], 4 - len(p))
def nova(r, nv, barra=None, esp=None):
    b = {"caminho": "voto_pira", "ultimate": {SUPREMA: None}, "_nivel": nv, "pedras": pedras(r, nv) if esp is None else list(esp), "habilidades": {h: None for h in barra or barra_ao_acaso(r)}, "pecas": {}}
    b["_lado"] = {h: {q: r.randrange(len(ITENS[h]["ramos"][q])) for q in RAMOS} for h in ITENS}
    o = [(h, q) for h in ITENS for q in (*RAMOS, "grau", "grau", "grau", "grau")]; r.shuffle(o); b["_ordem"] = o
    for e in s.ENC: b["pecas"][e] = {"familia": r.choice(s.FAMS[e]), "atributo": r.choice(s.ATR["nas_pecas"]["encaixes"][e]), "linha": linha(e, nv, r, b)}
    s.veste_tres(b, r.choice(s.ARMADURAS), r); arruma(b, r); return b
def muda(b, r, livre, so_pecas):
    b = json.loads(json.dumps(b)); nv = b["_nivel"]; q = r.random(); p = b["pecas"]
    if so_pecas and q < .55: q = .55 + r.random() * .45
    if q < .18: h = r.choice(list(b["_lado"])); t = r.choice(RAMOS); b["_lado"][h][t] = r.randrange(len(ITENS[h]["ramos"][t]))
    elif q < .45: i, j = r.randrange(24), r.randrange(len(b["_ordem"])); b["_ordem"].insert(i, b["_ordem"].pop(j))
    elif q < .55 and livre:
        if r.random() < .6: hs = list(b["habilidades"]); hs[r.randrange(4)] = r.choice([x for x in BARRA if x not in hs]); b["habilidades"] = {h: None for h in hs}
        else: b["pedras"] = pedras(r, nv)
    elif q < .62 and livre: p["arma"]["familia"] = r.choice(s.FAMS["arma"]); p.pop("mao_esquerda", 0)
    elif q < .67: e = r.choice(s.NA_ARMA); p["arma"].pop("elemento", 0); p["arma"].update({"elemento": e} if e else {})
    elif q < .78: p[r.choice(s.ENC)]["poder"] = r.choice(list(s.POD))
    elif q < .80 and nv >= 20:
        u = r.choice([k for k, x in s.UNI.items() if x["encaixe"] in s.ENC and (livre or x["encaixe"] != "arma")]); e = s.UNI[u]["encaixe"]
        for x in p.values(): x.pop("unico", 0)
        p[e].update(unico=u, familia=s.UNI[u]["familia"])
    elif q < .88: e = r.choice(s.ENC); p[e]["linha"] = linha(e, nv, r, b)
    elif q < .92: e = r.choice(s.ENC[1:]); p[e]["familia"] = r.choice(s.FAMS[e])
    elif q < .95: e = r.choice(s.ENC); p[e]["atributo"] = r.choice(s.ATR["nas_pecas"]["encaixes"][e])
    else: s.veste_tres(b, r.choice(s.ARMADURAS), r)
    arruma(b, r); return b
def faz(b, c):
    "a conta inteira num só ('1') ou contra uma horda"
    s.HORDA = None if c == "1" else CENA[int(c)]
    if s.HORDA: x = s.HAB["cova_antiga"]["conta"]; x["hab@g"], x["golpe@g"] = s.HORDA["cova"], s.HORDA["cova"] * .5
    try: return s.conta(b, b["_nivel"], "1" if c == "1" else "g")
    finally: s.HORDA = None
def nota(b, alvo):
    if alvo in SITUACOES: return faz(b, alvo)["total"]
    x = faz(b, "24")
    return x["aguenta"] if alvo == "aguenta" else (x["aguenta"] * x["total"]) ** .5 if alvo == "forca" else (x["total"] * faz(b, "1")["total"]) ** .5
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
def resumo(b):
    x = {c: faz(b, c) for c in SITUACOES}; g = x["24"]
    return {**{c: x[c]["total"] for c in SITUACOES}, "aguenta": g["aguenta"], "forca": (g["aguenta"] * g["total"]) ** .5, "red": g["red"], "seca": g["seca"], "fica": g["fica"], "chefe": x["1"]["t_chefe"]}
def _uma(a):
    nv, modo, alvo, k = a; poe_nivel(nv); r = random.Random(f"{a}")
    if modo == "pior": b = sobe(nova(r, nv), alvo, 3000, r, True)
    elif modo == "acaso": b = sobe(nova(r, nv), "mistura", 120, r, so_pecas=True)
    else: b = sobe(nova(r, nv), alvo, 700, r)
    return a, b, resumo(b)
def nome(b):
    o = []
    for h in MOLDES + list(b["habilidades"]) + [SUPREMA]:
        v = [next(y["nome"] for es in ITENS[h]["ramos"].values() for y in es if y["id"] == e["id"]) for e in b["_e"].get(h, ())]
        if b["_g"].get(h) and (v or b["_g"][h] > 1 or h in b["habilidades"]): o.append(f'{ITENS[h]["nome"]} {b["_g"][h]}' + (f' ({", ".join(v)})' if v else ""))
    p = b["pecas"]; q = s_linha[b["_nivel"]][1]; pw, k = [], 0
    for e in ("arma", "peito", "cabeca", "bracos", "pernas", "pes"):
        if p[e].get("unico"): pw += [s.UNI[p[e]["unico"]]["nome"]] if b["_nivel"] >= 20 else []
        elif k < q: k += 1; pw.append(_tudo["POD"][p[e]["poder"]]["nome"])
    return f'{" e ".join(ESP[x]["nome"] for x in b["pedras"]) or "sem especialização"}; ' + ", ".join(o) + f'; {s.ARMA[p["arma"]["familia"]]["nome"]}{" de " + p["arma"]["elemento"] if p["arma"].get("elemento") else ""}; ' + ", ".join(pw)
BUSCA = {"1": "Num só", "14": "Em 14", "24": "Em 24", "40": "Em 40", "aguenta": "Aguentar", "forca": "Dano e defesa"}
FUNDO = int(os.environ.get("FUNDO", 6))
def mede(niveis=NIVEIS, fundo=FUNDO):
    ped = [(nv, "pior", c, k) for nv in niveis for c in BUSCA for k in range(fundo)] + [(nv, "atento", c, k) for nv in niveis for c in BUSCA for k in range(36)] + [(nv, "atento", "mistura", k) for nv in niveis for k in range(28)] + [(nv, "acaso", "mistura", k) for nv in niveis for k in range(40)]
    with Pool(2) as p: return p.map(_uma, ped, 3)
def tabelas(R, niveis=NIVEIS):
    de = lambda nv, modo, c: [(b, x) for a, b, x in R if a[:3] == (nv, modo, c)]; ruim = []; M = s.COMB["metas"]
    t1 = ["| Pior combinação, contra o meio | " + " | ".join(f"Nível {n}" for n in niveis) + " |", "|---|" + "---|" * len(niveis)]; t2 = ["| Nível | O que procurou | Contra o meio | A combinação |", "|---|---|---|---|"]
    poe_nivel(30)
    for c, n in BUSCA.items():
        l = []
        for nv in niveis:
            meio = st.median(x[c] for _, x in de(nv, "atento", c)); b, x = max(de(nv, "pior", c), key=lambda z: z[1][c]); v = x[c] / meio * 100; l.append(f"{v:.0f}%")
            if v > 150 or x["seca"] * 100 >= M["cura_sem_pocao_pct"] or x["fica"] * 100 >= M["cura_com_pocao_pct"]: ruim.append(f"nível {nv}, {n}: {v:.0f}%, cura {x['seca']*100:.0f}/{x['fica']*100:.0f}%")
            if c == "1" and x["chefe"] < .6 * st.median(y["chefe"] for _, y in de(nv, "atento", "1")): ruim.append(f"nível {nv}: chefe depressa demais")
            t2.append(f"| {nv} | {n} | {v:.0f}% | {nome(b)} |")
        t1.append(f"| {n} | " + " | ".join(l) + " |")
    t3 = ["| O resto | " + " | ".join(f"Nível {n}" for n in niveis) + " |", "|---|" + "---|" * len(niveis)]; q = {}
    for nv in niveis:
        A_ = de(nv, "atento", "mistura"); med = {c: st.median(x[c] for _, x in A_) for c in SITUACOES}; m = lambda x: 100 * (x["1"] / med["1"] + x["24"] / med["24"]) / 2
        q[nv] = (med, sorted(m(x) for _, x in A_), sorted(m(x) for _, x in de(nv, "acaso", "mistura")))
        if q[nv][2][len(q[nv][2]) // 10] < 70: ruim.append(f"nível {nv}: o descuido perde demais")
    t3.append("| Oito em cada dez, com atenção | " + " | ".join(f"{z[len(z)//10]:.0f} a {z[-1-len(z)//10]:.0f}%" for _, z, _ in q.values()) + " |")
    t3.append("| Tudo ao acaso: a do meio | " + " | ".join(f"{st.median(z):.0f}%" for _, _, z in q.values()) + " |")
    t3.append("| Tudo ao acaso: uma em dez fica abaixo de | " + " | ".join(f"{z[len(z)//10]:.0f}%" for _, _, z in q.values()) + " |")
    t3.append("| Dano do meio por segundo, num só / 14 / 24 / 40 | " + " | ".join(" / ".join(f"{m[c]:.0f}" for c in SITUACOES) for m, _, _ in q.values()) + " |")
    P = [b for a, b, _ in R if a[1] == "pior"]; n = {}
    for b in P:
        for h in [*b["habilidades"], *b["pedras"], *(e["id"] for v in b["_e"].values() for e in v)]: n[h] = n.get(h, 0) + 1
    usa = sorted(((v / len(P) * 100, k) for k, v in n.items()), reverse=True); ruim += [f"{k} em {v:.0f}% das piores" for v, k in usa if v > 80]
    return "\n".join(t1), "\n".join(t3), "\n".join(t2), usa, ruim
# ================= quanto vale cada escolha
def _troca(a):
    h, q, nv, n = a; poe_nivel(nv); r = random.Random(f"{a}"); es = ITENS[h]["ramos"][q]; o = [[] for _ in es]
    for k in range(n):
        barra = [h] + r.sample([x for x in BARRA if x != h and not (h in PRINCIPAIS and x in PRINCIPAIS)], 3) if h in BARRA else None
        b = sobe(nova(r, nv, barra), "mistura", 60, r, so_pecas=True); b["_ordem"] = [tuple(x) for x in b["_ordem"] if tuple(x) != (h, q)]; v = []
        for lado in range(-1, len(es)):
            c = json.loads(json.dumps(b)); c["_pontos"] = pontos_no(nv) - (lado < 0)
            if lado >= 0: c["_ordem"].insert(0, (h, q)); c["_lado"][h][q] = lado
            pontua(c); x = resumo(c); v.append([x[z] for z in (*SITUACOES, "aguenta")])
        for i in range(len(es)): o[i].append([v[i + 1][j] / v[0][j] for j in range(5)])
    return h, q, [[100 * (st.mean(x[j] for x in l) - 1) for j in range(5)] for l in o]
def troca(nv=20, n=48):
    with Pool(2) as p: R = p.map(_troca, [(h, q, nv, n) for h in ITENS for q in RAMOS], 1)
    o = ["| Habilidade | Escolha | Num só | Em 14 | Em 24 | Em 40 | Aguenta | Ganha em |", "|---|---|---|---|---|---|---|---|"]; ruim = []
    for h, q, V in R:
        for i, v in enumerate(V):
            e = ITENS[h]["ramos"][q][i]; irmas = [w for j, w in enumerate(V) if j != i]; muitos = lambda w: w[2]
            eixo = {"um só": lambda w: w[0], "14": lambda w: w[1], "24": lambda w: w[2], "40": lambda w: w[3], "defesa": lambda w: w[4]}
            ganha = [k for k, f in eixo.items() if f(v) >= 1 and f(v) >= max(map(f, irmas))]
            if max(v) < 1: ruim.append(f"{e['nome']} ({ITENS[h]['nome']}): menos de 1% em tudo")
            elif not ganha: ruim.append(f"{e['nome']} ({ITENS[h]['nome']}): perde sempre das irmãs")
            if max(v) > 12: ruim.append(f"{e['nome']} ({ITENS[h]['nome']}): forte demais, {max(v):.0f}%")
            o.append(f"| {ITENS[h]['nome'] if i == 0 and q == RAMOS[0] else ''} | {e['nome']} | " + " | ".join(f"{x:+.1f}" for x in v) + f" | {', '.join(ganha) or '**nada**'} |")
    return "\n".join(o), ruim
def _espec(a):
    nv, k = a; poe_nivel(nv); r = random.Random(f"esp{a}"); b = sobe(nova(r, nv, None, ()), "mistura", 80, r, so_pecas=True); o = {}
    if "estalar" not in b["habilidades"]: b["habilidades"] = dict([*list(b["habilidades"].items())[:3], ("estalar", None)])
    ks = list(ESP)
    for p in [(), *((x,) for x in ks), *((x, y) for i, x in enumerate(ks) for y in ks[i + 1:])]:
        c = json.loads(json.dumps(b)); c["pedras"] = list(p); pontua(c); x = resumo(c); o[p] = [x[z] for z in (*SITUACOES, "aguenta")]
    return o
def especs(nv=20, n=120):
    with Pool(2) as p: R = p.map(_espec, [(nv, k) for k in range(n)], 4)
    o = ["| Especialização | Num só | Em 14 | Em 24 | Em 40 | Aguenta |", "|---|---|---|---|---|---|"]
    for p in R[0]: o.append(f"| {' e '.join(ESP[x]['nome'] for x in p) or 'Nenhuma'} | " + " | ".join(f"{100*st.mean(x[p][j]/x[()][j] for x in R):.0f}%" for j in range(5)) + " |")
    return "\n".join(o)
def _piloto(a):
    k, nv, n = a; poe_nivel(10 if nv <= 12 else nv); r = random.Random(f"{a}"); p = ler.le(PILOTOS)["itens"][k]; pn = 10 if nv <= 12 else nv
    b = nova(r, pn, p["barra"], p["especializacoes"]); b["_lista"] = {"ordem": p["ordem"][:pontos_no(nv)]}
    b["pecas"]["arma"]["familia"] = r.choice([f for f in s.FAMS["arma"] if s.ARMA[f]["tipo"] == p["arma"]["tipo"]]); b["pecas"]["arma"].pop("elemento", 0)
    if p["arma"]["elemento"]: b["pecas"]["arma"]["elemento"] = p["arma"]["elemento"]
    arruma(b, r); guarda_arma = json.dumps(b["pecas"]["arma"])
    for _ in range(150):
        c = muda(b, r, False, True); c["pecas"]["arma"].update({q: v for q, v in json.loads(guarda_arma).items() if q in ("familia", "elemento")})
        if not p["arma"]["elemento"]: c["pecas"]["arma"].pop("elemento", 0)
        if nota(c, "forca" if k == "aguenta" else "mistura") > nota(b, "forca" if k == "aguenta" else "mistura"): b = c
    return k, nv, resumo(b)
def pilotos():
    "as quatro árvores dos pilotos contra o meio: provam que são diferentes, e não que são as melhores"
    P = ler.le(PILOTOS)["itens"]; NV = (10, 20); o = ["| Árvore de piloto | Nível | Num só | Em 14 | Em 24 | Em 40 | Aguenta |", "|---|---|---|---|---|---|---|"]; cs = (*SITUACOES, "aguenta")
    with Pool(2) as p: R = p.map(_piloto, [(k, nv, n) for k in P for nv in NV for n in range(16)], 2); M = p.map(_uma, [(nv, "atento", "mistura", k) for nv in NV for k in range(60)], 2)
    for k in P:
        for nv in NV: o.append(f"| {k.capitalize()} | {nv} | " + " | ".join(f"{100 * st.median(x[c] for q, w, x in R if (q, w) == (k, nv)) / st.median(x[c] for a, _, x in M if a[0] == nv):.0f}%" for c in cs) + " |")
    return "\n".join(o), [f"{k}: {r}" for k, b in P.items() for r in anda(b)[2]]
def md_escolhas():
    o = []
    for h, x in ITENS.items():
        o.append(f"#### {x['nome']}\n**{GRUPOS[x['grupo']]['nome']}, abre no nível {abre(h)}.** " + (re.sub(r"\{([\w.]+)\}", lambda m: f'{num(x["graus"][m[1]][0])} a {num(x["graus"][m[1]][4])}' if x["graus"][m[1]][0] != x["graus"][m[1]][4] else num(x["graus"][m[1]][0]), x["diz"]) if "diz" in x else {"golpe": "Sem botão a mais: é o Ataque.", "erguer": "Sozinha: não gasta espaço nem mana."}[h]).rstrip(".") + ".\n")
        o.append("| Grau | " + " | ".join(f"{i+1}" + (" (peça)" if i > 4 else "") for i in range(5 + x.get("graus_de_peca", A["regras"]["graus_de_peca"]))) + " |\n|---|" + "---|" * (5 + x.get("graus_de_peca", A["regras"]["graus_de_peca"])))
        o += [f"| {k} | " + " | ".join(num(q) for q in v[:5 + x.get("graus_de_peca", A["regras"]["graus_de_peca"])]) + " |" for k, v in x["graus"].items() if len(set(v)) > 1]
        o.append("\n| Quando | Escolha uma | O que faz | id |\n|---|---|---|---|")
        for q, es in x["ramos"].items():
            for i, e in enumerate(es): o.append(f"| {('**' + {'ajuste_1': 'Ajuste 1', 'ajuste_2': 'Ajuste 2', 'transformacao': 'Transformação'}[q] + f'**, nível {abre(h, q)}') if not i else ''} | {e['nome']} | {escreve(e['texto'], e['muda'])} | `{e['id']}`{'' if e['novo'] else ', já existe'} |")
        o.append("")
    return "\n".join(o)
def grava(**t):
    f = AQUI.parent / "revisao/arvore-livre.md"; x = f.read_text()
    for a, v in t.items():
        i, z = f"<!-- {a} -->", f"<!-- FIM {a} -->"
        if i in x: x = x[:x.index(i) + len(i)] + "\n" + v.strip() + "\n" + x[x.index(z):]
    f.write_text(x)
if __name__ == "__main__":
    v = sys.argv[1:]; g = "--grava" in v; ruim = []
    if "--copia" in v: copia(); sys.exit(0)
    if "--troca" in v: t, r = troca(); print(t); e = especs(); print(e); ruim += r; g and grava(TROCA=t, ESPECS=e)
    elif "--pilotos" in v: t, r = pilotos(); print(t); ruim += r; g and grava(PILOTOS=t)
    else:
        nv = tuple(int(x) for x in v if x.isdigit()) or NIVEIS; R = mede(nv); (AQUI.parent / "livro/.livre_medida.json").write_text(json.dumps(R)) if "--guarda" in v else None; a, b, c, usa, r = tabelas(R, nv); ruim += r; print(a, b, c, usa[:25], sep="\n"); g and grava(PIOR=a, MEIO=b, QUAIS=c)
    if g: grava(ESCOLHAS=md_escolhas()); copia()
    print("PASSOU" if not ruim else "\n".join(["POR CORRIGIR:"] + ruim)); sys.exit(bool(ruim))
