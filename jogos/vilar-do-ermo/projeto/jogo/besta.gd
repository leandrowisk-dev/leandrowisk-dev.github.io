class_name Besta
extends Lutador
## A Besta do Ossário: a Suprema que ergue um monte de ossos de 3,5 m. Vai aos inimigos mais perto e pisa, um punho de cada vez, até acabar o
## tempo ou a vida. Ocupa o lugar de alguns lacaios, que voltam quando ela cai. Quem fere e quem devolve os lacaios é a `Luta`.
## Os tempos dos gestos estão em regras.json, `besta`, e vêm do animacao.md dela.

var partida: Palco
var comando: Comando
## Os números da habilidade, no grau e com as escolhas dele.
var regra: Dictionary = {}
var teto := TetoPorUso.new()
## Os lacaios de quem ela tomou o lugar: [{vida (parte), elite, emprestado}].
var guardados: Array[Dictionary] = []
## O tempo que ainda fica de pé. Conta desde que começa a sair da terra.
var resta := 0.0
var pisadas := 0
var rugidos := 0
var _ruge_s := 0.0
var _r: Dictionary = Dados.tabela("regras")["besta"]
var _brilho: BaseMaterial3D
## A tinta de onde saem as de todas. Fica viva: sem ninguém a usá-lo, a Godot deita fora o sombreador, e montá-lo outra vez trava a luta.
static var _tinta: BaseMaterial3D
var _aceso := 1.0
var _tapa_s := 0.0
var _tapa := 0.0


static func nova(da_partida: Palco, da_regra: Dictionary, de: Comando, onde: Vector3) -> Besta:
	var b := Besta.new()
	b.name = "Besta"
	b.partida = da_partida
	b.comando = de
	b.dono = de.quem
	b.regra = da_regra
	b.teto.recomecar(da_regra["teto_por_uso_pct"])
	b.resta = float(da_regra["dura_s"])
	b.terreno = da_partida.terreno
	b.position = onde
	b.equipe = "frade"
	b.raio = float(b._r["raio_m"])
	b.velocidade = float(b._r["anda_ms"]) if da_regra.get("anda", true) else 0.0
	b.giro = float(b._r["giro"])
	b.max_atacantes = int(b._r["max_atacantes"])
	b.vida_maxima = roundi(float(Dados.tabela("regras")["lacaio"]["vida"]) * float(da_regra["vida_dela"]) * de.heroi.vezes("lacaio_vida_pct"))
	b.ator.slug = b._r["slug"]
	return b


## Quantos lugares do exército ela ocupa.
func lugares() -> int:
	return mini(int(regra["lugares"]), comando.contas_maximas)


func _ready() -> void:
	super()
	remove_from_group(GRUPO)  # a sair da terra ninguém a acerta
	if not Ator.so_regras:
		if _tinta == null:
			_tinta = ator.malhas[0].get_active_material(0).duplicate()
			# o pontilhado de quando tapa o dono: sempre ligado, para o sombreador ser um só. Bem perto = inteira
			_tinta.distance_fade_mode = BaseMaterial3D.DISTANCE_FADE_PIXEL_DITHER
			_tinta.distance_fade_min_distance = 0.0
			_tinta.distance_fade_max_distance = 0.01
			_tinta.get_rid()  # só aqui a Godot liga o material ao sombreador; sem isto a cópia guardada não segura nada
		_brilho = _tinta.duplicate()
		_aceso = _brilho.emission_energy_multiplier
		ator.malhas[0].set_surface_override_material(0, _brilho)
	agir("spawn", 1.0, INF, _treme("nasce").merged({"ruge": _r["ruge_anim_s"]}))


## Os instantes em que o chão sente o peso dela, como marcos da ação.
func _treme(quando: String) -> Dictionary:
	var marcos := {}
	var todos: Array = _r["treme_anim_s"][quando]
	for i in todos.size():
		marcos["treme_%d" % i] = todos[i]
	return marcos


