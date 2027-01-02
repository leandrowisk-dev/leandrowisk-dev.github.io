class_name PipasDaMasmorra
extends RefCounted
## As pipas das Adegas (masmorras.md, 7.2). A parada fecha o chão: ele empurra-a andando contra ela, ou com um golpe, e ela rola em linha
## reta para longe dele; fere só os outros. A solta sai de uma boca para a outra pela faixa do meio, com aviso, e fere quem lá estiver.
## Nada aqui decide uma sala: sem pipa nenhuma, todas se acabam.

enum Parada { DE_PE, TREME, ROLA, FOI }

## A sala guarda as pipas; se as pipas a guardassem a ela, nenhuma das duas se largava, e sobrava uma por sala jogada.
var sala: SalaDaMasmorra:
	get:
		return _sala.get_ref()
var _sala: WeakRef
## O campo `pipa` da masmorra.
var r: Dictionary = {}
## {id, c: Vector2, giro, como, encosta, treme, rumo: Vector2, andou, feridos}
var paradas: Array[Dictionary] = []
## {t, aviso, lado, x, feridos}: x = metros já rolados (negativo = ainda só avisa). Vazio = nenhuma.
var solta: Dictionary = {}
## {c: Vector2, resta}
var vinhos: Array[Dictionary] = []
## Para medir: quantas ele pôs a andar, quantas soltas saíram, e a quantos acertaram.
var empurradas := 0
var soltas := 0
var acertos := 0
var nele := 0
var _falta := 0.0
var _lado := 1.0
var _molha := 0.0


func _init(da_sala: SalaDaMasmorra) -> void:
	_sala = weakref(da_sala)
	r = da_sala.m.dela()["pipa"]


## Antes de a gente tomar os postos: ninguém dorme dentro de uma.
func preparar() -> void:
	for q: Dictionary in sala.planta["pipas"]:
		paradas.append({"id": q["id"], "c": q["c"], "giro": q["giro"], "como": Parada.DE_PE, "encosta": 0.0, "treme": 0.0, "rumo": Vector2.ZERO, "andou": 0.0, "feridos": {}})
		_terreno().fechar(q["id"])
	_lado = 1.0 if sala.sorte.randi() % 2 == 0 else -1.0


func largar() -> void:
	for q in paradas:
		_terreno().abrir(q["id"])
	paradas.clear()
	vinhos.clear()
	solta = {}


func _terreno() -> TerrenoMundo:
	return sala.luta.terreno as TerrenoMundo


func _ele() -> Frade:
	return sala.luta.heroi_perto(sala.planta["centro"]) as Frade


func passo(delta: float) -> void:
	for q in paradas:
		match int(q["como"]):
			Parada.DE_PE:
				_encostar(q, delta)
			Parada.TREME:
				q["treme"] = float(q["treme"]) - delta
				if float(q["treme"]) <= 0.0:
					q["como"] = Parada.ROLA
					_terreno().abrir(q["id"])
					Eventos.no_lugar.emit("pipa_rola", Regiao.em3(q["c"]))
			Parada.ROLA:
				_rolar(q, delta)
	_passo_da_solta(delta)
	_passo_do_vinho(delta)


# --- a parada ---

## Andar contra ela um quarto de segundo é empurrá-la. Passar rente, ou de costas, não.
func _encostar(q: Dictionary, delta: float) -> void:
	var f := _ele()
	var de := Vector2(f.position.x, f.position.z)
	var anda := Vector2(f.direcao.x, f.direcao.z)
	var para := (q["c"] as Vector2) - de
	var encosta := f.vivo() and not f.preso() and _ate_a_caixa(q, de) <= float(r["encosta_m"]) and anda.length() > 0.1 and anda.normalized().dot(para.normalized()) > 0.7
	q["encosta"] = float(q["encosta"]) + delta if encosta else 0.0
	if float(q["encosta"]) >= float(r["empurra_s"]):
		_empurrar(q)


func _ate_a_caixa(q: Dictionary, p: Vector2) -> float:
	var d := (p - (q["c"] as Vector2)).rotated(float(q["giro"])).abs() - Vector2(float(r["larg"]) / 2.0, float(r["meia_funda"]))
	return Vector2(maxf(d.x, 0.0), maxf(d.y, 0.0)).length()


func _empurrar(q: Dictionary) -> void:
	var f := _ele()
	var d := (q["c"] as Vector2) - Vector2(f.position.x, f.position.z)
	q.merge({"como": Parada.TREME, "treme": float(r["treme_s"]), "rumo": d.normalized() if d.length() > 0.05 else Vector2.UP}, true)
	empurradas += 1
	Eventos.no_lugar.emit("pipa_treme", Regiao.em3(q["c"]))


