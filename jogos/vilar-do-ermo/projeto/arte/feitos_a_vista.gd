class_name FeitosAVista
extends Node
## As habilidades em camadas: vulto escuro com forma própria, beira clara fina, pedaços soltos, e a marca que fica no chão e se apaga.
## Cada acontecimento (os mesmos nomes dos sons) pede à ficha da classe, em `a_vista`, uma `forma` daqui, com a matéria e as medidas
## dela. Aqui não se sabe de que classe é: osso, caveira e verde só aparecem porque a ficha do Necromante os pede.
## Como `PancadasAVista`, não desenha: diz ao `ElementosAVista` o que pôr. O corpo de tudo acaba em 0,6 s; só o chão passa disso.

const MATERIA := {"fogo": 0.0, "frio": 1.0, "alma": 2.0, "osso": 3.0, "terra": 4.0, "aco": 5.0, "raio": 6.0}
## Sem nada dito na ficha: uma roda de ferro, que serve a qualquer um.
const DE_TODOS := {"forma": "roda", "materia": "aco"}
const DURA := {"lanca": 1.5, "raio": 1.25, "corrida": 1.5, "espinhos": 1.9, "levanta": 1.5, "poco": 1.3, "roda": 0.5, "crava": 1.4, "sai": 0.34, "recolhe": 1.3, "voo": 0.34}
const NO_MAXIMO := 14

var _vivos: Array[Dictionary] = []
var _sorte := RandomNumberGenerator.new()


## O que a ficha de quem joga diz deste acontecimento.
static func regra(acontecimento: String) -> Dictionary:
	return (Classe.atual().get("a_vista", {}) as Dictionary).get(acontecimento, {})


static func materia(nome: String) -> float:
	return MATERIA.get(nome, PancadasAVista.ACO)


func _ready() -> void:
	Eventos.estilhaco_saiu.connect(func(l: Node3D) -> void: soltar("estilhaco_saiu", l.global_position, {"quem": weakref(l)}))
	Eventos.estilhaco_pegou.connect(func(onde: Vector3, rumo: Vector3) -> void: soltar("estilhaco_pegou", onde, {"rumo": rumo}))
	Eventos.corrente_saltou.connect(func(de: Vector3, em: Vector3) -> void: soltar("corrente_saltou", de, {"em": em}))
	Eventos.lacaio_estourou.connect(func(onde: Vector3, raio: float) -> void: soltar("lacaio_estourou", onde, {"raio": raio}))
	Eventos.lacaio_erguido.connect(func(onde: Vector3) -> void: soltar("lacaio_erguido", onde))
	Eventos.cova_puxou.connect(func(onde: Vector3, raio: float) -> void: soltar("cova_puxou", onde, {"puxa": raio}))
	Eventos.cortejo_erguido.connect(func(onde: Vector3, raio: float) -> void: soltar("cortejo_erguido", onde, {"raio": raio}))
	Eventos.besta_pisou.connect(func(centro: Vector3, raio: float, _p: Vector3, _n: int) -> void: soltar("besta_pisou", centro, {"raio": raio}))
	Eventos.vela_apagou.connect(func(onde: Vector3, _n: int, raio: float) -> void: soltar("vela_apagou", onde, {"raio": raio}))
	Eventos.vela_cravada.connect(func(v: RefCounted) -> void:
		if (v as VelaPosta).nas_costas == null:
			soltar("vela_cravada", (v as VelaPosta).onde(), {"raio": 1.3, "elemento": (v as VelaPosta).regra.get("elemento", "")}))
	Eventos.vela_atirou.connect(func(de: Vector3, em: Vector3, e: String) -> void:
		soltar("vela_atirou", de + Vector3(0, 1.3, 0), {"em": em + Vector3(0, 0.9, 0), "elemento": e}))
	Eventos.chamas_apagadas.connect(func(onde: Array[Vector3], para: Vector3) -> void: soltar("chamas_apagadas", para, {"todos": onde}))
	Eventos.partida_comecou.connect(func(_c: int, _m: int) -> void: _vivos.clear())


## `com` = o que este tem de seu: {raio, em, rumo, quem, puxa}. O resto é da ficha.
func soltar(acontecimento: String, onde: Vector3, com := {}) -> void:
	var r := regra(acontecimento)
	if r.is_empty():
		r = DE_TODOS
		if not com.has("raio"):
			return
	elif MATERIA.has(com.get("elemento", "")):  # a mesma habilidade com outro elemento
		r = r.merged({"materia": com["elemento"], "lume": com["elemento"]}, true)
	if _vivos.size() >= NO_MAXIMO:
		_vivos.pop_front()
	_vivos.append({"que": r["forma"], "onde": onde, "t": 0.0, "dura": DURA[r["forma"]], "s": _sorte.randf() * 40.0, "cor": materia(r.get("materia", "aco")),
		"alma": materia(r.get("lume", r.get("materia", "aco"))), "raio": 1.0}.merged(r, false).merged(com, true))


func quantos(forma: String) -> int:
	return _vivos.filter(func(v: Dictionary) -> bool: return v["que"] == forma).size()


func calar() -> void:
	_vivos.clear()


func passo(delta: float) -> void:
	for v in _vivos:
		v["t"] += delta
	_vivos = _vivos.filter(func(v: Dictionary) -> bool: return v["t"] < v["dura"])


