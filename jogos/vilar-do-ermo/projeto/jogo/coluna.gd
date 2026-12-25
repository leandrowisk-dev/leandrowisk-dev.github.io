class_name Coluna
extends RefCounted
## Quem marcha para retomar uma cidade dele: sai de um ponto do campo e vai pela estrada até a praça. Longe é uma conta de
## metros; perto, um `Bando` com caminho. Chegando, fica na praça. Quando sai, com quantos e o que acontece à cidade é com
## a `Guerra`.

## `como`: "caiu" (toda na estrada), "praca" (vencida depois de chegar) ou "debandou" (foram-se embora).
signal acabou(como: String, onde: Vector3)
## Caiu gente dela, na "estrada" ou na "praca".
signal perderam(onde: String, quantos: int)

enum Fase { ESPERA, MARCHA, CHEGOU }

## O nome dela onde se marca destino.
const ID := "coluna"

var luta: Luta
var regiao: Regiao
## A quem pedir a vez de falar alto.
var recado: VezDoRecado
var fase := Fase.ESPERA
var destino := ""
var bando: Bando
var rota := PackedVector3Array()
## Ele marcou a coluna no mapa: ela vai ao encontro de quem vem.
var procurada := false
## O tempo deles está parado (jogo acabado de abrir, ou folga para quem morreu duas vezes).
var parada := false
## Metros de estrada: o caminho todo e o que já andaram.
var total := 0.0
var andou := 0.0
## Já se avisou que ela está logo ali? Uma vez por saída.
var _perto_dita := false
var _olha_em := 0.0
var _procura_em := 0.0
var _longe_da_praca := false
## Segundos de marcha nesta sessão: o segundo aviso não atropela o primeiro.
var _ha := 0.0
var _metros := PackedFloat32Array()
var _de_pe := 0
var _onde := Vector3.ZERO
var _r: Dictionary = Dados.tabela("defesas")["coluna"]
var _passada: float = Dados.tabela("resistencia")["trama"]["passo_m_s"]


func _init(da_luta: Luta, da_regiao: Regiao) -> void:
	luta = da_luta
	regiao = da_regiao


func ativa() -> bool:
	return fase in [Fase.MARCHA, Fase.CHEGOU]


func marcha() -> bool:
	return fase == Fase.MARCHA


func restam() -> int:
	return bando.restam() if bando and ativa() else 0


func onde() -> Vector3:
	return bando.vivos[0].position if bando and not bando.vivos.is_empty() else ponto(andou)


func falta_s() -> float:
	return maxf(total - andou, 0.0) / _passada


## Onde ele a alcança se for agora: ela anda enquanto ele vai.
func encontro(de: Vector3) -> Vector3:
	if fase != Fase.MARCHA or not bando.vivos.is_empty():
		return onde()
	var a_pe := float(Dados.tabela("mundo")["andar"]["velocidade_estrada"])
	var s := andou
	while s < total and ponto(s).distance_to(de) * 1.25 / a_pe > (s - andou) / _passada:
		s += 2.0
	return ponto(minf(s, total))


# --- sair ---

## Segundos de marcha do ponto à praça daquela cidade.
func tempo_ate(de: Vector3, para: String) -> float:
	return _comprimento(_caminho(de, para)) / _passada


func sair(de: Vector3, para: String, tipos: Array, forca: int, peso := Vector2.ONE) -> void:
	destino = para
	andou = 0.0
	_longe_da_praca = false
	_procura_em = 0.0
	_perto_dita = false
	_ha = 0.0
	_tracar(_caminho(de, para))
	_formar(tipos, forca, peso)
	fase = Fase.MARCHA
	_por_no_caminho()
	# lenha que ainda feche a entrada: os de casa abrem
	for l in regiao.lugares:
		for t in l.tranqueiras:
			if luta.terreno.fechadas.has(t["id"]) and Array(rota).any(func(p: Vector3) -> bool: return p.distance_to(Regiao.em3(t["c"])) < float(t["larg"])):
				luta.abrir_passagem(t["id"])
	_falar()
	Eventos.coluna_saiu.emit(para, tipos.size())


