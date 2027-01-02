class_name AguaDaMasmorra
extends TapaChao
## A água da Cisterna (masmorras.md, 9.2): cada comporta liga dois tanques, e a água está num ou no outro. Um raso cheio atrasa quem lhe
## anda dentro; um fundo cheio fecha o chão, só esvazia, e depois não volta a fechar. Não tira vida a ninguém.
## Só regra: quem desenha é `AguaAVista`.

enum Roda { PARADA, AVISA, MUDA, DESCANSA, GIRADA }

## {id, caixa: Rect2 do mundo, fundo, nivel (0 a 1), entrada: Vector2 (por onde a água entra), fila: índice ou -1}
var tanques: Array[Dictionary] = []
## Dois tanques ligados: {leva: [de, para], foi (0 = a água está no primeiro, 1 = no segundo), para (para onde vai agora, 0 ou 1),
## uma_vez, so_ela, a_cada_s, aviso_s, como, t, rodas: [índices]}
var pares: Array[Dictionary] = []
## {id, c: Vector2, giro, par, encosta, volta: quanto já rodou}
var rodas: Array[Dictionary] = []
## O lume dos braseiros, só para se ver: {c: Vector3, arde (0 a 1), chia, fumega}. Quem o diz é a sala.
var lumes: Array[Dictionary] = []
## O vapor do chão que a água apagou: {c: Vector3, t}.
var vapores: Array[Dictionary] = []
const VAPOR_S := 1.4
## Só do chefe e do par dele: {id: {dentro, espera}}.
var _atolar: Dictionary = {}
## Para medir: vezes que o ferro atolou.
var atolados := 0
## As que mudam sozinhas: há quanto tempo há luta desde a última vez.
var _relogio := 0.0
var _molha := 0.0
## Para medir: vezes que ele girou, vezes que a água mudou sozinha, e segundos que outros passaram dentro dela.
var giradas := 0
var sozinhas := 0
var dentro_s := 0.0
## Das vezes que atolaram, as que foi a água que ele lhes levou.
var pela_roda := 0


func _init(da_sala: SalaDaMasmorra) -> void:
	super(da_sala, "agua")


func atras_da_regra() -> Array:
	return tanques.filter(func(q: Dictionary) -> bool: return q["fundo"]).map(func(q: Dictionary) -> Array: return q["atras"])


func vagas_esperam() -> bool:
	return sala.regra["aguas"].get("vagas_esperam", false)


func frase_de_lembrar() -> String:
	return "Ande contra a roda: a água muda de lugar"


func _meia() -> Vector2:
	return Vector2(float(r["meia"][0]), float(r["meia"][1]))


## Antes de a gente tomar os postos: os fundos cheios, e o chão fechado.
func preparar() -> void:
	var da_regra: Dictionary = sala.regra["aguas"]
	for q: Dictionary in sala.planta["tanques"]:
		var fila := -1
		if q["fundo"]:
			fila = filas.size()
			filas.append({"atras": [] as Array[Bando], "aberta": false, "acesa": false, "tanque": tanques.size()})
			_terreno().fechar(q["id"])
		tanques.append({"id": q["id"], "caixa": q["caixa"], "fundo": q["fundo"], "nivel": 1.0 if q["cheio"] else 0.0, "entrada": (q["caixa"] as Rect2).get_center(), "fila": fila, "atras": q["atras"]})
	for q: Dictionary in sala.planta["rodas"]:
		var diz: Dictionary = da_regra["comportas"][rodas.size()]
		var leva := [int(diz["leva"][0]), int(diz["leva"][1])]
		var qual := pares.find_custom(func(p: Dictionary) -> bool: return p["leva"] == leva)
		if qual < 0:
			qual = pares.size()
			var foi := 0.0 if float(tanques[leva[0]]["nivel"]) > 0.5 else 1.0
			pares.append({"leva": leva, "foi": foi, "para": int(foi), "uma_vez": diz.get("uma_vez", false), "so_ela": diz.get("so_ela", false), "a_cada_s": float(diz.get("a_cada_s", 0.0)),
				"aviso_s": float(diz.get("aviso_s", r["aviso_s"])), "como": Roda.PARADA, "t": 0.0, "rodas": [] as Array[int]})
			for k: int in leva:
				tanques[k]["entrada"] = na_beira(k, q["c"])
		(pares[qual]["rodas"] as Array[int]).append(rodas.size())
		rodas.append({"id": q["id"], "c": q["c"], "giro": q["giro"], "par": qual, "encosta": 0.0, "volta": 0.0})


