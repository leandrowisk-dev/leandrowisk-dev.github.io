class_name SalaDosToneis
extends SalaDaMasmorra
## Esvaziar. Ficar junto de um tonel esvazia-o; sair só pausa. Cada tonel que ele começa traz um grupo, e outro a meio: entram como as
## vagas, quando há lugar. Lacaio não esvazia, e caído também não conta.

## {c: Vector3, t: segundos já corridos, chamou}
var toneis: Array[Dictionary] = []
var _comecados := 0


func preparar() -> void:
	super()
	for q: Array in regra["toneis"]["onde"]:
		toneis.append({"c": Regiao.em3(m.galeria.na_sala(n, q[0], q[1])), "t": 0.0, "chamou": 0})


func passo(delta: float, sem_luta: float) -> void:
	super(delta, sem_luta)
	var h := luta.heroi_perto(planta["centro"])
	if m.fase != Masmorra.Fase.SALA or not h.vivo():
		return
	var q := _junto_de(h.position)
	if q.is_empty():
		return
	var dura := float(regra["toneis"]["dura_s"])
	if q["chamou"] == 0:
		q["chegam"] = regra["toneis"]["chegam"][_comecados]
		_comecados += 1
		_chega(q)
	q["t"] = float(q["t"]) + delta
	if q["chamou"] == 1 and float(q["t"]) >= dura / 2.0:
		_chega(q)
	Eventos.andamento.emit((q["c"] as Vector3) + Vector3(0, 2.0, 0), float(q["t"]) / dura, Atividade.CERTO)
	if float(q["t"]) >= dura:
		Eventos.no_lugar.emit("tonel_seco", q["c"])


func _chega(q: Dictionary) -> void:
	fila.append(q["chegam"][q["chamou"]])
	q["chamou"] = int(q["chamou"]) + 1


func seco(q: Dictionary) -> bool:
	return float(q["t"]) >= float(regra["toneis"]["dura_s"])


func secos() -> int:
	return toneis.filter(seco).size()


## O tonel por esvaziar a que ele está junto; vazio = nenhum.
func _junto_de(onde: Vector3) -> Dictionary:
	var q := por_secar(onde)
	return q if not q.is_empty() and (q["c"] as Vector3).distance_to(onde) <= float(regra["toneis"]["junto_m"]) else {}


## O mais perto dos que faltam. Vazio = estão todos secos.
func por_secar(de: Vector3) -> Dictionary:
	var melhor := {}
	var nota := INF
	for q in toneis:
		var d := (q["c"] as Vector3).distance_to(de)
		if not seco(q) and d < nota:
			nota = d
			melhor = q
	return melhor


func feita() -> bool:
	return secos() == toneis.size() and super()


func frase() -> String:
	return "%s: %d de %d" % [regra["diz"], secos(), toneis.size()] if secos() < toneis.size() else "Acabe com os que ficaram: %d" % (restam() + por_vir())


func alvo() -> Vector3:
	var q := por_secar(luta.heroi_perto(planta["centro"]).position)
	return q["c"] if not q.is_empty() else super()


func marcas() -> Array[Dictionary]:
	var saida: Array[Dictionary] = []
	var aqui := _junto_de(luta.heroi_perto(planta["centro"]).position)
	for q in toneis:
		if not seco(q):
			saida.append({"c": q["c"], "raio": float(regra["toneis"]["junto_m"]), "cor": Atividade.CERTO if is_same(q, aqui) else Atividade.CONVITE, "alto": 0.0 if is_same(q, aqui) else 5.0})
	return saida


func coisas() -> Array[Dictionary]:
	var saida := super()
	for q in toneis:
		saida.append({"que": "tonel", "c": q["c"], "giro": 0.0, "ha": true, "cheio": 1.0 - clampf(float(q["t"]) / float(regra["toneis"]["dura_s"]), 0.0, 1.0)})
	return saida
