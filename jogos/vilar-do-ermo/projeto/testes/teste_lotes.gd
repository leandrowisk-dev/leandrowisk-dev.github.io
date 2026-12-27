extends CasoDeJornada
## A gente comum num desenho só por tipo, com a mesma luta de antes.


func _lote(slug: String) -> Lote:
	return j.get_node("Lote_" + slug) as Lote


func teste_vinte_do_mesmo_tipo_sao_um_desenho() -> void:
	await _abrir()
	_sem_gente()
	await _passos(2)
	for i in 20:
		_boneco("cepo", j.frade.position + Vector3(i % 5 - 2.0, 0, 2.0 + i / 5))
	await _passos(2)
	var l := _lote("estevao-gil")
	igual(l._gente.filter(func(a: AtorDeLote) -> bool: return not a.is_queued_for_deletion()).size(), 20, "no mesmo lote")
	igual(j.find_children("Lote_estevao-gil*", "Lote", false, false).size(), 1, "um desenho")
	var c := j.camponeses[-1]
	igual([c.ator.esqueleto, c.ator.malhas.size()], [null, 0], "sem corpo próprio")
	c.free()
	j.camponeses.pop_back()
	igual(l._gente.size(), 19, "quem sai leva o seu")
	await _fechar()


## O que se escreve no tabuleiro: o lugar, a tinta, o clarão e a linha da ação.
func teste_o_tabuleiro_diz_onde_esta_e_o_que_faz() -> void:
	await _abrir()
	_sem_gente()
	var c := _boneco("vizinha", j.frade.position + Vector3(0, 0, 2.0))
	await _passos(2)
	var a := c.ator as AtorDeLote
	var t := PackedFloat32Array()
	t.resize(Lote.POR_FIGURA)
	a.clarear(0.45, 1.0)
	a.escrever(t, 0, 0.0)
	confere(Vector3(t[3], t[7], t[11]).is_equal_approx(c.global_position), "o lugar")
	var varia: Dictionary = c.ficha["varia"]
	confere((varia["tons"] as Array).any(func(x: String) -> bool: return Color(x).is_equal_approx(Color(t[12], t[13], t[14]))), "a tinta dela")
	confere(absf(t[15] - 0.45) < 0.001, "o clarão")
	var tamanho := Vector3(t[0], t[4], t[8]).length() / float(c.ficha.get("escala", 1.0))
	confere(tamanho >= varia["altura"][0] - 0.001 and tamanho <= varia["altura"][1] + 0.001, "o tamanho dela: %.3f" % tamanho)
	c.agir("hit")
	a.escrever(t, 0, 0.0)
	igual([t[16], t[19]], [float(a.assado.clipes["hit"]["linha"]), 1.0], "começou a ação, e ainda vem da outra pose")
	a.escrever(t, 0, 0.15)
	igual(t[19], 0.0, "e larga-a ao fim da mistura")
	c.apanhar(9999, j.frade)
	confere(await _ate(func() -> bool: return j.corpos.size() == 1, 6.0), "caiu")
	await _passos(3)
	a.escrever(t, 0, 0.0)
	var queda: Dictionary = a.assado.clipes["death"]
	confere(absf(t[16] + t[17] - float(queda["linha"]) - float(queda["em"].size() - 1)) < 0.01, "fica na última pose da queda")
	await _fechar()


## Quem tem golpe, queda e passo no modelo leve tem os mesmos na multidão, com a mesma duração.
func teste_as_acoes_sao_as_do_modelo() -> void:
	for slug: String in Dados.tabela("elenco"):
		if not Assado.ha(slug):
			continue
		var inteiro := Ator.new()
		add_child(inteiro)
		inteiro.carregar(slug)
		var a := Assado.de(slug)
		igual(a.clipes.size(), inteiro.tocador.get_animation_list().size(), "%s: ações" % slug)
		for nome: String in inteiro.tocador.get_animation_list():
			var de_la := inteiro.tocador.get_animation(nome)
			confere(absf(de_la.length - a.acoes.get_animation(nome).length) < 0.0001 and de_la.loop_mode == a.acoes.get_animation(nome).loop_mode, "%s: %s" % [slug, nome])
		for osso: String in a.pontos:
			var no_lote := AtorDeLote.new()
			add_child(no_lote)
			no_lote.carregar(slug)
			for ator: Ator in [inteiro, no_lote]:
				ator.tocador.play("attack", 0.0)
				ator.tocador.seek(0.7, true)
			confere(no_lote.osso_em(osso).origin.distance_to(inteiro.osso_em(osso).origin) < 0.02, "%s: %s fora do lugar" % [slug, osso])
			no_lote.queue_free()
		inteiro.queue_free()


## Gravar antes de as ações mexerem nos ossos dá uma multidão de estátuas: já aconteceu.
func teste_a_queda_mexe_os_ossos() -> void:
	for slug: String in Dados.tabela("elenco"):
		if Assado.ha(slug):
			var a := Assado.de(slug)
			var img := (a.tinta.get_shader_parameter("ossos") as Texture2D).get_image()
			var q: Dictionary = a.clipes["death"]
			var maior := 0.0
			for x in range(1, img.get_width(), 3):  # a segunda linha da matriz: a altura
				maior = maxf(maior, absf(img.get_pixel(x, int(q["linha"])).a - img.get_pixel(x, int(q["linha"]) + (q["em"] as PackedFloat32Array).size() - 1).a))
			confere(maior > (0.25 if slug == "lobo" else 0.5), "%s: a queda baixa os ossos só %.2f m" % [slug, maior])


## Quem só vai na página em multidão não pode ser chamado de corpo inteiro.
func teste_elite_e_chefe_tem_corpo_na_pagina() -> void:
	for tipo in Aquecimento.inimigos():
		var f := Campones.ficha_de(tipo)
		if f.get("elite", false) or f.get("chefe", false):
			confere(not Assado.so_em_multidao(f["slug"]), "%s pede o corpo de %s, que não vai na página" % [tipo, f["slug"]])