func pecas(chao: Array[Array], altas: Array[Array], pedras: CristaisAVista, lumes: LumesNoMundo) -> void:
	for v in _vivos:
		match v["que"]:
			"lanca": _lanca(v, chao)
			"sai": _sai(v, altas, pedras, lumes)
			"raio": _raio(v, chao, altas, lumes)
			"espinhos": _espinhos(v, chao, altas, pedras, lumes)
			"poco": _poco(v, chao, altas, pedras, lumes)
			"levanta": _levanta(v, chao, altas, pedras, lumes)
			"corrida": _corrida(v, chao, altas, pedras, lumes)
			"roda": _roda(v, chao, lumes)
			"crava": _crava(v, chao, altas, pedras, lumes)
			"voo": _voo(v, altas, pedras, lumes)
			"recolhe": _recolhe(v, chao, altas, lumes)


# --- peças de todos ---

static func _acaso(s: float, i: int) -> float:
	return PancadasAVista._acaso(s, i)


static func _rumo(a: float) -> Vector3:
	return Vector3(sin(a), 0.0, cos(a))


static func _no_chao(onde: Vector3, alto := 0.05) -> Vector3:
	return Vector3(onde.x, alto, onde.z)


## Corre depressa e chega devagar.
static func _sai_de(t: float, em_s: float, forca := 2.4) -> float:
	return 1.0 - pow(1.0 - clampf(t / em_s, 0.0, 1.0), forca)


## Uma fita de `de` a `ate`, de face para a câmara.
func fita(altas: Array[Array], de: Vector3, ate: Vector3, largo: float, forma: float, fase: float, forca: float, cor: float) -> void:
	var camera := get_viewport().get_camera_3d()
	var d := ate - de
	if camera == null or d.length() < 0.05 or forca <= 0.02:
		return
	var z := camera.global_basis.z
	altas.append([de, Vector2(largo, d.length()), forma, fase, forca, cor, 0.0, Basis(d.cross(z).normalized() * largo, d, z)])


func _risca(altas: Array[Array], em: Vector3, rumo: Vector3, comprido: float, grosso: float, forca: float, cor: float) -> void:
	(get_parent() as ElementosAVista).pancadas._risca(altas, em, rumo, comprido, grosso, forca, cor)


func _anel(chao: Array[Array], onde: Vector3, raio: float, s: float, forca: float, cor: float) -> void:
	if forca > 0.02 and raio > 0.05:
		chao.append([_no_chao(onde, 0.06), Vector2.ONE * 2.0 * raio, ElementosAVista.ANEL, s, forca, cor])


## Uma lasca comprida que aponta para `rumo` (no mundo), com o pé em `onde`.
func _ponta(pedras: CristaisAVista, onde: Vector3, rumo: Vector3, largo: float, alto: float, cor: float, brilho := 1.0) -> void:
	if alto <= 0.03:
		return
	var y := rumo.normalized()
	var x := y.cross(Vector3(0.31, 0.2, 0.93)).normalized()
	pedras.por(Transform3D(Basis(x * largo, y * alto, x.cross(y) * largo), onde), PancadasAVista._pedra_de(cor), onde.x + rumo.x, brilho)


## Um osso curvo de três peças: nasce deitado `de` para `fora` e acaba virado `ate` (para dentro, se for menos de zero).
func _curva(pedras: CristaisAVista, pe: Vector3, fora: Vector3, de: float, ate: float, largo: float, alto: float, cor: float) -> void:
	var em := pe
	for i in 3:
		var rumo := (fora * lerpf(de, ate, i / 2.0) + Vector3.UP * (1.0 if i < 2 else 0.75)).normalized()
		_ponta(pedras, em, rumo, largo * (1.0 - 0.24 * i), alto * 1.3, cor, 1.0 + 0.2 * i)
		em += rumo * alto * 0.85


## Um osso inteiro, se a matéria for osso; de outra matéria, a mesma curva em lascas.
func _costela(pedras: CristaisAVista, pe: Vector3, rumo: Vector3, para: Vector3, comprido: float, grosso: float, curva: float, cor: float, tipo := CristaisAVista.COSTELA) -> void:
	if cor == PancadasAVista.OSSO:
		pedras.osso(tipo, pe, rumo, para, comprido, grosso, curva)
		return
	var em := pe
	var eixo := rumo.cross(para).normalized()
	for i in 3:
		var vai := rumo.normalized().rotated(eixo, curva * (i + 0.5) / 3.0)
		_ponta(pedras, em, vai, grosso * (3.2 - 0.8 * i), comprido * 0.46, cor, 1.0 + 0.2 * i)
		em += vai * comprido * 0.31


## Braço que rompe a terra, com a mão aberta a agarrar. `tam` = altura, `sobe` de 0 a 1, `fecha` de 0 a 1.
func _braco(pedras: CristaisAVista, em: Vector3, tam: float, s: float, sobe: float, fecha: float, cor: float) -> void:
	if sobe <= 0.02:
		return
	var camera := get_viewport().get_camera_3d()
	var lado := (camera.global_basis.x if camera else Vector3.RIGHT).rotated(Vector3.UP, 0.7 * sin(s * 3.0))
	var frente := lado.cross(Vector3.UP)
	var tomba := (Vector3.UP + lado * 0.35 * sin(s * 5.0) + frente * 0.15).normalized()
	var pulso := em - Vector3(0, tam * (1.0 - sobe) * 1.1, 0) + tomba * tam * 0.5
	for i in 2:
		pedras_comprido(pedras, pulso - tomba * tam * 0.55 + lado * (i - 0.5) * tam * 0.13, pulso + lado * (i - 0.5) * tam * 0.07, tam * 0.05, cor)
	for i in 4:
		var abre := (i - 1.5) * 0.3
		_costela(pedras, pulso + lado * abre * tam * 0.22, tomba + lado * abre, -frente, tam * (0.62 - 0.05 * absf(i - 1.2)), tam * 0.045, lerpf(0.5, 1.9, fecha), cor, CristaisAVista.DEDO)
	_costela(pedras, pulso - lado * tam * 0.07, tomba * 0.45 - lado, tomba - frente, tam * 0.42, tam * 0.05, lerpf(0.4, 1.3, fecha), cor, CristaisAVista.DEDO)


