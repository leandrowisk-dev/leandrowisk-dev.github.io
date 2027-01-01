extends CasoDeJornada
## As Ondas (sem-fim.md, passo 1): tempo e tetos, ofertas, Almas, chefe, baús, cair, sair e o que fica escrito no save.

const SAVES: Array[String] = ["salvo_v2_no_meio", "salvo_v2_vale_zerado", "salvo_v4_nivel_8", "salvo_v5", "salvo_v8_casal", "salvo_v8_vale_lendaria", "salvo_v9_2a", "salvo_v9_perdida", "salvo_v9_tregua", "salvo_v9_vale_perdido"]

var o: Ondas


## No vale tomado, com a partida a correr. O herói não cai, para se ver a regra e não a luta.
func _nas_ondas(com := {}) -> void:
	await _abrir(com)
	await vale_todo()
	o = j.atividades.ondas
	j.heroi.ondas["degrau_aberto"] = int(com.get("degrau", 1))
	o.pedir_degrau()
	(j.frade as Frade).protegido = true
	j._comecar_ondas()
	await _passos(2)


## Quem só serviu para comparar nunca entrou em cena: o corpo dele ainda anda solto e tem de ir com ele.
func _largar(c: Campones) -> void:
	if c.ator and c.ator.get_parent() == null:
		c.ator.free()
	c.free()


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
	for tipo in o._chefes.duplicate():
		await _ate(func() -> bool: return j.camponeses.any(func(c: Campones) -> bool: return c.tipo == tipo), 8.0)
		confere(o.fase == Ondas.Fase.CHEFE, "com %s de pé ainda não acabou" % tipo)
		for c: Campones in j.camponeses.duplicate():
			if c.tipo == tipo:
				while c.vivo():
					c.apanhar(9999999, j.frade)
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
		_largar(igual_a_ele)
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


## Cair: ficam 3/4 das Brasas, e nada mais se perde. Outra vez entrega o controle em menos de 2 s, inteiro e com os lacaios.
func teste_cair_paga_parte_e_outra_vez_e_ja() -> void:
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
	igual([o.almas, o.venceu()], [23, false], "três quartos, para baixo")
	igual([h.nivel, h.xp, h.bolsa.size(), h.equipado.size(), h.ouro, j.mundo.conquistas()], antes, "não perde nada")
	confere(j.frade.vivo() and j.frade.position.distance_to(o.centro) < 3.0, "de pé no adro")
	igual(o.falta_para_o_bau("lendario"), "Só abre para quem vence o chefe", "o Lendário fica fechado")
	igual(j.sem_ondas(), "Abra primeiro os baús.", "não começa outra sem fechar a conta")
	j.fechar_ondas(true)
	var t := 0.0
	while not (o.fase == Ondas.Fase.ONDA and j.estado == Jornada.Estado.JOGANDO and not j.frade.preso()) and t < 3.0:
		await get_tree().physics_frame
		t += 1.0 / 60.0
	confere(t < 2.0, "controle em %.1f s" % t)
	igual([o.onda, o.almas, o.ofertas.size()], [1, 0, 0], "partida nova")
	igual([j.lacaios.size(), j.frade.vida, (j.frade as Frade).pocoes], [lacaios, j.frade.vida_maxima, int((j.frade as Frade)._vida["pocao"]["cargas"])], "exército, vida e poções")
	igual(h.ouro - int(antes[4]), 23 * int(o.regra()["sobra_ouro"]), "a sobra virou ouro")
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
	confere(o.deve() and o.almas <= 7 + ceili(o.ganhas * 0.75), "saiu: baús com três quartos")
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
	igual(o.almas, floori(escritas * 0.75), "três quartos do que estava escrito")
	var ouro := j.heroi.ouro
	d = JSON.parse_string(JSON.stringify(j.to_dict()))  # fechou outra vez, sem abrir nenhum baú
	await _fechar()
	await _abrir({"salvo": d})
	o = j.atividades.ondas
	igual(o.almas, floori(escritas * 0.75), "não volta a cortar")
	j.fechar_ondas()
	igual(j.heroi.ouro - ouro, floori(escritas * 0.75) * int(o.regra()["sobra_ouro"]), "a sobra em ouro")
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
	igual(o.falta_para_o_bau("lendario"), "Já abriu o desta partida", "e só uma por partida")
	o.almas = 34
	confere(not j.abrir_bau_das_ondas("pecas") and o.almas == 34, "faltam Brasas para mais")
	await _fechar()


