extends CasoDeJornada
## As três metas de Missões (sem-fim.md, passo 5): com qualquer save há três, cada uma diz o que fazer, o que dá e quanto falta; a
## cumprida avisa uma vez, fora da luta, e dá lugar a outra.

const PALAVRAS_FORA: Array[String] = ["hoje", "amanhã", "diári", "prazo", "acaba em", "expira", "últimas horas"]


func _metas() -> Array[Dictionary]:
	return Metas.do_vale(j)


func _quais() -> Array:
	return _metas().map(func(m: Dictionary) -> String: return m["qual"])


## O que toda meta tem de trazer, seja qual for o save.
func _boas(onde: String) -> void:
	var tres := _metas()
	igual(tres.size(), 3, "%s: três metas" % onde)
	var ids := {}
	for m in tres:
		ids[m["id"]] = true
		var dito := "%s, %s" % [onde, m["nome"]]
		confere(m["nome"] != "" and m["da"] != "" and m["diz"] != "" and not (m["ganha"] as Array).is_empty(), "%s: falta texto: %s" % [dito, m])
		confere(TelaDasMissoes.TIPOS.has(m["tipo"]), "%s: tipo sem desenho: %s" % [dito, m["tipo"]])
		confere(TelaDasMissoes.TIPOS[m["tipo"]][0] != "" or m.has("lugar") or Folhas.tem("luta", m["sinal"]), "%s: sem sinal" % dito)
		for g: Array in m["ganha"]:
			confere(Folhas.tem("luta", "s_" + g[0]), "%s: prêmio sem sinal: %s" % [dito, g])
		if m.has("de"):
			confere(int(m["de"]) > 0 and int(m["feitos"]) >= 0 and int(m["feitos"]) <= int(m["de"]), "%s: %s de %s" % [dito, m["feitos"], m["de"]])
		else:
			confere(m["relogio"] != "", "%s: sem quanto falta" % dito)
		confere(not Metas.cumprida(j, m), "%s: já está cumprida" % dito)
		confere((m["leva"] == "") or m["botao"] != "", "%s: botão sem nome" % dito)
		confere(m["leva"] in ["", Ondas.ID, Masmorra.ID, Metas.TORMENTO, Metas.ARVORE, EventoDoMapa.ID] or j.onde_fica(m["leva"]) != Vector3.INF, "%s: leva a lado nenhum: %s" % [dito, m["leva"]])
		for p in PALAVRAS_FORA:
			confere(not ("%s %s %s %s" % [m["nome"], m["da"], m["diz"], m.get("relogio", "")]).to_lower().contains(p), "%s: fala de prazo: %s" % [dito, p])
	igual(ids.size(), tres.size(), "%s: metas repetidas" % onde)


func _livro_cheio(sorte: float) -> void:
	for id: String in Poderes.itens():
		j.heroi.livro[id] = sorte


func _vestir_no_teto() -> void:
	for e in Itens.ENCAIXES:
		j.heroi.equipado[e] = Itens.de_raridade(j.sorte, e, Oficina.teto(j.heroi), "raro")


func teste_save_novo_tem_tres_no_primeiro_minuto() -> void:
	await _abrir()
	_boas("save novo")
	igual(_quais(), ["fortaleza", "nivel", "lugar"], "fortaleza, nível e lugar")
	igual(_metas()[0]["leva"], "casal_do_souto", "a mais fácil primeiro")
	await _fechar()


func teste_meio_da_campanha() -> void:
	await _abrir()
	_tomar("casal_do_souto")
	j.heroi.nivel = 5
	j.heroi.pontos = 2
	_boas("uma cidade")
	igual(_quais(), ["fortaleza", "pontos", "lugar"], "ponto na mão passa à frente do nível")
	igual(_metas()[0]["leva"], "vilar_do_ermo", "a fortaleza seguinte")
	j.heroi.pontos = 0
	for a in j.atividades.todas:
		j.usados.append(a.id)
	_boas("sem lugares por fazer")
	confere("lugar" not in _quais(), "lugar feito não volta")
	_tomar("vilar_do_ermo")
	_boas("duas cidades")
	igual(_metas()[0]["leva"], "pedralva", "a última")
	await _fechar()