## Um osso direito de um ponto a outro.
func pedras_comprido(pedras: CristaisAVista, de: Vector3, ate: Vector3, grosso: float, cor: float) -> void:
	var d := ate - de
	if d.length() > 0.05:
		_costela(pedras, de, d, d.cross(Vector3(0.2, 0.3, 0.9)), d.length(), grosso, 0.08, cor, CristaisAVista.COMPRIDO)


# --- formas ---

## O chão por onde a coisa passou: um sulco que cresce atrás dela e fica. O corpo do que voa é de `ElementosAVista`.
func _lanca(v: Dictionary, chao: Array[Array]) -> void:
	var quem: Node3D = (v["quem"] as WeakRef).get_ref() if v.has("quem") else null
	if quem != null and quem.is_inside_tree():
		v["em"] = quem.global_position
		v["t"] = minf(v["t"], 0.5)
	var de := _no_chao(v["onde"])
	var d := _no_chao(v.get("em", de)) - de
	if d.length() < 0.3:
		return
	var resta: float = (float(v["dura"]) - float(v["t"])) / (float(v["dura"]) - 0.5)
	chao.append([de + d * 0.5, Vector2(0.62, d.length()), ElementosAVista.SULCO, v["s"], minf(resta * 1.6, 1.0) + maxf(resta - 0.6, 0.0), v["alma"], atan2(d.x, d.z), null])


## Trespassa: pontas que saem pelas costas de quem apanhou, e lascas que seguem viagem.
func _sai(v: Dictionary, altas: Array[Array], pedras: CristaisAVista, lumes: LumesNoMundo) -> void:
	var t: float = v["t"]
	var f: float = t / v["dura"]
	var onde: Vector3 = v["onde"]
	var rumo: Vector3 = (v.get("rumo", Vector3.FORWARD) as Vector3).normalized()
	var s: float = v["s"]
	var sai := minf(t / 0.05, 1.0) * (1.0 - smoothstep(0.55, 1.0, f))
	for i in 5:
		var abre := rumo.rotated(Vector3.UP, (i - 2) * 0.3) + Vector3(0, 0.38 * (_acaso(s, i) - 0.3), 0)
		_ponta(pedras, onde + rumo * 0.12 + Vector3(0, 0.1 * (i % 2), 0), abre, 0.16, (1.25 - 0.22 * absf(i - 2.0)) * sai, v["cor"], 1.25)
	if t < 0.12:
		var g := t / 0.12
		_risca(altas, onde + rumo * lerpf(0.2, 1.3, g), rumo, 2.3, 0.2 * (1.0 - g), 1.0 - g * g, v["alma"])
		for lado: float in [-1.0, 1.0]:
			_risca(altas, onde + rumo.rotated(Vector3.UP, lado * 0.55) * lerpf(0.3, 1.2, g), rumo.rotated(Vector3.UP, lado * 0.55), 1.2, 0.13, 1.0 - g, v["cor"])
		lumes.por(onde, 2.2, PancadasAVista.LUZ[v["alma"]], 0.9 * (1.0 - g))
	for i in 7:
		var vai := rumo.rotated(Vector3.UP, (_acaso(s, i + 9) - 0.5) * 1.6) * (3.4 + 3.0 * _acaso(s, i + 3)) + Vector3(0, 2.2 * _acaso(s, i + 5), 0)
		var em := onde + vai * t + Vector3(0, -7.5 * t * t, 0)
		if em.y > 0.05:
			pedras.atirar(em, Vector3(i + t * 17.0, i * 2.0, t * 13.0), 0.1, 0.34 * (1.0 - f * f), PancadasAVista._pedra_de(v["cor"]), 1.1)


