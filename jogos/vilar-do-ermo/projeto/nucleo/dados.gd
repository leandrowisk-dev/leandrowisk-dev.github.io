extends Node
## Números do jogo (res://dados/*.json) e progresso do jogador (user://progresso.json).
## Valor de balanceamento mora no JSON, nunca escrito no meio do código.

const ARQUIVO_PROGRESSO := "user://progresso.json"
const VERSAO := 1

var progresso: Dictionary = {}
var _tabelas: Dictionary = {}
var _cenas: Dictionary = {}
## Modelos lidos do disco no meio do jogo, depois do aquecimento (deveria ficar vazio).
var atrasados: Array[String] = []
var aqueceu := false


func _ready() -> void:
	carregar_progresso()


## Tabela de res://dados/<nome>.json. Lê uma vez e guarda.
func tabela(nome: String) -> Dictionary:
	if not _tabelas.has(nome):
		_tabelas[nome] = _ler("res://dados/%s.json" % nome)
	return _tabelas[nome]


## Ficha técnica de um personagem do elenco (arquivo, velocidades, tempo dos golpes, kits).
func ficha(slug: String) -> Dictionary:
	return tabela("elenco").get(slug, {})


## Modelo de personagem. Fica guardado: recomeçar a partida e erguer um lacaio não leem disco.
func cena(caminho: String) -> PackedScene:
	if not _cenas.has(caminho):
		if aqueceu:
			atrasados.append(caminho)
		_cenas[caminho] = load(caminho)
	return _cenas[caminho]


func carregar_progresso() -> void:
	progresso = {"versao": VERSAO}
	if FileAccess.file_exists(ARQUIVO_PROGRESSO):
		progresso.merge(_ler(ARQUIVO_PROGRESSO), true)


func salvar_progresso() -> void:
	# grava ao lado e troca: se o app fechar no meio, o progresso antigo continua inteiro
	var parcial := ARQUIVO_PROGRESSO + ".novo"
	var arq := FileAccess.open(parcial, FileAccess.WRITE)
	if arq == null:
		push_error("Não consegui salvar o progresso: %s" % error_string(FileAccess.get_open_error()))
		return
	arq.store_string(JSON.stringify(progresso))
	arq.close()
	DirAccess.rename_absolute(parcial, ARQUIVO_PROGRESSO)
	Eventos.jogo_salvo.emit()


func _ler(caminho: String) -> Dictionary:
	if not FileAccess.file_exists(caminho):
		push_error("Arquivo de dados não existe: %s" % caminho)
		return {}
	var lido: Variant = JSON.parse_string(FileAccess.get_file_as_string(caminho))
	if lido is Dictionary:
		return lido
	push_error("JSON inválido: %s" % caminho)
	return {}
