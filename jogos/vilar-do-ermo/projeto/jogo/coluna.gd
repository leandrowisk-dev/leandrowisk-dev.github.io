class_name Coluna
extends RefCounted
## A retomada: uma vez por vale, gente da última cidade livre marcha pela estrada atrás dele, até a cidade que ele acabou
## de tomar. Sai logo depois da segunda conquista, com ele ainda lá: os dois andam um para o outro.
## Longe, é um ponto que anda; perto, um grupo. Quem cai na estrada falta em casa. Se chegam, ficam na praça e o
## tributo de lá para, e mais nada: conquista, conta, marco, viagem e exército nunca se perdem.

## `como`: "caiu" (toda na estrada), "praca" (vencida depois de chegar) ou "debandou" (a cidade dela foi tomada).
signal acabou(como: String, onde: Vector3)

enum Fase { ESPERA, MARCHA, CHEGOU, FEITA }

## O nome dela onde se marca destino.
const ID := "coluna"

var luta: Luta
var regiao: Regiao
var mundo: EstadoDoMundo
var conquistas: Dictionary
var fase := Fase.ESPERA
var origem := ""
var destino := ""
var bando: Bando
var rota := PackedVector3Array()
## Já se avisou que ela está logo ali? Uma vez por saída.
var _perto_dita := false
var _olha_em := 0.0
## Segundos de marcha nesta sessão: o segundo aviso não atropela o primeiro.
var _ha := 0.0
## Metros de estrada: o caminho todo e o que já andaram.
var total := 0.0
var andou := 0.0
var espera := 0.0
var _metros := PackedFloat32Array()
var _de_pe := 0
var _onde := Vector3.ZERO
var _r: Dictionary = Dados.tabela("defesas")["coluna"]


func _init(da_luta: Luta, da_regiao: Regiao, o_mundo: EstadoDoMundo, as_conquistas: Dictionary) -> void:
	luta = da_luta
	regiao = da_regiao
	mundo = o_mundo
	conquistas = as_conquistas


func ativa() -> bool:
	return fase in [Fase.MARCHA, Fase.CHEGOU]


func marcha() -> bool:
	return fase == Fase.MARCHA


## O tributo deste lugar está parado por causa dela?
func ocupa(lugar: String) -> bool:
	return fase == Fase.CHEGOU and destino == lugar


func restam() -> int:
	return bando.restam() if bando else 0


func onde() -> Vector3:
	return bando.vivos[0].position if bando and not bando.vivos.is_empty() else ponto(andou)


func passada() -> float:
	return clampf(total / float(_r["chega_em_s"]), 0.1, float(_r["passo_maximo_m_s"]))


func falta_s() -> float:
	return maxf(total - andou, 0.0) / passada()


## Onde ele a alcança se for agora: ela anda enquanto ele vai.
func encontro(de: Vector3) -> Vector3:
	if fase != Fase.MARCHA or not bando.vivos.is_empty():
		return onde()
	var a_pe := float(Dados.tabela("mundo")["andar"]["velocidade_estrada"])
	var s := andou
	while s < total and ponto(s).distance_to(de) * 1.25 / a_pe > (s - andou) / passada():
		s += 2.0
	return ponto(minf(s, total))


# --- o passo ---

## `calmo` = não há luta, dobre, chefe nem escolha pendente. A espera só conta tempo calmo.
func passo(delta: float, sem_luta: float, calmo: bool) -> void:
	match fase:
		Fase.ESPERA:
			if calmo:
				_esperar(delta)
		Fase.MARCHA, Fase.CHEGOU:
			_andar(delta, sem_luta)


func _esperar(delta: float) -> void:
	if not _r["ligada"] or mundo.conquistas() < int(_r["com_conquistas"]):
		return
	if mundo.vale_inteiro():  # não há mais de onde sair
		fase = Fase.FEITA
		return
	espera += delta
	if espera < float(_r["espera_s"]):
		return
	for id: String in conquistas:
		if mundo.tomado(id) or (conquistas[id] as Conquista).etapa != Conquista.Etapa.QUARTEIROES:
			continue
		var ultima := _ultima_tomada()
		if not _caminho(id, ultima).is_empty():
			sair(id, ultima)
			return


