class_name Comando
extends RefCounted
## O que é de um herói só: a ficha dele, as contas, a ordem que deu e quem ele acertou por último.
## Lacaio, alvo e recurso apontam para um Comando; ninguém procura "o" herói. O deste aparelho é `Palco.meu`.

## O corpo dele em cena.
var quem: Lutador
var heroi := Heroi.new()
## Quantos lacaios de pé ele pode ter agora.
var contas_maximas := 7
## Poção automática: 1 = sim, 0 = não, -1 = como manda a dificuldade.
var bebe_sozinho := -1
## Ordem de avançar: enquanto `resta` > 0, os lacaios dele vão para cima de `alvo` (ou para `ponto`).
## `carga` = quanto vale o primeiro golpe de cada um (0 = ordem comum); `vez` muda a cada ordem.
var ordem := {"resta": 0.0, "ponto": Vector3.ZERO, "alvo": null, "raio": 0.0, "dano_pct": 0.0, "velocidade": 1.0, "habilidade": "", "carga": 0.0, "vez": 0}
## O golpe dele de agora: tudo o que nasce de um toque no botão, por mais gente que pegue e por mais que demore, tem o mesmo número.
## Pausa, tremor e a conta de alvos por golpe olham para ele.
var golpe := 0
var _golpes := 0
## Quem ele acertou por último: os lacaios dele preferem bater nele também.
var foco: Lutador
var foco_s := 0.0
## Cortejo de guerra: todo o exército bate mais, por um tempo.
var animo_pct := 0.0
var animo_s := 0.0
## Críticos dele e do exército: um balde para cada.
var critico := Balde.new(11)
var critico_dos_lacaios := Balde.new(13)
## Os que as Garras do Abismo somam em quem está quase caído.
var critico_nos_feridos := Balde.new(17)
## Até quando esperar: o corpo que se ergue sozinho (Procissão), o lacaio que volta (Levantam outra vez), o corpo criado, a linha que o
## estouro da Pira abre.
var esperas := {}
## O que os efeitos lhe devolvem de mana, e o que as peças lhe devolvem de vida: cada um com o seu teto.
var mana_devolvida := Torneira.new(float(heroi.da_classe()["recurso"]["devolvida_media_s"]))
var cura_de_item := Torneira.new(float(Dados.tabela("regras")["vida"]["cura_por_item"]["media_s"]))
## O Ofício de trevas que ele acendeu.
var trevas := Trevas.new()
## A Besta do Ossário que ele ergueu, enquanto está de pé.
var besta: Besta
## As velas cravadas, da mais velha para a mais nova, e o chão que arde depois de um Estalar.
var velas: Array[VelaPosta] = []
var brasas: Array[Dictionary] = []
## Guardar o lume: quantas chamas, quanto cada uma lhe dá de dano, e por quanto tempo ainda.
var lumes := 0
var lume_pct := 0.0
var lume_s := 0.0
## E quanto cada lume tira do que ele apanha.
var lume_guarda_pct := 0.0
## Olho de copista: cada crítico soma dano crítico, até tantas vezes: segundos que faltam a cada um.
var _afiado: Array[float] = []
var _afia_pct := 0.0
## Quem leva agora um crítico certo, que vale sempre o mesmo.
var _certo: Lutador
var _estouros: Array[float] = []
var _limites: Dictionary = Dados.tabela("combate")["por_segundo"]
## O que este golpe já rendeu, por nome, e quanto falta para a conta recomeçar sozinha.
var _rendeu := {}
var _rendeu_s := 0.0
var _por_golpe: Dictionary = Dados.tabela("combate")["por_golpe"]


## O que uma escolha soma aos estados que este golpe põe, enquanto ele fere: {estado: {vezes, mais_s}}.
var no_estado: Dictionary = {}
## Em quem ele mandou bater (Golpe que manda): sem ordem de Avançar, os lacaios vão a ele.
var mandado: Lutador
var mandado_s := 0.0
## A cura que as quedas dos lacaios lhe dão, com o teto dela.
var cura_dos_mortos := Torneira.new(1.0)
## Quantas vezes cada escolha fez efeito: é o que a bateria dos pilotos conta.
var valeram: Dictionary = {}


## A Suprema dele ainda está a acontecer: a recarga só começa quando acaba.
func suprema_em_curso() -> bool:
	return trevas.ativas() or besta != null


func valeu(id: String) -> void:
	valeram[id] = int(valeram.get(id, 0)) + 1


