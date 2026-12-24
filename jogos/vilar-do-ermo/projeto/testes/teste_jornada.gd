extends CasoDeTeste
## As regras do RPG no mundo aberto, sem desenhar cenário: conquista, corrupção, morte, viagem, usos e grupos.

const LUGARES: Array[String] = ["casal_do_souto", "vilar_do_ermo", "pedralva"]

var j: Jornada


func _abrir(com := {}) -> void:
	var opcoes := {"semente": 5, "cenario": false}
	opcoes.merge(com, true)
	j = Jornada.nova(opcoes)
	add_child(j)
	await _passos(2)


func _fechar() -> void:
	j.queue_free()
	await get_tree().process_frame
	await get_tree().process_frame


func _passos(n: int) -> void:
	for i in n:
		await get_tree().physics_frame


func _ate(condicao: Callable, limite := 6.0) -> bool:
	for i in roundi(limite * 60.0):
		if condicao.call():
			return true
		await get_tree().physics_frame
	return condicao.call()


func _exercito(n: int) -> void:
	if j._primeiro:
		j._primeiro.dormir_de_novo()
		j._primeiro = null
	j.comecou = true
	for i in n:
		j.nascer_do_marco(j.cortejo.lugar(i))


func _sem_gente() -> void:
	for id: String in j.conquistas:
		for b: Bando in (j.conquistas[id] as Conquista).todos():
			b.dormir_de_novo()
			b.fase = Bando.Fase.VENCIDO
	j.encontros.clear()


func _boneco(tipo: String, onde: Vector3, parado := true) -> Campones:
	var c := Campones.novo(j, tipo, j.terreno.limitar(j.frade.position, onde, 0.3))
	j.receber_campones(c)
	c.parado = parado
	c.lutar()
	return c


func _vencer_ate_o_dobre(id: String) -> Conquista:
	var c: Conquista = j.conquistas[id]
	for q: Array in c.quarteiroes:
		for b: Bando in q:
			if b.fase != Bando.Fase.VENCIDO:
				b.dar_por_vencido()
				b.vencido.emit(b)
	c.chefes.dar_por_vencido()
	c.chefes.vencido.emit(c.chefes)
	return c


func _tomar(id: String, arrancar := false) -> void:
	var c := _vencer_ate_o_dobre(id)
	c.etapa = Conquista.Etapa.TOMADA
	c.dobre_completo.emit(c)
	j.despojos.ficar_com(0)
	j.decidir(arrancar)


# 3
func teste_so_o_lacaio_derruba_a_tranqueira() -> void:
	await _abrir()
	_sem_gente()
	var t: Dictionary = j.regiao.lugar("pedralva").tranqueiras[0]
	var c: Conquista = j.conquistas["pedralva"]
	var lado := Vector3.INF
	for i in 16:
		var q := Regiao.em3(t["c"]) + Vector3.RIGHT.rotated(Vector3.UP, TAU * i / 16.0) * 1.9
		if (j.terreno as TerrenoMundo).livre(q, 0.45):
			lado = q
			break
	confere(lado != Vector3.INF, "não há onde ficar ao lado da lenha")
	j.levar_para(lado)
	var inteira: float = c.tranqueiras[t["id"]]
	var resistiu := [0]
	Eventos.tranqueira_resistiu.connect(func(_o: Vector3) -> void: resistiu[0] += 1)
	for i in 3:
		j.frade.olhar_para(Regiao.em3(t["c"]))
		(j.frade as Frade).pedir("atacar")
		await _passos(80)
	igual(c.tranqueiras[t["id"]], inteira, "vida da lenha depois de três golpes do Venâncio")
	confere(resistiu[0] >= 1, "a lenha não avisou que o golpe dele não serve")
	_exercito(3)
	confere(await _ate(func() -> bool: return c.tranqueiras[t["id"]] < inteira, 12.0), "os lacaios não bateram na lenha")
	confere(await _ate(func() -> bool: return not j.terreno.fechadas.has(t["id"]), 30.0), "a lenha acabou e a passagem não abriu")
	await _fechar()


