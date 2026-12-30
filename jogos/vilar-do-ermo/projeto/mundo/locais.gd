class_name Locais
extends RefCounted
## Lugares do campo que não são cidade: covas, moinho, ermida... Lidos de `dados/locais.json`.
##
## A construção de cada tipo é uma função registrada por nome em `tipos`. Tipo novo = uma função aqui
## (e, se precisar de peça nova, uma em `CasarioDoCampo`). `pontos` guarda onde se usa cada coisa: é por
## eles que a atividade do lugar vai se ligar. Bicho e gente não entram, nem provisórios.

var tipos: Dictionary = {}
## {id, nome, tipo, c, raio, giro, dono, piso, pontos: {nome: [Vector2]}, regra}
var lista: Array[Dictionary] = []
var pecas: Array[Dictionary] = []
## Tipos que o arquivo pede e ninguém registrou: viram um montinho de pedras.
var sem_construtor: Array[String] = []
var _local: Dictionary = {}
var _s := RandomNumberGenerator.new()
## Sorteio do que é só enfeite: mexer nele não muda onde estão as peças que param o passo.
var _v := RandomNumberGenerator.new()


func _init() -> void:
	tipos = {"cemiterio": _cemiterio, "moinho": _moinho, "carvoaria": _carvoaria, "ermida": _ermida,
		"pedreira": _pedreira, "arraial": _arraial, "anta": _anta}


## `semente` só muda miudezas (pedras, inclinações): posição e regra são do arquivo.
func ler(regiao: String, semente: int) -> void:
	var tabela: Dictionary = Dados.tabela("locais")
	for chave: String in tabela:
		if chave.begins_with("fatia_") and tabela[chave]["regiao"] == regiao:
			for bruto: Dictionary in tabela[chave]["lugares"]:
				_construir(bruto, tabela["tipos"].get(bruto["tipo"], {}), semente)


func _construir(bruto: Dictionary, regra: Dictionary, semente: int) -> void:
	_s.seed = semente + String(bruto["id"]).hash()
	_local = {"id": bruto["id"], "nome": bruto["nome"], "tipo": bruto["tipo"], "c": Vector2(float(bruto["x"]), -float(bruto["avanco"])),
		"raio": float(bruto.get("raio", regra.get("raio", 8))), "giro": deg_to_rad(float(bruto.get("giro", 0.0))), "dono": bruto.get("dono", ""),
		"piso": "terra", "pontos": {}, "passagens": [], "manchas": [] as Array[Dictionary], "regra": regra}
	lista.append(_local)
	if tipos.has(bruto["tipo"]):
		(tipos[bruto["tipo"]] as Callable).call()
		_v.seed = _s.seed + 1
		_vestir(String(bruto["tipo"]))
		return
	if bruto["tipo"] not in sem_construtor:
		sem_construtor.append(bruto["tipo"])
	_por("pedra", Vector2.ZERO, Vector2(0.9, 0.7), 0.3, 0.9)
	_por("pedra", Vector2(0.9, 0.7), Vector2(0.5, 0.4), 1.0, 0.5)


## `onde` e `giro` são relativos ao local.
func _por(oque: String, onde: Vector2, meia: Vector2, giro: float, alto: float, solido := true, extra := {}) -> void:
	var p := {"oque": oque, "c": Planta.para_fora(_local, onde), "meia": meia, "giro": giro + float(_local["giro"]), "alto": alto, "solido": solido, "semente": _s.randi()}
	p.merge(extra)
	pecas.append(p)


## O que tinge a pele do chão (`PeleDoChao`): canal 1 pisado, 2 água, 3 folha caída.
func _mancha(canal: int, onde: Vector2, meia: Vector2, giro: float, alem: float, forca := 1.0, redondo := true) -> void:
	(_local["manchas"] as Array[Dictionary]).append({"canal": canal, "c": Planta.para_fora(_local, onde), "meia": meia, "giro": giro + float(_local["giro"]), "alem": alem, "forca": forca, "redondo": redondo})


## Carreiro gasto pelos pés, por estes pontos.
func _carreiro(pontos: Array[Vector2], meia: float) -> void:
	for i in pontos.size() - 1:
		var v := pontos[i + 1] - pontos[i]
		_mancha(1, (pontos[i] + pontos[i + 1]) / 2.0, Vector2(v.length() / 2.0, meia), atan2(-v.y, v.x), 0.75, 0.95, false)


