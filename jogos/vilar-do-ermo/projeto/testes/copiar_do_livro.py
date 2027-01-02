"""
Copia do livro para o jogo só o que a leva de agora usa: as linhas das peças, tudo o que é ouro, Ferro, loja e baú (ouro.json), os poderes lendários (poderes.json), as Ondas (ondas.json) e as masmorras (masmorras.json).

    python3 jogos/vilar-do-ermo/projeto/testes/copiar_do_livro.py [--conferir]

`conta` é do simulador e nunca vem. Habilidade, arma, elemento e crítico ficam escritos à mão nos dados do jogo, e a conferência
diz se algum número deles saiu do livro. A árvore é de livro/livre.py --copia.
"""
import json
import pathlib
import sys

DADOS = pathlib.Path(__file__).resolve().parents[1] / "dados"
LIVRO = DADOS.parents[1] / "livro/dados"
# Poder que ainda não se joga não cai, não é prêmio e não aparece no Livro: as Rubricas pedem uma tela para escolher a habilidade.
AINDA_NAO = ["rubrica_frio", "rubrica_fogo"]
# Onde o livro diz o efeito por palavras que o jogo lê de outro modo.
NO_JOGO = {
    "cera_nova": [{"velas": {"fica": [2, 3]}}],
    "cinza_quente": [{"animo": {"pct": [15, 25], "por_s": 5.0}}],
    "olho_de_copista": lambda e: [{"afia": {k: e["faz"][0]["muda"][k] for k in ("soma", "por_s")} | {"pilha": e["limite"]["pilha"]}}],
    "cova_funda": [{"elite": {"por_s": [10.0, 15.0]}}],
    "a_frente_deles": [{"muda": {"campo": "dano_pct", "pct": [15, 25]}}, {"muda": {"campo": "velocidade_ao_andar_pct", "pct": 15}}],
}
# O que o texto do poder promete e o efeito dele, no livro, não traz; e de quanto em quanto tempo a terra recolhe um corpo.
FALTA_NO_EFEITO = {
    "passo_de_claustro": lambda e: e["faz"][0]["critico_certo"].update({"mais_depressa_pct": [30, 50]}),
    "colheita_larga": lambda e: e["limite"].update({"a_cada_s": 0.5}),
}


def ler(nome, de=LIVRO):
    return json.loads((de / nome).read_text())


habs = ler("necromante/habilidades.json")["itens"]
# --- as linhas das peças, as raridades e a ficha ---
ETAPAS = ["B1b", "2"]
ELEMENTOS_DA_LINHA = {"fogo": "fogo", "frio": "frio"}
ATRIB, PECAS, ARMAD = ler("comum/jogo/atributos.json"), ler("comum/jogo/pecas.json"), ler("necromante/armaduras.json")
linhas = {}
for id_, x in PECAS["extras"].items():
    if x["etapa"] not in ETAPAS:
        continue
    dela = {"nome": x["nome"], "texto": x["texto"], "casas": x["casas"], "faixa": x["faixa"], "sai_em": [e for e in x["sai_em"] if e not in ("anel", "amuleto")]}
    if id_ == "dano_de_elemento_pct":  # uma linha por elemento que já existe no jogo
        for e, nome in ELEMENTOS_DA_LINHA.items():
            linhas[f"dano_de_{e}_pct"] = dela | {"nome": f"Dano de {nome}", "texto": x["texto"].replace("{um_de}", nome)}
    else:
        linhas[id_] = dela
linhas["reducao_dano_pct"] = {"nome": "Menos dano", "texto": "{v}% menos dano recebido", "casas": 1}
for id_, x in PECAS["da_peca_guardada"]["so_guardada"].items():
    linhas[id_] = x | {"casas": 0}
# A linha fixa de cada encaixe é a das cinco armaduras de chapa e couro; as do Linho do Claustro são da etapa 2, e as da B3 têm as suas.
da_peca = {}
for encaixe, familia in ARMAD["itens"]["couro_do_coveiro"]["pecas"].items():
    da_peca[encaixe] = ARMAD["itens"][familia]["por_nivel"] | {"armadura": ARMAD["armadura_por_encaixe"][encaixe]}
