class_name TracoDaGaleria
extends RefCounted
## O que veste cada sala da galeria: escoras, lumes, ferramentas, entulho e o que é só dela. Nada disto se pisa nem trava ninguém: o
## que tem corpo está em `pecas` de masmorras.json. Fica tudo encostado à rocha ou rente ao chão.
## As paredes de oeste e de norte são as que a câmera vê de frente: levam as tochas. As outras duas são baixas: levam candeias em cima.

const TOCHA := Vector3(1.5, 1.04, 0.66)
const VELA := Vector3(1.35, 1.0, 0.66)
const FORJA := Vector3(1.75, 0.8, 0.44)
const ADEGA := {"oque": "da_adega"}
## O fim da tarde, pelas frestas do celeiro.
const TARDE := Vector3(1.3, 0.95, 0.56)
const CISTERNA := {"oque": "da_cisterna"}
const LUAR := Vector3(0.66, 0.84, 1.0)
const DIA := Vector3(0.62, 0.78, 1.0)
## A penumbra de cada sala e quanto musgo lá cresce. As passagens são as mais escuras.
const FUNDO := {
	"boca": {"luz": Vector3(0.52, 0.53, 0.58), "musgo": 0.0},
	"paiol": {"luz": Vector3(0.55, 0.5, 0.45), "musgo": 0.0},
	"velas": {"luz": Vector3(0.45, 0.44, 0.5), "musgo": 0.0},
	"poco": {"luz": Vector3(0.5, 0.6, 0.65), "musgo": 1.0},
	"forja": {"luz": Vector3(0.5, 0.44, 0.42), "musgo": 0.0},
	"rampa": {"luz": Vector3(0.52, 0.48, 0.47), "musgo": 0.0},
	"toneis": {"luz": Vector3(0.5, 0.44, 0.42), "musgo": 0.0},
	"chaves": {"luz": Vector3(0.48, 0.44, 0.44), "musgo": 0.0},
	"ladeira": {"luz": Vector3(0.46, 0.44, 0.47), "musgo": 0.0},
	"adega": {"luz": Vector3(0.6, 0.52, 0.48), "musgo": 0.0},
	"eira": {"luz": Vector3(0.62, 0.52, 0.43), "musgo": 0.0},
	"currais": {"luz": Vector3(0.58, 0.49, 0.42), "musgo": 0.0},
	"carro": {"luz": Vector3(0.56, 0.47, 0.41), "musgo": 0.0},
	"costas": {"luz": Vector3(0.55, 0.45, 0.4), "musgo": 0.0},
	"celeiro": {"luz": Vector3(0.62, 0.52, 0.44), "musgo": 0.0},
	"tanque": {"luz": Vector3(0.56, 0.58, 0.64), "musgo": 0.0},
	"comportas": {"luz": Vector3(0.57, 0.59, 0.66), "musgo": 0.0},
	"braseiros": {"luz": Vector3(0.53, 0.54, 0.61), "musgo": 0.0},
	"mare": {"luz": Vector3(0.58, 0.62, 0.7), "musgo": 0.0},
	"cisterna": {"luz": Vector3(0.53, 0.54, 0.62), "musgo": 0.0},
	"": {"luz": Vector3(0.34, 0.32, 0.33), "musgo": 0.0}}

var g: Galeria
var s: Dictionary
var r: Rect2
var _sorte := RandomNumberGenerator.new()
## Intervalos das duas paredes altas, sem portas nem bocas. Oeste conta de sul para norte; norte, de oeste para leste.
var _esteios: Array[Vector3] = []


static func fundo_de(da: Galeria, c: Vector2) -> Dictionary:
	for q in da.salas:
		if (q["caixa"] as Rect2).has_point(c):
			return FUNDO[q["id"]]
	return FUNDO[""]


static func vestir(da: Galeria, sala: Dictionary) -> void:
	var t := TracoDaGaleria.new()
	t.g = da
	t.s = sala
	t.r = sala["caixa"]
	t._sorte.seed = hash([da.semente, sala["id"]])
	if da.regra.has("fardo"):
		t._tabuado()
	elif da.regra.has("parede"):
		t._arcadas()
	else:
		t._paredes()
	t._candeias()
	t._portas()
	t.call("_" + String(sala["id"]))


