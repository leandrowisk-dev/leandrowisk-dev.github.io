class_name Vez
extends RefCounted
## Quem pode atacar quem: poucos por vez (`Lutador.max_atacantes`), e os outros cercam.

var _donos: Dictionary = {}
## Filas à parte, de quem não ocupa lugar em volta do alvo (flecha, vara por cima dos outros): quem -> [fila, alvo].
## Contam no limite do alvo: quem ataca de longe entra no lugar de um dos outros, não por cima.
var _filas: Dictionary = {}


func pedir(quem: Lutador, alvo: Lutador) -> bool:
	if _donos.get(quem) == alvo:
		return true
	if not livre(alvo, quem):
		return false
	_donos[quem] = alvo
	return true


func livre(alvo: Lutador, sem_contar: Lutador = null) -> bool:
	return _em(alvo, sem_contar) < alvo.max_atacantes


func _em(alvo: Lutador, sem_contar: Lutador) -> int:
	var n := 0
	for tabela: Dictionary in [_donos, _filas]:
		for c: Variant in tabela.keys():  # sem tipo: quem saiu da cena com a vez na mão ainda está aqui
			if not is_instance_valid(c):
				tabela.erase(c)
			elif c != sem_contar and (tabela[c] if is_same(tabela, _donos) else tabela[c][1]) == alvo:
				n += 1
	return n


## Um lugar numa fila à parte: um por vez em cada fila, e só se ainda cabe gente em cima do alvo.
func pedir_fila(fila: String, quem: Lutador, alvo: Lutador) -> bool:
	for c: Variant in _filas.keys():
		if not is_instance_valid(c):
			_filas.erase(c)
		elif c != quem and _filas[c][0] == fila:
			return false
	if not livre(alvo, quem):
		return false
	_filas[quem] = [fila, alvo]
	return true


func soltar(quem: Lutador) -> void:
	_donos.erase(quem)
	_filas.erase(quem)


func alvo_de(quem: Lutador) -> Lutador:
	var alvo: Variant = _donos.get(quem)
	return alvo if is_instance_valid(alvo) else null