## Uma vitória só com ofertas de ajuda deu ao piloto 63 Brasas: tem de chegar para o baú Lendário. A 90, só uma
## de 24 partidas medidas o abriu.
func teste_vencer_sem_riscos_paga_o_bau_lendario() -> void:
	await _nas_ondas()
	await _ate_o_chefe()
	confere(await _derrubar_o_chefe(), "venceu")
	await _ate(func() -> bool: return o.deve(), 6.0)
	o.almas = 63
	igual(o.falta_para_o_bau("lendario"), "", "com 63 abre")
	confere(j.abrir_bau_das_ondas("lendario") and j.despojos.pendente["itens"].size() == 3, "três para escolher")
	await _fechar()


## O baú Lendário, para quem veste de tudo um pouco e para quem só tem um lugar por melhorar: uma das três melhora sempre a dele, com o
## Poder das outras, e continuam três Lendárias de lugares e poderes diferentes.
func teste_o_bau_lendario_traz_sempre_uma_melhor() -> void:
	await _nas_ondas()
	var h := j.heroi
	var poder := Itens.poder_do_premio(h.nivel, "tormento_1")
	var cidades := h.ja_tomou.size()
	var refez := 0
	for fraco: String in Itens.ENCAIXES:
		for e in Itens.ENCAIXES:
			h.equipado[e] = Premios._a_mais_forte(h, e, poder + (0 if e == fraco else 20), cidades)
		h.equipado[fraco] = Itens.feita(fraco, poder - 2, h.equipado[fraco]["familia"], "raro")
		igual(Premios.por_melhorar(h, poder, cidades), fraco, "o lugar por melhorar")
		var dele := Itens.tipo(h.equipado[fraco])
		for i in 12:
			var tres := Premios.do_bau(j.sorte, h, poder, cidades)
			var boas := tres.filter(func(p: Dictionary) -> bool: return Premios.melhora_mesmo(h, p))
			confere(not boas.is_empty(), "%s: uma melhora" % fraco)
			refez += int(boas.size() == 1 and boas[0]["encaixe"] == fraco and Itens.tipo(boas[0]) == dele)
			var lugares := {}
			var poderes := {}
			for p in tres:
				lugares[p["encaixe"]] = true
				poderes[Poderes.da_peca(p)] = true
				confere(Poderes.cabe(Poderes.da_peca(p), p["encaixe"]), "o poder cabe no lugar")
				igual([p["raridade"], p["poder"]], ["lendario", poder], "Lendária, e o Poder não sobe")
			igual([tres.size(), lugares.size(), poderes.size()], [3, 3, 3], "três diferentes")
	confere(refez >= 60, "refeitas no lugar certo: %d de 72" % refez)
	await _fechar()


