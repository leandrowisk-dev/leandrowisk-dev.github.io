extends Jeito
## Atira de longe. Procura um lugar de onde vê o alvo e de onde ele a vê na tela, mira (o risco no chão segue o alvo),
## trava (daí em diante o risco não se mexe) e solta. Muda de lugar a cada tiro. Foge de quem chega perto, mas não sempre:
## a corrida tem um fôlego, e quem a alcança a cala com qualquer golpe.

const FILA := "flecha"

var _ponto := Vector3.INF
var _procura := 0.0
var _foge := 0.0
## Até poder correr outra vez.
var _folego := 0.0
## Acabou de recuar, com a flecha na corda: o tiro que vem começa daí.
var _recuou := 0.0


func pensar(quem: Lutador, delta: float) -> bool:
	var c := quem as Campones
	if c.vaga != Vector3.INF:
		return false
	var r: Dictionary = c.ficha["tiro"]
	_recuou -= delta
	_procura -= delta
	_folego -= delta
	_foge -= delta
	var perto := _mais_perto(c)
	if perto == null:
		return true
	if _foge > 0.0:
		_andar(c, _ponto)
		return true
	if _folego <= 0.0 and c.distancia(perto) < float(r["foge_de_m"]):
		_foge = float(r["foge_s"])
		_folego = float(r["folego_s"])
		_ponto = _fuga(c, perto)
		_andar(c, _ponto)
		return true
	var alvo := _alvo(c, r)
	if alvo and c.pausa() <= 0.0 and c.partida.vez.pedir_fila(FILA, c, alvo, c.partida.de_longe):
		c.golpear(alvo)
		return true
	if _ponto == Vector3.INF or _procura <= 0.0 or c.pausa() > 0.0 and c.position.distance_to(_ponto) < 0.4 and _procura < 1.0:
		_procura = 2.0
		_ponto = _posto(c, r)
	if _ponto != Vector3.INF and c.position.distance_to(_ponto) > 0.4:
		_andar(c, _ponto)
	elif c.distancia(perto) < float(r["recua_de_m"]):
		_recuar_de_frente(c, perto)
	else:
		c.olhar_para(c.partida.heroi_perto(c.position).global_position)
	return true


func golpear(quem: Lutador, alvo: Lutador) -> bool:
	var c := quem as Campones
	var r: Dictionary = c.ficha["tiro"]
	c.agir("attack", c.ritmo_ataque, INF, {}, r["gesto_ao_recuar"] if _recuou > 0.0 else {})
	c.segurar_pose()
	Eventos.risco_anunciado.emit(c, float(r["sai_a_m"]), float(r["ate"]), float(r["meia_largura"]) + Flecha.CORPO, c.ate_travar(), c.ate_acertar())
	return true


func acertar(quem: Lutador) -> bool:
	var c := quem as Campones
	var f := Flecha.nova(c.partida, c, c.ficha["tiro"])
	f.dano = c.dano
	f.dano_em_lacaio = roundi(float(c.ficha["dano_em_lacaio"]))
	c.partida.add_child(f)
	Eventos.flecha_saiu.emit(f)
	_ponto = Vector3.INF  # muda de lugar a cada tiro
	return true


## O Venâncio, se dá para vê-lo e ser visto por ele; senão, o morto mais perto nas mesmas condições.
func _alvo(c: Campones, r: Dictionary) -> Lutador:
	if not c.partida.no_quadro(c.position):
		return null
	var chama := c.quem_o_chama()
	if chama and _ve(c, chama, r):
		return chama
	if _ve(c, c.partida.heroi_perto(c.position), r):
		return c.partida.heroi_perto(c.position)
	var melhor: Lutador = null
	for l in c.partida.mortos():
		if c.alvejavel(l) and _ve(c, l, r) and (melhor == null or c.distancia(l) < c.distancia(melhor)):
			melhor = l
	return melhor


func _ve(c: Campones, l: Lutador, r: Dictionary) -> bool:
	return l.vivo() and not c.nao_ve(l) and c.distancia(l) <= float(r["mira_ate"]) and c.terreno.em_reta(c.position, l.position)


## De onde atirar: à distância dela, à vista dele, com o caminho da flecha livre. O mais perto de onde está, mas não o mesmo.
func _posto(c: Campones, r: Dictionary) -> Vector3:
	var f := c.partida.heroi_perto(c.position).position
	var melhor := Vector3.INF
	var nota := INF
	var gira := c.partida.sorte.randf_range(0.0, TAU / 10.0)
	for i in 10:
		for longe: float in [float(r["fica_a"]), float(r["fica_a"]) - 1.8]:
			var p := f + Vector3(0, 0, -longe).rotated(Vector3.UP, gira + TAU * i / 10.0)
			if not c.partida.no_quadro(p) or c.terreno.limitar(p, p, 0.35).distance_to(p) > 0.05 or not c.terreno.em_reta(p, f):
				continue
			var d := c.position.distance_to(p)
			var n := d + (4.0 if d < 1.2 else 0.0) + _gente_perto(c, p) * 1.5
			if n < nota:
				nota = n
				melhor = p
	return melhor if melhor != Vector3.INF else f  # sem lugar à vista: chega mais perto pelo caminho


func _gente_perto(c: Campones, p: Vector3) -> int:
	return c.partida.lacaios.filter(func(l: Lutador) -> bool: return l.position.distance_to(p) < 3.0).size()


## Onde ficaria parada à espera, com alguém a chegar: um passo atrás de cada vez, sem largar a mira.
func _recuar_de_frente(c: Campones, de: Lutador) -> void:
	c.olhar_para(de.global_position)
	c.recua_de_frente = true
	c.direcao = c.para_longe(de.global_position) * float(c.ator.ficha["recuar_ms"]) / c.velocidade
	_ponto = c.position
	_recuou = float(c.ficha["tiro"]["recuou_ha_s"])


## Para longe de quem chegou, pelo lado mais aberto.
func _fuga(c: Campones, de: Lutador) -> Vector3:
	var fora := c.position - de.position
	fora.y = 0.0
	fora = fora.normalized() if fora.length() > 0.05 else Vector3.BACK
	var melhor := c.position
	for giro: float in [0.0, 0.7, -0.7, 1.4, -1.4]:
		var p := c.terreno.limitar(c.position, c.position + fora.rotated(Vector3.UP, giro) * 5.0, 0.35)
		if c.terreno.em_reta(c.position, p) and p.distance_to(de.position) > melhor.distance_to(de.position) + 0.3:
			melhor = p
	return melhor


func _mais_perto(c: Campones) -> Lutador:
	var melhor: Lutador = c.partida.heroi_perto(c.position) if c.partida.heroi_perto(c.position).vivo() and not c.nao_ve(c.partida.heroi_perto(c.position)) else null
	for l in c.partida.mortos():
		if c.alvejavel(l) and (melhor == null or c.distancia(l) < c.distancia(melhor)):
			melhor = l
	return melhor


func _andar(c: Campones, ponto: Vector3) -> void:
	if c.position.distance_to(ponto) > 0.25:
		c.andar_ate(ponto)