## Um fundo por vazar chama sempre, haja ou não quem durma atrás dele.
func por_abrir() -> Dictionary:
	return sala.a_que_chama(filas.filter(func(f: Dictionary) -> bool: return not f["aberta"] and tem_sinal(f)))


## O ponto da beira deste tanque mais perto daqui.
func na_beira(qual: int, de: Vector2) -> Vector2:
	var c: Rect2 = tanques[qual]["caixa"]
	return de.clamp(c.position, c.end)


func passo(delta: float) -> void:
	var luta_se := sala.m.fase == Masmorra.Fase.SALA and sala.luta.camponeses.any(func(c: Campones) -> bool: return c.na_luta())
	if luta_se:
		_relogio += delta
	for i in pares.size():
		_passo_do_par(i, delta)
	_ver_atras()
	_atrasar(delta)
	_passo_de_atolar(delta)
	_contar_o_sossego(delta)


## A sala acabou: a água fica onde está, e o que ia a caminho acaba de chegar.
func largar() -> void:
	for p in pares:
		if p["como"] in [Roda.AVISA, Roda.MUDA]:
			p["foi"] = float(p["para"])
		p["como"] = Roda.GIRADA
	_contar_os_niveis()
	super()


# --- girar ---

func _passo_do_par(i: int, delta: float) -> void:
	var p := pares[i]
	p["t"] = float(p["t"]) + delta
	match int(p["como"]):
		Roda.PARADA:
			if float(p["a_cada_s"]) > 0.0 and _relogio >= float(p["a_cada_s"]) - float(p["aviso_s"]):
				girar(i, true)
			for k: int in p["rodas"] if pode(i) else []:
				if p["como"] == Roda.PARADA and _encostou(rodas[k], delta):
					girar(i)
		Roda.AVISA:
			if float(p["t"]) >= float(p["aviso_s"]):
				p.merge({"como": Roda.MUDA, "t": 0.0}, true)
				_relogio = 0.0
				_acordar_quem_la_dorme(p)
				var ele := Vector2(_ele().position.x, _ele().position.z)  # o som vem do ponto de cada tanque mais perto dele
				Eventos.no_lugar.emit("agua_sobe", Regiao.em3(na_beira(p["leva"][p["para"]], ele)))
				Eventos.no_lugar.emit("agua_desce", Regiao.em3(na_beira(p["leva"][1 - int(p["para"])], ele)))
		Roda.MUDA:
			p["foi"] = move_toward(float(p["foi"]), float(p["para"]), delta / float(r["enche_s"]))
			_contar_os_niveis()
			if float(p["foi"]) == float(p["para"]):
				p.merge({"como": Roda.GIRADA if p["uma_vez"] else Roda.DESCANSA, "t": 0.0}, true)
				if not p["sozinha"]:
					_apanhar_os_de_ferro(tanques[p["leva"][p["para"]]])
		Roda.DESCANSA:
			if float(p["t"]) >= float(r["descansa_s"]):
				p.merge({"como": Roda.PARADA, "t": 0.0}, true)
				if not p["so_ela"]:
					Eventos.no_lugar.emit("roda_para", Regiao.em3(rodas[p["rodas"][0]]["c"]))
	if int(p["como"]) in [Roda.AVISA, Roda.MUDA, Roda.DESCANSA]:
		for k: int in p["rodas"]:
			rodas[k]["volta"] = float(rodas[k]["volta"]) + delta * ritmo_da_roda(p) * (1.0 if p["para"] == 1 else -1.0)


## Voltas por segundo: depressa a mudar, a morrer no descanso.
func ritmo_da_roda(p: Dictionary) -> float:
	return 0.55 if p["como"] != Roda.DESCANSA else 0.55 * (1.0 - float(p["t"]) / float(r["descansa_s"]))


## Esta obedece-lhe agora?
func pode(qual: int) -> bool:
	return pares[qual]["como"] == Roda.PARADA and not pares[qual]["so_ela"]


## A água deste par muda de lado, com o aviso antes.
func girar(qual: int, sozinha := false) -> void:
	var p := pares[qual]
	if p["como"] != Roda.PARADA:
		return
	p.merge({"como": Roda.AVISA, "t": 0.0, "para": 0 if float(p["foi"]) > 0.5 else 1}, true)
	p["sozinha"] = sozinha
	if sozinha:
		sozinhas += 1
	else:
		giradas += 1
	for f in filas:
		if pares.all(func(o: Dictionary) -> bool: return o["leva"][0] != f["tanque"] or o["como"] != Roda.PARADA):
			f["acesa"] = true
	Eventos.no_lugar.emit("mare_avisa" if sozinha else "roda_gira", Regiao.em3(rodas[p["rodas"][0]]["c"]))


