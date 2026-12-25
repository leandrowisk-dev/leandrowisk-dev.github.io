extends Jeito
## Domingos: a tenaz afasta a guarda e o martelo desce. Se pegou, ele não larga: quem levou fica preso até a segunda martelada.
## Quem sai do primeiro golpe escapa dos dois.

var _preso: Lutador
var _segunda := false


func golpear(quem: Lutador, alvo: Lutador) -> bool:
	var c := quem as Campones
	_preso = null
	_segunda = false
	c.agir("attack", c.ritmo_ataque, INF, {"emenda": c.ficha["emenda_anim_s"]})
	c.segurar_pose()
	if c.partida.e_heroi(alvo) or c.ficha.get("chefe", false):
		Eventos.golpe_anunciado.emit(c, c.alcance, c.cone, c.ate_acertar())
	return true


func acertar(quem: Lutador) -> bool:
	var c := quem as Campones
	if _segunda:
		if c.alvejavel(_preso):
			if c.partida.e_heroi(_preso):
				_preso.call("ferir_de_novo")
			_preso.apanhar(roundi(float(c.ficha["dano_segundo"])) if c.partida.e_heroi(_preso) else roundi(float(c.ficha["dano_em_lacaio"])), c)
		return true
	var alvo := c.quem_leva()
	if alvo == null or not c.ferir(alvo) or not alvo.vivo():
		return true
	_preso = alvo
	alvo.agarrar(_ate_a_segunda(c))
	Eventos.agarrou.emit(alvo)
	return true


func marco(quem: Lutador, nome: String) -> void:
	var c := quem as Campones
	if nome == "emenda" and not _segunda and c.alvejavel(_preso):
		_segunda = true
		c.olhar_para(_preso.global_position)
		c.agir("attack", c.ritmo_ataque, INF, {}, c.ficha["gesto_da_segunda"])


func _ate_a_segunda(c: Campones) -> float:
	var acerta: float = c.ator.ficha["impactos"]["attack"]
	return (float(c.ficha["emenda_anim_s"]) - acerta + acerta) / c.ritmo_ataque + 0.04