das_familias = {id_: {encaixe: ARMAD["itens"][familia]["por_nivel"] for encaixe, familia in x["pecas"].items()} for id_, x in ARMAD["itens"].items() if x.get("etapa") == "B3" and x["o_que"] == "armadura"}
com_3 = {id_: x["com_3"] for id_, x in ARMAD["itens"].items() if x["o_que"] == "armadura"}
F = ATRIB["ficha"]
CAMPO_DO_PONTO = {"dano": "dano_pct", "habilidade": "habilidade_pct", "lacaio_dano": "lacaio_dano_pct", "lacaio_vida": "lacaio_vida_pct", "vida_maxima": "vida_maxima_pct"}
pecas_do_jogo = {
    "_leia": "Copiado de livro/dados por testes/copiar_do_livro.py: mude lá e copie de novo. linhas: valor sorteado = faixa x (0,6 + 0,02 x Poder), com `casas` casas; é esse número que vale e se mostra. fixas = a cada 10 de Poder, por encaixe; as da arma estão em familias.json, e a armadura em fixas_de troca a linha pela dela e fica com a mesma armadura. com_3 = o que dizem três peças da mesma. guardada = o que muda ao abrir um save velho.",
    "sorte_da_linha_fixa": PECAS["sorte_da_linha_fixa"], "linhas": linhas, "fixas": da_peca, "fixas_de": das_familias, "com_3": com_3,
    "raridades": {id_: {k: x[k] for k in ("nome", "cor", "pontos", "linhas")} | {"chance": x["chance_no_normal"], "sorte_minima": x.get("sorte_minima", 0.0)} for id_, x in PECAS["raridades"].items() if "cai_desde_etapa" not in x},
    "guardada": {"raridades": {x["era"]: id_ for id_, x in PECAS["raridades"].items() if "era" in x}, "linhas": PECAS["da_peca_guardada"]["linhas"],
                 "convertidas": {k: v for k, v in PECAS["da_peca_guardada"]["convertidas"].items() if k != "_leia"}},
    "ficha": {"no_alto": {k: {"nome": v["nome"], "diz": v["diz"]} for k, v in F["no_alto"].items()}, "primarios": F["primarios"], "familias": F["familias"], "sempre_a_vista": F["sempre_a_vista"]},
}

por_familia = pecas_do_jogo["ficha"]["familias"] = json.loads(json.dumps(pecas_do_jogo["ficha"]["familias"]))
por_familia["ataque"]["linhas"] += [*(f"dano_de_{e}_pct" for e in ELEMENTOS_DA_LINHA), "em_vulneravel_pct", "area_pct"]
por_familia["utilidade"]["linhas"] += ["duracao_pct"]

OURO = ler("comum/jogo/ouro.json")
ouro = {"_leia": "Copiado de livro/dados/comum/jogo/ouro.json por testes/copiar_do_livro.py: mude lá e copie de novo. por_10 = a cada 10 de Poder. Preço arredonda ao inteiro mais perto, Ferro para cima, nunca menos de 1. O ouro de cada dificuldade está em dificuldade.json."}
ouro |= {k: v for k, v in OURO.items() if k not in ("_leia", "dificuldade", "medido", "metas", "linhas_da_peca", "no_lugar_do_desfazer", "morte_tira_ouro")}
ouro["mosteiro"] = {k: v for k, v in ouro["mosteiro"].items() if not (isinstance(v, dict) and v.get("etapa", "B3") != "B3")}
texto_ouro, alvo_ouro = json.dumps(ouro, ensure_ascii=False, indent=1) + "\n", DADOS / "ouro.json"
texto_pecas, alvo_pecas = json.dumps(pecas_do_jogo, ensure_ascii=False, indent=1) + "\n", DADOS / "pecas.json"
# --- as Ondas: vão inteiras, sem os recados de quem escreve ---
ONDAS = ler("comum/jogo/ondas.json")
ondas = {"_leia": "Copiado de livro/dados/comum/jogo/ondas.json por testes/copiar_do_livro.py: mude lá e copie de novo."} | {k: v for k, v in ONDAS.items() if not k.startswith("_")}
MASMORRAS = ler("comum/jogo/masmorras.json")
masmorras = {"_leia": "Copiado de livro/dados/comum/jogo/masmorras.json por testes/copiar_do_livro.py: mude lá e copie de novo."} | {k: v for k, v in MASMORRAS.items() if not k.startswith("_")}
texto_masmorras, alvo_masmorras = json.dumps(masmorras, ensure_ascii=False, indent=1) + "\n", DADOS / "masmorras.json"
texto_ondas, alvo_ondas = json.dumps(ondas, ensure_ascii=False, indent=1) + "\n", DADOS / "ondas.json"
# --- os poderes lendários ---
LEND = ler("comum/jogo/lendarios.json")
todos = ler("comum/poderes.json")["itens"] | ler("necromante/poderes.json")["itens"]
poderes = {}
for id_ in LEND["entrada"]["primeira"] + LEND["entrada"]["segunda"]:
    x = todos[id_]
    if id_ in AINDA_NAO:
        continue
    poderes[id_] = {k: x[k] for k in ("nome", "vai_em", "muda", "texto", "curto", "efeito")}
    if id_ in NO_JOGO:
        poderes[id_]["efeito"] = x["efeito"] | {"faz": NO_JOGO[id_](x["efeito"]) if callable(NO_JOGO[id_]) else NO_JOGO[id_]}
        if id_ == "cova_funda":  # é o corpo que se sabe de onde veio, e não quem o ergueu
            poderes[id_]["efeito"]["se"] = {"alvo": ["cova_antiga"]}
        if id_ == "olho_de_copista":  # a pilha é do verbo, não do limite
            poderes[id_]["efeito"].pop("limite")
    if id_ in FALTA_NO_EFEITO:
        FALTA_NO_EFEITO[id_](poderes[id_]["efeito"])
