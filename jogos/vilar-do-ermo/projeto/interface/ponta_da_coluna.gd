class_name PontaDaColuna
extends AlvoDeFora
## Para que lado está a coluna e a quantos metros. Some na luta com outros; na luta com ela
## aponta o mais próximo enquanto ele não entra na tela (no celular em pé eles se achegam de fora).

const VERMELHO := Color(1.0, 0.36, 0.24)
const LETRA := 27

var jornada: Jornada
## Só no ensaio da tela de carregamento: aponta sem haver coluna.
var ensaio := false
## Com o recado grande na tela ela espera: os dois ocupam o mesmo pedaço, e ela entra pulsando quando ele sai.
var faixa: FaixaDaColuna
var _m := 0
var _quantos := 0
## Cresce e encolhe por uns segundos depois do aviso: o olho vai a ela.
var _nova := 0.0


func _escutar() -> void:
	cor = VERMELHO
	tamanho = 28.0
	Eventos.coluna_saiu.connect(func(_p: String, _n: int) -> void: _nova = 14.0)
	Eventos.coluna_perto.connect(func(_n: int) -> void: _nova = 6.0)


## Mais larga que alta: em cima ficam os avisos.
func _centro() -> Vector2:
	var meio := get_viewport().get_camera_3d().unproject_position(frade.global_position + Vector3(0, 0.9, 0))
	return meio + _aonde * Vector2(0.42, 0.27) * minf(size.x, size.y)


func _alvo() -> Vector3:
	if ensaio:
		return frade.global_position + Vector3(200, 0, 0)
	if not is_instance_valid(jornada) or not jornada.coluna.marcha():
		return Vector3.INF
	if jornada.coluna.bando.fase == Bando.Fase.ACORDADO:
		var perto := Vector3.INF
		for c in jornada.coluna.bando.vivos:
			if perto == Vector3.INF or c.position.distance_to(frade.global_position) < perto.distance_to(frade.global_position):
				perto = c.position
		return perto
	return jornada.coluna.onde() if jornada.sem_luta >= 1.0 else Vector3.INF


func _process(delta: float) -> void:
	super(delta)
	if faixa and faixa.na_tela() and not ensaio:
		hide()
	var alvo := _alvo()
	if visible:
		_nova = maxf(_nova - delta, 0.0)
		tamanho = 28.0 + (9.0 * absf(sin(_nova * 4.5)) if _nova > 0.0 else 0.0)
	if is_instance_valid(jornada):
		_quantos = jornada.coluna.restam()
	if visible and alvo != Vector3.INF:
		_m = roundi(alvo.distance_to(frade.global_position))


func tinta() -> Color:
	return Color(1.0, 0.8, 0.7)


func escrito() -> String:
	return "%d armados: %d m" % [_quantos, _m]


## Para dentro da ponta.
func _onde_escreve(c: Vector2, t: Vector2) -> Vector2:
	return c - _aonde * (tamanho + t.y * 0.5 + absf(_aonde.x) * t.x * 0.5) - Vector2(t.x / 2.0, -t.y * 0.3)


func _draw() -> void:
	var c := _centro()
	_ponta(c)
	var fonte := get_theme_default_font()
	var texto := escrito()
	var t := fonte.get_string_size(texto, HORIZONTAL_ALIGNMENT_LEFT, -1, Estilo.corpo(LETRA))
	var o := _onde_escreve(c, t).clamp(Vector2(12, 40), size - Vector2(t.x + 12.0, 12))
	draw_string_outline(fonte, o, texto, HORIZONTAL_ALIGNMENT_LEFT, -1, Estilo.corpo(LETRA), 9, BORDA)
	draw_string(fonte, o, texto, HORIZONTAL_ALIGNMENT_LEFT, -1, Estilo.corpo(LETRA), tinta())
