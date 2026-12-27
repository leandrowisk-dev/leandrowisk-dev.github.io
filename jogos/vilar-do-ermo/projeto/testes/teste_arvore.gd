extends CasoDeTeste
## A árvore: pontos, o que cada nó pede, um Caminho, uma variação por habilidade, apagar, provar, barra e builds prontas.


func _heroi(nivel: int, pontos: int) -> Heroi:
	var h := Heroi.new()
	h.nivel = nivel
	h.pontos = pontos
	return h


func teste_no_fechado_diz_o_que_falta_e_nao_gasta() -> void:
	var h := _heroi(1, 3)
	igual(h.falta_para("voto_pira"), "Abre no nível 5", "nível")
	h.nivel = 5
	igual(h.falta_para("voto_pira"), "Escreva antes: Cinza fina", "o nó de antes")
	confere(h.escrever("cinza_fina"), "a passiva livre")
	igual(h.falta_para("voto_pira"), "Gaste antes mais 2 pontos na árvore", "pontos gastos")
	confere(not h.escrever("voto_pira"), "escreveu fechado")
	igual([h.pontos, h.nos], [2, {"cinza_fina": 1}], "nada se gastou")
	h.escrever("cinza_fina")
	h.escrever("mao_pesada")
	igual(h.falta_para("voto_pira"), "Você não tem ponto: suba de nível", "ponto")


## Critério 5: nível 5, quatro pontos, sem peça nenhuma: cabe qualquer Caminho.
func teste_no_nivel_5_cabe_qualquer_caminho() -> void:
	for c: Array in [["voto_procissao", "fio_novo"], ["voto_pira", "cinza_fina"], ["voto_mao_fria", "mao_pesada"]]:
		var h := _heroi(5, 4)
		confere(h.escrever(c[1]) and h.escrever(c[1]) and h.escrever("pano_grosso") and h.escrever(c[0]), "%s não coube em 4 pontos" % c[0])
		igual([h.caminho(), h.pontos], [c[0], 0], "Caminho e pontos")


## Critério 3.
func teste_um_caminho_e_uma_variacao_por_habilidade() -> void:
	var h := _heroi(8, 12)
	for id: String in ["cinza_fina", "mao_pesada", "fio_novo", "voto_pira", "estouro_largo"]:
		confere(h.escrever(id), "não escreveu %s: %s" % [id, h.falta_para(id)])
	var antes := h.pontos
	confere(h.escrever("voto_mao_fria") and h.escrever("estouro_seco"), "trocar num marco é de graça")
	igual([h.caminho(), h.variacao("estalar"), h.pontos], ["voto_mao_fria", "estouro_seco", antes], "o novo no lugar do velho")
	igual(h.falta_para("voto_pira", false), "Para trocar por este, saia da luta", "em luta não troca")
	confere(not h.escrever("voto_pira", false), "trocou longe do marco")


## Critério 4.
func teste_apagar_devolve_tudo() -> void:
	var h := _heroi(7, 6)
	h.escrever_build("fogueira")
	confere(h.pontos == 0 and h.gastos() == 6, "gastou %d" % h.gastos())
	igual([h.raspar(), h.pontos, h.nos], [6, 6, {}], "volta tudo")
	for q: String in ["avancar", "estalar", "cortejo"]:
		confere(q in h.espacos, "a barra volta ao que ele tem: %s" % [h.espacos])


func teste_o_primeiro_grau_vem_de_graca_e_o_segundo_custa_um() -> void:
	var h := _heroi(5, 4)
	igual([h.grau("avancar"), h.grau("estalar"), h.grau("cortejo"), h.grau("cova_antiga")], [1, 1, 1, 0], "graus sem gastar")
	h.escrever("avancar")
	igual([h.grau("avancar"), h.gastos(), h.pontos], [2, 1, 3], "segundo grau")


func teste_provar_a_cova_so_vale_ate_acabar_e_nao_gasta() -> void:
	var h := _heroi(4, 0)
	confere(not h.aberta("cova_antiga"), "aberta sem ponto")
	h.provar("cova_antiga")
	confere(h.aberta("cova_antiga") and "cova_antiga" in h.espacos, "na mão, para experimentar")
	igual(h.gastos(), 0, "gastou")
	h.provar("")
	confere(not h.aberta("cova_antiga") and "cova_antiga" not in h.espacos, "acabou a prova")
	igual(h.espacos.slice(0, 3), ["estilhaco", "avancar", "estalar"], "quem saiu voltou ao seu lugar")
	h.nivel = 3
	h.provar("cova_antiga")
	igual(h.provando, "", "provou antes do nível")


func teste_levar_uma_habilidade_noutro_espaco() -> void:
	var h := _heroi(5, 4)
	h.escrever("cova_antiga")
	confere("cova_antiga" not in h.espacos, "barra cheia: quem escolhe é ele")
	h.nivel = 4
	confere(not h.levar("estalar", 3), "o quarto espaço só abre no nível 5")
	h.nivel = 5
	confere(h.levar("cova_antiga", 0), "não levou")
	confere(h.levar("estalar", 0), "não trocou")
	igual(h.espacos, ["estalar", "avancar", "cova_antiga", "cortejo"] as Array[String], "trocam de lugar")


func teste_as_tres_builds_prontas_se_escrevem_do_nivel_2_ao_8() -> void:
	for b: String in Arvore.builds():
		var h := Heroi.new()
		while h.nivel < 8:
			h.ganhar_xp(h.xp_para_subir())
			h.escrever_build(b)
			confere(h.pontos == 0, "%s: sobrou ponto no nível %d" % [b, h.nivel])
			if h.nivel == 5:
				confere(h.caminho() == Arvore.builds()[b]["caminho"], "%s: sem Caminho no nível 5" % b)
		for q: String in h.abertas():
			confere(q in Arvore.builds()[b]["barra"], "%s leva %s" % [b, q])


