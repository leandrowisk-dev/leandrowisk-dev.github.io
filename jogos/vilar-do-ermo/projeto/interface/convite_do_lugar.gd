class_name ConviteDoLugar
extends AlvoDeFora
## Há um lugar por fazer aqui perto, fora da vista: um disco com o sinal do mapa e os metros, na beira da tela.
## Só com sossego, e só até o prêmio sair pela primeira vez.

const LETRA := 24
## O que o herói e quem anda com ele ocupam na tela, à volta do peito dele.
const DELE := Rect2(-190, -130, 380, 230)

var jornada: Jornada
## Só no ensaio da tela de carregamento.
var ensaio := false
var _qual: Atividade
var _m := 0


func _escutar() -> void:
	tamanho = 17.0


func _alvo() -> Vector3:
	if ensaio:
		_qual = jornada.atividades.todas[0]
		return frade.global_position + Vector3(200, 0, 0)
	_qual = null
	if not is_instance_valid(jornada) or not jornada.comecou or jornada.sem_luta < 2.0 or jornada.conquista_aqui() != null or not jornada.despojos.no_chao.is_empty():  # primeiro o que caiu: os nomes ficavam um por cima do outro
		return Vector3.INF
	var a := jornada.atividades.convidando(float(Dados.tabela("locais")["uso"]["convite_m"]))
	if a == null or a.id in jornada.usados:
		return Vector3.INF
	_qual = a
	return a.ponto("usar")


func _process(delta: float) -> void:
	super(delta)
	if visible and not ensaio:
		_m = roundi(_qual.distancia())


## Numa elipse larga, longe das barras; do lado dos botões da luta, para antes deles.
func _centro() -> Vector2:
	var c := size * Vector2(0.5, 0.52) + _aonde * size * Vector2(0.33, 0.3)
	if size.x > size.y:
		if c.y > size.y * 0.36:
			c.x = minf(c.x, size.x * 0.61) if lado_livre > 0.0 else maxf(c.x, size.x * 0.39)
	else:
		c.y = minf(c.y, size.y * 0.62)
	return c


## O nome e os metros só onde não tapam o herói; nem quando já estão no canto, por ser para lá que ele vai. O disco e a seta ficam sempre.
func escreve(onde: Rect2) -> bool:
	if ensaio:
		return true
	if jornada.destino == _qual.id:
		return false
	var heroi := get_viewport().get_camera_3d().unproject_position(frade.global_position + Vector3(0, 0.9, 0))
	return not onde.intersects(Rect2(heroi + DELE.position, DELE.size))


func _draw() -> void:
	if _qual == null:
		return
	var c := _centro()
	_ponta(c + _aonde * 40.0)
	Folhas.no_meio(self, "luta", "redondo", c, 66.0)
	draw_set_transform(c, 0.0, Vector2.ONE * 1.9)
	FolhaDoMapa.sinal(self, _qual.local["tipo"], Vector2.ZERO, Estilo.TEXTO)
	draw_set_transform(Vector2.ZERO)
	var fonte := get_theme_default_font()
	var texto := "%s: %d m" % [_qual.local["nome"], _m]
	var larg := fonte.get_string_size(texto, HORIZONTAL_ALIGNMENT_LEFT, -1, Estilo.corpo(LETRA)).x
	var baixo := size.x > size.y and c.y > size.y * 0.36
	var de := size.x * 0.36 if baixo and lado_livre < 0.0 else 12.0
	var ate := size.x * 0.64 if baixo and lado_livre > 0.0 else size.x - 12.0
	var o := Vector2(clampf(c.x - larg / 2.0, de, ate - larg), c.y + (58.0 if _aonde.y < 0.5 else -40.0))
	if not escreve(Rect2(o - Vector2(0, 26), Vector2(larg, 34))):
		return
	draw_string_outline(fonte, o, texto, HORIZONTAL_ALIGNMENT_LEFT, -1, Estilo.corpo(LETRA), 8, BORDA)
	draw_string(fonte, o, texto, HORIZONTAL_ALIGNMENT_LEFT, -1, Estilo.corpo(LETRA), Color(1.0, 0.92, 0.74))