# 4
func teste_dobre_so_anda_com_lacaio_e_mais_lacaio_anda_mais() -> void:
	await _abrir()
	var c := _vencer_ate_o_dobre("casal_do_souto")
	j.levar_para(c.praca())
	confere(not c.pode_dobrar(j.frade.position), "deixou tocar o dobre sem lacaio")
	_exercito(1)
	await _ate(func() -> bool: return j.lacaios[0].pronto and j.sem_luta > 1.1, 5.0)
	igual(j.uso_aqui(), "Dobre", "botão no meio da praça")
	(j.frade as Frade).pedir("usar")
	confere(await _ate(func() -> bool: return c.etapa == Conquista.Etapa.DOBRANDO, 4.0), "o toque não começou o dobre")
	var andou: Array[float] = []
	for quantos: int in [0, 1, 3]:
		c.ondas.clear()
		c._ondas_dadas = 9
		c.dobre = 0.3
		while j.lacaios.size() > quantos:
			var l: Lutador = j.lacaios[-1]
			j.perder_lacaio(l)
			l.queue_free()
		while j.lacaios.size() < quantos:
			j.nascer_do_marco(j.cortejo.lugar(j.lacaios.size()))
		await _ate(func() -> bool: return j.lacaios.all(func(l: Lacaio) -> bool: return l.pronto), 4.0)
		var antes := c.dobre
		await _passos(60)
		andou.append(c.dobre - antes)
	confere(andou[0] < 0.0, "sem lacaio o dobre andou %.3f" % andou[0])
	confere(andou[1] > 0.0 and andou[2] > andou[1] * 1.5, "um lacaio %.3f, três %.3f" % [andou[1], andou[2]])
	await _fechar()


# 5
func teste_cada_conquista_da_uma_conta_e_uma_peca_de_tres() -> void:
	await _abrir()
	j.heroi.nivel = 4
	j.aplicar_heroi()
	for i in LUGARES.size():
		var antes := j.contas_maximas
		var na_bolsa := j.heroi.bolsa.size()
		var c := _vencer_ate_o_dobre(LUGARES[i])
		c.etapa = Conquista.Etapa.TOMADA
		c.dobre_completo.emit(c)
		igual((j.despojos.pendente["itens"] as Array).size(), 3, "peças para escolher")
		confere(j.contas_maximas == mini(antes + 1, 7), "contas foram de %d a %d" % [antes, j.contas_maximas])
		j.despojos.ficar_com(1)
		igual(j.heroi.bolsa.size(), na_bolsa + 1, "peças na bolsa")
		j.decidir(false)
	igual(j.contas_maximas, 7, "contas com as três cidades")
	_exercito(7)
	igual(j.contas(), 7, "lacaios de pé")
	await _fechar()


# 7
func teste_a_forca_sobe_nas_seis_ordens() -> void:
	var regiao := Regiao.criar()
	for ordem: Array in [[0, 1, 2], [0, 2, 1], [1, 0, 2], [1, 2, 0], [2, 0, 1], [2, 1, 0]]:
		await _abrir({"regiao": regiao})
		var ultima := -1
		for i: int in ordem:
			var f := j.mundo.forca(LUGARES[i])
			igual((j.conquistas[LUGARES[i]] as Conquista).forca, f, "força de quem mora lá")
			confere(f > ultima, "ordem %s: força %d depois de %d" % [ordem, f, ultima])
			ultima = f
			_tomar(LUGARES[i])
		await _fechar()


# 9
func teste_no_chao_tomado_erguer_e_de_graca_e_o_osso_se_refaz() -> void:
	await _abrir()
	_tomar("casal_do_souto")
	_sem_gente()
	var antes := j.custo_de_erguer()
	confere(antes > 0, "no mosteiro erguer já era de graça")
	j.levar_para(j.conquistas["casal_do_souto"].praca())
	_exercito(1)
	await _ate(func() -> bool: return j.lacaios[0].pronto and j.no_chao_frio, 4.0)
	igual(j.custo_de_erguer(), 0, "custo no chão tomado")
	var l: Lacaio = j.lacaios[0]
	l.vida = 5
	await _passos(180)
	confere(l.vida > 5, "o lacaio não recuperou vida no chão tomado")
	await _fechar()


