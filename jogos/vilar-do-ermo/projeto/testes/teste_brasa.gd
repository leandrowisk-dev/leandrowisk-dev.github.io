extends "res://testes/caso_de_partida.gd"
## Vela posta e Apagar (livro/lendarios-e-ultimate.md, passo 5), as variações delas e as passivas da aba Brasa.

var f: Frade


func _so(nos := {}) -> void:
	await abrir()
	f = p.frade as Frade
	p.heroi.nivel = 9
	for id: String in nos:
		p.heroi.nos[id] = nos[id]
	f.aplicar_heroi()
	f.habilidades = ["vela_posta", "apagar", "estalar"]
	f.mana = 100.0
	p.meu.critico._borda = INF


func _gente(onde: Vector3, tipo := "cepo") -> Campones:
	var c := p.criar_campones(tipo, f.position + onde, true)
	c.vida_maxima = 5000
	c.vida = 5000
	return c


func _lacaio(onde: Vector3, elite := false) -> Lacaio:
	var l := p.nascer_lacaio(f.position + onde, f.position, elite) as Lacaio
	p.lacaios.append(l)
	await ate(func() -> bool: return l.pronto)
	return l


# --- Vela posta ---

func teste_a_vela_crava_se_e_acende_um_por_segundo() -> void:
	await _so()
	var a := _gente(Vector3(0, 0, -3))
	var b := _gente(Vector3(1.5, 0, -4))
	f.pedir("vela_posta")
	confere(await ate(func() -> bool: return p.meu.velas.size() == 1, 2.0), "não cravou")
	igual([roundi(f.mana), roundi(float(f.recargas["vela_posta"]))], [65, 10], "35 de mana, 10 s")
	var v := p.meu.velas[0]
	confere(v.onde().distance_to(f.position) <= 4.05, "a até 4 m")
	await jogar(1.05)
	igual([a.estados.esta("queimadura"), b.estados.esta("queimadura")], [true, false], "primeiro o mais perto")
	await jogar(1.0)
	confere(b.estados.esta("queimadura"), "depois quem ainda não arde")
	confere(await ate(func() -> bool: return p.meu.velas.is_empty(), 8.0), "acaba aos 8 s")
	confere(v.resta <= 0.0, "no tempo dela")
	await fechar()


func teste_so_ha_duas_velas_e_a_terceira_tira_a_mais_velha() -> void:
	await _so()
	var h := f.regra_de("vela_posta")
	for x: float in [0.0, 2.0, 4.0]:
		p.por_vela(f.position + Vector3(x, 0, 0), h, f)
	igual([p.meu.velas.size(), roundi(p.meu.velas[0].onde().x - f.position.x)], [2, 2], "ficam as duas últimas")
	f.apanhar(99999, null)
	igual(p.meu.velas.size(), 0, "ele cai: apagam-se")
	await fechar()


func teste_a_vela_nao_acerta_a_mais_de_6_m_nem_quem_foge() -> void:
	await _so()
	var longe := _gente(Vector3(0, 0, -6.6))
	var foge := _gente(Vector3(0, 0, -2))
	foge.estado = Campones.Estado.FOGE
	p.por_vela(f.position, f.regra_de("vela_posta"), f)
	await jogar(2.5)
	igual([longe.vida, foge.vida, foge.estados.vazio()], [5000, 5000, true], "ninguém ferido")
	await fechar()


func teste_a_vela_nao_conta_como_golpe_dele() -> void:
	await _so()
	p.heroi.registro.ligar("prova", {"quando": "golpe_acertou", "faz": [{"mana": {"ganha": 5}}]})
	var a := _gente(Vector3(0, 0, -2))
	f.mana = 0.0
	p.por_vela(f.position, f.regra_de("vela_posta"), f)
	await jogar(1.1)
	confere(a.vida < 5000 and f.mana < 4.0, "a vela não dispara o que é do golpe: %.1f" % f.mana)
	await fechar()


