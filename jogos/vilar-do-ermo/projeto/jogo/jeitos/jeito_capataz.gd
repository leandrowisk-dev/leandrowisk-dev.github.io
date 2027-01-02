extends Jeito
## Manda de trás. A ordem faz os seus baterem mais seguido, sem medo, e lança logo alguns para o golpe. Quando já restam poucos à
## volta dele, vem ele próprio. Se cai, os que o ouviam param um instante: derrubá-lo primeiro abre o bando.

var _ordem := 1.5


func pensar(quem: Lutador, delta: float) -> bool:
	var c := quem as Campones
	_ordem -= delta
	var o: Dictionary = c.ficha["ordem"]
	var gente := _ouvem(c)
	if c.ficha.get("ordem_da_sala", false):  # na Cisterna, ferido, quem marca a hora é a sala
		_ordem = float(o["recarga_s"])
	elif _ordem <= 0.0 and gente.size() >= 2 and c.distancia(c.partida.heroi_perto(c.position)) <= float(o["raio"]) + 2.0:
		_ordem = float(o["recarga_s"])
		c.mandar()
		return true
	if not c.ficha.has("comando"):
		return false
	var r: Dictionary = c.ficha["comando"]
	if gente.size() < int(r["com_gente"]):
		return false
	var f := c.partida.heroi_perto(c.position)
	var d := c.distancia(f)
	if d < float(r["atras_de_m"][0]):
		c.andar_ate(c.position + c.para_longe(f.global_position))
		c.recua_de_frente = false
	elif d > float(r["atras_de_m"][1]):
		c.andar_ate(f.global_position)
	else:
		c.olhar_para(f.global_position)
	return true


## Cai quem mandava: os dele ficam parados, a olhar.
func caiu(quem: Lutador) -> void:
	var c := quem as Campones
	if not c.ficha.has("comando"):
		return
	var gente := _ouvem(c)
	for outro in gente:
		outro.perder_o_mando(c.global_position, float(c.ficha["comando"]["susto_s"]))
	if not gente.is_empty():
		Eventos.bando_sem_mando.emit(c.global_position)


func _ouvem(c: Campones) -> Array[Campones]:
	var saida: Array[Campones] = []
	for outro: Campones in c.partida.camponeses:
		if outro != c and outro.na_luta() and c.distancia(outro) <= float(c.ficha["ordem"]["raio"]):
			saida.append(outro)
	return saida
