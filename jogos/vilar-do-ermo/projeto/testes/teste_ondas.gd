extends CasoDeJornada
## As Ondas (sem-fim.md, passo 1): tempo e tetos, ofertas, Almas, chefe, baús, cair, sair e o que fica escrito no save.

const SAVES: Array[String] = ["salvo_v2_no_meio", "salvo_v2_vale_zerado", "salvo_v4_nivel_8", "salvo_v5", "salvo_v8_casal", "salvo_v8_vale_lendaria", "salvo_v9_2a", "salvo_v9_perdida", "salvo_v9_tregua", "salvo_v9_vale_perdido"]

var o: Ondas


## No vale tomado, com a partida a correr. O herói não cai, para se ver a regra e não a luta.
func _nas_ondas(com := {}) -> void:
	await _abrir(com)
	await vale_todo()
	o = j.atividades.ondas
	(j.frade as Frade).protegido = true
	j._comecar_ondas()
	await _passos(2)


func _calar_os_mortos() -> void:
	for l in j.lacaios.duplicate():
		j.perder_lacaio(l)
		l.queue_free()


## Acaba esta onda e aceita a oferta `qual` (ou a primeira).
func _passar_a_onda(qual := "") -> void:
	o.resta = 0.01
	await _ate(func() -> bool: return o.fase in [Ondas.Fase.ESCOLHA, Ondas.Fase.CHEFE], 5.0)
	if o.fase == Ondas.Fase.ESCOLHA:
		if qual != "":
			o.na_mesa[0] = qual
		o.escolher(0)
	await _passos(1)


func _ate_o_chefe() -> void:
	while o.fase != Ondas.Fase.CHEFE:
		await _passar_a_onda()


func _derrubar_o_chefe() -> bool:
	await _ate(func() -> bool: return j.camponeses.any(func(c: Campones) -> bool: return c.tipo == "domingos"), 8.0)
	for c: Campones in j.camponeses.duplicate():
		if c.tipo == "domingos":
			while c.vivo():
				c.apanhar(9999, j.frade)
				await _passos(1)
	return o.fase == Ondas.Fase.VITORIA


func teste_so_abre_com_o_vale_todo_e_so_no_meio_do_adro() -> void:
	await _abrir()
	o = j.atividades.ondas
	confere(not o.aberta() and j.sem_ondas() != "" and not j.jogar_ondas(), "com cidades por vencer, não há Ondas")
	await vale_todo()
	confere(o.aberta(), "com o vale todo, há")
	j.levar_para(o.centro + Vector3(6, 0, 3))
	igual(o.rotulo(), "", "longe do meio, a Ermida continua com o que é dela")
	j.levar_para(o.centro)
	igual(j.atividades.aqui(), o, "no meio do adro são as Ondas")
	confere(j.jogar_ondas() and o.fase == Ondas.Fase.ONDA, "no adro começa logo")
	await _fechar()


## Cinco ondas de 45 s, com gente sempre a entrar e nunca acima do teto da onda nem do aparelho.
func teste_as_ondas_duram_45_s_e_respeitam_os_tetos() -> void:
	for teto: int in [40, 14]:
		await _nas_ondas()
		j.horda.ritmo.por_teto(teto)
		o.aparelho = j.horda.teto(false)
		var pico := 0
		var vazio := 0.0
		var pior := 0.0
		for onda in ([1, 5] if teto == 40 else [5]):
			while o.onda < onda:
				await _passar_a_onda()
			var t := 0.0
			while o.fase == Ondas.Fase.ONDA and t < 60.0:
				await get_tree().physics_frame
				t += 1.0 / 60.0
				pico = maxi(pico, j.camponeses.size())
				if j.camponeses.size() > mini(teto, o.em_cena()):
					confere(false, "onda %d: %d de pé, cabem %d" % [onda, j.camponeses.size(), mini(teto, o.em_cena())])
					break
				vazio = vazio + 1.0 / 60.0 if j.camponeses.is_empty() else 0.0
				pior = maxf(pior, vazio)
			confere(absf(t - 45.0) < 0.3, "a onda %d durou %.1f s" % [onda, t])
		confere(pior < 2.5, "%.1f s sem ninguém no adro" % pior)
		confere(pico > teto * 0.6, "encheu: %d de %d" % [pico, teto])
		await _fechar()


