class_name Dificuldade
extends RefCounted
## As dificuldades que o jogador escolhe (`dados/dificuldade.json`). Só lê a tabela: quem as aplica é a `Jornada`, e quem nasce
## pergunta a `Palco.medida()`. Nada aqui muda sozinho.


static func existe(id: Variant) -> bool:
	return id is String and _niveis().has(id)


static func padrao() -> String:
	return Dados.tabela("dificuldade")["padrao"]


## Os números de uma dificuldade; id que este jogo não conhece vale a de sempre.
static func de(id: String) -> Dictionary:
	return _niveis()[id if existe(id) else padrao()]


## Da mais leve para a mais dura.
static func todas() -> Array:
	return _niveis().keys()


static func nome(id: String) -> String:
	return de(id)["nome"]


## A logo abaixo desta, ou "" se já é a mais leve.
static func mais_leve(id: String) -> String:
	var i := todas().find(id)
	return todas()[i - 1] if i > 0 else ""


static func _niveis() -> Dictionary:
	return Dados.tabela("dificuldade")["niveis"]
