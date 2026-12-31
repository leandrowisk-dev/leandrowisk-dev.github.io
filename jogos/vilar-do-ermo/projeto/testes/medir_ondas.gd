extends CasoDeJornada
## Mede uma partida de Ondas com o piloto: quedas por onda, Almas, experiência, tempo e quem fica preso.
## godot --headless --path projeto --fixed-fps 60 res://testes/medir_ondas.tscn -- [--sementes=0-3] [--arvores=manda,...] [--teto=40]
##   [--ofertas=almas|ajuda|acaso] [--nivel=10] [--poder=30] [--com_poder=3] [--vagar=1] [--degrau=1] [--subir=5] [--chefe=caseira] [--so_chefe=1] [--dano=0.6] [--arma=varinha_de_osso] [--suprema=ossario_aberto]

const PILOTO := preload("res://testes/piloto.gd")


func _ready() -> void:
	var op := {"sementes": "0-1", "arvores": ",".join(ArvoreDePiloto.todas().keys()), "teto": "40", "ofertas": "acaso", "nivel": "10", "poder": "30", "com_poder": "3", "degrau": "1", "chefe": "", "so_chefe": "", "subir": "1", "vagar": "1", "forca": "", "pocoes": "", "dano": "", "arma": "", "suprema": ""}
	for arg in OS.get_cmdline_user_args():
		var par := arg.trim_prefix("--").split("=")
		if par.size() == 2:
			op[par[0]] = par[1]
	Ator.so_regras = true
	for par: Array in [["forca", "forca"], ["pocoes", "fim_de_onda_pocoes"]]:
		if op[par[0]] != "":
			Dados.tabela("ondas")[par[1]] = int(op[par[0]])
	if op["dano"] != "":
		Dados.tabela("ondas")["dano_deles"] = float(op["dano"])
	if op["chefe"] != "":
		Dados.tabela("ondas")["chefe"]["quem"] = [op["chefe"]]
	var comeca: String = op["degrau"]
	var faixa: PackedStringArray = op["sementes"].split("-")
	for a: String in op["arvores"].split(","):
		for s in range(int(faixa[0]), int(faixa[1]) + 1):
			op["degrau"] = comeca
			for vez in int(op["subir"]):  # a escada: cada vitória joga a seguir o mais alto que abriu
				var conta := await _partida(a, s + vez * 100, op)
				print("ONDAS ", JSON.stringify(conta))
				op["degrau"] = str(conta["aberto"])
	get_tree().quit()


