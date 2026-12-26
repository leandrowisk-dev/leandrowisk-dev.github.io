class_name Trevas
extends RefCounted
## Ofício de trevas: velas em volta de um herói, que andam com ele e se apagam uma por segundo. Cada uma fere quem está perto; a última, depois
## de um instante de silêncio, fere muito mais longe e atordoa. Só a regra: o que se vê e se ouve escuta `Eventos`.
## Conta o tempo e diz o que cada vela faz; quem fere é a `Luta`.

var acesas := 0
var regra: Dictionary = {}
var _falta := 0.0
var _calou := false
## Quantos caíram desde que as acendeu (Uma por irmão).
var _quedas := 0
## Quanto este uso já tirou de cada um: {id do nó: vida}. Chefe e forte têm teto.
var _tirou: Dictionary = {}


func ativas() -> bool:
	return acesas > 0


func acender(com: Dictionary, quem: Lutador) -> void:
	regra = com
	acesas = int(com["velas"])
	_falta = float(com["a_cada_s"])
	_calou = false
	_quedas = 0
	_tirou.clear()
	Eventos.trevas_acenderam.emit(quem, acesas)


## Alguém da vila caiu enquanto ardiam.
func caiu_um() -> void:
	_quedas += 1


## A que distância os inimigos ainda o veem (Trevas no livro).
func ve_se_ate() -> float:
	return float(regra.get("some_a_m", INF)) if ativas() else INF


## Acabam sem ferir: ele caiu, ou a cidade já é dele.
func largar() -> void:
	if ativas():
		acesas = 0
		Eventos.trevas_acabaram.emit(false)


## O tempo passa. Devolve a vela que se apagou agora, ou vazio: {raio, dano, estado ("" = nenhum)}.
func passo(delta: float) -> Dictionary:
	_falta -= delta
	if acesas == 1 and not _calou and _falta <= float(regra["silencio_s"]):
		_calou = true
		Eventos.trevas_calaram.emit(maxf(_falta, 0.0))
	if _falta > 0.0:
		return {}
	_falta += float(regra["a_cada_s"])
	acesas -= 1
	if ativas():
		return {"raio": float(regra["raio_m"]), "dano": float(regra["dano"]), "estado": ""}
	var u: Dictionary = regra["ultima"]
	var a_mais := minf(_quedas * float(regra.get("ultima_por_queda_pct", 0.0)), float(regra.get("teto_pct", 0.0)))
	return {"raio": float(u["raio_m"]), "dano": float(u["dano"]) * float(regra.get("ultima_vezes", 1.0)) * (1.0 + a_mais / 100.0), "estado": u["estado"]}


## Quanto este uso ainda pode tirar de alguém com esta vida máxima. `como` = "chefe", "forte" ou "" (sem teto).
func cabe(quem: int, vida_maxima: int, como: String) -> int:
	if como == "":
		return vida_maxima
	return maxi(floori(vida_maxima * float(regra["teto_por_uso_pct"][como]) / 100.0) - int(_tirou.get(quem, 0)), 0)


func tirou(quem: int, quanto: int) -> void:
	_tirou[quem] = int(_tirou.get(quem, 0)) + quanto
