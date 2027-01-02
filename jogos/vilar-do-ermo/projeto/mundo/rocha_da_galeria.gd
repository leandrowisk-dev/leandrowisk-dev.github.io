class_name RochaDaGaleria
extends RefCounted
## A rocha em que a galeria foi cavada, bloco a bloco: paredes de pé e, por cima delas, a serra, que escurece para longe.
## Do lado da câmera é baixa, para nunca tapar quem está na sala. Cada ponto sai sempre igual: os blocos batem uns com os outros.

const COR := Color(0.36, 0.365, 0.37)
## Até onde se procura chão à volta de um ponto.
const LONGE := 7


static func fazer(p: PedreiroMundo, g: Galeria, bloco: Vector2i) -> void:
	var alta := float(g.regra["planta"]["parede_alta"])
	var baixa := float(g.regra["planta"]["parede_baixa"])
	var canto := Vector2i(roundi(bloco.x * Regiao.BLOCO - g.origem.x), roundi(bloco.y * Regiao.BLOCO))
	var lado := int(Regiao.BLOCO)
	var topos: Dictionary = {}
	for y in lado + 1:
		for x in lado + 1:
			var v := canto + Vector2i(x, y)
			topos[v] = _topo(g, v, alta, baixa)
	for y in lado:
		for x in lado:
			var c := canto + Vector2i(x, y)
			if _rocha(g, c):
				_tampa(p, g, c, topos)
				if not _rocha(g, c + Vector2i(1, 0)):  # olha para leste
					_pano(p, g, c + Vector2i(1, 0), c + Vector2i(1, 1), Vector3.RIGHT, topos, _e_boca(g, c + Vector2i(1, 0)))
				if not _rocha(g, c + Vector2i(0, -1)):  # olha para sul
					_pano(p, g, c, c + Vector2i(1, 0), Vector3.BACK, topos, false)
			elif g._celulas.get(c, 0) in [Galeria.Piso.BOCA, Galeria.Piso.SAIDA]:
				_escuro(p, g, c)


## As bocas da parede alta têm rocha por cima; as da parede baixa veem-se de cima.
static func _rocha(g: Galeria, c: Vector2i) -> bool:
	var q: int = g._celulas.get(c, Galeria.Piso.ROCHA)
	return q == Galeria.Piso.ROCHA or q == Galeria.Piso.BOCA and _tapada(g, c)


static func _tapada(g: Galeria, c: Vector2i) -> bool:
	for k in range(1, 6):
		var q: int = g._celulas.get(c + Vector2i(k, 0), Galeria.Piso.ROCHA)
		if q != Galeria.Piso.BOCA:
			return q != Galeria.Piso.ROCHA
	return false


## A célula de rocha a oeste desta é uma boca tapada?
static func _e_boca(g: Galeria, c: Vector2i) -> bool:
	return g._celulas.get(c + Vector2i(-1, 0), 0) == Galeria.Piso.BOCA


## Altura e cor deste ponto, e quanto ele foge da quadrícula.
static func _topo(g: Galeria, v: Vector2i, alta: float, baixa: float) -> Dictionary:
	var tapa := 99.0
	var perto := 99.0
	for y in range(-LONGE, LONGE):
		for x in range(-LONGE, LONGE):
			if _rocha(g, v + Vector2i(x, y)):
				continue
			var d := Vector2(maxf(maxf(x, -1 - x), 0.0), maxf(maxf(y, -1 - y), 0.0)).length()
			perto = minf(perto, d)
			if x < 0 and y >= 0:  # há chão para oeste ou para norte: daqui tapava-se
				tapa = minf(tapa, d)
	var s := _sorte(v)
	var alto := alta + 0.45 * s.x + minf(perto, 4.0) * 0.16
	if tapa < 90.0:
		alto = minf(alto, baixa + 0.16 * s.x + maxf(tapa - 0.5, 0.0) * 0.5)
	var luz := 1.0 - 0.82 * smoothstep(0.5, 6.0, perto)
	return {"p": Vector3(g.origem.x + v.x + (s.y - 0.5) * 0.5 * float(perto > 0.5), alto, g.origem.y - v.y + (s.z - 0.5) * 0.5 * float(perto > 0.5)), "cor": COR * (0.66 + 0.2 * s.x) * luz}


static func _sorte(v: Vector2i) -> Vector3:
	var h := hash(v * 7 + Vector2i(13, 5))
	return Vector3((h & 1023) / 1023.0, (h >> 10 & 1023) / 1023.0, (h >> 20 & 1023) / 1023.0)


static func _tampa(p: PedreiroMundo, g: Galeria, c: Vector2i, topos: Dictionary) -> void:
	var q: Array[Dictionary] = [topos[c], topos[c + Vector2i(1, 0)], topos[c + Vector2i(1, 1)], topos[c + Vector2i(0, 1)]]
	var ps: Array[Vector3] = []
	var uv: Array[Vector2] = []
	var cores: Array[Color] = []
	for t in q:
		ps.append(t["p"])
		uv.append(Vector2(t["p"].x - g.origem.x, t["p"].z - g.origem.y) / 1.5)
		cores.append(t["cor"])
	var n := (ps[1] - ps[3]).cross(ps[2] - ps[0]).normalized()
	p.quadro("r_rocha", ps, uv, n if n.y > 0.0 else -n, cores)


