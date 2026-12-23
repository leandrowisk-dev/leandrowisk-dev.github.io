class_name Gerador
extends RefCounted
## Sorteia um lugar com semente, a partir de `tipos_de_lugar` (mundo.json). Um traçado por tipo; o resto
## (fileiras de casas, muros, quarteirões, grupos) é o mesmo código para os seis.
##
## Trabalha com o centro do lugar em (0, 0) e só no fim leva para o mundo. Norte é -y.
## Se alguma porta, praça, entrada ou grupo ficar sem caminho, sorteia de novo com semente + 1.

const TENTATIVAS := 14
const BORDA_TERRENO := 8.0

var p := Planta.new()
var _s := RandomNumberGenerator.new()
var _r: Dictionary = {}
var _aspecto: Dictionary = {}
var _aperto := 1.0
var _fases: Array[float] = []
var _pistas: Array[Dictionary] = []  # pedaços retos de rua, como caixas
var _fixos: Array[Dictionary] = []   # tudo o que já ocupa chão, menos rua
var _fila := 0
var _terreno: TerrenoMundo


## `com`: id, nome, entradas (lista de Vector2 relativos ao centro) e ponte_antiga (bool).
static func lugar(tipo: String, centro: Vector2, semente: int, com := {}) -> Planta:
	var g: Gerador
	for k in TENTATIVAS:
		g = Gerador.new()
		g._aperto = 1.0 - 0.025 * k
		if g._sortear(tipo, semente + k, com):
			g.p.tentativas = k
			g._levar(centro)
			return g.p
	push_error("Lugar não saiu em %d sorteios: %s, semente %d (%s)" % [TENTATIVAS, tipo, semente, g.p.falha])
	g._levar(centro)
	return g.p


func _sortear(tipo: String, semente: int, com: Dictionary) -> bool:
	_r = Dados.tabela("mundo")["tipos_de_lugar"][tipo]
	_aspecto = _r["aspecto"]
	_s.seed = semente
	p.id = com.get("id", tipo)
	p.nome = com.get("nome", _r["nome"])
	p.tipo = tipo
	p.semente = semente
	p.regra = _r
	p.tamanho = Vector2(_r["tamanho"][0], _r["tamanho"][1])
	for i in 6:
		_fases.append(_s.randf_range(0.0, TAU))
	var lista: Array = com.get("entradas", [])
	match String(_r["tracado"]):
		"terreiro": _terreiro(lista)
		"rua_unica": _rua_unica(lista)
		"ponte_e_rua": _ponte_e_rua(lista)
		"malha_com_praca": _malha(lista)
		"muro_e_aneis": _aneis(lista)
		"bairros_murados": _bairros(lista)
	_numerar_casas()
	if p.casas.size() != int(_r["casas"]):
		p.falha = "só couberam %d casas" % p.casas.size()
		return false
	_marcos_e_sinos()
	_trastes()
	_montar_terreno()
	return _grupos() and _tudo_alcancado()


# --- os seis traçados ---

## Casal: cinco casas soltas em volta de um terreiro, abertas para o campo.
func _terreiro(entradas: Array) -> void:
	_praca(Vector2.ZERO, "terra")
	var m := p.tamanho / 2.0
	_entradas(entradas, [Vector2(m.x, 0), Vector2(-m.x * 0.6, -m.y), Vector2(-m.x * 0.3, m.y)])
	for e in p.entradas:
		_rua([e["c"], Vector2.ZERO], 3.2, "terra")
	_por("eira", _polar(2.2, 15.5), Vector2(3.6, 3.6), 0.0, 0.0, false)
	_centros([Vector2.ZERO])
	var n := int(_r["casas"])
	var gira := _s.randf_range(0.0, TAU)
	for i in n:
		for tenta in 90:
			var a := gira + TAU * i / n + _s.randf_range(-0.35, 0.35) + tenta * 0.06
			var c := Vector2(cos(a), sin(a)) * _s.randf_range(13.0, 17.0 + tenta * 0.08)
			var frente := atan2(-c.x, -c.y) + _s.randf_range(-0.3, 0.3)
			if _tentar_casa(c, frente, float(_r["beco"])):
				break
	_encostar("espigueiro", Vector2(2.4, 0.8), 2.6, 11.0, 20.0)
	_encostar("poco", Vector2(0.75, 0.75), 0.9, 6.5, 8.0)
	for i in 3:
		_encostar("meda", Vector2(1.0, 1.0), 1.6, 12.0, 21.0)
	for i in 3:
		_encostar("horta", Vector2(4.6, 3.4), 0.7, 17.0, 25.0, false)
	_encostar("carro", Vector2(1.6, 0.9), 1.0, 7.0, 11.0)


## Aldeia: uma rua só, torta, com casas dos dois lados e a capela no meio.
func _rua_unica(entradas: Array) -> void:
	var m := p.tamanho / 2.0
	_entradas(entradas, [Vector2(-m.x, 4), Vector2(m.x, -5)])
	_praca(Vector2(_s.randf_range(-4, 4), 0), "terra")
	_cerca("muro_baixo", 1.35, 0.35, 0.0)
	var o: Vector2 = p.praca["c"]
	var i0 := _rua([p.entradas[0]["c"], Vector2(-m.x * 0.6, 7), Vector2(-m.x * 0.32, -5), o], float(_r["rua"]), "terra")
	var i1 := _rua([o, Vector2(m.x * 0.35, 6), Vector2(m.x * 0.65, -4), p.entradas[1]["c"]], float(_r["rua"]), "terra")
	_por("capela", o + Vector2(_s.randf_range(-2, 2), -13.0), Vector2(3.0, 4.6), 0.0, 4.2)
	_centros([Vector2(-m.x * 0.45, 0), Vector2(m.x * 0.45, 0)])
	for r: int in [i0, i1]:
		for lado: float in [-1.0, 1.0]:
			_fileiras(r, lado)
	var lateral := _rua([o, o + Vector2(3, 14), o + Vector2(-2, 26)], 3.0, "terra")
	for lado: float in [-1.0, 1.0]:
		_fileiras(lateral, lado)
	_sobras()
	_encostar("poco", Vector2(0.75, 0.75), 0.9, 6.0, 7.2)
	_encostar("espigueiro", Vector2(2.4, 0.8), 2.6, 14.0, 34.0)
	for i in 4:
		_encostar("meda", Vector2(1.0, 1.0), 1.6, 14.0, 38.0)


