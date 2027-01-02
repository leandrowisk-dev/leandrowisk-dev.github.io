extends CasoDeJornada
## Mede uma masmorra inteira com o piloto, da porta ao fim: tempo e quedas por sala, experiência e quem fica preso.
## godot --headless --path projeto --fixed-fps 60 res://testes/medir_masmorra.tscn -- [--sementes=0-1] [--arvores=manda,...] [--nivel=10] [--dificuldade=normal]
##   [--masmorra=adegas] [--foge_da_pipa=1] (o piloto não usa as pipas contra o chefe; 2 = e, se uma o apanhar por acaso, não o abre) [--so_sala=3] (só esta, a contar de 1) [--arma=varinha] (o tipo ou a família da arma, das da classe que joga) [--currais=0,2] (os dois que abre nos Três Currais) [--foge_do_fogo=1] (não pega fogo ao monte da Caseira)
##   [--cedo=4] (nas Costas, acende a fila com tantos ou menos ainda de pé; -1 = só quando não há ninguém)
##   [--comportas=0,2,1] (a ordem por que gira as Três Comportas) [--foge_da_roda=1] (não procura o seco nem usa a água contra o chefe: luta onde estiver; 2 = e quem atola por acaso não fica exposto)
##   [--ordem=0-5] [--espelho=1] [--listas=0-31] [--regras=pressa,pedra_solta|sorteio] (sem nada: à sorte, e sem regra)
##   [--muda=regra.regras_da_vez.tormento_2=1,adegas.regra.em_cena.tormento_2=28] (experimenta um número de masmorras.json sem mexer no arquivo)
##   [--poder=40] (sem nada: o meio do que cai nessa dificuldade, 30 / 35 / 40 / 45 do Normal ao Tormento 3; com 30 nos Tormentos mede-se um herói mal vestido) [--com_poder=3] [--teto=40] [--conquistas=3] [--ate=1200] [--so_golpe=1] (sem lacaios, corpos nem habilidades: a classe de prova; 2 = com as habilidades)

const PILOTO := preload("res://testes/piloto.gd")


func _ready() -> void:
	var op := {"sementes": "0-1", "arvores": ",".join(ArvoreDePiloto.todas().keys()), "teto": "40", "nivel": "10", "dificuldade": "normal", "poder": "", "com_poder": "3", "conquistas": "3", "ate": "1200", "vagar": "1", "so_golpe": "", "ordem": "", "espelho": "", "listas": "", "regras": "", "masmorra": "galeria", "foge_da_pipa": "", "so_sala": "", "arma": "", "currais": "", "foge_do_fogo": "", "cedo": "4", "comportas": "", "foge_da_roda": ""}
	for arg in OS.get_cmdline_user_args():
		var par := arg.trim_prefix("--").split("=")
		if par.size() == 2:
			op[par[0]] = par[1]
		elif par[0] == "muda":
			_mudar(arg.trim_prefix("--muda="))
	if op["poder"] == "":
		op["poder"] = str(Dificuldade.teto_do_poder(op["dificuldade"]) - (5 if Dificuldade.e_tormento(op["dificuldade"]) else 0))
	if op["arma"] != "" and _familia(op["arma"]) == "":  # antes de abrir o jogo: uma peça sem dados dá um erro por quadro, e enche o disco
		push_error("--arma=%s não existe nesta classe: um tipo ou uma família de %s" % [op["arma"], Itens.familias("arma").keys()])
		get_tree().quit(1)
		return
	Ator.so_regras = true
	var faixa: PackedStringArray = op["sementes"].split("-")
	for a: String in op["arvores"].split(","):
		for s in range(int(faixa[0]), int(faixa[1]) + 1):
			print("MASMORRA ", JSON.stringify(await _partida(a, s, op)))
	get_tree().quit()


## A família da arma pedida, pelo id dela ou pelo tipo de golpe (pa, varinha...): a primeira deste tipo. "" = a classe não a tem.
func _familia(qual: String) -> String:
	var todas := Itens.familias("arma")
	if todas.has(qual):
		return qual
	for id: String in todas:
		if todas[id] is Dictionary and todas[id].get("tipo", "") == qual:
			return id
	return ""


func _mudar(o_que: String) -> void:
	for m in RegEx.create_from_string(",(?=[a-z_]+\\.)").sub(o_que, ";", true).split(";"):  # o valor pode ser uma lista
		var campos := m.get_slice("=", 0).split(".")
		var em: Variant = Dados.tabela("masmorras")
		for c in campos.slice(0, -1):
			em = em[int(c)] if em is Array else em[c]
		em[campos[-1]] = JSON.parse_string(m.get_slice("=", 1))


