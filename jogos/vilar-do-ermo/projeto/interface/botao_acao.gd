class_name BotaoAcao
extends Button
## Botão redondo de ação. Diz sem palavras: pronto (a cores), a carregar (escuro, ponteiro e segundos), sem mana
## (cinza e a gota com o que custa), sem corpo no chão (cinza e a caveira riscada). Apagado ainda se toca: treme e recusa.

var acao := ""
## O desenho, quando não é o da ação: o do golpe muda com a arma.
var cara := "":
	set(v):
		if v != cara:
			cara = v
			queue_redraw()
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
## O que custa, e se há mana para isso. Quem sabe é o HUD.
var custo := 0:
	set(v):
		custo = v
		_ver_a_mana()
var _mana := 0
var _tem_mana := true
## Estalar: quantos ossos há para estourar. -1 = este botão não conta.
var _quantos := -1
var _relogio := 0.0
var _segurar_s: float = Dados.tabela("rpg")["botoes"]["corpo_segurar_s"]


static func criar(a_acao: String, tamanho: float) -> BotaoAcao:
	var b := BotaoAcao.new()
	Toque.preparar(b)
	b.name = Caras.nome(a_acao)
	b.acao = a_acao
	b.cor = Caras.cor(a_acao)
	b._da_ultimate = Classe.e_suprema(a_acao)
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
	Eventos.mana_mudou.connect(func(m: int, _maxima: int) -> void:
		_mana = m
		_ver_a_mana())
	if acao == "estalar":
		Eventos.corpos_a_mao.connect(func(n: int) -> void:
			_quantos = n
			queue_redraw())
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


func _ver_a_mana() -> void:
	if (_mana >= custo) != _tem_mana:
		_tem_mana = _mana >= custo
		queue_redraw()


func _notification(aviso: int) -> void:
	if aviso == NOTIFICATION_APPLICATION_FOCUS_OUT:
		_soltar(false)


func _input(evento: InputEvent) -> void:
	if _dedo < 0 and Toque.encostou(self, evento, true):
		_dedo = (evento as InputEventScreenTouch).index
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
	_afundo = move_toward(_afundo, 1.0 if _dedo >= 0 else 0.0, delta / 0.08)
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
	if _da_ultimate and _pronta():
		_relogio += delta
		queue_redraw()
	scale = Vector2.ONE * (1.0 - 0.04 * _afundo)
	rotation = 0.09 * sin(_tremor * 60.0) * _tremor / 0.32


func _pronta() -> bool:
	return aceso and _recarga <= 0.0 and _velas == 0 and _abre_em == 0