func _falar() -> void:
	if recado:
		recado.falou()


func _formar(tipos: Array, forca: int, peso: Vector2) -> void:
	bando = Bando.novo(luta, ID, Vector2.ZERO, forca)
	bando.peso = peso
	bando.acorda_a = float(_r["acorda_a_m"])
	var em_cena := int(luta.regras["limites"]["inimigos_vivos"])
	for i in tipos.size():
		bando.por(tipos[i], Vector2.ZERO, i >= em_cena)  # os de trás chegam enquanto a luta dura
		bando.membros[-1]["xp_vezes"] = float(_r["xp_vezes"])
	bando.entram_com = em_cena / 2
	_de_pe = tipos.size()


# --- o passo ---

func passo(delta: float, sem_luta: float) -> void:
	if not ativa():
		return
	_olha_em -= delta
	_ha += delta
	if _olha_em <= 0.0 and fase == Fase.MARCHA and procurada and bando.fase == Bando.Fase.LONGE:
		_olha_em = float(_r["atras_dele"]["a_cada_s"])
		_ir_atras_dele()
	if fase == Fase.MARCHA and not parada and bando.fase in [Bando.Fase.LONGE, Bando.Fase.DORMINDO]:
		andou = minf(andou + _passada * delta, total)
		_por_no_caminho()
	if not bando.vivos.is_empty():
		_onde = bando.vivos[0].position
	if fase == Fase.MARCHA and not _perto_dita and _ha > float(_r["entre_avisos_s"]) and sem_luta > 1.0 and onde().distance_to(luta.heroi_perto(onde()).position) < float(_r["avisa_perto_m"]):
		_perto_dita = true
		_falar()
		Eventos.coluna_perto.emit(bando.restam())
	bando.passo(delta, sem_luta)
	_contar_quedas()
	if fase == Fase.MARCHA and andou >= total and bando.fase != Bando.Fase.ACORDADO:
		_chegar()


## Ele marcou a coluna e vem por outro caminho: passaria sem os ver. Deixam a estrada e vão onde ele está; dali seguem para a cidade.
func _ir_atras_dele() -> void:
	var r: Dictionary = _r["atras_dele"]
	var ele := luta.heroi_perto(onde()).position
	var d := ele.distance_to(onde())
	if d > float(r["de_m"]) or d < float(r["ate_m"]) or regiao.lugar_em(Vector2(ele.x, ele.z)) != null:
		return
	var t := luta.terreno as TerrenoMundo
	# vão aonde ele estará quando se cruzarem, e não onde ele já não está
	var passo_dele := luta.heroi_perto(onde()).direcao * float(Dados.tabela("mundo")["andar"]["velocidade_estrada"])
	var adiante := ele + passo_dele * d / (passo_dele.length() + _passada)
	if t.livre(adiante, 0.45):
		ele = adiante
	var s := andou
	while s < total:
		if ponto(s).distance_to(ele) < float(r["ja_passa_a_m"]):
			return
		s += 3.0
	var ida := t.caminho(onde(), ele)
	var resto := t.caminho(ele, _parada(destino))
	if ida.size() < 2 or resto.size() < 2:
		return
	var novo := PackedVector3Array()
	for i in rota.size():
		if _metros[i] < andou - 0.5:
			novo.append(rota[i])
	novo.append(ponto(andou))
	novo.append_array(ida)
	novo.append_array(resto.slice(1))
	_tracar(novo)