## A seta das telas não vê o poder nem a arma: uma peça que lhe tirasse um poder que trabalha, ou lhe trocasse o jeito de bater, não conta.
func teste_a_garantia_nao_tira_poder_nem_arma() -> void:
	await _nas_ondas()
	var h := j.heroi
	h.equipado["peito"] = Itens.feita("peito", 10, "couro_do_coveiro", "raro")
	var servem: Array = Poderes.itens().keys().filter(func(id: String) -> bool: return Poderes.cabe(id, "peito") and h.serve_o_poder(id) and id not in h.poderes_vestidos())
	var forte := Itens.feita("peito", 40, "couro_do_coveiro", "lendario")
	confere(Premios.melhora_mesmo(h, forte), "mais forte: conta")
	h.equipado["peito"] = Poderes.por(h.equipado["peito"], servem[0], 0.5)
	confere(Ficha.melhora(h, forte) and not Premios.melhora_mesmo(h, forte), "a seta diz que sim, mas tira um poder que trabalha")
	confere(Premios.melhora_mesmo(h, Poderes.por(forte.duplicate(true), servem[0], 0.5)), "com o mesmo poder, conta")
	h.equipado["arma"] = Itens.feita("arma", 10, "baculo", "raro")
	confere(Ficha.melhora(h, Itens.feita("arma", 40, "pa_de_cova", "lendario")) and not Premios.melhora_mesmo(h, Itens.feita("arma", 40, "pa_de_cova", "lendario")), "outra arma não conta")
	confere(Premios.melhora_mesmo(h, Itens.feita("arma", 40, "baculo_do_abade", "lendario")), "outro cajado conta")
	await _fechar()


## Com tudo no máximo não há o que garantir: o sorteio fica como saiu, e a folha não promete.
func teste_o_bau_lendario_com_tudo_no_maximo() -> void:
	await _nas_ondas()
	var h := j.heroi
	var poder := Itens.poder_do_premio(h.nivel, "tormento_1")
	var cidades := h.ja_tomou.size()
	for e in Itens.ENCAIXES:
		h.equipado[e] = Premios._a_mais_forte(h, e, poder + 20, cidades)
	igual(Premios.por_melhorar(h, poder, cidades), "", "nada por melhorar")
	j.sorte.seed = 5
	var normal := Premios.da_cidade(j.sorte, h, poder, cidades, false)
	j.sorte.seed = 5
	igual(Premios.do_bau(j.sorte, h, poder, cidades), normal, "o sorteio de sempre")
	await _fechar()


## Cada chefe luta fora da praça dele: tem a vida da regra, move-se e bate, pede ajuda ao ficar ferido, a gente vem, e a partida acaba com
## ele. Na dupla, só com os dois.
func teste_cada_chefe_luta_pede_ajuda_e_acaba_a_partida() -> void:
	var quais: Array = Dados.tabela("ondas")["chefe"]["quem"].duplicate()
	igual(quais.size(), 4, "quatro chefes")
	for quem: String in quais:
		await _nas_ondas()
		o._r = o._r.duplicate(true)
		o._r["chefe"]["quem"] = [quem]
		_calar_os_mortos()
		await _ate_o_chefe()
		await _ate(func() -> bool: return j.camponeses.any(func(c: Campones) -> bool: return c.tipo == quem), 8.0)
		var chefe: Campones = j.camponeses.filter(func(c: Campones) -> bool: return c.tipo == quem)[0]
		var normal := Campones.novo(j, quem, o.centro, 3)
		confere(absi(chefe.vida_maxima - roundi(float(o.regra()["chefe"]["vida_vezes"][quem]) * normal.vida_maxima)) <= 2, "%s: vida %d e %d" % [quem, chefe.vida_maxima, normal.vida_maxima])
		_largar(normal)
		j.frade.position = o.centro
		var bateu := [false]
		var ouve := func(q: Node3D, _a: Node3D, _d: int) -> void: bateu[0] = bateu[0] or q == chefe
		Eventos.golpe_acertou.connect(ouve)
		(j.frade as Frade).protegido = false
		for i in 60 * 30:
			await get_tree().physics_frame
			j.frade.vida = j.frade.vida_maxima
			if bateu[0]:
				break
		Eventos.golpe_acertou.disconnect(ouve)
		(j.frade as Frade).protegido = true
		confere(bateu[0], "%s chegou-se e acertou: está %s, a %.1f m, em %s" % [quem, Campones.Estado.keys()[chefe.estado], chefe.distancia(j.frade), chefe.position - o.centro])
		var pediu := [0]
		var ouve_o_grito := func(q: Node3D) -> void: pediu[0] += int(q == chefe)
		Eventos.pediu_ajuda.connect(ouve_o_grito)
		var antes := o._do_chefe.membros.size()
		chefe.apanhar(roundi(chefe.vida_maxima * 0.55), j.frade)
		await _ate(func() -> bool: return pediu[0] > 0, 25.0)
		Eventos.pediu_ajuda.disconnect(ouve_o_grito)
		confere(pediu[0] > 0 and o._do_chefe.membros.size() == antes + pediu[0] * int(o.regra()["chefe"]["reforco"]), "%s pediu %d vezes, vieram %d" % [quem, pediu[0], o._do_chefe.membros.size() - antes])
		confere(j.camponeses.size() <= int(o.regra()["chefe"]["em_cena"]), "sem passar de %d de pé" % int(o.regra()["chefe"]["em_cena"]))
		confere(await _derrubar_o_chefe(), "%s caiu: acabou" % quem)
		await _fechar()