func teste_passivas_entram_na_conta_na_parte_da_arvore() -> void:
	var h := _heroi(5, 9)
	h.escrever("mao_pesada")
	h.escrever("mao_pesada")
	igual(h.dano(), roundi(15.0 * 1.24 * 1.18), "multiplica com o nível, não soma")
	h.escrever("olho_certo")
	igual(h.chance_de_critico(), 8.0, "5% mais 3")
	h.escrever("pano_grosso")
	igual(h.soma("reducao_dano_pct"), 3.0, "menos dano")


## Um sorteio que não seca: nunca mais de 30 golpes sem crítico a 5%, e a conta bate no fim.
func teste_critico_sai_sempre_perto_do_esperado() -> void:
	var b := Balde.new(3)
	var quantos := 0
	var seca := 0
	var pior := 0
	for i in 4000:
		seca += 1
		if b.sai(5.0):
			quantos += 1
			pior = maxi(pior, seca)
			seca = 0
	confere(absi(quantos - 200) <= 12, "%d críticos em 4000 golpes" % quantos)
	confere(pior <= 31, "a pior espera foi de %d golpes" % pior)


func teste_arma_de_elemento_e_pa_caem_e_se_leem() -> void:
	var sorte := RandomNumberGenerator.new()
	sorte.seed = 8
	var com := {"fogo": 0, "frio": 0, "pa": 0}
	for i in 600:
		var item := Itens.sortear(sorte, 20, "comum", "arma")
		if item.has("elemento"):
			com[item["elemento"]] += 1
		if Itens.tipo(item) == "pa":
			com["pa"] += 1
		confere(Itens.serve(item), "peça que o save recusaria: %s" % item)
	confere(absi(int(com["fogo"]) + int(com["frio"]) - 198) < 45, "uma em três: %s" % com)
	confere(com["fogo"] > 60 and com["frio"] > 60 and com["pa"] > 200, "caem as três: %s" % com)
	igual(Itens.nome(Itens.feita("arma", 20, "baculo").merged({"elemento": "fogo"})), "Cajado da Campainha de brasa", "nome")
	confere(not Itens.serve(Itens.feita("arma", 20, "baculo").merged({"elemento": "lua"})), "elemento que não existe")


## A tela: tocar num nó só mostra; o ponto sai no botão; todo nó cabe no dedo e na área, deitado e em pé (critérios 1 e 2).
func teste_tela_tocar_nao_gasta_e_tudo_cabe() -> void:
	add_child(Caras.new())
	for tamanho: Vector2 in [Vector2(1557, 720), Vector2(1280, 720), Vector2(731, 1581)]:
		var t := TelaDaArvore.new()
		add_child(t)
		t.set_anchors_preset(Control.PRESET_TOP_LEFT)
		t.size = tamanho
		var h := _heroi(5, 4)
		var paginas: Array[Array] = []
		for g in PaginasDaArvore.grupos():
			for p in PaginasDaArvore.do_grupo(g):
				paginas.append([g, p["id"]])
		var vistos := {}
		for q in paginas:
			t.abrir(h, true, q[0])
			t._abrir_pagina(q[1])
			t.size = tamanho
			t._arrumar()
			var a_mostra: Array[Rect2] = []
			for n: Control in t._nos.values() + t._listas.values():
				if not n.visible:
					continue
				vistos[n] = true
				var r := Rect2(n.position, n.size)
				confere(r.size.x >= 84.0 and r.size.y >= 84.0, "%s pequeno: %s" % [n.name, r.size])
				confere(t._area.grow(1.0).encloses(r), "%s fora da área em %s: %s de %s" % [n.name, tamanho, r, t._area.size])
				for outro in a_mostra:
					confere(not outro.intersects(r), "%s por cima de outro em %s" % [n.name, tamanho])
				a_mostra.append(r)
		for n: Control in t._nos.values():
			confere(vistos.has(n), "%s não está em página nenhuma" % n.name)
		t.abrir(h, true, "tronco")
		t.tocar_no("fio_novo")
		t.tocar_no("mao_pesada")
		igual([h.pontos, h.gastos()], [4, 0], "tocar gastou")
		t._ao_escrever()
		igual([h.pontos, h.grau("mao_pesada")], [3, 1], "Escrever gasta um")
		t.queue_free()
		await get_tree().process_frame


func teste_fora_da_luta_refaz_se_a_arvore_em_qualquer_lugar() -> void:
	var j := Jornada.nova({"regiao": Regiao.criar(), "cenario": false})
	add_child(j)
	j.frade.position = Vector3(30, 0, -60)
	j.sem_luta = 5.0
	confere(j.marco_perto(j.frade.position, 4.0) == "", "este ponto tinha de ser longe do Santuário")
	confere(j.pode_refazer(), "longe do Santuário e sem luta: pode")
	j.sem_luta = 0.0
	confere(not j.pode_refazer(), "em luta: não pode")
	j.queue_free()
	await get_tree().process_frame


func teste_a_aba_do_frio_chama_se_frio() -> void:
	igual(Arvore.abas()["frio"]["nome"], "Frio", "o nome mostrado; o id é o mesmo")
	var t := TelaDaArvore.new()
	add_child(t)
	confere(t.find_child("Aba Frio", true, false) != null and t.find_child("Aba Mão", true, false) == null, "o botão da aba")
	t.queue_free()
	await get_tree().process_frame
