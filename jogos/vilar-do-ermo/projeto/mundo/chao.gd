class_name Chao
extends RefCounted
## O chão de um bloco de 20 m: grade de 1 m, com a cor da paisagem no vértice e uma segunda camada
## (calçada, lavoura ou laje) por cima. Feito linha a linha, para caber em pedaços de quadro.
## O leito do rio desce no mesmo chão; a água é do `Blocos`.

const CORES := {"centeio": Color(0.47, 0.425, 0.32), "castanhal": Color(0.42, 0.33, 0.255), "varzea": Color(0.33, 0.365, 0.27),
	"charneca": Color(0.4, 0.375, 0.36), "serra_de_pedra": Color(0.455, 0.465, 0.485)}
const QUINTAL := Color(0.41, 0.385, 0.315)
const TERRA := Color(0.475, 0.43, 0.37)
const LAMA := Color(0.36, 0.325, 0.285)
const LEITO := Color(0.2, 0.19, 0.16)
const CASCALHO := Color(0.5, 0.485, 0.45)
const CINZA := Color(0.2, 0.185, 0.18)
const LADO := 20
const CALCADA := 1
const LAVOURA := 8
const LAJE := 9
const METROS := {CALCADA: 2.6, LAVOURA: 3.0, LAJE: 2.6}
## Sorteio do que cresce rente ao chão em cada paisagem: capim (0 a 1), cor do capim, folha caída (0 a 1).
const RENTE := {"centeio": [0.6, Color(0.55, 0.46, 0.26), 0.05], "castanhal": [0.25, Color(0.36, 0.34, 0.18), 1.0], "varzea": [1.0, Color(0.36, 0.42, 0.22), 0.1],
	"charneca": [0.55, Color(0.45, 0.4, 0.27), 0.0], "serra_de_pedra": [0.2, Color(0.42, 0.42, 0.33), 0.0]}

var regiao: Regiao
var massa := PedreiroMundo.Massa.new()
var _canto := Vector2.ZERO
var _linha := 0
var _cor := PackedColorArray()
var _onde := PackedVector3Array()
var _peso: Array[PackedFloat32Array] = []
var _uv_lavoura := PackedVector2Array()
# o que passa por este bloco
var _tiras: Array[Dictionary] = []
var _discos: Array[Dictionary] = []
var _caixas: Array[Dictionary] = []
var _campos: Array[Dictionary] = []
var _lugar: Planta
var _vaus: Array[Vector2] = []
## Cenário novo: o lugar que manda neste bloco (vazio = o chão de sempre), a pele e a camada dela.
var pele: PeleDoChao
var camada_da_pele := -1
var _novo: Dictionary = {}
var _a_tingir: Array[Callable] = []


func _init(da_regiao: Regiao) -> void:
	regiao = da_regiao


func comecar(bloco: Vector2i) -> void:
	_canto = Vector2(bloco.x, -bloco.y) * LADO
	_linha = 0
	massa = PedreiroMundo.Massa.new()
	_cor.clear()
	_onde.clear()
	_uv_lavoura.clear()
	_peso = [PackedFloat32Array(), PackedFloat32Array(), PackedFloat32Array()]
	_tiras.clear()
	_discos.clear()
	_caixas.clear()
	_campos.clear()
	_vaus.clear()
	_lugar = null
	var fora := Rect2(_canto - Vector2(0, LADO), Vector2(LADO, LADO)).grow(7.0)
	_a_tingir.clear()
	camada_da_pele = -1
	_novo = Relevo.lugar_de(regiao, _canto + Vector2(LADO, -LADO) / 2.0, LADO * 0.71) if pele else {}
	for e in regiao.estradas:
		_guardar_tira(e["pontos"], e["larg"], "terra", fora, false)
	for l in regiao.lugares:
		if not l.retangulo().grow(10.0).intersects(fora):
			continue
		_lugar = l
		for r in l.ruas:
			_guardar_tira(r["pontos"], r["larg"], r["piso"], fora, float(r["larg"]) > 9.0)
		_discos.append({"c": l.praca["c"], "r": l.praca["r"], "piso": l.praca["piso"]})
	for l in regiao.locais.lista:
		if l == _novo:
			continue  # o chão dele é a pele
		if fora.grow(float(l["raio"])).has_point(l["c"]):
			_discos.append({"c": l["c"], "r": float(l["raio"]) * (0.62 if l["piso"] == "laje" else 0.95), "piso": l["piso"]})
	if regiao.id == "vale_do_ermo" and fora.grow(18.0).has_point(regiao.inicio):
		_discos.append({"c": regiao.inicio + Vector2(1, 0), "r": 9.0, "piso": "adro"})
	for q: Dictionary in regiao.pisos:
		if fora.grow((q["meia"] as Vector2).length()).has_point(q["c"]):
			_caixas.append(q)
	for q in regiao.parcelas:
		if fora.grow((q["meia"] as Vector2).length()).has_point(q["c"]):
			_campos.append(q)
	for t: Dictionary in regiao.dados["travessias"]:
		if t["tipo"] == "vau" and t["id"] != "passadico":
			_vaus.append(Vector2(float(t["x"]), float(t["largura"]) / 2.0))
	if not _novo.is_empty():
		camada_da_pele = pele.pedir()
		pele.comecar(_canto)
		_preparar_pele(bloco, fora)