## A Paliçada fecha o caminho, não prende: quem vem de frente para o vão do meio contorna-a, em vez de empurrar até ela cair.
func teste_ninguem_fica_preso_na_palicada() -> void:
	await _nas_ondas()
	var t := j.terreno as TerrenoMundo
	var pontos: Array[Vector3] = []
	for i in 4:
		pontos.append(o.centro + Vector3(-1.2 + 0.8 * i, 0, 3.0))
	t.fincar(-1, pontos, 0.42)
	for x: float in [-1.0, 0.0, 0.03, 0.9]:
		var p := o.centro + Vector3(x, 0, 6.0)
		var ate := o.centro + Vector3(x, 0, -1.0)
		var passos := 0
		while p.distance_to(ate) > 0.5 and passos < 60 * 5:
			p = t.limitar(p, p + (t.rumo(p, ate) - p).normalized() * 3.0 / 60.0, 0.35)
			passos += 1
		confere(passos < 60 * 4, "de %.2f: chegou em %.1f s" % [x, passos / 60.0])
	t.arrancar(-1)
	igual(t._tapadas, {}, "caída a paliçada, o chão volta como era")
	await _fechar()


## O mesmo com a paliçada como o jogo a levanta (curva, a 2,3 m dele), em qualquer canto do adro, campas e capela incluídas.
func teste_a_volta_da_palicada_em_todo_o_adro() -> void:
	await _nas_ondas()
	var presos := 0
	var casos := 0
	var t := j.terreno as TerrenoMundo
	for quanto in 700:
		var f := o.centro + Vector3(fmod(quanto * 7.3, 24.0) - 12.0, 0, fmod(quanto * 3.1, 24.0) - 12.0)
		if not t.livre(f): continue
		var a := quanto * TAU / 36.0
		var para := Vector3(sin(quanto * 1.3), 0, cos(quanto * 1.3))
		var meio := f + para * 2.3
		var ao_lado := para.rotated(Vector3.UP, PI / 2.0)
		var pontos: Array[Vector3] = []
		for i in 4:
			var lado := i - 1.5
			pontos.append(Vector3(meio.x, 0, meio.z) + ao_lado * 0.8 * lado - para * 0.16 * lado * lado)
		t.arrancar(-1)
		t.fincar(-1, pontos, 0.42)
		var ate := f + Vector3(sin(a), 0, cos(a)) * 0.4
		var p := meio + para * 1.0 + ao_lado * (fmod(quanto * 0.37, 3.0) - 1.5)
		if not t.livre(p) or not t.livre(ate) or t.limitar(p, p, 0.35).distance_to(p) > 0.01: continue
		var passos := 0
		casos += 1
		while p.distance_to(ate) > 1.2 and passos < 240:
			p = t.limitar(p, p + (t.rumo(p, ate) - p).normalized() * 3.0 / 60.0, 0.35)
			passos += 1
		presos += int(passos >= 240)
	t.arrancar(-1)
	confere(casos > 400 and presos <= 3, "em volta do adro, %d presos em %d" % [presos, casos])
	await _fechar()


