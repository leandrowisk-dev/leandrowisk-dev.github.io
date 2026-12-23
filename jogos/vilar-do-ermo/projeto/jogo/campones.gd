class_name Campones
extends Lutador
## Gente da vila defendendo a casa. Cerca, hesita, espera a vez, golpeia e recua com medo.
## Cepo e Restolha são o mesmo código: só mudam os números de regras.json.

signal percebeu
signal terminou_o_aviso
signal chegou_ao_posto

enum Estado { DORME, ENTRA, AVISA, OUVE, CERCA, CHEGA, HESITA, AVANCA, GOLPE, RECUA, OLHA, ESPANTO, TROPECA, CHAMA }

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
var _cerco: Array = []
var _fugindo := false
var _destino := Vector3.ZERO
var _alvo_golpe: Lutador
var _agarrado: Lutador
var _chamados := 0
var _vai_chamar := false


static func novo(da_partida: Palco, o_tipo: String, onde: Vector3) -> Campones:
	var c := Campones.new()
	c.name = o_tipo.capitalize()
	c.partida = da_partida
	c.terreno = da_partida.terreno
	c.position = onde
	c.equipe = "vila"
	c.tipo = o_tipo
	c.ficha = ficha_de(o_tipo)
	c.ritmo_queda = float(Dados.tabela("regras")["corpo"]["ritmo_queda"])
	c.ator.slug = c.ficha["slug"]
	c.nome = c.ficha["nome"]
	c.vida_maxima = int(c.ficha["vida"])
	c.velocidade = float(c.ficha["velocidade"])
	c.dano = int(c.ficha["dano"])
	c.alcance = float(c.ficha["alcance"])
	c.cone = float(c.ficha["cone"])
	c.ritmo_ataque = float(c.ficha["ritmo_ataque"])
	c._cerco = c.ficha.get("cerco_distancia", c._medo["cerco_distancia"])
	c._distancia_cerco = da_partida.sorte.randf_range(c._cerco[0], c._cerco[1])
	c._olhar = c._sortear("olhar_vizinho_cada_s")
	return c


## Ficha completa: a de regras.json, por cima da base dela, e as variantes de rpg.json (campos _vezes multiplicam).
static func ficha_de(o_tipo: String) -> Dictionary:
	var basicas: Dictionary = Dados.tabela("regras")["inimigos"]
	var f: Dictionary = {}
	var extra: Dictionary = {}
	if basicas.has(o_tipo):
		extra = basicas[o_tipo]
	else:
		extra = Dados.tabela("rpg")["inimigos"][o_tipo]
	if extra.has("base"):
		f = ficha_de(extra["base"]).duplicate()
	for campo: String in extra:
		if campo.ends_with("_vezes") and campo not in ["dano_descoberto_vezes", "hesita_vezes"]:
			var qual := campo.trim_suffix("_vezes")
			f[qual] = float(f[qual]) * float(extra[campo])
			if qual == "dano":
				f["dano_em_lacaio"] = float(f["dano_em_lacaio"]) * float(extra[campo])
		else:
			f[campo] = extra[campo]
	return f


func _ready() -> void:
	super()
	ator.scale = Vector3.ONE * float(ficha.get("escala", 1.0))
	if ficha.has("tom"):
		partida.tingir(ator.malhas[0], tipo, Color(String(ficha["tom"])))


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
	# sem exército em pé, ninguém tem medo dele; e há quem nunca recue
	if partida.sem_exercito() or not ficha.get("recua", true):
		return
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
	if ficha.get("chefe", false) or parado or not vivo() or _sem_susto > 0.0 or estado in [Estado.GOLPE, Estado.ENTRA, Estado.TROPECA]:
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
	if ficha.has("chama_grupo_com_vida") and vivo():
		var partes: Array = ficha["chama_grupo_com_vida"]
		while _chamados < partes.size() and vida <= vida_maxima * float(partes[_chamados]):
			_chamados += 1
			_vai_chamar = true
	if vivo() and not parado:
		percebeu.emit()
		if estado in [Estado.DORME, Estado.AVISA, Estado.OUVE]:
			lutar()  # quem apanha durante o aviso vai lutar
	return true


func _medir(quanto: int, _de: Lutador) -> int:
	return roundi(quanto * float(ficha["dano_descoberto_vezes"])) if descoberto() else quanto


