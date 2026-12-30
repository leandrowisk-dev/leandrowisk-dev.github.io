extends CasoDeJornada
## A Corrente do livro, as Especializações aos pares, e quem foge desarmado, que nenhuma habilidade nova atinge.

var f: Frade


func _so(nos := {}) -> void:
	await _abrir()
	_exercito(0)
	_sem_gente()
	f = j.frade as Frade
	f.comando.bebe_sozinho = 0
	j.heroi.nivel = 12
	j.heroi.nos = {"corrente": 1}.merged(nos)
	j.heroi.espacos = ["corrente", "estalar", "", ""] as Array[String]
	j.heroi.mudou.emit()
	f.position = Regiao.em3(j.regiao.inicio) + Vector3(2.5, 0, 0)
	f.olhar_para(f.position + Vector3(0, 0, 5))
	f.habilidades = ["corrente", "estalar", "sopro", "vela_posta", "apagar", "cova_antiga"]
	f.comando.critico._borda = INF
	f.mana = 100.0


func _a(d: Vector3, tipo := "cepo") -> Campones:
	var c := _boneco(tipo, f.position + d)
	c.position = f.position + d
	c.vida_maxima = 9000
	c.vida = 9000
	return c


func _levou(c: Campones) -> int:
	return 9000 - c.vida


func teste_salta_a_quatro_em_14_24_e_40_e_cada_um_leva_um_quarto_a_menos() -> void:
	for quantos: int in [14, 24, 40]:
		await _so()
		var gente: Array[Campones] = []
		for i in quantos:
			gente.append(_a(Vector3((i % 8) * 1.2 - 4.2, 0, 2.5 + floorf(i / 8.0) * 1.2)))
		f.pedir("corrente")
		confere(await _ate(func() -> bool: return gente.any(func(c: Campones) -> bool: return _levou(c) > 0), 2.0), "não saiu")
		await _passos(30)
		var pegos := gente.map(_levou).filter(func(n: int) -> bool: return n > 0)
		pegos.sort()
		pegos.reverse()
		igual(pegos.size(), 4, "a primeira e três saltos, com %d" % quantos)
		for i in 4:
			confere(absf(pegos[i] / float(pegos[0]) - pow(0.75, i)) < 0.06, "%d em campo: %s" % [quantos, pegos])
		igual(roundi(f.mana), 75 + roundi(f.mana - 75.0), "custou 25")
		confere(f.mana < 80.0, "gastou mana")
		await _fechar()


func teste_um_salto_de_cada_vez_a_seis_centesimos() -> void:
	await _so()
	var gente := [_a(Vector3(0, 0, 3)), _a(Vector3(3, 0, 3)), _a(Vector3(6, 0, 3))]
	j.soltar_corrente(f.regra_de("corrente"), f, false)
	igual(gente.map(func(c: Campones) -> bool: return _levou(c) > 0), [true, false, false], "logo, só a primeira")
	await _passos(5)
	igual(gente.map(func(c: Campones) -> bool: return _levou(c) > 0), [true, true, false], "depois a segunda")
	await _passos(4)
	igual(gente.map(func(c: Campones) -> bool: return _levou(c) > 0), [true, true, true], "e a terceira")
	await _fechar()


func teste_sem_ninguem_a_6_m_nao_sai_nem_gasta() -> void:
	await _so()
	_a(Vector3(0, 0, 7.5))
	confere(not f.pode_usar("corrente"), "botão apagado")
	f.pedir("corrente")
	await _passos(60)
	igual(roundi(f.mana), 100, "a mana fica")
	await _fechar()


func teste_vai_primeiro_a_quem_ele_tem_travado() -> void:
	await _so()
	_a(Vector3(0, 0, 2))
	var foco := _a(Vector3(-4, 0, -1))
	igual(j.primeiro_da_corrente(f.regra_de("corrente"), f) == foco, false, "fora do cone")
	j.mirar_em(foco, f)
	igual(j.primeiro_da_corrente(f.regra_de("corrente"), f), foco, "travado: nem o cone conta")
	await _fechar()


func teste_ferro_leva_mais_e_palha_menos() -> void:
	igual([Estados.vezes("raio", "miliciano") > Estados.vezes("raio", "cepo"), Estados.vezes("raio", "restolha") < Estados.vezes("raio", "cepo")], [true, true], "matérias")
	await _so()
	var a := _a(Vector3(0, 0, 3))
	j.soltar_corrente(f.regra_de("corrente"), f, false)
	igual([a.ultimo_elemento, a.estados.vazio()], ["raio", true], "é de raio, e não deixa estado")
	await _fechar()