## Quem vai para bater e tem gente no caminho não corre no mesmo sítio: ao fim de 2 s dá a vez e espera.
func teste_quem_emperra_da_a_vez() -> void:
	await _nas_ondas()
	_calar_os_mortos()
	o._dispersar()
	o.acabar_partida("caiu")
	await _passos(5)
	j.levar_para(o.centro)
	var c := _boneco("miliciano", o.centro + Vector3(5, 0, 5))
	c.parado = false
	c.vaga = Vector3.INF
	var preso := c.position
	c.estado = Campones.Estado.CERCA
	c._pausa = 0.0
	var seguidos := 0
	var pior := 0
	for i in 60 * 8:
		await get_tree().physics_frame
		c.position = preso
		seguidos = seguidos + 1 if c.estado in [Campones.Estado.CHEGA, Campones.Estado.AVANCA] else 0
		pior = maxi(pior, seguidos)
	confere(pior > 30 and pior < 60 * 2.3, "correu %.1f s sem sair do lugar" % (pior / 60.0))
	await _fechar()


## O mesmo chefe nunca vem em duas partidas seguidas.
func teste_o_chefe_nao_se_repete() -> void:
	await _nas_ondas()
	var antes := ""
	var vistos := {}
	for i in 12:
		o._dispersar()
		o._por_o_chefe()
		confere(o._chefes[0] != antes, "%s outra vez" % antes)
		antes = o._chefes[0]
		vistos[antes] = true
	confere(vistos.size() >= 3, "vieram %s" % [vistos.keys()])
	await _fechar()


## A conta do papel, em qualquer degrau: vida x 1,12, dano x 1,06 e o teto de um golpe a subir do 11 em diante, até 80%.
func teste_os_degraus_dao_a_vida_da_conta() -> void:
	for d: int in [1, 10, 25, 60]:
		await _nas_ondas({"degrau": d})
		igual(o.degrau, d, "joga o degrau pedido")
		await _ate(func() -> bool: return j.camponeses.size() >= 6, 6.0)
		var conta := Ondas.do_degrau(d)
		confere(absf(float(conta["vida"]) - pow(1.12, d - 1)) < 0.001 * pow(1.12, d - 1), "vida do degrau %d" % d)
		igual(conta["teto_pct"], minf((45.0 if d <= 3 else 50.0) + maxi(d - 10, 0), 80.0), "teto do degrau %d" % d)
		for c: Campones in j.camponeses:
			var de_fora := Campones.novo(j, c.tipo, o.centro, 3)
			confere(absf(c.vida_maxima - de_fora.vida_maxima * pow(1.12, d - 1)) <= pow(1.12, d - 1), "degrau %d, %s: %d de %d" % [d, c.tipo, c.vida_maxima, de_fora.vida_maxima])
			confere(c.vida_maxima > 0 and c.dano > 0 and c.dano <= Campones.vida_prevista(3, Ondas.paga_como(d)) * float(conta["teto_pct"]) / 100.0, "degrau %d, %s bate %d" % [d, c.tipo, c.dano])
			_largar(de_fora)
		await _fechar()


## A dificuldade do mundo não conta; só o Fácil alivia, e só até ao degrau 3.
func teste_a_dificuldade_do_mundo_nao_conta() -> void:
	var vida := {}
	for caso: Array in [["normal", 1], ["dificil", 1], ["facil", 1], ["normal", 4], ["facil", 4]]:
		await _nas_ondas({"degrau": caso[1], "dificuldade": caso[0]})
		igual(j.dificuldade, caso[0], "dificuldade do mundo")
		await _ate(func() -> bool: return j.camponeses.any(func(c: Campones) -> bool: return c.tipo == "vizinha"), 12.0)
		var c: Campones = j.camponeses.filter(func(q: Campones) -> bool: return q.tipo == "vizinha")[0]
		vida[caso] = [c.vida_maxima, c.dano, c.xp()]
		await _fechar()
	igual(vida[["dificil", 1]], vida[["normal", 1]], "o Difícil não pesa")
	confere(vida[["facil", 1]][0] < vida[["normal", 1]][0] and vida[["facil", 1]][1] < vida[["normal", 1]][1], "o Fácil alivia no 1: %s" % [vida])
	igual(vida[["facil", 4]], vida[["normal", 4]], "e no 4 já não")