sem_leia = lambda d: {k: v for k, v in d.items() if k != "_leia"}
lendarios = {"_leia": "Copiado de livro/dados por testes/copiar_do_livro.py: mude lá e copie de novo. [a, b] = o pior e o melhor sorteio; na peça fica poder_lendario = {id, sorte}. gume = arma, cabeça e braços; pano = peito, pernas e pés. muda = a habilidade ou a regra em que mexe.",
             "vai_em": {"gume": ["arma", "cabeca", "bracos"], "pano": ["peito", "pernas", "pes"]},
             "queda": sem_leia(LEND["queda"]), "cidade": sem_leia(LEND["cidade"]), "gravar": sem_leia(LEND["gravar"]), "tenebrario": {k: LEND["tenebrario"][k] for k in ("familia", "garante_na_cidade")}, "itens": poderes}
texto_poderes, alvo_poderes = json.dumps(lendarios, ensure_ascii=False, indent=1) + "\n", DADOS / "poderes.json"
if "--conferir" not in sys.argv:
    alvo_poderes.write_text(texto_poderes)
    alvo_pecas.write_text(texto_pecas)
    alvo_ouro.write_text(texto_ouro)
    alvo_ondas.write_text(texto_ondas)
    alvo_masmorras.write_text(texto_masmorras)
    print(len(linhas), "linhas de peça,", len(poderes), "poderes")

erros = []
if alvo_pecas.read_text() != texto_pecas:
    erros.append("pecas.json não é a cópia do livro")
if not alvo_ouro.exists() or alvo_ouro.read_text() != texto_ouro:
    erros.append("ouro.json não é a cópia do livro")
if not alvo_ondas.exists() or alvo_ondas.read_text() != texto_ondas:
    erros.append("ondas.json não é a cópia do livro")
if not alvo_masmorras.exists() or alvo_masmorras.read_text() != texto_masmorras:
    erros.append("masmorras.json não é a cópia do livro")


rpg = json.loads((DADOS / "rpg.json").read_text())["quedas"]["poder_por_nivel"]
if sem_leia(rpg) != ler("comum/jogo/pecas.json")["poder"]["por_nivel"]:
    erros.append("rpg.json, poder_por_nivel: diferente do livro (pecas.json, poder)")
if not alvo_poderes.exists() or alvo_poderes.read_text() != texto_poderes:
    erros.append("poderes.json não é a cópia do livro")


def igual(o_que, jogo, livro):
    if jogo != livro:
        erros.append(f"{o_que}: no jogo {jogo}, no livro {livro}")


classe, armas, elem, comb = (ler(n, DADOS) for n in ("classes/necromante.json", "armas.json", "elementos.json", "combate.json"))
# os graus, os níveis e as escolhas são da árvore livre: livro/livre.py --copia
LIVRE = ler("necromante/arvore_livre.json")
igual("graus da árvore livre", {h: x["graus"] for h, x in ler("arvore_livre.json", DADOS)["itens"].items()}, {h: x["graus"] for h, x in LIVRE["itens"].items()})
for h, x in ler("arvore_livre.json", DADOS)["itens"].items():
    if h in classe["habilidades"]:
        igual(f"nível de {h}", classe["habilidades"][h]["nivel"], x["abre"])
cova, dela = classe["habilidades"]["cova_antiga"], habs["cova_antiga"]
igual("Cova antiga", [cova["mana"], cova["alcance"], cova["corpos"]],
      [dela["mana"], dela["alcance_m"], dela["corpos"]])
