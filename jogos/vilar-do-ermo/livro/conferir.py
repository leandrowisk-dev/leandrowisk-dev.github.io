#!/usr/bin/env python3
"""Confere o livro: cada classe, o que é comum, e os capítulos. Sem erro = sai com 0.
  conferir.py          tudo        conferir.py CLASSE   só uma classe e o comum"""
import json, re, sys, unicodedata
from collections import Counter
import ler
from ler import AQUI, catalogo, classes, comum, ficha, jogo
erros, avisos = [], []
def ver(ok, *m):
    if not ok: erros.append(" ".join(map(str, m)))
EST, PEGA, META = comum("estados"), comum("pegas"), ler.le(ler.D / "comum/metas.json")
PEC, ATR, VOC, ELE, COMB = (jogo(n) for n in "pecas atributos vocabulario elementos combate".split())
ESTADOS = set(EST["itens"]); RECURSOS = ESTADOS | set(EST["recursos_fora_dos_estados"]) | set(EST["so_de_uma_classe"])
ANI = jogo("animacoes")["itens"]
CORPO = ("arma", "cabeca", "peito", "bracos", "pernas", "pes")
SOLTOS = {"golpe", "critico", "sangramento", "conjurar", "corpo_vira_mana", "erguer", "ultimate", "morte_de_lacaio", "morte", "uma_habilidade"}
SEM_GRUPO = {"dano_de_" + e: "dano_de_elemento_pct" for e in ELE["elementos"]} | {"resiste_a_" + e: "resiste_a_pct" for e in ("fogo", "luz", "raio")}
def efeito(e, onde):
    if "quando" not in e: return e.get("funcao") is not None or [efeito(x, onde) for x in e.values() if isinstance(x, dict)]
    ver(e["quando"] in VOC["quando"], onde, "quando fora do vocabulário:", e["quando"])
    for k in e.get("se", {}): ver(k in VOC["se"], onde, "se fora do vocabulário:", k)
    for f in e.get("faz", []):
        for k in f: ver(k in VOC["faz"], onde, "faz fora do vocabulário:", k)
    for k in e.get("limite", {}): ver(k in VOC["limite"], onde, "limite fora do vocabulário:", k)
def anda_na_arvore(b, ARV, nome):
    "gasta os pontos na ordem da build e acusa o primeiro que a tela não deixaria"
    g, gastos = {}, 0
    tem = lambda n, nv: g.get(n, 0) + (1 if ARV[n].get("gratis") and ARV[n]["nivel"] <= nv else 0)
    for i, n in enumerate(b["arvore"]):
        nv = min(30, i + 2)
        if n not in ARV: return ver(False, nome, "nó que não existe:", n)
        a = ARV[n]
        ver(a["nivel"] <= nv, nome, f"ponto {i+1}: {n} pede nível {a['nivel']}, e ele está no {nv}")
        ver(a["gastos"] <= gastos, nome, f"ponto {i+1}: {n} pede {a['gastos']} gastos, e há {gastos}")
        ver(tem(n, nv) < a["graus"], nome, f"ponto {i+1}: {n} já está no último grau")
        for p, q in a["pede"].items(): ver(tem(p, nv) >= q, nome, f"ponto {i+1}: {n} pede {p}")
        if a["tipo"] == "variacao": ver(not any(ARV[x].get("de") == a["de"] for x in g if x != n), nome, n, "é a segunda variação da mesma habilidade")
        if a["tipo"] == "caminho": ver(not any(ARV[x]["tipo"] == "caminho" for x in g), nome, "duas especializações")
        g[n] = g.get(n, 0) + 1; gastos += a["custo"]
    ver(gastos == 29 + META_PTS, nome, "gasta", gastos, "pontos, e são", 29 + META_PTS)
    for x in [b["caminho"], *b["habilidades"], *b["habilidades"].values(), *b["ultimate"], *b["ultimate"].values()]: ver(tem(x, 30) >= 1, nome, "usa sem ponto:", x)
