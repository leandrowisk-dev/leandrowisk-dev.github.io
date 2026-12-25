class_name CoresDoEvento
extends Node
## Pinta o evento e o rasto no mundo: dois canais da `Corrupcao`, a paleta nos sombreadores e a camada do `Ceu`.
## A corrupção de baixo não se toca: acabado o rasto, tudo volta a ser o que ela manda. Só mostra; quem decide é o `Regente`.

const NADA := Vector4.ZERO

var regente: Regente
var corrupcao: Corrupcao
var blocos: Blocos
var ceu: Ceu
var foco: Node3D
## Quem está pintado agora no canal do evento, e como estava ele quando se pintou.
var _pintado: EventoDoMapa
var _versao := -1
var _id := ""
## Até onde chegou, com que força tinge, e o rasto: de 0 a 1.
var _cresce := 0.0
var _tinge := 0.0
var _ceu := 0.0
var _do_rasto := ""
var _rasto := 0.0
var _postos: Dictionary = {}
var _d: Dictionary = Dados.tabela("eventos")


func _init(do_regente: Regente, a_mancha: Corrupcao, os_blocos: Blocos, o_ceu: Ceu) -> void:
	name = "CoresDoEvento"
	regente = do_regente
	corrupcao = a_mancha
	blocos = os_blocos
	ceu = o_ceu


func paleta() -> Dictionary:
	return _d["paletas"][_id] if _id != "" else {}


## Jogo aberto a meio de um evento, viagem ou foto: já como deve estar, sem esperar.
func saltar() -> void:
	for i in 3:
		_passo(1000.0)


func _process(delta: float) -> void:
	_passo(delta)


func _passo(delta: float) -> void:
	var de_uma_vez := delta > 100.0
	var parte := delta / float(_d["muda_s"])
	_passo_do_evento(parte, de_uma_vez)
	_passo_do_rasto(parte, de_uma_vez)
	_por_no_mundo()
	var quer := 0.0
	if _pintado and _pintado == regente.agora and foco and paleta().has("luz"):
		quer = _pintado.tinge() * clampf(1.0 - _pintado.distancia(foco.global_position) / float(_d["ceu_some_em_m"]), 0.0, 1.0)
	_ceu = move_toward(_ceu, quer, parte)
	if paleta().has("luz"):
		ceu.cobrir(paleta(), smoothstep(0.0, 1.0, _ceu))


func _passo_do_evento(parte: float, na_hora: bool) -> void:
	var ev := regente.agora
	if ev != _pintado:
		_cresce = move_toward(_cresce, 0.0, parte)
		_tinge = move_toward(_tinge, 0.0, parte)
		if _cresce > 0.0 or _tinge > 0.0 or _ceu > 0.0 and not na_hora:
			return
		if _pintado:
			corrupcao.apagar(Corrupcao.EVENTO)
		_pintado = ev
		_versao = -1
		_id = ev.id if ev else ""
	if ev == null:
		return
	if ev.versao != _versao:
		if _versao >= 0:  # uma janela a mais ou a menos: o resto fica como está
			corrupcao.apagar(Corrupcao.EVENTO)
		var aos_poucos := _versao < 0 and not na_hora and ev.grande()
		_versao = ev.versao
		for f in ev.formas():
			corrupcao.pintar(Corrupcao.EVENTO, f["dentro"], float(f["alem"]), 0.0, not aos_poucos)
	_cresce = move_toward(_cresce, ev.cresceu(), parte)
	_tinge = move_toward(_tinge, ev.tinge(), parte)


func _passo_do_rasto(parte: float, na_hora: bool) -> void:
	var r := regente.rasto
	var qual := str(r.get("cidade", ""))
	if qual != _do_rasto:
		_rasto = move_toward(_rasto, 0.0, parte)
		if _rasto > 0.0:
			return
		if _do_rasto != "":
			corrupcao.apagar(Corrupcao.RASTO)
		_do_rasto = qual
		if qual != "":
			var alem := float(_d["eventos"][r["id"]]["deixa_raio_m"])
			corrupcao.pintar(Corrupcao.RASTO, corrupcao.regiao.lugar(qual).retangulo(), alem, alem * 0.4, na_hora)
	elif qual != "" and not corrupcao.pintando():
		_rasto = move_toward(_rasto, 1.0, parte)


## A paleta toda em seis números para os sombreadores. Só manda o que mudou.
func _por_no_mundo() -> void:
	var p := paleta()
	if p.is_empty():
		for u: String in ["ev_chao", "ev_brilho", "ev_mais", "ev_cresce"]:
			_mandar(u, NADA)
	else:
		var chao := Color(p["chao"] as String)
		var brilho := Color(p["brilho"] as String) * float(p.get("brilha", 0.0))
		var alem := 1.0
		for f in _pintado.formas():
			alem = float(f["alem"])
		_mandar("ev_chao", Vector4(chao.r, chao.g, chao.b, float(p["tinge"]) * _tinge))
		_mandar("ev_brilho", Vector4(brilho.r, brilho.g, brilho.b, TAU / float(p["pulso_s"]) if float(p["pulso_s"]) > 0.0 else 0.0))
		_mandar("ev_mais", Vector4(p["tira_mancha"], float(p["apaga_janelas"]) * _tinge, float(p["copas_nuas"]) * _tinge, float(p["janelas_dele"]) * _tinge))
		_mandar("ev_cresce", Vector4(_cresce, alem / float(p["borda_m"]), 0, 0))
	_mandar("ra_mancha", _rasto)


func _mandar(qual: String, v: Variant) -> void:
	if not _postos.has(qual) or _postos[qual] != v:
		_postos[qual] = v
		blocos.tingir(qual, v)
