class_name PontaDoEvento
extends PontaDaColuna
## Para que lado está o evento de agora, quanto falta e a quantos metros. Só com sossego, e só com ele fora da zona.

const COR_DELE := Color(0.33, 0.95, 0.72)

var _texto := ""


func _escutar() -> void:
	cor = COR_DELE
	tamanho = 24.0
	Eventos.evento_avisou.connect(func(_i: String) -> void: _nova = 8.0)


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


## Um evento é uma zona: aponta-se, mesmo com o meio dela à vista.
func _achar(alvo: Vector3) -> bool:
	return super(alvo) or alvo != Vector3.INF and _aonde != Vector2.ZERO


func escrito() -> String:
	return _texto


func tinta() -> Color:
	return COR_DELE.lightened(0.55)


## O nome é comprido: fica por cima ou por baixo da ponta, para não tapar o Venâncio.
func _onde_escreve(c: Vector2, t: Vector2) -> Vector2:
	return Vector2(c.x - t.x * (0.5 - 0.3 * _aonde.x), c.y - tamanho - 10.0 if _aonde.y < 0.0 else c.y + tamanho + t.y)
