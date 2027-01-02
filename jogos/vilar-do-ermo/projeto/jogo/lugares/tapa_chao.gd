class_name TapaChao
extends RefCounted
## O que fecha o chão de uma sala e se abre: as filas de fardos do Celeiro, os tanques fundos da Cisterna. Aqui está o que é igual nos dois:
## quem dorme atrás espera que abra, abre-se a andar contra um sinal (a candeia, a roda) ou com um golpe no vazio, e a sala lembra-o se
## ele não perceber. Cada um diz como abre (`acender`) e onde está o sinal (`sinal_de`).

## A sala guarda isto; se isto a guardasse a ela, nenhum dos dois se largava da memória.
var sala: SalaDaMasmorra:
	get:
		return _sala.get_ref()
var _sala: WeakRef
## O campo da masmorra com os números (`fardo`, `agua`).
var r: Dictionary = {}
## O que se abre de uma vez: {atras: [Bando], aberta, acesa (já vai abrir), e o que for de cada um}.
var filas: Array[Dictionary] = []
## Há quanto tempo não há ninguém acordado, com alguma coisa por abrir.
var _quieto := 0.0


func _init(da_sala: SalaDaMasmorra, campo: String) -> void:
	_sala = weakref(da_sala)
	r = da_sala.m.dela()[campo]


# --- o que cada um diz ---

## Por cada fila, os números dos grupos da sala que ficam atrás dela.
func atras_da_regra() -> Array:
	return []


## As vagas esperam que não haja nada por abrir?
func vagas_esperam() -> bool:
	return false


## Ele ainda pode abrir esta?
func tem_sinal(_f: Dictionary) -> bool:
	return false


func sinal_de(_f: Dictionary) -> Vector3:
	return Vector3.INF


func acender(_qual: int, _sozinha := false) -> void:
	pass


func tocar(_de: Vector3, _ate: Vector3, _raio: float) -> void:
	pass


func passo(_delta: float) -> void:
	pass


func marcas() -> Array[Dictionary]:
	return []


func largar() -> void:
	for f in filas:
		(f["atras"] as Array).clear()


## O que se lhe diz quando não percebe como se abre.
func frase_de_lembrar() -> String:
	return ""


## Meia largura e meia profundidade da caixa em que se encosta.
func _meia() -> Vector2:
	return Vector2.ZERO


# --- quem está atrás ---

## Estes ficam atrás: não o ouvem, e só vêm quando abrir.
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


## Um tiro por cima acordou-os: a fila abre-se sozinha, e eles esperam no lugar até ela abrir.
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


# --- o sinal ---

func _terreno() -> TerrenoMundo:
	return sala.luta.terreno as TerrenoMundo


func _ele() -> Frade:
	return sala.luta.heroi_perto(sala.planta["centro"]) as Frade


## Anda contra esta caixa ({c, giro, encosta}) há tempo bastante? Passar rente, ou de costas, não conta.
func _encostou(q: Dictionary, delta: float) -> bool:
	var f := _ele()
	var de := Vector2(f.position.x, f.position.z)
	var anda := Vector2(f.direcao.x, f.direcao.z)
	var encosta := f.vivo() and not f.preso() and _ate_a_caixa(q, de) <= float(r["encosta_m"]) and anda.length() > 0.1 and _contra(q, de, anda.normalized())
	q["encosta"] = float(q["encosta"]) + delta if encosta else 0.0
	return float(q["encosta"]) >= float(r["empurra_s"])


## Contra a face, ou a direito ao meio: quem vem pela quina escorrega ao longo da face.
func _contra(q: Dictionary, de: Vector2, anda: Vector2) -> bool:
	return maxf(anda.dot(_para_a_caixa(q, de)), anda.dot(((q["c"] as Vector2) - de).normalized())) > 0.7


## Um golpe ou um tiro daqui até ali passou por esta caixa?
func _passou(q: Dictionary, de: Vector3, ate: Vector3, raio: float) -> bool:
	return _ate_a_caixa(q, Geometry2D.get_closest_point_to_segment(q["c"], Vector2(de.x, de.z), Vector2(ate.x, ate.z))) <= raio


func _ate_a_caixa(q: Dictionary, p: Vector2) -> float:
	return p.distance_to(_na_caixa(q, p))


func _na_caixa(q: Dictionary, p: Vector2) -> Vector2:
	var meia := _meia()
	return (q["c"] as Vector2) + (p - (q["c"] as Vector2)).rotated(float(q["giro"])).clamp(-meia, meia).rotated(-float(q["giro"]))


## Para que lado fica a caixa: é larga, e o meio dela pode estar quase de lado.
func _para_a_caixa(q: Dictionary, p: Vector2) -> Vector2:
	var d := _na_caixa(q, p) - p
	return d.normalized() if d.length() > 0.01 else ((q["c"] as Vector2) - p).normalized()


# --- o que a sala e quem joga perguntam ---

func _contar_o_sossego(delta: float) -> void:
	var quieto := not por_abrir().is_empty() and not sala.luta.camponeses.any(func(c: Campones) -> bool: return c.na_luta())
	_quieto = _quieto + delta if quieto else 0.0


## A fila a abrir a seguir, das que têm gente atrás e ainda não se passam. Vazio = nenhuma.
func por_abrir() -> Dictionary:
	return sala.a_que_chama(filas.filter(func(f: Dictionary) -> bool: return not f["aberta"] and tem_sinal(f) and not (f["atras"] as Array).is_empty()))


## Onde está o sinal a que ele tem de ir agora. INF = há quem lute, ou não falta abrir nada.
func convida() -> Vector3:
	var f := por_abrir() if _quieto > 0.0 else {}
	return sinal_de(f) if not f.is_empty() and not f["acesa"] else Vector3.INF


## O sinal da fila que já vai abrir e ainda não abriu, sem ninguém de pé. INF = nenhuma.
func a_abrir() -> Vector3:
	var f := por_abrir() if _quieto > 0.0 else {}
	return sinal_de(f) if not f.is_empty() and f["acesa"] else Vector3.INF


## Ele anda ali há muito tempo sem perceber como se abre.
func lembra() -> bool:
	return _quieto >= float(r["lembra_s"]) and convida() != Vector3.INF
