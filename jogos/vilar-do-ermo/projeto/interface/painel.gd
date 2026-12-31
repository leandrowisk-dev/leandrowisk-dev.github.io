class_name Painel
extends Control
## Painel central: abertura, pausa, vitória e derrota. Um título, algumas linhas e um ou dois botões; se for o caso, a dificuldade a escolher e um botão mais pequeno por baixo.

signal escolheu(botao: String)
signal quer_dificuldade(id: String)

## Largura do que está dentro: cabe na metade direita da tela mais estreita.
const LARGURA := 620.0
const VAO := 22

var _caixa := PanelContainer.new()
var _centro := CenterContainer.new()
var _coluna := VBoxContainer.new()
var _primeiro := ""


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var veu := ColorRect.new()
	veu.color = Color(0.03, 0.03, 0.05, 0.22)
	veu.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	veu.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(veu)
	_centro.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_centro)
	_caixa.add_theme_stylebox_override("panel", Estilo.moldura("grossa", 34.0))
	_caixa.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_centro.add_child(_caixa)
	_coluna.add_theme_constant_override("separation", 12)
	_coluna.alignment = BoxContainer.ALIGNMENT_CENTER
	_caixa.add_child(_coluna)
	resized.connect(_arrumar)
	_arrumar()
	hide()


## Deitado, o painel fica à direita; em pé, embaixo: o Venâncio continua à vista.
func _arrumar() -> void:
	_centro.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	if size.y > size.x:
		_centro.anchor_top = 0.46
	else:
		_centro.anchor_left = 0.42
	_centro.offset_left = 0.0
	_centro.offset_top = 0.0
	_coluna.add_theme_constant_override("separation", 6 if _baixa() else 12)


## Celular deitado: menos altura, tudo um pouco mais junto.
func _baixa() -> bool:
	return size.x > size.y and size.y < 660.0


## `sinal` = um símbolo da folha da luta, no anel, por cima do título. `menores` = botões mais pequenos, por baixo. `dificuldade` = a marcada, quando é aqui que se escolhe; "" = não se escolhe.
func abrir(titulo: String, cor: Color, linhas: Array[String], botoes: Array[String], menores: Array[String] = [], dificuldade := "", sinal := "") -> void:
	for filho in _coluna.get_children():
		_coluna.remove_child(filho)
		filho.queue_free()
	if sinal != "":
		var alto := 112.0 if _baixa() else 136.0
		var s := Control.new()
		s.custom_minimum_size.y = alto
		s.mouse_filter = Control.MOUSE_FILTER_IGNORE
		s.draw.connect(func() -> void:
			Folhas.no_meio(s, "luta", "halo", s.size / 2.0, alto * 1.9, Color(cor, 0.34))
			TelaDasOndas.icone(s, sinal, s.size / 2.0, alto, cor))
		_coluna.add_child(s)
	var t := Estilo.nome(titulo, 46 if _baixa() else 58, cor)
	t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_coluna.add_child(t)
	for i in linhas.size():
		var l := Estilo.rotulo(linhas[i], 30 if i == 0 else 27, Estilo.TEXTO if i == 0 else Estilo.TEXTO_FRACO)
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.custom_minimum_size.x = LARGURA
		_coluna.add_child(l)
	if dificuldade != "":
		_por_dificuldade(dificuldade)
	_por_fila(botoes, 34, 86.0 if _baixa() else 104.0, true)
	if not menores.is_empty():
		_por_fila(menores, 28, 72.0 if _baixa() else 80.0, false)
	_primeiro = botoes[0]
	show()


func _por_fila(botoes: Array[String], letra: int, alto: float, primeiro_forte: bool) -> void:
	var fila := HBoxContainer.new()
	fila.alignment = BoxContainer.ALIGNMENT_CENTER
	fila.add_theme_constant_override("separation", VAO)
	_coluna.add_child(fila)
	var ha := LARGURA - VAO * (botoes.size() - 1)
	var querem := botoes.map(func(t: String) -> float: return _quer(t, primeiro_forte and t == botoes[0], letra))
	var soma: float = querem.reduce(func(a: float, b: float) -> float: return a + b, 0.0)
	for i in botoes.size():  # cada um leva a sua parte da largura, e as volutas do lacre contam
		fila.add_child(_botao(botoes[i], primeiro_forte and i == 0, letra, alto, ha * querem[i] / soma))


## Três lado a lado, e por baixo o que a marcada quer dizer.
func _por_dificuldade(atual: String) -> void:
	var s := Seletor.novo("Dificuldade", Dificuldade.de_sempre().map(func(id: String) -> Array: return [id, Dificuldade.nome(id)]), atual, 29, 84.0)
	var diz := Estilo.rotulo(TextosDaDificuldade.diz(atual), 25)
	diz.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	diz.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	diz.custom_minimum_size.x = LARGURA
	s.escolheu.connect(func(id: String) -> void:
		s.mostrar(id)
		diz.text = TextosDaDificuldade.diz(id)
		quer_dificuldade.emit(id))
	_coluna.add_child(s)
	_coluna.add_child(diz)


func fechar() -> void:
	hide()
	_primeiro = ""


func _quer(texto: String, forte: bool, letra: int) -> float:
	return Estilo.titulo().get_string_size(texto, HORIZONTAL_ALIGNMENT_LEFT, -1, Estilo.corpo(letra)).x + (150.0 if forte else 52.0)


func _botao(texto: String, forte: bool, letra: int, alto: float, cabe: float) -> BotaoToque:
	var b := BotaoToque.new(texto)
	Estilo.por_letra(b, letra)
	b.custom_minimum_size = Vector2(clampf(_quer(texto, forte, letra), minf(270.0, cabe), cabe), alto)
	b.clip_text = true  # `caber` encolhe a letra antes de cortar
	b.resized.connect(Estilo.caber.bind(b))
	Estilo.vestir(b, false, forte)
	b.tocado.connect(func() -> void: _escolher(texto))
	return b


func _escolher(texto: String) -> void:
	Som.tocar("toque", -8.0)
	escolheu.emit(texto)


func _unhandled_input(evento: InputEvent) -> void:
	if is_visible_in_tree() and _primeiro != "" and evento.is_action_pressed("confirmar") and not evento.is_echo():
		get_viewport().set_input_as_handled()
		_escolher(_primeiro)
