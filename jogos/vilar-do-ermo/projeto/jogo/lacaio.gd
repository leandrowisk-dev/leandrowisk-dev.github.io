class_name Lacaio
extends Lutador
## Morto erguido: segue o Venâncio e briga sozinho com quem chega perto.

var partida: Palco
## Já saiu da terra: luta e pode ser atingido.
var pronto := false
## Só aparece (cortejo da vitória ou volta de quem se perdeu); não ocupa conta nova.
var figurante := false
var alvo: Lutador
## Segundos que ainda fica de pé; INF = até cair. Só quem veio a mais no cortejo tem prazo.
var dura := INF
var _r: Dictionary = Dados.tabela("regras")["lacaio"]
var _reve := 0.0
var _pausa := 0.0
var _longe := 0.0
var _risco: BaseMaterial3D
var _forca_risco := 1.0


static func novo(da_partida: Palco, onde: Vector3) -> Lacaio:
	var l := Lacaio.new()
	l.name = "Lacaio"
	l.partida = da_partida
	l.terreno = da_partida.terreno
	l.position = onde
	l.equipe = "frade"
	l.max_atacantes = int(da_partida.regras["medo"]["atacantes_por_lacaio"])
	l.ator.slug = l._r["slug"]
	l.vida_maxima = int(l._r["vida"])
	l.velocidade = float(l._r["velocidade"])
	l.dano = int(l._r["dano"])
	l.alcance = float(l._r["alcance"])
	l.cone = float(l._r["cone"])
	l.ritmo_ataque = float(l._r["ritmo_ataque"])
	return l


func _ready() -> void:
	super()
	remove_from_group(GRUPO)  # debaixo do chão ninguém o acerta
	_risco = ator.malhas[0].get_active_material(0).duplicate()
	_forca_risco = _risco.emission_energy_multiplier
	ator.malhas[0].set_surface_override_material(0, _risco)
	_nascer()


func _nascer() -> void:
	pronto = false
	# sem mistura: misturar com o parado mostraria o lacaio de pé antes de nascer
	ator.agir("spawn", float(Dados.tabela("regras")["erguer"]["ritmo"]), {}, 0.0)
	livre_em = INF


## Chamado interrompido: volta para debaixo da terra.
func desistir(segundos: float) -> void:
	vida = 0
	var queda := create_tween().set_process_mode(Tween.TWEEN_PROCESS_PHYSICS)
	queda.tween_property(self, "position:y", -2.0, segundos)
	queda.tween_callback(queue_free)


## Estalar ossos: some de uma vez, sem cair. Quem fere os outros é a `Luta`.
func estourar() -> void:
	vida = 0
	partida.perder_lacaio(self)
	remove_from_group(GRUPO)
	hide()
	create_tween().set_process_mode(Tween.TWEEN_PROCESS_PHYSICS).tween_callback(queue_free).set_delay(0.3)


func morrer() -> void:
	partida.perder_lacaio(self)
	super()


func _physics_process(delta: float) -> void:
	super(delta)
	if ator.acao == "spawn":
		_acender(_r["risco_acende_anim_s"], false)
	elif ator.acao == "death":
		_acender(_r["risco_apaga_anim_s"], true)


func _acender(janela: Array, apagando: bool) -> void:
	var f := clampf(inverse_lerp(janela[0], janela[1], ator.tempo), 0.0, 1.0)
	_risco.emission_energy_multiplier = _forca_risco * (1.0 - f if apagando else f)


func _pensar(delta: float) -> void:
	direcao = Vector3.ZERO
	if not pronto or figurante or partida.acabou():
		return
	_pausa -= delta
	_reve -= delta
	dura -= delta
	if dura <= 0.0:
		morrer()
		return
	velocidade = float(_r["velocidade"]) * (float(partida.ordem["velocidade"]) if partida.avancando() else 1.0)
	if _reve <= 0.0 or not _serve(alvo):
		_reve = float(_r["trocar_alvo_s"])
		alvo = _escolher()
	if preso():
		return
	if _perdido(delta):
		return
	if alvo:
		_brigar()
	elif partida.avancando():
		if position.distance_to(_ponto_da_ordem()) > 1.2:
			_andar_ate(_ponto_da_ordem())
	else:
		_seguir()


