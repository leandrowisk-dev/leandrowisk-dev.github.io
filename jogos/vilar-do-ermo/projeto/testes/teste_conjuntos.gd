extends CasoDeJornada
## Três peças da mesma armadura (livro/armaduras.md): cada uma das oito com o efeito dela, e sem ele com duas.

const LUGARES_DO_CORPO: Array[String] = ["cabeca", "peito", "bracos", "pernas", "pes"]

var f: Frade


func _so(familia: String, quantas := 3, arma := "pa_de_cova") -> void:
	await _abrir()
	_exercito(0)
	_sem_gente()
	f = j.frade as Frade
	f.comando.bebe_sozinho = 0
	_vestir(familia, quantas, arma)
	f.position = Regiao.em3(j.regiao.inicio) + Vector3(2.5, 0, 0)


func _vestir(familia: String, quantas: int, arma := "pa_de_cova") -> void:
	j.heroi.equipado = {"arma": Itens.feita("arma", 10, arma)}
	for i in quantas:
		j.heroi.equipado[LUGARES_DO_CORPO[i]] = Itens.feita(LUGARES_DO_CORPO[i], 10, familia)
	j.heroi.mudou.emit()
	f.aplicar_heroi()


func _a(metros: float, tipo := "capataz") -> Campones:
	var c := _boneco(tipo, f.position + Vector3(0, 0, metros))
	c.position = f.position + Vector3(0, 0, metros)
	return c


func _golpes(n: int) -> void:
	for i in n:
		f.pedir("atacar")
		await _ate(func() -> bool: return f.ator.acao == "attack")
		await _ate(func() -> bool: return not f.preso() and f._entre_golpes <= 0.0)


func teste_as_oito_tem_regra_e_texto_e_duas_pecas_nao_bastam() -> void:
	var r := Dados.tabela("conjuntos")
	var de: Array = Dados.tabela("familias")["armadura"].keys()
	igual((r["da"] as Dictionary).keys(), de, "uma regra para cada armadura")
	for familia: String in de:
		confere(Dados.tabela("pecas")["com_3"].has(familia), "%s sem texto" % familia)
		var h := Heroi.new()
		for e in LUGARES_DO_CORPO:
			var antes := h.do_conjunto(familia)
			igual(h.com_3(familia), r["da"][familia] if antes >= 3 else {}, "%s com %d" % [familia, antes])
			h.equipado[e] = Itens.feita(e, 10, familia)
	var item := Itens.feita("peito", 10, "couro_da_cova")
	confere(TextoDaPeca.do_conjunto(Heroi.new(), item).begins_with("3 peças (com esta, 1): O golpe de perto"), TextoDaPeca.do_conjunto(Heroi.new(), item))


func teste_coveiro_conjurar_nao_se_interrompe() -> void:
	for quantas: int in [2, 3]:
		await _so("couro_do_coveiro", quantas)
		f._desde_dano = 0.0
		f._comecar_habilidade("estilhaco")
		await _passos(2)
		f.apanhar(f.vida_maxima / 2, null)
		igual(f.ator.acao == "hit", quantas < 3, "%d peças: tropeçou a conjurar" % quantas)
		if quantas == 3:
			await _ate(func() -> bool: return not f.preso())
			f._imune = 0.0
			f._imune_tropeco = 0.0
			f.vida = f.vida_maxima
			f.apanhar(f.vida_maxima / 2, null)
			igual(f.ator.acao, "hit", "fora do gesto, tropeça como os outros")
		await _fechar()


func teste_copista_cada_quarto_golpe_da_o_dobro_de_mana() -> void:
	await _so("aco_do_copista")
	var c := _a(1.4)
	var ganhos: Array[float] = []
	for i in 8:
		f.mana = 0.0
		f.golpe_pegou(c)
		ganhos.append(snappedf(f.mana / j.heroi.mana_do_golpe(), 0.01))
	igual(ganhos, [1.0, 1.0, 1.0, 2.0, 1.0, 1.0, 1.0, 2.0] as Array[float], "por golpe")
	await _fechar()


func teste_abade_o_lacaio_perto_leva_dez_por_cento_menos() -> void:
	await _so("ouro_do_abade")
	_exercito(1)
	await _passos(5)
	var l: Lacaio = j.lacaios[0]
	l.pronto = true  # a erguer-se não apanha
	var leva: Array[int] = []
	for longe: float in [4.0, 6.0]:
		l.position = f.position + Vector3(longe, 0, 0)
		leva.append(l._medir(100, null))
	igual(leva, [90, 100] as Array[int], "a 4 e a 6 m")
	_vestir("ouro_do_abade", 2)
	l.position = f.position + Vector3(2, 0, 0)
	igual(l._medir(100, null), 100, "com duas peças")
	await _fechar()


func teste_cristal_mana_cheia_da_escudo_uma_vez_a_cada_30_s() -> void:
	await _so("cristal_dos_mortos")
	await _passos(2)
	igual(roundi(f.escudo), roundi(f.vida_maxima * 0.1), "10% da vida")
	f.escudo = 0.0
	f.mana = f.mana_maxima
	for i in 29:
		f._passo_dos_conjuntos(1.0)
	igual(f.escudo, 0.0, "antes dos 30 s")
	f.mana = 10.0
	f._passo_dos_conjuntos(2.0)
	igual(f.escudo, 0.0, "sem a mana cheia, espera")
	f.mana = f.mana_maxima
	f._passo_dos_conjuntos(0.1)
	igual(roundi(f.escudo), roundi(f.vida_maxima * 0.1), "outra vez")
	await _fechar()