META_PTS = 3
def classe(c):
    f = ficha(c); K = {n: catalogo(c, n) for n in ler.CATALOGOS}
    H, A, W, R, P, U, B = (K[n] for n in ler.CATALOGOS)
    comuns = set(comum("poderes")["itens"]); completa = f["profundidade"] == "completa"; m = META["minimo"]; g = META["geral"]
    tipos = {k: x for k, x in W.items() if x["o_que"] == "tipo"}; ults = {k for k, h in H.items() if h.get("ultimate")}; hs = set(H) - ults
    # --- quantidade
    minimo = lambda n, q, o: ver(n >= q, c, f"tem {n} {o}, e o mínimo é {q}")
    if completa:
        for n, q, o in ((len(hs), m["habilidades"], "habilidades"), (len(ults), m["ultimates"], "Ultimates"), (len(A), m["nos"], "nós"), (len(tipos), m["tipos_de_arma"], "tipos de arma"), (len([1 for x in R.values() if x["o_que"] == "armadura"]), m["armaduras"], "armaduras"),
                        (len([1 for x in R.values() if x["o_que"] == "familia"]), m["familias_de_peca"], "famílias de peça"), (len(P), m["poderes"], "poderes"), (len(U), m["unicos"], "peças únicas"), (len(B), m["builds"], "builds"), (len({H[h]["escola"] for h in hs}), m["escolas"], "escolas")): minimo(n, q, o)
    else:
        seg = f["profundidade"] == "bem definida"
        minimo(len(hs), g["habilidades_da_segunda"] if seg else g["habilidades_das_outras"], "habilidades"); minimo(len(ults), g["ultimates_da_segunda"] if seg else g["ultimates_das_outras"], "Ultimates"); minimo(len(tipos), g["tipos_de_arma_por_classe"].get(c, g["tipos_de_arma_das_outras"]), "tipos de arma")
    # --- habilidades
    for k, h in H.items():
        o = f"{c}/{k}"
        ver(h.get("elemento") in ELE["elementos"], o, "sem elemento"); ver(h.get("escola") in f["escolas"], o, "escola que não existe:", h.get("escola")); ver(h.get("papel"), o, "sem papel"); ver(h.get("na_mao"), o, "não diz o que muda na mão")
        for r in h["produz"] + h["aproveita"]: ver(r in RECURSOS, o, "estado que não existe:", r)
        if h.get("ultimate"): ver(h.get("ve_e_ouve"), o, "Ultimate sem o que se vê e se ouve"); ver(h.get("momento"), o, "Ultimate sem momento"); ver(h.get("custo"), o, "Ultimate sem custo")
        if completa and not h.get("ultimate"): ver(isinstance(h.get("mana"), int) and 0 <= h["mana"] <= 60, o, "sem custo de mana"); ver(h.get("recarga_s") or "recarga_s" in h.get("por_grau", {}) or h.get("principal") or h["mana"] > 0, o, "sem recarga e sem custo: usa-se sem fim")
        ver("calor" not in h, o, "custo em calor")
        if completa: ver(len(h.get("letras", {})) == 3, o, "não tem 3 variações"); ver(k in A, o, "não está na árvore")
    mo = Counter(H[u]["momento"] for u in ults); ver(max(mo.values(), default=0) == 1, c, "duas Ultimates com o mesmo momento:", [k for k, v in mo.items() if v > 1])
    # --- armas
    for k, t in tipos.items():
        o = f"{c}/{k}"; go = t.get("golpe", {})
        ver(all(go.get(x) for x in ("alcance_m", "alvos", "ciclo_s", "acerto_s", "combo")), o, "arma sem golpe próprio"); al = go["alcance_m"]; ver(go.get("faixa") == ("perto" if al <= 3 else "media" if al <= 5 else "longe") and (al <= 5 or al == 7), o, "alcance fora das três faixas:", al, go.get("faixa")); ver(not completa or go.get("mana"), o, "golpe que não gera mana"); ver(t["grupo_de_animacao"] in PEGA["itens"], o, "pega que não existe")
        for r in t["produz"] + t["aproveita"]: ver(r in RECURSOS, o, "estado que não existe:", r)
    CA = ler.classes_de_arma(c); quer = META["armas_aprovadas"].get(c)
    ver([x["nome"] for x in CA.values()] == quer, c, "as classes de arma não são as aprovadas:", [x["nome"] for x in CA.values()], quer)
    for k, x in CA.items(): ver(x.get("para") and x.get("formas"), c, k, "classe de arma sem para que serve ou sem dizer as formas"); ver(1 <= len(ler.tipos_da(c, k)) <= 3, c, k, "classe de arma sem 1 a 3 tipos")
    for k, t in tipos.items(): ver(t.get("classe_de_arma") in CA, c, k, "tipo sem classe de arma")
    gol = Counter(json.dumps(t["golpe"]) for t in tipos.values()); ver(max(gol.values(), default=0) == 1, c, "duas armas com o mesmo golpe")
    ver(sum(t["assinatura"] for t in tipos.values()) == 1, c, "precisa de um golpe-assinatura, e só um")
    # --- peças
    mudas = set(H) | set(tipos) | SOLTOS
    for k, x in {**W, **R}.items():
        if x["o_que"] == "familia" and "tipo" in x: ver(x["tipo"] in W, c, k, "tipo que não existe:", x["tipo"])
        if x["o_que"] == "familia" and "encaixe" in x: ver(any(y["o_que"] == "armadura" and y["pecas"].get(x["encaixe"]) == k for y in R.values()), c, k, "peça de nenhuma armadura")
        if x["o_que"] == "armadura" and "pecas" in x: ver(all(e in x["pecas"] and R.get(x["pecas"][e], {}).get("encaixe") == e for e in CORPO[1:]), c, k, "armadura sem as cinco peças")
    for k, x in P.items():
        o = f"{c}/{k}"; ver(x["vai_em"] in ("gume", "pano", "qualquer"), o, "não vai em peça nenhuma"); ver(x["texto"] and x["curto"], o, "sem texto"); efeito(x["efeito"], o)
        if k not in comuns: ver(x["muda"] in mudas, o, "ninguém consegue usar: muda", x["muda"])
        for r in x["produz"] + x["aproveita"]: ver(r in RECURSOS, o, "estado que não existe:", r)
    for k, x in U.items():
        ver(x["familia"] in W or x["familia"] in R, c, k, "família que não existe:", x["familia"]); ver(x["historia"], c, k, "sem história")
        if x["familia"] in R: ver(R[x["familia"]]["encaixe"] == x["encaixe"], c, k, "família de outro encaixe")
    # --- árvore
    for k, a in A.items():
        ver(set(a["pede"]) <= set(A), c, k, "pede nó que não existe"); ver(a["galho"] in {**f["escolas"], "tronco": 1}, c, k, "galho que não existe")
        if a["tipo"] in ("habilidade", "ultimate"): ver(k in H, c, k, "nó sem habilidade")
        if a["tipo"] == "variacao": ver(k in H.get(a["de"], {}).get("letras", {}), c, k, "variação que a habilidade não tem")
        if a["tipo"] in ("passiva", "caminho"): ver(a["texto"], c, k, "sem texto")
    # --- builds
    usados = set(); usa_nas = Counter()
    for k, b in B.items():
        o = f"{c}/{k}"; p = b["pecas"]; t = W.get(W.get(p["arma"]["familia"], {}).get("tipo"), {})
        ver(set(CORPO) <= set(p), o, "faltam peças"); ver(len(b["habilidades"]) == 4, o, "não tem 4 habilidades"); ver(len(b["ultimate"]) == 1, o, "não tem 1 Ultimate")
        for h, v in {**b["habilidades"], **b["ultimate"]}.items(): ver(h in H and v in H[h]["letras"], o, "habilidade ou variação que não existe:", h, v); usados |= {h, v}
        for u in b["ultimate"]: ver(u in ults, o, u, "não é Ultimate")
        ver(b["caminho"] in A, o, "Caminho que não existe"); usados.add(b["caminho"]); usados.add(W[p["arma"]["familia"]]["tipo"])
        ver((t.get("maos") == 1) == ("mao_esquerda" in p), o, "mão esquerda não combina com a arma"); vist = []
        for e, x in p.items():
            fam = (W if e in ("arma", "mao_esquerda") else R).get(x["familia"]); usados.add(x["familia"])
            if not fam: ver(False, o, e, "família que não existe:", x["familia"]); continue
            if e == "mao_esquerda": usados.add(fam["tipo"])
            if e in CORPO:
                if e != "arma": ver(fam["encaixe"] == e, o, e, "família de outro encaixe"); ver(R.get(x.get("armadura"), {}).get("pecas", {}).get(e) == x["familia"], o, e, "a armadura não tem esta peça:", x.get("armadura")); usados.add(x.get("armadura"))
                ver(x["atributo"] in ATR["nas_pecas"]["encaixes"][e], o, e, "não dá", x["atributo"]); l = SEM_GRUPO.get(x["linha"], x["linha"])
                ver(l in PEC["extras"] and e in PEC["extras"][l]["sai_em"], o, e, "extra que não sai ali:", x["linha"])
                ver(("unico" in x) != ("poder" in x), o, e, "precisa de um poder ou de ser única")
            if "unico" in x: ver(x["unico"] in U and U[x["unico"]]["familia"] == x["familia"], o, e, "única que não existe ou de outra família:", x["unico"]); usados.add(x["unico"])
            if "poder" in x:
                q = P.get(x["poder"]); usados.add(x["poder"]); vist.append(x["poder"] + x.get("na_habilidade", ""))
                if not q: ver(False, o, e, "poder que não existe:", x["poder"]); continue
                ver(q["vai_em"] == "qualquer" or e in PEC["vai_em"][q["vai_em"]], o, e, x["poder"], "não vai nesse encaixe")
                ver(q["muda"] in SOLTOS or q["muda"] in {**b["habilidades"], **b["ultimate"]} or q["muda"] == W[p["arma"]["familia"]]["tipo"], o, x["poder"], "muda", q["muda"] + ", que a build não tem")
                if q["muda"] == "uma_habilidade": ver(x.get("na_habilidade") in (*b["habilidades"], "erguer"), o, x["poder"], "Essência sem habilidade")
        ver(len(vist) == len(set(vist)), o, "poder repetido"); ver(sum("unico" in x for x in p.values()) <= PEC["unicos_vestidos"], o, "duas peças únicas")
        ver("conjunto" not in b and "dobra" not in b and "cartao" not in b, o, "traz coisa que saiu do jogo"); ver((b["leva"] == 1) == ("barra_da_etapa_1" in b), o, "build da etapa 1 sem a barra dela, ou o contrário"); ver((b["leva"] > 1) == ("rever" in b), o, "sem dizer em que etapa se revê")
        if "barra_da_etapa_1" in b: ver(len(b["barra_da_etapa_1"]) == 4 and all(A[h]["leva"] <= 1 for h in b["barra_da_etapa_1"]), o, "a barra da etapa 1 pede habilidade que ainda não existe")
        anda_na_arvore(b, A, o)
        faz, quer = correntes(b, H, A, W, P, ELE); ver(len(faz & quer) >= 2, o, "fecha só", len(faz & quer), "corrente:", faz & quer)
        nl = lambda n: next((D[n].get("leva") for D in (H, A, W, P, U) if n in D), None)
        for n in b["nucleo"]: ver(nl(n) is not None and nl(n) <= b["leva"], o, "núcleo antes da hora:", n, nl(n), ">", b["leva"])
        for u in b["ultimate"]: usa_nas[u] += 1
    if B:
        letras = {v for h in H.values() for v in h.get("letras", {})}
        for n, D in K.items():
            if n in ("builds", "arvore"): continue
            falta = [k for k in D if k not in usados and not (k in comuns)]
            ver(not falta, c, n, "que nenhuma build usa:", falta)
        ver(all(usa_nas[u] for u in ults), c, "Ultimate em nenhuma build:", [u for u in ults if not usa_nas[u]])
        ver(sum("ultimate_no_centro" in b for b in B.values()) * 2 >= len(B), c, "menos da metade das builds gira em torno da Ultimate")
        lv = {b["leva"] for b in B.values()}; ver(lv == set(range(1, max(lv) + 1)), c, "leva sem build:", set(range(1, max(lv) + 1)) - lv)
        pas = {n for b in B.values() for n in b["arvore"]}; sobra = [k for k, a in A.items() if a["tipo"] == "passiva" and k not in pas]
        ver(not sobra, c, "passivas que nenhuma build usa:", sobra)
        nunca = letras - usados
        if nunca: avisos.append(f"{c}: {len(nunca)} variações são alternativa, sem build que as traga: {', '.join(sorted(nunca))}")
    return K
