class_name PancadasAVista
extends Node
## O peso dos golpes: clarão curto, faíscas para longe de quem bateu, e um resto que fica e se apaga. Faz também o osso, a cova, a pira
## e a alma. Como `HabilidadesAVista`, não desenha: diz ao `ElementosAVista` o que pôr.
## Regra do tempo: o clarão dura até 0,12 s, o corpo do efeito até 0,5 s, e só o que está deitado no chão passa disso.

## Cores da `paleta` de `elementos.gdshader`.
const FOGO := 0.0
const FRIO := 1.0
const ALMA := 2.0
const OSSO := 3.0
const TERRA := 4.0
const ACO := 5.0

const LUZ := {0.0: Color(1.0, 0.40, 0.09), 1.0: Color(0.30, 0.62, 1.0), 2.0: Color(0.08, 0.55, 0.34), 3.0: Color(1.0, 0.80, 0.52), 4.0: Color.BLACK, 5.0: Color(0.9, 0.86, 0.78)}

## Quanto dura cada uma, em segundos.
const DURA := {"golpe": 0.3, "bate": 0.24, "dor": 0.26, "rebenta": 2.4, "estilhaco": 0.42, "ossos": 0.62, "poeira": 0.75, "cova": 1.9, "alma": 0.8, "cortejo": 1.3, "clarao": 0.14, "puxa": 0.5, "corte": 0.3, "varre": 0.6}
## De uma vez, para vinte acertos no mesmo quadro não encherem a tela.
const NO_MAXIMO := {"golpe": 6, "bate": 6, "poeira": 7, "ossos": 5, "alma": 6, "rebenta": 5, "estilhaco": 4, "corte": 8}

var _vivas: Array[Dictionary] = []
var _sorte := RandomNumberGenerator.new()


func soltar(que: String, onde: Vector3, com := {}) -> void:
	var iguais := 0
	for v in _vivas:
		if v["que"] == que:
			iguais += 1
	if iguais >= int(NO_MAXIMO.get(que, 3)):
		for v in _vivas:  # a mais velha dá o lugar
			if v["que"] == que:
				_vivas.erase(v)
				break
	_vivas.append({"que": que, "onde": onde, "t": 0.0, "dura": DURA[que], "s": _sorte.randf() * 60.0, "cor": OSSO, "raio": 1.0}.merged(com, true))


func quantas(que: String) -> int:
	return _vivas.filter(func(v: Dictionary) -> bool: return v["que"] == que).size()


func calar() -> void:
	_vivas.clear()


func passo(delta: float) -> void:
	for v in _vivas:
		v["t"] += delta
	_vivas = _vivas.filter(func(v: Dictionary) -> bool: return v["t"] < v["dura"])


static func _acaso(s: float, i: int) -> float:
	return fposmod(sin(s * 12.9898 + i * 78.233) * 43758.5453, 1.0)


## Junta às duas listas o que se vê agora. `pedras` e `lumes` recebem o deles directamente.
func pecas(chao: Array[Array], altas: Array[Array], pedras: CristaisAVista, lumes: LumesNoMundo) -> void:
	for v in _vivas:
		var t: float = v["t"]
		var onde: Vector3 = v["onde"]
		var cor: float = v["cor"]
		match v["que"]:
			"golpe": _golpe(v, t, onde, cor, 1.0, 6, altas, lumes)
			"bate": _golpe(v, t, onde, cor, 0.62, 3, altas, lumes)
			"dor": _golpe(v, t, onde, cor, 0.85, 6, altas, lumes)
			"corte": _corte(v, t, onde, cor, altas, pedras)
			"varre": _varre(v, t, altas, pedras, lumes)
			"clarao":
				altas.append([onde - Vector3(0, 0.8, 0), Vector2.ONE * 1.6, ElementosAVista.CLARAO, v["s"], 1.0 - t / v["dura"], cor])
				lumes.por(onde, 2.6, LUZ[cor], 1.0 - t / v["dura"])
			"poeira": _poeira(v, t, onde, altas)
			"ossos": _ossos(v, t, onde, float(v["raio"]), 8, pedras)
			"estilhaco": _estilhaco(v, t, onde, altas, pedras, lumes)
			"alma": _alma(v, t, onde, altas, lumes)
			"rebenta": _rebenta(v, t, onde, cor, chao, altas, pedras, lumes)
			"cova": _cova(v, t, onde, chao, altas, pedras, lumes)
			"puxa": _puxa(v, t, onde, chao, altas)
			"cortejo": _cortejo(v, t, onde, chao, altas, pedras, lumes)


