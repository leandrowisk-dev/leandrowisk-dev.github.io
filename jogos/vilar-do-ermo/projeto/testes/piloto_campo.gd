extends "res://testes/piloto_mundo.gd"
## O piloto num vale já todo dele: vai ao bando de pé mais perto, faz os eventos que calham, junta peças e volta ao pátio com a bolsa cheia.
## Sem ninguém de pé espera num marco, como quem olha o mapa.

## Um bando a que não chega em tanto tempo fica para depois.
const DESISTE_S := 60.0
var _alvo: Bando
var _a_caminho_s := 0.0
var _largados: Array[Bando] = []


func _seguir() -> Vector3:
	if j.atividades.ondas.andando():
		var centro := j.proximo_destino()
		return _ate(centro) if centro != Vector3.INF else Vector3.ZERO
	if _pensa_caminho > 0.0:
		return Vector3.ZERO
	var f := j.frade
	if j.lacaios.size() < mini(3, j.contas_maximas):
		var m := _marco_mais_perto()
		return _ate(m) if f.position.distance_to(m) > 3.0 else Vector3.ZERO
	var as_compras := _ao_patio()
	if as_compras != Vector3.INF:
		return as_compras
	for n in j.despojos.no_chao:
		if (n["onde"] as Vector3).distance_to(f.position) < 12.0 and j.heroi.cabe_na_bolsa():
			return _ate(n["onde"])
	var fraco := _encher_antes(null)
	if fraco != Vector3.INF:
		return fraco
	var do_evento := _no_evento(null)
	if do_evento != Vector3.INF:
		return do_evento
	j.destino = ""
	_a_caminho_s += PENSA
	if _alvo == null or _alvo.fase == Bando.Fase.VENCIDO or _a_caminho_s > DESISTE_S:
		if _alvo and _alvo.fase != Bando.Fase.VENCIDO:
			_largados.append(_alvo)
		_alvo = _o_mais_perto()
		_a_caminho_s = 0.0
	if _alvo == null:
		var casa := _marco_mais_perto()
		return _ate(casa) if f.position.distance_to(casa) > 3.0 else Vector3.ZERO
	return _ate(_alvo.posto) if f.position.distance_to(_alvo.posto) > 1.0 else Vector3.ZERO


func _o_mais_perto() -> Bando:
	var melhor: Bando = null
	for e in j.encontros:
		var b: Bando = e["bando"]
		if b != null and b.fase != Bando.Fase.VENCIDO and float(e["volta"]) <= 0.0 and b not in _largados:
			if melhor == null or b.posto.distance_to(j.frade.position) < melhor.posto.distance_to(j.frade.position):
				melhor = b
	return melhor
