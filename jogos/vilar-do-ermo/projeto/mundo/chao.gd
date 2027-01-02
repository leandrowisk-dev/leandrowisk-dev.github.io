class_name Chao
extends RefCounted
## O chão de um bloco de 20 m: grade de 1 m, com o carácter da zona no vértice e uma segunda camada
## (calçada, lavoura ou laje) por cima. Feito linha a linha, para caber em pedaços de quadro.
## O leito do rio desce no mesmo chão; a água é do `Blocos`. Quem mistura terra, erva, folhas e seixo é o sombreador `chao`.

## O carácter de cada paisagem: cor (1 = a do sombreador; vai a metade no vértice), e quanta erva, folha caída, cascalho e água.
## 0,5 é o normal do ruído. É isto que diz ao jogador onde está.
const ZONAS := {
	"centeio": {"cor": Color(1.22, 1.06, 0.8), "erva": 0.68, "folha": 0.28, "seixo": 0.4, "agua": 0.0},
	"castanhal": {"cor": Color(0.98, 0.86, 0.76), "erva": 0.44, "folha": 0.7, "seixo": 0.36, "agua": 0.06},
	"varzea": {"cor": Color(0.78, 0.9, 0.72), "erva": 0.8, "folha": 0.36, "seixo": 0.42, "agua": 0.4},
	"charneca": {"cor": Color(0.95, 0.84, 0.94), "erva": 0.52, "folha": 0.26, "seixo": 0.58, "agua": 0.1},
	"serra_de_pedra": {"cor": Color(0.92, 0.96, 1.04), "erva": 0.42, "folha": 0.2, "seixo": 0.7, "agua": 0.0},
	"galeria": {"cor": Color(0.84, 0.85, 0.87), "erva": -1.0, "folha": -1.0, "seixo": 0.5, "agua": 0.0}}
const QUINTAL := Color(0.98, 0.93, 0.84)
const TERRA := Color(0.98, 0.95, 0.89)
const LAMA := Color(0.78, 0.72, 0.66)
const LEITO := Color(0.55, 0.55, 0.5)
const CASCALHO := Color(1.02, 1.03, 1.03)
const CINZA := Color(0.5, 0.49, 0.52)
const LADO := 20
## Camadas de `Relevo`.
const CALCADA := 8
const LAJE := 9
const LAVOURA := 11
const METROS := {CALCADA: 2.7, LAVOURA: 3.0, LAJE: 2.7}
## O que cresce rente ao chão: quanto (0 a 1), as cores, e os recortes de `mato.png` que saem quando a moita é alta.
const RENTE := {
	"centeio": [0.8, [Color(1.0, 0.88, 0.56), Color(0.92, 0.84, 0.58), Color(1.0, 0.94, 0.7)], [0, 0, 5]],
	"castanhal": [0.4, [Color(0.74, 0.76, 0.56), Color(0.8, 0.68, 0.5)], [3, 4, 0]],
	"varzea": [1.0, [Color(0.68, 0.84, 0.54), Color(0.6, 0.78, 0.56), Color(0.8, 0.86, 0.56)], [0, 0, 3]],
	"charneca": [0.6, [Color(0.78, 0.62, 0.72), Color(0.72, 0.68, 0.6), Color(0.66, 0.54, 0.66)], [5, 4, 5]],
	"serra_de_pedra": [0.24, [Color(0.74, 0.78, 0.72), Color(0.8, 0.78, 0.66)], [4, 0]],
	"galeria": []}  # debaixo de terra não cresce nada
## Quantas tentativas de plantar por bloco, e quantas de cada vez.
const PLANTA := 400
const DE_CADA_VEZ := 50

var regiao: Regiao
var massa := PedreiroMundo.Massa.new()
var _canto := Vector2.ZERO
var _linha := 0
var _cor := PackedColorArray()
## Por ponto: erva, folha, cascalho, pisado; e água, leito.
var _zona: Array[Color] = []
var _zona2 := PackedVector2Array()
# em float: em 8 bits, na Compatibility, só o primeiro dos quatro números chega ao sombreador
var _custom0 := PackedFloat32Array()
var _custom1 := PackedFloat32Array()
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
## A pele (`PeleDoChao`) e a camada dela que este bloco gasta (-1 = não há livre: o chão fica sem sombra ao pé das coisas).
var pele: PeleDoChao
var camada_da_pele := -1
var _plantadas := 0
## Quase todo bloco tem uma só paisagem ("" = tem mais): pergunta-se uma vez, e não por ponto e por moita.
var _paisagem := ""
## Os lugares do campo que chegam a este bloco.
var _locais: Array[Dictionary] = []
var _a_tingir: Array[Callable] = []