## Alguém caiu enquanto durava a ordem: com a escolha, ela dura mais.
func caiu_na_ordem() -> void:
	var q := heroi.muda("avancar_quedas")
	if q.is_empty() or not avancando():
		return
	var cabe := minf(float(q["dura_teto_s"]) - float(ordem.get("ganhou", 0.0)), float(q["dura_por_queda_s"]))
	if cabe > 0.0:
		ordem["ganhou"] = float(ordem.get("ganhou", 0.0)) + cabe
		ordem["resta"] = float(ordem["resta"]) + cabe
		valeu("avancar_quedas")


func novo_golpe() -> int:
	_golpes += 1
	golpe = _golpes
	_rendeu.clear()
	return golpe


## Quanto de `quanto` ainda cabe neste golpe, com o teto `o_que` de combate.json. O que cabe já conta. `de` = de que o teto é percentagem.
func cabe_no_golpe(o_que: String, quanto: float, de := 0.0) -> float:
	var teto := float(_por_golpe[o_que]) * (de / 100.0 if de > 0.0 else 1.0)
	var cabe := clampf(teto - float(_rendeu.get(o_que, 0.0)), 0.0, maxf(quanto, 0.0))
	if _rendeu.is_empty():
		_rendeu_s = float(_por_golpe["janela_s"])
	_rendeu[o_que] = float(_rendeu.get(o_que, 0.0)) + cabe
	return cabe


func avancando() -> bool:
	return float(ordem["resta"]) > 0.0


## A ordem e o ânimo entram na conta de cada golpe de lacaio.
func por_a_ordem(em: Array[Dictionary]) -> void:
	if avancando():
		em.append(Conta.fonte("ordem", float(ordem["dano_pct"])))
	if animo_s > 0.0:
		em.append(Conta.fonte("poder", animo_pct, "animo"))


## O que o alvo e a sorte somam a um golpe.
func por_o_alvo(em: Array[Dictionary], alvo: Lutador, saiu_critico: bool, dele := true) -> void:
	if alvo and not dele and alvo.marca_pct() > 0.0:
		em.append(Conta.fonte("poder", alvo.marca_pct(), "marca"))
	if dele and lume_s > 0.0:
		em.append(Conta.fonte("poder", lumes * lume_pct, "lume"))
	if alvo and alvo.leva_mais_pct() > 0.0:
		em.append(Conta.fonte("vulneravel", alvo.leva_mais_pct()))
		if dele:
			em.append(Conta.fonte("peca", heroi.soma("em_vulneravel_pct")))
	if saiu_critico:
		em.append(Conta.fonte("critico", float(Dados.tabela("elementos")["critico_certo"]["dano_pct"]) if alvo and alvo == _certo else dano_de_critico()))


## O dano crítico dele agora, com o que o Olho de copista juntou.
func dano_de_critico() -> float:
	return minf(heroi.dano_de_critico() + _afiado.size() * _afia_pct, float(Dados.tabela("combate")["critico"]["dano_teto_pct"]))


func afiar(p: Dictionary) -> void:
	_afia_pct = float(p["soma"])
	_afiado.append(float(p["por_s"]))
	if _afiado.size() > int(p["pilha"]):
		_afiado.pop_front()


func guardar_lume(quantos: int, regra: Dictionary) -> void:
	lumes = mini(quantos, int(regra["pilha"]))
	lume_pct = float(regra["dano_pct"])
	lume_s = float(regra["por_s"])
	lume_guarda_pct = float(regra.get("reducao_dano_pct", 0.0))


## O exército bate mais por um tempo. Vale o ânimo maior.
func animar(pct: float, segundos: float) -> void:
	if animo_s <= 0.0 or pct >= animo_pct:
		animo_pct = pct
		animo_s = segundos


## Mudou de lugar, caiu ou acabou a luta: nada do que ele deixou no chão fica.
func apagar_o_chao() -> void:
	for v in velas:
		Eventos.vela_tombou.emit(v, 0.0)
	velas.clear()
	brasas.clear()


