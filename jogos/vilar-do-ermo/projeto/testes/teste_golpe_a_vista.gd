extends "res://testes/caso_de_partida.gd"
## O golpe que varre (`golpes_a_vista.json`): o que se vê cobre o que fere, no quadro em que fere, e com qualquer arma e elemento.

const FOICE := "res://testes/golpe_forte/foice.json"


## O golpe da Pá, com o aspecto da Foice: o modelo e a ação dela ainda não estão no jogo.
func _golpe(mais := {}) -> Dictionary:
	var g: Dictionary = (p.frade as Frade).golpe_de_agora.duplicate(true)
	g["a_vista"] = Dados._ler(FOICE)["tipo"]["gadanha"]["golpe"]["a_vista"]
	return g.merged(mais, true)


func teste_as_formas_e_as_cores_existem() -> void:
	var t := Dados.tabela(ArcoDoGolpe.TABELA)
	var armas: Dictionary = Dados.tabela("armas").merged(Dados._ler(FOICE)["tipo"])
	var vistas := 0
	for id: String in armas:
		if not armas[id] is Dictionary:
			continue
		for g: Dictionary in [armas[id]["golpe"], armas[id]["golpe"].get("cabo", {})]:
			if g.is_empty():
				continue
			vistas += 1
			confere(g.has("a_vista"), "%s não diz como se vê" % id)
			var v: Dictionary = g.get("a_vista", {})
			confere(t["tintas"].has(v.get("tinta")), "%s pede a tinta %s, que não há" % [id, v])
			if g.has("tiro"):
				confere(t["tiros"].has(v["forma"]) and not ArcoDoGolpe.pede(g), "%s atira: a forma dele é de `tiros`" % id)
				continue
			confere(t["formas"].has(v["forma"]) and ArcoDoGolpe.pede(g), "%s pede %s, que não há" % [id, v])
			for gesto: String in g["gestos"]["anims"]:
				confere(v["sentidos"].has(gesto), "%s: falta o sentido de %s" % [id, gesto])
	igual(vistas, 6, "golpes com aspecto: quatro armas, o cabo e a Foice")
	for e: String in Dados.tabela("elementos")["elementos"]:
		confere(t["tintas"].has(e), "sem cor para o elemento %s" % e)
	for cor: String in t["tintas"]:
		for nome: String in ["corpo", "fio", "risco", "luz"]:
			confere(Color.html_is_valid(t["tintas"][cor][nome]), "%s.%s não é cor" % [cor, nome])
		confere(Color(String(t["tintas"][cor]["corpo"])).get_luminance() < 0.1, "%s: o corpo do rastro tem de ser escuro" % cor)


func teste_cobre_o_que_fere_e_bate_no_quadro_do_dano() -> void:
	await abrir()
	var f := p.frade as Frade
	f.comando.heroi.guardar(Itens.feita("arma", 20, "pa_de_cova", "magico"))
	f.comando.heroi.vestir(f.comando.heroi.bolsa.size() - 1)
	await passos(5)
	for caso: Array in [[2.6, -0.342, ""], [2.4, 0.5, "fogo"]]:
		var arco := ArcoDoGolpe.new()
		add_child(arco)
		var quando := [-1, -2, -3]
		var dano := func(_a: String) -> void: quando[0] = Engine.get_process_frames()
		f.ator.impacto.connect(dano)
		arco.bateu.connect(func(_a: ArcoDoGolpe) -> void: quando[1] = Engine.get_process_frames())
		arco.comecou.connect(func(_q: Lutador) -> void: quando[2] = Engine.get_process_frames())
		confere(await ate(func() -> bool: return f._entre_golpes <= 0.0 and not f.ator.ocupado(), 3.0), "pronto")
		f.pedir("atacar")
		arco.seguir(f, _golpe({"alcance": caso[0], "cone": caso[1]}), caso[2])
		var cabeca := 0.0
		for i in 60:
			await get_tree().process_frame
			cabeca = maxf(cabeca, arco._cabeca)
		f.ator.impacto.disconnect(dano)
		igual(quando[1], quando[0], "o quadro em que o chão salta, e o do dano")
		confere(quando[1] - quando[2] in [8, 9, 10], "a lâmina (e o som do ar) começa %d quadros antes do acerto; são 9" % (quando[1] - quando[2]))
		igual(cabeca, 1.0, "até onde a lâmina se vê passar")
		for parte: float in [0.0, 0.5, 1.0]:
			var d := arco.no_chao(parte, 1.0) - arco.global_position
			confere(absf(d.length() - float(caso[0])) < 0.01, "a beira está a %.2f m; o golpe fere a %.2f" % [d.length(), caso[0]])
			if parte != 0.5:
				confere(absf(d.normalized().dot(arco.global_basis.z) - float(caso[1])) < 0.01, "o arco não acaba onde o golpe acaba")
		await jogar(0.8)
		confere(not arco.visible and arco.forma.is_empty(), "o arco ficou na tela")
		arco.queue_free()
	await fechar()


## Esquivou antes do acerto: nada bate, e o rastro sai da tela.
func teste_golpe_cortado_nao_bate_no_chao() -> void:
	await abrir()
	var arco := ArcoDoGolpe.new()
	add_child(arco)
	var bateu := [0]
	arco.bateu.connect(func(_a: ArcoDoGolpe) -> void: bateu[0] += 1)
	await passos(5)
	p.frade.pedir("atacar")
	arco.seguir(p.frade, _golpe(), "frio")
	await passos(4)
	p.frade.ator.soltar()
	await jogar(0.5)
	igual(bateu[0], 0, "batidas de um golpe que não saiu")
	confere(not arco.visible, "o arco ficou na tela")
	arco.queue_free()
	await fechar()


## Quem apanha continua a ver-se, bata o herói, um lacaio ou uma habilidade: o clarão no corpo é fraco e curto, e nada de estrela.
func teste_ninguem_fica_amarelo() -> void:
	var t := Dados.tabela(ArcoDoGolpe.TABELA)
	var todos: Array = [t["em_quem_apanha"]]
	for grupo: String in ["formas", "tiros"]:
		for nome: String in t[grupo]:
			todos.append((t["em_quem_apanha"] as Dictionary).merged(t[grupo][nome].get("em_quem_apanha", {}), true))
	for q: Dictionary in todos:
		confere(float(q["clarao"][0]) <= 0.2 and float(q["clarao"][1]) <= 0.07, "clarão forte demais: %s" % [q])
		confere(q["jeito"] in ["corte", "baque", "espeta"], "jeito que não há: %s" % [q])
	await abrir()
	var c := p.criar_campones("cepo", p.frade.position + Vector3(0, 0, -1.6), true)
	var camera := CameraJogo.new()
	camera.alvo = p.frade
	add_child(camera)
	var e := Efeitos.new()
	e.camera = camera
	e.frade = p.frade
	add_child(e)
	for quem: Lutador in [p.frade, c]:  # ele, e outro qualquer
		e._elementos.pancadas.calar()
		e._golpe(quem, c, 5)
		await get_tree().process_frame
		await get_tree().process_frame
		igual(e._elementos.pancadas.quantas("marca"), 1, "marcas em quem apanhou")
	e.queue_free()
	camera.queue_free()
	await fechar()
