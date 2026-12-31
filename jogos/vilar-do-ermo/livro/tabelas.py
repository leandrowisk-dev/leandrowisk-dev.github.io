#!/usr/bin/env python3
"""Escreve nos capítulos as tabelas que vêm dos catálogos, entre <!-- NOME --> e <!-- FIM NOME -->.
Mudou um catálogo: rode isto. conferir.py acusa tabela velha. As de dano são de simular.py --grava."""
import re, sys
import ler
from ler import AQUI, catalogo, classes, comum, ficha, jogo
N = "necromante"
H, A, W, R, P, U, B = (catalogo(N, n) for n in ler.CATALOGOS)
ANI = jogo("animacoes")["itens"]
EST, PEGA, META = comum("estados"), comum("pegas")["itens"], ler.le(ler.D / "comum/metas.json")
def tab(cab, linhas): return "| " + " | ".join(cab) + " |\n|" + "---|" * len(cab) + "\n" + "\n".join("| " + " | ".join(str(x) for x in l) + " |" for l in linhas)
def nome(x):
    for D in (H, W, A, P, U): 
        if x in D: return D[x]["nome"]
    for h in H.values():
        if x in h.get("letras", {}): return h["letras"][x]["nome"]
    return x
EN = {**{k: x["nome"] for k, x in EST["itens"].items()}, **EST["recursos_fora_dos_estados"]}
def sg(l): return ", ".join(EN[x] for x in l) or "–"
def estados(): return tab(["Estado", "Faz", "Dura", "Junta", "Quem põe", "Como passa", "Nele e nos lacaios", "Ícone", "Som"], [[f"**{x['nome']}**", x["faz"], f"{x['dura_s']:g} s".replace(".", ","), "até 3" if x["acumula"] > 1 else "renova", x.get("quem_poe_novo", x["quem_poe"]), x["cura"], x["nele_e_nos_lacaios"], x["icone"], x["som"]] for x in [*EST["itens"].values(), *({**x, "nome": f"{x['nome']} (só da {ficha(x['classe'])['nome']})"} for x in EST["so_de_uma_classe"].values())]])
def liga():
    def junta(campo, e):
        o = []
        for D, m in ((H, "{}"), (W, "{} (arma)"), (P, "{} (poder)")):
            o += [m.format(x["nome"]) for x in D.values() if e in x.get(campo, [])]
        return ", ".join(o) or "–"
    el = {x["poe"]: {"podridao": "podridão"}.get(k, k) for k, x in jogo("elementos")["elementos"].items() if x.get("poe")}
    return tab(["Coisa", "Quem produz", "Quem aproveita"], [[f"**{EN[e]}**", (f"arma e Essência de {el[e]}, " if e in el else "") + junta("produz", e), junta("aproveita", e)] for e in EN])
def _grupo(c): return ler.classes_de_arma(c)
def classes_de_arma():
    "as quatro de cada classe, com os tipos dentro"
    return tab(["Classe", "Arma", "Para quê", "Tipos, cada um com o seu golpe", "Formas"], [[f"**{ficha(c)['nome']}**" if i == 0 else "", f"**{x['nome']}**", x["para"], ", ".join(t["nome"] for t in ler.tipos_da(c, k)), x["formas"]] for c in classes() for i, (k, x) in enumerate(_grupo(c).items())])
