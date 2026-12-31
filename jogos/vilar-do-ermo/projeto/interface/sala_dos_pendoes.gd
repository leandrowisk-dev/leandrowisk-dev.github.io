class_name SalaDosPendoes
extends Control
## Quem desce sobre a vila? A parede com um pendão por classe: tocar num acende-o e diz quem é. Só os que já têm ficha deixam começar;
## os outros mostram o cadeado e "Em breve". Classe nova: um pendão na imagem e uma linha em dados/pendoes.json.
## A imagem é grande: larga-se com `Folhas.soltar` quando o jogo começa.

signal comecar
signal quer_voltar
signal quer_opcoes
signal quer_codigo
signal quer_dificuldade(id: String)

const PINTURA := Vector2(1280, 592)
const LADO := 358.0
const BREU := Color("070605")
const NOME := Color("fff1dc")
const NOME_PARADO := Color("cdbfa6")

var qual := ""
var recado := ""
var dificuldade := ""
var _d: Dictionary = Dados.tabela("pendoes")
var _toques: Array[BotaoToque] = []
var _quadro := Control.new()
var _titulo := Estilo.nome("Quem desce sobre a vila?", 38)
var _coluna := VBoxContainer.new()
var _fechar := Livro._de_sinal("Voltar", "fecha")
var _opcoes := Livro._de_sinal("Opções", "engrenagem")
var _codigo := FichaDoHeroi.botao("Tenho um código", 22, Vector2(190, 58))
var _ir := FichaDoHeroi.botao("Começar", 40, Vector2(340, 104), true)
## Quanto a parede cresce, e onde começa.
var _k := 1.0
var _topo := 0.0


func _init() -> void:
	name = "Pendões"
	qual = Classe.inicial()


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_quadro.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_quadro.draw.connect(_desenhar)
	add_child(_quadro)
	_quadro.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	for q: Dictionary in _d["quem"]:
		var b := BotaoToque.new("")
		b.name = "Pendão %s" % " ".join(q["nome"]).strip_edges()
		for e: String in ["normal", "hover", "pressed", "hover_pressed"]:
			b.add_theme_stylebox_override(e, StyleBoxEmpty.new())
		b.tocado.connect(_tocar.bind(String(q["id"])))
		_toques.append(b)
		add_child(b)
	_coluna.add_theme_constant_override("separation", 7)
	_ir.name = "Jogar"
	_ir.clip_text = true
	_ir.resized.connect(Estilo.caber.bind(_ir))
	_ir.tocado.connect(func() -> void:
		if not _ir.disabled:
			comecar.emit())
	_codigo.clip_text = true
	_codigo.add_theme_font_override("font", Estilo.texto())
	_codigo.resized.connect(Estilo.caber.bind(_codigo))
	_codigo.tocado.connect(func() -> void: quer_codigo.emit())
	_opcoes.tocado.connect(func() -> void: quer_opcoes.emit())
	_fechar.tocado.connect(func() -> void: quer_voltar.emit())
	for c: Control in [_titulo, _coluna, _codigo, _opcoes, _fechar, _ir]:
		add_child(c)
	resized.connect(_arrumar)
	hide()


## `volta` = há para onde voltar: outro herói já existe.
func abrir(volta: bool, a_dificuldade: String, o_recado := "") -> void:
	recado = o_recado
	dificuldade = a_dificuldade
	_fechar.visible = volta
	show()
	_dizer()


## O pendão escolhido ainda não tem quem desça?
func fechada() -> bool:
	return _ir.disabled


func _tocar(id: String) -> void:
	if id == qual:
		return
	qual = id
	Som.tocar("toque" if Classe.existe(id) else "recusa", -10.0)
	_dizer()


func _dizer() -> void:
	Cartao.esvaziar(_coluna)
	var ha := Classe.existe(qual)
	var q: Dictionary = (_d["quem"] as Array).filter(func(x: Dictionary) -> bool: return x["id"] == qual)[0]
	var alto := HBoxContainer.new()
	alto.add_theme_constant_override("separation", 12)
	if ha:
		var c := Classe.de(qual)
		var e := Control.new()
		e.custom_minimum_size = Vector2(80, 80)
		e.draw.connect(func() -> void: Folhas.no_meio(e, Folhas.da_classe(c), "emblema", e.size / 2.0, 92.0))
		alto.add_child(e)
	else:
		alto.add_child(Cartao.sinal("cadeado", Estilo.TEXTO_FRACO, 40.0))
	var n := Cartao.quebra(Estilo.nome(" ".join(q["nome"]).strip_edges(), 40))
	n.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	n.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	n.add_theme_constant_override("line_spacing", -8)
	alto.add_child(n)
	_coluna.add_child(alto)
	if recado != "":
		_coluna.add_child(Cartao.quebra(Estilo.rotulo(recado, 22, Estilo.OURO)))
	if ha:
		_da_classe(Classe.de(qual))
	else:
		_coluna.add_child(Cartao.quebra(Estilo.rotulo("Ainda não desceu do monte. Chega em breve.", 24)))
	_ir.disabled = not ha
	_ir.text = "Começar" if ha else "Em breve"
	Estilo.caber(_ir)
	Estilo.crescer(_coluna, minf(Estilo.letra, 1.1) * (1.12 if size.y > size.x else 1.0))
	_quadro.queue_redraw()
	_arrumar()


