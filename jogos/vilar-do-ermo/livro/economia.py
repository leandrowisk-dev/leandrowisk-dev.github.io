#!/usr/bin/env python3
"""Conta o ouro e o Ferro de uma jornada (Casal, Vilar, Pedralva, e depois) e falha se saírem das metas de ouro.json.
  economia.py          as tabelas e a conferência       economia.py --grava   escreve as tabelas em ouro-e-mosteiro.md e lendarios-e-ultimate.md
É conta: as quedas são as que o piloto mediu; quem confirma o resto é o piloto."""
import math, random, statistics as st, sys
import ler
from ler import AQUI, jogo
O, PEC, LEN = jogo("ouro"), jogo("pecas"), jogo("lendarios")
M, META, Q, META_L = O["medido"], O["metas"], O["queda"], LEN["metas"]
RAR = ("comum", "magico", "raro", "lendario"); LINHAS = {r: PEC["raridades"][r]["linhas"] for r in RAR}
ENC = ("arma", "cabeca", "peito", "bracos", "pernas", "pes"); TETO = PEC["poder"]["teto"]["normal"]
DEPOIS = 18; PARTES = [*M["ordem"], *["depois"] * DEPOIS]; N = 400      # depois de zerar, 18 vezes 20 minutos: 6 horas
TRES_HORAS = len(M["ordem"]) + 9 - 1      # a 12ª visita: 9 vezes 20 minutos com o vale tomado
# ================= preços
def venda(p, r): return max(1, round(O["venda_por_10"][r] * p / 10))
def compra(p, r): return venda(p, r) * O["compra_vezes_a_venda"]
def melhorar(p, r, n): X = O["melhorar"]; return round(X["ouro_por_10"][n] * p / 10 * X["raridade_vezes"][r]), math.ceil(X["ferro_por_10"][n] * p / 10)
def trocar(p, r, n): X = O["trocar_linha"]; v = min(X["sobe_vezes"] ** n, X["teto_vezes"]); return round(X["ouro_por_10"] * p / 10 * O["melhorar"]["raridade_vezes"][r] * v), math.ceil(X["ferro_por_10"] * p / 10 * v)
def gravar(p): return round(LEN["gravar"]["ouro_por_10"] * p / 10), math.ceil(LEN["gravar"]["ferro_por_10"] * p / 10)
def ferro_de(i): return O["desmanchar_da_ferro"][i["r"]] + math.floor(i["ferro"] * O["melhorar"]["ao_desmanchar_devolve_do_ferro"])
# ================= o que entra
def entra(parte, dif="normal"):
    m = M[parte]; f = (1 + Q["por_forca"] * m["F"]) * O["dificuldade"][dif]; x = {}
    x["Quem cai"] = (m["campo"] + m["quedas"] - m["elites"] - m["chefes"]) * Q["comum"] * f + m["elites"] * Q["elite"] * f + m["chefes"] * Q["chefe"] * f
    x["Baús e eventos"] = (m["baus"] * Q["bau_de_quarteirao"] + m["baus_de_campo"] * Q["bau_de_campo"] + m["eventos"] * Q["evento"]) * f
    x["Cidade tomada"] = m["peso"] * Q["conquista_por_peso"] * f
    t = O["tributo"]; cidades = {"casal": 0, "vilar": 1, "pedralva": 2, "depois": 3}[parte]
    x["Tributo"] = min(m["tributo_min"] * t["ouro_a_cada_60_s"], t["guarda_ate"] * (2 if parte == "depois" else 1)) * cidades * .7      # não passa por todas
    return x
def peca(r, teto, minima="comum", enc=None, p=None):
    x = r.random(); k = "comum"
    for q in RAR:
        x -= PEC["raridades"][q]["chance_no_normal"]
        if x <= 0: k = q; break
    k = RAR[max(RAR.index(k), RAR.index(minima))]
    e = enc or r.choice(ENC); return dict(e=e, p=p or max(10, teto - r.randrange(10)), r=k, n=0, t=0, ferro=0, pw=r.choice([x for x in PODERES if vai(x, e)]) if k == "lendario" else None)
