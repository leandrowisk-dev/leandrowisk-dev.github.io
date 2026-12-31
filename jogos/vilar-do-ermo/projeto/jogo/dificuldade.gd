class_name Dificuldade
extends RefCounted
## As dificuldades que o jogador escolhe (`dados/dificuldade.json`): as de sempre e os Tormentos, que se abrem com os degraus das
## Ondas. Só lê a tabela: quem as aplica é a `Jornada`, e quem nasce pergunta a `Palco.medida()`. Nada aqui muda sozinho.
## `degrau` = o mais alto que o herói pode jogar (`Heroi.degrau_aberto`): os de baixo contam como vencidos.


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


## As que não pedem nada: são as que se escolhem para um herói novo.
static func de_sempre() -> Array:
	return todas().filter(func(id: String) -> bool: return not e_tormento(id))


static func tormentos() -> Array:
	return todas().filter(e_tormento)


static func e_tormento(id: String) -> bool:
	return existe(id) and de(id).has("pede")


## O degrau das Ondas que a abre; 0 = nenhum.
static func pede(id: String) -> int:
	return int(de(id)["pede"]["degrau"]) if e_tormento(id) else 0


static func aberta(id: String, degrau: int) -> bool:
	return existe(id) and pede(id) < maxi(degrau, 1)


## O próximo Tormento por abrir, ou "" se já tem todos.
static func proxima(degrau: int) -> String:
	for id: String in tormentos():
		if not aberta(id, degrau):
			return id
	return ""


## O maior Tormento aberto, ou "".
static func maior_tormento(degrau: int) -> String:
	var abertos := tormentos().filter(func(id: String) -> bool: return aberta(id, degrau))
	return abertos[-1] if not abertos.is_empty() else ""


## A que vale para o que veio de um save: desconhecida, a de sempre; fechada, a mais dura das que não pedem nada.
static func que_vale(id: Variant, degrau: int) -> String:
	if not existe(id):
		return padrao()
	return id if aberta(id, degrau) else de_sempre()[-1]


## Um degrau das Ondas paga como a dificuldade que ele já exige: a do Normal até ao que abre o Tormento 1, e assim por diante.
static func do_degrau(d: int) -> String:
	var qual := maior_tormento(d)
	return qual if qual != "" else padrao()


## O maior Poder desta dificuldade: no que cai, nos prêmios e na banca. No Ferreiro conta o do maior Tormento aberto.
static func teto_do_poder(id: String) -> int:
	return int(de(id)["poder"]["teto"]) if de(id).has("poder") else int(Dados.tabela("rpg")["itens"]["poder"]["maximo_no_normal"])


static func _niveis() -> Dictionary:
	return Dados.tabela("dificuldade")["niveis"]