func _da_classe(c: Dictionary) -> void:
	var curta := recado != "" and size.x > size.y  # o recado leva o lugar do resto
	_coluna.add_child(Cartao.quebra(Estilo.rotulo(c["cara"]["frase"], 24)))
	if not curta:
		_coluna.add_child(FichaDoHeroi._divisor())
		for l: Array in [["Recurso", c["recurso"]["nome"]], ["Armas", c["cara"]["armas"]]]:
			var h := HBoxContainer.new()
			h.add_theme_constant_override("separation", 8)
			var a := Estilo.rotulo(l[0], 22, Estilo.TEXTO_FRACO)
			a.custom_minimum_size.x = 92.0
			a.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
			h.add_child(a)
			var v := Cartao.quebra(Estilo.rotulo(l[1], 22))
			v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			h.add_child(v)
			_coluna.add_child(h)
	_coluna.add_child(FichaDoHeroi._divisor())
	var diz := Cartao.quebra(Estilo.rotulo(TextosDaDificuldade.diz(dificuldade), 22, Estilo.TEXTO_FRACO))
	var s := Seletor.novo("Dificuldade", Dificuldade.de_sempre().map(func(id: String) -> Array: return [id, Dificuldade.nome(id)]), dificuldade, 22, 66.0)
	s.escolheu.connect(func(id: String) -> void:
		dificuldade = id
		quer_dificuldade.emit(id)
		s.mostrar(id)
		diz.text = TextosDaDificuldade.diz(id))
	_coluna.add_child(s)
	_coluna.add_child(diz)


# --- desenho e lugares ---

func _luz(q: Dictionary) -> Color:
	return Color(String(Classe.de(q["id"])["cara"]["luz"] if Classe.existe(q["id"]) else q["luz"]))


func _na_tela(p: Vector2) -> Vector2:
	return Vector2(0, _topo) + p * _k


func _centro(i: int) -> float:
	return (float(_d["centro"]) + float(_d["passo"]) * i) * _k


## O contorno de um pano: `cresce` para fora dele.
func _pano(i: int, cresce: float) -> PackedVector2Array:
	var m: Array = _d["pano"]
	var x := _centro(i)
	var w := float(m[0]) / 2.0 * _k + cresce
	var y := _topo + float(m[1]) * _k
	var h := float(m[2]) * _k
	return PackedVector2Array([Vector2(x - w, y - cresce), Vector2(x + w, y - cresce), Vector2(x + w, y + h * 0.86), Vector2(x, y + h + cresce * 1.6), Vector2(x - w, y + h * 0.86)])


func _some(a: Rect2, de: float, ate: float, deitado: bool) -> void:
	var x := Color(BREU, de)
	var y := Color(BREU, ate)
	_quadro.draw_polygon(PackedVector2Array([a.position, Vector2(a.end.x, a.position.y), a.end, Vector2(a.position.x, a.end.y)]), PackedColorArray([x, y, y, x] if deitado else [x, x, y, y]))


