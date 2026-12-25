extends Jeito
## Varre a rua inteira e joga longe quem pega, o Venâncio e os mortos. Depois a pá pesa: fica aberta um bom tempo.
## Cercar, esperar a vez e investir são os de todos; `varre` na ficha faz o golpe pegar todo mundo do arco.


func golpear(quem: Lutador, _alvo: Lutador) -> bool:
	var c := quem as Campones
	c.agir("attack", c.ritmo_ataque, INF, {}, c.ficha["gesto"])
	c.segurar_pose()
	Eventos.golpe_anunciado.emit(c, c.alcance, c.cone, c.ate_acertar())
	return true


func pegou(quem: Lutador, alvo: Lutador) -> void:
	var fora := alvo.position - quem.position
	fora.y = 0.0
	alvo.empurrar(fora.normalized() * float((quem as Campones).ficha["empurra_m"]))


func acertar(quem: Lutador) -> bool:
	Eventos.pa_varreu.emit(quem.global_position + quem.global_basis.z * 1.2)
	return false  # quem fere é o golpe comum
