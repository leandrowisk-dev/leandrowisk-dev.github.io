class_name SalaDoPaiol
extends SalaDaMasmorra
## Quebrar os montes de armas. Cada um de pé chama gente de tempos a tempos, até um total: partir os montes corta a fila. Um monte fecha
## o chão como uma tranqueira: bate-se nele da mesma maneira, e a habilidade que o apanhe também conta.

## {id, c, giro, larg, vida, toda, treme}: larg e giro como os da tranqueira, para o golpe achar o lado mais perto.
var montes: Array[Dictionary] = []
var chamados := 0
var _falta := 0.0
var _levas := 0


## Os montes fecham o chão primeiro, para ninguém tomar posto dentro de um.
func preparar() -> void:
	var r: Dictionary = regra["montes"]
	var vida := roundi(float(r["vida"]) * float(luta.medida().get("vida_deles", 1.0)))
	for q: Dictionary in planta["montes"]:
		montes.append({"id": q["id"], "c": q["c"], "giro": q["giro"], "larg": float(q["larg"]), "vida": vida, "toda": vida, "treme": 0.0})
		(luta.terreno as TerrenoMundo).fechar(q["id"])
	_falta = float(r["a_cada_s"])
	super()


func passo(delta: float, sem_luta: float) -> void:
	super(delta, sem_luta)
	for q in montes:
		q["treme"] = maxf(float(q["treme"]) - delta, 0.0)
	if m.fase != Masmorra.Fase.SALA or de_pe() == 0 or chamados >= _total():
		return
	_falta -= delta
	if _falta <= 0.0:
		_falta = float(regra["montes"]["a_cada_s"])
		var vem := mini(de_pe() * int(regra["montes"]["chama"]), _total() - chamados)
		chamados += vem
		_levas += 1
		var b := novo_grupo("monte%d" % _levas, regra["montes"]["receita"], vem, Vector2(planta["centro"].x, planta["centro"].z), false)
		grupos.append(b)
		b.despertar(true)
		Eventos.no_lugar.emit("vem_gente", (planta["bocas"] as Array[Vector3])[0])


func _total() -> int:
	return m.gente(int(regra["montes"]["ao_todo"]))


func de_pe() -> int:
	return montes.filter(func(q: Dictionary) -> bool: return int(q["vida"]) > 0).size()


func feita() -> bool:
	return de_pe() == 0 and super()


func frase() -> String:
	return "%s: %d de %d" % [regra["diz"], montes.size() - de_pe(), montes.size()] if de_pe() > 0 else "Acabe com os que ficaram: %d" % (restam() + por_vir())


## O monte mais perto; partidos todos, quem falta.
func alvo() -> Vector3:
	var de := luta.heroi_perto(planta["centro"]).position
	var t := tranqueira(de, INF)
	return Palco.na_tranqueira(t, de) if not t.is_empty() else super()


func tranqueira(de: Vector3, ate: float) -> Dictionary:
	var melhor := {}
	var perto := ate
	for q in montes:
		var d := Palco.na_tranqueira(q, de).distance_to(Vector3(de.x, 0, de.z))
		if int(q["vida"]) > 0 and d <= perto:
			melhor = q
			perto = d
	return melhor


func ferir(qual: String, quanto: int) -> void:
	for q in montes:
		if q["id"] != qual or int(q["vida"]) <= 0:
			continue
		q["vida"] = int(q["vida"]) - quanto
		q["treme"] = 0.18
		var onde := Regiao.em3(q["c"]) + Vector3(0, 0.6, 0)
		Eventos.no_lugar.emit("monte_apanha" if int(q["vida"]) > 0 else "monte_quebra", onde)
		if int(q["vida"]) <= 0:
			luta.terreno.abrir(qual)


func marcas() -> Array[Dictionary]:
	var saida: Array[Dictionary] = []
	for q in montes:
		if int(q["vida"]) > 0:
			saida.append({"c": Regiao.em3(q["c"]), "raio": 1.5, "cor": Atividade.CONVITE, "alto": 3.0})
	return saida


func coisas() -> Array[Dictionary]:
	var saida: Array[Dictionary] = []
	for q in montes:
		saida.append({"que": "monte", "c": Regiao.em3(q["c"]), "giro": q["giro"], "ha": int(q["vida"]) > 0, "treme": q["treme"], "parte": float(q["vida"]) / float(q["toda"])})
	return saida