# --- pôr ---

func _por(que: String, c: Vector2, giro := 0.0, mais := {}) -> void:
	var q := {"oque": "da_galeria", "que": que, "c": c, "meia": Vector2(0.3, 0.3), "giro": giro, "alto": 0.05, "solido": false, "semente": _sorte.randi(), "sala": s["id"]}
	q.merge(mais, true)
	g.pecas.append(q)


func _luz(c: Vector2, raio: float, cor: Vector3) -> void:
	g.lumes.append({"c": c, "raio": raio, "luz": cor, "caixa": r})


## Uma chama de verdade: pé, meia largura, altura, e quanto clarão deixa na parede.
func _fogo(pe: Vector3, meia: float, alto: float, clarao := 0.0, fagulhas := 0) -> void:
	(s["fogos"] as Array).append({"pe": pe, "meia": meia, "alto": alto, "clarao": clarao, "fagulhas": fagulhas})


## Um ponto da parede de oeste (a contar de sul) ou da de norte (a contar de oeste), a `fora` metros da rocha.
func _na_parede(norte: bool, ao_longo: float, fora: float) -> Vector2:
	return Vector2(r.position.x + ao_longo, r.position.y + fora) if norte else Vector2(r.position.x + fora, r.end.y - ao_longo)


static func _giro(norte: bool) -> float:
	return 0.0 if norte else PI / 2.0


## Troços sem portas nem bocas: [de, até].
func _trocos(norte: bool) -> Array[Vector2]:
	var comp := r.size.x if norte else r.size.y
	var vao := -1.0
	var meio := 2.5
	if norte and s.has("norte"):
		vao = (s["norte"] as Vector2).x - r.position.x
	elif not norte and s["regra"]["bocas"]:
		vao = float(g.regra["planta"]["boca_a_m"])
		meio = float(g.regra["planta"]["boca_larg"]) / 2.0 + 0.3
	var saida: Array[Vector2] = []
	if vao < 0.0:
		saida.append(Vector2(0.3, comp - 0.3))
		return saida
	for t: Vector2 in [Vector2(0.3, vao - meio), Vector2(vao + meio, comp - 0.3)]:
		if t.y - t.x > 1.2:
			saida.append(t)
	return saida


## Escoras de castanho a segurar a rocha, e uma tocha em esteio sim, esteio não.
func _paredes() -> void:
	for norte: bool in [false, true]:
		var n := 0
		for t in _trocos(norte):
			if norte and s["id"] == "forja":  # a meio fica a fornalha
				continue
			var vaos := maxi(roundi((t.y - t.x) / 3.1), 1)
			var passo := (t.y - t.x) / vaos
			for i in vaos + 1:
				var onde := t.x + passo * i
				_por("escora", _na_parede(norte, onde, 0.0), _giro(norte), {"vao": passo if i < vaos else 0.0, "tabuado": s["id"] == "paiol" or _sorte.randf() < 0.22})
				n += 1
				if n % 2 == 0:
					_tocha(norte, onde)
			_pe_da_parede(norte, t)


func _tocha(norte: bool, onde: float) -> void:
	_por("tocha", _na_parede(norte, onde, 0.0), _giro(norte))
	var c := _na_parede(norte, onde, 0.62)
	_fogo(Vector3(c.x, 1.62, c.y), 0.2, 0.62, 1.15, 2)
	_luz(_na_parede(norte, onde, 1.0), 6.6, TOCHA)


## Ferramentas encostadas e pedra que foi caindo.
func _pe_da_parede(norte: bool, t: Vector2) -> void:
	var onde := t.x + 1.0
	while onde < t.y - 0.6:
		var dado := _sorte.randf()
		var de_obra: bool = s["id"] in ["boca", "paiol", "forja"]
		if dado < 0.5:
			_por("entulho", _na_parede(norte, onde, 0.3), _giro(norte))
		elif dado < 0.78 and de_obra:
			_por("ferramentas", _na_parede(norte, onde, 0.0), _giro(norte))
		onde += _sorte.randf_range(1.5, 2.6)


