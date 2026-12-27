extends "res://testes/caso_de_partida.gd"
## Caminhos, variações, elementos, crítico, Cova e Pá em jogo.


func _escrever(ids: Array, nivel := 8) -> void:
	p.heroi.nivel = nivel
	p.heroi.pontos = 30
	for id: String in ids:
		confere(p.heroi.escrever(id), "%s: %s" % [id, p.heroi.falta_para(id)])
	(p.frade as Frade).aplicar_heroi()
	(p.frade as Frade).habilidades.assign(p.heroi.habilidades().keys().slice(1, 5))
	p.frade.vida = p.frade.vida_maxima


func _arma(elemento := "", tipo := "") -> void:
	var item := Itens.feita("arma", 10, "pa_de_cova" if tipo == "pa" else "baculo")
	if elemento != "":
		item["elemento"] = elemento
	p.heroi.equipado["arma"] = item
	(p.frade as Frade).aplicar_heroi()


func _sem_critico() -> void:
	p.meu.critico._borda = INF
	p.meu.critico_dos_lacaios._borda = INF


func _gente(tipo: String, onde: Vector3) -> Campones:
	var c := p.criar_campones(tipo, p.frade.position + onde, true)
	c.vida_maxima = 5000
	c.vida = 5000
	return c


func _bater() -> void:
	await ate(func() -> bool: return not p.frade.preso() and (p.frade as Frade)._entre_golpes <= 0.0, 3.0)
	p.frade.pedir("atacar")
	await ate(func() -> bool: return p.frade.ator.acao == "attack", 1.0)
	await ate(func() -> bool: return not p.frade.preso(), 3.0)


func _lacaio(onde: Vector3) -> Lacaio:
	var l := p.nascer_lacaio(p.frade.position + onde, p.frade.position) as Lacaio
	p.lacaios.append(l)
	await ate(func() -> bool: return l.pronto)
	return l


# --- Caminhos ---

func teste_procissao_ergue_depressa_e_de_longe_e_nao_custa() -> void:
	await abrir()
	var corpo := await por_corpo("restolha", 6.0)
	await _escrever(["fio_novo", "fio_novo", "pano_grosso", "voto_procissao"])
	igual(p.meu.golpe_em(null, 1.0, false), roundi(15.0 * (1.0 + 0.06 * 7) * 0.65), "o golpe dele vale 65%")
	confere(await ate(func() -> bool: return p.contas() == 1, 1.5), "não se ergueu sozinho")
	igual([p.frade.vida, (p.frade as Frade).mana], [p.frade.vida_maxima, 100.0], "custou")
	confere(corpo.gasto, "o corpo ficou")
	# a queda deles dá 5 de mana, e vida nenhuma
	p.frade.vida = 40
	(p.frade as Frade).mana = 0.0
	var c := p.criar_campones("restolha", p.frade.position + Vector3(0, 0, -9), true)
	c.apanhar(999, p.lacaios[0])
	confere(absf((p.frade as Frade).mana - 5.0) < 0.2 and p.frade.vida == 40, "mana %.1f, vida %d" % [(p.frade as Frade).mana, p.frade.vida])
	await fechar()


func teste_pira_estoura_um_corpo_com_fogo_e_poupa_os_lacaios() -> void:
	await abrir()
	await _escrever(["cinza_fina", "mao_pesada", "pano_grosso", "voto_pira"])
	_sem_critico()
	var l := await _lacaio(Vector3(0, 0, 3))
	await por_corpo("restolha", 4.0)
	var a := _gente("restolha", Vector3(0.8, 0, -4))
	var b := _gente("vizinha", Vector3(-0.8, 0, -4))
	var f := p.frade as Frade
	igual([float(f.regra_de("estalar")["recarga_s"]), int(f.regra_de("estalar")["mana"])], [1.5, 0], "recarga e mana")
	f.pedir("estalar")
	confere(await ate(func() -> bool: return a.vida < 5000, 3.0), "não estourou")
	confere(l.vivo() and p.contas() == 1, "gastou um lacaio")
	confere(a.estados.esta("queimadura"), "o estouro é de fogo")
	var na_palha := 5000 - a.vida
	var na_casa := 5000 - b.vida
	confere(absf(na_palha / float(na_casa) - 1.25 / 0.8) < 0.12, "palha arde, casa resiste: %d e %d" % [na_palha, na_casa])
	igual(f.pode_usar("estalar"), false, "sem outro corpo não há o que estourar")
	await fechar()