def correntes(b, H, A, W, P, ELE):
    "o que a build produz e o que ela aproveita"
    faz, quer = set(), set(); t = W[W[b["pecas"]["arma"]["familia"]]["tipo"]]; mao = b["pecas"].get("mao_esquerda")
    fontes = [t] + [H[h] for h in (*b["habilidades"], *b["ultimate"])] + [P[x["poder"]] for x in b["pecas"].values() if x.get("poder")] + ([W[W[mao["familia"]]["tipo"]]] if mao else [])
    for x in fontes: faz |= set(x["produz"]); quer |= set(x["aproveita"])
    for e in [b["pecas"]["arma"].get("elemento"), *[P[x["poder"]].get("elemento") for x in b["pecas"].values() if x.get("poder")]]:
        if e: faz.add(ELE["elementos"][e]["poe"])
    if b["caminho"] == "voto_mao_fria": faz |= {"lentidao", "congelamento"}
    if b["caminho"] == "voto_pira": faz.add("queimadura")
    if b["caminho"] == "voto_cova_rasa": faz.add("veneno"); quer.add("corpo")
    if b["caminho"] != "voto_silencio": faz.add("lacaio")
    if b["caminho"] == "voto_silencio": quer.add("vulneravel"); quer -= {"lacaio"}
    if "queimadura" in faz and "lentidao" in faz: faz.add("molhado")
    if faz & {"congelamento", "atordoamento"}: faz.add("vulneravel")
    faz.add("corpo"); return faz, quer
