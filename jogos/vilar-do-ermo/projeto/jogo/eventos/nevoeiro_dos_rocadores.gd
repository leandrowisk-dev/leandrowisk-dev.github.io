class_name NevoeiroDosRocadores
extends EventoDoMapa
## Neblina à volta dele, no campo. Um cabo bate no chão três vezes, cada vez noutro ponto: seguir o som e o brilho dá um
## mandador. Há quem ande ali perdido.

var _meio := Vector3.ZERO
var toque := Vector3.INF
## Quantas batidas já alcançou.
var achou := 0
var toque_falta := 0.0
var _perdidos := 0
var _bate := 0.0


func procurar() -> bool:
	_meio = luta.heroi_perto(Vector3.ZERO).position
	var c := Vector2(_meio.x, _meio.z)
	for l in regiao.lugares:
		var r := l.retangulo()
		if c.distance_to(c.clamp(r.position, r.end)) < float(regra["longe_de_cidade_m"]):
			return false
	for l in regiao.locais.lista:
		if (l["c"] as Vector2).distance_to(c) < float(l["raio"]) + 8.0:
			return false
	if c.distance_to(regiao.inicio) < float(regra["raio_m"]) * 0.7:
		return false
	_perdidos = sorte.randi_range(int(regra["perdidos"][0]), int(regra["perdidos"][1]))
	return _outro_toque()


func _outro_toque() -> bool:
	toque = _chao_livre(ele().position, regra["toque_a_m"], 0.9, func(q: Vector3) -> bool:
		return q.distance_to(_meio) < float(regra["raio_m"]) - 3.0 and (luta.terreno as TerrenoMundo).caminho(ele().position, q).size() < 40)
	toque_falta = float(regra["toque_s"])
	_bate = 0.0
	return toque != Vector3.INF


func centro() -> Vector3:
	return _meio


func dentro(onde: Vector3) -> bool:
	return onde.distance_to(_meio) <= float(regra["raio_m"])


func formas() -> Array[Dictionary]:
	return [{"dentro": Rect2(_meio.x, _meio.z, 0, 0), "alem": float(regra["raio_m"])}]


func alvo() -> Vector3:
	return toque


func _correr(delta: float, sem_luta: float) -> void:
	_bate -= delta
	if _bate <= 0.0:
		_bate = float(regra["bate_a_cada_s"])
		Eventos.evento_andou.emit(id, "bate")
	if ele().vivo() and ele().position.distance_to(toque) <= float(regra["chega_m"]):
		_achou()
		return
	if sem_luta > 0.5:  # quem luta não perde a batida
		toque_falta -= delta
		if toque_falta <= 0.0:
			acabar("passou")


func _achou() -> void:
	achou += 1
	Eventos.evento_andou.emit(id, "achou")
	if achou >= int(regra["toques"]):
		ganhou_xp.emit(float(regra["xp"]) * xp_vezes())
		premiou.emit(regra["premio"] if inteiro else regra["premio_repetido"])
		acabar("feito")
		return
	if achou <= _perdidos:
		chamar(_tipos(maxi(_perdidos - 1, 1) if achou == 1 else 1), float(regra["vem_de_m"]))
	if not _outro_toque():
		acabar("passou")


func marcas() -> Array[Dictionary]:
	var saida: Array[Dictionary] = []
	if correndo() and toque != Vector3.INF:
		saida.append({"c": toque, "raio": 1.2, "cor": Color(0.72, 1.0, 0.82, 0.9), "alto": 6.0})
	return saida


func _guardar() -> Dictionary:
	return {"meio": [snappedf(_meio.x, 0.1), snappedf(_meio.z, 0.1)], "achou": achou, "perdidos": _perdidos}


func _repor(d: Dictionary) -> bool:
	var m: Array = d.get("meio", [])
	if m.size() != 2:
		return false
	_meio = Vector3(float(m[0]), 0, float(m[1]))
	achou = clampi(int(d.get("achou", 0)), 0, int(regra["toques"]) - 1)
	_perdidos = int(d.get("perdidos", 0))
	# a batida recomeça perto do meio: ele pode ter reaberto noutro ponto
	toque = _chao_livre(_meio, [2.0, 12.0], 0.9, func(_q: Vector3) -> bool: return true)
	toque_falta = float(regra["toque_s"])
	return toque != Vector3.INF