## O dano deles é o do degrau, e a vida é a do campo.
func teste_o_dano_deles_e_o_do_degrau() -> void:
	await _nas_ondas()
	await _ate(func() -> bool: return j.camponeses.size() >= 4, 6.0)
	for c: Campones in j.camponeses.slice(0, 4):
		var igual_a_ele := Campones.novo(j, c.tipo, o.centro, 3)
		confere(absf(c.dano - igual_a_ele.dano * float(o.regra()["dano_deles"])) <= 1.0, "%s: %d de %d" % [c.tipo, c.dano, igual_a_ele.dano])
		igual(c.vida_maxima, igual_a_ele.vida_maxima, "vida de " + c.tipo)
		igual_a_ele.free()
	await _fechar()


## Quem atira fica para trás e sobra: nunca mais de duas arqueiras de pé, por mais grupos que entrem.
func teste_nunca_mais_de_duas_arqueiras() -> void:
	await _nas_ondas()
	_calar_os_mortos()
	while o.onda < 5:
		await _passar_a_onda()
	var pior := 0
	var regra: Dictionary = o.regra()["atiram"]
	while o.fase == Ondas.Fase.ONDA:
		await get_tree().physics_frame
		pior = maxi(pior, j.camponeses.filter(func(c: Campones) -> bool: return c.tipo == regra["tipo"] and c.na_luta()).size())
		for c: Campones in j.camponeses.duplicate():  # ele derruba os outros todos
			if c.tipo != regra["tipo"] and c.na_luta() and c.distancia(j.frade) < 6.0:
				c.apanhar(9999, j.frade)
	confere(pior > 0 and pior <= int(regra["no_maximo"]), "%d de pé" % pior)
	await _fechar()


## O norte é da capela: por ali ninguém entra.
func teste_ninguem_entra_por_tras_da_capela() -> void:
	await _nas_ondas()
	var norte := Regiao.em3(Planta.para_fora(o.local, Vector2(0, -1))) - o.centro
	var vistos := {}
	var por_la := 0
	for i in 60 * 40:
		await get_tree().physics_frame
		for c in j.camponeses:
			if not vistos.has(c):
				vistos[c] = true
				var de := c.position - j.frade.position
				if rad_to_deg(de.angle_to(norte)) < float(o.regra()["entrada"]["nao_vem_graus"]) / 2.0 - 8.0 and de.length() > 8.0:
					por_la += 1
	confere(vistos.size() > 12, "entraram %d" % vistos.size())
	igual(por_la, 0, "vindos de trás da capela")
	await _fechar()


## Uma de Almas, uma de ajuda e outra; nenhuma volta, e as em vigor somam-se até ao chefe.
func teste_ofertas_somam_nao_se_repetem_e_valem_no_chefe() -> void:
	await _nas_ondas()
	_calar_os_mortos()
	var vistas: Array[String] = []
	for quer: String in ["procissao", "chao_em_brasa", "", ""]:
		o.resta = 0.01
		await _ate(func() -> bool: return o.fase == Ondas.Fase.ESCOLHA, 5.0)
		igual(o.na_mesa.size(), 3, "três na mesa")
		for q in o.na_mesa:
			confere(q not in o.ofertas and o.na_mesa.count(q) == 1, "%s já foi ou está duas vezes" % q)
		var tipos := o.na_mesa.map(func(q: String) -> String: return o.regra()["ofertas"][q]["tipo"])
		if o.ofertas.is_empty():
			confere("almas" in tipos and "ajuda" in tipos, "uma de cada: %s" % [tipos])
		if quer != "":
			o.na_mesa[0] = quer
		vistas.append(o.na_mesa[0])
		o.escolher(0)
		await _passos(1)
	igual(o.ofertas, vistas, "todas em vigor")
	igual([o.soma("elite_almas"), o.soma("elites")], [2.0, 1.0], "a Procissão")
	confere("brasa" in o._poderes(), "toda elite acende o chão")
	o.ofertas.assign(["visita_do_chefe", "campas_abertas"])
	var covas := [0]  # contam-se a abrir: ele pode erguer uma logo a seguir
	var ouve := func(_o: Vector3) -> void: covas[0] += 1
	Eventos.cova_abriu.connect(ouve)
	o.resta = 0.01
	await _ate(func() -> bool: return o.fase == Ondas.Fase.CHEFE, 5.0)
	Eventos.cova_abriu.disconnect(ouve)
	igual(covas[0], 4, "as campas dão corpos também no chefe")
	confere(o._do_chefe.membros.any(func(m: Dictionary) -> bool: return m.has("elite")), "o chefe traz uma elite")
	var antes := o.almas
	confere(await _derrubar_o_chefe(), "caiu o chefe, acabou")
	confere(o.almas - antes >= 15 + 18, "o chefe deu %d" % (o.almas - antes))
	await _fechar()


