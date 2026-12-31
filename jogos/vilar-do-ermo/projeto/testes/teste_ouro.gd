extends CasoDeJornada
## Ouro e Ferro: de onde vêm, o que compram e o que fica no save (livro/ouro-e-mosteiro.md).

var _o: Dictionary = Dados.tabela("ouro")


func _heroi(ouro := 0, ferro := 0) -> Heroi:
	var h := Heroi.new()
	h.ouro = ouro
	h.ferro = ferro
	return h


func _peca(rara: String, poder: int, encaixe := "peito", extras := {}) -> Dictionary:
	return Itens.feita(encaixe, poder, "baculo" if encaixe == "arma" else "aco_do_copista", rara, extras)


# --- critério 1: de onde vem ---

func teste_quem_cai_da_o_ouro_da_tabela() -> void:
	await _abrir()
	_exercito(0)
	_sem_gente()
	for caso: Array in [["cepo", 2, true], ["capataz", 20, false], ["estevao", 80, false]]:
		var antes := j.heroi.ouro
		var avisos: Array = []
		var ouve := func(q: int, _d: Vector3, calado: bool) -> void: avisos.append([q, calado])
		Eventos.ouro_ganho.connect(ouve)
		var c := _boneco(caso[0], j.frade.position + Vector3(3, 0, 0))
		c.apanhar(99999, j.frade)
		await _passos(2)
		Eventos.ouro_ganho.disconnect(ouve)
		igual([j.heroi.ouro - antes, avisos], [caso[1], [[caso[1], caso[2]]]], "%s: ouro e aviso (calado?)" % caso[0])
	await _fechar()


## 2 x 1,15 x 1,25 não é inteiro: as frações juntam-se, e no fim a conta dá certa.
func teste_ouro_cresce_com_a_forca_a_dificuldade_e_as_botas() -> void:
	var h := _heroi()
	h.equipado["pes"] = _peca("magico", 20, "pes", {"xp_e_ouro_pct": 5.0})
	var medida := {"ouro": 1.25}
	igual(snappedf(Precos.da_queda("comum", 1, medida, h), 0.0001), snappedf(2.0 * 1.15 * 1.25 * 1.05, 0.0001), "força 1, Difícil, botas de 5%")
	for i in 1000:
		h.ganhar_ouro(Precos.da_queda("comum", 1, medida, h))
	igual(h.ouro, 3018, "mil quedas")
	igual(Dificuldade.de("dificil")["ouro"], 1.25, "Difícil")
	h.ganhar_ouro(5000000.0)
	igual(h.ouro, 999999, "o máximo")


func teste_baus_pagam_e_o_evento_tambem() -> void:
	await _abrir()
	for caso: Array in [["bau_de_campo", 0, 30], ["bau_de_quarteirao", 0, 40], ["bau_de_quarteirao", 4, 64]]:
		var antes := j.heroi.ouro
		j.despojos.bau(caso[0], j.frade.position, caso[1])
		igual(j.heroi.ouro - antes, caso[2], "%s, força %d" % [caso[0], caso[1]])
	var tinha := j.heroi.ouro
	j.despojos.pagar("evento", 0, j.frade.position)
	igual(j.heroi.ouro - tinha, 40, "evento")
	await _fechar()


func teste_cidade_paga_so_na_primeira_vez() -> void:
	await _abrir()
	_exercito(3)
	var antes := j.heroi.ouro
	_vencer_ate_o_dobre("casal_do_souto")
	var c: Conquista = j.conquistas["casal_do_souto"]
	var dos_grupos := j.heroi.ouro - antes
	c.etapa = Conquista.Etapa.TOMADA
	c.dobre_completo.emit(c)
	igual([j.heroi.ouro - antes - dos_grupos, j.despojos.pendente["ouro"]], [50, 50], "50 x peso 1, e o cartão sabe")
	while j.despojos.pendente.has("itens"):
		j.despojos.ficar_com(0)
	antes = j.heroi.ouro
	for i in 60 * 10:  # dez minutos: a fortaleza vencida não rende sozinha
		j._passo_dos_eventos(1.0)
	igual(j.heroi.ouro, antes, "nada mais sem lutar")
	await _fechar()


func teste_morrer_nao_tira_ouro() -> void:
	await _abrir()
	_exercito(0)
	j.heroi.ouro = 77
	j.heroi.ferro = 5
	j._morreu()
	j._voltar()
	igual([j.heroi.ouro, j.heroi.ferro], [77, 5], "ouro e Ferro")
	await _fechar()


