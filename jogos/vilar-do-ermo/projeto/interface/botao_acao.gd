class_name BotaoAcao
extends Button
## Botão redondo de ação, com desenho, nome e estado apagado (a cara vem de `Caras`). Apagado ainda se toca: treme e recusa.

var acao := ""
var cor := Estilo.TEXTO
var aceso := true
var _tremor := 0.0
## Porque não valeu ("Ninguém arde"), por um segundo e pouco.
var _porque := ""
var _porque_s := 0.0
## Atacar com o Tenebrário: quantas das sete estão acesas. -1 = outra arma.
var _na_arma := 0
var _afundo := 0.0
var _dedo := -1
var _apertado := 0.0
var _colheu := false
var _recarga := 0.0
var _recarga_toda := 1.0
var _brilho := 0.0
## Nível em que a habilidade abre; 0 = já é dele.
var _abre_em := 0
## Poção: quantos goles há. -1 = este botão não conta nada.
var _cargas := -1
## Corpo: quais dos dois usos valem agora.
var _usos := [false, false]
## A Ultimate: anel em volta, os segundos ao meio, velas acesas durante a contagem. Morrer não lhe zera a recarga.
var _da_ultimate := false
var _velas := 0
var _de_frio := false
var _de_quantas := 0
var _segurar_s: float = Dados.tabela("rpg")["botoes"]["corpo_segurar_s"]


static func criar(a_acao: String, tamanho: float) -> BotaoAcao:
	var b := BotaoAcao.new()
	Toque.preparar(b)
	b.name = Caras.nome(a_acao)
	b.acao = a_acao
	b.cor = Caras.cor(a_acao)
	b._da_ultimate = a_acao == Classe.atual()["ultimate"]["habilidade"]
	b.medir(tamanho)
	for estado: String in ["normal", "hover", "pressed", "disabled", "hover_pressed"]:
		b.add_theme_stylebox_override(estado, StyleBoxEmpty.new())
	return b


func medir(tamanho: float) -> void:
	custom_minimum_size = Vector2(tamanho, tamanho)
	size = custom_minimum_size
	pivot_offset = size / 2.0


func _ready() -> void:
	Eventos.recusou.connect(func(a: String) -> void:
		if a == acao or acao == "corpo" and a in ["erguer", "colher"]:
			_tremor = 0.32)
	Eventos.recusou_porque.connect(func(a: String, diz: String) -> void:
		if a == acao:
			_porque = diz
			_porque_s = 1.4)
	if acao == "atacar":
		Eventos.velas_da_arma.connect(func(q: Node3D, acesas: int) -> void:
			_na_arma = acesas
			_de_frio = q is Frade and (q as Frade).comando.heroi.elemento_da_arma() == "frio"
			queue_redraw())
	Eventos.recarga_comecou.connect(func(qual: String, segundos: float) -> void:
		if qual == acao:
			_recarga = segundos
			_recarga_toda = segundos)
	Eventos.recarga_mudou.connect(func(qual: String, falta: float) -> void:
		if qual == acao:
			_recarga = maxf(falta, 0.01))
	if acao == "beber":
		Eventos.pocoes_mudaram.connect(_contar)
	if _da_ultimate:
		Eventos.trevas_acenderam.connect(func(_q: Node3D, velas: int) -> void: _por_velas(velas, velas))
		Eventos.vela_apagou.connect(func(_o: Vector3, restam: int, _r: float) -> void: _por_velas(restam, _de_quantas))
		Eventos.trevas_acabaram.connect(func(_fim: bool) -> void: _por_velas(0, _de_quantas))
	else:
		Eventos.partida_comecou.connect(func(_c: int, _m: int) -> void: _recarga = 0.0)
		Eventos.voltou.connect(func() -> void: _recarga = 0.0)
	# a tela sumiu por baixo do dedo (pausa, fim): solta
	visibility_changed.connect(func() -> void:
		if not is_visible_in_tree():
			_soltar(false))


func _notification(aviso: int) -> void:
	if aviso == NOTIFICATION_APPLICATION_FOCUS_OUT:
		_soltar(false)


func _input(evento: InputEvent) -> void:
	if _dedo < 0 and Toque.encostou(self, evento, true):
		_dedo = (evento as InputEventScreenTouch).index
		_afundo = 1.0
		_apertado = 0.0
		if acao != "corpo":  # o Corpo espera para saber se é toque ou aperto longo
			Eventos.botao_apertado.emit(acao)
	elif _dedo >= 0 and Toque.soltou(evento, _dedo):
		_soltar(true)


