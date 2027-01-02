extends Node
## Filma um golpe quadro a quadro no jogo inteiro, sempre com a mesma gente, o mesmo lugar e a mesma câmera (para antes e depois):
##   xvfb-run godot --path projeto --rendering-driver opengl3 --fixed-fps 60 res://testes/golpe_forte/filmar.tscn -- pasta=/tmp/a familia=pa_de_cova
## `lugar=longe` = gente a 4 a 7 m, para as armas que atiram; `lugar=encostado` = uma a 1,25 m, para o cabo; `golpes=4` = bate quatro vezes seguidas; `de=lacaio` ou `de=estilhaco`, `estalar`… = em vez
## da arma dele, três lacaios ou a habilidade. `antes=1` tira o `a_vista` da arma: fica a fita de sempre. `elemento=fogo`, `cheia=40` (quantos em volta), `em=casa|campo|x,avanco`,
## `corpos=3` = corpos no chão (o primeiro no meio deles); `arde=1` = já todos a arder; `mortos=4` = lacaios de pé; `solta=90` = pede outra vez a habilidade neste quadro; `jpg=1` = fotos leves; `cada=2` = uma foto em cada dois quadros;
## `quadros=50`, `salta=12` (não fotografa os primeiros), `pula=27-70` (nem estes), `ponta=1` (sem fotos: por
## onde anda a ponta da arma, para escolher os `sentidos`; corre com --headless), `perto=9` (metros da câmera), `avisos=1` (um golpe deles a avisar no chão). No fim diz onde o dano entrou e o peso do pior quadro.

const FAMILIA := "baculo"
var _com := {"familia": FAMILIA, "elemento": "", "cheia": "0", "quadros": "54", "em": "", "golpes": "1", "lugar": "perto", "de": "dele", "salta": "0", "pula": "0-0", "corpos": "0", "mortos": "0", "solta": "-1", "cada": "1"}
var _jogo: Node
var _passo := Callable()


