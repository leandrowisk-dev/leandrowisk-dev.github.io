class_name Ator
extends Node3D
## Corpo animado de um personagem do Estúdio de Personagens.
## Cuida só do que se vê: carregar o .glb, misturar animações, avisar a hora do golpe
## e trocar o equipamento. Quem anda, apanha e decide é o nó de cima.
##
## O tempo da ação é contado aqui, no passo fixo da física, e não pelo AnimationPlayer: assim
## o golpe acerta na mesma hora em qualquer celular, mesmo com o desenho lento.

## O golpe encostou (tempo tirado do animacao.md do personagem). É aqui que o dano acontece.
signal impacto(acao: String)
## Outros momentos da ação, pedidos em `agir(..., marcos)`.
signal marco(nome: String)
signal terminou(acao: String)

const MISTURA := 0.15
const IMPACTO := "impacto"
## A Godot liga a repetição e corta o "-loop" do nome ao importar: idle-loop vira idle.
const CICLOS: Array[String] = ["idle", "walk", "walk_back", "run"]

## Desliga o desenho do movimento (o piloto de testes joga centenas de partidas sem ninguém ver).
static var so_regras := false

## O nome da roupa de baixo em kits/<encaixe>: o que se vê sem peça vestida.
const DE_BAIXO := "0"

var slug := ""
var ficha: Dictionary = {}
var tocador: AnimationPlayer
var esqueleto: Skeleton3D
var acao := ""
## Posição dentro da animação da ação atual, em segundos.
var tempo := 0.0
var ritmo := 1.0
var duracao := 0.0
var malhas: Array[MeshInstance3D] = []
var _pecas: Dictionary = {}
var _marcos: Array = []
var _vez := 0
var _gelo := 0.0
var _recupera := 0.0
## Pausa pedida em `segurar`: em que ponto da animação e quanto ainda falta.
var _segura_em := -1.0
var _segura := 0.0
## O gesto que se vê no lugar da ação (`agir(..., como)`), a velocidade dele e a que passa a valer depois do efeito.
var gesto := ""
var _passo := 1.0
var _passo_depois := 1.0
var _gesto_ate := -1.0
## O gesto não para em `segurar`: anda mais devagar, e chega à mesma hora.
var _corre := false
## Ponto em que o desenho espera a pausa da regra acabar (`como.pausa`). -1 = não espera.
var _espera_em := -1.0


## Gesto parcial: só alguns ossos, por cima do que o corpo já faz (beber a andar). [tipo da trilha, trilha, osso]
var _por_cima: Array[Array] = []
var _cima: Animation
var _cima_s := -1.0
var _cima_ate := 0.0
var _cima_entra := 0.08
var _cima_sai := 0.1
## Nome do gesto e da máscara -> trilhas dele, para não as procurar de novo.
var _mascaras: Dictionary = {}

## Como se segura a arma que ele tem (dados/posturas.json). Vazio = como o cajado: tudo vem das próprias ações.
var postura: Dictionary = {}
## Para que lado andam os pés, a contar de onde ele olha: só com um gesto por cima, em que o tronco fica no alvo.
var pes := 0.0
var _pes_vistos := 0.0
## O gesto da arma por cima do ciclo: a animação, o segundo em que vai, a que passo e quando acaba. -1 = nenhum.
var _tiro: Animation
var _tiro_s := -1.0
var _tiro_passo := 1.0
var _tiro_ate := 0.0
var _tiro_sai := 0.12
## A ação de agora é um desses gestos: as pernas são do ciclo.
var _so_o_tronco := false
## [tipo, trilha, osso] do tronco e, à parte, da bacia para baixo.
var _do_tronco: Array[Array] = []
var _das_pernas: Array[Array] = []
var _pernas := 0.0
## De que pose este gesto partiu, para se emendar no anterior sem salto: {osso: [giro, lugar]}.
var _partiu: Dictionary = {}
## A ponta do que balança (o terço), agora e antes, no espaço do corpo; e o tempo que falta andar. INF = ainda não está pendurada.
var _pende := Vector3.INF
var _pendia := Vector3.ZERO
var _pende_s := 0.0
## [osso, giro] dos dedos fechados.
var _dedos: Array[Array] = []


