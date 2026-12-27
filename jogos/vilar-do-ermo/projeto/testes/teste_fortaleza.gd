extends CasoDeJornada
## A vila inimiga é fortaleza que se vence uma vez, para sempre: vira lugar seguro, com viagem, Aldara, Rui e o baú.

var _f: Dictionary = Dados.tabela("ouro")["mosteiro"]["na_fortaleza"]


func teste_vencida_fica_vencida_e_o_premio_sai_uma_vez() -> void:
	await _abrir()
	_tomar("casal_do_souto")
	var c: Conquista = j.conquistas["casal_do_souto"]
	var tinha := [j.heroi.ouro, j.heroi.contas(), j.heroi.bolsa.size(), j.heroi.a_escolher.size()]
	for i in 60 * 40:  # quarenta minutos longe dela
		j._passo_dos_eventos(1.0)
	igual([j.mundo.tomado("casal_do_souto"), c.etapa, c.em_luta()], [true, Conquista.Etapa.TOMADA, false], "continua dele")
	j._tomar(c)
	igual([j.heroi.ouro, j.heroi.contas(), j.heroi.bolsa.size(), j.heroi.a_escolher.size()], tinha, "a segunda vez não paga")
	igual(j.despojos.pendente, {}, "nem abre outro prêmio")
	await _fechar()


## O prêmio passa todo por `Despojos.ficar_com`: a peça, depois o cajado da primeira, e mais nada a decidir.
func teste_o_premio_acaba_em_ficar_com() -> void:
	await _abrir()
	var vezes := {}
	for id in LUGARES:
		var c := _vencer_ate_o_dobre(id)
		c.etapa = Conquista.Etapa.TOMADA
		c.dobre_completo.emit(c)
		vezes[id] = 0
		while not j.despojos.pendente.is_empty() and vezes[id] < 5:
			confere(j.despojos.pendente.has("itens"), "%s: há sempre peças para escolher" % id)
			j.despojos.ficar_com(0)
			vezes[id] += 1
	igual(vezes, {"casal_do_souto": 2, "vilar_do_ermo": 1, "pedralva": 1}, "escolhas em cada uma")
	await _fechar()


func teste_aldara_rui_e_o_bau_atendem_em_cada_fortaleza() -> void:
	await _abrir()
	_exercito(0)
	igual(j.mosteiro.casa(j.onde_fica("pedralva")), Jornada.MOSTEIRO, "antes de vencer, só no mosteiro")
	for id in LUGARES:
		_tomar(id)
		j.encontros.clear()
		j.sem_luta = 99.0
		await _ate(func() -> bool: return not j.frade.preso(), 3.0)
		confere(j.viajar(id), "%s: viaja-se para lá" % id)
		confere(j.regiao.lugar(id).tranqueiras.all(func(t: Dictionary) -> bool: return not j.terreno.fechadas.has(t["id"])), "%s: nenhuma lenha a fechar rua" % id)
		await _ate(func() -> bool: return j.conquista_aqui() == j.conquistas[id], 5.0)
		igual(j.mosteiro.casa(j.frade.position), id, "é a casa mais perto")
		var quem := Mosteiro.GENTE + [Mosteiro.BAU]
		for q: String in quem:
			var onde := j.mosteiro.onde(q, id)
			confere(j.terreno.livre(onde, float(_f["folga_m"])), "%s em %s: chão livre" % [q, id])
			confere(j.regiao.lugar(id).retangulo().has_point(Vector2(onde.x, onde.z)), "%s em %s: dentro dela" % [q, id])
			confere(onde.distance_to(j.lugar_do_marco("%s/0" % id)) >= 2.0, "%s em %s: não tapa o Santuário" % [q, id])
			for outro: String in quem:
				confere(outro == q or onde.distance_to(j.mosteiro.onde(outro, id)) >= float(_f["entre_eles_m"]) - 0.01, "%s e %s em %s: longe um do outro" % [q, outro, id])
			j.levar_para(j.terreno.limitar(onde, onde + Vector3(0, 0, 1.3), 0.35))
			j.sem_luta = 99.0
			confere(await _ate(func() -> bool: return j.quem_no_patio() == q, 3.0), "%s em %s: o botão é o dele" % [q, id])
	await _fechar()


## Mesma banca, mesmo baú: o que se guardou num lugar está nos outros.
func teste_o_bau_e_um_so() -> void:
	await _abrir()
	_tomar("casal_do_souto")
	j.heroi.bau.append(Itens.feita("pes", 10, "couro_do_coveiro"))
	var banca := j.mosteiro.banca
	_tomar("vilar_do_ermo")
	confere(is_same(j.mosteiro.banca, banca) and j.heroi.bau.any(func(i: Dictionary) -> bool: return i["encaixe"] == "pes"), "o que guardou não está lá")
	await _fechar()


func teste_ele_nao_passa_por_cima_deles() -> void:
	await _abrir()
	_exercito(0)
	_tomar("casal_do_souto")
	var onde := j.mosteiro.onde("rui", "casal_do_souto")
	j.levar_para(onde + Vector3(0.2, 0, 0))
	await _passos(3)
	var longe := Vector2(j.frade.position.x - onde.x, j.frade.position.z - onde.z).length()
	confere(longe >= float(_f["corpo_m"]) - 0.05, "ficou a %.2f m" % longe)
	await _fechar()
