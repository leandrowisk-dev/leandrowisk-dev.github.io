class_name Esferas
extends Control
## O fundo do meio da tela: vida e mana em dois globos, uma caveira por lacaio no nicho entre eles e a experiência num fio por baixo.
## Escuta `Eventos`; o nível e a experiência dá-os o HUD.

## Distância do centro da tela ao centro de cada esfera, e do centro delas à borda de baixo.
const LONGE := 150.0
const ONDAS := 24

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
## O aro do globo.
const LADO := 116.0
## Caveiras a mais do que isto não se contam num relance: passa a número.
const ATE_CAVEIRAS := 9
var lado := LADO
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
	size = Vector2(LONGE * 2.0 + LADO, LADO + 4.0)


## Os centros dos globos, daqui de dentro.
func da_vida() -> Vector2:
	return size / 2.0 - Vector2(LONGE, 0)


func da_mana() -> Vector2:
	return size / 2.0 + Vector2(LONGE, 0)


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
	var nv := da_vida()
	var nm := da_mana()
	var placa := Rect2(c.x - 108.0, c.y - 12.0, 216.0, 54.0)
	_nicho(placa)
	_esfera(nv, "vida", vida / vida_maxima, _vida_vista, Color.WHITE.lerp(Color(1.7, 1.3, 1.2), pulso), 1.0 + 0.05 * _salto, Color(1.0, 0.55 + 0.4 * pulso, 0.5) if pouca else Color.WHITE)
	_esfera(nm, "mana", _mana_vista, 0.0, Color.WHITE.lerp(Color(1.8, 1.8, 1.8), _faltou), 1.0, Color.WHITE)
	if _guarda > 0.0:  # um escudo por cima da vida, que se esvazia enquanto a Guarda passa
		var topo := nv - Vector2(0, lado * 0.46)
		Folhas.no_meio(self, "luta", "s_defesa", topo, 42.0, Color(0.05, 0.05, 0.07))
		Folhas.no_meio(self, "luta", "s_defesa", topo, 34.0, Color(0.35, 0.37, 0.42))
		var p := clampf(_guarda / _guarda_toda, 0.1, 1.0)
		Folhas.por(self, "luta", "s_defesa", Rect2(topo + Vector2(-17.0, 17.0 - 34.0 * p), Vector2(34.0, 34.0 * p)), Estilo.ESCUDO, Rect2(0, 1.0 - p, 1, p))
	_caveiras(placa)
	var fio := Rect2(c.x - 86.0, placa.end.y + 5.0, 172.0, 4.0)
	Folhas.liso(self, "luta", fio.grow(1.0), Color(0.02, 0.015, 0.01, 0.85))
	Folhas.liso(self, "luta", Rect2(fio.position, Vector2(fio.size.x * _xp_visto, fio.size.y)), Color("e8c66a"))
	var letra := 30
	_numero(str(int(vida)) if escudo <= 0.0 else "%d+%d" % [int(vida), int(escudo)], nv + Vector2(0, letra * 0.34), letra if escudo <= 0.0 else Estilo.degrau(letra * 0.76), Estilo.ESCUDO if escudo > 0.0 else Color.WHITE)
	_numero(str(int(mana)), nm + Vector2(0, letra * 0.34), letra, Color.WHITE)
	if maxi(total, contas) > ATE_CAVEIRAS:
		_numero("%d de %d" % [contas, total] if contas <= total else str(contas), Vector2(c.x + 16.0, placa.get_center().y + 9.0), 27, Color.WHITE)


## Uma caveira por lacaio de pé; a apagada é lugar vago. Os de elite passam do limite e acendem mais uma.
func _caveiras(placa: Rect2) -> void:
	var quantas := maxi(total, contas)
	if quantas > ATE_CAVEIRAS:
		Folhas.no_meio(self, "luta", "cranio", placa.get_center() - Vector2(50, 0), 32.0, Color.WHITE if contas > 0 else Color(0.4, 0.4, 0.4))
		return
	var passo := minf(27.0, 168.0 / quantas)
	var x := placa.get_center().x - passo * (quantas - 1) / 2.0
	for i in quantas:
		Folhas.no_meio(self, "luta", "cranio", Vector2(x + passo * i, placa.get_center().y), 32.0, Color.WHITE if i < contas else Color(0.32, 0.31, 0.32))


