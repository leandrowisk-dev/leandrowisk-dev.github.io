extends Node
## Jogador automático: segue um roteiro JSON (res://testes/roteiros/) apertando botões,
## tirando fotos e anotando o peso de cada cena. Só acorda com `-- --robo=<roteiro> --saida=<pasta>`.
##
## Passos do roteiro, com t em segundos de jogo:
##   {"t": 1.0, "apertar": "direita", "por": 1.5}
##   {"t": 1.0, "arrastar": [0.2, 0.6, 0.3, 0.6], "por": 1}  (dedo na tela: de x,y até x,y, de 0 a 1)
##   {"t": 1.0, "tocar": "Atacar"}                           (toca no botão visível com esse texto)
##   {"t": 1.0, "segurar": "Corpo", "por": 0.5}              (encosta e fica)
##   {"t": 2.0, "chamar": "trocar_personagem", "com": [1]}   (método da cena principal)
##   {"t": 3.0, "conferir": "vivos", "igual": 2}             (método ou variável da cena principal)
##   {"t": 3.0, "conferir": "opcao", "com": ["musica"], "igual": 0.6}
##   {"t": 4.0, "foto": "luta"}
##   {"t": 5.0, "fim": true}
##   {"carregando": true}                                    (em qualquer lugar do roteiro: a tela de carregamento anda no ritmo de verdade)
##   {"cena": "cenas/mundo"}                                 (troca para res://cenas/mundo.tscn)
##   {"piloto": "misturar", "esquiva": 0.8}                  (joga sozinho, com o dedo na tela)
##   {"piloto": "misturar", "escolhas": {"comportas": [0, 2, 1]}}   (variáveis do piloto: o que ele prefere)
##
## Um passo também pode esperar: "espera" = segundos depois do passo anterior;
## "quando" + "igual" = até o método da cena devolver aquilo, por no máximo "ate" segundos (60).

var _passos: Array = []
var _soltar: Array = []
var _saida := ""
var _relogio := 0.0
var _anterior := 0.0
var _dedo_andar := Vector2.INF
var _piloto: Node
var _ataque := Vector2.INF
var _toques := 0
## A cena que já teve um quadro desenhado.
var _desenhada := 0
var _relatorio := {"fotos": [], "por_foto": {}, "falhas": [], "pico": {"desenhos": 0, "triangulos": 0, "nos": 0}}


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
	# a tela de carregamento só é andada quadro a quadro no roteiro que a fotografa
	Aquecimento.depressa = not _passos.any(func(p: Dictionary) -> bool: return p.has("carregando"))
	# aqui o desenho é feito pelo processador: só desenha nos quadros de foto
	RenderingServer.render_loop_enabled = false
	set_process(true)


func _process(delta: float) -> void:
	_relogio += delta
	_conferir_aquecimento()  # todo quadro: há clarão que dura menos de um décimo de segundo
	for s: Dictionary in _soltar.duplicate():
		if _relogio >= s["t"]:
			if s.has("dedo"):
				_dedo(false, s["dedo"], s.get("indice", 0))
			else:
				Input.action_release(s["acao"])
			_soltar.erase(s)
	while not _passos.is_empty() and _chegou_a_hora(_passos[0]):
		var passo: Dictionary = _passos.pop_front()
		_anterior = _relogio
		if passo.has("fim"):
			_encerrar()
			return
		_executar(passo)
	if _passos.is_empty():
		_relatorio["falhas"].append("o roteiro acabou sem o passo fim")
		_encerrar()


## Nada pode aparecer no jogo sem ter passado pela tela de carregamento: seria uma travada na primeira vez.
func _conferir_aquecimento() -> void:
	var cena := get_tree().current_scene
	if cena and cena.has_method("sem_aquecer"):
		for falta: String in cena.call("sem_aquecer"):
			var frase := "fora do aquecimento: " + falta
			if frase not in _relatorio["falhas"]:
				_relatorio["falhas"].append(frase)


