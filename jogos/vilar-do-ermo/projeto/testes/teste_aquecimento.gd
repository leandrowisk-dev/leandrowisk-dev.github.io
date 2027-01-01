extends CasoDeTeste
## A tela de carregamento tem de usar tudo uma vez. O que ficar de fora trava o jogo na primeira aparição.

var _jogo: Node


func abrir() -> void:
	Aquecimento.depressa = true
	_jogo = (load("res://cenas/principal.tscn") as PackedScene).instantiate()
	add_child(_jogo)
	await get_tree().process_frame


func fechar() -> void:
	_jogo.queue_free()
	Dados.aqueceu = false
	Dados.atrasados.clear()
	Som.atrasados.clear()
	await get_tree().process_frame
	get_tree().paused = false
	await get_tree().process_frame


func _feitos() -> Array[String]:
	return (_jogo.get("aquecimento") as Aquecimento).feitos


func teste_tudo_dos_dados_passa_pelo_aquecimento() -> void:
	await abrir()
	var feitos := _feitos()
	var pedidos: Array[String] = ["efeitos", "seta", "lacaio:comum", "lacaio:elite", "besta", "mundo:tranqueira", "tela:mapa"]
	for tabela: String in ["regras", "rpg"]:
		for tipo: String in Dados.tabela(tabela)["inimigos"]:
			if not tipo.begins_with("_"):
				pedidos.append("inimigo:" + tipo)
	for r: String in Dados.tabela("pecas")["raridades"]:
		pedidos.append("raridade:" + r)
	var kits: Dictionary = Dados.ficha("venancio-cardo")["kits"]
	for e: String in kits:
		for n: String in kits[e]:
			pedidos.append("peca:%s:%s" % [e, n])
	for arquivo in DirAccess.get_files_at("res://sons"):
		if arquivo.ends_with(".wav") or arquivo.ends_with(".ogg"):
			pedidos.append("som:" + arquivo.get_basename())
	for som in SonsDoJogo.nomes_da_classe(Classe.atual()):
		pedidos.append("som:" + som)
	for arquivo in DirAccess.get_files_at("res://mundo/sombreadores"):
		if arquivo.ends_with(".gdshader"):
			pedidos.append("mundo:" + arquivo.get_basename())
	for nome in pedidos:
		confere(nome in feitos, "%s ficou fora do aquecimento" % nome)
	confere(pedidos.size() > 60, "a conferência achou só %d coisas nos dados" % pedidos.size())
	igual(_jogo.call("sem_aquecer"), [] as Array[String], "o que a abertura mostra sem ter aquecido")
	await fechar()


func teste_inimigo_novo_nos_dados_entra_sozinho() -> void:
	var tabela: Dictionary = Dados.tabela("rpg")["inimigos"]
	tabela["novo_de_teste"] = {"base": "cepo", "nome": "o Novo", "tom": "#112233"}
	await abrir()
	confere("inimigo:novo_de_teste" in _feitos(), "inimigo novo não entrou no aquecimento")
	tabela.erase("novo_de_teste")
	await fechar()


func teste_material_esquecido_e_acusado() -> void:
	await abrir()
	var partida: Jornada = _jogo.get("partida")
	var no := MeshInstance3D.new()
	no.mesh = SphereMesh.new()
	var m := StandardMaterial3D.new()
	m.rim_enabled = true
	no.material_override = m
	partida.add_child(no)
	igual((_jogo.call("sem_aquecer") as Array).size(), 1, "material que não aqueceu")
	partida.remove_child(no)
	no.free()
	Dados.cena("res://elenco/venancio-cardo/corpo.glb")
	igual((_jogo.call("sem_aquecer") as Array).size(), 0, "corpo já lido na abertura")
	Som.call("_buscar", "alerta")
	igual((_jogo.call("sem_aquecer") as Array).size(), 0, "som já lido na abertura")
	await fechar()


## A placa só guarda as peças que ele veste: as cinquenta juntas eram 40 MB de vídeo.
func teste_peca_despida_sai_da_memoria_e_nao_e_atraso() -> void:
	await abrir()
	var ator := ((_jogo.get("partida") as Jornada).frade as Frade).ator
	ator.equipar("peito", "6")
	var tinta := (ator._pecas["peito"] as MeshInstance3D).get_active_material(0) as StandardMaterial3D
	var imagem: WeakRef = weakref(tinta.albedo_texture)
	tinta = null
	confere(imagem.get_ref() != null, "vestida, está")
	igual(_jogo.call("sem_aquecer"), [] as Array[String], "vestir nas telas não é atraso, e o material já aqueceu")
	ator.equipar("peito", Ator.DE_BAIXO)
	for i in 3:
		await get_tree().process_frame
	confere(imagem.get_ref() == null, "despida, sai")
	await fechar()


