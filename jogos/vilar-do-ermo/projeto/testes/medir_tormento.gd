extends CasoDeJornada
## Mede o campo do vale tomado numa dificuldade: quedas, experiência por minuto, peças e Lendárias, quantas vezes ele cai e que parte
## do dano é dos lacaios. godot --headless --path projeto --fixed-fps 60 res://testes/medir_tormento.tscn --
##   --dificuldade=tormento_1 [--nivel=14] [--poder=35] [--minutos=20] [--arvores=manda,estoura,queima,aguenta] [--sementes=0-0] [--dano=1.7] [--atacam=1] [--teto=55] [--gente=1] [--vivos=40]
##   --carreira=30 [--horas=1] [--nivel=10] [--degrau=1] [--campo=5] [--pecas=35] [--caiu=0.5]: um herói só, das Ondas ao campo e outra vez, até esse nível. O Tormento é sempre o maior aberto.

const PILOTO := preload("res://testes/piloto_campo.gd")
const DEGRAUS := {"tormento_1": 4, "tormento_2": 7, "tormento_3": 11}


func _ready() -> void:
	var op := {"dificuldade": "normal", "nivel": "", "poder": "", "minutos": "20", "arvores": ",".join(ArvoreDePiloto.todas().keys()), "sementes": "0-0", "lendarias": "0", "dano": "", "atacam": "", "teto": "", "vivos": "40", "gente": "", "carreira": "", "campo": "5", "degrau": "1", "horas": "8", "pecas": "", "caiu": ""}
	for arg in OS.get_cmdline_user_args():
		var par := arg.trim_prefix("--").split("=")
		if par.size() == 2:
			op[par[0]] = par[1]
	Ator.so_regras = true
	if op["dano"] != "":
		Dados.tabela("dificuldade")["niveis"][op["dificuldade"]]["dano_deles"] = float(op["dano"])
	for par: Array in [["atacam", "atacantes_a_mais"], ["teto", "teto_do_golpe_pct"]]:
		if op[par[0]] != "":
			Dados.tabela("dificuldade")["niveis"][op["dificuldade"]][par[1]] = int(op[par[0]])
	if op["gente"] != "":
		for t in Dificuldade.tormentos():
			Dados.tabela("dificuldade")["niveis"][t]["gente_no_campo"] = float(op["gente"])
	if op["pecas"] != "":
		Dados.tabela("ondas")["baus"]["pecas"]["almas"] = int(op["pecas"])
	if op["caiu"] != "":
		Dados.tabela("ondas")["caiu_parte"] = float(op["caiu"])
	var m := Dificuldade.de(op["dificuldade"])
	if op["nivel"] == "":
		op["nivel"] = str(int(m.get("nivel_previsto", 10)))
	if op["poder"] == "":  # o meio do que cai ali
		op["poder"] = str(Dificuldade.teto_do_poder(op["dificuldade"]) - (5 if m.has("pede") else 0))
	var faixa: PackedStringArray = op["sementes"].split("-")
	for a: String in op["arvores"].split(","):
		for s in range(int(faixa[0]), int(faixa[1]) + 1):
			if op["carreira"] != "":
				print("CARREIRA ", JSON.stringify(await _carreira(a, s, op)))
			else:
				print("CAMPO ", JSON.stringify(await _passeio(a, s, op)))
	get_tree().quit()


