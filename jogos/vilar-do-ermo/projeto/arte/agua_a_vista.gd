class_name AguaAVista
extends EfeitoDeSala
## A água da Cisterna, vista: as lâminas dos tanques, os regos que dizem para onde ela vai e a espuma à volta de quem lá anda, tudo na mesma
## malha repetida; as tábuas dos fundos, as rodas, e o lume dos braseiros. Só mostra o que `Masmorra.aguas()` diz.
## A lâmina do raso fica a 10 cm do chão: esconde os pés, e os avisos de golpe, que puxam 24 cm para a câmera, continuam por cima.

enum Peca { RASO, FUNDO, REGO, BEIRA, ESPUMA }

const CABEM := 150
const TABUAS := 72
const CHAMAS := 70
const TABUA := 1.5
const FERRUGEM := Color(0.4, 0.25, 0.17)

var _agua: MultiMeshInstance3D
var _tabuas: MultiMeshInstance3D
var _rodas: MultiMeshInstance3D
var _k := 0


func _init() -> void:
	super(CHAMAS)


func _ready() -> void:
	name = "AguaAVista"
	var lamina := PlaneMesh.new()
	lamina.size = Vector2.ONE
	_agua = _muitos(lamina, null, CABEM, true, true)
	_tabuas = _muitos(_malha_da_tabua(), Pedreiro.material("madeira"), TABUAS, false, false)
	_rodas = _muitos(_malha_da_roda(), Pedreiro.material("muro"), 8, false, false)
	_rodas.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	_acender_as_chamas()
	super()


## Uma tábua grossa ao alto, com a travessa: várias fazem a parede do fundo, e descem com a água. A origem é o chão.
static func _malha_da_tabua() -> Mesh:
	var p := Pedreiro.new(91)
	var escura := Color(0.27, 0.21, 0.155)
	for i in 3:
		var larg := TABUA / 3.0
		p.caixa("madeira", Transform3D(Basis.from_euler(Vector3(0, 0, p.sorte.randf_range(-0.01, 0.01))), Vector3((i - 1) * larg, 0.17, 0)), Vector3(larg - 0.025, 0.34 + p.sorte.randf_range(-0.02, 0.02), 0.07), p.variar(escura, 0.18))
	p.caixa("madeira", Transform3D(Basis.IDENTITY, Vector3(0, 0.25, 0.045)), Vector3(TABUA, 0.07, 0.04), escura * 1.25)
	return (p.obra("madeira") as SurfaceTool).commit()


## A roda de ferro ao alto, de frente para quem vem do sul, com uma pega mais clara: por ela se vê girar.
static func _malha_da_roda() -> Mesh:
	var p := Pedreiro.new(92)
	var n := 12
	for i in n:
		var a := TAU * (i + 0.5) / n
		p.caixa("muro", Transform3D(Basis(Vector3.BACK, a + PI / 2.0), Vector3(cos(a), sin(a), 0) * 0.36), Vector3(TAU * 0.38 / n + 0.02, 0.075, 0.085), p.variar(FERRUGEM, 0.1))
	for i in 3:
		p.caixa("muro", Transform3D(Basis(Vector3.BACK, PI * i / 3.0), Vector3.ZERO), Vector3(0.72, 0.05, 0.05), FERRUGEM * 0.8)
	p.tronco("muro", Vector3(0, 0, -0.1), Vector3(0, 0, 0.1), 0.1, 0.085, FERRUGEM * 1.15, 8)
	p.tronco("muro", Vector3(0, 0.36, 0.02), Vector3(0, 0.36, 0.2), 0.05, 0.045, Color(0.72, 0.6, 0.45), 6)
	return (p.obra("muro") as SurfaceTool).commit()


func _tem_tinta() -> bool:
	if _agua.material_override == null and masmorra and masmorra.luta is Jornada and (masmorra.luta as Jornada).blocos:
		_agua.material_override = (masmorra.luta as Jornada).blocos.tinta_da_agua()
	return _agua.material_override != null


# --- o ensaio ---

