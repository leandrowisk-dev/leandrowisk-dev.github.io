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
    "fogueira": {"passos": ["Derrube o primeiro", "Estale o corpo no meio dos outros", "Sem corpo? Abra uma Cova", "Colha o que sobrou e repita"]},
    "fila_gelada": {"resumo": "O exército se ergue sozinho, e o seu cajado de geada atrasa quem ele cerca.",
                    "passos": ["Ande atrás da fila: ela se ergue sozinha", "Bata com o frio para atrasar o grupo", "Mande avançar: a Carga bate em dobro", "Quando a fila encolher, chame o Cortejo"],
                    "fraco": "Não pode colher: sem lacaios, fica sem calor."},
}
ABAS = ["tronco", "mortos", "osso", "cova"]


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
    prontas[id_]["barra"] = [h for h in b["habilidades"] if h in itens]
    prontas[id_]["arvore"] = [n for n in b["arvore"] if n in itens]
itens["voto_mao_fria"]["texto"] = "O golpe sai de longe e é de frio. Com o cajado, uma lâmina de 6 m que atravessa três; com a pá, uma fenda de 5 m que para no primeiro"
regras = {k: arvore["regras"][k] for k in ("ponto_por_nivel", "pontos_por_nomes_arrancados_maximo", "desfazer_custa", "desfazer_em", "caminhos_por_vez", "variacoes_por_habilidade", "espacos")}
novo = {"_leia": "Copiado de livro/dados por testes/copiar_do_livro.py: mude lá e copie de novo. custo = pontos por grau; pede = grau mínimo de outro nó; gastos = pontos já postos antes; gratis = o 1º grau vem com o nível.",
        "regras": regras, "abas": {a: arvore["galhos"][a] | ({"o_que_e": "Os Caminhos e as passivas"} if a == "tronco" else {}) for a in ABAS}, "itens": itens, "builds": prontas}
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
igual("Cova antiga", [cova["por_grau"], cova["calor"], cova["alcance"], cova["corpos"], cova["calor_do_corpo"], cova["nivel"]],
      [dela["por_grau"], dela["calor"], dela["alcance_m"], dela["corpos"], dela["calor_do_corpo"], arvore["itens"]["cova_antiga"]["nivel"]])
pa = ler("necromante/armas.json")["itens"]["pa"]["golpe"]
igual("Pá", [armas["pa"]["golpe"]["alcance"], armas["pa"]["golpe"]["alvos"], armas["pa"]["combo"]], [pa["alcance_m"], pa["alvos"], pa["combo"]])
el, est, c = ler("comum/jogo/elementos.json"), ler("comum/estados.json"), ler("comum/jogo/combate.json")
igual("elementos", [elem[k] for k in ("preco", "acertos_do_golpe", "acertos_em_s", "materia")], [el[k] for k in ("preco", "acertos_do_golpe", "acertos_em_s", "materia")])
for e in elem["estados"]:
    for k in ("grupo", "dura_s", "lento", "parte", "leva_mais"):
        igual(f"{e}.{k}", elem["estados"][e].get(k), est["itens"][e].get(k))
igual("arma de elemento", elem["arma"]["chance"], ler("comum/elemento_da_arma.json")["chance"])
igual("crítico", [comb["critico"][k] for k in ("chance_base_pct", "dano_base_pct")], [c["critico"][k] for k in ("chance_base_pct", "dano_base_pct")])
print("\n".join(erros) or "igual ao livro")
sys.exit(bool(erros))
