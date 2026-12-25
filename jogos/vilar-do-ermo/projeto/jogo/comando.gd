class_name Comando
extends RefCounted
## O que é de um herói só: a ficha dele, as contas, a ordem que deu e quem ele acertou por último.
## Lacaio, alvo e recurso apontam para um Comando; ninguém procura "o" herói. O deste aparelho é `Palco.meu`.

## O corpo dele em cena.
var quem: Lutador
var heroi := Heroi.new()
## Quantos lacaios de pé ele pode ter agora.
var contas_maximas := 7
## Ordem de avançar: enquanto `resta` > 0, os lacaios dele vão para cima de `alvo` (ou para `ponto`).
## `carga` = quanto vale o primeiro golpe de cada um (0 = ordem comum); `vez` muda a cada ordem.
var ordem := {"resta": 0.0, "ponto": Vector3.ZERO, "alvo": null, "raio": 0.0, "dano_pct": 0.0, "velocidade": 1.0, "habilidade": "", "carga": 0.0, "vez": 0}
## Quem ele acertou por último: os lacaios dele preferem bater nele também.
var foco: Lutador
var foco_s := 0.0
## Cortejo de guerra: todo o exército bate mais, por um tempo.
var animo_pct := 0.0
var animo_s := 0.0
## Críticos dele e do exército: um balde para cada.
var critico := Balde.new(11)
var critico_dos_lacaios := Balde.new(13)
## Até quando esperar: o corpo que se ergue sozinho (Procissão), o lacaio que volta (Ossos teimosos), o corpo criado, a linha que o
## estouro da Pira abre.
var esperas := {}
## Quedas feitas por ele há pouco (Vigília longa): segundos que faltam a cada uma.
var _quedas: Array[float] = []
## Calor devolvido há pouco: [quanto, segundos que faltam para deixar de contar].
var _devolvido: Array[Array] = []
var _estouros: Array[float] = []
var _limites: Dictionary = Dados.tabela("combate")["por_segundo"]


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
	if alvo and alvo.leva_mais_pct() > 0.0:
		em.append(Conta.fonte("vulneravel", alvo.leva_mais_pct()))
		if dele:
			em.append(Conta.fonte("arvore", heroi.da_passiva("mao_certa", "em_presos_pct")))
	if saiu_critico:
		em.append(Conta.fonte("critico", float(Dados.tabela("combate")["critico"]["dano_base_pct"])))


## O golpe da arma neste alvo. `vezes` muda a base: o passo do combo, a lâmina fria, quem está ao lado do mirado.
func golpe_em(alvo: Lutador, vezes: float, saiu_critico: bool) -> int:
	var f := heroi.fontes("dano_pct")
	por_o_alvo(f, alvo, saiu_critico)
	return maxi(roundi(Conta.fechar(float(heroi.da_classe()["dano_base"]) * vezes, f)), 1)


## Uma habilidade de `base` de dano neste alvo.
func habilidade_em(alvo: Lutador, base: float, saiu_critico: bool) -> int:
	var do_heroi := float(heroi.da_classe()["dano_base"])
	var f := heroi.fontes_de_habilidade()
	por_o_alvo(f, alvo, saiu_critico)
	return maxi(roundi(base * roundi(Conta.fechar(do_heroi, f)) / do_heroi), 1)


## Já passou a espera deste nome? Se sim, recomeça a contar.
func pode(nome: String, espera: float) -> bool:
	if float(esperas.get(nome, 0.0)) > 0.0:
		return false
	esperas[nome] = espera
	return true


## Quanto do calor devolvido ainda cabe: há um limite a cada dez segundos.
func devolver(quanto: int) -> int:
	var ja := 0
	for d in _devolvido:
		ja += int(d[0])
	var cabe := clampi(int(_limites["calor_devolvido_em_10_s"]) - ja, 0, quanto)
	if cabe > 0:
		_devolvido.append([cabe, 10.0])
	return cabe


func pode_estourar() -> bool:
	if _estouros.size() >= int(_limites["estouros"]):
		return false
	_estouros.append(1.0)
	return true


## Derrubou alguém com as próprias mãos.
func derrubou() -> void:
	if heroi.nos.has("vigilia_longa"):
		var v: Dictionary = Arvore.item("vigilia_longa")["efeito"]
		_quedas.append(float(v["por_s"]))
		if _quedas.size() > int(v["pilha"]):
			_quedas.pop_front()


func passo(delta: float) -> void:
	ordem["resta"] = maxf(float(ordem["resta"]) - delta, 0.0)
	animo_s = maxf(animo_s - delta, 0.0)
	heroi.registro.passo(delta)
	if ordem["habilidade"] != "":
		heroi.registro.durante(ordem["habilidade"], avancando())
	foco_s -= delta
	if foco_s <= 0.0 or not is_instance_valid(foco) or not foco.vivo():
		foco = null
	for nome: String in esperas:
		esperas[nome] = maxf(float(esperas[nome]) - delta, 0.0)
	for d in _devolvido:
		d[1] = float(d[1]) - delta
	_devolvido = _devolvido.filter(func(d: Array) -> bool: return float(d[1]) > 0.0)
	_quedas.assign(_quedas.map(func(s: float) -> float: return s - delta).filter(func(s: float) -> bool: return s > 0.0))
	_estouros.assign(_estouros.map(func(s: float) -> float: return s - delta).filter(func(s: float) -> bool: return s > 0.0))


## As passivas que mudam com a luta: quantos lacaios de pé, quantas quedas há pouco, quanto calor resta.
func sentir(de_pe: int) -> void:
	if heroi.nos.is_empty():
		heroi.do_momento.clear()
		return
	var pct := de_pe * _dano_de("livro_cheio", "por_lacaio") + _quedas.size() * _dano_de("vigilia_longa", "por_queda_dele")
	heroi.do_momento["dano_pct"] = pct
	heroi.do_momento["habilidade_pct"] = pct
	var frio := heroi.nos.has("ultimo_calor") and quem and quem.vida < quem.vida_maxima * float(Arvore.item("ultimo_calor")["efeito"]["abaixo_de_pct"]) / 100.0
	heroi.do_momento["reducao_dano_pct"] = heroi.da_passiva("ultimo_calor", "reducao_dano_pct") if frio else 0.0


func _dano_de(passiva: String, campo: String) -> float:
	return float(Arvore.item(passiva)["efeito"][campo]["dano_pct"]) * int(heroi.nos.get(passiva, 0))
