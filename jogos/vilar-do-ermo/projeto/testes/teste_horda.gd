extends CasoDeJornada
## A horda: teto, bandos de receita, acordar em cadeia, ondas, anéis, vez e gente do mato.


func _tipos(b: Bando) -> Array:
	return b.membros.map(func(m: Dictionary) -> String: return m["tipo"])


## Um lugar do campo sem parede à volta.
func _descampado() -> Vector3:
	for x in range(40, 340, 6):
		for y in range(40, 200, 6):
			var p := Vector3(x, 0, -y)
			var c := Vector2(x, -y)
			if j.regiao.uso_em(c) == Regiao.Uso.NADA and j.regiao.lugar_em(c) == null and c.distance_to(j.regiao.inicio) > 50.0 \
					and range(12).all(func(i: int) -> bool: return j.terreno.em_reta(p, p + Vector3(14, 0, 0).rotated(Vector3.UP, i * TAU / 12.0))):
				return p
	return Vector3.INF


func _bando_de(receita: String, onde: Vector3, quantos := 0, f := 4) -> Bando:
	var b := Bando.novo(j, "prova_%s_%d" % [receita, randi()], Vector2(onde.x, onde.z), f)
	b.formar(Bando.de_receita(Dados.tabela("horda")["receitas"][receita], j.sorte, f, quantos), j.sorte)
	j.encontros.append({"dados": {"id": b.id, "c": Vector2(onde.x, onde.z)}, "tipo": {"bau": false}, "volta": 0.0, "bando": b})
	return b


func teste_vinte_e_quatro_postos_e_um_bando_do_outro_lado_da_estrada() -> void:
	await _abrir()
	var postos := {}
	var pares := 0
	for e in j.regiao.encontros:
		postos[String(e["id"]).trim_suffix("b").trim_suffix("c")] = true
		pares += int(String(e["id"]).ends_with("b"))
	igual(postos.size(), int(Dados.tabela("horda")["campo"]["postos"]), "postos")
	confere(pares >= 8, "só %d postos têm bando do outro lado" % pares)
	for e in j.regiao.encontros:
		if String(e["id"]).ends_with("b"):
			var irmao: Dictionary = j.regiao.encontros.filter(func(o: Dictionary) -> bool: return o["id"] == String(e["id"]).trim_suffix("b"))[0]
			var d := (irmao["c"] as Vector2).distance_to(e["c"])
			confere(d > 6.0 and d < 16.0, "%s a %.1f m do irmão" % [e["id"], d])
	await _fechar()


func teste_cada_receita_traz_os_papeis_e_troca_quem_ainda_nao_vem() -> void:
	await _abrir()
	var receitas: Dictionary = Dados.tabela("horda")["receitas"]
	for nome: String in receitas:
		if nome in ["_leia", "troca"]:
			continue
		for f in [0, 4]:
			var gente := Bando.de_receita(receitas[nome], j.sorte, f)
			confere(gente.size() >= int(receitas[nome]["quantos"][0]) and gente.size() <= int(receitas[nome]["quantos"][1]), "%s com %d" % [nome, gente.size()])
			for g in gente:
				confere(f >= int(Dados.tabela("rpg")["inimigos"][g["tipo"]].get("desde_forca", 0)), "%s cedo demais em %s" % [g["tipo"], nome])
	var romaria := Bando.de_receita(receitas["romaria"], j.sorte, 4).map(func(g: Dictionary) -> String: return g["papel"])
	for papel: String in ["escudo", "cura", "atira", "fraco"]:
		confere(papel in romaria, "romaria sem %s" % papel)
	await _fechar()


func teste_os_escudos_ficam_por_fora_de_quem_atira() -> void:
	await _abrir()
	_sem_gente()
	var p := _descampado()
	var b := _bando_de("romaria", p)
	var longe := {}
	for m in b.membros:
		longe[m["papel"]] = maxf(longe.get(m["papel"], 0.0), (m["c"] as Vector2).distance_to(Vector2(p.x, p.z)))
	confere(longe["escudo"] > longe["fraco"] and longe["fraco"] > longe["atira"], "formação: %s" % longe)
	await _fechar()


