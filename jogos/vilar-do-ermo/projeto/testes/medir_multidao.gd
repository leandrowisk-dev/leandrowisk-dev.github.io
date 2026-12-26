extends Node3D
## Peso de uma multidão: Venâncio com kit 1 e 18 figuras (7 lacaios, 8 da vila, 3 corpos).
## Tempo de CPU por quadro do código e dos ossos, sem desenho:
##   godot --headless --path projeto res://testes/medir_multidao.tscn
## A diferença entre as linhas é o que custa cada parte. Vale a proporção: celular é mais lento.

const QUADROS := 1500

var _ritmo := RitmoDeAnimacao.new()


func _ready() -> void:
	RenderingServer.render_loop_enabled = false
	var camera := CameraJogo.new()
	camera.distancia = 13.0
	add_child(camera)
	camera.make_current()
	await _linha("cena vazia")
	add_child(_ritmo)
	var frade := Lutador.criar("venancio-cardo", Vector3.ZERO)
	add_child(frade)
	for encaixe: String in frade.ator.ficha["kits"]:
		frade.ator.equipar(encaixe, "1")
	camera.alvo = frade
	camera.saltar()
	_ritmo.foco = frade
	_ritmo.sempre = [frade.ator]
	_ritmo.ligado = false
	frade.set_physics_process(false)
	frade.ator.locomover(3.4)
	print("ossos: ", frade.ator.esqueleto.get_bone_count())
	await _linha("só o Venâncio")
	var todos: Array[Lutador] = []
	for i in 18:
		var slug: String = "lacaio-do-ermo" if i < 7 else ("estevao-gil" if i % 2 else "constanca-gil")
		var a := i * TAU / 9.0
		var l := Lutador.criar(slug, Vector3(cos(a), 0, sin(a)) * (2.2 if i < 7 else 5.0))
		add_child(l)
		l.set_physics_process(false)
		l.ator.locomover(3.0)
		todos.append(l)
	print("ossos: ", todos[0].ator.esqueleto.get_bone_count(), " ", todos[8].ator.esqueleto.get_bone_count())
	for i in range(15, 18):
		todos[i].ator.agir("death")
		todos[i].ator.tempo = 99.0
	await _linha("18 figuras, sem corte")
	_ritmo.ligado = true
	await _linha("18 figuras, com o ritmo")
	_ritmo.process_mode = Node.PROCESS_MODE_DISABLED
	await _linha("18 figuras, ossos parados")
	for l in todos:
		l.set_process(false)
	await _linha("18 paradas, sem Lutador._process")
	get_tree().quit()


func _linha(nome: String) -> void:
	for i in 30:
		await get_tree().process_frame
	var de := Time.get_ticks_usec()
	for i in QUADROS:
		await get_tree().process_frame
	print("MEDIDA %-28s %.3f ms por quadro" % [nome, (Time.get_ticks_usec() - de) / 1000.0 / QUADROS])
