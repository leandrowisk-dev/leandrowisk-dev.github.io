class_name Vez
extends RefCounted
## Quem pode atacar quem: poucos por vez (`Lutador.max_atacantes`), e os outros cercam.

var _donos: Dictionary = {}
## Filas à parte, de quem não ocupa lugar em volta do alvo (flecha, vara por cima dos outros): quem -> [fila, alvo].
## Quantos golpes avisados no chão podem vir juntos em cima do mesmo alvo.
var grandes := 99
## Contam no limite do alvo: quem ataca de longe entra no lugar de um dos outros, não por cima.
var _filas: Dictionary = {}
## Quantos cercam cada alvo neste passo.
var _contas: Dictionary = {}
var _contado_em := -1


## Listas [até quantos, quanto vale] de `horda.json`: a primeira linha em que `vivos` cabe.
static func por_vivos(lista: Array, vivos: int) -> int:
	for par: Array in lista:
		if vivos <= int(par[0]):
			return int(par[1])
	return int(lista[-1][1])


## Quantos atacam o herói ao mesmo tempo com tanta gente na luta.
static func no_heroi(vivos: int) -> int:
	return por_vivos(Dados.tabela("horda")["vez"]["no_heroi"], vivos)


func pedir(quem: Lutador, alvo: Lutador) -> bool:
	if _donos.get(quem) == alvo:
		return true
	if not livre(alvo, quem) or quem.golpe_grande and _grandes_em(alvo) >= grandes:
		return false
	_donos[quem] = alvo
	_contas.clear()
	return true


func _grandes_em(alvo: Lutador) -> int:
	var n := 0
	for c: Variant in _donos:
		if is_instance_valid(c) and _donos[c] == alvo and (c as Lutador).golpe_grande:
			n += 1
	return n


func livre(alvo: Lutador, sem_contar: Lutador = null) -> bool:
	return _em(alvo, sem_contar) < alvo.max_atacantes


## Todos os que esperam perguntam a cada passo: conta-se uma vez por passo, e outra só se alguém entrou ou saiu.
func _em(alvo: Lutador, sem_contar: Lutador) -> int:
	var agora := Engine.get_physics_frames()
	if agora != _contado_em:
		_contado_em = agora
		_contas.clear()
	if not _contas.has(alvo):
		_contas[alvo] = _contar(alvo)
	var n: int = _contas[alvo]
	if sem_contar != null:
		n -= int(_donos.get(sem_contar) == alvo) + int(_filas.has(sem_contar) and _filas[sem_contar][1] == alvo)
	return n


func _contar(alvo: Lutador) -> int:
	var n := 0
	for tabela: Dictionary in [_donos, _filas]:
		for c: Variant in tabela.keys():  # sem tipo: quem saiu da cena com a vez na mão ainda está aqui
			if not is_instance_valid(c):
				tabela.erase(c)
			elif (tabela[c] if is_same(tabela, _donos) else tabela[c][1]) == alvo:
				n += 1
	return n


## Um lugar numa fila à parte: `cabem` por vez em cada fila, e só se ainda cabe gente em cima do alvo.
func pedir_fila(fila: String, quem: Lutador, alvo: Lutador, cabem := 1) -> bool:
	var nela := 0
	for c: Variant in _filas.keys():
		if not is_instance_valid(c):
			_filas.erase(c)
		elif c != quem and _filas[c][0] == fila:
			nela += 1
	if nela >= cabem:
		return false
	if not livre(alvo, quem):
		return false
	_filas[quem] = [fila, alvo]
	_contas.clear()
	return true


func soltar(quem: Lutador) -> void:
	_donos.erase(quem)
	_filas.erase(quem)
	_contas.clear()


func alvo_de(quem: Lutador) -> Lutador:
	var alvo: Variant = _donos.get(quem)
	return alvo if is_instance_valid(alvo) else null