def entre():
    dono = {}
    for c in classes():
        for n in ler.CATALOGOS:
            for k in ler.bruto(c, n)["itens"]:
                if n == "arvore" and (k in ler.bruto(c, "habilidades")["itens"] or any(k in h.get("letras", {}) for h in ler.bruto(c, "habilidades")["itens"].values())): continue
                ver(k not in dono or n == "builds" or dono[k][1] == "builds", "mesmo nome em dois lugares:", k, dono.get(k), (c, n)); dono[k] = (c, n)
    faz, quer = Counter(), Counter()
    for c in classes():
        for n in ("habilidades", "armas", "poderes"):
            for x in catalogo(c, n).values(): faz.update(x.get("produz", [])); quer.update(x.get("aproveita", []))
    for e in RECURSOS: ver(faz[e] >= 2, "só", faz[e], "coisa produz", e); ver(quer[e] >= 2, "só", quer[e], "coisa aproveita", e)
    ver(sum(ficha(c)["saia_comprida"] for c in classes()) <= PEGA["saia_comprida_maximo"], "saia comprida em classes demais")
    for c in classes(): ver(ficha(c)["atributo"] == ATR["principal"][c], c, "atributo principal diferente em atributos.json")
def linhas_e_ficha():
    "as linhas das peças, a ficha e as regras que o usuário fixou"
    E, F, REC = PEC["extras"], ATR["ficha"], jogo("recurso"); G = REC["guarda"]; T = COMB["tetos"]
    for k, x in E.items():
        ver(x.get("nome") and "{v}" in x.get("texto", "") and x.get("etapa") and "casas" in x, "linha", k, "sem nome, texto, etapa ou casas"); ver(x["familia"] in F["familias"], "linha", k, "de família que a ficha não tem:", x["familia"]); ver(0 < x["faixa"][0] <= x["faixa"][1], "linha", k, "faixa ao contrário")
        if x["etapa"] == "B1b": ver(k in F["familias"][x["familia"]]["linhas"], "linha", k, "cai na B1b e não está na ficha")
    for f in F["familias"].values():
        for l in f["linhas"]: ver(l in E or l in F["so_da_ficha"], "ficha: linha que não existe:", l)
    ver(set(F["primarios"]) == set(ATR["lista"]) and len(F["no_alto"]) == 4, "ficha sem os quatro primários ou os quatro números")
    mais = max(r["linhas"] for r in PEC["raridades"].values())
    for e in CORPO: n = sum(x["etapa"] == "B1b" and e in x["sai_em"] and "so_em" not in x for x in E.values()); ver(n >= mais, e, f"tem {n} linhas na B1b, e um Lendário pede {mais}")
    ver(abs(sum(r["chance_no_normal"] for r in PEC["raridades"].values()) - 1) < 1e-9, "as chances das raridades não somam 1")
    ver(T["cura_por_atributo_pct_da_vida_por_s"] <= 1 and REC["vida"]["cura_so_por"] == ["pocao", "roubo_de_vida_pct"], "a vida só volta com poção ou Roubo de vida, até 1% por segundo")
    for p in [*ler.D.rglob("*.json"), *(AQUI / (n + ".md") for n in CAP)]:
        for x in re.finditer(r'vida[ _]por[ _](?:golpe|abate)|regenera', p.read_text().replace('"vida_por_abate": "roubo_de_vida_pct"', ""), flags=re.I): ver(False, p.name, "cura que saiu do jogo:", x.group(0))
    ver(G["menos_dano_pct"] <= T["reducao_dano_pct"] and not G["soma"], "Guarda acima do teto, ou que soma")
    for c in classes():
        for k, x in catalogo(c, "armas").items():
            if x.get("tiro"): v = f"{x['golpe']['combo'][0]:g}".replace(".", ","); ver(v + " no centro" in x["efeito"] and f"| {v} vez o dano base" in (AQUI / "armas.md").read_text(), c, k, "o texto não diz o dano do tiro que está nos dados:", v)
