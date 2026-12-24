class_name Palco
extends Node3D
## O que todos em cena enxergam da partida: quem está em pé, os corpos, as vezes e o terreno.
##
## Existe para as dependências irem num sentido só: Lutador <- Palco <- Frade, Lacaio, Campones
## <- Grupo <- Partida. Scripts que se citam em círculo ficam presos na memória ao sair, e o
## testar.py acusa. Frade, Lacaio e Campones conhecem o Palco, nunca a Partida nem um ao outro.

enum Estado { JOGANDO, VENCENDO, VENCIDA, PERDENDO, PERDIDA }

var regras: Dictionary = Dados.tabela("regras")
var estado := Estado.JOGANDO
var frade: Lutador
var lacaios: Array[Lutador] = []
var camponeses: Array[Lutador] = []
var corpos: Array[Corpo] = []
var terreno: Terreno
## Nível, peças e treinos: de onde saem os números do Venâncio e do exército.
var heroi := Heroi.new()
var vez := Vez.new()
## Quantos lacaios de pé o Venâncio pode ter agora.
var contas_maximas := 7
## Ordem de avançar: enquanto `resta` > 0, os lacaios vão para cima de `alvo` (ou para `ponto`).
var ordem := {"resta": 0.0, "ponto": Vector3.ZERO, "alvo": null, "raio": 0.0, "dano": 1.0, "velocidade": 1.0}
## Quem o Venâncio acertou por último: os lacaios preferem bater nele também.
var foco: Lutador
## Quantos da vila já caíram nesta partida.
var quedas := 0
var _tons: Dictionary = {}
## Onde os lacaios não entram agora: {c, raio, entrada (de que lado esperam)}. Vazio = entram em tudo.
var cerca: Dictionary = {}
## Onde vai cair pedra: {c, raio}. Lacaio que não luta sai de baixo.
var perigo: Dictionary = {}
## Sorteio só das regras, para a mesma semente dar a mesma partida.
var sorte := RandomNumberGenerator.new()


func acabou() -> bool:
	return estado != Estado.JOGANDO


func avanco() -> float:
	return -frade.position.z


func zona() -> String:
	return terreno.zona(avanco())


## Quanto a mais aguentam e batem os que lutam do próprio jeito. A Jornada aperta quem ainda não caiu.
func dureza_dos_especiais() -> float:
	return 1.0


## Dá para ver este ponto na tela, com o Venâncio no meio? Quem atira de longe só mira daí. É a conta da tela deitada, a mesma
## em todo aparelho: a regra não pode mudar com a janela.
func no_quadro(p: Vector3) -> bool:
	var q: Dictionary = regras["camera"]["quadro"]
	var v := (p - frade.position).rotated(Vector3.UP, -deg_to_rad(float(regras["camera"]["volta"])))
	return absf(v.x) <= float(q["lado"]) and v.z <= float(q["perto"]) and v.z >= -float(q["longe"])


## Contas do terço ocupadas: cada lacaio de pé, ou nascendo de um chamado já pago, ocupa uma.
func contas() -> int:
	return lacaios.size()


## Sem nenhum lacaio de pé, a vila perde o medo. Antes das primeiras quedas ela ainda não sabe quem ele é.
func sem_exercito() -> bool:
	return lacaios.is_empty() and quedas >= int(regras["exercito"]["sem_lacaio_vale_apos_quedas"])


func avancando() -> bool:
	return float(ordem["resta"]) > 0.0


func dentro_da_cerca(p: Vector3) -> bool:
	return not cerca.is_empty() and p.distance_to(cerca["c"]) < float(cerca["raio"])


## Quem está fora não passa da borda; quem ficou dentro só anda para fora.
func segurar_fora(de: Vector3, ate: Vector3) -> Vector3:
	if cerca.is_empty():
		return ate
	var c: Vector3 = cerca["c"]
	var menor := minf(float(cerca["raio"]), de.distance_to(c))
	if ate.distance_to(c) >= menor or menor < 0.01:
		return ate
	return c + (ate - c).normalized() * menor if ate.distance_to(c) > 0.01 else de


## Lugar do lacaio número `i` na borda, em meia-lua do lado por onde o Venâncio entrou.
func na_borda(i: int) -> Vector3:
	var c: Vector3 = cerca["c"]
	var r := float(cerca["raio"]) + 0.8 + floorf(i / 4.0) * 1.0
	var p := c + (cerca["entrada"] as Vector3).rotated(Vector3.UP, (i % 4 - 1.5) * 0.12) * r
	return terreno.limitar(p, p, 0.35)