# --- a tabela dos preços ---

func teste_precos_sao_os_do_livro() -> void:
	# [raridade, Poder, vende, compra, desmancha, melhorias (ouro, Ferro), troca 1ª, 2ª, 5ª]
	for t: Array in [["comum", 10, 8, 40, 1, [385, 13], []], ["magico", 10, 20, 100, 2, [385, 13], [[100, 2], [150, 3], [400, 8]]],
			["magico", 20, 40, 200, 2, [635, 20], [[200, 4], [300, 6], [800, 16]]], ["raro", 20, 120, 600, 5, [953, 20], [[300, 4], [450, 6], [1200, 16]]],
			["raro", 30, 180, 900, 5, [], [[450, 6], [675, 9], [1800, 24]]], ["lendario", 30, 540, 2700, 12, [], [[600, 6], [900, 9], [2400, 24]]]]:
		var qual := "%s de Poder %d" % [t[0], t[1]]
		var item := _peca(t[0], t[1])
		igual([Precos.venda(item), Precos.compra(item), Precos.desmancha(item)], [t[2], t[3], t[4]], qual)
		if not (t[5] as Array).is_empty():
			var h := _heroi(9999, 99)
			while Oficina.melhorar(h, item):
				pass
			igual([9999 - h.ouro, 99 - h.ferro], t[5], "%s: as cinco melhorias" % qual)
		else:
			confere(Oficina.parada(_heroi(0, 0), item) != "", "%s: já no teto" % qual)
		item = _peca(t[0], t[1])
		for i in (t[6] as Array).size():
			item["trocas"] = [0, 1, 4][i]
			igual(Precos.trocar(item), Vector2i(t[6][i][0], t[6][i][1]), "%s: troca nº %d" % [qual, [1, 2, 5][i]])


# --- a peça melhorada (critério 5) ---

func teste_melhorar_cinco_vezes_soma_dez_e_a_cara_nao_muda() -> void:
	var h := _heroi(99999, 999)
	var item := _peca("raro", 17, "pernas", {"vida_maxima": 9.0, "cura_da_pocao_pct": 6.1})
	var cara := Itens.modelo(item)
	var nome := Itens.nome(item)
	h.guardar(item)
	for i in 5:
		confere(Oficina.melhorar(h, item), "a %dª" % (i + 1))
	igual([item["poder"], item["melhorias"], Oficina.melhorar(h, item)], [27, 5, false], "Poder, melhorias, e a sexta não há")
	igual([Itens.modelo(item), Itens.nome(item)], [cara, nome], "a cara e o nome")
	igual(item["fixa"], {"reducao_dano_pct": Itens.arredondar("reducao_dano_pct", 3.4 * 27 / 17.0), "armadura": Itens.arredondar("armadura", 10.0 * 27 / 17.0)}, "a fixa cresce com o Poder, desde a nascença")
	igual(item["extras"], {"vida_maxima": Itens.arredondar("vida_maxima", 9.0 * 1.14 / 0.94), "cura_da_pocao_pct": Itens.arredondar("cura_da_pocao_pct", 6.1 * 1.14 / 0.94)}, "as sorteadas, pela conta delas")
	igual(JSON.stringify(item["de"]), JSON.stringify({"poder": 17, "fixa": {"reducao_dano_pct": 3.4, "armadura": 10.0}, "extras": {"vida_maxima": 9.0, "cura_da_pocao_pct": 6.1}}), "como nasceu")
	confere(Itens.serve(JSON.parse_string(JSON.stringify(item))), "o save aceita-a")
	igual(Precos.desmancha(item), 5 + floori(int(item["ferro"]) / 2.0), "desmanchar devolve metade do Ferro")
	var perto := _peca("magico", 29)
	igual([Oficina.melhorada(h, perto)["poder"], Oficina.melhorar(h, perto), perto["poder"], Oficina.melhorar(h, perto)], [30, true, 30, false], "o último passo dá só o que falta")


func teste_sem_ouro_ou_sem_ferro_nao_melhora() -> void:
	for bolso: Array in [[19, 9], [999, 0]]:
		var h := _heroi(bolso[0], bolso[1])
		var item := _peca("magico", 10)
		igual([Oficina.melhorar(h, item), h.ouro, h.ferro, item], [false, bolso[0], bolso[1], _peca("magico", 10)], "nada muda")


