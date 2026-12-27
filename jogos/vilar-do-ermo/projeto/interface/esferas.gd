class_name Esferas
extends Control
## O fundo do meio da tela: vida e mana em duas esferas, os lacaios na placa entre elas e a experiência num fio por baixo.
## Escuta `Eventos`; o nível e a experiência dá-os o HUD.

## Distância do centro da tela ao centro de cada esfera, e do centro delas à borda de baixo.
const LONGE := 140.0
const ONDAS := 14

var vida := 100.0
var vida_maxima := 100.0
var escudo := 0.0
var mana := 100.0
var mana_maxima := 100.0
var contas := 0
var total := 3
var nivel := 1
## De 0 a 1.
var xp := 0.0
## 136; numa tela baixa, 112.
var lado := 136.0
var _guarda := 0.0
var _guarda_toda := 1.0
var _pouca := 0.35
var _xp_visto := 0.0
var _vida_vista := 1.0
var _mana_vista := 1.0
var _relogio := 0.0
var _salto := 0.0
## Faltou mana para o que ele pediu: a esfera pisca.
var _faltou := 0.0


func _init() -> void:
	name = "Esferas"
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	medir(136.0)


func medir(quanto: float) -> void:
	lado = quanto
	size = Vector2(LONGE * 2.0 + lado * 1.07, lado * 1.07)
	queue_redraw()


func _ready() -> void:
	_pouca = float(Dados.tabela("regras")["vida"]["pouca"])
	total = int(Dados.tabela("regras")["limites"]["lacaios_vivos"])
	Eventos.contas_maximas.connect(func(n: int) -> void: total = n)
	Eventos.partida_comecou.connect(func(v: int, m: int) -> void:
		vida = v
		vida_maxima = m
		_vida_vista = 1.0
		contas = 0)
	Eventos.vida_mudou.connect(func(v: int, m: int, e: int) -> void:
		if v < vida:
			_salto = 1.0
		vida = v
		vida_maxima = m
		escudo = e)
	Eventos.mana_mudou.connect(func(m: int, maxima: int) -> void:
		mana = m
		mana_maxima = maxima)
	Eventos.guarda_ligou.connect(func(s: float) -> void:
		_guarda = s
		_guarda_toda = maxf(s, 0.01))
	Eventos.recusou.connect(func(acao: String) -> void:
		var h: Dictionary = Classe.atual()["habilidades"]
		if h.has(acao) and mana < float(h[acao]["mana"]):
			_faltou = 1.0)
	Eventos.contas_mudaram.connect(func(n: int) -> void: contas = n)


func _process(delta: float) -> void:
	_guarda = maxf(_guarda - delta, 0.0)
	_relogio += delta
	_salto = move_toward(_salto, 0.0, delta * 4.0)
	_faltou = move_toward(_faltou, 0.0, delta * 2.0)
	_vida_vista = lerpf(_vida_vista, vida / vida_maxima, 1.0 - exp(-4.0 * delta))
	_mana_vista = lerpf(_mana_vista, mana / maxf(mana_maxima, 1.0), 1.0 - exp(-10.0 * delta))
	_xp_visto = xp if xp < _xp_visto else move_toward(_xp_visto, xp, delta * 0.8)
	queue_redraw()


