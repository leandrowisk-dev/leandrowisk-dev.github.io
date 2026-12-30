class_name Lacaio
extends Lutador
## Morto erguido: segue o Venâncio e briga sozinho com quem chega perto.

var partida: Palco
## De quem o ergueu: a ficha que dá os números, a ordem que ele cumpre e o alvo que prefere.
var comando: Comando
## Já saiu da terra: luta e pode ser atingido.
var pronto := false
## Só aparece (cortejo da vitória ou volta de quem se perdeu); não ocupa conta nova.
var figurante := false
var alvo: Lutador
## Feito do corpo de um capataz ou chefe: maior e mais forte.
var elite := false
## Veio do ossário: luta igual, mas o dobre não o ouve, e um erguido toma o lugar dele.
var emprestado := false
## Segundos que ainda fica de pé; INF = até cair. Só quem veio a mais no cortejo tem prazo.
var dura := INF
## Despedida: ao acabar o prazo corre para eles e estoura: {dano_parte, corre_s, corre_vezes}. Vazio = cai e pronto.
var despede: Dictionary = {}
## De elite só por este tempo (Cova funda). INF = para sempre, ou nem é.
var _elite_s := INF
## Mandado ficar num ponto (laje da anta): não segue nem persegue, só bate em quem encosta. INF = livre.
var posto := Vector3.INF
## Ergueu-se de uma Cova de grau alto: mais vida e mais dano.
var da_cova_pct := 0.0
var _r: Dictionary = Dados.tabela("regras")["lacaio"]
var _escolhas: Dictionary = Dados.tabela("combate")["escolhas"]
## Perto dele guardam-se: mede-se de vez em quando.
var _junto := false
var _mede_s := 0.0
## Erguido pelo Cortejo de grau alto: mais vida.
var vida_a_mais_pct := 0.0
var _reve := 0.0
var _pausa := 0.0
var _longe := 0.0
var _risco: BaseMaterial3D
var _forca_risco := 1.0
var _lenha: Dictionary = {}
var _sobra_de_cura := 0.0
## Sorteios que só mudam a aparência: nunca os da partida, senão a luta mudaria.
static var _aparencia := RandomNumberGenerator.new()
## Qual das malhas ele é.
var malha := ""
## Qual ordem de Carga ele já cumpriu: só o primeiro golpe de cada uma vale mais.
var _carga := 0
## O que entra na conta do golpe dele, fora a ordem do momento.
var _fontes: Array[Dictionary] = []


static func novo(da_partida: Palco, onde: Vector3, de_elite := false, de: Comando = null) -> Lacaio:
	var l := Lacaio.new()
	l.preparar(da_partida, onde, de_elite, de)
	return l


func preparar(da_partida: Palco, onde: Vector3, de_elite: bool, de: Comando = null) -> void:
	name = "Lacaio"
	elite = de_elite
	partida = da_partida
	comando = de if de else da_partida.meu
	dono = comando.quem
	terreno = da_partida.terreno
	position = onde
	equipe = "frade"
	max_atacantes = int(da_partida.regras["medo"]["atacantes_por_lacaio"])
	ator.slug = _r["slug"]
	velocidade = float(_r["velocidade"])
	aplicar_heroi()
	alcance = float(_r["alcance"])
	cone = float(_r["cone"])
	ritmo_ataque = float(_r["ritmo_ataque"])


## Os números vêm do nível, dos árvore e das peças do Venâncio. Quem está de pé guarda a parte da vida que tinha.
func aplicar_heroi() -> void:
	var e: Dictionary = Dados.tabela("rpg")["exercito"]["lacaio_de_elite"]
	var h := comando.heroi
	var parte := float(vida) / vida_maxima
	var vidas := h.fontes("lacaio_vida_pct")
	_fontes = h.fontes("lacaio_dano_pct")
	_fontes.append(Conta.fonte("bencao", partida.bencao_do_lacaio()))
	if vida_a_mais_pct > 0.0:
		vidas.append(Conta.fonte("cova", vida_a_mais_pct))
	if da_cova_pct > 0.0:
		vidas.append(Conta.fonte("cova", da_cova_pct))
		_fontes.append(Conta.fonte("cova", da_cova_pct))
	if elite:
		vidas.append(Conta.fonte("elite", float(e["vida_pct"])))
		_fontes.append(Conta.fonte("elite", float(e["dano_pct"])))
	vida_maxima = roundi(Conta.fechar(float(_r["vida"]), vidas))
	dano = roundi(Conta.fechar(float(_r["dano"]), _fontes))
	if vida > 0:
		vida = maxi(roundi(vida_maxima * parte), 1)


