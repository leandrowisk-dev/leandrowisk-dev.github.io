extends CasoDeJornada
## Famílias de peça (dados/familias.json): um nome e um visual cada, do Poder 10 ao 60. E os jogos salvos antes do Poder.

const ANTES := "res://testes/salvos_numeros_de_antes.json"
const CAMPOS: Array[String] = ["dano_pct", "vida_maxima", "lacaio_dano_pct", "lacaio_vida_pct", "reducao_dano_pct", "recarga_pct", "vida_por_abate", "mana_do_corpo_pct", "xp_pct"]


func _json(caminho: String) -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string(caminho))


func _pecas(itens: Array) -> Array:
	return itens.map(func(i: Dictionary) -> Array:
		return [i["encaixe"], int(i["poder"]), CAMPOS.map(func(c: String) -> float: return Itens.valor(i, c)), Itens.vale_em_xp(i)])


func _em_texto(v: Variant) -> String:
	return JSON.stringify(JSON.parse_string(JSON.stringify(v)))


## Critério 9: os números foram gravados pelo jogo de antes, com os mesmos arquivos.
func teste_salvo_antigo_abre_com_os_mesmos_numeros() -> void:
	var antes := _json(ANTES)
	for arquivo: String in antes:
		var h := Heroi.new()
		h.from_dict(Guardar.entender(_json("res://testes/%s.json" % arquivo))["heroi"])
		var agora := {"numeros": [h.dano(), h.vida_maxima(), h.mana_maxima()], "campos": CAMPOS.map(func(c: String) -> float: return h.soma(c)),
			"vestidas": _pecas(h.equipado.values()), "bolsa": _pecas(h.bolsa)}
		for campo: String in agora:
			igual(_em_texto(agora[campo]), _em_texto(antes[arquivo][campo]), "%s: %s" % [arquivo, campo])
		igual(h.guardadas.size(), 0, "%s: peça que não se entendeu" % arquivo)
		var outra := Heroi.new()
		outra.from_dict(JSON.parse_string(JSON.stringify(h.to_dict())))
		igual(_em_texto([outra.equipado, outra.bolsa]), _em_texto([h.equipado, h.bolsa]), "%s: salvar e abrir" % arquivo)


## Só mudam de cara as de nível 2 e as Do Claustro: cada peça velha vê-se como se via, no resto.
func teste_peca_velha_ganha_a_familia_do_visual_que_tinha() -> void:
	var como := func(e: String, n: int, mais := {}) -> Array:
		var nova := Itens.de_nivel({"encaixe": e, "nivel": float(n), "raridade": "simples", "extras": {}}.merged(mais))
		return [nova.get("familia"), Itens.modelo(nova), nova.has("nivel") or nova.has("linha") or nova.has("tipo"), Itens.serve(nova)]
	igual(range(1, 7).map(func(n: int) -> String: return como.call("arma", n)[1]), ["0", "2", "3", "4", "5", "6"], "cajados")
	igual(range(1, 7).map(func(n: int) -> String: return como.call("peito", n)[1]), ["1", "1", "3", "4", "5", "6"], "peitos")
	igual(range(1, 7).map(func(n: int) -> String: return como.call("pes", n)[1]), ["1", "1", "3", "1", "3", "6"], "botas")
	igual(como.call("arma", 3, {"tipo": "pa"}), ["pa_de_cova", "1", false, true], "pá")
	igual(como.call("cabeca", 2, {"linha": "b"}), ["linho_do_claustro", "b", false, true], "Do Claustro")
	igual(como.call("arma", 1, {"linha": "b"}), ["vara_de_cinza", "b", false, true], "a vara")
	igual(como.call("pes", 1, {"linha": "zz"}), ["couro_do_coveiro", "1", false, true], "linha que não existe")


