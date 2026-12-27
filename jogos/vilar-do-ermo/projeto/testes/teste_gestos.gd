extends "res://testes/caso_de_partida.gd"
## Os gestos novos só mudam o que se vê: o tempo, o alcance e o dano de cada golpe são os de sempre.

## Do animacao.md: onde está a ponta quando o efeito vale (esquerda dele, altura, à frente), em metros.
const PONTAS := {
	"attack_1": Vector3(-0.13, 1.20, 1.41), "attack_2": Vector3(-0.20, 1.18, 1.36), "attack_3": Vector3(-0.34, 1.15, 1.46),
	"staff_bolt": Vector3(-0.27, 1.34, 1.55), "order": Vector3(-0.34, 1.60, 1.31), "burst": Vector3(0.46, 1.47, 0.28), "harvest": Vector3(0.31, 1.02, 0.88),
}


## Bate e devolve [passos até o impacto, gesto que se viu].
func _golpe_do_frade() -> Array:
	var bateu := [false]
	var ouvir := func(_a: String) -> void: bateu[0] = true
	p.frade.ator.impacto.connect(ouvir)
	p.frade.pedir("atacar")
	var gesto := p.frade.ator.gesto
	var n := 0
	while not bateu[0] and n < 60:
		await passos(1)
		n += 1
	p.frade.ator.impacto.disconnect(ouvir)
	return [n, gesto]


func teste_o_cajado_atira_no_tempo_do_animador() -> void:
	await abrir()
	await jogar(1.0)
	for i in 3:
		var g := await _golpe_do_frade()
		igual(g[1], "staff_bolt", "o gesto")
		confere(int(g[0]) in [18, 19], "a bola sai em %d passos; o efeito é aos 0,30 s" % g[0])
		igual(p.frade.ator.acao, "attack", "a regra só conhece um golpe")
		confere(await ate(func() -> bool: return p.frade._entre_golpes <= 0.0, 1.2), "pronto para o seguinte")
	await fechar()


func teste_segurando_o_botao_e_um_tiro_por_segundo() -> void:
	await abrir()
	var golpes := [0]
	var ouvir := func(_q: Node3D) -> void: golpes[0] += 1
	Eventos.golpe_no_ar.connect(ouvir)
	p.frade.segurando = true
	await jogar(4.8)
	Eventos.golpe_no_ar.disconnect(ouvir)
	igual(golpes[0], 5, "tiros em 4,8 s")
	await fechar()


## A ponta (cabeça do cajado, palma) está no lugar que o Animador mediu, na hora em que a regra vale.
func teste_o_efeito_sai_do_ponto_certo() -> void:
	var ator := Ator.new()
	add_child(ator)
	ator.carregar("venancio-cardo")
	var pontos: Dictionary = Classe.atual()["pontos"]
	for gesto: String in PONTAS:
		ator.tocador.play(gesto, 0.0)
		ator.tocador.seek(float(ator.ficha["impactos"][gesto]), true)
		var achado := ator.ponto(pontos["mao" if gesto in ["burst", "harvest"] else "cajado"])
		confere(achado.distance_to(PONTAS[gesto]) < 0.06, "%s: a ponta está em %s, devia estar em %s" % [gesto, achado, PONTAS[gesto]])
	ator.queue_free()


func teste_cada_habilidade_com_o_seu_gesto_e_a_hora_de_sempre() -> void:
	await abrir({"nivel": 5})
	p.frade.habilidades.assign(["avancar", "estalar", "cortejo"])
	p.criar_campones("restolha", p.frade.position + Vector3(0, 0, 6), true)
	for i in 2:
		await erguer_ate_ficar_pronto()
	await por_corpo("restolha", 5.0)
	var saidas: Array[String] = []
	var ouvir := func(nome: String, _o: Vector3) -> void: saidas.append(nome)
	Eventos.habilidade_saiu.connect(ouvir)
	for par: Array in [["avancar", "order"], ["estalar", "burst"]]:
		var antes := saidas.size()
		p.frade.pedir(par[0])
		igual(p.frade.ator.gesto, par[1], "gesto de " + par[0])
		var n := 0
		while saidas.size() == antes and n < 60:
			await passos(1)
			n += 1
		confere(n in [30, 31], "%s valeu em %d passos; sempre foram 30" % [par[0], n])
		confere(absf(p.frade.ator.gesto_em() - float(p.frade.ator.ficha["impactos"][par[1]])) < 0.05, "%s: o gesto está em %.2f s quando vale" % [par[1], p.frade.ator.gesto_em()])
		await jogar(1.0)
	igual(saidas, ["avancar", "estalar"] as Array[String], "de onde saem")
	Eventos.habilidade_saiu.disconnect(ouvir)
	await fechar()


