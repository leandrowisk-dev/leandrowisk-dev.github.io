extends CasoDeJornada
## As elites de bando: quem vira, os quatro poderes, o que o séquito herda e o que ela paga.

var _p: Dictionary = Dados.tabela("elites")["poderes"]


func _limpo() -> void:
	await _abrir()
	_exercito(0)
	_sem_gente()
	j.levar_para(j.regiao.em3(j.regiao.inicio))


func _elite(tipo: String, poderes: Array, longe := 3.0) -> Campones:
	var onde := j.terreno.limitar(j.frade.position, j.frade.position + Vector3(longe, 0, 0), 0.3)
	var c := Campones.novo(j, tipo, onde, 2)
	c.virar_elite(poderes)
	j.receber_campones(c)
	c.lutar()
	return c


func teste_ha_elites_no_campo_e_o_mesmo_posto_responde_sempre_o_mesmo() -> void:
	await _abrir()
	var quantas := 0
	for e in j.encontros:
		var id: String = e["dados"]["id"]
		igual(Elites.ha(id, 0), false, "no começo do vale não há")
		quantas += int(Elites.ha(id, 3))
	confere(quantas >= 5 and quantas <= 14, "%d bandos com elite" % quantas)
	confere(j.encontros.size() > 24, "bandos: %d" % j.encontros.size())
	await _fechar()


func teste_a_elite_do_bando_e_uma_so_e_os_outros_herdam() -> void:
	await _limpo()
	var r: Dictionary = Dados.tabela("horda")["receitas"]
	for receita: String in ["ceifa", "matilha", "milicia", "romaria"]:
		var b := Bando.novo(j, "prova_" + receita, Vector2(j.frade.position.x, j.frade.position.z), 3)
		b.formar(Bando.de_receita(r[receita], j.sorte, 3), j.sorte)
		b.trazer_elite(["brasa", "muro"])
		b.repartir_o_premio(5)
		igual(b.membros.filter(func(m: Dictionary) -> bool: return m.has("elite")).size(), 1, "elites na " + receita)
		var herdam := b.membros.filter(func(m: Dictionary) -> bool: return not (m.get("sequito", []) as Array).is_empty())
		confere(herdam.size() >= 2 and herdam.size() < b.membros.size() / 2, "%s: %d herdam" % [receita, herdam.size()])
		for m: Dictionary in herdam:
			igual(m["sequito"], ["brasa"], "só o que tem versão fraca")
	await _fechar()


func teste_vira_elite_quem_ja_existe() -> void:
	await _limpo()
	var comum := Campones.novo(j, "lobo", j.frade.position, 2)
	var c := _elite("lobo", ["brasa", "elo"])
	confere(c.vida_maxima > comum.vida_maxima * 3, "vida %d contra %d" % [c.vida_maxima, comum.vida_maxima])
	igual([c.vida, c.de_elite(), c.ator is AtorDeLote], [c.vida_maxima, true, true], "inteira, de elite e no lote dos outros")
	igual(c.nome, "Lobo das Brasas e do Laço", "nome")
	confere(c.xp() > comum.xp() * 3.0, "vale mais")
	comum.ator.free()  # nunca entrou em cena: ainda não é filho dele
	comum.free()
	await _fechar()


func teste_a_brasa_avisa_e_so_depois_queima() -> void:
	await _limpo()
	var c := _elite("cepo", ["brasa"], 6.0)
	c.velocidade = 0.0
	confere(await _ate(func() -> bool: return not j.elites.areas.is_empty(), 4.0), "não marcou o chão")
	var a: Dictionary = j.elites.areas[0]
	j.camponeses.erase(c)  # daqui em diante só o chão lhe pode bater
	c.queue_free()
	confere((a["onde"] as Vector3).distance_to(j.frade.position) < 0.2, "debaixo dele")
	var vida := j.frade.vida
	await _passos(roundi(float(_p["brasa"]["aviso_s"]) * 60.0) - 6)
	igual(j.frade.vida, vida, "enquanto avisa não dói")
	await _passos(20)
	confere(j.frade.vida < vida, "depois arde")
	var fora := j.frade.vida
	j.frade.position += Vector3(3.0, 0, 0)
	await _passos(60)
	igual(j.frade.vida, fora, "fora do círculo não dói (a %.1f m, com %d à volta)" % [(a["onde"] as Vector3).distance_to(j.frade.position), j.camponeses.size()])
	confere(await _ate(func() -> bool: return j.elites.areas.all(func(o: Dictionary) -> bool: return o["n"] != a["n"]), 5.0), "não se apagou")
	await _fechar()