func _brigar() -> void:
	var d := distancia(alvo)
	if d > alcance * 0.8:
		_andar_ate(alvo.global_position)
		return
	olhar_para(alvo.global_position)
	if _pausa <= 0.0:
		agir("attack", ritmo_ataque)
		var p: Array = _r["pausa_entre_golpes_s"]
		_pausa = ator.duracao / ritmo_ataque + partida.sorte.randf_range(p[0], p[1])


func _seguir() -> void:
	var dono := partida.frade
	# cada um tem seu lugar atrás do Venâncio, para não andarem empilhados
	var f: Dictionary = Dados.tabela("rpg")["exercito"]["formacao"]
	var n := partida.lacaios.find(self)
	var por_fila := int(f["por_fila"])
	var lado := (n % por_fila - (por_fila - 1) / 2.0) * float(f["distancia_lado"])
	var fila := 0.9 + floorf(float(n) / por_fila) * float(f["distancia_fila"])
	var atras := dono.global_position - dono.global_basis.z * fila + dono.global_basis.x * lado
	if distancia(dono) > float(_r["seguir_distancia"]) + fila - 0.9:
		_andar_ate(atras)


func _andar_ate(ponto: Vector3) -> void:
	var d := terreno.rumo(position, ponto) - position
	d.y = 0.0
	direcao = d.normalized()


func _ponto_da_ordem() -> Vector3:
	var quem: Variant = partida.ordem["alvo"]
	return (quem as Lutador).position if is_instance_valid(quem) and (quem as Lutador).vivo() else partida.ordem["ponto"]


func _golpe_no_ponto() -> void:
	var a := alvo_a_frente(alcance, cone)
	if a:
		a.apanhar(roundi(dano * (float(partida.ordem["dano"]) if partida.avancando() else 1.0)), self)


func _serve(c: Lutador) -> bool:
	if partida.avancando():  # mandado avançar, só interessa quem está onde ele apontou
		return is_instance_valid(c) and c.vivo() and c.na_luta() and c.position.distance_to(_ponto_da_ordem()) <= float(partida.ordem["raio"])
	return is_instance_valid(c) and c.vivo() and c.na_luta() \
		and distancia(c) <= float(_r["raio_de_busca"]) \
		and partida.frade.distancia(c) <= float(_r["coleira"])


func _escolher() -> Lutador:
	var melhor: Lutador = null
	var nota := INF
	var e: Dictionary = partida.regras["exercito"]
	for c in partida.camponeses:
		if not _serve(c):
			continue
		var n := distancia(c)
		if c == partida.foco:
			n -= float(e["foco_vale_m"])
		# não vão sete em cima de um só
		for l: Lacaio in partida.lacaios:
			if l != self and l.alvo == c:
				n += float(e["cheio_custa_m"])
		if n < nota:
			nota = n
			melhor = c
	return melhor


## Ficou para trás: ressurge ao lado do Venâncio com a mesma vida.
func _perdido(delta: float) -> bool:
	_longe = _longe + delta if distancia(partida.frade) > float(_r["perdido_distancia"]) else 0.0
	if _longe < float(_r["perdido_s"]):
		return false
	_longe = 0.0
	var perto := partida.frade.position
	position = terreno.limitar(perto, perto - partida.frade.global_basis.z * 1.2, raio)
	remove_from_group(GRUPO)
	_nascer()
	return true


func _deve_tropecar() -> bool:
	return _imune_tropeco <= 0.0


func tropecar() -> void:
	_imune_tropeco = float(_r["imunidade_tropeco_s"])
	agir("hit")


func _ao_terminar(acao: String) -> void:
	if acao == "spawn":
		pronto = true
		if not figurante:
			add_to_group(GRUPO)
	elif acao == "death":
		var espera := float(_r["some_apos_queda_s"])
		var queda := create_tween().set_process_mode(Tween.TWEEN_PROCESS_PHYSICS)
		queda.tween_property(self, "position:y", -0.6, 0.6).set_delay(espera)
		queda.tween_callback(queue_free)
