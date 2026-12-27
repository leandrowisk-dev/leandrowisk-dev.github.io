extends CasoDeJornada
## O prêmio é do bando, e um golpe só não rende vinte vezes: o que se paga no fim, os tetos por golpe e o corpo do lobo.


func _perto(valor: float, certo: float, folga: float, o_que: String) -> void:
	confere(absf(valor - certo) <= folga, "%s é %.2f, esperado %.2f" % [o_que, valor, certo])


func _bando(tipos: Array[String]) -> Bando:
	var b := Bando.novo(j, "prova_%d" % randi(), Vector2(j.frade.position.x + 3.0, j.frade.position.z), 2)
	for i in tipos.size():
		b.por(tipos[i], Vector2(j.frade.position.x + 3.0, j.frade.position.z + i * 0.8))
	b.vencido.connect(j._encontro_vencido)
	return b


func teste_parte_do_premio_dos_comuns_sai_quando_cai_o_ultimo() -> void:
	await _abrir()
	_exercito(0)
	_sem_gente()
	var pago := {"xp": 0.0, "ouro": 0.0}
	var tipos: Array[String] = ["ajudante", "ajudante", "ajudante", "ajudante"]
	var b := _bando(tipos)
	b.repartir_o_premio(4)
	b.montar()
	var xp := b.vivos[0].xp() * 4.0
	var ouro := Precos.da_queda("comum", 2, j.medida(), j.heroi) * 4.0
	var no_fim: Dictionary = Dados.tabela("horda")["premio"]["no_fim"]
	j.heroi.nivel = 5
	var antes := [j.heroi.nivel, j.heroi.xp, j.heroi.ouro]
	var grita := func(q: int, _o: Vector3, calado: bool) -> void:
		if not calado:
			pago["ouro"] += q
	Eventos.ouro_ganho.connect(grita)
	for i in 3:
		b.vivos[0].apanhar(9999, j.frade)
	_perto(float(b.conta["xp"]), xp * 0.75 * float(no_fim["xp"]), 0.1, "experiência que o bando ainda deve")
	igual(pago["ouro"], 0.0, "ninguém vê ouro antes do fim")
	b.vivos[0].apanhar(9999, j.frade)
	_perto(float(pago["ouro"]), ouro * float(no_fim["ouro"]), 1.0, "o ouro do fim, à vista")
	_perto(float(j.heroi.xp - int(antes[1])), xp, 1.0, "tudo somado, a mesma experiência")
	_perto(float(j.heroi.ouro - int(antes[2])), ouro, 1.0, "e o mesmo ouro")
	igual([b.conta["xp"], b.conta["ouro"], b.conta["fim"]], [0.0, 0.0, false], "conta fechada")
	Eventos.ouro_ganho.disconnect(grita)
	await _fechar()


func teste_a_peca_dos_comuns_cai_onde_caiu_o_ultimo() -> void:
	await _abrir()
	_exercito(0)
	_sem_gente()
	j.despojos.no_chao.clear()
	j.despojos._r["chance_inimigo"] = 1.0
	var tipos: Array[String] = ["ajudante", "ajudante", "ajudante"]
	var b := _bando(tipos)
	b.repartir_o_premio(2)
	b.montar()
	b.vivos[0].apanhar(9999, j.frade)
	b.vivos[0].apanhar(9999, j.frade)
	igual(j.despojos.no_chao.size(), 0, "nada antes do fim")
	b.vivos[0].apanhar(9999, j.frade)
	igual(j.despojos.no_chao.size(), 2, "o bando valia por dois: duas peças certas")
	j.despojos._r["chance_inimigo"] = 0.06
	await _fechar()


func teste_a_elite_paga_na_propria_queda() -> void:
	await _abrir()
	_exercito(0)
	_sem_gente()
	var tipos: Array[String] = ["capataz", "ajudante", "ajudante"]
	var b := _bando(tipos)
	b.montar()
	var antes := j.heroi.ouro
	b.vivos[0].apanhar(9999, j.frade)
	confere(j.heroi.ouro > antes, "o Capataz paga logo")
	igual(b.conta["ouro"], 0.0, "e não fica na conta do bando")
	await _fechar()


func teste_vinte_quedas_num_golpe_devolvem_o_teto_e_mais_nada() -> void:
	await _abrir()
	_exercito(0)
	_sem_gente()
	var c := j.meu
	var t: Dictionary = Dados.tabela("combate")["por_golpe"]
	c.mana_devolvida = Torneira.new(1000.0)
	c.cura_de_item = Torneira.new(1000.0)
	var f := j.frade as Frade
	f.mana = 0.0
	f.vida = 1
	c.novo_golpe()
	for i in 20:
		f.devolver_mana(5.0)
		f.curar_por_item(5.0)
	_perto(f.mana, float(t["mana"]), 0.01, "mana de um golpe")
	igual(f.vida - 1, floori(f.vida_maxima * float(t["vida_pct"]) / 100.0 + 0.001), "vida de um golpe")
	var vezes := 0
	for i in 20:
		vezes += int(c.cabe_no_golpe("ao_abater", 1.0) > 0.0)
	igual(vezes, int(t["ao_abater"]), "efeitos ao abater")
	c.novo_golpe()
	confere(f.devolver_mana(5.0) == 5, "outro golpe, outra conta")
	await _fechar()


func teste_sem_golpe_novo_a_conta_recomeca_sozinha() -> void:
	await _abrir()
	_exercito(0)
	_sem_gente()
	var c := j.meu
	c.novo_golpe()
	c.cabe_no_golpe("ao_abater", 99.0)
	igual(c.cabe_no_golpe("ao_abater", 1.0), 0.0, "cheio")
	c.passo(float(Dados.tabela("combate")["por_golpe"]["janela_s"]) + 0.01)
	igual(c.cabe_no_golpe("ao_abater", 1.0), 1.0, "o que os lacaios derrubam depois já conta de novo")
	await _fechar()


func teste_o_corpo_do_lobo_estoura_e_da_mana_mas_nao_se_ergue() -> void:
	await _abrir()
	_exercito(0)
	_sem_gente()
	for l: Lacaio in j.lacaios.duplicate():
		j.perder_lacaio(l)
		l.queue_free()
	j.lacaios.clear()
	for corpo: Corpo in j.corpos.duplicate():
		corpo.afundar(0.0)
	var lobo := _boneco("lobo", j.frade.position + Vector3(1.5, 0, 0))
	lobo.apanhar(9999, j.frade)
	await _passos(90)
	igual(j.corpos.size(), 1, "um corpo no chão")
	var do_lobo := j.corpos[0]
	igual([j.corpo_perto(j.frade.position, 6.0), j.corpo_perto(j.frade.position, 6.0, true)], [do_lobo, null], "serve, mas não para erguer")
	await _passos(60 * 5)
	igual(j.lacaios.size(), 0, "ninguém se ergueu do lobo")
	confere(j._corpo_que_estoura(4.0, j.frade.position, 6.0) == do_lobo or do_lobo.gasto, "o Estalar aceita-o")
	var gente := _boneco("ajudante", j.frade.position + Vector3(-1.5, 0, 0))
	gente.apanhar(9999, j.frade)
	await _passos(60 * 6)
	igual(j.lacaios.size(), 1, "o do ajudante ergue-se")
	await _fechar()
