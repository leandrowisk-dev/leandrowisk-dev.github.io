class_name Torneira
extends RefCounted
## Deixa passar até tanto por segundo, na média dos últimos segundos. Serve à mana que os efeitos devolvem e à cura das peças.

var _media_s := 5.0
## [quanto passou, segundos que faltam para deixar de contar]
var _passou: Array[Array] = []


func _init(media_s: float) -> void:
	_media_s = media_s


## Quanto de `quanto` ainda cabe, com o teto de `por_s`. O que cabe já conta como passado.
func deixar(quanto: float, por_s: float) -> float:
	var ja := 0.0
	for p in _passou:
		ja += float(p[0])
	var cabe := clampf(por_s * _media_s - ja, 0.0, maxf(quanto, 0.0))
	if cabe > 0.0:
		_passou.append([cabe, _media_s])
	return cabe


func passo(delta: float) -> void:
	for p in _passou:
		p[1] = float(p[1]) - delta
	_passou = _passou.filter(func(p: Array) -> bool: return float(p[1]) > 0.0)