POD = {**ler.comum("poderes")["itens"], **ler.catalogo("necromante", "poderes")}; PODERES = LEN["entrada"]["primeira"]      # r = a raridade com que nasceu, que é a que manda nos preços; pw = o poder
def vai(x, e): return POD[x]["vai_em"] == "qualquer" or e in PEC["vai_em"][POD[x]["vai_em"]]
def oferta(r, parte, ordem, encaixes):
    "as três Lendárias de uma cidade. Na primeira, os três poderes são sempre os mesmos, cada um numa peça onde vai"
    p, k = M[parte]["premio"], LEN["cidade"]["raridade"]
    if ordem: return [peca(r, p, k, e, p) for e in encaixes]
    livres, o = list(ENC), []
    for x in LEN["cidade"]["primeira_oferta"]["necromante"]: e = r.choice([e for e in livres if vai(x, e)]); livres.remove(e); o.append({**peca(r, p, k, e, p), "pw": x})
    return o
def caem(r, parte):
    "as peças que caem numa parte, e o prêmio, que ele escolhe"
    q, m = jogo_quedas, M[parte]; o = [peca(r, m["teto"]) for _ in range(m["campo"] + m["quedas"] - m["elites"] - m["chefes"]) if r.random() < q["comum"]]
    o += [peca(r, m["teto"]) for _ in range(m["elites"] + m["chefes"]) if r.random() < q["elite"]]
    o += [peca(r, m["teto"]) for _ in range(m["baus"] + m.get("pecas_da_guerra", 0))] + [peca(r, m["teto"], "magico") for _ in range(m["baus_de_campo"] + m["eventos"])]
    return o