func teste_a_palicada_fecha_o_caminho_e_some() -> void:
	await _limpo()
	var c := _elite("cepo", ["muro"], 6.0)
	c.velocidade = 0.0
	var t := j.terreno as TerrenoMundo
	confere(await _ate(func() -> bool: return not t.estacas.is_empty(), 6.0), "não subiu")
	var m: Dictionary = j.elites.muros[0]
	var meio: Vector3 = ((m["pontos"] as Array)[1] + (m["pontos"] as Array)[2]) / 2.0
	var de := j.frade.position
	var p := de
	for i in 60:
		p = t.limitar(p, p + (meio - de).normalized() * 0.06, 0.35)
	confere(p.distance_to(de) < meio.distance_to(de), "passou pela paliçada: andou %.1f" % p.distance_to(de))
	confere(await _ate(func() -> bool: return t.estacas.is_empty(), 6.0), "não baixou")
	await _fechar()


func teste_o_laco_reparte_o_que_ela_leva() -> void:
	await _limpo()
	var c := _elite("cepo", ["elo"], 3.0)
	var perto: Array[Campones] = []
	for i in 2:
		perto.append(_boneco("ajudante", j.frade.position + Vector3(3.0, 0, 1.2 + i)))
	await _passos(40)
	igual(c.ligados.size(), 2, "ligados")
	var antes := [c.vida, perto[0].vida, perto[1].vida]
	c.apanhar(40, j.frade)
	igual([int(antes[0]) - c.vida, int(antes[1]) - perto[0].vida, int(antes[2]) - perto[1].vida], [20, 10, 10], "metade para ela, metade para os dois")
	for o in perto:
		o.apanhar(9999, j.frade)
	var so := c.vida
	c.apanhar(40, j.frade)
	igual(so - c.vida, 40, "sem ligados leva tudo")
	await _fechar()


func teste_o_estouro_avisa_ao_cair_e_o_sequito_rebenta_mais_fraco() -> void:
	await _limpo()
	var c := _elite("cepo", ["estouro"], 1.5)
	c.apanhar(99999, j.frade)
	igual(j.elites.areas.size(), 1, "marcou onde caiu")
	var vida := j.frade.vida
	await _passos(roundi((float(_p["estouro"]["aviso_s"]) - 0.2) * 60.0))
	igual(j.frade.vida, vida, "dá tempo de sair")
	await _passos(24)
	confere(j.frade.vida < vida, "quem fica apanha")
	igual(j.elites.areas.size(), 0, "rebenta uma vez")
	var s := _boneco("ajudante", j.frade.position + Vector3(6, 0, 0))
	s.sequito_de.assign(["estouro"])
	s.apanhar(9999, j.frade)
	confere(float(j.elites.areas[0]["raio"]) < float(_p["estouro"]["raio_m"]), "o do séquito é menor")
	j.levar_para(j.frade.position)
	igual(j.elites.areas.size(), 0, "viajou: nada fica")
	await _fechar()


func teste_a_elite_larga_sempre_uma_peca() -> void:
	await _limpo()
	j.despojos.no_chao.clear()
	var ordem: Array = (Dados.tabela("pecas")["raridades"] as Dictionary).keys()
	for i in 3:
		_elite("miliciano", ["brasa"]).apanhar(99999, j.frade)
	igual(j.despojos.no_chao.size(), 3, "três quedas, três peças")
	for n in j.despojos.no_chao:
		confere(ordem.find(n["item"]["raridade"]) >= ordem.find("magico"), "largou %s" % n["item"]["raridade"])
	await _fechar()
