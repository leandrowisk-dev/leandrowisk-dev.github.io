class_name PaginasDaArvore
extends RefCounted
## Como a árvore se arruma na tela: grupos à esquerda, páginas em cima, e em cada página o que rodeia a habilidade do centro.
## A tela só conhece isto. Trocar a árvore por outra é mudar `arvore.json`: aqui entram também os tipos "ajuste" e "transformacao"
## (os da árvore livre), ao lado das "variacao" e "passiva" de hoje.

const SINAL_DO_GRUPO := {"tronco": "suprema", "mortos": "cranio", "osso": "osso", "cova": "cova", "brasa": "fogo", "frio": "gelo"}
const SINAIS := {"mao_pesada": "espada", "cinza_fina": "fogo", "brasa_guardada": "defesa", "pano_grosso": "defesa", "mao_certa": "alvo", "passo_leve": "relogio",
	"mao_aberta": "circulo", "vigilia_longa": "espada", "ultimo_calor": "defesa", "olho_certo": "alvo", "rocadoura_larga": "grupo", "ossos_fortes": "defesa", "fio_novo": "espada",
	"passo_junto": "defesa", "dizimo_maior": "mana", "livro_cheio": "espada", "ossos_teimosos": "cranio", "lasca_fina": "lasca", "osso_duro": "alvo", "osso_limpo": "mana",
	"cova_que_paga": "mana", "lume_que_dura": "fogo", "mao_no_lume": "defesa", "gelo_grosso": "gelo", "frio_na_mao": "gelo", "voto_procissao": "cranio", "voto_pira": "fogo",
	"voto_mao_fria": "gelo", "cortejo_curto": "relogio", "cortejo_de_guerra": "espada", "carga": "espada", "roda": "defesa", "cerco": "circulo", "estouro_largo": "circulo",
	"estilhaco_em_leque": "grupo", "estilhaco_que_volta": "troca", "vela_de_sete": "vela", "vela_que_anda": "vela", "apagar_e_guardar": "espada", "trevas_lentas": "vela",
	"trevas_no_livro": "defesa", "sopro_longo": "circulo", "sopro_que_colhe": "mana"}
const POR_EFEITO := {"queimadura": "fogo", "congelamento": "gelo", "lentidao": "gelo", "atordoamento": "grupo", "sangramento": "lasca"}
const POR_PAPEL := {"manda": "cranio", "ergue": "cranio", "corpo": "cova", "mana": "mana", "fere": "alvo"}
## A palavra que acompanha cada sinal: quem não distingue o desenho lê-a.
const PALAVRAS := {"espada": "dano", "fogo": "fogo", "defesa": "defesa", "alvo": "dano", "relogio": "recarga", "circulo": "área", "grupo": "grupo", "mana": "mana", "cranio": "exército",
	"lasca": "sangra", "gelo": "frio", "cova": "corpos", "troca": "vai e volta", "vela": "velas"}
## Até quantas passivas do grupo cabem em volta da habilidade. Mais do que isso têm página própria.
const EM_VOLTA := 4


static func grupos() -> Array[String]:
	var saida: Array[String] = []
	saida.assign(Arvore.abas().keys())
	return saida


## As páginas de um grupo: [{id, nome, centro, ajustes, transforma}]. `centro` = a habilidade, ou "" numa página de lista.
static func do_grupo(g: String) -> Array[Dictionary]:
	var saida: Array[Dictionary] = []
	var passivas := Arvore.da_aba(g, "passiva")
	var caminhos := Arvore.da_aba(g, "caminho")
	if not caminhos.is_empty():
		saida.append({"id": "especial", "nome": "Especial", "centro": "", "ajustes": [], "transforma": caminhos})
	for h: String in Arvore.da_aba(g, "habilidade") + Arvore.da_aba(g, "ultimate"):
		saida.append({"id": h, "nome": Arvore.item(h)["nome"], "centro": h, "ajustes": Arvore.da_aba(g, "ajuste", h) + (passivas if passivas.size() <= EM_VOLTA else []),
			"transforma": Arvore.da_aba(g, "variacao", h) + Arvore.da_aba(g, "transformacao", h)})
	if passivas.size() > EM_VOLTA:
		saida.append({"id": "passivas", "nome": "Passivas", "centro": "", "ajustes": passivas, "transforma": []})
	return saida


## A página onde está este nó.
static func de_no(id: String) -> String:
	for p in do_grupo(Arvore.item(id)["galho"]):
		if id == p["centro"] or id in p["ajustes"] or id in p["transforma"]:
			return p["id"]
	return ""


static func sinal(id: String) -> String:
	if SINAIS.has(id):
		return SINAIS[id]
	var i := Arvore.item(id)
	for efeito: String in i.get("produz", []):
		if POR_EFEITO.has(efeito):
			return POR_EFEITO[efeito]
	for papel: String in i.get("papel", []):
		if POR_PAPEL.has(papel):
			return POR_PAPEL[papel]
	return "suprema"


static func palavra(id: String) -> String:
	return PALAVRAS.get(sinal(id), "")
