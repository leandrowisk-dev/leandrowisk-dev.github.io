class_name Vez
extends RefCounted
## Quem pode atacar quem: poucos por vez (`Lutador.max_atacantes`), e os outros cercam.

var _donos: Dictionary = {}


func pedir(quem: Lutador, alvo: Lutador) -> bool:
	if _donos.get(quem) == alvo:
		return true
	if not livre(alvo, quem):
		return false
	_donos[quem] = alvo
	return true


func livre(alvo: Lutador, sem_contar: Lutador = null) -> bool:
	var n := 0
	for c: Variant in _donos.keys():  # sem tipo: quem saiu da cena com a vez na mão ainda está aqui
		if not is_instance_valid(c):
			_donos.erase(c)
		elif c != sem_contar and _donos[c] == alvo:
			n += 1
	return n < alvo.max_atacantes


func soltar(quem: Lutador) -> void:
	_donos.erase(quem)


func alvo_de(quem: Lutador) -> Lutador:
	var alvo: Variant = _donos.get(quem)
	return alvo if is_instance_valid(alvo) else null
