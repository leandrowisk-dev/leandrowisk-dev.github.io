class_name Campones
extends Lutador
## Gente da vila defendendo a casa. Cerca, hesita, espera a vez, golpeia e recua com medo.
## Cepo e Restolha são o mesmo código: só mudam os números de regras.json.

signal percebeu
signal terminou_o_aviso
signal chegou_ao_posto

enum Estado { DORME, ENTRA, AVISA, OUVE, CERCA, CHEGA, HESITA, AVANCA, GOLPE, RECUA, OLHA, ESPANTO, TROPECA }

var partida: Palco
## Do grupo dele: quem dá o aviso, e se só sobrou este.
var voz: Lutador
var sozinho := false
var tipo := ""
var ficha: Dictionary = {}
var estado := Estado.DORME
## Boneco de teste: não pensa.
var parado := false
var _medo: Dictionary = Dados.tabela("regras")["medo"]
var _t := 0.0
var _pausa := 0.0
var _sem_susto := 0.0
var _sem_recuo := 0.0
var _recuar_depois := false
var _olhar := 0.0
var _distancia_cerco := 3.5
var _fugindo := false
var _destino := Vector3.ZERO
var _alvo_golpe: Lutador


static func novo(da_partida: Palco, o_tipo: String, onde: Vector3) -> Campones:
	var c := Campones.new()
	c.name = o_tipo.capitalize()
	c.partida = da_partida
	c.terreno = da_partida.terreno
	c.position = onde
	c.equipe = "vila"
	c.tipo = o_tipo
	c.ficha = Dados.tabela("regras")["inimigos"][o_tipo]
	c.ator.slug = c.ficha["slug"]
	c.nome = c.ficha["nome"]
	c.vida_maxima = int(c.ficha["vida"])
	c.velocidade = float(c.ficha["velocidade"])
	c.dano = int(c.ficha["dano"])
	c.alcance = float(c.ficha["alcance"])
	c.cone = float(c.ficha["cone"])
	c.ritmo_ataque = float(c.ficha["ritmo_ataque"])
	var cerco: Array = c._medo["cerco_distancia"]
	c._distancia_cerco = da_partida.sorte.randf_range(cerco[0], cerco[1])
	c._olhar = c._sortear("olhar_vizinho_cada_s")
	return c


func acordado() -> bool:
	return estado != Estado.DORME


func na_luta() -> bool:
	return vivo() and estado not in [Estado.DORME, Estado.ENTRA]


## Entra em cena andando de fora do bairro (de trás das árvores, pela porta) até o posto.
func entrar_por(fora: Vector3) -> void:
	_destino = position
	position = fora
	olhar_para(_destino)
	estado = Estado.ENTRA


func avisar() -> void:
	estado = Estado.AVISA
	olhar_para(partida.frade.global_position)
	agir("alert")


func ouvir() -> void:
	if estado != Estado.ENTRA:
		estado = Estado.OUVE


func lutar() -> void:
	if estado in [Estado.DORME, Estado.AVISA, Estado.OUVE, Estado.ENTRA]:
		if ator.acao == "alert":
			ator.soltar()
		_cercar()


## A lâmina do machado está presa: o golpe do Venâncio dobra.
func descoberto() -> bool:
	var janela: Array = ficha["descoberto_anim_s"]
	return not janela.is_empty() and ator.acao == "attack" and ator.tempo >= janela[0] and ator.tempo <= janela[1]


func golpeando() -> bool:
	return estado == Estado.GOLPE


## Um vizinho caiu por perto.
func ver_queda(onde: Vector3) -> void:
	if parado or not vivo() or _sem_recuo > 0.0 or estado == Estado.ENTRA or global_position.distance_to(onde) > float(_medo["recuar_raio"]):
		return
	_sem_recuo = float(_medo["recuar_intervalo_s"])
	if estado == Estado.GOLPE:
		_recuar_depois = true  # golpe já começado continua
	elif estado != Estado.TROPECA:
		_recuar()
	else:
		_recuar_depois = true


## Um vizinho foi erguido por perto. Golpe já começado continua.
func espantar(onde: Vector3, segundos: float, intervalo: float) -> void:
	if parado or not vivo() or _sem_susto > 0.0 or estado in [Estado.GOLPE, Estado.ENTRA, Estado.TROPECA]:
		return
	_sem_susto = intervalo
	ator.soltar()
	olhar_para(onde)
	estado = Estado.ESPANTO
	_t = segundos


