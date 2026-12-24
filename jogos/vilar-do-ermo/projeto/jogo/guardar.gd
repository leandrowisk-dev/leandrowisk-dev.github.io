class_name Guardar
extends RefCounted
## O save único do mundo (user://mundo.json). Grava ao lado e troca; o ilegível vira cópia, nunca some.


static func existe() -> bool:
	return FileAccess.file_exists(_r()["arquivo"])


static func gravar(d: Dictionary) -> void:
	d["versao"] = int(_r()["versao"])
	var arquivo: String = _r()["arquivo"]
	var arq := FileAccess.open(arquivo + ".novo", FileAccess.WRITE)
	if arq == null:
		push_error("Não consegui salvar: %s" % error_string(FileAccess.get_open_error()))
		return
	arq.store_string(JSON.stringify(d))
	arq.close()
	DirAccess.rename_absolute(arquivo + ".novo", arquivo)
	Eventos.jogo_salvo.emit()


## O que estava salvo, ou vazio. Arquivo estragado ou de outra versão é posto de lado.
static func ler() -> Dictionary:
	if not existe():
		return {}
	var j := JSON.new()
	if j.parse(FileAccess.get_file_as_string(_r()["arquivo"])) == OK and j.data is Dictionary \
			and int(j.data.get("versao", 0)) == int(_r()["versao"]) and j.data.get("mundo") is Dictionary and j.data.get("heroi") is Dictionary:
		return j.data
	DirAccess.rename_absolute(_r()["arquivo"], _r()["copia_do_ilegivel"])
	return {}


static func apagar() -> void:
	if existe():
		DirAccess.remove_absolute(_r()["arquivo"])


## Quem tomou o largo na versão da ponte leva a peça de couro que ganhou.
static func heranca() -> Dictionary:
	if int(Dados.progresso.get("kit", 0)) < 1:
		return {}
	var antiga: Dictionary = _r()["progresso_antigo"]["se_kit_1"]
	return {"encaixe": antiga["encaixe"], "nivel": int(antiga["nivel"]), "raridade": antiga["raridade"], "extras": {}}


static func _r() -> Dictionary:
	return Dados.tabela("rpg")["salvar"]