# 10
func teste_rezadeira_solta_um_lacaio_ou_nenhum_se_for_ferida() -> void:
	for ferir: bool in [false, true]:
		await _abrir()
		_sem_gente()
		_exercito(3)
		await _ate(func() -> bool: return j.lacaios.all(func(l: Lacaio) -> bool: return l.pronto), 4.0)
		for l: Lacaio in j.lacaios:
			l.set_physics_process(false)
		var soltos := [0]
		var ouvir := func(_o: Vector3) -> void: soltos[0] += 1
		Eventos.nome_soltou.connect(ouvir)
		var r := _boneco("rezadeira", j.frade.position + Vector3(0, 0, -3), false)
		confere(await _ate(func() -> bool: return r.estado == Campones.Estado.NOMEIA, 12.0), "ela não chamou ninguém")
		if ferir:
			await _passos(20)
			r.apanhar(1, j.frade)
			await _passos(160)
			igual(soltos[0], 0, "lacaios soltos com ela ferida")
		else:
			await _ate(func() -> bool: return soltos[0] > 0, 3.0)
			igual(soltos[0], 1, "lacaios soltos")
		Eventos.nome_soltou.disconnect(ouvir)
		await _fechar()


# 11
func teste_habilidade_trancada_ou_sem_o_que_precisa_nao_gasta_nada() -> void:
	await _abrir()
	_sem_gente()
	var f := j.frade as Frade
	var recusas: Array[String] = []
	var ouvir := func(o_que: String) -> void: recusas.append(o_que)
	Eventos.recusou.connect(ouvir)
	_boneco("cepo", f.position + Vector3(0, 0, -2))
	for h: String in ["avancar", "estalar", "cortejo"]:
		f.pedir(h)
		await _passos(4)
	igual(recusas, ["avancar", "estalar", "cortejo"] as Array[String], "recusas no nível 1")
	recusas.clear()
	while j.heroi.nivel < 5:
		j.heroi.ganhar_xp(500)
	var calor := f.vida
	for h: String in ["avancar", "estalar", "cortejo"]:
		f.pedir(h)
		await _passos(4)
	igual(recusas, ["avancar", "estalar", "cortejo"] as Array[String], "recusas sem lacaio nem corpo")
	igual(f.vida, calor, "calor depois das recusas")
	confere(f.recargas.values().all(func(r: Variant) -> bool: return float(r) <= 0.0), "recusa pôs habilidade em recarga")
	Eventos.recusou.disconnect(ouvir)
	await _fechar()


# 12
func teste_pecas_misturadas_mudam_numero_e_continuam_depois_de_salvar() -> void:
	await _abrir()
	var dano := j.frade.dano
	var calor := j.frade.vida_maxima
	for par: Array in [["arma", 1], ["peito", 2], ["cabeca", 3]]:
		j.heroi.guardar(Itens.sortear(j.sorte, par[1], "simples", par[0]))
		j.heroi.vestir(j.heroi.bolsa.size() - 1)
	confere(j.frade.dano > dano and j.frade.vida_maxima > calor, "vestir não mudou os números")
	Guardar.gravar(j.to_dict())
	dano = j.frade.dano
	calor = j.frade.vida_maxima
	await _fechar()
	await _abrir({"salvo": Guardar.ler()})
	igual([j.frade.dano, j.frade.vida_maxima], [dano, calor], "dano e calor depois de abrir de novo")
	igual([j.heroi.nivel_vestido("arma"), j.heroi.nivel_vestido("peito"), j.heroi.nivel_vestido("cabeca"), j.heroi.nivel_vestido("pes")], [1, 2, 3, 0], "kits vestidos")
	Guardar.apagar()
	await _fechar()


# 13
func teste_morrer_volta_ao_marco_em_menos_de_2_s_com_o_que_e_dele() -> void:
	await _abrir()
	var c: Conquista = j.conquistas["pedralva"]
	for b: Bando in c.quarteiroes[1]:
		b.dar_por_vencido()
		b.vencido.emit(b)
	j.heroi.ganhar_xp(300)
	j.heroi.guardar(Itens.sortear(j.sorte, 1, "simples", "pes"))
	var nivel := j.heroi.nivel
	_exercito(3)
	j.levar_para(Regiao.em3(j.regiao.lugar("pedralva").quarteiroes[0]["c"]))
	await _passos(30)
	j.frade.apanhar(9999, null)
	var t := 0
	while (j.mortes == 0 or j.acabou() or j.frade.preso()) and t < 240:
		await get_tree().physics_frame
		t += 1
	confere(t < 120, "o controle voltou em %.2f s" % (t / 60.0))
	igual(j.ultimo_marco, "pedralva/1", "marco")
	confere(j.frade.position.distance_to(j.lugar_do_marco("pedralva/1")) < 3.0, "voltou longe do marco")
	confere(j.heroi.bolsa.any(func(p: Dictionary) -> bool: return p["encaixe"] == "pes"), "perdeu a peça da bolsa")
	igual([j.heroi.nivel, j.mundo.faltam("pedralva"), j.frade.vida], [nivel, 3, j.frade.vida_maxima], "nível, quarteirões que faltam e calor")
	igual(j.camponeses.size(), 0, "gente em volta do marco")
	confere(await _ate(func() -> bool: return j.lacaios.size() == 3, 8.0), "o ossário não devolveu o exército")
	await _fechar()