func _soltar(valendo: bool) -> void:
	if _dedo < 0:
		return
	_dedo = -1
	if acao == "corpo" and valendo and not _colheu:
		Eventos.botao_apertado.emit("erguer")
	_colheu = false
	Eventos.botao_solto.emit(acao)
	queue_redraw()


## Quantos goles há; enquanto falta algum, a roda à volta mostra o próximo a encher. Só escurece quando não há nenhum.
func _contar(quantas: int, cargas: int, falta: float, toda: float) -> void:
	if quantas > _cargas and _cargas >= 0:
		_brilho = 1.0
	_cargas = quantas
	_recarga = falta if quantas < cargas else 0.0
	_recarga_toda = toda
	queue_redraw()


func _por_velas(quantas: int, de: int) -> void:
	_velas = quantas
	_de_quantas = de
	queue_redraw()


## Outro jogo por baixo do mesmo botão: diz já quanto falta, sem tocar o aviso de pronta.
func repor(falta: float, toda: float) -> void:
	_recarga = falta
	_recarga_toda = toda
	_por_velas(0, 0)


func trancar(nivel: int) -> void:
	if nivel == _abre_em:
		return
	_abre_em = nivel
	if nivel > 0:
		acender(false)
	else:
		_brilho = 1.0
	queue_redraw()


func acender(sim: bool) -> void:
	if sim != aceso:
		aceso = sim
		queue_redraw()


## O botão Corpo: toque ergue, segurar colhe. Acende se um dos dois servir.
func usos(erguer: bool, colher: bool) -> void:
	_usos = [erguer, colher]
	acender(erguer or colher)
	queue_redraw()


func _process(delta: float) -> void:
	_afundo = 1.0 if _dedo >= 0 else move_toward(_afundo, 0.0, delta * 6.0)
	if _recarga > 0.0 and not get_tree().paused:
		_recarga -= delta
		queue_redraw()
		if _recarga <= 0.0 and _cargas < 0:
			_brilho = 1.0
			Eventos.habilidade_pronta.emit(acao)
	if _brilho > 0.0:
		_brilho = maxf(_brilho - delta * 2.5, 0.0)
		queue_redraw()
	if acao == "corpo" and _dedo >= 0 and not _colheu:
		_apertado += delta
		queue_redraw()
		if _apertado >= _segurar_s:
			_colheu = true
			Eventos.botao_apertado.emit("colher")
	if _porque_s > 0.0:
		_porque_s -= delta
		queue_redraw()
	_tremor = maxf(_tremor - delta, 0.0)
	scale = Vector2.ONE * (1.0 - 0.09 * _afundo)
	rotation = 0.09 * sin(_tremor * 60.0) * _tremor / 0.32


func _draw() -> void:
	var u := size.x / 100.0
	var estado := "1" if aceso else "0"
	if acao == "corpo":
		estado = ("1" if _usos[0] else "0") + ("1" if _usos[1] else "0")
	if _abre_em > 0:
		estado = "t"
	Caras.por(self, "%s-%s" % [acao, estado], Rect2(Vector2.ZERO, size))
	var meio := size / 2.0
	if _cargas >= 0:
		_desenhar_cargas(u)
	elif _da_ultimate:
		_desenhar_a_ultimate(u)
	elif _recarga > 0.0:  # fatia escura que se abre como relógio, e os segundos
		var falta := _recarga / _recarga_toda
		var fatia := PackedVector2Array([meio])
		for i in 33:
			fatia.append(meio + Vector2.UP.rotated(-TAU * falta * i / 32.0) * (size.x / 2.0 - 3.0))
		draw_colored_polygon(fatia, Color(0.02, 0.02, 0.03, 0.62))
		var fonte := get_theme_default_font()
		var texto := "%d" % ceili(_recarga)
		var onde := Vector2(0, meio.y + 6.0 * u)
		draw_string_outline(fonte, onde, texto, HORIZONTAL_ALIGNMENT_CENTER, size.x, 44, 10, Color(0.03, 0.03, 0.04, 0.95))
		draw_string(fonte, onde, texto, HORIZONTAL_ALIGNMENT_CENTER, size.x, 44, Estilo.TEXTO)
	if _na_arma > 0:  # sete velas em volta do Atacar: acesas todas, o golpe seguinte apaga-as
		var quais: Array[PackedVector2Array] = []
		var tintas: Array[Color] = []
		for i in 7:
			quais.append(Estilo.chama(meio + Vector2.UP.rotated((i - 3) * 0.36) * (size.x / 2.0 + 3.0 * u), (9.0 if _na_arma < 7 else 12.0) * u))
			tintas.append((Estilo.MANA.lightened(0.45) if _de_frio else Caras.COR_DA_ULTIMATE) if i < _na_arma else Color(0.16, 0.15, 0.16))
		_chamas(quais, tintas)
	if _porque_s > 0.0:
		var letras := get_theme_default_font()
		var ali := Vector2(-40.0, -8.0)
		draw_string_outline(letras, ali, _porque, HORIZONTAL_ALIGNMENT_CENTER, size.x + 80.0, 26, 10, Color(0.03, 0.03, 0.04, 0.95))
		draw_string(letras, ali, _porque, HORIZONTAL_ALIGNMENT_CENTER, size.x + 80.0, 26, Color(1.0, 0.72, 0.28))
	if _brilho > 0.0:
		draw_arc(meio, size.x / 2.0 + 10.0 * (1.0 - _brilho), 0, TAU, 40, Color(cor, _brilho), 6.0, true)
	if acao == "corpo" and _dedo >= 0 and _apertado > 0.06:
		draw_arc(meio, size.x / 2.0 - 2.0, -PI / 2.0, -PI / 2.0 + TAU * minf(_apertado / _segurar_s, 1.0), 40, Estilo.MANA.lightened(0.2), 9.0, true)