## De um ponto a outro: a linha salta de desenho três vezes, estala em quem apanha, e o chão por baixo fica riscado.
func _raio(v: Dictionary, chao: Array[Array], altas: Array[Array], lumes: LumesNoMundo) -> void:
	var t: float = v["t"]
	var de: Vector3 = v["onde"]
	var em: Vector3 = v["em"]
	var s: float = v["s"]
	var cor: float = v["cor"]
	var d := _no_chao(em) - _no_chao(de)
	var fica := 1.0 - smoothstep(0.45, 1.0, t / float(v["dura"]))
	if d.length() > 0.4:
		chao.append([_no_chao(de) + d * 0.5, Vector2(0.55, d.length()), ElementosAVista.SULCO, s, fica + 0.9 * maxf(1.0 - t / 0.45, 0.0), cor, atan2(d.x, d.z), null])
	chao.append([_no_chao(em), Vector2.ONE * 1.9, ElementosAVista.RACHA, 0.9 * fica, maxf(1.0 - t / 0.6, 0.01), cor, s])
	if t < 0.3:
		var f := t / 0.3
		var salto := floorf(t / 0.065)
		fita(altas, de, em, 1.9, ElementosAVista.RAIO, s + salto * 5.3, 1.0 if f < 0.55 else 1.0 - (f - 0.55) / 0.45, cor)
		lumes.por((de + em) * 0.5, 3.4, PancadasAVista.LUZ[cor], 1.1 * (1.0 - f))
	if t < 0.14:
		var g := t / 0.14
		for i in 8:
			var a := TAU * (i + _acaso(s, i)) / 8.0
			var sai := Vector3(sin(a), 0.9 * _acaso(s, i + 9) - 0.25, cos(a)).normalized()
			_risca(altas, em + sai * (0.25 + 0.75 * g), sai, 0.95 * (1.0 - 0.5 * g), 0.11, 1.0 - g, cor)
	if t > 0.05 and t < 0.55:  # ainda lhe corre pelo corpo
		var salto := floorf(t / 0.07)
		for i in 2:
			var a := s + salto * 2.1 + i * 2.6
			var pe := _no_chao(em, 0.15) + Vector3(sin(a), 0, cos(a)) * 0.42
			fita(altas, pe, pe + Vector3(-sin(a) * 0.5, 1.5, -cos(a) * 0.5), 0.9, ElementosAVista.RAIO, a, 0.9 * (1.0 - (t - 0.05) / 0.5), cor)


## Rebenta de dentro para fora: uma coroa de pontas rompe do chão e tomba para os lados, a onda corre até onde fere, e o que voou fica
## espalhado. O meio fica livre: quem apanhou está lá de pé. `pares` de costelas, ou `coroa` delas; `caveiras` = quantas.
func _espinhos(v: Dictionary, chao: Array[Array], altas: Array[Array], pedras: CristaisAVista, lumes: LumesNoMundo) -> void:
	var t: float = v["t"]
	var onde: Vector3 = v["onde"]
	var raio: float = v["raio"]
	var s: float = v["s"]
	var cor: float = v["cor"]
	var alma: float = v["alma"]
	var fica := 1.0 - smoothstep(0.6, 1.0, t / float(v["dura"]))
	chao.append([_no_chao(onde), Vector2.ONE * 2.15 * raio * minf(0.5 + t * 9.0, 1.0), ElementosAVista.RACHA, fica, maxf(pow(maxf(1.0 - t / 0.45, 0.0), 1.5), 0.01), alma, s])
	if t < 0.42:
		_anel(chao, onde, raio * lerpf(0.25, 1.0, _sai_de(t, 0.2)), s, 1.0 if t < 0.2 else 1.0 - (t - 0.2) / 0.22, cor)
	if t < 0.3:
		lumes.por(onde + Vector3(0, 0.7, 0), raio * 1.5, PancadasAVista.LUZ[alma], 1.5 * (1.0 - t / 0.3))
	var quantas := int(v.get("pares", 4))
	if t < 0.85 and v.has("coroa"):  # a pancada da mão grande: costelas que tombam para fora, em flor
		var coroa := int(v["coroa"])
		var sobe := _sai_de(t, 0.1, 3.0) * (1.0 - smoothstep(0.5, 0.85, t))
		for i in coroa:
			var fora := _rumo(TAU * (i + 0.4 * _acaso(s, i)) / coroa + s)
			var pe := _no_chao(onde, 0.0) + fora * raio * (0.45 + 0.12 * _acaso(s, i + 3))
			chao.append([pe, Vector2.ONE * 1.1 * minf(t / 0.08, 1.0), ElementosAVista.POCO, s + i, fica, alma])
			_costela(pedras, pe - Vector3(0, 0.12, 0), Vector3.UP + fora * 0.25, fora, raio * (0.5 + 0.22 * _acaso(s, i + 7)) * sobe, 0.15 * minf(sobe * 2.0, 1.0), 1.15, cor)
	elif t < 0.85:  # a caixa das costelas rompe do chão e fecha-se sobre eles: pares, do fundo para a frente
		var camera := get_viewport().get_camera_3d()
		var lado := (camera.global_basis.x if camera else Vector3.RIGHT).rotated(Vector3.UP, 0.42)
		var eixo := lado.cross(Vector3.UP)
		for i in quantas:
			var ha := t - 0.022 * i
			if ha <= 0.0:
				continue
			var onde_vai := (i + 0.5) / quantas * 2.0 - 1.0  # -1 no fundo, 1 à frente
			var sobe := _sai_de(ha, 0.1, 3.0) * (1.0 - smoothstep(0.52, 0.83, ha))
			var cheio := sqrt(1.0 - 0.55 * onde_vai * onde_vai)
			for d: float in [-1.0, 1.0]:
				var pe := _no_chao(onde, 0.0) + eixo * onde_vai * raio * 0.62 + lado * d * raio * 0.5 * cheio
				chao.append([pe, Vector2(0.95, 0.95) * minf(ha / 0.08, 1.0), ElementosAVista.POCO, s + i + d, fica, alma])
				_costela(pedras, pe - Vector3(0, 0.12, 0), Vector3.UP + lado * d * 0.75 - eixo * 0.12, -lado * d, raio * 1.02 * cheio * sobe, 0.135 * minf(sobe * 2.0, 1.0), lerpf(1.1, 2.25, _sai_de(ha, 0.34)), cor)
	if t < 0.2:
		var g := t / 0.2
		for i in 12:
			var sai := (_rumo(TAU * (i + 0.7 * _acaso(s, i + 30)) / 12.0) + Vector3(0, 0.7 * _acaso(s, i + 31), 0)).normalized()
			_risca(altas, onde + sai * raio * lerpf(0.3, 1.05, sqrt(g)) + Vector3(0, 0.3, 0), sai, 1.15 * (1.0 - 0.5 * g), 0.12, 1.0 - g * g, cor if i % 3 else alma)
	if t < 0.75:
		var g := t / 0.75
		for i in 7:
			var fora := _rumo(TAU * (i + _acaso(s, i + 50)) / 7.0)
			altas.append([_no_chao(onde, -0.35 + 0.25 * g) + fora * raio * (0.35 + 0.5 * _sai_de(t, 0.5)), Vector2.ONE * (0.8 + 0.7 * g), ElementosAVista.NEVOA, s + i, 0.8 * pow(1.0 - g, 1.3), PancadasAVista.TERRA])
	(get_parent() as ElementosAVista).pancadas._ossos({"dura": v["dura"], "s": s + 3.0}, t, onde + Vector3(0, 0.5, 0), raio * 0.95, 9, pedras, 1.35)
	for i in int(v.get("caveiras", 0)):
		_caveira(altas, _no_chao(onde, 0.7) + _rumo(s + i * 2.1) * 0.35 * i, t - 0.03, 0.55, 1.25, s + i, alma)


