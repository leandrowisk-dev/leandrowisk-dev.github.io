class_name Palco
extends Node3D
## O que todos em cena enxergam da partida: quem está em pé, os corpos, as vezes e o terreno.
##
## Existe para as dependências irem num sentido só: Lutador <- Palco <- Frade, Lacaio, Campones
## <- Grupo <- Partida. Scripts que se citam em círculo ficam presos na memória ao sair, e o
## testar.py acusa. Frade, Lacaio e Campones conhecem o Palco, nunca a Partida nem um ao outro.
##
## Heróis: cada um tem um `Comando`. `meu` é o deste aparelho, e `frade`, `heroi`, `ordem`, `foco` e `contas_maximas` são
## atalhos para ele: o único ponto que sabe quem está jogando aqui. Regra de inimigo, lacaio ou lugar pergunta por
## `heroi_perto`, `e_heroi`, `comando_de` ou pelo `dono`, nunca pelo `frade`.

enum Estado { JOGANDO, VENCENDO, VENCIDA, PERDENDO, PERDIDA }

var regras: Dictionary = Dados.tabela("regras")
var estado := Estado.JOGANDO
var meu := Comando.new()
var comandos: Array[Comando] = [meu]
var frade: Lutador:
	get: return meu.quem
	set(v): meu.quem = v
var lacaios: Array[Lutador] = []
var camponeses: Array[Lutador] = []
var corpos: Array[Corpo] = []
var terreno: Terreno
## Nível, peças e árvore: de onde saem os números do Venâncio e do exército.
var heroi: Heroi:
	get: return meu.heroi
	set(v): meu.heroi = v
var vez := Vez.new()
## Quantos estão na luta agora, e quantos podem mirar de longe ao mesmo tempo (`Luta`).
var na_luta_agora := 0
var de_longe := 1
## Quantos lacaios de pé o Venâncio pode ter agora.
var contas_maximas: int:
	get: return meu.contas_maximas
	set(v): meu.contas_maximas = v
var ordem: Dictionary:
	get: return meu.ordem
	set(v): meu.ordem = v
var foco: Lutador:
	get: return meu.foco
	set(v): meu.foco = v
## Quantos da vila já caíram nesta partida.
var quedas := 0
## A dificuldade escolhida (`dados/dificuldade.json`). Só a `Jornada` a troca.
var dificuldade := Dificuldade.padrao()
var _tons: Dictionary = {}
## Onde os lacaios não entram agora: {c, raio, entrada (de que lado esperam)}. Vazio = entram em tudo.
var cerca: Dictionary = {}
## Onde vai cair pedra: {c, raio}. Lacaio que não luta sai de baixo.
var perigo: Dictionary = {}
## Sorteio só das regras, para a mesma semente dar a mesma partida.
var sorte := RandomNumberGenerator.new()


# --- de quem é ---

## O comando de um herói ou de qualquer coisa dele. Vazio, ou de ninguém: o deste aparelho.
func comando_de(quem: Lutador) -> Comando:
	if comandos.size() > 1 and quem != null:
		for c in comandos:
			if c.quem == quem or quem.dono != null and c.quem == quem.dono:
				return c
	return meu


func e_heroi(quem: Variant) -> bool:
	for c in comandos:
		if c.quem == quem:
			return true
	return false


func herois() -> Array[Lutador]:
	var saida: Array[Lutador] = []
	for c in comandos:
		if c.quem:
			saida.append(c.quem)
	return saida


## O herói de pé mais perto daqui. Com todos caídos, o deste aparelho.
func heroi_perto(p: Vector3) -> Lutador:
	if comandos.size() == 1:
		return meu.quem
	var melhor: Lutador = null
	for h in herois():
		if h.vivo() and (melhor == null or h.position.distance_to(p) < melhor.position.distance_to(p)):
			melhor = h
	return melhor if melhor else meu.quem


## Os lacaios de um herói. A lista `lacaios` tem os de todos.
func lacaios_de(quem: Lutador) -> Array[Lutador]:
	if comandos.size() == 1:
		return lacaios
	return lacaios.filter(func(l: Lutador) -> bool: return comando_de(l).quem == quem)