func teste_mao_fria_atravessa_tres_e_a_linha_fechada_a_para() -> void:
	await abrir()
	await _escrever(["mao_pesada", "cinza_fina", "pano_grosso", "voto_mao_fria"])
	_sem_critico()
	var todos: Array[Campones] = []
	for i in 4:
		todos.append(_gente("restolha", Vector3(0, 0, -2.4 - i * 1.0)))
	p.frade.olhar_para(todos[0].position)
	var f := p.frade as Frade
	f.mana = 0.0
	var vida := f.vida
	await _bater()
	await jogar(0.6)
	igual(todos.map(func(c: Campones) -> bool: return c.vida < 5000), [true, true, true, false], "atravessa três")
	igual(f.vida, vida, "a lâmina não tira vida")
	confere(f.mana >= 4.5 and f.mana <= 4.5 + 3.0 * 1.8, "gera metade, uma vez por golpe: %.1f" % f.mana)
	await _bater()
	await jogar(0.5)
	confere(todos[0].estados.esta("lentidao"), "o segundo acerto atrasa")
	# linha fechada: para no primeiro, com um quarto do dano
	for c in todos:
		c.vida = 5000
		c.estado = Campones.Estado.GUARDA
		c.cobertura = 0.5
		c.vaga = c.position
	if todos[0].coberto():
		await _bater()
		await jogar(0.5)
		igual(todos.map(func(c: Campones) -> bool: return c.vida < 5000), [true, false, false, false], "quebra-se na linha")
	f.vida = 10
	confere(f.lanca(), "com pouca vida continua a lançar")
	await fechar()


## O lacaio que derrubou pode sumir antes de o corpo assentar: dava erro e o corpo não nascia.
func teste_corpo_nasce_mesmo_sem_o_lacaio_que_derrubou() -> void:
	await abrir()
	var l := await _lacaio(Vector3(0, 0, 3))
	var c := p.criar_campones("restolha", p.frade.position + Vector3(0, 0, -5), true)
	c.apanhar(9999, l)
	p.lacaios.erase(l)
	l.free()
	confere(await ate(func() -> bool: return p.corpos.size() == 1, 5.0), "o corpo não nasceu")
	await fechar()


# --- variações ---

func teste_carga_o_primeiro_golpe_de_cada_lacaio_vale_dois() -> void:
	await abrir()
	await _escrever(["pano_grosso", "mao_pesada", "carga"])
	_sem_critico()
	var regra := (p.frade as Frade).regra_de("avancar")
	igual(snappedf(float(regra["dura_s"]), 0.01), 2.4, "dura 40% menos")
	var l := await _lacaio(Vector3(0, 0, -1.5))
	var c := _gente("restolha", Vector3(0, 0, -2.6))
	p.mandar_avancar(c.position, c, regra, p.frade)
	p.ordem["resta"] = 60.0
	var golpes: Array[int] = []
	var antes := 5000
	for i in 3:
		confere(await ate(func() -> bool: return c.vida < antes, 5.0), "o lacaio não bateu")
		golpes.append(antes - c.vida)
		antes = c.vida
	confere(absf(golpes[0] / float(golpes[1]) - 2.0) < 0.35 and absi(golpes[1] - golpes[2]) <= 1, "golpes: %s" % [golpes])
	confere(l.vivo(), "lacaio")
	await fechar()


func teste_cerco_chama_os_golpes_para_os_lacaios() -> void:
	await abrir()
	await _escrever(["pano_grosso", "mao_pesada", "cerco"])
	await _lacaio(Vector3(0, 0, -6))
	var c := p.criar_campones("restolha", p.frade.position + Vector3(0, 0, -2.0), true)
	p.mandar_avancar(c.position, c, (p.frade as Frade).regra_de("avancar"), p.frade)
	confere(c._escolher_alvo() is Lacaio, "com o Cerco, só lacaio")
	igual(float((p.frade as Frade).regra_de("avancar")["dano_pct"]), 56.0, "metade do bônus")
	await fechar()


