class_name Casario
extends RefCounted
## Desenha cada peça do mundo: `fazer(pedreiro, peça)` chama a função com o nome de `peça.oque`.
## Aqui ficam casas, igrejas, muros e coisas de rua; o que é do campo está em `CasarioDoCampo`.

const GRANITO := Color(0.47, 0.455, 0.43)
const GRANITO_ESCURO := Color(0.35, 0.345, 0.345)
const CAL := Color(0.66, 0.635, 0.58)
const OCRE := Color(0.56, 0.44, 0.29)
const MADEIRA := Color(0.27, 0.21, 0.165)
const COLMO := Color(0.37, 0.315, 0.225)
const TELHA := Color(0.5, 0.29, 0.205)
const LOUSA := Color(0.43, 0.46, 0.52)
const JANELA := Color(1.0, 0.64, 0.3)

var _luz_por_tipo: Dictionary = {}


func _init() -> void:
	var t: Dictionary = Dados.tabela("mundo")["tipos_de_lugar"]
	for k: String in t:
		_luz_por_tipo[k] = float(t[k]["aspecto"]["luz"])


func fazer(p: PedreiroMundo, q: Dictionary) -> void:
	p.sorte.seed = int(q["semente"])
	p.quem = int(q.get("quem", 0))
	var c: Vector2 = q["c"]
	var t := Transform3D(Basis(Vector3.UP, float(q["giro"])), Vector3(c.x, 0, c.y))
	call("_" + String(q["oque"]), p, q, t)
	p.quem = 0


static func _em(t: Transform3D, x: float, y: float, z: float, giro := 0.0) -> Transform3D:
	return t * Transform3D(Basis(Vector3.UP, giro), Vector3(x, y, z))


## A frente desta peça aparece para a câmera?
static func _a_vista(n: Vector3) -> bool:
	return n.x + n.z > 0.1


## Placa em pé de frente (z local), de um canto ao outro.
func _placa(p: PedreiroMundo, mat: String, t: Transform3D, de: Vector2, ate: Vector2, z: float, cor: Color) -> void:
	p.face(mat, t * Vector3(de.x, de.y, z), t * Vector3(ate.x, de.y, z), t * Vector3(ate.x, ate.y, z), t * Vector3(de.x, ate.y, z), t.basis.z.normalized(), cor)


# --- casas ---

