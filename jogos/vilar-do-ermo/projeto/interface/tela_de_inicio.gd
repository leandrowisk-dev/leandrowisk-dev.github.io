class_name TelaDeInicio
extends Control
## A primeira tela: três janelas de ferro, uma por herói. Já vem escolhido o último jogado: um toque e continua. Um lugar livre abre a
## sala dos pendões (`SalaDosPendoes`), onde se escolhe a classe e a dificuldade.
## Daqui se apaga (com certeza, e com a cópia oferecida antes) e se leva um herói para outro aparelho por um código.

signal jogar(id: String, novo: bool, dificuldade: String)
signal quer_opcoes
signal quer_atualizar
signal quer_dificuldade(id: String)
## O herói deste lugar foi apagado ou veio por código.
signal trocou(id: String)

const TITULO := "Vilar do Ermo"

var dificuldade := ""
var _resumos: Dictionary = {}
var _qual := "h1"
var _recado := ""
var _titulo := Estilo.nome(TITULO, 52)
var _janelas: Dictionary = {}
var _bonecos: Dictionary = {}
var _nomes: Dictionary = {}
var _quadro := PanelContainer.new()
var _miolo := VBoxContainer.new()
var _codigo := FichaDoHeroi.botao("Código de cópia", 28, Vector2(320, 78))
var _apagar := FichaDoHeroi.botao("Apagar", 28, Vector2(320, 78))
var _ir := FichaDoHeroi.botao("Continuar", 40, Vector2(330, 100), true)
var _opcoes := Livro._de_sinal("Opções", "engrenagem")
## Só aparece quando o `Atualizador` tem o que dizer.
var _versao := FichaDoHeroi.botao("Atualizar agora", 25, Vector2(290, 66))
var _novidade := ""
var _dialogo := PanelContainer.new()
var _veu := ColorRect.new()
var _sala := SalaDosPendoes.new()
## O herói que se via antes de abrir a sala: fechar volta a ele.
var _de_antes := ""


func _init() -> void:
	name = "Início"


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(Estilo.veludo())
	add_child(_titulo)
	for id in Guardar.LUGARES:
		var j := BotaoToque.new("")
		j.name = "Janela " + id
		for e: String in ["normal", "hover", "pressed", "hover_pressed"]:
			j.add_theme_stylebox_override(e, StyleBoxEmpty.new())
		j.draw.connect(_desenhar_janela.bind(j, id))
		j.tocado.connect(_tocar.bind(id))
		add_child(j)
		_janelas[id] = j
		var b := Boneco.new()
		b.name = "Boneco " + id
		b.preso = true
		add_child(b)
		_bonecos[id] = b
		var n := BotaoToque.new("")
		n.name = "Herói %d" % (Guardar.LUGARES.find(id) + 1)
		n.draw.connect(_desenhar_nome.bind(n, id))
		n.tocado.connect(_tocar.bind(id))
		add_child(n)
		_nomes[id] = n
	_quadro.add_theme_stylebox_override("panel", Estilo.moldura("grossa", 24.0))
	_quadro.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_quadro.minimum_size_changed.connect(func() -> void: _arrumar.call_deferred())
	add_child(_quadro)
	_miolo.add_theme_constant_override("separation", 7)
	_quadro.add_child(_miolo)
	_apagar.add_theme_color_override("font_color", Estilo.PIOR)
	_codigo.tocado.connect(_abrir_o_codigo)
	_apagar.tocado.connect(_abrir_o_apagar)
	_ir.name = "Jogar"
	_ir.tocado.connect(_ao_jogar)
	_opcoes.tocado.connect(func() -> void: quer_opcoes.emit())
	_versao.tocado.connect(_abrir_a_versao)
	for b: BotaoToque in [_codigo, _apagar, _ir, _versao]:
		b.clip_text = true
		b.resized.connect(Estilo.caber.bind(b))
	for c: Control in [_codigo, _apagar, _ir, _opcoes, _versao]:
		add_child(c)
	_sala.comecar.connect(_ao_jogar)
	_sala.quer_opcoes.connect(func() -> void: quer_opcoes.emit())
	_sala.quer_codigo.connect(_colar)
	_sala.quer_voltar.connect(func() -> void: _tocar(_de_antes if _resumos.has(_de_antes) else String(_resumos.keys()[0])))
	_sala.quer_dificuldade.connect(func(id: String) -> void:
		dificuldade = id
		quer_dificuldade.emit(id))
	add_child(_sala)
	_veu.color = Color(0, 0, 0, 0.78)
	_veu.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(_veu)
	_dialogo.name = "Diálogo"
	_dialogo.add_theme_stylebox_override("panel", Estilo.moldura("grossa", 34.0))
	_dialogo.minimum_size_changed.connect(func() -> void: _arrumar.call_deferred())
	add_child(_dialogo)
	resized.connect(_arrumar)
	visibility_changed.connect(func() -> void:
		if not is_visible_in_tree():
			for b: Boneco in _bonecos.values():
				b.soltar())
	hide()


