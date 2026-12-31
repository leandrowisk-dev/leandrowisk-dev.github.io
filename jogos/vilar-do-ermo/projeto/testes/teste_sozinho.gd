extends CasoDeJornada
## Os lugares do vale servem às seis classes: com a classe de prova, que não ergue ninguém, tudo se faz sozinho
## e o prêmio é o da ficha dela.


func _entrar() -> void:
	ClasseDeProva.vestir()
	await _abrir()
	if j._primeiro:
		j._primeiro.dormir_de_novo()
		j._primeiro = null
	j.comecou = true
	j.encontros.clear()


func _sair() -> void:
	ClasseDeProva.despir()
	await _fechar()


func _andar(ate: Vector3, chega := 0.35, limite := 20.0) -> float:
	for i in roundi(limite * 60.0):
		if j.frade.position.distance_to(ate) <= chega:
			j.frade.direcao = Vector3.ZERO
			return i / 60.0
		var d := j.terreno.rumo(j.frade.position, ate) - j.frade.position
		d.y = 0.0
		j.frade.direcao = d.normalized()
		await get_tree().physics_frame
	j.frade.direcao = Vector3.ZERO
	return INF


func _ao_lado(c: Vector3, m: float) -> Vector3:
	for i in 24:
		var q := c + Vector3.RIGHT.rotated(Vector3.UP, TAU * i / 24.0) * m
		if (j.terreno as TerrenoMundo).livre(q, 0.45):
			return q
	return c


## Bate até acabar; devolve quantos golpes foram precisos.
func _bater_ate(acabou: Callable, limite := 40) -> int:
	for n in limite:
		if acabou.call():
			return n
		(j.frade as Frade).pedir("atacar")
		await _passos(50)
	return limite


func teste_a_anta_abre_com_ele_sozinho_a_andar() -> void:
	await _entrar()
	var a := j.atividades.de("anta_da_moura") as AtividadeAnta
	j.levar_para(a.ponto("laje", 0))
	await _passos(5)
	igual(a.em_baixo(), [0], "a laje que ele pisa")
	confere(j.uso_aqui() != "Deixar", "ofereceu deixar um ajudante sem ter nenhum")
	for i: int in [1, 2]:
		confere(await _andar(a.ponto("laje", i)) < INF, "não chegou à laje %d" % i)
	confere(await _ate(func() -> bool: return a.aberta, 5.0), "não abriu: %s" % a.frase())
	confere(await _andar(a.ponto("usar"), 0.5) < INF, "não chegou à boca")
	for i in 200:
		j.frade.direcao = (a.ponto("dentro") - j.frade.position).normalized()
		await get_tree().physics_frame
	j.frade.direcao = Vector3.ZERO
	confere(j.frade.position.distance_to(a.ponto("dentro")) < 0.8, "não entrou a tempo: %.1f m" % j.frade.position.distance_to(a.ponto("dentro")))
	confere(a.aberta, "fechou com ele lá dentro")
	await _sair()


func teste_a_laje_pisada_sobe_se_ele_demora() -> void:
	await _entrar()
	var a := j.atividades.de("anta_da_moura") as AtividadeAnta
	j.levar_para(a.ponto("laje", 0))
	await _passos(5)
	j.levar_para(a.ponto("usar"))
	var s := float(a.regra()["pisada_s"])
	await _passos(roundi((s - 1.0) * 60.0))
	igual(a.em_baixo(), [0], "ainda em baixo")
	await _passos(90)
	igual(a.em_baixo(), [], "já subiu")
	await _sair()


func teste_a_comporta_abre_aos_golpes_dele() -> void:
	await _entrar()
	var a := j.atividades.de("moinho_do_passadico") as AtividadeMoinho
	j.levar_para(j.terreno.limitar(a.centro, a.ponto("comporta") + Vector3(-1.5, 0, 1.0), 0.3))
	var golpes: int = await _bater_ate(func() -> bool: return a.comporta <= 0.0)
	confere(golpes < 25, "comporta com %.0f depois de %d golpes" % [a.comporta, golpes])
	await _sair()


func teste_a_lenha_abre_aos_golpes_dele() -> void:
	await _entrar()
	_sem_gente()
	for id: String in ["pedralva", "vilar_do_ermo"]:
		for t: Dictionary in j.regiao.lugar(id).tranqueiras:
			var c: Conquista = j.conquistas[id]
			j.levar_para(_ao_lado(Regiao.em3(t["c"]), 1.9))
			var golpes: int = await _bater_ate(func() -> bool: return c.tranqueiras[t["id"]] <= 0.0)
			confere(golpes >= 2 and golpes < 25, "%s: %d golpes, falta %.0f" % [t["id"], golpes, c.tranqueiras[t["id"]]])
	await _sair()


func teste_o_dobre_vai_ate_ao_fim_sem_ajudantes() -> void:
	await _entrar()
	var c := _vencer_ate_o_dobre("casal_do_souto")
	j.levar_para(c.praca())
	await _ate(func() -> bool: return j.sem_luta > 1.1, 5.0)
	igual(j.uso_aqui(), "Dobre", "botão")
	c.comecar_dobre()
	c._ondas_dadas = 9
	c.dobre = 0.8
	confere(await _ate(func() -> bool: return c.etapa == Conquista.Etapa.TOMADA, 60.0), "parou em %.2f" % c.dobre)
	await _sair()


func teste_o_premio_e_o_da_classe_e_ninguem_ganha_lacaio() -> void:
	await _entrar()
	var antes := j.heroi.dano()
	igual(j.despojos.dar({"reforco": 1}, true), Classe.atual()["reforco"]["ganhou"], "diz")
	igual(j.lacaios.size(), 0, "lacaios")
	confere(j.heroi.dano() > antes, "o dano dele não subiu: %d" % j.heroi.dano())
	igual(TextosDosLugares.ganha("cemiterio"), [["espada", "Você bate +30% por 5 min"]], "cartão do cemitério")
	igual(TextosDosLugares.ganha("moinho"), [["espada", "Você bate +20% por 3 min"]], "cartão do moinho")
	for t: String in TextosDosLugares.frases():
		confere(not t.to_lower().contains("lacaio"), "fala de lacaio a quem não os tem: " + t)
	for tipo: String in TextosDosLugares.TEXTOS:
		confere(not str(TextosDosLugares.TEXTOS[tipo]).to_lower().contains("lacaio"), "fala de lacaio: " + tipo)
	await _sair()


func teste_o_fio_dura_ao_recarregar_e_acaba() -> void:
	await _entrar()
	var antes := j.heroi.dano()
	j.dar_gume(30.0, 1.0)
	confere(j.heroi.dano() > antes, "sem fio")
	await _passos(90)
	igual(j.heroi.dano(), antes, "dano depois do prazo")
	await _sair()


func teste_na_classe_dos_lacaios_o_fio_continua_deles() -> void:
	await _abrir()
	var antes := j.heroi.dano()
	j.dar_gume(20.0, 9.0)
	igual([j.heroi.dano(), j.bencao_do_lacaio()], [antes, 20.0], "dele e deles")
	igual(TextosDosLugares.ganha("moinho"), [["cranio", "Lacaios batem +20% por 3 min"]], "cartão")
	await _fechar()