## Marca onde se usa alguma coisa (cova, laje, vela, baú).
func _ponto(nome: String, onde: Vector2) -> void:
	var pontos: Dictionary = _local["pontos"]
	if not pontos.has(nome):
		pontos[nome] = [] as Array[Vector2]
	(pontos[nome] as Array[Vector2]).append(Planta.para_fora(_local, onde))


func _pedras_soltas(quantas: int, de: float, ate: float) -> void:
	for i in quantas:
		var a := _s.randf_range(0, TAU)
		_por("pedra", Vector2.from_angle(a) * _s.randf_range(de, ate), Vector2(0.42, 0.34) * _s.randf_range(0.7, 1.3), a, _s.randf_range(0.3, 0.55), false)


# --- os tipos ---

## Sete covas em arco, viradas para um cruzeiro, com muro baixo atrás e uma árvore morta.
func _cemiterio() -> void:
	_local["piso"] = ""
	var r: Dictionary = _local["regra"]
	var n := int(r["covas"])
	var arco := deg_to_rad(float(r["arco_graus"]))
	var raio := float(r["raio_do_arco"])
	for i in n:
		var a := -PI / 2.0 - arco / 2.0 + arco * i / (n - 1)
		var c := Vector2.from_angle(a) * (raio + 1.2)
		_por("campa", c, Vector2(0.35, 0.14), atan2(-c.x, -c.y), _s.randf_range(0.75, 1.05), false, {"var": i})
		_ponto("cova", Vector2.from_angle(a) * raio)
	_por("marco", Vector2.ZERO, Vector2.ONE * 0.45, 0.0, 2.5)
	_ponto("usar", Vector2(0, 1.2))
	for i in 9:  # muro partido, aberto do lado de quem chega
		var a := -PI / 2.0 + (i - 4) * 0.52
		if i in [2, 7]:
			continue
		_por("muro_baixo", Vector2.from_angle(a) * 7.9, Vector2(1.75, 0.22), PI / 2.0 - a, _s.randf_range(0.5, 0.85))
	_por("arvore_seca", Vector2(-6.2, -4.3), Vector2(0.35, 0.35), 0.4, 4.6, true, {"redondo": true})
	_pedras_soltas(6, 5.5, 7.5)
	_cemiterio_vestido(n, arco, raio)


## O que veste as covas. Nada disto para o passo nem passa do joelho: a luta fica como estava.
func _cemiterio_vestido(n: int, arco: float, raio: float) -> void:
	var volta: Array[Vector2] = []
	for i in n:
		var a := -PI / 2.0 - arco / 2.0 + arco * i / (n - 1)
		var v := Vector2.from_angle(a)
		volta.append(v * (raio - 1.55))
		_mancha(1, v * (raio + 0.05), Vector2(1.15, 0.72), -a, 0.6, 0.9)
		_carreiro([v * 1.2, v * (raio - 0.9)] as Array[Vector2], 0.12)
		if i in [0, 2, 5]:
			_por("velas_de_cova", v * (raio + 0.72) + v.orthogonal() * 0.52, Vector2(0.2, 0.2), PI / 2.0 - a, 0.15, false)
	_carreiro(volta, 0.3)
	_carreiro([Vector2(0.5, 15.0), Vector2(1.1, 10.5), Vector2(0.4, 6.5), Vector2(0.0, 1.6)] as Array[Vector2], 0.55)
	_mancha(1, Vector2.ZERO, Vector2(1.5, 1.5), 0.0, 0.9, 0.95)
	for m: Array in [[2.7, 3.9, 0.75, 0.5, 0.5], [-2.9, 1.6, 0.6, 0.42, 1.2], [1.5, 7.6, 0.8, 0.45, 1.7], [2.3, -1.9, 0.42, 0.3, 0.2], [-6.6, 4.4, 0.9, 0.6, 0.4]]:
		_mancha(2, Vector2(m[0], m[1]), Vector2(m[2], m[3]), m[4], 1.0)
	for m: Array in [[-4.5, -6.2, 0.36], [2.6, -6.9, 0.42], [7.0, -2.6, 0.38], [-7.2, 2.4, 0.4], [6.5, 3.8, 0.34], [-9.6, -3.4, 0.45], [-3.0, -9.9, 0.45], [4.2, -9.7, 0.42], [9.8, -4.2, 0.4]]:
		_por("lapide_velha", Vector2(m[0], m[1]), Vector2(0.27, 0.12), atan2(-float(m[0]), -float(m[1])) + _s.randf_range(-0.4, 0.4), m[2], false)
	for m: Array in [[-4.9, -2.8], [6.9, 1.4], [-6.1, 5.9]]:
		_por("ossada", Vector2(m[0], m[1]), Vector2(0.25, 0.25), _s.randf_range(-0.5, 0.9), 0.2, false)
	for m: Array in [[-8.6, 4.6, 1.9], [7.4, 6.6, -0.75], [-5.0, 9.4, 0.5]]:
		_por("cerca_caida", Vector2(m[0], m[1]), Vector2(1.7, 0.1), m[2], 0.85, false)