jogo_quedas = {"comum": 0.06, "elite": 0.35}      # rpg.json, quedas
nota = lambda i: i["p"] + 5 * LINHAS[i["r"]] if i else 0      # uma linha sorteada vale perto de 5 de Poder da fixa
# ================= uma jornada
def jornada(semente, jeito="misto", dif="normal", gasta=True):
    """jeito: misto (desmancha o Ferro que falta e vende o resto), vende, desmancha."""
    r = random.Random(semente); corpo = {}; ouro = ferro = 0; livro = []; poderes = set(); ja = 0; sabe = lambda: poderes | {i["pw"] for i in corpo.values() if i["pw"]}
    for vez, parte in enumerate(PARTES):
        m = M[parte]; teto_loja = {"casal": 20, "vilar": 25}.get(parte, 30)
        so = {k: v for k, v in entra(parte, dif).items()}; ganho = sum(so.values()); novas = caem(r, parte)
        if m["premio"]:
            tres = oferta(r, parte, vez, r.sample(ENC, 3)); fica = max(tres, key=lambda i: (i["pw"] not in sabe(), nota(i) - nota(corpo.get(i["e"])))); novas.append(fica)
            if vez == 0 and LEN["cidade"]["primeira_ensina_as_outras"]: poderes |= {i["pw"] for i in tres if i is not fica}      # o primeiro prêmio ensina os dois recusados
        if parte == "casal": novas.append(peca(r, 10, "magico", "arma", 10))
        fora = []
        for i in novas:
            if nota(i) > nota(corpo.get(i["e"])):
                if corpo.get(i["e"]): fora.append(corpo[i["e"]])
                corpo[i["e"]] = i
            else: fora.append(i)
        antes = st.mean(corpo[e]["p"] if e in corpo else 0 for e in ENC)
        # ---- quanto quer: a montra que serve, e todas as melhorias que cabem
        loja = [peca(r, teto_loja, "magico", e) for e in ENC]
        for k, i in enumerate(r.sample(loja, 6)): i["r"] = "raro" if k < O["mercadora"]["raros"] else "magico"
        def falta(i):
            o = f = 0; p = i["p"]
            for n in range(i["n"], O["melhorar"]["vezes"]):
                if p >= TETO: break
                a, b = melhorar(p, i["r"], n); o += a; f += b; p = min(TETO, p + 2)
            return o, f
        serve = [i for i in loja if nota(i) >= nota(corpo.get(i["e"])) + 5]
        com = sorted((i for i in corpo.values() if LINHAS[i["r"]] and i["t"] < META["trocas_por_peca_para_acabar"]), key=lambda i: (-LINHAS[i["r"]], i["t"]))      # as linhas ficam para depois de zerar
        muda = [trocar(i["p"], i["r"], i["t"]) for i in com] if parte == "depois" else []
        quer_f = sum(falta(i)[1] for i in corpo.values()) + sum(b for _, b in muda); quer_o = sum(falta(i)[0] for i in corpo.values()) + sum(compra(i["p"], i["r"]) for i in serve) + sum(a for a, _ in muda)
        vendido = de_ferro = 0
        for i in [i for i in fora if i["pw"]]:      # a Lendária que sai do corpo desmancha-se sempre: é o poder que se quer
            poderes.add(i["pw"]); de_ferro += ferro_de(i); fora.remove(i)
        for i in sorted(fora, key=lambda i: O["venda_por_10"][i["r"]] * i["p"] / ferro_de(i)):      # desmancha primeiro o que vale menos ouro por Ferro
            if jeito == "desmancha" or jeito == "misto" and ferro + de_ferro < quer_f: de_ferro += ferro_de(i)
            else: vendido += venda(i["p"], i["r"])
        ouro += ganho + vendido; ferro += de_ferro; tinha = ouro; comprou = melhorou = trocou = gravou = ferro_g = ouro_g = 0; tinha_f = ferro
        if gasta:
            for i in sorted(serve, key=lambda i: nota(corpo.get(i["e"])) - nota(i)):      # a que mais sobe; nunca mais de metade do ouro numa montra
                c = compra(i["p"], i["r"])
                if c <= ouro - tinha * .4: ouro -= c; corpo[i["e"]] = i; comprou += 1
            for i in sorted(corpo.values(), key=lambda i: -i["p"]):      # Gravar vem antes de melhorar: muda o jogo, e melhorar muda o número
                livres = sorted(x for x in poderes if vai(x, i["e"]) and x not in {q["pw"] for q in corpo.values()})
                if i["r"] in ("raro", "lendario") and not i["pw"] and livres and i["p"] >= META_L["so_grava_do_poder"] and gravar(i["p"])[0] <= ouro and gravar(i["p"])[1] <= ferro:
                    a, b = gravar(i["p"]); ouro -= a; ferro -= b; i["pw"] = livres[0]; gravou += 1; ferro_g += b; ouro_g += a
            subiu = True
            while subiu:
                subiu = False
                for i in sorted(corpo.values(), key=lambda i: (-LINHAS[i["r"]], i["n"])):
                    if i["n"] < O["melhorar"]["vezes"] and i["p"] < TETO:
                        a, b = melhorar(i["p"], i["r"], i["n"])
                        if a <= ouro and b <= ferro: ouro -= a; ferro -= b; i["ferro"] += b; i["p"] = min(TETO, i["p"] + 2); i["n"] += 1; melhorou += 1; subiu = True; break
            if parte == "depois":
                for i in com:
                    if i not in corpo.values(): continue
                    a, b = trocar(i["p"], i["r"], i["t"])
                    if a <= ouro and b <= ferro: ouro -= a; ferro -= b; i["t"] += 1; trocou += 1
        ja += gravou; livro.append(dict(ja=ja, ja_gravou=float(ja > 0), so=so, ganho=ganho, vendido=vendido, ferro=de_ferro, tinha=tinha, tinha_f=tinha_f, quer=quer_o, quer_f=quer_f, sobra=ouro, sobra_f=ferro, pecas=len(novas), comprou=comprou, melhorou=melhorou, trocou=trocou, gravou=gravou, ferro_g=ferro_g, ouro_g=ouro_g, vestidos=sum(1 for q in corpo.values() if q["pw"]), sabe=len(sabe()), antes=antes, poder=st.mean(corpo[e]["p"] if e in corpo else 0 for e in ENC), nota=sum(nota(corpo.get(e)) for e in ENC) / 6, bolsa=len(fora)))
    return livro
def media(jeito="misto", dif="normal", gasta=True):
    T = [jornada(s, jeito, dif, gasta) for s in range(N)]
    return [{k: st.median(j[i][k] for j in T) if k not in ("comprou", "melhorou", "trocou", "gravou", "ferro_g", "ouro_g", "vestidos", "sabe", "ja", "ja_gravou") else st.mean(j[i][k] for j in T) for k in T[0][i] if k != "so"} for i in range(len(PARTES))]
# ================= as tabelas e a prova
n_ = lambda v: f"{v:,.0f}".replace(",", " ")
NOMES = {"casal": "Casal", "vilar": "Vilar", "pedralva": "Pedralva", "depois": "20 minutos com o vale tomado"}
def md_entra():
    o = ["| Até tomar | " + " | ".join(entra("casal")) + " | Total |", "|---|" + "---|" * 5]
    return "\n".join(o + [f"| {NOMES[p]} | " + " | ".join(n_(v) for v in entra(p).values()) + f" | **{n_(sum(entra(p).values()))}** |" for p in (*M["ordem"], "depois")])