## Um metro de parede, em três fiadas: o pé sai um pouco e escurece. Por baixo de uma boca, um vão preto com a verga por cima.
static func _pano(p: PedreiroMundo, g: Galeria, a: Vector2i, b: Vector2i, para: Vector3, topos: Dictionary, vao: bool) -> void:
	var de: Vector3 = topos[a]["p"]
	var ate: Vector3 = topos[b]["p"]
	var base_a := Vector3(g.origem.x + a.x, 0, g.origem.y - a.y)
	var base_b := Vector3(g.origem.x + b.x, 0, g.origem.y - b.y)
	var ao_longo := (base_b - base_a).normalized()
	if vao:
		p.quadro("luz", [base_a + Vector3(0, -0.02, 0), base_b + Vector3(0, -0.02, 0), base_b + Vector3(0, 1.95, 0), base_a + Vector3(0, 1.95, 0)], [Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO], para, [Color(0.05, 0.048, 0.05), Color(0.05, 0.048, 0.05), Color(0.012, 0.012, 0.016), Color(0.012, 0.012, 0.016)])
		p.caixa("r_madeira", Transform3D(Basis(Vector3.UP, 0.0), (base_a + base_b) / 2.0 + para * 0.1 + Vector3(0, 2.0, 0)), Vector3(0.24, 0.26, 1.06), CasarioNovo.TABUA * 1.1)
	var antes_a := base_a + Vector3(0, 1.95 if vao else -0.05, 0)
	var antes_b := base_b + Vector3(0, 1.95 if vao else -0.05, 0)
	var parede: Dictionary = g.regra.get("parede", {})  # só quem tem paredes feitas à mão: direitas, e com a pedra ao alto
	var cor := Color(parede["cor"][0], parede["cor"][1], parede["cor"][2]) if parede else COR
	var torta := 0.34 if parede.is_empty() else 0.08
	var fiadas := 1 if vao or maxf(de.y, ate.y) < 1.2 else 3
	for k in range(1, fiadas + 1):
		var f := float(k) / fiadas
		var aqui_a := de if k == fiadas else base_a + Vector3(0, de.y * f, 0) + para * (_sorte(a + Vector2i(k * 31, 0)).x - 0.35) * torta
		var aqui_b := ate if k == fiadas else base_b + Vector3(0, ate.y * f, 0) + para * (_sorte(b + Vector2i(k * 31, 0)).x - 0.35) * torta
		var n := ao_longo.cross(aqui_a - antes_a).normalized()
		if n.dot(para) < 0.0:
			n = -n
		var tom := 0.82 + 0.26 * _sorte(a + Vector2i(k, 77)).y
		var pe := cor * tom * lerpf(0.42, 1.0, float(k - 1) / fiadas)
		var cima := cor * tom * lerpf(0.42, 1.0, f)
		var u := (base_a - Vector3(g.origem.x, 0, g.origem.y)).dot(ao_longo)
		if parede:
			p.quadro(parede["material"], [antes_a, antes_b, aqui_b, aqui_a], [Vector2(u, -antes_a.y) / 1.6, Vector2(u + 1.0, -antes_b.y) / 1.6, Vector2(u + 1.0, -aqui_b.y) / 1.6, Vector2(u, -aqui_a.y) / 1.6], n, [pe, pe, cima, cima])
			antes_a = aqui_a
			antes_b = aqui_b
			continue
		# o veio da imagem deitado: a rocha lê-se em camadas
		p.quadro("r_rocha", [antes_a, antes_b, aqui_b, aqui_a], [Vector2(-antes_a.y, u) / 1.9, Vector2(-antes_b.y, u + 1.0) / 1.9, Vector2(-aqui_b.y, u + 1.0) / 1.9, Vector2(-aqui_a.y, u) / 1.9], n, [pe, pe, cima, cima])
		antes_a = aqui_a
		antes_b = aqui_b


## O chão de uma boca vista de cima e o do caminho por onde se entrou: some no escuro.
static func _escuro(p: PedreiroMundo, g: Galeria, c: Vector2i) -> void:
	var cores: Array[Color] = []
	var ps: Array[Vector3] = []
	for v: Vector2i in [c, c + Vector2i(1, 0), c + Vector2i(1, 1), c + Vector2i(0, 1)]:
		var longe := 9.0
		for y in range(-5, 5):
			for x in range(-5, 5):
				if g._celulas.get(v + Vector2i(x, y), 0) in [Galeria.Piso.SALA, Galeria.Piso.PASSAGEM]:
					longe = minf(longe, Vector2(maxf(maxf(x, -1 - x), 0.0), maxf(maxf(y, -1 - y), 0.0)).length())
		ps.append(Vector3(g.origem.x + v.x, 0.03, g.origem.y - v.y))
		cores.append(Color(0.2, 0.19, 0.18) * (1.0 - smoothstep(0.0, 2.6, longe)) + Color(0.008, 0.008, 0.01))
	p.quadro("r_terra", ps, [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)], Vector3.UP, cores)