func teste_vela_que_anda_vai_com_o_mais_forte_e_cai_com_ele() -> void:
	await _so({"vela_posta": 1, "vela_que_anda": 1})
	await _lacaio(Vector3(1, 0, 0))
	var elite := await _lacaio(Vector3(-1, 0, 0), true)
	p.por_vela(f.position, f.regra_de("vela_posta"), f)
	var v := p.meu.velas[0]
	igual(v.nas_costas, elite, "o de elite leva-a")
	elite.position += Vector3(-3, 0, 0)
	confere(v.onde().distance_to(elite.global_position) < 0.2, "anda com ele")
	elite.morrer()
	var onde := v.onde()
	await jogar(0.5)
	confere(p.meu.velas.size() == 1 and v.nas_costas == null and v.onde().distance_to(onde) < 0.05, "caiu: a vela fica ali")
	await fechar()
	await _so({"vela_posta": 1, "vela_que_anda": 1})
	p.por_vela(f.position + Vector3(0, 0, 2), f.regra_de("vela_posta"), f)
	confere(p.meu.velas[0].nas_costas == null, "sem lacaios, vai para o chão")
	await fechar()


func teste_vela_que_cai_e_sete_chamas() -> void:
	await _so({"vela_posta": 1, "vela_que_cai": 1})
	var a := _gente(Vector3(0, 0, -2.5))
	var b := _gente(Vector3(0, 0, -5))
	p.por_vela(f.position, f.regra_de("vela_posta"), f)
	var v := p.meu.velas[0]
	v._falta = 99.0
	v.resta = 0.01
	await passos(3)
	igual([5000 - a.vida, b.vida], [roundi(p.meu.habilidade_em(null, 20.0, false, "fogo") * Estados.vezes("fogo", "cepo", "vela_posta")), 5000], "20 a quem está a 3 m")
	confere(a.estados.esta("queimadura"), "e arde")
	await fechar()
	await _so({"vela_posta": 1, "vela_de_sete": 1})
	var h := f.regra_de("vela_posta")
	igual([float(h["a_cada_s"]), float(h["dura_s"]), float(h["ritmo"])], [0.5, 4.0, 1.0], "o dobro das vezes, metade do tempo; o gesto é o mesmo")
	await fechar()


# --- Apagar ---

func teste_apagar_com_tres_fere_os_tres_e_devolve_24() -> void:
	await _so()
	var tres: Array[Campones] = []
	for x: float in [-1.5, 0.0, 1.5]:
		tres.append(_gente(Vector3(x, 0, -3)))
		tres[-1].por_estado("queimadura", 100, f)
	var frio := _gente(Vector3(0, 0, -4))
	f.mana = 0.0
	f.pedir("apagar")
	var antes := tres.map(func(c: Campones) -> int: return c.vida)
	confere(await ate(func() -> bool: return not tres[0].estados.esta("queimadura"), 1.5), "não apagou")
	for i in 3:
		confere(int(antes[i]) - tres[i].vida > roundi(8.0 * 0.85), "o %dº foi ferido" % i)
		confere(not tres[i].estados.esta("queimadura"), "e apagou-se")
	igual(frio.vida, 5000, "quem não ardia, nada")
	confere(absf(f.mana - 24.0) < 1.6, "8 por pessoa: %.1f" % f.mana)
	await fechar()


func teste_apagar_tira_de_uma_vez_o_que_faltava_arder() -> void:
	await _so()
	var a := _gente(Vector3(0, 0, -3))
	a.por_estado("queimadura", 100, f)
	var falta := a.estados.resto_da_queima()
	confere(absf(falta - 30.0) < 0.1, "30%% do golpe: %.1f" % falta)
	p.apagar_todos(f.regra_de("apagar"), f)
	var dos_8 := roundi(p.meu.habilidade_em(null, 8.0, false, "fogo") * Estados.vezes("fogo", "cepo", "apagar"))
	confere(absi(5000 - a.vida - roundi(falta) - dos_8) <= 1, "o resto, mais 8: %d" % (5000 - a.vida))
	await fechar()