def md_sai(x, nu):
    o = ["| Ao voltar de | Peças para arrumar | Ouro na mão | Ferro na mão | Compra | Melhora | Sobra de ouro | Poder médio, contra quem não gasta |", "|---|---|---|---|---|---|---|---|"]
    return "\n".join(o + [f"| {NOMES[p]} | {a['bolsa']:.0f} | {n_(a['tinha'])} | {a['tinha_f']:.0f} | {a['comprou']:.1f} peças | {a['melhorou']:.0f} vezes | {n_(a['sobra'])} | {a['poder']:.0f} contra {b['poder']:.0f} |".replace(".", ",") for p, a, b in list(zip(PARTES, x, nu))[:4]])
def md_precos():
    o = ["| Peça | Vende por | Compra por | Desmancha em Ferro | As cinco melhorias | Trocar linha: 1ª, 2ª, 5ª vez |", "|---|---|---|---|---|---|"]; f = lambda a: f"{n_(a[0])} e {a[1]} Fe"
    for r, p in (("comum", 10), ("magico", 10), ("magico", 20), ("raro", 20), ("raro", 30), ("lendario", 30)):
        m = [melhorar(p + 2 * n if p < TETO else p, r, n) for n in range(5)]; L = LINHAS[r]
        o.append(f"| {PEC['raridades'][r]['nome']}, Poder {p} | {venda(p, r)} | {n_(compra(p, r)) if r in ('magico', 'raro') else 'não há'} | {O['desmanchar_da_ferro'][r]} | {'já no teto' if p >= TETO else f((sum(a for a, _ in m), sum(b for _, b in m)))} | {', '.join(f(trocar(p, r, n)) for n in (0, 1, 4)) if L else 'não tem linha'} |")
    return "\n".join(o)
def md_poderes():
    v = {"gume": "ataque", "pano": "defesa", "qualquer": "qualquer"}; o = ["| Leva | Poder | Vai em peça de | O que faz |", "|---|---|---|---|"]
    return "\n".join(o + [f"| {n} | **{POD[k]['nome']}** | {v[POD[k]['vai_em']]} | {POD[k]['texto']} |" for n, l in (("1ª", "primeira"), ("2ª", "segunda")) for k in LEN["entrada"][l]])
def md_hab():
    H, A, G = ler.catalogo("necromante", "habilidades"), ler.catalogo("necromante", "arvore"), jogo("animacoes")["itens"]; f = lambda n: f"{n:g}".replace(".", ",")
    o = ["| Habilidade | Nível | Mana | Recarga | O que faz | Animação: acerta, solta | Variações |", "|---|---|---|---|---|---|---|"]
    for k in ("sopro", "vela_posta", "apagar", "oficio_de_trevas"):
        h = H[k]; a = G[h["animacao"]]; solta = f", {f(a['cancela_s'])} s" if a.get("cancela_s") else ""
        o.append(f"| **{h['nome']}** | {A[k]['nivel']} | {h.get('mana', 0)} | {f(h.get('recarga_s') or jogo('combate')['ultimate']['recarga_s'])} s | {h['texto']} | `{h['animacao']}`: {f(h.get('efeito_s') or a['efeito_s'])}{solta} | {'; '.join('*' + l['nome'] + '*: ' + l['texto'][0].lower() + l['texto'][1:] for l in h['letras'].values())} |")
    return "\n".join(o)
def md_gravar(x):
    v = lambda n: f"{n:.1f}".replace(".", ","); o = ["| Ao voltar de | Poderes no corpo | Poderes no Livro e no corpo | Gravou nesta visita | Já gravou alguma vez | Ferro na mão |", "|---|---|---|---|---|---|"]
    return "\n".join(o + [f"| {n} | {v(a['vestidos'])} | {v(a['sabe'])} | {v(a['gravou'])} vezes | {a['ja_gravou']:.0%} | {a['tinha_f']:.0f} |" for n, a in [(NOMES[p], a) for p, a in zip(PARTES[:4], x)] + [("Três horas com o vale tomado", x[TRES_HORAS])]])
def lucros():
    "quem compra ou melhora para vender ou desmanchar tem de perder"
    ruim = []
    for r in RAR:
        for p in range(10, 61):
            if venda(p, r) > compra(p, r) * META["venda_da_compra_maxima"]: ruim.append(f"vender {r} {p} dá mais de um quarto da compra")
            q, gastou, ferro = p, 0, 0
            for n in range(O["melhorar"]["vezes"]):
                a, b = melhorar(q, r, n); gastou += a; ferro += b; q += 2
                if venda(q, r) - venda(p, r) >= gastou: ruim.append(f"melhorar {r} {p} e vender dá lucro")
                if math.floor(ferro * O["melhorar"]["ao_desmanchar_devolve_do_ferro"]) >= ferro: ruim.append(f"melhorar {r} {p} e desmanchar devolve o Ferro todo")
    return ruim