func _init(da_regiao: Regiao) -> void:
	regiao = da_regiao


func comecar(bloco: Vector2i) -> void:
	_canto = Vector2(bloco.x, -bloco.y) * LADO
	_linha = 0
	massa = PedreiroMundo.Massa.new()
	_cor.clear()
	_zona.clear()
	_zona2.clear()
	_custom0.clear()
	_custom1.clear()
	_plantadas = 0
	_locais.clear()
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
	_paisagem = regiao.paisagem_unica(fora)
	_a_tingir.clear()
	camada_da_pele = pele.pedir() if pele else -1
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
		if not fora.grow(float(l["raio"]) + 6.0).has_point(l["c"]):
			continue
		_locais.append(l)
		if l["piso"] != "":  # sem piso, o chão dele é todo da pele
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
	if camada_da_pele >= 0:
		pele.comecar(_canto)
		_preparar_pele(bloco, fora)


## O que há para tingir na pele deste bloco, uma coisa de cada vez para caber em pedaços de quadro.
func _preparar_pele(bloco: Vector2i, fora: Rect2) -> void:
	for l in _locais:
		for m: Dictionary in l["manchas"]:
			if fora.grow((m["meia"] as Vector2).length()).has_point(m["c"]):
				_tingir(m["canal"], m["c"], m["meia"], m["giro"], m["alem"], m["forca"], m.get("redondo", false))
	for y in range(-1, 2):
		for x in range(-1, 2):
			for q: Dictionary in regiao.por_bloco.get(bloco + Vector2i(x, y), []):
				if float(q["alto"]) < 0.1 or q.has("base") or not fora.has_point(q["c"]):
					continue
				var meia: Vector2 = q["meia"]
				var alem := clampf(float(q["alto"]) * 0.5, 0.35, 0.9)
				match String(q["oque"]):
					"arvore_seca", "castanheiro", "salgueiro", "amieiro", "carvalho_torto":
						_tingir(0, q["c"], meia, 0.0, 1.9, 0.62, true)
						_tingir(3, q["c"], meia * 2.5, 0.0, 3.0, 0.9, true)
					"feto", "junco", "silva", "urze", "giesta", "centeio", "horta", "nome", "vela", "mata":
						_tingir(0, q["c"], meia * 0.6, 0.0, 0.7, 0.45, true)
					"arco", "nada", "vigia", "cabrea", "sineta", "ferro_da_eira", "banca", "ponte", "vau", "passadico", "lanterna", "pegada", "eira", "lajeado", "arco_ruina":
						pass
					"muro_baixo":  # o vento junta folhas ao pé do muro
						_tingir(0, q["c"], meia * 0.92, q["giro"], alem, 0.86)
						_tingir(3, q["c"], meia, q["giro"], 1.3, 0.9)
					_:
						_tingir(0, q["c"], meia * 0.95, q["giro"], alem, 0.84, q.has("redondo") or q["oque"] in ["pedra", "poco", "meda", "choca", "mo", "mo_do_compasso"])


