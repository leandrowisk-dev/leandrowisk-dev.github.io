class_name CasoDeMasmorra
extends CasoDeJornada
## Apoio dos testes de masmorra: lá dentro sem cair, matar, limpar uma sala, ver se a planta cabe.

var m: Masmorra
## A masmorra destes testes.
var qual := "galeria"


## Nível 10, três cidades dele ou nenhuma, já lá dentro. O herói não cai, para se ver a regra e não a luta.
func _na_galeria(com := {}) -> void:
	await _abrir(com)
	if com.get("vale", true):
		await vale_todo()
	else:
		j.heroi.nivel = 10
		await _exercito(3)
	m = j.atividades.masmorra
	m.escolher(qual)
	(j.frade as Frade).protegido = true
	j._masmorra_pedida = qual
	j._entrar_na_masmorra()
	await _passos(2)


func _matar(quais: Array) -> void:
	for c: Campones in quais:
		for i in 30:
			if not is_instance_valid(c) or not c.vivo():
				break
			c.apanhar(9999999, j.frade)
			await _passos(1)


func _pisar_a_sala() -> void:
	j.frade.position = m.entra()
	await _passos(3)


## Limpa a sala em que está, matando só quem chega ao pé dele: quem fica preso atrás de uma parede nota-se.
func _limpar_a_sala(limite := 140.0) -> bool:
	var nesta := m.sala
	for i in roundi(limite * 60.0):
		if not m.andando() or m.sala != nesta or m.fase == Masmorra.Fase.VITORIA:
			return true
		if i % 20 == 10 and m.agora:  # o que a sala pede
			if m.agora is SalaDoPaiol:
				var q := m.tranqueira(j.frade.position, INF)
				if not q.is_empty():
					m.ferir(q["id"], 200)
			elif m.agora is SalaDasVelas and not (m.agora as SalaDasVelas).postas() == 3:
				j.frade.position = m.alvo() * Vector3(1, 0, 1) + Vector3(0, 0, 1.0)
			elif m.agora is SalaDosToneis and (m.agora as SalaDosToneis).secos() < 3:
				j.frade.position = m.alvo() + Vector3(0, 0, 1.6)
			elif m.agora is SalaDasChaves and is_instance_valid((m.agora as SalaDasChaves).corredora):
				j.frade.position = m.alvo() + Vector3(0, 0, 1.0)
			elif m.agora is SalaDoCarro and not (m.agora as SalaDoCarro).chegou():
				j.frade.position = Regiao.em3((m.agora as SalaDoCarro).onde) + Vector3(0, 0, 0.5)
		await _matar(j.camponeses.filter(func(c: Campones) -> bool: return c.na_luta() and c.distancia(j.frade) < (7.0 if c.tipo != "garca" else 14.0) and j.terreno.em_reta(j.frade.position, c.position)).slice(0, 3))
		if i % 60 == 0 and not (m.agora is SalaDoCarro and not (m.agora as SalaDoCarro).chegou()) and not (m.agora is SalaDosToneis and (m.agora as SalaDosToneis).secos() < 3):
			j.frade.position = m.centro_da_sala()
		if i % 30 == 0 and m.agora and m.agora.tapa and m.agora.tapa.convida() != Vector3.INF:
			m.agora.tapa.tocar(m.agora.tapa.convida(), m.agora.tapa.convida(), 0.3)
		if i % 30 == 0 and m.agora is SalaDosBraseiros and (m.agora as SalaDosBraseiros).pede_roda():
			m.agora.agua.girar(0)
		if i % 30 == 0:  # quem dorme percebe
			for b in m.bandos():
				if b.fase == Bando.Fase.DORMINDO and not (m.agora.tapa and m.agora.tapa.prende(b)):
					b.perceber(true)
		await _passos(1)
	return false


func _na_sala(n: int, com := {}) -> void:
	await _abrir(com)
	await vale_todo()
	m = j.atividades.masmorra
	m.escolher(qual)
	(j.frade as Frade).protegido = true
	m.cavar()
	m.partida().merge({"sala": n, "ordem": 0, "espelho": false, "listas": 0}.merged(com.get("partida", {}), true), true)
	j._masmorra_pedida = qual
	j._entrar_na_masmorra()
	await _passos(2)


func _ao_pe_de(p: Vector3) -> void:
	j.frade.position = Vector3(p.x, 0, p.z)
	await _passos(3)


func _ver_a_planta(g: Galeria) -> void:
	confere(g.origem.x >= 600.0 and is_zero_approx(fmod(g.origem.x, Regiao.BLOCO)), "longe do vale e a bater com os blocos: %s" % g.origem)
	for p in g.portas:
		if p["id"] != "sul_0":
			g.terreno.abrir(p["id"])
	var de: Vector3 = g.salas[0]["entra"]
	var marcas := g.terreno.alcance(de)
	for s in g.salas:
		confere(g.terreno.livre(s["entra"], 0.35), "à porta da sala %s cabe-se" % s["id"])
		confere(g.terreno.alcancado(marcas, s["entra"]), "chega-se à sala %s" % s["id"])
		for b: Vector3 in s["bocas"]:
			confere(g.terreno.livre(b, 0.45), "na boca da sala %s cabe gente" % s["id"])
			confere(g.terreno.alcancado(marcas, b), "da boca da sala %s chega-se a ela" % s["id"])
		var r: Rect2 = s["caixa"]
		var livres := 0
		var total := 0
		for x in range(1, int(r.size.x)):
			for y in range(1, int(r.size.y)):
				total += 1
				livres += int(g.terreno.livre(Regiao.em3(r.position + Vector2(x, y)), 0.3))
		confere(livres >= total * 0.7, "sala %s: %d%% livre" % [s["id"], 100 * livres / total])