## Um risco que vai de `de` para `rumo` (no mundo), já deitado na tela ao longo do caminho dele.
func _risca(altas: Array[Array], em: Vector3, rumo: Vector3, comprido: float, grosso: float, forca: float, cor: float) -> void:
	var camera := get_viewport().get_camera_3d()
	if camera == null or forca <= 0.02:
		return
	var b := camera.global_basis
	var x := rumo.dot(b.x)
	var y := rumo.dot(b.y)
	var na_tela := maxf(Vector2(x, y).length(), 0.25)
	altas.append([em, Vector2(grosso, comprido * na_tela), ElementosAVista.RISCA, atan2(-x, y), forca, cor])


func _golpe(v: Dictionary, t: float, onde: Vector3, cor: float, tamanho: float, faiscas: int, altas: Array[Array], lumes: LumesNoMundo) -> void:
	var dura: float = v["dura"]
	var rumo: Vector3 = v.get("rumo", Vector3.ZERO)
	var s: float = v["s"]
	if t < 0.11:
		var f := t / 0.11
		altas.append([onde - Vector3(0, 0.75, 0) * tamanho, Vector2.ONE * tamanho * lerpf(0.9, 1.5, sqrt(f)), ElementosAVista.CLARAO, s, 1.0 - f * f, cor])
		lumes.por(onde, 2.4 * tamanho, LUZ[cor], 1.1 * (1.0 - f))
	var correu := 1.0 - pow(1.0 - t / dura, 2.5)
	for i in faiscas:
		var a := TAU * _acaso(s, i)
		var sai := (rumo * 1.1 + Vector3(sin(a), 0.25 + 0.9 * _acaso(s, i + 20), cos(a)) * 0.75).normalized()
		var longe := tamanho * (0.8 + 0.9 * _acaso(s, i + 40))
		_risca(altas, onde + sai * longe * correu - Vector3(0, 1.6, 0) * t * t * 3.0, sai, 0.62 * tamanho * (1.0 - correu * 0.75), 0.085, 1.0 - t / dura, cor)


## Onde a lâmina passou por alguém: um risco no sentido dela, lascas que vão atrás, e pó. Sem estrela: quem apanha continua a ver-se.
func _corte(v: Dictionary, t: float, onde: Vector3, cor: float, altas: Array[Array], pedras: CristaisAVista) -> void:
	var f: float = t / v["dura"]
	var s: float = v["s"]
	var corre: Vector3 = v.get("corre", Vector3.RIGHT)
	var fora: Vector3 = v.get("rumo", Vector3.FORWARD)
	if t < 0.12:
		var g := t / 0.12
		_risca(altas, onde + corre * lerpf(-0.1, 0.35, g), corre + Vector3(0, 0.25 - 0.5 * _acaso(s, 1), 0), 1.6, 0.2 * (1.0 - 0.6 * g), 1.0 - g * g, cor)
	for i in 4:
		var sai := (corre * (0.8 + 0.5 * _acaso(s, i + 2)) + fora * (0.5 * _acaso(s, i + 8)) + Vector3(0, 0.5 * _acaso(s, i + 14), 0))
		var em := onde + sai * (1.0 - exp(-t * 7.0)) * 0.95 + Vector3(0, -3.2 * t * t, 0)
		_risca(altas, em, sai - Vector3(0, 6.0 * t, 0), 0.34 * (1.0 - f), 0.045, 0.9 * (1.0 - f), cor)
		if i < 3:
			pedras.atirar(em + fora * 0.1, Vector3(s + t * 17.0, i * 2.0, t * 13.0), 0.05, (0.13 + 0.09 * _acaso(s, i + 20)) * (1.0 - f * f), 1.0 if cor > 2.5 else 2.0, 0.75)
	altas.append([onde + corre * 0.45 * f - Vector3(0, 0.45, 0), Vector2.ONE * (0.5 + 0.55 * f), ElementosAVista.NEVOA, s, 0.5 * (1.0 - f), TERRA])