func teste_viagem_so_entre_o_que_e_dele_e_fora_da_luta() -> void:
	await _abrir()
	_exercito(2)
	j.sem_luta = 99.0
	confere(not j.viajar("casal_do_souto"), "viajou para cidade dos outros")
	_tomar("casal_do_souto")
	j.sem_luta = 1.0
	confere(not j.viajar("casal_do_souto"), "viajou logo depois de lutar")
	j.sem_luta = 99.0
	confere(j.viajar("casal_do_souto"), "não viajou podendo")
	confere(await _ate(func() -> bool: return j.conquista_aqui() == j.conquistas["casal_do_souto"], 5.0), "não chegou")
	igual(j.contas(), 2, "lacaios que viajaram junto")
	await _fechar()


func teste_escolha_da_cidade_so_uma_vez() -> void:
	await _abrir()
	_tomar("casal_do_souto", true)
	igual([j.mundo.arrancados, j.heroi.calor_fixo, j.tributos.has("casal_do_souto")], [1, 12, false], "arrancar os nomes")
	var pontos := j.heroi.pontos
	j.decidir(true)
	igual([j.mundo.arrancados, j.heroi.pontos], [1, pontos], "segunda escolha não vale")
	_tomar("vilar_do_ermo")
	confere(j.tributos.has("vilar_do_ermo"), "tributo não começou")
	j._tributar(61.0)
	igual(int(j.tributos["vilar_do_ermo"]["lacaios"]), 1, "lacaio guardado depois de um minuto")
	var acabou := [false]
	Eventos.vale_tomado.connect(func() -> void: acabou[0] = true, CONNECT_ONE_SHOT)
	_tomar("pedralva")
	confere(acabou[0], "tomar as três não venceu o vale")
	await _fechar()


## As regras de cada lugar estão em `teste_lugares.gd`; aqui, só que o prêmio não se repete.
func teste_usar_um_lugar_da_premio_uma_vez_so() -> void:
	await _abrir()
	_sem_gente()
	_exercito(1)
	var a := j.atividades.de("covas_dos_rocadores")
	j.levar_para(a.ponto("usar"))
	await _ate(func() -> bool: return j.uso_aqui() == "Tocar", 3.0)
	igual(j.uso_aqui(), "Tocar", "botão no lugar")
	(j.frade as Frade).pedir("usar")
	confere(await _ate(func() -> bool: return a.andando(), 4.0), "usar não valeu")
	a.acabar()
	igual(j.usados, ["covas_dos_rocadores"] as Array, "feito")
	await _passos(120)
	igual(j.uso_aqui(), "", "botão depois de feito")
	await _fechar()


# --- grupos ---

func teste_nunca_passa_dos_limites_de_gente() -> void:
	await _abrir()
	_exercito(3)
	j.levar_para(Regiao.em3(j.regiao.lugar("pedralva").quarteiroes[0]["c"]))
	var mais := [0, 0, 0]
	for i in 60 * 14:
		await get_tree().physics_frame
		j.frade.vida = j.frade.vida_maxima
		mais = [maxi(mais[0], j.camponeses.size()), maxi(mais[1], j.lacaios.size()), maxi(mais[2], j.corpos.size())]
	confere(mais[0] >= 3 and mais[0] <= 8 and mais[1] <= 7 and mais[2] <= 3, "inimigos, lacaios e corpos chegaram a %s" % [mais])
	await _fechar()


func teste_grupo_some_longe_e_quem_caiu_continua_caido() -> void:
	await _abrir()
	var b: Bando = j.conquistas["casal_do_souto"].quarteiroes[0][0]
	j.levar_para(b.posto + Vector3(0, 0, 15))
	confere(await _ate(func() -> bool: return b.fase != Bando.Fase.LONGE, 6.0), "o grupo não entrou em cena")
	b.vivos[0].apanhar(9999, j.frade)
	var restam := b.restam()
	j.levar_para(Regiao.em3(j.regiao.inicio))
	await _ate(func() -> bool: return b.vivos.is_empty(), 8.0)
	igual([b.vivos.size(), b.restam()], [0, restam], "em cena e por vencer, depois de ir embora")
	await _fechar()