## Nas paredes baixas, a de leste e a de sul: candeias de azeite pousadas em cima.
func _candeias() -> void:
	var comp := r.size.y
	for a: float in [3.4, comp - 3.6]:
		_candeia(Vector2(r.end.x + 0.24, r.end.y - a))
	for x: float in [5.0, r.size.x - 5.0]:
		if absf(r.position.x + x - (s["sul"] as Vector2).x) > 2.6:
			_candeia(Vector2(r.position.x + x, r.end.y + 0.24))


func _candeia(c: Vector2) -> void:
	_por("candeia", c, _sorte.randf() * TAU)
	_fogo(Vector3(c.x, 0.86, c.y), 0.05, 0.17, 0.5)
	_luz(c.lerp(r.get_center(), 0.06), 4.6, VELA * 0.8)


## Os dois prumos e a verga por onde se passa à sala seguinte, e uma candeia à porta por onde se entra.
func _portas() -> void:
	var de_pedra := g.regra.has("parede") and not g.regra.has("fardo")
	if s["id"] not in ["boca", "rampa"]:  # ali é o dia que entra
		_candeia((s["sul"] as Vector2) + Vector2(2.3, 0.3))
		_luz((s["sul"] as Vector2) + Vector2(0, -1.4), 5.0, VELA * 0.45)
	if s.has("norte"):
		_por("arco_de_passagem" if de_pedra else "portico", s["norte"], 0.0, {"larg": float(g.regra["planta"]["passagem_larg"])}.merged({"oque": "da_adega"} if de_pedra else {}))
		_por("lampiao", (s["norte"] as Vector2) + Vector2(-1.55, 0.3))
		var c := (s["norte"] as Vector2) + Vector2(-1.55, 0.34)
		_fogo(Vector3(c.x, 1.78, c.y), 0.05, 0.16, 0.6)
		_luz(c + Vector2(1.2, 0.2), 4.0, VELA * 0.7)


# --- o que é só de cada sala ---

## Por onde a pedra saía: os carris da zorra, e o dia a entrar atrás dele.
func _boca() -> void:
	var de: Vector2 = s["sul"]
	var ate: Vector2 = s["norte"]
	var zorra := Vector2.INF
	var rumo := Vector2.UP
	for q in g.pecas:
		if q["oque"] == "zorra" and r.has_point(q["c"]):
			zorra = q["c"]
			rumo = Vector2.from_angle(-float(q["giro"]))
	if zorra == Vector2.INF:
		return
	if rumo.y > 0.0:
		rumo = -rumo
	var linha := PackedVector2Array([de + Vector2(0, 3.4)])
	_curva(linha, de + Vector2(0, 0.0), Vector2(0, -9.0), zorra, rumo * 9.0)
	_curva(linha, zorra, rumo * 7.0, ate, Vector2(0, -7.0))
	linha.append(ate + Vector2(0, -5.6))
	_carris(linha)
	s["feixes"] = [[de + Vector2(-0.4, 0.4), 1.5, 0.2], [de + Vector2(0.9, -1.0), 0.8, 0.13]]
	_luz(de + Vector2(0, 0.6), 7.5, DIA * 1.25)


func _curva(linha: PackedVector2Array, a: Vector2, va: Vector2, b: Vector2, vb: Vector2) -> void:
	for i in 9:
		var t := i / 9.0
		var t2 := t * t
		var t3 := t2 * t
		linha.append(a * (2 * t3 - 3 * t2 + 1) + va * (t3 - 2 * t2 + t) + b * (-2 * t3 + 3 * t2) + vb * (t3 - t2))


func _carris(linha: PackedVector2Array) -> void:
	for i in range(0, linha.size() - 1, 4):
		_por("carris", linha[i], 0.0, {"linha": linha.slice(i, mini(i + 5, linha.size()))})


## O armazém: paredes forradas de tábua, lanças na parede e panos da vila.
func _paiol() -> void:
	for norte: bool in [false, true]:
		for t in _trocos(norte):
			var onde := t.x + 1.55
			var i := 0
			while onde < t.y - 1.0:
				_por("armeiro" if i % 2 == 0 else "pano_na_parede", _na_parede(norte, onde, 0.0), _giro(norte))
				onde += 3.1
				i += 1
	_luz(r.get_center(), 8.0, VELA * 0.42)
	for q: Vector2 in [Vector2(-3.5, 3.0), Vector2(4.5, 15.0), Vector2(3.5, 4.6)]:
		_por("tabuas", r.position + Vector2(r.size.x / 2.0 + q.x, r.size.y - q.y), _sorte.randf() * PI)


