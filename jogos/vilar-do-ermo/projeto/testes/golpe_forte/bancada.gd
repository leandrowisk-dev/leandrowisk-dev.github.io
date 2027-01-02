extends Node3D
## Bancada dos efeitos: chão meio claro e meio escuro, bonecos de pau e a câmera do jogo, sem abrir o jogo. Serve para acertar uma forma
## depressa; a prova é sempre o `filmar.tscn`.
##   xvfb-run godot --path projeto --rendering-driver opengl3 --fixed-fps 60 res://testes/golpe_forte/bancada.tscn -- pasta=/tmp/a que=estalar quadros=60 cada=6
## `que` = estilhaco, corrente, estalar, erguer, cova, cortejo, avancar, pisao, ossario, pa, varinha, forte, sopro, apagar, vela, tiro_da_vela, vela_apaga, trevas, estoura, pira.

var _com := {"que": "estalar", "quadros": "60", "cada": "6", "perto": "14"}
var _e := ElementosAVista.new()
var _q := 0
var _voa: Node3D


func _ready() -> void:
	RenderingServer.render_loop_enabled = false
	seed(3)
	for a in OS.get_cmdline_user_args():
		_com[a.get_slice("=", 0)] = a.get_slice("=", 1)
	add_child(Ceu.new())
	for i in 2:
		_bloco(PlaneMesh.new(), Vector3(-20 + 40 * i, 0, 0), Color(0.42, 0.40, 0.40) if i == 0 else Color(0.13, 0.105, 0.08), Vector3(20, 1, 20))
	for onde: Vector3 in [Vector3(-1.6, 0, -1.2), Vector3(1.4, 0, -1.9), Vector3(-0.2, 0, -3.1), Vector3(2.3, 0, 0.6), Vector3(-2.4, 0, 0.9)]:
		var c := CapsuleMesh.new()
		c.radius = 0.28
		c.height = 1.7
		_bloco(c, onde + Vector3(0, 0.85, 0), Color(0.5, 0.33, 0.24), Vector3.ONE)
	add_child(_e)
	var alvo := Node3D.new()
	add_child(alvo)
	var camera := CameraJogo.new()
	camera.enquadrar_pelas_regras()
	camera.distancia = float(_com["perto"])
	camera.alvo = alvo
	add_child(camera)
	camera.make_current()
	camera.saltar()
	process_priority = 1000


func _bloco(malha: Mesh, onde: Vector3, cor: Color, escala: Vector3) -> void:
	var no := MeshInstance3D.new()
	no.mesh = malha
	var m := StandardMaterial3D.new()
	m.albedo_color = cor
	no.material_override = m
	no.position = onde
	no.scale = escala
	add_child(no)


func _soltar() -> void:
	match _com["que"]:
		"estalar": Eventos.lacaio_estourou.emit(Vector3(0, 0, -1.2), 2.5)
		"ossario": _e.feitos.soltar("besta_ergueu", Vector3(0, 0, -0.6), {"raio": 2.4})
		"pisao": Eventos.besta_pisou.emit(Vector3(0, 0, -1.2), 3.0, Vector3.ZERO, 1)
		"erguer": Eventos.lacaio_erguido.emit(Vector3(0, 0, -0.6))
		"cova": Eventos.cova_puxou.emit(Vector3(0, 0, -1.0), 4.0)
		"cortejo": Eventos.cortejo_erguido.emit(Vector3.ZERO, 7.0)
		"avancar": _e.feitos.soltar("exercito_avancou", Vector3(-3, 0, 2), {"em": Vector3(1.6, 0, -2)})
		"corrente":
			for p: Array in [[Vector3(-3, 1.3, 1.6), Vector3(-1.6, 1, -1.2)], [Vector3(-1.6, 1, -1.2), Vector3(1.4, 1, -1.9)], [Vector3(1.4, 1, -1.9), Vector3(2.3, 1, 0.6)]]:
				Eventos.corrente_saltou.emit(p[0], p[1])
		"pa": _e.pancadas.soltar("pancada", Vector3(0, 0, -0.6), {"raio": 1.4, "cor": 5.0, "luz": Color("ffdcae"), "clarao": 0.3})
		"sopro": Eventos.sopro_saiu.emit(_quem(), 5.0, 0.7, "frio")
		"vela": Eventos.vela_cravada.emit(VelaPosta.nova(Vector3(0, 0, -0.6), {"dura_s": 8.0, "a_cada_s": 1.0, "elemento": "fogo"}))
		"tiro_da_vela": Eventos.vela_atirou.emit(Vector3(-1.8, 0, 1.6), Vector3(1.4, 0, -1.9), "fogo")
		"apagar": Eventos.chamas_apagadas.emit([Vector3(-1.6, 0, -1.2), Vector3(1.4, 0, -1.9), Vector3(-0.2, 0, -3.1), Vector3(2.3, 0, 0.6), Vector3(-2.4, 0, 0.9)] as Array[Vector3], Vector3(0, 0, 1))
		"trevas": Eventos.trevas_estrondo.emit(Vector3(0, 0, 0.5), 6.0)
		"vela_apaga": Eventos.vela_apagou.emit(Vector3.ZERO, 3, 3.5)
		"estoura": _e.pancadas.soltar("estoura", Vector3(0, 0.8, -1), {"raio": 2.0, "cor": 2.0})
		"pira": _e.pancadas.soltar("rebenta", Vector3(0, 0.6, -1), {"raio": 2.5, "cor": 0.0})
		"estilhaco": _voar(LaminaFria.desenho("lasca", 2.0))
		"varinha": _voar(LaminaFria.desenho("tiro", 2.0))
		"forte": _voar(LaminaFria.desenho("tiro_forte", 2.0))


func _quem() -> Node3D:
	var no := Node3D.new()
	add_child(no)
	no.position = Vector3(-1, 0, 2)
	no.rotation.y = atan2(0.35, -1.0)
	return no


func _voar(no: Node3D) -> void:
	_voa = no
	add_child(no)
	no.position = Vector3(-3.4, 1, 1.4)
	no.rotation.y = atan2(0.9, -0.42)
	if _com["que"] == "estilhaco":
		Eventos.estilhaco_saiu.emit(no)


func _process(delta: float) -> void:
	if _q == 4:
		_soltar()
	if _voa:
		_voa.position += _voa.basis.z.normalized() * 16.0 * delta
		if _voa.position.x > 1.3 and _voa.visible:
			Eventos.estilhaco_pegou.emit(_voa.position, _voa.basis.z)
			_voa.free()
			_voa = null
	if _q >= 4 and (_q - 4) % int(_com["cada"]) == 0:
		RenderingServer.force_draw()
		get_viewport().get_texture().get_image().save_jpg("%s/%03d.jpg" % [_com["pasta"], _q - 4], 0.93)
	_q += 1
	if _q >= int(_com["quadros"]) + 4:
		print("BANCADA %s: %d peças, %d pedras" % [_com["que"], _e.multimesh.visible_instance_count, _e.pedras.quantos()])
		get_tree().quit()
