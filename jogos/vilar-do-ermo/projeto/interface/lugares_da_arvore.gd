class_name LugaresDaArvore
extends RefCounted
## Onde cada nó pousa na porta ferrada e na ferragem de uma habilidade, e que caminhos acende. Medido na pintura de 1280 x 592
## (`interface/identidade/fonte/motor_porta.py`). Os lugares são os mesmos para todas as classes. Habilidade nova: um caminho de ferro e uma linha
## aqui. Sem lugar, aparece no pé da porta, e o teste acusa.

const PINTURA := Vector2(1280, 592)
## O que é porta na pintura; o resto é a ombreira de pedra, onde se lê.
const LARGO := 880.0
## Na ordem da folha "de quem é cada ponto".
const ARVORE := {"golpe": Vector2(442, 432), "estilhaco": Vector2(262, 468), "corrente": Vector2(104, 410), "erguer": Vector2(318, 318), "avancar": Vector2(128, 262), "cortejo": Vector2(232, 170),
	"estalar": Vector2(640, 462), "cova_antiga": Vector2(800, 398), "sopro": Vector2(588, 312), "vela_posta": Vector2(784, 248), "apagar": Vector2(656, 170),
	"oficio_de_trevas": Vector2(374, 132), "ossario_aberto": Vector2(522, 132)}
const RAMO: Array[String] = ["meio", "a1", "a1_0", "a1_1", "a2", "a2_0", "a2_1", "t_0", "t_1", "t_2"]
const DO_RAMO := {"a1_0": Vector2(372, 146), "a1_1": Vector2(590, 128), "a2_0": Vector2(392, 478), "a2_1": Vector2(606, 488), "t_0": Vector2(792, 160), "t_1": Vector2(828, 306), "t_2": Vector2(792, 456)}
## A habilidade do ramo aberto, e o primeiro dos nós de grau.
const CENTRO := Vector2(170, 330)
const GRAU := Vector2(296, 322)
const ENTRE_GRAUS := 42.0
## As três Especializações, na raiz do tronco.
const RAIZ := Vector2(442, 543)
const RAMOS := {"ajuste_1": "a1", "ajuste_2": "a2", "transformacao": "t"}
## Os sete cravos do aro, um por escolha, em graus.
const CRAVOS: Array[float] = [210.0, 180.0, 142.0, 112.0, 74.0, 42.0, 10.0]


## O galho de uma escolha no ramo aberto: "a1_0", "t_2"... As Especializações usam as três pontas.
static func galho(id: String) -> String:
	var i := Arvore.item(id)
	if i["tipo"] == "caminho":
		return "t_%d" % Arvore.da_aba(Arvore.ESPECIAL, "caminho").find(id)
	return "%s_%d" % [RAMOS[i["ramo"]], Arvore.escolhas(i["de"], i["ramo"]).find(id)]


## As habilidades com lugar na árvore, na ordem do livro.
static func habilidades() -> Array[String]:
	var saida: Array[String] = []
	for id: String in Arvore.itens():
		if e_habilidade(id):
			saida.append(id)
	return saida


static func e_habilidade(id: String) -> bool:
	return Arvore.item(id)["tipo"] in ["habilidade", "ultimate", "molde"]


## Os nós de um ramo: os da habilidade, ou as três Especializações.
static func do_ramo(qual: String) -> Array[String]:
	return Arvore.da_aba(Arvore.ESPECIAL, "caminho") if qual == Arvore.ESPECIAL else Arvore.escolhas(qual)


## O ramo onde está este nó.
static func ramo_de(id: String) -> String:
	return Arvore.ESPECIAL if Arvore.item(id)["tipo"] == "caminho" else (id if e_habilidade(id) else String(Arvore.item(id)["de"]))


## O nome que cabe por baixo do aro.
static func nome(id: String) -> String:
	var n: String = Arvore.item(id)["nome"]
	return {"golpe": "Golpe", "erguer": "Erguer", "estilhaco": "Estilhaço", "corrente": "Corrente", "avancar": "Avançar", "estalar": "Estalar", "ossario_aberto": "Besta"}.get(id, n)