## Vila de ponte: o largo da fatia 1 ao pé da ponte, a rua que sobe até a praça e o braço do poente.
func _ponte_e_rua(entradas: Array) -> void:
	var m := p.tamanho / 2.0
	_entradas(entradas, [Vector2(0, m.y), Vector2(-m.x, -5)])
	p.entradas[0]["na_ponte"] = true
	_praca(Vector2(2, -7), "calcada")
	var o: Vector2 = p.praca["c"]
	# as duas lenhas da ponte antiga: uma na cabeça da ponte, outra na entrada do largo
	p.tranqueiras.append({"id": "%s_t%d" % [p.id, p.tranqueiras.size() + 1], "c": Vector2(0, m.y + 10.0), "giro": 0.0, "larg": 5.0, "vida": int(_r["tranqueira_vida"])})
	_cerca("muro_baixo", 1.45, 0.4, 0.0, true)
	var rua := float(_r["rua"])
	# o largo antigo: mesmas medidas, 16 de largura por 18 de fundo, e o muro com portão a nascente
	p.ruas.append({"pontos": PackedVector2Array([Vector2(0, m.y), Vector2(0, m.y - 18.0)]), "larg": 16.0, "piso": "calcada"})
	_pistas.append({"c": Vector2(0, m.y - 9.0), "meia": Vector2(8.0, 9.0), "giro": 0.0})
	for t: Array in [[1.6, 10.6], [13.4, 18.4]]:
		_por("muro_baixo", Vector2(8.75, m.y - (float(t[0]) + float(t[1])) / 2.0), Vector2(0.21, (float(t[1]) - float(t[0])) / 2.0), 0.0, 0.65)
	for x: Array in [[-11.6, -4.6, 5.6, 5.0], [-12.0, -11.2, 6.2, 5.6], [-12.4, -18.4, 6.0, 5.2]]:
		_casa_em(Vector2(x[0], m.y + float(x[1])), PI / 2.0, Vector2(x[2], x[3]) / 2.0, 0)
	_casa_em(Vector2(18.6, m.y - 6.5), -PI / 2.0, Vector2(3.0, 2.7), 0)
	_centros([Vector2(0, m.y - 9.0), Vector2(26, -8), Vector2(-34, -4)])
	var norte := _rua([Vector2(0, m.y - 17.0), Vector2(-1.5, 8), o], rua, "calcada")
	var poente := _rua([o, Vector2(-22, -8), Vector2(-42, -2), p.entradas[1]["c"]], rua, "terra")
	var nascente := _rua([o, Vector2(24, -4), Vector2(42, -10), Vector2(52, -8)], rua, "terra")
	var portao := _rua([Vector2(7.5, m.y - 12.0), Vector2(26, m.y - 13.0), Vector2(40, 12), Vector2(42, -9)], 3.4, "terra")
	var riba := _rua([Vector2(-22, -8), Vector2(-24, 8), Vector2(-38, 14), Vector2(-42, -2)], 3.0, "terra")
	var alto := _rua([o, Vector2(5, -26)], 3.4, "terra")
	_igreja("capela", Vector2(3.0, 4.6), 4.6)
	for r: int in [norte, nascente, poente, portao, riba, alto]:
		for lado: float in [-1.0, 1.0]:
			_fileiras(r, lado)
	_sobras()
	_na_praca("poco", Vector2(0.75, 0.75), 0.9, 0.0)
	for i in 3:
		_encostar("meda", Vector2(1.0, 1.0), 1.6, 25.0, 50.0)


## Vila de mercado: malha apertada, becos que atravessam, praça larga com bancas e pelourinho.
func _malha(entradas: Array) -> void:
	var m := p.tamanho / 2.0
	_entradas(entradas, [Vector2(0, m.y), Vector2(m.x, 0), Vector2(-m.x, 0)])
	_praca(Vector2.ZERO, "calcada")
	_cerca("muro_alto", 2.2, 0.5, 0.0)
	var rua := float(_r["rua"])
	var beco := float(_r["beco"])
	var ruas: Array[int] = []
	for e in p.entradas:
		ruas.append(_rua([e["c"], Vector2.ZERO], rua, "calcada"))
	ruas.append(_rua([Vector2.ZERO, Vector2(0, -m.y + 8.0)], rua, "calcada"))
	_por("igreja", Vector2(10.0, -21.6), Vector2(4.4, 8.0), 0.0, 7.5)
	for y: float in [-16.4, 16.4, -33.0, 33.0]:
		var ate_onde := 0.0 if y == -16.4 else m.x - 3.0
		ruas.append(_rua([Vector2(-m.x + 3.0, y), Vector2(ate_onde, y)], rua if absf(y) < 20.0 else 3.4, "terra"))
	ruas.append(_rua([Vector2(18.5, -16.4), Vector2(m.x - 3.0, -16.4)], rua, "terra"))
	for x: float in [-37.0, -17.5, 18.5, 37.0]:
		_rua([Vector2(x, -m.y + 4.0), Vector2(x, m.y - 4.0)], beco, "terra")
	_centros([Vector2(24, 22), Vector2(24, -22), Vector2(-24, -22), Vector2(-24, 22)])
	for r in ruas:
		for lado: float in [-1.0, 1.0]:
			_fileiras(r, lado)
	_sobras()
	_na_praca("pelourinho", Vector2(0.8, 0.8), 3.4, 0.62)
	for i in 7:
		_na_praca("banca", Vector2(1.3, 0.8), 2.1, 0.84)