## A de maior força: cada conquista nova passa da anterior. (A ordem do dicionário se perde no save.)
func _ultima_tomada() -> String:
	var qual := ""
	for id: String in mundo.forcas_tomadas:
		if qual == "" or int(mundo.forcas_tomadas[id]) > int(mundo.forcas_tomadas[qual]):
			qual = id
	return qual


func sair(de: String, para: String) -> void:
	origem = de
	destino = para
	andou = 0.0
	_perto_dita = false
	_ha = 0.0
	var forca := maxi(mundo.forca(de) - int(_r["forca_menos"]), 0)
	var tipos := Bando.compor(luta.sorte, int(_r["pessoas"]), forca, int(_r["capatazes"]) > 0, [], false)
	_formar(tipos, forca)
	if luta.quer_especiais():
		for t: String in _r["especiais"]:
			bando.trazer(t, _r["especiais"])
	fase = Fase.MARCHA
	Eventos.coluna_saiu.emit(origem, destino, tipos.size())


func _formar(tipos: Array, forca: int) -> void:
	_tracar(_caminho(origem, destino))
	bando = Bando.novo(luta, "coluna", Vector2.ZERO, forca)
	bando.acorda_a = float(_r["acorda_a_m"])
	for t: String in tipos:
		bando.por(t, Vector2.ZERO)
		bando.membros[-1]["xp_vezes"] = float(_r["xp_vezes"])
	_de_pe = tipos.size()
	_por_no_caminho()
	# lenha que ainda feche a entrada dos vizinhos: os de casa abrem
	var c: Conquista = conquistas[destino]
	for t in c.planta.tranqueiras:
		if luta.terreno.fechadas.has(t["id"]) and Array(rota).any(func(p: Vector3) -> bool: return p.distance_to(Regiao.em3(t["c"])) < float(t["larg"])):
			luta.abrir_passagem(t["id"])


func _andar(delta: float, sem_luta: float) -> void:
	_olha_em -= delta
	_ha += delta
	if _olha_em <= 0.0 and fase == Fase.MARCHA and bando.fase == Bando.Fase.LONGE:
		_olha_em = float(_r["atras_dele"]["a_cada_s"])
		_ir_atras_dele()
	if fase == Fase.MARCHA and bando.fase in [Bando.Fase.LONGE, Bando.Fase.DORMINDO]:
		andou = minf(andou + passada() * delta, total)
		_por_no_caminho()
	if not bando.vivos.is_empty():
		_onde = bando.vivos[0].position
	if fase == Fase.MARCHA and not _perto_dita and _ha > float(_r["entre_avisos_s"]) and sem_luta > 1.0 and onde().distance_to(luta.heroi_perto(onde()).position) < float(_r["avisa_perto_m"]):
		_perto_dita = true
		Eventos.coluna_perto.emit(bando.restam())
	bando.passo(delta, sem_luta)
	_contar_quedas()
	if fase == Fase.MARCHA and andou >= total and bando.fase != Bando.Fase.ACORDADO:
		_chegar()


## Ele vem por outro caminho e passaria sem os ver: deixam a estrada e vão onde ele está. Dali seguem para a cidade.
## Ele é quase duas vezes mais rápido: quem não quer a luta sai da frente.
func _ir_atras_dele() -> void:
	var r: Dictionary = _r["atras_dele"]
	var ele := luta.heroi_perto(onde()).position
	var d := ele.distance_to(onde())
	if d > float(r["de_m"]) or d < float(r["ate_m"]) or regiao.lugar(origem).retangulo().grow(4.0).has_point(Vector2(ele.x, ele.z)):
		return
	var t := luta.terreno as TerrenoMundo
	# vão aonde ele estará quando se cruzarem, e não onde ele já não está
	var passo_dele := luta.heroi_perto(onde()).direcao * float(Dados.tabela("mundo")["andar"]["velocidade_estrada"])
	var adiante := ele + passo_dele * d / (passo_dele.length() + passada())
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


