class_name Preparo
extends RefCounted
## Marca no lugar já sorteado o que a defesa dele usa: ferro da eira, lanternas da linha, trechos de emboscada e carros de mão.
## Não gasta o sorteio do mundo: a mesma semente continua dando o mesmo lugar. Números em defesas.json.


## Antes de o chão ficar pronto: peças de cenário, que entram na malha dos blocos.
static func pecas(r: Regiao) -> void:
	var d := Dados.tabela("defesas")
	for l in r.lugares:
		match l.tipo:
			"casal":
				for p in l.pecas:
					if p["oque"] == "eira":
						# no canto da eira virado para o terreiro
						var para := ((l.praca["c"] as Vector2) - (p["c"] as Vector2)).normalized()
						var c: Vector2 = (p["c"] as Vector2) + para * 2.4
						l.defesa["ferro"] = c
						r.pecas.append({"oque": "ferro_da_eira", "c": c, "meia": Vector2(0.75, 0.2), "giro": 0.5, "alto": 2.2, "solido": false, "semente": 5})
			"vila_de_ponte":
				var regra: Dictionary = d["vila_de_ponte"]["linha_1"]
				if l.retangulo().has_point(_do_json(regra["centro"])):
					l.defesa["linhas"] = true
					for v in arco(regra, (regra["vagas"] as Array).size()):
						r.pecas.append({"oque": "lanterna", "c": v + (v - _do_json(regra["centro"])).normalized() * -0.55 + Vector2(0.3, 0), "meia": Vector2.ONE * 0.15, "giro": 0.0, "alto": 0.5, "solido": false, "semente": 7})
					var lenha := Vector2(l.entradas[0]["c"])
					_pegadas(r, lenha + Vector2(-1.2, 17.0), Vector2(-1.0, 0.12), 26)


## Pontos de um arco de defesa, da esquerda para a direita; o de dentro (`centro`) é por onde o Venâncio chega.
static func arco(regra: Dictionary, quantos: int, raio_a_mais := 0.0) -> Array[Vector2]:
	var saida: Array[Vector2] = []
	var c := _do_json(regra["centro"])
	for i in quantos:
		var a := angulo(regra, i, quantos)
		saida.append(c + Vector2(sin(a), -cos(a)) * (float(regra["raio"]) + raio_a_mais))
	return saida


## Ângulo da vaga `i`, a partir do norte.
static func angulo(regra: Dictionary, i: int, quantos: int) -> float:
	var meio := deg_to_rad(float(regra["meio_angulo_graus"]))
	return -meio + 2.0 * meio * i / maxf(quantos - 1, 1)


static func _do_json(par: Array) -> Vector2:
	return Vector2(float(par[0]), -float(par[1]))


## Rasto de quem deu a volta: da ponte para o passadiço.
static func _pegadas(r: Regiao, de: Vector2, para: Vector2, quantas: int) -> void:
	var d := para.normalized()
	for i in quantas:
		r.pecas.append({"oque": "pegada", "c": de + d * 0.62 * i + d.orthogonal() * (0.17 if i % 2 else -0.17), "meia": Vector2(0.09, 0.17), "giro": atan2(d.x, d.y) + PI, "alto": 0.02, "solido": false, "semente": 9})


## Depois do chão pronto: o que depende de caminho.
static func passagens(r: Regiao) -> void:
	var d := Dados.tabela("defesas")
	for l in r.lugares:
		match l.tipo:
			"casal":
				var nascente := l.entradas[0]
				for e in l.entradas:
					if (e["c"] as Vector2).x > (nascente["c"] as Vector2).x:
						nascente = e
				_carro(r, l, "%s_carro" % l.id, nascente["c"], nascente["giro"], 3.6, float(d["casal"]["carro_no_nascente"]["vida"]))
			"vila_de_mercado":
				_trechos(r, l, d["vila_de_mercado"])


static func _carro(r: Regiao, l: Planta, id: String, c: Vector2, giro: float, larg: float, vida: float) -> void:
	r.terreno.por_passagem(id, c, Vector2(larg / 2.0, 0.45), giro)
	l.carros.append({"id": id, "c": c, "giro": giro, "larg": larg, "vida": vida})


# --- trechos de emboscada ---