# ================= capítulos
CAP = "LEIA classes ouro-e-mosteiro lendarios-e-ultimate equipamentos armas armaduras joias atributos elementos arvore sinergia combate".split()
PARTES = ("**O que é.**", "**Para que serve.**", "## Decidido", "## O que não faz", "## Com quem se liga")
VELHOS = r"\b(Glosas?|Votos?|Letras? dobradas?|Descobert[oa]s?|Gelad[oa]s?|Em chamas|Mofo|Golpe cheio|Punho|Fôlego|supremas?|[Cc]alor|[Cc]olher|[Cc]olhe|[Rr]ubricas?|Scriptorium|Transbordo|Tinta|Simples|Marcad[oa]|Lavrad[oa]|Relíquia|[Ii]nvernos?|Vigílias|Necrológio|Dobre|Chão frio|[Ee]mprestados?|[Ss]elos?|Saber|Vigor)\b"
TROCADOS = r"(Meia-lua de São Miguel|Do sineiro|de centeio|de caixão|Candeia de adro|Crina Preta|Relicário de prata|Quarenta e Um Nós|Coveiro Velho|Quarenta e uma vozes|último dos quarenta|uma geração depois)"
# nomes que o usuário tirou ou trocou em 2026-12-25; ficam só no glossário, no campo era, e no quem_poe velho dos estados
SAIU = r"(?<!\w)(Matracas?|Raspadeiras?|Gadanhas?|Capitão sem Paga|Barqueira|Defumadora|Dizimeiro|Braseiro de corrente|Vara do cabido|Medidas de grão|Mangual em chamas|Mangual de duas bolas|Tocha de duas pontas|Frascos? (?:de fogo|de fumo|explosivos)|Bastão de brasas|Gancho em brasa)(?!\w)"
# história conferida: o que estas duas classes nunca dizem, nem nos textos nem nos identificadores
SEM = {"defumadora": r"casa toda|contag(?!em\b)|contamin|\btoss|podr|apodrec|veneno|envenen|\bpeste\b|queima\w* (?:\w+ ){0,3}corpo|\b(?:ervas|palha) e corpos|\bpoco\b|turibulo|forcado|cheiro doce|pancadas do lado",
       "dizimeiro": r"divida|\bdev(?:e|em|er|ia|iam|edor\w*)\b|endivid|\bjuros?\b|penhor|fiador|moeda|balanca|\bbolsas?\b|cobra|cobro|\barcas?\b|\busur|\bouro\b|\brendas?\b|\bchaves?\b|\bpag(?:a|ar|am|ou)\b|riscar? um nome",
       "cacador": r"doen|\bpeste\b|contag|contamin|lepr|trofeu|sangue\b|cao de guerra"}