## Onde se vinha rezar antes de descer: velas em toda a beira, e nichos na rocha.
func _velas() -> void:
	for norte: bool in [false, true]:
		for t in _trocos(norte):
			var onde := t.x + 1.5
			while onde < t.y - 0.8:
				_por("nicho", _na_parede(norte, onde, 0.0), _giro(norte))
				var c := _na_parede(norte, onde, 0.3)
				for v: Vector2 in [Vector2(-0.24, 0.1), Vector2(0.02, 0.19), Vector2(0.25, 0.08)]:
					var o := c + v.x * (Vector2.RIGHT if norte else Vector2.UP)
					_fogo(Vector3(o.x, 1.0 + v.y, o.y), 0.035, 0.12)
				_luz(_na_parede(norte, onde, 0.7), 2.8, VELA * 0.62)
				onde += 3.1
	for k in 7:
		var beira := Vector2(_sorte.randf_range(1.5, r.size.x - 1.5), 0.5) if k % 2 == 0 else Vector2(r.size.x - 0.5, _sorte.randf_range(1.5, r.size.y - 1.5))
		var c := r.position + beira
		if s.has("norte") and c.distance_to(s["norte"]) < 2.8 or (s["bocas"] as Array).any(func(b: Vector3) -> bool: return Vector2(b.x, b.z).distance_to(c) < 3.6):
			continue
		var giro := _sorte.randf() * TAU
		_por("velas_no_chao", c, giro)
		for i in CasarioNovo.VELAS_DE_COVA.size():
			if i % 3 != 2:
				var o := Transform3D(Basis(Vector3.UP, giro), Vector3(c.x, 0, c.y)) * (CasarioNovo.VELAS_DE_COVA[i] * 1.6)
				_fogo(o + Vector3(0, CasarioNovo._alto_da_vela(i), 0), 0.035, 0.12, 0.0)
		_luz(c, 2.6, VELA * 0.7)


## A única sala com água: pinga do alto, e por ali entra um fio de dia frio.
func _poco() -> void:
	var c := Vector2.ZERO
	var n := 0
	for q in g.pecas:
		if q["oque"] == "muro_baixo" and r.has_point(q["c"]):
			c += q["c"]
			n += 1
	if n == 0:
		return
	c /= n
	_por("sarilho", c)
	s["feixes"] = [[c + Vector2(0.2, 0.2), 1.3, 0.24], [c + Vector2(-0.9, -0.5), 0.6, 0.16]]
	_luz(c, 6.5, Vector3(0.62, 0.86, 1.0) * 1.15)
	s["aguas"] = [[c, Vector2(1.5, 1.5), 1.0], [c + Vector2(-5.6, 2.6), Vector2(1.9, 0.9), 0.85], [c + Vector2(4.9, -4.6), Vector2(1.5, 1.0), 0.85], [c + Vector2(6.8, 4.8), Vector2(1.3, 0.9), 0.8], [c + Vector2(-7.0, -5.2), Vector2(1.8, 1.0), 0.85]]


## A fornalha do Cravo na parede do fundo, e o lume a tingir a sala.
func _forja() -> void:
	var c := _na_parede(true, r.size.x / 2.0, 0.0)
	_por("fornalha", c)
	for x: float in [-0.84, -0.42, 0.0, 0.42, 0.84]:
		_fogo(Vector3(c.x + x, 0.42, c.y + 0.5), 0.27, 1.15 - 0.45 * absf(x), 0.0, 3)
	_luz(c + Vector2(0, 0.9), 8.5, FORJA * 0.82)
	for x: float in [3.0, 4.6, 7.4, 9.0, 15.0, 16.6, 19.4, 21.0]:
		_por("escora", _na_parede(true, x, 0.0), 0.0, {"vao": 1.6 if x in [3.0, 7.4, 15.0, 19.4] else 0.0, "tabuado": false})
	for x: float in [4.6, 19.4]:
		_tocha(true, x)
	_por("ferros", _na_parede(true, 8.2, 0.0))
	_por("ferros", _na_parede(true, 15.8, 0.0))
	for q in g.pecas:
		if q["oque"] == "fogueira" and r.has_point(q["c"]):
			_luz(q["c"], 6.0, FORJA * 0.55)
			_fogo(Vector3(q["c"].x, 0.1, q["c"].y), 0.5, 1.5, 0.0, 9)