## Uma onda vencida paga 2, a elite 3, e as quedas com o teto do aparelho; tiro no escuro não rende nada mais.
func teste_almas_de_quedas_elites_e_onda() -> void:
	await _nas_ondas()
	_calar_os_mortos()
	var r: Dictionary = o.regra()["almas"]
	var c := _boneco("ajudante", o.centro + Vector3(4, 0, 4))
	o.almas = 0
	var por_alma := int(r["quedas_por_alma"]["40"])
	for i in por_alma * (int(r["das_quedas_ate"]) + 3):
		o.queda(c)
	igual(o.almas, int(r["das_quedas_ate"]), "as quedas param no máximo da onda")
	confere(not o.paga_xp(), "e, passadas %d, já não ensinam" % int(o.regra()["xp"]["quedas_que_pagam"]))
	c.poderes.assign(["brasa"])
	o.queda(c)
	igual(o.almas, int(r["das_quedas_ate"]) + int(r["elite"]), "a elite")
	var antes := o.almas
	j.frade.vida = 20
	(j.frade as Frade).pocoes = 0
	o.resta = 0.01
	await _ate(func() -> bool: return o.fase == Ondas.Fase.RESPIRO, 1.0)
	igual([j.frade.vida, (j.frade as Frade).pocoes], [j.frade.vida_maxima, int(o.regra()["fim_de_onda_pocoes"])], "aguentar cura e devolve poções")
	igual(o.almas - antes, int(r["onda"]), "aguentar a onda")
	igual(int(j.heroi.ondas["partida"]["almas"]), o.almas, "fica escrito no fim da onda")
	igual(j.camponeses.filter(func(q: Campones) -> bool: return q.na_luta() and q.conta).size(), 0, "ninguém fica a lutar")
	await _fechar()


## Nas Ondas a queda ensina uma parte e não larga ouro nem peça.
func teste_a_queda_so_ensina() -> void:
	await _nas_ondas()
	var ouro := j.heroi.ouro
	var bolsa := j.heroi.bolsa.size()
	var xp := j.heroi.xp
	await _ate(func() -> bool: return j.camponeses.size() >= 3, 6.0)
	for c: Campones in j.camponeses.duplicate():
		c.apanhar(9999, j.frade)
	await _passos(30)
	confere(j.heroi.xp > xp, "deu experiência")
	igual([j.heroi.ouro, j.heroi.bolsa.size()], [ouro, bolsa], "sem ouro nem peça")
	await _fechar()


## Cair: metade das Almas, e nada mais se perde. Outra vez entrega o controle em menos de 2 s, inteiro e com os lacaios.
func teste_cair_paga_metade_e_outra_vez_e_ja() -> void:
	await _nas_ondas()
	var h := j.heroi
	h.xp = 40
	var antes := [h.nivel, h.xp, h.bolsa.size(), h.equipado.size(), h.ouro, j.mundo.conquistas()]
	var lacaios := j.lacaios.size()
	for b in o.chamados:
		b.dormir_de_novo()
	o.almas = 31
	(j.frade as Frade).protegido = false
	j.frade.apanhar(99999, null)
	await _ate(func() -> bool: return o.deve(), 4.0)
	igual([o.almas, o.venceu()], [15, false], "metade, para baixo")
	igual([h.nivel, h.xp, h.bolsa.size(), h.equipado.size(), h.ouro, j.mundo.conquistas()], antes, "não perde nada")
	confere(j.frade.vivo() and j.frade.position.distance_to(o.centro) < 3.0, "de pé no adro")
	igual(o.falta_para_o_bau("lendario"), "Só vencendo", "o Lendário fica fechado")
	igual(j.sem_ondas(), "Abra primeiro os baús.", "não começa outra sem fechar a conta")
	j.fechar_ondas(true)
	var t := 0.0
	while not (o.fase == Ondas.Fase.ONDA and j.estado == Jornada.Estado.JOGANDO and not j.frade.preso()) and t < 3.0:
		await get_tree().physics_frame
		t += 1.0 / 60.0
	confere(t < 2.0, "controle em %.1f s" % t)
	igual([o.onda, o.almas, o.ofertas.size()], [1, 0, 0], "partida nova")
	igual([j.lacaios.size(), j.frade.vida, (j.frade as Frade).pocoes], [lacaios, j.frade.vida_maxima, int((j.frade as Frade)._vida["pocao"]["cargas"])], "exército, vida e poções")
	igual(h.ouro - int(antes[4]), 15 * int(o.regra()["sobra_ouro"]), "a sobra virou ouro")
	await _fechar()


