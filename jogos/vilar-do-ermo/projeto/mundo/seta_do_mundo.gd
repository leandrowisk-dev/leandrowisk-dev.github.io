class_name SetaDoMundo
extends SetaDoCaminho
## A mesma seta do chão, mas por um caminho de verdade até o destino marcado no mapa.

const REFAZ_S := 1.0

var frade: Node3D
var terreno: TerrenoMundo
var destino := Vector3.INF
var _caminho := PackedVector3Array()
var _refaz := 0.0


func marcar(onde: Vector3) -> void:
	destino = onde
	_refaz = 0.0


func _process(delta: float) -> void:
	_relogio += delta
	_refaz -= delta
	if destino != Vector3.INF and _refaz <= 0.0:
		_refaz = REFAZ_S
		_caminho = terreno.caminho(frade.position, destino)
	_forca = move_toward(_forca, 0.0 if destino == Vector3.INF else 1.0, delta * 3.0)
	visible = _forca > 0.01
	if destino != Vector3.INF:
		var d := _proximo() - frade.position
		d.y = 0.0
		if d.length() > 0.3:
			position = frade.position + d.normalized() * (1.6 + 0.12 * sin(_relogio * 5.0)) + Vector3(0, 0.06, 0)
			rotation.y = lerp_angle(rotation.y, atan2(d.x, d.z), 1.0 - exp(-10.0 * delta))
	_material.albedo_color = Color(0.98, 0.86, 0.55, _forca * (0.62 + 0.25 * sin(_relogio * 5.0)))


## Um ponto do caminho uns 5 m adiante.
func _proximo() -> Vector3:
	for i in range(_mais_perto(), _caminho.size()):
		if _caminho[i].distance_to(frade.position) > 5.0:
			return _caminho[i]
	return destino


func _mais_perto() -> int:
	var melhor := 0
	for i in _caminho.size():
		if _caminho[i].distance_squared_to(frade.position) < _caminho[melhor].distance_squared_to(frade.position):
			melhor = i
	return melhor
