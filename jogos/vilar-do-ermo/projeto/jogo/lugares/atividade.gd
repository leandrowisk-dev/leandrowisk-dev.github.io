class_name Atividade
extends RefCounted
## O que há para fazer num lugar do campo. A base cuida do que é igual em todos: chegar, usar, sair, esperar para
## tentar de novo, chamar gente e dar por feito. Cada lugar é uma classe que herda daqui. Só regra: quem desenha é
## `SinaisDosLugares`, quem escreve é o HUD.

signal feita(qual: Atividade)

## LIVRE = por fazer; FECHADA = volta sozinha daqui a `espera`; FEITA = para sempre.
enum Estado { LIVRE, ANDANDO, FECHADA, FEITA }

const CONVITE := Color(1.0, 0.8, 0.42)
const CERTO := Color(0.3, 1.0, 0.72)
const ERRADO := Color(1.0, 0.27, 0.16)

var luta: Luta
var mundo: EstadoDoMundo
var local: Dictionary
var id := ""
var centro := Vector3.ZERO
var raio := 8.0
var estado := Estado.LIVRE
## Segundos até abrir de novo.
var espera := 0.0
## Gente que veio por causa do lugar. Quem for deixado para trás vai embora de vez.
var chamados: Array[Bando] = []
## Por onde o Venâncio entrou: é na borda desse lado que os lacaios esperam.
var entrada := Vector3.BACK
## Já ganhou o prêmio que só sai uma vez?
var ja_deu := false
var _uso: Dictionary = Dados.tabela("locais")["uso"]
var _r: Dictionary = {}
var _frio := false


func _init(da_luta: Luta, o_mundo: EstadoDoMundo, o_local: Dictionary) -> void:
	luta = da_luta
	mundo = o_mundo
	local = o_local
	id = local["id"]
	centro = Regiao.em3(local["c"])
	raio = float(local["raio"])
	_r = local["regra"]


## A cidade dona deste chão é dele? A regra muda.
func frio() -> bool:
	return mundo.tomado(local["dono"])


## Os números de agora, já com o que o frio muda.
func regra() -> Dictionary:
	if frio() != _frio:
		_frio = frio()
		_r = local["regra"]
		if _frio:
			_r = _r.duplicate()
			_r.merge(_r["frio"], true)
	return _r


func distancia() -> float:
	return luta.heroi_perto(centro).position.distance_to(centro)


func perto() -> bool:
	return distancia() <= raio + float(_uso["chegando_m"])


func andando() -> bool:
	return estado == Estado.ANDANDO


func passo(delta: float, sem_luta: float) -> void:
	for b: Bando in chamados.duplicate():
		if b.fase == Bando.Fase.ACORDADO:
			b.passo(delta, sem_luta)
		if b.fase != Bando.Fase.ACORDADO:  # caíram, ou ficaram para trás: não voltam
			chamados.erase(b)
	if estado == Estado.FECHADA:
		espera -= delta
		if espera <= 0.0:
			estado = Estado.LIVRE
	var d := distancia()
	if d > raio and d < raio + 4.0:
		entrada = (luta.heroi_perto(centro).position - centro).normalized()
	if estado == Estado.ANDANDO:
		if d > float(_uso["sair_do_lugar_zera_apos_m"]) and d > raio + 1.0:
			zerar()
		else:
			_andar(delta, sem_luta)
	elif estado == Estado.LIVRE and d < raio + 30.0:
		_esperar(delta)


func comecar() -> void:
	estado = Estado.ANDANDO
	Eventos.atividade_comecou.emit(id)


## Saiu antes de acabar: nada de castigo, e dá para tentar de novo daqui a pouco.
func zerar(segundos: float = -1.0, como := "saiu") -> void:
	var antes := estado
	_limpar()
	espera = segundos if segundos >= 0.0 else float(_uso["tentar_de_novo_s"])
	estado = Estado.FECHADA if espera > 0.0 else Estado.LIVRE
	if antes == Estado.ANDANDO:
		Eventos.atividade_parou.emit(id, como)