func teste_o_bando_do_lado_acorda_logo_a_seguir() -> void:
	await _abrir({"paz": false})
	_sem_gente()
	j.comecou = true
	var p := _descampado()
	j.levar_para(p)
	j.frade.vida_maxima = 99999
	j.frade.vida = 99999
	var perto := _bando_de("ceifa", p + Vector3(9, 0, 0), 6)
	var ao_lado := _bando_de("ceifa", p + Vector3(12, 0, 8), 6)
	var longe := _bando_de("ceifa", p + Vector3(-11, 0, -26), 6)
	for b: Bando in [perto, ao_lado, longe]:
		b.acorda_a = 0.5
		b.montar()
	perto.perceber(true)
	confere(ao_lado.fase == Bando.Fase.DORMINDO, "acordou sem ouvir")
	confere(await _ate(func() -> bool: return ao_lado.fase == Bando.Fase.ACORDADO, 2.0), "o do lado não acordou")
	confere(longe.fase != Bando.Fase.ACORDADO, "o de longe também veio")
	await _fechar()


func teste_as_ondas_vem_juntas_e_cada_uma_de_outro_lado() -> void:
	await _abrir()
	_sem_gente()
	j.comecou = true
	var p := _descampado()
	j.levar_para(p)
	j.frade.vida_maxima = 99999
	j.frade.vida = 99999
	var lados: Array[float] = []
	var ouvir := func(_id: String, onde: Vector3) -> void: lados.append(Vector3.FORWARD.signed_angle_to((onde - j.frade.position).normalized(), Vector3.UP))
	Eventos.onda_entrou.connect(ouvir)
	var b := _bando_de("ceifa", p + Vector3(6, 0, 0), 18)
	b.despertar(true)
	await _ate(func() -> bool: return lados.size() >= 2, 6.0)
	Eventos.onda_entrou.disconnect(ouvir)
	confere(lados.size() >= 2, "só %d ondas" % lados.size())
	if lados.size() >= 2:
		confere(absf(angle_difference(lados[0], lados[1])) > 1.0, "as duas do mesmo lado")
	confere(j.camponeses.size() >= 2 * int(Dados.tabela("horda")["ondas"]["de_cada_vez"]), "entraram %d" % j.camponeses.size())
	confere(j.camponeses.size() <= j.teto_de_vivos(), "mais do que o teto")
	await _fechar()


func teste_quarenta_cercam_em_aneis_e_poucos_batem_de_cada_vez() -> void:
	await _abrir()
	_sem_gente()
	j.comecou = true
	var p := _descampado()
	j.levar_para(p)
	j.frade.vida_maxima = 99999
	j.frade.vida = 99999
	for i in 40:
		var c := _boneco(["vizinha", "ajudante", "restolha", "lobo"][i % 4], p + Vector3(5.0 + i % 5, 0, 0).rotated(Vector3.UP, i * 0.7), false)
		c.vida = 9999
	var pior := 0
	for k in 300:
		await _passos(1)
		var a_bater := j.camponeses.filter(func(c: Campones) -> bool: return j.vez.alvo_de(c) == j.frade).size()
		pior = maxi(pior, a_bater)
	igual(j.frade.max_atacantes, Vez.no_heroi(40), "vez com quarenta")
	confere(pior <= Vez.no_heroi(40) and pior >= 5, "em cima dele ao mesmo tempo: %d" % pior)
	var perto := j.camponeses.filter(func(c: Campones) -> bool: return c.distancia(j.frade) < 3.9).size()
	confere(perto >= 14, "só %d a menos de 3,9 m" % perto)
	var empilhados := 0
	for a in j.camponeses:
		for b in j.camponeses:
			empilhados += int(a != b and a.distancia(b) < 0.4)
	confere(empilhados <= 4, "%d empilhados" % (empilhados / 2))
	await _fechar()


