extends "res://testes/caso_de_partida.gd"
## Caminhos, variações, elementos, crítico, Cova e Pá em jogo.


func _escrever(ids: Array, nivel := 8) -> void:
	p.heroi.nivel = nivel
	p.heroi.pontos = 30
	for id: String in ids:
		confere(p.heroi.escrever(id), "%s: %s" % [id, p.heroi.falta_para(id)])
	(p.frade as Frade).aplicar_heroi()
	(p.frade as Frade).habilidades.assign(["avancar", "estalar", "cortejo", "cova_antiga"])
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
	await _escrever(["voto_procissao"])
	igual(p.meu.golpe_em(null, 1.0, false), roundi(15.0 * (1.0 + 0.06 * 7) * 0.85), "o golpe dele vale 85%")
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


func teste_estouro_de_brasa_e_de_fogo_e_poupa_os_lacaios() -> void:
	await abrir()
	await _escrever(["estalar", "estouro_de_brasa", "voto_pira"])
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
	await _escrever(["voto_mao_fria"])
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
	var enche := p.heroi.mana_do_golpe()
	confere(f.mana >= enche and f.mana <= enche + 3.0 * 1.8, "enche uma vez por golpe: %.1f" % f.mana)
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

func teste_carga_o_primeiro_golpe_de_cada_lacaio_vale_mais_do_dobro() -> void:
	await abrir()
	await _escrever(["avancar", "carga"])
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
	confere(absf(golpes[0] / float(golpes[1]) - 2.2) < 0.3 and absi(golpes[1] - golpes[2]) <= 1, "golpes: %s" % [golpes])
	confere(l.vivo(), "lacaio")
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
	await _escrever(["cova_antiga", "cova_que_ergue"])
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
	await _escrever(["cova_antiga", "cova_antiga", "cova_antiga", "cova_antiga", "cova_antiga"])
	var comum := await _lacaio(Vector3(2, 0, 0))
	var r := (p.frade as Frade).regra_de("cova_antiga")
	igual([r["puxa_m"], r["forca_pct"]], [4.5, 40.0], "grau 5")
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
	confere(no_mirado > 0 and absf(no_lado / float(no_mirado) - 0.3) < 0.05, "ao lado leva 30%%: %d e %d" % [no_lado, no_mirado])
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