func carregar(novo_slug: String) -> bool:
	slug = novo_slug
	ficha = Dados.ficha(slug)
	if ficha.is_empty():
		push_error("Personagem fora do elenco: %s (rode importar_personagem.py)" % slug)
		return false
	for filho in get_children():
		filho.queue_free()
	_pecas.clear()
	var corpo := Dados.modelo(slug).instantiate()
	add_child(corpo)
	tocador = corpo.find_children("*", "AnimationPlayer", true, false)[0]
	esqueleto = corpo.find_children("*", "Skeleton3D", true, false)[0]
	tocador.playback_default_blend_time = MISTURA
	tocador.active = not so_regras
	tocador.mixer_applied.connect(_depois_da_pose)
	_mascaras.clear()
	_cima_s = -1.0
	_tiro_s = -1.0
	postura = {}
	_dedos.clear()
	malhas.assign(corpo.find_children("*", "MeshInstance3D", true, false))
	for encaixe: String in ficha.get("kits", {}):
		equipar(encaixe, DE_BAIXO)
	acao = "idle"
	_tocar("idle", 0.0)  # sem mistura: não vem de nenhuma pose, senão sai da T-pose
	tocador.advance(0.0)
	return true


func tem(nome: String) -> bool:
	return tocador != null and tocador.has_animation(nome)


## Parado, andando ou correndo, na cadência certa para o pé não patinar. `de_costas` = recua sem tirar os olhos do outro.
func locomover(velocidade: float, de_costas := false) -> void:
	if ocupado():
		if _so_o_tronco:  # o gesto é só do tronco: as pernas continuam a andar
			_no_ciclo(velocidade)
		return
	pes = 0.0
	if de_costas and velocidade >= 0.1 and tem("walk_back"):
		acao = _trocar("walk_back", velocidade / float(ficha["recuar_ms"]))
		return
	acao = _no_ciclo(velocidade)


## O ciclo desta velocidade, na cadência certa. Devolve o nome dele.
func _no_ciclo(velocidade: float) -> String:
	var andar: float = ficha.get("andar_ms", 0.9)
	var correr: float = ficha.get("correr_ms", 2.4)
	if velocidade < 0.1:
		return _trocar("idle", 1.0)
	if velocidade < (float(postura["corre_acima_ms"]) if _so_o_tronco else (andar + correr) / 2.0):
		return _trocar("walk", velocidade / andar)
	return _trocar("run", velocidade / correr)


## Ação única (attack, hit, cast, death...). Volta ao parado sozinha, menos a morte.
## `marcos` = {nome: posição na animação}; cada um sai no sinal `marco`.
## `como` = {anim, mistura, efeito, depois}: o que se VÊ no lugar da ação. A regra não sabe: tempo, `acao` e sinais continuam os de `nome`.
## `efeito` = posição, na animação da regra, em que os dois se encontram (sem ela, o impacto). `depois` = velocidade daí em diante
## (sem ela, a que faz os dois acabarem juntos). `de` = onde o gesto começa (0). `corrido` = não para em `segurar`, anda mais devagar.
## `pausa` = o gesto vai no passo dele até este ponto, e aí espera a pausa da regra acabar.
func agir(nome: String, novo_ritmo := 1.0, marcos := {}, mistura := MISTURA, como := {}) -> bool:
	if not tem(nome) or acao == "death":
		return false
	acao = nome
	_vez += 1
	tempo = 0.0
	ritmo = novo_ritmo
	duracao = tocador.get_animation(nome).length
	_gelo = 0.0
	_recupera = 0.0
	_segura_em = -1.0
	_marcos.clear()
	gesto = ""
	_so_o_tronco = false
	_passo = 1.0
	_gesto_ate = -1.0
	_corre = false
	_espera_em = -1.0
	var batida: float = ficha.get("impactos", {}).get(nome, -1.0)
	if batida >= 0.0:
		_marcos.append([batida, IMPACTO])
	for m: String in marcos:
		_marcos.append([float(marcos[m]), m])
	_marcos.sort()
	if not como.is_empty() and _desenhar_como(como):
		return true
	tocador.speed_scale = 1.0  # a corrida mexe nisto; o golpe tem o próprio tempo
	tocador.stop(true)
	_tocar(nome, mistura, novo_ritmo)
	if mistura == 0.0:
		tocador.advance(0.0)
	return true