func _chegou_a_hora(passo: Dictionary) -> bool:
	if _relogio < float(passo.get("t", 0.0)) or _relogio < _anterior + float(passo.get("espera", 0.0)):
		return false
	if not passo.has("quando") or _ler(passo["quando"]) == passo["igual"]:
		return true
	if _relogio < _anterior + float(passo.get("ate", 60.0)):
		return false
	_relatorio["falhas"].append("%s não virou %s em %s s (é %s)" % [passo["quando"], passo["igual"], passo.get("ate", 60.0), _ler(passo["quando"])])
	return true


func _ler(nome: String, com := []) -> Variant:
	var cena := get_tree().current_scene
	return cena.callv(nome, com) if cena.has_method(nome) else cena.get(nome)


func _executar(passo: Dictionary) -> void:
	var cena := get_tree().current_scene
	if passo.has("apertar"):
		Input.action_press(passo["apertar"])
		_soltar.append({"acao": passo["apertar"], "t": _relogio + float(passo.get("por", 0.1))})
	elif passo.has("arrastar"):
		var tela := get_viewport().get_visible_rect().size
		var p: Array = passo["arrastar"]
		var ate := Vector2(p[2], p[3]) * tela
		_dedo(true, Vector2(p[0], p[1]) * tela)
		_mover_dedo(ate)
		_soltar.append({"dedo": ate, "t": _relogio + float(passo.get("por", 0.5))})
	elif passo.has("tocar"):
		if not _tocar_botao(passo["tocar"]):
			_relatorio["falhas"].append("t=%.1f: não há botão visível '%s'" % [_relogio, passo["tocar"]])
	elif passo.has("segurar"):
		if not _tocar_botao(passo["segurar"], float(passo.get("por", 0.5))):
			_relatorio["falhas"].append("t=%.1f: não há botão visível '%s'" % [_relogio, passo["segurar"]])
	elif passo.has("cena"):
		RenderingServer.force_draw(false)  # cena trocada sem nunca ter sido desenhada deixa textura presa
		get_tree().paused = false
		get_tree().change_scene_to_file("res://%s.tscn" % passo["cena"])
	elif passo.has("piloto"):
		_ligar_piloto(cena, passo)
	elif passo.has("chamar"):
		if cena.has_method(passo["chamar"]):
			cena.callv(passo["chamar"], passo.get("com", []))
		else:
			_relatorio["falhas"].append("t=%.1f: a cena não tem %s()" % [_relogio, passo["chamar"]])
	elif passo.has("conferir"):
		var nome: String = passo["conferir"]
		var valor: Variant = _ler(nome, passo.get("com", []))
		if valor != passo["igual"]:
			_relatorio["falhas"].append("t=%.1f: %s é %s, esperado %s" % [_relogio, nome, valor, passo["igual"]])
	elif passo.has("foto"):
		_fotografar(passo["foto"])


## O dedo entra pelo mesmo caminho do aparelho (Input), em pixels da janela. Assim valem as regras
## de verdade: só o primeiro dedo vira clique de mouse, e a escala da tela conta.
func _dedo(pressionado: bool, onde: Vector2, indice := 0) -> void:
	var toque := InputEventScreenTouch.new()
	toque.index = indice
	toque.pressed = pressionado
	toque.position = get_viewport().get_final_transform() * onde
	Input.parse_input_event(toque)
	if indice == 0:
		_dedo_andar = onde if pressionado else Vector2.INF


func _mover_dedo(onde: Vector2) -> void:
	var arrasto := InputEventScreenDrag.new()
	arrasto.position = get_viewport().get_final_transform() * onde
	arrasto.relative = arrasto.position - get_viewport().get_final_transform() * _dedo_andar
	Input.parse_input_event(arrasto)
	_dedo_andar = onde


func _tocar_botao(texto: String, por := 0.08) -> bool:
	for botao: Button in get_tree().current_scene.find_children("*", "Button", true, false):
		if (botao.text == texto or botao.name == texto) and botao.is_visible_in_tree():
			var onde := botao.get_global_transform_with_canvas() * (botao.size / 2.0)
			_toques += 1
			var indice := 1 + _toques % 4 if _dedo_andar != Vector2.INF else 0
			_dedo(true, onde, indice)
			if indice == 0:
				_dedo_andar = Vector2.INF
			_soltar.append({"dedo": onde, "indice": indice, "t": _relogio + por})
			return true
	return false


