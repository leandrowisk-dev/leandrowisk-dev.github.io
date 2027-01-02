class_name SalaDasVelas
extends SalaDaMasmorra
## Levar cada vela à sua base. Pega-se e pousa-se ao passar por cima, uma de cada vez; pegar numa acorda um grupo, e outro segue-o. Não cai nem se apaga.

enum Vela { NO_CHAO, NA_MAO, NA_BASE }

## {onde, como}
var velas: Array[Dictionary] = []
## {c, tem}
var bases: Array[Dictionary] = []
var pegas := 0


func preparar() -> void:
	super()
	for q: Array in regra["velas"]["estao"]:
		var c := m.galeria.na_sala(n, q[0], q[1])
		velas.append({"onde": Regiao.em3(c), "como": Vela.NO_CHAO})
	for q: Array in regra["velas"]["bases"]:
		bases.append({"c": Regiao.em3(m.galeria.na_sala(n, q[0], q[1])), "tem": false})


func passo(delta: float, sem_luta: float) -> void:
	super(delta, sem_luta)
	var h := luta.heroi_perto(planta["centro"])
	if m.fase != Masmorra.Fase.SALA or not h.vivo():
		return
	var na_mao := velas.filter(func(v: Dictionary) -> bool: return v["como"] == Vela.NA_MAO)
	var ate := float(regra["velas"]["pega_a_m"])
	if na_mao.is_empty():
		for v in velas:
			if v["como"] == Vela.NO_CHAO and _no_chao(v["onde"]).distance_to(h.position) <= ate:
				_pegar(v)
				return
		return
	var v: Dictionary = na_mao[0]
	var atras := h.position - h.global_basis.z * 0.9 + Vector3(0, float(regra["velas"]["flutua_m"]), 0)
	v["onde"] = (v["onde"] as Vector3).lerp(atras, 1.0 - exp(-6.0 * delta))
	for b in bases:
		if not b["tem"] and (b["c"] as Vector3).distance_to(h.position) <= ate + float(regra["velas"]["base_m"]):
			b["tem"] = true
			v["como"] = Vela.NA_BASE
			v["onde"] = (b["c"] as Vector3) + Vector3(0, float(regra["velas"]["base_alta_m"]), 0)
			Eventos.no_lugar.emit("compasso_certo", v["onde"])
			return


static func _no_chao(p: Vector3) -> Vector3:
	return Vector3(p.x, 0, p.z)


func _pegar(v: Dictionary) -> void:
	v["como"] = Vela.NA_MAO
	var q: Array = regra["velas"]["acordam"][pegas]
	fila.append(regra["velas"]["seguem"][pegas])
	pegas += 1
	Eventos.no_lugar.emit("vela_acende", v["onde"])
	var b := novo_grupo("vela%d" % pegas, q[0], int(q[1]), Vector2(planta["centro"].x, planta["centro"].z))
	grupos.append(b)
	b.despertar(true)
	Eventos.no_lugar.emit("vem_gente", (planta["bocas"] as Array[Vector3])[0])


func postas() -> int:
	return bases.filter(func(b: Dictionary) -> bool: return b["tem"]).size()


func feita() -> bool:
	return postas() == bases.size() and super()


func frase() -> String:
	if postas() == bases.size():
		return "Acabe com os que ficaram: %d" % (restam() + por_vir())
	if velas.any(func(v: Dictionary) -> bool: return v["como"] == Vela.NA_MAO):
		return "Ponha a vela numa base: %d de %d" % [postas(), bases.size()]
	return "%s: %d de %d" % [regra["diz"], postas(), bases.size()]


func alvo() -> Vector3:
	if postas() == bases.size():
		return super()
	var de := luta.heroi_perto(planta["centro"]).position
	var leva := velas.any(func(v: Dictionary) -> bool: return v["como"] == Vela.NA_MAO)
	var onde: Array = bases.filter(func(b: Dictionary) -> bool: return not b["tem"]).map(func(b: Dictionary) -> Vector3: return b["c"]) if leva \
		else velas.filter(func(v: Dictionary) -> bool: return v["como"] == Vela.NO_CHAO).map(func(v: Dictionary) -> Vector3: return v["onde"])
	onde.sort_custom(func(a: Vector3, b: Vector3) -> bool: return a.distance_to(de) < b.distance_to(de))
	return onde[0]


func marcas() -> Array[Dictionary]:
	var saida: Array[Dictionary] = []
	if velas.any(func(v: Dictionary) -> bool: return v["como"] == Vela.NA_MAO):
		for b in bases:
			if not b["tem"]:
				saida.append({"c": b["c"], "raio": 1.1, "cor": Atividade.CERTO, "alto": 5.0})
		return saida
	for v in velas:
		if v["como"] == Vela.NO_CHAO:
			saida.append({"c": v["onde"], "raio": 1.0, "cor": Atividade.CONVITE, "alto": 5.0})
	return saida


func coisas() -> Array[Dictionary]:
	var saida: Array[Dictionary] = []
	for v in velas:
		saida.append({"que": "vela", "c": v["onde"], "giro": 0.0, "ha": true})
	return saida
