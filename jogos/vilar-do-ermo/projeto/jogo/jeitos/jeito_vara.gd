extends Jeito
## Estoca de longe, por cima de quem está na frente: não ocupa vez em volta do alvo, só a da vara (uma por vez).
## O golpe é uma faixa estreita que começa a um metro dele: quem cola nele não é atingido, e ele perde tempo tentando se afastar.

const FILA := "vara"

var _afasta := 0.0
## Já se afastou há pouco: fica e aguenta.
var _cansado := 0.0


func pensar(quem: Lutador, delta: float) -> bool:
	var c := quem as Campones
	_afasta -= delta
	_cansado -= delta
	var alvo := _alvo(c)
	if alvo == null:
		return true
	var r: Dictionary = c.ficha["estocada"]
	var d := c.distancia(alvo)
	if _afasta > 0.0:
		c.andar_ate(c.position + c.para_longe(alvo.position))
		return true
	if d < float(r["de"]) + 0.15:
		if _cansado <= 0.0:
			_afasta = float(r["afasta_s"])
			_cansado = float(r["cansa_s"])
		else:
			c.olhar_para(alvo.global_position)
		return true
	if d <= float(c.ficha["distancia_para_golpear"]):
		if c.pausa() <= 0.0 and c.partida.vez.pedir_fila(FILA, c, alvo):
			c.golpear(alvo)
		else:
			c.olhar_para(alvo.global_position)
		return true
	c.andar_ate(alvo.position)
	if c.pausa() > 0.0:
		c.direcao *= 0.5
	return true


## Na segunda fila da linha: estoca por cima de quem está na frente, sem sair do lugar.
func na_vaga(quem: Lutador) -> bool:
	var c := quem as Campones
	var alvo := _alvo(c)
	if alvo == null or c.pausa() > 0.0:
		return false
	var d := c.distancia(alvo)
	if d < float(c.ficha["estocada"]["de"]) or d > float(c.ficha["distancia_para_golpear"]) or not c.partida.vez.pedir_fila(FILA, c, alvo):
		return false
	c.golpear(alvo)
	return true


func golpear(quem: Lutador, _alvo_dele: Lutador) -> bool:
	var c := quem as Campones
	var r: Dictionary = c.ficha["estocada"]
	c.agir("attack", c.ritmo_ataque)
	c.segurar_pose()
	Eventos.risco_anunciado.emit(c, float(r["de"]), c.alcance, float(r["meia_largura"]), c.ate_travar(), c.ate_acertar())
	return true


## Todos na faixa, até a ponta.
func acertar(quem: Lutador) -> bool:
	var c := quem as Campones
	var r: Dictionary = c.ficha["estocada"]
	for l: Lutador in c.get_tree().get_nodes_in_group(Lutador.GRUPO):
		if c.rival(l) and na_faixa(c, l.position, float(r["de"]), c.alcance, float(r["meia_largura"])):
			c.ferir(l)
	return true


static func na_faixa(c: Lutador, p: Vector3, de: float, ate: float, meia: float) -> bool:
	var v := p - c.position
	var frente := v.dot(c.global_basis.z)
	return frente >= de and frente <= ate and absf(v.dot(c.global_basis.x)) <= meia


## O Venâncio, se está mais ou menos ao alcance do passo; senão, o morto mais perto.
func _alvo(c: Campones) -> Lutador:
	if c.quem_o_chama():
		return c.provocador
	var f := c.partida.heroi_perto(c.position)
	var melhor: Lutador = f if f.vivo() else null
	for l in c.partida.mortos():
		if c.alvejavel(l) and c.distancia(l) < float(c.ficha["desvia_para_lacaio_a"]) and (melhor == null or c.distancia(l) + 1.5 < c.distancia(melhor)):
			melhor = l
	return melhor
