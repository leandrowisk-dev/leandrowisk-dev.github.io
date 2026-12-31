class_name TelaDeOpcoes
extends Control
## Opções: dificuldade, som, tremor, botões, poção automática, letra, nitidez e quadros por segundo. Cobre tudo; quem abre para o jogo e diz para onde voltar.
## O que se toca vale na hora: não há botão de confirmar.

signal fechou
signal quer_inicio
signal quer_dificuldade(id: String)

const M := 16.0
const VAO := 26.0

var opcoes: Opcoes
var _titulo := Estilo.nome("Opções", 40)
var _fechar: BotaoToque
## Guarda e volta à abertura: é lá que se começa outro jogo.
var _inicio: BotaoToque
## As celas, por nome, e o lugar delas: deitada, três por linha; em pé, uma, e aos pares as que cabem em meia largura.
var _celas: Dictionary = {}
const DEITADA := [["dificuldade", "diz", "pocao_automatica"], ["musica", "efeitos", "tremor"], ["lado", "tamanho", "letra"], ["nitidez", "nitidez", "quadros"]]
const EM_PE := [["dificuldade"], ["diz"], ["pocao_automatica"], ["musica", "efeitos"], ["tremor"], ["lado"], ["tamanho"], ["nitidez"], ["letra", "quadros"]]
## Com as Ondas abertas, os Tormentos ficam ao lado da dificuldade, e o que ela muda toma a linha toda.
const DEITADA_T := [["dificuldade", "tormento"], ["diz"], ["pocao_automatica", "musica", "efeitos"], ["tremor", "lado", "tamanho"], ["letra", "letra", "letra", "quadros", "quadros", "quadros", "nitidez", "nitidez", "nitidez", "nitidez"]]
const EM_PE_T := [["dificuldade"], ["tormento"], ["diz"], ["pocao_automatica"], ["musica", "efeitos"], ["tremor"], ["lado"], ["tamanho"], ["nitidez"], ["letra", "quadros"]]
## A altura da linha do que se lê, em vezes a das outras, quando a tela leva os Tormentos.
const LINHA_DO_DIZ := 0.62
const DO_DIZ_EM_PE := 0.86
const BOTAO := 70.0
var _seletores: Dictionary = {}
var _barras: Dictionary = {}
var _dificuldade: Seletor
var _tormento: Seletor
## Os Tormentos que se mostram: os abertos e o próximo.
var _mostra_t: Array = []
var _diz := Estilo.rotulo("", 24)
var _quando := Estilo.rotulo("", 22, Estilo.TEXTO_FRACO)
## Num Tormento, em vez da frase: o perigo e o prêmio, cada um com o seu sinal.
var _numeros := GridContainer.new()
var _nomes: Dictionary = {}
var _automatica_da_medida := false


func _init() -> void:
	name = "Opções"


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(Estilo.veludo())
	add_child(_titulo)
	_fechar = Livro._de_sinal("Fechar", "fecha")
	_fechar.tocado.connect(func() -> void: fechou.emit())
	add_child(_fechar)
	_inicio = FichaDoHeroi.botao("Tela de início", 27, Vector2(250, 80))
	_inicio.name = "Tela de início"
	_inicio.tocado.connect(func() -> void: quer_inicio.emit())
	add_child(_inicio)
	_dificuldade = Seletor.novo("Dificuldade", Dificuldade.de_sempre().map(func(id: String) -> Array: return [id, Dificuldade.nome(id)]), Dificuldade.padrao(), 27, BOTAO)
	_dificuldade.escolheu.connect(func(id: String) -> void: quer_dificuldade.emit(id))
	_cela("dificuldade", "Dificuldade", _dificuldade)
	_refazer_tormentos([])
	var textos := VBoxContainer.new()
	textos.alignment = BoxContainer.ALIGNMENT_CENTER
	textos.add_theme_constant_override("separation", 0)
	_numeros.add_theme_constant_override("h_separation", 34)
	_numeros.mouse_filter = Control.MOUSE_FILTER_IGNORE
	textos.add_child(_numeros)
	for l: Label in [_diz, _quando]:
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		textos.add_child(l)
	_celas["diz"] = textos
	add_child(textos)
	for nome: String in Opcoes.nomes():
		var r := Opcoes.regra(nome)
		if r.has("escolhas"):
			var s := Seletor.novo(r["nome"], (r["escolhas"] as Array).map(func(e: Array) -> Array: return [str(e[0]), e[1]]), "", 27, BOTAO)
			s.escolheu.connect(func(id: String) -> void: opcoes.por(nome, float(id)))
			_seletores[nome] = s
			_cela(nome, r["nome"], s)
		else:
			_cela(nome, r["nome"], _volume(nome, r["nome"]))
	resized.connect(_arrumar)
	hide()


func _refazer_tormentos(quais: Array) -> void:
	_mostra_t = quais
	if _celas.has("tormento"):
		remove_child(_celas["tormento"])
		(_celas["tormento"] as Control).queue_free()
	_tormento = Seletor.novo("Dificuldade", quais.map(func(id: String) -> Array: return [id, Dificuldade.nome(id)]), "", 27, BOTAO)
	_tormento.escolheu.connect(func(id: String) -> void: quer_dificuldade.emit(id))
	_cela("tormento", "Tormento", _tormento)


func _cela(nome: String, titulo: String, dentro: Control) -> void:
	var c := VBoxContainer.new()
	c.alignment = BoxContainer.ALIGNMENT_CENTER
	c.add_theme_constant_override("separation", 0)
	var l := Estilo.rotulo(titulo, 25)
	_nomes[titulo] = l
	c.add_child(l)
	c.add_child(dentro)
	_celas[nome] = c
	add_child(c)