func teste_variacoes_mudam_os_numeros_que_o_texto_diz() -> void:
	await abrir()
	await _escrever(["pano_grosso", "mao_pesada", "estouro_largo", "cova_antiga", "cova_de_dois", "fio_novo", "cortejo_curto"])
	var f := p.frade as Frade
	igual([snappedf(float(f.regra_de("estalar")["raio"]), 0.01), snappedf(float(f.regra_de("estalar")["dano"]), 0.01)], [3.75, 16.0], "estouro largo")
	igual([int(f.regra_de("cova_antiga")["corpos"]), roundi(float(f.regra_de("cova_antiga")["recarga_s"]) * 10.0)], [2, 156], "cova de dois")
	igual([snappedf(float(f.regra_de("cortejo")["recarga_s"]), 0.01), int(f.regra_de("cortejo")["corpos_maximos"])], [16.5, 2], "cortejo curto")
	p.heroi.escrever("estouro_seco")
	p.heroi.escrever("cortejo_de_guerra")
	igual([snappedf(float(f.regra_de("estalar")["raio"]), 0.01), f.regra_de("estalar")["centro_m"], f.regra_de("estalar")["centro_dano_vezes"]], [3.0, 1.5, 1.35], "estouro seco")
	igual(int(f.regra_de("cortejo")["mana"]), 70, "cortejo de guerra custa mais vinte")
	await fechar()


# --- cova e pá ---

func teste_cova_antiga_da_um_corpo_que_serve_para_tudo() -> void:
	await abrir()
	await _escrever(["cova_antiga"])
	p.frade.pedir("cova_antiga")
	confere(await ate(func() -> bool: return p.corpos.size() == 1, 3.0), "não abriu")
	var c := p.corpos[0]
	igual(c.tipo, Corpo.ANTIGO, "ossada antiga")
	confere(p.frade.position.distance_to(c.position) <= 6.0, "longe demais")
	await ate(func() -> bool: return not p.frade.preso())
	p.frade.position = c.position + Vector3(0, 0, 1)
	await passos(3)
	p.frade.pedir("erguer")
	confere(await ate(func() -> bool: return p.contas() == 1, 4.0), "não se ergue")
	await fechar()


func teste_cova_que_ergue_e_cova_que_prende() -> void:
	await abrir()
	await _escrever(["pano_grosso", "cova_antiga", "cova_que_ergue"])
	p.abrir_cova(p.frade.position + Vector3(0, 0, -3), (p.frade as Frade).regra_de("cova_antiga"), p.frade)
	confere(await ate(func() -> bool: return p.contas() == 1, 2.5), "o corpo não se levantou sozinho")
	p.heroi.escrever("cova_que_prende")
	var c := _gente("restolha", Vector3(0, 0, -5))
	p.abrir_cova(c.position, (p.frade as Frade).regra_de("cova_antiga"), p.frade)
	confere(c.atordoado() and c.leva_mais_pct() == 20.0, "quem foi puxado cai dentro: parado e Vulnerável")
	await fechar()


func teste_a_cova_puxa_a_3_m_e_meio_o_pesado_metade_e_o_chefe_nada() -> void:
	await abrir()
	await _escrever(["cova_antiga"])
	var cova := p.frade.position + Vector3(0, 0, -6)
	var perto := _gente("restolha", Vector3(-3.0, 0, -6))
	var fora := _gente("restolha", Vector3(4.1, 0, -6))
	var pesado := _gente("cepo", Vector3(0, 0, -9))
	var chefe := _gente("domingos", Vector3(2.0, 0, -8.0))
	var onde := [fora.position, chefe.position]
	for c: Campones in [perto, fora, pesado, chefe]:
		c.parado = true
	var puxoes: Array = []
	var ouvir := func(_o: Vector3, raio: float) -> void: puxoes.append(raio)
	Eventos.cova_puxou.connect(ouvir)
	p.abrir_cova(cova, (p.frade as Frade).regra_de("cova_antiga"), p.frade)
	Eventos.cova_puxou.disconnect(ouvir)
	await jogar(0.8)
	confere(perto.position.distance_to(cova) < 1.1, "leve: ficou a %.2f m" % perto.position.distance_to(cova))
	confere(absf(pesado.position.distance_to(cova) - (3.0 - 2.3 / 2.0)) < 0.3, "pesado, metade: a %.2f m" % pesado.position.distance_to(cova))
	confere(fora.position.distance_to(onde[0]) < 0.1 and chefe.position.distance_to(onde[1]) < 0.1, "de longe e chefe não se mexem")
	igual([p.corpos.size(), puxoes], [1, [3.5]], "deixa um corpo")
	await fechar()


