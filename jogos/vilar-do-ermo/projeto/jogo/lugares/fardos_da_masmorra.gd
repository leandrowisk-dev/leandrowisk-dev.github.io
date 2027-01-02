class_name FardosDaMasmorra
extends RefCounted
## As paredes de fardos do Celeiro (masmorras.md, 8.2). Cada troço fecha o chão; a fila só se acende pela candeia, e o fogo corre de troço
## em troço: avisa, arde a ferir quem está ao pé, e vira cinza, que é chão livre. Quem dorme atrás de uma fila espera que ela abra.
## Só regra: quem desenha é `FardosAVista`.

enum Troco { DE_PE, AVISA, ARDE, CINZA }

## A sala guarda os fardos; se eles a guardassem a ela, nenhum dos dois se largava da memória.
var sala: SalaDaMasmorra:
	get:
		return _sala.get_ref()
var _sala: WeakRef
## O campo `fardo` da masmorra.
var r: Dictionary = {}
## {id, c: Vector2, giro, fila, candeia, como, t, vai, encosta}: t = há quanto está assim; vai = quanto falta para o fogo lhe chegar (< 0 = não vem).
var trocos: Array[Dictionary] = []
## {trocos: [índices], candeia: índice em `trocos` ou -1, ponta: o troço por onde pega (o da candeia, se a tem), atras: [Bando], aberta, acesa}
var filas: Array[Dictionary] = []
## O chão que arde inteiro: {caixa: Rect2, como, t, aviso_s, dura_s}. Quem diz quando é a sala.
## Lume que só se vê, não fere: o braseiro do carro.
var lumes: Array[Vector3] = []
var faixas: Array[Dictionary] = []
## Para medir: filas acesas por ele e sozinhas, toques dados, e quantos caíram pelo fogo.
var acesas := 0
var sozinhas := 0
var nele := 0
var nos_outros := 0
var nos_lacaios := 0
var caidos := 0
## Cada pessoa tem o seu relógio: dois círculos um por cima do outro não somam.
var _toque := {}
var _agora := 0.0
## Há quanto tempo não há ninguém acordado, com uma fila por abrir.
var _quieto := 0.0


func _init(da_sala: SalaDaMasmorra) -> void:
	_sala = weakref(da_sala)
	r = da_sala.m.dela()["fardo"]


## Antes de a gente tomar os postos: todos de pé, e o chão fechado.
func preparar() -> void:
	for f: Dictionary in sala.planta["fardos"]:
		var fila := {"trocos": [] as Array[int], "candeia": -1, "ponta": trocos.size() + int(f["ponta"]), "atras": [] as Array[Bando], "aberta": false, "acesa": false}
		for i in (f["trocos"] as Array).size():
			var q: Dictionary = f["trocos"][i]
			var tem := i == int(f["candeia"])
			if tem:
				fila["candeia"] = trocos.size()
			(fila["trocos"] as Array[int]).append(trocos.size())
			trocos.append({"id": q["id"], "c": q["c"], "giro": q["giro"], "fila": filas.size(), "candeia": tem, "como": Troco.DE_PE, "t": 0.0, "vai": -1.0, "encosta": 0.0})
			_terreno().fechar(q["id"])
		filas.append(fila)


## Estes ficam atrás da fila: não o ouvem, e só vêm quando ela abrir.
func prender(qual: int, b: Bando) -> void:
	(filas[qual]["atras"] as Array[Bando]).append(b)
	b.acorda_a = 0.0


## Dorme atrás de uma fila por abrir?
func prende(b: Bando) -> bool:
	return filas.any(func(f: Dictionary) -> bool: return not f["aberta"] and b in f["atras"])


## Quantos dormem, à vista, atrás de filas por abrir.
func presos() -> int:
	var total := 0
	for f in filas:
		if not f["aberta"]:
			total += (f["atras"] as Array).reduce(func(t: int, b: Bando) -> int: return t + (b.vivos.size() if b.fase != Bando.Fase.VENCIDO else 0), 0)
	return total


## Esta pessoa dorme atrás de uma fila por abrir?
func esconde(c: Campones) -> bool:
	return filas.any(func(f: Dictionary) -> bool: return not f["aberta"] and (f["atras"] as Array).any(func(b: Bando) -> bool: return c in b.vivos))


