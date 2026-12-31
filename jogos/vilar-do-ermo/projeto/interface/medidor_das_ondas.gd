class_name MedidorDasOndas
extends Control
## No alto da tela durante as Ondas: a onda, o tempo na lança de ferro do chefe, as Almas a subir e as ofertas em vigor. Com o chefe em
## cena a lança é dele, e só a linha das Almas fica. O lume sai de quem caiu e o número sobe quando ele chega.

const VOO_S := 0.55
const NO_MAXIMO := 12
const DAS_ALMAS_Y := 106.0

var jornada: Jornada
var ensaio := false
var _mostra := 0
var _salto := 0.0
## [de onde saiu (na tela), quanto vale, há quanto tempo]
var _lumes: Array[Dictionary] = []
var _fora := 0.0


func _init() -> void:
	size = Vector2(420, 120)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	hide()


func _ready() -> void:
	Eventos.almas_mudaram.connect(_mudaram)
	Eventos.ondas_onda.connect(func(n: int, _de: int) -> void:
		if n == 1:
			_mostra = 0
			_lumes.clear())
	Eventos.ondas_fora.connect(func(s: float) -> void: _fora = s)
	Eventos.ondas_acabaram.connect(func(_c: String) -> void: _fora = 0.0)


func _mudaram(total: int, mais: int, onde: Vector3) -> void:
	if mais <= 0:
		_mostra = total
		return
	var camera := get_viewport().get_camera_3d()
	var de := camera.unproject_position(onde + Vector3(0, 0.9, 0)) - position if camera else size / 2.0
	var n := mini(mais, 6)
	for i in n:
		if _lumes.size() >= NO_MAXIMO:  # os mais velhos contam já
			_chegou(_lumes.pop_front())
		_lumes.append({"de": de, "vale": mais / n + (1 if i < mais % n else 0), "t": -0.06 * i, "lado": randf_range(-70.0, 70.0)})


func _chegou(l: Dictionary) -> void:
	_mostra += int(l["vale"])
	_salto = 1.0


## O HUD chama mesmo escondido.
func passo(delta: float) -> void:
	var o := jornada.atividades.ondas if is_instance_valid(jornada) else null
	visible = ensaio or o != null and o.andando()
	if not visible:
		_lumes.clear()
		return
	_salto = move_toward(_salto, 0.0, delta * 3.5)
	for l in _lumes.duplicate():
		l["t"] += delta / VOO_S
		if l["t"] >= 1.0:
			_lumes.erase(l)
			_chegou(l)
	if _lumes.is_empty() and o != null:
		_mostra = o.almas
	queue_redraw()


func _draw() -> void:
	var o := jornada.atividades.ondas if is_instance_valid(jornada) else null
	if o == null:
		return
	if ensaio:
		_tempo("Onda 0123456789 de 5", 0.5, "0:00 Volte ao adro", Estilo.DESTAQUE)
		for q: String in o.regra()["ofertas"]:
			TelaDasOndas.icone(self, o.regra()["ofertas"][q]["icone"], Vector2(210, 100), 40.0)
	elif o.onda <= o.quantas():
		var s := ceili(o.resta)
		if _fora > 0.0:
			_tempo("Volte ao adro", _fora / float(o.regra()["limite"]["volta_s"]), "%d s" % ceili(_fora), Estilo.VIDA_BAIXA)
		else:
			_tempo("Onda %d de %d" % [o.onda, o.quantas()], o.resta / float(o.regra()["onda_s"]), "%d s" % s, Estilo.AVISO if s <= 5 else Estilo.DESTAQUE)
	elif _fora > 0.0:
		var fonte := Estilo.titulo()
		draw_string_outline(fonte, Vector2(0, DAS_ALMAS_Y + 32.0), "Volte ao adro: %d s" % ceili(_fora), HORIZONTAL_ALIGNMENT_CENTER, size.x, 27, 8, Color(0.02, 0.02, 0.02, 0.9))
		draw_string(fonte, Vector2(0, DAS_ALMAS_Y + 32.0), "Volte ao adro: %d s" % ceili(_fora), HORIZONTAL_ALIGNMENT_CENTER, size.x, 27, Estilo.VIDA_BAIXA)
	_almas(o)
	for l in _lumes:
		_lume(l)


## A lança do chefe, cheia de tempo. O nome da onda à esquerda por cima dela, os segundos à direita.
func _tempo(nome: String, parte: float, quanto: String, cor: Color) -> void:
	var meio := BarraDoChefe.MEIO
	var b := Rect2(62.0, meio - 9.0, size.x - 124.0, 18.0)
	Folhas.liso(self, "luta", b, Color(0.016, 0.012, 0.012))
	Folhas.liso(self, "luta", Rect2(b.position, Vector2(b.size.x * parte, b.size.y)), cor.darkened(0.35))
	Folhas.liso(self, "luta", Rect2(b.position + Vector2(0, 5), Vector2(b.size.x * parte, 2.0)), Color(cor.lightened(0.5), 0.55))
	Folhas.por(self, "luta", "chefe", Rect2(Vector2(0, meio - BarraDoChefe.LANCA.y / 2.0), BarraDoChefe.LANCA))
	var fonte := Estilo.titulo()
	for par: Array in [[nome, HORIZONTAL_ALIGNMENT_LEFT, Estilo.TEXTO], [quanto, HORIZONTAL_ALIGNMENT_RIGHT, cor.lightened(0.3)]]:
		draw_string_outline(fonte, Vector2(48, 25), par[0], par[1], size.x - 96.0, 27, 8, Color(0.02, 0.02, 0.02, 0.9))
		draw_string(fonte, Vector2(48, 25), par[0], par[1], size.x - 96.0, 27, par[2])


func _onde_as_almas(o: Ondas) -> Vector2:
	return Vector2(size.x / 2.0 - 34.0 - 23.0 * o.ofertas.size(), DAS_ALMAS_Y)


func _almas(o: Ondas) -> void:
	var onde := _onde_as_almas(o)
	draw_set_transform(onde, 0.0, Vector2.ONE * (1.0 + 0.22 * _salto))
	TelaDasOndas.das_almas(self, _mostra if not ensaio else 1234567890, Vector2.ZERO, 34, TelaDasOndas.ALMA.lerp(Color.WHITE, 0.6 * _salto))
	draw_set_transform(Vector2.ZERO)
	for i in o.ofertas.size():
		TelaDasOndas.icone(self, o.regra()["ofertas"][o.ofertas[i]]["icone"], Vector2(onde.x + 104.0 + 46.0 * i, DAS_ALMAS_Y - 12.0), 44.0)


## Sai devagar de quem caiu, faz uma curva e cai no contador.
func _lume(l: Dictionary) -> void:
	var t := clampf(l["t"], 0.0, 1.0)
	if l["t"] < 0.0:
		return
	var f := t * t * (3.0 - 2.0 * t)
	var fim := _onde_as_almas(jornada.atividades.ondas) + Vector2(14, -12)
	var de: Vector2 = l["de"]
	var meio := de.lerp(fim, 0.35) + Vector2(l["lado"], -60.0)
	var p := de.lerp(meio, f).lerp(meio.lerp(fim, f), f)
	Folhas.no_meio(self, "luta", "halo", p, 54.0, Color(TelaDasOndas.ALMA, 0.5))
	Folhas.no_meio(self, "luta", "s_fogo", p, lerpf(34.0, 24.0, f), TelaDasOndas.ALMA.lightened(0.35))
