class_name Regente
extends RefCounted
## Dá a vez: um evento de cada vez, nunca em cima da casa grande nem de quem já marcha, e nenhum recado grande a menos de
## 90 s do anterior (a guerra pergunta o mesmo a `VezDoRecado`). Escolhe o próximo de um saco sem repetir.
## Só o tempo jogado com sossego conta: em luta, chefe, dobre ou atividade os prazos esperam.

## Do evento de agora, para quem dá prêmios.
signal premiou(regra: Dictionary)
signal escolhe_encaixe(raridade: String)
signal ganhou_xp(quanto: float)

var luta: Luta
var guerra: Guerra
var agora: EventoDoMapa
## O que o último deixou: {id, cidade, falta}. Vazio = nada.
var rasto: Dictionary = {}
var falta_grande := 0.0
var falta_pequeno := 0.0
## Ele soltou este, à espera de vez. "" = nenhum.
var pedido := ""
## Já houve o primeiro grande, o que ensina.
var conheceu := false
## Segundos jogados quando cada um pagou por inteiro.
var pagou_em: Dictionary = {}
var tempo := 0.0
var _saco: Array = []
var _mortes: Array = []
var _tenta := 0.0
var _sorte := RandomNumberGenerator.new()
var _d: Dictionary = Dados.tabela("eventos")
var _r: Dictionary = Dados.tabela("eventos")["regente"]


func _init(da_luta: Luta, da_guerra: Guerra) -> void:
	luta = da_luta
	guerra = da_guerra
	_sorte.seed = hash(["regente", luta.sorte.seed])  # sorteio próprio: não mexe no das lutas nem no da guerra
	falta_grande = float(_r["antes_de_zerar"]["depois_de_s"])
	falta_pequeno = float(_r["pequeno_volta_s"])


# --- o que se pergunta ---

func ligado() -> bool:
	return _d["ligados"] and guerra.ligada()


## O grande que corre ou se anuncia agora.
func ha_grande() -> bool:
	return agora != null and agora.grande()


## Quem já marcha ou a casa grande acesa: nada novo por cima.
func guerra_ocupa() -> bool:
	return guerra.fase in [Guerra.Fase.MARCHAM, Guerra.Fase.TOMAM] or guerra.ultima and (guerra.tramando() or guerra.fogo.aceso())


## Os grandes já entram no sorteio? Antes de zerar, só o primeiro, para ele conhecer.
func pode_haver_grande() -> bool:
	return pedido != "" or guerra.vale or not conheceu and guerra.mundo.conquistas() >= int(_r["antes_de_zerar"]["com_cidades"])


## Ele está na zona de um evento e há para onde ir.
func alvo(de: Vector3) -> Vector3:
	return agora.alvo() if agora and agora.correndo() and agora.dentro(de) else Vector3.INF


func rotulo() -> String:
	return agora.rotulo() if agora else ""


func bandos() -> Array[Bando]:
	return agora.bandos() if agora else ([] as Array[Bando])


# --- a Fome ---

func fome_cheia(quem: Lutador) -> bool:
	return luta.comando_de(quem).heroi.fome >= int(_d["fome"]["cheia"])


## Só depois de ver um é que ele sabe soltar outro.
func pode_soltar(quem: Lutador) -> bool:
	return ligado() and conheceu and pedido == "" and not ha_grande() and fome_cheia(quem) and guerra.mundo.quantos_dele() > 0


func soltar(quem: Lutador) -> void:
	luta.comando_de(quem).heroi.fome = 0
	pedido = String(_r["antes_de_zerar"]["grande"])
	Eventos.evento_pedido.emit(pedido)


## Alguém da vila caiu em `onde`.
func queda(onde: Vector3, chao_frio: bool) -> void:
	if agora and agora.queda(onde) or chao_frio or not ligado():
		return
	var ficha := luta.comando_de(luta.heroi_perto(onde)).heroi
	var cheia := int(_d["fome"]["cheia"])
	if ficha.fome < cheia:
		ficha.fome = mini(ficha.fome + int(_d["fome"]["por_queda"]), cheia)
		if ficha.fome == cheia and conheceu:
			Eventos.fome_encheu.emit()


