class_name Tropa
extends Node3D
## Os lacaios da prova: os modelos do jogo, com uma cabeça simples. Seguem o herói, batem em quem está perto, caem e são erguidos.

const VIDA := 60.0
var multidao: Multidao
var gente: Array[Dictionary] = []
var _malhas := ["comum", "rala", "remendada", "elite"]


func erguer(onde: Vector2, giro: float) -> bool:
	for g in gente:
		if not g["vivo"] and float(g["fora"]) <= 0.0:
			g["vivo"] = true
			g["vida"] = VIDA
			g["p"] = onde
			g["nasce"] = 1.1
			g["alvo"] = -1
			var a: Ator = g["ator"]
			a.show()
			a.position = Vector3(onde.x, 0, onde.y)
			a.rotation.y = giro
			a.levantar()
			a.agir("spawn", 1.8, {}, 0.0)
			return true
	return false


func montar(quantos: int, em: Vector2) -> void:
	for i in quantos:
		var a := Ator.new()
		add_child(a)
		a.carregar("lacaio-do-ermo")
		a.so_malha(_malhas[i % 4])
		SombraSimples.vestir_parado(a)
		var g := {"ator": a, "vivo": true, "vida": VIDA, "p": em + Vector2.from_angle(i * TAU / quantos) * 1.7, "alvo": -1, "espera": i * 0.13, "nasce": 0.0, "fora": 0.0, "i": i}
		gente.append(g)
		a.impacto.connect(_acertou.bind(g))


func de_pe() -> int:
	return gente.filter(func(g: Dictionary) -> bool: return g["vivo"]).size()


func _acertou(_acao: String, g: Dictionary) -> void:
	var a: Ator = g["ator"]
	if g["vivo"]:
		var f := Vector2(sin(a.rotation.y), cos(a.rotation.y))
		multidao.atingir(g["p"], 1.5, 13.0, 1.6, f, 0.35)


func levar(k: int, dano: int) -> void:
	var g := gente[k]
	if not g["vivo"]:
		return
	g["vida"] -= dano
	if g["vida"] <= 0.0:
		g["vivo"] = false
		g["fora"] = 2.2
		(g["ator"] as Ator).agir("death", 1.4)


func _posto(g: Dictionary, heroi: Vector2) -> Vector2:
	return heroi + Vector2.from_angle(int(g["i"]) * TAU / gente.size()) * float(multidao.r["lacaios"]["posto_m"])


## O inimigo mais perto do posto dele, dos que já entraram na roda do herói; cada lacaio cobre o seu lado, e a luta fica em volta do herói.
func _do_meu_lado(g: Dictionary, heroi: Vector2) -> int:
	var larga := float(multidao.r["lacaios"]["larga_a"])
	var posto := _posto(g, heroi)
	var e := -1
	var menor := INF
	for i in multidao.maximo:
		if multidao.em_pe(i) and multidao.lugar[i].distance_squared_to(heroi) < larga * larga:
			var d := multidao.lugar[i].distance_squared_to(posto) + multidao.lugar[i].distance_squared_to(g["p"]) * 0.5
			if d < menor:
				menor = d
				e = i
	return e


func passo(d: float, heroi: Vector2) -> void:
	for g in gente:
		var a: Ator = g["ator"]
		if not g["vivo"]:
			g["fora"] -= d
			if g["fora"] <= 0.0:
				a.hide()
			continue
		if g["nasce"] > 0.0:
			g["nasce"] -= d
			continue
		var p: Vector2 = g["p"]
		var e: int = g["alvo"]
		if e < 0 or not multidao.em_pe(e) or (multidao._q + int(g["i"])) % 20 == 0:
			e = _do_meu_lado(g, heroi)
			g["alvo"] = e
		if a.ocupado():
			continue
		g["espera"] -= d
		var ate := multidao.lugar[e] - p if e >= 0 else _posto(g, heroi) - p
		var chega := 1.25 if e >= 0 else 0.3
		var v := Vector2.ZERO
		if ate.length() > chega:
			v = ate.normalized() * 3.0
		elif e >= 0 and g["espera"] <= 0.0:
			a.agir(["attack", "attack_2", "attack_wide"][multidao.sorte.randi() % 3], 1.2)
			g["espera"] = 0.5
		for o in gente:
			if o != g and o["vivo"]:
				var s := p - (o["p"] as Vector2)
				if s.length_squared() < 0.6 and s != Vector2.ZERO:
					v += s.normalized() * 1.5
		g["p"] = multidao._pisar(p, p + v * d)
		a.position = Vector3(g["p"].x, 0, g["p"].y)
		if ate.length() > 0.1:
			a.rotation.y = lerp_angle(a.rotation.y, atan2(ate.x, ate.y), minf(10.0 * d, 1.0))
		a.locomover(v.length())