## Vila murada: muralha com torres, duas portas e ruas em anel em volta da praça e da torre de menagem.
func _aneis(entradas: Array) -> void:
	var m := p.tamanho / 2.0
	_entradas(entradas, [Vector2(m.x - 1.0, 0), Vector2(-m.x + 1.0, 0)])
	_praca(Vector2.ZERO, "calcada")
	_cerca("muralha", 5.2, 1.1, 3.0)
	var ruas: Array[int] = []
	var rua := float(_r["rua"])
	for e in p.entradas:
		ruas.append(_rua([e["c"], Vector2.ZERO], rua, "calcada"))
	for k: float in [16.5, 30.5, 44.5, 57.0]:
		ruas.append(_rua(_anel(k, k * (m.y - 1.0) / (m.x - 1.0) + 1.2, 3.0), rua if k < 50.0 else 3.0, "calcada" if k < 20.0 else "terra", true, true))
	for i in 6:
		var a := (i + (0.5 if i < 3 else 0.5)) * TAU / 6.0
		var d := Vector2(cos(a), sin(a) * 0.84)
		_rua([d * 14.0, d * 57.0], float(_r["beco"]), "terra")
	var quais: Array[Vector2] = []
	for i in int(_r["quarteiroes"]):
		var a := (i + 0.5) * TAU / float(_r["quarteiroes"])
		quais.append(Vector2(cos(a) * 34.0, sin(a) * 28.0))
	_centros(quais)
	var lado_da_torre := -1.0 if _s.randf() < 0.5 else 1.0
	_por_perto("menagem", Vector2(lado_da_torre * 11.0, -20.5), Vector2(3.6, 3.6), 0.0, 12.0)
	_por_perto("igreja", Vector2(-lado_da_torre * 10.0, 20.5), Vector2(3.2, 5.2), lado_da_torre * PI / 2.0, 6.6)
	for r in ruas:
		for lado: float in [-1.0, 1.0]:
			_fileiras(r, lado)
	_sobras()
	_na_praca("pelourinho", Vector2(0.8, 0.8), 3.4, 0.62)
	for i in 4:
		_na_praca("banca", Vector2(1.3, 0.8), 2.1, 0.82)


## Cidade: nove bairros, cada um com o seu muro, a sua malha e o seu largo; a sé no do meio.
func _bairros(entradas: Array) -> void:
	var m := p.tamanho / 2.0
	_entradas(entradas, [Vector2(m.x, 0), Vector2(-m.x, 0), Vector2(0, m.y), Vector2(0, -m.y)])
	_praca(Vector2.ZERO, "calcada")
	_cerca("muralha", 6.4, 1.2, 8.0)
	var rua := float(_r["rua"])
	var beco := float(_r["beco"])
	var b := Vector2(p.tamanho.x / 3.0, p.tamanho.y / 3.0)
	# avenidas, uma por fileira de bairros, que passam pelas portas dos muros de dentro
	var ruas: Array[int] = []
	for k: float in [0.0, -1.0, 1.0]:
		ruas.append(_rua([Vector2(-m.x + (0.0 if k == 0.0 else 6.0), k * b.y), Vector2(m.x - (0.0 if k == 0.0 else 6.0), k * b.y)], rua if k == 0.0 else 4.0, "calcada"))
		ruas.append(_rua([Vector2(k * b.x, -m.y + (0.0 if k == 0.0 else 6.0)), Vector2(k * b.x, m.y - (0.0 if k == 0.0 else 6.0))], rua if k == 0.0 else 4.0, "calcada"))
	for lado: float in [-0.5, 0.5]:
		_muro_com_portas("muro_alto", Vector2(lado * b.x, -m.y + 1.5), Vector2(lado * b.x, m.y - 1.5), [-b.y, 0.0, b.y], 3.0, 0.7)
		_muro_com_portas("muro_alto", Vector2(-m.x + 1.5, lado * b.y), Vector2(m.x - 1.5, lado * b.y), [-b.x, 0.0, b.x], 3.0, 0.7)
	var quais: Array[Vector2] = []
	for j: float in [-1.0, 0.0, 1.0]:
		for i: float in [-1.0, 0.0, 1.0]:
			quais.append(Vector2(i * b.x, j * b.y))
	_centros(quais)
	_por("igreja", Vector2(15.2, -20.0), Vector2(5.2, 9.0), -PI / 2.0, 9.5)
	for k in quais.size():
		var o := quais[k]
		if k != 4:
			p.ruas.append({"pontos": PackedVector2Array([o + Vector2(-0.1, 0), o + Vector2(0.1, 0)]), "larg": 13.0, "piso": "calcada"})
			_pistas.append({"c": o, "meia": Vector2(4.6, 4.6), "giro": PI / 4.0})
		var meio := Vector2(b.x / 2.0 - 3.2, b.y / 2.0 - 3.2)
		if k % 2 == 0:
			var da_se := k == 4  # a sé ocupa o canto de nordeste do bairro do meio
			for y: float in [-15.6, 15.6]:
				ruas.append(_rua([o + Vector2(-meio.x, y), o + Vector2(0.0 if da_se and y < 0.0 else meio.x, y)], 3.6, "terra"))
			for x: float in [-17.0, 17.0]:
				_rua([o + Vector2(x, 3.0 if da_se and x > 0.0 else -meio.y), o + Vector2(x, meio.y)], beco, "terra")
		else:
			for x: float in [-23.0, -11.6, 11.6, 23.0]:
				ruas.append(_rua([o + Vector2(x, -meio.y), o + Vector2(x, meio.y)], 3.2, "terra"))
			for y: float in [-13.0, 13.0]:
				_rua([o + Vector2(-meio.x, y), o + Vector2(meio.x, y)], beco, "terra")
	for r in ruas:
		for lado: float in [-1.0, 1.0]:
			_fileiras(r, lado)
	_sobras()
	_na_praca("pelourinho", Vector2(0.8, 0.8), 3.4, 0.62)
	for i in 6:
		_na_praca("banca", Vector2(1.3, 0.8), 2.1, 0.84)


# --- peças do traçado ---

func _praca(c: Vector2, piso: String) -> void:
	p.praca = {"c": c, "r": float(_r["praca_raio"]), "piso": piso}
	_pistas.append({"c": c, "meia": Vector2.ONE * float(_r["praca_raio"]) * 0.93, "giro": 0.0})
	_pistas.append({"c": c, "meia": Vector2.ONE * float(_r["praca_raio"]) * 0.72, "giro": PI / 4.0})