## O golpe de agora, antes do sorteio que o arredonda.
func dano_exato() -> float:
	return Conta.fechar(float(_r["dano"]), fontes_do_golpe())


func fontes_do_golpe() -> Array[Dictionary]:
	var f := _fontes.duplicate()
	comando.por_a_ordem(f)
	return f


## De elite por um tempo: os números e o tamanho.
func de_elite_por(segundos: float) -> void:
	_ser_elite(true)
	_elite_s = segundos


func _ser_elite(sim: bool) -> void:
	elite = sim
	ator.scale = Vector3.ONE * (float(Dados.tabela("rpg")["exercito"]["lacaio_de_elite"]["escala"]) if sim else 1.0)
	aplicar_heroi()


func _medir(quanto: int, _de: Lutador) -> int:
	if not pronto:  # ainda debaixo da terra: um golpe cortava-lhe o gesto de se erguer, e ele nunca mais se levantava
		return 0
	var h := comando.heroi
	var menos := 0.0
	var abade := h.com_3("ouro_do_abade")
	if not abade.is_empty() and distancia(dono) <= float(abade["ate_m"]):
		menos += float(abade["menos_dano_pct"])
	if comando.avancando():  # A ordem protege, e Roda
		menos += float(comando.ordem.get("lacaio_reducao_pct", 0.0)) + float(comando.ordem.get("roda_reducao_pct", 0.0))
	if _junto:
		menos += float(h.muda("erguer_junto").get("lacaio_reducao_pct", 0.0))
	menos = minf(menos, float(_escolhas["lacaio_reducao_teto_pct"]))
	return maxi(roundi(quanto * (1.0 - menos / 100.0)), 1) if menos > 0.0 else quanto


## Chão frio: a terra dele fecha os ossos.
func curar(quanto: float) -> void:
	_sobra_de_cura += quanto
	var inteiro := floori(_sobra_de_cura)
	_sobra_de_cura -= inteiro
	if vivo() and inteiro > 0:
		vida = mini(vida + inteiro, vida_maxima)


func _ready() -> void:
	super()
	malha = _um_de(_r["malhas"])
	ator.so_malha(malha)
	if elite:
		ator.scale = Vector3.ONE * float(Dados.tabela("rpg")["exercito"]["lacaio_de_elite"]["escala"])
	remove_from_group(GRUPO)  # debaixo do chão ninguém o acerta
	_risco = ator.malhas[0].get_active_material(0).duplicate()
	_forca_risco = _risco.emission_energy_multiplier
	ator.malhas[0].set_surface_override_material(0, _risco)
	_nascer()


## Veio do ossário: o risco do crânio fica quase apagado.
func emprestar() -> void:
	emprestado = true
	_forca_risco *= float(Dados.tabela("defesas")["dobre"]["risco_do_emprestado"])
	_risco.emission_energy_multiplier = _forca_risco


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
	partida.lacaio_morreu(self)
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
	_elite_s -= delta
	if _elite_s <= 0.0:
		_elite_s = INF
		_ser_elite(false)
	if dura <= 0.0 and not despede.is_empty():
		partida.despedir(self)
		return
	if dura <= 0.0:
		morrer()
		return
	_mede_s -= delta
	if _mede_s <= 0.0:
		_mede_s = float(_escolhas["junto_a_cada_s"])
		var perto := comando.heroi.muda("erguer_junto")
		_junto = not perto.is_empty() and distancia(dono) <= float(perto["perto_m"])
	ritmo_ataque = float(_r["ritmo_ataque"]) * (1.0 + float(comando.heroi.muda("mortos_depressa").get("lacaio_ritmo_pct", 0.0)) / 100.0)
	velocidade = float(_r["velocidade"]) * (float(comando.ordem["velocidade"]) if comando.avancando() else 1.0)
	if not despede.is_empty() and dura < float(despede["corre_s"]):
		velocidade *= float(despede["corre_vezes"])
	if not is_instance_valid(alvo):  # voltou para casa: some de cena sem morrer
		alvo = null
	if _reve <= 0.0 or not _serve(alvo):
		_reve = float(_r["trocar_alvo_s"])
		alvo = _escolher()
		_lenha = partida.tranqueira_perto(position, float(Dados.tabela("mundo")["conquista"]["tranqueira"]["lacaio_ataca_a"]))
	if preso():
		return
	if posto != Vector3.INF:
		_guardar_posto()
		return
	if _perdido(delta):
		return
	if alvo == null and not partida.perigo.is_empty() and position.distance_to(partida.perigo["c"]) < float(partida.perigo["raio"]) + 0.3:
		direcao = (position - (partida.perigo["c"] as Vector3)).normalized()
		return
	# lenha à mão vem antes de quem está do outro lado dela
	if not _lenha.is_empty() and (alvo == null or distancia(alvo) > alcance and _ate_a_lenha() < 1.6):
		_arrombar()
	elif alvo:
		_brigar()
	elif comando.avancando():
		var ali := _lugar_na_roda() if comando.ordem.has("roda") else _ponto_da_ordem()
		if position.distance_to(ali) > (0.35 if comando.ordem.has("roda") else 1.2):
			_andar_ate(ali)
	else:
		_seguir()