## Um golpe no vazio, um tiro ou uma habilidade apanhou este sítio. Só vale o que é dele.
func tocar(onde: Vector3, raio: float) -> void:
	for q in paradas:
		if q["como"] == Parada.DE_PE and _ate_a_caixa(q, Vector2(onde.x, onde.z)) <= raio:
			_empurrar(q)


func _rolar(q: Dictionary, delta: float) -> void:
	var de: Vector2 = q["c"]
	var ate := de + (q["rumo"] as Vector2) * float(r["velocidade"]) * delta
	if not (sala.planta["caixa"] as Rect2).grow(-0.5).has_point(ate) or not _terreno().livre(Regiao.em3(ate), float(r["meia_funda"]) * 0.75) or float(q["andou"]) >= float(r["ate_m"]):
		_rebentar(q)
		return
	q["c"] = ate
	q["andou"] = float(q["andou"]) + de.distance_to(ate)
	_apanhar(de, ate, q["feridos"], false)


func _rebentar(q: Dictionary) -> void:
	q["como"] = Parada.FOI
	vinhos.append({"c": q["c"], "resta": float(r["vinho"]["dura_s"])})
	Eventos.no_lugar.emit("pipa_rebenta", Regiao.em3(q["c"]))


# --- a solta ---

func _da_sala() -> Dictionary:
	return sala.regra.get("solta", {})


func _regra_da_solta() -> Dictionary:
	return r["solta"]


## De que lado sai, onde vai, e a faixa dela.
func _ponta(lado: float) -> Vector2:
	var caixa: Rect2 = sala.planta["caixa"]
	return Vector2(caixa.get_center().x - lado * caixa.size.x / 2.0, (sala.planta["bocas"] as Array[Vector3])[0].z)


func onde_vai() -> Vector2:
	return _ponta(solta["lado"]) + Vector2(float(solta["lado"]) * maxf(solta["x"], 0.0), 0)


func rolando() -> bool:
	return not solta.is_empty() and float(solta["t"]) >= float(solta["aviso"])


func _passo_da_solta(delta: float) -> void:
	if _da_sala().is_empty() or sala.m.fase != Masmorra.Fase.SALA:
		return
	if not solta.is_empty():
		solta["t"] = float(solta["t"]) + delta
		if not rolando():
			return
		if float(solta["x"]) < 0.0:
			solta["x"] = 0.0
			Eventos.no_lugar.emit("pipa_rola", Regiao.em3(onde_vai()))
		var de := onde_vai()
		solta["x"] = float(solta["x"]) + float(_regra_da_solta()["velocidade"]) * delta
		_apanhar(de, onde_vai(), solta["feridos"], true)
		if float(solta["x"]) >= (sala.planta["caixa"] as Rect2).size.x:
			Eventos.no_lugar.emit("pipa_some", Regiao.em3(onde_vai()))
			solta = {}
		return
	if not sala.luta.camponeses.any(func(c: Campones) -> bool: return c.na_luta()):
		return
	_falta -= delta
	if _falta > 0.0 or _alguem_na_boca():
		return
	var primeira := sala.m.soltas == 0
	sala.m.soltas += 1
	soltas += 1
	_falta = float(_da_sala()["a_cada_s"])
	_lado = -_lado
	solta = {"t": 0.0, "aviso": float(_regra_da_solta()["primeiro_aviso_s" if primeira else "aviso_s"]), "lado": _lado, "x": -1.0, "feridos": {}}
	_falta -= float(solta["aviso"])
	Eventos.no_lugar.emit("pipa_avisa", Regiao.em3(_ponta(_lado)))


func _alguem_na_boca() -> bool:
	var caixa: Rect2 = sala.planta["caixa"]
	var z := _ponta(1.0).y
	return sala.luta.camponeses.any(func(c: Campones) -> bool: return c.vivo() and absf(c.position.z - z) < 2.0 and (c.position.x < caixa.position.x + 0.6 or c.position.x > caixa.end.x - 0.6))


# --- quem apanha ---

