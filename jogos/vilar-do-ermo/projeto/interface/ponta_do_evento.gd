class_name PontaDoEvento
extends AlvoDeFora
## Para que lado está o evento de agora, quanto falta e a quantos metros. Só com sossego, e só com ele fora da zona.

const COR_DELE := Color(0.33, 0.95, 0.72)
const LETRA := 27

var jornada: Jornada
## Só no ensaio da tela de carregamento: aponta sem haver evento.
var ensaio := false
var _texto := ""
## Cresce e encolhe por uns segundos depois do aviso: o olho vai a ela.
var _nova := 0.0


func _escutar() -> void:
	cor = COR_DELE
	tamanho = 28.0
	Eventos.evento_avisou.connect(func(_i: String) -> void: _nova = 8.0)


## Mais larga que alta: em cima ficam os avisos.
func _centro() -> Vector2:
	var meio := get_viewport().get_camera_3d().unproject_position(frade.global_position + Vector3(0, 0.9, 0))
	return meio + _aonde * Vector2(0.42, 0.27) * minf(size.x, size.y)


func _alvo() -> Vector3:
	if ensaio:
		_texto = "A Maré dos mortos em 0123456789: m"
		return frade.global_position + Vector3(-200, 0, 60)
	if not is_instance_valid(jornada) or jornada.regente.agora == null or jornada.sem_luta < 1.0:
		return Vector3.INF
	var ev := jornada.regente.agora
	if ev.dentro(frade.global_position):
		return Vector3.INF
	_texto = TextosDosEventos.na_beira(ev, ceili(ev.distancia(frade.global_position)))
	return ev.centro()


func _process(delta: float) -> void:
	super(delta)
	if visible:
		_nova = maxf(_nova - delta, 0.0)
		tamanho = 28.0 + (9.0 * absf(sin(_nova * 4.5)) if _nova > 0.0 else 0.0)


## Um evento é uma zona: aponta-se, mesmo com o meio dela à vista.
func _achar(alvo: Vector3) -> bool:
	return super(alvo) or alvo != Vector3.INF and _aonde != Vector2.ZERO


func escrito() -> String:
	return _texto


## O nome é comprido: fica por cima ou por baixo da ponta, para não tapar o Venâncio.
func _onde_escreve(c: Vector2, t: Vector2) -> Vector2:
	return Vector2(c.x - t.x * (0.5 - 0.3 * _aonde.x), c.y - tamanho - 10.0 if _aonde.y < 0.0 else c.y + tamanho + t.y)


func _draw() -> void:
	var c := _centro()
	_ponta(c)
	var fonte := get_theme_default_font()
	var texto := escrito()
	var t := fonte.get_string_size(texto, HORIZONTAL_ALIGNMENT_LEFT, -1, Estilo.corpo(LETRA))
	var o := _onde_escreve(c, t).clamp(Vector2(12, 40), size - Vector2(t.x + 12.0, 12))
	draw_string_outline(fonte, o, texto, HORIZONTAL_ALIGNMENT_LEFT, -1, Estilo.corpo(LETRA), 8, BORDA)
	draw_string(fonte, o, texto, HORIZONTAL_ALIGNMENT_LEFT, -1, Estilo.corpo(LETRA), COR_DELE.lightened(0.55))
