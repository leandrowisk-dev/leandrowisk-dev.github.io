class_name TelaDaAmostra
extends Control
## Os dedos e o pouco que se mostra na amostra. Desenha-se inteira aqui: nenhum nó, dois ou três desenhos.
## Cada dedo tem o seu dono (o andar, um botão, uma escolha), por isso anda-se e bate-se ao mesmo tempo. Teclado também: setas, espaço, Q.

signal escolheu(teto: int)
signal recomecou

const RAIO := 92.0
const ESCOLHAS := [[0, "Auto"], [24, "24"], [40, "40"], [60, "60"]]
const ESCURO := Color(0.05, 0.06, 0.09, 0.62)
const CLARO := Color(0.93, 0.95, 0.98)
const VERDE := Color(0.36, 0.95, 0.76)
const CORES := {"gelo": Color(0.5, 0.82, 1.0), "brasa": Color(1.0, 0.5, 0.16), "sangramento": Color(0.88, 0.16, 0.18)}

var golpe := false
var area := false
var caido := false:
	set(v):
		caido = v
		_pode_recomecar = Time.get_ticks_msec() + 900
var _pode_recomecar := 0
## Toque curto entre dois passos não se perde: fica aqui até a regra o levar (`pedido`).
var _tocado := {"golpe": false, "area": false}
var _dedos: Dictionary = {}  # índice -> {dono, de, em}
var _letra := ThemeDB.fallback_font
var _v := {"q": 0.0, "vivos": 0, "teto": 40, "auto": true, "vida": 1.0, "area": 1.0, "elemento": "gelo"}


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE


func mostrar(q: float, vivos: int, teto: int, automatico: bool, vida: float, da_area: float, elemento: String) -> void:
	_v = {"q": q, "vivos": vivos, "teto": teto, "auto": automatico, "vida": clampf(vida, 0.0, 1.0), "area": clampf(da_area, 0.0, 1.0), "elemento": elemento}
	golpe = _algum("golpe") or Input.is_physical_key_pressed(KEY_SPACE)
	area = _algum("area") or Input.is_physical_key_pressed(KEY_Q)
	queue_redraw()


func andar() -> Vector2:
	for d: Dictionary in _dedos.values():
		if d["dono"] == "andar":
			var o := ((d["em"] as Vector2) - (d["de"] as Vector2)) / RAIO
			return o.limit_length(1.0) if o.length() > 0.15 else Vector2.ZERO
	return Input.get_vector("esquerda", "direita", "cima", "baixo")


func _algum(dono: String) -> bool:
	return _dedos.values().any(func(d: Dictionary) -> bool: return d["dono"] == dono)


## O app saiu da frente, ou a partida recomeçou: larga tudo, senão ele andava sozinho.
func soltar() -> void:
	_dedos.clear()
	_tocado = {"golpe": false, "area": false}


## Tocou neste botão desde a última pergunta?
func pedido(dono: String) -> bool:
	var sim: bool = _tocado[dono]
	_tocado[dono] = false
	return sim


func _notification(aviso: int) -> void:
	if aviso == NOTIFICATION_APPLICATION_FOCUS_OUT:
		soltar()


# --- onde está cada coisa ---

func _botao_do_golpe() -> Vector2:
	return size - Vector2(130, 130)


func _botao_da_area() -> Vector2:
	return size - Vector2(290, 104)


func _escolha(k: int) -> Rect2:
	return Rect2(size.x - 16 - (ESCOLHAS.size() - k) * 82, 56, 76, 52)


func _input(e: InputEvent) -> void:
	if e is InputEventScreenTouch:
		var t := e as InputEventScreenTouch
		if t.pressed:
			_tocou(t.index, t.position)
		else:
			_dedos.erase(t.index)
	elif e is InputEventScreenDrag:
		var a := e as InputEventScreenDrag
		if _dedos.has(a.index):
			_dedos[a.index]["em"] = a.position


func _tocou(qual: int, onde: Vector2) -> void:
	if caido:
		if Time.get_ticks_msec() > _pode_recomecar:
			soltar()
			recomecou.emit()
		return
	for k in ESCOLHAS.size():
		if _escolha(k).grow(5).has_point(onde):
			escolheu.emit(ESCOLHAS[k][0])
			return
	var dono := ""
	if onde.distance_to(_botao_da_area()) < 74:
		dono = "area"
	elif onde.distance_to(_botao_do_golpe()) < 108:
		dono = "golpe"
	elif onde.x < size.x * 0.5:
		dono = "andar"
	if _tocado.has(dono):
		_tocado[dono] = true
	if dono != "":
		_dedos[qual] = {"dono": dono, "de": onde, "em": onde}