## Mostra outro gesto no lugar da ação que acabou de começar. O gesto anda no passo que faz o efeito dele cair junto com o da regra.
func _desenhar_como(g: Dictionary) -> bool:
	var nome: String = g["anim"]
	var batidas: Dictionary = ficha.get("impactos", {})
	var quando := float(g.get("efeito", batidas.get(acao, -1.0)))
	if not tem(nome) or not batidas.has(nome) or quando <= 0.0:
		push_error("%s: não sei mostrar %s no lugar de %s" % [slug, nome, acao])
		return false
	var batida: float = batidas[nome]
	var de_novo := tocador.assigned_animation == nome
	gesto = nome
	if g.get("por_cima", false) and not postura.is_empty():
		_atirar_por_cima(nome, batida / (quando / ritmo))
		return true
	_gesto_ate = quando
	var de := float(g.get("de", 0.0))
	_corre = g.get("corrido", false)
	_espera_em = float(g.get("pausa", -1.0))
	_passo = (batida - de) / (quando / ritmo) if _espera_em < 0.0 else 1.0
	_passo_depois = float(g.get("depois", 0.0))
	if _passo_depois <= 0.0:
		_passo_depois = (tocador.get_animation(nome).length - batida) / maxf((duracao - quando) / ritmo, 0.01)
	if de_novo:
		tocador.stop(true)
	var mistura := float(g.get("mistura", MISTURA))
	_tocar(nome, mistura)
	tocador.seek(de, mistura == 0.0)
	tocador.speed_scale = _passo
	return true


## O gesto da arma por cima do ciclo: os pés não param. Parte da pose em que o corpo está, que pode ser a do gesto anterior.
func _atirar_por_cima(nome: String, passo: float) -> void:
	_so_o_tronco = true
	if so_regras:
		return
	if tocador.current_animation not in (postura["ciclos"] as Dictionary).values():
		_tocar(_clipe("idle"))
		tocador.speed_scale = 1.0
	_tiro = tocador.get_animation(nome)
	if not _mascaras.has(nome):
		var tudo := _trilhas_de(_tiro, [postura["bacia"]], [])
		var tronco := _trilhas_de(_tiro, [postura["por_cima"]], [])
		var ossos := tronco.map(func(p: Array) -> int: return p[2])
		_mascaras[nome] = [tronco, tudo.filter(func(p: Array) -> bool: return p[2] not in ossos)]
	_do_tronco = _mascaras[nome][0]
	_das_pernas = _mascaras[nome][1]
	_partiu.clear()
	for p in _do_tronco + _das_pernas:
		_partiu[p[2]] = [esqueleto.get_bone_pose_rotation(p[2]), esqueleto.get_bone_pose_position(p[2])]
	_pernas = 1.0 if tocador.current_animation == _clipe("idle") else 0.0
	_tiro_s = 0.0
	_tiro_passo = passo
	_tiro_ate = _tiro.length
	_tiro_sai = float(postura["sai_s"])


## Larga o gesto da arma, em `segundos`.
func _largar_o_tiro(segundos: float) -> void:
	if _tiro_s >= 0.0 and _tiro_s + segundos * _tiro_passo < _tiro_ate:
		_tiro_ate = _tiro_s + segundos * _tiro_passo
		_tiro_sai = segundos