## Este golpe é crítico neste alvo? O sorteio do golpe vale para todos; quem aproveita o estado dele (`com`) acerta em cheio, sem gastar a sorte;
## as Garras do Abismo dão mais uma chance em quem está quase caído.
func critico_em(alvo: Lutador, saiu: bool, com := "") -> bool:
	_certo = null
	if not saiu and com != "" and alvo is Campones and (alvo as Campones).acerto_certo(com):
		_certo = alvo
		return true
	var g := heroi.com_3("garras_do_abismo")
	if saiu or g.is_empty() or alvo.vida * 100.0 >= alvo.vida_maxima * float(g["abaixo_de_pct"]):
		return saiu
	return critico_nos_feridos.sai(100.0 * float(g["critico_mais_pct"]) / maxf(100.0 - heroi.chance_de_critico(), 1.0))


## O golpe da arma neste alvo. `vezes` muda a base: o passo do combo, a lâmina fria, quem está ao lado do mirado.
func golpe_em(alvo: Lutador, vezes: float, saiu_critico: bool, elemento := "") -> int:
	return Conta.uma_vez(_no_alvo("golpe", alvo, vezes, saiu_critico, elemento), _golpe_em.bind(alvo, vezes, saiu_critico, elemento))


## Tudo o que, num golpe só, pode mudar de um alvo para o outro.
func _no_alvo(o_que: String, alvo: Lutador, base: float, saiu_critico: bool, elemento: String) -> Array:
	return [self, o_que, base, elemento, alvo.leva_mais_pct() if alvo else 0.0, saiu_critico, alvo != null and alvo == _certo, _afiado.size() if saiu_critico else 0]


func _golpe_em(alvo: Lutador, vezes: float, saiu_critico: bool, elemento: String) -> int:
	var f := heroi.fontes("dano_pct")
	_por_o_elemento(f, elemento)
	por_o_alvo(f, alvo, saiu_critico)
	return maxi(roundi(Conta.fechar(float(heroi.da_classe()["dano_base"]) * vezes, f)), 1)


## Uma habilidade de `base` de dano neste alvo.
func habilidade_em(alvo: Lutador, base: float, saiu_critico: bool, elemento := "") -> int:
	return Conta.uma_vez(_no_alvo("habilidade", alvo, base, saiu_critico, elemento), _habilidade_em.bind(alvo, base, saiu_critico, elemento))


func _habilidade_em(alvo: Lutador, base: float, saiu_critico: bool, elemento: String) -> int:
	var do_heroi := float(heroi.da_classe()["dano_base"])
	var f := heroi.fontes_de_habilidade()
	_por_o_elemento(f, elemento)
	por_o_alvo(f, alvo, saiu_critico)
	return maxi(roundi(base * roundi(Conta.fechar(do_heroi, f)) / do_heroi), 1)


## As linhas de dano de fogo e de frio só valem no que é desse elemento.
func _por_o_elemento(em: Array[Dictionary], elemento: String) -> void:
	if elemento != "":
		em.append(Conta.fonte("peca", heroi.soma("dano_de_%s_pct" % elemento)))


## Já passou a espera deste nome? Se sim, recomeça a contar.
func pode(nome: String, espera: float) -> bool:
	if float(esperas.get(nome, 0.0)) > 0.0:
		return false
	esperas[nome] = espera
	return true


func pode_estourar() -> bool:
	if _estouros.size() >= int(_limites["estouros"]):
		return false
	_estouros.append(1.0)
	return true


func passo(delta: float) -> void:
	ordem["resta"] = maxf(float(ordem["resta"]) - delta, 0.0)
	animo_s = maxf(animo_s - delta, 0.0)
	lume_s = maxf(lume_s - delta, 0.0)
	_afiado.assign(_afiado.map(func(s: float) -> float: return s - delta).filter(func(s: float) -> bool: return s > 0.0))
	heroi.registro.passo(delta)
	if ordem["habilidade"] != "":
		heroi.registro.durante(ordem["habilidade"], avancando())
	foco_s -= delta
	if foco_s <= 0.0 or not is_instance_valid(foco) or not foco.vivo():
		foco = null
	for nome: String in esperas:
		esperas[nome] = maxf(float(esperas[nome]) - delta, 0.0)
	_rendeu_s -= delta
	if _rendeu_s <= 0.0:
		_rendeu.clear()
	mana_devolvida.passo(delta)
	cura_de_item.passo(delta)
	cura_dos_mortos.passo(delta)
	mandado_s -= delta
	if mandado_s <= 0.0 or not is_instance_valid(mandado) or not mandado.vivo():
		mandado = null
	_estouros.assign(_estouros.map(func(s: float) -> float: return s - delta).filter(func(s: float) -> bool: return s > 0.0))