func _partida(a: String, s: int, op: Dictionary) -> Dictionary:
	await _abrir({"semente": s})
	var arvore: Dictionary = ArvoreDePiloto.todas()[a]
	if op["suprema"] == "ossario_aberto":  # os pontos do Ofício passam para a Besta
		arvore["ordem"] = (arvore["ordem"] as Array).filter(func(id: String) -> bool: return not id.begins_with("trevas_")).map(func(id: String) -> String: return id.replace("oficio_de_trevas", "ossario_aberto"))
		arvore["ordem"].append_array(["besta_larga", "besta_dura", "besta_que_desaba"])
	await vale_todo(int(op["nivel"]), arvore, int(op["poder"]), int(op["com_poder"]))
	if op["arma"] != "":
		j.heroi.equipado["arma"]["familia"] = op["arma"]
		j.heroi.equipado["arma"]["fixa"] = Itens.feita("arma", int(j.heroi.equipado["arma"]["poder"]), op["arma"])["fixa"]
		j.aplicar_heroi()
	j.horda.ritmo.por_teto(int(op["teto"]))
	var piloto := PILOTO.new()
	piloto.preparar(j, "misturar", s, 0.65, float(op["vagar"]))
	add_child(piloto)
	var o := j.atividades.ondas
	var conta := {"xp": 0, "preso": 0.0, "pico": 0, "almas_por_onda": [], "chefe_s": 0.0, "vida_do_chefe": [], "parados": []}
	var ganhou := func(q: int, _o: Vector3) -> void: conta["xp"] += q
	Eventos.xp_ganha.connect(ganhou)
	var dores := {}  # quem lhe bateu: [vezes, soma, o maior]
	var doeu := func(q: int) -> void:
		var d: Array = dores.get_or_add((j.frade as Frade).ultimo_agressor, [0, 0, 0])
		d[0] += 1
		d[1] += q
		d[2] = maxi(d[2], q)
	Eventos.venancio_ferido.connect(doeu)
	var acabou := func(como: String) -> void: conta["como"] = como
	Eventos.ondas_acabaram.connect(acabou)
	j.heroi.ondas["degrau_aberto"] = int(op["degrau"])
	o.pedir_degrau()
	j._comecar_ondas()
	if op["so_chefe"] != "":  # sem as cinco ondas
		o._dispersar()
		o.onda = o.quantas()
		o._nova_onda()
	var parados := {}
	var acaso := RandomNumberGenerator.new()
	acaso.seed = s * 101 + 7
	var t := 0.0
	var tempos: Array = []
	var onda := 0
	var antes := 0
	while o.andando() and t < 600.0:
		await get_tree().physics_frame
		t += 1.0 / 60.0
		if o.onda != onda:
			conta["almas_por_onda"].append(o.ganhas - antes)
			antes = o.ganhas
			onda = o.onda
			tempos.append(roundi(t))
		if o.fase == Ondas.Fase.CHEFE:
			if fmod(float(conta["chefe_s"]), 10.0) < 0.015:  # a vida dele, ou deles, de 10 em 10 s, e a que distância está
				conta["vida_do_chefe"].append(j.camponeses.filter(func(c: Campones) -> bool: return c.tipo in o._chefes).map(func(c: Campones) -> Array: return [c.tipo, c.vida, roundi(c.distancia(j.frade))]))
			conta["chefe_s"] = snappedf(float(conta["chefe_s"]) + 1.0 / 60.0, 0.01)
		conta["pico"] = maxi(conta["pico"], j.camponeses.size())
		if o.fase == Ondas.Fase.ESCOLHA:
			var quer := o.na_mesa.find_custom(func(q: String) -> bool: return o.regra()["ofertas"][q]["tipo"] == op["ofertas"])
			o.escolher(maxi(quer, 0) if op["ofertas"] != "acaso" else acaso.randi() % o.na_mesa.size())
		for c in j.camponeses:
			if not c.na_luta() or c.estado in [Campones.Estado.CERCA, Campones.Estado.GUARDA] and c.distancia(j.frade) < (13.0 if c.tipo == "vara" else 9.0) or c.golpeando() or c.estados.parado():
				parados.erase(c)
				continue
			var p: Array = parados.get(c, [c.position, 0.0])
			p = [p[0], p[1] + 1.0 / 60.0] if c.position.distance_to(p[0]) < 0.6 else [c.position, 0.0]
			parados[c] = p
			if p[1] > 4.0 and p[1] - 1.0 / 60.0 <= 4.0:
				conta["parados"].append([roundi(t), c.tipo, Campones.Estado.keys()[c.estado], "ele", snappedf(c.distancia(j.frade), 0.1), "de", snappedf(c.position.x - o.centro.x, 0.1), snappedf(c.position.z - o.centro.z, 0.1),
					"alvo", snappedf(c.distancia(j.vez.alvo_de(c)), 0.1) if j.vez.alvo_de(c) else -1.0, "anda", snappedf(c.velocidade, 0.1), "vagar", snappedf(c._vagar, 0.01), "acao", c.ator.acao, "poderes", c.poderes, "palicadas", (c.terreno as TerrenoMundo).estacas.values().map(func(m: Dictionary) -> float: return snappedf(c.position.distance_to(m["pontos"][1]), 0.1)), "ate_o_centro", c.terreno.em_reta(c.position, j.frade.position)])
			if p[1] > float(conta["preso"]):
				conta["preso"] = snappedf(p[1], 0.1)
				conta["onde"] = [c.tipo, Campones.Estado.keys()[c.estado], snappedf(c.position.x - o.centro.x, 0.1), snappedf(c.position.z - o.centro.z, 0.1)]
	conta["almas_por_onda"].append(o.ganhas - antes)
	conta["almas_por_onda"].pop_front()
	Eventos.xp_ganha.disconnect(ganhou)
	Eventos.venancio_ferido.disconnect(doeu)
	Eventos.ondas_acabaram.disconnect(acabou)
	conta["dores"] = dores
	conta["vida_maxima"] = j.frade.vida_maxima
	conta.merge({"arma": j.heroi.equipado["arma"]["familia"], "suprema": j.heroi.ultimate(), "arvore": a, "s": s, "venceu": o.venceu(), "degrau": o.degrau, "aberto": o.degrau_aberto(), "chefe": j.heroi.ondas["ultimo_chefe"], "onda": o.onda, "quedas": o.quedas_por_onda, "ganhas": o.ganhas, "t": roundi(t), "comeca": tempos, "ofertas": o.ofertas, "vida": j.frade.vida, "quem": (j.frade as Frade).ultimo_agressor, "goles": piloto.contagem["goles"], "nivel": j.heroi.nivel})
	piloto.queue_free()
	await _fechar()
	return conta