func acabou() -> bool:
	return estado != Estado.JOGANDO


func avanco() -> float:
	return -frade.position.z


func zona() -> String:
	return terreno.zona(avanco())


## Os números da dificuldade de agora.
func medida() -> Dictionary:
	return Dificuldade.de(dificuldade)


## Quanto demora uma poção a voltar, em vezes a da dificuldade.
func pocao_volta_vezes() -> float:
	return 1.0


## Quantos atacam o herói ao mesmo tempo, além da regra: numa sala fechada apertam mais do que no campo.
func atacam_a_mais() -> int:
	return 0


## Quantos miram de longe ao mesmo tempo, além da regra.
func miram_a_mais() -> int:
	return 0


## Quanto a mais aguentam e batem os que lutam do próprio jeito. Na Jornada cresce com as cidades tomadas.
func dureza_dos_especiais() -> float:
	return 1.0


## Dá para ver este ponto na tela, com o Venâncio no meio? Quem atira de longe só mira daí. É a conta da tela deitada, a mesma
## em todo aparelho: a regra não pode mudar com a janela.
func no_quadro(p: Vector3) -> bool:
	var q: Dictionary = regras["camera"]["quadro"]
	var v := (p - frade.position).rotated(Vector3.UP, -deg_to_rad(float(regras["camera"]["volta"])))
	return absf(v.x) <= float(q["lado"]) and v.z <= float(q["perto"]) and v.z >= -float(q["longe"])


## Contas do terço ocupadas: cada lacaio de pé, ou nascendo de um chamado já pago, ocupa uma.
func contas(de: Lutador = null) -> int:
	var c := comando_de(de)
	return lacaios_de(c.quem).size() + (c.besta.lugares() if c.besta else 0)


## Os mortos que lutam por alguém: os lacaios e a Besta. É a eles que a vila bate.
func mortos() -> Array[Lutador]:
	var saida := lacaios
	for c in comandos:
		if c.besta:
			if saida == lacaios:
				saida = lacaios.duplicate()
			saida.append(c.besta)
	return saida


## Sem nenhum lacaio de pé, a vila perde o medo. Antes das primeiras quedas ela ainda não sabe quem ele é.
func sem_exercito() -> bool:
	return mortos().is_empty() and quedas >= int(regras["exercito"]["sem_lacaio_vale_apos_quedas"])


func avancando() -> bool:
	return meu.avancando()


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
	return camponeses.size() < teto_de_vivos()


## Quantos da vila cabem de pé em cena ao mesmo tempo. Há lugares que pedem menos.
func teto_de_vivos() -> int:
	return int(regras["limites"]["inimigos_vivos"])


## Quantas vezes maiores são os bandos do campo nesta dificuldade.
func gente_no_campo() -> float:
	return 1.0


## `para_erguer` = só os de quem se ergue: o do lobo estoura e dá mana, mas não dá lacaio.
func corpo_perto(de: Vector3, alcance: float, para_erguer := false) -> Corpo:
	var melhor: Corpo = null
	for c in corpos:
		var d := c.position.distance_to(de)
		if c.usavel() and (c.ergue or not para_erguer) and d <= alcance and (melhor == null or d < melhor.position.distance_to(de)):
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

## Quanto muda o tempo entre um corpo e o outro que se erguem sozinhos.
func espera_vezes() -> float:
	return 1.0


## A mana que um corpo rende a este herói.
func mana_de(_corpo: Corpo, para: Lutador = null) -> int:
	var h := comando_de(para).heroi
	return roundi(float(h.da_classe()["recurso"]["do_corpo"]) * h.vezes("mana_do_corpo_pct"))


## Há quantos segundos não há luta por perto.
func sossego_s() -> float:
	return 0.0


## Que parte do passo deixa o chão onde está este herói ou este lacaio. Só a água de uma masmorra tira alguma.
func passo_do_chao(_quem: Lutador) -> float:
	return 1.0


## O raio apanhou alguém Molhado: salta para outros Molhados.
func descarregar(_de: Lutador, _golpe: int, _autor: Lutador) -> void:
	pass