func _caveira(altas: Array[Array], de: Vector3, t: float, dura: float, lado: float, s: float, cor: float) -> void:
	if t <= 0.0 or t >= dura:
		return
	var f := t / dura
	var salta := 1.0 + 0.35 * maxf(1.0 - t / 0.1, 0.0)
	altas.append([de + Vector3(0.12 * sin(s + f * 5.0), 1.1 * _sai_de(t, dura, 1.8), 0), Vector2.ONE * lado * minf(t / 0.06, 1.0) * salta, ElementosAVista.CAVEIRA, s + f * 2.0, 1.0 - smoothstep(0.55, 1.0, f), cor])


## O chão abre-se e engole: um poço que roda, fitas que correm para dentro, e dedos que se fecham na beira. `dedos`, `raio` da boca;
## `puxa` = de quão longe arrasta.
func _poco(v: Dictionary, chao: Array[Array], altas: Array[Array], pedras: CristaisAVista, lumes: LumesNoMundo) -> void:
	var t: float = v["t"]
	var f: float = t / v["dura"]
	var onde: Vector3 = v["onde"]
	var raio: float = v["raio"]
	var s: float = v["s"]
	var alma: float = v["alma"]
	var abre := _sai_de(t, 0.16, 2.0) * (1.0 - 0.8 * smoothstep(0.72, 1.0, f))
	var ve := 1.0 - smoothstep(0.78, 1.0, f)
	chao.append([_no_chao(onde, 0.07), Vector2.ONE * 4.0 * raio * abre, ElementosAVista.POCO, s + t * 0.55, ve, alma])
	lumes.por(_no_chao(onde, 0.5), 2.6 * raio, PancadasAVista.LUZ[alma], 1.1 * (1.0 - f))
	var puxa: float = v.get("puxa", 0.0)
	if puxa > 0.0 and t < 0.5:
		var g := t / 0.5
		for i in 9:
			var a := TAU * (i + 0.5 * _acaso(s, i)) / 9.0
			var cauda := puxa * (1.0 - pow(maxf(g * 1.25 - 0.25, 0.0), 1.6))
			var cabeca := maxf(puxa * (1.0 - pow(minf(g * 1.35, 1.0), 1.6)), raio * 0.35)
			fita(altas, _no_chao(onde, 0.3) + _rumo(a) * cauda, _no_chao(onde, 0.25) + _rumo(a + 0.45 * g) * cabeca, 0.75, ElementosAVista.RASTO, s + i * 2.3, minf(g * 6.0, 1.0) * (1.0 - g * g * g), alma)
		_anel(chao, onde, puxa * (1.0 - 0.75 * g * g), s, sin(PI * minf(g + 0.15, 1.0)), alma)
	var dedos := int(v.get("dedos", 0))
	var sobe := _sai_de(t - 0.06, 0.14, 2.0) * (1.0 - smoothstep(0.74, 0.95, f))
	var fecha := smoothstep(0.1, 0.6, f)
	if sobe > 0.0 and v.has("mao"):
		_mao(pedras, onde, raio, sobe, fecha, v["cor"])
	elif sobe > 0.0:
		for i in dedos:
			var fora := _rumo(TAU * (i + 0.35 * _acaso(s, i + 4)) / dedos + s)
			_costela(pedras, _no_chao(onde, -0.1) + fora * raio * 1.02, Vector3.UP + fora * lerpf(0.9, 0.3, fecha), -fora, raio * 1.15 * sobe, 0.085 * sobe, lerpf(0.9, 2.0, fecha), v["cor"], CristaisAVista.DEDO)
	if t < 0.6:
		for i in 8:
			var a := TAU * (i + _acaso(s, i + 20)) / 8.0
			var em := _no_chao(onde, 0.1 + (2.2 + 2.0 * _acaso(s, i + 23)) * t - 8.0 * t * t) + _rumo(a) * raio * (0.8 + 1.1 * t)
			if em.y > 0.03:
				pedras.atirar(em, Vector3(a + t * 11.0, i, t * 8.0), 0.16, 0.26, 2.0, 0.45)