func parar() -> void:
	parado = true
	direcao = Vector3.ZERO
	partida.vez.soltar(self)
	ator.soltar()


func morrer() -> void:
	partida.vez.soltar(self)
	super()
	partida.queda_na_vila(self)


func apanhar(quanto: int, de: Lutador) -> bool:
	var na_lamina := descoberto()
	if not super(quanto, de):
		return false
	if na_lamina:
		Eventos.golpe_na_lamina_presa.emit(global_position)
	if vivo() and not parado:
		percebeu.emit()
		if estado in [Estado.DORME, Estado.AVISA, Estado.OUVE]:
			lutar()  # quem apanha durante o aviso vai lutar
	return true


func _medir(quanto: int, _de: Lutador) -> int:
	return quanto * int(ficha["dano_descoberto_vezes"]) if descoberto() else quanto


func _deve_tropecar() -> bool:
	if ator.acao == "attack" and not ficha["tropeca_no_ataque"]:
		return false
	return _imune_tropeco <= 0.0


func tropecar() -> void:
	_imune_tropeco = float(ficha["imunidade_tropeco_s"])
	partida.vez.soltar(self)
	estado = Estado.TROPECA
	agir("hit")


func _pensar(delta: float) -> void:
	direcao = Vector3.ZERO
	if parado:
		return
	_t -= delta
	_pausa -= delta
	_sem_susto -= delta
	_sem_recuo -= delta
	match estado:
		Estado.ENTRA:
			_entrar(delta)
		Estado.OUVE:
			olhar_para(voz.global_position if voz != null and is_instance_valid(voz) and voz != self else partida.frade.global_position)
		Estado.CERCA:
			_esperar_a_vez(delta)
		Estado.CHEGA, Estado.HESITA, Estado.AVANCA:
			_investir()
		Estado.GOLPE:
			if _alvo_golpe and is_instance_valid(_alvo_golpe) and ator.tempo < float(ficha["trava_mira_anim_s"]):
				olhar_para(_alvo_golpe.global_position)
		Estado.RECUA:
			_andar_ate(_destino)
			if _t <= 0.0 or global_position.distance_to(_destino) < 0.3:
				estado = Estado.OLHA
				_t = float(_medo["olhar_vizinho_s"])
				_olhar_vizinho()
		Estado.OLHA, Estado.ESPANTO:
			if _t <= 0.0:
				_cercar()


func _entrar(delta: float) -> void:
	# fora do bairro o terreno não vale: anda por conta própria até o posto
	var falta := _destino - position
	falta.y = 0.0
	position += falta.limit_length(velocidade * delta)
	ator.locomover(velocidade)
	if falta.length() < 0.1:
		estado = Estado.OUVE
		chegou_ao_posto.emit()


func _cercar() -> void:
	estado = Estado.CERCA


func _esperar_a_vez(delta: float) -> void:
	var alvo := _escolher_alvo()
	if alvo == null:
		return
	if _pausa <= 0.0 and partida.vez.pedir(self, alvo):
		estado = Estado.CHEGA
		_t = float(_medo["desistir_s"])
		return
	var d := distancia(alvo)
	if _fugindo:
		_fugindo = d < _distancia_cerco
	elif d < float(_medo["cerco_distancia"][0]) - 0.3:
		_fugindo = true
	if _fugindo:
		_andar_ate(position + _para_longe(alvo.global_position))
		return
	if d > float(_medo["cerco_distancia"][1]) + 0.2:
		_andar_ate(alvo.global_position)
		if d < 6.0:
			direcao *= 0.6
		return
	_olhar -= delta
	if _olhar <= -float(_medo["olhar_vizinho_s"]):
		_olhar = _sortear("olhar_vizinho_cada_s")
	if _olhar <= 0.0:
		_olhar_vizinho()
	else:
		olhar_para(alvo.global_position)