func teste_garras_dez_por_cento_a_mais_em_quem_esta_quase_caido() -> void:
	await _so("garras_do_abismo")
	var c := _a(1.4)
	for caso: Array in [[1.0, 3], [0.34, 3], [0.34, 2]]:
		_vestir("garras_do_abismo", caso[1])
		c.vida = roundi(c.vida_maxima * caso[0])
		var chance := j.heroi.chance_de_critico()
		var saiu := 0
		for i in 4000:
			saiu += int(f.comando.critico_em(c, f.comando.critico.sai(chance)))
		var esperado: float = chance + (10.0 if caso[0] < 0.35 and caso[1] == 3 else 0.0)
		confere(absf(saiu / 40.0 - esperado) < 1.2, "vida %s, %d peças: %.1f%%, esperado %.1f%%" % [caso[0], caso[1], saiu / 40.0, esperado])
	await _fechar()


func teste_linho_conjura_a_andar_a_meia_velocidade() -> void:
	for quantas: int in [2, 3]:
		await _so("linho_do_claustro", quantas)
		f._comecar_habilidade("estilhaco")
		var de := f.position
		f.direcao = Vector3(1, 0, 0)
		var n := 0
		while f.conjurando() and n < 12:
			f.direcao = Vector3(1, 0, 0)
			await _passos(1)
			n += 1
		var andou := f.position.distance_to(de)
		var inteiro := j.passada() * j.heroi.vezes("velocidade_ao_andar_pct") * n / 60.0
		confere(n >= 8, "o gesto durou só %d passos" % n)
		confere(absf(andou - (inteiro * 0.5 if quantas == 3 else 0.0)) < inteiro * 0.12, "%d peças: andou %.2f de %.2f m" % [quantas, andou, inteiro])
		await _fechar()


## Pá: alcance 1,8. A 2,5 m o golpe só chega com o passo; a 3,2 m nem com ele. O cajado nunca o dá.
func teste_cova_o_golpe_de_perto_da_um_passo() -> void:
	for caso: Array in [[3, 2.5, "pa_de_cova", true], [2, 2.5, "pa_de_cova", false], [3, 3.2, "pa_de_cova", true], [3, 4.2, "pa_de_cova", false], [3, 2.5, "baculo", false], [3, 1.5, "pa_de_cova", false]]:
		await _so("couro_da_cova", caso[0], caso[2])
		var c := _a(caso[1])
		var de := f.position
		var tinha := c.vida
		f.pedir("atacar")
		await _passos(40)
		var andou := f.position.distance_to(de)
		igual(andou > 0.5, caso[3], "%s: andou %.2f m" % [caso, andou])
		confere(andou < 1.05, "%s: mais de 1 m (%.2f)" % [caso, andou])
		if caso[2] == "pa_de_cova" and caso[1] > 1.8:
			igual(c.vida < tinha, caso[3], "%s: acertou" % [caso])
		await _fechar()


func teste_cova_nao_atravessa_parede_nem_gente() -> void:
	await _so("couro_da_cova")
	var perto := _a(0.95, "restolha")
	var c := _a(2.5)
	var de := f.position
	f._dar_o_passo(c)
	await _passos(20)
	confere(f.position.distance_to(de) < 0.3, "passou por cima de quem está no meio: %.2f" % f.position.distance_to(de))
	perto.queue_free()
	j.camponeses.erase(perto)
	f.position = Regiao.em3(j.regiao.inicio + Vector2(-14.2, 1.0))
	c.position = f.position + Vector3(-2.4, 0, 0)  # do outro lado da parede da nave
	f._dar_o_passo(c)
	igual(f._passo_s, 0.0, "com parede no meio, não há passo")
	await _fechar()


func teste_finados_depois_da_esquiva_metade_da_mana_uma_vez_a_cada_10_s() -> void:
	await _so("manto_de_finados")
	var inteiro := float(f.regra_de("estilhaco")["mana"])
	var pagou: Array[bool] = []
	for espera: float in [0.0, 5.0, 10.0]:
		f._passo_dos_conjuntos(espera)
		f.recargas.clear()
		f._esquivar()
		await _ate(func() -> bool: return not f.preso() and not f.esquivando())
		f.mana = f.mana_maxima
		var antes := f.mana
		f.recargas.clear()
		f._comecar_habilidade("estilhaco")
		await _ate(func() -> bool: return f._valeu)
		var custou := antes - f.mana
		pagou.append(custou < inteiro * 0.6)
		await _ate(func() -> bool: return not f.preso())
	igual(pagou, [true, false, true] as Array[bool], "logo, antes dos 10 s, e depois")
	igual(float(f.regra_de("estilhaco")["mana"]), inteiro, "a seguinte custa inteira")
	f._finados_volta = 0.0
	f._esquivar()
	igual(float(f.regra_de("estilhaco")["mana"]), inteiro / 2.0, "a promessa está à vista no custo")
	f._passo_dos_conjuntos(3.1)
	igual(float(f.regra_de("estilhaco")["mana"]), inteiro, "ao fim de 3 s, passa")
	j.heroi.equipado["pernas"] = Itens.feita("pernas", 10, "manto_de_finados", "comum", {"custo_menor_pct": 10.0})
	f._finados_s = 3.0
	f.aplicar_heroi()
	igual(snappedf(f.regra_de("estilhaco")["mana"], 0.001), snappedf(float(j.heroi.habilidades()["estilhaco"]["por_grau"].get("mana", [0])[0] if j.heroi.habilidades()["estilhaco"]["por_grau"].has("mana") else j.heroi.habilidades()["estilhaco"]["mana"]) * (1.0 - j.heroi.soma("custo_menor_pct") / 100.0) / 2.0, 0.001), "primeiro o Menos custo, depois a metade")
	await _fechar()
