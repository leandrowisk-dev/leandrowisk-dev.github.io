class_name SalaDosCurrais
extends SalaDaMasmorra
## Escolher. Um grupo ao meio e três currais fechados por uma fila de fardos, cada um com a sua gente à vista. A sala pede dois: o que ele
## não abrir fica a dormir e não conta. Ao abrir cada um entra gente pelas bocas, e mais uma vaga quando sobram poucos.

## {b: Bando, fila: índice, aberto: já lhe entrou a gente das bocas, diz: a linha dele em `currais.sao`}
var currais: Array[Dictionary] = []
var _acabou := false


func _mais_grupos() -> void:
	var r: Dictionary = regra["currais"]
	regra["raio_dos_grupos_m"] = r["raio_m"]  # cabem no curral
	for q: Dictionary in r["sao"]:
		var b := novo_grupo("curral%d" % currais.size(), q["gente"][0], int(q["gente"][1]), m.galeria.na_sala(n, float(q["em"][0]), float(q["em"][1])), false)
		if q.get("elite", false) and _faltam_elites > 0 and trazer_elite(b):
			_faltam_elites -= 1
		grupos.append(b)
		fardos.prender(int(q["fila"]), b)
		currais.append({"b": b, "fila": int(q["fila"]), "aberto": false, "diz": q})
	regra.erase("raio_dos_grupos_m")


func passo(delta: float, sem_luta: float) -> void:
	super(delta, sem_luta)
	if m.fase != Masmorra.Fase.SALA or _acabou:
		return
	for q in currais:
		if not q["aberto"] and fardos.filas[q["fila"]]["aberta"]:
			var antes := abertos()
			q["aberto"] = true
			if antes < (regra["currais"]["com"] as Array).size():
				_entra_a_vaga(regra["currais"]["com"][antes])
				fila.append(regra["currais"]["seguem"][antes])
	if _falta_nada():
		_acabou = true
		_fogem()


func abertos() -> int:
	return currais.filter(func(q: Dictionary) -> bool: return q["aberto"]).size()


func _pede_mais() -> bool:
	return abertos() < int(regra["currais"]["abrir"])


## Um curral que arde conta logo; o que ele não quis, não.
func _contam() -> Array[Bando]:
	return grupos.filter(func(b: Bando) -> bool: return not currais.any(func(q: Dictionary) -> bool: return q["b"] == b and not fardos.filas[q["fila"]]["acesa"]))


func _falta_nada() -> bool:
	return not _pede_mais() and restam() == 0 and fila.is_empty() and currais.all(func(q: Dictionary) -> bool: return q["aberto"] or not fardos.filas[q["fila"]]["acesa"])


func feita() -> bool:
	return _acabou


## Os do terceiro curral saltam a cerca e vão-se embora: não somem à vista dele.
func _fogem() -> void:
	for q in currais:
		if q["aberto"]:
			continue
		var b: Bando = q["b"]
		for c in b.vivos.duplicate():
			c.fugir(float(regra["currais"]["foge_s"]))
		b.vivos.clear()
		b.dar_por_vencido()
	luta.elites.limpar()


## Abertos os dois, a terceira fila já não chama; antes disso chama a que estiver mais perto dele.
func a_que_chama(quais: Array[Dictionary]) -> Dictionary:
	if not _pede_mais():
		return {}
	var de := luta.heroi_perto(planta["centro"]).position
	return quais.reduce(func(a: Dictionary, f: Dictionary) -> Dictionary: return f if f["acesa"] and not a["acesa"] or f["acesa"] == a["acesa"] and fardos.candeia_de(f).distance_to(de) < fardos.candeia_de(a).distance_to(de) else a, quais[0]) if not quais.is_empty() else {}


func frase() -> String:
	if not _pede_mais():
		return "Limpe a sala: faltam %d" % (restam() + por_vir())
	return super() if fardos.lembra() else "%s: %d de %d" % [regra["diz"], abertos(), int(regra["currais"]["abrir"])]


func alvo() -> Vector3:
	if restam() > 0:
		return super()
	return fardos.candeia_de(fardos.por_abrir()) if not fardos.por_abrir().is_empty() else Vector3.INF


func marcas() -> Array[Dictionary]:
	return super() if _pede_mais() else ([] as Array[Dictionary])


func rotulos() -> Array[Dictionary]:
	var saida: Array[Dictionary] = []
	if _pede_mais() and m.fase == Masmorra.Fase.SALA:
		for q in currais:
			if not fardos.filas[q["fila"]]["acesa"]:
				saida.append({"c": fardos.candeia_de(fardos.filas[q["fila"]]), "nome": q["diz"]["nome"], "sinal": q["diz"]["sinal"]})
	return saida


func largar() -> void:
	super()
	currais.clear()