## Guarda uma tinta para depois. As grandes vão em faixas: nenhuma prende um quadro.
func _tingir(canal: int, c: Vector2, meia: Vector2, giro: float, alem: float, forca: float, redondo := false) -> void:
	var fora := meia.length() + alem
	if c.x + fora < _canto.x or c.x - fora > _canto.x + LADO or c.y - fora > _canto.y or c.y + fora < _canto.y - LADO:
		return
	const FAIXA := 24
	if fora < 1.6:
		_a_tingir.append(pele.tingir.bind(canal, c, meia, giro, alem, forca, redondo))
		return
	for k in range(0, PeleDoChao.LADO, FAIXA):
		_a_tingir.append(pele.tingir.bind(canal, c, meia, giro, alem, forca, redondo, k, k + FAIXA - 1))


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
	var z := Color(0, 0, 0, 0)  # erva, folha, cascalho, água
	if _paisagem != "":
		var q: Dictionary = ZONAS[_paisagem]
		cor = q["cor"]
		z = Color(q["erva"], q["folha"], q["seixo"], q["agua"])
	else:
		for d: Vector2 in [Vector2.ZERO, Vector2(6, 0), Vector2(-6, 0), Vector2(0, 6), Vector2(0, -6)]:
			var q: Dictionary = ZONAS[regiao.paisagem_em(c + d)]
			cor += (q["cor"] as Color) * 0.2
			z += Color(q["erva"], q["folha"], q["seixo"], q["agua"]) * 0.2
	cor *= 1.0 + 0.07 * treme
	var calcada := 0.0
	var laje := 0.0
	var lavoura := 0.0
	var uv := Vector2.ZERO
	if _lugar:
		var r := _lugar.retangulo()
		var dentro := 0.8 * (1.0 - smoothstep(-3.0, 5.0, c.distance_to(c.clamp(r.position + Vector2(4, 4), r.end - Vector2(4, 4)))))
		cor = cor.lerp(QUINTAL * (1.0 + 0.08 * treme), dentro)
		z = z.lerp(Color(0.44, 0.38, 0.5, 0.12), dentro)
	for q in _campos:
		var d := c - (q["c"] as Vector2)
		var g: float = q["giro"]
		var l := Vector2(d.x * cos(g) - d.y * sin(g), d.x * sin(g) + d.y * cos(g))
		var meia: Vector2 = q["meia"]
		var dentro := minf(meia.x - absf(l.x), meia.y - absf(l.y)) + 0.35 * treme
		if dentro < -0.8:
			continue
		var tinta: Color = {"lavrada": Color(0.84, 0.72, 0.64), "centeio": Color(1.24, 1.08, 0.76), "restolho": Color(1.36, 1.2, 0.88), "pousio": Color(0.9, 0.98, 0.74)}[q["tipo"]]
		cor = cor.lerp(tinta, smoothstep(-0.8, 0.6, dentro))
		lavoura = smoothstep(-0.8, 0.8, dentro) * float({"lavrada": 1.0, "centeio": 0.5, "restolho": 0.55, "pousio": 0.0}[q["tipo"]])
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
				cor = cor.lerp(CINZA, forca * 0.92)
				z = z.lerp(Color(0.1, 0.1, 0.62, 0.0), forca)
			"cascalho":
				cor = cor.lerp(CASCALHO, forca * 0.8)
				z = z.lerp(Color(0.2, 0.1, 1.0, 0.0), forca)
			_:
				pisado = maxf(pisado, forca * (0.62 + 0.3 * treme))
	for q in _caixas:
		var d := c - (q["c"] as Vector2)
		var g: float = q["giro"]
		var meia: Vector2 = q["meia"]
		var dentro := minf(meia.x - absf(d.x * cos(g) - d.y * sin(g)), meia.y - absf(d.x * sin(g) + d.y * cos(g)))
		laje = maxf(laje, smoothstep(-0.5, 0.6, dentro))
	cor = cor.lerp(TERRA * (1.0 + 0.06 * treme), pisado * 0.7).lerp(LAMA, trilho * 0.6)
	z.a = lerpf(z.a, 0.3, trilho * 0.8)  # os regos dos carros guardam água
	var y := 0.0
	var ate_rio := absf(c.y - regiao.rio_em(c.x))
	var meia_rio := regiao.rio_largura / 2.0
	var leito := 0.0
	if ate_rio < meia_rio + 4.0:
		var beira := 1.0 - smoothstep(meia_rio, meia_rio + 3.0, ate_rio + treme)
		cor = cor.lerp(LAMA * 0.95, 0.7 * beira)
		z = z.lerp(Color(0.34, 0.3, 0.72, 0.62), beira)
		var fundo := 1.0 - smoothstep(meia_rio - 1.7, meia_rio - 0.1, ate_rio)
		var raso := 0.0
		for q in _vaus:
			raso = maxf(raso, 1.0 - smoothstep(q.y - 0.2, q.y + 1.6, absf(c.x - q.x)))
		y = lerpf(-1.75, -0.1, raso) * fundo
		leito = fundo
		cor = cor.lerp(LEITO, fundo * (1.0 - raso)).lerp(CASCALHO * (0.8 + 0.12 * treme), raso * fundo * 0.9)
		z = z.lerp(Color(0.0, 0.2, 1.0, 0.8), fundo)
		calcada *= 1.0 - fundo
		laje *= 1.0 - fundo
	_onde.append(Vector3(c.x, y, c.y))
	_cor.append(cor * 0.5)
	_zona.append(Color(z.r, z.g, z.b, pisado))
	_zona2.append(Vector2(z.a, leito))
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
			var z := _zona[v]
			_custom0.append(z.r)
			_custom0.append(z.g)
			_custom0.append(z.b)
			_custom0.append(z.a)
			_custom1.append(_zona2[v].x)
			_custom1.append(_zona2[v].y)


