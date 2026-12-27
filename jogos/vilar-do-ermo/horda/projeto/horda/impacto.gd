extends Node3D
## O golpe do jogo de hoje contra muitos: o que pausa, treme e custa quando a reação é por alvo, e quando é uma por golpe.
##   godot --headless --path projeto --fixed-fps 60 res://horda/impacto.tscn     (com tela, também conta desenhos)
## `junto` = todos no mesmo instante (estouro, varrida). `em fila` = um a cada 2 passos (bola que atravessa, onda que cresce).

var _efeitos := Efeitos.new()
var _camera := CameraJogo.new()
var _frade: Lutador
var _gente: Array[Lutador] = []


func _ready() -> void:
	_camera.enquadrar_pelas_regras()
	add_child(_camera)
	_frade = Lutador.criar("venancio-cardo", Vector3.ZERO)
	add_child(_frade)
	_camera.alvo = _frade
	_camera.saltar()
	_efeitos.camera = _camera
	_efeitos.frade = _frade
	add_child(_efeitos)
	for i in 20:
		var l := Lutador.criar("constanca-gil", Vector3(cos(i * 0.31), 0, sin(i * 0.31)) * (1.2 + 0.06 * i))
		add_child(l)
		l.set_physics_process(false)
		_gente.append(l)
	for i in 60:
		await get_tree().physics_frame
	var so := OS.get_cmdline_user_args().has("desenhos")  # com tela é lento: só o caso de 20 juntos
	for fila: int in ([0] if so else [0, 2]):
		for n: int in ([0, 20] if so else [0, 1, 5, 10, 20]):
			for por_golpe: bool in [false, true]:
				if n == 0 and (fila or por_golpe):
					continue
				await _caso(n, fila, por_golpe)
	get_tree().quit()


func _caso(n: int, fila: int, por_golpe: bool) -> void:
	_camera._tremor = 0.0
	_frade.ator.soltar()
	for i in 30:  # sai o clarão do caso de antes
		await get_tree().physics_frame
	_frade.ator.agir("attack", 1.0)
	var parado := 0
	var tremeu := 0.0
	var us := 0
	var pior := 0
	var feitos := 0
	var picos := 0
	for q in (24 if OS.get_cmdline_user_args().has("desenhos") else 150):
		await get_tree().physics_frame
		var t := Time.get_ticks_usec()
		if q >= 6 and feitos < n and (fila == 0 or (q - 6) % fila == 0):
			for k in (n if fila == 0 else 1):
				if not por_golpe or feitos == 0:
					_efeitos._golpe(_frade, _gente[feitos], 5)
				else:  # as faíscas dos outros vão num desenho só, com a multidão
					pass
				feitos += 1
		t = Time.get_ticks_usec() - t
		us += t
		pior = maxi(pior, t)
		parado += int(_frade.ator.tocador.speed_scale == 0.0 and _frade.ator.ocupado())
		tremeu += _camera._tremor / 60.0
		picos = maxi(picos, int(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)))
	print("IMPACTO " + JSON.stringify({"alvos": n, "chegam": "junto" if fila == 0 else "em fila", "reage": "uma vez por golpe" if por_golpe else "por alvo", "heroi_parado_ms": roundi(parado * 1000.0 / 60.0), "tremor": snappedf(tremeu * 1000.0, 0.1), "us": us, "pior_us": pior, "desenhos": picos}))
