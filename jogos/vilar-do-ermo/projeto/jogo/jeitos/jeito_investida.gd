extends Jeito
## Chefe que há uns segundos não tem o Venâncio perto corre para ele, em linha reta: é a resposta a quem só atira de longe.
## A faixa no chão segue o alvo, trava, e aí ele vai. Um passo de lado ou a esquiva livram. Os mortos no caminho levam o golpe e são afastados; só o Venâncio o para.
##
## Vem por cima do jeito de lutar que ele já tem: o `Campones` pergunta aqui antes de tudo. Números em regras.json, `investida`.

const FILA := "investida"
## Fração do passo pedido que ainda é andar; menos que isso, bateu na parede.
const ANDOU := 0.3

var _r: Dictionary = Dados.tabela("regras")["investida"]
## Há quanto tempo o Venâncio não está perto dele. Os mortos não contam: estão sempre em cima do chefe, e ele nunca corria.
var _so := 0.0
## Do anúncio até correr. Abaixo de zero, corre.
var _aviso := 0.0
var _resta := 0.0
var _onde := Vector3.ZERO
var _passo := 0.0
var _alvo: Lutador
## Quem se esquivou já passou por ele: não leva na mesma corrida.
var _livres: Array[Lutador] = []


## Devolve se é ele quem manda neste passo.
func pensar(quem: Lutador, delta: float) -> bool:
	var c := quem as Campones
	if c.estado == Campones.Estado.INVESTE:
		if _aviso > 0.0:
			_avisar(c, delta)
		else:
			_correr(c, delta)
		return true
	_so = 0.0 if not c.na_luta() or c.distancia(c.partida.heroi_perto(c.position)) < float(_r["perto_m"]) else _so + delta
	if _so < float(_r["sem_ninguem_s"]) * float(c.medida()["espera_da_investida"]) or not c.pode_investir() or c.agua_s > 0.0:
		return false
	var alvo := c.partida.heroi_perto(c.position)
	if not alvo.vivo() or c.distancia(alvo) > float(_r["ate_m"]) or not c.partida.no_quadro(c.position) or not c.terreno.em_reta(c.position, alvo.position):
		return false
	c.partida.vez.soltar(c)
	if not c.partida.vez.pedir_fila(FILA, c, alvo):
		return false
	_comecar(c, alvo)
	return true


func _comecar(c: Campones, alvo: Lutador) -> void:
	_so = 0.0
	_alvo = alvo
	_livres.clear()
	_aviso = float(_r["aviso_s"])
	_resta = minf(c.distancia(alvo) + float(_r["passa_m"]), float(_r["ate_m"]))
	c.estado = Campones.Estado.INVESTE
	c.olhar_para(alvo.global_position)
	c.agir("attack")
	c.ator.segurar(float(_r["pose_anim_s"]), _aviso + 1.0)  # a arma fica no alto até ele largar a correr
	Eventos.risco_anunciado.emit(c, 0.4, _resta, float(_r["meia_largura"]) + Flecha.CORPO, float(_r["trava_s"]), _aviso)
	Eventos.investida_anunciada.emit(c)


func _avisar(c: Campones, delta: float) -> void:
	_aviso -= delta
	if float(_r["aviso_s"]) - _aviso < float(_r["trava_s"]) and is_instance_valid(_alvo):
		c.olhar_para(_alvo.global_position)
	if _aviso <= 0.0:
		c.ator.soltar()
		_onde = c.position
		_passo = 0.0
		c.direcao = c.global_basis.z


func _correr(c: Campones, _delta: float) -> void:
	var andou := c.position.distance_to(_onde)
	_resta -= andou
	var parou := _passo > 0.0 and andou < _passo * ANDOU
	_onde = c.position
	var bateu := _no_caminho(c)
	var acertou := bateu != null and c.ferir(bateu)
	if bateu and not (acertou and c.partida.e_heroi(bateu)):
		_livres.append(bateu)
		if acertou and is_instance_valid(bateu):
			var lado := signf((bateu.position - c.position).dot(c.global_basis.x))
			bateu.empurrar(c.global_basis.x * (lado if lado != 0.0 else 1.0) * float(_r["empurra_m"]))
		bateu = null
	if bateu:
		bateu.empurrar(c.global_basis.z * float(_r["empurra_m"]))
	if bateu or parou or _resta <= 0.0 or c.agua_s > 0.0:  # entrou na água: acaba ali
		c.acabar_a_investida(float(_r["descansa_s"]))
		return
	c.direcao = c.global_basis.z
	_passo = float(_r["velocidade"]) * c.vagar() / Engine.physics_ticks_per_second


## O mais perto que ele toca agora, do lado de lá.
func _no_caminho(c: Campones) -> Lutador:
	var melhor: Lutador = null
	for l: Lutador in c.get_tree().get_nodes_in_group(Lutador.GRUPO):
		if not c.rival(l) or l in _livres:
			continue
		var v := l.position - c.position
		if v.dot(c.global_basis.z) < 0.0 or v.dot(c.global_basis.z) > float(_r["toca_m"]) or absf(v.dot(c.global_basis.x)) > float(_r["meia_largura"]) + Flecha.CORPO:
			continue
		if melhor == null or c.distancia(l) < c.distancia(melhor):
			melhor = l
	return melhor