func teste_vale_tomado_sao_degrau_tormento_e_poder() -> void:
	await _abrir()
	await vale_todo()
	j.heroi.livro.clear()
	j.heroi.bolsa.clear()
	j.heroi.bau.clear()
	_boas("vale tomado")
	igual(_quais(), ["degrau", "masmorra", "achar"], "as três do sem fim")
	igual([_metas()[0]["leva"], _metas()[1]["leva"]], [Ondas.ID, Masmorra.ID], "um toque leva lá")
	_livro_cheio(1.0)
	igual(_quais(), ["degrau", "masmorra", "tormento"], "com o Livro todo a 100, a primeira reserva é o Tormento")
	j.heroi.ondas["degrau_aberto"] = 3
	_boas("degrau 3")
	confere((_metas()[0]["da"] as String).contains("Tormento 1"), "vencer o 3 abre o Tormento 1: %s" % _metas()[0]["da"])
	j.heroi.ondas["degrau_aberto"] = 11
	_boas("todos os Tormentos")
	igual(_quais()[2], "brasas", "com todos abertos, o recorde")
	igual(_metas()[2]["alvo"], int(Dados.tabela("ondas")["baus"]["lendario"]["almas"]), "primeiro, as do baú Lendário")
	j.heroi.recordes["ondas_almas"] = 90
	igual(_metas()[2]["alvo"], 100, "bateu: o seguinte")
	j.heroi.recordes["ondas_almas"] = 137
	igual(_metas()[2]["alvo"], 140, "e sempre acima do que ele tem")
	await _fechar()


func teste_o_poder_que_falta() -> void:
	await _abrir()
	await vale_todo()
	var h := j.heroi
	h.livro.clear()
	h.bolsa.clear()
	var m: Dictionary = _metas()[2]
	confere(not h.ja_tem_o_poder(m["alvo"]) and h.abre_o_poder(m["alvo"]), "um que ele não tem e que já lhe pode cair")
	var onde: String = Dados.tabela("poderes")["vai_em"][Poderes.de(m["alvo"])["vai_em"]][1]
	h.bolsa.append(Poderes.por(Itens.de_raridade(j.sorte, onde, 30, "lendario"), m["alvo"], 0.4))
	confere(Metas.cumprida(j, m), "achou-o")
	var guardar: Dictionary = _metas()[2]
	igual([guardar["qual"], guardar["alvo"], guardar["leva"]], ["guardar", m["alvo"], Jornada.MOSTEIRO], "agora é levá-lo ao Ferreiro")
	h.bolsa[0]["trancada"] = true
	igual(_metas()[2]["qual"], "achar", "a que ele trancou não se manda desmanchar")
	h.bolsa[0].erase("trancada")
	Oficina.desmanchar(h, h.bolsa[0])
	confere(Metas.cumprida(j, guardar), "está no Livro")
	_boas("um no Livro")
	_livro_cheio(0.3)
	h.livro["cova_funda"] = 0.1
	_boas("Livro completo")
	igual([_quais()[2], _metas()[2]["alvo"][0]], ["mais_forte", "cova_funda"], "Livro cheio: o mais fraco, com mais força")
	await _fechar()


## A masmorra entra no nível dela, fica sempre, e diz quantas faltam para a Lendária certa.
func teste_a_masmorra_nas_missoes() -> void:
	await _abrir()
	j.heroi.nivel = 5
	confere("masmorra" not in _quais(), "no nível 5 ainda não")
	j.heroi.nivel = 6
	_boas("nível 6")
	igual(_quais(), ["fortaleza", "masmorra", "pontos" if j.heroi.pontos > 0 else "nivel"], "no 6, logo a seguir à fortaleza")
	var m := _metas()[1]
	igual([m["nome"], m["feitos"], m["de"], m["leva"], m["botao"]], ["Vencer a Galeria da Pedreira", 0, 1, Masmorra.ID, "Jogar"], "a primeira")
	var diz: Array[String] = []
	for v in range(1, 5):
		j.heroi.masmorras["vitorias"]["galeria"] = v
		confere(Metas.cumprida(j, m), "venceu a %d" % v)
		_boas("com %d vitórias" % v)
		m = _metas()[1]
		diz.append("%s %d/%d" % [m["da"], m["feitos"], m["de"]])
	igual(diz, ["Faltam 3 vitórias para a Lendária certa 0/3", "Faltam 2 vitórias para a Lendária certa 1/3", "1 Lendária, à escolha entre 3 2/3", "Faltam 3 vitórias para a Lendária certa 0/3"] as Array[String], "a barra de 3")
	j.atividades.masmorra.cavar()
	j.heroi.masmorras["partida"]["sala"] = 2
	m = _metas()[1]
	igual([m["botao"], m["diz"]], ["Continuar", "Você parou na sala 3 de 5."], "a meio, continua-se")
	_livro_cheio(0.5)
	igual(Metas._mais_forte(j, Poderes.itens().keys())["leva"], Masmorra.ID, "com o Livro cheio, melhora-se lá")
	await _fechar()