func _investir() -> void:
	var alvo := partida.vez.alvo_de(self)
	if not _alvejavel(alvo) or _t <= 0.0 and estado != Estado.HESITA:
		partida.vez.soltar(self)
		_cercar()
		return
	alvo = _trocar_pela_isca(alvo)
	var d := distancia(alvo)
	var parada := float(_medo["hesitar_distancia"])
	match estado:
		Estado.CHEGA:
			if d <= parada:
				estado = Estado.HESITA
				_t = _sortear_de(ficha["hesitar_s"]) * (float(_medo["sozinho_hesita_vezes"]) if sozinho else 1.0)
			else:
				_andar_ate(alvo.global_position)
		Estado.HESITA:
			olhar_para(alvo.global_position)
			if _t <= 0.0:
				estado = Estado.AVANCA
				_t = float(_medo["desistir_s"])
		Estado.AVANCA:
			if d <= float(ficha["distancia_para_golpear"]):
				_golpear(alvo)
			else:
				_andar_ate(alvo.global_position)


## O Cepo quer o frade, mas bate no lacaio que estiver no caminho dele.
func _trocar_pela_isca(alvo: Lutador) -> Lutador:
	if ficha["alvo_preferido"] != "venancio" or alvo != partida.frade:
		return alvo
	for l in partida.lacaios:
		if _alvejavel(l) and distancia(l) <= float(ficha["desvia_para_lacaio_a"]) and partida.vez.livre(l, self):
			partida.vez.pedir(self, l)
			return l
	return alvo


func _golpear(alvo: Lutador) -> void:
	estado = Estado.GOLPE
	_alvo_golpe = alvo
	olhar_para(alvo.global_position)
	agir("attack", ritmo_ataque)


func _golpe_no_ponto() -> void:
	var alvo := _alvo_golpe
	if not (_alvejavel(alvo) and distancia(alvo) <= alcance and no_cone(alvo, cone)):
		alvo = alvo_a_frente(alcance, cone)
		# quem veio no lacaio não acerta o frade por tabela: contra ele são sempre dois, no máximo
		if alvo == partida.frade and _alvo_golpe != partida.frade:
			alvo = null
	if alvo:
		alvo.apanhar(int(ficha["dano_em_lacaio"]) if alvo != partida.frade else dano, self)
	if tipo == "cepo":
		Eventos.lamina_presa.emit(global_position + global_basis.z * 1.16)


func _ao_terminar(acao: String) -> void:
	if acao == "attack":
		partida.vez.soltar(self)
		_pausa = _sortear_de(ficha["pausa_entre_golpes_s"])
	elif acao == "death":
		partida.virar_corpo(self)
		return
	elif acao == "alert":
		if estado == Estado.AVISA:
			terminou_o_aviso.emit()
		return
	if parado or acao not in ["attack", "hit"]:
		return
	if _recuar_depois:
		_recuar_depois = false
		_recuar()
	else:
		_cercar()


func _recuar() -> void:
	partida.vez.soltar(self)
	ator.soltar()
	var d := float(_medo["recuar_distancia"])
	_destino = position + _para_longe(partida.frade.global_position) * d
	estado = Estado.RECUA
	_t = d / velocidade + 0.15


func _escolher_alvo() -> Lutador:
	var frade := partida.frade
	var isca: Lutador = null
	var ate := float(ficha.get("procura_lacaio_a", ficha.get("desvia_para_lacaio_a", 0.0)))
	for l in partida.lacaios:
		if _alvejavel(l) and distancia(l) <= ate and partida.vez.livre(l, self) \
				and (isca == null or distancia(l) < distancia(isca)):
			isca = l
	return isca if isca else frade


func _alvejavel(l: Lutador) -> bool:
	return l != null and is_instance_valid(l) and l.vivo() and l.is_in_group(GRUPO)


func _para_longe(de_onde: Vector3) -> Vector3:
	var d := position - de_onde
	d.y = 0.0
	return d.normalized() if d.length() > 0.05 else -global_basis.z


func _andar_ate(ponto: Vector3) -> void:
	var d := terreno.rumo(position, ponto) - position
	d.y = 0.0
	direcao = d.normalized()


func _olhar_vizinho() -> void:
	var perto: Lutador = null
	for c in partida.camponeses:
		if c != self and c.vivo() and (perto == null or distancia(c) < distancia(perto)):
			perto = c
	if perto:
		olhar_para(perto.global_position)


func _sortear(campo: String) -> float:
	return _sortear_de(_medo[campo])


func _sortear_de(faixa: Array) -> float:
	return partida.sorte.randf_range(faixa[0], faixa[1])
