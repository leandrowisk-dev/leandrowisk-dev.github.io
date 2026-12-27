extends CasoDeJornada
## O primeiro prêmio de cidade ensina os dois poderes recusados, e o Rui abre uma vez já em Gravar (livro/lendarios-e-ultimate.md, "Decidido em 26/12").


func _poderes_a_vista() -> Dictionary:
	var saida := {}
	for i: Dictionary in j.despojos.pendente["itens"]:
		saida[Poderes.da_peca(i)] = Poderes.sorte_da_peca(i)
	return saida


## Toca-se na `qual` e o resto do prêmio (cajado) escolhe-se sem olhar.
func _ficar(qual: int) -> void:
	j.despojos.ficar_com(qual)
	while j.despojos.pendente.has("itens"):
		j.despojos.ficar_com(0)
	j.despojos.pendente = {}


func _sem(d: Dictionary, id: String) -> Dictionary:
	var outro := d.duplicate()
	outro.erase(id)
	return outro


func teste_o_primeiro_premio_ensina_as_duas_recusadas_com_a_sorte_mostrada() -> void:
	await _abrir()
	j.despojos.premiar("casal_do_souto", 0)
	var tres := _poderes_a_vista()
	confere(j.despojos.ensina(), "a tela avisa antes")
	_ficar(1)
	igual(j.heroi.livro, _sem(tres, "mao_que_marca"), "as duas recusadas, com a sorte da tela; a escolhida fica na peça")
	igual([j.heroi.livro.size(), j.heroi.livro_ensinado], [2, true], "duas, e a marca")
	j.despojos.premiar("vilar_do_ermo", 1)
	confere(not j.despojos.ensina(), "a segunda cidade já não ensina")
	_ficar(0)
	igual(j.heroi.livro.size(), 2, "o Livro não cresce com a segunda")
	await _fechar()


func teste_repetido_no_livro_fica_a_melhor_sorte() -> void:
	await _abrir()
	j.heroi.livro = {"estouro_em_cadeia": 2.0, "dois_de_uma_vez": -1.0}  # melhor e pior do que qualquer sorteio
	j.despojos.premiar("casal_do_souto", 0)
	var tres := _poderes_a_vista()
	_ficar(1)
	igual(j.heroi.livro, {"estouro_em_cadeia": 2.0, "dois_de_uma_vez": tres["dois_de_uma_vez"]}, "a melhor de cada")
	await _fechar()


func teste_o_cajado_de_brasa_ou_geada_nao_ensina() -> void:
	await _abrir()
	j.despojos.premiar("casal_do_souto", 0)
	j.despojos.ficar_com(0)
	confere(j.despojos.pendente.has("itens") and not j.despojos.ensina(), "os cajados não ensinam")
	j.despojos.pendente = {"lugar": "casal_do_souto", "itens": j.despojos.pendente["itens"]}
	j.heroi.livro_ensinado = false
	j.heroi.livro = {}
	j.despojos.ficar_com(0)
	igual([j.heroi.livro, j.heroi.livro_ensinado], [{}, false], "prêmio sem poder não gasta a marca")
	await _fechar()


## Um jogo já salvo, de antes do Livro e com o vale por acabar: não tem a marca, e o próximo prêmio ensina, seja qual for a cidade.
func teste_jogo_ja_salvo_aprende_no_proximo_premio_e_so_uma_vez() -> void:
	var cru: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://testes/salvo_v8_casal.json"))
	confere(not cru["herois"]["h1"].has("livro_ensinado"), "o save é de antes da regra")
	await _abrir({"salvo": Guardar.entender(cru)})
	confere(not j.heroi.livro_ensinado and not j.heroi.ja_tomou.is_empty(), "sem marca, e com cidades tomadas")
	j.despojos.pendente = {}
	var antes := j.heroi.livro.duplicate()
	j.despojos.premiar("pedralva", 2)
	var tres := _poderes_a_vista()
	_ficar(2)
	for id: String in _sem(tres, tres.keys()[2]):
		confere(not antes.has(id) and j.heroi.livro.get(id, -1.0) == tres[id], "aprendeu %s" % id)
	igual(j.heroi.livro.size(), antes.size() + 2, "mais dois")
	var d := j.to_dict()
	d.merge({"conselhos": ["gravar"], "venceu": false})
	await _fechar()
	var arquivo: Dictionary = JSON.parse_string(JSON.stringify(Guardar.arrumar(d, {})))
	await _abrir({"salvo": Guardar.entender(arquivo)})
	igual([j.heroi.livro_ensinado, j.heroi.livro.size()], [true, antes.size() + 2], "a marca volta do save")
	j.despojos.premiar("pedralva", 2)
	confere(not j.despojos.ensina(), "e não ensina outra vez")
	await _fechar()
	arquivo["herois"]["h1"]["livro_ensinado"] = "sim"
	await _abrir({"salvo": Guardar.entender(arquivo)})
	igual(j.heroi.livro_ensinado, false, "marca que não se entende: como se não houvesse")
	await _fechar()


