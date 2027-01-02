extends CasoDeMasmorra
## O som da Cisterna e o das habilidades que mudaram de figura: cada momento toca o seu, uma vez, na altura certa. Aqui ninguém ouve:
## conta-se o que saiu. Os níveis medem-se em `medir_som.tscn`.

var s: SonsDoJogo
## {nome: [segundos de jogo em que saiu]}, e o volume da última vez.
var saiu: Dictionary = {}
var volume: Dictionary = {}
var _baixos: Array[String] = []


func _init() -> void:
	qual = "cisterna"


func _abrir(com := {}) -> void:
	Dados.tabela("masmorras")["cisterna"]["escondida"] = false
	await super(com)
	Som.calar()
	s = SonsDoJogo.new()
	add_child(s)
	s.frade = j.frade
	if not Som.tocou.is_connected(_conta):
		Som.tocou.connect(_conta)


func _fechar() -> void:
	Som.tocou.disconnect(_conta)
	s.frade = null
	s.queue_free()
	await super()
	Som.calar()
	Dados.tabela("masmorras")["cisterna"]["escondida"] = true


func _agora() -> float:
	return Engine.get_physics_frames() / 60.0


func _conta(nome: String, db: float) -> void:
	(saiu.get_or_add(nome, []) as Array).append(_agora())
	volume[nome] = db
	if db <= -12.0:
		_baixos.append(nome)


func _vezes(nome: String) -> int:
	return (saiu.get(nome, []) as Array).size()


func _sala_de(id: String) -> int:
	return (Dados.tabela("masmorras")["cisterna"]["salas"] as Array).find_custom(func(q: Dictionary) -> bool: return q["id"] == id)


## Só ele e a água: ninguém de pé, e a sala por acabar.
func _a_sos(id: String) -> AguaDaMasmorra:
	await _na_sala(_sala_de(id))
	await _pisar_a_sala()
	m.agora.fila = [["feira", 1]]
	for b in m.bandos():
		b.dar_por_vencido()
	for l: Lacaio in j.lacaios:
		l.position = m.entra()
	await _passos(5)
	saiu.clear()
	_baixos.clear()
	return m.agora.agua


func teste_ele_gira_a_roda_e_a_agua_muda() -> void:
	var a := await _a_sos("braseiros")
	j.frade.position = Regiao.em3((a.tanques[1]["caixa"] as Rect2).get_center())
	await _passos(2)
	a.girar(0)
	await _passos(60 * 9)
	for nome: String in ["comporta", "agua_sobe", "agua_desce"]:
		igual(_vezes(nome), 1, nome)
	igual(_vezes("mare_avisa"), 0, "foi ele: não é aviso")
	igual(s.NO_LUGAR["roda_para"], ["machado_preso", -12.0], "o som de a roda parar")
	igual(_baixos.count("machado_preso"), 1, "a roda para")
	var espera: float = saiu["agua_sobe"][0] - saiu["comporta"][0]
	confere(absf(espera - 1.2) < 0.1, "a água vem depois da roda: %.2f s" % espera)
	var perto: float = volume["agua_sobe"] if a.vai_para(0, 1) else volume["agua_desce"]
	var longe: float = volume["agua_desce"] if a.vai_para(0, 1) else volume["agua_sobe"]
	confere(perto > longe + 2.0, "a do tanque dele fala mais alto: %.1f e %.1f" % [perto, longe])
	await _fechar()


func teste_a_mare_avisa_tres_segundos_antes() -> void:
	var a := await _a_sos("mare")
	a._relogio = 11.0
	await _passos(60 * 6)
	for nome: String in ["mare_avisa", "agua_sobe", "agua_desce"]:
		igual(_vezes(nome), 1, nome)
	igual(_vezes("comporta"), 0, "ninguém girou a roda")
	var antes: float = saiu["agua_sobe"][0] - saiu["mare_avisa"][0]
	confere(absf(antes - 3.0) < 0.1, "avisa %.2f s antes" % antes)
	confere("mare_avisa" in Som.AVISOS, "nenhum outro som o corta")
	await _fechar()