## Põe `nome` por cima do ciclo de agora, só nos ossos de `raizes` (com tudo o que pende deles) e nos `soltos`.
## Não é ação: a regra não sabe, e golpe ou esquiva por cima dela a fazem sair depressa.
func por_cima(nome: String, raizes: Array, soltos: Array, entra := 0.08, sai := 0.1) -> bool:
	if so_regras or ocupado() or not tem(nome):
		return false
	_cima = tocador.get_animation(nome)
	if not _mascaras.has(nome):
		_mascaras[nome] = _trilhas_de(_cima, raizes, soltos)
	_por_cima = _mascaras[nome]
	_cima_s = 0.0
	_cima_ate = _cima.length
	_cima_entra = entra
	_cima_sai = sai
	return true


## Em que segundo o gesto parcial está. -1 = nenhum.
func por_cima_em() -> float:
	return _cima_s


func _trilhas_de(a: Animation, raizes: Array, soltos: Array) -> Array[Array]:
	var entram: Array[int] = []
	for i in esqueleto.get_bone_count():  # pai vem sempre antes do filho
		if esqueleto.get_bone_name(i) in raizes or esqueleto.get_bone_name(i) in soltos or esqueleto.get_bone_parent(i) in entram and esqueleto.get_bone_name(esqueleto.get_bone_parent(i)) not in soltos:
			entram.append(i)
	var saida: Array[Array] = []
	for t in a.get_track_count():
		var osso := esqueleto.find_bone(a.track_get_path(t).get_concatenated_subnames())
		if osso in entram and a.track_get_type(t) in [Animation.TYPE_ROTATION_3D, Animation.TYPE_POSITION_3D]:
			saida.append([a.track_get_type(t), t, osso])
	return saida


func _process(delta: float) -> void:
	_pende_s = minf(_pende_s + delta, 0.1)
	if _tiro_s >= 0.0:
		_tiro_s += delta * _tiro_passo
		_pernas = move_toward(_pernas, 1.0 if tocador.current_animation == _clipe("idle") else 0.0, delta * 9.0)
		if ocupado() and not _so_o_tronco:  # tropeçou, esquivou ou caiu
			_largar_o_tiro(0.05)
		if _tiro_s >= _tiro_ate:
			_tiro_s = -1.0
	_pes_vistos = lerp_angle(_pes_vistos, pes, 1.0 - exp(-14.0 * delta))
	if _cima_s < 0.0:
		return
	_cima_s += delta
	if ocupado():  # bateu ou esquivou no meio: larga depressa
		_cima_ate = minf(_cima_ate, _cima_s + 0.05)
	if _cima_s >= _cima_ate:
		_cima_s = -1.0


## Depois de o tocador pousar a pose dele: o gesto da arma, os pés, o gole e os dedos, por esta ordem.
func _depois_da_pose() -> void:
	if not postura.is_empty():
		_misturar_o_tiro()
		_virar_os_pes()
	_misturar_por_cima()
	for d in _dedos:
		esqueleto.set_bone_pose_rotation(d[0], d[1])
	if postura.has("pendente"):
		_balancar(postura["pendente"])