## O chão debaixo do golpe que varre: lascas e pó levantados ao longo do arco, no sentido da lâmina. `arco` diz onde.
func _varre(v: Dictionary, t: float, altas: Array[Array], pedras: CristaisAVista, lumes: LumesNoMundo) -> void:
	var f: float = t / v["dura"]
	var s: float = v["s"]
	var lugares: Array = v["lugares"]  # [onde, para onde corria a lâmina, para fora]
	var luz: Color = v["luz"]
	var apaga := maxf(1.0 - t / 0.1, 0.0)
	for i: int in [1, 3]:  # dois lumes curtos e baixos, e não um clarão por pessoa
		lumes.por((lugares[i * (lugares.size() - 1) / 4][0] as Vector3) + Vector3(0, 0.5, 0), 2.4, luz, float(v["clarao"]) * apaga)
	for i in int(v["lascas"]):
		var l: Array = lugares[i % lugares.size()]
		var sai: Vector3 = (l[1] as Vector3) * (0.5 + 0.9 * _acaso(s, i)) + (l[2] as Vector3) * (0.35 * _acaso(s, i + 31))
		var em := (l[0] as Vector3) + (l[2] as Vector3) * (_acaso(s, i + 50) - 0.7) * 0.5 + sai * (1.0 - exp(-t * 4.5))
		em.y = maxf(0.05 + (2.0 + 2.4 * _acaso(s, i + 12)) * t - 8.5 * t * t, 0.04)
		var parou := em.y <= 0.041 and t > 0.1
		pedras.atirar(em, Vector3(1.5 if parou else i + t * 14.0, i * 2.1, 0.3 if parou else t * 11.0), 0.085, (0.14 + 0.16 * _acaso(s, i + 22)) * minf((1.0 - f) * 4.0, 1.0), 2.0, 0.8)
	var po := int(v["po"])
	for i in po:
		var l: Array = lugares[roundi((i + 0.5) / po * (lugares.size() - 1))]
		var abre := 1.0 - pow(1.0 - f, 2.5)
		altas.append([(l[0] as Vector3) + (l[1] as Vector3) * 0.75 * abre + Vector3(0, -0.3 + 0.28 * abre, 0), Vector2.ONE * (0.8 + 1.0 * abre), ElementosAVista.NEVOA, s + i, 0.75 * pow(1.0 - f, 1.5), TERRA])


func _poeira(v: Dictionary, t: float, onde: Vector3, altas: Array[Array]) -> void:
	var f: float = t / v["dura"]
	var abre := 1.0 - pow(1.0 - f, 3.0)
	for i in 3:
		var a := TAU * (_acaso(v["s"], i) + i) / 3.0
		altas.append([onde + Vector3(sin(a), 0, cos(a)) * 0.55 * abre + Vector3(0, -0.35 + 0.35 * abre, 0), Vector2.ONE * (0.55 + 0.85 * abre), ElementosAVista.NEVOA, v["s"] + i, 0.62 * pow(1.0 - f, 1.4), TERRA])


## Lascas de osso no ar, que caem e ficam um instante no chão.
func _ossos(v: Dictionary, t: float, onde: Vector3, raio: float, quantas_lascas: int, pedras: CristaisAVista, tamanho := 1.0) -> void:
	var some := clampf((float(v["dura"]) - t) / 0.18, 0.0, 1.0)
	var s: float = v["s"]
	for i in quantas_lascas:
		var a := TAU * (i + 0.7 * _acaso(s, i)) / quantas_lascas
		var forca := raio * (0.55 + 0.6 * _acaso(s, i + 9))
		var voa := 1.0 - exp(-t * 5.0)
		var y := onde.y + (1.6 + 2.6 * _acaso(s, i + 5)) * t - 8.0 * t * t
		var parou := y < 0.06
		var gira := t if not parou else 0.35
		pedras.atirar(Vector3(onde.x + sin(a) * forca * voa, maxf(y, 0.06), onde.z + cos(a) * forca * voa), Vector3(1.5 if parou else a + gira * 13.0, a * 2.0 + (0.0 if parou else gira * 9.0), 0.2), 0.085 * tamanho, (0.26 + 0.2 * _acaso(s, i + 30)) * some * tamanho, 1.0, 1.15)


