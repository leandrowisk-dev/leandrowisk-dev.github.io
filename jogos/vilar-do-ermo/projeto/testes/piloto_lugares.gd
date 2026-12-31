extends "res://testes/piloto_mundo.gd"
## O piloto do mundo que também faz as atividades do campo, com o vagar e os enganos de gente: antes da cidade da vez,
## passa pelos lugares do caminho dela. Desiste depois de `PACIENCIA` segundos, ou se o lugar fechou por muito tempo.

const PACIENCIA := 210.0
## Lugares antes de cada cidade: os que ficam no caminho.
const CAMINHO := {
	"casal_do_souto": ["covas_dos_rocadores", "carvoaria_do_cepo"],
	"vilar_do_ermo": ["moinho_do_passadico", "pedreira_da_ponte", "anta_da_moura"],
	"pedralva": ["ermida_da_charneca", "arraial_da_vigia"],
}
## Chance de pisar na cova errada por esquecer, e desvio da mão no compasso (s).
const ESQUECE := 0.06
const MAO := 0.1

## Só estes. Vazio = todos.
var quais: Array = []
## Lugar -> {comeco, fim, calor (antes e depois), mortes, feito, tentativas}
var diario: Dictionary = {}
var _a: Atividade
var _tempo_nele := 0.0
var _espera_s := 0.0
var _engano := 0.0
var _bateu := false
var _cova := -1
var _pe := Vector3.INF


func _da_vez() -> Atividade:
	if not j.comecou:
		return null
	var cidade := _alvo_da_ordem()
	for id: String in CAMINHO.get(cidade, []):
		if (quais.is_empty() or id in quais) and not (diario.has(id) and diario[id]["fim"] > 0.0) and not j.mundo.quarteiroes[cidade].any(func(v: bool) -> bool: return v):
			return j.atividades.de(id)
	return null


func _physics_process(delta: float) -> void:
	super(delta)
	if j == null or not is_instance_valid(j) or j.acabou():
		return
	_espera_s -= delta
	_a = _da_vez()
	if _a == null or not _a.perto():
		return
	if not diario.has(_a.id):
		diario[_a.id] = {"comeco": j.tempo, "fim": 0.0, "calor": j.frade.vida, "depois": 0, "mortes": j.mortes, "feito": false, "lacaios": j.lacaios.size()}
	_tempo_nele += delta
	if _a.id in j.usados or _tempo_nele > PACIENCIA or _a.estado == Atividade.Estado.FECHADA and _a.espera > 60.0:
		var d: Dictionary = diario[_a.id]
		d["feito"] = _a.id in j.usados
		d["fim"] = j.tempo
		d["depois"] = j.frade.vida
		d["mortes"] = j.mortes - int(d["mortes"])
		_tempo_nele = 0.0
		return
	if _a is AtividadeMoinho:
		_compasso(_a as AtividadeMoinho)


## A mão mira a marca e erra um pouco para cada lado.
func _compasso(m: AtividadeMoinho) -> void:
	if not m.girando() or m.ponto_perto("usar") < 0 or j.sem_luta < 1.2:
		return
	var dura := float(m.regra()["voltas_s"][m.seguidas])
	var falta := (1.0 - m.volta) * dura
	if falta > dura * 0.8:
		_bateu = false
		_engano = _sorte.randfn(0.0, MAO * maxf(vagar, 0.3))
	if not _bateu and falta <= maxf(_engano + 0.02, 0.0) + 0.01 and not j.frade.preso():
		_bateu = true
		apertar.call("atacar")


func _dormem_aqui(c: Campones) -> bool:
	return _a is AtividadeArraial and c.position.distance_to(_a.centro) < _a.raio + 3.0


## A caminho de um lugar, passa ao largo de quem dorme numa cidade.
func _serve(c: Campones) -> bool:
	if _a and not _a.perto() and not c.acordado():
		return j.frade.distancia(c) < 6.0
	return c.acordado() or not _dormem_aqui(c) and super(c)


func _responder() -> Vector3:
	var r: Vector3 = super()
	if r != Vector3.INF or _a == null or j.conquista_aqui() != null or not _a.perto():
		return r
	# a pedra que vem é mais urgente que a luta
	if _a is AtividadePedreira and not (_a as AtividadePedreira).pedra.is_empty():
		var q := (_a as AtividadePedreira).pedra
		if float(q["t"]) > REACAO * maxf(vagar, 1.0) and j.frade.position.distance_to(q["c"]) < 2.3:
			return _ate(_a.centro) if j.frade.position.distance_to(_a.centro) > 0.6 else Vector3.RIGHT
	# aguentar o forno: luta sem sair do pé dele
	if _a is AtividadeCarvoaria and _a.andando():
		if _a.ponto_perto("forno", 2.6) < 0:
			return _ate(_a.ponto("usar"))
	return Vector3.INF