func _entradas(dadas: Array, padrao: Array) -> void:
	for i in int(_r["entradas"]):
		var c: Vector2 = dadas[i] if i < dadas.size() else padrao[i]
		var para_dentro := -c
		if absf(absf(c.x) - p.tamanho.x / 2.0) < 1.5:
			para_dentro = Vector2(-signf(c.x), 0)
		elif absf(absf(c.y) - p.tamanho.y / 2.0) < 1.5:
			para_dentro = Vector2(0, -signf(c.y))
		p.entradas.append({"id": "%s_%d" % [p.id, i + 1], "c": c, "giro": atan2(-para_dentro.x, -para_dentro.y), "larg": maxf(float(_r["rua"]), 4.0)})
	for i in int(_r["tranqueiras"]):
		if i < p.entradas.size():
			var e := p.entradas[i]
			p.tranqueiras.append({"id": "%s_t%d" % [p.id, i + 1], "c": e["c"], "giro": e["giro"], "larg": e["larg"], "vida": int(_r["tranqueira_vida"])})


## Deslocamento suave que tira o ar de régua. Some perto das entradas e na praça.
func _torcer(c: Vector2) -> Vector2:
	var forca := float(_aspecto["torto"])
	for e in p.entradas:
		forca *= smoothstep(2.0, 16.0, c.distance_to(e["c"]))
	return c + forca * Vector2(sin(c.y * 0.071 + _fases[0]) + 0.5 * sin(c.y * 0.17 + _fases[1]) + 0.4 * sin(c.x * 0.09 + _fases[4]),
		sin(c.x * 0.066 + _fases[2]) + 0.5 * sin(c.x * 0.15 + _fases[3]) + 0.4 * sin(c.y * 0.1 + _fases[5]))


func _rua(pontos: Array, larg: float, piso: String, torce := true, fechada := false) -> int:
	var linha := PackedVector2Array()
	for i in pontos.size() - 1:
		var a: Vector2 = pontos[i]
		var b: Vector2 = pontos[i + 1]
		var n := maxi(ceili(a.distance_to(b) / 5.0), 1)
		for k in n:
			linha.append(a.lerp(b, float(k) / n))
	linha.append(pontos[-1])
	if torce:
		for i in linha.size():
			linha[i] = _torcer(linha[i])
	if fechada:
		linha[-1] = linha[0]
	for i in linha.size() - 1:
		var d := linha[i + 1] - linha[i]
		_pistas.append({"c": (linha[i] + linha[i + 1]) / 2.0, "meia": Vector2(larg / 2.0, d.length() / 2.0 + 0.2), "giro": atan2(d.x, d.y)})
	p.ruas.append({"pontos": linha, "larg": larg, "piso": piso})
	return p.ruas.size() - 1


func _anel(rx: float, ry: float, quadrado: float, comeca := 0.0) -> Array:
	var saida: Array = []
	var n := 40
	for i in n + 1:
		var a := comeca + TAU * i / n
		var c := Vector2(cos(a), sin(a))
		# entre elipse e retângulo: usa melhor o terreno e parece muralha de verdade
		var k := pow(pow(absf(c.x), quadrado) + pow(absf(c.y), quadrado), -1.0 / quadrado)
		saida.append(Vector2(c.x * rx, c.y * ry) * k)
	return saida


## Muro em volta do lugar inteiro, aberto só nas entradas. `redondo` arredonda os cantos.
func _cerca(oque: String, alto: float, grosso: float, redondo: float, rio_ao_sul := false) -> void:
	var m := p.tamanho / 2.0 - Vector2.ONE * grosso
	var volta := PackedVector2Array()
	if String(_r["tracado"]) == "muro_e_aneis":
		for c: Vector2 in _anel(m.x, m.y, redondo, TAU / 8.0):
			volta.append(c)
	else:
		var k := redondo
		for c: Vector2 in [Vector2(-m.x + k, -m.y), Vector2(m.x - k, -m.y), Vector2(m.x, -m.y + k), Vector2(m.x, m.y - k),
				Vector2(m.x - k, m.y), Vector2(-m.x + k, m.y), Vector2(-m.x, m.y - k), Vector2(-m.x, -m.y + k), Vector2(-m.x + k, -m.y)]:
			volta.append(c)
	var curva := Curve2D.new()
	for c in volta:
		curva.add_point(c)
	var total := curva.get_baked_length()
	var cortes: Array = [0.0]
	for e in p.entradas:
		var s := curva.get_closest_offset(e["c"])
		e["c"] = curva.sample_baked(s)
		var meio := float(e["larg"]) / 2.0
		cortes.append([s - meio, s + meio])
	for t in p.tranqueiras:
		for e in p.entradas:
			if e["id"] == String(t["id"]).replace("_t", "_"):
				t["c"] = e["c"]
	var vaos := cortes.slice(1)
	vaos.sort()
	var de := 0.0
	var pedacos: Array = []
	for v: Array in vaos:
		pedacos.append([de, v[0]])
		de = v[1]
	pedacos.append([de, total])
	var lance := 5.0 if oque != "muralha" else 9.0
	for q: Array in pedacos:
		var n := maxi(roundi((float(q[1]) - float(q[0])) / lance), 1)
		var anterior := curva.sample_baked(q[0])
		for i in n:
			var s := lerpf(q[0], q[1], (i + 1.0) / n)
			var ponto := curva.sample_baked(s)
			# muro de quintal nunca é direito; muralha é
			if oque != "muralha" and i < n - 1:
				ponto -= ponto.normalized() * _s.randf_range(0.0, 1.6)
			# junto ao rio o muro é baixo: dali se vê a água e quem está no largo
			var na_riba := rio_ao_sul and ponto.y > m.y - 2.0 and anterior.y > m.y - 2.0
			_muro(oque, anterior, ponto, 0.62 if na_riba else alto, grosso)
			if oque == "muralha" and i % 2 == 0 and i < n - 2:
				_torre(ponto, alto + 2.2)
			anterior = ponto
		if oque == "muralha":
			for s: float in [float(q[0]) + 1.9, float(q[1]) - 1.9]:  # as duas torres de cada porta
				if s > 2.0 and s < total - 2.0:
					_torre(curva.sample_baked(s), alto + 3.0)
	for i in p.entradas.size():
		var e := p.entradas[i]
		if oque == "muralha":
			p.pecas.append({"oque": "arco", "c": e["c"], "meia": Vector2(float(e["larg"]) / 2.0, grosso), "giro": e["giro"], "alto": alto + 1.4, "solido": false, "semente": _s.randi()})