func _numero(t: String, onde: Vector2, letra: int, cor: Color) -> void:
	draw_string_outline(Estilo.numero(), onde - Vector2(60, 0), t, HORIZONTAL_ALIGNMENT_CENTER, 120.0, letra, 8, Color(0, 0, 0, 0.7))
	draw_string(Estilo.numero(), onde - Vector2(60, 0), t, HORIZONTAL_ALIGNMENT_CENTER, 120.0, letra, cor)


## A moldura do exército em três fatias: as pontas não esticam.
func _nicho(r: Rect2) -> void:
	var ponta := r.size.y * 0.32
	var parte := ponta / (r.size.y * 240.0 / 56.0)
	Folhas.por(self, "luta", "nicho", Rect2(r.position, Vector2(ponta, r.size.y)), Color.WHITE, Rect2(0, 0, parte, 1))
	Folhas.por(self, "luta", "nicho", Rect2(r.position.x + ponta, r.position.y, r.size.x - 2.0 * ponta, r.size.y), Color.WHITE, Rect2(parte, 0, 1.0 - 2.0 * parte, 1))
	Folhas.por(self, "luta", "nicho", Rect2(r.end.x - ponta, r.position.y, ponta, r.size.y), Color.WHITE, Rect2(1.0 - parte, 0, parte, 1))


## `parte` = o nível; `rastro` = quanto ainda se vê do que acabou de sair. O líquido vai em tiras, para o alto ondular num lote só.
func _esfera(c: Vector2, qual: String, parte: float, rastro: float, luz: Color, cresce: float, aro: Color) -> void:
	var d := lado * cresce
	Folhas.no_meio(self, "luta", "orbe_vazio", c, d * 0.86)
	if rastro > parte + 0.005:
		_liquido(c, d, qual, rastro, Color(2.2, 1.9, 1.7, 0.75))
	_liquido(c, d, qual, parte, luz)
	Folhas.no_meio(self, "luta", "orbe_vidro", c, d * 0.84)
	Folhas.no_meio(self, "luta", "orbe_aro", c, d * 1.14, aro)


func _liquido(c: Vector2, d: float, qual: String, parte: float, luz: Color) -> void:
	var k := d * 0.83
	var canto := c - Vector2(k, k) / 2.0
	parte = clampf(parte, 0.0, 1.0)
	if parte <= 0.0:
		return
	for i in ONDAS:
		var alto := parte
		if parte < 0.97:
			alto += 0.012 * sin(_relogio * 2.4 + i * 0.34) + 0.008 * sin(_relogio * 3.7 - i * 0.6)
		alto = clampf(alto, 0.0, 1.0)
		var x := float(i) / ONDAS
		Folhas.por(self, "luta", "orbe_" + qual, Rect2(canto + Vector2(x, 1.0 - alto) * k, Vector2(k / ONDAS + 0.3, alto * k)), luz, Rect2(x, 1.0 - alto, 1.0 / ONDAS, alto))
		if parte < 0.97 and luz.a >= 1.0:  # a pele do líquido apanha a luz
			var fundo := sqrt(maxf(0.25 - pow(x + 0.5 / ONDAS - 0.5, 2), 0.0))
			if absf(alto - 0.5) < fundo:
				Folhas.por(self, "luta", "orbe_" + qual, Rect2(canto + Vector2(x, 1.0 - alto) * k, Vector2(k / ONDAS + 0.3, 2.5)), Color(2.4, 2.4, 2.4, 0.8), Rect2(x, 0.45, 1.0 / ONDAS, 0.03))