func ha_vaga() -> bool:
	return camponeses.size() < int(regras["limites"]["inimigos_vivos"])


func corpo_perto(de: Vector3, alcance: float) -> Corpo:
	var melhor: Corpo = null
	for c in corpos:
		var d := c.position.distance_to(de)
		if c.usavel() and d <= alcance and (melhor == null or d < melhor.position.distance_to(de)):
			melhor = c
	return melhor


## Roupa de outra cor na mesma malha. Um material por tipo, para não custar desenho a mais.
func tingir(malha: MeshInstance3D, chave: String, cor: Color) -> void:
	if not _tons.has(chave):
		var m := malha.get_active_material(0).duplicate() as BaseMaterial3D
		m.albedo_color *= cor
		_tons[chave] = m
	malha.set_surface_override_material(0, _tons[chave])


func receber_campones(c: Lutador) -> void:
	camponeses.append(c)
	add_child(c)


# --- o que muda com o lugar (a Jornada responde diferente) ---

func custo_de_erguer() -> int:
	return int(regras["erguer"]["custo_calor"])


func calor_de(corpo: Corpo) -> int:
	return roundi(corpo.calor * heroi.vezes("calor_colhido_pct"))


## Metros por segundo com o direcional todo para a frente.
func passada() -> float:
	return float(regras["venancio"]["velocidade_correr"])


## O botão Corpo sem corpo nenhum ao alcance: outra coisa para fazer aqui? Devolve se fez.
func usar_aqui() -> bool:
	return false


## O gesto pedido em `usar_aqui` chegou ao fim.
func valer_uso() -> void:
	pass


## Próximo ponto do caminho, para a seta e o piloto; `Vector3.INF` quando não há para onde ir.
func proximo_destino() -> Vector3:
	return Vector3.INF


## Bênção passageira nas lâminas (moinho).
func bonus_de_dano_do_lacaio() -> float:
	return 1.0


func dar_gume(_pct: float, _segundos: float) -> void:
	pass


## Tranqueira fechada que os lacaios podem bater: {id, c, ...}, ou vazio.
func tranqueira_perto(_de: Vector3, _ate: float) -> Dictionary:
	return {}


## O báculo não achou ninguém (pode ter batido em lenha).
func golpe_no_vazio(_onde: Vector3) -> void:
	pass


## Uma passagem fechada se abre sem ninguém bater nela.
func abrir_passagem(id: String) -> void:
	terreno.abrir(id)


func ferir_tranqueira(_id: String, _dano: int) -> void:
	pass


# --- o que a Partida faz quando alguém em cena avisa ---

func nascer_lacaio(_onde: Vector3, _olhando: Vector3, _elite := false) -> Lutador:
	return null


func confirmar_lacaio(_l: Lutador, _corpo: Corpo) -> void:
	pass


func perder_lacaio(_l: Lutador) -> void:
	pass


func erguer_todos() -> void:
	pass


func queda_na_vila(_c: Lutador) -> void:
	pass


## Quanto de vida alguém da vila perdeu agora, e pela mão de quem.
func dano_na_vila(_quanto: int, _de: Lutador) -> void:
	pass


func virar_corpo(_c: Lutador) -> void:
	pass


func mirar_em(_alvo: Lutador) -> void:
	pass


func mandar_avancar(_ponto: Vector3, _alvo: Lutador, _regra: Dictionary) -> void:
	pass


func estalar_lacaio(_regra: Dictionary, _dano: int) -> void:
	pass


func erguer_cortejo(_regra: Dictionary) -> void:
	pass


## Alguém mandou: quem está em volta dele bate mais seguido e perde o medo.
func ordenar(_quem: Lutador, _regra: Dictionary) -> void:
	pass


## Alguém chamou um morto pelo nome certo: o mais perto se solta.
func chamar_pelo_nome(_quem: Lutador, _regra: Dictionary) -> void:
	pass


## O estouro pegou estes todos de uma vez (a linha da ponte se abre).
func estouro_pegou(_quem: Array[Lutador]) -> void:
	pass


## Para onde vai a ordem de avançar: {alvo, ponto}. O lugar pode saber de um alvo melhor que o mais perto.
func mira_da_ordem(alvo: Lutador, ponto: Vector3) -> Dictionary:
	return {"alvo": alvo, "ponto": ponto}


## Há um lacaio emprestado que um erguido pode substituir?
func tem_emprestado() -> bool:
	return false


## Um chefe ferido chama gente.
func chamar_reforco(_quem: Lutador) -> void:
	pass