def limpa(s): return "".join(x for x in unicodedata.normalize("NFD", s.lower()) if not unicodedata.combining(x)).replace("_", " ")
def historia():
    cap = (AQUI / "classes.md").read_text() if (AQUI / "classes.md").exists() else ""
    for c, r in SEM.items():
        partes = {p.name: p.read_text() for p in (ler.D / c).glob("*.json")}
        m = re.search(rf"^## {ficha(c)['nome']}\n(.*?)(?=^## |<!-- FIM)", cap, flags=re.S | re.M); partes["classes.md"] = m.group(1) if m else ""
        for n, s in partes.items():
            for x in re.finditer(r, limpa(s)): ver(False, f"{c}/{n}", "palavra proibida pela história:", x.group(0))
    for x in EST["so_de_uma_classe"]:
        for c in classes():
            if c != EST["so_de_uma_classe"][x]["classe"]: ver(not any(x in y.get("produz", []) + y.get("aproveita", []) for n in ("habilidades", "armas", "poderes") for y in catalogo(c, n).values()), c, "usa um estado que é só de outra classe:", x)
    for p in [*ler.D.rglob("*.json"), *(AQUI / (n + ".md") for n in CAP if (AQUI / (n + ".md")).exists())]:
        for x in re.finditer(TROCADOS, p.read_text().split("<!-- GLOSSARIO -->")[0]): ver(False, p.name, "nome trocado pela conferência de história:", x.group(0))
    for p in [*ler.D.rglob("*.json"), *(AQUI / (n + ".md") for n in (*CAP, "conceitos"))]:
        t = re.sub(r'"(era|quem_poe)": "[^"]*"', "", p.read_text().split("## O que saiu")[0].split("<!-- GLOSSARIO -->")[0]); t = re.sub(r"`[^`]*`", "", t) if p.suffix == ".md" else t
        for x in re.finditer(SAIU, t, flags=re.I if p.suffix == ".md" else 0): ver(False, p.name, "nome que saiu do jogo:", x.group(0), "|", t[max(0, x.start() - 30):x.end() + 20].replace("\n", " "))
    for c in classes(): ver(all(ficha(c).get(k) for k in ("pessoa", "quer", "vilania", "rezadeira")), c, "sem pessoa, o que quer, por que é vilão ou o que a Rezadeira diz")
    for h, x in catalogo("necromante", "habilidades").items(): ver(x["animacao"] in ANI, "necromante/" + h, "animação que não está em animacoes.json:", x["animacao"])
def capitulos():
    frase = {}
    for n in CAP:
        p = AQUI / (n + ".md")
        if not p.exists(): ver(False, "falta o capítulo", n); continue
        s = p.read_text(); limpo = re.sub(r"<!-- (\w+) -->.*?<!-- FIM \1 -->", "", s, flags=re.S)
        if n not in ("LEIA", "classes"):
            for q in PARTES: ver(q in s, n + ".md", "sem a parte", q)
        ver(len(limpo) <= (13000 if n in ("ouro-e-mosteiro", "lendarios-e-ultimate") else 11000 if n in ("LEIA", "classes", "combate") else 8000), n + ".md", "passou do tamanho:", len(limpo))
        corpo = limpo.split("<!-- GLOSSARIO -->")[0]
        for x in re.finditer(VELHOS, corpo): ver(False, n + ".md", "nome antigo:", x.group(0), "|", corpo[max(0, x.start() - 30):x.end() + 20].replace("\n", " "))
        for l in re.findall(r"\]\(([^)#]+)\)", s):
            if not l.startswith("http"): ver((AQUI / l).exists(), n + ".md", "link quebrado:", l)
        # a mesma regra em dois capítulos: mesma frase, ou o mesmo número com as mesmas palavras em volta
        for l in re.split(r"[.;\n]", corpo):
            w = re.findall(r"[\wçãõáéíóúâêôà%,]+", l.lower())
            for i in range(len(w) - 6):
                t = " ".join(w[i:i + 7])
                if re.search(r"\d", t):
                    if frase.get(t, n) != n: ver(False, "a mesma regra em", frase[t] + ".md e", n + ".md:", t)
                    frase.setdefault(t, n)
