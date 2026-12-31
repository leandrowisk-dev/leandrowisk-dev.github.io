class_name Transbordo
extends EventoDoMapa
## A mancha passa 60 m de uma cidade dele. Quem cai ali solta nomes da terra; cinco covas trocam-nos por uma peça, no encaixe
## que ele escolher. O Espanto sobe com as quedas e acaba por trazer a caçada. Morrer larga metade.

static var _achadas: Dictionary = {}

var cidade := ""
var nomes := 0
## Todos os que já ganhou neste, para o recorde.
var ganhou := 0
var espanto := 0
## [{c: Vector2, custo, usada}]
var covas: Array[Dictionary] = []
var _ondas := 0
## Ondas pedidas pelo Espanto e ainda por vir.
var _devem := 0
var _cacada: Bando
var _calma := 0.0
var _avisou_o_fim := false
## A parte de um nome, e de um susto, que as quedas já juntaram.
var _nomes_soltos := 0.0
var _medo := 0.0


func procurar() -> bool:
	if cidade == "":
		cidade = _mais_perto()
	if cidade == "":
		return false
	_por_covas()
	return covas.size() == (regra["covas"] as Array).size()


## A cidade dele mais perto: é onde ele vê a terra mudar.
func _mais_perto() -> String:
	var melhor := ""
	var menor := INF
	for id_dela: String in mundo.forcas_tomadas:
		var c := Regiao.em3(regiao.lugar(id_dela).centro)
		var d := luta.heroi_perto(c).position.distance_to(c)
		if d < menor:
			menor = d
			melhor = id_dela
	return melhor


func _caixa() -> Rect2:
	return regiao.lugar(cidade).retangulo()


func _da_borda(c: Vector2) -> float:
	var r := _caixa()
	return c.distance_to(c.clamp(r.position, r.end))


## Sempre as mesmas para a mesma cidade: no campo à volta, longe umas das outras e das casas.
func _por_covas() -> void:
	var chave := "%d/%s" % [regiao.semente, cidade]
	if not _achadas.has(chave):
		_achadas[chave] = _procurar_covas(hash(chave))
	covas.clear()
	var custos: Array = regra["covas"]
	var achadas: Array[Vector2] = _achadas[chave]
	for i in mini(achadas.size(), custos.size()):
		covas.append({"c": achadas[i], "custo": int(custos[i]), "usada": false})


func _procurar_covas(semente: int) -> Array[Vector2]:
	var t := luta.terreno as TerrenoMundo
	var s := RandomNumberGenerator.new()
	s.seed = semente
	var saida: Array[Vector2] = []
	var quantas := (regra["covas"] as Array).size()
	var r := _caixa()
	var de: Array = regra["cova_a_m"]
	var de_onde := Regiao.em3(regiao.lugar(cidade).praca["c"])
	for i in 900:
		if saida.size() == quantas:
			break
		var c := r.grow(float(de[1])).position + Vector2(s.randf(), s.randf()) * r.grow(float(de[1])).size
		var p := Regiao.em3(c)
		var aperta := float(regra["entre_covas_m"]) * (1.0 - i / 1200.0)
		if _da_borda(c) < float(de[0]) or _da_borda(c) > float(de[1]) or not t.livre(p, 1.8) or t.folga(p) < 1.8 or regiao.uso_em(c) not in [Regiao.Uso.NADA, Regiao.Uso.LAVOURA]:
			continue
		if saida.all(func(o: Vector2) -> bool: return o.distance_to(c) >= aperta) and not t.caminho(de_onde, p).is_empty():
			saida.append(c)
	# as baratas perto da cidade, a de 60 a mais funda
	saida.sort_custom(func(a: Vector2, b: Vector2) -> bool: return _da_borda(a) < _da_borda(b))
	return saida


func centro() -> Vector3:
	return Regiao.em3(regiao.lugar(cidade).centro)