func teste_peca_velha_que_nao_se_entende_volta_como_veio() -> void:
	for ruim: Dictionary in [{"encaixe": "arma", "nivel": 9, "raridade": "simples", "extras": {}}, {"encaixe": "anel", "nivel": 1, "raridade": "simples", "extras": {}},
			{"encaixe": "arma", "nivel": 1, "raridade": "simples", "extras": {}, "tipo": "lira"}, {"encaixe": "arma"}, {"encaixe": "pes", "nivel": 1, "extras": 3}]:
		igual([Itens.de_nivel(ruim), Itens.serve(Itens.de_nivel(ruim))], [ruim, false], "peça")


func teste_poder_vale_o_que_o_nivel_valia_e_diz_o_numero_que_vale() -> void:
	igual(Itens.valor(Itens.feita("arma", 30, "duas_penas"), "dano_pct"), 36.0, "o nível 3 de antes")
	var item := Itens.feita("pernas", 17, "aco_do_copista", "marcado", {"reducao_dano_pct": 2, "xp_pct": 5})
	igual([Itens.valor(item, "reducao_dano_pct"), Itens.linhas(item)], [5.4, ["5,4% menos dano", "+5% de experiência"] as Array[String]], "3,4 da fixa e 2 da sorteada")
	igual([Itens.nome(item), Itens.grau(item)], ["Grevas do Copista", "Marcado, Poder 17"], "como se lê")
	igual(Itens.nome(Itens.feita("arma", 47, "lanterna_dos_mortos")), "Lanterna dos Mortos", "a arma")
	igual(Itens.nome(Itens.feita("cabeca", 10, "linho_do_claustro")), "Coifa do Claustro", "pano")
	igual(Itens.vale_em_xp(Itens.feita("pes", 25, "aco_do_copista")), 15, "desfazer")


## Nenhuma palavra que dizia o nível sobra em nome nenhum.
func teste_nome_nao_diz_nivel() -> void:
	var vistos := {}
	for e in Itens.ENCAIXES:
		for id: String in Itens.familias(e):
			var nome := Itens.nome(Itens.feita(e, 30, id))
			confere(not vistos.has(nome), "dois com o nome %s" % nome)
			vistos[nome] = true
			for velho: String in ["Couro", "Ferro", "Aço", "Gravado", "Encantado", "nível"]:
				confere(not nome.contains(velho), "%s diz o nível" % nome)


func teste_poder_que_cai_fica_nos_dez_abaixo_do_teto() -> void:
	var sorte := RandomNumberGenerator.new()
	sorte.seed = 12
	for caso: Array in [[0, 10, 10], [1, 11, 20], [2, 16, 25], [3, 21, 30], [9, 21, 30]]:
		var vistos := {}
		for i in 400:
			sorte.randi()
			var ponto := sorte.state
			vistos[Itens.poder_da_queda(sorte, caso[0])] = true
			igual(sorte.state, ponto, "gastou o sorteio")
		igual([vistos.keys().min(), vistos.keys().max(), vistos.size()], [caso[1], caso[2], caso[2] - caso[1] + 1], "%d cidades" % caso[0])
	igual([0, 1, 2, 5].map(func(n: int) -> int: return Itens.premio(sorte, n)[0]["poder"]), [10, 20, 30, 30], "prêmio das cidades")


## A família não gasta o sorteio do jogo, e todas as que caem aparecem. A que espera o golpe próprio, não.
func teste_toda_familia_que_cai_aparece() -> void:
	var sorte := RandomNumberGenerator.new()
	sorte.seed = 77
	var vistas := {}
	for i in 1500:
		var item := Itens.sortear(sorte, 15)
		confere(Itens.serve(item), "peça que o save recusaria: %s" % item)
		vistas[[item["encaixe"], item["familia"]]] = int(vistas.get([item["encaixe"], item["familia"]], 0)) + 1
	for e in Itens.ENCAIXES:
		for id: String in Itens.familias(e):
			igual(vistas.has([e, id]), Itens.familias(e)[id]["cai"], "%s %s" % [e, id])