## O terço pende da mão e balança com ela; a saia empurra-o para fora. A animação só diz de onde ele pende.
func _balancar(p: Dictionary) -> void:
	var osso := esqueleto.find_bone(p["osso"])
	var tudo := esqueleto.get_bone_global_pose(osso)
	var preso := tudo.origin
	var comprido: float = p["comprido_m"]
	if not _pende.is_finite() or _pende.distance_to(preso) > comprido * 3.0:
		_pende = preso + Vector3.DOWN * comprido
		_pendia = _pende
	while _pende_s > 0.001:
		var dt := minf(_pende_s, 1.0 / 60.0)
		_pende_s -= dt
		var anda := (_pende - _pendia) * exp(-float(p["gasta_por_s"]) * dt)
		_pendia = _pende
		_pende += anda + Vector3.DOWN * float(p["peso_ms2"]) * dt * dt
		var para := (_pende - preso).normalized()
		var abre := Vector3.DOWN.angle_to(para) - deg_to_rad(float(p["abre_ate_graus"]))
		if abre > 0.0:
			para = para.rotated(para.cross(Vector3.DOWN).normalized(), abre)
		_pende = fora_da_saia(preso + para * comprido, p)
	var rumo := (_pende - preso).normalized()
	var giro := Quaternion(tudo.basis.y.normalized(), rumo) * tudo.basis.get_rotation_quaternion()
	esqueleto.set_bone_pose_rotation(osso, esqueleto.get_bone_global_pose(esqueleto.get_bone_parent(osso)).basis.get_rotation_quaternion().inverse() * giro)


## O ponto, ou o mais perto dele que não está dentro da saia (um cone à volta da bacia).
func fora_da_saia(onde: Vector3, p: Dictionary) -> Vector3:
	var s: Dictionary = p["saia"]
	var v := onde - esqueleto.get_bone_global_pose(esqueleto.find_bone(s["em_volta_de"])).origin
	var parte := clampf(inverse_lerp(float(s["cima_m"]), float(s["baixo_m"]), v.y), 0.0, 1.0)
	var falta := lerpf(float(s["raio_cima_m"]), float(s["raio_baixo_m"]), parte) + float(p["folga_m"]) - Vector2(v.x, v.z).length()
	return onde if falta <= 0.0 else onde + Vector3(v.x, 0, v.z).normalized() * falta


func _misturar_o_tiro() -> void:
	if _tiro_s < 0.0:
		return
	var entra := minf(_tiro_s / (float(postura["entra_s"]) * _tiro_passo), 1.0)
	var fica := clampf((_tiro_ate - _tiro_s) / (_tiro_sai * _tiro_passo), 0.0, 1.0)
	for grupo: Array[Array] in [_do_tronco, _das_pernas]:
		var peso := fica * (1.0 if grupo == _do_tronco else _pernas)
		if peso <= 0.0:
			continue
		for p in grupo:
			if p[0] == Animation.TYPE_ROTATION_3D:
				var giro: Quaternion = (_partiu[p[2]][0] as Quaternion).slerp(_tiro.rotation_track_interpolate(p[1], _tiro_s), entra)
				esqueleto.set_bone_pose_rotation(p[2], esqueleto.get_bone_pose_rotation(p[2]).slerp(giro, peso))
			else:
				var lugar: Vector3 = (_partiu[p[2]][1] as Vector3).lerp(_tiro.position_track_interpolate(p[1], _tiro_s), entra)
				esqueleto.set_bone_pose_position(p[2], esqueleto.get_bone_pose_position(p[2]).lerp(lugar, peso))


## Anda para um lado e olha para outro: a bacia vai com os pés, e a coluna desfaz o que ela virou. De costas, o ciclo anda ao contrário.
func _virar_os_pes() -> void:
	var de_costas := absf(_pes_vistos) > PI / 2.0
	var graus := wrapf(_pes_vistos - PI, -PI, PI) if de_costas else _pes_vistos
	if absf(graus) < 0.02:
		return
	var teto := deg_to_rad(float(postura["vira_ate_graus"]))
	var bacia := esqueleto.find_bone(postura["bacia"])
	var coluna := esqueleto.find_bone(postura["por_cima"])
	var antes := esqueleto.get_bone_pose_rotation(bacia)
	var depois := Quaternion(Vector3.UP, clampf(graus, -teto, teto)) * antes
	esqueleto.set_bone_pose_rotation(bacia, depois)
	esqueleto.set_bone_pose_rotation(coluna, depois.inverse() * antes * esqueleto.get_bone_pose_rotation(coluna))