## Todas as rodas que vazam este fundo.
func acender(qual: int, sozinha := false) -> void:
	for i in pares.size():
		if pares[i]["leva"][0] == filas[qual]["tanque"]:
			girar(i, sozinha)


func tocar(de: Vector3, ate: Vector3, raio: float) -> void:
	for q in rodas:
		if pode(q["par"]) and _passou(q, de, ate, raio):
			girar(q["par"])


## Um fundo perde uma parte por cada comporta que o vaza; vazio, abre-se e fica aberto.
func _contar_os_niveis() -> void:
	for i in tanques.size():
		var q := tanques[i]
		var vazam := pares.filter(func(p: Dictionary) -> bool: return p["leva"][0] == i)
		var enchem := pares.filter(func(p: Dictionary) -> bool: return p["leva"][1] == i)
		var foi: float = vazam.reduce(func(t: float, p: Dictionary) -> float: return t + float(p["foi"]), 0.0)
		q["nivel"] = clampf(1.0 - foi / vazam.size() if enchem.is_empty() else float(enchem[0]["foi"]), 0.0, 1.0)
		if q["fundo"] and float(q["nivel"]) < 0.001 and not filas[q["fila"]]["aberta"]:
			q["nivel"] = 0.0
			filas[q["fila"]]["aberta"] = true
			_terreno().abrir(q["id"])
			Eventos.no_lugar.emit("fundo_abre", Regiao.em3((q["caixa"] as Rect2).get_center()))
			_soltar(filas[q["fila"]])


# --- quem está dentro ---

func _acordar_quem_la_dorme(p: Dictionary) -> void:
	var enche := tanques[p["leva"][p["para"]]]
	for b in sala.grupos:
		if b.fase == Bando.Fase.DORMINDO and b.vivos.any(func(c: Campones) -> bool: return _na_caixa_do_tanque(enche, c.position)):
			b.perceber(true)


static func _na_caixa_do_tanque(q: Dictionary, onde: Vector3) -> bool:
	return (q["caixa"] as Rect2).has_point(Vector2(onde.x, onde.z))


## Os pés estão num raso cheio?
func molha(onde: Vector3) -> bool:
	return tanques.any(func(q: Dictionary) -> bool: return not q["fundo"] and float(q["nivel"]) >= 0.5 and _na_caixa_do_tanque(q, onde))


## Até onde a água sobe nas pernas, aqui.
func altura_em(onde: Vector3) -> float:
	return float(r["alto_m"]) if tanques.any(func(q: Dictionary) -> bool: return not q["fundo"] and float(q["nivel"]) > 0.3 and _na_caixa_do_tanque(q, onde)) else 0.0


## O que sobra da passada de quem é dele, aqui.
func passada_em(onde: Vector3, e_ele: bool) -> float:
	return 1.0 - float(r["ele_lento"] if e_ele else r["lacaio_lento"]) if molha(onde) else 1.0


## Aos outros, a Lentidão de sempre, renovada enquanto lá estiverem; quem veste ferro atola mais.
func _atrasar(delta: float) -> void:
	_molha -= delta
	if _molha > 0.0:
		return
	_molha = float(r["renova_s"])
	for onde in sala.luta.elites.apagar_em(molha):
		vapores.append({"c": onde, "t": 0.0})
		Eventos.no_lugar.emit("fogo_na_agua", onde)
	var ferro: Array = Dados.tabela("elementos")["materia"]["ferro"]["quem"]
	for c: Campones in sala.luta.camponeses:
		if c.vivo() and molha(c.position):
			dentro_s += float(r["renova_s"])
			c.molhar_os_pes(float(r["renova_s"]) * 2.0, float(r["lento_ferro"] if c.tipo in ferro else r["lento"]))


## A água que ele lhes leva apanha-os sempre, sem esperar pelo relógio, e por mais tempo: girar a roda vale mais do que o acaso.
func _apanhar_os_de_ferro(enche: Dictionary) -> void:
	for c: Campones in sala.luta.camponeses:
		if c.tipo in r["atola"]["quem"] and c.vivo() and c.na_luta() and not c.exposto() and a_beira_de(enche, c.position):
			_atolar[c.get_instance_id()] = {"dentro": float(r["atola"]["dentro_s"]), "espera": 0.0, "da_roda": true}