## O melhor pedaço de rua de cada quarteirão, e mais um para o trecho falso.
static func _trechos(r: Regiao, l: Planta, regra: Dictionary) -> void:
	var t: Dictionary = regra["trecho"]
	var todos: Array[Dictionary] = []
	var rotas: Array[PackedVector3Array] = []
	for e in l.entradas:
		for q in l.quarteiroes:
			for g: Dictionary in q["grupos"]:
				rotas.append(r.terreno.caminho(Regiao.em3(e["c"]), Regiao.em3(g["posto"])))
	for rua in l.ruas:
		if float(rua["larg"]) > float(t["rua_ate_m"]) + 0.01:
			continue
		var curva := Curve2D.new()
		for c: Vector2 in rua["pontos"]:
			curva.add_point(c)
		var comprido := float(t["comprido_m"])
		var s := 0.0
		while s + comprido <= curva.get_baked_length():
			var achado := _avaliar(r, l, t, curva.sample_baked(s), curva.sample_baked(s + comprido), float(rua["larg"]), rotas)
			if not achado.is_empty():
				todos.append(achado)
			s += 1.0
	todos.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a["nota"] > b["nota"])
	var escolhidos: Array[Dictionary] = []
	for volta in 2:  # um por quarteirão; depois o falso, que é o melhor dos que sobraram
		for a in todos:
			var serve := escolhidos.size() < l.quarteiroes.size() + 1
			for b in escolhidos:
				serve = serve and (a["c"] as Vector2).distance_to(b["c"]) > float(t["comprido_m"]) * 2.0 and (volta == 1 or a["q"] != b["q"])
			if serve and (volta == 0 or not escolhidos.any(func(b: Dictionary) -> bool: return b["falso"])):
				a["falso"] = volta == 1
				escolhidos.append(a)
	for i in escolhidos.size():
		var a := escolhidos[i]
		a["id"] = "%s_trecho_%s" % [l.id, "falso" if a["falso"] else str(int(a["q"]) + 1)]
		for ponta: Dictionary in a["pontas"]:
			var id := "%s_%s" % [a["id"], "a" if ponta["lado"] < 0.0 else "b"]
			ponta["id"] = id
			_carro(r, l, id, ponta["c"], ponta["giro"], ponta["larg"], float(regra["carro"]["vida"]))
		for ponta: Dictionary in a["pontas"]:
			# com esta ponta fechada, a outra tem de levar à praça mesmo com toda a lenha de pé
			var lenhas: Array = l.tranqueiras.map(func(q: Dictionary) -> String: return q["id"])
			ponta["pode_fechar"] = r.terreno.chega(Regiao.em3(a["c"]), Regiao.em3(l.praca["c"]), lenhas + [ponta["id"]], l.retangulo())
	l.defesa["trechos"] = escolhidos


static func _avaliar(r: Regiao, l: Planta, t: Dictionary, a: Vector2, b: Vector2, larg: float, rotas: Array[PackedVector3Array]) -> Dictionary:
	if a.distance_to(b) < float(t["comprido_m"]) * 0.97:
		return {}
	var meio := (a + b) / 2.0
	var eixo := (b - a).normalized()
	var lado := eixo.orthogonal()
	if meio.distance_to(l.praca["c"]) < float(l.praca["r"]) + float(t["longe_da_praca_m"]) \
			or l.entradas.any(func(e: Dictionary) -> bool: return meio.distance_to(e["c"]) < float(t["longe_da_entrada_m"])) \
			or not r.terreno.em_reta(Regiao.em3(a), Regiao.em3(b)):
		return {}
	var portas: Array[Dictionary] = []
	var de_cada := [0, 0]
	var casas: Array[int] = []
	for casa in l.casas:
		var p := Planta.porta_de(casa)
		var d := p - meio
		if d.length() > float(t["porta_ate_m"]) or absf(d.dot(eixo)) > float(t["comprido_m"]) / 2.0 + 0.6 or absf(d.dot(lado)) > larg / 2.0 + 0.8 or not r.terreno.livre(Regiao.em3(p), 0.3):
			continue
		de_cada[int(d.dot(lado) > 0.0)] += 1
		casas.append(int(casa.get("quem", 0)))
		portas.append({"c": p, "giro": casa["giro"], "lado": signf(d.dot(lado)), "quem": int(casa.get("quem", 0))})
	if portas.size() < int(t["portas"]) or de_cada.min() < 1:
		return {}
	var pontas: Array[Dictionary] = []
	for s: float in [-1.0, 1.0]:
		var ponta := {}
		for desvio: float in [0.0, 0.5, -0.5, 1.0, -1.0, 1.5]:  # numa falha entre casas, o carro encosta um pouco adiante
			if ponta.is_empty():
				ponta = _de_parede_a_parede(r.terreno, meio + eixo * s * (float(t["comprido_m"]) / 2.0 + desvio), lado)
		if ponta.is_empty():
			return {}
		ponta.merge({"lado": s, "giro": atan2(eixo.x, eixo.y)})
		pontas.append(ponta)
	var no_caminho := 0
	for rota in rotas:
		for p in rota:
			if Vector2(p.x, p.z).distance_to(meio) < 1.8:
				no_caminho += 1
				break
	# fora das rotas de entrada ainda serve, em último caso: o grupo mora ali, e a seta leva até ele
	return {"c": meio, "eixo": eixo, "meia_larg": larg / 2.0, "portas": portas, "casas": casas, "pontas": pontas, "q": l.quarteirao_em(meio),
		"nota": no_caminho * 1.0 + de_cada.min() * 2.0 + portas.size() * 0.5}


## Vão da rua neste ponto, medido até as paredes: {c, larg}, ou vazio se é largo demais para um carro.
static func _de_parede_a_parede(terreno: TerrenoMundo, c: Vector2, lado: Vector2) -> Dictionary:
	var ate: Array[float] = []
	for s: float in [-1.0, 1.0]:
		var d := 0.0
		while d < 3.2 and terreno.livre(Regiao.em3(c + lado * s * d), 0.05):
			d += 0.1
		if d >= 3.2:
			return {}
		ate.append(d)
	return {"c": c + lado * (ate[1] - ate[0]) / 2.0, "larg": ate[0] + ate[1]}