func teste_ensaio_mostra_todos_os_efeitos() -> void:
	var e := Efeitos.new()
	add_child(e)
	var palco := Palco.new()
	palco.process_mode = Node.PROCESS_MODE_DISABLED
	add_child(palco)
	var c := Campones.novo(palco, "domingos", Vector3.ZERO)
	palco.add_child(c)
	e.ensaiar(c)
	for no: Node3D in e.get_children():
		confere(no.visible, "efeito fora do ensaio: %s (%s)" % [no.name, no.get_class()])
	e.descansar()
	await get_tree().process_frame
	for no: Node3D in e.get_children():
		confere(not no.visible and not no.has_meta("passageiro"), "efeito sobrou depois do ensaio: %s" % no.name)
	palco.queue_free()
	e.queue_free()
	await get_tree().process_frame


## O ensaio não deixa rastro: nem gente, nem corpo, nem grupo, nem tela aberta.
func teste_ensaio_nao_deixa_rastro() -> void:
	await abrir()
	var partida: Jornada = _jogo.get("partida")
	igual(_jogo.call("estado"), "abertura", "estado depois do aquecimento")
	igual(_jogo.get_node_or_null("Ensaio"), null, "o palco do ensaio")
	igual(partida.camponeses.size(), 1, "gente da vila (só o primeiro encontro)")
	igual(partida.lacaios.size(), 0, "lacaios")
	igual(partida.corpos.size(), 0, "corpos")
	igual(partida.despojos.no_chao.size(), 0, "peças no chão")
	igual(get_tree().get_nodes_in_group(Lutador.GRUPO).filter(func(q: Node) -> bool: return _jogo.is_ancestor_of(q)).size(), 2, "lutadores: Venâncio e o primeiro")
	var hud: Hud = _jogo.get("hud")
	confere(not hud.ficha.visible and not hud.escolha.visible and hud.inicio.visible, "tela do ensaio ficou aberta")
	confere(not (_jogo.get("aquecimento") as Aquecimento).visible, "o pano ficou na frente")
	await fechar()


## Cada aviso no chão tinha o próprio sombreador: a placa montava quatro vezes o mesmo, uma em cada golpe pesado.
func teste_avisos_no_chao_dividem_o_sombreador() -> void:
	var a := AvisoNoChao.new()
	var b := AvisoNoChao.new()
	add_child(a)
	add_child(b)
	confere((a.material_override as ShaderMaterial).shader == (b.material_override as ShaderMaterial).shader, "cada aviso tem o próprio sombreador")
	a.queue_free()
	b.queue_free()
	await get_tree().process_frame


## Quem grita ou apanha pode sair de cena no meio: antes, a Godot acusava "Lambda capture was freed" no registro.
func teste_grito_de_quem_saiu_de_cena() -> void:
	var e := Efeitos.new()
	add_child(e)
	var palco := Palco.new()
	palco.process_mode = Node.PROCESS_MODE_DISABLED
	add_child(palco)
	var c := Campones.novo(palco, "capataz", Vector3.ZERO)
	palco.add_child(c)
	c.estado = Campones.Estado.ORDENA
	e.call("_gritar", c, 3.0, 0.4, Color.WHITE, Campones.Estado.ORDENA)
	e.call("_clarear", c, [0.14, 0.05])
	c.free()
	await esperar(0.6)
	confere((e.get("_gritos") as Array).all(func(g: Node3D) -> bool: return not g.visible), "o anel do grito ficou na tela")
	palco.queue_free()
	e.queue_free()
	await get_tree().process_frame


## Defeito achado nas fotos: na primeira abertura a caixa do mapa crescia e "Fechar" ficava fora da tela.
func teste_mapa_aberto_pela_primeira_vez_mostra_os_botoes() -> void:
	await abrir()
	_jogo.call("_escolher", "Começar")
	for i in 6:
		await get_tree().process_frame
	_jogo.call("_escolher", "mapa")
	for i in 6:
		await get_tree().process_frame
	var mapa: Mapa = _jogo.get("mapa")
	# o livro cheio: tudo o que se pode saber de um lugar
	var tudo: Array[String] = ["Quantos: entre 45 e 80", "Como lutam: Se a feira está vazia, não entre", "Quem manda: o Almotacé e o Cravo", Noticias.SURPRESAS["vila_de_mercado"], "Chegou gente de Vilar do Ermo.", "Já sabem dos ossos que estalam."]
	mapa.sabido["pedralva"] = tudo
	mapa.escolher("pedralva")
	for i in 6:
		await get_tree().process_frame
	confere(mapa._cartao.get_global_rect().end.y < mapa._ir.get_global_rect().position.y, "o cartão cheio tapa o botão: %s %s, tela %s" % [mapa._cartao.get_global_rect(), mapa._ir.get_global_rect(), mapa.size])
	confere(not mapa._rolo.sobra() or mapa._rolo.mais.visible, "o que não cabe no cartão não se alcança")
	mapa.escolher("casal_do_souto")
	for i in 3:
		await get_tree().process_frame
	var fim := mapa._ir.get_global_rect().end.y
	confere(fim > mapa.size.y * 0.7 and fim <= mapa.size.y, "o botão acaba em %.0f, a tela em %.0f" % [fim, mapa.size.y])
	for b: BotaoToque in mapa.folha._toques.values():
		confere(minf(b.size.x, b.size.y) >= 48.0 and Rect2(Vector2.ZERO, mapa.folha.size).intersects(b.get_rect()), "marco %s: %s" % [b.name, b.get_rect()])
	get_tree().paused = false
	await fechar()
