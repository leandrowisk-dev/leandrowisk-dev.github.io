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
## Encaixe -> ids das outras linhas que ele está a usar.
var _da_linha: Dictionary = {}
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
	tocador.mixer_applied.connect(_misturar_por_cima)
	_mascaras.clear()
	_cima_s = -1.0
	malhas.assign(corpo.find_children("*", "MeshInstance3D", true, false))
	for encaixe: String in ficha.get("kits", {}):
		equipar(encaixe, 0)
	acao = "idle"
	tocador.play("idle", 0.0)  # sem mistura: não vem de nenhuma pose, senão sai da T-pose
	tocador.advance(0.0)
	return true


func tem(nome: String) -> bool:
	return tocador != null and tocador.has_animation(nome)


## Parado, andando ou correndo, na cadência certa para o pé não patinar. `de_costas` = recua sem tirar os olhos do outro.
func locomover(velocidade: float, de_costas := false) -> void:
	if ocupado():
		return
	if de_costas and velocidade >= 0.1 and tem("walk_back"):
		_trocar("walk_back", velocidade / float(ficha["recuar_ms"]))
		return
	var andar: float = ficha.get("andar_ms", 0.9)
	var correr: float = ficha.get("correr_ms", 2.4)
	if velocidade < 0.1:
		_trocar("idle", 1.0)
	elif velocidade < (andar + correr) / 2.0:
		_trocar("walk", velocidade / andar)
	else:
		_trocar("run", velocidade / correr)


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
	tocador.play(nome, mistura, novo_ritmo)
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
	tocador.play(nome, mistura)
	tocador.seek(de, mistura == 0.0)
	tocador.speed_scale = _passo
	return true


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
	if _cima_s < 0.0:
		return
	_cima_s += delta
	if ocupado():  # bateu ou esquivou no meio: larga depressa
		_cima_ate = minf(_cima_ate, _cima_s + 0.05)
	if _cima_s >= _cima_ate:
		_cima_s = -1.0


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


func segurando() -> bool:
	return ocupado() and _segura_em >= 0.0 and tempo >= _segura_em


## Larga a ação no meio e volta ao parado, com mistura. A morte não se larga.
func soltar() -> void:
	if ocupado() and acao != "death":
		acao = ""
		_vez += 1
		_marcos.clear()
		locomover(0.0)


## Volta da morte (no marco): de pé, sem mistura.
func levantar() -> void:
	acao = "idle"
	_vez += 1
	_marcos.clear()
	tocador.speed_scale = 1.0
	tocador.stop(true)
	tocador.play("idle", 0.0)
	tocador.advance(0.0)


## Já caído, na última pose da queda.
func deitar() -> void:
	acao = "death"
	_vez += 1
	_marcos.clear()
	duracao = duracao_de("death")
	tempo = duracao
	tocador.speed_scale = 1.0
	tocador.play("death", 0.0)
	tocador.seek(duracao, true)


## Segura o desenho por um instante no golpe (o tempo das regras não para; o desenho alcança depois).
func congelar(segundos: float) -> void:
	if ocupado() and not segurando():
		_gelo = segundos
		_recupera = segundos
		tocador.speed_scale = 0.0


func ocupado() -> bool:
	return acao != "" and acao not in CICLOS


## Troca a peça de um encaixe (cabeca, peito, bracos, pernas, pes, arma).
## Todas as peças usam o mesmo esqueleto do corpo, então seguem a animação sozinhas.
## `linha` = outra família de peças: uma malha só, com o nível pintado por imagem, lida do disco só quando a peça aparece.
func equipar(encaixe: String, nivel: int, linha := "") -> void:
	if _pecas.has(encaixe):
		malhas.erase(_pecas[encaixe])
		(_pecas[encaixe] as MeshInstance3D).set_surface_override_material(0, null)  # o material dela vai embora antes do nó
		_pecas[encaixe].queue_free()
		_pecas.erase(encaixe)
	var da_linha: Array[String] = []
	if linha != "" and nivel > 0:
		da_linha = Dados.da_linha(slug, linha, encaixe, nivel)
	_pedir_da_linha(encaixe, da_linha)
	var tem_ate := nivel_com_modelo(encaixe, nivel)
	if tem_ate < 0 and da_linha.is_empty():
		return
	var origem := Dados.modelo(da_linha[0] if not da_linha.is_empty() else "%s/%s/%d" % [slug, encaixe, tem_ate]).instantiate()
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
	if not da_linha.is_empty():
		malha.set_surface_override_material(0, _material_da_linha(malha, da_linha, linha, encaixe, nivel))


## Um material por peça vestida: o da malha é de todos e não se mexe nele.
func _material_da_linha(malha: MeshInstance3D, ids: Array[String], linha: String, encaixe: String, nivel: int) -> StandardMaterial3D:
	var m := malha.mesh.surface_get_material(0).duplicate() as StandardMaterial3D
	for id in ids:
		match id.get_file():
			"cor":
				m.albedo_texture = Dados.imagem(id)
			"orm":
				m.ao_texture = Dados.imagem(id)
				m.roughness_texture = m.ao_texture
				m.metallic_texture = m.ao_texture
			"luz":
				m.emission_enabled = true
				m.emission_operator = BaseMaterial3D.EMISSION_OP_MULTIPLY
				m.emission_texture = Dados.imagem(id)
	var luz := Dados.luz_da_linha(linha, encaixe, nivel)
	if not luz.is_empty():
		m.emission = Color(String(luz[0]))
		m.emission_energy_multiplier = float(luz[1])
	return m


## Este corpo segura na memória só o que veste das outras linhas; ao sumir, larga tudo.
func _pedir_da_linha(encaixe: String, ids: Array[String]) -> void:
	if ids.is_empty() and not _da_linha.has(encaixe):
		return
	_da_linha[encaixe] = ids
	var todos: Array[String] = []
	for e: String in _da_linha:
		todos.append_array(_da_linha[e])
	Dados.precisar(_quem_pede(), todos)


func _quem_pede() -> String:
	return "corpo %d" % get_instance_id()


func _notification(oque: int) -> void:
	if oque == NOTIFICATION_PREDELETE and not _da_linha.is_empty() and is_instance_valid(Dados):
		Dados.dispensar(_quem_pede())


## A peça que se vê: a do nível ou, se ainda não tem modelo, a melhor abaixo dele. -1 = nada a vestir.
func nivel_com_modelo(encaixe: String, nivel: int) -> int:
	var melhor := -1
	for n: String in ficha.get("kits", {}).get(encaixe, {}):
		if int(n) <= nivel:
			melhor = maxi(melhor, int(n))
	return melhor


## Só uma peça, num esqueleto sem corpo à mostra (tela de carregamento: um desenho por vez).
func vestir_so(novo_slug: String, encaixe: String, nivel: int, linha := "") -> void:
	carregar(novo_slug)
	for malha in malhas:
		malha.hide()
		malha.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	equipar(encaixe, nivel, linha)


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


func _trocar(nome: String, novo_ritmo: float) -> void:
	if acao != nome:
		acao = nome
		tocador.play(nome)
	tocador.speed_scale = clampf(novo_ritmo, 0.5, 2.0)