## Dentro do tanque, ou tão perto da beira que a onda o apanha.
func a_beira_de(q: Dictionary, onde: Vector3) -> bool:
	return (q["caixa"] as Rect2).grow(float(r["atola"]["da_beira_m"])).has_point(Vector2(onde.x, onde.z))


## O raso vazio cuja onda apanhava quem está aqui. -1 = nenhum.
func seco_a_beira(onde: Vector3) -> int:
	return tanques.find_custom(func(q: Dictionary) -> bool: return not q["fundo"] and float(q["nivel"]) < 0.5 and a_beira_de(q, onde))


## O ferro atola: o chefe ou o par dele, com tanto tempo seguido num raso cheio, fica descoberto. Cada um tem o seu relógio.
func _passo_de_atolar(delta: float) -> void:
	for v in vapores:
		v["t"] = float(v["t"]) + delta
	vapores = vapores.filter(func(v: Dictionary) -> bool: return float(v["t"]) < VAPOR_S)
	var a: Dictionary = r["atola"]
	for c: Campones in sala.luta.camponeses:
		if c.tipo not in a["quem"]:
			continue
		var q: Dictionary = _atolar.get_or_add(c.get_instance_id(), {"dentro": 0.0, "espera": 0.0})
		q["espera"] = maxf(float(q["espera"]) - delta, 0.0)
		q["dentro"] = float(q["dentro"]) + delta if c.vivo() and c.na_luta() and (molha(c.position) or q.get("da_roda", false)) else 0.0
		if float(q["dentro"]) >= float(a["dentro_s"]) and float(q["espera"]) <= 0.0:
			q["espera"] = float(a["outra_vez_s"])
			atolados += 1
			pela_roda += 1 if q.get("da_roda", false) else 0
			c.expor(float(a["da_roda_s"] if q.get("da_roda", false) else a["expoe_s"]), float(a["da_roda_vezes"] if q.get("da_roda", false) else a["expoe_vezes"]))
			q["da_roda"] = false
			Eventos.no_lugar.emit("atola", c.position)


## A água vai mudar, ou está a mudar, sem ser por ele?
func sozinha_vem() -> bool:
	return pares.any(func(p: Dictionary) -> bool: return p.get("sozinha", false) and p["como"] in [Roda.AVISA, Roda.MUDA])


## Este, se entrar agora na água, atola?
func pode_atolar(c: Campones) -> bool:
	return c.tipo in r["atola"]["quem"] and float((_atolar.get(c.get_instance_id(), {}) as Dictionary).get("espera", 0.0)) <= 0.0


## Um raso que não está cheio, por baixo destes pés. -1 = nenhum.
func raso_de(onde: Vector3) -> int:
	return tanques.find_custom(func(q: Dictionary) -> bool: return not q["fundo"] and _na_caixa_do_tanque(q, onde))


# --- o que a sala e quem joga perguntam ---

func tem_sinal(f: Dictionary) -> bool:
	return rodas.any(func(q: Dictionary) -> bool: return pares[q["par"]]["leva"][0] == f["tanque"])


## A roda por girar mais perto dele, das que vazam este fundo; todas giradas, a mais perto.
func sinal_de(f: Dictionary) -> Vector3:
	var de := Vector2(_ele().position.x, _ele().position.z)
	var melhor := Vector2.INF
	var nota := INF
	for q in rodas:
		if pares[q["par"]]["leva"][0] != f["tanque"]:
			continue
		var n := de.distance_to(q["c"]) + (0.0 if pares[q["par"]]["como"] == Roda.PARADA else 1000.0)
		if n < nota:
			nota = n
			melhor = q["c"]
	return Regiao.em3(melhor)


## A água deste par está, ou vai ficar, neste tanque?
func vai_para(qual: int, tanque: int) -> bool:
	return pares[qual]["leva"][pares[qual]["para"]] == tanque


## Algum tanque vai encher daqui a pouco, ou está a encher?
func muda() -> bool:
	return pares.any(func(p: Dictionary) -> bool: return p["como"] in [Roda.AVISA, Roda.MUDA])


func marcas() -> Array[Dictionary]:
	var saida: Array[Dictionary] = []
	for q in rodas:
		if pode(q["par"]):
			saida.append({"c": Regiao.em3(q["c"]), "y": float(r["roda_alta_m"]), "raio": 0.34, "cor": Atividade.CONVITE, "alto": 5.0 if sala.convida_a_roda(q["par"]) else 2.2})
	return saida