def etapa_2():
    "lendarios.json contra os poderes, a árvore, as builds, o que se escreve no capítulo e nos critérios de builds.md"
    L, H, A, W, B = jogo("lendarios"), *(catalogo("necromante", n) for n in ("habilidades", "arvore", "armas", "builds")); P = {**comum("poderes")["itens"], **catalogo("necromante", "poderes")}
    um, dois = L["entrada"]["primeira"], L["entrada"]["segunda"]; g = L["gravar"]; u = COMB["ultimate"]; s = (AQUI / "lendarios-e-ultimate.md").read_text(); b_ = (AQUI.parent / "builds.md").read_text()
    ver(sorted(um + dois) == sorted(k for k, x in P.items() if x["leva"] == 2), "lendarios.json: as duas entradas não são os poderes de leva 2")
    oferta = L["cidade"]["primeira_oferta"]["necromante"]; ver(set(oferta) <= set(um) and len(oferta) == L["cidade"]["escolhe_1_de"], "a primeira oferta não está na primeira entrada")
    for k in oferta: ver(P[k]["nome"] in s, "o capítulo não diz a primeira oferta:", P[k]["nome"])
    ver(all(any(P[k]["vai_em"] in (v, "qualquer") for k in um) for v in PEC["vai_em"]), "a primeira entrada não serve a todas as peças")
    preco = f"{g['ouro_por_10']} de ouro e {g['ferro_por_10']} de Ferro a cada 10 de Poder"
    for n, t in (("lendarios-e-ultimate.md", s), ("builds.md", b_)): ver(preco in t, n, "não diz o preço de Gravar que está nos dados:", preco)
    for n, t in (("lendarios-e-ultimate.md", s), ("builds.md", b_)): ver(f"mais de {u['teto_por_uso_em_chefe_pct']}% da vida de um chefe" in t and f"{u['recarga_s']} s depois" in t, n, "não diz a recarga ou o teto da Ultimate que está nos dados")
    crit = re.findall(r"^\d+\. ", s.split("## Está pronto quando")[1].split("\n## ")[0], flags=re.M); ver(len(crit) <= 14, "lendarios-e-ultimate.md tem", len(crit), "critérios, e o máximo é 14")
    of = H["oficio_de_trevas"]; ver(EST["itens"][of["ultima"]["estado"]]["leva"] <= 2, "a última vela põe um estado que ainda não existe:", of["ultima"]["estado"])
    seis = {k: b["na_etapa_2"] for k, b in B.items() if "na_etapa_2" in b}; ver({k for k, b in B.items() if b["leva"] <= 2} <= set(seis), "build da etapa 2 sem a barra dela")
    for k, x in seis.items():
        for h, v in {**x["habilidades"], **x["ultimate"]}.items(): ver(h in A and v in H[h]["letras"] and max(A[h]["leva"], A[v]["leva"]) <= 2, k, "na etapa 2 usa o que ainda não existe:", h, v)
        ver(len(x["habilidades"]) == 4 and W[x["arma"]]["leva"] <= 2, k, "na etapa 2 não tem 4 habilidades, ou a arma ainda não existe")