## Defeito: morria a gente do posto, ele ia embora, e o grupo só de casa nunca mais acordava.
func teste_grupo_so_com_gente_de_casa_ainda_acorda() -> void:
	await _abrir()
	var b: Bando = j.conquistas["casal_do_souto"].quarteiroes[0][0]
	for m in b.membros:
		m["caiu"] = not m["de_casa"]
	confere(b.restam() > 0, "o grupo não tem gente de casa")
	j.levar_para(b.posto)
	confere(await _ate(func() -> bool: return not b.vivos.is_empty(), 12.0), "ninguém saiu de casa")
	await _fechar()


## Defeito: o lacaio guardava como alvo quem já tinha voltado para casa ("previously freed").
func teste_lacaio_solta_o_alvo_que_saiu_de_cena() -> void:
	await _abrir()
	_sem_gente()
	_exercito(1)
	var c := _boneco("cepo", j.frade.position + Vector3(0, 0, -3))
	confere(await _ate(func() -> bool: return j.lacaios[0].alvo == c, 6.0), "o lacaio não mirou nele")
	j.camponeses.erase(c)
	c.queue_free()
	await _passos(60)
	confere(j.lacaios[0].alvo == null or is_instance_valid(j.lacaios[0].alvo), "o lacaio ficou mirando em quem não existe")
	await _fechar()


## Defeito: quem colhia o primeiro corpo ficava sem seta e sem exército para sempre.
func teste_colher_o_primeiro_corpo_tambem_comeca_o_jogo() -> void:
	await _abrir()
	confere(j.proximo_destino().distance_to(j.frade.position) < 16.0, "a seta não leva ao primeiro encontro")
	j._primeiro.vivos[0].apanhar(9999, j.frade)
	await _ate(func() -> bool: return not j.corpos.is_empty(), 5.0)
	for c in j.corpos.duplicate():
		j.corpos.erase(c)
		c.queue_free()
	confere(await _ate(func() -> bool: return j.comecou, 6.0), "o jogo não começou")
	igual(j.contas(), j.contas_maximas, "lacaios do ossário")
	confere(j.proximo_destino() != Vector3.INF, "não há seta")
	await _fechar()


## Defeito: na estrada ele andava na velocidade de luta.
func teste_na_estrada_sem_luta_ele_anda_mais_depressa() -> void:
	await _abrir()
	var andar: Dictionary = Dados.tabela("mundo")["andar"]
	j.sem_luta = 0.0
	var luta := j.passada()
	j.sem_luta = 99.0
	# o chão é sentido a cada tantos quadros: sem isto o teste dependia do quadro em que começava
	var rota := CaminhoDeEstrada.entre(j.regiao, j.regiao.lugar("pedralva"), j.regiao.lugar("casal_do_souto"), Regiao.em3(j.regiao.lugar("casal_do_souto").retangulo().get_center()))
	j._sentir_o_chao(Vector2(rota[rota.size() / 2].x, rota[rota.size() / 2].z))
	igual(j.passada(), float(andar["velocidade_estrada"]), "passo na estrada")
	confere(j.passada() > luta, "a estrada não é mais rápida")
	await _fechar()


## Defeito: empurrado para um vão sem saída entre casas, o inimigo parava lá e o quarteirão nunca caía.
func teste_ninguem_fica_preso_em_vao_entre_casas() -> void:
	await _abrir()
	var t := j.terreno as TerrenoMundo
	var no_vao := Vector3(70.0, 0, -190.8)
	var fora := Vector3(73.8, 0, -201.8)
	for par: Array in [[no_vao, fora], [fora, no_vao]]:
		var p: Vector3 = par[0]
		for i in 60 * 25:
			if p.distance_to(par[1]) < 1.6:
				break
			p = t.limitar(p, p + (t.rumo(p, par[1]) - p).normalized() * 3.0 / 60.0, 0.35)
		confere(p.distance_to(par[1]) < 1.6, "de %s para %s parou em %s" % [par[0], par[1], p])
	await _fechar()