# --- trocar linha (critério 6) ---

func teste_trocar_linha_so_na_mesma_e_mais_caro() -> void:
	var h := _heroi(99999, 999)
	var item := _peca("raro", 20, "bracos", {"dano_pct": 5.0, "critico_chance_pct": 1.5})
	h.guardar(item)
	var preco := Precos.trocar(item)
	igual(Oficina.trocaveis(item), ["dano_pct", "critico_chance_pct"] as Array[String], "da primeira vez, qualquer uma")
	confere(Oficina.pagar_troca(h, item, "dano_pct", 3), "pagou")
	igual([99999 - h.ouro, 999 - h.ferro], [preco.x, preco.y], "o preço")
	var tres := Oficina.a_escolher(item)
	igual(tres.size(), 3, "três linhas")
	var vistos := {}
	for t: Array in tres:
		confere(not vistos.has(t[0]) and t[0] != "critico_chance_pct", "%s repete-se" % t[0])
		vistos[t[0]] = true
		var f := Itens.faixa(t[0], 20)
		confere(t[1] >= Itens.arredondar(t[0], f.x) and t[1] <= Itens.arredondar(t[0], f.y), "%s fora da faixa: %s" % t)
	igual([item["extras"], Oficina.pagar_troca(h, item, "dano_pct", 9)], [{"dano_pct": 5.0, "critico_chance_pct": 1.5}, false], "nada muda até escolher, e não se paga outra vez")
	Oficina.escolher(h, item, 1)
	igual([item["extras"].keys(), item["extras"][tres[1][0]], Oficina.a_escolher(item)], [[tres[1][0], "critico_chance_pct"], tres[1][1], []], "a escolhida entra no lugar da antiga")
	igual(Oficina.trocaveis(item), [tres[1][0]] as Array[String], "da segunda, só a mesma")
	igual(Precos.trocar(item).x, roundi(preco.x * 1.5), "e custa metade mais")
	confere(not Oficina.pagar_troca(h, item, "critico_chance_pct", 3), "a outra não se troca")
	Oficina.pagar_troca(h, item, tres[1][0], 4)
	var tinha: Dictionary = item["extras"].duplicate()
	Oficina.escolher(h, item, -1)
	igual(item["extras"], tinha, "ficar com a antiga")


func teste_nenhuma_nova_sai_igual_a_antiga() -> void:
	var iguais := 0
	for acaso in 300:
		var h := _heroi(99999, 999)
		var item := _peca("raro", 20, "bracos", {"dano_pct": 5.0, "critico_chance_pct": 1.5})
		Oficina.pagar_troca(h, item, "dano_pct", acaso)
		for t: Array in Oficina.a_escolher(item):
			iguais += int(t[0] == "dano_pct" and is_equal_approx(t[1], 5.0))
	igual(iguais, 0, "opções novas iguais à antiga")


func teste_linha_trocada_depois_de_melhorar_vale_o_poder_de_agora() -> void:
	var h := _heroi(99999, 999)
	var item := _peca("magico", 10, "cabeca", {"mana_maxima": 6.0})
	Oficina.melhorar(h, item)
	Oficina.melhorar(h, item)
	Oficina.pagar_troca(h, item, "mana_maxima", 1)
	var nova: Array = Oficina.a_escolher(item)[0]
	var vale := Oficina.valor_agora(item, nova)
	Oficina.escolher(h, item, 0)
	igual([item["de"]["extras"], item["extras"]], [{nova[0]: nova[1]}, {nova[0]: vale}], "nasce no Poder 10 e vale no 14")
	igual(vale, Itens.arredondar(nova[0], float(nova[1]) * ((0.6 + 0.02 * 14) / (0.6 + 0.02 * 10))), "a conta")


# --- a banca (critérios 3 e 4) ---

func teste_banca_tem_seis_uma_por_encaixe_com_as_duas_novas() -> void:
	for semente in 60:
		var b := Banca.new()
		b.renovar(semente, semente % 4, 1 + semente % 9)
		igual(b.pecas.map(func(i: Dictionary) -> String: return i["encaixe"]), Array(Itens.ENCAIXES), "uma por encaixe")
		var raras := b.pecas.map(func(i: Dictionary) -> String: return i["raridade"])
		igual([raras.count("raro"), raras.count("magico")], [1, 5], "1 Rara e 5 Mágicas")
		var familias := b.pecas.map(func(i: Dictionary) -> String: return i["familia"])
		confere(familias.has("couro_da_cova") and familias.has("manto_de_finados"), "falta uma das novas: %s" % [familias])
		if semente % 4 == 0:
			igual([familias.count("couro_da_cova"), familias.count("manto_de_finados")], [1, 1], "antes da primeira cidade, só uma de cada")
		for i in b.pecas:
			confere(int(i["poder"]) <= Itens.teto_da_queda(1 + semente % 9) and Itens.serve(i), "Poder das quedas")