## As imagens primeiro e os números depois: a tela inteira de baixo sai em três desenhos.
func _draw() -> void:
	var c := size / 2.0
	var pouca := vida < vida_maxima * _pouca
	var pulso := 0.5 + 0.5 * sin(_relogio * 9.0) if pouca else 0.0
	var nv := Vector2(c.x - LONGE, c.y)
	var nm := Vector2(c.x + LONGE, c.y)
	var placa := Rect2(c.x - 80.0, c.y + lado * 0.5 - 62.0, 160.0, 62.0)
	_laje(placa)
	_esfera(nv, "vida", vida / vida_maxima, _vida_vista, Color.WHITE.lerp(Color(1.7, 1.3, 1.2), pulso), 1.0 + 0.05 * _salto, Color(1.0, 0.55 + 0.4 * pulso, 0.5) if pouca else Color.WHITE)
	_esfera(nm, "mana", _mana_vista, 0.0, Color.WHITE.lerp(Color(1.8, 1.8, 1.8), _faltou), 1.0, Color.WHITE)
	if _guarda > 0.0:  # um escudo por cima da vida, que se esvazia enquanto a Guarda passa
		var topo := nv - Vector2(0, lado * 0.46)
		Folhas.no_meio(self, "luta", "s_defesa", topo, 42.0, Color(0.05, 0.05, 0.07))
		Folhas.no_meio(self, "luta", "s_defesa", topo, 34.0, Color(0.35, 0.37, 0.42))
		var p := clampf(_guarda / _guarda_toda, 0.1, 1.0)
		Folhas.por(self, "luta", "s_defesa", Rect2(topo + Vector2(-17.0, 17.0 - 34.0 * p), Vector2(34.0, 34.0 * p)), Estilo.ESCUDO, Rect2(0, 1.0 - p, 1, p))
	Folhas.no_meio(self, "luta", "cranio", Vector2(c.x - 35.0, placa.get_center().y + 1.0), 42.0, Color.WHITE if contas > 0 else Color(0.5, 0.5, 0.5))
	var fio := Rect2(c.x - 68.0, placa.end.y + 1.0, 136.0, 6.0)
	Folhas.liso(self, "luta", fio.grow(1.0), Color("7d6a48"))
	Folhas.liso(self, "luta", fio, Color("0c0806"))
	Folhas.liso(self, "luta", Rect2(fio.position, Vector2(fio.size.x * _xp_visto, fio.size.y)), Color("e8c66a"))
	var letra := Estilo.degrau(34.0 * lado / 136.0)
	_numero(str(int(vida)) if escudo <= 0.0 else "%d+%d" % [int(vida), int(escudo)], nv + Vector2(0, letra * 0.34), letra if escudo <= 0.0 else Estilo.degrau(letra * 0.76), Estilo.ESCUDO if escudo > 0.0 else Color.WHITE)
	_numero(str(int(mana)), nm + Vector2(0, letra * 0.34), letra, Color.WHITE)
	var quantos := str(contas)
	var limite := "de %d" % total if contas <= total else ""  # os de elite passam do limite: "6 de 4" lia-se como erro
	var fonte := Estilo.numero()
	var x := c.x - (13.0 if limite != "" else -8.0)
	draw_string(fonte, Vector2(x, placa.get_center().y + 11.0), quantos, HORIZONTAL_ALIGNMENT_LEFT, -1, 34, Color.WHITE)
	draw_string(fonte, Vector2(x + fonte.get_string_size(quantos, HORIZONTAL_ALIGNMENT_LEFT, -1, 34).x + 5.0, placa.get_center().y + 10.0), limite, HORIZONTAL_ALIGNMENT_LEFT, -1, 22, Estilo.TEXTO)


func _numero(t: String, onde: Vector2, letra: int, cor: Color) -> void:
	draw_string_outline(Estilo.numero(), onde - Vector2(60, 0), t, HORIZONTAL_ALIGNMENT_CENTER, 120.0, letra, 8, Color(0, 0, 0, 0.7))
	draw_string(Estilo.numero(), onde - Vector2(60, 0), t, HORIZONTAL_ALIGNMENT_CENTER, 120.0, letra, cor)


## A laje da folha da luta, em nove partes: a moldura das telas pediria a outra folha.
func _laje(r: Rect2) -> void:
	_da_placa.por(get_canvas_item(), r)


static var _da_placa := CaixaRelicario.nova("laje", Vector2(60, 60), 0.0, 0.0, "", "luta")


## `parte` = o nível; `rastro` = quanto ainda se vê do que acabou de sair. O líquido vai em tiras, para o alto ondular num lote só.
func _esfera(c: Vector2, qual: String, parte: float, rastro: float, luz: Color, cresce: float, aro: Color) -> void:
	var d := lado * cresce
	Folhas.no_meio(self, "luta", "orbe_vazio", c, d * 0.95)
	if rastro > parte + 0.005:
		_liquido(c, d, qual, rastro, Color(2.2, 1.9, 1.7, 0.75))
	_liquido(c, d, qual, parte, luz)
	Folhas.no_meio(self, "luta", "orbe_vidro", c, d * 0.95)
	Folhas.no_meio(self, "luta", "orbe_aro", c, d * 1.066, aro)


func _liquido(c: Vector2, d: float, qual: String, parte: float, luz: Color) -> void:
	var k := d * 0.9
	var canto := c - Vector2(k, k) / 2.0
	parte = clampf(parte, 0.0, 1.0)
	if parte <= 0.0:
		return
	for i in ONDAS:
		var alto := parte
		if parte < 0.97:
			alto += 0.012 * sin(_relogio * 2.4 + i * 0.75) + 0.008 * sin(_relogio * 3.7 - i * 1.3)
		alto = clampf(alto, 0.0, 1.0)
		var x := float(i) / ONDAS
		Folhas.por(self, "luta", "orbe_" + qual, Rect2(canto + Vector2(x, 1.0 - alto) * k, Vector2(k / ONDAS + 0.3, alto * k)), luz, Rect2(x, 1.0 - alto, 1.0 / ONDAS, alto))
