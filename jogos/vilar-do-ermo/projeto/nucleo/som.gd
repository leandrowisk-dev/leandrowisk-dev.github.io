extends Node
## Toca res://sons/<nome>.wav (ou .ogg). Varia um pouco o tom para não soar repetido.
## A música são laços que sobem e descem por cima uns dos outros; quem escolhe é `interface/musica_do_jogo.gd`.
## O ambiente de um lugar (`ambiente_*`) é um laço igual, mas obedece ao volume dos efeitos: quem cala a música continua a ouvir onde está.

## Cada som que sai, com o volume. Para contar e medir; quem joga não precisa dele.
signal tocou(nome: String, volume_db: float)

const VOZES := 12
## Quantas cópias do mesmo som podem soar juntas. A que passa disto toma o lugar da mais antiga: 40 inimigos não enchem as vozes de golpes.
const IGUAIS := 4
## Os que avisam de um perigo (bote, flecha, ordem, nome, linha, pedra): outro som nunca os corta a meio.
const AVISOS: Array[String] = ["dano", "alerta", "arco", "reza", "grito_da_linha", "grito", "corno", "sino_rebate", "pedrisco", "mato", "mare_avisa", "balanca", "tenaz_abre", "ferro_corre"]
## Com a sala cheia, cada som comum entra mais baixo por cada voz que já soa além destas: muitos picos juntos passavam do máximo e
## distorciam. Os avisos e os inteiros não baixam. É aqui, e não num limitador, porque na web os efeitos de barramento não chegam aos sons curtos.
const CABEM_A_VONTADE := 3
const MENOS_DB_POR_VOZ := 1.0
const MENOS_DB_NO_MAXIMO := 7.0
const MUSICA := &"Musica"
const EFEITOS := &"Efeitos"
## Quatro golpes fortes juntos passavam do máximo e distorciam. Igual nos dois, para a música e os efeitos ficarem como estavam entre si.
const FOLGA_DB := -6.0
## Quantos segundos tem o laço de cada música. O que o arquivo traz a mais é a entrada (ver `sons.py`).
const LACOS := {"musica_calma": 160.0, "musica_luta": 64.0, "musica_chefe": 64.0, "musica_ondas": 64.0 / 3.0, "ambiente_cisterna": 40.0}
## Meia amostra a mais: a Godot corta a fração, e sem isto a volta caía às vezes uma amostra ao lado.
const MEIA_AMOSTRA := 0.5 / 32064.0
## Com o jogo parado a música fica ao fundo.
const NA_PAUSA := 0.5
const PAUSA_EM_S := 0.6

var _vozes: Array[AudioStreamPlayer] = []
var _cache: Dictionary = {}
## A que tocou há mais tempo vem primeiro; e o nome do que cada uma toca.
var _fila: Array[AudioStreamPlayer] = []
var _toca: Dictionary = {}
## Os que tocam até ao fim como os avisos, a pedido de quem os chama (o fim de uma Ultimate).
var _inteiros: Array[String] = []
## Os que têm várias gravações: "golpe" = golpe_1, golpe_2, golpe_3. E qual tocou da última vez.
var _gravacoes: Dictionary = {}
var _ultima: Dictionary = {}
## Por música: {voz, agora, alvo, por_s, parou}. Força de 0 a 1; `parou` = onde estava quando se calou.
var _musicas: Dictionary = {}
var _fundo := 1.0
## O volume pedido em cada barramento, e o silêncio antes de um golpe grande: por quanto mais, e quanto está fechado.
var _pedido: Dictionary = {}
var _silencio_s := 0.0
var _fechado := 0.0
const CALA_EM_S := 0.1
## Sons lidos do disco no meio do jogo, depois do aquecimento (deveria ficar vazio).
var atrasados: Array[String] = []
var _aqueceu := false


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_barramentos()
	for i in VOZES:
		_nova_voz()


func _nova_voz() -> AudioStreamPlayer:
	var voz := AudioStreamPlayer.new()
	voz.bus = EFEITOS
	add_child(voz)
	_vozes.append(voz)
	_fila.append(voz)
	return voz


# --- volume (a tela de opções chama estas duas) ---

## De 0 a 1; 0 = mudo. A meio soa a metade, por isso o quadrado.
func volume_da_musica(v: float) -> void:
	_volume(MUSICA, v)


func volume_dos_efeitos(v: float) -> void:
	_volume(EFEITOS, v)


func _volume(barramento: StringName, v: float) -> void:
	_pedido[barramento] = clampf(v, 0.0, 1.0)
	_por_volume(barramento)