func teste_banca_nao_muda_ao_sair_e_entrar_e_muda_com_o_relogio_e_a_cidade() -> void:
	await _abrir()
	var b := j.mosteiro.banca
	igual([b.pecas.size(), b.falta_s > 590.0], [6, true], "montada ao abrir")
	var antes := b.pecas.duplicate(true)
	j.mosteiro.passo(300.0)
	igual(b.pecas, antes, "a meio do relógio")
	var d: Dictionary = JSON.parse_string(JSON.stringify(j.to_dict()))
	var falta := b.falta_s
	await _fechar()
	await _abrir({"salvo": Guardar.entender(Guardar.arrumar(d, {}))})
	b = j.mosteiro.banca
	igual(JSON.stringify(b.pecas), JSON.stringify(JSON.parse_string(JSON.stringify(antes))), "fechar e abrir")
	confere(absf(b.falta_s - falta) < 0.2, "o relógio também: %s" % b.falta_s)
	j.mosteiro.passo(301.0)
	confere(b.pecas != antes and b.falta_s > 595.0, "dez minutos: outra banca")
	antes = b.pecas.duplicate(true)
	_exercito(3)
	_tomar("casal_do_souto")
	confere(b.pecas != antes, "cidade tomada: outra banca")
	await _fechar()


func teste_comprar_e_vender_a_mesma_perde_ouro() -> void:
	var h := _heroi(1000)
	var b := Banca.new()
	b.renovar(3, 1, 4)
	var item := b.pecas[2]
	var preco := Precos.compra(item)
	igual([b.comprar(h, 2), h.ouro, b.pecas[2], h.bolsa], [true, 1000 - preco, {}, [item]], "comprou, e o lugar fica vazio")
	igual(b.comprar(h, 2), false, "não há outra")
	igual([b.vender(h, item), h.bolsa.size()], [preco / 5, 0], "vende por um quinto")
	confere(h.ouro < 1000, "sobra menos do que antes")
	igual([b.recomprar(h, 0), h.ouro, h.bolsa], [true, 1000 - preco, [item]], "recompra pelo mesmo preço")
	h.ouro = 0
	igual([b.comprar(h, 0), b.pecas[0].is_empty()], [false, false], "sem ouro, não compra")


func teste_recompra_guarda_as_ultimas_seis() -> void:
	var h := _heroi()
	var b := Banca.new()
	for i in 8:
		h.guardar(_peca("comum", 10 + i))
	b.vender_ate(h, "comum")
	igual(b.vendidas.map(func(v: Dictionary) -> int: return v["item"]["poder"]), [17, 16, 15, 14, 13, 12], "as seis últimas")


# --- trancar e muitas (critério 7) ---

func teste_trancada_ou_vestida_sobrevive_as_muitas() -> void:
	for quem: String in ["aldara", "rui"]:
		var h := _heroi()
		for rara: String in ["comum", "magico", "raro", "comum", "magico"]:
			h.guardar(_peca(rara, 10))
		h.vestir(0)
		h.trancar(h.bolsa[0], true)
		var trancada := h.bolsa[0]
		var b := Banca.new()
		var rende := b.vender_ate(h, "magico") if quem == "aldara" else Oficina.desmanchar_ate(h, "magico")
		igual([h.bolsa.map(func(i: Dictionary) -> String: return i["raridade"]), h.equipado.size()], [["magico", "raro"], 1], "%s: ficam a trancada, a Rara e a vestida" % quem)
		igual([h.ouro, h.ferro, rende], [28, 0, 28] if quem == "aldara" else [0, 3, 3], "%s: o que rendeu" % quem)
		igual([b.vender(h, trancada), Oficina.desmanchar(h, trancada), b.vender(h, h.equipado["peito"]), Oficina.desmanchar(h, h.equipado["peito"])], [0, 0, 0, 0], "nem uma a uma")
		h.trancar(trancada, false)
		confere(b.vender(h, trancada) > 0, "destrancada, vende-se")