## O que há para tingir na pele deste bloco, uma coisa de cada vez para caber em pedaços de quadro.
func _preparar_pele(bloco: Vector2i, fora: Rect2) -> void:
	for t in _tiras:
		_a_tingir.append(pele.risco.bind(1, t["a"], t["b"], float(t["meia"]) - 0.5, 1.2, 0.95))
	for m: Dictionary in _novo.get("manchas", []):
		if not fora.has_point((m["c"] as Vector2).clamp(fora.position, fora.end)) or fora.grow((m["meia"] as Vector2).length()).has_point(m["c"]):
			_a_tingir.append(pele.tingir.bind(m["canal"], m["c"], m["meia"], m["giro"], m["alem"], m["forca"], m.get("redondo", false)))
	for y in range(-1, 2):
		for x in range(-1, 2):
			for q: Dictionary in regiao.por_bloco.get(bloco + Vector2i(x, y), []):
				if float(q["alto"]) < 0.1 or not fora.has_point(q["c"]):
					continue
				var meia: Vector2 = q["meia"]
				var alem := clampf(float(q["alto"]) * 0.5, 0.35, 0.8)
				if q["oque"] == "arvore_seca":
					_a_tingir.append(pele.tingir.bind(0, q["c"], meia, 0.0, 2.0, 0.7, true))
					_a_tingir.append(pele.tingir.bind(3, q["c"], meia * 3.0, 0.0, 3.4, 0.95, true))
					continue
				_a_tingir.append(pele.tingir.bind(0, q["c"], meia * 0.92, q["giro"], alem, 0.86, q.has("redondo") or q["oque"] == "pedra"))
				if q["oque"] == "muro_baixo":  # o vento junta folhas ao pé do muro
					_a_tingir.append(pele.tingir.bind(3, q["c"], meia, q["giro"], 1.3, 0.9))


## Tinge mais um pouco. Verdadeiro quando a pele está pronta (ou o bloco não a tem).
func passo_da_pele() -> bool:
	if camada_da_pele < 0:
		return true
	if not _a_tingir.is_empty():
		(_a_tingir.pop_back() as Callable).call()
		return false
	pele.entregar(camada_da_pele)
	return true


func _guardar_tira(linha: PackedVector2Array, larg: float, piso: String, perto: Rect2, reta: bool) -> void:
	var meia := larg / 2.0
	for i in linha.size() - 1:
		var caixa := Rect2(linha[i], Vector2.ZERO).expand(linha[i + 1]).grow(meia)
		if caixa.intersects(perto):
			_tiras.append({"a": linha[i], "b": linha[i + 1], "meia": meia, "calcada": piso == "calcada", "reta": reta})


