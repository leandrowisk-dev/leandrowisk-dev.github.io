extends CasoDeTeste
## A árvore: pontos por nível, 5 graus, uma escolha por ramo, Especializações, tirar e trocar, provar e a barra.


func _heroi(nivel: int, pontos := -1) -> Heroi:
	var h := Heroi.new()
	h.nivel = nivel
	h.pontos = Arvore.pontos_no(nivel) if pontos < 0 else pontos
	return h


func teste_os_pontos_de_cada_nivel() -> void:
	igual([1, 2, 3, 4, 5, 8, 12, 30].map(Arvore.pontos_no), [0, 1, 2, 4, 5, 9, 14, 32], "um por nível, e mais um no 4, no 8 e no 12")
	var h := Heroi.new()
	while h.nivel < 8:
		h.ganhar_xp(h.xp_para_subir() - h.xp)
		igual(h.pontos, Arvore.pontos_no(h.nivel), "ao subir ao nível %d" % h.nivel)


func teste_ha_13_habilidades_91_escolhas_e_3_especializacoes() -> void:
	var de := {}
	for id: String in Arvore.itens():
		var tipo: String = Arvore.item(id)["tipo"]
		de[tipo] = int(de.get(tipo, 0)) + 1
	igual([de["habilidade"] + de["molde"] + de["ultimate"], de["ajuste"] + de["transformacao"], de["caminho"]], [13, 91, 3], "%s" % [de])
	for h: String in Heroi.new().habilidades():
		if Arvore.existe(h):
			igual(int(Heroi.new().habilidades()[h]["nivel"]), Arvore.nivel(h), "o nível de %s na ficha da classe" % h)


func teste_no_fechado_diz_o_que_falta_e_nao_gasta() -> void:
	var h := _heroi(3, 1)
	igual(h.falta_para("voto_pira"), "Abre no nível 5", "nível")
	igual(h.falta_para("cortejo_longe"), "Aprenda antes: Cortejo", "a habilidade dela")
	confere(not h.escrever("cortejo_longe"), "escreveu fechado")
	igual([h.pontos, h.nos], [1, {}], "nada se gastou")
	confere(h.escrever("cortejo"), "aprender")
	igual(h.falta_para("cortejo_longe"), "Você não tem ponto: suba de nível", "ponto")


## Nada pede outra coisa: com a habilidade aprendida e o nível, vai-se direto à transformação.
func teste_a_transformacao_nao_pede_os_ajustes() -> void:
	var h := _heroi(8, 2)
	confere(h.escrever("estalar") and h.escrever("estouro_duplo"), h.falta_para("estouro_duplo"))
	igual([h.pontos, h.escolhas_de("estalar")], [0, ["estouro_duplo"] as Array[String]], "dois pontos")


func teste_uma_escolha_por_ramo_e_trocar_nao_custa() -> void:
	var h := _heroi(8, 2)
	h.escrever("estalar")
	h.escrever("estouro_largo")
	igual(h.falta_para("estouro_seco", false), "Para trocar por este, saia da luta", "em luta não troca")
	confere(not h.escrever("estouro_seco", false), "trocou em luta")
	confere(h.escrever("estouro_seco"), "fora da luta troca, mesmo sem ponto solto")
	igual([h.no_ramo("estalar", "ajuste_1"), h.tem("estouro_largo"), h.pontos, h.gastos()], ["estouro_seco", false, 0, 2], "o ponto acompanha")


func teste_cinco_graus_comprados_e_o_sexto_so_com_peca() -> void:
	var h := _heroi(12)
	for i in 4:
		confere(h.escrever("estilhaco"), "grau %d" % (i + 2))
	igual([h.grau("estilhaco"), h.gastos()], [5, 4], "o 1º é de graça")
	igual(h.falta_para("estilhaco"), "Já está completo", "o 6º não se compra")
	h.equipado["cabeca"] = Itens.feita("cabeca", 10, "couro_do_coveiro")
	h.equipado["cabeca"]["extras"]["grau_estilhaco"] = 1
	h.equipado["bracos"] = Itens.feita("bracos", 10, "couro_do_coveiro")
	h.equipado["bracos"]["extras"]["grau_estilhaco"] = 1
	h.equipado["bracos"]["extras"]["grau_oficio_de_trevas"] = 1
	h.equipado["bracos"]["extras"]["grau_estalar"] = 1
	igual([h.grau("estilhaco"), h.comprado("estilhaco")], [6, 5], "duas peças valem +1")
	igual(h.grau("oficio_de_trevas"), 0, "a Suprema não tem grau de peça")
	igual([h.grau("estalar"), h.aberta("estalar")], [1, true], "a que ele não aprendeu abre no grau 1")
	igual(h.falta_para("estouro_largo"), "Aprenda antes: Estalar ossos", "mas a escolha pede o ponto dele")
	h.equipado.clear()
	igual([h.grau("estilhaco"), h.grau("estalar")], [5, 0], "tirou a peça, tirou o grau")