## A contar: uma chama por vela, em volta. A encher: anel e segundos. Pronta: a chama maior, acesa em cima do aro. As chamas saem num desenho só.
func _desenhar_a_ultimate(u: float) -> void:
	var meio := size / 2.0
	var r := size.x / 2.0
	if _velas > 0:
		var quais: Array[PackedVector2Array] = []
		var tintas: Array[Color] = []
		for i in _de_quantas:
			quais.append(Estilo.chama(meio + Vector2.UP.rotated(TAU * i / _de_quantas) * (r + 2.0 * u), 11.0 * u))
			tintas.append(cor if i < _velas else Color(0.16, 0.15, 0.16))
		_chamas(quais, tintas)
	elif _recarga > 0.0:
		draw_arc(meio, r - 5.0, -PI / 2.0, -PI / 2.0 + TAU * (1.0 - _recarga / _recarga_toda), 48, cor, 9.0, true)
		var fonte := get_theme_default_font()
		var texto := "%d" % ceili(_recarga)
		draw_string_outline(fonte, Vector2(0, meio.y + 8.0 * u), texto, HORIZONTAL_ALIGNMENT_CENTER, size.x, 50, 14, Color(0.03, 0.03, 0.04, 0.95))
		draw_string(fonte, Vector2(0, meio.y + 8.0 * u), texto, HORIZONTAL_ALIGNMENT_CENTER, size.x, 50, Estilo.TEXTO)
	elif aceso:
		var onde := meio - Vector2(0, r - 4.0 * u)
		_chamas([Estilo.chama(onde, 17.0 * u), Estilo.chama(onde + Vector2(0, 4.0 * u), 9.0 * u)], [cor, Color(1.0, 0.95, 0.75)])


func _chamas(quais: Array[PackedVector2Array], tintas: Array[Color]) -> void:
	var pontos := PackedVector2Array()
	var cores := PackedColorArray()
	var indices := PackedInt32Array()
	for i in quais.size():
		for k in Geometry2D.triangulate_polygon(quais[i]):
			indices.append(pontos.size() + k)
		pontos.append_array(quais[i])
		for k in quais[i].size():
			cores.append(tintas[i])
	RenderingServer.canvas_item_add_triangle_array(get_canvas_item(), indices, pontos, cores)


func _desenhar_cargas(u: float) -> void:
	var meio := size / 2.0
	if _recarga > 0.0:
		draw_arc(meio, size.x / 2.0 - 3.0, -PI / 2.0, -PI / 2.0 + TAU * (1.0 - _recarga / _recarga_toda), 40, Estilo.VIDA.lightened(0.45), 6.0, true)
	var fonte := get_theme_default_font()
	var onde := Vector2(size.x * 0.12, 42.0 * u)
	draw_string_outline(fonte, onde, str(_cargas), HORIZONTAL_ALIGNMENT_LEFT, -1, 36, 10, Color(0.03, 0.03, 0.04, 0.95))
	draw_string(fonte, onde, str(_cargas), HORIZONTAL_ALIGNMENT_LEFT, -1, 36, Estilo.TEXTO if _cargas > 0 else Estilo.VIDA_BAIXA)
