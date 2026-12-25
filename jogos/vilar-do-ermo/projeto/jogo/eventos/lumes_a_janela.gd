class_name LumesAJanela
extends EventoDoMapa
## Numa cidade que lhe paga tributo, uma rua volta a acender lume: a cor viva sai das janelas. Apagar as cinco dá a pista da
## trama seguinte; deixar arder solta a raiz da guarda. Ninguém luta dentro de casa.

var cidade := ""
## [{casa: Vector2, porta: Vector2, acesa}]
var janelas: Array[Dictionary] = []
var gente: Bando
## Quantas já acenderam à vista: uma a uma.
var _a_mostra := 0
var _t := 0.0


func procurar() -> bool:
	if guerra.tregua():
		return false
	for id_dela: String in guerra.guardas:
		var l := regiao.lugar(id_dela)
		if guerra.mundo.escolha.get(id_dela, "") != "tributo" or guerra.alvo == id_dela:
			continue
		var r := l.retangulo()
		var p := luta.heroi_perto(Regiao.em3(l.centro)).position
		var c := Vector2(p.x, p.z)
		if c.distance_to(c.clamp(r.position, r.end)) <= float(regra["ate_m"]) and _escolher(id_dela):
			return true
	return false


func _escolher(id_dela: String) -> bool:
	cidade = id_dela
	var l := regiao.lugar(cidade)
	var p := luta.heroi_perto(Regiao.em3(l.centro)).position
	var perto := Vector2(p.x, p.z)
	var casas := l.casas.filter(func(casa: Dictionary) -> bool: return luta.terreno.livre(Regiao.em3(Planta.porta_de(casa)), 0.35))
	if casas.is_empty():
		return false
	# de preferência com a porta para o lado de quem joga: atrás de um telhado não se vê o lume
	var a_vista := casas.filter(func(casa: Dictionary) -> bool: return Planta.porta_de(casa).y > (casa["c"] as Vector2).y)
	if a_vista.size() >= int(regra["janelas"]):
		casas = a_vista
	# a rua não é a que está ao pé dele: tem de haver caminho a andar
	casas.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return absf((a["c"] as Vector2).distance_to(perto) - 24.0) < absf((b["c"] as Vector2).distance_to(perto) - 24.0))
	var meio: Vector2 = casas[0]["c"]
	casas.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return (a["c"] as Vector2).distance_to(meio) < (b["c"] as Vector2).distance_to(meio))
	janelas.clear()
	for casa: Dictionary in casas.slice(0, int(regra["janelas"])):
		janelas.append({"casa": casa["c"], "porta": Planta.porta_de(casa), "acesa": true})
	_por_gente()
	return true


func _por_gente() -> void:
	var meio := Vector2.ZERO
	for w in janelas:
		meio += w["porta"] / janelas.size()
	var posto := luta.terreno.limitar(Regiao.em3(janelas[0]["porta"]), Regiao.em3(meio), 0.35)
	gente = Bando.novo(luta, id, Vector2(posto.x, posto.z), guerra.mundo.conquistas())
	gente.portas = janelas.map(func(w: Dictionary) -> Vector2: return w["porta"])
	gente.xp_vezes = xp_vezes()
	for i in int(regra["gente"]):
		var q := luta.terreno.limitar(posto, posto + Vector3(1.3, 0, 0).rotated(Vector3.UP, TAU * i / float(regra["gente"])), 0.35)
		gente.por(Bando.sortear_de(sorte, regra["tipos"]), Vector2(q.x, q.z))


func bandos() -> Array[Bando]:
	return [gente] if gente else ([] as Array[Bando])


func acesas() -> int:
	return janelas.filter(func(w: Dictionary) -> bool: return w["acesa"]).size()


func centro() -> Vector3:
	return Regiao.em3(janelas[0]["casa"])


func dentro(onde: Vector3) -> bool:
	return onde.distance_to(centro()) <= float(regra["raio_m"])


func formas() -> Array[Dictionary]:
	var saida: Array[Dictionary] = []
	for i in mini(_a_mostra, janelas.size()):
		if janelas[i]["acesa"]:
			saida.append({"dentro": Rect2(janelas[i]["casa"] as Vector2, Vector2.ZERO), "alem": float(regra["luz_m"])})
	return saida


func passo(delta: float, sem_luta: float, preso: bool) -> void:
	if gente and fase == Fase.CORRE:
		gente.passo(delta, sem_luta)
	_t += delta
	if _a_mostra < janelas.size() and _t >= float(regra["acende_a_cada_s"]):
		_t = 0.0
		_a_mostra += 1
		versao += 1
		Eventos.evento_andou.emit(id, "acendeu")
	super(delta, sem_luta, preso)


func acabar(como: String) -> void:
	if gente:
		chamados = [gente]
		gente = null
	super(como)


func ele_morreu() -> void:
	gente.dormir_de_novo()


func _na_porta() -> int:
	var c := Vector2(ele().position.x, ele().position.z)
	var melhor := -1
	var menor := float(regra["alcance_m"])
	for i in janelas.size():
		var d := (janelas[i]["porta"] as Vector2).distance_to(c)
		if janelas[i]["acesa"] and d <= menor:
			menor = d
			melhor = i
	return melhor


func alvo() -> Vector3:
	var p := ele().position
	var melhor := Vector3.INF
	for w in janelas:
		var q := Regiao.em3(w["porta"])
		if w["acesa"] and (melhor == Vector3.INF or q.distance_to(p) < melhor.distance_to(p)):
			melhor = q
	return melhor


func rotulo() -> String:
	return "Apagar" if correndo() and _na_porta() >= 0 else ""


func gesto() -> Dictionary:
	return _mao(float(regra["apaga_s"]))


func valer() -> void:
	var i := _na_porta()
	if i < 0 or not correndo():
		return
	janelas[i]["acesa"] = false
	versao += 1
	Eventos.evento_andou.emit(id, "apagou")
	if acesas() == 0:
		ganhou_xp.emit(float(regra["xp"]) * xp_vezes())
		deu_pista.emit()
		acabar("feito")


func marcas() -> Array[Dictionary]:
	var saida: Array[Dictionary] = []
	for i in mini(_a_mostra, janelas.size()):
		if janelas[i]["acesa"] and correndo():
			saida.append({"c": Regiao.em3(janelas[i]["porta"]), "raio": 0.9, "cor": Color(1.0, 0.72, 0.34), "alto": 4.0})
	return saida


func _guardar() -> Dictionary:
	return {"cidade": cidade, "casas": janelas.filter(func(w: Dictionary) -> bool: return w["acesa"]).map(func(w: Dictionary) -> Array: return [w["casa"].x, w["casa"].y]), "gente": gente.de_pe() if gente else []}


func _repor(d: Dictionary) -> bool:
	cidade = str(d.get("cidade", ""))
	var l := regiao.lugar(cidade)
	if l == null or not guerra.mundo.tomado(cidade):
		return false
	for par: Array in d.get("casas", []):
		for casa in l.casas:
			if (casa["c"] as Vector2).distance_to(Vector2(par[0], par[1])) < 0.1:
				janelas.append({"casa": casa["c"], "porta": Planta.porta_de(casa), "acesa": true})
	if janelas.is_empty():
		return false
	_a_mostra = janelas.size()
	_por_gente()
	gente.dispensar(gente.restam() - (d.get("gente", []) as Array).size())
	return true