func distancia(onde: Vector3) -> float:
	return maxf(_da_borda(Vector2(onde.x, onde.z)) - float(regra["raio_m"]), 0.0)


func dentro(onde: Vector3) -> bool:
	return distancia(onde) <= 0.0


func formas() -> Array[Dictionary]:
	return [{"dentro": _caixa(), "alem": float(regra["raio_m"])}]


## No aviso, os veios saem da cidade e vão tomando o campo, sem a cor.
func cresceu() -> float:
	return 1.0 if fase != Fase.AVISO else lerpf(0.25, 1.0, 1.0 - falta / float(regra["aviso_s"]))


func tinge() -> float:
	return 1.0 if fase != Fase.AVISO else 0.0


# --- nomes, Espanto e quem vem ---

func queda(onde: Vector3, vale := 1.0) -> bool:
	if fase != Fase.CORRE or not dentro(onde):
		return false
	_nomes_soltos += float(regra["nomes_por_queda"]) * vale + 0.0001
	_medo += float(regra["espanto"]["por_queda"]) * vale + 0.0001 if _cacada == null else 0.0
	if _nomes_soltos >= 1.0:
		_ganhar(int(_nomes_soltos), onde)
		_nomes_soltos = fmod(_nomes_soltos, 1.0)
	if _medo >= 1.0:
		_assustar(int(_medo))
		_medo = fmod(_medo, 1.0)
	return true


func _ganhar(n: int, onde: Vector3) -> void:
	nomes += n
	ganhou += n
	var ficha := luta.comando_de(luta.heroi_perto(onde)).heroi
	ficha.recordes["nomes"] = maxi(int(ficha.recordes.get("nomes", 0)), ganhou)
	Eventos.nomes_soltos.emit(onde, n)


func _assustar(n: int) -> void:
	var r: Dictionary = regra["espanto"]
	espanto = mini(espanto + n, int(r["cheio"]))
	var em: Array = r["onda_em"]
	if _ondas < em.size() and espanto >= float(em[_ondas]) * float(r["cheio"]):
		_ondas += 1
		_devem += 1


## 0 a 1.
func quanto_espanto() -> float:
	return float(espanto) / float(regra["espanto"]["cheio"])


func cacada_em_cena() -> bool:
	return _cacada != null


func _correr(delta: float, sem_luta: float) -> void:
	if not _avisou_o_fim and falta < float(regra["avisa_o_fim_s"]):
		_avisou_o_fim = true
		if nomes > 0:
			Eventos.evento_andou.emit(id, "fim_perto")
	var p := ele().position
	if not dentro(p) or not ele().vivo() or not chamados.is_empty() or sem_luta < 0.5 or _na_cova(8.0) >= 0:
		return  # quem está à beira de uma cova que pode pagar tem sossego
	_calma += delta
	# com nomes que já pagam uma cova, dão-lhe tempo de atravessar o campo até lá
	if _calma >= float(regra["respiro_s" if alvo() == Vector3.INF else "respiro_com_nomes_s"]):
		_calma = 0.0
		_vem_gente()


func _vem_gente() -> void:
	var de_m := float(regra["vem_de_m"])
	if espanto >= int(regra["espanto"]["cheio"]):
		var tipos: Array[String] = []
		tipos.assign(regra["cacada"])
		_cacada = chamar(tipos, de_m)
		Eventos.evento_andou.emit(id, "cacada")
	elif _devem > 0:
		_devem -= 1
		chamar(_tipos(int(regra["onda"])), de_m, int(regra["premio_de"][1]))
		Eventos.evento_andou.emit(id, "onda")
	else:
		chamar(_tipos(sorte.randi_range(int(regra["gente"][0]), int(regra["gente"][1]))), de_m, int(regra["premio_de"][0]))