## Vencer o último aberto abre o seguinte; cair não abre; outra vez, vencido, joga o de cima.
func teste_vencer_abre_o_degrau_seguinte() -> void:
	await _nas_ondas()
	o.acabar_partida("caiu")
	igual([o.degrau_aberto(), int(j.heroi.recordes.get("ondas_degrau", 0))], [1, 0], "cair não abre")
	j.fechar_ondas(true)
	igual(o.degrau, 1, "caiu: repete o mesmo")
	await _ate_o_chefe()
	var antes := o.almas
	o.chefe_s = 99.0
	confere(await _derrubar_o_chefe(), "venceu")
	confere(o.almas - antes < 15 + 2 + 5 * 3, "no degrau 1 o chefe não dá mais")
	await _ate(func() -> bool: return o.deve(), 6.0)
	igual([o.degrau_aberto(), int(j.heroi.recordes["ondas_degrau"])], [2, 1], "abre o 2")
	var d: Dictionary = JSON.parse_string(JSON.stringify(j.to_dict()))
	j.fechar_ondas(true)
	igual(o.degrau, 2, "outra vez, vencido: o de cima")
	o.chefe_s = 99.0
	o.acabar_partida("venceu")
	igual(o.degrau_aberto(), 3, "abre o 3")
	j.fechar_ondas()
	o.pedir_degrau(1)
	j._comecar_ondas()
	o.acabar_partida("venceu")
	igual([o.degrau_aberto(), int(j.heroi.recordes["ondas_degrau"])], [3, 2], "vencer um de baixo não abre nem baixa o recorde")
	j.fechar_ondas()
	o.pedir_degrau(99)
	j._comecar_ondas()
	igual(o.degrau, 3, "nenhum fechado se joga")
	await _fechar()
	await _abrir({"salvo": d})
	o = j.atividades.ondas
	igual([o.degrau_aberto(), o.degrau, o.venceu()], [2, 1, true], "fica no save, com os baús por abrir")
	await _fechar()


## Chefe em até 30 s abre 3 degraus, em até 60 s abre 2, mais lento abre 1; e só a quem joga no mais alto que tem.
func teste_chefe_depressa_salta_degraus() -> void:
	igual([12.0, 30.0, 30.1, 60.0, 60.1, 300.0].map(Ondas.por_tempo), [3, 3, 2, 2, 1, 1], "os cortes")
	await _nas_ondas({"degrau": 2})
	await _ate_o_chefe()
	confere(o.chefe_s < 1.0, "o relógio começa com ele")
	var ditos := []
	var ouve := func(_o: Vector3, d: int, n: int) -> void: ditos.append([d, n])
	Eventos.ondas_venceu.connect(ouve)
	confere(await _derrubar_o_chefe(), "venceu")
	Eventos.ondas_venceu.disconnect(ouve)
	await _ate(func() -> bool: return o.deve(), 6.0)
	igual([ditos, o.degrau_aberto(), int(j.heroi.recordes["ondas_degrau"])], [[[2, 3]], 5, 2], "do 2 abre até ao 5; o recorde é o que jogou")
	igual([o.vencido(2), o.vencido(3), o.vencido(4), o.vencido(5)], [true, true, true, false], "os saltados contam como vencidos")
	igual(o.salto()["abriu"], 3, "a tela dos baús sabe quantos")
	confere(int(o.salto()["chefe_s"]) in range(1, 31), "e em quanto tempo")
	var d: Dictionary = JSON.parse_string(JSON.stringify(j.to_dict()))
	var dele := o.salto()
	j.fechar_ondas(true)
	igual(o.degrau, 5, "outra vez joga o mais alto que abriu")
	o.acabar_partida("caiu")
	igual([o.degrau_aberto(), o.salto()], [5, {}], "cair não abre")
	j.fechar_ondas()
	o.pedir_degrau(3)
	j._comecar_ondas()
	o.chefe_s = 10.0
	o.acabar_partida("venceu")
	igual([o.degrau_aberto(), o.salto(), o.degrau_a_seguir()], [5, {}, 4], "um de baixo não salta, por mais depressa que seja")
	await _fechar()
	await _abrir({"salvo": d})
	igual(j.atividades.ondas.salto(), dele, "fica no save")
	await _fechar()