func _casa(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	var meia: Vector2 = q["meia"]
	var alto: float = q["alto"]
	var andares: int = q["andares"]
	var tipo: String = q["parede"]
	var porta: float = q["porta"]
	var mat: String = {"granito": "muro", "cal": "cal", "ocre": "cal", "cantaria": "cantaria"}[tipo]
	var cor: Color = p.variar({"granito": Color(0.44, 0.41, 0.365), "cal": CAL, "ocre": OCRE, "cantaria": GRANITO}[tipo], 0.09)
	var terreo := alto if andares == 1 else alto * (0.52 if andares == 2 else 0.38)
	# andar de cima: em certas casas avança sobre a rua, em tabique com barrotes
	var tabique := andares > 1 and tipo != "cantaria" and p.sorte.randf() < 0.38
	var avanca := 0.34 if tabique else 0.0
	if tabique:
		p.paredes(mat, t, meia, terreo, cor)
		var cima := _em(t, 0, terreo, avanca / 2.0)
		var z := meia.y + avanca / 2.0
		p.paredes("cal", cima, Vector2(meia.x, z), alto - terreo, p.variar(CAL * 0.9 if mat == "cal" else Color(0.5, 0.43, 0.33), 0.06), 0.86)
		p.caixa("madeira", _em(t, 0, terreo, meia.y + avanca - 0.02), Vector3(meia.x * 2.0 + 0.06, 0.2, 0.16), MADEIRA)
		for i in 5:
			p.caixa("madeira", _em(t, (i - 2) * meia.x * 0.44, terreo - 0.13, meia.y + 0.14), Vector3(0.12, 0.14, 0.4), MADEIRA * 0.8)
		for s: float in [-1.0, 1.0]:
			_risco(p, cima, Vector3(s * (meia.x - 0.08), 0, z + 0.02), Vector3(s * (meia.x - 0.08), alto - terreo, z + 0.02), 0.09)
			_risco(p, cima, Vector3(s * (meia.x - 0.1), 0.05, z + 0.02), Vector3(s * meia.x * 0.45, alto - terreo - 0.05, z + 0.02), 0.07)
	else:
		p.paredes(mat, t, meia, alto, cor)
	if mat == "cal":  # barra de pedra no pé e cunhais de granito
		p.paredes("muro", t, meia + Vector2.ONE * 0.03, 0.55, GRANITO_ESCURO)
		for s: Array in [[-1, 1], [1, 1], [1, -1]]:
			p.paredes("cantaria", _em(t, float(s[0]) * (meia.x - 0.16), 0, float(s[1]) * (meia.y - 0.16)), Vector2(0.2, 0.2), terreo if tabique else alto, GRANITO, 0.8)
	_telhado(p, _em(t, 0, 0, avanca / 2.0), Vector2(meia.x, meia.y + avanca / 2.0), alto, q["telhado"], CAL * 0.85 if tabique else cor, "cal" if tabique else mat)
	if andares == 3:
		p.caixa("cantaria", _em(t, 0, alto - 0.12, meia.y + avanca + 0.06), Vector3(meia.x * 2.0, 0.16, 0.16), GRANITO)
	_porta(p, t, porta, meia.y, tipo)
	_janelas(p, q, t, terreo, avanca)
	if andares == 2 and not tabique and p.sorte.randf() < 0.4:
		_varanda(p, t, meia, terreo)
	if q["telhado"] == "telha" and p.sorte.randf() < 0.45:
		var x := p.sorte.randf_range(-0.6, 0.6) * meia.x
		p.paredes("cal", _em(t, x, alto, -meia.y * 0.35), Vector2(0.32, 0.26), meia.y * 0.75 + 0.7, CAL * 0.8, 0.8)
		p.caixa("telha", _em(t, x, alto + meia.y * 0.75 + 0.78, -meia.y * 0.35), Vector3(0.8, 0.14, 0.66), TELHA * 0.8)


## Janelas só nas faces que a câmera vê, sem tapar a porta.
func _janelas(p: PedreiroMundo, q: Dictionary, t: Transform3D, terreo: float, avanca: float) -> void:
	var meia: Vector2 = q["meia"]
	var alto: float = q["alto"]
	var andares: int = q["andares"]
	var luz: float = _luz_por_tipo.get(q.get("lugar", ""), 0.65)
	for lado in 4:
		var b := Basis(Vector3.UP, lado * PI / 2.0)
		if not _a_vista(t.basis * b.z):
			continue
		var larg := meia.x if lado % 2 == 0 else meia.y
		var funda := meia.y if lado % 2 == 0 else meia.x
		var frente := lado == 0
		var colunas := maxi(floori(larg * 2.0 / 2.1), 1)
		for andar in andares:
			var y := 1.45 if andar == 0 else terreo + (alto - terreo) * ((andar - 0.5) / maxf(andares - 1.0, 1.0)) + 0.05
			for i in colunas:
				var x := (i - (colunas - 1) / 2.0) * larg * 2.0 / colunas
				if andar == 0 and frente and absf(x - float(q["porta"])) < 1.05 or p.sorte.randf() < (0.35 if andar == 0 or not frente else 0.1):
					continue
				var fora := avanca if frente and andar > 0 else 0.0
				_janela(p, t * Transform3D(b, b * Vector3(x, y, funda + fora + 0.03)), 0.5 if andar == 0 else 0.6, p.sorte.randf() < luz, q["parede"])


## Tira fina de madeira numa parede de frente.
func _risco(p: PedreiroMundo, t: Transform3D, a: Vector3, b: Vector3, meia: float) -> void:
	var lado := (b - a).normalized().cross(Vector3.BACK) * meia
	p.face("madeira", t * (a - lado), t * (a + lado), t * (b + lado), t * (b - lado), t.basis.z.normalized(), MADEIRA)


func _porta(p: PedreiroMundo, t: Transform3D, x: float, z: float, tipo: String) -> void:
	if not _a_vista(t.basis.z):
		return
	var pedra := GRANITO_ESCURO * 1.1 if tipo == "granito" else GRANITO * 1.05
	_placa(p, "madeira", t, Vector2(x - 0.5, 0), Vector2(x + 0.5, 2.0), z + 0.05, p.variar(MADEIRA * 0.95, 0.2))
	p.caixa("cantaria", _em(t, x, 2.12, z + 0.06), Vector3(1.5, 0.26, 0.18), pedra)
	for s: float in [-0.62, 0.62]:
		_placa(p, "cantaria", t, Vector2(x + s - 0.13, 0), Vector2(x + s + 0.13, 2.0), z + 0.07, pedra)
	p.caixa("cantaria", _em(t, x, 0.06, z + 0.3), Vector3(1.4, 0.13, 0.55), GRANITO)


func _janela(p: PedreiroMundo, t: Transform3D, tam: float, acesa: bool, tipo: String) -> void:
	var h := Vector2(tam / 2.0, tam * 0.62)
	var e := Vector2(0.11, 0.11)
	_placa(p, "madeira" if tipo == "granito" else "cantaria", t, -h - e, h + e, 0.0, MADEIRA * 1.2 if tipo == "granito" else GRANITO * 0.95)
	if not acesa:
		_placa(p, "madeira", t, -h, h, 0.02, MADEIRA * 0.7)
		return
	_vidro(p, t, h, 0.02, JANELA * p.sorte.randf_range(0.6, 0.95))
	_placa(p, "madeira", t, Vector2(-0.03, -h.y), Vector2(0.03, h.y), 0.04, MADEIRA * 0.8)
	_placa(p, "madeira", t, Vector2(-h.x, -0.03), Vector2(h.x, 0.03), 0.04, MADEIRA * 0.8)


## Vidro com candeia por trás: o desigual da luz é do sombreador `casario`.
func _vidro(p: PedreiroMundo, t: Transform3D, h: Vector2, z: float, cor: Color) -> void:
	for i in 2:  # os dois sorteios que `face` gastava: sem eles a vila inteira mudava de cara
		p.sorte.randf()
	p.quadro("vidro", [t * Vector3(-h.x, -h.y, z), t * Vector3(h.x, -h.y, z), t * Vector3(h.x, h.y, z), t * Vector3(-h.x, h.y, z)],
		[Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)], t.basis.z.normalized(), [cor])