est_, dele = classe["habilidades"]["estilhaco"], habs["estilhaco"]
igual("Estilhaço", [est_["mana"], est_["alcance"], est_["atravessa"]], [dele["mana"], dele["alcance_m"], dele["atravessa"]])
for h in ("avancar", "estalar", "cortejo"):
    igual(f"mana de {h}", classe["habilidades"][h]["mana"], habs[h]["mana"])
rec, regra = ler("comum/jogo/recurso.json"), ler("regras.json", DADOS)
r = classe["recurso"]
igual("mana", [r["maximo"], r["volta_por_s"], r["fora_da_luta_por_s"], r["fora_da_luta_apos_s"], r["do_corpo"]],
      [rec["mana"][k] for k in ("maxima", "por_s", "fora_da_luta_por_s", "fora_da_luta_depois_de_s", "corpo_com_exercito_cheio")])
p = regra["vida"]["pocao"]
niveis, mundo = ler("dificuldade.json", DADOS)["niveis"], ler("mundo.json", DADOS)
igual("poção", [p["cargas"], p["cura_pct"], niveis["normal"]["pocao_volta_s"], p["entre_goles_s"]], [rec["pocao"][k] for k in ("cargas", "cura_pct", "volta_uma_a_cada_s", "entre_goles_s")])
for d, x in rec["dificuldade"].items():
    if d != "_leia":
        igual(f"dificuldade {d}", [niveis[d][k] for k in ("vida_deles", "dano_deles", "experiencia")] + [niveis[d]["pocao_volta_s"]],
              [x["vida_deles"], x["dano_deles"], x["premio"], x.get("pocao_volta_s", rec["pocao"]["volta_uma_a_cada_s"])])
        igual(f"ouro em {d}", niveis[d]["ouro"], OURO["dificuldade"][d])
tor = ler("comum/jogo/tormento.json")
for i in range(1, tor["no_jogo"] + 1):
    n = niveis[f"tormento_{i}"]
    igual(f"tormento {i}", [n["pede"]["degrau"], n["vida_deles"], n["dano_deles"], n["dano_em_lacaio"], n["experiencia"], n["ouro"], n["nivel_previsto"], n["gente_no_campo"], n["teto_do_golpe_pct"], n["poder"]["teto"], n["poder"]["ao_menos"], n["chances"]["raro"], n["chances"]["lendario"], n["nome"]],
          [tor["pede_degrau"][i], tor["vida_vezes"][i], tor["dano_vezes"][i], tor["dano_em_lacaio_vezes"][i], tor["xp_vezes"][i], tor["ouro_vezes"][i], tor["nivel_previsto"][i], tor["gente_no_campo_vezes"][i], tor["teto_do_golpe_pct"][i], tor["poder_da_peca"][i], tor["poder_ao_menos"], tor["chance_raro"][i], tor["chance_lendario"][i], tor["nomes"][i]])
igual("tormentos no jogo", [k for k in niveis if k.startswith("tormento_")], [f"tormento_{i}" for i in range(1, tor["no_jogo"] + 1)])
igual("experiência das cidades", mundo["conquista"]["xp_por_conquista"]["valor"], OURO["no_lugar_do_desfazer"]["xp_por_conquista"])
igual("erguer", [regra["erguer"]["sozinho"][k] for k in ("a_cada_s", "raio_m")], [rec["erguer"][k] for k in ("sozinho_a_cada_s", "raio_m")])
pa = ler("necromante/armas.json")["itens"]["pa"]["golpe"]
caj, dele = armas["cajado"], ler("necromante/armas.json")["itens"]["cajado"]["golpe"]
igual("Cajado", [caj["golpe"]["alcance"], caj["golpe"]["alvos"], caj["combo"], caj["mana"], round(caj["golpe"]["livre_anim_s"] / caj["golpe"]["ritmo"], 2)], [dele["alcance_m"], dele["alvos"], dele["combo"], dele["mana"], dele["ciclo_s"]])
fam, pecas = ler("familias.json", DADOS), ler("necromante/armaduras.json")["itens"]
for f, x in fam["arma"].items():
    dela = ler("necromante/armas.json")["itens"].get(f, {})
    if dela:
        igual(f"linha de {f}", x["linha"], dela["linha_por_nivel"])
    igual(f"família {f}", [x["nome"], x["tipo"] if x["cai"] else dela.get("tipo")], [dela.get("nome"), dela.get("tipo")])