func teste_cova_de_grau_alto_ergue_lacaio_mais_forte() -> void:
	await abrir()
	await _escrever(["cova_antiga", "cova_antiga", "cova_antiga"])
	var comum := await _lacaio(Vector3(2, 0, 0))
	var r := (p.frade as Frade).regra_de("cova_antiga")
	igual([r["puxa_m"], r["forca_pct"]], [4.5, 40.0], "grau 3")
	p.abrir_cova(p.frade.position + Vector3(0, 0, -2), r, p.frade)
	var l := p.nascer_lacaio(p.corpos[0].position, p.frade.position) as Lacaio
	p.confirmar_lacaio(l, p.corpos[0])
	confere(absf(l.vida_maxima / float(comum.vida_maxima) - 1.4) < 0.04 and l.dano > comum.dano, "vida %d de %d, dano %d de %d" % [l.vida_maxima, comum.vida_maxima, l.dano, comum.dano])
	await fechar()


func teste_pa_atordoa_na_segunda_pancada_e_desenterra_a_cada_seis() -> void:
	await abrir()
	_arma("", "pa")
	_sem_critico()
	var c := _gente("cepo", Vector3(0, 0, -1.4))
	var lado := _gente("restolha", Vector3(0.6, 0, -1.4))
	await _bater()
	confere(not c.atordoado(), "atordoou na primeira")
	var no_mirado := 5000 - c.vida
	var no_lado := 5000 - lado.vida
	confere(no_mirado > 0 and absf(no_lado / float(no_mirado) - 0.4) < 0.06, "ao lado leva 40%%: %d e %d" % [no_lado, no_mirado])
	await _bater()
	confere(c.atordoado(), "a segunda na mesma pessoa atordoa")
	for i in 4:
		c.position = p.frade.position + p.frade.global_basis.z * 1.4
		await _bater()
	confere(await ate(func() -> bool: return p.corpos.size() == 1, 1.0), "no sexto acerto a terra dá um corpo")
	await fechar()


# --- elementos e estados ---

## Critério 23: sem Caminho nem arma de elemento, tudo é osso e ninguém fica com estado.
func teste_sem_caminho_nem_elemento_tudo_e_osso() -> void:
	await abrir()
	_sem_critico()
	var c := _gente("vizinha", Vector3(0, 0, -3.0))
	for i in 3:
		await _bater()
	igual([c.ultimo_elemento, c.estados.vazio()], ["", true], "elemento e estados")
	igual((5000 - c.vida) % roundi(p.frade.dano * 1.25), 0, "o dano de antes, sem desconto")
	igual(String((p.frade as Frade).regra_de("estalar")["elemento"]), "", "o Estalar é de osso")
	await fechar()


## Critério 30: a brasa acende no segundo acerto, e o Estalar continua de osso.
func teste_brasa_acende_no_segundo_golpe_e_o_estalar_e_de_osso() -> void:
	await abrir()
	_arma("fogo")
	_sem_critico()
	var c := _gente("restolha", Vector3(0, 0, -3.0))
	await _bater()
	confere(c.estados.vazio(), "acendeu no primeiro")
	c.position = p.frade.position + p.frade.global_basis.z * 3.0
	var um := 5000 - c.vida
	igual(um, roundi(roundi(p.frade.dano * 1.25 * 0.9) * 1.25), "preço do elemento e palha fraca a fogo")
	await _bater()
	confere(c.estados.esta("queimadura"), "não acendeu no segundo")
	var antes := c.vida
	await jogar(3.2)
	confere(absi((antes - c.vida) - roundi(um * 0.3)) <= 2, "a queima tirou %d, e devia ser 30%% de %d" % [antes - c.vida, um])
	igual(String((p.frade as Frade).regra_de("estalar")["elemento"]), "", "o Estalar é de osso")
	await fechar()


func teste_queima_que_mata_conta_como_dele_e_deixa_corpo() -> void:
	await abrir()
	var c := p.criar_campones("restolha", p.frade.position + Vector3(0, 0, -5), true)
	c.vida = 2
	c.por_estado("queimadura", 60, p.frade)
	confere(await ate(func() -> bool: return not c.vivo(), 2.0), "não morreu da queima")
	igual([c.ultimo_golpe_de, c.ultimo_com], [p.frade, "queima"] as Array, "de quem foi")
	confere(await ate(func() -> bool: return p.corpos.size() == 1, 4.0), "sem corpo")
	await fechar()


func teste_frio_atrasa_e_fogo_derrete() -> void:
	await abrir()
	var c := _gente("cepo", Vector3(0, 0, -6))
	c.parado = false
	c.lutar()
	var ritmo := c.ritmo_ataque
	c.por_estado("lentidao")
	igual([snappedf(c.ritmo_ataque / ritmo, 0.01), snappedf(c.estados.passo_vezes(), 0.01)], [0.75, 0.75], "bate e anda 25% mais devagar")
	c.por_estado("queimadura", 100, p.frade)
	confere(not c.estados.esta("lentidao") and c.estados.molhado > 3.0, "o fogo derrete e molha")
	igual(snappedf(c.ritmo_ataque / ritmo, 0.01), 1.0, "o ritmo volta")
	igual(snappedf(float(c.estados.tem["fere"]["por_s"]), 0.01), 5.0, "molhado arde metade")
	await fechar()


