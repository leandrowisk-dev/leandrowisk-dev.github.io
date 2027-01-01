class_name Atualizador
extends Node
## Procura uma versão nova no endereço que veio no APK, baixa-a em segundo plano e confere-a. Quem a abre é o `Arranque`, da próxima vez.
## Qualquer falha é silêncio: joga-se com o que há. A pasta do servidor é feita por `estudio-jogos/atualizacao.py`.

## `novidade` mudou.
signal mudou

## "" nada a dizer; "pronta" há um pacote conferido à espera de reabrir; "instalar" a versão nova pede outro APK.
var novidade := ""

const FICHA := "versao.json"
const MAIOR_FICHA := 65536
const MAIOR_PACOTE := 1000000000
const MOTIVOS: Array[String] = ["baixar", "instalar"]
const ENTRE_VEZES_MS := 60000

var _ocupado := false
var _ultima := -ENTRE_VEZES_MS
var _conta := -1


## Uma volta inteira, se não houver já uma a correr. Chama-se a cada vez que a tela de início se abre.
func procurar() -> void:
	if not Arranque.ligado() or _ocupado or novidade == "pronta" or Time.get_ticks_msec() - _ultima < ENTRE_VEZES_MS:
		return
	_ocupado = true
	var achou := await _procurar()
	_ultima = Time.get_ticks_msec()
	_ocupado = false
	if achou != "" and achou != novidade:
		novidade = achou
		mudou.emit()


## Em plena luta não se baixa nem se grava: o pedido fica parado onde ia.
func calar(sim: bool) -> void:
	process_mode = Node.PROCESS_MODE_DISABLED if sim else Node.PROCESS_MODE_ALWAYS


func _procurar() -> String:
	var cru := await _pedir(FICHA, MAIOR_FICHA)
	var d := ler_ficha(cru)
	var fazer := o_que_fazer(d, Arranque.ajustes, Arranque.versao, Arranque.ruins())
	if fazer not in MOTIVOS or not assinada(cru, await _pedir(FICHA + ".assinatura", MAIOR_FICHA), String(Arranque.ajustes.get("chave", ""))):
		return ""
	if fazer == "instalar":
		return "instalar"
	var destino: String = Arranque.caminho(Arranque.vaga_livre())
	var parte := destino + ".parte"
	DirAccess.make_dir_recursive_absolute(Arranque.pasta)
	await _pedir(d["pacote"], d["tamanho"], parte)
	if await _confere(parte, d) and Arranque.trocar_nome(parte, destino) and Arranque.marcar(d["versao"], d["tamanho"]):
		return "pronta"
	if FileAccess.file_exists(parte):
		DirAccess.remove_absolute(parte)
	return ""


## O corpo da resposta, ou vazio. Com `para`, vai para o ficheiro. Sem thread própria: a da Godot não descansa e gasta um núcleo inteiro.
func _pedir(nome: String, limite: int, para := "") -> PackedByteArray:
	var p := HTTPRequest.new()
	p.accept_gzip = false
	p.max_redirects = 3
	p.body_size_limit = limite
	p.download_chunk_size = 65536  # por quadro: 64 KB não se sentem, e dão perto de 4 MB por segundo
	p.download_file = para
	p.timeout = 15.0 if para == "" else 0.0
	add_child(p)
	var saida := PackedByteArray()
	if p.request(String(Arranque.ajustes["endereco"]).path_join(nome), PackedStringArray(["Cache-Control: no-cache"])) == OK:
		var r: Array = await p.request_completed
		if r[0] == HTTPRequest.RESULT_SUCCESS and r[1] == 200:
			saida = r[3]
	p.queue_free()
	return saida


## Tamanho e sha256, à parte do jogo: são dezenas de MB.
func _confere(onde: String, d: Dictionary) -> bool:
	if not FileAccess.file_exists(onde) or FileAccess.get_size(onde) != d["tamanho"]:
		return false
	var soma: Array[String] = [""]
	_conta = WorkerThreadPool.add_task(func() -> void: soma[0] = FileAccess.get_sha256(onde))
	while not WorkerThreadPool.is_task_completed(_conta):
		await get_tree().process_frame
	WorkerThreadPool.wait_for_task_completion(_conta)
	_conta = -1
	return soma[0] == d["sha256"]


func _exit_tree() -> void:
	if _conta >= 0:
		WorkerThreadPool.wait_for_task_completion(_conta)
		_conta = -1


# --- a lógica, sem rede nem disco ---

## A ficha do servidor, já com os tipos certos, ou vazia se alguma coisa nela é estranha.
static func ler_ficha(cru: PackedByteArray) -> Dictionary:
	var j := JSON.new()
	if cru.is_empty() or j.parse(cru.get_string_from_ascii()) != OK or not j.data is Dictionary:
		return {}
	var d: Dictionary = j.data
	for nome: String in ["jogo", "motor", "pacote", "sha256"]:
		if not d.get(nome) is String:
			return {}
	for nome: String in ["versao", "tamanho"]:
		if not d.get(nome) is float or d[nome] < 1.0 or d[nome] > 2147483647.0:
			return {}
		d[nome] = int(d[nome])
	var pacote: String = d["pacote"]
	if d["tamanho"] > MAIOR_PACOTE or not pacote.is_valid_filename() or not pacote.ends_with(".pck") or pacote.uri_encode() != pacote or String(d["sha256"]).length() != 64:
		return {}
	return d


## "" (nada novo), "baixar" ou "instalar" (a versão é maior, mas este APK não a sabe abrir).
static func o_que_fazer(d: Dictionary, a: Dictionary, a_correr: int, ruins: Array) -> String:
	if d.is_empty() or d["jogo"] != a.get("jogo") or d["versao"] <= a_correr:
		return ""
	if d["motor"] != a.get("motor"):
		return "instalar"
	return "" if ruins.any(func(v: Variant) -> bool: return int(v) == d["versao"]) else "baixar"


## A ficha foi assinada por quem tem a chave privada? Como traz o sha256 do pacote, vale pelos dois.
static func assinada(cru: PackedByteArray, assinatura: PackedByteArray, chave: String) -> bool:
	var k := CryptoKey.new()
	if cru.is_empty() or assinatura.is_empty() or chave == "" or k.load_from_string(chave, true) != OK:
		return false
	var h := HashingContext.new()
	h.start(HashingContext.HASH_SHA256)
	h.update(cru)
	return Crypto.new().verify(HashingContext.HASH_SHA256, h.finish(), assinatura, k)
