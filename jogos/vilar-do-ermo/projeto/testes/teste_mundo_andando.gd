extends CasoDeTeste
## O mundo andando: exército no beco, casa que baixa, blocos a tempo, mancha, mapa e guardar.

const CENA := "res://cenas/mundo.tscn"

var mundo: Passeio


func _abrir() -> void:
	mundo = (load(CENA) as PackedScene).instantiate()
	add_child(mundo)
	await get_tree().physics_frame


func _fechar() -> void:
	mundo.queue_free()
	await get_tree().process_frame


## Anda pela guia até acabar ou estourar o tempo. Devolve o pior atraso do último lacaio, em metros.
func _andar(limite: float) -> float:
	var pior := 0.0
	var t := 0.0
	while not mundo.parado() and t < limite:
		await get_tree().physics_frame
		t += 1.0 / 60.0
		for l in mundo.lacaios:
			pior = maxf(pior, l.distancia(mundo.frade))
	confere(mundo.parado(), "não chegou em %.0f s (parou em %s)" % [limite, mundo.frade.position])
	return pior


func teste_exercito_de_7_passa_no_beco_de_2_4_m() -> void:
	await _abrir()
	var l := mundo.regiao.lugar("pedralva")
	var becos := l.ruas.filter(func(q: Dictionary) -> bool: return is_equal_approx(float(q["larg"]), 2.4))
	for b: Dictionary in becos.slice(0, 3):
		var pontos: PackedVector2Array = b["pontos"]
		var de := pontos[0]
		var ate := pontos[-1]
		mundo.por_em(de.x, -de.y)
		await esperar(2.6)  # os lacaios acabam de sair da terra
		mundo.guia = PackedVector3Array()
		for c in pontos:
			mundo.guia.append(Regiao.em3(c))
		var pior := await _andar(60.0)
		confere(pior < 9.0, "lacaio ficou %.1f m para trás no beco" % pior)
		await esperar(2.5)
		igual(mundo.lacaios_perto(), 7, "lacaios junto dele no fim do beco")
		confere(Vector2(mundo.frade.position.x, mundo.frade.position.z).distance_to(ate) < 3.0, "ele não chegou ao fim do beco")
		# meia-volta: o exército tem de abrir caminho sem ninguém ficar preso
		mundo.guia = PackedVector3Array()
		for i in pontos.size():
			mundo.guia.append(Regiao.em3(pontos[pontos.size() - 1 - i]))
		await _andar(60.0)
		await esperar(3.0)
		igual(mundo.lacaios_perto(), 7, "lacaios junto dele na volta do beco")
	await _fechar()


func teste_ninguem_atravessa_parede() -> void:
	await _abrir()
	mundo.ir_para_quarteirao("pedralva", 0)
	mundo.andar_ate("vilar_do_ermo")
	var dentro := 0
	for i in 60 * 25:
		await get_tree().physics_frame
		for l: Lutador in [mundo.frade] + mundo.lacaios:
			dentro += int(not mundo.terreno.livre(l.position, 0.2))
	igual(dentro, 0, "passos dentro de parede")
	await _fechar()


func teste_lacaio_e_campones_rodeiam_a_casa() -> void:
	await _abrir()
	var casa: Dictionary = mundo.regiao.lugar("casal_do_souto").casas[0]
	var meia: Vector2 = casa["meia"]
	var tras := Regiao.em3(Planta.para_fora(casa, Vector2(0, -meia.y - 1.5)))
	var frente := Regiao.em3(Planta.para_fora(casa, Vector2(0, meia.y + 1.5)))
	for quem: String in ["lacaio", "campones"]:
		var p := tras
		var t := 0.0
		while p.distance_to(frente) > 0.4 and t < 20.0:
			var d := mundo.terreno.rumo(p, frente) - p
			p = mundo.terreno.limitar(p, p + d.normalized() * 3.0 / 60.0, 0.3)
			t += 1.0 / 60.0
		confere(t < 12.0, "%s não rodeou a casa (%.1f s)" % [quem, t])
	await _fechar()


func teste_casa_na_frente_baixa_em_0_2_s_e_volta() -> void:
	await _abrir()
	var casa: Dictionary = {}
	for c in mundo.regiao.lugar("casal_do_souto").casas:  # atrás dela, para quem olha da câmera
		var de := (c["c"] as Vector2) - Vector2(1, 1).normalized() * ((c["meia"] as Vector2).length() + 0.8)
		if mundo.terreno.livre(Regiao.em3(de), 0.5):
			casa = c
			mundo.por_em(de.x, -de.y)
			break
	await esperar(0.32)
	confere(mundo.blocos.baixada(casa) > 0.99, "a casa não baixou em 0,3 s (%.2f)" % mundo.blocos.baixada(casa))
	mundo.por_em(180, 25)
	await esperar(0.7)
	igual(mundo.blocos.baixada(casa), 0.0, "casa depois que ele saiu de trás")
	await _fechar()


func teste_do_mosteiro_aos_tres_lugares_sem_buraco_no_cenario() -> void:
	await _abrir()
	for id: String in ["casal_do_souto", "pedralva", "vilar_do_ermo"]:
		mundo.andar_ate(id)
		await _andar(150.0)
		igual(mundo.onde_estou(), id, "lugar")
	igual(mundo.buracos_vistos(), 0, "vezes em que faltou cenário perto dele")
	igual(mundo.lacaios_perto(), 7, "lacaios no fim da volta")
	confere(mundo.blocos.quantos() < 40, "%d blocos em cena" % mundo.blocos.quantos())
	await _fechar()