func _partida(a: String, s: int, op: Dictionary) -> Dictionary:
	await _abrir({"semente": s})
	await vale_todo(int(op["nivel"]), ArvoreDePiloto.todas()[a], int(op["poder"]), int(op["com_poder"]))
	if op["arma"] != "":
		j.heroi.equipado["arma"] = Itens.de_raridade(j.sorte, "arma", int(op["poder"]), "raro", _familia(op["arma"]))
		j.heroi.mudou.emit()
	j.heroi.ondas["degrau_aberto"] = Dificuldade.pede(op["dificuldade"]) + 1  # sem isto o Tormento não se liga, e media-se o Normal
	j.trocar_dificuldade(op["dificuldade"])
	j.horda.ritmo.por_teto(int(op["teto"]))
	var piloto := PILOTO.new()
	piloto.preparar(j, "misturar" if op["so_golpe"] != "1" else "colher", s, 0.65, float(op["vagar"]))
	add_child(piloto)
	var m := j.atividades.masmorra
	piloto.currais = Array((op["currais"] as String).split(",", false)).map(func(q: String) -> int: return int(q))
	piloto.usa_fogo = op["foge_do_fogo"] == ""
	piloto.abre_cedo = int(op["cedo"])
	piloto.comportas = Array((op["comportas"] as String).split(",", false)).map(func(q: String) -> int: return int(q))
	piloto.usa_agua = op["foge_da_roda"] == ""
	if op["foge_da_roda"] == "2":
		Dados.tabela("masmorras")["cisterna"]["agua"]["atola"]["expoe_vezes"] = 1.0
	(Dados.tabela("masmorras")[op["masmorra"]] as Dictionary).erase("escondida")
	m.escolher(op["masmorra"])
	m.forca_de_prova = int(op["conquistas"]) + 1
	piloto.usa_pipas = op["foge_da_pipa"] == ""
	if op["foge_da_pipa"] == "2":
		m.dela()["pipa"]["abre"]["expoe_vezes"] = 1
	var conta := {"xp": 0, "preso": 0.0, "pico": 0, "como": "", "chefe_s": 0.0, "pipas": [0, 0, 0, 0], "fogo": [0, 0, 0, 0, 0, 0], "chaves_s": [], "descobertos": 0, "paredes": [], "derrubou": [], "pior": [100, 100, 100, 100, 100]}
	var ganhou := func(q: int, _o: Vector3) -> void: conta["xp"] += q
	var acabou := func(como: String) -> void: conta["como"] = como
	Eventos.xp_ganha.connect(ganhou)
	Eventos.masmorra_acabou.connect(acabou)
	if op["so_golpe"] != "":
		for l in j.lacaios.duplicate():
			j.lacaios.erase(l)
			l.queue_free()
	if op["regras"] == "sorteio":  # como no jogo: semente 0 é a primeira visita, sem regra; as outras já venceram
		j.heroi.masmorras["vitorias"][m.qual] = s
	m.cavar()
	for campo: String in ["ordem", "listas"]:
		if op[campo] != "":
			m.partida()[campo] = int(op[campo])
	if op["espelho"] != "":
		m.partida()["espelho"] = op["espelho"] == "1"
	if op["regras"] != "sorteio":
		m.partida()["regras"] = Array((op["regras"] as String).split(",", false))
	conta.merge({"como_e": [m.partida()["ordem"], m.partida()["espelho"], m.partida()["listas"]], "regras": m.partida()["regras"], "na_parede": 0})
	conta["largou"] = 0  # às três quedas na mesma sala o jogo oferece seguir sem a regra: com o sorteio, o piloto aceita
	var larga := func() -> void:
		conta["largou"] = m.sala + 1
		m.largar_a_regra.call_deferred()
	if op["regras"] == "sorteio":
		Eventos.masmorra_oferece.connect(larga)
	if op["so_sala"] != "":
		m.partida()["sala"] = int(op["so_sala"]) - 1
	var primeira := int(m.partida()["sala"])
	j._masmorra_pedida = m.qual
	j._entrar_na_masmorra()
	var t := 0.0
	var parados := {}
	while m.andando() and t < float(op["ate"]) and (op["so_sala"] == "" or m.sala == primeira):
		await get_tree().physics_frame
		t += 1.0 / 60.0
		if m.quedas_por_sala.reduce(func(a: int, b: int) -> int: return a + b, 0) > conta["derrubou"].size():
			var elites := j.camponeses.filter(func(c: Campones) -> bool: return c.vivo() and c.ficha.get("elite", false)).size()
			conta["derrubou"].append([m.sala + 1, (j.frade as Frade).ultimo_agressor, elites])  # a sala, quem deu o último golpe, e as elites de pé
		if op["so_golpe"] != "":
			for c in j.corpos.duplicate():
				c.afundar(0.05)
		if m.agora is SalaDaForja and m.fase == Masmorra.Fase.SALA and (m.agora as SalaDaForja).chefe():
			conta["chefe_s"] += 1.0 / 60.0
			conta["descobertos"] = (m.agora as SalaDaForja).acertos
			if m.agora is SalaDaCisterna:  # quanto a dupla perdeu, quanto foi a mais por atolarem, quantas vezes atolaram, e quantas ele mandou a água
				var sc := m.agora as SalaDaCisterna
				conta["atolar"] = [roundi(sc.tirado), roundi(sc.a_mais), sc.agua.atolados, sc.mandadas, int(sc.chefe().vida_maxima), sc.agua.pela_roda]
			if m.agora is SalaDaCaseira:
				conta["chamados"] = [(m.agora as SalaDaCaseira).chamados, (m.agora as SalaDaCaseira).calados]
		if m.andando() and m.agora is SalaDasChaves:
			conta["chaves_s"] = (m.agora as SalaDasChaves).duraram.map(func(x: float) -> int: return roundi(x))
		if m.andando() and m.agora and m.agora.pipas:  # soltas que saíram, paradas que ele empurrou, a quantos acertaram, e nele
			var pp := m.agora.pipas
			if pp.get_instance_id() != int(conta.get("_pp", 0)):
				conta["_pp"] = pp.get_instance_id()
				conta["_ja"] = (conta["pipas"] as Array).duplicate()
			conta["pipas"] = [conta["_ja"][0] + pp.soltas, conta["_ja"][1] + pp.empurradas, conta["_ja"][2] + pp.acertos, conta["_ja"][3] + pp.nele]
		if m.andando() and m.agora and m.agora.fardos:  # filas que ele acendeu, que se acenderam sozinhas, toques nele, nos lacaios, nos outros, e quantos caíram ali
			var ff := m.agora.fardos
			if ff.get_instance_id() != int(conta.get("_ff", 0)):
				conta["_ff"] = ff.get_instance_id()
				conta["_fogo"] = (conta["fogo"] as Array).duplicate()
			var de_agora := [ff.acesas, ff.sozinhas, ff.nele, ff.nos_lacaios, ff.nos_outros, ff.caidos]
			for i in de_agora.size():
				conta["fogo"][i] = int(conta["_fogo"][i]) + int(de_agora[i])
		if m.andando() and m.agora and m.agora.agua:  # por sala: rodas que ele girou, vezes que a água mudou sozinha, segundos de gente dentro dela
			conta.get_or_add("agua", {})[m.galeria.salas[m.sala]["id"]] = [m.agora.agua.giradas, m.agora.agua.sozinhas, roundi(m.agora.agua.dentro_s)]
		if m.andando():
			conta["pior"][m.sala] = mini(conta["pior"][m.sala], roundi(100.0 * maxi(j.frade.vida, 0) / j.frade.vida_maxima))
		conta["pico"] = maxi(conta["pico"], j.camponeses.size())
		for c in j.camponeses:
			if c.vivo() and not j.terreno.livre(c.position, 0.1):
				conta["na_parede"] += 1
				var aonde: Array = [c.tipo, Campones.Estado.keys()[c.estado], m.sala + 1, snappedf(c.position.x - m.centro.x, 0.1), snappedf(c.position.z - m.centro.z, 0.1)]
				if int(conta["na_parede"]) % 20 == 1 and conta["paredes"].size() < 12:
					conta["paredes"].append(aonde)
			if not c.na_luta() or c.estado in [Campones.Estado.CERCA, Campones.Estado.GUARDA] and c.distancia(j.frade) < 13.0 or c.golpeando() or c.estados.parado():
				parados.erase(c)
				continue
			var p: Array = parados.get(c, [c.position, 0.0])
			p = [p[0], p[1] + 1.0 / 60.0] if c.position.distance_to(p[0]) < 0.6 else [c.position, 0.0]
			parados[c] = p
			if p[1] > float(conta["preso"]):
				conta["preso"] = snappedf(p[1], 0.1)
				conta["onde"] = [c.tipo, Campones.Estado.keys()[c.estado], m.sala + 1, snappedf(c.position.x - m.centro.x, 0.1), snappedf(c.position.z - m.centro.z, 0.1)]
	Eventos.xp_ganha.disconnect(ganhou)
	if op["regras"] == "sorteio":
		Eventos.masmorra_oferece.disconnect(larga)
	Eventos.masmorra_acabou.disconnect(acabou)
	conta.erase("_pp")
	conta.erase("_ja")
	conta.erase("_ff")
	conta.erase("_fogo")
	conta.merge({"arvore": a, "s": s, "t": roundi(t), "dif": j.dificuldade, "salas_s": m.tempos.map(func(x: float) -> int: return roundi(x)), "quedas": m.quedas_por_sala, "sala": m.sala + 1, "frase": m.frase(), "quem": (j.frade as Frade).ultimo_agressor, "goles": piloto.contagem["goles"], "nivel": j.heroi.nivel})
	piloto.queue_free()
	await _fechar()
	return conta