## Faz a próxima linha de pontos. Devolve verdadeiro quando o bloco acabou.
func linha() -> bool:
	var z := _canto.y - _linha
	for i in LADO + 1:
		_ponto(Vector2(_canto.x + i, z))
	if _linha > 0:
		_faixa()
	_linha += 1
	return _linha > LADO


func _ponto(c: Vector2) -> void:
	var treme := sin(c.x * 0.71 + c.y * 0.43) * 0.5 + sin(c.y * 0.93 - c.x * 0.37) * 0.5
	var cor := Color(0, 0, 0)
	for d: Vector2 in [Vector2.ZERO, Vector2(4, 0), Vector2(-4, 0), Vector2(0, 4), Vector2(0, -4)]:
		cor += (CORES[regiao.paisagem_em(c + d)] as Color) * 0.2
	cor *= 1.0 + 0.07 * treme
	var calcada := 0.0
	var laje := 0.0
	var lavoura := 0.0
	var uv := Vector2.ZERO
	if _lugar:
		var r := _lugar.retangulo()
		cor = cor.lerp(QUINTAL * (1.0 + 0.08 * treme), 0.8 * (1.0 - smoothstep(-3.0, 5.0, c.distance_to(c.clamp(r.position + Vector2(4, 4), r.end - Vector2(4, 4))))))
	for q in _campos:
		var d := c - (q["c"] as Vector2)
		var g: float = q["giro"]
		var l := Vector2(d.x * cos(g) - d.y * sin(g), d.x * sin(g) + d.y * cos(g))
		var meia: Vector2 = q["meia"]
		var dentro := minf(meia.x - absf(l.x), meia.y - absf(l.y)) + 0.35 * treme
		if dentro < -0.8:
			continue
		var tinta: Color = {"lavrada": Color(0.37, 0.31, 0.26), "centeio": Color(0.5, 0.44, 0.31), "restolho": Color(0.55, 0.49, 0.36), "pousio": Color(0.4, 0.41, 0.3)}[q["tipo"]]
		cor = cor.lerp(tinta, smoothstep(-0.8, 0.6, dentro))
		lavoura = smoothstep(-0.8, 0.8, dentro) * float({"lavrada": 1.0, "centeio": 0.45, "restolho": 0.5, "pousio": 0.0}[q["tipo"]])
		uv = Vector2(l.y, l.x) / 3.0
	var pisado := 0.0
	var trilho := 0.0
	for t in _tiras:
		var a: Vector2 = t["a"]
		var b: Vector2 = t["b"]
		var v := b - a
		var s := (c - a).dot(v) / maxf(v.length_squared(), 0.01)
		if t["reta"] and (s < -0.03 or s > 1.03):
			continue
		var d := c.distance_to(a + v * clampf(s, 0.0, 1.0))
		var meia: float = t["meia"]
		var forca := 1.0 - smoothstep(meia - 0.9, meia + 0.7, d + 0.45 * treme)
		if t["calcada"]:
			calcada = maxf(calcada, forca)
		else:
			pisado = maxf(pisado, forca)
			trilho = maxf(trilho, (1.0 - clampf(absf(d - meia * 0.42) / 0.55, 0.0, 1.0)) * forca)
	for q in _discos:
		var d := c.distance_to(q["c"])
		var r: float = q["r"]
		var forca := 1.0 - smoothstep(r - 1.1, r + 0.7, d + 0.6 * treme)
		match q["piso"]:
			"calcada":
				calcada = maxf(calcada, forca)
			"laje":
				laje = maxf(laje, forca)
			"adro":
				laje = maxf(laje, forca * (0.45 + 0.25 * treme))
				pisado = maxf(pisado, forca)
			"cinza":
				cor = cor.lerp(CINZA, forca * 0.85)
			"cascalho":
				cor = cor.lerp(CASCALHO, forca * 0.8)
			_:
				pisado = maxf(pisado, forca * 0.75)
	for q in _caixas:
		var d := c - (q["c"] as Vector2)
		var g: float = q["giro"]
		var meia: Vector2 = q["meia"]
		var dentro := minf(meia.x - absf(d.x * cos(g) - d.y * sin(g)), meia.y - absf(d.x * sin(g) + d.y * cos(g)))
		laje = maxf(laje, smoothstep(-0.5, 0.6, dentro))
	cor = cor.lerp(TERRA * (1.0 + 0.06 * treme), pisado * 0.85).lerp(LAMA, trilho * 0.55)
	var y := 0.0
	var ate_rio := absf(c.y - regiao.rio_em(c.x))
	var meia_rio := regiao.rio_largura / 2.0
	if ate_rio < meia_rio + 4.0:
		cor = cor.lerp(LAMA * 0.9, 0.7 * (1.0 - smoothstep(meia_rio, meia_rio + 3.0, ate_rio + treme)))
		var fundo := 1.0 - smoothstep(meia_rio - 1.7, meia_rio - 0.1, ate_rio)
		var raso := 0.0
		for q in _vaus:
			raso = maxf(raso, 1.0 - smoothstep(q.y - 0.2, q.y + 1.6, absf(c.x - q.x)))
		y = lerpf(-1.75, -0.1, raso) * fundo
		cor = cor.lerp(LEITO, fundo * (1.0 - raso)).lerp(CASCALHO * (0.8 + 0.12 * treme), raso * fundo * 0.9)
		calcada *= 1.0 - fundo
		laje *= 1.0 - fundo
	_onde.append(Vector3(c.x, y, c.y))
	_cor.append(cor)
	_peso[0].append(calcada)
	_peso[1].append(lavoura * (1.0 - maxf(calcada, pisado)))
	_peso[2].append(laje)
	_uv_lavoura.append(uv)