## A malha do chão: a massa e, por ponto, o carácter da zona.
func malha() -> ArrayMesh:
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = massa.pontos
	a[Mesh.ARRAY_NORMAL] = massa.normais
	a[Mesh.ARRAY_COLOR] = massa.cores
	a[Mesh.ARRAY_TEX_UV] = massa.uv
	a[Mesh.ARRAY_TEX_UV2] = massa.uv2
	a[Mesh.ARRAY_CUSTOM0] = _custom0
	a[Mesh.ARRAY_CUSTOM1] = _custom1
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {},
		Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT | Mesh.ARRAY_CUSTOM_RG_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM1_SHIFT)
	return m


## O mato: cresce onde o sombreador pinta erva (o mesmo ruído), some do caminho e da água, e sobe junto a muros e lápides.
## Um punhado de cada vez; verdadeiro quando acabou.
func rente(p: PedreiroMundo, bloco: Vector2i) -> bool:
	if _paisagem != "" and (RENTE[_paisagem] as Array).is_empty():
		return true
	if _plantadas == 0:
		p.sorte.seed = regiao.semente + bloco.x * 7919 + bloco.y * 104729
	for i in DE_CADA_VEZ:
		_plantar(p, _canto + Vector2(p.sorte.randf(), -p.sorte.randf()) * LADO, i)
	_plantadas += DE_CADA_VEZ
	return _plantadas >= PLANTA


func _plantar(p: PedreiroMundo, c: Vector2, i: int) -> void:
	var dado := p.sorte.randf()
	var uso := regiao.uso_em(c)
	if uso == Regiao.Uso.RIO:
		return
	var na := c - _canto
	var z := _zona[clampi(roundi(-na.y), 0, LADO) * (LADO + 1) + clampi(roundi(na.x), 0, LADO)]
	var agua := _zona2[clampi(roundi(-na.y), 0, LADO) * (LADO + 1) + clampi(roundi(na.x), 0, LADO)].x
	var r := Relevo.ruido_em(c)
	var luz := 1.0
	var pisado := z.a
	var folha := 0.35
	if camada_da_pele >= 0:
		luz = pele.ler(0, c)
		pisado = maxf(pisado, pele.ler(1, c))
		agua = agua * 0.62 + pele.ler(2, c)
		folha = pele.ler(3, c)
	if agua + (r.g - 0.5) * 0.5 > 0.42:  # aqui faz poça
		return
	var junto := luz < 0.86 and luz > 0.2
	var folhas := folha * 0.62 + r.g * 0.5 + (z.g - 0.5) * 0.6 > 0.64
	if uso == Regiao.Uso.LUGAR and _na_rua(c):  # na calçada: a folha que o vento juntou, e erva só rente às paredes
		if folhas and dado < 0.16:
			_folha(p, c, i)
		if not junto:
			return
	elif pisado > 0.42 and not junto:
		if dado < 0.05 or folhas and dado < 0.12:
			_folha(p, c, i)
		return
	var paisagem := _paisagem if _paisagem != "" else regiao.paisagem_em(c)
	var regra: Array = RENTE[paisagem]
	if folhas and dado < 0.3:
		_folha(p, c, i)
		return
	var verde := r.r * 0.62 + r.g * 0.38 + (z.r - 0.5) * 0.7
	var quanto := 0.85 if junto else clampf((verde - 0.36) * 3.2, 0.0, 1.0) * float(regra[0])
	if uso == Regiao.Uso.LAVOURA:
		quanto *= 0.35
	if p.sorte.randf() > quanto:
		return
	var cor := p.variar(regra[1][p.sorte.randi() % (regra[1] as Array).size()], 0.14)
	var alta := p.sorte.randf() < (0.4 if junto else clampf((verde - 0.6) * 2.2, 0.04, 0.4))
	if not alta:
		CasarioNovo.tufo(p, c, p.sorte.randf_range(0.2, 0.4), 1, cor, 2)
		return
	var qual: int = regra[2][p.sorte.randi() % (regra[2] as Array).size()]
	CasarioNovo.tufo(p, c, p.sorte.randf_range(0.42, 0.66) if qual == 0 else p.sorte.randf_range(0.5, 0.8), qual, cor, 2 if qual == 0 else 1)


func _folha(p: PedreiroMundo, c: Vector2, i: int) -> void:
	CasarioNovo.mato(p, Vector3(c.x, 0.016 + 0.003 * (i % 5), c.y), p.sorte.randf() * TAU, 0.8, 0.8, 2, p.variar(Color(0.72, 0.7, 0.7), 0.18), true)


func _na_rua(c: Vector2) -> bool:
	for t in _tiras:
		if c.distance_to(Geometry2D.get_closest_point_to_segment(c, t["a"], t["b"])) < float(t["meia"]):
			return true
	return _lugar != null and c.distance_to(_lugar.praca["c"]) < float(_lugar.praca["r"])