## Piloto de testes no comando, mas com o dedo: direcional na esquerda e botões na direita.
func _ligar_piloto(cena: Node, passo: Dictionary) -> void:
	if _piloto:
		_piloto.queue_free()
		_piloto = null
		_segurar_ataque(false)
	if passo["piloto"] == "":
		_andar(Vector3.ZERO)
		return
	_piloto = (load("res://testes/piloto_mundo.gd") as GDScript).new()
	_piloto.set("cuida_de_si", false)
	_piloto.set("mover", _andar)
	# o piloto fala em ações; a tela tem botões (o Corpo vale por dois)
	_piloto.set("apertar", func(acao: String) -> void:
		if acao == "erguer":
			_tocar_botao("Corpo")
		elif acao == "colher":
			_tocar_botao("Corpo", 0.45)
		else:
			_tocar_botao({"avancar": "Avançar", "usar": "Uso", "cova_antiga": "Cova"}.get(acao, acao.capitalize())))
	_piloto.set("segurar", _segurar_ataque)
	add_child(_piloto)
	_piloto.call("preparar", cena.get("partida"), passo["piloto"], int(passo.get("semente", 7)), float(passo.get("esquiva", 0.8)), float(passo.get("vagar", 1.0)))
	for qual: String in passo.get("escolhas", {}):
		_piloto.set(qual, (passo["escolhas"][qual] as Array).duplicate() if passo["escolhas"][qual] is Array else passo["escolhas"][qual])


## Dedo que fica em Atacar enquanto o piloto quiser.
func _segurar_ataque(sim: bool) -> void:
	if sim == (_ataque != Vector2.INF):
		return
	if not sim:
		_dedo(false, _ataque, 9)
		_ataque = Vector2.INF
		return
	var botao := get_tree().current_scene.find_children("Atacar", "Button", true, false)[0] as Button
	if botao.is_visible_in_tree():
		_ataque = botao.get_global_transform_with_canvas() * (botao.size / 2.0)
		_dedo(true, _ataque, 9)


func _andar(direcao: Vector3) -> void:
	if direcao == Vector3.ZERO:
		if _dedo_andar != Vector2.INF:
			_dedo(false, _dedo_andar)
		return
	var centro := get_viewport().get_visible_rect().size * Vector2(0.17, 0.72)
	var volta := (get_viewport().get_camera_3d() as CameraJogo).volta
	var d := direcao.rotated(Vector3.UP, -deg_to_rad(volta))
	if _dedo_andar == Vector2.INF:
		_dedo(true, centro)
	var ponto := centro + Vector2(d.x, d.z) * Direcional.RAIO
	if ponto.distance_to(_dedo_andar) > 1.0:
		_mover_dedo(ponto)


func _fotografar(nome: String) -> void:
	if DisplayServer.get_name() == "headless":
		return
	var cena := get_tree().current_scene.get_instance_id()
	if cena != _desenhada:
		_desenhada = cena
		RenderingServer.force_draw(false)  # cena nova (ou reaberta) desenha a folha dos botões, uma vez só: não conta
	RenderingServer.force_draw(false)
	var pico: Dictionary = _relatorio["pico"]
	pico["desenhos"] = maxi(pico["desenhos"], int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)))
	pico["triangulos"] = maxi(pico["triangulos"], int(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)))
	pico["nos"] = maxi(pico["nos"], int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT)))
	_relatorio["por_foto"][nome] = int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))
	get_viewport().get_texture().get_image().save_png(_saida.path_join(nome + ".png"))
	_relatorio["fotos"].append(nome + ".png")


func _encerrar() -> void:
	set_process(false)
	# parado: um golpe dado nestes quadros começaria outro som, e som tocando na saída vira falso alarme
	get_tree().paused = true
	Som.calar()
	await get_tree().process_frame
	await get_tree().process_frame
	OS.delay_msec(100)
	var arq := FileAccess.open(_saida.path_join("robo.json"), FileAccess.WRITE)
	arq.store_string(JSON.stringify(_relatorio, "  "))
	arq.close()
	get_tree().quit(1 if _relatorio["falhas"].size() else 0)
