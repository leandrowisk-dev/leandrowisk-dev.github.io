"""
Copia do livro para o jogo só o que a leva de agora usa: a árvore (com o texto e os números das variações) e as builds prontas.

    python3 jogos/vilar-do-ermo/projeto/testes/copiar_do_livro.py [--conferir]

`conta` é do simulador e nunca vem. Habilidade, arma, elemento e crítico ficam escritos à mão nos dados do jogo, e a conferência
diz se algum número deles saiu do livro.
"""
import json
import pathlib
import sys

LEVA = 1
DADOS = pathlib.Path(__file__).resolve().parents[1] / "dados"
LIVRO = DADOS.parents[1] / "livro/dados"
# O livro descreve a build inteira; isto é o que ela já faz nesta leva (sem Vala, sem frio nos lacaios, sem Congelamento).
AGORA = {
    "fogueira": {"passos": ["Derrube o primeiro", "Estale o corpo no meio dos outros", "Sem corpo? Abra uma Cova", "Bata para encher a mana e repita"]},
    "fila_gelada": {"resumo": "O exército volta depressa, e o frio atrasa quem ele cerca.",
                    "passos": ["Ande atrás da fila: ela se refaz depressa", "Bata com o frio para atrasar o grupo", "Mande avançar: a Carga bate em dobro", "Quando a fila encolher, chame o Cortejo"],
                    "fraco": "Sem lacaios, a mana seca. Cuidado com a Rezadeira."},
}
# Da árvore, o que no jogo se diz com menos palavras (cabe no painel), ou que o livro remete para outro capítulo.
TEXTOS = {
    "voto_mao_fria": {"texto": "O golpe sai de longe e é de frio. Com o cajado, uma lâmina de 6 m que atravessa três; com a pá, uma fenda de 5 m que para no primeiro"},
}
# Decidido na B1a e diferente do livro: o corpo da Cova antiga rende o mesmo que qualquer outro.
ABAS = ["tronco", "mortos", "osso", "cova"]


def barra(b):
    return b.get("barra_da_etapa_1", list(b["habilidades"]))


def ler(nome, de=LIVRO):
    return json.loads((de / nome).read_text())


arvore, habs, builds = ler("necromante/arvore.json"), ler("necromante/habilidades.json")["itens"], ler("necromante/builds.json")["itens"]
itens = {}
for id_, no in arvore["itens"].items():
    if no.get("leva") != LEVA:
        continue
    n = {k: v for k, v in no.items() if k not in ("conta", "leva", "cidades", "numero", "atributo")}
    if no["tipo"] == "habilidade":
        n |= {k: habs[id_][k] for k in ("nome", "papel", "produz", "aproveita", "na_mao")}
    elif no["tipo"] == "variacao":
        letra = habs[no["de"]]["letras"][id_]
        n |= {"nome": letra["nome"], "texto": letra["texto"], "muda": letra["muda"], "papel": habs[no["de"]]["papel"], "produz": letra.get("produz", [])}
    itens[id_] = n
prontas = {}
for id_, b in builds.items():
    if b.get("leva") != LEVA:
        continue
    prontas[id_] = {k: b[k] for k in ("nome", "caminho", "resumo", "passos", "forte", "fraco")}
    prontas[id_] |= AGORA.get(id_, {})
    prontas[id_]["arma"] = {k: v for k, v in b["pecas"]["arma"].items() if k in ("familia", "elemento")}
    prontas[id_]["barra"] = [h for h in barra(b) if h in itens]
    prontas[id_]["arvore"] = [n for n in b["arvore"] if n in itens]
for id_, t in TEXTOS.items():
    itens[id_] |= t
regras = {k: arvore["regras"][k] for k in ("ponto_por_nivel", "pontos_por_nomes_arrancados_maximo", "desfazer_custa", "desfazer_em", "caminhos_por_vez", "variacoes_por_habilidade", "espacos")}
novo = {"_leia": "Copiado de livro/dados por testes/copiar_do_livro.py: mude lá e copie de novo. custo = pontos por grau; pede = grau mínimo de outro nó; gastos = pontos já postos antes; gratis = o 1º grau vem com o nível.",
        "regras": regras, "abas": {a: arvore["galhos"][a] | ({"o_que_e": "As Especializações e as passivas"} if a == "tronco" else {}) for a in ABAS}, "itens": itens, "builds": prontas}
texto = json.dumps(novo, ensure_ascii=False, indent=1) + "\n"
alvo = DADOS / "arvore.json"
if "--conferir" not in sys.argv:
    alvo.write_text(texto)
    print(len(itens), "nós,", len(prontas), "builds")