func _varanda(p: PedreiroMundo, t: Transform3D, meia: Vector2, y: float) -> void:
	if not _a_vista(t.basis.z):
		return
	var l := meia.x * 0.9
	p.caixa("madeira", _em(t, 0, y, meia.y + 0.42), Vector3(l * 2.0, 0.12, 0.84), MADEIRA * 1.1)
	p.caixa("madeira", _em(t, 0, y + 0.8, meia.y + 0.8), Vector3(l * 2.0, 0.08, 0.08), MADEIRA * 1.25)
	for i in 5:
		p.caixa("madeira", _em(t, (i - 2) * l * 0.49, y + 0.4, meia.y + 0.8), Vector3(0.08, 0.76, 0.06), MADEIRA)
	for s: float in [-1.0, 1.0]:
		p.caixa("madeira", _em(t, s * (l - 0.1), y / 2.0, meia.y + 0.76), Vector3(0.13, y, 0.13), MADEIRA * 0.9)


## Duas águas com empena. Colmo é alto, grosso e arredondado; telha é baixa e com beiral.
func _telhado(p: PedreiroMundo, t: Transform3D, meia: Vector2, alto: float, tipo: String, parede: Color, mat: String) -> void:
	var colmo := tipo == "colmo"
	var sobe: float = {"colmo": 0.96, "telha": 0.56, "lousa": 0.8}[tipo] * meia.y
	var beira: float = {"colmo": 0.42, "telha": 0.38, "lousa": 0.22}[tipo]
	var textura: String = {"colmo": "palha", "telha": "telha", "lousa": "lousa"}[tipo]
	var cor := p.variar({"colmo": COLMO, "telha": TELHA, "lousa": LOUSA}[tipo], 0.1)
	var grosso := 0.24 if colmo else 0.1
	var l := meia.x + (0.3 if colmo else 0.1)
	var cume := alto + sobe
	var topo := cume + grosso
	var h := Vector3(0, grosso + 0.02, 0)
	var testa := "palha" if colmo else "madeira"
	for s: float in [-1.0, 1.0]:
		p.quadro(mat, [t * Vector3(s * meia.x, alto, meia.y), t * Vector3(s * meia.x, alto, -meia.y), t * Vector3(s * meia.x, cume, 0), t * Vector3(s * meia.x, cume, 0)],
			[Vector2(0, 1), Vector2(meia.y, 1), Vector2(meia.y / 2.0, 0), Vector2(meia.y / 2.0, 0)], (t.basis * Vector3(s, 0, 0)).normalized(), [parede])
		var na := (t.basis * Vector3(0, meia.y, sobe * s)).normalized()
		var y := alto - sobe / meia.y * beira + grosso
		var z := (meia.y + beira) * s
		var a := t * Vector3(-l, y, z)
		var b := t * Vector3(l, y, z)
		if colmo:  # barriga da palha: a água dobra no meio
			var c := t * Vector3(l, lerpf(y, topo, 0.6) + 0.13, z * 0.4)
			var d := t * Vector3(-l, lerpf(y, topo, 0.6) + 0.13, z * 0.4)
			p.face(textura, a, b, c, d, na, cor * 0.94)
			p.face(textura, d, c, t * Vector3(l - 0.12, topo, 0), t * Vector3(-l + 0.12, topo, 0), na, cor * 1.05)
		else:
			p.face(textura, a, b, t * Vector3(l, topo, 0), t * Vector3(-l, topo, 0), na, cor)
		p.face(testa, a - h, b - h, b, a, (t.basis * Vector3(0, 0, s)).normalized(), cor * 0.62 if colmo else MADEIRA)
		for k: float in [-1.0, 1.0]:  # a grossura do telhado vista de lado
			var q1 := t * Vector3(k * l, y, z)
			var q2 := t * Vector3(k * l, topo, 0)
			p.face(testa, q1 - h, q2 - h, q2, q1, (t.basis * Vector3(k, 0, 0)).normalized(), cor * 0.7 if colmo else MADEIRA * 0.9)
	if colmo:
		p.caixa("palha", _em(t, 0, topo + 0.03, 0), Vector3(l * 2.0 - 0.2, 0.16, 0.42), cor * 0.72)
	else:
		p.caixa(textura, _em(t, 0, topo + 0.02, 0), Vector3(l * 2.0, 0.12, 0.26), cor * 0.85)


# --- igreja, torre, muralha ---