## Conseguiu. O prêmio é com quem escuta.
func acabar() -> void:
	_limpar()
	espera = float(regra()["repete_s"])
	estado = Estado.FECHADA if espera > 0.0 else Estado.FEITA
	feita.emit(self)
	ja_deu = true
	Eventos.atividade_parou.emit(id, "feita")


## Morte do Venâncio: ninguém fica, e o lugar volta ao começo.
func largar() -> void:
	for b in bandos():
		b.dormir_de_novo()
	chamados.clear()
	if estado == Estado.ANDANDO:
		zerar()


func bandos() -> Array[Bando]:
	return chamados


## Gente armada que vem de `de_m` metros por causa do que ele fez.
func chamar(quantos: int, de_m: float, capataz := false, tipos: Array = []) -> Bando:
	var f := mundo.conquistas()
	var b := Bando.novo(luta, id, Vector2(centro.x, centro.z), f)
	b.entram_com = quantos
	for t in Bando.compor(luta.sorte, quantos, f, capataz, tipos, luta.quer_especiais()):
		var onde := centro
		for k in 14:
			onde = centro + Vector3(de_m, 0, 0).rotated(Vector3.UP, luta.sorte.randf_range(0, TAU))
			if (luta.terreno as TerrenoMundo).livre(onde, 0.45) and (luta.terreno as TerrenoMundo).folga(onde) > 0.45:
				break
		b.por(t, Vector2(onde.x, onde.z))
	chamados.append(b)
	b.despertar(true)
	Eventos.no_lugar.emit("vem_gente", centro)
	return b


## O ponto deste nome mais perto dele, ou -1.
func ponto_perto(nome: String, ate: float = -1.0) -> int:
	var c := Vector2(luta.heroi_perto(centro).position.x, luta.heroi_perto(centro).position.z)
	var melhor := -1
	var menor := ate if ate > 0.0 else float(_uso["alcance"])
	var pontos: Array[Vector2] = local["pontos"][nome]
	for i in pontos.size():
		if pontos[i].distance_to(c) <= menor:
			menor = pontos[i].distance_to(c)
			melhor = i
	return melhor


func ponto(nome: String, i := 0) -> Vector3:
	return Regiao.em3(local["pontos"][nome][i])


func relogio() -> String:
	return "%d:%02d" % [ceili(espera) / 60, ceili(espera) % 60]


# --- o que cada lugar responde ---

## O que o botão diz agora ("" = nada a fazer aqui).
func rotulo() -> String:
	return ""


## Gesto do botão: {anim, ritmo, efeito}. Vazio = vale na hora.
func gesto() -> Dictionary:
	return {}


func valer() -> void:
	pass


## Uma linha com o que falta, para o alto da tela.
func frase() -> String:
	return ""


## {c, raio} em que os lacaios não entram agora, ou vazio.
func cerca() -> Dictionary:
	return {}


## Coisa que só os lacaios quebram (comporta).
func tranqueira(_de: Vector3, _ate: float) -> Dictionary:
	return {}


func ferir(_qual: String, _quanto: int) -> void:
	pass


## O que acende no chão: [{c: Vector3, raio, cor, alto (feixe de luz)}].
func marcas() -> Array[Dictionary]:
	return convite("usar") if estado == Estado.LIVRE else ([] as Array[Dictionary])


func convite(nome: String) -> Array[Dictionary]:
	var saida: Array[Dictionary] = []
	for p: Vector2 in local["pontos"][nome]:
		saida.append({"c": Regiao.em3(p), "raio": 0.9, "cor": CONVITE, "alto": 7.0})
	return saida


func _andar(_delta: float, _sem_luta: float) -> void:
	pass


## Ainda por começar, com ele por perto.
func _esperar(_delta: float) -> void:
	pass


func _limpar() -> void:
	pass
