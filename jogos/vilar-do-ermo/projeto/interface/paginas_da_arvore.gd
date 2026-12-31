class_name PaginasDaArvore
extends RefCounted
## Como a árvore se arruma na tela: grupos à esquerda, páginas em cima, e em cada página o que rodeia a habilidade do centro.
## A tela só conhece isto. Trocar a árvore por outra é mudar os dados.

## A palavra que acompanha cada sinal: quem não distingue o desenho lê-a.
const PALAVRAS := {"espada": "dano", "fogo": "fogo", "defesa": "defesa", "alvo": "um alvo", "relogio": "tempo", "circulo": "área", "grupo": "grupo", "mana": "mana", "cranio": "exército",
	"lasca": "sangra", "gelo": "frio", "cova": "corpos", "troca": "vai e volta", "vela": "velas"}


static func grupos() -> Array[String]:
	var saida: Array[String] = []
	saida.assign(Arvore.abas().keys())
	return saida


## As páginas de um grupo: [{id, nome, centro, ajustes, transforma}]. `centro` = a habilidade, ou "" na página das Especializações.
static func do_grupo(g: String) -> Array[Dictionary]:
	var saida: Array[Dictionary] = []
	if g == Arvore.ESPECIAL:
		saida.append({"id": g, "nome": "Especial", "centro": "", "ajustes": [], "transforma": Arvore.da_aba(g, "caminho")})
	for tipo: String in ["molde", "habilidade", "ultimate"]:
		for h in Arvore.da_aba(g, tipo):
			saida.append({"id": h, "nome": Arvore.item(h)["nome"], "centro": h, "ajustes": Arvore.da_aba(g, "ajuste", h), "transforma": Arvore.da_aba(g, "transformacao", h)})
	return saida


## A página onde está este nó.
static func de_no(id: String) -> String:
	for p in do_grupo(Arvore.item(id)["galho"]):
		if id == p["centro"] or id in p["ajustes"] or id in p["transforma"]:
			return p["id"]
	return ""


## O sinal de um nó: o símbolo que o livro lhe dá. O das habilidades é o ícone delas, que está em `Caras`.
static func sinal(id: String) -> String:
	return Arvore.item(id)["simbolo"]


static func do_grupo_sinal(g: String) -> String:
	return Arvore.abas()[g]["simbolo"]


static func palavra(id: String) -> String:
	return PALAVRAS.get(sinal(id), "")
