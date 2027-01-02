class_name ArDoLugar
extends MeshInstance3D
## O ar numa malha só, um desenho: bruma rasteira, folhas ao vento, pó, feixes de sol, chamas e o clarão delas.
## Nada anda por aqui: quem mexe é o sombreador `ar`, pelo relógio. Fica por baixo dos avisos de golpe.
## `do_vale`: o que há em todo o lado e acompanha o Venâncio. `novo`: o de um lugar do campo. `das_portas`: as lanternas de um bloco de povoação.

enum Tipo { BRUMA, FOLHA, PO, FEIXE, CHAMA, CLARAO, BRUMA_SOLTA, FOGO, FAGULHA }

var _s := RandomNumberGenerator.new()
var _m := PedreiroMundo.Massa.new()


static func _vazio() -> ArDoLugar:
	var a := ArDoLugar.new()
	a.name = "Ar"
	a.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return a


static func do_vale() -> ArDoLugar:
	var a := _vazio()
	a._s.seed = 7
	for i in 34:
		var cor: Color = [Color(0.36, 0.2, 0.09), Color(0.4, 0.29, 0.14), Color(0.27, 0.16, 0.1)][i % 3]
		a._quadro(Tipo.FOLHA, a._no_ar(), Vector2(0.085, 0.045) * a._s.randf_range(0.8, 1.35), cor)
	for i in 34:
		a._quadro(Tipo.PO, a._no_ar(), Vector2.ONE * a._s.randf_range(0.018, 0.04), Color(1, 1, 1, 0.5))
	for i in 9:
		a._quadro(Tipo.BRUMA_SOLTA, a._no_ar(), Vector2(a._s.randf_range(3.4, 5.4), a._s.randf_range(2.6, 4.0)), Color(1, 1, 1, 0.5))
	a.mesh = a._m.malha()
	a.custom_aabb = AABB(Vector3(-200, -5, -500), Vector3(900, 20, 700))
	return a


static func novo(local: Dictionary, regiao: Regiao) -> ArDoLugar:
	var a := _vazio()
	a._montar(local, regiao)
	return a


static func das_portas(pecas: Array) -> ArDoLugar:
	var a := _vazio()
	for q: Dictionary in pecas:
		a._lumes(q)
	a.mesh = a._m.malha()
	return a


func _montar(local: Dictionary, regiao: Regiao) -> void:
	var c: Vector2 = local["c"]
	var ar: Dictionary = (local["regra"] as Dictionary).get("ar", {})
	_s.seed = String(local["id"]).hash()
	# a bruma deita-se à volta, junto dos muros; no meio, onde se luta, é quase nada
	var n := int(ar.get("bruma", 6))
	for i in n:
		var a := TAU * i / n + _s.randf_range(-0.2, 0.2)
		var longe := _s.randf_range(0.94, 1.44) * float(local["raio"])
		_quadro(Tipo.BRUMA, Vector3(c.x + cos(a) * longe, _s.randf_range(0.22, 0.5), c.y + sin(a) * longe), Vector2(_s.randf_range(3.6, 5.2), _s.randf_range(2.6, 3.8)), Color(1, 1, 1, 0.34))
	# feixes: caem ao comprido da luz, da esquerda do ecrã
	var sobe := Vector3(-0.53, 0.52, 0.67).normalized()
	var lado := Vector3(0.7071, 0, -0.7071)
	for f: Array in [[-3.4, -4.6, 0.8, 0.11], [-1.2, -3.0, 0.45, 0.085], [-5.6, -1.6, 1.1, 0.1], [2.2, -5.6, 0.6, 0.07]].slice(0, int(ar.get("feixes", 0))):
		var o := Vector3(c.x + f[0], 0.0, c.y + f[1])
		_feixe(o, o + sobe * 9.5, lado * float(f[2]), float(f[3]))
	for q: Dictionary in regiao.locais.pecas:
		if (q["c"] as Vector2).distance_to(c) < float(local["raio"]) + 4.0:
			_lumes(q)
	_da_sala(local.get("sala", {}))
	mesh = _m.malha()


