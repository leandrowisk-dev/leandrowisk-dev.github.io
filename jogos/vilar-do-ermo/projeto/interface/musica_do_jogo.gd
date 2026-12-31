class_name MusicaDoJogo
extends Node
## Qual música toca: calma no vale, luta quando há gente desperta por perto, ondas (a luta com
## mais tambores) quando se aguenta uma no adro, chefe quando quem manda está na luta.
## Entra depressa e sai devagar: sobe de estado quase na hora, e só desce depois de um tempo e de um sossego.

enum Estado { MUDA, CALMA, LUTA, ONDAS, CHEFE }

const TEMPO_S := 60.0 / 90.0  # todas andam a 90 por minuto
const PARTE_S := 64.0 / 3.0   # a luta e o chefe têm três partes de 8 compassos
## Volume de cada música em cada estado, em dB. A luta já traz a sua harmonia: a calma cala-se debaixo dela.
## A ordem conta: a camada das ondas procura a luta, que já tem de tocar.
const VOLUMES := {
	Estado.CALMA: {"musica_calma": -6.0, "musica_luta": -80.0, "musica_ondas": -80.0, "musica_chefe": -80.0},
	Estado.LUTA: {"musica_calma": -80.0, "musica_luta": -6.0, "musica_ondas": -80.0, "musica_chefe": -80.0},
	Estado.ONDAS: {"musica_calma": -80.0, "musica_luta": -6.0, "musica_ondas": -6.0, "musica_chefe": -80.0},
	Estado.CHEFE: {"musica_calma": -80.0, "musica_luta": -80.0, "musica_ondas": -80.0, "musica_chefe": -5.0},
}
## Subir: quanto dura a mistura para chegar a cada estado. Descer é sempre em `SAI_S`.
const ENTRA_S := {Estado.CALMA: 4.0, Estado.LUTA: 0.25, Estado.ONDAS: 0.6, Estado.CHEFE: 0.8}
const SAI_S := 7.0
## Um susto mais curto do que isto não muda nada.
const CONFIRMA_S := 0.25
## O mínimo que uma luta soa, e o sossego que é preciso antes de sair dela.
const SEGURA_S := 12.0
const SOSSEGO_S := 5.0
## Os mesmos 16 m de `Jornada.sem_luta`.
const LUTA_ATE_M := 16.0
## Além disto quem manda já não conta: ficou para trás.
const CHEFE_ATE_M := 26.0

var estado := Estado.MUDA
var _ha := 0.0
var _insiste := 0.0
var _sossego := 0.0
var _vezes := 0


func _ready() -> void:
	Eventos.perdeu.connect(func(_q: String) -> void:
		if estado != Estado.MUDA:
			mudar(Estado.CALMA))


## Filho de `SonsDoJogo`: parado o jogo, para também, e a música fica no estado em que estava. Só começa
## com a partida a andar, depois do primeiro toque: antes dele o navegador não deixa sair som.
func _physics_process(delta: float) -> void:
	var frade := (get_parent() as SonsDoJogo).frade as Frade
	if is_instance_valid(frade) and is_instance_valid(frade.partida):
		passo(delta, pede(frade))


static func pede(frade: Frade) -> Estado:
	var luta := false
	if not frade.vivo() or frade.partida.acabou():
		return Estado.CALMA
	for c: Campones in frade.partida.camponeses:
		if not c.na_luta():
			continue
		var longe := c.distancia(frade)
		if longe < CHEFE_ATE_M and c.ficha.get("chefe", false):
			return Estado.CHEFE
		luta = luta or longe < LUTA_ATE_M
	if frade.partida is Jornada and (frade.partida as Jornada).atividades.ondas.andando():  # entre duas ondas não volta ao sossego
		return Estado.ONDAS if luta else Estado.LUTA
	return Estado.LUTA if luta else Estado.CALMA


func passo(delta: float, quer: Estado) -> void:
	_ha += delta
	if quer > estado:
		_sossego = 0.0
		_insiste += delta
		if _insiste >= CONFIRMA_S or estado == Estado.MUDA:
			mudar(quer)
	elif quer == estado:
		_insiste = 0.0
		_sossego = 0.0
	else:
		_insiste = 0.0
		_sossego += delta
		if _ha >= SEGURA_S and _sossego >= SOSSEGO_S:
			mudar(quer)


func mudar(para: Estado) -> void:
	if para == estado:
		return
	var em_s: float = ENTRA_S[para] if para > estado else SAI_S
	for nome: String in VOLUMES[para]:
		Som.musica(nome, VOLUMES[para][nome], em_s, _de_onde(nome), "musica_luta" if nome == "musica_ondas" else "")
	if para == Estado.CHEFE:
		Som.tocar("chefe", 0.0, 0.0)
	if para > Estado.CALMA:
		_vezes += 1
	estado = para
	_ha = 0.0
	_insiste = 0.0
	_sossego = 0.0


## A calma volta onde parou. As de tambor entram no começo da 1ª ou da 2ª parte, à vez, e no passo da que já toca.
func _de_onde(nome: String) -> float:
	if nome == "musica_calma":
		return -1.0
	var outra := Som.onde_vai("musica_chefe" if nome == "musica_luta" else "musica_luta")
	return (_vezes % 2) * PARTE_S + (fmod(outra, TEMPO_S) if outra >= 0.0 else 0.0)
