class_name Defesa
extends RefCounted
## O plano próprio de um lugar, por cima dos grupos que a `Conquista` já compôs. Esta base é o lugar sem plano nenhum.
## Só regra: avisa por `Eventos`. Números em defesas.json; os pontos do lugar vêm do `Preparo`.

var luta: Luta
var planta: Planta
## Os grupos de cada quarteirão (a mesma lista da `Conquista`).
var quarteiroes: Array = []
## Conquistas feitas quando o lugar se preparou, de 0 a 2.
var n := 0
## Carro fechado -> vida que resta.
var carros: Dictionary = {}
## O jogador já caiu na surpresa daqui? A frase entra no mapa.
var surpreendeu := false


func _init(da_luta: Luta, a_planta: Planta) -> void:
	luta = da_luta
	planta = a_planta


## Muda os grupos recém-compostos. `novo` = Callable(id, onde, portas) -> Bando.
func compor(os_quarteiroes: Array, conquistas: int, _forca: int, _sorte: RandomNumberGenerator, _novo: Callable) -> void:
	quarteiroes = os_quarteiroes
	n = mini(conquistas, 2)


func passo(_delta: float) -> void:
	pass


func acordou(_b: Bando) -> void:
	pass


## O sino comum não chama este grupo.
func fora_do_sino(_b: Bando) -> bool:
	return false


func aceita_refugiado(_b: Bando) -> bool:
	return true


## O grupo a que a seta leva quem ainda não começou aqui. `null` = o mais perto.
func porta_da_frente() -> Bando:
	return null


func vida_da_lenha(t: Dictionary) -> float:
	return float(t["vida"])


## `nao_reabre_s`: a linha que um estouro abriu há menos que isto não se abre com outro (Pira).
func estouro(_quem: Array[Lutador], _nao_reabre_s := 0.0) -> void:
	pass


func mira(alvo: Lutador, ponto: Vector3) -> Dictionary:
	return {"alvo": alvo, "ponto": ponto}


## Morreu: tudo o que estava pela metade se refaz.
func repovoar() -> void:
	pass


func to_dict() -> Dictionary:
	return {}


func from_dict(_d: Dictionary) -> void:
	pass


## Como a surpresa acabou, para o cartão da conquista.
func frase_do_fim() -> String:
	return ""


## O que aperta os grupos comuns deste tipo de lugar ("campo" = os encontros da estrada).
static func aperto(tipo: String) -> Dictionary:
	return (Dados.tabela("defesas")["aperto"] as Dictionary).get(tipo, {})


static func por_n(lista: Array, quantas: int) -> Variant:
	return lista[clampi(quantas, 0, lista.size() - 1)]


## Quem muda o jeito da luta aqui, conforme n: um de cada por quarteirão, a partir do `de_qual`, no grupo que `serve`.
func _trazer_especiais(de_qual: int, serve: Callable) -> void:
	var tipos: Array = por_n((Dados.tabela("defesas")[planta.tipo] as Dictionary)["especiais_por_n"], n)
	for q in range(de_qual, quarteiroes.size()):
		for i in tipos.size():
			var grupos: Array = (quarteiroes[q] as Array).filter(serve)
			if not grupos.is_empty():
				(grupos[(i + q) % grupos.size()] as Bando).trazer(tipos[i], tipos)


# --- carros de mão ---

func _fechar_carro(c: Dictionary, vida: float) -> void:
	carros[c["id"]] = vida
	(luta.terreno as TerrenoMundo).fechar(c["id"])


func _abrir_carro(id: String) -> void:
	carros.erase(id)
	luta.terreno.abrir(id)


func carro(id: String) -> Dictionary:
	for c in planta.carros:
		if c["id"] == id:
			return c
	return {}


func carro_perto(de: Vector3, ate: float) -> Dictionary:
	var melhor := {}
	for id: String in carros:
		var c := carro(id)
		var d := de.distance_to(Regiao.em3(c["c"]))
		if d <= ate:
			ate = d
			melhor = c
	return melhor


## Devolve falso se este não é um carro daqui.
func ferir_carro(id: String, quanto: float) -> bool:
	if not carros.has(id):
		return false
	var c := carro(id)
	carros[id] = float(carros[id]) - quanto
	Eventos.tranqueira_ferida.emit(id, Regiao.em3(c["c"]), maxf(float(carros[id]), 0.0) / float(c["vida"]))
	if carros[id] <= 0.0:
		_abrir_carro(id)
		Eventos.tranqueira_abriu.emit(id)
	return true


# --- grupos ---

func _dormindo(b: Bando) -> bool:
	return b.fase in [Bando.Fase.LONGE, Bando.Fase.DORMINDO] and b.restam() > 0 and not b.escondido


func _perto_de(ponto: Vector3, quais: Array) -> Bando:
	var melhor: Bando = null
	for b: Bando in quais:
		if _dormindo(b) and (melhor == null or b.posto.distance_to(ponto) < melhor.posto.distance_to(ponto)):
			melhor = b
	return melhor