# --- as adegas ---

## Paredes de cantaria: arcos cegos de pilar em pilar, uma candeia em pilar sim, pilar não, e pipas deitadas dentro dos arcos.
func _arcadas() -> void:
	for norte: bool in [false, true]:
		var n := 0
		for t in _trocos(norte):
			var de := t.x + 0.1
			var vaos := maxi(roundi((t.y - t.x) / 3.3), 1)
			var passo := (t.y - t.x - 0.2) / vaos
			for i in vaos + 1:
				_por("arco", _na_parede(norte, de + passo * i, 0.0), _giro(norte), ADEGA.merged({"vao": passo if i < vaos else 0.0}))
				n += 1
				if n % 2 == 0:
					_candeia_na_parede(norte, de + passo * i)
				if i < vaos and not g.regra.has("agua") and (i % 2 == 0 or s["id"] == "toneis") and not (norte and s["id"] == "adega"):
					_por("pipas_de_topo", _na_parede(norte, de + passo * (i + 0.5), 0.0), _giro(norte), ADEGA.merged({"quantas": 2, "raio": 0.52}))


func _candeia_na_parede(norte: bool, onde: float) -> void:
	_por("candeia_na_parede", _na_parede(norte, onde, 0.0), _giro(norte), ADEGA)
	var c := _na_parede(norte, onde, 0.6)
	_fogo(Vector3(c.x, 1.8, c.y), 0.075, 0.3, 1.0)
	_luz(_na_parede(norte, onde, 1.0), 6.4, TOCHA * 0.88)


## Por onde as pipas descem: o dia atrás dele.
func _rampa() -> void:
	var de: Vector2 = s["sul"]
	s["feixes"] = [[de + Vector2(-0.4, 0.4), 1.5, 0.2], [de + Vector2(0.9, -1.0), 0.8, 0.13]]
	_luz(de + Vector2(0, 0.6), 7.5, DIA * 1.25)


func _toneis() -> void:
	_luz(r.get_center(), 9.0, VELA * 0.34)


func _chaves() -> void:
	_luz(r.get_center(), 9.0, VELA * 0.34)


## Tábuas soltas por onde as pipas já passaram muitas vezes.
func _ladeira() -> void:
	_luz(r.get_center(), 9.0, VELA * 0.34)
	for x: float in [3.0, 8.5, 15.0, 20.5]:
		_por("tabuas", r.position + Vector2(x, r.size.y / 2.0 + _sorte.randf_range(-2.0, 2.0)), PI / 2.0 + _sorte.randf_range(-0.2, 0.2))


## Os tonéis grandes do Cepo na parede do fundo.
func _adega() -> void:
	for x: float in [3.9, 8.0, 12.0, 16.0, 20.1]:
		_por("pipas_de_topo", _na_parede(true, x, 0.0), 0.0, ADEGA.merged({"quantas": 1, "raio": 1.0}))
	_luz(_na_parede(true, r.size.x / 2.0, 1.2), 8.0, VELA * 0.6)
	_luz(r.get_center(), 9.0, VELA * 0.34)


# --- o celeiro ---

## Paredes de tábua de prumo em prumo, uma candeia em prumo sim, prumo não, molhos de palha ao pé, e o sol da tarde a entrar pelas frestas.
func _tabuado() -> void:
	for norte: bool in [false, true]:
		var n := 0
		for t in _trocos(norte):
			var vaos := maxi(roundi((t.y - t.x) / 3.1), 1)
			var passo := (t.y - t.x) / vaos
			for i in vaos + 1:
				var onde := t.x + passo * i
				_por("escora", _na_parede(norte, onde, 0.0), _giro(norte), {"vao": passo if i < vaos else 0.0, "tabuado": true})
				n += 1
				if n % 2 == 0:
					_candeia_na_parede(norte, onde)
				elif i < vaos:
					g.pecas.append({"oque": "molho", "c": _na_parede(norte, onde + passo * 0.5, 0.55), "meia": Vector2(0.45, 0.3), "giro": _giro(norte) + _sorte.randf_range(-0.4, 0.4), "alto": 0.7, "solido": false, "semente": _sorte.randi()})
	# de oeste, que é de onde o sol vem
	for k in 3:
		var c := Vector2(r.position.x + 2.0 + 1.1 * (k % 2), r.end.y - r.size.y * (0.2 + 0.3 * k))
		(s.get_or_add("feixes", []) as Array).append([c, 0.55, 0.15])
		_luz(c + Vector2(0.8, 0.2), 3.4, TARDE * 0.55)
	_luz(r.get_center(), 10.0, TARDE * 0.3)


