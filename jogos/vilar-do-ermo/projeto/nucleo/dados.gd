extends Node
## Números do jogo (res://dados/*.json) e progresso do jogador (user://progresso.json).
## Valor de balanceamento mora no JSON, nunca escrito no meio do código.

const ARQUIVO_PROGRESSO := "user://progresso.json"
const VERSAO := 1

var progresso: Dictionary = {}
var _tabelas: Dictionary = {}
var _cenas: Dictionary = {}
## Quem precisa de quais modelos agora: {quem: [ids]}. O que ninguém mais pede é solto.
var _pedidos: Dictionary = {}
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


## Onde mora o modelo de um id: "slug" (o corpo), "slug/encaixe/nivel" (uma peça) ou "slug/objeto" (uma flecha, um ícone).
## De outra linha: "slug/linha/encaixe/malha", "slug/linha/encaixe/luz" ou "slug/linha/encaixe/nivel/cor" (ou "orm").
## Quem joga pede por id: o dia em que o arquivo mudar de pacote, só isto muda.
func caminho_de(id: String) -> String:
	var partes := id.split("/")
	var f := ficha(partes[0])
	var onde: String
	match partes.size():
		1: onde = f.get("cena", "")
		2: onde = f.get("soltos", {}).get(partes[1], f.get("imagens", {}).get(partes[1], ""))
		3: onde = f.get("kits", {}).get(partes[1], {}).get(partes[2], "")
		4: onde = f.get("linhas", {}).get(partes[1], {}).get(partes[2], {}).get(partes[3], "")
		5: onde = f.get("linhas", {}).get(partes[1], {}).get(partes[2], {}).get("niveis", {}).get(partes[3], {}).get(partes[4], "")
	if onde == "":
		push_error("Modelo fora do elenco: %s" % id)
	return onde


func modelo(id: String) -> PackedScene:
	return cena(caminho_de(id))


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


## Todos os ids de um personagem: corpo, objetos e peças. As outras linhas ficam de fora: são pedidas peça a peça (`da_linha`).
func modelos_de(slug: String) -> Array[String]:
	var f := ficha(slug)
	var ids: Array[String] = [slug]
	for nome: String in f.get("soltos", {}):
		ids.append("%s/%s" % [slug, nome])
	for encaixe: String in f.get("kits", {}):
		for n: String in f["kits"][encaixe]:
			ids.append("%s/%s/%s" % [slug, encaixe, n])
	return ids


## O que é preciso para mostrar uma peça de outra linha neste nível: a malha, as duas imagens (o nível 1 é o da malha) e a de luz.
func da_linha(slug: String, linha: String, encaixe: String, nivel: int) -> Array[String]:
	var peca: Dictionary = ficha(slug).get("linhas", {}).get(linha, {}).get(encaixe, {})
	var ids: Array[String] = []
	if peca.is_empty():
		return ids
	var base := "%s/%s/%s/" % [slug, linha, encaixe]
	ids.append(base + "malha")
	if (peca["niveis"] as Dictionary).has(str(nivel)):
		ids.append_array([base + "%d/cor" % nivel, base + "%d/orm" % nivel])
	if peca.has("luz") and not luz_da_linha(linha, encaixe, nivel).is_empty():
		ids.append(base + "luz")
	return ids


## [cor, força] com que a peça acende neste nível. [] = não acende.
func luz_da_linha(linha: String, encaixe: String, nivel: int) -> Array:
	var luzes: Dictionary = tabela("linhas").get(linha, {}).get("luz", {}).get(encaixe, {})
	var melhor := 0
	for n: String in luzes:
		if int(n) <= nivel:
			melhor = maxi(melhor, int(n))
	return luzes[str(melhor)] if melhor > 0 else []


## Modelo pelo arquivo. Fica guardado: recomeçar a partida e erguer um lacaio não leem disco.
func cena(caminho: String) -> PackedScene:
	return _arquivo(caminho) as PackedScene


func _arquivo(caminho: String) -> Resource:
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