def armas(): return tab(["Classe", "Tipo", "Golpe", "Na mão", "Alcance, alvos, ciclo", "Mana por golpe", "Produz", "Aproveita", "Com Mão Fria", "Pega", "Leva"], [[_grupo(N)[x["classe_de_arma"]]["nome"], f"**{x['nome']}**", x["efeito"], x["na_mao"], f"{x['golpe']['alcance_m']:g} m, {x['golpe']['alvos']}, {x['golpe']['ciclo_s']:g} s".replace(".", ","), x["golpe"]["mana"], sg(x["produz"]), sg(x["aproveita"]), x["mao_fria"], PEGA[x["grupo_de_animacao"]]["nome"], x["leva"]] for x in W.values() if x["o_que"] == "tipo"])
def maos(): return tab(["Mão esquerda", "Efeito", "Na mão", "Leva"], [[f"**{x['nome']}**", x["efeito"], x["na_mao"], x["leva"]] for x in W.values() if x["o_que"] == "mao_esquerda"])
def pegas(): return tab(["Pega", "Base", "Quem usa"], [[f"**{x['nome']}**", x["base"], "; ".join(f"{ficha(c)['nome']}: " + ", ".join(t["nome"] for t in catalogo(c, "armas").values() if t.get("grupo_de_animacao") == k) for c in classes() if any(t.get("grupo_de_animacao") == k for t in catalogo(c, "armas").values()))] for k, x in PEGA.items()])
def linhas(): return tab(["Armadura", "3 peças dão", "Na mão", "Como se vê", "Leva"], [[f"**{x['nome']}** ({x['peso']})", x["com_3"], x["na_mao"], x["visual"], x["leva"]] for x in R.values() if x["o_que"] == "armadura"])
ENC = {"cabeca": "Cabeça", "peito": "Peito", "bracos": "Braços", "pernas": "Pernas", "pes": "Pés"}
def familias():
    g = {}
    for x in R.values():
        if x["o_que"] == "armadura": g.setdefault(tuple(x["pecas"].values()), []).append(x)
    return tab(["Encaixe"] + [", ".join(x["nome"] for x in v) if len(v) < 3 else "As cinco de chapa e couro" for v in g.values()], [[f"**{n}**"] + [f"{R[v[0]['pecas'][e]]['nome']}: {R[v[0]['pecas'][e]]['texto_por_nivel']}" for v in g.values()] for e, n in ENC.items()])
def fams_arma():
    N_ = {"dano_pct": "dano", "habilidade_pct": "dano das habilidades", "lacaio_dano_pct": "dano dos lacaios", "critico_chance_pct": "chance de crítico", "critico_dano_pct": "dano crítico", "geracao_de_mana_pct": "geração de mana", "recarga_pct": "menos recarga", "lacaio_vida_pct": "vida dos lacaios", "vida_maxima": "de vida máxima"}
    return tab(["Arma", "Bate como", "Linha fixa, a cada 10 de Poder", "Como se vê", "Leva"], [[f"**{x['nome']}**", W[x["tipo"]]["nome"], ", ".join(f"+{v:g}{'%' if k.endswith('_pct') else ''} {N_[k]}".replace(".", ",") for k, v in x["linha_por_nivel"].items()), x.get("visual", "–"), x["leva"]] for x in W.values() if x["o_que"] == "familia"])
def custos():
    e = lambda h: "sozinha, sem recarga" if "recarga_s" not in h and "recarga_s" not in h.get("por_grau", {}) else (f"{h['recarga_s']:g} s" if "recarga_s" in h else " / ".join(f"{x:g}" for x in h["por_grau"]["recarga_s"]) + " s")
    return tab(["Habilidade", "Mana", "Recarga", "Leva"], [[f"**{h['nome']}**", h["mana"], e(h).replace("sozinha, sem recarga", "nenhuma"), h["leva"]] for h in H.values() if not h.get("ultimate")])
def _livre(): return ler.bruto(N, "arvore_livre")
def grupos():
    L = _livre()
    return tab(["Grupo", "Para", "Habilidades", "Abre", "Ajustes", "Transformação"], [[f"**{g['nome']}**", g["o_que_e"], ", ".join(x["nome"] for x in L["itens"].values() if x["grupo"] == k), g["abre"], f"{g['ajuste_1']} e {g['ajuste_2']}", g["transformacao"]] for k, g in L["grupos"].items()])
def escolhas():
    return tab(["Habilidade", "Ajuste 1", "Ajuste 2", "Transformação"], [[f"**{x['nome']}**", *(" ou ".join(e["nome"] for e in x["ramos"][r]) for r in ("ajuste_1", "ajuste_2", "transformacao"))] for x in _livre()["itens"].values()])
def pedras():
    d = lambda t, m: re.sub(r"\{(\w+)(:%)?\}", lambda q: f"{m[q[1]] * 100:g}%" if q[2] else f"{m[q[1]]:g}".replace(".", ","), t)
    return tab(["Especialização", "Regra nova", "Preço"], [[f"**{e['nome']}**", d(e["texto"], e["muda"]), d(e["custa"], e["muda"])] for e in _livre()["especializacoes"].values()])
def ultimates(): return tab(["Ultimate", "O momento", "O que faz", "O que se vê e se ouve", "Gesto", "Custo na tela", "Leva"], [[f"**{h['nome']}**", h["momento"], h["texto"], h["ve_e_ouve"], h["animacao"], h["peso_na_tela"], h["leva"]] for h in H.values() if h.get("ultimate")])
def tres(b):
    a = [x["armadura"] for x in b["pecas"].values() if x.get("armadura")]; return next((R[x]["nome"] for x in a if a.count(x) >= 3), "nenhuma")