erros = [] if alvo.read_text() == texto else ["arvore.json não é a cópia do livro"]


def igual(o_que, jogo, livro):
    if jogo != livro:
        erros.append(f"{o_que}: no jogo {jogo}, no livro {livro}")


classe, armas, elem, comb = (ler(n, DADOS) for n in ("classes/necromante.json", "armas.json", "elementos.json", "combate.json"))
igual("Avançar", classe["habilidades"]["avancar"]["por_grau"]["dano_pct"], habs["avancar"]["por_grau"]["dano_pct"])
cova, dela = classe["habilidades"]["cova_antiga"], habs["cova_antiga"]
igual("Cova antiga", [cova["por_grau"], cova["mana"], cova["alcance"], cova["corpos"], cova["nivel"]],
      [dela["por_grau"], dela["mana"], dela["alcance_m"], dela["corpos"], arvore["itens"]["cova_antiga"]["nivel"]])
est_, dele = classe["habilidades"]["estilhaco"], habs["estilhaco"]
igual("Estilhaço", [est_["por_grau"], est_["mana"], est_["alcance"], est_["atravessa"]], [dele["por_grau"], dele["mana"], dele["alcance_m"], dele["atravessa"]])
for h in ("avancar", "estalar", "cortejo"):
    igual(f"mana de {h}", classe["habilidades"][h]["mana"], habs[h]["mana"])
rec, regra = ler("comum/jogo/recurso.json"), ler("regras.json", DADOS)
r = classe["recurso"]
igual("mana", [r["maximo"], r["volta_por_s"], r["fora_da_luta_por_s"], r["fora_da_luta_apos_s"], r["do_corpo"]],
      [rec["mana"][k] for k in ("maxima", "por_s", "fora_da_luta_por_s", "fora_da_luta_depois_de_s", "corpo_com_exercito_cheio")])
p = regra["vida"]["pocao"]
igual("poção", [p["cargas"], p["cura_pct"], p["volta_s"], p["entre_goles_s"]], [rec["pocao"][k] for k in ("cargas", "cura_pct", "volta_uma_a_cada_s", "entre_goles_s")])
igual("erguer", [regra["erguer"]["sozinho"][k] for k in ("a_cada_s", "raio_m")], [rec["erguer"][k] for k in ("sozinho_a_cada_s", "raio_m")])
pa = ler("necromante/armas.json")["itens"]["pa"]["golpe"]
caj, dele = armas["cajado"], ler("necromante/armas.json")["itens"]["cajado"]["golpe"]
igual("Cajado", [caj["golpe"]["alcance"], caj["golpe"]["alvos"], caj["combo"], caj["mana"], round(caj["golpe"]["livre_anim_s"] / caj["golpe"]["ritmo"], 2)], [dele["alcance_m"], dele["alvos"], dele["combo"], dele["mana"], dele["ciclo_s"]])
fam, pecas = ler("familias.json", DADOS), ler("necromante/armaduras.json")["itens"]
for f, x in fam["arma"].items():
    dela = ler("necromante/armas.json")["itens"].get(f, {})
    igual(f"família {f}", [x["nome"], x["tipo"] if x["cai"] else dela.get("tipo")], [dela.get("nome"), dela.get("tipo")])
for f, x in fam["armadura"].items():
    igual(f"armadura {f}", x["nome"], pecas.get(f, {}).get("nome"))
tiro, cabo, lt, lc = caj["golpe"]["tiro"], caj["golpe"]["cabo"], ler("necromante/armas.json")["itens"]["cajado"]["tiro"], ler("necromante/armas.json")["itens"]["cajado"]["cabo"]
igual("bola", [tiro[k] for k in ("alcance", "velocidade", "largura", "raio", "em_volta_vezes")], [dele["alcance_m"], *(lt[k] for k in ("velocidade_ms", "largura_m", "raio_m", "em_volta_vezes"))])
igual("cabo", [cabo[k] for k in ("a_ate_m", "a_cada_s", "vezes", "alcance", "alvos", "empurra_m")], [lc[k] for k in ("a_ate_m", "a_cada_s", "vezes", "alcance_m", "alvos", "empurra_m")])
igual("Pá", [armas["pa"]["golpe"]["alcance"], armas["pa"]["golpe"]["alvos"], armas["pa"]["combo"]], [pa["alcance_m"], pa["alvos"], pa["combo"]])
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
igual("crítico", [comb["critico"][k] for k in ("chance_base_pct", "dano_base_pct")], [c["critico"][k] for k in ("chance_base_pct", "dano_base_pct")])
print("\n".join(erros) or "igual ao livro")
sys.exit(bool(erros))
