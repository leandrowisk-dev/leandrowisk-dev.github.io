extends CasoDeJornada
## A linha Do Claustro (dados/linhas.json): só muda o que se vê. Os números, o sorteio e as peças salvas são os de sempre.


func _vestido(slug := "venancio-cardo") -> Ator:
	var a := Ator.new()
	add_child(a)
	a.carregar(slug)
	return a


func _tirar(a: Ator) -> void:
	a.queue_free()
	await get_tree().process_frame


## O sorteio de antes desta linha existir, copiado aqui: a mesma semente tem de dar as mesmas peças e parar no mesmo ponto.
func teste_a_linha_nao_muda_o_sorteio() -> void:
	var r: Dictionary = Dados.tabela("rpg")["itens"]
	var novo := RandomNumberGenerator.new()
	var velho := RandomNumberGenerator.new()
	novo.seed = 77
	velho.seed = 77
	var da_linha := {}
	var de_pano := 0
	for i in 600:
		var item := Itens.sortear(novo, 2)
		var esperado := {"encaixe": Itens.ENCAIXES[velho.randi() % 6], "nivel": 2, "raridade": Itens._raridade(velho, "simples"), "extras": {}}
		var todos: Array = (r["extras"] as Dictionary).keys().filter(func(k: String) -> bool: return not k.begins_with("_"))
		for k in int(r["raridades"][esperado["raridade"]]["extras"]):
			var qual: String = todos.pop_at(velho.randi() % todos.size())
			esperado["extras"][qual] = maxi(roundi(velho.randf_range(r["extras"][qual][0], r["extras"][qual][1])), 1)
		de_pano += int(item["encaixe"] != "arma")
		if item.has("linha"):
			da_linha[item["encaixe"]] = int(da_linha.get(item["encaixe"], 0)) + 1
			item.erase("linha")
		for do_livro: String in ["tipo", "elemento"]:
			item.erase(do_livro)
		if item != esperado:
			igual(item, esperado, "a peça %d" % i)
			break
	igual(novo.state, velho.state, "o sorteio parou noutro ponto")
	var soma: int = da_linha.values().reduce(func(s: int, n: int) -> int: return s + n, 0)
	confere(absf(float(soma) / de_pano - float(Dados.tabela("linhas")["b"]["chance"])) < 0.07, "%d de %d peças de pano" % [soma, de_pano])
	igual([da_linha.size(), da_linha.has("arma")], [5, false], "todo encaixe de pano, e nunca a arma")


func teste_a_linha_nao_vale_numero_e_tem_nome() -> void:
	var uma := {"encaixe": "peito", "nivel": 2, "raridade": "marcado", "extras": {"xp_pct": 5}}
	var outra: Dictionary = uma.duplicate(true)
	outra["linha"] = "b"
	igual([Itens.nota(outra), Itens.linhas(outra), Itens.vale_em_xp(outra)], [Itens.nota(uma), Itens.linhas(uma), Itens.vale_em_xp(uma)], "números")
	igual([Itens.nome(uma), Itens.nome(outra)], ["Couraça de Ferro", "Cilício de Ferro"], "nomes")


## Peça salva antes não tem o campo: continua a da primeira família, e linha que não existe também.
func teste_peca_salva_antes_segue_com_a_primeira_linha() -> void:
	var h := Heroi.new()
	h.from_dict({"nivel": 5, "equipado": {"peito": {"encaixe": "peito", "nivel": 2.0, "raridade": "simples", "extras": {}}, "pes": {"encaixe": "pes", "nivel": 1.0, "raridade": "simples", "extras": {}, "linha": "zz"},
		"cabeca": {"encaixe": "cabeca", "nivel": 1.0, "raridade": "simples", "extras": {}, "linha": "b"}}})
	igual([h.linha_vestida("peito"), h.linha_vestida("pes"), h.linha_vestida("cabeca"), h.linha_vestida("arma")], ["", "", "b", ""], "linhas")
	var volta := Heroi.new()
	volta.from_dict(JSON.parse_string(JSON.stringify(h.to_dict())))
	igual([volta.linha_vestida("cabeca"), volta.equipado["peito"].has("linha")], ["b", false], "salvar e abrir")


## Vestir na bolsa muda o corpo, também quando só a linha é outra.
func teste_vestir_troca_a_malha() -> void:
	await _abrir()
	var com := func(linha: String) -> String:
		j.heroi.equipado["peito"] = {"encaixe": "peito", "nivel": 2, "raridade": "simples", "extras": {}, "linha": linha}
		j.heroi.mudou.emit()
		j.frade.aplicar_heroi()
		return (j.frade.ator._pecas["peito"] as MeshInstance3D).mesh.resource_path
	var de_uma: String = com.call("")
	var de_outra: String = com.call("b")
	confere(de_uma.contains("peito_t2.glb") and de_outra.contains("peito_t1b.glb"), "malhas: %s e %s" % [de_uma, de_outra])
	igual(j.frade.ator.malhas.size(), 5, "corpo e as quatro peças do começo, um desenho cada")
	await _fechar()


