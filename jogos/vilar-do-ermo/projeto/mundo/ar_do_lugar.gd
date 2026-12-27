class_name ArDoLugar
extends MeshInstance3D
## O ar de um lugar numa malha só, um desenho: bruma rasteira, folhas ao vento, pó, feixes de sol, chamas e o clarão das velas.
## Nada anda por aqui: quem mexe é o sombreador `ar`, pelo relógio. Fica por baixo dos avisos de golpe.

enum Tipo { BRUMA, FOLHA, PO, FEIXE, CHAMA, CLARAO }

var _s := RandomNumberGenerator.new()
var _m := PedreiroMundo.Massa.new()


static func novo(local: Dictionary, regiao: Regiao) -> ArDoLugar:
	var a := ArDoLugar.new()
	a.name = "Ar"
	a.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	a._montar(local, regiao)
	return a


func _montar(local: Dictionary, regiao: Regiao) -> void:
	var c: Vector2 = local["c"]
	_s.seed = String(local["id"]).hash()
	# a bruma deita-se à volta, junto dos muros; no meio, onde se luta, é quase nada
	for i in 11:
		var a := TAU * i / 11.0 + _s.randf_range(-0.2, 0.2)
		var longe := _s.randf_range(7.5, 11.5)
		_quadro(Tipo.BRUMA, Vector3(c.x + cos(a) * longe, _s.randf_range(0.22, 0.5), c.y + sin(a) * longe), Vector2(_s.randf_range(3.6, 5.2), _s.randf_range(2.6, 3.8)), Color(1, 1, 1, 0.34))
	_quadro(Tipo.BRUMA, Vector3(c.x, 0.2, c.y), Vector2(6.5, 6.5), Color(1, 1, 1, 0.12))
	for i in 26:
		var cor: Color = [Color(0.3, 0.17, 0.08), Color(0.36, 0.25, 0.12), Color(0.22, 0.13, 0.08)][i % 3]
		_quadro(Tipo.FOLHA, _no_ar(), Vector2(0.085, 0.045) * _s.randf_range(0.8, 1.35), Color(cor, 1.0))
	for i in 34:
		_quadro(Tipo.PO, _no_ar(), Vector2.ONE * _s.randf_range(0.018, 0.04), Color(1, 1, 1, 0.5))
	# feixes: caem ao comprido da luz, da esquerda do ecrã
	var sobe := Vector3(-0.53, 0.52, 0.67).normalized()
	var lado := Vector3(0.7071, 0, -0.7071)
	for f: Array in [[-3.4, -4.6, 0.8, 0.11], [-1.2, -3.0, 0.45, 0.085], [-5.6, -1.6, 1.1, 0.1], [2.2, -5.6, 0.6, 0.07]]:
		var o := Vector3(c.x + f[0], 0.0, c.y + f[1])
		_feixe(o, o + sobe * 9.5, lado * float(f[2]), float(f[3]))
	for q: Dictionary in regiao.locais.pecas:
		if (q["c"] as Vector2).distance_to(c) > float(local["raio"]) + 4.0:
			continue
		var chamas := CasarioNovo.velas_de(q)
		var meio := Vector3.ZERO
		for v in chamas:
			meio += v / chamas.size()
			_quadro(Tipo.CHAMA, v + Vector3(0, 0.055, 0), Vector2(0.036, 0.075), Color.WHITE)
		if not chamas.is_empty():
			_quadro(Tipo.CLARAO, Vector3(meio.x, 0.13, meio.z), Vector2.ONE * 1.15, Color(1, 1, 1, 0.3))
			_quadro(Tipo.CLARAO, Vector3(meio.x, meio.y, meio.z), Vector2.ONE * 0.45, Color(1, 1, 1, 0.3))
	mesh = _m.malha()
	custom_aabb = AABB(Vector3(c.x - 13, 0, c.y - 13), Vector3(26, 6, 26))


func _no_ar() -> Vector3:
	return Vector3(_s.randf(), _s.randf(), _s.randf()) * Vector3(24.0, 4.5, 24.0)


func _quadro(tipo: Tipo, onde: Vector3, meia: Vector2, cor: Color) -> void:
	var sorte := _s.randf()
	for v: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, -1), Vector2(1, 1), Vector2(-1, 1)]:
		_ponta(tipo, onde, v * meia, cor, sorte)


func _feixe(de: Vector3, ate: Vector3, lado: Vector3, forca: float) -> void:
	var sorte := _s.randf()
	for v: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, -1), Vector2(1, 1), Vector2(-1, 1)]:
		_ponta(Tipo.FEIXE, (de if v.y < 0.0 else ate) + lado * v.x * (1.0 if v.y < 0.0 else 0.75), v, Color(1, 1, 1, forca), sorte)


func _ponta(tipo: Tipo, onde: Vector3, uv: Vector2, cor: Color, sorte: float) -> void:
	_m.pontos.append(onde)
	_m.normais.append(Vector3.UP)
	_m.cores.append(cor)
	_m.uv.append(uv)
	_m.uv2.append(Vector2(tipo, sorte))