## Casa do moinho rente à água, roda a nascente, comporta, e a mó do compasso no terreiro.
func _moinho() -> void:
	_por("casa", Vector2(-1.6, -5.3), Vector2(3.0, 2.3), 0.0, 2.9, true, {"andares": 1, "porta": -0.8, "parede": "granito", "telhado": "lousa"})
	_por("roda", Vector2(2.2, -7.9), Vector2(0.45, 1.75), 0.0, 2.6, false)
	_por("comporta", Vector2(4.6, -7.7), Vector2(0.9, 0.2), 0.0, 1.9, false)
	_por("mo_do_compasso", Vector2(3.0, 0.4), Vector2(1.0, 1.0), 0.0, 1.1)
	_por("mo", Vector2(-5.4, -1.8), Vector2(0.75, 0.75), 0.4, 0.4, false)
	_por("mo", Vector2(-5.0, -0.7), Vector2(0.75, 0.75), 1.4, 0.3, false)
	_por("cesto", Vector2(1.0, -2.6), Vector2(0.34, 0.34), 0.0, 0.8)
	_por("lenha", Vector2(-3.9, -2.5), Vector2(0.42, 0.34), 0.0, 0.8)
	_por("carro", Vector2(-3.6, 4.2), Vector2(1.6, 0.9), 0.5, 1.2)
	_ponto("comporta", Vector2(4.4, -6.2))
	_ponto("usar", Vector2(3.0, 2.3))


## Três fornos de terra a arder devagar, toros empilhados e a choça de quem vigia.
func _carvoaria() -> void:
	_local["piso"] = "cinza"
	for i in int((_local["regra"] as Dictionary)["fornos"]):
		var c := Vector2.from_angle(-PI / 2.0 + (i - 1) * 1.35) * 4.4
		_por("forno", c, Vector2(1.35, 1.35) * [0.95, 1.12, 0.9][i % 3], 0.4 * i, [1.7, 2.1, 1.6][i % 3], true, {"redondo": true})
		_ponto("forno", c * 0.42)
	_ponto("usar", Vector2(0, -1.4))
	_por("pilha_de_toros", Vector2(-6.2, 3.0), Vector2(1.6, 0.85), 0.5, 1.1)
	_por("pilha_de_toros", Vector2(5.9, 4.0), Vector2(1.6, 0.85), -0.4, 1.1)
	_por("choca", Vector2(-1.5, 6.6), Vector2(1.25, 1.25), 0.6, 2.3)
	_por("lenha", Vector2(2.4, 3.6), Vector2(0.42, 0.34), 1.2, 0.7)
	_por("cesto", Vector2(1.2, 4.7), Vector2(0.34, 0.34), 0.0, 0.5)
	_pedras_soltas(4, 6.5, 8.5)


## Ermida pequena com cinco velas em volta. O adro de laje é o limite que o exército não passa.
func _ermida() -> void:
	_local["piso"] = "laje"
	_por("capela", Vector2(0, -5.6), Vector2(2.5, 3.0), 0.0, 3.4)
	var r: Dictionary = _local["regra"]
	var n := int(r["velas"])
	for i in n:
		var a := PI / 2.0 + (i - (n - 1) / 2.0) * TAU / (n + 1.6)
		var c := Vector2.from_angle(a) * float(r["raio_das_velas"])
		_por("vela", c, Vector2(0.22, 0.22), 0.0, 1.0)
		_ponto("vela", c)
	_ponto("usar", Vector2(0, 0.6))
	for i in 5:
		_por("campa", Vector2(-6.4 + 0.3 * i, -6.0 + 2.0 * i), Vector2(0.35, 0.14), 0.9 + _s.randf_range(-0.2, 0.2), 0.8, false)
	_por("carvalho_torto", Vector2(6.3, -5.2), Vector2(0.32, 0.32), 0.0, 3.0, true, {"redondo": true})
	_pedras_soltas(5, 7.0, 8.6)


