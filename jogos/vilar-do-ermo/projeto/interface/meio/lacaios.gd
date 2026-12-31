class_name MeioDosLacaios
extends PecaDoMeio
## O meio do Necromante: uma caveira por lacaio de pé, e a apagada é lugar vago. Os de elite passam do limite e acendem mais uma.

## Caveiras a mais do que isto não se contam num relance: passa a número.
const ATE_CAVEIRAS := 9
const VAGA := Color(0.32, 0.31, 0.32)

var contas := 0
var total := 3


func _ready() -> void:
	total = int(Dados.tabela("regras")["limites"]["lacaios_vivos"])
	Eventos.contas_maximas.connect(_mudou.bind(true))
	Eventos.contas_mudaram.connect(_mudou.bind(false))
	Eventos.partida_comecou.connect(func(_v: int, _m: int) -> void: _mudou(0, false))


func _mudou(n: int, limite: bool) -> void:
	if limite:
		total = n
	else:
		contas = n
	queue_redraw()


func _draw() -> void:
	var c := size / 2.0
	var quantas := maxi(total, contas)
	if quantas > ATE_CAVEIRAS:
		Folhas.no_meio(self, Folhas.da_classe(), "conta", c - Vector2(50, 0), 32.0, Color.WHITE if contas > 0 else VAGA)
		numero("%d de %d" % [contas, total] if contas <= total else str(contas), c + Vector2(16, 9), 27)
		return
	var passo := minf(27.0, 168.0 / quantas)
	for i in quantas:
		Folhas.no_meio(self, Folhas.da_classe(), "conta", c + Vector2(passo * (i - (quantas - 1) / 2.0), 0), 32.0, Color.WHITE if i < contas else VAGA)