func teste_marcada_para_sucata_vai_no_malho_e_so_no_malho() -> void:
	var h := _heroi()
	for rara: String in ["raro", "raro", "comum"]:
		h.guardar(_peca(rara, 10))
	h.trancar(h.bolsa[0], true)
	h.marcar_sucata(h.bolsa[0], true)
	confere(Itens.e_sucata(h.bolsa[0]) and not Itens.trancada(h.bolsa[0]), "marcar destranca")
	igual([h.soltas_ate("comum").size(), h.soltas_ate("comum", true).size()], [1, 2], "a mercadora não leva a marcada")
	h.trancar(h.bolsa[0], true)
	confere(not Itens.e_sucata(h.bolsa[0]), "trancar desmarca")
	h.marcar_sucata(h.bolsa[1], true)
	Oficina.desmanchar_ate(h, "magico")
	igual(h.bolsa.size(), 1, "fica só a trancada")
	h.marcar_sucata(h.bolsa[0], true)
	var volta: Dictionary = JSON.parse_string(JSON.stringify(h.bolsa[0]))
	confere(Itens.e_sucata(volta), "a marca volta do save")
	h.vestir(0)
	confere(not Itens.e_sucata(h.equipado["peito"]), "vestir desmarca")


func teste_bau_de_40_guarda_e_devolve() -> void:
	var h := _heroi()
	for i in 41:
		h.guardar(_peca("comum", 10))
		igual(h.mudar_de_monte(h.bolsa[-1]), i < 40, "a %dª no baú" % (i + 1))
	igual([h.bau.size(), h.bolsa.size()], [40, 1], "baú cheio: a peça fica na bolsa")
	var primeira := h.bau[0]
	igual([h.mudar_de_monte(primeira), h.bau.size(), h.bolsa.size()], [true, 39, 2], "e volta")
	confere(is_same(h.bolsa[-1], primeira), "é a mesma")


# --- o save (critério 8) ---

func teste_fechar_e_abrir_guarda_tudo_e_as_tres_linhas_a_espera() -> void:
	await _abrir()
	var h := j.heroi
	h.ouro = 1234
	h.ferro = 56
	var item := _peca("raro", 20, "bracos", {"dano_pct": 5.0, "critico_chance_pct": 1.5})
	h.guardar(item)
	h.guardar(_peca("lendario", 30, "cabeca"))
	h.mudar_de_monte(h.bolsa[1])
	h.trancar(item, true)
	Oficina.pagar_troca(h, item, "dano_pct", 7)
	j.mosteiro.receber("aldara")
	var em_texto := func(x: Heroi) -> String: return JSON.stringify(JSON.parse_string(JSON.stringify([x.ouro, x.ferro, x.bau, x.bolsa, x.equipado])))
	var antes: String = em_texto.call(h)
	Guardar.apagar()
	Guardar.gravar(j.to_dict())
	await _fechar()
	await _abrir({"salvo": Guardar.ler()})
	igual(em_texto.call(j.heroi), antes, "ouro, Ferro, baú, bolsa e a peça a meio da troca")
	igual(Oficina.a_escolher(j.heroi.bolsa[0]).size(), 3, "as três à espera")
	igual(j.mosteiro.visitas.keys(), ["aldara"], "já conhece a Aldara")
	Guardar.apagar()
	await _fechar()


func teste_a_tinta_do_save_velho_vira_ouro() -> void:
	for arquivo: String in ["salvo_v2_no_meio", "salvo_v2_vale_zerado", "salvo_v4_nivel_8", "salvo_v5"]:
		var cru: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://testes/%s.json" % arquivo))
		var tinta := 0
		if int(cru["versao"]) >= 3:
			tinta = 37
			cru["herois"][cru["heroi"]]["tinta"] = tinta
		var d := Guardar.migrar(cru)
		var h: Dictionary = d["herois"][d["heroi"]]
		igual([int(d["versao"]), int(h["ouro"]), int(h["ferro"]), h.has("tinta")], [int(Dados.tabela("rpg")["salvar"]["versao"]), tinta, 0, false], arquivo)
		await _abrir({"salvo": Guardar.da_partida(d)})
		igual([j.heroi.ouro, j.heroi.ferro, j.heroi.bau.size(), j.heroi.guardadas.size(), j.mosteiro.banca.pecas.size()], [tinta, 0, 0, 0, 6], "%s aberto" % arquivo)
		for item: Dictionary in j.heroi.bolsa + j.heroi.equipado.values():
			igual([Oficina.nascenca(item)["poder"], Oficina.nascenca(item)["fixa"]], [int(item["poder"]), item["fixa"]], "%s: nasceu como está" % arquivo)
			if Oficina.parada(j.heroi, item) == "":
				j.heroi.ouro = 9999
				j.heroi.ferro = 99
				confere(Oficina.melhorar(j.heroi, item) and Itens.serve(item), "%s: melhora-se" % arquivo)
		await _fechar()