func _passeio(a: String, s: int, op: Dictionary) -> Dictionary:
	await _abrir({"semente": s})
	j.horda.ritmo.por_teto(int(op["vivos"]))
	var h := j.heroi
	h.ondas["degrau_aberto"] = int(DEGRAUS.get(op["dificuldade"], 1))
	await vale_todo(int(op["nivel"]), ArvoreDePiloto.todas()[a], int(op["poder"]), int(op["lendarias"]))
	j.trocar_dificuldade(op["dificuldade"])
	var c := {"arvore": a, "s": s, "dif": j.dificuldade, "xp": 0, "mortes": 0, "quem": [], "caiu_peca": 0, "raras": 0, "lendarias": 0, "dano": {}, "nivel": h.nivel, "luta_s": 0.0, "quedas": 0, "levou_pct": 0.0, "pior_pct": 0, "baixo_s": 0.0}
	var ganhou := func(q: int, _o: Vector3) -> void: c["xp"] += q
	var morreu := func(q: String) -> void:
		c["mortes"] += 1
		c["quem"].append([q, roundi(j.tempo)])
	var caiu := func(i: Dictionary, _o: Vector3) -> void:
		c["caiu_peca"] += 1
		c["raras"] += int(i["raridade"] == "raro")
		c["lendarias"] += int(i["raridade"] == "lendario")
	var bateu := func(quem: Node3D, alvo: Node3D, d: int) -> void:
		if alvo is Campones:
			var de := "lacaios" if quem is Lacaio and not j.estourando else "ele"
			c["dano"][de] = int(c["dano"].get(de, 0)) + d
	var doeu := func(q: int) -> void:
		var pct := 100.0 * q / j.frade.vida_maxima
		c["levou_pct"] += pct
		c["pior_pct"] = maxi(c["pior_pct"], roundi(pct))
	Eventos.venancio_ferido.connect(doeu)
	Eventos.xp_ganha.connect(ganhou)
	Eventos.perdeu.connect(morreu)
	Eventos.item_caiu.connect(caiu)
	Eventos.golpe_acertou.connect(bateu)
	var piloto := PILOTO.new()
	piloto.build = a
	add_child(piloto)
	piloto.preparar(j, "misturar", s, 0.65, 1.0)
	var antes := j.tempo
	var quedas := j.quedas
	var cheio := 0
	var cheio_em_evento := 0  # nos eventos e nas atividades cabem 60
	while j.tempo - antes < 60.0 * float(op["minutos"]):
		await get_tree().physics_frame
		c["luta_s"] += 1.0 / 60.0 if j.sem_luta < 1.0 else 0.0
		if j.em_atividade():
			cheio_em_evento = maxi(cheio_em_evento, j.camponeses.size())
		else:
			cheio = maxi(cheio, j.camponeses.size())
		c["baixo_s"] += 1.0 / 60.0 if j.frade.vivo() and j.frade.vida < j.frade.vida_maxima * 0.35 else 0.0
	Eventos.venancio_ferido.disconnect(doeu)
	Eventos.xp_ganha.disconnect(ganhou)
	Eventos.perdeu.disconnect(morreu)
	Eventos.item_caiu.disconnect(caiu)
	Eventos.golpe_acertou.disconnect(bateu)
	var min_ := (j.tempo - antes) / 60.0
	var soma := maxf(float(c["dano"].get("ele", 0)) + float(c["dano"].get("lacaios", 0)), 1.0)
	c.merge({"xp_min": roundi(c["xp"] / min_), "nivel_fim": h.nivel, "lacaios_pct": roundi(100.0 * float(c["dano"].get("lacaios", 0)) / soma), "luta_s": roundi(c["luta_s"]), "levou_pct": roundi(c["levou_pct"]), "baixo_s": roundi(c["baixo_s"]), "goles": piloto.contagem["goles"], "cheio": cheio, "cheio_em_evento": cheio_em_evento, "quedas": j.quedas - quedas,
		"minutos": snappedf(min_, 0.1), "patio": piloto.pateo["visitas"], "largados": piloto._largados.size()}, true)
	piloto.queue_free()
	await _fechar()
	return c


# --- a carreira ---

## O que se gasta em telas por partida de Ondas (quatro ofertas, os baús, o Ferreiro) e que o piloto faz num instante.
const TELAS_S := 60.0
## Abaixo disto, na conta do piloto (`_vale_vestir`), a peça não se nota.
const NOTA_SE := 1.0