## Corte de pedra em degraus, três veios escuros à mostra e a cábrea de levantar bloco.
func _pedreira() -> void:
	_local["piso"] = "cascalho"
	for i in 7:
		var a := -PI * 0.98 + i * 0.36
		var c := Vector2.from_angle(a) * 9.3
		_por("degrau", c, Vector2(1.9, 1.1), PI / 2.0 - a, [2.0, 2.7, 3.3, 3.5, 3.1, 2.5, 1.8][i])
		if i in [1, 2, 3, 4, 5]:
			_por("degrau", Vector2.from_angle(a) * 7.5, Vector2(1.4, 0.7), PI / 2.0 - a, [0, 1.0, 1.4, 1.5, 1.2, 0.9][i])
	for i in int((_local["regra"] as Dictionary)["veios"]):
		var c: Vector2 = [Vector2(-4.4, -2.0), Vector2(0.4, -4.4), Vector2(4.6, -1.0)][i % 3]
		_por("veio", c, Vector2(0.95, 0.85), i * 1.1, 1.35)
		_ponto("veio", c)
	_por("cabrea", Vector2(-5.6, 4.0), Vector2(0.9, 0.9), 0.5, 4.4, false)
	for t: Array in [[4.6, 5.2, 0.2, 0.7], [6.2, 4.6, 0.9, 0.7], [5.2, 6.8, -0.3, 0.55], [-2.2, 7.4, 0.5, 0.6]]:
		_por("bloco", Vector2(t[0], t[1]), Vector2(0.75, 0.5), t[2], t[3])
	_ponto("usar", Vector2(0, 1.0))
	_pedras_soltas(12, 3.5, 10.0)


## Acampamento da vigia: tendas, fogueira, meia paliçada, a torre de paus e o baú no fundo.
func _arraial() -> void:
	for i in 5:
		var a := -PI * 0.94 + i * 0.52
		_por("palicada", Vector2.from_angle(a) * 7.8, Vector2(1.95, 0.18), PI / 2.0 - a, 2.1)
	_por("tenda", Vector2(-4.6, 0.2), Vector2(1.35, 1.6), PI / 2.0 - 0.3, 1.9)
	_por("tenda", Vector2(-3.4, -4.2), Vector2(1.35, 1.6), 0.45, 1.9)
	_por("tenda", Vector2(3.9, -4.0), Vector2(1.35, 1.6), -0.5, 1.9)
	_por("vigia", Vector2(5.8, 1.6), Vector2(1.0, 1.0), -0.3, 4.6)
	_por("fogueira", Vector2(0.3, 0.6), Vector2(0.65, 0.65), 0.0, 0.9, true, {"redondo": true})
	_por("bau", Vector2(0.2, -5.4), Vector2(0.5, 0.3), 0.0, 0.8)
	_por("lenha", Vector2(-1.8, 3.4), Vector2(0.42, 0.34), 0.3, 0.7)
	_por("barril", Vector2(2.4, -5.4), Vector2(0.32, 0.32), 0.0, 0.8)
	_por("caixote", Vector2(4.6, 4.4), Vector2(0.4, 0.4), 0.5, 1.0)
	_ponto("usar", Vector2(0.2, -4.3))
	_ponto("bau", Vector2(0.2, -4.3))
	for c: Vector2 in [Vector2(-1.6, 1.8), Vector2(2.0, 1.4), Vector2(-1.0, -2.0), Vector2(4.4, 3.0)]:
		_ponto("vigia", c)
	for i in 6:
		_ponto("ronda", Vector2.from_angle(PI * 0.15 + i * 0.44) * 5.6)


