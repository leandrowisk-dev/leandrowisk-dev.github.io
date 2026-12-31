class_name NoDaArvore
extends BotaoToque
## Um nó da árvore: o lugar do toque e o estado. Quem o desenha é a tela, todos de uma vez, para saírem em poucos desenhos.

const PODE := Color("ffe3ae")

var id := ""
## "habilidade", "ajuste" ou "transforma".
var forma := "ajuste"
var escolhido := false
var pode := false
## O nível dele ainda não chegou.
var falta_nivel := false
var grau := 0


static func novo(qual: String) -> NoDaArvore:
	var n := NoDaArvore.new("")
	n.id = qual
	n.forma = "habilidade" if LugaresDaArvore.e_habilidade(qual) else ("ajuste" if Arvore.item(qual)["tipo"] == "ajuste" else "transforma")
	n.name = "Nó " + String(Arvore.item(qual)["nome"])
	for e: String in ["normal", "hover", "pressed", "hover_pressed", "disabled"]:
		n.add_theme_stylebox_override(e, StyleBoxEmpty.new())
	return n


func por(heroi: Heroi, pode_refazer: bool, marcado: bool) -> void:
	grau = heroi.grau(id)
	pode = heroi.falta_para(id, pode_refazer) == ""
	falta_nivel = heroi.nivel < Arvore.nivel(id)
	escolhido = marcado


## "tem", "pode", "falta" (o nível) ou "" (falta outra coisa: ponto, ou aprender antes).
func marca() -> String:
	return "tem" if grau > 0 else ("falta" if falta_nivel else ("pode" if pode else ""))