func _faixa() -> void:
	const N := LADO + 1
	const TIPOS: Array[int] = [CALCADA, LAVOURA, LAJE]
	var base := _linha * N
	for i in LADO:
		var q: Array[int] = [base - N + i, base - N + i + 1, base + i + 1, base + i]
		var qual := 0
		var maior := -1.0
		for k in 3:
			var soma := _peso[k][q[0]] + _peso[k][q[1]] + _peso[k][q[2]] + _peso[k][q[3]]
			if soma > maior:
				maior = soma
				qual = k
		var camada := TIPOS[qual]
		# corta o quadrado pela diagonal que menos dobra a margem do rio
		var ordem: Array[int] = [q[3], q[2], q[1], q[3], q[1], q[0]]
		if absf(_onde[q[0]].y - _onde[q[2]].y) < absf(_onde[q[1]].y - _onde[q[3]].y):
			ordem = [q[3], q[2], q[0], q[2], q[1], q[0]]
		for v in ordem:
			var p := _onde[v]
			massa.pontos.append(p)
			massa.normais.append(Vector3.UP)
			massa.cores.append(Color(_cor[v], _peso[qual][v]))
			massa.uv.append(_uv_lavoura[v] if camada == LAVOURA else Vector2(p.x, p.z) / float(METROS[camada]))
			massa.uv2.append(Vector2(camada, camada_da_pele + 1))


## Capim ralo e folha caída, conforme a paisagem. `p` recebe os recortes.
func rente(p: PedreiroMundo, bloco: Vector2i) -> void:
	p.sorte.seed = regiao.semente + bloco.x * 7919 + bloco.y * 104729
	if camada_da_pele >= 0:
		_rente_novo(p)
	for i in 190:
		var c := _canto + Vector2(p.sorte.randf(), -p.sorte.randf()) * LADO
		if camada_da_pele >= 0 and Relevo.lugar_de(regiao, c, -4.0) == _novo:
			continue
		var uso := regiao.uso_em(c)
		var dado := p.sorte.randf()
		if uso in [Regiao.Uso.RIO, Regiao.Uso.ESTRADA] or uso in [Regiao.Uso.LUGAR, Regiao.Uso.LAVOURA, Regiao.Uso.LOCAL] and dado > 0.22:
			continue
		if uso == Regiao.Uso.LUGAR and _na_rua(c):
			if dado < 0.12:  # folha seca que o vento juntou na calçada
				_folha(p, c, i)
			continue
		var r: Array = RENTE[regiao.paisagem_em(c)]
		if dado < float(r[0]) * 0.62:
			var alto := p.sorte.randf_range(0.15, 0.32)
			var u := Vector3.RIGHT.rotated(Vector3.UP, p.sorte.randf_range(0.2, 1.4)) * alto * 1.2
			p.recorte(Vector3(c.x, alto * 0.9, c.y), u, Vector3(0, alto, 0), 1 if p.sorte.randf() < 0.8 else 3, p.variar(r[1] * 1.25, 0.16), Vector3.UP)
		elif p.sorte.randf() < float(r[2]) * 0.9:
			_folha(p, c, i)