func teste_apagar_devolve_no_maximo_30() -> void:
	await _so()
	for i in 6:
		_gente(Vector3(i - 2.5, 0, -3)).por_estado("queimadura", 50, f)
	f.mana = 0.0
	p.apagar_todos(f.regra_de("apagar"), f)
	igual(roundi(f.mana), 30, "seis a arder")
	await fechar()


func teste_apagar_sem_ninguem_recusa_diz_porque_e_nao_gasta_nada() -> void:
	await _so()
	_gente(Vector3(0, 0, -3))
	var disse: Array[String] = []
	var ouve := func(_a: String, diz: String) -> void: disse.append(diz)
	Eventos.recusou_porque.connect(ouve)
	igual(f.pode_usar("apagar"), false, "botão apagado")
	f.pedir("apagar")
	await jogar(0.6)
	Eventos.recusou_porque.disconnect(ouve)
	igual([disse, f.recargas.has("apagar") and float(f.recargas["apagar"]) > 0.0], [["Ninguém arde"], false], "e a recarga fica inteira")
	await fechar()


func teste_apagar_em_corrente_guardar_e_no_escuro() -> void:
	await _so({"apagar": 1, "apagar_em_corrente": 1})
	var a := _gente(Vector3(0, 0, -3))
	var viz := _gente(Vector3(1.5, 0, -3))
	var longe := _gente(Vector3(-4, 0, -3))
	a.por_estado("queimadura", 100, f)
	p.apagar_todos(f.regra_de("apagar"), f)
	igual([a.estados.esta("queimadura"), viz.estados.esta("queimadura"), longe.estados.esta("queimadura")], [false, true, false], "passa ao vizinho a até 2,5 m")
	await fechar()
	await _so({"apagar": 1, "apagar_e_guardar": 1})
	a = _gente(Vector3(0, 0, -3))
	viz = _gente(Vector3(1.5, 0, -3))
	var antes := p.meu.golpe_em(a, 10.0, false)
	for c: Campones in [a, viz]:
		c.por_estado("queimadura", 100, f)
	f.mana = 0.0
	p.apagar_todos(f.regra_de("apagar"), f)
	igual([roundi(f.mana), p.meu.lumes], [0, 2], "sem mana; dois lumes")
	confere(absf(p.meu.golpe_em(a, 10.0, false) / float(antes) - 1.06) < 0.01, "+3% cada")
	await jogar(6.1)
	igual(p.meu.golpe_em(a, 10.0, false), antes, "por 6 s")
	await fechar()
	await _so({"apagar": 1, "apagar_no_escuro": 1})
	a = _gente(Vector3(0, 0, -3))
	a.por_estado("queimadura", 100, f)
	p.apagar_todos(f.regra_de("apagar"), f)
	confere(absf(a.estados.resta("atordoamento") - 1.5) < 0.03, "atordoado por 1,5 s")
	await fechar()


# --- passivas ---

func teste_lume_que_dura_tira_mais_e_quem_cai_acende_um() -> void:
	await _so({"vela_posta": 1, "lume_que_dura": 2})
	var a := _gente(Vector3(0, 0, -3))
	var viz := _gente(Vector3(1.5, 0, -3))
	a.por_estado("queimadura", 100, f)
	confere(absf(a.estados.resto_da_queima() - 37.2) < 0.2, "24%% mais: %.1f" % a.estados.resto_da_queima())
	a.apanhar(99999, f)
	confere(viz.estados.esta("queimadura"), "o vizinho a até 2 m arde")
	await fechar()


func teste_mao_no_lume_so_poupa_de_quem_arde() -> void:
	await _so({"vela_posta": 1, "mao_no_lume": 2})
	var a := _gente(Vector3(0, 0, -1.2))
	var perdeu: Array[int] = []
	for arde: bool in [false, true]:
		if arde:
			a.por_estado("queimadura", 10, f)
		f.vida = f.vida_maxima
		f._imune = 0.0
		f.escudo = 0.0
		f.apanhar(50, a)
		perdeu.append(f.vida_maxima - f.vida)
	confere(absf(perdeu[1] / float(perdeu[0]) - 0.88) < 0.03, "12%% menos: %s" % [perdeu])
	await fechar()