func _torre(c: Vector2, alto: float) -> void:
	_fixos.append({"c": c, "meia": Vector2.ONE * 1.9, "giro": 0.0, "fila": -2})
	p.pecas.append({"oque": "torre", "c": c, "meia": Vector2.ONE * 1.9, "giro": 0.0, "alto": alto, "solido": true, "semente": _s.randi()})


func _muro(oque: String, a: Vector2, b: Vector2, alto: float, grosso: float) -> void:
	var d := b - a
	if d.length() < 0.2:
		return
	var meia := Vector2(d.length() / 2.0 + grosso * 0.35, grosso / 2.0)
	var giro := atan2(d.x, d.y) + PI / 2.0
	_fixos.append({"c": (a + b) / 2.0, "meia": meia, "giro": giro, "fila": -2})
	p.pecas.append({"oque": oque, "c": (a + b) / 2.0, "meia": meia, "giro": giro, "alto": alto, "solido": true, "semente": _s.randi()})


func _muro_com_portas(oque: String, a: Vector2, b: Vector2, portas: Array, alto: float, grosso: float) -> void:
	var d := (b - a).normalized()
	var vertical := absf(d.y) > 0.5
	var de := a
	for v: float in portas:
		var meio := Vector2(a.x, v) if vertical else Vector2(v, a.y)
		# a rua foi torcida: a porta fica onde ela passa
		meio = _onde_cruza(meio, vertical)
		_em_lances(oque, de, meio - d * 2.6, alto, grosso)
		p.pecas.append({"oque": "arco", "c": meio, "meia": Vector2(2.4, grosso), "giro": PI / 2.0 if vertical else 0.0, "alto": alto + 1.6, "solido": false, "semente": _s.randi()})
		de = meio + d * 2.6
		if p.tranqueiras.size() < int(_r["tranqueiras"]) and v == 0.0 and vertical:
			p.tranqueiras.append({"id": "%s_t%d" % [p.id, p.tranqueiras.size() + 1], "c": meio, "giro": PI / 2.0, "larg": 5.2, "vida": int(_r["tranqueira_vida"])})
	_em_lances(oque, de, b, alto, grosso)


func _onde_cruza(c: Vector2, vertical: bool) -> Vector2:
	var melhor := c
	var menor := 6.0
	for r in p.ruas:
		var l: PackedVector2Array = r["pontos"]
		for i in l.size() - 1:
			var x: Variant = Geometry2D.segment_intersects_segment(l[i], l[i + 1],
				c + (Vector2(0, -7) if vertical else Vector2(-7, 0)), c + (Vector2(0, 7) if vertical else Vector2(7, 0)))
			if x != null and (x as Vector2).distance_to(c) < menor:
				menor = (x as Vector2).distance_to(c)
				melhor = x
	return melhor


func _em_lances(oque: String, a: Vector2, b: Vector2, alto: float, grosso: float) -> void:
	var n := maxi(roundi(a.distance_to(b) / 7.0), 1)
	for i in n:
		_muro(oque, a.lerp(b, float(i) / n), a.lerp(b, (i + 1.0) / n), alto, grosso)


func _centros(quais: Array) -> void:
	for i in quais.size():
		p.quarteiroes.append({"id": i, "centro": quais[i], "c": quais[i], "sino": Vector2.INF, "bau": quais[i], "grupos": []})


# --- casas ---

## Casas ao longo de um lado da rua, em grupos encostados com beco entre eles.
func _fileiras(rua: int, lado: float) -> void:
	var curva := Curve2D.new()
	for c: Vector2 in p.ruas[rua]["pontos"]:
		curva.add_point(c)
	var total := curva.get_baked_length()
	var meia_rua := float(p.ruas[rua]["larg"]) / 2.0
	var juntas: Array = _aspecto["fileira"]
	var pegada: Array = _r["pegada_casa"]
	var s := _s.randf_range(0.0, 1.5)
	var resta := 0
	while s < total - 3.0:
		if resta <= 0:
			_fila += 1
			resta = _s.randi_range(juntas[0], juntas[1])
		var larg := float(pegada[0]) * _s.randf_range(0.88, 1.1) * _aperto
		var fundo := float(pegada[1]) * _s.randf_range(0.88, 1.08) * _aperto
		var meio := s + larg / 2.0
		if meio >= total:
			return
		var a := curva.sample_baked(maxf(meio - 1.0, 0.0))
		var b := curva.sample_baked(minf(meio + 1.0, total))
		var d := (b - a).normalized()
		var n := Vector2(-d.y, d.x) * lado
		var recuo := meia_rua + fundo / 2.0 + 0.08 + _s.randf_range(0.0, float(_aspecto["recuo"]))
		var c := curva.sample_baked(meio) + n * recuo
		var giro := atan2(-n.x, -n.y)
		var meia := Vector2(larg, fundo) / 2.0
		if _cabe(c, meia, giro, _fila):
			_guardar_casa(c, meia, giro, _fila)
			s += larg + 0.02
			resta -= 1
			if resta == 0:
				s += float(_r["beco"])
		else:
			s += 0.7
			if resta < int(juntas[1]):
				resta = 0
			_fila += 1


func _cabe(c: Vector2, meia: Vector2, giro: float, fila: int, vao_minimo := 0.1) -> bool:
	var dentro := p.tamanho / 2.0 - Vector2.ONE * 0.5
	if absf(c.x) > dentro.x or absf(c.y) > dentro.y:
		return false
	var alcance := meia.length()
	for q in _pistas:
		if c.distance_to(q["c"]) < alcance + (q["meia"] as Vector2).length() and Planta.vao(c, meia, giro, q["c"], q["meia"], q["giro"]) < 0.0:
			return false
	for f in _fixos:
		if c.distance_to(f["c"]) > alcance + (f["meia"] as Vector2).length() + 5.0:
			continue
		var minimo := vao_minimo
		if f["fila"] == fila:
			minimo = -0.45  # vizinha de parede: numa curva os cantos se tocam
		if Planta.vao(c, meia, giro, f["c"], f["meia"], f["giro"]) < minimo:
			return false
	return true


