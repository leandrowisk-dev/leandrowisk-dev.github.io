extends CasoDeTeste
## Apoio dos testes de regra: partida vazia, semente fixa, camponeses parados onde o teste quiser.

const PASSO := 1.0 / 60.0
## O que regras.json traz: o teste que o troca repõe-no ao fechar.
static var MODO: String = Dados.tabela("regras")["erguer"]["modo"]

## A barra com que se testam as regras: as que a árvore só dá com ponto já estão na mão, no grau 1.
const BARRA: Array[String] = ["estilhaco", "avancar", "estalar", "cortejo"]
var p: Partida
var r: Dictionary = Dados.tabela("regras")


## `modo` = "botao" (o de sempre aqui, para o corpo ficar onde o teste o pôs) ou "sozinho" (o do jogo).
func abrir(com := {}, modo := "botao") -> void:
	r["erguer"]["modo"] = modo
	var opcoes := {"vazia": true, "semente": 11}
	opcoes.merge(com, true)
	p = Partida.nova(opcoes)
	add_child(p)
	(p.frade as Frade).habilidades.assign(BARRA)
	await passos(2)


func fechar() -> void:
	r["erguer"]["modo"] = MODO
	p.queue_free()
	await get_tree().process_frame
	await get_tree().process_frame


func passos(n: int) -> void:
	for i in n:
		await get_tree().physics_frame


## Espera em passos de física, que é o relógio das regras.
func jogar(segundos: float) -> void:
	await passos(roundi(segundos / PASSO))


## Espera a condição, até o limite. Devolve se aconteceu.
func ate(condicao: Callable, limite := 6.0) -> bool:
	for i in roundi(limite / PASSO):
		if condicao.call():
			return true
		await get_tree().physics_frame
	return condicao.call()


## Corpo pronto para uso a `longe` metros do Venâncio, sem esperar a queda.
func por_corpo(tipo: String, longe := 1.0) -> Corpo:
	var antes := p.corpos.size()
	var c := p.criar_campones(tipo, p.frade.position + Vector3(0, 0, -longe), true)
	c.apanhar(999, p.frade)
	await ate(func() -> bool: return p.corpos.size() > antes)
	await passos(2)
	return p.corpos[-1]


func erguer_ate_ficar_pronto(tipo := "restolha") -> Lacaio:
	await por_corpo(tipo)
	p.frade.pedir("erguer")
	await ate(func() -> bool: return not p.frade.preso() and not p.lacaios.is_empty() and p.lacaios[-1].pronto)
	return p.lacaios[-1]
