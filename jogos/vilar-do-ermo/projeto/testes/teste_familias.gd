extends CasoDeJornada
## Famílias de peça (dados/familias.json): um nome e um visual cada, do Poder 10 ao 60. E os jogos salvos antes do Poder.

const ANTES := "res://testes/salvos_numeros_de_antes.json"
const CAMPOS: Array[String] = ["dano_pct", "vida_maxima", "lacaio_dano_pct", "lacaio_vida_pct", "reducao_dano_pct", "recarga_pct", "mana_do_corpo_pct", "xp_e_ouro_pct"]
## Onde a cura por queda está nos números de antes: virou Roubo de vida, e confere-se à parte.
const CURA_VELHA := 6


func _json(caminho: String) -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string(caminho))


func _pecas(itens: Array) -> Array:
	return itens.map(func(i: Dictionary) -> Array:
		return [i["encaixe"], int(i["poder"]), CAMPOS.map(func(c: String) -> float: return Itens.valor(i, c))])


func _em_texto(v: Variant) -> String:
	return JSON.stringify(JSON.parse_string(JSON.stringify(v)))


func _sem_a_cura(campos: Array) -> Array:
	return campos.slice(0, CURA_VELHA) + campos.slice(CURA_VELHA + 1)


## Critério 9: os números foram gravados pelo jogo de antes, com os mesmos arquivos.
## Menos o que vinha das passivas, que saíram com a árvore de antes: 9 pontos nos danos e na vida, e 3 de menos dano.
func teste_salvo_antigo_abre_com_os_mesmos_numeros() -> void:
	var antes := _json(ANTES)
	for arquivo: String in antes:
		var h := Heroi.new()
		h.from_dict(Guardar.entender(_json("res://testes/%s.json" % arquivo))["heroi"])
		var agora := {"numeros": [h.dano(), h.vida_maxima(), h.mana_maxima()], "campos": CAMPOS.map(func(c: String) -> float: return h.soma(c)),
			"vestidas": _pecas(h.equipado.values()), "bolsa": _pecas(h.bolsa)}
		antes[arquivo]["campos"] = _sem_a_cura(antes[arquivo]["campos"])
		for monte: String in ["vestidas", "bolsa"]:
			for peca: Array in antes[arquivo][monte]:
				peca[2] = _sem_a_cura(peca[2])
				peca.resize(3)  # o 4º era a experiência do Desfazer, que acabou
		for campo: String in agora:
			igual(_em_texto(agora[campo]), _em_texto(antes[arquivo][campo]), "%s: %s" % [arquivo, campo])
		igual(h.guardadas.size(), 0, "%s: peça que não se entendeu" % arquivo)
		var outra := Heroi.new()
		outra.from_dict(JSON.parse_string(JSON.stringify(h.to_dict())))
		igual(_em_texto([outra.equipado, outra.bolsa]), _em_texto([h.equipado, h.bolsa]), "%s: salvar e abrir" % arquivo)


## A única que muda de número: a linha velha de cura por queda, com o meio da faixa do Poder dela.
func teste_cura_por_queda_vira_roubo_de_vida() -> void:
	var velha := {"encaixe": "peito", "familia": "aco_do_copista", "poder": 30.0, "raridade": "lavrado", "fixa": {"vida_maxima": 30.0}, "extras": {"vida_por_abate": 2.0, "xp_pct": 7.0}}
	var nova := Itens.de_linhas_velhas(velha)
	igual(_em_texto(nova["extras"]), _em_texto({"roubo_de_vida_pct": 2.4, "xp_e_ouro_pct": 7.0}), "2 x (0,6 + 0,02 x 30)")
	igual([nova["raridade"], nova["fixa"], Itens.serve(nova)], ["raro", {"vida_maxima": 30.0}, true], "o resto")
	igual(Itens.de_linhas_velhas({"lixo": 1}), {"lixo": 1}, "o que não é peça passa")


## Só mudam de cara as de nível 2 e as Do Claustro: cada peça velha vê-se como se via, no resto.
func teste_peca_velha_ganha_a_familia_do_visual_que_tinha() -> void:
	var como := func(e: String, n: int, mais := {}) -> Array:
		var nova := Itens.de_nivel({"encaixe": e, "nivel": float(n), "raridade": "comum", "extras": {}}.merged(mais))
		return [nova.get("familia"), Itens.modelo(nova), nova.has("nivel") or nova.has("linha") or nova.has("tipo"), Itens.serve(nova)]
	igual(range(1, 7).map(func(n: int) -> String: return como.call("arma", n)[1]), ["0", "2", "3", "4", "5", "6"], "cajados")
	igual(range(1, 7).map(func(n: int) -> String: return como.call("peito", n)[1]), ["1", "1", "3", "4", "5", "6"], "peitos")
	igual(range(1, 7).map(func(n: int) -> String: return como.call("pes", n)[1]), ["1", "1", "3", "1", "3", "6"], "botas")
	igual(como.call("arma", 3, {"tipo": "pa"}), ["pa_de_cova", "1", false, true], "pá")
	igual(como.call("cabeca", 2, {"linha": "b"}), ["linho_do_claustro", "b", false, true], "Do Claustro")
	igual(como.call("arma", 1, {"linha": "b"}), ["vara_de_cinza", "b", false, true], "a vara")
	igual(como.call("pes", 1, {"linha": "zz"}), ["couro_do_coveiro", "1", false, true], "linha que não existe")