## `recado`: o que correu mal ao ler o salvo, ou "".
func abrir(recado := "", padrao := Dificuldade.padrao()) -> void:
	_recado = recado
	dificuldade = padrao
	_fechar_dialogo()
	show()
	atualizar(Guardar.atual())


func atualizar(qual: String) -> void:
	_resumos = Guardar.resumos()
	_qual = qual
	_arrumar()
	for id: String in _bonecos:
		var b: Boneco = _bonecos[id]
		b.visible = _resumos.has(id) and _resumos.has(_qual)
		if b.visible:
			var h := Heroi.new()
			h.from_dict(_resumos[id]["heroi"])
			b.mostrar(h)
			b.modulate = Color.WHITE if id == _qual else Color(0.42, 0.42, 0.46)
		else:
			b.soltar()
	_dizer()


func escolhido() -> String:
	return _qual


func _tocar(id: String) -> void:
	if _dialogo.visible:
		return
	Som.tocar("toque", -10.0)
	if _resumos.has(_qual):
		_de_antes = _qual
	atualizar(id)


func _dizer() -> void:
	Cartao.esvaziar(_miolo)
	var r: Dictionary = _resumos.get(_qual, {})
	for c: Control in _janelas.values() + _nomes.values() + [_titulo, _quadro, _ir, _codigo, _apagar, _opcoes]:
		c.visible = not r.is_empty()
	_versao.visible = not r.is_empty() and _novidade != ""
	if r.is_empty():
		_sala.abrir(not _resumos.is_empty(), dificuldade, _recado)
		return
	_sala.hide()
	_miolo.add_child(Cartao.meio(Estilo.nome(r["nome"], 34)))
	_miolo.add_child(FichaDoHeroi._divisor())
	if _recado != "":
		_miolo.add_child(Cartao.quebra(Estilo.rotulo(_recado, 22, Estilo.OURO)))
	for l: Array in [["abadia", "Está em", r["onde"]], ["relogio", "Jogou", tempo(r["tempo"])], ["laminas", "Dificuldade", Dificuldade.nome(r["dificuldade"])], ["torre", "Fortalezas", "%d de 3" % r["vencidas"]]]:
		_miolo.add_child(_linha(l[0], l[1], l[2]))
	for b: BotaoToque in [_ir, _codigo]:
		Estilo.caber(b)
	Estilo.crescer(_miolo, minf(Estilo.letra, 1.1))
	for c: Control in _janelas.values() + _nomes.values():
		c.queue_redraw()
	_arrumar()


static func _linha(peca: String, nome: String, valor: String) -> Control:
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 10)
	h.add_child(Cartao.sinal(peca, Estilo.TEXTO, 26.0))
	var n := Estilo.rotulo(nome, 22, Estilo.TEXTO_FRACO)
	n.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(n)
	h.add_child(Estilo.rotulo(valor, 23))
	return h


## 250 -> "4 h 10 min"
static func tempo(segundos: float) -> String:
	var m := ceili(segundos / 60.0)
	return "%d min" % m if m < 60 else "%d h %02d min" % [m / 60, m % 60]


func _ao_jogar() -> void:
	if not _dialogo.visible and not (_sala.visible and _sala.fechada()):
		jogar.emit(_qual, not _resumos.has(_qual), dificuldade)


func _unhandled_input(evento: InputEvent) -> void:
	if is_visible_in_tree() and evento.is_action_pressed("confirmar") and not evento.is_echo():
		get_viewport().set_input_as_handled()
		_ao_jogar()


# --- versão nova ---

## "pronta" (baixada, falta reabrir), "instalar" (pede outro APK) ou "" (nada).
func avisar(novidade: String) -> void:
	_novidade = novidade
	_versao.text = "Atualizar agora" if novidade == "pronta" else "Versão nova"
	_versao.visible = novidade != "" and _resumos.has(_qual)
	Estilo.caber(_versao)


func _abrir_a_versao() -> void:
	if _dialogo.visible:
		return
	if _novidade == "pronta":
		_abrir_dialogo("Versão nova", ["O jogo fecha e abre outra vez, já atualizado.", "Se não abrir sozinho, abra-o você. O jogo salvo não muda."] as Array[String],
			[["Agora não", _fechar_dialogo, false], ["Atualizar", func() -> void: quer_atualizar.emit(), true]] as Array[Array])
	else:
		_abrir_dialogo("Versão nova", ["Esta precisa do aplicativo novo. O jogo salvo não muda.", "Instale-o por cima deste, sem apagar nada."] as Array[String], [["Entendi", _fechar_dialogo, true]] as Array[Array])