const ERVAS: Array[Color] = [Color(0.86, 0.88, 0.76), Color(0.7, 0.82, 0.64), Color(0.96, 0.9, 0.74)]


## O mato do cenário novo: cresce em moitas pelo mesmo ruído do chão, some do caminho, e sobe junto aos muros e às lápides.
func _rente_novo(p: PedreiroMundo) -> void:
	var centro: Vector2 = _novo["c"]
	var alcance := float(_novo["regra"]["imagem"]["raio"]) + float(_novo["regra"]["imagem"]["borda"]) * 0.6
	for i in 900:
		var c := _canto + Vector2(p.sorte.randf(), -p.sorte.randf()) * LADO
		if c.distance_to(centro) > alcance or regiao.uso_em(c) in [Regiao.Uso.RIO, Regiao.Uso.ESTRADA]:
			continue
		var luz := pele.ler(0, c)
		var pisado := pele.ler(1, c)
		var junto := luz < 0.86 and luz > 0.2
		var moita := 0.5 + 0.5 * sin(c.x * 0.83 + sin(c.y * 0.57) * 1.7) * sin(c.y * 0.71 + sin(c.x * 0.39) * 2.1)
		var dado := p.sorte.randf()
		if pisado > 0.42:
			if dado < 0.05:
				CasarioNovo.mato(p, Vector3(c.x, 0.016 + 0.003 * (i % 5), c.y), p.sorte.randf() * TAU, 0.6, 0.6, 2, p.variar(Color(0.62, 0.66, 0.7), 0.15), true)
			continue
		if pele.ler(3, c) > 0.5 and dado < 0.4:
			CasarioNovo.mato(p, Vector3(c.x, 0.016 + 0.003 * (i % 5), c.y), p.sorte.randf() * TAU, 0.85, 0.85, 2, p.variar(Color(0.64, 0.66, 0.7), 0.18), true)
		elif dado < (0.95 if junto else moita * 0.85):
			var cor := p.variar(ERVAS[p.sorte.randi() % 3], 0.14)
			var alta := junto and p.sorte.randf() < 0.5 or moita > 0.8 and p.sorte.randf() < 0.3
			CasarioNovo.tufo(p, c, p.sorte.randf_range(0.42, 0.62) if alta else p.sorte.randf_range(0.2, 0.38), 0 if alta else 1, cor, 2)
			if alta and p.sorte.randf() < 0.16:
				CasarioNovo.tufo(p, c + Vector2(0.15, 0.1), p.sorte.randf_range(0.6, 0.85), [4, 5][p.sorte.randi() % 2], p.variar(Color(0.72, 0.68, 0.6), 0.1), 1)


func _folha(p: PedreiroMundo, c: Vector2, i: int) -> void:
	var u := Vector3.RIGHT.rotated(Vector3.UP, p.sorte.randf_range(0, TAU)) * p.sorte.randf_range(0.3, 0.6)
	p.recorte(Vector3(c.x, 0.014 + 0.004 * (i % 4), c.y), u, u.rotated(Vector3.UP, PI / 2.0), 2, p.variar(CasarioDoCampo.FOLHAS[i % 4] * 1.1, 0.2), Vector3.UP)


func _na_rua(c: Vector2) -> bool:
	for t in _tiras:
		if c.distance_to(Geometry2D.get_closest_point_to_segment(c, t["a"], t["b"])) < float(t["meia"]):
			return true
	return _lugar != null and c.distance_to(_lugar.praca["c"]) < float(_lugar.praca["r"])
