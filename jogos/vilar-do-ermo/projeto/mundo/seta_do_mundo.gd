class_name SetaDoMundo
extends SetaDoCaminho
## Mostra o caminho de verdade até onde a jornada aponta. Some com inimigo por perto.

const REFAZ_S := 1.0
const VISTA := 9.0

var jornada: Jornada
var _destino := Vector3.INF
var _caminho := PackedVector3Array()
var _refaz := 0.0


func _process(delta: float) -> void:
	_relogio += delta
	_refaz -= delta
	if not is_instance_valid(jornada):
		return
	var frade := jornada.frade
	if _refaz <= 0.0:
		_refaz = REFAZ_S
		_destino = Vector3.INF if jornada.acabou() or jornada.inimigo_perto(VISTA) else jornada.proximo_destino()
		if _destino != Vector3.INF:
			_caminho = (jornada.terreno as TerrenoMundo).caminho(frade.position, _destino)
	var aponta := _destino != Vector3.INF and _destino.distance_to(frade.position) > 2.5
	_forca = move_toward(_forca, 1.0 if aponta else 0.0, delta * 3.0)
	visible = _forca > 0.01
	if aponta:
		var d := _proximo() - frade.position
		d.y = 0.0
		if d.length() > 0.3:
			position = frade.position + d.normalized() * (1.6 + 0.12 * sin(_relogio * 5.0)) + Vector3(0, 0.06, 0)
			rotation.y = lerp_angle(rotation.y, atan2(d.x, d.z), 1.0 - exp(-10.0 * delta))
	_material.albedo_color = Color(0.98, 0.86, 0.55, _forca * (0.62 + 0.25 * sin(_relogio * 5.0)))


## Um ponto do caminho uns 5 m adiante.
func _proximo() -> Vector3:
	var de := jornada.frade.position
	var perto := 0
	for i in _caminho.size():
		if _caminho[i].distance_squared_to(de) < _caminho[perto].distance_squared_to(de):
			perto = i
	for i in range(perto, _caminho.size()):
		if _caminho[i].distance_to(de) > 5.0:
			return _caminho[i]
	return _destino