# --- apagar e código ---

func _abrir_dialogo(titulo: String, linhas: Array[String], botoes: Array[Array]) -> void:
	var c := VBoxContainer.new()
	c.add_theme_constant_override("separation", 16)
	c.alignment = BoxContainer.ALIGNMENT_CENTER
	Cartao.esvaziar(_dialogo)
	_dialogo.add_child(c)
	c.add_child(Cartao.meio(Estilo.nome(titulo, 38)))
	for l in linhas:
		c.add_child(Cartao.meio(Estilo.rotulo(l, 24)))
	var em_pe := size.y > size.x
	var fila := BoxContainer.new()
	fila.vertical = em_pe and botoes.size() > 2
	fila.alignment = BoxContainer.ALIGNMENT_CENTER
	fila.add_theme_constant_override("separation", 16)
	for q in botoes:  # [texto, o que faz, é o osso]
		var b := FichaDoHeroi.botao(q[0], 30 if q[2] else 25, Vector2(250 if q[2] else 200, 92 if q[2] else 80), q[2])
		b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		b.size_flags_stretch_ratio = 1.55 if q[2] else 1.0  # as volutas do osso comem largura
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.clip_text = true
		b.resized.connect(Estilo.caber.bind(b))
		b.tocado.connect(func() -> void:
			Som.tocar("toque", -10.0)
			(q[1] as Callable).call())
		fila.add_child(b)
	c.add_child(fila)
	Estilo.crescer(c, minf(Estilo.letra, 1.1))
	_dialogo.show()
	_veu.show()
	_arrumar()


func _fechar_dialogo() -> void:
	_dialogo.hide()
	_veu.hide()


## Havia uma pergunta por cima da tela? Então fecha-a.
func fechar_o_de_cima() -> bool:
	if not _dialogo.visible:
		return false
	_fechar_dialogo()
	return true


## O osso é ficar com ele: apagar é o botão calado.
func _abrir_o_apagar() -> void:
	var r: Dictionary = _resumos[_qual]
	_abrir_dialogo("Apagar %s?" % r["nome"], ["Nível %d, %s de jogo. Não volta." % [r["nivel"], tempo(r["tempo"])], "Quer guardar o código dele antes?"] as Array[String],
		[["Apagar mesmo", func() -> void:
			Guardar.apagar_heroi(_qual)
			trocou.emit(_qual)
			_fechar_dialogo()
			atualizar(_qual), false], ["Ver o código", _abrir_o_codigo, false], ["Ficar com ele", _fechar_dialogo, true]] as Array[Array])


func _abrir_o_codigo() -> void:
	var r: Dictionary = _resumos[_qual]
	var codigo := Guardar.codigo_de(_qual)
	_abrir_dialogo("Código de %s" % r["nome"], ["Guarde-o fora do celular. Com ele o herói volta em qualquer aparelho.", "%s … %s" % [codigo.left(18), codigo.right(10)]] as Array[String],
		[["Fechar", _fechar_dialogo, false], ["Copiar", func() -> void:
			DisplayServer.clipboard_set(codigo)
			_abrir_dialogo("Código copiado", ["Cole numa mensagem para você mesmo, ou nas suas notas.", "Ele é comprido: copie e cole sempre inteiro."] as Array[String], [["Pronto", _fechar_dialogo, true]] as Array[Array]), true]] as Array[Array])


func _colar() -> void:
	por_codigo(_do_aparelho())


## No navegador, uma caixa do próprio navegador: é o que deixa colar em qualquer celular.
static func _do_aparelho() -> String:
	if OS.has_feature("web"):
		return str(JavaScriptBridge.eval("window.prompt('Cole aqui o código do herói:', '') || ''", true))
	return DisplayServer.clipboard_get()


## Traz o herói do código para o lugar vazio escolhido.
func por_codigo(codigo: String) -> void:
	var erro := Guardar.trazer(codigo, _qual)
	if erro == "":
		trocou.emit(_qual)
		atualizar(_qual)
		_abrir_dialogo("%s voltou" % _resumos[_qual]["nome"], ["Nível %d, %s de jogo." % [_resumos[_qual]["nivel"], tempo(_resumos[_qual]["tempo"])]] as Array[String], [["Pronto", _fechar_dialogo, true]] as Array[Array])
	else:
		_abrir_dialogo("Não deu", [erro] as Array[String], [["Fechar", _fechar_dialogo, false], ["Colar outra vez", _colar, true]] as Array[Array])


# --- desenho e lugares ---