## Que altura de água tem este aos pés. Só numa masmorra com tanques.
func agua_aos_pes(_quem: Lutador) -> float:
	return 0.0


## Metros por segundo com o direcional todo para a frente.
func passada() -> float:
	return float(heroi.da_classe()["corpo"]["velocidade_correr"])


## O botão Corpo sem corpo nenhum ao alcance: outra coisa para fazer aqui? Devolve se fez.
func usar_aqui() -> bool:
	return false


## O gesto pedido em `usar_aqui` chegou ao fim.
func valer_uso() -> void:
	pass


## Próximo ponto do caminho, para a seta e o piloto; `Vector3.INF` quando não há para onde ir.
func proximo_destino() -> Vector3:
	return Vector3.INF


## Bênção passageira nas lâminas (moinho), em pontos percentuais.
func bencao_do_lacaio() -> float:
	return 0.0


func dar_gume(_pct: float, _segundos: float) -> void:
	pass


## Tranqueira fechada em que se pode bater: {id, c, ...}, ou vazio.
func tranqueira_perto(_de: Vector3, _ate: float) -> Dictionary:
	return {}


## A lenha (ou comporta) fechada cuja pilha passa a menos disto deste ponto, ou vazio.
func lenha_em(onde: Vector3, ate: float) -> Dictionary:
	var t := tranqueira_perto(onde, 6.0)
	return t if not t.is_empty() and na_tranqueira(t, onde).distance_to(Vector3(onde.x, 0, onde.z)) <= ate else {}


## De que ponto do chão é preciso fugir aqui: pedra que vem ou fogo. INF = de nenhum.
func onde_doi(onde: Vector3, folga: float) -> Vector3:
	return perigo["c"] if not perigo.is_empty() and onde.distance_to(perigo["c"]) < float(perigo["raio"]) + folga else Vector3.INF


## O golpe não achou ninguém (pode ter batido em lenha).
func golpe_no_vazio(_onde: Vector3) -> void:
	pass


## Uma passagem fechada se abre sem ninguém bater nela.
func abrir_passagem(id: String) -> void:
	terreno.abrir(id)


## Uma habilidade em área passou aqui: os montes de armas da masmorra partem-se também assim.
func abalar(_onde: Vector3, _raio: float, _base: float, _de: Comando) -> void:
	pass


## Venceu uma masmorra: o que o baú dela paga.
func despojos_da_masmorra(_regra: Dictionary, _forca: int, _com_lendaria: bool) -> void:
	pass


func fechar_passagem(id: String) -> void:
	terreno.fechar(id)


func ferir_tranqueira(_id: String, _dano: int, _e_ele := false) -> void:
	pass


## O ponto da pilha mais perto daqui: ela é comprida, e bate-se em qualquer lado.
static func na_tranqueira(t: Dictionary, de: Vector3) -> Vector3:
	var ao_longo := Vector3(cos(float(t["giro"])), 0, -sin(float(t["giro"])))
	var c := Vector3(t["c"].x, 0, t["c"].y)
	return c + ao_longo * clampf((de - c).dot(ao_longo), -float(t["larg"]) / 2.0, float(t["larg"]) / 2.0)


# --- o que a Partida faz quando alguém em cena avisa ---

func nascer_lacaio(_onde: Vector3, _olhando: Vector3, _elite := false, _de: Lutador = null) -> Lutador:
	return null


func confirmar_lacaio(_l: Lutador, _corpo: Corpo) -> void:
	pass


func erguer_a_besta(_regra: Dictionary, _de: Lutador) -> void:
	pass


## O punho bateu. centro = o meio da roda; qual = 0, o direito.
func besta_pisou(_b: Besta, _centro: Vector3, _qual: int) -> void:
	pass


## Os que estão perto viram-se para ela.
func besta_rugiu(_b: Besta) -> void:
	pass


func besta_caiu(_b: Besta) -> void:
	pass


## Já no chão: com Besta que desaba, a queda fere.
func besta_desabou(_b: Besta) -> void:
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


func mirar_em(_alvo: Lutador, _de: Lutador = null) -> void:
	pass