func _capela(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	var m: Vector2 = q["meia"]
	var h: float = q["alto"]
	var cor := p.variar(CAL * 0.92, 0.04)
	var deitada := _em(t, 0, 0, 0, PI / 2.0)
	p.paredes("cal", t, m, h, cor)
	p.paredes("muro", t, m + Vector2.ONE * 0.04, 0.6, GRANITO_ESCURO)
	for s: Array in [[-1, 1], [1, 1], [1, -1]]:
		p.paredes("cantaria", _em(t, float(s[0]) * (m.x - 0.18), 0, float(s[1]) * (m.y - 0.18)), Vector2(0.24, 0.24), h, GRANITO, 0.8)
	_telhado(p, deitada, Vector2(m.y, m.x), h, "telha", cor, "cal")
	_porta(p, t, 0.0, m.y, "cal")
	_oculo(p, _em(t, 0, h + 0.35, m.y + 0.05), 0.42)
	for i in 2:
		_janela(p, _em(deitada, (i - 0.5) * m.y, 2.6, m.x + 0.03), 0.42, true, "cal")
	# campanário de espadana, com o sino
	var topo := h + m.x * 0.56
	var z := m.y - 0.25
	for s: float in [-1.0, 1.0]:
		p.caixa("cantaria", _em(t, s * 0.52, topo + 0.75, z), Vector3(0.3, 1.6, 0.5), GRANITO)
	p.caixa("cantaria", _em(t, 0, topo + 1.65, z), Vector3(1.5, 0.28, 0.56), GRANITO * 1.05)
	_sino(p, _em(t, 0, topo + 1.4, z), 0.3)
	_cruz(p, _em(t, 0, topo + 1.8, z), 0.9)


func _igreja(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	var m: Vector2 = q["meia"]
	var h: float = q["alto"]
	var cor := p.variar(GRANITO * 1.04, 0.04)
	var nave := Vector2(m.x * 0.74, m.y)
	p.paredes("cantaria", t, nave, h, cor)
	_telhado(p, _em(t, 0, 0, 0, PI / 2.0), Vector2(m.y, nave.x), h, "telha", cor, "cantaria")
	# naves laterais, mais baixas, com contrafortes
	var vao := (m.y * 2.0 - 3.4) / 3.0
	for s: float in [-1.0, 1.0]:
		p.paredes("cantaria", _em(t, s * (nave.x + m.x) / 2.0, 0, -0.6), Vector2((m.x - nave.x) / 2.0, m.y - 1.0), h * 0.55, cor * 0.95)
		p.face("telha", t * Vector3(s * (m.x + 0.2), h * 0.55, m.y - 1.5), t * Vector3(s * (m.x + 0.2), h * 0.55, -m.y + 0.3), t * Vector3(s * nave.x, h * 0.78, -m.y + 0.3), t * Vector3(s * nave.x, h * 0.78, m.y - 1.5),
			(t.basis * Vector3(s * 0.4, 0.9, 0)).normalized(), TELHA * 0.92)
		for i in 4:
			p.paredes("cantaria", _em(t, s * (m.x + 0.05), 0, -m.y + 1.2 + i * vao), Vector2(0.26, 0.3), h * 0.5, cor * 0.9)
			if i < 3 and _a_vista(t.basis.x * s):
				_janela(p, _em(t, s * (m.x + 0.03), h * 0.33, -m.y + 1.2 + (i + 0.5) * vao, s * PI / 2.0), 0.44, true, "cal")
	if _a_vista(t.basis.z):  # portal fundo e rosácea acesa
		for k in 3:
			var r := 1.5 - k * 0.27
			p.caixa("cantaria", _em(t, 0, r + 0.55, m.y + 0.12 + 0.02 * k), Vector3(r * 2.0, r * 2.0 + 1.1, 0.2 + k * 0.02), cor * (1.05 - k * 0.2))
		_placa(p, "madeira", t, Vector2(-0.8, 0), Vector2(0.8, 2.4), m.y + 0.32, MADEIRA * 0.9)
		_oculo(p, _em(t, 0, h * 0.72, m.y + 0.06), 0.95)
	# torre sineira
	var torre := h * 1.75
	var tt := _em(t, -m.x + 0.9, 0, m.y - 1.6)
	p.paredes("cantaria", tt, Vector2(1.55, 1.55), torre, cor * 0.98)
	for k in 2:
		p.caixa("cantaria", _em(tt, 0, torre * (0.5 + 0.28 * k), 0), Vector3(3.3, 0.22, 3.3), cor * 1.1)
	var pico := tt * Vector3(0, torre + 2.6, 0)
	for g in 4:
		var f := _em(tt, 0, torre, 0, g * PI / 2.0)
		p.quadro("telha", [f * Vector3(-1.75, 0, 1.75), f * Vector3(1.75, 0, 1.75), pico, pico], [Vector2(0, 1.4), Vector2(1.4, 1.4), Vector2(0.7, 0), Vector2(0.7, 0)], (f.basis * Vector3(0, 0.55, 0.83)).normalized(), [TELHA * 0.85])
		if _a_vista(f.basis.z):
			_placa(p, "madeira", f, Vector2(-0.55, -2.25), Vector2(0.55, -0.55), 1.57, Color(0.05, 0.05, 0.06))
			_sino(p, _em(f, 0, -0.9, 1.63), 0.34)
	_cruz(p, _em(tt, 0, torre + 2.5, 0), 1.0)


func _oculo(p: PedreiroMundo, t: Transform3D, r: float) -> void:
	if not _a_vista(t.basis.z):
		return
	for k in 2:
		var raio := r * (1.3 - 0.3 * k)
		for i in 8:
			var a := Vector2.from_angle(i * TAU / 8.0) * raio
			var b := Vector2.from_angle((i + 1) * TAU / 8.0) * raio
			var o := t * Vector3(0, 0, 0.03 * k)
			p.quadro("cantaria" if k == 0 else "rosacea", [o, t * Vector3(a.x, a.y, 0.03 * k), t * Vector3(b.x, b.y, 0.03 * k), o],
				[Vector2.ZERO, a / raio, b / raio, Vector2.ZERO], t.basis.z, [GRANITO if k == 0 else JANELA * 0.8])


func _sino(p: PedreiroMundo, t: Transform3D, r: float) -> void:
	p.tronco("madeira", t * Vector3(0, -r * 2.0, 0), t * Vector3(0, -r * 0.5, 0), r, r * 0.62, Color(0.4, 0.33, 0.18), 7)
	p.tronco("madeira", t * Vector3(0, -r * 0.5, 0), t.origin, r * 0.62, 0.05, Color(0.42, 0.35, 0.2), 7)


func _cruz(p: PedreiroMundo, t: Transform3D, h: float) -> void:
	p.caixa("cantaria", _em(t, 0, h / 2.0, 0), Vector3(0.17, h, 0.17), GRANITO)
	p.caixa("cantaria", _em(t, 0, h * 0.66, 0), Vector3(h * 0.72, 0.17, 0.17), GRANITO * 1.04)


## Torre de menagem: a casa forte da vila murada.
func _menagem(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	var m: Vector2 = q["meia"]
	var h: float = q["alto"]
	p.paredes("cantaria", t, m, h, GRANITO * 0.97)
	p.caixa("cantaria", _em(t, 0, h * 0.42, 0), Vector3(m.x * 2.0 + 0.16, 0.2, m.y * 2.0 + 0.16), GRANITO * 1.08)
	_ameias(p, t, m + Vector2.ONE * 0.18, h)
	for g in 4:
		var f := _em(t, 0, 0, 0, g * PI / 2.0)
		if _a_vista(f.basis.z):
			for k in 2:
				_janela(p, _em(f, -0.9 + 1.8 * k, h * (0.6 + 0.16 * k), m.y + 0.03), 0.42, true, "cantaria")
	_porta(p, t, 0.0, m.y, "cantaria")


func _ameias(p: PedreiroMundo, t: Transform3D, m: Vector2, h: float) -> void:
	p.caixa("cantaria", _em(t, 0, h + 0.1, 0), Vector3(m.x * 2.0, 0.3, m.y * 2.0), GRANITO * 0.85)
	for g in 4:
		var larg := m.x if g % 2 == 0 else m.y
		var funda := m.y if g % 2 == 0 else m.x
		var n := maxi(roundi(larg * 2.0 / 1.3), 2)
		for i in n:
			p.caixa("cantaria", _em(_em(t, 0, 0, 0, g * PI / 2.0), (i + 0.5) * larg * 2.0 / n - larg, h + 0.6, funda - 0.18), Vector3(0.68, 0.8, 0.36), GRANITO)


func _torre(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	p.paredes("cantaria", t, q["meia"], q["alto"], GRANITO * 0.94)
	_ameias(p, t, (q["meia"] as Vector2) + Vector2.ONE * 0.12, q["alto"])


func _muralha(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	var m: Vector2 = q["meia"]
	var h: float = q["alto"]
	p.paredes("cantaria", t, m, h, p.variar(GRANITO * 0.9, 0.04))
	p.caixa("cantaria", _em(t, 0, h + 0.05, 0), Vector3(m.x * 2.0, 0.22, m.y * 2.0 + 0.1), GRANITO * 0.8)
	var n := roundi(m.x * 2.0 / 1.4)
	for i in n:
		p.caixa("cantaria", _em(t, (i + 0.5) * m.x * 2.0 / n - m.x, h + 0.5, m.y - 0.17), Vector3(0.74, 0.8, 0.32), GRANITO)


## Porta de muralha ou de bairro: dois pés e a verga, com passagem livre.
func _arco(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	var l: float = (q["meia"] as Vector2).x
	var g: float = maxf((q["meia"] as Vector2).y, 0.5)
	var h: float = q["alto"]
	var vao := minf(3.0, h - 1.4)
	for s: float in [-1.0, 1.0]:
		p.caixa("cantaria", _em(t, s * (l + 0.2), h / 2.0, 0), Vector3(0.5, h, g * 2.0), GRANITO)
		p.caixa("cantaria", _em(t, s * l * 0.72, vao + 0.42, 0), Vector3(l * 0.5, 0.5, g * 1.9), GRANITO * 0.95)
	p.caixa("cantaria", _em(t, 0, (h + vao + 0.65) / 2.0, 0), Vector3(l * 2.0, h - vao - 0.65, g * 2.0), GRANITO * 0.98)
	if h > 5.0:
		_ameias(p, t, Vector2(l + 0.4, g), h)


func _muro_baixo(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	var m: Vector2 = q["meia"]
	var h: float = q["alto"]
	var n := maxi(roundi(m.x * 2.0 / 1.6), 1)
	for i in n:
		var alto := h * p.sorte.randf_range(0.86, 1.06)
		p.caixa("muro", _em(t, (i + 0.5) * m.x * 2.0 / n - m.x, alto / 2.0, p.sorte.randf_range(-0.05, 0.05), p.sorte.randf_range(-0.04, 0.04)),
			Vector3(m.x * 2.0 / n + 0.06, alto, m.y * 2.0), p.variar(GRANITO * 0.92, 0.1))


func _muro_alto(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	var m: Vector2 = q["meia"]
	var h: float = q["alto"]
	p.paredes("muro", t, m, h, p.variar(GRANITO * 0.93, 0.06))
	p.caixa("telha", _em(t, 0, h + 0.06, 0), Vector3(m.x * 2.0, 0.16, m.y * 2.0 + 0.28), TELHA * 0.8)


# --- coisas de rua ---

## Cruzeiro de quarteirão: é o que vira marco quando o quarteirão cai.
func _marco(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	p.caixa("cantaria", _em(t, 0, 0.12, 0), Vector3(1.0, 0.24, 1.0), GRANITO * 0.9)
	p.caixa("cantaria", _em(t, 0, 0.36, 0), Vector3(0.66, 0.24, 0.66), GRANITO)
	p.tronco("cantaria", t * Vector3(0, 0.45, 0), t * Vector3(0, 1.5, 0), 0.15, 0.12, GRANITO * 1.08, 6)
	p.caixa("cantaria", _em(t, 0, 1.55, 0), Vector3(0.36, 0.14, 0.36), GRANITO * 1.1)
	_cruz(p, _em(t, 0, 1.55, 0), float(q["alto"]) - 1.5)


func _sineta(p: PedreiroMundo, _q: Dictionary, t: Transform3D) -> void:
	for s: float in [-1.0, 1.0]:
		p.caixa("madeira", _em(t, s * 0.42, 1.25, 0), Vector3(0.14, 2.5, 0.14), MADEIRA * 1.1)
		p.face("telha", t * Vector3(-0.72, 2.56, 0.5 * s), t * Vector3(0.72, 2.56, 0.5 * s), t * Vector3(0.72, 2.95, 0), t * Vector3(-0.72, 2.95, 0), (t.basis * Vector3(0, 0.8, 0.6 * s)).normalized(), TELHA * 0.8)
	p.caixa("madeira", _em(t, 0, 2.5, 0), Vector3(1.2, 0.14, 0.18), MADEIRA * 1.2)
	_sino(p, _em(t, 0, 2.42, 0), 0.26)


## Um ferro de arado pendurado entre dois paus: quem bate nele chama a vizinhança.
func _ferro_da_eira(p: PedreiroMundo, _q: Dictionary, t: Transform3D) -> void:
	for s: float in [-0.75, 0.75]:
		p.tronco("madeira", t * Vector3(s, 0, 0), t * Vector3(s * 0.9, 2.3, 0), 0.1, 0.08, MADEIRA * 1.3, 6)
	p.tronco("madeira", t * Vector3(-0.95, 2.25, 0), t * Vector3(0.95, 2.25, 0), 0.08, 0.08, MADEIRA * 1.4, 6)
	p.tronco("palha", t * Vector3(0, 2.22, 0), t * Vector3(0, 1.75, 0), 0.03, 0.03, COLMO * 1.3, 4)
	p.caixa("cantaria", _em(t, 0, 1.3, 0, 0.35), Vector3(0.56, 0.95, 0.1), Color(0.5, 0.52, 0.56))
	p.caixa("cantaria", _em(t, 0, 0.82, 0, 0.35), Vector3(0.24, 0.3, 0.1), Color(0.42, 0.44, 0.48))


## Lanterna no chão, ao pé de quem guarda a ponte.
func _lanterna(p: PedreiroMundo, _q: Dictionary, t: Transform3D) -> void:
	p.caixa("madeira", _em(t, 0, 0.05, 0), Vector3(0.3, 0.1, 0.3), MADEIRA)
	for g in 4:
		_vidro(p, _em(t, 0, 0.26, 0, g * PI / 2.0), Vector2(0.1, 0.15), 0.1, JANELA * 1.05)
	for i in 2:
		p.sorte.randf()
	p.caixa("madeira", _em(t, 0, 0.46, 0), Vector3(0.32, 0.09, 0.32), MADEIRA * 0.8)


func _pegada(p: PedreiroMundo, _q: Dictionary, t: Transform3D) -> void:
	p.face("terra", t * Vector3(-0.09, 0.035, 0.17), t * Vector3(0.09, 0.035, 0.17), t * Vector3(0.09, 0.035, -0.17), t * Vector3(-0.09, 0.035, -0.17), Vector3.UP, Color(0.09, 0.075, 0.06))


func _pelourinho(p: PedreiroMundo, _q: Dictionary, t: Transform3D) -> void:
	for k in 3:
		p.caixa("cantaria", _em(t, 0, 0.1 + 0.2 * k, 0), Vector3(1.9 - 0.5 * k, 0.2, 1.9 - 0.5 * k), GRANITO * (0.9 + 0.06 * k))
	p.tronco("cantaria", t * Vector3(0, 0.6, 0), t * Vector3(0, 2.7, 0), 0.19, 0.16, GRANITO * 1.08, 8)
	p.caixa("cantaria", _em(t, 0, 2.8, 0), Vector3(0.5, 0.3, 0.5), GRANITO * 1.1)
	p.caixa("madeira", _em(t, 0, 3.0, 0, 0.4), Vector3(1.1, 0.07, 0.07), Color(0.16, 0.16, 0.17))
	p.tronco("cantaria", t * Vector3(0, 2.95, 0), t * Vector3(0, 3.4, 0), 0.16, 0.02, GRANITO, 6)


func _banca(p: PedreiroMundo, _q: Dictionary, t: Transform3D) -> void:
	var pano: Color = [Color(0.42, 0.2, 0.16), Color(0.42, 0.36, 0.24), Color(0.27, 0.29, 0.33), Color(0.38, 0.29, 0.16)][p.sorte.randi() % 4]
	for x: float in [-1.15, 1.15]:
		p.caixa("madeira", _em(t, x, 1.05, -0.65), Vector3(0.09, 2.1, 0.09), MADEIRA)
		p.caixa("madeira", _em(t, x, 0.9, 0.7), Vector3(0.09, 1.8, 0.09), MADEIRA)
	for i in 4:  # riscas do toldo
		var x0 := -1.3 + i * 0.65
		p.face("pano", t * Vector3(x0, 1.75, 0.95), t * Vector3(x0 + 0.65, 1.75, 0.95), t * Vector3(x0 + 0.65, 2.15, -0.85), t * Vector3(x0, 2.15, -0.85), (t.basis * Vector3(0, 1, 0.2)).normalized(), pano if i % 2 else pano.lerp(CAL, 0.55) * 0.8)
	p.caixa("madeira", _em(t, 0, 0.78, 0.1), Vector3(2.2, 0.1, 0.95), MADEIRA * 1.35)
	for i in 4:
		p.caixa("palha", _em(t, -0.8 + i * 0.52, 0.94, 0.1, p.sorte.randf_range(-0.3, 0.3)), Vector3(0.36, 0.22, 0.42), [Color(0.45, 0.24, 0.12), Color(0.4, 0.36, 0.2), Color(0.3, 0.33, 0.2)][p.sorte.randi() % 3])


func _poco(p: PedreiroMundo, _q: Dictionary, t: Transform3D) -> void:
	p.tronco("muro", t.origin, t * Vector3(0, 0.8, 0), 0.78, 0.74, GRANITO, 10)
	p.tronco("terra", t * Vector3(0, 0.79, 0), t * Vector3(0, 0.81, 0), 0.74, 0.5, GRANITO_ESCURO, 10, Color(0.05, 0.06, 0.07))
	for s: float in [-1.0, 1.0]:
		p.caixa("madeira", _em(t, s * 0.72, 1.0, 0), Vector3(0.12, 2.0, 0.12), MADEIRA)
	p.tronco("madeira", t * Vector3(-0.8, 1.85, 0), t * Vector3(0.8, 1.85, 0), 0.08, 0.08, MADEIRA * 1.2, 6)


func _barril(p: PedreiroMundo, _q: Dictionary, t: Transform3D) -> void:
	var cor := p.variar(MADEIRA * 1.15, 0.12)
	p.tronco("madeira", t.origin, t * Vector3(0, 0.4, 0), 0.25, 0.31, cor, 9)
	p.tronco("madeira", t * Vector3(0, 0.4, 0), t * Vector3(0, 0.8, 0), 0.31, 0.25, cor, 9, cor * 0.7)


func _cesto(p: PedreiroMundo, _q: Dictionary, t: Transform3D) -> void:
	for k in 2:
		var o := t * Vector3(-0.16 + 0.4 * k, 0, 0.1 * k)
		p.tronco("palha", o, o + Vector3(0, 0.36, 0), 0.17, 0.24, COLMO * 1.15, 8, [Color(0.42, 0.22, 0.1), Color(0.3, 0.3, 0.16)][k])


func _caixote(p: PedreiroMundo, _q: Dictionary, t: Transform3D) -> void:
	p.caixa("madeira", _em(t, 0, 0.3, 0, 0.1), Vector3(0.66, 0.6, 0.6), p.variar(MADEIRA * 1.35, 0.1))
	p.caixa("madeira", _em(t, 0.05, 0.8, 0, -0.35), Vector3(0.5, 0.42, 0.46), p.variar(MADEIRA * 1.2, 0.1))


func _lenha(p: PedreiroMundo, _q: Dictionary, t: Transform3D) -> void:
	for fila in 3:
		for i in 4 - fila:
			var y := 0.11 + fila * 0.19
			var z := (i - (3 - fila) / 2.0) * 0.22
			p.tronco("madeira", t * Vector3(-0.42, y, z), t * Vector3(0.42, y, z), 0.11, 0.105, p.variar(Color(0.33, 0.25, 0.18), 0.15), 6, Color(0.55, 0.43, 0.3))


func _meda(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	var tam: float = (q["meia"] as Vector2).x * 0.95
	p.tronco("palha", t.origin, t * (Vector3(0, 0.75, 0) * tam), 0.9 * tam, 1.0 * tam, COLMO * 1.15, 11)
	p.tronco("palha", t * (Vector3(0, 0.75, 0) * tam), t * (Vector3(0, 1.75, 0) * tam), 1.0 * tam, 0.08, COLMO * 1.28, 11)
	p.tronco("madeira", t * (Vector3(0, 1.6, 0) * tam), t * (Vector3(0, 2.05, 0) * tam), 0.04, 0.03, MADEIRA, 4)


## Espigueiro: celeiro de ripas sobre pés de pedra.
func _espigueiro(p: PedreiroMundo, _q: Dictionary, t: Transform3D) -> void:
	for x: float in [-1.9, 0.0, 1.9]:
		for z: float in [-0.45, 0.45]:
			p.caixa("cantaria", _em(t, x, 0.4, z), Vector3(0.26, 0.8, 0.26), GRANITO)
	p.caixa("cantaria", _em(t, 0, 0.9, 0), Vector3(4.8, 0.14, 1.3), GRANITO * 1.05)
	p.paredes("madeira", _em(t, 0, 0.92, 0), Vector2(2.3, 0.5), 1.15, MADEIRA * 1.45, 0.85)
	for s: float in [-1.0, 1.0]:
		p.face("telha", t * Vector3(-2.6, 2.0, 0.8 * s), t * Vector3(2.6, 2.0, 0.8 * s), t * Vector3(2.6, 2.55, 0), t * Vector3(-2.6, 2.55, 0), (t.basis * Vector3(0, 0.82, 0.56 * s)).normalized(), TELHA * 0.88)
		_cruz(p, _em(t, s * 2.4, 2.45, 0), 0.5)


func _carro(p: PedreiroMundo, _q: Dictionary, t: Transform3D) -> void:
	p.caixa("madeira", _em(t, 0, 0.72, 0), Vector3(2.2, 0.12, 1.2), MADEIRA * 1.25)
	for z: float in [-0.62, 0.62]:
		p.caixa("madeira", _em(t, 0, 0.98, z), Vector3(2.2, 0.4, 0.06), MADEIRA * 1.1)
		var o := t * Vector3(-0.1, 0.55, z * 1.2)
		p.tronco("madeira", o, o + t.basis.z * 0.1 * signf(z), 0.55, 0.55, MADEIRA * 0.8, 12, MADEIRA * 1.15)
	p.tronco("madeira", t * Vector3(1.0, 0.7, 0), t * Vector3(2.7, 0.25, 0), 0.07, 0.05, MADEIRA, 5)
	p.tronco("palha", t * Vector3(-0.9, 1.05, 0), t * Vector3(0.9, 1.05, 0), 0.5, 0.42, COLMO * 1.2, 8, COLMO)


## Só chão: quem pinta é o `Chao`.
func _eira(_p: PedreiroMundo, _q: Dictionary, _t: Transform3D) -> void:
	pass


## Obstáculo sem desenho próprio (pé de arco, por exemplo).
func _nada(_p: PedreiroMundo, _q: Dictionary, _t: Transform3D) -> void:
	pass


## Couves e estacas nos quintais.
func _horta(p: PedreiroMundo, q: Dictionary, t: Transform3D) -> void:
	var m: Vector2 = q["meia"]
	for x in floori(m.x * 2.0 / 0.95):
		for z in floori(m.y * 2.0 / 1.15):
			if p.sorte.randf() < 0.25:
				continue
			var o := t * Vector3(-m.x + 0.5 + x * 0.95, 0.17, -m.y + 0.6 + z * 1.15)
			var u := Vector3.RIGHT.rotated(Vector3.UP, p.sorte.randf_range(0, TAU)) * 0.3
			var cor := p.variar(Color(0.33, 0.42, 0.27), 0.15)
			p.recorte(o, u, Vector3(0, 0.2, 0) + u.cross(Vector3.UP) * 0.3, 0, cor, Vector3.UP)
			p.recorte(o, u.rotated(Vector3.UP, 1.7), Vector3(0, 0.2, 0) - u * 0.3, 0, cor * 0.85, Vector3.UP)
	for i in 5:
		var x := -m.x + i * m.x / 2.0
		p.tronco("madeira", t * Vector3(x, 0, m.y), t * Vector3(x, 0.75, m.y), 0.045, 0.035, MADEIRA, 4)
	p.tronco("madeira", t * Vector3(-m.x, 0.55, m.y), t * Vector3(m.x, 0.5, m.y), 0.035, 0.03, MADEIRA * 1.1, 4)