func teste_fora_da_estrada_vem_gente_do_mato_e_parado_nao() -> void:
	await _abrir()
	_sem_gente()
	j.comecou = true
	var p := _descampado()
	j.levar_para(p)
	await _passos(900)
	confere(j.horda.do_mato == null, "parado, veio gente")
	var r: Dictionary = Dados.tabela("horda")["mato"]
	var veio := [-1.0]
	var t := 0.0
	while t < 20.0 and veio[0] < 0.0:
		j.frade.position = p + Vector3(5, 0, 0).rotated(Vector3.UP, t * 0.6)
		j.frade.vida = j.frade.vida_maxima
		await _passos(1)
		t += 1.0 / 60.0
		if j.camponeses.any(func(c: Campones) -> bool: return c.na_luta() and c.distancia(j.frade) < 9.0):
			veio[0] = t
	confere(veio[0] > float(r["andou_s"]) and veio[0] <= 15.0, "chegou aos %.1f s" % veio[0])
	j.levar_para(j.lugar_do_marco(Jornada.MOSTEIRO))
	igual(j.horda.do_mato, null, "seguiu-o até à base")
	await _fechar()


func teste_a_rezadeira_cura_e_um_golpe_cala_a() -> void:
	await _abrir()
	_sem_gente()
	var p := _descampado()
	j.levar_para(p)
	var ferido := _boneco("cepo", p + Vector3(6, 0, 0))
	ferido.vida = 5
	var ela := _boneco("rezadeira", p + Vector3(8, 0, 0), false)
	confere(await _ate(func() -> bool: return ela.estado == Campones.Estado.NOMEIA, 3.0), "não rezou")
	confere(await _ate(func() -> bool: return ferido.vida > 5, 4.0), "não curou")
	confere(await _ate(func() -> bool: return ela.estado == Campones.Estado.NOMEIA or ela.jeito.get("_cura") <= 0.0, 14.0), "não voltou a rezar")
	ferido.vida = 5
	await _ate(func() -> bool: return ela.estado == Campones.Estado.NOMEIA, 3.0)
	ela.apanhar(1, j.frade)
	await _passos(180)
	igual(ferido.vida, 5, "curou depois de calada")
	await _fechar()


func teste_o_capataz_manda_de_tras_e_sem_ele_param() -> void:
	await _abrir()
	_sem_gente()
	var p := _descampado()
	j.levar_para(p)
	j.frade.vida_maxima = 99999
	j.frade.vida = 99999
	var gente: Array[Campones] = []
	for i in 6:
		gente.append(_boneco("ajudante", p + Vector3(5, 0, i - 3), false))
	var ele := _boneco("capataz", p + Vector3(7, 0, 0), false)
	confere(await _ate(func() -> bool: return ele.estado == Campones.Estado.ORDENA, 4.0), "não mandou")
	confere(await _ate(func() -> bool: return gente.any(func(c: Campones) -> bool: return c.get("_mandado") > 0.0), 2.0), "ninguém ouviu")
	confere(ele.distancia(j.frade) > 3.0, "foi à frente dos seus")
	ele.morrer()
	confere(gente.any(func(c: Campones) -> bool: return c.estado == Campones.Estado.ESPANTO), "ninguém parou: %s" % [gente.map(func(c: Campones) -> int: return c.estado)])
	confere(gente.all(func(c: Campones) -> bool: return c.get("_mandado") <= 0.0), "a ordem ficou")
	await _fechar()


func teste_o_mesmo_premio_para_um_bando_grande() -> void:
	await _abrir()
	for e in j.encontros:
		var soma := 0.0
		var tem_elite: bool = (e["bando"] as Bando).membros.any(func(m: Dictionary) -> bool: return m.has("elite"))
		var campo: Dictionary = Dados.tabela("elites" if tem_elite else "horda")["campo"]
		for m: Dictionary in (e["bando"] as Bando).membros:
			if m["tipo"] != "capataz" and not m.has("elite"):  # a elite paga à parte
				soma += float(m["premio_vezes"])
		confere(soma <= float(campo["premio_de"]) + 0.01, "%s vale por %.1f" % [e["dados"]["id"], soma])
	await _fechar()
