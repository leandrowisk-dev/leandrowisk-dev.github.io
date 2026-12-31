class_name Caras
extends Node
## A cara dos botões da luta e os sinais dos estados, tirados da folha da luta. Uma folha só: os botões inteiros saem juntos.

const NOMES := {"atacar": "Atacar", "corpo": "Corpo", "esquivar": "Esquiva", "beber": "Poção"}
const CORES := {"atacar": Estilo.TEXTO, "corpo": Estilo.VERDE, "esquivar": Color(0.8, 0.86, 0.9), "beber": Color(1.0, 0.45, 0.4)}
const COR_DA_ULTIMATE := Estilo.LUZ
const COR_DE_HABILIDADE := Color("cfd8d6")
## Ação -> o ícone dela. O que não está aqui e não tem figura própria mostra a caveira.
const FIGURAS := {"atacar": "atacar", "corpo": "ergue", "esquivar": "esquiva", "beber": "pocao", "estilhaco": "estilhaco", "avancar": "avancar", "estalar": "estalar",
	"cortejo": "cortejo", "cova_antiga": "cova", "sopro": "sopro", "vela_posta": "vela", "apagar": "apagar", "oficio_de_trevas": "trevas", "ossario_aberto": "ossario",
	"golpe": "atacar", "atacar_varinha": "varinha", "golpe_varinha": "varinha", "erguer": "ergue", "corrente": "corrente"}
const DOS_ESTADOS := {"queimadura": Color(1.0, 0.6, 0.2), "lentidao": Color(0.62, 0.82, 1.0), "atordoamento": Color(1.0, 0.9, 0.5), "vulneravel": Color(1.0, 0.5, 0.45),
	"sangramento": Color(0.97, 0.95, 0.88), "congelamento": Color(0.86, 0.95, 1.0)}
const SINAIS := {"queimadura": "s_fogo", "lentidao": "s_gelo", "atordoamento": "s_grupo", "vulneravel": "s_desmancha", "sangramento": "s_mana", "congelamento": "s_gelo"}
## Quanto a imagem de cada aro passa do que se toca (a suprema leva as garras), e quanto disso o desenho enche.
const SOBRA := {"atacar": 1.078, "redondo": 1.071, "suprema": 1.52}
const ICONE := 0.735


func _init() -> void:
	name = "Caras"
	Folhas.imagem("luta")  # lida já, e não no primeiro quadro do jogo


static func nome(acao: String) -> String:
	return NOMES[acao] if NOMES.has(acao) else Classe.atual()["habilidades"][acao]["curto"]


static func cor(acao: String) -> Color:
	return COR_DA_ULTIMATE if Classe.e_suprema(acao) else CORES.get(acao, COR_DE_HABILIDADE)


static func figura(acao: String) -> String:
	return "ic_" + String(FIGURAS.get(acao, "estalar"))


## O golpe tem a cara da arma que ele leva: a Varinha atira, e o resto bate.
static func do_golpe(acao: String, heroi: Heroi) -> String:
	return acao + "_varinha" if heroi != null and heroi.equipado.has("arma") and Itens.tipo(heroi.equipado["arma"]) == "varinha" else acao


static func aro(acao: String) -> String:
	return "atacar" if acao.begins_with("atacar") else ("suprema" if Classe.e_suprema(acao) else "redondo")


## Põe a peça no lugar pedido: "<ação>-1" acesa, "<ação>-0" apagada, "estado-<qual>". Quem chama está no próprio `_draw`.
static func por(em: CanvasItem, peca: String, onde: Rect2, tinta := Color.WHITE) -> void:
	var partes := peca.split("-")
	var c := onde.get_center()
	if partes[0] == "estado":
		_estado(em, partes[1], c, onde.size.x, tinta)
		return
	anel(em, aro(partes[0]), c, onde.size.x, tinta)
	Folhas.no_meio(em, "luta", figura(partes[0]) + ("" if "1" in partes[1] else "_cinza"), c, onde.size.x * ICONE, tinta)


## O aro sozinho, do tamanho do que se toca.
static func anel(em: CanvasItem, qual: String, c: Vector2, toque: float, tinta := Color.WHITE) -> void:
	Folhas.no_meio(em, "luta", qual, c, toque * float(SOBRA[qual]), tinta)


## Cada estado tem a sua forma; o congelado é o floco fechado num bloco.
static func _estado(em: CanvasItem, qual: String, c: Vector2, lado: float, tinta: Color) -> void:
	var tom: Color = DOS_ESTADOS[qual] * tinta
	Folhas.no_meio(em, "luta", "conta", c, lado, Color(0.8, 0.8, 0.8, tinta.a))
	if qual == "congelamento":
		Folhas.liso(em, "luta", Rect2(c - Vector2.ONE * lado * 0.27, Vector2.ONE * lado * 0.54), Color(tom, 0.4))
	Folhas.no_meio(em, "luta", SINAIS[qual], c, lado * 0.62, tom)