func teste_colher_mostra_o_gesto_de_colher() -> void:
	await abrir()
	await por_corpo("restolha")
	(p.frade as Frade).mana = 0.0
	await passos(2)
	p.frade.pedir("colher")
	igual([p.frade.ator.acao, p.frade.ator.gesto], ["cast", "harvest"], "a regra e o que se vê")
	confere(await ate(func() -> bool: return (p.frade as Frade).mana >= 8.0, 1.0), "colheu")
	confere(absf(p.frade.ator.gesto_em() - 0.40) < 0.05, "a mana sai com a mão no ponto (%.2f s)" % p.frade.ator.gesto_em())
	await fechar()


func teste_golpe_do_lacaio_muda_so_a_aparencia() -> void:
	var ator := Ator.new()
	add_child(ator)
	ator.carregar("lacaio-do-ermo")
	await passos(2)
	var medidas: Array[Array] = []
	for gesto: String in r["lacaio"]["golpes"]["anims"]:
		confere(ator.tem(gesto), "o lacaio não tem " + gesto)
		ator.agir("attack", 1.2, {}, 0.12, {} if gesto == "attack" else {"anim": gesto})
		var n := 0
		var bateu := [-1]
		while ator.ocupado() and n < 200:
			await passos(1)
			n += 1
			if bateu[0] < 0 and ator.falta_para_o_impacto() <= 0.0:
				bateu[0] = n
				confere(gesto == "attack" or absf(ator.gesto_em() - float(ator.ficha["impactos"][gesto])) < 0.05, "%s: a lâmina chega em %.2f s do gesto" % [gesto, ator.gesto_em()])
		medidas.append([bateu[0], n])
	igual(medidas[1], medidas[0], "attack_2 acerta e acaba na mesma hora")
	igual(medidas[2], medidas[0], "attack_wide acerta e acaba na mesma hora")
	ator.queue_free()


func teste_aparencia_do_lacaio_nao_gasta_o_sorteio_da_luta() -> void:
	await abrir()
	var antes := p.sorte.state
	var malhas: Dictionary = {}
	for i in 24:
		var l := Lacaio.novo(p, Vector3(i, 0, 0))
		p.add_child(l)
		malhas[l.malha] = true
		igual(l.ator.malhas.size(), 1, "malhas num lacaio")
		igual(l.ator.malhas[0].name, StringName(l.malha), "a malha que ficou")
		l.queue_free()
	igual(p.sorte.state, antes, "o sorteio da luta")
	igual(malhas.size(), 3, "aparências vistas em 24")
	confere(not malhas.has("elite"), "a elite ainda não entra no jogo")
	await fechar()


## Guardada para a próxima fatia: carrega, anima e tem a escala certa nos dados.
func teste_malha_da_elite_esta_pronta() -> void:
	var ator := Ator.new()
	add_child(ator)
	ator.carregar("lacaio-do-ermo")
	igual(ator.malhas.size(), 4, "malhas no arquivo")
	ator.so_malha("elite")
	igual([ator.malhas.size(), ator.agir("attack"), ator.agir(r["lacaio"]["malhas_guardadas"]["elite"]["queda"])], [1, true, true], "a elite sozinha, com o golpe e a queda dela")
	igual(float(r["lacaio"]["malhas_guardadas"]["elite"]["escala"]), 1.06, "escala dela")
	ator.queue_free()


func teste_rastro_mostra_o_alcance_e_some() -> void:
	await abrir()
	var fita := Rastro.new()
	add_child(fita)
	var cabo: Dictionary = p.frade.comando.heroi.arma()["golpe"]["cabo"]
	var regra: Dictionary = cabo["rastro"]
	p.frade.alcance = float(cabo["alcance"])
	p.criar_campones("cepo", p.frade.position + Vector3(0, 0, -1.2), true)
	await jogar(1.0)
	p.frade.pedir("atacar")
	fita.seguir(p.frade, regra)
	var longe := 0.0
	var viu := false
	for i in 40:
		await get_tree().process_frame
		viu = viu or fita.visible
		for q: Array in fita._pontos:
			longe = maxf(longe, Vector2((q[0] as Vector3).x, (q[0] as Vector3).z).length())
	confere(viu, "o rastro não apareceu")
	confere(absf(longe - p.frade.alcance) < 0.05, "a fita chega a %.2f m; o golpe, a %.2f" % [longe, p.frade.alcance])
	await jogar(0.6)
	confere(not fita.visible, "o rastro ficou na tela")
	fita.queue_free()
	await fechar()


func teste_mana_colhida_acaba_na_mao() -> void:
	await abrir()
	var e := Efeitos.new()
	e.frade = p.frade
	e.camera = CameraJogo.new()
	add_child(e)
	igual(e.call("_mao"), p.frade.ponto("mao"), "o fim do voo")
	e.camera.free()
	e.queue_free()
	await fechar()