## A mão grande, de palma para cima por baixo deles: o pulso e os ossos da palma no fundo do poço, quatro dedos de um lado e o polegar do
## outro. Vira-se sempre para a câmara, para se ver que é mão; a frente fica aberta, para se ver quem ela agarra.
func _mao(pedras: CristaisAVista, onde: Vector3, raio: float, sobe: float, fecha: float, cor: float) -> void:
	var camera := get_viewport().get_camera_3d()
	var lado := camera.global_basis.x if camera else Vector3.RIGHT
	var fundo := Vector3.UP.cross(lado)  # para longe da câmara
	raio *= 1.3  # maior do que o monte de gente que agarra
	var c := _no_chao(onde, 0.0)
	var pulso := c - fundo * raio * 1.05 + lado * raio * 0.15
	var desce := Vector3(0, -0.5 * (1.0 - sobe), 0)
	const DEDOS: Array[Array] = [[-0.62, 1.95], [-0.12, 2.2], [0.38, 2.05], [0.9, 1.65]]
	for d in DEDOS:
		var fora: Vector3 = fundo * cos(d[0]) + lado * sin(d[0])
		var no := c + fora * raio * 1.3
		pedras_comprido(pedras, pulso + fora * raio * 0.3 + Vector3(0, 0.1, 0) + desce, no + Vector3(0, 0.16, 0) + desce, 0.15, cor)
		_costela(pedras, no + Vector3(0, 0.05, 0) + desce, Vector3.UP + fora * lerpf(0.75, 0.25, fecha), -fora, raio * float(d[1]) * sobe, 0.2, lerpf(0.6, 1.9, fecha), cor, CristaisAVista.DEDO)
	var do_polegar := (-lado * 0.97 - fundo * 0.25).normalized()
	pedras_comprido(pedras, pulso + do_polegar * raio * 0.15 + Vector3(0, 0.1, 0) + desce, c + do_polegar * raio * 1.25 + Vector3(0, 0.16, 0) + desce, 0.17, cor)
	_costela(pedras, c + do_polegar * raio * 1.25 + Vector3(0, 0.05, 0) + desce, Vector3.UP + do_polegar * lerpf(0.8, 0.4, fecha), -do_polegar, raio * 1.45 * sobe, 0.2, lerpf(0.5, 1.5, fecha), cor, CristaisAVista.DEDO)


## Todo o chão em volta dá os mortos: a onda corre até `raio` e, por onde passa, mãos rompem a terra e as caveiras sobem.
func _levanta(v: Dictionary, chao: Array[Array], altas: Array[Array], pedras: CristaisAVista, lumes: LumesNoMundo) -> void:
	var t: float = v["t"]
	var onde: Vector3 = v["onde"]
	var raio: float = v["raio"]
	var s: float = v["s"]
	var alma: float = v["alma"]
	var em_s := 0.5
	if t < em_s + 0.3:
		_anel(chao, onde, raio * lerpf(0.1, 1.0, _sai_de(t, em_s, 1.7)), s, 1.0 if t < em_s else 1.0 - (t - em_s) / 0.3, alma)
	lumes.por(_no_chao(onde, 0.8), raio * 1.1, PancadasAVista.LUZ[alma], 0.6 * maxf(1.0 - t / 0.45, 0.0))
	var maos := int(v.get("maos", 9))
	for i in maos:
		var longe := raio * (0.32 + 0.6 * _acaso(s, i))
		var em := _no_chao(onde) + _rumo(TAU * (i + 0.5 * _acaso(s, i + 30)) / maos) * longe
		var ha := t - em_s * (1.0 - pow(maxf(1.0 - longe / raio, 0.0), 1.0 / 1.7))  # desde que a onda ali passou
		if ha < 0.0 or ha > 0.95:
			continue
		var fecha := 1.0 - smoothstep(0.7, 0.95, ha)
		chao.append([em + Vector3(0, 0.02, 0), Vector2.ONE * 2.3 * _sai_de(ha, 0.12), ElementosAVista.POCO, s + i + ha * 0.5, fecha, alma])
		var sobe := _sai_de(ha, 0.13, 2.2) * (1.0 - smoothstep(0.55, 0.85, ha))
		if v.has("bracos"):
			_braco(pedras, em, 1.55, s + i * 1.3, sobe, smoothstep(0.1, 0.5, ha), v["cor"])
		else:
			for j in 4:  # os dedos
				var fora := _rumo(TAU * j / 4.0 + i)
				_costela(pedras, em + fora * 0.3 - Vector3(0, 0.1, 0), Vector3.UP + fora * 0.8, -fora, 1.05 * sobe, 0.075, lerpf(0.9, 1.9, smoothstep(0.1, 0.5, ha)), v["cor"], CristaisAVista.DEDO)
		if i < int(v.get("caveiras", 0)):
			_caveira(altas, em + Vector3(0, 0.55, 0), ha - 0.08, 0.7, 1.15, s + i * 1.7, alma)