def prova():
    x, nu, so_v, so_d = media(), media(gasta=False), media("vende"), media("desmancha"); ruim = lucros(); E = lambda ok, m: ok or ruim.append(m)
    k = x[0]["tinha"] / compra(10, "magico"); a, b = META["ouro_no_casal_em_magicos"]; E(a <= k <= b, f"depois do Casal o ouro paga {k:.1f} Mágicos, e a meta é {a} a {b}")
    for i, p in enumerate(PARTES):
        v = x[i]["tinha"] / max(1, x[i]["quer"]); a, b = META["parte_do_que_quer_na_jornada"]
        if i < 3: E(a <= v <= b, f"{NOMES[p]}: paga {v:.0%} do que ele quer, fora de {a:.0%} a {b:.0%}")
        z = x[i]["poder"] - nu[i]["poder"]; a, b = META["poder_a_mais_no_corpo"]; E(a <= z <= b, f"{i + 1}, {NOMES[p]}: gastar dá {z:.1f} de Poder no corpo, fora de {a} a {b}")
    ganho = 0
    for i, p in enumerate(PARTES[:6]):
        ganho += x[i]["ganho"] + x[i]["vendido"]; t = META["sobra_na_jornada_maxima" if i < 3 else "sobra_depois_maxima"]; E(x[i]["sobra"] <= max(t * ganho, compra(10, "magico")), f"{i + 1}, {NOMES[p]}: sobra {x[i]['sobra'] / ganho:.0%} do que ganhou")
    fim = next((i - 2 for i in range(3, len(PARTES)) if x[i]["quer"] <= x[i]["tinha"]), 99) / 3; a, b = META["horas_para_acabar_depois"]; E(a <= fim <= b, f"acaba o que comprar {fim:.1f} horas depois de tomar o vale, e a meta é {a} a {b}")
    c = META["misto_contra_so_vender_ou_so_desmanchar"]
    for n, y in (("só vender", so_v), ("só desmanchar", so_d)): E(all(x[i]["nota"] >= c * y[i]["nota"] for i in range(1, len(PARTES))), f"{n} é melhor do que escolher")
    a, b = META_L["poderes_vestidos_depois_da_jornada"]; E(a <= x[2]["vestidos"] <= b, f"acaba a jornada com {x[2]['vestidos']:.1f} poderes vestidos, fora de {a} a {b}")
    a, b = META_L["poderes_vestidos_3_horas_depois"]; E(a <= x[TRES_HORAS]["vestidos"] <= b, f"três horas depois tem {x[TRES_HORAS]['vestidos']:.1f} poderes vestidos, fora de {a} a {b}")
    a = gravar(TETO)[1] / x[2]["tinha_f"]; E(a <= META_L["gravar_e_parte_do_ferro_na_mao_no_poder_30_maxima"], f"um Gravar leva {a:.0%} do Ferro que ele traz de Pedralva")
    return x, nu, ruim, fim
ONDE = {"ouro-e-mosteiro.md": ("ENTRA", "SAI", "PRECOS"), "lendarios-e-ultimate.md": ("PODERES2", "HAB2", "GRAVAR")}
def main(grava=False, cala=False):
    x, nu, ruim, fim = prova(); T = {"ENTRA": md_entra(), "SAI": md_sai(x, nu), "PRECOS": md_precos(), "GRAVAR": md_gravar(x), "PODERES2": md_poderes(), "HAB2": md_hab()}
    if not cala: print("\n\n".join(T.values())); print(f"\nAcaba o que comprar {fim:.1f} horas de jogo depois de tomar o vale.".replace(".", ",", 1))
    if grava:
        for cap, quais in ONDE.items():
            p = AQUI / cap; s = p.read_text()
            for a in quais: i, f = f"<!-- {a} -->", f"<!-- FIM {a} -->"; s = s[:s.index(i) + len(i)] + "\n" + T[a] + "\n" + s[s.index(f):]
            p.write_text(s); print(cap, "escrito")
    return ruim, T
if __name__ == "__main__":
    ruim, _ = main("--grava" in sys.argv); print("As contas passam." if not ruim else "FORA DA META:\n" + "\n".join("- " + r for r in ruim)); sys.exit(1 if ruim else 0)