## Do ponto onde estava ao ponto onde está, e cada um uma vez.
func _apanhar(de: Vector2, ate: Vector2, feridos: Dictionary, a_todos: bool) -> void:
	var luta := sala.luta
	var meia := float(r["meia_faixa"])
	var forte := sala.forca_do_dano()
	for c: Campones in luta.camponeses.duplicate():
		if c.vivo() and not feridos.has(c.get_instance_id()) and _pega(c, de, ate, meia + sala.folga_da_pipa(c)):
			feridos[c.get_instance_id()] = true
			acertos += 1
			sala.apanha_com_a_pipa(c)
			c.apanhar(roundi(float(r["dano_em_inimigo"]) * forte), null)
			if c.vivo() and not c.de_elite():
				c.empurrar(_para_o_lado(c, de, ate) * float(r["afasta_m"]))
				c.tropecar()
	if not a_todos:
		return
	for l: Lacaio in luta.lacaios.duplicate():
		if l.pronto and not feridos.has(l.get_instance_id()) and _pega(l, de, ate, meia):
			feridos[l.get_instance_id()] = true
			l.apanhar(roundi(float(r["dano_em_lacaio"])), null)
	var f := _ele()
	if f.vivo() and not feridos.has(f.get_instance_id()) and _pega(f, de, ate, meia):
		feridos[f.get_instance_id()] = true
		nele += 1
		f.ultimo_agressor = "a pipa"
		f.apanhar(roundi(float(r["dano"]) * forte), null)


func _pega(quem: Lutador, de: Vector2, ate: Vector2, meia: float) -> bool:
	var p := Vector2(quem.position.x, quem.position.z)
	return p.distance_to(Geometry2D.get_closest_point_to_segment(p, de, ate)) <= meia


func _para_o_lado(quem: Lutador, de: Vector2, ate: Vector2) -> Vector3:
	var lado := (ate - de).normalized().orthogonal()
	if lado.dot(Vector2(quem.position.x, quem.position.z) - ate) < 0.0:
		lado = -lado
	return Regiao.em3(lado)


# --- o vinho ---

func _passo_do_vinho(delta: float) -> void:
	_molha -= delta
	for v: Dictionary in vinhos.duplicate():
		v["resta"] = float(v["resta"]) - delta
		if float(v["resta"]) <= 0.0:
			vinhos.erase(v)
	if _molha > 0.0 or vinhos.is_empty():
		return
	_molha = 0.25
	for c: Campones in sala.luta.camponeses:
		if c.vivo() and vinhos.any(func(v: Dictionary) -> bool: return (v["c"] as Vector2).distance_to(Vector2(c.position.x, c.position.z)) <= float(r["vinho"]["raio_m"])):
			c.por_estado("lentidao", 0, null, 0.5)


# --- o que se vê ---

func coisas() -> Array[Dictionary]:
	var saida: Array[Dictionary] = []
	var raio := float(r["meia_funda"])
	for q in paradas:
		var c := Regiao.em3(q["c"]) + Vector3(0, raio, 0)
		var mexe: bool = q["como"] != Parada.DE_PE
		saida.append({"que": "pipa", "c": c, "giro": (q["rumo"] as Vector2).angle_to(Vector2.DOWN) if mexe else float(q["giro"]), "ha": q["como"] != Parada.FOI, "treme": q["treme"] if q["como"] == Parada.TREME else 0.0, "roda": float(q["andou"]) / raio})
	if rolando():
		saida.append({"que": "pipa", "c": Regiao.em3(onde_vai()) + Vector3(0, raio, 0), "giro": float(solta["lado"]) * PI / 2.0, "ha": true, "roda": float(solta["x"]) / raio})
	if not solta.is_empty():
		var comp := (sala.planta["caixa"] as Rect2).size.x
		saida.append({"que": "faixa", "c": Regiao.em3(onde_vai()) + Vector3(0, 0.05, 0), "resta": maxf(1.0 - maxf(solta["x"], 0.0) / comp, 0.01), "giro": float(solta["lado"]) * PI / 2.0, "ha": true, "comp": comp, "meia": float(r["meia_faixa"]), "cheio": clampf(float(solta["t"]) / float(solta["aviso"]), 0.0, 1.0)})
	for v in vinhos:
		saida.append({"que": "vinho", "c": Regiao.em3(v["c"]) + Vector3(0, 0.035, 0), "giro": 0.0, "ha": true, "raio": float(r["vinho"]["raio_m"]), "resta": float(v["resta"]), "ha_s": float(r["vinho"]["dura_s"]) - float(v["resta"])})
	return saida


## Está na faixa de uma solta que avisa ou rola? Para quem foge (o piloto) e para quem quer lá pôr alguém.
func na_faixa(onde: Vector3, folga := 0.0) -> bool:
	return not solta.is_empty() and absf(onde.z - na_faixa_z()) <= float(r["meia_faixa"]) + folga


func na_faixa_z() -> float:
	return _ponta(1.0).y


## Quanto falta para a próxima avisar.
func falta_para_a_solta() -> float:
	return INF if _da_sala().is_empty() or not solta.is_empty() else maxf(_falta, 0.0)


## Ainda não passou por este ponto?
func ainda_vem(onde: Vector3) -> bool:
	return not solta.is_empty() and (onde.x - onde_vai().x) * float(solta["lado"]) > -0.8
