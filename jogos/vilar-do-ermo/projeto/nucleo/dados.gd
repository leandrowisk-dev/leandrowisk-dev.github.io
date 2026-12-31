extends Node
## Números do jogo (res://dados/*.json) e progresso do jogador (user://progresso.json).
## Valor de balanceamento mora no JSON, nunca escrito no meio do código.

const ARQUIVO_PROGRESSO := "user://progresso.json"
const VERSAO := 1

var progresso: Dictionary = {}
var _tabelas: Dictionary = {}
var _cenas: Dictionary = {}
var _montados: Dictionary = {}
## Quem precisa de quais modelos agora: {quem: [ids]}. O que ninguém mais pede é solto.
var _pedidos: Dictionary = {}
## Modelos lidos do disco no meio do jogo, depois do aquecimento (deveria ficar vazio).
var atrasados: Array[String] = []
var aqueceu := false


func _ready() -> void:
	Estilo.vestir_o_jogo()  # antes de qualquer tela
	carregar_progresso()


## Tabela de res://dados/<nome>.json. Lê uma vez e guarda.
func tabela(nome: String) -> Dictionary:
	if not _tabelas.has(nome):
		_tabelas[nome] = _ler("res://dados/%s.json" % nome)
	return _tabelas[nome]


## A tabela existe? Já lida, ou em ficheiro.
func ha(nome: String) -> bool:
	return _tabelas.has(nome) or FileAccess.file_exists("res://dados/%s.json" % nome)


## Ficha técnica de um personagem do elenco (arquivo, velocidades, tempo dos golpes, kits).
func ficha(slug: String) -> Dictionary:
	return tabela("elenco").get(slug, {})


## Onde mora o modelo de um id: "slug" (o corpo), "slug/encaixe/nivel" (uma peça) ou "slug/objeto" (uma flecha, um ícone).
## Quem joga pede por id: o dia em que o arquivo mudar de pacote, só isto muda.
func caminho_de(id: String) -> String:
	var partes := id.split("/")
	var f := ficha(partes[0])
	var onde: String
	match partes.size():
		1: onde = f.get("cena", "")
		2: onde = f.get("soltos", {}).get(partes[1], f.get("imagens", {}).get(partes[1], ""))
		3: onde = f.get("kits", {}).get(partes[1], {}).get(partes[2], "")
	if onde == "":
		push_error("Modelo fora do elenco: %s" % id)
	return onde


func modelo(id: String) -> PackedScene:
	return cena(caminho_de(id))


## Uma peça de kit. Não fica guardada: só pesa na memória de vídeo enquanto alguém a veste. As cinquenta juntas eram um terço dela.
## Vestir é nas telas, com o jogo parado: reler o arquivo ali não prende a luta, e o sombreador já ficou montado no aquecimento.
func peca(id: String) -> PackedScene:
	var caminho := caminho_de(id)
	return _cenas[caminho] if _cenas.has(caminho) else load(caminho)


func imagem(id: String) -> Texture2D:
	return _arquivo(caminho_de(id)) as Texture2D


## `quem` (uma região, uma sala) passa a precisar destes modelos, e só destes: lê os que faltam e solta os que ninguém mais pede.
## O que foi lido sem pedido de ninguém (`modelo` direto) fica até o fim, como sempre.
func precisar(quem: String, ids: Array[String]) -> void:
	var antes: Array[String] = _pedidos.get(quem, [] as Array[String])
	_pedidos[quem] = ids.duplicate()
	for id in ids:
		var caminho := caminho_de(id)
		if caminho != "" and not _cenas.has(caminho):
			_cenas[caminho] = load(caminho)
	for id in antes:
		if not _pedidos.values().any(func(l: Array[String]) -> bool: return id in l):
			_cenas.erase(caminho_de(id))


## `quem` saiu de cena.
func dispensar(quem: String) -> void:
	precisar(quem, [] as Array[String])
	_pedidos.erase(quem)


## Todos os ids de um personagem: corpo, objetos e peças.
func modelos_de(slug: String) -> Array[String]:
	var f := ficha(slug)
	var ids: Array[String] = [slug]
	for nome: String in f.get("soltos", {}):
		ids.append("%s/%s" % [slug, nome])
	for encaixe: String in f.get("kits", {}):
		for n: String in f["kits"][encaixe]:
			ids.append("%s/%s/%s" % [slug, encaixe, n])
	return ids


## Modelo pelo arquivo. Fica guardado: recomeçar a partida e erguer um lacaio não leem disco.
func cena(caminho: String) -> PackedScene:
	return _arquivo(caminho) as PackedScene


func _arquivo(caminho: String) -> Resource:
	if not _cenas.has(caminho):
		if aqueceu:
			atrasados.append(caminho)
		_cenas[caminho] = load(caminho)
	return _cenas[caminho]


## O que se monta de vários arquivos: `montar` só corre na primeira vez.
func uma_vez(nome: String, montar: Callable) -> Variant:
	if not _montados.has(nome):
		if aqueceu:
			atrasados.append(nome)
		_montados[nome] = montar.call()
	return _montados[nome]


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