# --- desenho ---

func _texto(onde: Vector2, o_que: String, tamanho: int, cor := CLARO, meio := false) -> void:
	var l := _letra.get_string_size(o_que, HORIZONTAL_ALIGNMENT_LEFT, -1, tamanho).x
	var de := onde - Vector2(l / 2.0 if meio else 0.0, -tamanho * 0.36)
	draw_string_outline(_letra, de, o_que, HORIZONTAL_ALIGNMENT_LEFT, -1, tamanho, 6, Color(0, 0, 0, 0.7))
	draw_string(_letra, de, o_que, HORIZONTAL_ALIGNMENT_LEFT, -1, tamanho, cor)


func _draw() -> void:
	# vida
	draw_rect(Rect2(18, 18, 304, 22), ESCURO)
	draw_rect(Rect2(20, 20, 300 * float(_v["vida"]), 18), Color(0.8, 0.16, 0.17) if float(_v["vida"]) > 0.3 else Color(1.0, 0.36, 0.2))
	# ritmo e quantos
	var q := float(_v["q"])
	var linha := "%s por segundo   %d vivos de %d" % ["%d" % roundi(q) if q > 0.0 else "--", _v["vivos"], _v["teto"]]
	var largo := _letra.get_string_size(linha, HORIZONTAL_ALIGNMENT_LEFT, -1, 26).x
	draw_rect(Rect2(size.x - 30 - largo, 6, largo + 18, 42), ESCURO)
	_texto(Vector2(size.x - 21 - largo, 27), linha, 26, CLARO if q == 0.0 or q >= 29.0 else Color(1.0, 0.62, 0.4))
	for k in ESCOLHAS.size():
		var r := _escolha(k)
		var ligada: bool = ESCOLHAS[k][0] == 0 if _v["auto"] else ESCOLHAS[k][0] == _v["teto"]
		draw_rect(r, VERDE * Color(1, 1, 1, 0.85) if ligada else ESCURO)
		if ligada:
			draw_string(_letra, r.position + Vector2(0, 35), ESCOLHAS[k][1], HORIZONTAL_ALIGNMENT_CENTER, r.size.x, 26, Color(0.04, 0.1, 0.09))
		else:
			_texto(r.get_center(), ESCOLHAS[k][1], 26, CLARO, true)
	# andar
	var base := Vector2(170, size.y - 160)
	var punho := base
	for d: Dictionary in _dedos.values():
		if d["dono"] == "andar":
			base = d["de"]
			punho = base + ((d["em"] as Vector2) - base).limit_length(RAIO)
	draw_circle(base, RAIO, Color(ESCURO, 0.35))
	draw_arc(base, RAIO, 0, TAU, 40, Color(CLARO, 0.4), 3.0, true)
	draw_circle(punho, 36, Color(CLARO, 0.5))
	# bater
	var g := _botao_do_golpe()
	draw_circle(g, 88, Color(VERDE, 0.4) if golpe else ESCURO)
	draw_arc(g, 88, 0, TAU, 48, VERDE, 4.0, true)
	_texto(g, "Golpe", 26, CLARO, true)
	var a := _botao_da_area()
	var pronta := float(_v["area"])
	var cor: Color = CORES[_v["elemento"]]
	draw_circle(a, 62, Color(cor, 0.35) if pronta >= 1.0 else ESCURO)
	draw_arc(a, 62, -PI / 2, -PI / 2 + TAU * pronta, 40, cor, 5.0, true)
	_texto(a - Vector2(0, 11), "Área", 26, CLARO if pronta >= 1.0 else Color(CLARO, 0.6), true)
	_texto(a + Vector2(0, 16), {"gelo": "gelo", "brasa": "brasa", "sangramento": "ferida"}[_v["elemento"]], 22, cor, true)
	if caido:
		draw_rect(Rect2(Vector2.ZERO, size), Color(0.02, 0.02, 0.04, 0.6))
		_texto(size / 2 - Vector2(0, 24), "Venâncio caiu", 46, CLARO, true)
		_texto(size / 2 + Vector2(0, 34), "Toque para recomeçar", 26, VERDE, true)
	elif size.y > size.x:
		_texto(Vector2(size.x / 2, 200), "Deite o celular", 40, CLARO, true)