func teste_peca_velha_que_nao_se_entende_volta_como_veio() -> void:
	for ruim: Dictionary in [{"encaixe": "arma", "nivel": 9, "raridade": "comum", "extras": {}}, {"encaixe": "anel", "nivel": 1, "raridade": "comum", "extras": {}},
			{"encaixe": "arma", "nivel": 1, "raridade": "comum", "extras": {}, "tipo": "lira"}, {"encaixe": "arma"}, {"encaixe": "pes", "nivel": 1, "extras": 3}]:
		igual([Itens.de_nivel(ruim), Itens.serve(Itens.de_nivel(ruim))], [ruim, false], "peça")


func teste_poder_vale_o_que_o_nivel_valia_e_diz_o_numero_que_vale() -> void:
	igual(Itens.valor(Itens.feita("arma", 30, "baculo"), "dano_pct"), 36.0, "o nível 3 de antes")
	var item := Itens.feita("pernas", 17, "aco_do_copista", "magico", {"xp_e_ouro_pct": 5})
	igual(Itens.linhas(item), ["3,4% menos dano recebido", "+10 de armadura", "+5% de experiência e ouro"] as Array[String], "a fixa, a armadura e a sorteada")
	var de_dano := {"encaixe": "arma", "familia": item["familia"], "fixa": {"dano_pct": 12.0}, "extras": {"dano_pct": 6.0}}
	igual(Itens.pares(de_dano.merged({"familia": Itens.familias("arma").keys()[0]}, true))[0], ["+18%", "Dano"], "as duas linhas de dano são uma soma")
	igual(Itens.linhas(item, true)[-1], "+5% de experiência e ouro (4,2 a 5,3)", "com a faixa de onde saiu")
	igual([Itens.nome(item), Itens.grau(item)], ["Grevas do Copista", "Mágico, Poder 17"], "como se lê")
	igual(Itens.nome(Itens.feita("arma", 47, "lanterna_dos_mortos")), "Lanterna dos Mortos", "a arma")
	igual(Itens.nome(Itens.feita("cabeca", 10, "linho_do_claustro")), "Coifa do Claustro", "pano")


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
	for caso: Array in [[1, 10, 10], [2, 10, 10], [3, 11, 20], [6, 16, 25], [8, 21, 30], [30, 21, 30]]:
		var vistos := {}
		for i in 400:
			sorte.randi()
			var ponto := sorte.state
			vistos[Itens.poder_da_queda(sorte, caso[0])] = true
			igual(sorte.state, ponto, "gastou o sorteio")
		igual([vistos.keys().min(), vistos.keys().max(), vistos.size()], [caso[1], caso[2], caso[2] - caso[1] + 1], "nível %d" % caso[0])
	igual([3, 6, 8, 12].map(func(n: int) -> int: return Itens.poder_do_premio(n)), [10, 20, 30, 30], "prêmio das cidades")
	igual([3, 6, 8, 9].map(func(n: int) -> int: return Itens.teto_da_queda(n, "dificil")), [20, 25, 25, 30], "no Difícil, onde o nível sobe mais depressa")
	igual([3, 8].map(func(n: int) -> int: return Itens.teto_da_queda(n, "facil")), [20, 30], "o Fácil é como o Normal")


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
					h.guardar(Itens.feita(e, 30, id, "lendario", {"critico_chance_pct": 2.6, "roubo_de_vida_pct": 2.8, "velocidade_ataque_pct": 4.1} if e == "arma" else {"vida_maxima": 12, "geracao_de_mana_pct": 6.7, "custo_menor_pct": 4.0}).merged({"elemento": "frio"} if e == "arma" else {}))
		var f := FichaDoHeroi.new()
		add_child(f)
		f.size = tamanho
		await f.abrir(h)
		for i in h.bolsa.size():
			f._tocar_na_bolsa(i) if i != f._escolha else f.atualizar()
			await get_tree().process_frame
			for b: Control in [f._quadro, f._vestir, f._sucata, f._ordenar, f._nome, f._rolo]:
				confere(Rect2(Vector2.ZERO, tamanho).encloses(b.get_global_rect()), "%s: %s sai da tela com %s: %s" % [tamanho, b.name, Itens.nome(h.bolsa[i]), b.get_global_rect()])
		# a letra é sempre a inteira
		h.bolsa = [Itens.feita("peito", 20, "aco_do_copista", "raro", {"armadura": 7, "cura_da_pocao_pct": 6.3})] as Array[Dictionary]
		f._tocar_na_bolsa(0)
		await get_tree().process_frame
		confere(f._linhas._corpo() >= 24, "%s: letra %d numa Rara" % [tamanho, f._linhas._corpo()])
		for e: String in {"arma": 0, "cabeca": 0, "peito": 0, "bracos": 0, "pernas": 0, "pes": 0}:
			var todas := {}
			for campo: String in Dados.tabela("pecas")["linhas"]:
				if e in Dados.tabela("pecas")["linhas"][campo].get("sai_em", []):
					todas[campo] = 90
			h.equipado[e] = Itens.feita(e, 60, "pa_de_cova" if e == "arma" else "aco_do_copista", "lendario", todas)
		f.mostrar_aba("Herói")
		for i in 3:
			f._arrumar()
			await get_tree().process_frame
		confere(Rect2(Vector2.ZERO, tamanho).encloses(f._dos_atributos.get_global_rect()), "%s: a página do herói passa da tela: %s" % [tamanho, f._dos_atributos.get_global_rect()])
		f.queue_free()
		await get_tree().process_frame
