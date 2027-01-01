class_name SalaDoPoco
extends SalaDaMasmorra
## Aguentar. As portas fecham e entra gente por uma boca de cada vez, duas receitas à vez, até ao fim do tempo: aí param e fogem.

var resta := 0.0
var _falta := 0.0
var _levas := 0
var _boca := 0
var _elites := 0


func comecar() -> void:
	resta = float(regra["poco"]["dura_s"])
	m.fechar_porta("sul_%d" % n)


func passo(delta: float, sem_luta: float) -> void:
	super(delta, sem_luta)
	if m.fase != Masmorra.Fase.SALA or resta <= 0.0:
		return
	resta = maxf(resta - delta, 0.0)
	if resta <= 0.0:
		_fogem()
		return
	_falta -= delta
	if _falta > 0.0 and restam() > 0:
		return
	var vem := m.gente(int(regra["poco"]["de_cada_vez"]))
	if luta.camponeses.size() + luta.vagas_reservadas + vem > luta.teto_de_vivos() and restam() > 0:
		return
	_falta = float(regra["poco"]["a_cada_s"])
	_entra_uma_leva()


func _entra_uma_leva() -> void:
	grupos.assign(grupos.filter(func(b: Bando) -> bool: return b.fase != Bando.Fase.VENCIDO))
	var receitas: Array = regra["poco"]["receitas"]
	var elite := _faltam_elites > 0 and float(regra["poco"]["dura_s"]) - resta >= float(regra["poco"]["elite_a_s"]) * (_elites + 1)
	var b := novo_grupo("leva%d" % _levas, receitas[0 if elite else _levas % receitas.size()], int(regra["poco"]["de_cada_vez"]), Vector2(planta["centro"].x, planta["centro"].z), false)
	if elite and trazer_elite(b):
		_faltam_elites -= 1
		_elites += 1
	_levas += 1
	_boca = 1 - _boca
	var bocas: Array[Vector3] = planta["bocas"]
	b.so_por = [bocas[_boca % bocas.size()]]
	grupos.append(b)
	b.despertar(true)


func _fogem() -> void:
	for b in grupos:
		for c in b.vivos.duplicate():
			c.fugir(float(regra["poco"]["foge_s"]))
		b.vivos.clear()
		b.dar_por_vencido()
	grupos.clear()
	luta.elites.limpar()


func feita() -> bool:
	return resta <= 0.0


func ainda_paga(quantos: int) -> bool:
	return quantos < int(regra["poco"]["pagam"])


func frase() -> String:
	return "%s: %d s" % [regra["diz"], ceili(resta)]


func alvo() -> Vector3:
	return Vector3.INF if grupos.is_empty() else super()