func _eira() -> void:
	var de: Vector2 = s["sul"]
	(s["feixes"] as Array).append([de + Vector2(-0.3, 0.4), 1.4, 0.2])
	_luz(de + Vector2(0, 0.6), 7.5, TARDE)


func _currais() -> void:
	pass


func _carro() -> void:
	pass


func _costas() -> void:
	pass


func _celeiro() -> void:
	_luz(_na_parede(true, r.size.x / 2.0, 1.2), 8.0, VELA * 0.6)


# --- a cisterna ---

## As beiras de cantaria dos tanques, a obra de cada comporta, e a pedra molhada lá dentro.
func _tanques() -> void:
	for q: Dictionary in s["tanques"]:
		var c: Rect2 = q["caixa"]
		for norte_sul: bool in [true, false]:
			for fim: bool in [false, true]:
				var linha := (c.end if fim else c.position).y if norte_sul else (c.end if fim else c.position).x
				var parede := (r.end if fim else r.position).y if norte_sul else (r.end if fim else r.position).x
				if absf(linha - parede) < 0.3:  # ali já é a parede da sala
					continue
				var comp := c.size.x if norte_sul else c.size.y
				var n := ceili(comp / 3.0)
				for i in n:
					var ao_longo := (i + 0.5) * comp / n
					var onde := Vector2(c.position.x + ao_longo, linha + (0.14 if fim else -0.14)) if norte_sul else Vector2(linha + (0.14 if fim else -0.14), c.position.y + ao_longo)
					_por("beira", onde, 0.0 if norte_sul else PI / 2.0, CISTERNA.merged({"comp": comp / n}))
		if q["fundo"]:  # um raso vazio tem de se ler seco: molhado, parecia já cheio
			(s["molhados"] as Array).append([c.get_center(), c.size / 2.0 - Vector2(0.3, 0.3), 0.55])
	for q: Dictionary in s["rodas"]:
		_por("comporta", q["c"], float(q["giro"]), CISTERNA)
	# ao pé das paredes a laje escorre: pedra molhada, e não musgo, que aqui o verde se confundia com o dele
	(s["molhados"] as Array).append([Vector2(r.position.x + 0.9, r.get_center().y), Vector2(0.9, r.size.y / 2.0), 0.5])
	(s["molhados"] as Array).append([Vector2(r.get_center().x, r.position.y + 0.9), Vector2(r.size.x / 2.0, 0.9), 0.5])


func _tanque() -> void:
	_tanques()
	var de: Vector2 = s["sul"]
	s["feixes"] = [[de + Vector2(-0.3, 0.2), 1.3, 0.16]]
	_luz(de + Vector2(0, 0.4), 6.5, DIA * 0.9)
	_luz(r.get_center(), 9.0, LUAR * 0.3)


func _comportas() -> void:
	_tanques()
	_luz(r.get_center(), 10.0, LUAR * 0.28)


func _braseiros() -> void:
	_tanques()
	_luz(r.get_center(), 9.0, LUAR * 0.22)


func _mare() -> void:
	_tanques()
	s["feixes"] = [[r.get_center() + Vector2(-4.0, -3.0), 1.0, 0.16], [r.get_center() + Vector2(3.5, 5.5), 0.8, 0.14]]
	_luz(r.get_center() + Vector2(-4.0, -3.0), 5.5, LUAR * 0.8)
	_luz(r.get_center() + Vector2(3.5, 5.5), 5.0, LUAR * 0.7)


func _cisterna() -> void:
	_tanques()
	_luz(_na_parede(true, r.size.x / 2.0, 1.2), 8.0, VELA * 0.5)
	_luz(r.get_center(), 9.0, LUAR * 0.3)