func _guardar_posto() -> void:
	if alvo and distancia(alvo) <= alcance:
		olhar_para(alvo.global_position)
		_golpear()
	elif position.distance_to(posto) > 0.25:
		_andar_ate(posto)
		direcao *= clampf(position.distance_to(posto) / 0.8, 0.3, 1.0)


func mover(passo: Vector3) -> void:
	var antes := position
	super(passo)
	position = partida.segurar_fora(antes, position)


func _brigar() -> void:
	var d := distancia(alvo)
	if d > alcance * 0.8:
		_andar_ate(alvo.global_position)
		return
	olhar_para(alvo.global_position)
	_golpear()


func _golpear() -> void:
	if _pausa <= 0.0:
		var gesto := _um_de(_r["golpes"]["anims"])
		agir("attack", ritmo_ataque, INF, {}, {} if gesto == "attack" else {"anim": gesto, "mistura": float(_r["golpes"]["mistura_s"])})
		Eventos.lacaio_golpeou.emit(self)
		var p: Array = _r["pausa_entre_golpes_s"]
		_pausa = ator.duracao / ritmo_ataque + partida.sorte.randf_range(p[0], p[1])


func _um_de(nomes: Array) -> String:
	return nomes[_aparencia.randi() % nomes.size()]


## O ponto da frente da pilha mais perto dele.
func _na_lenha() -> Vector3:
	var g: float = _lenha["giro"]
	var ao_longo := Vector3(cos(g), 0, -sin(g))
	var c := Vector3(_lenha["c"].x, 0, _lenha["c"].y)
	return c + ao_longo * clampf((position - c).dot(ao_longo), -float(_lenha["larg"]) / 2.0, float(_lenha["larg"]) / 2.0)


func _ate_a_lenha() -> float:
	return _na_lenha().distance_to(position)


func _arrombar() -> void:
	if _ate_a_lenha() > alcance * 0.85:
		_andar_ate(_na_lenha())
		return
	olhar_para(_na_lenha())
	_golpear()


func _seguir() -> void:
	# cada um tem seu lugar atrás do Venâncio, para não andarem empilhados
	var f: Dictionary = Dados.tabela("rpg")["exercito"]["formacao"]
	var n := partida.lacaios_de(dono).find(self)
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


## Em volta dele, cada um no seu lado, de costas para ele.
func _lugar_na_roda() -> Vector3:
	var todos := partida.lacaios_de(dono)
	var a := TAU * todos.find(self) / maxf(todos.size(), 1.0)
	return dono.global_position + Vector3(sin(a), 0, cos(a)) * float(Dados.tabela("regras")["exercito"]["roda_m"])


func _ponto_da_ordem() -> Vector3:
	var quem: Variant = comando.ordem["alvo"]
	return (quem as Lutador).position if is_instance_valid(quem) and (quem as Lutador).vivo() else comando.ordem["ponto"]


func _golpe_no_ponto() -> void:
	var a := alvo_a_frente(alcance, cone)
	var f := fontes_do_golpe()
	var base := float(_r["dano"])
	var saiu := false
	var carrega := false
	if a:
		saiu = comando.critico_dos_lacaios.sai(comando.heroi.chance_de_critico())
		comando.por_o_alvo(f, a, saiu, false)
		carrega = comando.avancando() and float(comando.ordem["carga"]) > 0.0 and _carga != int(comando.ordem["vez"])
		if carrega:
			_carga = int(comando.ordem["vez"])
			base *= float(comando.ordem["carga"])
	# com fração: 6% de 5 sumiria no arredondamento. O golpe sorteia para cima ou para baixo
	var quanto := floori(Conta.fechar(base, f) + partida.sorte.randf())
	if a:
		var antes := (a as Campones).antes_do_golpe()
		var dos_mortos := elemento()
		if a.apanhar(quanto, self, dos_mortos, "lacaio"):
			_por_o_elemento(a, dos_mortos, quanto)
			partida.depois_do_golpe(a, antes, comando, self, dos_mortos, "carga" if carrega else "lacaio", saiu)
			_pegar_mais(a, quanto)
			if saiu:
				Eventos.critico.emit(a)
			if carrega:
				(a as Campones).levar_a_carga()
	elif not _lenha.is_empty() and _ate_a_lenha() <= alcance:
		partida.ferir_tranqueira(_lenha["id"], quanto)