func _guardar_casa(c: Vector2, meia: Vector2, giro: float, fila: int) -> void:
	_fixos.append({"c": c, "meia": meia, "giro": giro, "fila": fila})
	var alturas: Array = _r["altura_casa"]
	var alto := _s.randf_range(alturas[0], alturas[1])
	var andares := 1
	if alto > 6.2:
		andares = 3
	elif alto > 4.0:
		andares = 2
	p.casas.append({"oque": "casa", "c": c, "meia": meia, "giro": giro, "alto": alto, "andares": andares, "solido": true, "fila": fila, "lugar": p.tipo,
		"porta": _s.randf_range(-0.22, 0.22) * meia.x, "semente": _s.randi(),
		"parede": _escolher(_aspecto["parede"]), "telhado": _escolher(_aspecto["telhado"])})


func _tentar_casa(c: Vector2, giro: float, vao_minimo: float) -> bool:
	var pegada: Array = _r["pegada_casa"]
	var meia := Vector2(float(pegada[0]) * _s.randf_range(0.88, 1.12), float(pegada[1]) * _s.randf_range(0.9, 1.08)) / 2.0
	_fila += 1
	if not _cabe(c, meia, giro, _fila, vao_minimo):
		return false
	_guardar_casa(c, meia, giro, _fila)
	return true


func _casa_em(c: Vector2, giro: float, meia: Vector2, _q: int) -> void:
	_fila += 1
	_guardar_casa(c, meia, giro, _fila)
	p.casas[-1]["fixa"] = true


## Sobrou casa? Saem as mais afastadas da praça, e o lugar delas vira horta.
func _sobras() -> void:
	var n := int(_r["casas"])
	var o: Vector2 = p.praca["c"]
	while p.casas.size() > n:
		var qual := -1
		var pior := -INF
		for i in p.casas.size():
			var c := p.casas[i]
			if c.has("fixa"):
				continue
			var nota := ((c["c"] as Vector2) - o).length() * (0.75 + 0.5 * float(int(c["semente"]) % 100) / 100.0)
			if nota > pior:
				pior = nota
				qual = i
		var fora := p.casas[qual]
		p.casas.remove_at(qual)
		p.pecas.append({"oque": "horta", "c": fora["c"], "meia": (fora["meia"] as Vector2) * 0.86, "giro": fora["giro"], "alto": 0.5, "solido": false, "semente": fora["semente"]})


func _numerar_casas() -> void:
	for i in p.casas.size():
		p.casas[i]["id"] = i
		p.casas[i]["q"] = p.quarteirao_em(p.casas[i]["c"])
		p.pecas.append(p.casas[i])


# --- marcos avulsos ---

func _por(oque: String, c: Vector2, meia: Vector2, giro: float, alto: float, solido := true) -> void:
	_fixos.append({"c": c, "meia": meia, "giro": giro, "fila": -3})
	p.pecas.append({"oque": oque, "c": c, "meia": meia, "giro": giro, "alto": alto, "solido": solido, "semente": _s.randi()})


## Igreja ou capela com a frente para a praça, no melhor lado que couber.
func _igreja(oque: String, meia: Vector2, alto: float) -> void:
	var o: Vector2 = p.praca["c"]
	var raio := float(p.praca["r"])
	for passo in 12:
		for i in 24:
			var a := -PI / 2.0 + (i + 1 >> 1) * (1.0 if i % 2 else -1.0) * TAU / 24.0
			var d := Vector2(cos(a), sin(a))
			var c := o + d * (raio + meia.y + 0.4 + passo * 0.7)
			var giro := atan2(-d.x, -d.y)
			if _cabe(c, meia, giro, -9, 1.0):
				_por(oque, c, meia, giro, alto)
				return


## No ponto pedido ou no primeiro lugar que couber em volta dele.
func _por_perto(oque: String, alvo: Vector2, meia: Vector2, giro: float, alto: float) -> void:
	for r in 14:
		for i in 12:
			var c := alvo + _polar(i * TAU / 12.0, r * 0.7)
			if _cabe(c, meia, giro, -9, 0.4):
				_por(oque, c, meia, giro, alto)
				return


## Põe uma peça num ponto livre a uma distância do centro.
func _encostar(oque: String, meia: Vector2, alto: float, de: float, ate: float, solido := true) -> void:
	for i in 60:
		var c := _polar(_s.randf_range(0, TAU), _s.randf_range(de, ate))
		if absf(c.y) > p.tamanho.y / 2.0 - 2.0:
			continue
		var giro := _s.randf_range(0.0, TAU)
		if _cabe(c, meia, giro, -9, 1.6):
			_por(oque, c, meia, giro, alto, solido)
			return


func _na_praca(oque: String, meia: Vector2, alto: float, fracao: float) -> void:
	var o: Vector2 = p.praca["c"]
	var raio := float(p.praca["r"])
	for i in 40:
		var a := _s.randf_range(0, TAU)
		var c := o + Vector2(cos(a), sin(a)) * raio * (fracao if fracao > 0.0 else 0.72)
		var giro := atan2(o.x - c.x, o.y - c.y)
		var livre := true
		for r in p.ruas:
			livre = livre and Planta.ate_a_linha(c, r["pontos"]) > float(r["larg"]) / 2.0 + meia.x * 0.6
		for f in _fixos:
			livre = livre and Planta.vao(c, meia, giro, f["c"], f["meia"], f["giro"]) > 1.3
		if livre:
			_por(oque, c, meia, giro, alto)
			return


func _polar(a: float, r: float) -> Vector2:
	return Vector2(cos(a), sin(a)) * r


## Sorteia uma chave conforme os pesos: {"cal": 0.6, "granito": 0.4}.
func _escolher(pesos: Dictionary) -> String:
	var total := 0.0
	for k: String in pesos:
		total += float(pesos[k])
	var x := _s.randf() * total
	for k: String in pesos:
		x -= float(pesos[k])
		if x <= 0.0:
			return k
	return pesos.keys()[-1]