def arvore_livre():
    "a árvore livre: 2 + 2 + 3, textos com o número dentro, desenho que existe, a cópia do jogo igual e os pilotos dentro dos pontos"
    import livre as L
    A, o = L.A, "arvore_livre"; vistos = Counter(); H = ler.bruto("necromante", "habilidades")["itens"]
    folha = (AQUI.parent / "projeto/interface/pecas/folhas.json").read_text(); pal = re.search(r"const PALAVRAS := \{(.*?)\}", (AQUI.parent / "projeto/interface/paginas_da_arvore.gd").read_text(), re.S)[1]
    PALAVRAS = set(re.findall(r'"(\w+)":', pal)); TAGS = set(A["etiquetas"]); FALTAM = set(A["desenhos_por_fazer"])
    ver(L.pontos_no(A["regras"]["nivel_maximo"]) == 32, o, "não são 32 pontos no 30")
    for h, x in L.ITENS.items():
        ver(x["grupo"] in L.GRUPOS and x["tipo"] in ("habilidade", "molde", "suprema"), h, "grupo ou tipo que não existe")
        ver(f'"{x["simbolo"]}"' in folha or x["simbolo"] in FALTAM, h, "ícone que não existe:", x["simbolo"]); ver(set(x["funcoes"]) <= set(A["funcoes"]) and x["funcoes"], h, "sem função da barra")
        ver([len(x["ramos"].get(r, ())) for r in L.RAMOS] == [2, 2, 3], h, "não tem 2 + 2 + 3"); teto = A["regras"]["graus_comprados"] + A["regras"]["graus_de_peca"]
        for k, v in x["graus"].items(): ver(len(v) >= teto and (len(set(v)) == 1 or all(b > a for a, b in zip(v, v[1:]))), h, "graus que não sobem:", k)
        if "diz" in x: L.escreve(x["diz"], {}, resta=x["graus"])
        for r, es in x["ramos"].items():
            for e in es:
                i = e["id"]; vistos[i] += 1; t = L.escreve(e["texto"], e["muda"]); solto = set(re.findall(r"\d+", re.sub(r"\{.*?\}", "", e["texto"]).replace("1º", "").replace("2º", "")))
                ver(not solto, i, "número escrito à mão no texto:", solto); ver(len(t) <= 125, i, f"texto de {len(t)} letras, e cabem 125"); ver("{" not in t, i, "campo por preencher")
                ver(e["simbolo"] in PALAVRAS and f'"s_{e["simbolo"]}"' in folha, i, "símbolo sem desenho ou sem palavra:", e["simbolo"]); ver(set(e["etiquetas"]) <= TAGS and e["etiquetas"], i, "etiqueta que não existe")
                ver(set(e.get("produz", [])) | set(e.get("aproveita", [])) <= RECURSOS | {"lacaio", "corpo"}, i, "estado que não existe"); ver(e["muda"], i, "não muda nada")
    for i, n in vistos.items(): ver(n == 1 and i not in L.ITENS, i, "id repetido")
    fam = [e["familia"] for e in A["especializacoes"].values()]; ver(len(set(fam)) == len(fam) or A["regras"]["especializacoes"]["uma_por_familia"], o, "famílias")
    for k, e in A["especializacoes"].items(): ver(e["texto"] and e["custa"] and e["simbolo"] in PALAVRAS, k, "especialização sem regra, preço ou desenho"); ver(e["pede"] is None or e["pede"] in L.ITENS, k, "pede o que não existe")
    for c in A["sugestoes"]["cartas"]: ver(c["motivos"] and all(m["quando"] and m["texto"] for m in c["motivos"]), o, "carta sem motivo escrito")
    ver(L.JOGO.exists() and json.loads(L.JOGO.read_text()) == L.para_o_jogo(), o, "a cópia do jogo é velha. Rode livro/livre.py --copia")
    P = ler.le(L.PILOTOS)["itens"]; ver(len(P) == 4 and L.JOGO_PILOTOS.exists() and L.JOGO_PILOTOS.read_text() == L.PILOTOS.read_text(), o, "pilotos: são 4, e a cópia dos testes tem de ser igual")
    for k, b in P.items():
        for r in L.anda(b)[2]: ver(False, "piloto", k + ":", r)
        ver(len(b["ordem"]) == 32 and len(set(b["barra"])) == 4 and all(L.ITENS[h]["tipo"] == "habilidade" for h in b["barra"]), "piloto", k, "não gasta 32 pontos ou a barra não tem 4")
        ver(set(b["barra"]) <= set(L.anda(b)[0]), "piloto", k, "leva na barra o que não aprendeu"); q = [A["especializacoes"][e]["familia"] for e in b["especializacoes"]]; ver(len(set(q)) == len(q), "piloto", k, "duas especializações da mesma família")
    tela = "".join(f.read_text() for f in (AQUI.parent / "projeto").rglob("*.gd") if "testes" not in f.parts); ver("arvores_de_piloto" not in tela, o, "o jogo lê as árvores dos pilotos: nunca à vista do jogador")
def em_dia():
    import economia, tabelas
    ruim, T = economia.main(cala=True)
    for r in ruim: ver(False, "economia:", r)
    for cap, quais in economia.ONDE.items():
        s = (AQUI / cap).read_text()
        for a in quais: ver(f"<!-- {a} -->\n{T[a]}\n<!-- FIM {a} -->" in s, cap + ": tabela velha. Rode livro/economia.py --grava")
    for n in tabelas.BLOCOS: ver((AQUI / (n + ".md")).read_text() == tabelas.novo(n), n + ".md: tabela velha. Rode livro/tabelas.py")
if __name__ == "__main__":
    quais = [c for c in classes() if c in sys.argv] or classes()
    for c in quais:
        try: classe(c)
        except KeyError as x: ver(False, c + ":", "id citado que não existe:", x)
    if quais == classes() and not erros:
        entre(); linhas_e_ficha(); historia(); capitulos(); etapa_2(); arvore_livre(); import livre_fogo; livre_fogo.confere(ver)
        if not erros: em_dia()
    for a in avisos: print("aviso:", a)
    if erros: print("\n".join(dict.fromkeys(erros))); sys.exit(f"{len(set(erros))} erros")
    for c in quais: print(c + ":", ", ".join(f"{len(ler.bruto(c, n)['itens'])} {n}" for n in ler.CATALOGOS if ler.bruto(c, n)["itens"]))
    if quais != classes():
        import tabelas
        for c in quais:
            f = [f"{tabelas.ROT[k].lower()} {v} de {tabelas.META['minimo'][k]}" for k, v in tabelas.conta_classe(c).items() if v < tabelas.META["minimo"][k]]
            print(c, "ainda falta:", "; ".join(f) or "nada")
    print("sem erro")