func teste_os_seis_niveis_pintam_so_a_peca_vestida() -> void:
	var a := _vestido()
	var b := _vestido()
	var tinta: StandardMaterial3D = null
	for encaixe: String in a.ficha["linhas"]["b"]:
		var vistas: Array[Texture2D] = []
		for n in range(1, 7):
			a.equipar(encaixe, n, "b")
			var m := a._pecas[encaixe] as MeshInstance3D
			tinta = m.get_active_material(0) as StandardMaterial3D
			confere(tinta != m.mesh.surface_get_material(0), "%s %d usa o material de todos" % [encaixe, n])
			confere(tinta.albedo_texture not in vistas, "%s %d: a cor de outro nível" % [encaixe, n])
			vistas.append(tinta.albedo_texture)
			igual([n == 1 or tinta.ao_texture == tinta.roughness_texture, tinta.metallic_texture == tinta.roughness_texture, tinta.roughness_texture_channel, tinta.metallic_texture_channel, tinta.roughness, tinta.metallic],
				[true, true, BaseMaterial3D.TEXTURE_CHANNEL_GREEN, BaseMaterial3D.TEXTURE_CHANNEL_BLUE, 1.0, 1.0], "%s %d: oclusão, rugosidade e metal" % [encaixe, n])
			var luz := {"arma": {5: [Color("#3DFFC4"), 4.0], 6: [Color("#9A4DFF"), 3.5]}.get(n, [Color("#3DFFC4"), 3.0]), "peito": {5: [Color("#3DFFC4"), 2.0], 6: [Color("#9A4DFF"), 2.5]}.get(n, [])}.get(encaixe, []) as Array
			igual([tinta.emission, tinta.emission_energy_multiplier] if tinta.emission_enabled else [], luz, "%s %d: a luz" % [encaixe, n])
			if not luz.is_empty():
				igual([tinta.emission_operator, tinta.emission_texture != null], [BaseMaterial3D.EMISSION_OP_MULTIPLY, true], "%s %d: a imagem de luz multiplica" % [encaixe, n])
	b.equipar("arma", 1, "b")
	igual(((b._pecas["arma"] as MeshInstance3D).get_active_material(0) as StandardMaterial3D).emission, Color("#3DFFC4"), "a vara de outro corpo mudou com a dele")
	igual(a.malhas.size(), 7, "desenhos")
	await _tirar(a)
	await _tirar(b)


## As imagens só entram na memória quando a peça aparece, e saem com ela.
func teste_le_so_o_que_veste_e_larga_ao_trocar() -> void:
	var a := _vestido()
	var cor := Dados.caminho_de("venancio-cardo/b/peito/3/cor")
	var luz := Dados.caminho_de("venancio-cardo/b/peito/luz")
	confere(cor.ends_with("peito_t3b_cor.jpg") and not Dados._cenas.has(cor), "lida antes da hora")
	Dados.aqueceu = true
	Dados.atrasados.clear()
	a.equipar("peito", 3, "b")
	igual([Dados._cenas.has(cor), Dados._cenas.has(luz), Dados.atrasados], [true, false, [] as Array[String]], "leu a cor, não a luz, e não foi atraso")
	a.equipar("peito", 5, "b")
	igual([Dados._cenas.has(cor), Dados._cenas.has(luz)], [false, true], "largou o nível 3")
	a.equipar("peito", 2)
	igual(Dados._cenas.has(luz), false, "voltou à primeira linha")
	a.equipar("pes", 4, "b")
	var pes := Dados.caminho_de("venancio-cardo/b/pes/4/orm")
	confere(Dados._cenas.has(pes), "não leu")
	await _tirar(a)
	confere(not Dados._cenas.has(pes), "o corpo sumiu e a imagem ficou")
	Dados.aqueceu = false


func teste_todo_arquivo_da_linha_existe_e_segue_o_esqueleto() -> void:
	var a := _vestido()
	for encaixe in Itens.ENCAIXES:
		for n in range(1, 7):
			var ids := Dados.da_linha("venancio-cardo", "b", encaixe, n)
			igual(ids.size(), 1 + (2 if n > 1 else 0) + int(encaixe == "peito" and n >= 5), "%s %d: %s" % [encaixe, n, ids])
			for id in ids:
				confere(ResourceLoader.exists(Dados.caminho_de(id)), "falta " + id)
		a.equipar(encaixe, 1, "b")
		var m := a._pecas[encaixe] as MeshInstance3D
		for i in m.skin.get_bind_count():
			confere(m.skin.get_bind_name(i) == &"" or a.esqueleto.find_bone(m.skin.get_bind_name(i)) >= 0, "%s pede o osso %s" % [encaixe, m.skin.get_bind_name(i)])
	await _tirar(a)