func teste_quarteirao_tomado_muda_chao_e_janela_so_dele() -> void:
	await _abrir()
	var l := mundo.regiao.lugar("pedralva")
	var e := mundo.estado_mundo
	mundo.corromper("pedralva", 1)
	await esperar(6.0)
	confere(not mundo.corrupcao.crescendo(), "a mancha não parou de crescer")
	for casa in l.casas:
		var dele: bool = casa["q"] == 1
		igual(mundo.corrupcao.janelas_mortas(casa["c"]), dele, "janela da casa %d (quarteirão %d)" % [casa["id"], casa["q"]])
		if dele:
			confere(mundo.corrupcao.quanto(casa["c"]) > 0.7, "chão da casa %d só tem %.2f" % [casa["id"], mundo.corrupcao.quanto(casa["c"])])
	igual(e.faltam("pedralva"), 3, "quarteirões que faltam")
	confere(not e.corromper("pedralva", 1), "tomou duas vezes o mesmo quarteirão")
	igual(mundo.ceu_agora(), 0, "céu com um quarteirão só")
	await _fechar()


func teste_tomar_os_tres_muda_o_ceu_e_a_forca_sempre_sobe() -> void:
	await _abrir()
	var e := mundo.estado_mundo
	var ceu: Array = []
	var forcas: Array = []
	igual([e.aviso("casal_do_souto"), e.aviso("vilar_do_ermo"), e.aviso("pedralva")], ["fácil", "justo", "perigoso"], "avisos no começo")
	e.arrancados = 4
	igual(e.aviso("pedralva"), "muito perigoso", "aviso quando a força passa do teto")
	e.arrancados = 0
	for id: String in ["casal_do_souto", "vilar_do_ermo", "pedralva"]:
		forcas.append(e.forca(id))
		e.tomar(id)
		ceu.append(mundo.ceu_agora())
	igual(forcas, [0, 2, 4], "forças na ordem casal, Vilar, Pedralva")
	igual(ceu, [1, 2, 3], "passos do céu")
	igual(e.corrupcao_do_mundo(), 1.0, "corrupção do mundo")
	await _fechar()


func teste_local_avisa_ao_ver_entrar_e_usar() -> void:
	await _abrir()
	var ouvido: Array = []
	var e := mundo.estado_mundo
	e.local_descoberto.connect(func(l: Dictionary) -> void: ouvido.append("viu " + l["id"]))
	e.entrou_no_local.connect(func(l: Dictionary) -> void: ouvido.append("entrou " + l["id"]))
	e.usou_no_local.connect(func(l: Dictionary, p: String, _o: Vector2) -> void: ouvido.append("usou %s em %s" % [p, l["id"]]))
	e.saiu_do_local.connect(func(l: Dictionary) -> void: ouvido.append("saiu " + l["id"]))
	var c: Vector2 = mundo.regiao.locais.lista[0]["c"]
	mundo.por_em(c.x, -c.y - 25.0)
	await esperar(0.2)
	mundo.ir_para_local("covas_dos_rocadores")
	await esperar(0.2)
	confere(e.usar(mundo.frade.position), "não havia o que usar nas covas")
	mundo.por_em(180, 25)
	await esperar(0.2)
	igual(ouvido, ["viu covas_dos_rocadores", "entrou covas_dos_rocadores", "usou usar em covas_dos_rocadores", "saiu covas_dos_rocadores"], "sinais")
	await _fechar()


func teste_guardar_e_abrir_de_novo() -> void:
	await _abrir()
	mundo.corromper("pedralva", 2)
	mundo.tomar("casal_do_souto")
	mundo.blocos.abrir_tranqueira("pedralva_t1")
	mundo.ir_para_local("anta_da_moura")
	await esperar(0.3)
	var salvo: Dictionary = JSON.parse_string(JSON.stringify(mundo.estado_mundo.to_dict()))
	await _fechar()
	await _abrir()
	mundo.estado_mundo.from_dict(salvo)
	igual(mundo.faltam("pedralva"), 3, "quarteirões de Pedralva")
	confere(mundo.estado_mundo.tomado("casal_do_souto"), "o casal voltou a ser de outro")
	confere(mundo.corrupcao.quanto(mundo.regiao.lugar("casal_do_souto").centro) > 0.95, "a mancha do casal não voltou")
	igual(mundo.estado_mundo.visitas["anta_da_moura"], EstadoDoMundo.Visita.VISITADO, "visita à anta")
	confere(not mundo.terreno.fechadas.has("pedralva_t1"), "a tranqueira voltou a fechar")
	confere(not mundo.estado_mundo.na_nevoa(Vector2(292, -212)), "a névoa voltou")
	await _fechar()


## O que travou o piloto em Pedralva: o rumo lembrado de um lado da quina mandava voltar, e o do outro mandava vir.
func teste_na_quina_de_uma_casa_o_rumo_de_um_nao_prende_o_outro() -> void:
	var j := Jornada.nova({"regiao": Regiao.criar(), "semente": 1, "cenario": false})
	add_child(j)
	var t := j.terreno as TerrenoMundo
	for id: String in t.fechadas.keys():
		if not id.begins_with("pedralva"):
			t.abrir(id)
	var alvo := Vector3(117.817, 0, -162.7857)
	t.rumo(Vector3(131.1, 0, -178.45), alvo)  # alguém passou antes, encostado à casa
	for de: Vector3 in [Vector3(130.5, 0, -179.1), Vector3(130.3, 0, -178.8), Vector3(130.7, 0, -179.0)]:
		var q := de
		for i in 60:
			q = t.limitar(q, q + (t.rumo(q, alvo) - q).normalized() * 0.1, 0.35)
		confere(q.distance_to(de) > 3.0, "de %s ficou preso em %s" % [de, q])
	j.queue_free()
	await get_tree().process_frame