# --- o passo ---

func passo(delta: float, sem_luta: float, preso: bool) -> void:
	tempo += delta
	if not rasto.is_empty():
		rasto["falta"] = float(rasto["falta"]) - delta
		if rasto["falta"] <= 0.0 or not guerra.mundo.tomado(rasto["cidade"]):
			rasto = {}
	if agora:
		agora.passo(delta, sem_luta, preso)
		return
	if not ligado() or preso or sem_luta <= float(_r["sem_luta_s"]):
		return
	if pode_haver_grande():
		falta_grande = maxf(falta_grande - delta, 0.0)
	falta_pequeno = maxf(falta_pequeno - delta, 0.0)
	_tenta -= delta
	if _tenta > 0.0 or guerra_ocupa():
		return
	if pode_haver_grande() and (falta_grande <= 0.0 or pedido != ""):
		if guerra.recado.pode():
			_tenta = float(_r["tenta_de_novo_s"])
			_comecar(pedido if pedido != "" else _tirar_do_saco("grande"))
		return
	if falta_pequeno <= 0.0 and guerra.mundo.conquistas() >= int(_r["pequenos_com_cidades"]) and not (pode_haver_grande() and falta_grande < float(_r["sem_pequeno_antes_s"])):
		_tenta = float(_r["tenta_de_novo_s"])
		_comecar(_tirar_do_saco("pequeno"))


## Um de cada, embaralhados; o que não cabe agora fica no saco. "" = nenhum cabe.
func _tirar_do_saco(tamanho: String) -> String:
	var todos := (_d["eventos"] as Dictionary).keys().filter(func(id: String) -> bool:
		return _d["eventos"][id]["tamanho"] == tamanho and _d["eventos"][id]["ligado"] and not (guerra.tregua() and _d["eventos"][id]["lado"] == "gente"))
	var dentro := _saco.filter(func(id: Variant) -> bool: return id in todos)
	for volta in 2:
		for id: String in dentro:
			if _novo(id).procurar():
				return id
		# o que sobrou não cabe: enche de novo, sem tirar de lá o que esperava
		dentro = todos.filter(func(id: String) -> bool: return id not in _saco)
		_embaralhar(dentro)
		_saco.append_array(dentro)
	return ""


func _embaralhar(a: Array) -> void:
	for i in range(a.size() - 1, 0, -1):
		var k := _sorte.randi() % (i + 1)
		var x: Variant = a[i]
		a[i] = a[k]
		a[k] = x


func _novo(id: String) -> EventoDoMapa:
	var ev: EventoDoMapa
	match id:
		"transbordo":
			ev = Transbordo.new(luta, guerra, id)
		"nevoeiro":
			ev = NevoeiroDosRocadores.new(luta, guerra, id)
		_:
			ev = LumesAJanela.new(luta, guerra, id)
	ev.sorte.seed = hash([_sorte.state, id])
	return ev


## Começa este agora, se couber.
func _comecar(id: String) -> bool:
	if id == "" or agora:
		return false
	var ev := _novo(id)
	ev.inteiro = tempo - float(pagou_em.get(id, -INF)) >= float(_r["premio_inteiro_a_cada_s"])
	if not ev.procurar():
		return false
	_sorte.randi()
	_saco.erase(id)
	ev.soltou = pedido == id
	pedido = "" if ev.grande() else pedido
	_receber(ev)
	ev.comecar()
	if ev.grande():
		conheceu = true
		guerra.recado.falou()
		Eventos.evento_avisou.emit(id)
	else:
		Eventos.evento_comecou.emit(id)
	return true


