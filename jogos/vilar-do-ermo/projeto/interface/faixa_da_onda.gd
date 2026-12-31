class_name FaixaDaOnda
extends Control
## A frase grande das Ondas, ao meio da tela: começa a onda, onda vencida, o chefe. Dois ferros abrem do centro e o nome assenta entre eles.
## Enquanto está à vista o `Hud` cala os outros textos grandes.

const DURA_S := 1.9
const ENTRA_S := 0.22
const SAI_S := 0.35
const LETRA := 60

var ensaio := false
var _texto := ""
var _sub := ""
var _cor := Estilo.TEXTO
## Almas que a onda rendeu; -1 = não diz.
var _almas := -1
var _t := DURA_S


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	hide()


func _ready() -> void:
	Eventos.ondas_onda.connect(func(n: int, de: int) -> void:
		if n > de:
			dizer("O chefe vem", "", Estilo.CALOR.lightened(0.2))
		else:
			dizer("Onda %d" % n, "Aguente %d segundos" % int(Dados.tabela("ondas")["onda_s"]) if n == 1 else "", Estilo.TEXTO))
	Eventos.ondas_onda_acabou.connect(func(n: int, almas: int, _o: Vector3) -> void: dizer("Onda %d vencida" % n, "", Estilo.DESTAQUE.lightened(0.35), almas))
	Eventos.ondas_venceu.connect(func(_o: Vector3, d: int, abriu: int) -> void: dizer("Degrau %d vencido" % d, "Os baús são seus" if abriu == 0 else ("Abriu o degrau %d" % (d + 1) if abriu == 1 else "Abriu %d degraus" % abriu), Estilo.OURO))
	Eventos.ondas_acabaram.connect(func(_c: String) -> void: _t = DURA_S)
	Eventos.partida_comecou.connect(func(_c: int, _m: int) -> void: _t = DURA_S)


func dizer(texto: String, sub: String, cor: Color, almas := -1) -> void:
	_texto = texto
	_sub = sub
	_cor = cor
	_almas = almas
	_t = 0.0


## O HUD chama mesmo escondida. Devolve se está à vista.
func passo(delta: float) -> bool:
	_t = minf(_t + delta, DURA_S)
	visible = ensaio or _t < DURA_S
	if visible:
		queue_redraw()
	return visible


func _draw() -> void:
	if ensaio:
		_texto = "Onda 0123456789 vencida O chefe vem Degrau vencido"
		_sub = "Aguente 0123456789 segundos Os baús são seus Abriu o degrau degraus"
		_almas = 0
	var abre := 1.0 if ensaio else ease(clampf(_t / ENTRA_S, 0.0, 1.0), 0.35)
	var a := 1.0 if ensaio else minf(abre, clampf((DURA_S - _t) / SAI_S, 0.0, 1.0))
	var fonte := Estilo.titulo()
	var letra := LETRA if fonte.get_string_size(_texto, HORIZONTAL_ALIGNMENT_LEFT, -1, LETRA).x < size.x - 40.0 else 46
	var meio := size.x / 2.0
	var larg := fonte.get_string_size(_texto, HORIZONTAL_ALIGNMENT_LEFT, -1, letra).x
	Folhas.no_meio(self, "luta", "halo", Vector2(meio, 46), maxf(larg * 1.7, 420.0), Color(0, 0, 0, 0.55 * a))
	# os ferros: do nome para fora, a abrir
	var ferro := minf(210.0, (size.x - larg) / 2.0 - 40.0) * abre
	if ferro > 24.0:
		for lado: float in [-1.0, 1.0]:
			var de := meio + lado * (larg / 2.0 + 22.0)
			Folhas.liso(self, "luta", Rect2(minf(de, de + lado * ferro), 48, ferro, 2.0), Color(_cor, 0.7 * a))
			Folhas.no_meio(self, "luta", "s_losango", Vector2(de + lado * ferro, 49), 16.0, Color(_cor, a))
			Folhas.no_meio(self, "luta", "s_losango", Vector2(de, 49), 11.0, Color(_cor, a))
	var cresce := 1.0 + 0.35 * (1.0 - abre)  # chega de perto e assenta
	draw_set_transform(Vector2(meio, 66), 0.0, Vector2.ONE * cresce)
	draw_string_outline(fonte, Vector2(-larg / 2.0, 0), _texto, HORIZONTAL_ALIGNMENT_LEFT, -1, letra, 11, Color(0.02, 0.02, 0.02, 0.92 * a))
	draw_string(fonte, Vector2(-larg / 2.0, 0), _texto, HORIZONTAL_ALIGNMENT_LEFT, -1, letra, Color(_cor, a))
	draw_set_transform(Vector2.ZERO)
	if _sub != "":
		draw_string_outline(Estilo.texto(), Vector2(0, 104), _sub, HORIZONTAL_ALIGNMENT_CENTER, size.x, 27, 8, Color(0.02, 0.02, 0.02, 0.9 * a))
		draw_string(Estilo.texto(), Vector2(0, 104), _sub, HORIZONTAL_ALIGNMENT_CENTER, size.x, 27, Color(Estilo.TEXTO, a))
	if _almas >= 0 and a > 0.5:
		TelaDasOndas.das_almas(self, _almas, Vector2(meio - 44.0, 112), 40)
