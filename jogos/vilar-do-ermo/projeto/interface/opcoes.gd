class_name Opcoes
extends RefCounted
## As preferências do jogador neste aparelho (`user://opcoes.json`), à parte do jogo salvo: apagar o jogo não as apaga.
## Só guarda e avisa; quem as aplica é a cena principal.

signal mudou(nome: String, valor: float)

var _valores: Dictionary = {}
var _arquivo: String


func _init(arquivo := "") -> void:
	_arquivo = arquivo if arquivo != "" else Dados.tabela("opcoes")["arquivo"]
	for nome in nomes():
		_valores[nome] = float(regra(nome)["padrao"])
	if not FileAccess.file_exists(_arquivo):
		return
	var j := JSON.new()  # arquivo estragado: valem as de sempre, sem erro no registro
	if j.parse(FileAccess.get_file_as_string(_arquivo)) != OK or not j.data is Dictionary:
		return
	for nome in nomes():
		var v: Variant = (j.data as Dictionary).get(nome)
		if (v is float or v is int) and _serve(nome, float(v)):
			_valores[nome] = float(v)


static func nomes() -> Array:
	return Dados.tabela("opcoes")["opcoes"].keys()


static func regra(nome: String) -> Dictionary:
	return Dados.tabela("opcoes")["opcoes"][nome]


func valor(nome: String) -> float:
	return _valores[nome]


## Muda, avisa e grava na hora.
func por(nome: String, novo: float) -> void:
	if not _serve(nome, novo) or is_equal_approx(novo, _valores[nome]):
		return
	_valores[nome] = novo
	mudou.emit(nome, novo)
	var arq := FileAccess.open(_arquivo, FileAccess.WRITE)
	if arq == null:
		push_error("Não consegui guardar as opções: %s" % error_string(FileAccess.get_open_error()))
		return
	arq.store_string(JSON.stringify(_valores))


## Um passo a mais ou a menos, entre 0 e 1.
func andar(nome: String, passos: int) -> void:
	por(nome, clampf(snappedf(valor(nome) + float(passos) / int(Dados.tabela("opcoes")["passos"]), 0.01), 0.0, 1.0))


func _serve(nome: String, v: float) -> bool:
	var r := regra(nome)
	if not r.has("escolhas"):
		return v >= 0.0 and v <= 1.0
	return is_equal_approx(v, float(r["padrao"])) or (r["escolhas"] as Array).any(func(e: Array) -> bool: return is_equal_approx(float(e[0]), v))