for f, x in fam["armadura"].items():
    igual(f"armadura {f}", x["nome"], pecas.get(f, {}).get("nome"))
tiro, cabo, lt, lc = caj["golpe"]["tiro"], caj["golpe"]["cabo"], ler("necromante/armas.json")["itens"]["cajado"]["tiro"], ler("necromante/armas.json")["itens"]["cajado"]["cabo"]
igual("bola", [tiro[k] for k in ("alcance", "velocidade", "largura", "raio", "em_volta_vezes")], [dele["alcance_m"], *(lt[k] for k in ("velocidade_ms", "largura_m", "raio_m", "em_volta_vezes"))])
igual("cabo", [cabo[k] for k in ("a_ate_m", "a_cada_s", "vezes", "alcance", "alvos", "empurra_m")], [lc[k] for k in ("a_ate_m", "a_cada_s", "vezes", "alcance_m", "alvos", "empurra_m")])
igual("Pá", [armas["pa"]["golpe"]["alcance"], armas["pa"]["golpe"]["alvos"], armas["pa"]["combo"]], [pa["alcance_m"], pa["alvos"], pa["combo"]])
vari, dela = armas["varinha"], ler("necromante/armas.json")["itens"]["varinha"]["golpe"]
igual("Varinha", [vari["golpe"]["alcance"], vari["golpe"]["forte"]["atravessa"], vari["combo"], vari["mana"], round(vari["golpe"]["livre_anim_s"] / vari["golpe"]["ritmo"], 2), round(0.33 / vari["golpe"]["ritmo"], 2)],
      [dela["alcance_m"], dela["alvos"], dela["combo"], dela["mana"], dela["ciclo_s"], dela["acerto_s"]])
dela = ler("necromante/armas.json")["itens"]["varinha"]
igual("Varinha, passo, empurrão e quanto cai", [vari["golpe"]["anda_a_atirar_vezes"], vari["golpe"]["tiro"]["empurra_m"], vari["golpe"]["forte"]["empurra_m"], vari["critico_chance_pct"], elem["arma"]["parte_de_varinha"]],
      [dela["anda_a_atirar_vezes"], dela["empurra_m"], dela["forte_empurra_m"], dela["conta"]["chance_golpe"], dela["cai_parte_das_armas"]])
el, est, c = ler("comum/jogo/elementos.json"), ler("comum/estados.json"), ler("comum/jogo/combate.json")
igual("elementos", [elem[k] for k in ("preco", "acertos_do_golpe", "acertos_em_s", "materia")], [el[k] for k in ("preco", "acertos_do_golpe", "acertos_em_s", "materia")])
for e in elem["estados"]:
    for k in ("grupo", "dura_s", "lento", "parte", "leva_mais"):
        igual(f"{e}.{k}", elem["estados"][e].get(k), est["itens"][e].get(k))
igual("arma de elemento", elem["arma"]["chance"], ler("comum/elemento_da_arma.json")["chance"])
igual("mana devolvida por segundo", [r["devolvida_por_s"], r["devolvida_media_s"]], [c["por_segundo"][k] for k in ("mana_devolvida_por_efeito", "media_da_mana_s")])
igual("menos dano pelas passivas", comb["tetos"]["passivas"]["reducao_dano_pct"], c["tetos"]["passivas_reducao_pct"])
igual("menos dano, com tudo", comb["tetos"]["campos"]["reducao_dano_pct"], c["tetos"]["reducao_dano_pct"])
igual("cura por atributo", regra["vida"]["cura_por_item"]["teto_pct_por_s"], c["tetos"]["cura_por_atributo_pct_da_vida_por_s"])
t, tl = comb["tetos"]["campos"], c["tetos"]
igual("tetos das linhas", [t[k] for k in ("custo_menor_pct", "geracao_de_mana_pct", "velocidade_ataque_pct", "velocidade_ao_andar_pct", "cura_da_pocao_pct", "recarga_pct")],
      [tl[k] for k in ("custo_menor_pct", "geracao_de_mana_pct", "velocidade_ataque_pct", "velocidade_ao_andar_pct", "cura_da_pocao_pct", "recarga_pct")])