## A ordem: os mortos correm baixo, de quem manda até ao ponto. Vultos dobrados para a frente, a terra que lhes salta dos pés, e os rastos
## que ficam. `de` = quem manda.
func _corrida(v: Dictionary, chao: Array[Array], altas: Array[Array], pedras: CristaisAVista, lumes: LumesNoMundo) -> void:
	var t: float = v["t"]
	var s: float = v["s"]
	var alma: float = v["alma"]
	var de := _no_chao(v["onde"])
	var em := _no_chao(v["em"])
	var d := em - de
	if d.length() < 1.0:
		d = Vector3(0, 0, 1.0)
	var rumo := d.normalized()
	var ao_lado := rumo.cross(Vector3.UP)
	var camera := get_viewport().get_camera_3d()
	var para := 1.0 if camera == null or rumo.dot(camera.global_basis.x) >= 0.0 else -1.0
	var longe := d.length()
	for i in 7:
		var faixa := (i - 3.0) * 0.55 + 0.3 * (_acaso(s, i) - 0.5)
		var sai := 0.03 * ((i * 5) % 8)  # não saem em linha
		var corre := clampf((t - sai) / 0.42, 0.0, 1.0)
		if corre <= 0.0:
			continue
		var comeca := de + ao_lado * faixa * 0.55 + rumo * 1.5
		var acaba := em + ao_lado * faixa * 1.25 + rumo * (0.6 * _acaso(s, i + 9) - 0.2)
		var anda := corre * corre * (1.6 - 0.6 * corre)
		var agora := comeca.lerp(acaba, anda)
		var feito := agora - comeca
		if feito.length() > 0.4:  # o rasto: terra arrastada, ainda quente atrás deles
			chao.append([comeca + feito * 0.5, Vector2(0.72 if i % 2 else 0.5, feito.length()), ElementosAVista.SULCO, s + i * 3.0, (1.0 - smoothstep(0.8, 1.5, t)) + 0.55 * maxf(1.0 - t / 0.55, 0.0), alma, atan2(d.x, d.z), null])
		if corre < 1.0:
			altas.append([agora, Vector2(1.5, 1.22) * (0.85 + 0.3 * _acaso(s, i + 4)), ElementosAVista.VULTO, para * (1.0 + s * 0.1 + i * 1.7), minf(corre * 6.0, 1.0) * (1.0 - smoothstep(0.82, 1.0, corre)), alma])
		for k in 3:  # o pó fica onde o pé bateu
			var la := (0.15 + 0.35 * k) * (0.8 + 0.4 * _acaso(s, i + 20))
			var ha := t - sai - 0.42 * sqrt(la)
			if ha > 0.0 and ha < 0.55:
				var g := ha / 0.55
				altas.append([comeca.lerp(acaba, la) + Vector3(0, -0.3 + 0.35 * g, 0) - rumo * 0.5 * g, Vector2.ONE * (0.8 + 1.1 * _sai_de(ha, 0.55)), ElementosAVista.NEVOA, s + i * 2.0 + k, 0.8 * (1.0 - g), PancadasAVista.OSSO if k % 2 else PancadasAVista.TERRA])
		if corre > 0.05 and corre < 1.0:
			for k in 2:
				var salta := fposmod(t * 5.0 + i * 0.37 + k * 0.5, 1.0)
				pedras.atirar(agora - rumo * (0.3 + 0.9 * salta) + Vector3(0, 0.1 + 1.3 * salta * (1.0 - salta), 0) + ao_lado * (k - 0.5) * 0.4, Vector3(t * 15.0 + i, k, t * 11.0), 0.1, 0.17, 2.0, 0.5)
	var ha := t - 0.4
	if ha > 0.0 and ha < 0.5:  # chegam, e a terra levanta à volta
		for i in 7:
			var fora := _rumo(TAU * (i + _acaso(s, i + 40)) / 7.0)
			altas.append([em + fora * (0.7 + 1.5 * _sai_de(ha, 0.5)) + Vector3(0, -0.35, 0), Vector2.ONE * (0.9 + ha * 1.4), ElementosAVista.NEVOA, s + i, 0.8 * (1.0 - ha / 0.5), PancadasAVista.OSSO if i % 2 else PancadasAVista.TERRA])
	lumes.por(de + d * clampf(t / 0.45, 0.0, 1.0) + Vector3(0, 0.6, 0), minf(longe, 3.0), PancadasAVista.LUZ[alma], 0.35 * maxf(1.0 - t / 0.6, 0.0))


## Só a onda: para quem não pede mais nada.
func _roda(v: Dictionary, chao: Array[Array], lumes: LumesNoMundo) -> void:
	var t: float = v["t"]
	_anel(chao, v["onde"], float(v["raio"]) * lerpf(0.2, 1.0, _sai_de(t, 0.24)), v["s"], 1.0 - smoothstep(0.24, 0.5, t), v["cor"])
	lumes.por(v["onde"] + Vector3(0, 0.6, 0), float(v["raio"]) * 1.3, PancadasAVista.LUZ[v["alma"]], 0.8 * maxf(1.0 - t / 0.2, 0.0))