func _pensar(delta: float) -> void:
	direcao = Vector3.ZERO
	resta -= delta
	if _ruge_s > 0.0:
		_ruge_s -= delta
		if _ruge_s <= 0.0:
			max_atacantes = int(_r["max_atacantes"])
	if ator.acao == "spawn":
		return
	if resta <= 0.0 or partida.acabou():
		cair()
		return
	var alvo := _alvo()
	var perto := alvo != null and distancia(alvo) <= float(_r["pisa_a_ate_m"])
	if ator.acao == "stomp":
		if perto:
			_virar(alvo.global_position, delta)
		return
	if perto:
		_pisar(float(_r["entra_no_golpe_anim_s"]))
	elif alvo:
		_andar_ate(alvo.global_position)
	elif distancia(dono) > float(_r["segue_a_m"]):
		_andar_ate(dono.global_position)


func _alvo() -> Lutador:
	var melhor: Lutador = null
	for c in partida.camponeses:
		if c.vivo() and c.na_luta() and c.is_in_group(GRUPO) and dono.distancia(c) <= float(_r["coleira_m"]) and not partida.dentro_da_cerca(c.position) \
				and (melhor == null or distancia(c) < distancia(melhor)):
			melhor = c
	return melhor


func _andar_ate(ponto: Vector3) -> void:
	var d := terreno.rumo(position, ponto) - position if terreno else ponto - position
	d.y = 0.0
	direcao = d.normalized() if velocidade > 0.0 else Vector3.ZERO


## Entre um pisão e outro vira-se devagar; com o punho no ar, não.
func _virar(para: Vector3, delta: float) -> void:
	for q: Array in _r["punho_no_ar_anim_s"]:
		if ator.tempo >= float(q[0]) and ator.tempo <= float(q[1]):
			return
	var d := para - global_position
	rotation.y = lerp_angle(rotation.y, atan2(d.x, d.z), 1.0 - exp(-float(_r["giro_a_pisar"]) * delta))


func _pisar(desde: float, mistura := -1.0) -> void:
	var marcos := {}
	var acertos: Array = _r["acertos_anim_s"]
	for i in acertos.size():
		if float(acertos[i]) > desde:
			marcos["pisa_%d" % i] = acertos[i]
	ator.agir("stomp", 1.0, marcos, float(_r["mistura_s"]) if mistura < 0.0 else mistura)
	ator.saltar_para(desde)
	livre_em = INF


func _ao_marco(nome_dele: String) -> void:
	if nome_dele.begins_with("treme"):
		Eventos.besta_tremeu.emit(global_position, 1.0)
	elif nome_dele == "ruge":
		_rugir()
	elif nome_dele == "cabeca":
		partida.besta_desabou(self)
	elif nome_dele.begins_with("pisa"):
		pisadas += 1
		partida.besta_pisou(self, centro(), int(nome_dele.get_slice("_", 1)))
		if vivo() and rugidos == 1 and resta <= float(regra["dura_s"]) / 2.0:
			_rugir()
		if vivo() and (_alvo() == null or distancia(_alvo()) > float(_r["pisa_a_ate_m"])):
			ator.soltar()


## Quem está perto, menos o chefe, larga o que fazia e vem a ela. Já lhe podem bater: o corpo está todo fora da terra.
func _rugir() -> void:
	rugidos += 1
	add_to_group(GRUPO)
	_ruge_s = float(regra["ruge_s"])
	max_atacantes = int(_r["atacantes_a_rugir"])
	partida.besta_rugiu(self)


## O meio da roda em que o pisão fere, à frente dela.
func centro() -> Vector3:
	return global_position + global_basis.z * float(_r["centro_a_m"])


## Onde o punho deste pisão bate: 0 = o direito.
func punho(qual: int) -> Vector3:
	return centro() + global_basis.x * float(_r["punho_ao_lado_m"]) * (-1.0 if qual == 0 else 1.0)