## Cada nome com o artigo dele, e cada lugar com o sinal do mapa.
func teste_os_nomes_soam_bem() -> void:
	await _abrir()
	j.heroi.pontos = 0
	igual(_metas()[0]["nome"], "Vencer o Casal do Souto", "a fortaleza")
	var nomes: Array[String] = []
	var todos: Array = j.atividades.todas.map(func(a: Atividade) -> String: return a.id)
	for a in j.atividades.todas:
		j.usados = todos.filter(func(id: String) -> bool: return id != a.id)
		var m: Dictionary = _metas()[2]
		nomes.append(m["nome"])
		igual(m["lugar"], a.local["tipo"], "o sinal de %s" % a.id)
	nomes.sort()
	igual(nomes, ["Explorar a Anta da Moura", "Explorar a Carvoaria do Cepo", "Explorar a Ermida da Charneca", "Explorar a Pedreira da Ponte", "Explorar as Covas dos Roçadores", "Explorar o Arraial da Vigia", "Explorar o Moinho do Passadiço"] as Array[String], "os sete lugares")
	_tomar("casal_do_souto")
	igual(_metas()[0]["nome"], "Vencer Vilar do Ermo", "sem artigo")
	_tomar("vilar_do_ermo")
	igual(_metas()[0]["nome"], "Vencer Pedralva da Feira", "sem artigo")
	await _fechar()


## O pior caso: nada mais por subir em lado nenhum. Continuam a ser três, com o vale tomado e antes dele.
func teste_com_tudo_feito_ainda_ha_tres() -> void:
	await _abrir()
	j.heroi.nivel = int(Dados.tabela("rpg")["nivel"]["maximo"])
	j.heroi.pontos = 0
	for a in j.atividades.todas:
		j.usados.append(a.id)
	_livro_cheio(1.0)
	_vestir_no_teto()
	_boas("tudo feito, sem o vale")
	await vale_todo(30)
	j.heroi.pontos = 0
	j.heroi.ondas["degrau_aberto"] = 41
	j.heroi.recordes["ondas_almas"] = 260
	_livro_cheio(1.0)
	_boas("nível 30, falta vestir")
	_vestir_no_teto()
	_boas("nível 30 com tudo feito")
	j.regente.conheceu = true
	_boas("e a Maré")
	igual(_quais(), ["degrau", "masmorra", "brasas"], "ficam as que não acabam")
	j.heroi.fome = int(Dados.tabela("eventos")["fome"]["cheia"])
	_boas("Maré cheia")
	igual(Metas._mare(j)["leva"], Jornada.MOSTEIRO, "cheia, solta-se num Santuário")
	await _fechar()


## Os saves de antes que os testes guardam abrem com três.
func teste_saves_antigos() -> void:
	for nome: String in ["salvo_v2_no_meio", "salvo_v2_vale_zerado", "salvo_v4_nivel_8", "salvo_v5", "salvo_v8_casal", "salvo_v8_vale_lendaria", "salvo_v9_2a", "salvo_v9_perdida", "salvo_v9_vale_perdido"]:
		var cru: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://testes/%s.json" % nome))
		await _abrir({"salvo": cru})
		_boas(nome)
		await _fechar()


func teste_o_evento_entra_sem_relogio() -> void:
	await _abrir()
	_exercito(2)
	_sem_gente()
	j.levar_para(j.terreno.limitar(Vector3(90, 0, -105), Vector3(90, 0, -105), 0.4))
	confere(j.regente._comecar("nevoeiro"), "o nevoeiro começa")
	_boas("com evento")
	igual(_quais(), ["fortaleza", "nivel", "evento"], "o evento que corre passa à frente do lugar")
	var m: Dictionary = _metas()[2]
	confere((m["relogio"] as String).ends_with(" m") and not (m["diz"] as String).contains("Acaba"), "metros, não segundos: %s" % m)
	j.regente._acabou("calou")
	_boas("o evento passou")
	confere(not Metas.cumprida(j, m), "um evento que passou não se anuncia como cumprido")
	await _fechar()