## Anta: esteios com a tampa por cima, corredor, as três lajes de pesar e o círculo de pedras em pé.
func _anta() -> void:
	for i in 6:
		var a := -PI / 2.0 + (i - 2.5) * 0.78
		_por("esteio", Vector2.from_angle(a) * 1.75, Vector2(0.62, 0.2), PI / 2.0 - a, 2.1 + 0.12 * (i % 3))
	_por("chapeu", Vector2(0, -0.1), Vector2(2.6, 2.2), _s.randf_range(-0.3, 0.3), 2.95, false, {"base": 2.2})
	for lado: float in [-1.0, 1.0]:
		for i in 2:
			_por("esteio", Vector2(lado * 1.0, 2.1 + i * 1.15), Vector2(0.55, 0.18), PI / 2.0, 1.2 - 0.2 * i, true, {"inclina": 0.04})
	var r: Dictionary = _local["regra"]
	for i in int(r["lajes"]):
		var c := Vector2.from_angle(PI / 2.0 + (i - 1) * TAU / 3.0) * float(r["raio_das_lajes"])
		_por("chapeu", c, Vector2(1.05, 0.9), i * 0.7, 0.1, false, {"base": 0.0, "grosso": 0.1})
		_ponto("laje", c)
	for i in 14:
		var a := i * TAU / 14.0 + 0.22
		if absf(wrapf(a - PI / 2.0, -PI, PI)) < 0.3:
			continue
		_por("pedra", Vector2.from_angle(a) * _s.randf_range(7.9, 8.6), Vector2(0.42, 0.34) * _s.randf_range(0.8, 1.35), a, _s.randf_range(0.7, 1.6))
	_ponto("usar", Vector2(0, 4.2))
	_ponto("dentro", Vector2(0, 0.4))
	(_local["passagens"] as Array).append({"id": String(_local["id"]) + "_porta", "c": Planta.para_fora(_local, Vector2(0, 3.3)), "meia": Vector2(0.85, 0.18), "giro": _local["giro"]})


# --- o que veste cada lugar ---