func _ready() -> void:
	RenderingServer.render_loop_enabled = false
	Aquecimento.depressa = true
	seed(7)
	for a in OS.get_cmdline_user_args():
		_com[a.get_slice("=", 0)] = a.get_slice("=", 1)
	_jogo = (load("res://cenas/principal.tscn") as PackedScene).instantiate()
	add_child(_jogo)
	get_tree().current_scene = self
	await _esperar(20)
	(_jogo.get("hud") as Hud).inicio.hide()
	MundoCoberto.descobrir(get_viewport())
	_jogo.call("_comecar")
	var p: Jornada = _jogo.get("partida")
	var f := p.frade as Frade
	_jogo.call("dar_exercito", 0)
	_jogo.call("sem_encontros")
	_jogo.call("dar_niveis", 8)
	for id: String in Dados.tabela("armas"):
		if Dados.tabela("armas")[id] is Dictionary and _com.has("antes"):
			(Dados.tabela("armas")[id]["golpe"] as Dictionary).erase("a_vista")
	_jogo.call("dar_familia", "arma", _com["familia"], 30)
	if _com["elemento"] != "":
		p.heroi.equipado["arma"]["elemento"] = _com["elemento"]
		p.heroi.mudou.emit()
	if (_com["em"] as String).contains(","):
		_jogo.call("por_em", float(_com["em"].get_slice(",", 0)), float(_com["em"].get_slice(",", 1)))
	elif _com["em"] != "":
		_jogo.call("ir_para_lugar", _com["em"])
	for c: Campones in p.camponeses.duplicate():
		p.camponeses.erase(c)
		c.free()
	await _esperar(30)
	_por_gente(p, f)
	f.olhar_para(f.position + Vector3(0, 0, -3))
	if _com.has("perto"):
		_jogo.get("camera").set("distancia", float(_com["perto"]))
	_jogo.get("camera").call("saltar")
	for i in int(_com["corpos"]):
		var onde: Vector3 = [Vector3(0.1, 0, -2.7), Vector3(-2.3, 0, -0.9), Vector3(2.4, 0, -0.6), Vector3(-1.0, 0, 2.3), Vector3(1.9, 0, 2.0)][i % 5]
		p.meu.contas_maximas = 0  # senão erguem-se sozinhos antes da hora
		(_jogo.call("_boneco", "restolha", f.position + onde) as Campones).apanhar(9999, null)
	if int(_com["mortos"]) > 0:
		_jogo.call("dar_exercito", int(_com["mortos"]))
		await _esperar(100)
	await _esperar(45)
	if _com.has("arde"):
		_jogo.call("por_estados", "queimadura", "queimadura")
	if _com.has("avisos"):
		p.camponeses[3].agir("attack", 0.35)
		Eventos.golpe_anunciado.emit(p.camponeses[3], 2.4, 0.5, 1.0)
	var dano := [-1]
	var pico := [0, 0]
	var q := [0]  # numa lista: a função de baixo lê o de agora
	Eventos.golpe_acertou.connect(func(quem: Node3D, _a: Node3D, _d: int) -> void:
		if quem == f and dano[0] < 0:
			dano[0] = q[0])
	if _com["de"] == "lacaio":
		_jogo.call("dar_exercito", 3)
		await _esperar(100)
	elif _com["de"] != "dele":
		_jogo.call("levar", [_com["de"]], [])
		if int(_com["corpos"]) > 0:
			p.meu.contas_maximas = 0
			await _esperar(90)
			p.meu.contas_maximas = 8
		f.pedir(_com["de"])
	else:
		f.pedir("atacar")
	process_priority = 1000  # a foto é depois de todos terem posto o que é deste quadro
	_passo = func() -> void:
		if q[0] == int(_com["solta"]):
			_jogo.call("repor_tudo")
			f.pedir(_com["de"])
		if int(_com["golpes"]) > 1 and q[0] % 6 == 0 and q[0] < int(_com["quadros"]) - 40:
			f.pedir("atacar")
		if _com.has("ponta"):
			var em := f.to_local(f.ponto("cajado"))
			if f.ator.acao == "attack":
				print("PONTA %s %d falta %.3f: %4.0f graus, a %.2f m, alto %.2f" % [f.ator.gesto, q[0], f.ator.falta_para_o_impacto(), rad_to_deg(atan2(em.x, em.z)), Vector2(em.x, em.z).length(), em.y])
			q[0] += 1
			return
		if q[0] % int(_com["cada"]) != 0 or q[0] < int(_com["salta"]) or q[0] >= int(_com["pula"].get_slice("-", 0)) and q[0] < int(_com["pula"].get_slice("-", 1)):
			q[0] += 1
			return
		RenderingServer.force_draw()
		pico[0] = maxi(pico[0], RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME))
		pico[1] = maxi(pico[1], RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME))
		var foto := get_viewport().get_texture().get_image()
		if _com.has("jpg"):
			foto.save_jpg("%s/%03d.jpg" % [_com["pasta"], q[0]], 0.93)
		else:
			foto.save_png("%s/%03d.png" % [_com["pasta"], q[0]])
		q[0] += 1
	while q[0] < int(_com["quadros"]):
		await get_tree().process_frame
	_passo = Callable()
	print("FILMADO dano no quadro %d; pico %d desenhos, %d triângulos; vivos %d" % [dano[0], pico[0], pico[1], p.camponeses.size()])
	Som.calar()
	get_tree().quit()


func _process(_d: float) -> void:
	if _passo.is_valid():
		_passo.call()


## Seis ao alcance, dois logo fora dele, e o resto em volta, mais longe. Ninguém se mexe.
func _por_gente(p: Jornada, f: Frade) -> void:
	var lugares: Array[Vector2] = [Vector2(-88, 1.9), Vector2(-48, 2.3), Vector2(-12, 1.6), Vector2(22, 2.35), Vector2(58, 1.7), Vector2(96, 2.2), Vector2(-28, 3.3), Vector2(40, 3.5)]
	if _com["lugar"] == "encostado":
		lugares[2].y = 1.25
	if _com["lugar"] == "longe":
		lugares = [Vector2(0, 4.0), Vector2(-16, 4.9), Vector2(17, 4.7), Vector2(3, 5.6), Vector2(-34, 4.4), Vector2(38, 5.4), Vector2(-20, 6.6), Vector2(20, 6.9)]
	for i in maxi(int(_com["cheia"]) - lugares.size(), 0):
		lugares.append(Vector2(-170.0 + 340.0 * fposmod(i * 0.618, 1.0), 3.1 + 3.4 * fposmod(i * 0.37, 1.0)))
	for i in lugares.size():
		var a := deg_to_rad(lugares[i].x)
		var c := _jogo.call("_boneco", ["ajudante", "vizinha", "restolha", "cepo"][i % 4], f.position + Vector3(sin(a), 0, -cos(a)) * lugares[i].y) as Campones
		c.vida_maxima = 900
		c.vida = 900
		c.olhar_para(f.position)


func _esperar(n: int) -> void:
	for i in n:
		await get_tree().process_frame