# --- pontos da luta ---

## Ponto na beira de uma rua (ou da praça), encostado, para não tapar a passagem.
func _na_beira(perto: Vector2, sobra: float) -> Vector2:
	var melhor := Vector2.INF
	var o: Vector2 = p.praca["c"]
	var beiras: Array[Vector2] = []
	for i in 20:
		beiras.append(o + _polar(i * TAU / 20.0, float(p.praca["r"]) - 1.4))
	for r in p.ruas:
		if float(r["larg"]) < 3.9:
			continue
		var l: PackedVector2Array = r["pontos"]
		for i in l.size() - 1:
			var n := (l[i + 1] - l[i]).normalized().orthogonal()
			for lado: float in [-1.0, 1.0]:
				beiras.append((l[i] + l[i + 1]) / 2.0 + n * lado * (float(r["larg"]) / 2.0 - sobra))
	for c in beiras:
		if melhor != Vector2.INF and c.distance_to(perto) >= melhor.distance_to(perto):
			continue
		var serve := true
		for f in _fixos:
			serve = serve and Planta.vao(c, Vector2.ONE * 0.3, 0.0, f["c"], f["meia"], f["giro"]) > (0.02 if f["fila"] > 0 else 0.9)
		for k in p.casas:
			serve = serve and Planta.porta_de(k).distance_to(c) > 1.5
		for e in p.entradas:
			serve = serve and c.distance_to(e["c"]) > 5.0
		# no cruzamento a peça ficaria no meio da outra rua
		for r in p.ruas:
			serve = serve and Planta.ate_a_linha(c, r["pontos"]) > float(r["larg"]) / 2.0 - sobra - 0.08
		if serve:
			melhor = c
	return melhor


func _marcos_e_sinos() -> void:
	for q in p.quarteiroes:
		var c := _na_beira(q["centro"], 0.6)
		if c == Vector2.INF:
			c = q["centro"]
		_por("marco", c, Vector2.ONE * 0.45, _s.randf_range(-0.2, 0.2), 2.2)
		p.pecas[-1]["q"] = q["id"]
		q["c"] = c
		if bool(_r["sino_de_rebate"]):
			var s := _na_beira((q["centro"] as Vector2) + _polar(_s.randf_range(0, TAU), 9.0), 0.5)
			if s != Vector2.INF:
				_por("sineta", s, Vector2.ONE * 0.4, _s.randf_range(-0.3, 0.3), 3.0)
				q["sino"] = s


## Barris, lenha e trastes junto às paredes de frente, só em rua larga.
func _trastes() -> void:
	var tipos: Array = _aspecto["trastes"]
	for casa in p.casas:
		if _s.randf() > float(_aspecto["trastes_por_casa"]):
			continue
		var meia: Vector2 = casa["meia"]
		var lado := -signf(float(casa["porta"]) + 0.001)
		var c := Planta.para_fora(casa, Vector2(lado * (meia.x - 0.55), meia.y + 0.42))
		var beira := INF
		for r in p.ruas:
			var d := Planta.ate_a_linha(c, r["pontos"])
			if d < float(r["larg"]) / 2.0:
				beira = minf(beira, d if float(r["larg"]) >= 3.9 else 0.0)
		if beira < 1.35:
			continue
		var livre := true
		for f in _fixos:
			livre = livre and (f["c"] == casa["c"] or Planta.vao(c, Vector2.ONE * 0.35, 0.0, f["c"], f["meia"], f["giro"]) > 1.0)
		for outra in p.casas:
			livre = livre and Planta.porta_de(outra).distance_to(c) > 1.2
		if livre:
			_por(tipos[_s.randi() % tipos.size()], c, Vector2.ONE * 0.34, casa["giro"], 0.8)


func _montar_terreno() -> void:
	var tam := p.tamanho + Vector2.ONE * BORDA_TERRENO * 2.0
	_terreno = TerrenoMundo.new(tam)
	for q in p.pecas:
		if q["solido"]:
			_terreno.por_caixa(_no_terreno(q["c"]), q["meia"], q["giro"])
	for t in p.tranqueiras:
		_terreno.por_tranqueira(t["id"], _no_terreno(t["c"]), Vector2(float(t["larg"]) / 2.0, 0.5), t["giro"])
	_terreno.pronto()


func _no_terreno(c: Vector2) -> Vector2:
	return Vector2(c.x + p.tamanho.x / 2.0 + BORDA_TERRENO, c.y - p.tamanho.y / 2.0 - BORDA_TERRENO)


func _em3(c: Vector2) -> Vector3:
	var q := _no_terreno(c)
	return Vector3(q.x, 0, q.y)