## Na praça há um tempo, e ele por ali sem dar luta: vão ter com ele. Afastou-se, voltam para a praça.
func ir_a_ele(delta: float) -> void:
	if fase != Fase.CHEGOU or bando.fase not in [Bando.Fase.LONGE, Bando.Fase.DORMINDO]:
		return
	_procura_em -= delta
	var ele := luta.heroi_perto(onde()).position
	if _procura_em <= 0.0:
		_procura_em = float(_r["atras_dele"]["a_cada_s"])
		var c := (luta.terreno as TerrenoMundo).caminho(onde(), ele)
		if c.size() < 2:
			return
		_tracar(c)
		andou = 0.0
		_longe_da_praca = true
	andou = minf(andou + _passada * delta, total)
	_por_no_caminho()


func voltar_a_praca() -> void:
	if not _longe_da_praca or bando.fase == Bando.Fase.ACORDADO:
		return
	_longe_da_praca = false
	_procura_em = 0.0
	_tracar(_caminho(onde(), destino))
	andou = total
	_por_na_praca()


func _contar_quedas() -> void:
	var agora := bando.restam()
	if agora < _de_pe:
		perderam.emit("estrada" if fase == Fase.MARCHA else "praca", _de_pe - agora)
		if agora > 0:
			Eventos.coluna_encolheu.emit(agora)
	_de_pe = agora
	if agora == 0:
		_acabar("caiu" if fase == Fase.MARCHA else "praca")


func _chegar() -> void:
	fase = Fase.CHEGOU
	_por_na_praca()
	_sem_premio_maior()
	_falar()
	Eventos.coluna_chegou.emit(destino, bando.restam())


## A experiência a mais é de quem os pega na estrada.
func _sem_premio_maior() -> void:
	for m in bando.membros:
		m["xp_vezes"] = 1.0
	for c in bando.vivos:
		c.xp_vezes = 1.0


func _acabar(como: String) -> void:
	fase = Fase.ESPERA
	Eventos.coluna_acabou.emit(como, destino)
	acabou.emit(como, _onde)


## Largam tudo e vão-se embora: a guerra acabou, ou a cidade já é deles.
func debandar(segundos: float) -> void:
	if not ativa():
		return
	for c in bando.vivos:
		c.fugir(segundos)
	bando.vivos.clear()
	bando.dar_por_vencido()
	_de_pe = 0
	_acabar("debandou")


## Menos gente, sem ninguém cair: voltaram para casa. Só com a coluna fora de cena.
func deixar_ir(quantos: int) -> int:
	var foram := 0
	if ativa() and bando.fase == Bando.Fase.LONGE:
		foram = bando.dispensar(quantos)
		_de_pe = bando.restam()
	return foram


## Ele morreu ou foi embora: quem sobrou continua de onde estava.
func largar_a_luta() -> void:
	if ativa():
		bando.dormir_de_novo()


## Quer entrar em cena e a cena está cheia de gente dormindo: quantos lugares faltam.
func falta_lugar() -> int:
	return bando.falta_lugar() if ativa() else 0


# --- a estrada ---

func _caminho(de: Vector3, para: String) -> PackedVector3Array:
	return CaminhoDeEstrada.do_campo(regiao, de, regiao.lugar(para), _parada(para))


## Na praça, do lado oposto ao marco: quem volta da morte ou chega de viagem não nasce no meio deles.
func _parada(id: String) -> Vector3:
	var l := regiao.lugar(id)
	var meio := Regiao.em3(l.praca["c"])
	var marco := Regiao.em3(l.quarteiroes[0]["bau"])
	var fora := (meio - marco).normalized() * minf(float(l.praca["r"]) * 0.6, 5.0)
	return regiao.terreno.limitar(meio, meio + fora, 0.6)


func _comprimento(c: PackedVector3Array) -> float:
	var m := 0.0
	for i in c.size() - 1:
		m += c[i].distance_to(c[i + 1])
	return m


func _tracar(c: PackedVector3Array) -> void:
	rota = c
	total = _comprimento(c)
	_metros = PackedFloat32Array([0.0])
	for i in c.size() - 1:
		_metros.append(_metros[-1] + c[i].distance_to(c[i + 1]))