## Critério do plano: o Poder não muda a cara, e a família muda.
func teste_vestir_mostra_a_familia_e_nao_o_poder() -> void:
	await _abrir()
	var com := func(poder: int, familia: String) -> String:
		j.heroi.equipado["peito"] = Itens.feita("peito", poder, familia)
		j.heroi.mudou.emit()
		j.frade.aplicar_heroi()
		return (j.frade.ator._pecas["peito"] as MeshInstance3D).mesh.resource_path
	var couro: String = com.call(10, "couro_do_coveiro")
	igual(com.call(60, "couro_do_coveiro"), couro, "Poder 60")
	confere(couro.contains("peito_t1.glb"), couro)
	confere((com.call(10, "linho_do_claustro") as String).contains("peito_t1b.glb"), "Do Claustro")
	igual(j.frade.ator.malhas.size(), 5, "corpo e as quatro peças do começo, um desenho cada")
	j.heroi.equipado.erase("peito")
	j.frade.aplicar_heroi()
	confere((j.frade.ator._pecas["peito"] as MeshInstance3D).mesh.resource_path.contains("peito_t0.glb"), "sem peça, a roupa de baixo")
	await _fechar()


func teste_toda_familia_tem_a_peca_no_elenco_e_nada_sobra() -> void:
	var a := Ator.new()
	add_child(a)
	a.carregar("venancio-cardo")
	var kits: Dictionary = a.ficha["kits"]
	for e in Itens.ENCAIXES:
		var usadas := {}
		if kits[e].has(Ator.DE_BAIXO):
			usadas[Ator.DE_BAIXO] = true
		for id: String in Itens.familias(e):
			var qual := Itens.modelo(Itens.feita(e, 10, id))
			usadas[qual] = true
			a.equipar(e, qual)
			confere(a._pecas.has(e) and (a._pecas[e] as MeshInstance3D).mesh.resource_path.begins_with(kits[e][qual]), "%s %s" % [e, id])
		igual(usadas.size(), (kits[e] as Dictionary).size(), "%s: peça no elenco que ninguém usa" % e)
	igual(a.malhas.size(), 7, "desenhos")
	a.queue_free()
	await get_tree().process_frame


## O Do Claustro traz a pintura 3 por dentro: nada se lê nem se troca quando ele aparece.
func teste_do_claustro_vem_pintado() -> void:
	igual(DirAccess.get_files_at("res://elenco/venancio-cardo").has("peito_t3b_cor.jpg"), false, "imagem solta que sobrou")
	var a := Ator.new()
	add_child(a)
	a.carregar("venancio-cardo")
	a.equipar("peito", "b")
	var m := a._pecas["peito"] as MeshInstance3D
	var tinta := m.get_active_material(0) as StandardMaterial3D
	igual([m.get_surface_override_material(0) == null, tinta.albedo_texture != null, tinta.metallic_texture != null, tinta.emission_enabled], [true, true, true, false], "material do glb, sem luz")
	a.queue_free()
	await get_tree().process_frame


## O nome comprido quebra em duas linhas: nada da bolsa passa da borda, deitada nem em pé.
func teste_bolsa_cabe_na_tela_com_qualquer_nome() -> void:
	for tamanho: Vector2 in [Vector2(1557, 720), Vector2(1280, 720), Vector2(731, 1581)]:
		var h := Heroi.new()
		h.nivel = 8
		h.xp = 1000
		h.pontos = 7
		for e in Itens.ENCAIXES:
			for id: String in Itens.familias(e):
				if h.cabe_na_bolsa():
					h.guardar(Itens.feita(e, 30, id, "reliquia", {"lacaio_vida_pct": 9, "lacaio_dano_pct": 8, "xp_pct": 7}).merged({"elemento": "frio"} if e == "arma" else {}))
		var f := FichaDoHeroi.new()
		add_child(f)
		f.size = tamanho
		await f.abrir(h)
		for i in h.bolsa.size():
			f._tocar_na_bolsa(i) if i != f._escolha else f.atualizar()
			await get_tree().process_frame
			for b: Control in [f._quadro, f._vestir, f._desfazer, f._nome, f._texto]:
				confere(Rect2(Vector2.ZERO, tamanho).encloses(b.get_global_rect()), "%s: %s sai da tela com %s" % [tamanho, b.name, Itens.nome(h.bolsa[i])])
		f.queue_free()
		await get_tree().process_frame