func _carreira(a: String, s: int, op: Dictionary) -> Dictionary:
	await _abrir({"semente": s})
	j.horda.ritmo.por_teto(int(op["vivos"]))
	var h := j.heroi
	await vale_todo(int(op["nivel"]), ArvoreDePiloto.todas()[a], int(op["poder"]))
	var o := j.atividades.ondas
	h.ondas["degrau_aberto"] = int(op["degrau"])
	var piloto := PILOTO.new()
	piloto.build = a
	add_child(piloto)
	piloto.preparar(j, "misturar", s, 0.65, 1.0)
	var acaso := RandomNumberGenerator.new()
	acaso.seed = s * 101 + 7
	# por dificuldade do mundo, e "ondas": [segundos, experiência, mortes, Lendárias]
	var conta := {}
	var onde := func() -> Array: return conta.get_or_add("ondas" if o.andando() or o.deve() else j.dificuldade, [0.0, 0, 0, 0])
	var ganhou := func(q: int, _o: Vector3) -> void: onde.call()[1] += q
	var morreu := func(_q: String) -> void: onde.call()[2] += 1
	var caiu := func(i: Dictionary, _o: Vector3) -> void: onde.call()[3] += int(i["raridade"] == "lendario")
	var partidas: Array = []
	var niveis := {str(h.nivel): 0}
	Eventos.xp_ganha.connect(ganhou)
	Eventos.perdeu.connect(morreu)
	Eventos.item_caiu.connect(caiu)
	# as peças que lhe chegaram à bolsa e melhoram a que ele veste: [minuto, encaixe, quanto]
	var melhores: Array = []
	var do_jogo: Array = []
	var vistas: Array = h.bolsa.duplicate()
	var limite := 3600.0 * float(op["horas"])
	var t := {"telas": 0.0}  # num dicionário: a lambda guarda uma cópia dos números
	var ver := func() -> void:
		for item in h.bolsa:
			if vistas.any(func(v: Dictionary) -> bool: return is_same(v, item)):
				continue
			vistas.append(item)
			if Ficha.melhora(h, item):  # o "Melhor que a sua" das telas
				do_jogo.append(snappedf((j.tempo + t["telas"]) / 60.0, 0.1))
			var vale: float = piloto._vale_vestir(item)
			if vale > NOTA_SE:
				melhores.append([snappedf((j.tempo + t["telas"]) / 60.0, 0.1), item["encaixe"], snappedf(vale, 0.1)])
				print("MELHOR ", a, " ", melhores[-1])
	var pegou := func(_i: Dictionary, _c: bool) -> void: ver.call()
	Eventos.item_pego.connect(pegou)
	var seguidas := 0
	var passa := func() -> void:
		await get_tree().physics_frame
		onde.call()[0] += 1.0 / 60.0
		if not niveis.has(str(h.nivel)):
			niveis[str(h.nivel)] = roundi(j.tempo + t["telas"])
	while h.nivel < int(op["carreira"]) and j.tempo + t["telas"] < limite:
		var maior := Dificuldade.maior_tormento(h.degrau_aberto())
		if maior != "" and j.dificuldade != maior:
			j.trocar_dificuldade(maior)
		# uma partida: o mais alto que tem; quem cai duas vezes seguidas desce um
		while not j.jogar_ondas(maxi(h.degrau_aberto() - (1 if seguidas >= 2 else 0), 1)):
			await passa.call()
		while o.andando() or not o.deve():
			if o.fase == Ondas.Fase.ESCOLHA:
				o.escolher(acaso.randi() % o.na_mesa.size())
			await passa.call()
		print("PARTIDA ", JSON.stringify({"arvore": a, "min": roundi((j.tempo + t["telas"]) / 60.0), "nivel": h.nivel, "degrau": o.degrau, "venceu": o.venceu(), "chefe_s": roundi(o.chefe_s), "almas": o.almas, "conta": conta}))
		seguidas = 0 if o.venceu() else seguidas + 1
		partidas.append([o.degrau, int(o.venceu()), roundi(o.chefe_s), h.nivel])
		var lendaria := false
		for qual: String in ["lendario", "pecas", "ferro", "ouro"]:
			while not j.despojos.pendente.is_empty():
				await passa.call()
			if j.abrir_bau_das_ondas(qual) and qual == "lendario":
				lendaria = true
		while not j.despojos.pendente.is_empty():
			await passa.call()
		onde.call()[3] += int(lendaria)
		j.fechar_ondas()
		ver.call()
		piloto.arrumar()
		t["telas"] += TELAS_S
		var ate := j.tempo + 60.0 * float(op["campo"])
		while j.tempo < ate and h.nivel < int(op["carreira"]):
			await passa.call()
	Eventos.xp_ganha.disconnect(ganhou)
	Eventos.perdeu.disconnect(morreu)
	Eventos.item_caiu.disconnect(caiu)
	Eventos.item_pego.disconnect(pegou)
	var resumo := {}
	for k: String in conta:
		var c: Array = conta[k]
		resumo[k] = {"min": roundi(c[0] / 60.0), "xp_min": roundi(c[1] / maxf(c[0] / 60.0, 0.1)), "mortes": c[2], "lendarias": c[3]}
	var saida := {"arvore": a, "s": s, "nivel": h.nivel, "degrau": h.degrau_aberto(), "min": roundi((j.tempo + t["telas"]) / 60.0), "telas_min": roundi(t["telas"] / 60.0), "conta": resumo, "niveis": niveis, "partidas": partidas, "melhores": melhores, "do_jogo": do_jogo,
		"poder": h.equipado.values().map(func(i: Dictionary) -> int: return int(i["poder"])), "lend_vestidas": h.poderes_vestidos().size()}
	piloto.queue_free()
	await _fechar()
	return saida