func teste_o_braseiro_acende_chia_e_apaga() -> void:
	var a := await _a_sos("braseiros")
	var b := m.agora as SalaDosBraseiros
	s._de_novo.clear()
	b._acender()
	igual(_vezes("braseiro_acende"), 1, "acende-se o seguinte")
	saiu.clear()
	var q := b.aceso()
	for k in b.braseiros:
		if k != q:
			k["como"] = SalaDosBraseiros.Lume.APAGADO
	if not b.afoga(q):
		a.girar(0)
	await _ate(func() -> bool: return b.afoga(q), 5.0)
	await _passos(5)
	igual(_vezes("braseiro_apaga"), 1, "a água chega e chia")
	confere(volume["braseiro_apaga"] < -8.0, "baixo: ainda não apagou")
	await _passos(60 * 8 + 10)
	igual(_vezes("braseiro_apaga"), 2, "e apaga, uma vez")
	igual(volume["braseiro_apaga"], -1.0, "agora alto")
	await _fechar()


func teste_passos_na_agua_e_ambiente() -> void:
	var a := await _a_sos("mare")
	await _passos(60 * 3)
	confere(Som.forca_da_musica("ambiente_cisterna") > 0.9, "a cisterna ouve-se: %.2f" % Som.forca_da_musica("ambiente_cisterna"))
	igual((Som._musicas["ambiente_cisterna"]["voz"] as AudioStreamPlayer).bus, &"Efeitos", "quem cala a música ouve-a na mesma")
	var cheio := 1 if a.vai_para(0, 1) else 0
	for onde: int in [cheio, 1 - cheio]:
		var c := (a.tanques[onde]["caixa"] as Rect2).get_center()
		j.frade.position = Regiao.em3(c)
		await _passos(4)
		saiu.clear()
		for k in 60:
			j.frade.position = Regiao.em3(c + Vector2(k * 0.05, 0))
			await _passos(1)
		igual([_vezes("passo_na_agua") >= 2, _vezes("passo") >= 2], [onde == cheio, onde != cheio], "3 m no tanque %s" % ("cheio" if onde == cheio else "vazio"))
	j._sair_da_masmorra() if j.has_method("_sair_da_masmorra") else m.largar()
	await _passos(60 * 3)
	confere(not m.andando(), "saiu")
	igual(Som.forca_da_musica("ambiente_cisterna"), 0.0, "cá fora cala-se")
	await _fechar()


func teste_os_golpes_do_almotace_e_do_cravo() -> void:
	await _na_sala(_sala_de("cisterna"))
	await _pisar_a_sala()
	var sala := m.agora as SalaDaCisterna
	for b in m.bandos():
		if b.fase == Bando.Fase.DORMINDO:
			b.perceber(true)
	var ele := sala.chefe()
	var par := sala.o_par()
	for quem: Campones in [ele, par]:
		saiu.clear()
		s._de_novo.clear()
		quem.golpear(j.frade)
		igual(_vezes("balanca"), 1 if quem == ele else 0, "%s arma: balança" % quem.tipo)
		igual(_vezes("tenaz_abre"), 1 if quem == par else 0, "%s arma: tenaz" % quem.tipo)
		Eventos.golpe_acertou.emit(quem, j.frade, 5)
		igual(_vezes("golpe_grave" if quem == ele else "malho"), 1, "%s pega" % quem.tipo)
		igual(_vezes("dano"), 1, "e o de ele apanhar, por cima")
		confere(volume["dano"] > volume["golpe_grave" if quem == ele else "malho"] + 5.0, "o dano manda")
	saiu.clear()
	Eventos.investida_anunciada.emit(ele)
	igual([_vezes("ferro_corre"), _vezes("alerta")], [1, 1], "vai correr")
	saiu.clear()
	sala.agua._atolar.clear()
	var cheio := 1 if sala.agua.vai_para(0, 1) else 0
	for k in 120:
		ele.position = Regiao.em3((sala.agua.tanques[cheio]["caixa"] as Rect2).get_center())
		ele.estado = Campones.Estado.CERCA
		await _passos(1)
	igual(_vezes("atola"), 1, "atola uma vez")
	igual(ele.exposto(), true, "e ficou exposto")
	await _fechar()