igual("tetos do crítico", [comb["critico"][k] for k in ("chance_teto_pct", "dano_teto_pct")], [c["critico"][k] for k in ("chance_teto_pct", "dano_teto_pct")])
igual("armadura", comb["armadura_meio"], rec["armadura"]["meio"])
g, gl = regra["vida"]["guarda"], rec["guarda"]
igual("Guarda", [g[k] for k in ("arma_ate_m", "pessoa_ate_m", "menos_dano_pct", "dura_s")], [gl[k] for k in ("arma_ate_m", "pessoa_ate_m", "menos_dano_pct", "dura_s")])
igual("Guarda não soma", gl["soma"], False)
a = comb["atributos"]
igual("principal", [a["principal_sobe"]["soma"], a["principal_sobe"]["a_cada_niveis"], classe["atributo_principal"]], [ATRIB["principal_sobe"]["soma"], ATRIB["principal_sobe"]["a_cada_niveis"], ATRIB["principal"]["necromante"]])
for id_, x in ATRIB["lista"].items():
    igual(f"atributo {id_}", [a["lista"][id_]["nome"], a["lista"][id_]["ponto"]], [x["nome"], {CAMPO_DO_PONTO[k]: v for k, v in x["ponto"].items()}])
igual("crítico", [comb["critico"][k] for k in ("chance_base_pct", "dano_base_pct")], [c["critico"][k] for k in ("chance_base_pct", "dano_base_pct")])
ofi, dele, ult = classe["habilidades"]["oficio_de_trevas"], habs["oficio_de_trevas"], c["ultimate"]
igual("Ofício", [ofi[k] for k in ("velas", "a_cada_s", "raio_m", "ultima", "mana", "recarga_s")],
      [dele[k] for k in ("velas", "a_cada_s", "raio_m", "ultima")] + [ult["mana"], ult["recarga_s"]])
h_ = classe["habilidades"]
so, dele = h_["sopro"], habs["sopro"]
igual("Sopro frio", [so["mana"], so["recarga_s"], so["alcance"], so["cone"]], [dele["mana"], dele["recarga_s"], dele["alcance_m"], dele["cone"]])
ve, dele = h_["vela_posta"], habs["vela_posta"]
igual("Vela posta", [ve["mana"], ve["alcance"], ve["raio_m"], ve["maximo"]], [dele["mana"], dele["alcance_m"], dele["raio_m"], dele["maximo"]])
ap, dele = h_["apagar"], habs["apagar"]
igual("Apagar", [ap["mana"], ap["recarga_s"], ap["raio_m"], ap["mana_por_pessoa"], ap["mana_devolvida_maximo"]], [dele["mana"], dele["recarga_s"], dele["raio_m"], dele["mana_por_pessoa"], dele["mana_devolvida_maximo"]])
ten, dele, ex = armas["tenebrario"], ler("necromante/armas.json")["itens"]["tenebrario"]["golpe"], LEND["tenebrario"]
igual("Tenebrário", [ten["golpe"]["alcance"], ten["golpe"]["alvos"], ten["combo"], ten["mana"]], [dele["alcance_m"], dele["alvos"], dele["combo"], dele["mana"]])
igual("velas do Tenebrário", [ten["velas"]["sem_acertar_s"], ten["velas"]["apaga_uma_a_cada_s"]], [ex["sem_acertar_s"], ex["depois_apaga_uma_a_cada_s"]])
igual("silêncio", ofi["silencio_s"], LEND["oficio"]["silencio_antes_da_ultima_s"])
bes, dela = h_["ossario_aberto"], habs["ossario_aberto"]
igual("Besta", [bes[k] for k in ("dura_s", "a_cada_s", "dano", "raio_m", "lugares", "ruge_m", "ruge_s", "vida_dela", "mana", "recarga_s")], [dela[k] for k in ("dura_s", "a_cada_s", "dano", "raio_m", "lugares", "ruge_m", "ruge_s", "vida_vezes")] + [ult["mana"], ult["recarga_s"]])
igual("teto da Besta", bes["teto_por_uso_pct"], ofi["teto_por_uso_pct"])
igual("teto da Ultimate", [ofi["teto_por_uso_pct"][k] for k in ("chefe", "forte")], [ult["teto_por_uso_em_chefe_pct"], ult["teto_por_uso_em_forte_pct"]])
q, chao, rpg = ler("rpg.json", DADOS)["quedas"], LEND["fica_no_chao"], ler("rpg.json", DADOS)
igual("do chão para o baú", [q["para_o_bau"], q["longe_m"]], [chao["vai_para_o_bau"], chao["longe_m"]])
igual("teto de nível", [rpg["nivel"][k] for k in ("maximo", "no_topo_exp_por_ouro")], [LEND["teto_de_nivel"][k] for k in ("valor", "no_topo_exp_por_ouro")])
print("\n".join(erros) or "igual ao livro")
sys.exit(bool(erros))