func _por_volume(barramento: StringName) -> void:
	var i := AudioServer.get_bus_index(barramento)
	var v: float = _pedido[barramento] * (1.0 - _fechado)
	AudioServer.set_bus_mute(i, v <= 0.0)
	AudioServer.set_bus_volume_db(i, linear_to_db(maxf(v * v, 0.0001)) + FOLGA_DB)


func _barramentos() -> void:
	for nome: StringName in [MUSICA, EFEITOS]:
		if AudioServer.get_bus_index(nome) < 0:
			AudioServer.add_bus()
			AudioServer.set_bus_name(AudioServer.bus_count - 1, nome)
			AudioServer.set_bus_send(AudioServer.bus_count - 1, &"Master")
		_volume(nome, 1.0)


## Os sons de todos: os da pasta. Os de cada classe estão na pasta dela, e quem os pede é a ficha (`SonsDoJogo.nomes_da_classe`).
func nomes() -> Array[String]:
	var saida: Array[String] = []
	for arquivo in ResourceLoader.list_directory("res://sons"):
		if arquivo.get_extension() in ["ogg", "wav"]:
			saida.append(arquivo.get_basename())
	return saida


## Uma das gravações, nunca a mesma duas vezes seguidas; ou o próprio nome, se só há uma.
func _uma_de(nome: String) -> String:
	if _gravacoes.is_empty():
		for n in nomes():
			if n[-1].is_valid_int() and n[-2] == "_":
				_gravacoes.get_or_add(n.left(-2), []).append(n)
	if not _gravacoes.has(nome):
		return nome
	var quais: Array = _gravacoes[nome]
	var i := (int(_ultima.get(nome, 0)) + randi_range(1, maxi(quais.size() - 1, 1))) % quais.size()
	_ultima[nome] = i
	return quais[i]


## Lê e entrega ao navegador antes da hora: na web o primeiro toque de cada som copia o som inteiro.
func aquecer(nome: String) -> void:
	_aqueceu = false
	var som := _buscar(nome)
	# a música não: aberta e copiada inteira seriam 120 MB
	if som and not LACOS.has(nome) and OS.has_feature("web") and som.can_be_sampled() and not AudioServer.is_stream_registered_as_sample(som):
		AudioServer.register_stream_as_sample(som)
	_aqueceu = true


## Tudo se cala por tantos segundos, e volta de uma vez: o que vier a seguir ouve-se mais.
func silencio(segundos: float) -> void:
	_silencio_s = segundos


func _passo_do_silencio(delta: float) -> void:
	if _silencio_s <= 0.0 and _fechado == 0.0:
		return
	_silencio_s -= delta
	_fechado = move_toward(_fechado, 1.0, delta / CALA_EM_S) if _silencio_s > 0.0 else 0.0
	for barramento: StringName in [MUSICA, EFEITOS]:
		_por_volume(barramento)


## `tom`: 1 = como foi gravado; menos, mais grave.
func tocar(nome: String, volume_db := 0.0, variacao := 0.08, tom := 1.0) -> void:
	var som := _buscar(_uma_de(nome))
	if som == null:
		return
	var voz := _voz_para(nome)
	if voz == null:
		return
	_fila.erase(voz)
	_fila.append(voz)
	var juntos := 0 if _nao_se_corta(nome) else _vozes.filter(func(v: AudioStreamPlayer) -> bool: return v.playing).size() - CABEM_A_VONTADE
	_toca[voz] = nome
	voz.stream = som
	voz.volume_db = volume_db - clampf(juntos * MENOS_DB_POR_VOZ, 0.0, MENOS_DB_NO_MAXIMO)
	voz.pitch_scale = tom * randf_range(1.0 - variacao, 1.0 + variacao)
	voz.play()
	tocou.emit(nome, volume_db)


## A mais antiga que não esteja a meio de um aviso. Com avisos em todas, o som comum cala-se e o aviso ganha uma voz a mais,
## que se solta quando sobra.
func _voz_para(nome: String) -> AudioStreamPlayer:
	for voz in _fila.duplicate():
		if _fila.size() > VOZES and not voz.playing:
			_fila.erase(voz)
			_vozes.erase(voz)
			_toca.erase(voz)
			voz.queue_free()
	if not _nao_se_corta(nome):
		var iguais := _fila.filter(func(v: AudioStreamPlayer) -> bool: return v.playing and _toca.get(v, "") == nome)
		if iguais.size() >= IGUAIS:
			return iguais[0]
	for voz in _fila:
		if not voz.playing or not _nao_se_corta(_toca.get(voz, "")):
			return voz
	return _nova_voz() if _nao_se_corta(nome) else null