func _estilhaco(v: Dictionary, t: float, onde: Vector3, altas: Array[Array], pedras: CristaisAVista, lumes: LumesNoMundo) -> void:
	var rumo: Vector3 = v.get("rumo", Vector3.FORWARD)
	_golpe(v, t, onde, OSSO, 0.95, 5, altas, lumes)
	var s: float = v["s"]
	for i in 6:
		var a := (_acaso(s, i) - 0.5) * 1.5
		var sai := rumo.rotated(Vector3.UP, a) + Vector3(0, 0.55 * _acaso(s, i + 7), 0)
		var em := onde + sai * (4.6 * t * (0.5 + _acaso(s, i + 3))) - Vector3(0, 6.0 * t * t, 0)
		if em.y > 0.04:
			pedras.atirar(em, Vector3(a + t * 15.0, i * 1.3, t * 11.0), 0.07, 0.3 * (1.0 - t / float(v["dura"])) + 0.05, 1.0)
	altas.append([onde + rumo * t * 1.8 - Vector3(0, 0.7, 0), Vector2.ONE * (0.6 + 1.6 * t), ElementosAVista.NEVOA, s, 0.6 * (1.0 - t / float(v["dura"])), OSSO])


## Fios de alma que sobem a torcer-se, e um véu verde.
func _alma(v: Dictionary, t: float, onde: Vector3, altas: Array[Array], lumes: LumesNoMundo) -> void:
	var f: float = t / v["dura"]
	var s: float = v["s"]
	altas.append([onde + Vector3(0, -0.4 + 0.7 * f, 0), Vector2(1.0, 1.0) * (0.8 + 0.6 * f), ElementosAVista.NEVOA, s, 0.55 * sin(PI * sqrt(f)), ALMA])
	for i in 5:
		var nasce := 0.08 * i
		var g := clampf((t - nasce) / (float(v["dura"]) - nasce), 0.0, 1.0)
		if g <= 0.0:
			continue
		var a := TAU * _acaso(s, i) + g * 3.0
		var em := onde + Vector3(sin(a) * 0.42 * (1.0 - 0.5 * g), 0.1 + 1.5 * g, cos(a) * 0.42 * (1.0 - 0.5 * g))
		_risca(altas, em, Vector3(cos(a) * 0.4, 1.0, -sin(a) * 0.4), 0.55 * (1.0 - 0.6 * g), 0.09, 0.9 * sin(PI * g), ALMA)
	lumes.por(onde, 2.8, LUZ[ALMA], 0.6 * (1.0 - f))