# --- a visita ---

func teste_uma_fala_por_visita_e_a_certa() -> void:
	await _abrir()
	var m := j.mosteiro
	j.heroi.ouro = 99999
	j.heroi.ferro = 999
	j.heroi.guardar(_peca("magico", 10))
	for quem in Mosteiro.GENTE:
		var falas: Dictionary = TextosDoMosteiro.FALAS[quem]
		igual(m.receber(quem), falas["primeira"], "%s: a primeira" % quem)
		igual(m.receber(quem), falas["chegar"], "%s: ao chegar" % quem)
		j.mortes += 1
		igual(m.receber(quem), falas["caiu"], "%s: caiu" % quem)
		j.heroi.ja_tomou.append("lugar_" + quem)
		igual(m.receber(quem), falas["tomou"], "%s: tomou" % quem)
	j.heroi.ouro = 0
	j.heroi.ferro = 0
	m.receber("rui")
	m.receber("aldara")
	igual([m.receber("aldara"), m.receber("rui")], [TextosDoMosteiro.FALAS["aldara"]["sem_nada"], TextosDoMosteiro.FALAS["rui"]["sem_nada"]], "não chega para nada")
	await _fechar()


func teste_o_botao_muda_ao_pe_de_cada_um() -> void:
	await _abrir()
	_exercito(0)
	_sem_gente()
	j.sem_luta = 9.0
	var pediu: Array = []
	var ouve := func(q: String) -> void: pediu.append(q)
	Eventos.patio_abriu.connect(ouve)
	for quem: String in ["aldara", "rui", "bau"]:
		j.frade.position = j.mosteiro.onde(quem) + Vector3(0, 0, 1.2)
		j.sem_luta = 9.0
		igual([j.uso_aqui(), j.usar_aqui()], [TextosDoMosteiro.BOTAO[quem], true], quem)
	igual(pediu, ["aldara", "rui", "bau"], "o que abriu")
	j.sem_luta = 0.0
	igual(j.uso_aqui(), "", "em luta, nada")
	Eventos.patio_abriu.disconnect(ouve)
	await _fechar()


# --- as armaduras novas só depois da primeira cidade ---

func teste_as_novas_caem_a_partir_da_primeira_cidade() -> void:
	var sorte := RandomNumberGenerator.new()
	sorte.seed = 5
	for cidades: int in [0, 1]:
		var vistas := {}
		for i in 800:
			vistas[Itens.sortear(sorte, 10, "comum", "peito", cidades)["familia"]] = true
		igual([vistas.has("couro_da_cova"), vistas.has("manto_de_finados")], [cidades > 0, cidades > 0], "%d cidades" % cidades)


func teste_linhas_proprias_das_novas() -> void:
	for t: Array in [["cabeca", "couro_da_cova", "critico_chance_pct", 3.0, 8.0], ["peito", "couro_da_cova", "armadura", 56.0, 56.0], ["bracos", "couro_da_cova", "roubo_de_vida_pct", 2.0, 4.0],
			["pernas", "couro_da_cova", "velocidade_ataque_pct", 4.0, 12.0], ["pes", "couro_da_cova", "velocidade_ao_andar_pct", 4.0, 4.0], ["cabeca", "manto_de_finados", "mana_maxima", 10.0, 8.0],
			["peito", "manto_de_finados", "custo_menor_pct", 2.0, 16.0], ["bracos", "manto_de_finados", "habilidade_pct", 6.0, 4.0], ["pernas", "manto_de_finados", "cura_da_pocao_pct", 5.0, 12.0],
			["pes", "manto_de_finados", "mana_por_abate", 2.0, 4.0]]:
		var item := Itens.feita(t[0], 20, t[1])
		igual([Itens.valor(item, t[2]), Itens.valor(item, "armadura")], [t[3], t[4]], Itens.nome(item))
