class_name Caras
extends Node
## A cara dos botões da luta e os sinais dos estados, tirados da folha da luta. Uma folha só: os botões inteiros saem juntos.

const NOMES := {"atacar": "Atacar", "corpo": "Corpo", "esquivar": "Esquiva", "beber": "Poção"}
const CORES := {"atacar": Estilo.TEXTO, "corpo": Estilo.VERDE, "esquivar": Color(0.8, 0.86, 0.9), "beber": Color(1.0, 0.45, 0.4)}
const COR_DA_ULTIMATE := Estilo.LUZ
const COR_DE_HABILIDADE := Color("cfd8d6")
## Ação -> o ícone dela. O que não está aqui e não tem figura própria mostra a caveira.
const FIGURAS := {"atacar": "atacar", "corpo": "ergue", "esquivar": "esquiva", "beber": "pocao", "estilhaco": "estilhaco", "avancar": "avancar", "estalar": "estalar",
	"cortejo": "cortejo", "cova_antiga": "cova", "sopro": "sopro", "vela_posta": "vela", "apagar": "apagar", "oficio_de_trevas": "trevas",
	"golpe": "atacar", "erguer": "ergue"}
## Sem ícone desenhado ainda: o aro leva este sinal.
const SO_O_SINAL := {"corrente": "s_elo"}
const DOS_ESTADOS := {"queimadura": Color(1.0, 0.6, 0.2), "lentidao": Color(0.62, 0.82, 1.0), "atordoamento": Color(1.0, 0.9, 0.5), "vulneravel": Color(1.0, 0.5, 0.45),
	"sangramento": Color(0.97, 0.95, 0.88), "congelamento": Color(0.86, 0.95, 1.0)}
const SINAIS := {"queimadura": "s_fogo", "lentidao": "s_gelo", "atordoamento": "s_grupo", "vulneravel": "s_desmancha", "sangramento": "s_mana", "congelamento": "s_gelo"}
## Os aros do arquivo passam um pouco do que se toca; o ícone enche isto do aro.
const SOBRA := 400.0 / 374.0
const ICONE := 0.78


func _init() -> void:
	name = "Caras"
	Folhas.imagem("luta")  # lida já, e não no primeiro quadro do jogo


static func nome(acao: String) -> String:
	return NOMES[acao] if NOMES.has(acao) else Classe.atual()["habilidades"][acao]["curto"]


static func cor(acao: String) -> Color:
	return COR_DA_ULTIMATE if acao == Classe.atual()["ultimate"]["habilidade"] else CORES.get(acao, COR_DE_HABILIDADE)


static func figura(acao: String) -> String:
	return "ic_" + String(FIGURAS.get(acao, "estalar"))


static func aro(acao: String) -> String:
	return "atacar" if acao == "atacar" else ("suprema" if acao == Classe.atual()["ultimate"]["habilidade"] else "redondo")


## Põe a peça no lugar pedido: "<ação>-1" acesa, "<ação>-0" apagada, "estado-<qual>". Quem chama está no próprio `_draw`.
static func por(em: CanvasItem, peca: String, onde: Rect2, tinta := Color.WHITE) -> void:
	var partes := peca.split("-")
	var c := onde.get_center()
	if partes[0] == "estado":
		_estado(em, partes[1], c, onde.size.x, tinta)
		return
	var lado := onde.size.x * SOBRA
	Folhas.no_meio(em, "luta", aro(partes[0]), c, lado, tinta)
	if SO_O_SINAL.has(partes[0]):
		Folhas.no_meio(em, "luta", SO_O_SINAL[partes[0]], c, lado * 0.5, COR_DE_HABILIDADE * tinta * (Color.WHITE if "1" in partes[1] else Color(0.6, 0.6, 0.6)))
		return
	Folhas.no_meio(em, "luta", figura(partes[0]) + ("" if "1" in partes[1] else "_cinza"), c, lado * ICONE, tinta)


## Cada estado tem a sua forma; o congelado é o floco fechado num bloco.
static func _estado(em: CanvasItem, qual: String, c: Vector2, lado: float, tinta: Color) -> void:
	var tom: Color = DOS_ESTADOS[qual] * tinta
	Folhas.no_meio(em, "luta", "conta", c, lado, Color(0.8, 0.8, 0.8, tinta.a))
	if qual == "congelamento":
		Folhas.liso(em, "luta", Rect2(c - Vector2.ONE * lado * 0.27, Vector2.ONE * lado * 0.54), Color(tom, 0.4))
	Folhas.no_meio(em, "luta", SINAIS[qual], c, lado * 0.62, tom)