## Ninguém é travado em série; o chefe não para, enche a barra.
func teste_travas_tem_descanso_e_o_chefe_enche_a_barra() -> void:
	var e := Estados.new()
	confere(e.por("atordoamento"), "a primeira")
	e.passo(2.0)
	confere(not e.por("atordoamento"), "parou de novo antes de 6 s")
	e.passo(4.1)
	confere(e.por("atordoamento"), "depois de 6 s volta a parar")
	var chefe := Estados.new(true)
	var pegou_em := -1
	for i in 12:
		if chefe.por("atordoamento"):
			pegou_em = i
			break
		chefe.passo(1.6)
	igual([pegou_em, snappedf(chefe.resta("atordoamento"), 0.1), snappedf(chefe.cheia, 0.1)], [3, 3.0, 9.0], "4 travas de 1,5 s, 3 s parado, e a barra cresce")
	var so_frio := Estados.new(true)
	for i in 60:  # dez segundos de frio sempre renovado
		so_frio.por("lentidao")
		so_frio.passo(1.0 / 6.0)
	confere(so_frio.barra > 0.0 or so_frio.cheia > 6.0, "o frio não encheu nada")
	confere(so_frio.cheia <= 9.1, "renovar o frio encheu a barra mais de uma vez em 10 s")


func teste_vulneravel_leva_vinte_por_cento_a_mais() -> void:
	await abrir()
	var c := _gente("cepo", Vector3(0, 0, -6))
	var normal := p.meu.golpe_em(c, 1.0, false)
	c.por_estado("atordoamento")
	igual(p.meu.golpe_em(c, 1.0, false), roundi(15.0 * 1.2), "Vulnerável, de %d" % normal)
	igual(p.meu.golpe_em(c, 1.0, true), roundi(15.0 * 1.2 * 1.5), "com crítico")
	await fechar()


# --- passivas que mudam a luta ---

func teste_livro_cheio_vigilia_e_ultimo_folego_mudam_com_a_luta() -> void:
	await abrir()
	p.heroi.nivel = 1
	p.heroi.nos = {"livro_cheio": 2, "vigilia_longa": 3, "ultimo_calor": 2}
	await _lacaio(Vector3(0, 0, 2))
	await _lacaio(Vector3(1, 0, 2))
	await passos(2)
	igual(p.heroi.soma("dano_pct"), 6.0, "2 lacaios x 1,5 x 2 graus")
	p.meu.derrubou()
	await passos(2)
	igual(p.heroi.soma("dano_pct"), 12.0, "mais 6 por uma queda")
	await jogar(6.2)
	igual([p.heroi.soma("dano_pct"), p.heroi.soma("reducao_dano_pct")], [6.0, 0.0], "a queda passou")
	p.frade.vida = 30
	await passos(2)
	igual(p.heroi.soma("reducao_dano_pct"), 15.0, "com pouca vida leva menos")
	await fechar()


func teste_osso_teimoso_volta_e_cova_que_paga_devolve() -> void:
	await abrir()
	p.heroi.nos = {"ossos_teimosos": 1, "cova_que_paga": 2, "osso_limpo": 1}
	var l := await _lacaio(Vector3(0, 0, 2))
	l.apanhar(9999, null)
	igual(p.contas(), 0, "caiu")
	confere(await ate(func() -> bool: return p.contas() == 1 and p.lacaios[0].pronto, 5.0), "não voltou")
	igual(p.lacaios[0].vida, roundi(p.lacaios[0].vida_maxima * 0.4), "com 40% da vida")
	p.lacaios[0].apanhar(9999, null)
	await jogar(3.0)
	igual(p.contas(), 0, "outra vez, só depois de 14 s")
	var f := p.frade as Frade
	f.vida = 50
	f.mana = 0.0
	for i in 12:
		p.corpo_gasto(f)
	igual(roundi(f.mana), 15, "um golpe só não paga mais de 15")
	for i in 12:
		f.comando.novo_golpe()
		p.corpo_gasto(f)
	igual([f.vida, roundi(f.mana)], [50, 25], "seis de mana por corpo, até 25 em cinco segundos, e vida nenhuma")
	await fechar()
