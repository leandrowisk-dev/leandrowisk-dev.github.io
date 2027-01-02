extends CasoDeJornada
## Grava a mistura da sala do Almotacé cheia, com o piloto a lutar, e conta o que tocou. Quem mede o ficheiro é `medir_som.py`.
## Ao ritmo do relógio (SEM --fixed-fps: o som anda em tempo real):
## godot --headless --path projeto res://testes/medir_som.tscn -- --saida=/pasta [--gente=40] [--luta_s=40] [--semente=1]
## Depois da luta vêm dois apertos: tudo o que há de forte ao mesmo tempo, e o fim do Ofício (silêncio e estrondo) com a sala a bater.

const PILOTO := preload("res://testes/piloto.gd")

var _saiu: Array = []
var _ouve: Dictionary = {}
var _comecou := 0
## Quadros de som já gravados: é por eles que se marca a hora de cada coisa, e não pelo relógio, que se adianta à mistura.
var _gravados := 0


func _ready() -> void:
	var op := {"saida": "user://", "gente": "40", "luta_s": "40", "semente": "1"}
	for arg in OS.get_cmdline_user_args():
		var par := arg.trim_prefix("--").split("=")
		if par.size() == 2:
			op[par[0]] = par[1]
	Ator.so_regras = true
	Dados.tabela("masmorras")["cisterna"]["escondida"] = false
	await _abrir({"semente": int(op["semente"])})
	await vale_todo(12, ArvoreDePiloto.todas()["manda"], 30, 3)
	j.horda.ritmo.por_teto(int(op["gente"]))
	var m := j.atividades.masmorra
	m.escolher("cisterna")
	m.cavar()
	m.partida().merge({"sala": 4, "ordem": 0, "espelho": false, "listas": 0, "regras": []}, true)
	(j.frade as Frade).protegido = true
	var s := SonsDoJogo.new()
	add_child(s)
	s.frade = j.frade
	j._masmorra_pedida = "cisterna"
	j._entrar_na_masmorra()
	await _passos(5)
	for b in m.bandos():
		if b.fase == Bando.Fase.DORMINDO:
			b.perceber(true)
	var piloto := PILOTO.new()
	piloto.preparar(j, "misturar", int(op["semente"]), 0.65, 1.0)
	add_child(piloto)
	for bus: String in ["Master", "Musica", "Efeitos"]:
		var c := AudioEffectCapture.new()
		c.buffer_length = 4.0
		AudioServer.add_bus_effect(AudioServer.get_bus_index(bus), c)
		_ouve[bus] = [c, FileAccess.open("%s/%s.f32" % [op["saida"], bus], FileAccess.WRITE)]
	_comecou = Time.get_ticks_msec()
	Som.tocou.connect(func(n: String, db: float) -> void: _saiu.append([_na_fita(), n, db, j.camponeses.size()]))
	var sala := m.agora as SalaDaCisterna
	var tipos := ["restolha", "cepo", "feirante", "miliciano"].filter(func(x: String) -> bool: return Dados.tabela("rpg")["inimigos"].has(x))
	sala.chefe().engrossar(40.0)  # não acaba antes do fim da medida
	sala.o_par().engrossar(40.0)
	sala.chefe().vida = roundi(sala.chefe().vida_maxima * 0.6)  # e ele já manda na água
	while _t() < float(op["luta_s"]) and m.agora == sala:
		if j.camponeses.size() < int(op["gente"]):
			_boneco(tipos[randi() % tipos.size()], j.frade.position + Vector3(randf_range(-6, 6), 0, randf_range(-6, 6)), false)
		await _quadro()
	var aperto := _na_fita()
	for k in 3:  # tudo de uma vez, três vezes
		for c: Campones in j.camponeses.duplicate():
			Eventos.golpe_acertou.emit(j.frade, c, 5)
			Eventos.golpe_acertou.emit(c, j.frade, 5)
			Eventos.lacaio_estourou.emit(c.position, 3.0)
			Eventos.personagem_morreu.emit(c)
		Eventos.exercito_avancou.emit(j.frade.position, 3.0, 1.0)
		for que: String in ["mare_avisa", "agua_sobe", "agua_desce", "braseiro_acende", "braseiro_apaga", "atola", "roda_gira"]:
			Eventos.no_lugar.emit(que, j.frade.position)
		if m.agora == sala and sala.chefe() and sala.o_par():
			Eventos.golpe_anunciado.emit(sala.chefe(), 2.0, 90.0, 0.72)
			Eventos.golpe_anunciado.emit(sala.o_par(), 2.0, 90.0, 0.7)
			Eventos.investida_anunciada.emit(sala.chefe())
		await _por(2.0)
	var silencio := _na_fita()
	Eventos.trevas_calaram.emit(0.5)
	await _por(0.5)
	var estrondo := _na_fita()
	var de := _t()
	Eventos.trevas_estrondo.emit(j.frade.position, 6.0)
	var voz: AudioStreamPlayer = Som._fila[-1]
	var durou := 0.0
	while _t() < de + 2.9:
		if is_instance_valid(voz) and Som._toca.get(voz) == "necromante/estrondo" and voz.playing:
			durou = _t() - de
		await _quadro()
	for bus: String in _ouve:
		(_ouve[bus][1] as FileAccess).close()
	var f := FileAccess.open("%s/som.json" % op["saida"], FileAccess.WRITE)
	f.store_string(JSON.stringify({"aperto": aperto, "silencio": silencio, "estrondo": estrondo, "estrondo_durou": durou, "vozes": Som._vozes.size(), "saiu": _saiu, "perdidos": (_ouve["Master"][0] as AudioEffectCapture).get_discarded_frames()}))
	f.close()
	print("SOM gravado: %.1f s, %d sons" % [_t(), _saiu.size()])
	get_tree().quit()


func _t() -> float:
	return (Time.get_ticks_msec() - _comecou) / 1000.0


func _na_fita() -> float:
	return (_gravados + (_ouve["Master"][0] as AudioEffectCapture).get_frames_available()) / AudioServer.get_mix_rate()


func _por(segundos: float) -> void:
	var ate := _t() + segundos
	while _t() < ate:
		await _quadro()


func _quadro() -> void:
	await get_tree().process_frame
	for bus: String in _ouve:
		var c: AudioEffectCapture = _ouve[bus][0]
		var n := c.get_frames_available()
		if n > 0:
			_gravados += n if bus == "Master" else 0
			(_ouve[bus][1] as FileAccess).store_buffer(c.get_buffer(n).to_byte_array())
