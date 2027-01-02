extends "res://testes/caso_de_partida.gd"
## As habilidades em camadas (`a_vista` na ficha da classe): o que a ficha pede existe, acaba sozinho e cabe nas malhas.


func _feitos() -> FeitosAVista:
	await abrir()
	var e := Efeitos.new()
	var camera := CameraJogo.new()
	camera.alvo = p.frade
	add_child(camera)
	e.camera = camera
	e.frade = p.frade
	add_child(e)
	return e._elementos.feitos


func teste_o_que_a_ficha_pede_existe() -> void:
	var vista: Dictionary = Classe.atual()["a_vista"]
	for nome: String in vista:
		if nome.begins_with("_"):
			continue
		if nome == "preparo":
			for e: String in vista[nome]:
				confere(FeitosAVista.MATERIA.has(vista[nome][e]), "preparo.%s: matéria que não há" % e)
			continue
		var r: Dictionary = vista[nome]
		confere(FeitosAVista.DURA.has(r["forma"]), "%s pede a forma %s, que não há" % [nome, r["forma"]])
		confere(FeitosAVista.MATERIA.has(r["materia"]) and FeitosAVista.MATERIA.has(r.get("lume", r["materia"])), "%s: matéria que não há" % nome)
		confere(Eventos.has_signal(nome), "%s não é um acontecimento do jogo" % nome)


func teste_todas_ao_mesmo_tempo_cabem_e_acabam() -> void:
	var f : FeitosAVista = await _feitos()
	var com := {"raio": 3.0, "em": Vector3(3, 0, 3), "rumo": Vector3.FORWARD, "puxa": 4.0, "todos": [Vector3(2, 0, 2), Vector3(-2, 0, 1)]}
	for nome: String in Classe.atual()["a_vista"]:
		if not nome.begins_with("_") and nome not in ["preparo", "estilhaco_saiu"]:
			f.soltar(nome, Vector3.ZERO, com)
	var pico := 0
	for q in 130:
		f.passo(1.0 / 60.0)
		var chao: Array[Array] = []
		var altas: Array[Array] = []
		f.pecas(chao, altas, f.get_parent().pedras, f.get_parent().lumes)
		pico = maxi(pico, chao.size() + altas.size())
	confere(pico > 20 and pico < ElementosAVista.CABEM, "peças no pico: %d" % pico)
	igual(f._vivos.size(), 0, "tudo se apaga sozinho")


func teste_classe_sem_ficha_tem_uma_roda_de_ferro() -> void:
	var f : FeitosAVista = await _feitos()
	f.calar()
	f.soltar("coisa_que_nao_ha", Vector3.ZERO, {"raio": 2.0})
	igual(f.quantos("roda"), 1, "quem fere em volta mostra a roda")
	f.soltar("coisa_que_nao_ha", Vector3.ZERO)
	igual(f._vivos.size(), 1, "sem raio não há o que mostrar")


## Herói, elite e chefe distinguem-se pela forma do aro, num sombreador só; a luz do herói é a da ficha da classe; fica por baixo dos avisos.
func teste_cada_aro_tem_a_sua_forma() -> void:
	var formas := {}
	var sombreadores := {}
	for par: Array in [[true, false], [false, false], [false, true]]:
		var a := AroDeQuem.criar(par[0], par[1])
		var m := a.material_override as ShaderMaterial
		formas[m.get_shader_parameter("forma")] = true
		sombreadores[m.shader] = true
		confere(m.render_priority < 4, "o aviso pinta-se por cima do aro")
		if par[0]:
			igual(m.get_shader_parameter("luz"), Estilo.luz(), "a luz da classe")
		a.free()
	igual([formas.size(), sombreadores.size()], [3, 1], "três formas, um programa")