## Uma sala de masmorra: os fogos dela (`TracoDaGaleria`) e a luz fria que desce do alto.
func _da_sala(sala: Dictionary) -> void:
	for f: Dictionary in sala.get("fogos", []):
		var pe: Vector3 = f["pe"]
		var meia: float = f["meia"]
		if float(f["clarao"]) > 0.0:
			_quadro(Tipo.CLARAO, pe + Vector3(0, 0.05, 0), Vector2.ONE * float(f["clarao"]), Color(1, 1, 1, 0.3))
		if meia < 0.06:  # vela e candeia
			_quadro(Tipo.CHAMA, pe + Vector3(0, float(f["alto"]) / 2.0, 0), Vector2(meia, float(f["alto"]) / 2.0), Color.WHITE)
		else:
			labareda(pe, meia, float(f["alto"]), int(f["fagulhas"]))
	for q: Array in sala.get("feixes", []):
		var o: Vector2 = q[0]
		var sorte := _s.randf()
		for v: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, -1), Vector2(1, 1), Vector2(-1, 1)]:
			_ponta(Tipo.FEIXE, Vector3(o.x, 0, o.y) + Vector3(-0.28, 1.0, -0.2) * 4.5 * (v.y + 1.0) + Claridade.lado_da_camera() * float(q[1]) * v.x, v, Color(0.62, 0.85, 1.15, float(q[2])), sorte)


## Fogo que se vê arder: três labaredas que se cruzam e as fagulhas que delas saem.
func labareda(pe: Vector3, meia: float, alto: float, fagulhas: int) -> void:
	var para_ca := Vector3(PedreiroMundo.VISTA.x, 0, PedreiroMundo.VISTA.z).normalized()
	for k in 2:
		var f := 1.0 - 0.24 * k
		_quadro(Tipo.FOGO, pe + Vector3(0, alto * 0.5 * f, 0) + para_ca * 0.07 * k + Claridade.lado_da_camera() * meia * 0.3 * k, Vector2(meia * 1.25 * f, alto * 0.5 * f), Color(1, 1, 1, clampf(meia * 2.5, 0.0, 1.0)))
	for i in fagulhas:
		_quadro(Tipo.FAGULHA, pe + Vector3(0, alto * 0.4, 0), Vector2.ONE * _s.randf_range(0.014, 0.026), Color(1, 1, clampf(alto * 0.45, 0.0, 1.0), 0.9))


## Chamas e clarões desta peça, se os tiver.
func _lumes(q: Dictionary) -> void:
	var chamas := CasarioNovo.velas_de(q)
	var meio := Vector3.ZERO
	for v in chamas:
		meio += v / chamas.size()
		_quadro(Tipo.CHAMA, v + Vector3(0, 0.055, 0), Vector2(0.036, 0.075), Color.WHITE)
	if not chamas.is_empty():
		_quadro(Tipo.CLARAO, Vector3(meio.x, 0.13, meio.z), Vector2.ONE * 1.15, Color(1, 1, 1, 0.3))
		_quadro(Tipo.CLARAO, meio, Vector2.ONE * 0.45, Color(1, 1, 1, 0.3))
	if q["oque"] == "fogueira":
		labareda(Vector3(q["c"].x, 0.1, q["c"].y), 0.5, 1.45, 9)
	var k := CasarioNovo.clarao_de(q)
	if k.w > 0.0:
		_quadro(Tipo.CLARAO, Vector3(k.x, 0.07, k.z), Vector2.ONE * k.w, Color(1, 1, 1, 0.42))


func _no_ar() -> Vector3:
	return Vector3(_s.randf(), _s.randf(), _s.randf()) * Vector3(26.0, 4.5, 26.0)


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