## A sala acabou: o que ardia é cinza, e o que sobrou de pé fica ali, sem dono.
func largar() -> void:
	for q in trocos:
		if q["como"] in [Troco.AVISA, Troco.ARDE]:
			_virar_cinza(q)
			q["t"] = 99.0  # já fria
		q["vai"] = -1.0
	for f in faixas:
		if f["como"] in [Troco.AVISA, Troco.ARDE]:
			f.merge({"como": Troco.CINZA, "t": 0.0}, true)
	for f in filas:
		(f["atras"] as Array).clear()
		f["candeia"] = -1


func _terreno() -> TerrenoMundo:
	return sala.luta.terreno as TerrenoMundo


func _ele() -> Frade:
	return sala.luta.heroi_perto(sala.planta["centro"]) as Frade


func passo(delta: float) -> void:
	_agora += delta
	for i in trocos.size():
		_passo_do_troco(i, delta)
	for f in faixas:
		_passo_da_faixa(f, delta)
	_ver_atras()
	_ferir()
	var quieto := not por_abrir().is_empty() and not sala.luta.camponeses.any(func(c: Campones) -> bool: return c.na_luta())
	_quieto = _quieto + delta if quieto else 0.0


# --- acender e correr ---

func _passo_do_troco(i: int, delta: float) -> void:
	var q := trocos[i]
	match int(q["como"]):
		Troco.DE_PE:
			if float(q["vai"]) >= 0.0:
				q["vai"] = float(q["vai"]) - delta
				if float(q["vai"]) < 0.0:
					_avisar(i)
			elif q["candeia"]:
				_encostar(i, delta)
		Troco.AVISA:
			q["t"] = float(q["t"]) + delta
			if float(q["t"]) >= float(r["aviso_s"]):
				q.merge({"como": Troco.ARDE, "t": 0.0}, true)
				if q["candeia"]:
					Eventos.no_lugar.emit("fardo_arde", Regiao.em3(q["c"]))
		Troco.ARDE:
			q["t"] = float(q["t"]) + delta
			if float(q["t"]) >= float(r["arde_s"]):
				_virar_cinza(q)
				Eventos.no_lugar.emit("fardo_cinza", Regiao.em3(q["c"]))
				var f := filas[q["fila"]]
				if not f["aberta"]:
					f["aberta"] = true
					_soltar(f)
		Troco.CINZA:
			q["t"] = float(q["t"]) + delta


func _avisar(i: int) -> void:
	var q := trocos[i]
	q.merge({"como": Troco.AVISA, "t": 0.0, "vai": -1.0}, true)
	var da_fila: Array[int] = filas[q["fila"]]["trocos"]
	for k: int in [i - 1, i + 1]:
		if k in da_fila and trocos[k]["como"] == Troco.DE_PE and float(trocos[k]["vai"]) < 0.0:
			trocos[k]["vai"] = float(r["corre_s"])
	Eventos.no_lugar.emit("fardo_acende" if i == int(filas[q["fila"]]["ponta"]) else "fardo_corre", Regiao.em3(q["c"]))


func _virar_cinza(q: Dictionary) -> void:
	q.merge({"como": Troco.CINZA, "t": 0.0}, true)
	_terreno().abrir(q["id"])


## Andar contra a candeia um quarto de segundo é pegar-lhe fogo. Passar rente, ou de costas, não.
func _encostar(i: int, delta: float) -> void:
	var q := trocos[i]
	var f := _ele()
	var de := Vector2(f.position.x, f.position.z)
	var anda := Vector2(f.direcao.x, f.direcao.z)
	var encosta := f.vivo() and not f.preso() and _ate_a_caixa(q, de) <= float(r["encosta_m"]) and anda.length() > 0.1 and anda.normalized().dot(_para_a_caixa(q, de)) > 0.7
	q["encosta"] = float(q["encosta"]) + delta if encosta else 0.0
	if float(q["encosta"]) >= float(r["empurra_s"]):
		acender(int(q["fila"]))


func _ate_a_caixa(q: Dictionary, p: Vector2) -> float:
	return p.distance_to(_na_caixa(q, p))


func _na_caixa(q: Dictionary, p: Vector2) -> Vector2:
	var meia := Vector2(float(r["larg"]) / 2.0, float(r["meia_funda"]))
	return (q["c"] as Vector2) + (p - (q["c"] as Vector2)).rotated(float(q["giro"])).clamp(-meia, meia).rotated(-float(q["giro"]))


## Para que lado fica o fardo: um troço é largo, e o meio dele pode estar quase de lado.
func _para_a_caixa(q: Dictionary, p: Vector2) -> Vector2:
	var d := _na_caixa(q, p) - p
	return d.normalized() if d.length() > 0.01 else ((q["c"] as Vector2) - p).normalized()