func teste_mais_de_duas_habilidades_de_ferir_demoram_mais() -> void:
	await _so({"sopro": 1, "vela_posta": 1})
	var h := p.heroi
	for caso: Array in [[["estilhaco", "estalar"], 1.0], [["estilhaco", "estalar", "sopro"], 1.3], [["estilhaco", "estalar", "sopro", "vela_posta"], 1.8]]:
		h.espacos.assign((caso[0] as Array) + ["", "", "", ""].slice(0, 4 - (caso[0] as Array).size()))
		igual(h.demora_a_mais("sopro" if "sopro" in caso[0] else "estalar"), caso[1], str(caso[0]))
	igual(snappedf(float(f.regra_de("estilhaco")["mana"]), 0.01), 31.25, "e com quatro a principal custa 25% mais")
	h.espacos.assign(["estilhaco", "estalar", "sopro", ""])
	igual(float(f.regra_de("estilhaco")["mana"]), 25.0, "com três, não")
	h.espacos.assign(["estilhaco", "estalar", "sopro", "vela_posta"])
	igual([h.demora_a_mais("cortejo"), roundi(float(f.regra_de("sopro")["recarga_s"]))], [1.0, 18], "quem não fere não espera mais")
	await fechar()


# --- o que se vê ---

## Defeito visto: o Apagar parecia a coroa do Tenebrário, um aro amarelo largo. Agora fecha-se para dentro e vira fumo claro.
func teste_o_apagar_fecha_se_em_fumo_claro_e_o_tenebrario_continua_a_abrir_em_lume() -> void:
	var e := ElementosAVista.new()
	add_child(e)
	var h := e.habilidades
	var onde: Array[Vector3] = [Vector3(3, 0, 0), Vector3(0, 0, -4)]
	Eventos.chamas_apagadas.emit(onde, Vector3.ZERO)
	var da := func(forma: float) -> Array: return h.pecas().filter(func(p: Array) -> bool: return p[2] == forma)
	var chama := INF
	var aro := INF
	var fumou := false
	for i in 8:
		h.passo(0.1)
		igual(da.call(TrevasAVista.FAGULHA).size() + da.call(TrevasAVista.COLUNA).size(), 0, "nem fagulha nem coluna de fogo")
		for p: Array in da.call(ElementosAVista.FOGO):
			confere((p[1] as Vector2).x <= chama, "a chama abriu")
		for p: Array in da.call(ElementosAVista.FOGO).slice(0, 1):
			chama = (p[1] as Vector2).x
		var no_chao: Array = da.call(TrevasAVista.ONDA)
		igual([no_chao.size(), no_chao[0][5]], [1, 0.0], "no chão, cinza e não lume")
		confere((no_chao[0][1] as Vector2).x < aro, "a cinza abriu")
		aro = (no_chao[0][1] as Vector2).x
		for p: Array in da.call(HabilidadesAVista.FUMO):
			fumou = true
			igual(p[5], 0.0, "fumo claro")
	confere(fumou and chama < 0.6 and da.call(ElementosAVista.FOGO).is_empty(), "a chama acabou em fumo")
	h.calar()
	var quem := Node3D.new()
	add_child(quem)
	Eventos.tenebrario_soprou.emit(quem, 3.0, false)
	h.passo(0.1)
	var antes: float = (da.call(TrevasAVista.ONDA)[0][1] as Vector2).x
	h.passo(0.1)
	var coroa: Array = da.call(TrevasAVista.ONDA)[0]
	confere((coroa[1] as Vector2).x > antes and coroa.size() == 5 and da.call(TrevasAVista.COLUNA).size() == 7, "o Tenebrário abre a coroa de lume, com sete chamas")
	h.calar()
	quem.queue_free()
	e.queue_free()
	await get_tree().process_frame
