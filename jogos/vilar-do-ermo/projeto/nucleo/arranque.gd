extends Node
## Escolhe, antes de tudo o resto, que jogo se abre: o de dentro do APK ou o pacote que se baixou (`Atualizador`).
## É o primeiro dos autoloads e NÃO cita nenhuma classe do jogo: a Godot lê e monta os autoloads um a um, e o que ainda não foi lido
## quando o pacote entra já vem dele. Por isso este ficheiro e o `project.godot` são os únicos que um pacote não troca: mudá-los
## muda o `motor` e pede APK novo (`estudio-jogos/atualizacao.py`).
## Só trabalha se o APK trouxer `res://atualizacao.json`, que o `apk.py` escreve. Na web e nos testes não há, e nada disto existe.

const AJUSTES := "res://atualizacao.json"
## Fechar o jogo ainda a carregar, antes disto, é pressa de quem joga e não avaria do pacote. Perdoa-se uma vez.
const PRESSA_MS := 20000

## {"versao", "motor", "jogo", "endereco", "chave"}: o que este APK é e onde procura. Vazio = recurso desligado.
var ajustes: Dictionary = {}
## A versão que está a correr.
var versao := 0
## {"versao", "tamanho", "motor", "vaga", "arrancando", "perdoada", "ruins"}: o pacote guardado.
var estado: Dictionary = {}
## No Android fica fora da cópia de segurança do Google, que só leva 25 MB: com o pacote lá dentro o jogo salvo deixava de ser copiado.
var pasta := "user://../no_backup/atualizacao" if OS.has_feature("android") else "user://atualizacao"
var _em_uso := ""
var _chegou := false
var _adormeceu := false
var _pressa_ms := PRESSA_MS


func _init() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	if OS.has_feature("web") or not FileAccess.file_exists(AJUSTES):
		return
	ajustes = ler(AJUSTES)
	versao = numero(ajustes.get("versao"))
	estado = ler(pasta + "/estado.json")
	match decidir(estado, ajustes, _tamanho(caminho(String(estado.get("vaga", ""))))):
		"pacote":
			estado["arrancando"] = true
			if _gravar():  # sem poder deixar o aviso não se arrisca
				if ProjectSettings.load_resource_pack(caminho(estado["vaga"]), true):
					versao = numero(estado["versao"])
					_em_uso = estado["vaga"]
				else:
					_largar(true)
		"estragado":
			_largar(true)
		"largar":
			_largar(false)
	_varrer()


## O que fazer com o pacote guardado: "apk" (não há nenhum), "pacote", "estragado" (da última vez não chegou à tela de início)
## ou "largar" (o APK é mais novo, ou o ficheiro já não é o que era).
static func decidir(e: Dictionary, a: Dictionary, no_disco: int) -> String:
	var v := numero(e.get("versao"))
	if v <= 0:
		return "apk"
	if String(a.get("endereco", "")) == "" or v <= numero(a.get("versao")) or e.get("motor") != a.get("motor"):
		return "largar"
	if e.get("arrancando") == true:
		return "estragado"
	return "pacote" if no_disco > 0 and no_disco == numero(e.get("tamanho")) else "largar"


func ligado() -> bool:
	return String(ajustes.get("endereco", "")) != ""


## A tela de início está à vista: este pacote presta. Espera que ela se desenhe.
func chegou() -> void:
	if _chegou:
		return
	_chegou = true
	for i in 3:
		await get_tree().process_frame
	if _em_uso != "" and estado.get("vaga") == _em_uso:
		estado.erase("perdoada")
		estado["arrancando"] = false
		_gravar()


## O pacote conferido, já em `caminho(vaga_livre())`, abre-se da próxima vez.
func marcar(v: int, tamanho: int) -> bool:
	estado = {"versao": v, "tamanho": tamanho, "motor": ajustes["motor"], "vaga": vaga_livre(), "arrancando": false, "ruins": ruins()}
	return _gravar()


func ruins() -> Array:
	return estado["ruins"] if estado.get("ruins") is Array else []


## Duas vagas: o pacote que está a correr nunca é escrito por cima, a Godot lê dele o jogo todo.
func vaga_livre() -> String:
	return "b" if _em_uso == "a" else "a"


func caminho(vaga: String) -> String:
	return "%s/%s.pck" % [pasta, vaga] if vaga in ["a", "b"] else ""


## Fecha e abre outra vez, já no pacote novo.
func reabrir() -> void:
	OS.set_restart_on_exit(true)
	get_tree().quit()


func _notification(o_que: int) -> void:
	if _em_uso == "" or _chegou:
		return
	if o_que == NOTIFICATION_APPLICATION_PAUSED and estado.get("perdoada") != true and Time.get_ticks_msec() < _pressa_ms:
		_adormeceu = true
		estado["perdoada"] = true
		estado["arrancando"] = false
		_gravar()
	elif o_que == NOTIFICATION_APPLICATION_RESUMED and _adormeceu:
		_adormeceu = false
		estado["arrancando"] = true
		_gravar()


func _largar(ruim: bool) -> void:
	var maus := ruins()
	if ruim:
		maus.append(numero(estado.get("versao")))
	estado = {"ruins": maus}
	_gravar()


## Apaga a vaga que não serve e o que ficou a meio.
func _varrer() -> void:
	for vaga: String in ["a", "b"]:
		for resto: String in [caminho(vaga) + ".parte"] + ([] if estado.get("vaga") == vaga else [caminho(vaga)]):
			if FileAccess.file_exists(resto):
				DirAccess.remove_absolute(resto)


func _gravar() -> bool:
	DirAccess.make_dir_recursive_absolute(pasta)
	var onde := pasta + "/estado.json"
	var arq := FileAccess.open(onde + ".novo", FileAccess.WRITE)
	if arq == null or not arq.store_string(JSON.stringify(estado)):
		return false
	arq.close()
	return trocar_nome(onde + ".novo", onde)


## `DirAccess.rename_absolute` não serve: no Android passa pelo Java, que recusa a pasta `no_backup`.
static func trocar_nome(de: String, para: String) -> bool:
	return DirAccess.open("user://").rename(de, para) == OK


static func ler(onde: String) -> Dictionary:
	var j := JSON.new()
	return j.data if FileAccess.file_exists(onde) and j.parse(FileAccess.get_file_as_string(onde)) == OK and j.data is Dictionary else {}


static func numero(v: Variant) -> int:
	return int(v) if v is float or v is int else 0


static func _tamanho(onde: String) -> int:
	var arq := FileAccess.open(onde, FileAccess.READ) if onde != "" and FileAccess.file_exists(onde) else null
	return arq.get_length() if arq else 0