## Um golpe ou um tiro dele que não apanhou ninguém passou por aqui. Habilidade que pega à volta não chega cá, nem lacaio.
func tocar(de: Vector3, ate: Vector3, raio: float) -> void:
	for f in filas:
		if int(f["candeia"]) < 0 or f["acesa"]:
			continue
		var q := trocos[f["candeia"]]
		var p := Geometry2D.get_closest_point_to_segment(q["c"], Vector2(de.x, de.z), Vector2(ate.x, ate.z))
		if _ate_a_caixa(q, p) <= raio:
			acender(int(q["fila"]))


## Pega fogo a uma fila, pela ponta dela.
func acender(qual: int, sozinha := false) -> void:
	var f := filas[qual]
	if f["acesa"]:
		return
	f["acesa"] = true
	if sozinha:
		sozinhas += 1
	else:
		acesas += 1
	_avisar(f["ponta"])


# --- a faixa que arde ---

func avisar_faixa(qual: int) -> void:
	faixas[qual].merge({"como": Troco.AVISA, "t": 0.0}, true)
	Eventos.no_lugar.emit("faixa_avisa", _ele().position)


func _passo_da_faixa(f: Dictionary, delta: float) -> void:
	if f["como"] == Troco.DE_PE:
		return
	f["t"] = float(f["t"]) + delta
	if f["como"] == Troco.AVISA and float(f["t"]) >= float(f["aviso_s"]):
		f.merge({"como": Troco.ARDE, "t": 0.0}, true)
		Eventos.no_lugar.emit("faixa_arde", _ele().position)
	elif f["como"] == Troco.ARDE and float(f["t"]) >= float(f["dura_s"]):
		f.merge({"como": Troco.CINZA, "t": 0.0}, true)


# --- quem está atrás ---

## Um tiro por cima acordou-os: a fila acende-se sozinha, e eles esperam no lugar até ela abrir.
func _ver_atras() -> void:
	for i in filas.size():
		var f := filas[i]
		if f["aberta"]:
			continue
		for b: Bando in f["atras"]:
			if b.fase != Bando.Fase.ACORDADO:
				continue
			acender(i, true)
			for c in b.vivos:
				if not c.parado:
					c.esperar_a_fila()


func _soltar(f: Dictionary) -> void:
	for b: Bando in f["atras"]:
		b.acorda_a = float(sala.m.regra()["acorda_a_m"])
		for c in b.vivos:
			c.guardado = false
			if c.parado:
				c.parado = false
				if c.vivo():
					c.lutar()
		b.perceber(true)


# --- o fogo ---

func _ferir() -> void:
	var ardem := trocos.filter(func(q: Dictionary) -> bool: return q["como"] == Troco.ARDE)
	var chao := faixas.filter(func(f: Dictionary) -> bool: return f["como"] == Troco.ARDE)
	if ardem.is_empty() and chao.is_empty():
		_toque.clear()
		return
	var raio := float(r["raio_m"])
	tocar_quem(func(p: Vector2) -> bool: return ardem.any(func(q: Dictionary) -> bool: return (q["c"] as Vector2).distance_squared_to(p) <= raio * raio) or chao.any(func(f: Dictionary) -> bool: return (f["caixa"] as Rect2).has_point(p)))


## Um toque em cada pessoa que esteja no fogo, se o relógio dela já deixa.
func tocar_quem(no_fogo: Callable) -> void:
	var luta := sala.luta
	var forte := sala.forca_do_dano()
	var medida := luta.medida()
	var vale := func(l: Lutador) -> bool:
		if _agora < float(_toque.get(l.get_instance_id(), 0.0)) or not no_fogo.call(Vector2(l.position.x, l.position.z)):
			return false
		_toque[l.get_instance_id()] = _agora + float(r["bate_a_cada_s"])
		return true
	var nos_deles := roundi(float(r["dano_em_inimigo"]) * forte * float(medida.get("vida_deles", 1.0)))
	for c: Campones in luta.camponeses.duplicate():
		if c.vivo() and c.estado != Campones.Estado.FOGE and vale.call(c):
			nos_outros += 1
			sala.apanha_com_o_fogo(c)
			c.apanhar(nos_deles, null, "fogo", "fardo")
			if not c.vivo():
				caidos += 1
			elif c.estados.golpe_da_queima() < nos_deles or c.estados.resta("queimadura") < 1.0:  # nunca encolhe uma chama mais forte
				c.por_estado("queimadura", maxi(nos_deles, c.estados.golpe_da_queima()))
	for l: Lacaio in luta.lacaios.duplicate():
		if l.pronto and l.vivo() and vale.call(l):
			nos_lacaios += 1
			l.apanhar(roundi(float(r["dano_em_lacaio"]) * forte), null)
	var f := _ele()
	if f.vivo() and vale.call(f):
		nele += 1
		f.ultimo_agressor = "o fogo"
		f.apanhar(roundi(float(r["dano"]) * forte * float(medida.get("dano_deles", 1.0))), null)