## Fora do adro: 5 s de aviso e a partida acaba; voltar a tempo cala o aviso.
func teste_sair_do_adro_avisa_e_acaba() -> void:
	await _nas_ondas()
	var avisos: Array[float] = []
	var ouve := func(s: float) -> void: avisos.append(s)
	Eventos.ondas_fora.connect(ouve)
	o.almas = 10
	var longe := j.terreno.limitar(o.centro, o.centro + Vector3(26, 0, 8), 0.4)
	j.frade.position = longe
	await _passos(120)
	confere(not avisos.is_empty() and o.andando(), "avisou e ainda espera")
	j.frade.position = o.centro
	await _passos(3)
	igual(avisos[-1], 0.0, "voltou: o aviso cala-se")
	for i in 60 * 6:
		if not o.andando():
			break
		j.frade.position = longe
		await get_tree().physics_frame
	confere(o.deve() and o.almas <= 5 + int(o.ganhas / 2.0), "saiu: baús com metade")
	Eventos.ondas_fora.disconnect(ouve)
	await _fechar()


## Fechar o jogo na onda 3 e abrir: paga uma vez, como quem caiu; abrir outra vez depois de fechar a conta não paga nada.
func teste_fechar_na_onda_3_paga_uma_vez_so() -> void:
	await _nas_ondas()
	while o.onda < 3:
		await _passar_a_onda()
	var escritas := int(j.heroi.ondas["partida"]["almas"])
	igual(int(j.heroi.ondas["partida"]["onda"]), 2, "duas ondas escritas")
	var d: Dictionary = JSON.parse_string(JSON.stringify(j.to_dict()))
	await _fechar()
	await _abrir({"salvo": d})
	o = j.atividades.ondas
	confere(o.deve() and not o.venceu(), "abre a dever os baús")
	igual(o.almas, floori(escritas * 0.5), "metade do que estava escrito")
	var ouro := j.heroi.ouro
	d = JSON.parse_string(JSON.stringify(j.to_dict()))  # fechou outra vez, sem abrir nenhum baú
	await _fechar()
	await _abrir({"salvo": d})
	o = j.atividades.ondas
	igual(o.almas, floori(escritas * 0.5), "não volta a cortar")
	j.fechar_ondas()
	igual(j.heroi.ouro - ouro, floori(escritas * 0.5) * int(o.regra()["sobra_ouro"]), "a sobra em ouro")
	d = JSON.parse_string(JSON.stringify(j.to_dict()))
	await _fechar()
	await _abrir({"salvo": d})
	confere(not j.atividades.ondas.deve() and j.atividades.ondas.aberta(), "pago: não deve mais nada")
	await _fechar()


## Cada baú cobra e dá na mesma hora; o que pede escolha fica pendente e tranca os outros.
func teste_os_quatro_baus() -> void:
	await _nas_ondas()
	await _ate_o_chefe()
	confere(await _derrubar_o_chefe(), "venceu")
	await _ate(func() -> bool: return o.deve(), 6.0)
	confere(o.venceu(), "contou como vencida")
	igual(int(j.heroi.recordes["ondas_degrau"]), 1, "degrau 1 vencido")
	o.almas = 200
	var h := j.heroi
	var antes := [h.ouro, h.ferro, h.bolsa.size()]
	confere(j.abrir_bau_das_ondas("ouro") and h.ouro > antes[0] and o.almas == 180, "ouro")
	confere(j.abrir_bau_das_ondas("ferro") and h.ferro == int(antes[1]) + 12 and o.almas == 160, "ferro")
	confere(j.abrir_bau_das_ondas("pecas") and h.bolsa.size() == int(antes[2]) + 1 and o.almas == 125, "a primeira peça já é dele")
	confere(not j.abrir_bau_das_ondas("ouro") and o.almas == 125, "com escolha à espera não se abre outro")
	j.despojos.escolher_encaixe("arma")
	igual([h.bolsa[-1]["encaixe"], h.bolsa[-1]["raridade"]], ["arma", "raro"], "a Rara, onde ele quis")
	confere(j.abrir_bau_das_ondas("lendario") and j.despojos.pendente["itens"].size() == 3, "três Lendárias para escolher")
	j.despojos.ficar_com(0)
	igual(h.bolsa[-1]["raridade"], "lendario", "ficou com uma")
	igual(o.falta_para_o_bau("lendario"), "Um por partida", "e só uma por partida")
	confere(not j.abrir_bau_das_ondas("pecas") or o.almas == 0, "faltam Almas para mais")
	await _fechar()


