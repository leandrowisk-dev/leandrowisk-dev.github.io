class_name PaginaDoHeroi
extends VBoxContainer
## Os números do herói: quatro no alto, os quatro primários e as linhas por família. Tocar num do alto diz o que ele é e
## acende as linhas de onde vem. Tudo sai de `Ficha`; aqui só se arruma.

const OURO := Color(1.0, 0.84, 0.42)
const LETRA := 22

var _resumo := Estilo.rotulo("", 24, Estilo.TEXTO_FRACO)
var _alto := HBoxContainer.new()
var _diz := Estilo.rotulo("", 23, Estilo.TEXTO)
var _primarios := GridContainer.new()
var _familias := GridContainer.new()
## Os primários e as famílias: com muitas linhas não cabem todas em letra que se leia.
var _rolo := Rolo.new(8)
var _botoes: Dictionary = {}
var _tocado := ""
var _heroi: Heroi


func _init() -> void:
	name = "Herói"
	add_theme_constant_override("separation", 8)
	size_flags_vertical = Control.SIZE_EXPAND_FILL
	hide()


func _ready() -> void:
	add_child(_resumo)
	add_child(_alto)
	_alto.add_theme_constant_override("separation", 8)
	var no_alto: Dictionary = Dados.tabela("pecas")["ficha"]["no_alto"]
	for id: String in no_alto:
		var b := FichaDoHeroi.botao("", 26, Vector2(120, 92))
		b.name = "Número " + String(no_alto[id]["nome"])
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.tocado.connect(_tocar.bind(id))
		_botoes[id] = b
		_alto.add_child(b)
	_diz.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	add_child(_diz)
	for g: GridContainer in [_primarios, _familias]:
		g.add_theme_constant_override("h_separation", 22)
		g.add_theme_constant_override("v_separation", 8)
		g.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		_rolo.dentro.add_child(g)
	add_child(_rolo)


func colunas(n: int) -> void:
	_primarios.columns = n
	_familias.columns = n


func por(heroi: Heroi) -> void:
	_heroi = heroi
	var f: Dictionary = Dados.tabela("pecas")["ficha"]
	var n := Ficha.numeros(heroi)
	_resumo.text = "Nível %d, %s" % [heroi.nivel, "o mais alto. A exp. vira ouro" if heroi.no_topo() else "exp. %d de %d" % [heroi.xp, heroi.xp_para_subir()]]
	for id: String in _botoes:
		(_botoes[id] as BotaoToque).text = "%s\n%s" % [Ficha.nome(id), Ficha.escrito(id, n[id])]
		FichaDoHeroi.pintar(_botoes[id], id == _tocado)
	_diz.text = String(f["no_alto"][_tocado]["diz"]) + "." if _tocado != "" else "Toque num número para saber de onde vem."
	for g: GridContainer in [_primarios, _familias]:
		for x in g.get_children():
			g.remove_child(x)
			x.queue_free()
	for a: String in f["primarios"]:
		var c := _coluna(_primarios)
		c.add_child(_linha(Ficha.nome(a), Ficha.escrito(a, n[a]), Estilo.TEXTO, Estilo.TEXTO))
		var da := Estilo.rotulo(Ficha.do_primario(heroi, a), 20, Estilo.TEXTO_FRACO)
		da.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		c.add_child(da)
	for familia: String in f["familias"]:
		_familias.add_child(_familia(familia, n))


func _familia(familia: String, n: Dictionary) -> LinhasDaFicha:
	var linhas: Array[Array] = []
	for id: String in Ficha.a_mostra(familia, n):
		var cheio := Ficha.no_teto(id, n[id])
		var acesa: bool = _tocado != "" and id in Ficha.DE_ONDE[_tocado]
		linhas.append([Ficha.nome(id), Ficha.escrito(id, n[id]) + (" no máximo" if cheio else ""),
			Estilo.DESTAQUE if acesa else Estilo.TEXTO_FRACO, OURO if cheio else (Estilo.DESTAQUE if acesa else Estilo.TEXTO)])
	return LinhasDaFicha.new(Dados.tabela("pecas")["ficha"]["familias"][familia]["nome"], linhas)


static func _coluna(em: GridContainer) -> VBoxContainer:
	var c := VBoxContainer.new()
	c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	c.custom_minimum_size.x = 200
	c.add_theme_constant_override("separation", 0)
	em.add_child(c)
	return c


## Nome à esquerda, valor à direita.
static func _linha(nome_dela: String, valor: String, cor: Color, cor_do_valor: Color) -> HBoxContainer:
	var h := HBoxContainer.new()
	var n := Estilo.rotulo(nome_dela, LETRA, cor)
	n.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	n.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	h.add_child(n)
	var v := Estilo.rotulo(valor, LETRA, cor_do_valor)
	v.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	h.add_child(v)
	return h


func _tocar(id: String) -> void:
	_tocado = "" if id == _tocado else id
	Som.tocar("toque", -10.0)
	por(_heroi)