## A Lentidão da água renova-se quatro vezes por segundo em cada um: não pode tocar de cada vez.
func teste_gente_na_agua_nao_faz_pedrisco() -> void:
	var a := await _a_sos("mare")
	var cheio := 1 if a.vai_para(0, 1) else 0
	j.frade.position = m.entra()
	var gente: Array[Campones] = []
	for i in 6:
		gente.append(_boneco("restolha", j.frade.position))
	saiu.clear()
	for k in 120:
		for i in gente.size():
			gente[i].position = Regiao.em3((a.tanques[cheio]["caixa"] as Rect2).get_center() + Vector2(i, 0))
		await _passos(1)
	confere(gente.all(func(c: Campones) -> bool: return c.agua_s > 0.0 and c.estados.esta("lentidao")), "estão lentos, na água")
	igual(_vezes("pedrisco"), 0, "pedrisco")
	await _fechar()


# --- as habilidades que mudaram de figura ---

func teste_muitos_estalos_no_mesmo_instante_sao_um() -> void:
	await _abrir()
	saiu.clear()
	for i in 12:
		Eventos.lacaio_estourou.emit(Vector3.ZERO, 3.0)
	igual(_vezes("necromante/caixa_de_ossos"), 1, "doze no mesmo quadro")
	await get_tree().create_timer(0.1).timeout
	OS.delay_msec(80)
	Eventos.lacaio_estourou.emit(Vector3.ZERO, 3.0)
	igual(_vezes("necromante/caixa_de_ossos"), 2, "o segundo estouro ouve-se")
	Eventos.exercito_avancou.emit(Vector3.ZERO, 3.0, 1.0)
	igual(_vezes("necromante/mortos_correm"), 1, "Avançar")
	Eventos.cova_puxou.emit(Vector3.ZERO, 3.0)
	igual(_vezes("necromante/erguer"), 1, "a mão que sai da cova")
	await _fechar()


## O mundo cala-se antes da última vela, e o estrondo encontra tudo aberto outra vez.
func teste_o_oficio_cala_o_mundo_e_depois_rebenta() -> void:
	await _abrir()
	saiu.clear()
	var t := Trevas.new()
	t.acender({"velas": 2, "a_cada_s": 1.0, "silencio_s": 0.5, "raio_m": 3.5, "dano": 1, "teto_por_uso_pct": {}, "ultima": {"raio_m": 6.0, "dano": 1, "estado": ""}}, j.frade)
	var efeitos := AudioServer.get_bus_index("Efeitos")
	var mudo := 0
	for k in 60 * 2 + 2:
		var v := t.passo(1.0 / 60.0)
		if not v.is_empty() and t.ativas():
			Eventos.vela_apagou.emit(Vector3.ZERO, t.acesas, 3.5)
		elif not v.is_empty():
			Eventos.trevas_estrondo.emit(Vector3.ZERO, 6.0)
			Som._passo_do_silencio(1.0 / 60.0)
			confere(not AudioServer.is_bus_mute(efeitos) and Som._fechado == 0.0, "no estrondo já está tudo aberto")
		Som._passo_do_silencio(1.0 / 60.0)
		mudo += int(AudioServer.is_bus_mute(efeitos))
	confere(mudo >= 20 and mudo <= 30, "calado %.2f s" % (mudo / 60.0))
	igual([_vezes("necromante/trevas_acendem"), _vezes("necromante/vela"), _vezes("necromante/estrondo")], [1, 1, 1], "acende, uma vela, o estrondo")
	await _fechar()


## Uma classe que não pede nada não ouve osso nenhum.
func teste_nada_disto_esta_preso_ao_necromante() -> void:
	await _abrir()
	ClasseDeProva.vestir()
	s._de_novo.clear()
	saiu.clear()
	Eventos.cova_puxou.emit(Vector3.ZERO, 3.0)
	Eventos.exercito_avancou.emit(Vector3.ZERO, 3.0, 1.0)
	Eventos.lacaio_estourou.emit(Vector3.ZERO, 3.0)
	confere(saiu.keys().all(func(n: String) -> bool: return not n.begins_with("necromante/")), "%s" % [saiu.keys()])
	ClasseDeProva.despir()
	await _fechar()