func teste_ate_duas_especializacoes_de_familias_diferentes() -> void:
	var h := _heroi(5, 0)
	confere(h.escrever("voto_pira"), "a primeira no 5, sem ponto")
	confere(h.escrever("voto_procissao"), "só cabe uma: troca")
	igual([h.caminhos(), h.pontos], [["voto_procissao"] as Array[String], 0], "o lugar é um só")
	h.nivel = 10
	confere(h.escrever("voto_pira"), "no 10 cabe a segunda")
	igual(h.caminhos(), ["voto_procissao", "voto_pira"] as Array[String], "as duas")
	confere(h.escrever("voto_mao_fria"), "a terceira toma o lugar da última")
	igual(h.caminhos(), ["voto_procissao", "voto_mao_fria"] as Array[String], "nunca três")
	igual([h.raspar(), h.pontos, h.caminhos().size()], [0, 0, 0], "e não custaram nada")


func teste_tirar_o_ponto_de_aprender_devolve_tudo_e_sai_da_barra() -> void:
	var h := _heroi(8)
	var tinha := h.pontos
	for id: String in ["estalar", "estalar", "estouro_seco", "estouro_duplo"]:
		h.escrever(id)
	confere("estalar" in h.espacos, "entrou na barra")
	confere(not h.tirar_grau("estalar", false), "em luta não se tira")
	h.tirar_grau("estalar")
	igual([h.grau("estalar"), h.pontos], [1, tinha - 3], "primeiro os graus")
	h.tirar_grau("estalar")
	igual([h.nos, h.pontos, "estalar" in h.espacos], [{}, tinha, false], "voltam os da habilidade toda")


## O critério da especificação: em 200 árvores ao acaso, comprar e tirar tudo devolve os mesmos pontos.
func teste_200_arvores_ao_acaso_devolvem_os_mesmos_pontos() -> void:
	for s in 200:
		var h := _heroi(5 + s % 26)
		var tinha := h.pontos
		ArvoreDePiloto.seguir_sorteada(h, ArvoreDePiloto.sorteada(s))
		if h.pontos + h.gastos() != tinha:
			confere(false, "árvore %d: %d soltos e %d gastos, de %d" % [s, h.pontos, h.gastos(), tinha])
		confere(h.gastos() > 0 and h.nos.size() > 1, "árvore %d vazia" % s)
		var copia := Heroi.new()
		copia.from_dict(JSON.parse_string(JSON.stringify(h.to_dict())))
		if h.nivel <= 12:
			var veio := copia.nos.duplicate()
			veio.sort()
			var foi := h.nos.duplicate()
			foi.sort()
			igual([veio, copia.pontos], [foi, h.pontos], "guardar e abrir a árvore %d" % s)
		while not h.nos.is_empty():
			h.tirar_grau(h.nos.keys()[s % h.nos.size()])
		igual([h.pontos, h.espacos.filter(func(q: String) -> bool: return q != "")], [tinha, ["estilhaco"] as Array[String]], "árvore %d desfeita" % s)


func teste_as_quatro_arvores_dos_pilotos_escrevem_se_por_ordem() -> void:
	for nome: String in ArvoreDePiloto.todas():
		var a: Dictionary = ArvoreDePiloto.todas()[nome]
		var h := Heroi.new()
		for n in range(1, 31):
			if n > 1:
				h.nivel = n
				h.pontos += Arvore.pontos_no(n) - Arvore.pontos_no(n - 1)
			ArvoreDePiloto.seguir(h, a)
			confere(h.pontos == 0, "%s: %d pontos por gastar no nível %d" % [nome, h.pontos, n])
		igual([h.espacos, h.caminhos().size()], [Array(a["barra"], TYPE_STRING, "", null), 2], nome)


