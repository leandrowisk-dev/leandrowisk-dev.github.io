class_name SalaDosBraseiros
extends SalaDaMasmorra
## Apagar. Um braseiro aceso de cada vez, sempre no tanque seco: é preciso trazer-lhe a água e deixá-la lá. Tirá-la a meio só pausa.
## Com cada um entra um grupo, e outro a meio de o apagar; entram como as vagas, quando há lugar.

enum Lume { POR_ACENDER, ACESO, APAGADO }

## {c: Vector3, tanque: índice, como, t: segundos de água por cima, chamou}
var braseiros: Array[Dictionary] = []
## Há quanto tempo está tudo sossegado, com o braseiro a seco.
var _quieto := 0.0


func preparar() -> void:
	super()
	for q: Array in regra["braseiros"]["onde"]:
		var c := m.galeria.na_sala(n, q[0], q[1])
		braseiros.append({"c": Regiao.em3(c), "tanque": agua.tanques.find_custom(func(t: Dictionary) -> bool: return (t["caixa"] as Rect2).has_point(c)), "como": Lume.POR_ACENDER, "t": 0.0, "chamou": 0})
	_mostrar()


func comecar() -> void:
	super()
	_acender()


## O seguinte; vazio = não falta nenhum.
func aceso() -> Dictionary:
	var i := braseiros.find_custom(func(q: Dictionary) -> bool: return q["como"] == Lume.ACESO)
	return braseiros[i] if i >= 0 else {}


func apagados() -> int:
	return braseiros.filter(func(q: Dictionary) -> bool: return q["como"] == Lume.APAGADO).size()


func _acender() -> void:
	var i := braseiros.find_custom(func(q: Dictionary) -> bool: return q["como"] == Lume.POR_ACENDER)
	if i < 0:
		return
	braseiros[i]["como"] = Lume.ACESO
	fila.append(regra["braseiros"]["com"][i])
	Eventos.no_lugar.emit("braseiro_acende", braseiros[i]["c"])


## Tem água que chegue por cima?
func afoga(q: Dictionary) -> bool:
	return float(agua.tanques[q["tanque"]]["nivel"]) >= 0.5


func passo(delta: float, sem_luta: float) -> void:
	super(delta, sem_luta)
	var q := aceso()
	if m.fase == Masmorra.Fase.SALA and not q.is_empty():
		if afoga(q):
			_apagar(q, delta)
		var sossego := not q.is_empty() and pede_roda() and not luta.camponeses.any(func(c: Campones) -> bool: return c.na_luta())
		_quieto = _quieto + delta if sossego else 0.0
	_mostrar()


func _apagar(q: Dictionary, delta: float) -> void:
	var r: Dictionary = regra["braseiros"]
	var dura := float(r["apaga_s"])
	if float(q["t"]) == 0.0:
		Eventos.no_lugar.emit("braseiro_chia", q["c"])
	q["t"] = float(q["t"]) + delta
	if q["chamou"] == 0 and float(q["t"]) >= dura / 2.0:
		q["chamou"] = 1
		fila.append(r["seguem"][braseiros.find(q)])
	Eventos.andamento.emit((q["c"] as Vector3) + Vector3(0, 1.6, 0), float(q["t"]) / dura, Atividade.CERTO)
	if float(q["t"]) >= dura:
		q["como"] = Lume.APAGADO
		Eventos.no_lugar.emit("braseiro_apaga", q["c"])
		_acender()


## O que `AguaAVista` mostra de cada um: quanto ainda arde, e se a água lhe chega.
func _mostrar() -> void:
	agua.lumes.clear()
	for q in braseiros:
		var resta := 1.0 - float(q["t"]) / float(regra["braseiros"]["apaga_s"])
		agua.lumes.append({"c": q["c"], "arde": resta if q["como"] == Lume.ACESO else 0.0, "chia": q["como"] == Lume.ACESO and afoga(q), "fumega": q["como"] == Lume.APAGADO})


## O aceso está a seco, e a roda já obedece?
func pede_roda() -> bool:
	var q := aceso()
	return not q.is_empty() and agua.pode(0) and not afoga(q)


func convida_a_roda(_qual: int) -> bool:
	return pede_roda()


func feita() -> bool:
	return apagados() == braseiros.size() and super()


func frase() -> String:
	if apagados() == braseiros.size():
		return "Acabe com os que ficaram: %d" % (restam() + por_vir())
	return agua.frase_de_lembrar() if _quieto >= float(agua.r["lembra_s"]) else "%s: %d de %d" % [regra["diz"], apagados(), braseiros.size()]


func alvo() -> Vector3:
	if pede_roda():
		return Regiao.em3(agua.rodas[0]["c"])
	return super() if restam() > 0 or aceso().is_empty() else aceso()["c"]