## Um save da B3 deve uma escolha por cidade: a primeira ensina, as outras não.
func teste_escolhas_em_divida_so_a_primeira_ensina() -> void:
	await _abrir({"salvo": Guardar.entender(JSON.parse_string(FileAccess.get_file_as_string("res://testes/salvo_v8_vale_lendaria.json")))})
	j.despojos.pendente = {}
	confere(j.heroi.a_escolher.size() >= 2, "deve mais de uma")
	j.despojos.escolha_devida()
	var tres := _poderes_a_vista()
	confere(j.despojos.ensina(), "a primeira ensina")
	j.despojos.ficar_com(0)
	igual(j.heroi.livro, _sem(tres, "estouro_em_cadeia"), "as recusadas")
	j.despojos.escolha_devida()
	confere(not j.despojos.ensina(), "a segunda não")
	j.despojos.ficar_com(0)
	igual(j.heroi.livro.size(), 2, "ficam duas")
	await _fechar()


func teste_a_tela_do_premio_diz_que_os_outros_ficam_no_livro() -> void:
	await _abrir()
	var hud := Hud.new()
	add_child(hud)
	await get_tree().process_frame
	j.despojos.premiar("casal_do_souto", 0)
	for sim: bool in [true, false]:
		hud.escolha.abrir_pecas("Casal do Souto", j.despojos.pendente["itens"], j.heroi, "", 90, false, sim)
		igual(hud.escolha._sub.text.contains("ficam no Livro"), sim, "a frase, quando ensina é %s" % sim)
	hud.escolha.abrir_pecas("Casal do Souto", j.despojos.pendente["itens"], j.heroi, "", 0, true, true)
	confere(hud.escolha._sub.text.contains("ficam no Livro"), "também na escolha em dívida")
	hud.queue_free()
	await _fechar()


# --- o Rui abre uma vez em Gravar ---

func _rara(encaixe: String, poder := 20) -> Dictionary:
	return Itens.feita(encaixe, poder, "couro_do_coveiro", "raro")


func teste_a_peca_e_o_poder_por_onde_se_comeca() -> void:
	var h := Heroi.new()
	h.livro = {"dois_de_uma_vez": 0.5, "fila_sem_fim": 0.5}
	h.ouro = 300
	h.ferro = 4
	igual(Oficina.primeira_gravacao(h), [], "sem peça que aceite")
	h.guardar(_rara("peito", 20))
	igual(Oficina.primeira_gravacao(h), [h.bolsa[0], "dois_de_uma_vez"], "a da bolsa; o Cortejo ainda não abriu, e o poder dele não se oferece")
	h.equipado["pernas"] = _rara("pernas", 10)
	h.equipado["pes"] = _rara("pes", 20)
	igual(Oficina.primeira_gravacao(h)[0]["encaixe"], "pes", "antes a vestida, e a de mais Poder")
	h.ferro = 3
	igual(Oficina.primeira_gravacao(h)[0]["encaixe"], "pernas", "só a que se pode pagar")
	h.ferro = 0
	igual(Oficina.primeira_gravacao(h), [], "sem Ferro, nada")
	h.ferro = 99
	h.equipado["pes"] = Poderes.por(Itens.feita("pes", 20, "couro_do_coveiro", "lendario"), "dois_de_uma_vez", 0.1)
	igual(Oficina.primeira_gravacao(h), [], "já veste esse poder")


func teste_rui_abre_uma_vez_em_gravar_e_um_toque_grava() -> void:
	await _abrir()
	var c := Conselhos.new()
	c.jornada = j
	var hud := Hud.new()
	add_child(hud)
	await get_tree().process_frame
	j.heroi.livro = {"dois_de_uma_vez": 0.5}
	j.heroi.guardar(_rara("peito"))
	j.heroi.vestir(0)
	igual([c.de_gravar(), c.vistos], [[], []], "sem com que pagar: espera a próxima visita")
	j.heroi.ouro = 300
	j.heroi.ferro = 4
	var par := c.de_gravar()
	igual([par.size(), "gravar" in c.vistos, c.de_gravar()], [2, true, []], "uma vez só")
	var rui: TelaDoRui = hud.patio["rui"]
	rui.abrir(j.heroi, j.mosteiro, Conselhos.DE_GRAVAR)
	rui.guiar(par[0], par[1])
	igual([rui.aba, is_same(rui.escolhida, par[0]), rui._fazer.disabled, rui._falta.text], [TelaDoRui.GRAVAR, true, false, ""], "peça, poder e preço prontos")
	rui._fazer.tocado.emit()
	igual([Poderes.da_peca(j.heroi.equipado["peito"]), j.heroi.ouro, j.heroi.ferro], ["dois_de_uma_vez", 0, 0], "gravou")
	igual(rui._fala.text, TelaDoRui.GRAVADO, "e a fala acompanha")
	c.vistos.clear()
	j.heroi.livro["ferro_preso"] = 0.5
	j.heroi.ouro = 9999
	j.heroi.ferro = 99
	j.heroi.equipado["pernas"] = _rara("pernas")
	igual(c.de_gravar(), [], "quem já gravou sozinho não precisa")
	c.free()
	hud.queue_free()
	await _fechar()


func teste_a_linha_por_escolher_vem_antes_do_guia() -> void:
	await _abrir()
	var c := Conselhos.new()
	c.jornada = j
	j.heroi.livro = {"dois_de_uma_vez": 0.5}
	j.heroi.ouro = 9999
	j.heroi.ferro = 99
	j.heroi.guardar(_rara("peito"))
	j.heroi.bolsa[0]["a_escolher"] = [["vida_maxima", 9.0]]
	igual([c.de_gravar(), c.vistos], [[], []], "o Rui abre em Trocar linha, e o guia espera")
	c.free()
	await _fechar()