func teste_o_degrau_da_almas_a_mais() -> void:
	igual([1, 2, 6, 11, 40].map(Ondas.almas_do_degrau), [0, 2, 10, 20, 20], "+2 por degrau, até 20")


## As quatro ofertas do passo 2.
func teste_as_ofertas_novas() -> void:
	await _nas_ondas()
	_calar_os_mortos()
	igual((o.regra()["ofertas"] as Dictionary).size(), 10, "dez ofertas")
	o.ofertas.assign(["caminho_fechado"])
	confere("muro" in o._poderes(), "Caminho fechado: toda elite tem Paliçada")
	o.ofertas.assign(["caminho_fechado", "chao_em_brasa"])
	igual(o._poderes(), ["muro", "brasa"] as Array[String], "as duas juntas dão as duas")
	o.ofertas.assign(["ferro_quente", "reza_alta"])
	var f := j.frade as Frade
	var c := _boneco("ajudante", o.centro + Vector3(4, 0, 4))
	c.poderes.assign(["elo"])
	f.pocoes = 0
	var ferro := j.heroi.ferro
	o.queda(c)
	igual([j.heroi.ferro - ferro, f.pocoes], [2, 1], "elite: 2 Ferro e mais uma poção")
	o._dispersar()
	o._vem_grupo(true)
	var elite: Dictionary = o.chamados[0].membros.filter(func(m: Dictionary) -> bool: return m.has("elite"))[0]
	igual(elite["vida_vezes"], 1.3, "Ferro quente: +30% de vida")
	o._dispersar()
	for i in 2:
		o._vem_grupo(false)
	confere(o.chamados.any(func(b: Bando) -> bool: return b.membros.any(func(m: Dictionary) -> bool: return m["tipo"] == "rezadeira")), "Reza alta traz Rezadeiras")
	var volta := f.volta_da_pocao()
	var miram := j.miram_a_mais()
	o.ofertas.assign(["mira_de_longe"])
	igual([f.volta_da_pocao(), j.miram_a_mais()], [volta / 2.0, miram + 1], "Mira de longe")
	o.acabar_partida("caiu")
	igual([f.volta_da_pocao(), j.miram_a_mais()], [volta, 0], "acabada a partida, nada fica")
	await _fechar()


## Quem está nas Ondas já venceu o vale: ninguém lhe ensina a bater. Fora delas, volta-se a dizer.
func teste_nas_ondas_nao_ha_dicas() -> void:
	await _nas_ondas()
	var c := Conselhos.new()
	add_child(c)
	c.jornada = j
	var ditas: Array[String] = []
	var ouve := func(texto: String, _s: float) -> void: ditas.append(texto)
	Eventos.perigo.connect(ouve)
	Eventos.aviso.connect(ouve)
	for i in 60 * 12:
		await get_tree().physics_frame
	igual(ditas, [] as Array[String], "calado")
	confere(c.vistos.is_empty(), "e nada fica como já dito: %s" % [c.vistos])
	o.acabar_partida("caiu")
	j.fechar_ondas()
	c.dizer("estilhaco")
	await _ate(func() -> bool: return not ditas.is_empty(), 3.0)
	igual(ditas.size(), 1, "fora das Ondas fala")
	Eventos.perigo.disconnect(ouve)
	Eventos.aviso.disconnect(ouve)
	c.queue_free()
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
	igual(Heroi._ondas_de({"partida": {"degrau": 1.0, "onda": 3.0, "almas": -4.0}})["partida"], {"degrau": 1, "onda": 3, "almas": 0}, "Brasas nunca negativas")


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
