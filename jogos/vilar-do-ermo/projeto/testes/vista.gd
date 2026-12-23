extends Node3D
## Vista de cima para as fotos de conferência: um lugar de cada tipo, ou o vale. Só para o robô.

var regiao: Regiao
var _chao := Node3D.new()
var _camera := Camera3D.new()


func _ready() -> void:
	add_child(_chao)
	_camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	_camera.far = 400.0
	add_child(_camera)
	_camera.make_current()


## `tipo` de mundo.json, ou "vale". `corrompido` = quantos quarteirões já caíram (-1 = o lugar todo).
func mostrar(tipo: String, corrompido: int, giro: float) -> void:
	remove_child(_chao)
	_chao.free()
	_chao = Node3D.new()
	add_child(_chao)
	regiao = Regiao.criar() if tipo == "vale" else Regiao.de_tipo(tipo, 1348)
	var mancha := Corrupcao.new(regiao)
	var ceu := Ceu.new()
	_chao.add_child(ceu)
	ceu.ar.fog_enabled = false
	ceu.sol.directional_shadow_max_distance = 260.0
	var l := regiao.lugares[0]
	var caixa := l.retangulo().grow(8.0)
	if tipo != "vale":
		if corrompido < 0:
			mancha.tomar_lugar(l, true)
		for i in corrompido:
			mancha.tomar_quarteirao(l, i, true)
	else:
		caixa = Rect2(0, -regiao.tamanho.y, regiao.tamanho.x, regiao.tamanho.y)
	var blocos := Blocos.new(regiao, mancha)
	_chao.add_child(blocos)
	blocos.preparar_caixa(caixa)
	var c := caixa.get_center()
	var tela := get_viewport().get_visible_rect().size
	_camera.basis = Basis.from_euler(Vector3(deg_to_rad(-90.0 if giro == 0.0 else -52.0), deg_to_rad(giro), 0))
	_camera.position = Vector3(c.x, 0, c.y) + _camera.basis.z * 180.0
	_camera.size = maxf(caixa.size.y, caixa.size.x * tela.y / tela.x) * (1.0 if giro == 0.0 else 1.12)