## Cada um que cai na estrada é um a menos em casa.
func _contar_quedas() -> void:
	var agora := bando.restam()
	for i in _de_pe - agora:
		if fase == Fase.MARCHA:
			(conquistas[origem] as Conquista).perder_um_na_estrada()
	if agora < _de_pe and agora > 0:
		Eventos.coluna_encolheu.emit(agora)
	_de_pe = agora
	if agora == 0:
		_acabar("caiu" if fase == Fase.MARCHA else "praca")


func _chegar() -> void:
	fase = Fase.CHEGOU
	_por_na_praca()
	for m in bando.membros:  # o prêmio maior é de quem os pega na estrada
		m["xp_vezes"] = 1.0
	for c in bando.vivos:
		c.xp_vezes = 1.0
	Eventos.coluna_chegou.emit(destino, bando.restam())


func _acabar(como: String) -> void:
	fase = Fase.FEITA
	Eventos.coluna_acabou.emit(como, origem if como != "praca" else destino)
	acabou.emit(como, _onde)


## A cidade de onde saíram caiu: não há por que lutar.
func debandar(segundos: float) -> void:
	if not ativa():
		return
	for c in bando.vivos:
		c.fugir(segundos)
	bando.vivos.clear()
	bando.dar_por_vencido()
	_de_pe = 0
	_acabar("debandou")


## Ele morreu ou foi embora: quem sobrou continua de onde estava.
func largar_a_luta() -> void:
	if ativa():
		bando.dormir_de_novo()


## Quer entrar em cena e a cena está cheia de gente dormindo: quantos lugares faltam.
func falta_lugar() -> int:
	if not ativa() or bando.fase != Bando.Fase.LONGE or bando.posto.distance_to(luta.heroi_perto(onde()).position) > float(Dados.tabela("mundo")["conquista"]["bando"]["monta_a"]):
		return 0
	return maxi(luta.camponeses.size() + bando.restam() - int(luta.regras["limites"]["inimigos_vivos"]), 0)


# --- a estrada ---

func _caminho(de: String, para: String) -> PackedVector3Array:
	return CaminhoDeEstrada.entre(regiao, regiao.lugar(de), regiao.lugar(para), _parada(para))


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
	if rota.is_empty():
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
		c.passeio_m_s = passada()


## Em roda na praça, de frente para o marco.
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
	return {"fase": fase, "rota": Array(rota).map(func(p: Vector3) -> Array: return [snappedf(p.x, 0.1), snappedf(p.z, 0.1)]) if marcha() else [], "espera": espera, "origem": origem, "destino": destino, "andou": andou, "forca": bando.forca if bando else 0,
		"gente": bando.membros.filter(func(m: Dictionary) -> bool: return not m["caiu"]).map(func(m: Dictionary) -> String: return m["tipo"]) if ativa() else []}


## A espera sempre recomeça: quem abre o jogo tem uns segundos antes do aviso. Save antigo não tem nada disto. Vale vencido ou cidade trocada: não há coluna.
func from_dict(d: Dictionary) -> void:
	fase = int(d.get("fase", Fase.ESPERA)) as Fase
	if not ativa():
		return
	origem = d["origem"]
	destino = d["destino"]
	var tipos: Array = (d["gente"] as Array).filter(func(t: String) -> bool: return Dados.tabela("rpg")["inimigos"].has(t))
	if regiao.lugar(origem) == null or regiao.lugar(destino) == null or mundo.tomado(origem) or not mundo.tomado(destino) or tipos.is_empty() or _caminho(origem, destino).is_empty():
		fase = Fase.FEITA
		return
	_formar(tipos, int(d["forca"]))
	var salva: Array = d.get("rota", [])
	if fase == Fase.MARCHA and salva.size() > 1:  # tinham saído da estrada atrás dele
		_tracar(PackedVector3Array(salva.map(func(p: Array) -> Vector3: return Vector3(float(p[0]), 0, float(p[1])))))
	andou = clampf(float(d["andou"]), 0.0, total)
	if fase == Fase.CHEGOU:
		_por_na_praca()
		for m in bando.membros:
			m["xp_vezes"] = 1.0
	else:
		_por_no_caminho()