## Chão gasto, água e miudezas de cada tipo. Nada para o passo: a luta e as atividades ficam como estavam.
## [peça, x, z, giro, alto] em `coisas`; [x, z, meia x, meia z, giro] em `pocas`.
func _vestir(tipo: String) -> void:
	var coisas: Array = []
	var pocas: Array = []
	match tipo:
		"moinho":
			pocas = [[1.6, -3.6, 1.1, 0.5, 0.2], [5.6, -3.2, 0.9, 0.6, 0.8], [-1.0, 2.6, 0.6, 0.4, 0.3], [5.4, 3.6, 0.7, 0.45, 1.2]]
			coisas = [["saco", 0.1, -2.6, 0.3, 0.6], ["saco", -0.4, -2.35, 1.1, 0.5], ["saco", 3.9, -0.9, 0.7, 0.55], ["saco", -3.0, 3.0, 0.1, 0.5], ["rede", -6.4, 1.6, 0.9, 1.5], ["toco", 6.8, 1.0, 0.0, 0.5], ["cerca_caida", 7.0, 5.4, 2.4, 0.85], ["cerca_caida", -7.6, -3.6, 1.4, 0.85], ["molho", -2.2, 5.6, 0.7, 0.8], ["molho", -5.2, 5.4, 2.0, 0.8]]
			_carreiro([Vector2(1.0, 14.0), Vector2(0.4, 6.0), Vector2(0.6, 0.0), Vector2(-0.8, -2.6)] as Array[Vector2], 0.5)
			_mancha(1, Vector2(3.0, 0.4), Vector2(2.3, 2.3), 0.0, 0.8, 1.0)
		"carvoaria":
			coisas = [["toco", -7.4, -3.4, 0.0, 0.5], ["toco", 7.2, -2.6, 1.0, 0.4], ["toco", 7.9, 1.2, 2.0, 0.55], ["toco", -8.2, 0.4, 0.4, 0.45], ["toco", 3.6, 7.4, 0.9, 0.5], ["toco", -4.6, 5.8, 1.7, 0.4], ["cerca_caida", 8.4, 6.6, 0.8, 0.85], ["saco", -0.2, 5.2, 0.4, 0.55], ["saco", 0.4, 5.6, 1.6, 0.5], ["ossada", 5.6, 1.4, 0.4, 0.2]]
			pocas = [[-3.4, 1.6, 0.6, 0.36, 0.4], [4.2, 1.6, 0.5, 0.36, 1.0]]
			for i in 3:
				_mancha(1, Vector2.from_angle(-PI / 2.0 + (i - 1) * 1.35) * 3.6, Vector2(2.0, 2.0), 0.0, 1.0, 1.0)
		"ermida":
			coisas = [["lapide_velha", -7.6, -3.8, 0.9, 0.42], ["lapide_velha", -7.9, -0.8, 1.2, 0.36], ["lapide_velha", -6.9, 3.4, 1.4, 0.4], ["lapide_velha", 6.9, 1.6, -1.2, 0.42], ["lapide_velha", 7.4, 4.0, -0.9, 0.36], ["velas_de_cova", 1.7, -2.3, 0.0, 0.15], ["velas_de_cova", -1.7, -2.3, 0.4, 0.15], ["velas_de_cova", -5.2, 0.2, 1.0, 0.15], ["ossada", 5.4, -2.0, -0.3, 0.2], ["cerca_caida", 7.8, -1.8, 1.7, 0.85], ["cerca_caida", -4.6, 8.0, 0.3, 0.85]]
			pocas = [[4.9, 5.6, 0.7, 0.4, 0.4], [-5.2, 5.4, 0.6, 0.45, 1.1]]
			_carreiro([Vector2(0.4, 15.0), Vector2(-0.3, 9.0), Vector2(0.0, 5.0)] as Array[Vector2], 0.6)
		"pedreira":
			coisas = [["lasca", -1.6, -5.6, 0.2, 0.5], ["lasca", 2.6, -5.2, 0.9, 0.5], ["lasca", -5.9, -3.6, 1.6, 0.5], ["lasca", 6.4, -2.4, 0.5, 0.5], ["lasca", 3.4, 5.6, 0.5, 0.4], ["toco", -7.4, 5.8, 0.4, 0.45], ["saco", -4.4, 5.0, 0.4, 0.5], ["cerca_caida", 7.6, 7.4, 0.9, 0.85]]
			pocas = [[-1.9, -2.2, 1.0, 0.55, 0.3], [2.5, -2.6, 0.7, 0.5, 1.2], [-3.4, 1.6, 0.6, 0.36, 0.7], [3.0, 3.2, 0.8, 0.5, 0.1]]
			_carreiro([Vector2(-1.0, 14.0), Vector2(-0.4, 7.0), Vector2(0.0, 1.0)] as Array[Vector2], 0.8)
		"anta":
			coisas = [["velas_de_cova", -1.5, 4.2, 0.2, 0.15], ["velas_de_cova", 1.6, 3.9, 0.9, 0.15], ["velas_de_cova", -2.7, 1.2, 1.4, 0.15], ["ossada", 2.9, 1.5, 0.6, 0.2], ["ossada", -3.4, -2.4, 0.1, 0.2], ["lapide_velha", -6.2, 2.2, 1.2, 0.5], ["lapide_velha", 6.0, 2.6, -1.0, 0.45], ["lapide_velha", 4.8, -4.6, -0.5, 0.5]]
			pocas = [[3.2, 6.4, 0.8, 0.45, 0.2], [-4.6, 4.4, 0.7, 0.5, 0.9]]
			_mancha(1, Vector2(0, 1.0), Vector2(3.0, 3.4), 0.0, 1.0, 0.9)
			for i in 3:
				_carreiro([Vector2(0, 2.4), Vector2.from_angle(PI / 2.0 + (i - 1) * TAU / 3.0) * float(_local["regra"]["raio_das_lajes"])] as Array[Vector2], 0.2)
		"arraial":
			coisas = [["estandarte", -1.7, -5.6, 0.0, 3.0], ["estandarte", 2.0, -6.2, 0.0, 3.0], ["lancas", 3.0, -1.4, 0.5, 1.8], ["lancas", -5.2, 3.2, 1.2, 1.8], ["saco", 3.0, -5.0, 0.3, 0.55], ["saco", -1.9, -4.9, 1.2, 0.5], ["ossada", 1.7, 2.6, 0.7, 0.2], ["toco", 1.9, 0.2, 0.2, 0.4], ["toco", -1.3, 0.9, 0.9, 0.4], ["cerca_caida", -6.6, 5.6, 2.2, 0.85]]
			pocas = [[-1.0, 5.4, 0.8, 0.5, 0.4], [4.2, 0.9, 0.55, 0.4, 1.1]]
			_mancha(1, Vector2(0.3, 0.6), Vector2(2.6, 2.6), 0.0, 1.2, 1.0)
	for m: Array in pocas:
		_mancha(1, Vector2(m[0], m[1]), Vector2(m[2], m[3]) * 1.3, m[4], 0.7, 0.9)
		_mancha(2, Vector2(m[0], m[1]), Vector2(m[2], m[3]), m[4], 1.0)
	for m: Array in coisas:
		pecas.append({"oque": m[0], "c": Planta.para_fora(_local, Vector2(m[1], m[2])), "meia": Vector2(0.3, 0.3) if m[0] != "cerca_caida" else Vector2(1.7, 0.1),
			"giro": float(m[3]) + float(_local["giro"]), "alto": m[4], "solido": false, "semente": _v.randi()})