func _foram_se(b: Bando) -> void:
	if b != _cacada:
		return
	_cacada = null
	if b.fase != Bando.Fase.VENCIDO:
		return  # ficaram para trás: o Espanto continua cheio, e eles voltam
	espanto = 0
	_ondas = 0
	_devem = 0
	_ganhar(int(regra["espanto"]["cacada_vale"]), ele().position)
	Eventos.evento_andou.emit(id, "cacada_caiu")


func ele_morreu() -> void:
	_cacada = null
	_calma = 0.0
	super()
	var perde := floori(nomes * float(regra["morte_larga"]))
	if perde > 0:
		nomes -= perde
		Eventos.evento_andou.emit(id, "largou")


# --- as covas ---

func _na_cova(ate: float) -> int:
	var c := Vector2(ele().position.x, ele().position.z)
	for i in covas.size():
		if not covas[i]["usada"] and nomes >= int(covas[i]["custo"]) and (covas[i]["c"] as Vector2).distance_to(c) <= ate:
			return i
	return -1


## Das que os nomes já pagam, a que mais vale o caminho: um nome a mais compensa um metro a mais. INF = nenhuma.
func alvo() -> Vector3:
	var melhor := Vector3.INF
	var menor := INF
	var p := ele().position
	for q in covas:
		if fase != Fase.CORRE or q["usada"] or nomes < int(q["custo"]):
			continue
		var c := Regiao.em3(q["c"])
		var pesa := c.distance_to(p) - float(q["custo"])
		if pesa < menor:
			menor = pesa
			melhor = c
	return melhor


## Quantos nomes faltam para a cova mais barata por usar. -1 = todas usadas.
func faltam() -> int:
	var custos := covas.filter(func(q: Dictionary) -> bool: return not q["usada"]).map(func(q: Dictionary) -> int: return q["custo"])
	return maxi(int(custos.min()) - nomes, 0) if not custos.is_empty() else -1


func rotulo() -> String:
	var i := _na_cova(float(regra["alcance_m"])) if fase == Fase.CORRE else -1
	return "Dar %d" % covas[i]["custo"] if i >= 0 else ""


func gesto() -> Dictionary:
	return _mao(float(regra["gasta_s"]))


func valer() -> void:
	var i := _na_cova(float(regra["alcance_m"])) if fase == Fase.CORRE else -1
	if i < 0:
		return
	nomes -= int(covas[i]["custo"])
	covas[i]["usada"] = true
	versao += 1
	Eventos.evento_andou.emit(id, "cova")
	escolhe_encaixe.emit(regra["raridade_da_cova"][str(int(covas[i]["custo"]))] if inteiro else regra["raridade_repetido"])


func marcas() -> Array[Dictionary]:
	var saida: Array[Dictionary] = []
	if fase == Fase.CORRE:
		for q in covas:
			if not q["usada"]:
				var da := nomes >= int(q["custo"])
				saida.append({"c": Regiao.em3(q["c"]), "raio": 1.7, "cor": Color(Estilo.DESTAQUE, 0.95 if da else 0.32), "alto": 8.0 if da else 0.0})
	return saida


func _guardar() -> Dictionary:
	var usadas: Array = []
	for i in covas.size():
		if covas[i]["usada"]:
			usadas.append(i)
	return {"cidade": cidade, "nomes": nomes, "ganhou": ganhou, "espanto": espanto, "ondas": _ondas, "devem": _devem, "usadas": usadas}


func _repor(d: Dictionary) -> bool:
	cidade = str(d.get("cidade", ""))
	if regiao.lugar(cidade) == null or not procurar():
		return false
	nomes = maxi(int(d.get("nomes", 0)), 0)
	ganhou = maxi(int(d.get("ganhou", 0)), nomes)
	espanto = clampi(int(d.get("espanto", 0)), 0, int(regra["espanto"]["cheio"]))
	_ondas = int(d.get("ondas", 0))
	_devem = int(d.get("devem", 0))
	for i: Variant in d.get("usadas", []):
		if int(i) >= 0 and int(i) < covas.size():
			covas[int(i)]["usada"] = true
	return true
