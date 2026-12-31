extends CasoDeJornada
## As telas do pátio pelo dedo: só os botões que o jogador vê (livro/ouro-e-mosteiro.md, "As telas").

var hud: Hud
var _toques := 0


func _na_tela(quem: String, fala := "") -> TelaDoPatio:
	if hud == null:
		hud = Hud.new()
		add_child(hud)
		await get_tree().process_frame
	var t: TelaDoPatio = hud.patio[quem]
	t.abrir(j.heroi, j.mosteiro, fala)
	await get_tree().process_frame
	return t


## Toca no botão visível com este nome ou texto. Falha se não houver ou estiver cinza.
func _tocar(t: TelaDoPatio, qual: String) -> void:
	_toques += 1
	for b: BotaoToque in t.find_children("*", "BotaoToque", true, false) + t.find_children("*", "CelaDeItem", true, false):
		if b.is_visible_in_tree() and (b.name == qual or b.text == qual) and not b.disabled:
			b.tocado.emit()
			return
	confere(false, "não há '%s' para tocar" % qual)


func _pronto() -> void:
	hud.queue_free()
	hud = null
	await _fechar()


func _encher(raras := 3) -> void:
	j.heroi.bolsa.clear()
	for i in 24:
		j.heroi.guardar(Itens.feita(Itens.ENCAIXES[i % 6], 10, "baculo" if i % 6 == 0 else "couro_do_coveiro", "raro" if i < raras else (["comum", "magico"][i % 2])))


## Critério 9: bolsa cheia esvazia-se em nove toques, contando o "Usar" de cada um, as abas e o Fechar.
func teste_bolsa_de_24_esvazia_em_poucos_toques() -> void:
	await _abrir()
	_encher(1)
	_toques = 1  # "Ferreiro"
	var rui := await _na_tela("rui")
	_tocar(rui, "Desmanchar até Mágicos")
	_tocar(rui, "Sim")
	_tocar(rui, "Fechar")
	igual([j.heroi.bolsa.size(), j.heroi.ferro], [1, 11 + 12 * 2], "ficou a Rara; 11 Comuns e 12 Mágicas")
	_toques += 1  # "Loja"
	var aldara := await _na_tela("aldara")
	_tocar(aldara, "Aba Vender")
	_tocar(aldara, "Peça 1")
	_tocar(aldara, "Fazer")
	_tocar(aldara, "Sim")
	igual([j.heroi.bolsa.size(), j.heroi.ouro], [0, 60], "vazia")
	confere(_toques <= 9, "%d toques" % _toques)
	await _pronto()


func teste_comprar_sao_dois_toques_e_recomprar_devolve() -> void:
	await _abrir()
	j.heroi.ouro = 5000
	var t := await _na_tela("aldara")
	var item := j.mosteiro.banca.pecas[2]
	var salvou := [0]
	t.mexeu.connect(func() -> void: salvou[0] += 1)
	_toques = 0
	_tocar(t, "Banca 3")
	_tocar(t, "Fazer")
	igual([_toques, is_same(j.heroi.bolsa[-1], item), j.heroi.ouro, salvou[0]], [2, true, 5000 - Precos.compra(item), 1], "comprada e salva")
	_tocar(t, "Aba Vender")
	_tocar(t, "Peça 1")
	_tocar(t, "Fazer")
	if item["raridade"] == "raro":
		_tocar(t, "Sim")
	igual(j.heroi.bolsa.size(), 0, "vendida")
	_tocar(t, "Aba Recomprar")
	_tocar(t, "Vendida 1")
	_tocar(t, "Fazer")
	confere(is_same(j.heroi.bolsa[-1], item), "voltou")
	_tocar(t, "Fechar")
	igual(j.mosteiro.banca.vendidas.size(), 0, "ao fechar, a recompra acaba")
	await _pronto()


func teste_rara_sozinha_pede_a_certeza_e_a_trancada_nao_sai() -> void:
	await _abrir()
	j.heroi.guardar(Itens.feita("peito", 10, "couro_da_cova", "raro"))
	for caso: Array in [["aldara", "Aba Vender"], ["rui", "Aba Desmanchar"]]:
		var t := await _na_tela(caso[0])
		_tocar(t, caso[1])
		_tocar(t, "Peça 1")
		_tocar(t, "Fazer")
		confere(t._pergunta.visible and not t._corpo.visible, "%s não perguntou" % caso[0])
		_tocar(t, "Voltar")
		igual([j.heroi.bolsa.size(), t._corpo.visible], [1, true], "voltou atrás")
		_tocar(t, "Trancar")
		confere(t._fazer.disabled and t._falta.text.begins_with("Trancada"), "trancada, o botão é cinza e diz porquê")
		_tocar(t, "Trancar")
	await _pronto()


func teste_sem_ouro_o_botao_e_cinza_e_diz_o_que_falta() -> void:
	await _abrir()
	j.heroi.guardar(Itens.feita("peito", 20, "couro_da_cova", "magico", {"armadura": 5.0}))
	var t := await _na_tela("aldara")
	_tocar(t, "Banca 1")
	confere(t._fazer.disabled and t._falta.text == "Faltam %d de ouro" % Precos.compra(j.mosteiro.banca.pecas[0]), "'%s'" % t._falta.text)
	igual(t.cor_do_preco(1), Estilo.PIOR, "vermelho")
	t = await _na_tela("rui")
	_tocar(t, "Aba Melhorar")
	_tocar(t, "Peça 1")
	igual(t._falta.text, "Faltam 40 de ouro e 2 de Ferro", "no Ferreiro")
	await _pronto()