func mandar_avancar(_ponto: Vector3, _alvo: Lutador, _regra: Dictionary, _de: Lutador = null) -> void:
	pass


## Devolve quantos o estouro pegou.
func estalar_corpo(_regra: Dictionary, _de: Lutador = null) -> int:
	return 0


## Abre uma cova neste ponto e deixa ali um corpo.
func abrir_cova(_onde: Vector3, _regra: Dictionary, _de: Lutador = null) -> void:
	pass


## A pá trouxe um corpo antigo. Devolve se veio.
func desenterrar(_onde: Vector3, _de: Lutador) -> bool:
	return false


func lancar_estilhaco(_de: Lutador, _regra: Dictionary, _critico: bool, _virada := 0.0) -> void:
	pass


func atirar_bola(_de: Lutador, _golpe: Dictionary, _vezes: float, _critico: bool) -> void:
	pass


func lancar_lamina(_de: Lutador, _regra: Dictionary, _vezes: float, _critico: bool, _leque := {}) -> void:
	pass


## Um lacaio caiu lutando.
func lacaio_morreu(_l: Lutador) -> void:
	pass


func acender_trevas(_regra: Dictionary, _de: Lutador) -> void:
	pass


func erguer_cortejo(_regra: Dictionary, _de: Lutador = null) -> void:
	pass


## Um cone de frio à frente dele. Devolve quem pegou.
func soprar(_regra: Dictionary, _de: Lutador) -> Array[Campones]:
	return []


## Crava uma vela, ou dá-a a um lacaio.
func por_vela(_onde: Vector3, _regra: Dictionary, _de: Lutador) -> void:
	pass


## O lacaio que veio a mais no Cortejo acaba a estourar.
func despedir(l: Lacaio) -> void:
	l.morrer()


func quem_arde(_regra: Dictionary, _de: Lutador) -> Array[Campones]:
	return []


## Quem luta a até `raio` de um ponto, menos um.
func em_volta_de(_onde: Vector3, _raio: float, _menos: Variant = null) -> Array[Campones]:
	return []


## A Corrente tem alguém a quem ir?
func tem_para_a_corrente(_regra: Dictionary, _de: Lutador) -> bool:
	return false


## Em quem a Corrente pega primeiro.
func primeiro_da_corrente(_regra: Dictionary, _de: Lutador) -> Campones:
	return null


## Um raio que salta de um para o outro.
func soltar_corrente(_regra: Dictionary, _de: Lutador, _critico: bool) -> void:
	pass


## Apaga de uma vez todos os que ardem. Devolve quantos.
func apagar_todos(_regra: Dictionary, _de: Lutador) -> int:
	return 0


## O que um golpe ainda faz depois de tirar a vida: parte o gelo, abre ferida, arranca a lasca. `antes` = `Campones.antes_do_golpe()`.
func depois_do_golpe(_c: Campones, _antes: Dictionary, _de: Comando, _autor: Lutador, _elemento: String, _com: String, _critico: bool) -> void:
	pass


## Alguém mandou: quem está em volta dele bate mais seguido e perde o medo.
func ordenar(_quem: Lutador, _regra: Dictionary) -> void:
	pass


## Alguém chamou um morto pelo nome certo: o mais perto se solta.
func chamar_pelo_nome(_quem: Lutador, _regra: Dictionary) -> void:
	pass


## O estouro pegou estes todos de uma vez (a linha da ponte se abre).
func estouro_pegou(_quem: Array[Lutador], _nao_reabre_s := 0.0) -> void:
	pass


## Para onde vai a ordem de avançar: {alvo, ponto}. O lugar pode saber de um alvo melhor que o mais perto.
func mira_da_ordem(alvo: Lutador, ponto: Vector3, _de: Lutador = null) -> Dictionary:
	return {"alvo": alvo, "ponto": ponto}


## Há um lacaio emprestado que um erguido pode substituir?
func tem_emprestado(_de: Lutador = null) -> bool:
	return false


## Um chefe ferido chama gente.
func chamar_reforco(_quem: Lutador) -> void:
	pass