func ponto(s: float) -> Vector3:
	if rota.size() < 2:
		return Vector3.INF
	s = clampf(s, 0.0, total)
	var i := clampi(_metros.bsearch(s) - 1, 0, rota.size() - 2)
	return rota[i].lerp(rota[i + 1], clampf((s - _metros[i]) / maxf(_metros[i + 1] - _metros[i], 0.01), 0.0, 1.0))


## O caminho que falta, a começar de onde ela está.
func resta() -> PackedVector3Array:
	var saida := PackedVector3Array([onde()])
	for i in rota.size():
		if fase == Fase.MARCHA and _metros[i] > andou + 2.0:
			saida.append(rota[i])
	return saida


## Dois a dois, um par atrás do outro. Longe, isto é só a conta; dormindo em cena, é para onde cada um anda.
func _por_no_caminho() -> void:
	var p := ponto(andou)
	bando.posto = p
	var fila := 0
	for i in bando.membros.size():
		var m := bando.membros[i]
		if m["caiu"]:
			continue
		var s := andou - float(_r["entre_pares_m"]) * (fila / 2)
		var a := ponto(s)
		var frente := (ponto(s + 1.0) - ponto(s - 1.0)).normalized()
		var lado := frente.cross(Vector3.UP) * (0.55 if fila % 2 else -0.55)
		var q := luta.terreno.limitar(a, a + lado, 0.35)
		m["c"] = Vector2(q.x, q.z)
		m["olha"] = m["c"] + Vector2(frente.x, frente.z) * 5.0
		fila += 1
	for c in bando.vivos:
		var onde_vai: Vector2 = bando.membros[c.get_meta("lugar_no_bando")]["c"]
		c.passeio = Regiao.em3(onde_vai)
		c.passeio_m_s = _passada


## Em roda na praça, de frente para o marco. Quem espera a vez entra pelas ruas.
func _por_na_praca() -> void:
	var meio := _parada(destino)
	var marco: Vector2 = regiao.lugar(destino).quarteiroes[0]["bau"]
	bando.posto = meio
	for i in bando.membros.size():
		var q := luta.terreno.limitar(meio, meio + Vector3(1.0 + 0.8 * (i % 2), 0, 0).rotated(Vector3.UP, TAU * i / bando.membros.size()), 0.35)
		bando.membros[i]["c"] = Vector2(q.x, q.z)
		bando.membros[i]["olha"] = marco
	for c in bando.vivos:
		c.passeio = Regiao.em3(bando.membros[c.get_meta("lugar_no_bando")]["c"])


# --- guardar ---

func to_dict() -> Dictionary:
	if not ativa():
		return {}
	return {"chegou": fase == Fase.CHEGOU, "destino": destino, "andou": snappedf(andou, 0.1), "forca": bando.forca, "peso": [bando.peso.x, bando.peso.y], "gente": bando.de_pe(),
		"rota": Array(rota).map(func(p: Vector3) -> Array: return [snappedf(p.x, 0.1), snappedf(p.z, 0.1)])}


## Devolve se havia uma coluna que ainda faz sentido.
func from_dict(d: Dictionary) -> bool:
	var tipos: Array = (d.get("gente", []) as Array).filter(func(t: Variant) -> bool: return Campones.existe(t))
	var salva: Array = d.get("rota", [])
	if tipos.is_empty() or salva.size() < 2 or regiao.lugar(d.get("destino", "")) == null:
		return false
	destino = d["destino"]
	_tracar(PackedVector3Array(salva.map(func(p: Array) -> Vector3: return Vector3(float(p[0]), 0, float(p[1])))))
	var peso: Array = d.get("peso", [1.0, 1.0])
	_formar(tipos, int(d["forca"]), Vector2(float(peso[0]), float(peso[1])))
	andou = clampf(float(d["andou"]), 0.0, total)
	fase = Fase.CHEGOU if d.get("chegou", false) else Fase.MARCHA
	if fase == Fase.CHEGOU:
		_por_na_praca()
		_sem_premio_maior()
	else:
		_por_no_caminho()
	return true