## Peça, linha, "Trocar", escolher. As três já estão no save quando aparecem, e esperam se ele sair.
func teste_trocar_linha_sao_quatro_toques_e_salva_antes_de_mostrar() -> void:
	await _abrir()
	j.heroi.ouro = 9999
	j.heroi.ferro = 99
	j.heroi.guardar(Itens.feita("bracos", 20, "couro_da_cova", "raro", {"dano_pct": 5.0, "critico_chance_pct": 1.5}))
	var t := await _na_tela("rui")
	_tocar(t, "Aba Trocar linha")
	var no_save := []
	t.mexeu.connect(func() -> void: no_save.append([Oficina.a_escolher(JSON.parse_string(JSON.stringify(j.heroi.to_dict()))["bolsa"][0]).size(), t.find_children("Fica *", "BotaoToque", true, false).size()]))
	_toques = 0
	_tocar(t, "Peça 1")
	_tocar(t, "Linha dano_pct")
	_tocar(t, "Fazer")
	igual(no_save, [[3, 0]], "salvo com as três, antes de as mostrar")
	_tocar(t, "Fechar")
	t = await _na_tela("rui")
	igual([t.aba, t.escolhida["encaixe"]], ["Trocar linha", "bracos"], "volta à escolha que ficou")
	_tocar(t, "Fica 0")
	igual([_toques, j.heroi.bolsa[0]["extras"]], [5, {"dano_pct": 5.0, "critico_chance_pct": 1.5}], "ficou com a de antes")
	await _pronto()


## Critério 2.
func teste_nenhuma_tela_de_peca_diz_desfazer_nem_exp() -> void:
	await _abrir()
	_encher()
	j.heroi.vestir(0)
	for quem: String in ["aldara", "rui", "bau"]:
		var t := await _na_tela(quem)
		for aba: String in t._abas if not t._abas.is_empty() else {"": 0}:
			t.mostrar_aba(aba)
			t.escolher(j.heroi.bolsa[0])
			_sem_desfazer(t, quem + " " + aba)
		t.fechar_tela()
	hud.ficha.abrir(j.heroi)
	hud.ficha._tocar_na_bolsa(1)
	await get_tree().process_frame
	_sem_desfazer(hud.ficha._bolsa, "bolsa")
	await _pronto()


func _sem_desfazer(no: Control, onde: String) -> void:
	for c: Control in no.find_children("*", "Control", true, false):
		var texto: String = c.get_parsed_text() if c is RichTextLabel else str(c.get("text"))
		for proibido: String in ["Desfazer", " exp", "exp."]:
			confere(not texto.contains(proibido), "%s: '%s'" % [onde, texto])


## O malho ouve-se quando ele bate, e o gesto faz-se uma vez a cada chegada.
func teste_a_gente_do_patio_cumprimenta_quem_chega_e_o_malho_soa_na_batida() -> void:
	await _abrir()
	_exercito(0)
	_sem_gente()
	var g := GenteDoMosteiro.new(j)
	add_child(g)
	var ouviu := []
	var ouve := func(som: String, _o: Vector3) -> void: ouviu.append([som, (g.atores["rui"] as Ator).tempo])
	Eventos.no_patio_soou.connect(ouve)
	j.frade.position = j.mosteiro.onde("rui") + Vector3(0, 0, 12)
	await _passos(3)
	igual((g.atores["rui"] as Ator).acao, "idle", "ao longe, parado")
	j.frade.position = j.mosteiro.onde("rui") + Vector3(0, 0, 2.2)
	await _passos(4)
	igual((g.atores["rui"] as Ator).acao, "talk", "chegou")
	await _passos(100)
	igual([(g.atores["rui"] as Ator).acao, ouviu.size()], ["idle", 1], "uma vez só")
	confere(ouviu.size() == 1 and ouviu[0][0] == "malho" and absf(ouviu[0][1] - 0.63) < 0.02, "o som aos 0,63 s: %s" % [ouviu])
	confere(absf(wrapf((g.atores["rui"] as Ator).rotation.y - deg_to_rad(-45), -PI, PI)) < 0.01, "a 45 graus")
	Eventos.no_patio_soou.disconnect(ouve)
	g.queue_free()
	await _fechar()


func teste_melhorar_distingue_a_linha_da_peca_da_sorteada() -> void:
	await _abrir()
	var t := TelaDoRui.new()
	add_child(t)
	var bota := Itens.feita("pes", 20, "couro_do_coveiro", "raro")
	bota["extras"] = {"armadura": 7.0}
	j.heroi.guardar(bota)
	t.abrir(j.heroi, j.mosteiro, "")
	t.mostrar_aba(TelaDoRui.MELHORAR)
	t.escolher(bota)
	var nomes := t._compara._linhas.map(func(l: Array) -> String: return l[0])
	confere("Armadura da peça" in nomes and "Armadura do sorteio" in nomes, "duas armaduras com o mesmo nome: %s" % [nomes])
	t.queue_free()
	await _fechar()