# --- o aviso ---

func _segundos(a: AvisoDasMetas, hud: Hud, n: int) -> void:
	for i in n:
		a.passo(1.0, j, hud)


func teste_a_cumprida_avisa_uma_vez_e_nunca_na_luta() -> void:
	await _abrir()
	var hud := Hud.new()
	add_child(hud)
	hud.seguir(j)
	j.set_physics_process(false)
	var a := AvisoDasMetas.new()
	j.sem_luta = 9.0
	_segundos(a, hud, 3)
	hud.voz.calar()
	confere(hud.voz.calada(), "ao abrir não diz nada")
	j.destino = "casal_do_souto"
	j.heroi.nivel = 2
	j.heroi.pontos = 1
	j.sem_luta = 0.0
	_segundos(a, hud, 30)
	confere(hud.voz.calada(), "em luta, calado")
	j.sem_luta = 9.0
	_segundos(a, hud, 1)
	igual(hud.voz.filas[Voz.Ordem.CONSELHO].map(func(p: Dictionary) -> String: return p["texto"]), ["Meta cumprida: Chegar ao nível 2\nAgora: Usar 1 ponto na árvore"], "diz a que se cumpriu e a que entrou")
	igual(j.destino, "casal_do_souto", "o caminho marcado é de outra")
	hud.voz.calar()
	_segundos(a, hud, 5)
	confere(hud.voz.calada(), "uma vez só")
	hud.queue_free()
	await _fechar()


func teste_varias_de_uma_vez_sao_um_aviso() -> void:
	await _abrir()
	await vale_todo()
	j.set_physics_process(false)
	var hud := Hud.new()
	add_child(hud)
	hud.seguir(j)
	var a := AvisoDasMetas.new()
	j.sem_luta = 9.0
	j.heroi.ondas["degrau_aberto"] = 3
	_segundos(a, hud, 1)
	hud.voz.calar()
	j.heroi.ondas["degrau_aberto"] = 4
	j.heroi.masmorras["vitorias"]["galeria"] = 1
	j.atividades.ondas.fase = Ondas.Fase.BAUS
	_segundos(a, hud, 3)
	confere(hud.voz.calada(), "com baús por abrir, espera")
	j.atividades.ondas.fase = Ondas.Fase.FORA
	_segundos(a, hud, 1)
	igual(hud.voz.filas[Voz.Ordem.CONSELHO].map(func(p: Dictionary) -> String: return p["texto"]), ["2 metas cumpridas\nAgora: Vencer o degrau 4 das Ondas"], "um aviso só")
	hud.queue_free()
	await _fechar()


# --- a página ---

## Em cada tela: três folhas que se tocam, e o botão só onde há para onde ir.
func teste_a_pagina_mostra_as_tres_em_cada_tela() -> void:
	await _abrir()
	var t := TelaDasMissoes.new()
	add_child(t)
	t.set_anchors_preset(Control.PRESET_TOP_LEFT)
	var pediu: Array[String] = []
	t.quer_ir.connect(func(id: String) -> void: pediu.append(id))
	for tela: Vector2 in [Vector2(1280, 592), Vector2(1280, 594), Vector2(1280, 720), Vector2(731, 1581)]:
		t.size = tela
		t.abrir(j)
		for i in 3:
			var b := t.get_node("Missão %d" % (i + 1)) as Control
			confere(b.visible and b.size.y >= 90.0 and Rect2(Vector2.ZERO, tela).encloses(b.get_rect()), "%s: folha %d: %s" % [tela, i + 1, b.get_rect()])
			(b as BotaoToque).tocado.emit()
			igual((t.get_node("Ir até lá") as Control).visible, t._missoes[i]["leva"] != "", "%s: botão da folha %d" % [tela, i + 1])
		confere(Rect2(Vector2.ZERO, tela).encloses((t.get_node("Ir até lá") as Control).get_rect()), "%s: o lacre cabe" % tela)
	(t.get_node("Missão 1") as BotaoToque).tocado.emit()
	(t.get_node("Ir até lá") as BotaoToque).tocado.emit()
	igual(pediu, ["casal_do_souto"] as Array[String], "o lacre leva à fortaleza")
	t.queue_free()
	await _fechar()