func ensaiar(onde: Vector3) -> void:
	super(onde)
	_k = 0
	if _tem_tinta():
		_lamina(Rect2(onde.x - 1.0, onde.z - 1.0, 2.0, 2.0), 0.1, Color(0.6, 0.5, 0.5, Peca.RASO), Color.WHITE)
	_agua.multimesh.visible_instance_count = _k
	for no: MultiMeshInstance3D in [_tabuas, _rodas]:
		no.multimesh.set_instance_transform(0, Transform3D(Basis.IDENTITY, onde + Vector3(0, 0.5, 0)))
		no.multimesh.visible_instance_count = 1
	_chama(onde, Vector2(1, 1.4), 0.0)
	_fogo.multimesh.visible_instance_count = _n
	show()


# --- a cada quadro ---

func _process(_delta: float) -> void:
	if ensaio:
		return
	var quais := masmorra.aguas() if masmorra else ([] as Array[AguaDaMasmorra])
	visible = not quais.is_empty() and _tem_tinta()
	_lumes.clear()
	if not visible:
		return
	_k = 0
	_n = 0
	var tabuas := 0
	var rodas := 0
	for a in quais:
		for i in a.tanques.size():
			tabuas = _um_tanque(a, i, tabuas)
		for p in a.pares:
			_os_regos(a, p)
		for q in a.rodas:
			if rodas < _rodas.multimesh.instance_count:
				_rodas.multimesh.set_instance_transform(rodas, Transform3D(Basis(Vector3.UP, float(q["giro"])) * Basis(Vector3.BACK, float(q["volta"]) * TAU), Regiao.em3(q["c"]) + Vector3(0, 0.74, 0.02)))
				rodas += 1
		for l in a.lumes:
			_um_braseiro(l)
		for v in a.vapores:
			for k in 7:
				_fumo((v["c"] as Vector3) + Vector3(0.9 * sin(k * 2.4), 0.1, 0.8 * cos(k * 1.9)), float(v["t"]) * 0.9, k * 0.21, 0.8 * (1.0 - float(v["t"]) / AguaDaMasmorra.VAPOR_S))
	_quem_la_anda(quais)
	_agua.multimesh.visible_instance_count = _k
	_tabuas.multimesh.visible_instance_count = tabuas
	_rodas.multimesh.visible_instance_count = rodas
	_fogo.multimesh.visible_instance_count = _n


func _lamina(caixa: Rect2, alto: float, dados: Color, cor: Color, giro := 0.0) -> void:
	if _k >= CABEM:
		return
	_agua.multimesh.set_instance_transform(_k, Transform3D(Basis(Vector3.UP, giro) * Basis.from_scale(Vector3(caixa.size.x, 1.0, caixa.size.y)), Vector3(caixa.get_center().x, alto, caixa.get_center().y)))
	_agua.multimesh.set_instance_custom_data(_k, dados)
	_agua.multimesh.set_instance_color(_k, cor)
	_k += 1


func _um_tanque(a: AguaDaMasmorra, i: int, tabuas: int) -> int:
	var q := a.tanques[i]
	var caixa: Rect2 = q["caixa"]
	var nivel := float(q["nivel"])
	var entra := ((q["entrada"] as Vector2) - caixa.position) / caixa.size
	var vai_encher := a.pares.any(func(p: Dictionary) -> bool: return p["como"] == AguaDaMasmorra.Roda.AVISA and p["leva"][p["para"]] == i)
	if q["fundo"]:
		if nivel > 0.01:
			_lamina(caixa, 0.02 + (float(a.r["fundo_alto_m"]) - 0.02) * nivel, Color(nivel, entra.x, entra.y, Peca.FUNDO), Color(0, 0, 0, 1))
			var n := ceili(caixa.size.x / TABUA)
			for lado: float in [caixa.position.y + 0.02, caixa.end.y - 0.02]:
				for k in n:
					if tabuas < TABUAS:
						_tabuas.multimesh.set_instance_transform(tabuas, Transform3D(Basis.from_scale(Vector3(caixa.size.x / n / TABUA, 1, 1)), Vector3(caixa.position.x + (k + 0.5) * caixa.size.x / n, -0.36 * (1.0 - nivel), lado)))
						tabuas += 1
		return tabuas
	if nivel > 0.01:
		_lamina(caixa, maxf(float(a.r["alto_m"]) * minf(nivel * 1.6, 1.0), 0.03), Color(nivel, entra.x, entra.y, Peca.RASO), Color(0, 0, 0, 1))
	if vai_encher:
		_lamina(caixa, 0.06, Color(0, 0, 0, Peca.BEIRA), Color.WHITE)
	return tabuas