func _misturar_por_cima() -> void:
	if _cima_s < 0.0:
		return
	var peso := minf(_cima_s / _cima_entra, 1.0) * clampf((_cima_ate - _cima_s) / _cima_sai, 0.0, 1.0)
	for p in _por_cima:
		if p[0] == Animation.TYPE_ROTATION_3D:
			esqueleto.set_bone_pose_rotation(p[2], esqueleto.get_bone_pose_rotation(p[2]).slerp(_cima.rotation_track_interpolate(p[1], _cima_s), peso))
		else:
			esqueleto.set_bone_pose_position(p[2], esqueleto.get_bone_pose_position(p[2]).lerp(_cima.position_track_interpolate(p[1], _cima_s), peso))


## Quanto dura uma animação, no ritmo dela.
func duracao_de(nome: String) -> float:
	return tocador.get_animation(nome).length


## Em que segundo do gesto o desenho está.
func gesto_em() -> float:
	if _so_o_tronco:
		return maxf(_tiro_s, 0.0)
	return tocador.current_animation_position if gesto != "" and tocador.current_animation == gesto else 0.0


## Segundos de jogo que faltam para o impacto da ação de agora (negativo = já foi; INF = não tem).
func falta_para_o_impacto() -> float:
	var batida: float = ficha.get("impactos", {}).get(acao, -1.0)
	return (batida - tempo) / ritmo if batida >= 0.0 else INF


## Onde está, no mundo, um ponto preso a um osso ({osso, em}): a cabeça do cajado, a palma, a ponta da lâmina.
func ponto(onde: Dictionary) -> Vector3:
	var i := esqueleto.find_bone(onde["osso"])
	if i < 0:
		push_error("%s não tem o osso %s" % [slug, onde["osso"]])
		return global_position
	var em: Array = onde["em"]
	return esqueleto.global_transform * (esqueleto.get_bone_global_pose(i) * Vector3(em[0], em[1], em[2]))


func tem_osso(nome: String) -> bool:
	return esqueleto.find_bone(nome) >= 0


## Onde está um osso no mundo e para onde olha, sem a escala dele (há ossos que somem por escala).
func osso_em(nome: String) -> Transform3D:
	var osso := esqueleto.find_bone(nome)
	var pai := esqueleto.global_transform * esqueleto.get_bone_global_pose(esqueleto.get_bone_parent(osso))
	return Transform3D(pai.basis.orthonormalized() * Basis(esqueleto.get_bone_pose_rotation(osso)), pai * esqueleto.get_bone_pose_position(osso))


## O mesmo com o giro: onde encaixa uma coisa que ele leva num osso. `giro` = quaternião x, y, z, w.
func encaixe_em(onde: Dictionary) -> Transform3D:
	var i := esqueleto.find_bone(onde["osso"])
	return esqueleto.global_transform * esqueleto.get_bone_global_pose(i) * _do_encaixe(onde)


static func _do_encaixe(onde: Dictionary) -> Transform3D:
	var em: Array = onde["em"]
	var g: Array = onde.get("giro", [0, 0, 0, 1])
	return Transform3D(Basis(Quaternion(g[0], g[1], g[2], g[3]).normalized()), Vector3(em[0], em[1], em[2]))


## Pendura uma coisa solta num osso, para sempre.
func pendurar(id: String, onde: Dictionary) -> Node3D:
	var gancho := BoneAttachment3D.new()
	gancho.bone_name = onde["osso"]
	esqueleto.add_child(gancho)
	var coisa := Dados.modelo(id).instantiate() as Node3D
	coisa.transform = _do_encaixe(onde)
	for m: MeshInstance3D in coisa.find_children("*", "MeshInstance3D", true, false):
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	gancho.add_child(coisa)
	return coisa


## Num modelo com várias malhas (os lacaios), fica só esta. As outras saem deste corpo; o arquivo continua guardado inteiro.
func so_malha(nome: String) -> void:
	var fica := malhas.filter(func(m: MeshInstance3D) -> bool: return m.name == nome)
	if fica.is_empty():
		push_error("%s não tem a malha %s" % [slug, nome])
		return
	for m in malhas:
		if m not in fica:
			m.free()
	malhas.assign(fica)