## Uma coisa pesada que se crava: a onda curta, a racha quente, e o que saltou à volta dela.
func _crava(v: Dictionary, chao: Array[Array], altas: Array[Array], pedras: CristaisAVista, lumes: LumesNoMundo) -> void:
	var t: float = v["t"]
	var f: float = t / v["dura"]
	var onde: Vector3 = v["onde"]
	var raio: float = v["raio"]
	var s: float = v["s"]
	var cor: float = v["cor"]
	chao.append([_no_chao(onde), Vector2.ONE * 2.3 * raio * minf(0.5 + t * 8.0, 1.0), ElementosAVista.RACHA, 1.0 - smoothstep(0.55, 1.0, f), maxf(pow(maxf(1.0 - t / 0.9, 0.0), 1.3), 0.01), cor, s])
	if t < 0.4:
		_anel(chao, onde, raio * 1.25 * lerpf(0.2, 1.0, _sai_de(t, 0.2)), s, 1.0 - smoothstep(0.18, 0.4, t), cor)
		lumes.por(onde + Vector3(0, 0.6, 0), 2.8, PancadasAVista.LUZ[cor], 1.1 * (1.0 - t / 0.4))
	if t < 0.16:
		for i in 9:
			var sai := _rumo(TAU * (i + 0.6 * _acaso(s, i)) / 9.0) + Vector3(0, 0.5 * _acaso(s, i + 9), 0)
			_risca(altas, _no_chao(onde, 0.2) + sai * raio * lerpf(0.2, 1.1, sqrt(t / 0.16)), sai, 0.9, 0.11, 1.0 - t / 0.16, cor)
	for i in 9:
		var y := maxf(0.05 + (2.4 + 2.0 * _acaso(s, i + 20)) * t - 9.0 * t * t, 0.04)
		var em := _no_chao(onde, y) + _rumo(TAU * (i + _acaso(s, i + 21)) / 9.0) * raio * (0.25 + 0.7 * (1.0 - exp(-t * 5.0)))
		pedras.atirar(em, Vector3(1.5 if y < 0.05 else i + t * 13.0, i * 2.0, 0.3 if y < 0.05 else t * 9.0), 0.11, 0.24 * minf((1.0 - f) * 4.0, 1.0), PancadasAVista._pedra_de(cor), 0.7)


## Uma língua que salta de um sítio a alguém, em arco: cabeça viva, rasto escuro.
func _voo(v: Dictionary, altas: Array[Array], pedras: CristaisAVista, lumes: LumesNoMundo) -> void:
	var t: float = v["t"]
	var cor: float = v["cor"]
	var s: float = v["s"]
	var de: Vector3 = v["onde"]
	var em: Vector3 = v["em"]
	var onde_vai := func(f: float) -> Vector3: return de.lerp(em, f) + Vector3(0, 0.7 * sin(f * PI), 0)
	var f := minf(t / 0.2, 1.0)
	var cabeca: Vector3 = onde_vai.call(f)
	var cauda: Vector3 = onde_vai.call(maxf(f - 0.6, 0.0))
	var some := 1.0 - clampf((t - 0.2) / 0.14, 0.0, 1.0)
	fita(altas, cauda, cabeca + (cabeca - cauda).normalized() * 0.2, 0.85, ElementosAVista.RASTO, s, some, cor)
	lumes.por(cabeca, 2.4, PancadasAVista.LUZ[cor], 0.8 * some)
	if f < 1.0:
		if cor == PancadasAVista.FRIO:
			_ponta(pedras, cabeca, em - de, 0.2, 0.7, cor, 1.3)
		else:
			altas.append([cabeca - Vector3(0, 0.3, 0), Vector2(0.5, 0.75), ElementosAVista.FOGO, s, 1.0])
	else:
		var g := (t - 0.2) / 0.14
		for i in 7:
			var sai := (_rumo(TAU * (i + _acaso(s, i)) / 7.0) + Vector3(0, 0.6 * _acaso(s, i + 5), 0)).normalized()
			_risca(altas, em + sai * lerpf(0.15, 0.85, g), sai, 0.75, 0.1, 1.0 - g, cor)


## Arranca-lhes o que têm: de cada um sai uma fita que corre para a mão de quem chama, a beira fecha-se sobre ele, e fica a fuligem no chão.
func _recolhe(v: Dictionary, chao: Array[Array], altas: Array[Array], lumes: LumesNoMundo) -> void:
	var t: float = v["t"]
	var para: Vector3 = v["onde"] + Vector3(0, 1.2, 0)
	var s: float = v["s"]
	var cor: float = v["cor"]
	var todos: Array = v["todos"]
	for i in mini(todos.size(), 12):
		var de: Vector3 = todos[i] + Vector3(0, 1.0, 0)
		var ha := t - 0.025 * (i % 5)
		if ha < 0.0:
			continue
		chao.append([_no_chao(de), Vector2.ONE * 1.9, TrevasAVista.QUEIMADO, s + i, maxf(0.6 - ha * 2.0, 0.0), 1.0 - smoothstep(0.5, 1.2, ha)])
		if ha < 0.26:
			_anel(chao, de, lerpf(1.35, 0.25, _sai_de(ha, 0.26, 1.6)), s + i, 1.0 - 0.4 * ha / 0.26, cor)
		if ha < 0.5:
			var f := ha / 0.5
			for j in 2:  # o lume estica-se, fino, e só larga a pessoa quando já lhe chegou à mão
				fita(altas, de + Vector3(0, 0.25 - 0.5 * j, 0), para, 2.0, ElementosAVista.FIO, s + i * 3.7 + j * 1.9, clampf(ha * 2.0 - 0.06 * j, 0.02, 1.0), cor)
	if t > 0.28 and t < 0.66:  # chegou à mão
		var g := (t - 0.28) / 0.38
		altas.append([para - Vector3(0, 0.3, 0), Vector2(0.55, 0.9) * sin(PI * g), ElementosAVista.FOGO if cor == PancadasAVista.FOGO else ElementosAVista.CLARAO, s, sin(PI * g), cor])
		lumes.por(para, 2.6, PancadasAVista.LUZ[cor], 0.9 * sin(PI * g))
		_anel(chao, para, lerpf(1.6, 0.5, g), s, 1.0 - g, cor)
