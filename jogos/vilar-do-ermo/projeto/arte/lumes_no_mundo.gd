class_name LumesNoMundo
extends RefCounted
## A luz que os efeitos deitam no chão, nas paredes e na gente. Não são luzes do motor: são quatro manchas que os sombreadores do mundo
## e da multidão somam por si (`lume` em `comum.gdshaderinc` e `multidao.gdshaderinc`), e não custam desenho nem passagem nenhuma.

const CABEM := 4
## Mais perto do que isto, duas fazem uma.
const JUNTA_M := 1.9

static var _apagado: Array[Vector4] = [Vector4.ZERO, Vector4.ZERO, Vector4.ZERO, Vector4.ZERO]

## [onde, raio, cor, força]
var _todos: Array[Array] = []
var _aceso := true


func limpar() -> void:
	_todos.clear()


func por(onde: Vector3, raio: float, cor: Color, forca: float) -> void:
	if forca <= 0.01:
		return
	for l in _todos:
		if float(l[3]) < 0.0:
			continue
		var c: Color = l[2]
		if (l[0] as Vector3).distance_squared_to(onde) < JUNTA_M * JUNTA_M and (c.r > c.b) == (cor.r > cor.b):
			var peso := forca / (float(l[3]) + forca)
			l[0] = (l[0] as Vector3).lerp(onde, peso)
			l[1] = maxf(l[1], raio)
			l[2] = c.lerp(cor, peso)
			l[3] = minf(maxf(l[3], forca) + minf(l[3], forca) * 0.25, 2.2)
			return
	_todos.append([onde, raio, cor, forca])


## O contrário: tira luz ao mundo em volta. É uma luz de força negativa, e por isso não põe folha nenhuma por cima da tela.
func escurecer(onde: Vector3, raio: float, quanto: float) -> void:
	if quanto > 0.01:
		_todos.append([onde, raio, Color(1.0, 0.96, 0.86), -quanto])


## Os quatro mais fortes vão para a placa.
func mandar(tintas: Array[ShaderMaterial]) -> void:
	if _todos.is_empty() and not _aceso:
		return
	_aceso = not _todos.is_empty()
	_todos.sort_custom(func(a: Array, b: Array) -> bool: return absf(a[3]) * float(a[1]) > absf(b[3]) * float(b[1]))
	var onde := _apagado.duplicate()
	var cor := _apagado.duplicate()
	for i in mini(_todos.size(), CABEM):
		var l := _todos[i]
		var o: Vector3 = l[0]
		var c: Color = l[2]
		onde[i] = Vector4(o.x, o.y, o.z, 1.0 / (float(l[1]) * float(l[1])))
		cor[i] = Vector4(c.r, c.g, c.b, 0.0) * float(l[3])
	for t in tintas:
		t.set_shader_parameter("lume", onde)
		t.set_shader_parameter("lume_cor", cor)