func _desenhar() -> void:
	var s := size
	var em_pe := s.y > s.x
	_quadro.draw_rect(Rect2(Vector2.ZERO, s), BREU)
	var img := Folhas.imagem("pendoes.jpg")
	_quadro.draw_texture_rect(img, Rect2(Vector2(0, _topo), PINTURA * _k), false)
	var fundo := _topo + PINTURA.y * _k
	if em_pe:  # a parede segue para baixo, na sombra: o pano de pedra à direita dos pendões
		var u := Vector2(img.get_size()) / PINTURA
		_quadro.draw_texture_rect_region(img, Rect2(0, fundo - 60.0, s.x, s.y - fundo + 60.0), Rect2(Vector2(884, 130) * u, Vector2(390, 390.0 * (s.y - fundo + 60.0) / s.x) * u), Color(0.6, 0.58, 0.56))
	elif fundo < s.y - 2.0:  # tela mais alta do que a pintura: as pedras do pé repetem-se
		var u := Vector2(img.get_size()) / PINTURA
		_quadro.draw_texture_rect_region(img, Rect2(0, fundo - 1.0, s.x, s.y - fundo + 1.0), Rect2(Vector2(0, 494) * u, Vector2(1280, 96) * u))
	_some(Rect2(0, _topo - 1.0, s.x, 104.0 * _k), 0.94 if _topo < 1.0 else 1.0, 0.0, false)
	_some(Rect2(0, fundo - 170.0 * _k, s.x, 170.0 * _k + 1.0), 0.0, 0.52 if em_pe else 0.66 if fundo < s.y - 2.0 else 0.9, false)
	if fundo < s.y - 2.0:
		_some(Rect2(0, fundo, s.x, s.y - fundo), 0.52 if em_pe else 0.66, 0.82 if em_pe else 0.92, false)
	if not em_pe:
		var x := s.x - LADO - 24.0
		_some(Rect2(x - 100.0, 0, 110, s.y), 0.0, 0.84, true)
		_some(Rect2(x + 10.0, 0, s.x - x - 10.0, s.y), 0.84, 0.95, true)
	var quem: Array = _d["quem"]
	for i in quem.size():
		if quem[i]["id"] != qual:
			_quadro.draw_colored_polygon(_pano(i, 1.0), Color(0.035, 0.027, 0.02, 0.30 if Classe.existe(quem[i]["id"]) else 0.44))
	for i in quem.size():
		if quem[i]["id"] == qual:
			var luz := _luz(quem[i])
			var p := _pano(i, 3.0)
			p.append(p[0])
			for g: Array in [[18.0, 0.10], [12.0, 0.16], [7.0, 0.30]]:  # o brilho dela, por fora do fio de vela
				_quadro.draw_polyline(p, Color(luz, g[1]), g[0], true)
			_quadro.draw_polyline(p, Estilo.QUINA, 3.0, true)
	var letra := Estilo.degrau(22.0 if not em_pe else 20.0)
	for por_fora: bool in [true, false]:
		for i in quem.size():
			var ele: bool = quem[i]["id"] == qual
			var y := _topo + 498.0 * _k
			for l: String in quem[i]["nome"]:
				if l != "":
					_escrever(l, Vector2(_centro(i), y), letra, NOME if ele else NOME_PARADO, por_fora)
					y += letra + 3.0
			if not Classe.existe(quem[i]["id"]):
				_escrever("Em breve", Vector2(_centro(i) + (9.0 if not em_pe else 0.0), y + 5.0), 20, Color("b9ad97"), por_fora)
	for i in quem.size():
		if not Classe.existe(quem[i]["id"]):
			var y := _topo + 498.0 * _k + 2.0 * (letra + 3.0)
			Folhas.no_meio(_quadro, "luta", "s_cadeado", Vector2(_centro(i) - 48.0, y - 2.0) if not em_pe else Vector2(_centro(i), _topo + 424.0 * _k), 20.0, Color("b9ad97"))


func _escrever(t: String, onde: Vector2, letra: int, cor: Color, por_fora: bool) -> void:
	var largo := float(_d["passo"]) * _k
	var p := onde - Vector2(largo / 2.0, 0)
	letra = Estilo.que_caiba(t, letra, largo - 2.0, Estilo.numero()) if letra > Estilo.MENOR else letra
	if por_fora:
		_quadro.draw_string_outline(Estilo.numero(), p, t, HORIZONTAL_ALIGNMENT_CENTER, largo, letra, 7, Color(0.02, 0.02, 0.02, 0.9))
	else:
		_quadro.draw_string(Estilo.numero(), p, t, HORIZONTAL_ALIGNMENT_CENTER, largo, letra, cor)


func _arrumar() -> void:
	if size.x < 10.0:
		return
	var em_pe := size.y > size.x
	var largo := float(_d["largo"])
	_k = size.x / largo if em_pe else clampf((size.x - LADO - 40.0) / largo, 0.9, 1.25)
	_topo = 92.0 if em_pe else maxf((size.y - PINTURA.y * _k) * 0.34, 0.0)
	_titulo.position = Vector2(24, 12)
	_fechar.position = Vector2(size.x - 78.0, 5)
	_opcoes.position = Vector2(size.x - (78.0 if not _fechar.visible else 146.0), 5)
	_ir.size = Vector2(minf(size.x - 40.0, 380.0) if em_pe else LADO + 6.0, 104)
	_ir.position = Vector2((size.x - _ir.size.x) / 2.0 if em_pe else size.x - _ir.size.x - 14.0, size.y - 114.0)
	if em_pe:
		var de := _topo + PINTURA.y * _k + 26.0
		_codigo.size = Vector2(230, 64)
		_codigo.position = Vector2((size.x - 230.0) / 2.0, _ir.position.y - 78.0)
		_coluna.position = Vector2(34, de)
		_coluna.size = Vector2(size.x - 68.0, _codigo.position.y - de - 10.0)
	else:
		_codigo.size = Vector2(196, 58)
		_codigo.position = Vector2(_opcoes.position.x - 206.0, 10)
		_coluna.position = Vector2(size.x - LADO - 16.0, 82)
		_coluna.size = Vector2(LADO, _ir.position.y - 90.0)
	for i in _toques.size():
		_toques[i].size = Vector2(float(_d["passo"]) * _k - 12.0, 470.0 * _k)
		_toques[i].position = Vector2(_centro(i) - _toques[i].size.x / 2.0, _topo + 92.0 * _k)
	_quadro.queue_redraw()