def builds(): return tab(["Build", "Especialização", "Arma", "Habilidades", "Ultimate", "Três peças de", "Leva"], [[f"**{b['nome']}**", A[b["caminho"]]["nome"], nome(b["pecas"]["arma"].get("unico") or b["pecas"]["arma"]["familia"]), ", ".join(H[h]["nome"] for h in b["habilidades"]), H[next(iter(b["ultimate"]))]["nome"], tres(b), b["leva"]] for b in sorted(B.values(), key=lambda b: b["leva"])])
def conta_classe(c):
    h, w, r = (catalogo(c, n) for n in ("habilidades", "armas", "armaduras")); u = [k for k, x in h.items() if x.get("ultimate")]
    return dict(habilidades=len(h) - len(u), ultimates=len(u), nos=len(catalogo(c, "arvore")), classes_de_arma=len(ler.classes_de_arma(c)), tipos_de_arma=len([1 for x in w.values() if x["o_que"] == "tipo"]), armaduras=len([1 for x in r.values() if x["o_que"] == "armadura"]), familias_de_peca=len([1 for x in r.values() if x["o_que"] == "familia"]), poderes=len(catalogo(c, "poderes")), unicos=len(catalogo(c, "unicos")), builds=len(catalogo(c, "builds")))
ROT = dict(habilidades="Habilidades", ultimates="Ultimates", nos="Nós da árvore", classes_de_arma="Classes de arma", tipos_de_arma="Tipos de arma", armaduras="Armaduras", familias_de_peca="Famílias de peça", poderes="Poderes lendários (com os comuns)", unicos="Peças únicas", builds="Builds")
def quadro():
    q = {c: conta_classe(c) for c in classes()}
    return tab(["Tem / mínimo"] + [ficha(c)["nome"] for c in classes()], [[f"**{r}**"] + [f"{q[c][k]} / {META['minimo'][k]}" for c in classes()] for k, r in ROT.items()])
def producao():
    pago = {"comprida_uma"}; o = []; p = META["peso_mb"]
    for c in classes():
        t = [x for x in catalogo(c, "armas").values() if x["o_que"] == "tipo"]; g = {x["grupo_de_animacao"] for x in t}; novas = [k for k in PEGA if k in g and k not in pago]; pago |= set(novas)
        base = sum(PEGA[k]["golpes_novos"] for k in novas); so = sum(1 for x in ANI.values() if x.get("propria")) if c == N else 5 + len(g) + 1 + 8 + META["minimo"]["ultimates"]
        arm = len([x for x in catalogo(c, "armas").values() if x["o_que"] != "familia" and x["modelo"].startswith("novo")]); kit = 0 if c == N else 36; linhas_ = 2 if c == N else 1; pec = linhas_ * 5
        mb = (0 if c == N else p["corpo"]) + (base + so) * p["golpe"] + arm * p["arma"] + pec * p["peca"] + 12 * p["som"]
        o.append([f"**{ficha(c)['nome']}**", f"{base} ({', '.join(PEGA[k]['nome'].lower() for k in novas) or 'nenhuma nova'})", f"{so}; {sum(1 for x in ANI.values() if x.get('propria') and x['situacao'] == 'entregue')} já chegaram" if c == N else so, "já existe; falta a Besta do Ossário" if c == N else ficha(c)["corpo"], f"{arm} ({arm - 3} armas e 3 de mão esquerda), e a Foice já em modelo" if c == N else arm, f"{kit + pec}" if kit else "5 armaduras já existem; faltam as da seção Quantas são, em armaduras.md", f"{mb:.0f} MB"])
    return tab(["Classe", "Golpes de pega nova", "Animações só dela", "Corpo", "Armas novas", "Peças de armadura", "Peso, estimado"], o)