## O Cravo luta fora da praça dele: tem o dobro da vida, chama gente dos lados e a gente vem.
func teste_o_chefe_pede_ajuda_fora_da_cidade_dele() -> void:
	await _nas_ondas()
	_calar_os_mortos()
	await _ate_o_chefe()
	await _ate(func() -> bool: return j.camponeses.any(func(c: Campones) -> bool: return c.tipo == "domingos"), 8.0)
	var chefe: Campones = j.camponeses.filter(func(c: Campones) -> bool: return c.tipo == "domingos")[0]
	var normal := Campones.novo(j, "domingos", o.centro, 3)
	confere(absi(chefe.vida_maxima - 2 * normal.vida_maxima) <= 1, "vida a dobrar: %d e %d" % [chefe.vida_maxima, normal.vida_maxima])
	normal.free()
	var antes := o._do_chefe.membros.size()
	j.chamar_reforco(chefe)
	confere(o._do_chefe.membros.size() == antes + int(o.regra()["chefe"]["reforco"]), "vieram mais %d" % (o._do_chefe.membros.size() - antes))
	confere(j.camponeses.size() <= int(o.regra()["chefe"]["em_cena"]), "sem passar de %d de pé" % int(o.regra()["chefe"]["em_cena"]))
	await _fechar()


## Os postos do campo ao pé do adro dormem, e não se viaja a meio.
func teste_o_campo_em_volta_dorme() -> void:
	await _nas_ondas()
	for i in 60 * 6:
		await get_tree().physics_frame
	for e in j.encontros:
		var b: Bando = e["bando"]
		if b.posto.distance_to(o.centro) < float(o.regra()["sossego_m"]):
			confere(b.fase != Bando.Fase.ACORDADO, "%s acordou" % b.id)
	igual(j.sem_viagem(), "Durante as Ondas, não.", "viagem")
	await _fechar()


## Saves das versões 2 a 12 chegam à 13 sem perder nada, e o que faltava em `armas_vistas` fica.
func teste_saves_de_2_a_12_abrem_no_13() -> void:
	for nome in SAVES:
		var cru: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://testes/%s.json" % nome))
		var lido := Guardar.migrar(cru.duplicate(true))
		igual(int(lido["versao"]), 13, nome)
		for h: Dictionary in (lido["herois"] as Dictionary).values():
			igual([int(h["ondas"]["degrau_aberto"]), h["ondas"]["partida"], int(h["tormento_aberto"]), int(h["recordes"]["ondas_almas"])], [1, {}, 0, 0], nome + ": campos novos")
	var de_12 := Guardar.migrar(JSON.parse_string(FileAccess.get_file_as_string("res://testes/salvo_v9_2a.json")))
	de_12["versao"] = 12
	for h: Dictionary in (de_12["herois"] as Dictionary).values():
		for campo: String in ["ondas", "tormento_aberto"]:
			h.erase(campo)
		h["armas_vistas"] = ["cajado", "pa"]
		h["nivel"] = 12
		h["xp"] = 0
	var antes: Dictionary = de_12["herois"].duplicate(true)
	var no_13 := Guardar.migrar(de_12.duplicate(true))
	for id: String in antes:
		for campo: String in antes[id]:
			if campo != "recordes":
				igual(no_13["herois"][id][campo], antes[id][campo], "%s igual" % campo)
	await _abrir({"salvo": Guardar.da_partida(no_13)})
	igual([j.heroi.nivel, j.heroi.armas_vistas], [12, ["cajado", "pa"]], "nível e armas vistas")
	await _fechar()


## Um save mexido à mão não parte o jogo.
func teste_partida_estragada_no_save_vira_nenhuma() -> void:
	for p: Variant in [{"onda": "x"}, [], 7, {"degrau": 1, "onda": 2}]:
		igual(Heroi._ondas_de({"partida": p})["partida"], {}, "partida %s" % [p])
	igual(Heroi._ondas_de({"partida": {"degrau": 1.0, "onda": 3.0, "almas": -4.0}})["partida"], {"degrau": 1, "onda": 3, "almas": 0}, "Almas nunca negativas")


## Sem peça, fuga e golpe: quem larga tudo no fim da onda não é tocado.
func teste_quem_foge_nao_e_atingido() -> void:
	await _nas_ondas()
	await _ate(func() -> bool: return j.camponeses.size() >= 6, 8.0)
	o.resta = 0.01
	await _passos(3)
	var caidos := [0]
	var ouve := func(q: Node3D) -> void: caidos[0] += int(q is Campones)
	Eventos.personagem_morreu.connect(ouve)
	for c: Campones in j.camponeses.duplicate():
		if c.vivo():
			c.apanhar(9999, j.frade)
	await _passos(30)
	Eventos.personagem_morreu.disconnect(ouve)
	igual(caidos[0], 0, "ninguém cai a fugir")
	await _fechar()