## Reparte os defensores por quarteirão e grupo, e acha onde cada um fica.
func _grupos() -> bool:
	var total := int(_r["defensores"])
	var nq := p.quarteiroes.size()
	var faixa: Array = _r["grupo"]
	var capatazes := int(_r["capatazes"])
	var ruas_do_q: Array = []
	for i in nq:
		ruas_do_q.append([])
	var marcas := _terreno.alcance(_em3(p.entradas[0]["c"]))
	for r in p.ruas:
		var curva := Curve2D.new()
		for c: Vector2 in r["pontos"]:
			curva.add_point(c)
		var s := 0.0
		while s < curva.get_baked_length():
			var c := curva.sample_baked(s)
			s += 1.7
			if _terreno.folga(_em3(c)) >= 1.15 and _terreno.alcancado(marcas, _em3(c)):
				ruas_do_q[p.quarteirao_em(c)].append(c)
	for i in 24:
		var c: Vector2 = (p.praca["c"] as Vector2) + _polar(i * TAU / 8.0, float(p.praca["r"]) * (0.2 + 0.3 * (i % 3)))
		if _terreno.folga(_em3(c)) >= 1.15:
			ruas_do_q[p.quarteirao_em(c)].append(c)
	for i in nq:
		var gente := floori(float(total) / nq) + (1 if i < total % nq else 0)
		var n := maxi(roundi(gente / ((float(faixa[0]) + float(faixa[1])) / 2.0)), ceili(gente / float(faixa[1])))
		var escolhidos: Array[Vector2] = []
		var opcoes: Array = ruas_do_q[i]
		if opcoes.size() < n:
			p.falha = "quarteirão %d sem lugar para %d grupos" % [i, n]
			return false
		for k in n:
			var melhor := Vector2.INF
			var nota := -INF
			for c: Vector2 in opcoes:
				var perto := 30.0
				for outro in escolhidos:
					perto = minf(perto, c.distance_to(outro))
				for e in p.entradas:
					perto = minf(perto, c.distance_to(e["c"]) * 1.2)
				for o in p.quarteiroes:
					for g: Dictionary in o["grupos"]:
						perto = minf(perto, c.distance_to(g["posto"]))
				perto -= 0.25 * c.distance_to(p.quarteiroes[i]["centro"])
				if perto > nota:
					nota = perto
					melhor = c
			escolhidos.append(melhor)
		for k in n:
			var tam := floori(float(gente) / n) + (1 if k < gente % n else 0)
			var g := {"id": "%s_q%d_g%d" % [p.id, i + 1, k + 1], "posto": escolhidos[k], "membros": [], "portas": _portas_perto(escolhidos[k])}
			for c in _em_volta(escolhidos[k], tam):
				(g["membros"] as Array).append({"c": c, "capataz": false})
			if (g["membros"] as Array).size() != tam:
				p.falha = "grupo sem lugar"
				return false
			(p.quarteiroes[i]["grupos"] as Array).append(g)
	# os capatazes, um por grupo, rodando pelos quarteirões
	for k in capatazes:
		var q := p.quarteiroes[k % nq]
		var g: Dictionary = q["grupos"][(k / nq) % (q["grupos"] as Array).size()]
		g["membros"][0]["capataz"] = true
	var guarda := _em_volta(p.praca["c"], int(Dados.tabela("mundo")["conquista"]["chefe"]["guarda"]) + 1)
	if guarda.is_empty():
		return false
	p.chefe = {"tipo": _r["chefe"], "c": guarda[0], "guarda": guarda.slice(1)}
	return true


func _em_volta(c: Vector2, quantos: int) -> Array[Vector2]:
	var saida: Array[Vector2] = []
	var gira := _s.randf_range(0, TAU)
	for r: float in [0.0, 1.3, 2.3, 3.2, 4.2, 5.4]:
		for i in 10:
			if saida.size() == quantos:
				return saida
			var q := c + _polar(gira + i * TAU / 10.0, r)
			if _terreno.folga(_em3(q)) < 0.45 or not _terreno.livre(_em3(q)) or not _terreno.em_reta(_em3(c), _em3(q)):
				continue
			if saida.all(func(o: Vector2) -> bool: return o.distance_to(q) >= 1.15):
				saida.append(q)
	return saida


## Portas por onde sai o reforço: a 9 m ou mais do posto, as mais perto primeiro.
func _portas_perto(c: Vector2) -> Array[Vector2]:
	var minimo := float(Dados.tabela("mundo")["conquista"]["reforco_de_porta"]["porta_a_pelo_menos"])
	var todas: Array[Vector2] = []
	for casa in p.casas:
		var d := Planta.porta_de(casa)
		if d.distance_to(c) >= minimo:
			todas.append(d)
	todas.sort_custom(func(a: Vector2, b: Vector2) -> bool: return a.distance_squared_to(c) < b.distance_squared_to(c))
	return todas.slice(0, 5)


## O prêmio do quarteirão nasce ao pé do marco, num ponto livre.
func _baus(marcas: PackedByteArray) -> void:
	for q in p.quarteiroes:
		for i in 30:
			var c: Vector2 = (q["c"] as Vector2) + _polar(i * TAU / 10.0 + 0.3, 1.5 + 0.7 * floorf(i / 10.0))
			if _terreno.folga(_em3(c)) >= 0.7 and _terreno.alcancado(marcas, _em3(c)):
				q["bau"] = c
				break


func _tudo_alcancado() -> bool:
	var marcas := _terreno.alcance(_em3(p.entradas[0]["c"]))
	_baus(marcas)
	var pontos: Array[Vector2] = [p.praca["c"], p.chefe["c"]]
	for e in p.entradas:
		pontos.append(e["c"])
	for c in p.casas:
		pontos.append(Planta.porta_de(c))
	for q in p.quarteiroes:
		pontos.append(q["c"])
		pontos.append(q["bau"])
		for g: Dictionary in q["grupos"]:
			for m: Dictionary in g["membros"]:
				pontos.append(m["c"])
	for c in pontos:
		if not _terreno.alcancado(marcas, _em3(c)):
			p.falha = "sem caminho até %s" % c
			return false
	return true


# --- para o mundo ---

func _levar(centro: Vector2) -> void:
	p.centro = centro
	for lista: Array in [p.pecas, p.entradas, p.tranqueiras]:
		for q: Dictionary in lista:
			q["c"] = (q["c"] as Vector2) + centro
	p.praca["c"] = (p.praca["c"] as Vector2) + centro
	for r in p.ruas:
		var l: PackedVector2Array = r["pontos"]
		for i in l.size():
			l[i] += centro
		r["pontos"] = l
	for q in p.quarteiroes:
		for campo: String in ["centro", "c", "bau"]:
			q[campo] = (q[campo] as Vector2) + centro
		if q["sino"] != Vector2.INF:
			q["sino"] = (q["sino"] as Vector2) + centro
		for g: Dictionary in q["grupos"]:
			g["posto"] = (g["posto"] as Vector2) + centro
			for m: Dictionary in g["membros"]:
				m["c"] = (m["c"] as Vector2) + centro
			var portas: Array = g["portas"]
			for i in portas.size():
				portas[i] = (portas[i] as Vector2) + centro
	if not p.chefe.is_empty():
		p.chefe["c"] = (p.chefe["c"] as Vector2) + centro
		var guarda: Array = p.chefe["guarda"]
		for i in guarda.size():
			guarda[i] = (guarda[i] as Vector2) + centro