def fichas():
    o = []
    for c in classes()[1:]:
        f = ficha(c); h, w, r = (catalogo(c, n) for n in ("habilidades", "armas", "armaduras"))
        o.append(f"## {f['nome']}\n**{f['frase']}.** {ler.quem(c)}.\n" + tab(["", ""], [
            ["Recurso", f"**{f['recurso']['nome']}.** Ganha: {f['recurso']['ganha'].lower()}. Gasta: {f['recurso']['gasta'].lower()}"], *([["História", f["historia"]]] if f.get("historia") else []), ["Quem o serve", f["como_ergue"]], ["Como toma a cidade", f["conquista"]], ["Quer da vila", f["quer"]], ["A vilania", f["vilania"]], ["O que a Rezadeira diz", f"\"{f['rezadeira']}.\""], ["Atributo e elementos", f"{jogo('atributos')['lista'][f['atributo']]['nome']}; {', '.join({'podridao':'podridão'}.get(e, e) for e in f['elementos'])}"], ["No grupo", f["coop"]], ["Corpo e silhueta", f"{f['corpo']}; {f['silhueta'].lower()}"],
            *([["Especializações", "; ".join(f["caminhos"])]] if f["caminhos"] else []),
            *[[e, "; ".join(f"**{x['nome']}**: {x['texto']}" for x in h.values() if x["escola"] == k and not x.get("ultimate"))] for k, e in f["escolas"].items()],
            ["Ultimates", "; ".join(f"**{x['nome']}** ({x['momento']}): {x['texto']}. *{x['ve_e_ouve']}*" for x in h.values() if x.get("ultimate"))],
            *[["Arma: " + y["nome"], y["para"] + ". " + "; ".join(f"**{x['nome']}**{' (golpe-assinatura)' if x['assinatura'] else ''}: {x['efeito']}" for x in ler.tipos_da(c, k))] for k, y in _grupo(c).items()], ["Armadura", "; ".join(f"**{x['nome']}**: {x['com_3']}" for x in r.values())]]))
    return "\n\n".join(o)
ONDE = {"arma": "Arma", **ENC, "anel": "Anel", "amuleto": "Amuleto"}
FAMILIA = {"ataque": "Ataque", "defesa": "Defesa", "mana": "Mana", "utilidade": "Utilidade"}
TETO = {"critico_chance_pct": "50% ao todo", "critico_dano_pct": "+150%", "velocidade_ataque_pct": "30%", "armadura": "50% de menos dano, com tudo", "resiste_a_pct": "50%", "roubo_de_vida_pct": "1% da vida por segundo", "geracao_de_mana_pct": "+40%", "custo_menor_pct": "25%", "mana_por_abate": "5 por segundo, com o resto", "recarga_pct": "40%", "velocidade_ao_andar_pct": "20%", "cura_da_pocao_pct": "+15%", "em_vulneravel_pct": "+50%"}
def faixa(x, poder): return " a ".join(f"{v * (.6 + .02 * poder):.{x['casas']}f}".replace(".", ",") for v in x["faixa"]) + ("%" if "{v}%" in x["texto"] else "")
def linhas_de_peca():
    E = jogo("pecas")["extras"]; o = []
    for f, n in FAMILIA.items():
        l = [x for x in E.values() if x["familia"] == f]
        for i, x in enumerate(l): o.append([f"**{n}**" if not i else "", x["nome"] + (" (só do Necromante)" if x["classe"] == N else ""), *(faixa(x, p) for p in (10, 20, 30, 40, 50, 60)), ", ".join(ONDE[e].lower() for e in x["sai_em"]) + (". Só Raro para cima" if "so_em" in x else ""), TETO.get(next(k for k, y in E.items() if y is x), "–"), x["etapa"]])
    return tab(["Família", "Linha", "Poder 10", "20", "30", "40", "50", "60", "Sai em", "Teto", "Etapa"], o)
BLOCOS = {"atributos": {"LINHASDEPECA": linhas_de_peca}, "elementos": {"ESTADOS": estados}, "sinergia": {"LIGA": liga}, "armas": {"CLASSES": classes_de_arma, "TIPOS": armas, "FAMILIAS": fams_arma, "MAOS": maos, "PEGAS": pegas}, "armaduras": {"LINHAS": linhas, "FAMILIAS": familias}, "arvore": {"GRUPOS": grupos, "ESCOLHAS": escolhas, "PEDRAS": pedras, "CUSTOS": custos, "ULTIMATES": ultimates}, "classes": {"QUADRO": quadro, "PRODUCAO": producao, "FICHAS": fichas}, "combate": {"BUILDS": builds}}
def troca(s, b, x):
    i, f = f"<!-- {b} -->", f"<!-- FIM {b} -->"
    return s[:s.index(i) + len(i)] + "\n" + x.strip() + "\n" + s[s.index(f):]
def novo(n):
    s = (AQUI / (n + ".md")).read_text()
    for b, f in BLOCOS[n].items(): s = troca(s, b, f())
    return s
if __name__ == "__main__":
    for n in BLOCOS: (AQUI / (n + ".md")).write_text(novo(n))
    print("tabelas escritas em", ", ".join(BLOCOS))