## Estouro que fere em volta: clarão, bola que se enrola, faíscas, fumo que fica e a marca no chão. `raio` = até onde fere.
func _rebenta(v: Dictionary, t: float, onde: Vector3, cor: float, chao: Array[Array], altas: Array[Array], pedras: CristaisAVista, lumes: LumesNoMundo) -> void:
	var raio: float = v["raio"]
	var s: float = v["s"]
	var no_chao := Vector3(onde.x, 0.05, onde.z)
	var pequeno: bool = v.get("pequeno", false)
	var fica := 1.0 - smoothstep(0.55, 1.0, t / float(v["dura"]))
	if not pequeno:
		if cor == FOGO:
			chao.append([no_chao, Vector2.ONE * 1.9 * raio, TrevasAVista.QUEIMADO, s, pow(maxf(1.0 - t / 1.7, 0.0), 1.6), fica * minf(t * 14.0, 1.0)])
		elif cor == FRIO:
			chao.append([no_chao, Vector2.ONE * 2.1 * raio, ElementosAVista.GEADA, s, fica, minf(t * 7.0, 1.05)])
		else:
			chao.append([no_chao, Vector2.ONE * 2.0 * raio, ElementosAVista.RACHA, 0.85 * fica * minf(t * 14.0, 1.0), pow(maxf(1.0 - t / 0.7, 0.0), 2.0), ALMA if cor == OSSO else cor])
	if t < 0.13:
		var f := t / 0.13
		altas.append([Vector3(onde.x, onde.y, onde.z) - Vector3(0, raio, 0) * 0.9, Vector2.ONE * raio * lerpf(1.7, 2.3, f), ElementosAVista.CLARAO, s, 1.0 - f * f, ALMA if cor == OSSO else cor])
	lumes.por(onde + Vector3(0, 0.6, 0), raio * 2.1, LUZ[ALMA if cor == OSSO else cor], 1.7 * pow(maxf(1.0 - t / 0.5, 0.0), 1.5))
	if t < 0.5:
		var f := t / 0.5
		var lado := raio * (1.5 if pequeno else 1.75) * (0.72 if cor == OSSO else 1.0)
		altas.append([onde - Vector3(0, lado * 0.42, 0), Vector2.ONE * lado, ElementosAVista.REBENTA, s, 1.0 - f, cor])
		if raio > 2.2 and cor != OSSO:  # dos grandes saem mais três, que o alargam no chão
			for i in 3:
				var a := TAU * (i + _acaso(s, i)) / 3.0
				var atraso := clampf((t - 0.04) / 0.46, 0.0, 1.0)
				altas.append([onde + Vector3(sin(a), 0, cos(a)) * raio * 0.5 - Vector3(0, raio * 0.36, 0), Vector2.ONE * raio * 0.95, ElementosAVista.REBENTA, s + i, 1.0 - atraso, cor])
	if t < 0.45:
		var correu := 1.0 - pow(1.0 - t / 0.45, 2.6)
		for i in 5 if pequeno else 10:
			var a := TAU * (i + 0.8 * _acaso(s, i + 60)) / (5.0 if pequeno else 10.0)
			var sai := Vector3(sin(a), 0.25 + 0.8 * _acaso(s, i + 70), cos(a)).normalized()
			_risca(altas, onde + sai * raio * (0.7 + 0.5 * _acaso(s, i)) * correu - Vector3(0, 2.6 * t * t, 0), sai, 0.75 * (1.0 - correu * 0.7), 0.09, 1.0 - t / 0.45, cor)
	if cor == OSSO and t < 1.1:
		_ossos({"dura": 1.1, "s": s + 3.0}, t, onde, raio * 0.95, 6 if pequeno else 20, pedras, 1.0 if pequeno else 1.55)
	if t > 0.14 and t < 1.15 and not pequeno:
		var f := (t - 0.14) / 1.01
		for i in 3:
			var a := TAU * (i + _acaso(s, i + 80)) / 3.0
			altas.append([onde + Vector3(sin(a) * raio * 0.35, -0.5 + 1.5 * f, cos(a) * raio * 0.35), Vector2.ONE * raio * (0.75 + 0.5 * f), HabilidadesAVista.FUMO, s + i * 1.7, 1.0 - f, 1.0 if cor == FOGO else 0.45] if cor != FRIO \
				else [onde + Vector3(sin(a) * raio * 0.45, -0.7 + 0.3 * f, cos(a) * raio * 0.45), Vector2.ONE * raio * (0.8 + 0.5 * f), ElementosAVista.NEVOA, s + i * 1.7, 0.55 * (1.0 - f), FRIO])


## O chão abre-se: rachas verdes, terra que salta e o vapor que sai lá de dentro.
func _cova(v: Dictionary, t: float, onde: Vector3, chao: Array[Array], altas: Array[Array], pedras: CristaisAVista, lumes: LumesNoMundo) -> void:
	var f: float = t / v["dura"]
	var s: float = v["s"]
	var raio: float = v["raio"]
	chao.append([Vector3(onde.x, 0.05, onde.z), Vector2.ONE * 2.3 * raio * minf(0.4 + t * 6.0, 1.0), ElementosAVista.RACHA, 0.9 * (1.0 - smoothstep(0.5, 1.0, f)), pow(1.0 - f, 1.3), ALMA])
	lumes.por(Vector3(onde.x, 0.5, onde.z), 3.0 * raio, LUZ[ALMA], 0.9 * pow(1.0 - f, 2.0))
	if t < 0.55:
		var g := t / 0.55
		for i in 6:
			var a := TAU * (i + _acaso(s, i)) / 6.0
			var em := Vector3(onde.x + sin(a) * raio * (0.35 + 0.8 * g), 0.1 + 3.4 * t * (0.6 + 0.6 * _acaso(s, i + 4)) - 8.0 * t * t, onde.z + cos(a) * raio * (0.35 + 0.8 * g))
			if em.y > 0.03:
				pedras.atirar(em, Vector3(a + t * 12.0, i, t * 9.0), 0.1, 0.16 + 0.1 * _acaso(s, i + 8), 1.0, 0.34)  # torrões: osso às escuras
		for i in 3:
			var a := TAU * (i + 0.4) / 3.0
			altas.append([Vector3(onde.x + sin(a) * raio * 0.5 * g, -0.3 + 0.5 * g, onde.z + cos(a) * raio * 0.5 * g), Vector2.ONE * raio * (0.8 + 0.7 * g), ElementosAVista.NEVOA, s + i, 0.7 * (1.0 - g), TERRA])
	if t > 0.1 and t < 1.2:
		var g := (t - 0.1) / 1.1
		altas.append([Vector3(onde.x, -0.25 + 0.8 * g, onde.z), Vector2(1.2, 1.2) * raio * (0.8 + 0.3 * g), ElementosAVista.NEVOA, s + 9.0, 0.5 * sin(PI * g), ALMA])
		for i in 4:
			var h := clampf(g * 1.4 - 0.13 * i, 0.0, 1.0)
			var a := TAU * _acaso(s, i + 50) + 2.0 * h
			_risca(altas, Vector3(onde.x + sin(a) * raio * 0.4, 0.2 + 1.5 * h, onde.z + cos(a) * raio * 0.4), Vector3.UP, 0.6 * (1.0 - 0.5 * h), 0.08, 0.85 * sin(PI * h), ALMA)