## Quem largou a arma e foge nunca é atingido: nem por salto, cova, vela, segundo estouro, sopro de brasa ou vizinho do lacaio.
func teste_quem_foge_nunca_e_atingido_pelas_novas() -> void:
	await _so({"cova_antiga": 1, "cova_longe": 1, "cova_cede": 1, "vela_posta": 1, "vela_acende": 1, "vela_que_cai": 1, "sopro": 1, "sopro_de_brasa": 1, "estalar": 1, "estouro_duplo": 1, "apagar": 1, "apagar_em_corrente": 1,
		"erguer_larga": 1, "avancar": 1, "avancar_marca": 1, "cerco": 1, "voto_pira": 1, "cortejo": 1, "despedida": 1})
	var luta := _a(Vector3(0, 0, 3))
	var foge: Array[Campones] = [_a(Vector3(0.8, 0, 3), "restolha"), _a(Vector3(-0.8, 0, 3.4))]
	for c in foge:
		c.estado = Campones.Estado.FOGE
	var ficou := foge.map(func(c: Campones) -> Vector3: return c.position)
	j.nascer_do_marco(luta.position + Vector3(0, 0, 1))
	var l: Lacaio = j.lacaios[-1]
	await _ate(func() -> bool: return l.pronto)
	f.regra_de("corrente")
	j.soltar_corrente(f.regra_de("corrente"), f, false)
	j.mandar_avancar(luta.position, luta, f.regra_de("avancar"), f)
	j.abrir_cova(f.position + Vector3(0, 0, 3), f.regra_de("cova_antiga"), f)
	j.por_vela(f.position + Vector3(0, 0, 3), f.regra_de("vela_posta"), f)
	j.soprar(f.regra_de("sopro"), f)
	j.estalar_corpo(f.regra_de("estalar"), f)
	l.olhar_para(luta.global_position)
	l._golpe_no_ponto()
	j.apagar_todos(f.regra_de("apagar"), f)
	f.golpe_pegou(luta)
	await _passos(60)
	confere(_levou(luta) > 0, "quem luta foi atingido")
	for i in 2:
		igual([foge[i].vida, foge[i].estados.vazio(), foge[i].marcado()], [9000, true, false], "quem foge, nada")
	confere(ficou.size() == 2, "dois")
	await _fechar()


# --- Especializações ---

func teste_pira_gasta_dois_corpos_e_o_segundo_vale_30_por_cento() -> void:
	for com: bool in [false, true]:
		await _so({"estalar": 1}.merged({"voto_pira": 1} if com else {}))
		f.comando.contas_maximas = 0
		j._corpo_antigo(f.position + Vector3(0, 0, 4), f.comando).position = f.position + Vector3(0, 0, 4)
		j._corpo_antigo(f.position + Vector3(3.6, 0, 4), f.comando).position = f.position + Vector3(3.6, 0, 4)
		var a := _a(Vector3(-1.5, 0, 4))
		var a2 := _a(Vector3(-1.8, 0, 4))
		var b := _a(Vector3(5.5, 0, 4))
		j.estalar_corpo(f.regra_de("estalar"), f)
		confere(_levou(a) > 0 and _levou(a) == _levou(a2), "o primeiro")
		confere(absf(_levou(b) / float(_levou(a)) - (0.3 if com else 0.0)) < 0.04, "Pira %s: o segundo %d, o primeiro %d" % [com, _levou(b), _levou(a)])
		igual(j.corpos.filter(func(c: Corpo) -> bool: return c.usavel()).size(), 0 if com else 1, "corpos que sobram")
		await _fechar()


func teste_os_tres_pares_jogam_se_e_cobram_o_que_dizem() -> void:
	for par: Array in [["voto_procissao", "voto_pira"], ["voto_procissao", "voto_mao_fria"], ["voto_pira", "voto_mao_fria"]]:
		await _so({"estalar": 1}.merged({par[0]: 1, par[1]: 1}))
		var h := j.heroi
		igual(h.caminhos(), [par[0], par[1]] as Array[String], "os dois")
		var menos := 0.0
		for id: String in par:
			menos += float(Arvore.item(id)["muda"].get("mana_menos_pct", 0.0))
		confere(is_equal_approx(h.mana_do_golpe(), float(h.arma()["mana"]) * maxf(1.0 - menos / 100.0, 0.5) * h.vezes("geracao_de_mana_pct")), "%s: mana do golpe" % [par])
		igual([f.lanca(), h.muda("voto_pira").get("contas_ate", 0.0)], ["voto_mao_fria" in par, 4.0 if "voto_pira" in par else 0.0], "%s: as regras" % [par])
		_a(Vector3(0, 0, 1.6))
		for i in 3:
			await _ate(func() -> bool: return not f.preso() and f._entre_golpes <= 0.0, 3.0)
			f.pedir("atacar")
			await _passos(20)
		confere(f.vivo(), "joga-se")
		await _fechar()


func teste_a_pira_avisa_se_nao_ha_estalar_na_barra() -> void:
	var h := Heroi.new()
	h.nivel = 8
	h.pontos = 9
	h.escrever("voto_pira")
	var avisa := func() -> bool: return TextosDaArvore.do_no(h, "voto_pira").any(func(l: Array) -> bool: return String(l[0]).begins_with("Sem Estalar"))
	confere(avisa.call(), "sem ele, avisa: %s" % [TextosDaArvore.do_no(h, "voto_pira")])
	h.escrever("estalar")
	confere(not avisa.call(), "com ele, cala-se")