## O corpo para nesta pose por um tempo e depois segue no ritmo de sempre: a mira antes da flecha, a arma no alto antes de descer.
## Dá tempo de ler o golpe sem deixar o golpe lento. Chame logo depois de `agir`.
func segurar(em: float, segundos: float) -> void:
	_segura_em = em
	_segura = segundos
	if _corre:
		var falta := falta_para_o_impacto()
		_passo *= falta / (falta + segundos)
		tocador.speed_scale = _passo


## Começa a ação de agora mais adiante. O que já passou não acontece.
func saltar_para(em: float) -> void:
	tempo = em
	while not _marcos.is_empty() and float(_marcos[0][0]) <= em:
		_marcos.pop_front()
	if not so_regras:
		tocador.seek(em, true)


func segurando() -> bool:
	return ocupado() and _segura_em >= 0.0 and tempo >= _segura_em


## Larga a ação no meio e volta ao parado, com mistura. A morte não se larga.
func soltar() -> void:
	if ocupado() and acao != "death":
		acao = ""
		_vez += 1
		_marcos.clear()
		if _so_o_tronco and not postura.is_empty():
			_so_o_tronco = false
			_largar_o_tiro(float(postura["sai_s"]))
			return  # o ciclo já está a tocar: quem chamou diz a velocidade a seguir
		locomover(0.0)


## Volta da morte (no marco): de pé, sem mistura.
func levantar() -> void:
	acao = "idle"
	_vez += 1
	_marcos.clear()
	tocador.speed_scale = 1.0
	tocador.stop(true)
	_tocar(_clipe("idle"), 0.0)
	tocador.advance(0.0)


## Já caído, na última pose da queda.
func deitar() -> void:
	acao = "death"
	_vez += 1
	_marcos.clear()
	duracao = duracao_de("death")
	tempo = duracao
	tocador.speed_scale = 1.0
	_tocar("death", 0.0)
	tocador.seek(duracao, true)


## Segura o desenho por um instante no golpe (o tempo das regras não para; o desenho alcança depois).
func congelar(segundos: float) -> void:
	if ocupado() and not segurando() and not _so_o_tronco:
		_gelo = segundos
		_recupera = segundos
		tocador.speed_scale = 0.0


func ocupado() -> bool:
	return acao != "" and acao not in CICLOS


## Troca a peça de um encaixe (cabeca, peito, bracos, pernas, pes, arma).
## Todas as peças usam o mesmo esqueleto do corpo, então seguem a animação sozinhas.
## `qual` = o nome da peça em kits/<encaixe>. Sem ela, a roupa de baixo, se o encaixe tem; senão, nada.
func equipar(encaixe: String, qual: String) -> void:
	_por_a_postura(encaixe, qual)
	if _pecas.has(encaixe):
		malhas.erase(_pecas[encaixe])
		_pecas[encaixe].queue_free()
		_pecas.erase(encaixe)
	var ha: Dictionary = ficha.get("kits", {}).get(encaixe, {})
	if not ha.has(qual):
		if qual != DE_BAIXO:
			push_error("%s não tem a peça %s/%s" % [slug, encaixe, qual])
		qual = DE_BAIXO
	if not ha.has(qual):
		return
	var origem := Dados.peca("%s/%s/%s" % [slug, encaixe, qual]).instantiate()
	var malha: MeshInstance3D = origem.find_children("*", "MeshInstance3D", true, false)[0]
	malha.owner = null
	malha.get_parent().remove_child(malha)
	esqueleto.add_child(malha)
	malha.skeleton = NodePath("..")
	origem.free()
	malha.cast_shadow = malhas[0].cast_shadow
	malha.lod_bias = malhas[0].lod_bias
	malhas.append(malha)
	_pecas[encaixe] = malha