## A cova chama: o pó corre de fora para dentro.
func _puxa(v: Dictionary, t: float, onde: Vector3, chao: Array[Array], altas: Array[Array]) -> void:
	var f: float = t / v["dura"]
	var raio: float = v["raio"]
	chao.append([Vector3(onde.x, 0.07, onde.z), Vector2.ONE * 2.0 * raio * (1.0 - 0.7 * f * f), TrevasAVista.ONDA, v["s"], 0.8 * sin(PI * f), 0.0])
	for i in 10:
		var a := TAU * i / 10.0 + f
		var r := raio * (1.0 - f * f) * (0.75 + 0.3 * _acaso(v["s"], i))
		_risca(altas, Vector3(onde.x + sin(a) * r, 0.35, onde.z + cos(a) * r), Vector3(-sin(a), 0, -cos(a)), 0.9, 0.09, sin(PI * f), ALMA)


## O cortejo levanta-se: a onda verde corre e, por onde passa, o osso fura a terra e volta a entrar.
func _cortejo(v: Dictionary, t: float, onde: Vector3, chao: Array[Array], altas: Array[Array], pedras: CristaisAVista, lumes: LumesNoMundo) -> void:
	var f: float = t / v["dura"]
	var raio: float = v["raio"]
	var s: float = v["s"]
	var correu := raio * (1.0 - pow(1.0 - minf(t / 0.55, 1.0), 2.0))
	chao.append([Vector3(onde.x, 0.05, onde.z), Vector2.ONE * 2.1 * correu, ElementosAVista.RACHA, 0.85 * (1.0 - smoothstep(0.45, 1.0, f)), pow(1.0 - f, 1.4), ALMA])
	lumes.por(Vector3(onde.x, 0.8, onde.z), raio * 1.5, LUZ[ALMA], 1.0 * pow(1.0 - f, 1.5))
	for i in 18:
		var r := raio * (0.3 + 0.66 * sqrt(_acaso(s, i)))
		var a := TAU * (i + 0.6 * _acaso(s, i + 30)) / 18.0
		var ha := t - 0.55 * (1.0 - sqrt(maxf(1.0 - r / raio, 0.0)))  # desde que a onda ali passou
		if ha < 0.0 or ha > 0.6:
			continue
		var sobe := minf(ha / 0.09, 1.0) * (1.0 - smoothstep(0.35, 0.6, ha))
		pedras.espetar(Vector3(onde.x + sin(a) * r, 0.0, onde.z + cos(a) * r), a, 0.3, 0.16, (0.55 + 0.5 * _acaso(s, i + 11)) * sobe, 1.0)
		if i % 3 == 0:
			altas.append([Vector3(onde.x + sin(a) * r, -0.3 + ha, onde.z + cos(a) * r), Vector2.ONE * 1.3, ElementosAVista.NEVOA, s + i, 0.6 * sin(PI * ha / 0.6), ALMA])
