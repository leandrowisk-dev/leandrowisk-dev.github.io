extends Node
## Jogador automático: segue um roteiro JSON (res://testes/roteiros/) apertando botões,
## tirando fotos e anotando o peso de cada cena. Só acorda com `-- --robo=<roteiro> --saida=<pasta>`.
##
## Passos do roteiro, com t em segundos de jogo:
##   {"t": 1.0, "apertar": "direita", "por": 1.5}
##   {"t": 1.0, "arrastar": [0.2, 0.6, 0.3, 0.6], "por": 1}  (dedo na tela: de x,y até x,y, de 0 a 1)
##   {"t": 1.0, "tocar": "Atacar"}                           (toca no botão visível com esse texto)
##   {"t": 2.0, "chamar": "trocar_personagem", "com": [1]}   (método da cena principal)
##   {"t": 3.0, "conferir": "vivos", "igual": 2}             (método ou variável da cena principal)
##   {"t": 4.0, "foto": "luta"}
##   {"t": 5.0, "fim": true}

var _passos: Array = []
var _soltar: Array = []
var _saida := ""
var _relogio := 0.0
var _relatorio := {"fotos": [], "falhas": [], "pico": {"desenhos": 0, "triangulos": 0, "nos": 0}}


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	set_process(false)
	var roteiro := ""
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--robo="):
			roteiro = arg.trim_prefix("--robo=")
		elif arg.begins_with("--saida="):
			_saida = arg.trim_prefix("--saida=")
	if roteiro == "":
		return
	seed(7)
	var lido: Variant = JSON.parse_string(
		FileAccess.get_file_as_string("res://testes/roteiros/%s.json" % roteiro))
	if not lido is Array:
		_relatorio["falhas"].append("roteiro inválido: %s" % roteiro)
		_encerrar()
		return
	_passos = lido
	# aqui o desenho é feito pelo processador: só desenha nos quadros de foto
	RenderingServer.render_loop_enabled = false
	set_process(true)


func _process(delta: float) -> void:
	_relogio += delta
	for s: Dictionary in _soltar.duplicate():
		if _relogio >= s["t"]:
			if s.has("dedo"):
				_dedo(false, s["dedo"])
			else:
				Input.action_release(s["acao"])
			_soltar.erase(s)
	while not _passos.is_empty() and _relogio >= float(_passos[0]["t"]):
		var passo: Dictionary = _passos.pop_front()
		if passo.has("fim"):
			_encerrar()
			return
		_executar(passo)
	if _passos.is_empty():
		_relatorio["falhas"].append("o roteiro acabou sem o passo fim")
		_encerrar()


func _executar(passo: Dictionary) -> void:
	var cena := get_tree().current_scene
	if passo.has("apertar"):
		Input.action_press(passo["apertar"])
		_soltar.append({"acao": passo["apertar"], "t": _relogio + float(passo.get("por", 0.1))})
	elif passo.has("arrastar"):
		var tela := get_viewport().get_visible_rect().size
		var p: Array = passo["arrastar"]
		var de := Vector2(p[0], p[1]) * tela
		var ate := Vector2(p[2], p[3]) * tela
		_dedo(true, de)
		var arrasto := InputEventScreenDrag.new()
		arrasto.position = ate
		arrasto.relative = ate - de
		get_viewport().push_input(arrasto, true)
		_soltar.append({"dedo": ate, "t": _relogio + float(passo.get("por", 0.5))})
	elif passo.has("tocar"):
		for botao: Button in cena.find_children("*", "Button", true, false):
			if botao.text == passo["tocar"] and botao.is_visible_in_tree():
				_clique(botao.get_global_rect().get_center())
				return
		_relatorio["falhas"].append("t=%s: não há botão visível '%s'" % [passo["t"], passo["tocar"]])
	elif passo.has("chamar"):
		if cena.has_method(passo["chamar"]):
			cena.callv(passo["chamar"], passo.get("com", []))
		else:
			_relatorio["falhas"].append("t=%s: a cena não tem %s()" % [passo["t"], passo["chamar"]])
	elif passo.has("conferir"):
		var nome: String = passo["conferir"]
		var valor: Variant = cena.call(nome) if cena.has_method(nome) else cena.get(nome)
		if valor != passo["igual"]:
			_relatorio["falhas"].append("t=%s: %s é %s, esperado %s" % [passo["t"], nome, valor, passo["igual"]])
	elif passo.has("foto"):
		_fotografar(passo["foto"])


func _dedo(pressionado: bool, onde: Vector2) -> void:
	var toque := InputEventScreenTouch.new()
	toque.pressed = pressionado
	toque.position = onde
	get_viewport().push_input(toque, true)


## Os botões da Godot ouvem o clique que ela mesma cria a partir do dedo.
func _clique(onde: Vector2) -> void:
	for apertado: bool in [true, false]:
		var clique := InputEventMouseButton.new()
		clique.button_index = MOUSE_BUTTON_LEFT
		clique.pressed = apertado
		clique.position = onde
		clique.global_position = onde
		get_viewport().push_input(clique, true)


func _fotografar(nome: String) -> void:
	if DisplayServer.get_name() == "headless":
		return
	RenderingServer.force_draw(false)
	var pico: Dictionary = _relatorio["pico"]
	pico["desenhos"] = maxi(pico["desenhos"], int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)))
	pico["triangulos"] = maxi(pico["triangulos"], int(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)))
	pico["nos"] = maxi(pico["nos"], int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT)))
	get_viewport().get_texture().get_image().save_png(_saida.path_join(nome + ".png"))
	_relatorio["fotos"].append(nome + ".png")


func _encerrar() -> void:
	set_process(false)
	Som.calar()
	await get_tree().process_frame
	await get_tree().process_frame
	OS.delay_msec(100)
	var arq := FileAccess.open(_saida.path_join("robo.json"), FileAccess.WRITE)
	arq.store_string(JSON.stringify(_relatorio, "  "))
	arq.close()
	get_tree().quit(1 if _relatorio["falhas"].size() else 0)