func _receber(ev: EventoDoMapa) -> void:
	agora = ev
	ev.acabou.connect(_acabou)
	ev.premiou.connect(_premiou)
	ev.escolhe_encaixe.connect(_encaixe)
	ev.ganhou_xp.connect(_xp)
	ev.deu_pista.connect(_pista)


# funções e não lambdas: a lambda seguraria este objeto para sempre

func _premiou(regra: Dictionary) -> void:
	_anotar_pagamento()
	premiou.emit(regra)


func _encaixe(raridade: String) -> void:
	_anotar_pagamento()
	escolhe_encaixe.emit(raridade)


func _xp(quanto: float) -> void:
	ganhou_xp.emit(quanto)


func _pista() -> void:
	_anotar_pagamento()
	guerra.dar_pista()


func _anotar_pagamento() -> void:
	if agora.inteiro and tempo - float(pagou_em.get(agora.id, -INF)) >= float(_r["premio_inteiro_a_cada_s"]):
		pagou_em[agora.id] = tempo


func _acabou(como: String) -> void:
	var ev := agora
	agora = null
	if ev.grande():
		falta_grande = float(_r["grande_volta_s"])
		falta_pequeno = maxf(falta_pequeno, float(_r["sem_pequeno_antes_s"]))
	else:
		falta_pequeno = float(_r["pequeno_volta_s"])
	if ev is Transbordo and guerra.mundo.tomado((ev as Transbordo).cidade):
		rasto = {"id": ev.id, "cidade": (ev as Transbordo).cidade, "falta": float(ev.regra["deixa_s"])}
	if ev is LumesAJanela and como != "feito":
		guerra.soltar_raiz((ev as LumesAJanela).cidade)
	Eventos.evento_acabou.emit(ev.id, como)


func ele_morreu(quando: float) -> void:
	if agora:
		agora.ele_morreu()
	var a: Dictionary = _r["alivio"]
	_mortes = _mortes.filter(func(t: float) -> bool: return quando - t < float(a["em_s"]))
	_mortes.append(quando)
	if _mortes.size() >= int(a["mortes"]):
		_mortes.clear()
		falta_grande += float(a["espera_s"])


# --- guardar ---

func to_dict() -> Dictionary:
	return {"evento": agora.to_dict() if agora else {}, "rasto": rasto.duplicate(),
		"saco": {"restam": _saco.duplicate(), "grande": snappedf(falta_grande, 0.1), "pequeno": snappedf(falta_pequeno, 0.1), "pedido": pedido, "conheceu": conheceu,
			"pagou_em": pagou_em.duplicate(), "tempo": snappedf(tempo, 0.1), "mortes": _mortes.duplicate(), "sorte": str(_sorte.state)}}


## Depois da guerra. O que não se entende é como se não estivesse lá.
func from_dict(d: Dictionary) -> void:
	var s: Dictionary = d.get("saco", {})
	_saco = (s.get("restam", []) as Array).filter(func(id: Variant) -> bool: return (_d["eventos"] as Dictionary).has(id))
	falta_grande = float(s.get("grande", falta_grande))
	falta_pequeno = float(s.get("pequeno", falta_pequeno))
	pedido = str(s.get("pedido", "")) if (_d["eventos"] as Dictionary).has(s.get("pedido", "")) else ""
	conheceu = s.get("conheceu", false)
	pagou_em = s.get("pagou_em", {})
	tempo = float(s.get("tempo", 0.0))
	_mortes = s.get("mortes", [])
	if s.has("sorte"):
		_sorte.state = int(s["sorte"])
	rasto = d.get("rasto", {})
	if not (_d["eventos"] as Dictionary).has(rasto.get("id", "")) or guerra.regiao.lugar(str(rasto.get("cidade", ""))) == null:
		rasto = {}
	var salvo: Dictionary = d.get("evento", {})
	if (_d["eventos"] as Dictionary).has(salvo.get("id", "")):
		var ev := _novo(salvo["id"])
		if ev.from_dict(salvo):
			_receber(ev)