## O elemento do exército: o que a árvore lhe deu. "" = osso.
func elemento() -> String:
	return String(comando.heroi.muda("mortos_de_gelo").get("elemento", comando.heroi.muda("mortos_de_brasa").get("elemento", "")))


## O gelo deles só atrasa, nunca congela; a brasa deles arde menos.
func _por_o_elemento(em: Lutador, qual: String, quanto: int) -> void:
	if qual == "":
		return
	if qual == "frio":
		(em as Campones).por_estado("lentidao", 0, self)
		comando.valeu("mortos_de_gelo")
	else:
		var golpe := roundi(quanto * float(comando.heroi.muda("mortos_de_brasa")["queimadura_vezes"]))
		if golpe >= (em as Campones).estados.golpe_da_queima():  # a chama de um lacaio não encolhe a que já lá está
			(em as Campones).por_estado("queimadura", golpe, self)
		comando.valeu("mortos_de_brasa")


## Lâmina larga, Cerco e Pega dois: o golpe pega também os mais perto do alvo, com parte do dano. Não se somam: em cada um vale a maior.
func _pegar_mais(fora: Lutador, quanto: int) -> void:
	var partes: Array[float] = []
	var larga := comando.heroi.muda("erguer_larga")
	if not larga.is_empty():
		partes.append(float(larga["vizinho_parte"]))
	if comando.avancando() and comando.ordem.has("vizinhos"):
		_juntar(partes, int(comando.ordem["vizinhos"]), float(comando.ordem["vizinho_parte"]))
	for p in comando.heroi.registro.valem("alvos_mais"):
		if p["de"] == "lacaio":
			_juntar(partes, int(p["quantos"]), float(p["dano_parte"]))
	if partes.is_empty():
		return
	var perto: Array[Campones] = partida.em_volta_de(fora.global_position, float(_escolhas["larga_m"]), fora)
	perto.sort_custom(func(a: Campones, b: Campones) -> bool: return a.distancia(fora) < b.distancia(fora))
	for i in mini(perto.size(), partes.size()):
		if perto[i].apanhar(maxi(roundi(quanto * partes[i]), 1), self, elemento(), "lacaio"):
			_por_o_elemento(perto[i], elemento(), roundi(quanto * partes[i]))
			comando.valeu("erguer_larga" if not larga.is_empty() else "cerco")


static func _juntar(partes: Array[float], quantos: int, parte: float) -> void:
	for i in quantos:
		if i < partes.size():
			partes[i] = maxf(partes[i], parte)
		else:
			partes.append(parte)


func _serve(c: Lutador) -> bool:
	if is_instance_valid(c) and partida.dentro_da_cerca(c.position):
		return false
	if comando.avancando():  # mandado avançar, só interessa quem está onde ele apontou
		return is_instance_valid(c) and c.vivo() and c.na_luta() and c.position.distance_to(_ponto_da_ordem()) <= float(comando.ordem["raio"])
	if c != null and c == comando.mandado:  # apontado pelo golpe dele: vão lá, mesmo de longe
		return c.vivo() and c.na_luta() and dono.distancia(c) <= float(_r["coleira"])
	return is_instance_valid(c) and c.vivo() and c.na_luta() \
		and distancia(c) <= float(_r["raio_de_busca"]) \
		and dono.distancia(c) <= float(_r["coleira"])


func _escolher() -> Lutador:
	if not comando.avancando() and comando.mandado != null and _serve(comando.mandado):
		return comando.mandado
	var melhor: Lutador = null
	var nota := INF
	var e: Dictionary = partida.regras["exercito"]
	for c in partida.camponeses:
		if not _serve(c):
			continue
		var n := distancia(c)
		if c == comando.foco:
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
	_longe = _longe + delta if distancia(dono) > float(_r["perdido_distancia"]) and not partida.dentro_da_cerca(dono.position) else 0.0
	if _longe < float(_r["perdido_s"]):
		return false
	_longe = 0.0
	var perto := dono.position
	position = terreno.limitar(perto, perto - dono.global_basis.z * 1.2, raio)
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