func _deve_tropecar() -> bool:
	if ator.acao == "attack" and not ficha["tropeca_no_ataque"]:
		return false
	# golpe do Venâncio sempre interrompe gente comum; sete lacaios batendo não podem travar ninguém para sempre
	if ultimo_golpe_de == partida.frade and ficha["tropeca_no_ataque"]:
		return true
	return _imune_tropeco <= 0.0 and (ultimo_golpe_de == partida.frade or ficha["tropeca_com_lacaio"])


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


## Chefe ferido: bate as ferramentas uma na outra e chama gente. Não golpeia enquanto chama.
func _chamar() -> void:
	_vai_chamar = false
	estado = Estado.CHAMA
	partida.vez.soltar(self)
	olhar_para(partida.frade.global_position)
	agir("alert")
	Eventos.pediu_ajuda.emit(self)
	partida.chamar_reforco(self)


func _esperar_a_vez(delta: float) -> void:
	if _vai_chamar:
		_chamar()
		return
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
	elif d < float(_cerco[0]) - 0.3:
		_fugindo = true
	if _fugindo:
		_andar_ate(position + _para_longe(alvo.global_position))
		return
	if d > float(_cerco[1]) + 0.2:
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
	var parada := minf(float(_medo["hesitar_distancia"]), float(_cerco[0]))
	match estado:
		Estado.CHEGA:
			if d <= parada:
				estado = Estado.HESITA
				_t = _hesitacao()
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


func _hesitacao() -> float:
	if partida.sem_exercito():
		return float(Dados.tabela("rpg")["exercito"]["sem_lacaio"]["inimigo_hesita_vezes"])
	return _sortear_de(ficha["hesitar_s"]) * float(ficha.get("hesita_vezes", 1.0)) \
		* (float(_medo["sozinho_hesita_vezes"]) if sozinho and not ficha.get("chefe", false) else 1.0)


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
	_agarrado = null
	var marcos := {}
	var acerta: float = ator.ficha["impactos"]["attack"]
	if ficha.has("morde_anim_s"):
		marcos = {"morde": ficha["morde_anim_s"], "segundo": ficha["segundo_golpe_anim_s"]}
		acerta = float(ficha["morde_anim_s"])
	agir("attack", ritmo_ataque, INF, marcos)
	if ficha.get("aviso", false) and (alvo == partida.frade or ficha.get("chefe", false)):
		Eventos.golpe_anunciado.emit(self, alcance, cone, acerta / ritmo_ataque)


## Quem prende primeiro e bate depois: escapou da tenaz, escapou das duas batidas.
func _ao_marco(nome_do_marco: String) -> void:
	if nome_do_marco == "morde":
		var alvo := _alvo_golpe if _alcanca(_alvo_golpe) else alvo_a_frente(alcance, cone)
		if alvo:
			_agarrado = alvo
			alvo.agarrar((float(ficha["solta_anim_s"]) - ator.tempo) / ritmo_ataque)
			Eventos.agarrou.emit(alvo)
	elif nome_do_marco == "segundo" and _alvejavel(_agarrado):
		if _agarrado == partida.frade:
			partida.frade.call("ferir_de_novo")
			_agarrado.apanhar(int(ficha["dano_segundo"]), self)
		else:
			_agarrado.apanhar(int(ficha["dano_em_lacaio"]), self)


func _alcanca(l: Variant) -> bool:
	return _alvejavel(l) and distancia(l) <= alcance and no_cone(l, cone)


func _golpe_no_ponto() -> void:
	if ficha.has("morde_anim_s"):
		if _alvejavel(_agarrado):
			_agarrado.apanhar(int(ficha["dano_em_lacaio"]) if _agarrado != partida.frade else dano, self)
		return
	var alvo := _alvo_golpe
	if not _alcanca(alvo):
		alvo = alvo_a_frente(alcance, cone)
		# quem veio no lacaio não acerta o frade por tabela: contra ele são sempre dois, no máximo
		if alvo == partida.frade and _alvo_golpe != partida.frade:
			alvo = null
	if alvo:
		alvo.apanhar(int(ficha["dano_em_lacaio"]) if alvo != partida.frade else dano, self)
	if not (ficha["descoberto_anim_s"] as Array).is_empty():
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
		if estado not in [Estado.AVISA, Estado.CHAMA]:
			return
		_cercar()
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


func _alvejavel(l: Variant) -> bool:
	return is_instance_valid(l) and (l as Lutador).vivo() and l.is_in_group(GRUPO)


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
