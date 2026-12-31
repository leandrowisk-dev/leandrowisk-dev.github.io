extends CasoDeJornada
## A Besta do Ossário no mundo de verdade: num beco de 2,4 m, à entrada de uma cidade e com o jogo guardado a meio dela.

const ELA := "ossario_aberto"


func _pronto(lacaios := 0) -> void:
	_sem_gente()
	var h := j.heroi
	h.nivel = 12
	h.pontos = 20
	confere(h.escrever(ELA), "aprende a Besta: %s" % h.falta_para(ELA))
	j.aplicar_heroi()
	j.definir_contas(5)
	_exercito(lacaios)
	await _passos(150)


func _por_em(p: Vector2, para: Vector2) -> void:
	j.frade.position = Regiao.em3(p)
	j.frade.olhar_para(Regiao.em3(para))
	j.frade.direcao = Vector3.ZERO


func _saco(onde: Vector2) -> Campones:
	var c := _boneco("restolha", Regiao.em3(onde))
	c.position = Regiao.em3(onde)
	c.vida_maxima = 50000
	c.vida = 50000
	return c


## O ponto a `m` metros do começo da linha.
static func _ao_longo(linha: PackedVector2Array, m: float) -> Vector2:
	for i in linha.size() - 1:
		var t := linha[i].distance_to(linha[i + 1])
		if m <= t:
			return linha[i].lerp(linha[i + 1], m / t)
		m -= t
	return linha[-1]


## Ergue-a em `de`, com alguém em `ate`: chega lá, acerta, e nunca fica com o corpo dentro da parede.
func _luta_em(nome: String, de: Vector2, ate: Vector2, pisoes: int) -> void:
	_por_em(de, ate)
	await _passos(20)
	var c := _saco(ate)
	(j.frade as Frade).recargas.erase(ELA)
	j.frade.pedir(ELA)
	confere(await _ate(func() -> bool: return j.meu.besta != null, 2.0), "%s: não se ergueu" % nome)
	var b := j.meu.besta
	if b == null:
		return
	var fundo := 0.0
	var acertou := 0
	var vida := c.vida
	while j.meu.besta != null:
		await _passos(1)
		if not j.terreno.livre(b.position, b.raio - 0.05):
			fundo += 1.0 / 60.0
		if c.vida < vida:
			acertou += 1
			vida = c.vida
	confere(fundo < 0.2, "%s: %.1f s dentro da parede" % [nome, fundo])
	confere(acertou >= pisoes, "%s: acertou %d dos %d pisões que deu; ficou a %.1f m" % [nome, acertou, b.pisadas, b.position.distance_to(c.position)])
	j.camponeses.erase(c)
	c.queue_free()
	await _passos(5)


func teste_num_beco_de_2_4_m_chega_e_pisa() -> void:
	await _abrir()
	await _pronto()
	var becos := j.regiao.lugar("pedralva").ruas.filter(func(q: Dictionary) -> bool: return is_equal_approx(float(q["larg"]), 2.4))
	confere(becos.size() >= 3, "becos: %d" % becos.size())
	for i in 3:
		var linha: PackedVector2Array = becos[i]["pontos"]
		await _luta_em("beco %d" % i, _ao_longo(linha, 1.0), _ao_longo(linha, 9.0), 4)
	await _fechar()


func teste_a_entrada_da_cidade_passa_e_pisa_do_outro_lado() -> void:
	await _abrir()
	await _pronto()
	for id: String in ["vilar_do_ermo", "pedralva"]:
		var l := j.regiao.lugar(id)
		for t: Dictionary in l.tranqueiras:
			j.terreno.abrir(t["id"])
		var e: Dictionary = l.entradas[0]
		var dentro := ((l.praca["c"] as Vector2) - (e["c"] as Vector2)).normalized()
		await _luta_em("entrada de %s" % id, (e["c"] as Vector2) - dentro * 4.0, (e["c"] as Vector2) + dentro * 4.0, 4)
	await _fechar()


## [lacaios, os de elite, os emprestados].
func _conta() -> Array:
	return [j.lacaios.size(), j.lacaios.filter(func(l: Lacaio) -> bool: return l.elite).size(), j.lacaios.filter(func(l: Lacaio) -> bool: return l.emprestado).size()]


func teste_guardar_a_meio_dela_nao_perde_nada_nem_a_da_de_graca() -> void:
	await _abrir()
	await _pronto(1)
	j.definir_contas(4)
	for i in 3:
		j.nascer_do_marco(j.frade.position + Vector3(i - 1, 0, 1.5), i < 2, i == 2)
	await _passos(120)
	igual(_conta(), [4, 2, 1], "o exército: dois de elite, um comum, um emprestado")
	j.frade.pedir(ELA)
	confere(await _ate(func() -> bool: return j.meu.besta != null, 2.0), "não se ergueu")
	await _passos(120)
	igual(_conta(), [1, 1, 0], "saem o emprestado, o comum e um de elite")
	var d: Dictionary = JSON.parse_string(JSON.stringify(j.to_dict()))
	igual([int(d["lacaios"]), int(d["elites"]), int(d["emprestados"])], [4, 2, 1], "guarda os que ela tapa")
	await _fechar()
	j = Jornada.nova({"semente": 5, "cenario": false, "salvo": d})
	add_child(j)
	await _passos(5)
	igual([j.meu.besta] + _conta(), [null, 4, 2, 1], "volta sem Besta e com o exército inteiro")
	var f := j.frade as Frade
	confere(f.falta_a_ultimate() > 58.0 and not f.pode_usar(ELA), "a recarga conta inteira: %.1f" % f.falta_a_ultimate())
	await _fechar()
