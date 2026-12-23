extends Node
## Toca res://sons/<nome>.wav (ou .ogg). Varia um pouco o tom para não soar repetido.

const VOZES := 12

var _vozes: Array[AudioStreamPlayer] = []
var _cache: Dictionary = {}
var _proxima := 0
var _musica: AudioStreamPlayer


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	for i in VOZES:
		var voz := AudioStreamPlayer.new()
		add_child(voz)
		_vozes.append(voz)
	_musica = AudioStreamPlayer.new()
	add_child(_musica)


func tocar(nome: String, volume_db := 0.0, variacao := 0.08) -> void:
	var som := _buscar(nome)
	if som == null:
		return
	var voz := _vozes[_proxima]
	_proxima = (_proxima + 1) % VOZES
	voz.stream = som
	voz.volume_db = volume_db
	voz.pitch_scale = randf_range(1.0 - variacao, 1.0 + variacao)
	voz.play()


func musica(nome: String, volume_db := -10.0) -> void:
	_musica.stream = _buscar(nome)
	_musica.volume_db = volume_db
	if _musica.stream:
		_musica.play()


func calar() -> void:
	for voz in _vozes:
		voz.stop()
	_musica.stop()


func _buscar(nome: String) -> AudioStream:
	if not _cache.has(nome):
		_cache[nome] = null
		for ext: String in ["ogg", "wav"]:
			var caminho := "res://sons/%s.%s" % [nome, ext]
			if ResourceLoader.exists(caminho):
				_cache[nome] = load(caminho)
				break
		if _cache[nome] == null:
			push_warning("Som não encontrado: %s" % nome)
	return _cache[nome]