## Há peças que mudam como o corpo se segura (dados/posturas.json).
func _por_a_postura(encaixe: String, qual: String) -> void:
	var dele: Dictionary = Dados.tabela("posturas").get(slug, {})
	if not dele.has(encaixe):
		return
	var nova: Dictionary = dele[encaixe].get(qual, {})
	if is_same(nova, postura) or nova.is_empty() and postura.is_empty():
		return
	postura = nova
	_pende = Vector3.INF
	_tiro_s = -1.0
	_dedos.clear()
	if not postura.is_empty():
		var de := tocador.get_animation(postura["dedos"]["de"])
		for p in _trilhas_de(de, postura["dedos"]["raizes"], []):
			if p[0] == Animation.TYPE_ROTATION_3D:
				_dedos.append([p[2], de.rotation_track_interpolate(p[1], 0.0)])
	if acao in CICLOS:
		_trocar(acao, 1.0)


## A animação que faz de `ciclo` com a arma que ele tem.
func _clipe(ciclo: String) -> String:
	return postura["ciclos"].get(ciclo, ciclo) if not postura.is_empty() else ciclo


## Só uma peça, num esqueleto sem corpo à mostra (tela de carregamento: um desenho por vez).
func vestir_so(novo_slug: String, encaixe: String, qual: String) -> void:
	carregar(novo_slug)
	for malha in malhas:
		malha.hide()
		malha.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	equipar(encaixe, qual)


func _physics_process(delta: float) -> void:
	if not ocupado() or tempo >= duracao:
		return
	if _espera_em >= 0.0 and gesto_em() >= _espera_em:
		tocador.speed_scale = 0.0
	if segurando():
		_segura -= delta
		if _segura > 0.0:
			if not _corre and _espera_em < 0.0:
				tocador.speed_scale = 0.0
			return
		if _espera_em >= 0.0:  # o que falta do gesto cabe no que falta da regra
			_passo = (float(ficha["impactos"][gesto]) - gesto_em()) / maxf(falta_para_o_impacto(), 0.01)
			_espera_em = -1.0
		_segura_em = -1.0
		_gelo = 0.0
		_recupera = 0.0
		tocador.speed_scale = _passo
	tempo += delta * ritmo
	if _gesto_ate >= 0.0 and tempo >= _gesto_ate:
		_gesto_ate = -1.0
		if _gelo <= 0.0 and _recupera <= 0.0:
			tocador.speed_scale = _passo_depois
		_passo = _passo_depois
	_degelar(delta)
	var minha := _vez
	while not _marcos.is_empty() and tempo >= float(_marcos[0][0]):
		var nome: String = _marcos.pop_front()[1]
		if nome == IMPACTO:
			impacto.emit(acao)
		else:
			marco.emit(nome)
		if minha != _vez:  # quem ouviu já trocou de ação
			return
	if tempo >= duracao:
		var feita := acao
		if feita != "death":
			acao = ""
			_so_o_tronco = false
			locomover(0.0)
		terminou.emit(feita)


func _degelar(delta: float) -> void:
	if _gelo > 0.0:
		_gelo -= delta
		if _gelo <= 0.0:
			tocador.speed_scale = 2.0 * _passo
	elif _recupera > 0.0:
		_recupera -= delta
		if _recupera <= 0.0:
			tocador.speed_scale = _passo


## Toda troca de animação passa por aqui.
func _tocar(nome: String, mistura := MISTURA, velocidade := 1.0) -> void:
	tocador.play(nome, mistura, velocidade)


func _trocar(nome: String, novo_ritmo: float) -> String:
	var clipe := _clipe(nome)
	if tocador.current_animation != clipe:
		_tocar(clipe)
	var recua := absf(_pes_vistos) > PI / 2.0 and _so_o_tronco
	tocador.speed_scale = clampf(novo_ritmo, 0.5, 2.0) * (-1.0 if recua else 1.0)
	return nome