## Daqui em diante, este som nunca é cortado a meio.
func nao_cortar(nome: String) -> void:
	if nome not in _inteiros:
		_inteiros.append(nome)


func _nao_se_corta(nome: String) -> bool:
	return nome in AVISOS or nome in _inteiros


# --- música ---

## Leva a música até este volume (dB) em `em_s`; -80 cala. `de_s`: em que segundo do laço começa, se estava calada; -1 = onde parou.
## `com`: uma que já toca, de que esta é camada: começa no mesmo ponto dela, para baterem juntas.
func musica(nome: String, volume_db: float, em_s: float, de_s := -1.0, com := "") -> void:
	var som := _buscar(nome)
	if som == null:
		return
	if not _musicas.has(nome):
		var nova := AudioStreamPlayer.new()
		nova.bus = EFEITOS if nome.begins_with("ambiente") else MUSICA
		nova.stream = som
		# na web os outros sons são copiados para o navegador; a música, comprida, é lida aos poucos
		nova.playback_type = AudioServer.PLAYBACK_TYPE_STREAM
		nova.volume_linear = 0.0
		add_child(nova)
		_musicas[nome] = {"voz": nova, "agora": 0.0, "alvo": 0.0, "por_s": 1.0, "parou": 0.0}
	var m: Dictionary = _musicas[nome]
	var voz: AudioStreamPlayer = m["voz"]
	m["alvo"] = 0.0 if volume_db <= -80.0 else db_to_linear(volume_db)
	m["por_s"] = absf(float(m["alvo"]) - float(m["agora"])) / maxf(em_s, 0.01)
	if m["alvo"] > 0.0 and not voz.playing:
		voz.volume_linear = 0.0
		AudioServer.lock()  # entre ver onde a outra vai e começar esta, o som não anda
		if com != "":
			de_s = maxf(onde_vai(com), 0.0)
		voz.play(_entrada(nome) + fposmod(float(m["parou"]) if de_s < 0.0 else de_s, float(LACOS[nome])))
		AudioServer.unlock()


## Em que segundo do laço está, ou -1 se calada.
func onde_vai(nome: String) -> float:
	if not _musicas.has(nome) or not (_musicas[nome]["voz"] as AudioStreamPlayer).playing:
		return -1.0
	return fposmod((_musicas[nome]["voz"] as AudioStreamPlayer).get_playback_position() - _entrada(nome), float(LACOS[nome]))


## A força de agora, de 0 a 1 (sem a pausa nem o volume das opções).
func forca_da_musica(nome: String) -> float:
	return float(_musicas[nome]["agora"]) if _musicas.has(nome) else 0.0


func _entrada(nome: String) -> float:
	return _buscar(nome).get_length() - float(LACOS[nome])


func _process(delta: float) -> void:
	if not get_tree().paused or _silencio_s <= 0.0:
		_passo_do_silencio(delta)
	_fundo = move_toward(_fundo, NA_PAUSA if get_tree().paused else 1.0, delta / PAUSA_EM_S)
	for nome: String in _musicas:
		var m: Dictionary = _musicas[nome]
		var voz: AudioStreamPlayer = m["voz"]
		if not voz.playing:
			continue
		m["agora"] = move_toward(float(m["agora"]), float(m["alvo"]), float(m["por_s"]) * delta)
		voz.volume_linear = float(m["agora"]) * _fundo
		if m["agora"] == 0.0 and m["alvo"] == 0.0:
			m["parou"] = onde_vai(nome)
			voz.stop()


func calar() -> void:
	for voz in _vozes:
		voz.stop()
	for m: Dictionary in _musicas.values():
		m["agora"] = 0.0
		m["alvo"] = 0.0
		(m["voz"] as AudioStreamPlayer).stop()


func _buscar(nome: String) -> AudioStream:
	if not _cache.has(nome):
		_cache[nome] = null
		if _aqueceu:
			atrasados.append(nome)
		for ext: String in ["ogg", "wav"]:
			var caminho := ("%s.%s" if nome.begins_with("res://") else "res://sons/%s.%s") % [nome, ext]
			if ResourceLoader.exists(caminho):
				_cache[nome] = load(caminho)
				if LACOS.has(nome):  # aqui, e não no .import, que não vai para o git
					(_cache[nome] as AudioStreamOggVorbis).loop = true
					(_cache[nome] as AudioStreamOggVorbis).loop_offset = _entrada(nome) + MEIA_AMOSTRA
				break
		if _cache[nome] == null:
			push_warning("Som não encontrado: %s" % nome)
	return _cache[nome]