## Menos, a barra em cinco blocos, mais.
func _volume(nome: String, titulo: String) -> HBoxContainer:
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 10)
	var barra := Control.new()
	barra.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	barra.mouse_filter = Control.MOUSE_FILTER_IGNORE
	barra.draw.connect(_desenhar_barra.bind(barra, nome))
	_barras[nome] = barra
	for passo: int in [-1, 1]:
		var b := FichaDoHeroi.botao("+" if passo > 0 else "−", 40, Vector2(100, BOTAO))
		b.name = "%s %s" % [titulo, "mais" if passo > 0 else "menos"]
		b.tocado.connect(func() -> void:
			opcoes.andar(nome, passo)
			Som.tocar("toque", -8.0))  # depois de mudar: ouve-se o volume novo
		h.add_child(b)
		if passo < 0:
			h.add_child(barra)
	return h


func _desenhar_barra(b: Control, nome: String) -> void:
	if opcoes == null:
		return
	var n := int(Dados.tabela("opcoes")["passos"])
	var larg := (b.size.x - 6.0 * (n - 1)) / n
	var cheios := roundi(opcoes.valor(nome) * n)
	for i in n:  # cada bloco mais alto que o anterior: lê-se pela forma
		var alto := b.size.y * (0.35 + 0.5 * (i + 1) / n)
		var r := Rect2(i * (larg + 6.0), (b.size.y + b.size.y * 0.85) / 2.0 - alto, larg, alto)
		if i < cheios:
			b.draw_rect(r, Color("e7dcc0"))
		else:
			b.draw_rect(r, Estilo.FUNDO_CLARO)
		b.draw_rect(r.grow(-1.5), Estilo.BORDA, false, 3.0)


func abrir() -> void:
	show()
	_arrumar()


## `degrau` = o mais alto que ele abriu nas Ondas; 0 = ainda não há Ondas. `medida` = a dificuldade de agora; `pedida` = a que espera o chefe cair ("" = nenhuma); `comecou` = já há jogo a correr.
func atualizar(medida: String, pedida := "", comecou := true, degrau := 0) -> void:
	_inicio.visible = comecou
	var agora := pedida if pedida != "" else medida
	var trancada := Dificuldade.proxima(degrau)
	var quais := Dificuldade.tormentos().filter(func(id: String) -> bool: return Dificuldade.aberta(id, degrau) or id == trancada) if degrau > 0 else []
	if quais != _mostra_t:
		_refazer_tormentos(quais)
		_arrumar()
	(_celas["tormento"] as Control).visible = not quais.is_empty()
	_dificuldade.mostrar(agora)
	_tormento.mostrar(agora)
	_tormento.trancar([trancada])
	_diz.text = TextosDaDificuldade.diz(agora)
	var e_t := Dificuldade.e_tormento(agora)
	_diz.visible = not e_t
	_numeros.visible = e_t
	Cartao.esvaziar(_numeros)
	if e_t:
		_numeros.add_child(Cartao.linha("laminas", TextosDaDificuldade.perigo(agora), Cartao.BRASA))
		_numeros.add_child(Cartao.linha("bau", TextosDaDificuldade.pecas(agora), Estilo.OURO))
		for l: Control in _numeros.get_children():
			l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_quando.text = "Vale para quem ainda não está lutando."
	if pedida != "":
		_quando.text = "Muda quando a luta com o chefe acabar."
	elif not comecou:
		_quando.text = "Dá para trocar depois, aqui."
	elif degrau > 0 and trancada != "":
		_quando.text = TextosDaDificuldade.proximo(degrau) + "."
	for nome: String in _seletores:
		var v := opcoes.valor(nome)
		if nome == "pocao_automatica" and v < 0.0:
			v = 1.0 if Dificuldade.de(agora)["pocao_automatica"] else 0.0
		(_seletores[nome] as Seletor).mostrar(str(v))
	for nome: String in _barras:
		(_barras[nome] as Control).queue_redraw()


func _arrumar() -> void:
	if size.x < 10.0:
		return
	var em_pe := size.y > size.x
	_titulo.position = Vector2(M + 6.0, M + 8.0)
	_fechar.position = Vector2(size.x - 20.0 - _fechar.size.x, 4)  # o mesmo canto do Livro
	_inicio.size = Vector2(250, 80)
	_inicio.position = Vector2(_fechar.position.x - 270.0, 6)
	var com_t := not _mostra_t.is_empty()
	_numeros.columns = 1 if em_pe else 2
	var do_diz := DO_DIZ_EM_PE if em_pe else LINHA_DO_DIZ
	var linhas: Array = (EM_PE_T if com_t else EM_PE) if em_pe else (DEITADA_T if com_t else DEITADA)
	var de := Vector2(M + 6.0, M + 88.0)
	var alto := (size.y - M - de.y + (0.0 if not em_pe else -20.0)) / (linhas.size() - (1.0 - do_diz if com_t else 0.0))
	var y := 0.0
	for i in linhas.size():
		var linha: Array = linhas[i]
		var dela := alto * (do_diz if com_t and "diz" in linha else 1.0)
		var larg := (size.x - de.x * 2.0 - VAO * (linha.size() - 1)) / linha.size()
		for nome: String in linha:
			var c: Control = _celas[nome]
			c.position = de + Vector2(linha.find(nome) * (larg + VAO), y)
			var n := linha.count(nome)
			c.size = Vector2(larg * n + VAO * (n - 1), dela)
		y += dela