func _desenhar_janela(j: BotaoToque, id: String) -> void:
	var r := Rect2(Vector2.ZERO, j.size)
	var escolhido := id == _qual
	if escolhido:
		Folhas.por(j, "telas", "halo", r, Color(Estilo.luz(), 0.42))
	var img := Folhas.imagem("amendoa.png")
	var lado := r.size
	j.draw_texture_rect(img, Rect2((r.size - lado) / 2.0, lado), false, Color.WHITE if escolhido else Color(0.62, 0.62, 0.62))
	if escolhido:
		Folhas.no_meio(j, Folhas.da_classe(), "emblema", Vector2(r.size.x / 2.0, (r.size.y - lado.y) / 2.0 + lado.y * 0.05), lado.y * 0.17)
	if not _resumos.has(id):
		var aro := minf(r.size.x * 0.46, 130.0)
		Folhas.no_meio(j, "luta", "redondo", r.size / 2.0, aro, Color.WHITE if escolhido else Color(0.7, 0.7, 0.7))
		Folhas.no_meio(j, "luta", "s_mais", r.size / 2.0, aro * 0.4, Estilo.TEXTO if escolhido else Estilo.APAGADO)


func _desenhar_nome(n: BotaoToque, id: String) -> void:
	Estilo.moldura("viva" if id == _qual else "normal").por(n.get_canvas_item(), Rect2(Vector2.ZERO, n.size))
	var r: Dictionary = _resumos.get(id, {})
	var nome: String = r.get("nome", "Novo herói")
	var tam := Estilo.que_caiba(nome, 29, n.size.x - 26.0, Estilo.titulo())
	n.draw_string(Estilo.titulo(), Vector2(0, n.size.y * 0.45), nome, HORIZONTAL_ALIGNMENT_CENTER, n.size.x, tam, Estilo.ABA_ABERTA if id == _qual else Estilo.TEXTO)
	n.draw_string(Estilo.texto(), Vector2(0, n.size.y * 0.76), "Lugar livre" if r.is_empty() else "%s, nível %d" % [Classe.atual()["nome"], r["nivel"]] if n.size.x > 240.0 else ("Livre" if r.is_empty() else "Nível %d" % r["nivel"]), HORIZONTAL_ALIGNMENT_CENTER, n.size.x, 22, Estilo.TEXTO_FRACO)


func _arrumar() -> void:
	if size.x < 10.0:
		return
	var em_pe := size.y > size.x
	var direita := 0.0 if em_pe else 344.0
	_titulo.position = Vector2(26, 8)
	_opcoes.position = Vector2(size.x - (78.0 if em_pe else 88.0), 5)
	_versao.size = Vector2(290, 66)
	_versao.position = Vector2(_opcoes.position.x - 300.0, 6)
	var larg := (size.x - direita - 40.0) / 3.0
	var topo := 100.0 if em_pe else 74.0
	var alto := larg * 1.75 if em_pe else size.y - topo - 134.0
	for i in Guardar.LUGARES.size():
		var id := Guardar.LUGARES[i]
		var x := 14.0 + i * (larg + 6.0)
		var j: Control = _janelas[id]
		j.position = Vector2(x, topo)
		j.size = Vector2(larg, alto)
		var b: Boneco = _bonecos[id]
		b.position = Vector2(x + larg * 0.05, topo + alto * 0.1)
		b.size = Vector2(larg * 0.9, alto * 0.88)
		var n: Control = _nomes[id]
		n.position = Vector2(x + 2.0, topo + alto + 4.0)
		n.size = Vector2(larg - 4.0, 116.0 if not em_pe else 104.0)
	var l := minf(size.x - 28.0, 640.0) if em_pe else 322.0
	var e := (size.x - l) / 2.0 if em_pe else size.x - l - 14.0
	_ir.size = Vector2(l + 8.0 if not em_pe else 370.0, 104)
	_ir.position = Vector2(e - 4.0 if not em_pe else (size.x - 370.0) / 2.0, size.y - 114.0)
	var y := _ir.position.y - 8.0
	if em_pe:
		var meia := (l - 14.0) / 2.0
		_codigo.size = Vector2(meia if _apagar.visible else l, 84)
		_codigo.position = Vector2(e, y - 90.0)
		_apagar.size = Vector2(meia, 84)
		_apagar.position = Vector2(e + meia + 14.0, y - 90.0)
		y -= 100.0
	else:
		var h := 78.0 if size.y > 660.0 else 66.0
		_apagar.size = Vector2(l, h)
		_codigo.size = Vector2(l, h)
		if _apagar.visible:
			_apagar.position = Vector2(e, y - h)
			y -= h + 8.0
		_codigo.position = Vector2(e, y - h)
		y -= h + 10.0
	var de := topo + alto + 130.0 if em_pe else 84.0
	_quadro.position = Vector2(e, de)
	_quadro.size = Vector2(l, minf(y - de, 420.0) if em_pe else y - de)
	_dialogo.size = Vector2(minf(size.x - 36.0, 800.0), 300)
	_dialogo.position = (size - _dialogo.size) / 2.0