func _ao_terminar(acao: String) -> void:
	if acao == "spawn":
		add_to_group(GRUPO)
		_pisar(float(_r["entra_no_golpe_anim_s"]), 0.0)
	elif acao == "stomp":
		_pisar(0.0, 0.0)
	elif acao == "death":
		var queda := create_tween().set_process_mode(Tween.TWEEN_PROCESS_PHYSICS)
		queda.tween_property(self, "position:y", -1.6, float(_r["afunda_s"])).set_delay(float(_r["fica_s"]))
		queda.tween_callback(queue_free)


## Nada a para: nem tropeço, nem empurrão.
func _deve_tropecar() -> bool:
	return false


func empurrar(_passo: Vector3) -> void:
	pass


## Acabou o tempo, a vida, ou ele. Os ossos desfazem-se.
func cair() -> void:
	if vida > 0:
		morrer()


func morrer() -> void:
	vida = 0
	direcao = Vector3.ZERO
	remove_from_group(GRUPO)
	ator.agir("death", 1.0, _treme("cai").merged({"cabeca": _r["cabeca_no_chao_anim_s"]}), float(_r["mistura_ao_cair_s"]))
	partida.besta_caiu(self)


# --- o que se vê ---

func _process(delta: float) -> void:
	super(delta)
	if _brilho == null:
		return
	var f := 1.0
	if ator.acao == "spawn":
		f = clampf(inverse_lerp(_r["olhos_acendem_anim_s"][0], _r["olhos_acendem_anim_s"][1], ator.tempo), 0.0, 1.0)
	elif ator.acao == "death":
		f = 1.0 - clampf(ator.tempo / float(_r["olhos_apagam_anim_s"]), 0.0, 1.0)
	_brilho.emission_energy_multiplier = _aceso * f
	var camera := get_viewport().get_camera_3d()
	if camera == null:
		return
	_tapa_s -= delta
	if _tapa_s <= 0.0:
		_tapa_s = float(_r["tapa"]["ve_a_cada_s"])
		_tapa = 1.0 if vivo() and _tapa_o_dono(camera) else 0.0
	var quanto := move_toward(clampf(_brilho.distance_fade_max_distance / (global_position.distance_to(camera.global_position) * float(_r["tapa"]["vezes_a_distancia"])), 0.0, 1.0), _tapa, delta * 4.0)
	_brilho.distance_fade_max_distance = maxf(quanto * global_position.distance_to(camera.global_position) * float(_r["tapa"]["vezes_a_distancia"]), 0.01)
	_mostrar_o_rosto(camera, delta)


## O dono está atrás do corpo dela, visto da câmara? A gente comum lê-se pelos nomes e pela roda; ele tem de se ver sempre.
func _tapa_o_dono(camera: Camera3D) -> bool:
	var fundo := -camera.global_basis.z
	fundo.y = 0.0
	fundo = fundo.normalized()
	var d := dono.global_position - global_position
	var atras := d.dot(fundo)
	return atras > 0.0 and atras < float(_r["tapa"]["atras_m"]) and absf(d.dot(fundo.cross(Vector3.UP))) < float(_r["tapa"]["ao_lado_m"])


## De lado para a câmara o golpe não se lê: a pisar, o corpo desenhado fica sempre um pouco virado. A regra não sabe.
func _mostrar_o_rosto(camera: Camera3D, delta: float) -> void:
	var quer := 0.0
	if ator.acao == "stomp":
		var ao_lado := camera.global_basis.x
		var falta := wrapf(global_rotation.y - atan2(ao_lado.x, ao_lado.z), -PI, PI)
		if absf(falta) > PI / 2.0:
			falta = wrapf(falta - PI, -PI, PI)
		var minimo := deg_to_rad(float(_r["de_lado_minimo_graus"]))
		if absf(falta) < minimo:
			quer = (minimo if falta >= 0.0 else -minimo) - falta
	ator.rotation.y = lerp_angle(ator.rotation.y, quer, 1.0 - exp(-9.0 * delta))