## Da roda a cada um dos seus dois tanques: o que vai encher a seguir leva setas a andar, e acende de ponta a ponta no aviso.
func _os_regos(a: AguaDaMasmorra, p: Dictionary) -> void:
	var seguinte := int(p["para"]) if p["como"] in [AguaDaMasmorra.Roda.AVISA, AguaDaMasmorra.Roda.MUDA] else (0 if float(p["foi"]) > 0.5 else 1)
	for k: int in p["rodas"]:
		for lado in 2:
			var qual: int = p["leva"][lado]
			var de: Vector2 = a.rodas[k]["c"]
			var ate := a.na_beira(qual, de)
			var d := ate - de
			if d.length() < 0.45 or p["uma_vez"] and lado != seguinte:  # a que só vai não precisa de dizer de onde vem
				continue
			de += d.normalized() * 0.3
			var aceso := 0.0
			if lado == seguinte:
				aceso = clampf(float(p["t"]) / float(p["aviso_s"]), 0.02, 1.0) if p["como"] == AguaDaMasmorra.Roda.AVISA else (1.0 if p["como"] == AguaDaMasmorra.Roda.MUDA else 0.0)
			var vivo := 1.0 if lado == seguinte and p["como"] != AguaDaMasmorra.Roda.GIRADA else 0.0
			var meio := de.lerp(ate, 0.5)
			var comp := de.distance_to(ate)
			_lamina(Rect2(meio - Vector2(0.17, comp / 2.0), Vector2(0.34, comp)), 0.025, Color(0, 0, 0, Peca.REGO), Color(aceso, vivo, 0, 1), atan2(d.x, d.y))


## A chama encolhe com a água por cima, e o que ela larga é vapor; apagado, fica um fio de fumo.
func _um_braseiro(l: Dictionary) -> void:
	var agora := Time.get_ticks_msec() * 0.001
	var c: Vector3 = l["c"]
	var arde := float(l["arde"])
	if arde > 0.0:
		for k in 5:
			_chama(c + Vector3(0.15 * (k - 2), 0.2, 0.1 * (k % 2) - 0.05), Vector2(0.5, 0.85 + 0.2 * (k % 2)) * lerpf(0.45, 1.15, arde), k * 2.1 + c.x, lerpf(0.5, 1.0, arde))
		_lumes.append([c + Vector3(0, 0.6, 0), 5.0, PancadasAVista.LUZ[0.0], lerpf(0.35, 1.1, arde) * ElementosAVista.treme(agora, c.x)])
	if l["chia"]:
		for k in 6:
			_fumo(c + Vector3(0.3 * sin(k * 2.4), 0.1, 0.25 * cos(k * 1.9)), agora * 1.4, k * 0.37 + c.x, 0.85)
	elif l["fumega"]:
		_fumo(c + Vector3(0, 0.2, 0), agora * 0.6, c.x, 0.35)


## Espuma à volta das pernas de quem está dentro de um raso: é por ela que se lê quem a água apanhou.
func _quem_la_anda(quais: Array[AguaDaMasmorra]) -> void:
	var luta := masmorra.luta
	var gente: Array[Lutador] = []
	gente.append_array(luta.camponeses)
	gente.append_array(luta.lacaios)
	gente.append(luta.frade)
	# muitos anéis juntos eram um tapete: de uns doze para cima ficam mais finos, e sem a onda que sai
	var dentro := gente.filter(func(g: Lutador) -> bool: return is_instance_valid(g) and g.vivo() and quais.any(func(a: AguaDaMasmorra) -> bool: return a.molha(g.position))).size()
	var cheio := smoothstep(8.0, 20.0, float(dentro))
	for g in gente:
		if not is_instance_valid(g) or not g.vivo():
			continue
		for a in quais:
			if a.molha(g.position):
				var larga := 1.15 if g == luta.frade else (2.1 if g is Campones and (g as Campones).exposto() else 1.0)  # quem atolou revolve a água toda
				_lamina(Rect2(Vector2(g.position.x, g.position.z) - Vector2.ONE * larga / 2.0, Vector2.ONE * larga), float(a.r["alto_m"]) + 0.006, Color(0, 0, 0, Peca.ESPUMA), Color(0, 0.0 if g == luta.frade else cheio, fposmod(g.get_instance_id() * 0.37, 1.0), 1))
				break
