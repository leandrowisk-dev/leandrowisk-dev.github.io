class_name TetoPorUso
extends RefCounted
## Quanto um só uso de uma Suprema ainda pode tirar de alguém. Chefe e forte têm teto, em % da vida; os outros não.

var _tetos: Dictionary = {}
var _tirou: Dictionary = {}


func recomecar(tetos: Dictionary) -> void:
	_tetos = tetos
	_tirou.clear()


## `como` = "chefe", "forte" ou "" (sem teto).
func cabe(quem: int, vida_maxima: int, como: String) -> int:
	if como == "":
		return vida_maxima
	return maxi(floori(vida_maxima * float(_tetos[como]) / 100.0) - int(_tirou.get(quem, 0)), 0)


func tirou(quem: int, quanto: int) -> void:
	_tirou[quem] = int(_tirou.get(quem, 0)) + quanto