func _draw() -> void:
	var meio := size / 2.0
	var lado := size.x
	var r := lado * Caras.ICONE / 2.0
	var espera := _recarga > 0.0 and _cargas < 0
	var falta_mana := custo > 0 and not _tem_mana and _abre_em == 0
	var sem_corpo := _quantos == 0 and _abre_em == 0
	if _da_ultimate and _pronta():  # a luz dos mortos respira atrás dela, e um fio aceso em volta
		var folego := sin(_relogio * 3.0)
		Folhas.no_meio(self, "luta", "halo", meio, lado * (1.95 + 0.1 * folego), Color(Estilo.luz(), 0.6 + 0.2 * folego))
	var acende := aceso and not espera and not falta_mana and not sem_corpo and _cargas != 0
	if _cargas >= 0:  # a poção à mão está sempre a cores: cinza é não haver nenhuma
		acende = _cargas > 0
	if acao == "corpo":
		acende = _usos[0] or _usos[1]
	Caras.por(self, "%s-%s" % [cara if cara != "" else acao, "1" if acende else "0"], Rect2(Vector2.ZERO, size), Color(1.22, 1.22, 1.22) if _afundo > 0.5 else Color.WHITE)
	if _da_ultimate:  # a coroa da classe, por fora do aro
		Folhas.no_meio(self, Folhas.da_classe(), "coroa", meio + Vector2(0, -26) * lado / 100.0, 180.0 * lado / 100.0, Color(1.22, 1.22, 1.22) if _afundo > 0.5 else Color.WHITE)
	if _da_ultimate and _pronta():
		Folhas.no_meio(self, "luta", "fio_aceso", meio, lado * 1.03, Color(Estilo.luz_clara(), 0.9))
	if espera:
		_fatia(meio, r, _recarga / _recarga_toda)
	elif _cargas >= 0 and _recarga > 0.0:  # a próxima dose a encher
		draw_arc(meio, r + 2.0, -PI / 2.0, -PI / 2.0 + TAU * (1.0 - _recarga / _recarga_toda), 40, Color(1.0, 0.5, 0.45), 4.0, true)
	# um sinal só, no meio: o que falta para poder
	if _abre_em > 0:
		Folhas.no_meio(self, "luta", "s_cadeado", meio, lado * 0.36, Estilo.TEXTO)
	elif espera:
		_no_centro(meio, str(ceili(_recarga)), Estilo.degrau(lado * 0.42))
	elif falta_mana:
		Folhas.no_meio(self, "luta", "sem_recurso", meio - Vector2(0, lado * 0.02), lado * 0.66, Color(String(Classe.atual()["cara"]["cor_do_recurso"])).lightened(0.3))
		_no_centro(meio + Vector2(0, lado * 0.06), str(custo), Estilo.degrau(lado * 0.27))
	elif sem_corpo:  # só há em quem usa corpos; classe sem este sinal leva o de todos
		var dela := Folhas.tem(Folhas.da_classe(), "falta")
		Folhas.no_meio(self, Folhas.da_classe() if dela else "luta", "falta" if dela else "s_fecha", meio, lado * (0.62 if dela else 0.4))
	if _cargas >= 0:
		_conta(meio + Vector2(lado * 0.38, lado * 0.30), 36.0, str(_cargas), Color.WHITE if _cargas > 0 else Estilo.PIOR)
	elif _quantos > 0 and _abre_em == 0:
		_conta(meio + Vector2(lado * 0.38, lado * 0.30), 36.0, str(_quantos), Color.WHITE)
	if _da_ultimate and _velas > 0:  # a contar: uma chama por vela, em volta
		var quais: Array[PackedVector2Array] = []
		var tintas: Array[Color] = []
		for i in _de_quantas:
			quais.append(Estilo.chama(meio + Vector2.UP.rotated(TAU * i / _de_quantas) * size.x * 0.52, size.x * 0.11))
			tintas.append(cor if i < _velas else Color(0.16, 0.15, 0.16))
		_chamas(quais, tintas)
	if _na_arma > 0:  # sete velas em volta do Atacar: acesas todas, o golpe seguinte apaga-as
		var quais: Array[PackedVector2Array] = []
		var tintas: Array[Color] = []
		for i in 7:
			quais.append(Estilo.chama(meio + Vector2.UP.rotated((i - 3) * 0.36) * size.x * 0.53, size.x * (0.09 if _na_arma < 7 else 0.12)))
			tintas.append((Color("8fb4ff") if _de_frio else Estilo.luz_clara()) if i < _na_arma else Color(0.16, 0.15, 0.16))
		_chamas(quais, tintas)
	if _porque_s > 0.0:
		var letras := Estilo.texto()
		var ali := Vector2(-40.0, -8.0)
		draw_string_outline(letras, ali, _porque, HORIZONTAL_ALIGNMENT_CENTER, size.x + 80.0, 27, 8, Color(0.03, 0.03, 0.04, 0.95))
		draw_string(letras, ali, _porque, HORIZONTAL_ALIGNMENT_CENTER, size.x + 80.0, 27, Estilo.AVISO)
	if _brilho > 0.0:
		draw_arc(meio, size.x / 2.0 + 10.0 * (1.0 - _brilho), 0, TAU, 40, Color(Estilo.luz() if _da_ultimate else Estilo.QUINA, _brilho), 6.0, true)
	if acao == "corpo" and _dedo >= 0 and _apertado > 0.06:
		draw_arc(meio, size.x / 2.0 - 2.0, -PI / 2.0, -PI / 2.0 + TAU * minf(_apertado / _segurar_s, 1.0), 40, Color("6f9cff"), 9.0, true)


## A parte escura que falta, como um relógio.
func _fatia(c: Vector2, r: float, falta: float) -> void:
	var p := PackedVector2Array([c])
	for i in 33:
		p.append(c + Vector2.UP.rotated(-TAU * falta * i / 32.0) * r)
	draw_colored_polygon(p, Color(0, 0, 0, 0.66))


func _no_centro(c: Vector2, n: String, letra: int) -> void:
	var onde := Vector2(c.x - 40.0, c.y + letra * 0.34)
	draw_string_outline(Estilo.numero(), onde, n, HORIZONTAL_ALIGNMENT_CENTER, 80.0, letra, 8, Color(0, 0, 0, 0.8))
	draw_string(Estilo.numero(), onde, n, HORIZONTAL_ALIGNMENT_CENTER, 80.0, letra, Color.WHITE)


## Um número num cravo de ferro, na beira do aro.
func _conta(c: Vector2, lado: float, n: String, tinta: Color) -> void:
	Folhas.no_meio(self, "luta", "conta", c, lado, tinta)
	var letra := Estilo.degrau(lado * (0.72 if n.length() < 2 else 0.6))
	draw_string(Estilo.numero(), Vector2(c.x - 40.0, c.y + letra * 0.34), n, HORIZONTAL_ALIGNMENT_CENTER, 80.0, letra, Color.WHITE)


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