func teste_provar_a_cova_so_vale_ate_acabar_e_nao_gasta() -> void:
	var h := _heroi(4, 3)
	for id: String in ["avancar", "estalar"]:
		h.escrever(id)
	confere(not h.aberta("cova_antiga"), "aberta sem ponto")
	h.provar("cova_antiga")
	confere(h.aberta("cova_antiga") and "cova_antiga" in h.espacos, "na mão, para experimentar")
	igual(h.gastos(), 2, "gastou")
	h.provar("")
	confere(not h.aberta("cova_antiga") and "cova_antiga" not in h.espacos, "acabou a prova")
	igual(h.espacos.slice(0, 3), ["estilhaco", "avancar", "estalar"], "quem saiu voltou ao seu lugar")
	h.nivel = 2
	h.provar("cova_antiga")
	igual(h.provando, "", "provou antes do nível")


func teste_levar_uma_habilidade_noutro_espaco() -> void:
	var h := _heroi(4)
	for id: String in ["avancar", "estalar", "cova_antiga"]:
		h.escrever(id)
	igual(h.espacos, ["estilhaco", "avancar", "estalar", ""] as Array[String], "barra cheia: quem escolhe é ele")
	confere(not h.levar("estalar", 3), "o quarto espaço só abre no nível 5")
	h.nivel = 5
	confere(h.levar("cova_antiga", 0), "não levou")
	confere(h.levar("estalar", 0), "não trocou")
	igual(h.espacos, ["estalar", "avancar", "cova_antiga", ""] as Array[String], "trocam de lugar")


func teste_o_golpe_e_os_mortos_crescem_com_os_graus() -> void:
	var h := _heroi(1, 9)
	var antes := h.dano()
	h.escrever("golpe")
	h.escrever("golpe")
	igual(h.dano(), roundi(15.0 * 1.12), "12% no grau 3, na base")
	igual(h.fontes_de_habilidade().size(), 0, "o grau do golpe é só do golpe")
	h.escrever("erguer")
	igual([h.soma("lacaio_dano_pct"), h.soma("lacaio_vida_pct"), antes], [6.0, 5.0, 15], "os lacaios")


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
		var vistos := {}
		for ramo: String in ["", Arvore.ESPECIAL] + LugaresDaArvore.habilidades():
			t.abrir(h, true)
			t._abrir_ramo(ramo)
			t.size = tamanho
			t._arrumar()
			var a_mostra: Array[Rect2] = []
			for n: Control in t._nos.values() + [t._raiz]:
				if not n.visible:
					continue
				vistos[n] = true
				var r := Rect2(n.position, n.size)
				confere(r.size.x >= 84.0 and r.size.y >= 84.0, "%s pequeno: %s" % [n.name, r.size])
				confere(t._area.grow(1.0).encloses(r), "%s fora da área em %s: %s de %s" % [n.name, tamanho, r, t._area])
				for outro in a_mostra:  # os lugares de toque são quadrados à volta de aros redondos: os cantos podem encostar
					confere(outro.get_center().distance_to(r.get_center()) >= 84.0, "%s por cima de outro em %s" % [n.name, tamanho])
				a_mostra.append(r)
		for n: Control in t._nos.values():
			confere(vistos.has(n), "%s não está em ramo nenhum" % n.name)
			confere(not (n as NoDaArvore).forma == "habilidade" or LugaresDaArvore.ARVORE.has((n as NoDaArvore).id), "%s sem galho na pintura" % n.name)
		t.abrir(h, true)
		igual(t._tres.size(), 3, "três caminhos")
		for passo: Dictionary in t._tres:
			igual(h.falta_para(passo["id"], true), "", "sugere o que não se pode: %s" % passo)
		t.tocar_no("cova_antiga")
		t.tocar_no("estalar")
		igual([h.pontos, h.gastos()], [4, 0], "tocar gastou")
		t._ao_escrever()
		igual([h.pontos, h.grau("estalar")], [3, 1], "Escrever gasta um")
		t._ao_provar()
		igual([h.pontos, h.grau("estalar")], [4, 0], "e o segundo botão devolve-o")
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


func teste_a_pagina_abre_no_grupo_pedido_e_o_aviso_vem_uma_vez() -> void:
	var t := TelaDaArvore.new()
	add_child(t)
	for g: String in Arvore.abas():
		t.abrir(_heroi(5, 4), true, g)
		confere(t._ramo == g if g == Arvore.ESPECIAL else Arvore.item(t._ramo)["galho"] == g, "o ramo de %s: %s" % [g, t._ramo])
	t.abrir(_heroi(5, 4), true, "")
	igual(t._ramo, "", "sem pedido, a árvore toda")
	t.queue_free()
	await get_tree().process_frame