func _seguir() -> Vector3:
	if _a == null or _pensa_caminho > 0.0 and not _a.andando():
		return super()
	# sem exército não se faz a anta nem o moinho; vai buscar primeiro
	if j.lacaios.size() < mini(3, j.contas_maximas) or _buscando:
		return super()
	for n in j.despojos.no_chao:
		if (n["onde"] as Vector3).distance_to(j.frade.position) < 12.0 and j.heroi.cabe_na_bolsa() and not _a is AtividadeArraial:
			return super()
	if not _a.perto():
		return _ate(_a.centro) if _a.distancia() > 30.0 else _ate(_a.ponto("usar"))
	if _a.estado == Atividade.Estado.FECHADA:
		return Vector3.ZERO
	match _a.local["tipo"]:
		"cemiterio":
			return _nas_covas(_a as AtividadeCovas)
		"carvoaria":
			return Vector3.ZERO if _a.andando() else _usar_em(_a.ponto("usar"), "Aquecer")
		"anta":
			return _na_anta(_a as AtividadeAnta)
		"ermida":
			return _na_ermida(_a as AtividadeErmida)
		"arraial":
			return _no_arraial(_a as AtividadeArraial)
		"pedreira":
			return _na_pedreira(_a as AtividadePedreira)
		"moinho":
			return _no_moinho(_a as AtividadeMoinho)
	return super()


func _usar_em(onde: Vector3, texto: String, ate := 0.7) -> Vector3:
	if j.uso_aqui() == texto and j.frade.position.distance_to(onde) < ate + 0.8:
		if _espera_s <= 0.0:
			_espera_s = 0.4 + 0.5 * vagar * _sorte.randf()
			apertar.call("usar")
		return Vector3.ZERO
	return _ate(onde)


## Vai por dentro do arco, para não pisar nas outras.
func _nas_covas(a: AtividadeCovas) -> Vector3:
	if not a.andando():
		return _usar_em(a.ponto("usar"), "Tocar")
	if a.passo_de != AtividadeCovas.Passo.PISA:
		_cova = -1
		return Vector3.ZERO
	var k: int = a.ordem[a.certas]
	if _cova != a.certas:
		_cova = a.certas
		_pe = a.ponto("cova", k)
		if _sorte.randf() < ESQUECE * vagar:
			_pe = a.ponto("cova", (k + 1) % 7)
	var perto := a.centro + (_pe - a.centro) * 0.5
	var aqui := j.frade.position
	if aqui.distance_to(_pe) < 2.7 and (aqui - a.centro).normalized().dot((_pe - a.centro).normalized()) > 0.9 or aqui.distance_to(perto) < 0.6:
		return _ate(_pe)
	if aqui.distance_to(a.centro) > 3.2:
		return _ate(a.centro + (aqui - a.centro) * 0.5)
	return _ate(perto)


func _na_anta(a: AtividadeAnta) -> Vector3:
	if a.aberta:
		return _usar_em(a.ponto("dentro"), "Pegar")
	for i in (a.local["pontos"]["laje"] as Array).size():
		if i not in a.em_baixo() and a.faltam() > 0:
			return _usar_em(a.ponto("laje", i), "Deixar")
	return _ate(a.ponto("usar"))


## Dá a volta; o guarda é resolvido pela luta comum.
func _na_ermida(a: AtividadeErmida) -> Vector3:
	var melhor := -1
	for i in a.apagadas.size():
		if a.apagadas[i] <= 0.0 and (melhor < 0 or a.ponto("vela", i).distance_to(j.frade.position) < a.ponto("vela", melhor).distance_to(j.frade.position)):
			melhor = i
	return _usar_em(a.ponto("vela", melhor), "Apagar", 0.6) if melhor >= 0 else Vector3.ZERO


## Devagar; para e recua se a ronda olha.
func _no_arraial(a: AtividadeArraial) -> Vector3:
	var bau := a.ponto("bau")
	if a.acordou:
		return _usar_em(bau, "Abrir")
	if a.distancia() > a.raio + 1.0:
		return _ate(a.centro)
	var q := a.olho()
	if a.visto() and q:
		return (j.frade.position - q.position).normalized().rotated(Vector3.UP, 0.7) * 0.4
	return _usar_em(bau, "Abrir", 1.0) * 0.4


func _na_pedreira(a: AtividadePedreira) -> Vector3:
	if not a.pedra.is_empty():
		return Vector3.ZERO
	for i in a.restam.size():
		if a.restam[i] > 0:
			var v := a.ponto("veio", i)
			var pe := v + (a.centro - v).normalized() * 1.6
			return _ate(pe) if j.frade.position.distance_to(pe) > 0.5 else Vector3.ZERO
	return Vector3.ZERO


func _no_moinho(a: AtividadeMoinho) -> Vector3:
	var onde := a.ponto("usar") if a.girando() else j.terreno.limitar(a.centro, a.ponto("comporta") + (a.centro - a.ponto("comporta")).normalized() * 1.6, 0.3)
	return _ate(onde) if j.frade.position.distance_to(onde) > 0.7 else Vector3.ZERO
