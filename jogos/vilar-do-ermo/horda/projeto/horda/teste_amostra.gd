extends Node
## Joga a amostra com dedos de mentira: anda, bate, cai, recomeça, troca o teto.   godot --headless --path projeto --fixed-fps 30 res://horda/teste_amostra.tscn

var _falhas := 0
var _x: Node


func _certo(sim: bool, o_que: String) -> void:
	print(("ok      " if sim else "FALHOU  ") + o_que)
	_falhas += int(not sim)


func _dedo(qual: int, onde: Vector2, baixo: bool) -> void:
	var e := InputEventScreenTouch.new()
	e.index = qual
	e.position = onde
	e.pressed = baixo
	(_x.tela as TelaDaAmostra)._input(e)


func _arrastar(qual: int, onde: Vector2) -> void:
	var e := InputEventScreenDrag.new()
	e.index = qual
	e.position = onde
	(_x.tela as TelaDaAmostra)._input(e)


func _quadros(n: int) -> void:
	for i in n:
		await get_tree().process_frame


func _ready() -> void:
	_x = (load("res://horda/amostra.tscn") as PackedScene).instantiate()
	add_child(_x)
	await _quadros(5)
	var tela: TelaDaAmostra = _x.tela
	_certo(_x.automatico and int(_x.arg["n"]) == 40, "abre no automático, com 40")
	var de: Vector2 = _x.p
	_dedo(0, Vector2(150, 500), true)
	_arrastar(0, Vector2(150, 400))
	await _quadros(20)
	var andou: Vector2 = (_x.p as Vector2) - de
	_certo(andou.length() > 0.8 and andou.dot(Vector2(-1, -1)) > 0.0, "arrastar para cima anda para o alto da tela (%.1f m)" % andou.length())
	_dedo(1, tela._botao_do_golpe(), true)
	await _quadros(2)
	_certo(_x.heroi.acao == "attack" and _x._impactos == 0, "o dano não sai no toque")
	var bateu := false
	for i in 60:
		await _quadros(1)
		bateu = bateu or _x._impactos > 0
	_certo(bateu, "sai quando o gesto chega, com o outro dedo ainda a andar")
	_dedo(0, Vector2.ZERO, false)
	var antes: int = _x._areas.size()
	await _quadros(1)
	_dedo(1, Vector2.ZERO, false)
	_dedo(1, tela._botao_da_area(), true)
	_dedo(1, tela._botao_da_area(), false)
	await _quadros(70)
	_certo(_x._areas.size() == antes + 1, "um toque curto na área, a meio do golpe, ainda vale")
	var marcados := 0
	for i in _x.multidao.maximo:
		marcados += int(_x.multidao.marcas(i) != 0)
	_certo(marcados > 0, "e deixa o estado dele em quem apanhou (%d)" % marcados)
	_x._levou(0, 0, 9999)
	await _quadros(5)
	_certo(tela.caido, "sem vida, cai")
	_dedo(2, Vector2(600, 300), true)
	_certo(tela.caido, "o dedo que ainda batia não recomeça sem querer")
	OS.delay_msec(1000)
	_dedo(3, Vector2(600, 300), true)
	await _quadros(3)
	_certo(not tela.caido and float(_x.vida) > 100.0, "um toque recomeça com a vida cheia")
	await _quadros(5)
	_dedo(4, tela._escolha(3).get_center(), true)
	await _quadros(3)
	_certo(not _x.automatico and int(_x.arg["n"]) == 60 and _x.multidao.vivos > 50, "a escolha de 60 põe 60 (%d de pé)" % _x.multidao.vivos)
	_dedo(4, tela._escolha(0).get_center(), true)
	await _quadros(3)
	_x._ligada = false  # os quadros daqui não são de celular: finge-se um lento
	for i in 400:
		_x.ritmo_da_horda.quadro(50000, 40)
	_x._ligada = true
	_certo(int(_x.arg["n"]) == 40, "lento a meio da luta: o teto ainda não mexe")
	_x._entre_bandos()
	_certo(int(_x.arg["n"]) == 24, "chega a hora do bando: passa a 24")
	print("TESTES: %d falhas" % _falhas)
	get_tree().quit(int(_falhas > 0))