# --- o que a sala e quem joga perguntam ---

## Há aviso ou fogo a menos disto daqui?
func fogo_perto(onde: Vector3, ate: float) -> bool:
	var p := Vector2(onde.x, onde.z)
	return trocos.any(func(q: Dictionary) -> bool: return (q["como"] in [Troco.AVISA, Troco.ARDE] or float(q["vai"]) >= 0.0) and (q["c"] as Vector2).distance_to(p) <= ate) or _na_faixa(p, ate) >= 0


## A faixa que avisa ou arde e chega aqui. -1 = nenhuma.
func _na_faixa(p: Vector2, folga: float) -> int:
	return faixas.find_custom(func(f: Dictionary) -> bool: return f["como"] in [Troco.AVISA, Troco.ARDE] and (f["caixa"] as Rect2).grow(folga).has_point(p))


## Uma fila que avisa ou arde e cujo chão chega aqui: {fila, onde (o ponto dela mais perto), arde}. Vazio = aqui está-se bem.
func perigo_em(onde: Vector3, folga := 0.0) -> Dictionary:
	var p := Vector2(onde.x, onde.z)
	for i in filas.size():
		var de := Vector2.INF
		var ate := Vector2.INF
		var toca := false
		var arde := false
		for k: int in filas[i]["trocos"]:
			var q := trocos[k]
			if q["como"] not in [Troco.AVISA, Troco.ARDE] and float(q["vai"]) < 0.0:
				continue
			de = q["c"] if de == Vector2.INF else de
			ate = q["c"]
			if (q["c"] as Vector2).distance_to(p) <= float(r["raio_m"]) + folga:
				toca = true
				arde = arde or q["como"] == Troco.ARDE
		if toca:
			return {"fila": i, "onde": Regiao.em3(Geometry2D.get_closest_point_to_segment(p, de, ate)), "arde": arde}
	var k := _na_faixa(p, folga)
	if k >= 0:  # sai-se sempre para norte, por onde a fila abriu
		return {"fila": filas.size() + k, "onde": onde + Vector3(0, 0, 1.0), "arde": faixas[k]["como"] == Troco.ARDE}
	return {}


## A fila a acender a seguir, das que têm gente atrás e ainda não se passam. Vazio = nenhuma.
func por_abrir() -> Dictionary:
	return sala.a_que_chama(filas.filter(func(f: Dictionary) -> bool: return not f["aberta"] and int(f["candeia"]) >= 0 and not (f["atras"] as Array).is_empty()))


func candeia_de(f: Dictionary) -> Vector3:
	return Regiao.em3(trocos[f["candeia"]]["c"])


## Onde está a candeia que ele tem de acender agora. INF = há quem lute, ou não falta abrir nada.
func convida() -> Vector3:
	var f := por_abrir() if _quieto > 0.0 else {}
	return candeia_de(f) if not f.is_empty() and not f["acesa"] else Vector3.INF


## A candeia da fila que já arde e ainda não abriu, sem ninguém de pé. INF = nenhuma.
func a_abrir() -> Vector3:
	var f := por_abrir() if _quieto > 0.0 else {}
	return candeia_de(f) if not f.is_empty() and f["acesa"] else Vector3.INF


## Ele anda ali há muito tempo sem perceber que a fila se acende.
func lembra() -> bool:
	return _quieto >= float(r["lembra_s"]) and convida() != Vector3.INF


func marcas() -> Array[Dictionary]:
	var saida: Array[Dictionary] = []
	for f in filas:
		if int(f["candeia"]) >= 0 and not f["acesa"]:
			saida.append({"c": candeia_de(f), "y": float(r["alto"]) + 0.04, "raio": 0.34, "cor": Atividade.CONVITE, "alto": 2.2 if (f["atras"] as Array).is_empty() else 5.0})
	return saida
