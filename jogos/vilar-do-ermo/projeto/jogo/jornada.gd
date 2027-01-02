class_name Jornada
extends Luta
## O jogo inteiro no mundo aberto: junta região, exército, conquistas, encontros, marcos, morte e viagem.
## Só regra. Tela, som e efeitos escutam `Eventos`. Sem `com_cenario`, joga sem desenhar nada (piloto).

const MOSTEIRO := "mosteiro"

@export var com_lacaios := 0
@export var com_cenario := true
## Só andar: sem gente da vila (fotos e testes do cenário).
@export var em_paz := false

var regiao: Regiao
var mundo: EstadoDoMundo
var corrupcao: Corrupcao
var blocos: Blocos
var ceu := Ceu.new()
var luz_do_lugar: LuzDoLugar
var cortejo: Cortejo
## O pátio do mosteiro: Aldara, Rui e o baú.
var mosteiro: Mosteiro
var ritmo: RitmoDeAnimacao
var despojos: Despojos
var conquistas: Dictionary = {}
var encontros: Array[Dictionary] = []
## Onde a volta da morte o põe: "mosteiro" ou "lugar/quarteirão".
var ultimo_marco := MOSTEIRO
var destino := ""
var sem_luta := 99.0
var tempo := 0.0
var mortes := 0
## Pedida a meio de um chefe ou de uma masmorra: entra quando acabar. "" = nenhuma.
var dificuldade_pedida := ""
## Quantas vezes ele caiu em cada lugar, nesta dificuldade, e onde já se ofereceu outra. Só servem para a oferta: a gente é a mesma.
var quedas_em: Dictionary = {}
var ofertas: Array = []
var _caiu_em := ""
## Lugares do campo que já deram o prêmio.
var usados: Array = []
var atividades: Atividades
var gume_pct := 0.0
var gume_s := 0.0
## Já ergueu o primeiro lacaio? O começo ensina até aqui.
var comecou := false
var no_chao_frio := false
var _na_estrada := 1.0
var _nasce := 0.0
var _apos_morte := false
## A masmorra em que vai entrar quando o gesto acabar.
var _masmorra_pedida := ""
## Pediu para sair da masmorra: troca de chão quando a tela estiver preta.
var _saindo := false
var _sair_s := 0.0
var destino_da_viagem := ""
var _gesto := ""
var _escudo_salvo := 0
var _ultimate_salva := 0.0
var _fim := 0.0
var _uso := ""
var _primeiro: Bando
var _exercito_salvo := 0
## Quantos dos salvos eram emprestados do ossário.
var _emprestados_salvos := 0
var _elites_salvos := 0
var noticias: Noticias
var regente: Regente
var horda: Horda
var _ultimo_quadro := 0
var sinais: SinaisDaDefesa
var luzes: SinaisDosLugares
var cores: CoresDoEvento
var _do_evento: SinaisDoEvento
var _m: Dictionary = Dados.tabela("mundo")
var _rpg: Dictionary = Dados.tabela("rpg")
var _biomas: Dictionary = Dados.tabela("locais")["biomas"]


## `com`: regiao (reaproveitada), semente do sorteio das lutas, salvo (o que veio do Guardar), cenario, paz, lacaios.
static func nova(com: Dictionary = {}) -> Jornada:
	var j := Jornada.new()
	j.preparar(com)
	return j


func preparar(com: Dictionary) -> void:
	name = "Jornada"
	com_cenario = com.get("cenario", com_cenario)
	em_paz = com.get("paz", em_paz)
	com_lacaios = int(com.get("lacaios", com_lacaios))
	sorte.seed = int(com["semente"]) if com.has("semente") else randi()
	dificuldade = com.get("dificuldade", dificuldade)
	var salvo: Dictionary = com.get("salvo", {})
	if salvo.has("versao"):  # o arquivo cru, de qualquer versão
		salvo = Guardar.entender(salvo)
	regiao = com["regiao"] if com.has("regiao") else Regiao.criar("vale_do_ermo", int(salvo.get("semente", -1)))
	terreno = regiao.terreno
	for l in regiao.lugares:  # região reaproveitada: a lenha volta
		for t in l.tranqueiras:
			(terreno as TerrenoMundo).fechar(t["id"])
		for t in l.carros:
			terreno.abrir(t["id"])
	entre_lacaios = float(_m["cortejo"]["entre_lacaios_m"])
	corrupcao = Corrupcao.new(regiao)
	mundo = EstadoDoMundo.new(regiao, corrupcao, ceu)
	cortejo = Cortejo.new(terreno as TerrenoMundo)
	despojos = Despojos.new(self)
	mosteiro = Mosteiro.new(self)
	atividades = Atividades.new(self, mundo)
	atividades.feita.connect(_lugar_feito)
	for l in regiao.locais.lista:
		for t: Dictionary in l["passagens"]:
			terreno.fechar(t["id"])
	noticias = Noticias.new(conquistas, mundo)
	regente = Regente.new(self, mundo)
	horda = Horda.new(self, mundo)
	horda.a_medir = com_cenario
	regente.premiou.connect(_premiar_do_evento)
	regente.escolhe_encaixe.connect(_dar_encaixe)
	regente.ganhou_xp.connect(_xp_do_evento)
	if not salvo.is_empty():
		_repor(salvo)
		mosteiro.from_dict(salvo)
	else:
		var antiga := Guardar.heranca()
		if not antiga.is_empty() and not em_paz and com_cenario:
			heroi.equipado[antiga["encaixe"]] = antiga


func _ready() -> void:
	if regiao == null:
		preparar({})
	add_child(ceu)
	add_child(mundo)
	add_child(despojos)
	if com_cenario:
		blocos = Blocos.new(regiao, corrupcao)
		add_child(blocos)
		sinais = SinaisDaDefesa.new(blocos)
		add_child(sinais)
		luzes = SinaisDosLugares.new(atividades)
		add_child(luzes)
		cores = CoresDoEvento.new(regente, corrupcao, blocos, ceu)
		add_child(cores)
		luz_do_lugar = LuzDoLugar.new(regiao, ceu, blocos, corrupcao)
		add_child(luz_do_lugar)
		add_child(NoiteDasTrevas.new(ceu))
		_do_evento = SinaisDoEvento.new(regente)
		add_child(_do_evento)
		ritmo = RitmoDeAnimacao.new()
		add_child(ritmo)
	var onde := lugar_do_marco(ultimo_marco) if comecou else Regiao.em3(regiao.inicio)
	if comecou and not heroi.masmorras["partida"].is_empty():  # fechou o jogo lá dentro: à boca dela, para continuar
		atividades.masmorra.escolher(heroi.masmorras["partida"]["qual"])
		onde = atividades.masmorra.frente()
	frade = Frade.novo(self, onde)
	add_child(frade)
	frade.olhar_para(onde + Vector3(-0.6, 0, 1))  # de frente para quem abre o jogo
	cortejo.recomecar(onde, frade.global_basis.z)
	heroi.mudou.connect(aplicar_heroi)
	heroi.subiu.connect(_subiu)
	(frade as Frade).aplicar_heroi()
	if ritmo:
		ritmo.foco = frade
		ritmo.sempre = [frade.ator] as Array[Ator]
		blocos.foco = frade
		luzes.frade = frade if not em_paz else null
		cores.foco = frade
		luz_do_lugar.foco = frade
		_do_evento.foco = frade
		cores.saltar()
		luz_do_lugar.saltar()
		blocos.preparar(onde)
	Eventos.partida_comecou.emit(frade.vida, frade.vida_maxima)
	aplicar_heroi()
	if _escudo_salvo > 0:
		(frade as Frade).ganhar_escudo(_escudo_salvo, _escudo_salvo, float(Dados.tabela("locais")["tipos"]["carvoaria"]["escudo_dura_s"]))
	(frade as Frade).repor_a_ultimate(_ultimate_salva)
	(frade as Frade).avisar_mana()
	(frade as Frade).contar_pocoes()
	for i in maxi(com_lacaios, _exercito_salvo):
		nascer_do_marco(cortejo.lugar(i), i < _elites_salvos, i >= maxi(com_lacaios, _exercito_salvo) - _emprestados_salvos)
	if not em_paz:
		_povoar()
	atividades.ondas.retomar()
	_mostrar_sinais()
	_observar()


func _povoar() -> void:
	for l in regiao.lugares:
		if not conquistas.has(l.id):
			_nova_conquista(l)
	for e in regiao.encontros:
		var tipo: Dictionary = _m["encontros"]["tipos"][e["tipo"]]
		encontros.append({"dados": e, "tipo": tipo, "volta": 0.0, "bando": null})
	_refazer_encontros()
	if not comecou:
		var p: Dictionary = regiao.dados["primeiro_encontro"]
		var onde := Regiao.em3(regiao.inicio)
		for q in (terreno as TerrenoMundo).caminho(onde, onde_fica(p["no_caminho_de"])):
			onde = q
			if onde.distance_to(Regiao.em3(regiao.inicio)) >= float(p["a_m"]):
				break
		_primeiro = Bando.novo(self, "primeiro", Vector2(onde.x, onde.z), 0)
		_primeiro.por(p["tipo"], Vector2(onde.x, onde.z))
		_primeiro.acorda_a = float(p["acorda_a_m"])
		_primeiro.vencido.connect(func(b: Bando) -> void: _contar_noticia(b.id, b.posto))
		_primeiro.montar()


func _mostrar_sinais() -> void:
	if sinais:
		sinais.refazer(conquistas.values().map(func(c: Conquista) -> Defesa: return c.defesa))


func _contar_noticia(de: String, onde: Vector3) -> void:
	var texto := noticias.contar(de, onde)
	if texto != "":
		Eventos.noticia.emit(texto)


func _nova_conquista(l: Planta) -> Conquista:
	var c := Conquista.new(self, l, mundo)
	c.quarteirao_caiu.connect(_quarteirao_caiu)
	c.tranqueira_caiu.connect(_abrir_tranqueira)
	c.dobre_completo.connect(_tomar)
	conquistas[l.id] = c
	return c


## Os encontros do campo têm a força das conquistas feitas.
func _refazer_encontros() -> void:
	for e in encontros:
		var b: Bando = e["bando"]
		if b and b.fase in [Bando.Fase.ACORDADO, Bando.Fase.DORMINDO] or b and b.fase == Bando.Fase.VENCIDO and e["volta"] > 0.0:
			continue
		e["bando"] = _novo_encontro(e)


## A força do campo ali: as conquistas, mais o que diz a distância a São Romão. Perto de casa é mais manso.
func forca_do_campo(c: Vector2) -> int:
	var n := mundo.conquistas()
	var aperto := Defesa.aperto("campo")
	return maxi(n + int(Defesa.por_n(aperto["forca_mais_por_n"], n)) + Vez.por_vivos(aperto["forca_por_distancia_m"], floori(c.distance_to(regiao.inicio))), 0)


func _novo_encontro(e: Dictionary) -> Bando:
	var d: Dictionary = e["dados"]
	var n := mundo.conquistas()
	var aperto := Defesa.aperto("campo")
	var b := Bando.novo(self, d["id"], d["c"], forca_do_campo(d["c"]))
	var s := RandomNumberGenerator.new()
	s.seed = hash([d["id"], b.forca, regiao.semente])  # sorteio próprio: o mesmo posto tem a mesma gente enquanto a força não muda
	var receitas: Dictionary = Dados.tabela("horda")["receitas"]
	var receita: Dictionary = receitas[e["tipo"].get("receita", Bando.sortear_receita(s, b.forca, regiao.paisagem_em(d["c"])))]
	var vezes := gente_no_campo()
	b.formar(Bando.de_receita(receita, s, b.forca, roundi(s.randi_range(int(receita["quantos"][0]), int(receita["quantos"][1])) * vezes)), s)
	# não estão sós: os de trás ouvem a luta e chegam enquanto ela dura
	for t in Bando.compor(s, roundi(float(Defesa.por_n(aperto["chegam_depois_por_n"], n)) * vezes), b.forca, false):
		b.por(t, d["c"], true)
	var ha_elite := Elites.ha(d["id"], b.forca)
	if ha_elite:
		var da_elite := RandomNumberGenerator.new()
		da_elite.seed = hash(["poderes", d["id"], b.forca, regiao.semente])
		b.trazer_elite(Elites.sortear(da_elite, b.forca))
	b.repartir_o_premio(float(Dados.tabela("elites" if ha_elite else "horda")["campo"]["premio_de"]) * vezes)
	if vezes > 1.0:
		b.segunda_leva_a = float(Dados.tabela("horda")["ondas"]["segunda_leva_a"])
	b.entram_com = int(aperto["entram_com"])
	b.rota = d["rota"]
	b.acorda_a = float(Dados.tabela("horda")["campo"]["acorda_a_m"])
	b.vencido.connect(_encontro_vencido)
	return b


## Quantas vezes maiores são os bandos do campo nesta dificuldade.
func gente_no_campo() -> float:
	return float(Dificuldade.de(dificuldade).get("gente_no_campo", 1.0))


# --- o passo ---

func _physics_process(delta: float) -> void:
	if estado == Estado.PERDENDO:
		_passo_da_morte(delta)
		return
	if not frade.vivo():
		_morreu()
		return
	tempo += delta
	if dificuldade_pedida != "" and not em_luta_de_chefe():
		trocar_dificuldade(dificuldade_pedida)
	var c := Vector2(frade.position.x, frade.position.z)
	if camponeses.any(func(q: Campones) -> bool: return q.na_luta() and q.distancia(frade) < 16.0):
		sem_luta = 0.0
	else:
		sem_luta += delta
	if atividades.masmorra.andando():
		_passo_na_masmorra(delta)
		return
	if heroi.provando != "" and marco_perto(frade.position, float(_rpg["exercito"]["ossario"]["alcance"])) == "":
		heroi.provar("")  # longe do marco a prova acaba
	horda.passo(frade, delta, sem_luta, _todos_os_bandos, _pode_vir_do_mato())
	cortejo.andar(frade.position)
	mundo.andar(frade.position)
	corrupcao.passo(delta)
	for id: String in conquistas:
		(conquistas[id] as Conquista).passo(delta, sem_luta)
	for e in encontros:
		if not _calado_pelas_ondas(e["bando"]):
			_passo_do_encontro(e, delta)
	_passo_dos_eventos(delta)
	if not em_paz:
		atividades.passo(delta, sem_luta)
		cerca = atividades.cerca()
	if _primeiro:
		_primeiro.passo(delta, sem_luta)
		# o primeiro corpo foi colhido ou afundou: os mortos vêm do mesmo jeito
		if _primeiro.fase == Bando.Fase.VENCIDO and corpos.is_empty() and sem_luta > 3.0 and not frade.preso():
			_comecar(contas_maximas)
	passo_da_luta(delta)
	_marcos(delta)
	mosteiro.passo(delta)
	_passo_do_fio(delta)
	if Engine.get_physics_frames() % 6 == 0:
		_sentir_o_chao(c)
	if Engine.get_physics_frames() % 30 == 0 and sem_luta > 2.0 and comecou:
		var ao_longe := noticias.avistar(frade.position)
		if ao_longe != "":
			Eventos.noticia.emit(ao_longe)
		var aqui := conquista_aqui()
		var resposta := noticias.como_respondem(aqui.planta.id) if aqui else ""
		if resposta != "":
			Eventos.noticia.emit(resposta)
	if no_chao_frio:
		for l: Lacaio in lacaios:
			l.curar(delta * float(_m["corrupcao"]["chao_frio"]["lacaio_cura_por_s"]))


func _passo_do_fio(delta: float) -> void:
	if gume_s > 0.0:
		gume_s -= delta
		if gume_s <= 0.0:
			gume_pct = 0.0
			_por_o_fio()


func _exit_tree() -> void:
	if atividades:
		atividades.masmorra.soltar()


## Só o tempo do relógio entre desenhos diz se o aparelho aguenta.
func _process(_delta: float) -> void:
	var agora := Time.get_ticks_usec()
	if _ultimo_quadro > 0:
		horda.quadro(agora - _ultimo_quadro)
	horda.ritmo.por_ecra(get_window().size)
	if not get_viewport().disable_3d and get_viewport().scaling_3d_scale != horda.ritmo.escala():
		get_viewport().scaling_3d_scale = horda.ritmo.escala()
	_ultimo_quadro = agora


## Nas Ondas e na masmorra, o teto do aparelho e o delas: o que for menor.
func teto_de_vivos() -> int:
	if atividades.masmorra.andando():
		return mini(horda.teto(false), atividades.masmorra.em_cena())
	if atividades.ondas.andando():
		return mini(horda.teto(false), atividades.ondas.em_cena())
	return horda.teto(em_atividade())


func pocao_volta_vezes() -> float:
	return atividades.ondas.pocao_volta_vezes() if atividades.ondas.andando() else atividades.masmorra.vezes("pocao_volta_vezes")


func atacam_a_mais() -> int:
	return int(atividades.masmorra.da_faixa(atividades.masmorra.regra()["atacam_a_mais"])) if atividades != null and atividades.masmorra.andando() else 0


func miram_a_mais() -> int:
	return int(atividades.ondas.soma("miram")) if atividades.ondas.andando() else 0


## Num evento ou numa atividade a andar cabe o pico. Nas Ondas, não.
func em_atividade() -> bool:
	if em_paz or atividades.ondas.andando() or atividades.masmorra.andando():
		return false
	var a := atividades.aqui()
	return regente.agora != null and regente.agora.dentro(frade.position) or a != null and a.estado == Atividade.Estado.ANDANDO


## Está a andar pelo campo, fora de tudo o que já tem a sua gente?
func _pode_vir_do_mato() -> bool:
	if em_paz or not comecou or _apos_morte or not despojos.pendente.is_empty() or regente.agora != null or atividades.aqui() != null:
		return false
	var c := Vector2(frade.position.x, frade.position.z)
	return regiao.uso_em(c) in [Regiao.Uso.NADA, Regiao.Uso.LAVOURA] and c.distance_to(regiao.inicio) > float(Dados.tabela("horda")["mato"]["longe_da_base_m"]) \
		and regiao.lugar_em(c) == null and marco_perto(frade.position, float(_rpg["exercito"]["ossario"]["alcance"])) == ""


func _sentir_o_chao(c: Vector2) -> void:
	no_chao_frio = mundo.quarteirao_e_dele(c)
	var uso := regiao.uso_em(c)
	var andar: Dictionary = _m["andar"]
	_na_estrada = 1.0 if uso in [Regiao.Uso.ESTRADA, Regiao.Uso.LUGAR, Regiao.Uso.RIO] \
		else float((_biomas[regiao.paisagem_em(c)] as Dictionary).get("fora_da_estrada_vezes", andar["fora_da_estrada_vezes"]))
	var agora := uso_aqui()
	if agora != _uso:
		_uso = agora
		Eventos.uso_mudou.emit(agora)


func passo_do_chao(quem: Lutador) -> float:
	return atividades.masmorra.passada_em(quem.position, e_heroi(quem)) if atividades else 1.0


func agua_aos_pes(quem: Lutador) -> float:
	return atividades.masmorra.agua_em(quem.position) if atividades else 0.0


func passada() -> float:
	var andar: Dictionary = _m["andar"]
	if sem_luta < float(andar["estrada_sem_combate_s"]):
		return super()
	return float(andar["velocidade_estrada"]) * _na_estrada


func passo_da_luta(delta: float) -> void:
	super(delta)
	var d: Dictionary = _m["dificuldade"]["atacantes_no_venancio"]
	var c := conquista_aqui()
	if c and c.forca >= int(d["mais_1_na_forca"]):
		frade.max_atacantes += 1


func conquista_aqui() -> Conquista:
	var l := regiao.lugar_em(Vector2(frade.position.x, frade.position.z))
	return conquistas.get(l.id) if l else null


# --- chão e corpos ---

## Na terra dele eles se erguem mais depressa, e quanto mais o vale é dele, mais ainda.
func espera_vezes() -> float:
	return (float(_m["corrupcao"]["chao_frio"]["erguer_espera_vezes"]) if no_chao_frio else 1.0) * (1.0 - float(_m["corrupcao"]["mundo"]["erguer_espera_perde_no_maximo"]) * mundo.corrupcao_do_mundo())


func sossego_s() -> float:
	return sem_luta


func mana_de(corpo: Corpo, para: Lutador = null) -> int:
	var v := super(corpo, para) * (1.0 - float(_m["corrupcao"]["mundo"]["mana_do_corpo_perde_no_maximo"]) * mundo.corrupcao_do_mundo())
	return maxi(roundi(v * (float(_m["corrupcao"]["chao_frio"]["colher_vezes"]) if no_chao_frio else 1.0)), 1)


func queda_na_vila(c: Lutador) -> void:
	super(c)
	var ondas := atividades.ondas
	if ondas.andando():  # dão Almas e parte da experiência; nada cai no chão
		ondas.queda(c as Campones)
		if ondas.paga_xp():
			despojos.pagar_so_xp(c as Campones)
		return
	if atividades.masmorra.andando():
		_queda_na_masmorra(c as Campones)
		return
	despojos.queda(c as Campones)
	if not (c as Campones).sem_premio and not em_paz and comecou:
		regente.queda(c.position, mundo.quarteirao_e_dele(Vector2(c.position.x, c.position.z)), (c as Campones).premio_vezes)


func chamar_reforco(quem: Lutador) -> void:
	if atividades.masmorra.reforcar(quem) or atividades.ondas.reforcar(quem):
		return
	for id: String in conquistas:
		if (conquistas[id] as Conquista).reforcar(quem):
			return


# --- exército ---

func _novo_lacaio(onde: Vector3, elite: bool, de: Comando) -> Lacaio:
	return LacaioDoMundo.novo_no_mundo(self, onde, cortejo, elite, de)


func confirmar_lacaio(l: Lutador, corpo: Corpo) -> void:
	super(l, corpo)
	_observar()
	if not comecou:
		_comecar(int(regiao.dados["primeiro_encontro"]["ossario_ao_erguer"]))


## O ossário responde ao primeiro chamado: o exército começa de uma vez.
func _comecar(presentes: int) -> void:
	comecou = true
	_primeiro = null
	for i in presentes:
		if contas() < contas_maximas:
			nascer_do_marco(terreno.limitar(frade.position, frade.position + Vector3(1.6, 0, 0).rotated(Vector3.UP, 1.2 + 2.4 * i), 0.3), false, true)
	Eventos.primeiro_erguido.emit()


## Um lacaio de graça, saído da terra. Do ossário é emprestado.
func nascer_do_marco(onde: Vector3, elite := false, emprestado := false) -> void:
	var l := nascer_lacaio(onde, frade.position + frade.global_basis.z * 5.0, elite) as Lacaio
	if emprestado:
		l.emprestar()
	lacaios.append(l)
	Eventos.contas_mudaram.emit(contas())
	Eventos.osso_do_marco.emit(onde)
	_observar()


func perder_lacaio(l: Lutador) -> void:
	super(l)
	_observar()


func recolher_calado(l: Lacaio) -> void:
	super(l)
	_observar()


func _devolver(g: Dictionary, onde: Vector3, c: Comando) -> void:
	super(g, onde, c)
	_observar()


func _observar() -> void:
	if blocos:
		blocos.observados = [frade] as Array[Node3D]
		for l in lacaios:
			blocos.observados.append(l)


func aplicar_heroi() -> void:
	(frade as Frade).aplicar_heroi()
	var f := frade as Frade
	f.habilidades = heroi.abertas()
	if heroi.ultimate() != "":
		f.habilidades.append(heroi.ultimate())
	if contas_maximas != heroi.contas() or not is_node_ready():
		definir_contas(heroi.contas())
	_vestir_lacaios()
	Eventos.heroi_mudou.emit()


func _vestir_lacaios() -> void:
	for l: Lacaio in lacaios:
		l.aplicar_heroi()


func dar_gume(pct: float, segundos: float) -> void:
	gume_pct = pct
	gume_s = segundos
	_por_o_fio()


## O dano a mais é dos ajudantes ou dele, conforme a classe.
func _por_o_fio() -> void:
	heroi.fio_pct = 0.0 if _fio_nos_ajudantes() else gume_pct
	_vestir_lacaios()


func _fio_nos_ajudantes() -> bool:
	return Classe.atual()["fio"]["em"] == "lacaios"


func bencao_do_lacaio() -> float:
	return gume_pct if _fio_nos_ajudantes() else 0.0


func _subiu(n: int) -> void:
	if _rpg["nivel"]["ao_subir_enche_pocoes"]:
		(frade as Frade).encher_pocoes()
	Eventos.nivel_subiu.emit(n)


# --- marcos e ossário ---

func lugar_do_marco(id: String) -> Vector3:
	if id == MOSTEIRO:
		return Regiao.em3(regiao.inicio)
	var p := id.split("/")
	return Regiao.em3(regiao.lugar(p[0]).quarteiroes[int(p[1])]["bau"])


# --- o que se faz no Santuário ---

## O que dá para fazer no Santuário em que ele está: "mare" (soltar a Maré Negra) e "lendaria" (a escolha que uma cidade
## de antes ainda deve, no mosteiro).
func no_santuario() -> Array[String]:
	var saida: Array[String] = []
	if regente == null or em_paz or not comecou or sem_luta <= 1.0:
		return saida
	var marco := marco_perto(frade.position, float(_rpg["exercito"]["ossario"]["alcance"]))
	if marco == "":
		return saida
	if marco == MOSTEIRO and not heroi.a_escolher.is_empty() and despojos.pendente.is_empty():
		saida.append("lendaria")
	if regente.pode_soltar(frade):
		saida.append("mare")
	return saida


func fazer_no_santuario(o_que: String) -> bool:
	if o_que not in no_santuario():
		return false
	match o_que:
		"lendaria":
			despojos.escolha_devida()
		"mare":
			regente.soltar(frade)
	return true


## Fora da luta, em qualquer lugar: apaga-se, troca-se e prova-se o que está na árvore.
func pode_refazer() -> bool:
	return sem_luta > float(Dados.tabela("regras")["arvore"]["refaz_apos_s"])


## Parado num Santuário dele, sem luta.
func no_marco() -> bool:
	return sem_luta > 1.0 and marco_perto(frade.position, float(_rpg["exercito"]["ossario"]["alcance"])) != ""


## Os pontos onde ele tem marco: {id: Vector2}. O mosteiro tem dois (marco e ossário).
func marco_perto(de: Vector3, ate: float) -> String:
	var c := Vector2(de.x, de.z)
	for desvio: Vector2 in [Vector2(3.6, -4.2), Vector2(11.0, -1.0)]:
		if c.distance_to(regiao.inicio + desvio) <= ate:
			return MOSTEIRO
	var l := regiao.lugar_em(c)
	if l:
		for i in l.quarteiroes.size():
			if mundo.quarteiroes[l.id][i] and (l.quarteiroes[i]["c"] as Vector2).distance_to(c) <= ate:
				return "%s/%d" % [l.id, i]
	return ""


func _marcos(delta: float) -> void:
	var o: Dictionary = _rpg["exercito"]["ossario"]
	if sem_luta < float(o["sem_combate_s"]) and not _apos_morte:
		_nasce = 0.0
		return
	var m := marco_perto(frade.position, float(o["alcance"])) if not _apos_morte else ultimo_marco
	if m == "":
		_nasce = 0.0
		return
	if not _apos_morte:
		ultimo_marco = m
	if frade.vivo():
		(frade as Frade).encher_pocoes()
	var completo := lacaios.size() >= mini(int(o["completa_ate"]), contas_maximas)
	if completo:
		_apos_morte = false
		_nasce = 0.0
	else:
		_nasce += delta
		if _nasce >= float(o["apos_morte_um_a_cada_s" if _apos_morte else "um_a_cada_s"]):
			_nasce = 0.0
			nascer_do_marco(terreno.limitar(frade.position, cortejo.lugar(lacaios.size()), 0.3), false, true)


# --- encontros do campo ---

func _passo_do_encontro(e: Dictionary, delta: float) -> void:
	var b: Bando = e["bando"]
	b.passo(delta, sem_luta)
	if e["volta"] > 0.0:
		e["volta"] -= delta
		if e["volta"] <= 0.0:
			if frade.position.distance_to(b.posto) < float(_m["encontros"]["volta_longe_m"]):
				e["volta"] = 5.0
			else:
				e["bando"] = _novo_encontro(e)


func _encontro_vencido(b: Bando) -> void:
	for e in encontros:
		if e["bando"] == b:
			e["volta"] = float(_m["encontros"]["volta_s"])
			if e["tipo"]["bau"]:
				despojos.bau("bau_de_campo", b.posto, b.forca)
	Eventos.grupo_vencido.emit(b.id)
	_contar_noticia(b.id, b.posto)


# --- os eventos ---

func _passo_dos_eventos(delta: float) -> void:
	if em_paz or not comecou:
		return
	var a := atividades.aqui()
	var preso := not despojos.pendente.is_empty() or a != null and a.estado == Atividade.Estado.ANDANDO or conquistas.values().any(func(c: Conquista) -> bool:
		return c.etapa == Conquista.Etapa.DOBRANDO or c.etapa == Conquista.Etapa.CHEFE and c.em_luta())
	regente.passo(delta, sem_luta, preso)
	if destino == EventoDoMapa.ID and regente.agora == null:
		destino = ""


func _premiar_do_evento(regra: Dictionary) -> void:
	despojos.pagar("evento", mundo.conquistas(), frade.position)
	Eventos.lugar_usado.emit(regente.agora.nome(), despojos.dar(regra, true))


func _dar_encaixe(raridade: String) -> void:
	despojos.pagar("evento", mundo.conquistas(), frade.position)
	despojos.pendente = {"evento": regente.agora.id, "raridade": raridade}


func _xp_do_evento(quanto: float) -> void:
	Eventos.xp_ganha.emit(_dar_xp(quanto), frade.position)


## Experiência dos prêmios do vale, com a dificuldade. A das quedas já vem com ela em quem caiu.
func _dar_xp(quanto: float) -> int:
	return heroi.ganhar_xp(quanto * float(medida()["experiencia"]))


# --- conquista ---

## A cidade em que se luta: quem para na ponte ou na porta ainda está fora dela, e já bate em quem a guarda.
func conquista_em_luta() -> Conquista:
	var c := conquista_aqui()
	var p := Vector2(frade.position.x, frade.position.z)
	for l in regiao.lugares:
		if c == null and l.retangulo().grow(12.0).has_point(p):
			c = conquistas.get(l.id)
	return c


func dano_na_vila(quanto: int, de: Lutador) -> void:
	var c := conquista_em_luta()
	if c == null or c.etapa == Conquista.Etapa.TOMADA or de == null:
		return
	var fonte := "estalar" if estourando else ("golpe" if de == frade else "lacaios")
	c.golpes[fonte] = int(c.golpes.get(fonte, 0)) + quanto


func estouro_pegou(quem: Array[Lutador], nao_reabre_s := 0.0) -> void:
	var c := conquista_em_luta()
	if c:
		c.defesa.estouro(quem, nao_reabre_s)


func mira_da_ordem(alvo: Lutador, ponto: Vector3, de: Lutador = null) -> Dictionary:
	var c := conquista_em_luta()
	var m := super(alvo, ponto, de)
	return c.defesa.mira(m["alvo"], m["ponto"]) if c else m


func tranqueira_perto(de: Vector3, ate: float) -> Dictionary:
	for id: String in conquistas:
		var t := (conquistas[id] as Conquista).tranqueira_perto(de, ate)
		if not t.is_empty():
			return t
	return atividades.tranqueira_perto(de, ate)


func ferir_tranqueira(id: String, quanto: int, e_ele := false) -> void:
	atividades.ferir(id, quanto)
	for l: String in conquistas:
		(conquistas[l] as Conquista).ferir_tranqueira(id, quanto, e_ele)


func onde_doi(onde: Vector3, folga: float) -> Vector3:
	var de := super(onde, folga)
	return de if de != Vector3.INF or atividades == null else atividades.masmorra.fogo_em(onde, folga)


func golpe_no_vazio(onde: Vector3) -> void:
	var t := lenha_em(onde, float(_m["conquista"]["tranqueira"]["heroi_a_m"]))
	if not t.is_empty():
		ferir_tranqueira(t["id"], heroi.dano(), true)
	atividades.masmorra.tocar_pipa(onde, 0.6)
	atividades.masmorra.tocar_sinal(frade.position, onde, 0.3)


func _abrir_tranqueira(id: String) -> void:
	Eventos.tranqueira_abriu.emit(id)
	abrir_passagem(id)


func abrir_passagem(id: String) -> void:
	if blocos:
		blocos.abrir_tranqueira(id)
	terreno.abrir(id)


func fechar_passagem(id: String) -> void:
	terreno.fechar(id)
	if blocos:
		blocos.fechar_tranqueira(id)


func despojos_da_masmorra(regra: Dictionary, forca: int, com_lendaria: bool) -> void:
	despojos.bau_da_masmorra(regra, forca, com_lendaria)


func abalar(onde: Vector3, raio: float, base: float, de: Comando) -> void:
	if atividades.masmorra.andando():
		atividades.masmorra.abalar(onde, raio, de.habilidade_em(null, base, false))


func _quarteirao_caiu(c: Conquista, qual: int) -> void:
	ultimo_marco = "%s/%d" % [c.planta.id, qual]
	if _m["conquista"]["quarteirao"]["enche_pocoes"]:
		(frade as Frade).encher_pocoes()
	despojos.bau("bau_de_quarteirao", Regiao.em3(c.planta.quarteiroes[qual]["bau"]), c.forca)
	Eventos.quarteirao_caiu.emit(c.planta.id, qual)


## Vencida de uma vez para sempre: outra vez a mesma não paga nem abre prêmio.
func _tomar(c: Conquista) -> void:
	var id := c.planta.id
	if mundo.tomado(id):
		return
	despojos.recolher_o_chao()
	(frade as Frade).largar_a_suprema()
	meu.apagar_o_chao()
	elites.limpar()
	var x: Dictionary = _m["conquista"]["xp_por_conquista"]
	_dar_xp(float(c.planta.regra["peso_corrupcao"]) * float(x["valor"]) * (1.0 + float(_m["dificuldade"]["xp_por_forca"]) * c.forca))
	var ouro := 0.0 if id in heroi.ja_tomou else Precos.da_cidade(float(c.planta.regra["peso_corrupcao"]), c.forca, medida(), heroi)
	heroi.ganhar_ouro(ouro)
	despojos.premiar(id, mundo.conquistas(), roundi(ouro))
	mundo.habito = Habito.de(c.golpes)
	mundo.tomar(id)
	despojos.pendente["vale"] = mundo.vale_inteiro()
	heroi.anotar_a_cidade(id)
	mosteiro.renovar()
	heroi.mudou.emit()
	ultimo_marco = "%s/0" % id
	_abrir_tudo(c)
	if destino == id:
		destino = ""
	_o_mundo_mudou()
	Eventos.lugar_caiu.emit(id)


## Lugar seguro não tem lenha a fechar rua: a que ficou por derrubar abre-se.
func _abrir_tudo(c: Conquista) -> void:
	for t in c.planta.tranqueiras:
		if terreno.fechadas.has(t["id"]):
			abrir_passagem(t["id"])


func _o_mundo_mudou() -> void:
	for id: String in conquistas:
		(conquistas[id] as Conquista).refazer()
	_refazer_encontros()
	_mostrar_sinais()


## O lugar livre de menor força; empate, o mais perto.
func mais_facil() -> String:
	var melhor := ""
	var nota := INF
	for l in regiao.lugares:
		if mundo.tomado(l.id):
			continue
		var n := (mundo.forca(l.id) + int(l.regra["forca"])) * 1000.0 + l.centro.distance_to(Vector2(frade.position.x, frade.position.z))
		if n < nota:
			nota = n
			melhor = l.id
	return melhor


## Para onde a seta aponta: o escolhido no mapa; senão a cidade mais fácil, e dentro dela o que falta fazer.
func proximo_destino() -> Vector3:
	if _primeiro and _primeiro.fase != Bando.Fase.VENCIDO:
		return _primeiro.posto
	if not comecou:
		return Vector3.INF
	if atividades.masmorra.andando():
		return atividades.masmorra.alvo()
	if atividades.ondas.andando():  # a seta só serve para quem se afastou do adro
		return atividades.ondas.centro if atividades.ondas.distancia() > atividades.ondas.raio else Vector3.INF
	var aqui := conquista_aqui()
	if aqui and aqui.defesa is DefesaDoCasal and is_instance_valid((aqui.defesa as DefesaDoCasal).mensageira):
		return (aqui.defesa as DefesaDoCasal).mensageira.position  # quem corre é o que importa agora
	var do_evento := regente.alvo(frade.position)
	if do_evento != Vector3.INF and destino in ["", EventoDoMapa.ID]:
		return do_evento
	var id := o_que_importa()
	if id == "":
		return Vector3.INF
	if not conquistas.has(id) or mundo.tomado(id):
		return onde_fica(id)
	return falta_em(id)


## O destino marcado; senão a cidade mais fácil. "" = o vale todo é dele.
func o_que_importa() -> String:
	return destino if destino != "" else mais_facil()


func onde_fica(id: String) -> Vector3:
	if id == EventoDoMapa.ID:
		return regente.agora.centro() if regente.agora else Vector3.INF
	if id == MOSTEIRO:
		return Regiao.em3(regiao.inicio)
	var l := regiao.lugar(id)
	if l:
		return Regiao.em3(l.praca["c"])
	for q in regiao.locais.lista:
		if q["id"] == id:
			return Regiao.em3(q["pontos"]["usar"][0])
	return Vector3.INF


## O grupo que falta mais perto; se o caminho passa por lenha fechada, a seta leva até ela do mesmo jeito.
func falta_em(id: String) -> Vector3:
	var c: Conquista = conquistas[id]
	if c.etapa != Conquista.Etapa.QUARTEIROES:
		return c.praca()
	var frente := c.defesa.porta_da_frente()
	if frente and conquista_aqui() != c and frente.fase != Bando.Fase.VENCIDO and not c.quarteiroes.any(func(q: Array) -> bool: return _comecado(q)):
		return frente.posto
	var melhor := Vector3.INF
	var nota := INF
	for i in c.quarteiroes.size():
		for b: Bando in c.quarteiroes[i]:
			if b.fase == Bando.Fase.VENCIDO:
				continue
			# termina o quarteirão começado antes de abrir outro
			var n := b.posto.distance_to(frade.position) - (25.0 if _comecado(c.quarteiroes[i]) else 0.0)
			if n < nota:
				nota = n
				melhor = b.posto
	return melhor


func _comecado(grupos: Array) -> bool:
	return grupos.any(func(b: Bando) -> bool: return b.fase == Bando.Fase.VENCIDO)


func inimigo_perto(raio_m: float) -> bool:
	return camponeses.any(func(c: Lutador) -> bool: return c.distancia(frade) <= raio_m)


# --- o botão que muda com o lugar ---

## O que há para fazer aqui: "Dobre", o que o lugar do campo pede ("Tocar", "Apagar"...) ou nada.
func uso_aqui() -> String:
	if atividades.masmorra.andando():
		return ""
	var c := conquista_aqui()
	if c and c.pode_dobrar(frade.position) and sem_luta > 1.0:
		return "Dobre"
	if not comecou or em_paz:
		return ""
	if regente.rotulo() != "" and sem_luta > 1.0:
		return regente.rotulo()
	var de_la := atividades.rotulo()
	if de_la != "":
		return de_la
	var la := quem_no_patio()
	if la != "":
		return TextosDoMosteiro.BOTAO[la]
	var ha := no_santuario()
	return "" if ha.is_empty() else (TextosDoSantuario.CURTO[ha[0]] if ha.size() == 1 else TextosDoSantuario.VARIOS)


## Aldara, Rui ou o baú, com ele ao pé e sem luta. "" = ninguém.
func quem_no_patio() -> String:
	return mosteiro.perto(frade.position) if sem_luta > 1.0 and comecou and not em_paz else ""


func usar_aqui() -> bool:
	var d: Dictionary = _m["conquista"]["dobre"]
	var uso := uso_aqui()
	if uso != "" and uso == regente.rotulo():
		var g := regente.agora.gesto()
		_gesto = "evento"
		(frade as Frade).gesto(g["anim"], float(g["ritmo"]), float(g["efeito"]))
		return true
	if quem_no_patio() != "" and uso == TextosDoMosteiro.BOTAO[quem_no_patio()]:
		Eventos.patio_abriu.emit(quem_no_patio())
		return true
	if uso == TextosDoSantuario.VARIOS:
		Eventos.santuario_abriu.emit(no_santuario())
		return true
	if uso in TextosDoSantuario.CURTO.values() and atividades.rotulo() == "":
		return fazer_no_santuario(no_santuario()[0])
	match uso:
		"Dobre":
			_gesto = "dobre"
			(frade as Frade).gesto("summon", float(d["ritmo"]), float(regras["erguer"]["efeito_anim_s"]))
		"":
			return false
		_:
			var g := atividades.usar()
			if not g.is_empty():
				_gesto = "usar"
				(frade as Frade).gesto(g["anim"], float(g["ritmo"]), float(g["efeito"]))
	return true


func valer_uso() -> void:
	match _gesto:
		"dobre":
			var c := conquista_aqui()
			if c:
				c.comecar_dobre()
		"usar":
			atividades.valer()
		"evento":
			if regente.agora:
				regente.agora.valer()
		"viagem":
			_chegar(destino_da_viagem)
	_gesto = ""


func _lugar_feito(a: Atividade) -> void:
	Eventos.xp_ganha.emit(_dar_xp(float(Dados.tabela("locais")["uso"]["xp_do_lugar"])) if not a.ja_deu else 0, frade.position)
	var premio := despojos.dar(a.regra()["premio"], not a.ja_deu)
	if a.id not in usados:
		usados.append(a.id)
	if destino == a.id:
		destino = ""
	Eventos.lugar_usado.emit(a.local["nome"], premio)


# --- viagem ---

## Por que não dá para viajar agora ("" = dá).
func sem_viagem() -> String:
	if atividades.masmorra.andando():
		return "Dentro %s, não." % atividades.masmorra.dela()["de"]
	if atividades.ondas.andando():
		return "Durante as Ondas, não."
	for id: String in conquistas:
		if (conquistas[id] as Conquista).etapa == Conquista.Etapa.DOBRANDO:
			return "Durante o dobre, não."
	return "" if sem_luta >= float(_m["viagem"]["sem_combate_s"]) else "Espere 5 s sem luta."


func viajar(id: String) -> bool:
	if sem_viagem() != "" or mundo.destino_de_viagem(id) == Vector3.INF or frade.preso() or acabou():
		return false
	_gesto = "viagem"
	destino_da_viagem = id
	(frade as Frade).gesto("summon", float(_m["viagem"]["ritmo"]), float(_m["viagem"]["sai_anim_s"]))
	Eventos.escureceu.emit(float(_m["viagem"]["escurece_s"]), float(_m["viagem"]["sai_anim_s"]) / float(_m["viagem"]["ritmo"]))
	return true


func _chegar(id: String) -> void:
	if id == Ondas.ID:
		_comecar_ondas()
		return
	if id == Masmorra.ID:
		_entrar_na_masmorra()
		return
	levar_para(mundo.destino_de_viagem(id))
	ultimo_marco = MOSTEIRO if id == MOSTEIRO else "%s/0" % id
	Eventos.viajou.emit(id)


## Leva o Venâncio e o exército para um ponto. Quem ficou para trás volta a dormir.
func levar_para(onde: Vector3) -> void:
	despojos.recolher_o_chao()
	meu.apagar_o_chao()
	elites.limpar()
	horda.esquecer()
	for b in _todos_os_bandos():
		if b.fase in [Bando.Fase.DORMINDO, Bando.Fase.ACORDADO] and b.posto.distance_to(onde) > 24.0:
			b.dormir_de_novo()
	frade.position = terreno.limitar(onde, onde, 0.4)
	cortejo.recomecar(frade.position, frade.global_basis.z)
	cerca = atividades.cerca() if not em_paz else {}
	if meu.besta:
		meu.besta.position = terreno.limitar(frade.position, frade.position - frade.global_basis.z * 2.5, meu.besta.raio)
	for i in lacaios.size():
		lacaios[i].position = terreno.limitar(frade.position, cortejo.lugar(i), 0.3) if not dentro_da_cerca(frade.position) else na_borda(i)
	if blocos:
		blocos.preparar(frade.position)
		cores.saltar()  # a tela está escura: já clareia com o céu do sítio
	sem_luta = 99.0


func _todos_os_bandos() -> Array[Bando]:
	var saida: Array[Bando] = []
	for id: String in conquistas:
		saida.append_array((conquistas[id] as Conquista).todos())
	for e in encontros:
		saida.append(e["bando"])
	saida.append_array(regente.bandos())
	saida.append_array(atividades.bandos())
	if horda.do_mato:
		saida.append(horda.do_mato)
	return saida


# --- as Ondas ---

## Os postos do campo ao pé do adro não se metem enquanto dura a partida.
func _calado_pelas_ondas(b: Bando) -> bool:
	return atividades.ondas.andando() and b.posto.distance_to(atividades.ondas.centro) < float(atividades.ondas.regra()["sossego_m"])


## Por que não dá para jogar agora ("" = dá).
func sem_ondas() -> String:
	if not atividades.ondas.aberta():
		return "Vença as três fortalezas."
	if atividades.ondas.deve():
		return "Abra primeiro os baús."
	if regente.agora != null and regente.agora.dentro(atividades.ondas.centro):
		return "Espere o evento acabar."
	return sem_viagem()


## De onde estiver: já no adro começa logo; de longe, vai como quem viaja.
func jogar_ondas(degrau := 0) -> bool:
	if sem_ondas() != "" or em_paz or frade.preso() or acabou():
		return false
	atividades.ondas.pedir_degrau(degrau)
	if frade.position.distance_to(atividades.ondas.centro) <= atividades.ondas.raio:
		_comecar_ondas()
		return true
	_gesto = "viagem"
	destino_da_viagem = Ondas.ID
	(frade as Frade).gesto("summon", float(_m["viagem"]["ritmo"]), float(_m["viagem"]["sai_anim_s"]))
	Eventos.escureceu.emit(float(_m["viagem"]["escurece_s"]), float(_m["viagem"]["sai_anim_s"]) / float(_m["viagem"]["ritmo"]))
	return true


func _comecar_ondas() -> void:
	var o := atividades.ondas
	o.lacaios_ao_entrar = lacaios.size()
	o.elites_ao_entrar = lacaios.filter(func(l: Lacaio) -> bool: return l.elite).size()
	_ao_adro()
	o.comecar()


## No meio do adro, inteiro, e com o campo em volta a dormir.
func _ao_adro() -> void:
	var o := atividades.ondas
	atividades.largar()
	for c in corpos.duplicate():
		c.afundar(0.05)
	for e in encontros:
		var b: Bando = e["bando"]
		if b.posto.distance_to(o.centro) < float(o.regra()["sossego_m"]) and b.fase in [Bando.Fase.DORMINDO, Bando.Fase.ACORDADO]:
			b.dormir_de_novo()
	levar_para(o.centro)
	o.aparelho = horda.teto(false)
	var f := frade as Frade
	f.ficar_inteiro()
	Eventos.viajou.emit(Ondas.ID)


## Caiu nas Ondas: não perde experiência, a gente do vale não volta, e fica no adro com os baús.
func _voltar_das_ondas() -> void:
	atividades.ondas.acabar_partida("caiu")
	_limpar_a_luta()
	(frade as Frade).reviver()
	levar_para(atividades.ondas.centro)
	repor_o_exercito()
	Eventos.voltou.emit()


## Os lacaios com que entrou, nem mais nem menos dos que ele já tem de pé.
func repor_o_exercito(quantos := atividades.ondas.lacaios_ao_entrar, elites_dele := atividades.ondas.elites_ao_entrar) -> void:
	for i in range(lacaios.size(), mini(quantos, contas_maximas)):
		var de_elite := lacaios.filter(func(l: Lacaio) -> bool: return l.elite).size()
		nascer_do_marco(terreno.limitar(frade.position, cortejo.lugar(i), 0.3), de_elite < elites_dele)


## Abre um baú e entrega o que ele dá. O que pede escolha fica pendente, para a tela.
func abrir_bau_das_ondas(qual: String) -> bool:
	if not despojos.pendente.is_empty() or not atividades.ondas.pagar_o_bau(qual):
		return false
	despojos.bau_das_ondas(qual, atividades.ondas.regra()["baus"][qual], int(atividades.ondas.regra()["forca"]), atividades.ondas.degrau)
	return true


## Acabou com os baús: o que sobrou vira ouro, e só então a partida deixa de dever. Quem venceu, outra vez é no degrau a seguir.
func fechar_ondas(outra_vez := false) -> void:
	if not atividades.ondas.deve() or not despojos.pendente.is_empty():
		return
	atividades.ondas.pedir_degrau(atividades.ondas.degrau_a_seguir())
	heroi.ganhar_ouro(atividades.ondas.fechar_a_conta())
	heroi.mudou.emit()
	if outra_vez:
		_ao_adro()
		repor_o_exercito()
		atividades.ondas.comecar()


# --- as masmorras ---

## Por que não dá para entrar agora ("" = dá).
func sem_masmorra() -> String:
	var m := atividades.masmorra
	if not m.aberta():
		return "A partir do nível %d." % int(m.dela()["nivel"])
	if atividades.ondas.deve() or m.deve():
		return "Abra primeiro o baú."
	if regente.agora != null and regente.agora.dentro(m.frente()):
		return "Espere o evento acabar."
	if m.lugar_a_andar():
		return "Acabe primeiro o que começou ali."
	return sem_viagem()


## `qual` = "" joga a da boca mais perto.
func jogar_masmorra(qual := "") -> bool:
	if qual != "":
		atividades.masmorra.escolher(qual)
	if sem_masmorra() != "" or em_paz or frade.preso() or acabou():
		return false
	_masmorra_pedida = atividades.masmorra.qual
	_gesto = "viagem"
	destino_da_viagem = Masmorra.ID
	(frade as Frade).gesto("summon", float(_m["viagem"]["ritmo"]), float(_m["viagem"]["sai_anim_s"]))
	Eventos.escureceu.emit(float(_m["viagem"]["escurece_s"]), float(_m["viagem"]["sai_anim_s"]) / float(_m["viagem"]["ritmo"]))
	return true


## Lá dentro o vale não anda: nem eventos, nem mato, nem cidades. Só a sala, o exército e a luta.
func _passo_na_masmorra(delta: float) -> void:
	_sair_s -= delta
	if _saindo and _sair_s <= 0.0:
		_sair_da_masmorra()
		return
	horda.passo(frade, delta, sem_luta, atividades.masmorra.bandos, false)
	cortejo.andar(frade.position)
	atividades.passo(delta, sem_luta)
	if not atividades.masmorra.andando():  # venceu, e já respirou
		_ao_vale()
		return
	passo_da_luta(delta)
	_passo_do_fio(delta)
	if Engine.get_physics_frames() % 6 == 0:
		no_chao_frio = false
		_na_estrada = 1.0
		if _uso != "":
			_uso = ""
			Eventos.uso_mudou.emit("")


func _entrar_na_masmorra() -> void:
	var m := atividades.masmorra
	if _masmorra_pedida != "":  # durante o gesto, a da boca ao pé dele podia ser outra
		m.escolher(_masmorra_pedida)
		_masmorra_pedida = ""
	atividades.largar()
	_calar_o_vale()
	var g := m.cavar()
	_mudar_de_terreno(g)
	(frade as Frade).ficar_inteiro()
	levar_para(g.salas[int(m.partida()["sala"])]["entra"])
	frade.olhar_para(frade.position + Vector3.FORWARD)
	m.comecar_em(g)
	m.contar_o_exercito()
	Eventos.viajou.emit(Masmorra.ID)


## Ninguém do vale fica em cena, nem corpos no chão dele. Quem já caiu continua caído.
func _calar_o_vale() -> void:
	for c in corpos.duplicate():
		c.afundar(0.05)
	for b in _todos_os_bandos():
		if b.fase in [Bando.Fase.DORMINDO, Bando.Fase.ACORDADO]:
			b.dormir_de_novo()


## Pedida na pausa. Escurece primeiro: troca-se de chão com a tela preta.
func sair_da_masmorra() -> void:
	if not atividades.masmorra.andando() or _saindo or acabou():
		return
	_saindo = true
	_sair_s = float(atividades.masmorra.regra()["escurece_s"])
	Eventos.escureceu.emit(_sair_s, 0.0)


func _sair_da_masmorra() -> void:
	atividades.masmorra.largar()
	_ao_vale()
	Eventos.masmorra_acabou.emit("saiu")


## Do chão da galeria para a boca dela, no vale, que ficou como estava. O que ele deixou caído lá dentro vai para o baú.
func _ao_vale() -> void:
	_saindo = false
	for c in corpos.duplicate():
		c.afundar(0.05)
	for c in camponeses.duplicate():  # quem fugia
		c.queue_free()
	camponeses.clear()
	vez = Vez.new()
	despojos.recolher_tudo_a_leste(regiao.tamanho.x + Regiao.FRANJA)
	_mudar_de_terreno(regiao)
	levar_para(atividades.masmorra.frente())
	Eventos.viajou.emit(Masmorra.ID)


## O único sítio onde o chão debaixo de todos muda. `regiao` continua a ser o vale: dele são as cidades, os lugares e o save.
func _mudar_de_terreno(para: Regiao) -> void:
	terreno = para.terreno
	cortejo.terreno = para.terreno
	frade.terreno = terreno
	for l in lacaios:
		l.terreno = terreno
	for filho in get_children():  # os que ainda se erguem, e a Besta
		if filho is Lutador and not filho is Campones:
			(filho as Lutador).terreno = terreno
	var mancha := corrupcao if para == regiao else Corrupcao.new(para)
	if blocos:
		blocos.mudar_de_regiao(para, mancha)
		luz_do_lugar.mudar_de_regiao(para, mancha)
	Eventos.terreno_mudou.emit(para)


## Comuns ensinam metade e não largam nada; elite e chefe pagam como em todo o lado. Cada um uma vez, mesmo que ele repita a sala.
func _queda_na_masmorra(c: Campones) -> void:
	var m := atividades.masmorra
	if m.paga(c):
		if c.de_elite():
			despojos.queda(c)
		else:
			despojos.pagar_so_xp(c)
	m.queda(c)


## Caiu lá dentro: à porta da sala, inteiro, com os que trazia ao entrar nela. Não perde nada, e não conta para a dificuldade.
func _voltar_a_sala() -> void:
	var m := atividades.masmorra
	m.caiu()
	_limpar_a_luta()
	(frade as Frade).reviver()
	levar_para(m.entra())
	frade.olhar_para(frade.position + Vector3.FORWARD)
	repor_o_exercito(m.lacaios_ao_entrar, m.elites_ao_entrar)
	m.preparar_sala()
	Eventos.voltou.emit()
	if m.oferece():
		m.partida()["ofereceu"] = true
		Eventos.masmorra_oferece.emit()


# --- morte ---

## Tomada a primeira cidade, vara, garça e fornada vêm mais duros. Sempre: cair ou não cair não muda ninguém.
func dureza_dos_especiais() -> float:
	var a: Dictionary = Dados.tabela("defesas")["aperto"]["especiais"]
	return float(a["vezes"]) if mundo != null and mundo.conquistas() >= int(a["desde_n"]) else 1.0


func _morreu() -> void:
	estado = Estado.PERDENDO
	_fim = 0.0
	mortes += 1
	for l in lacaios.duplicate():
		l.morrer()
	for c: Campones in camponeses:
		c.parar()
	Eventos.perdeu.emit((frade as Frade).ultimo_agressor)
	Eventos.escureceu.emit(0.5, 0.9)


func _passo_da_morte(delta: float) -> void:
	_fim += delta
	if _fim >= 1.5:
		_voltar()


func _limpar_a_luta() -> void:
	for c in corpos.duplicate():
		c.afundar(0.05)
	for l in lacaios.duplicate():
		perder_lacaio(l)
		l.queue_free()
	for filho in get_children():
		if filho is Lacaio:
			filho.queue_free()
	perigo = {}
	for c in camponeses.duplicate():  # quem fugia
		c.queue_free()
	camponeses.clear()
	vez = Vez.new()
	ordem["resta"] = 0.0
	estado = Estado.JOGANDO


func _voltar() -> void:
	if atividades.masmorra.andando():
		_voltar_a_sala()
		return
	if atividades.ondas.andando():
		_voltar_das_ondas()
		return
	heroi.perder_xp_da_morte()
	var oferta := _contar_queda()
	for id: String in conquistas:
		(conquistas[id] as Conquista).repovoar()
	for e in encontros:
		if (e["bando"] as Bando).fase != Bando.Fase.VENCIDO:
			(e["bando"] as Bando).repovoar()
	if _primeiro and _primeiro.fase != Bando.Fase.VENCIDO:
		_primeiro.repovoar()
	regente.ele_morreu()
	atividades.largar()
	_limpar_a_luta()
	(frade as Frade).reviver()
	levar_para(lugar_do_marco(ultimo_marco))
	_apos_morte = comecou
	Eventos.voltou.emit()
	if oferta != "":
		Eventos.dificuldade_oferecida.emit(oferta, _nome_do_lugar(_caiu_em))


# --- dificuldade ---

## Vale já para quem ainda não está lutando, e para todos os que vierem. A meio de um chefe, espera a luta acabar. O Tormento que os
## degraus dele ainda não abriram não se liga por lado nenhum.
func trocar_dificuldade(id: String) -> void:
	if not Dificuldade.aberta(id, heroi.degrau_aberto()):
		return
	dificuldade_pedida = id if (em_luta_de_chefe() or atividades.masmorra.andando()) and id != dificuldade else ""
	if dificuldade_pedida != "" or id == dificuldade:
		return
	dificuldade = id
	quedas_em.clear()
	ofertas.clear()
	for c: Campones in camponeses:
		if not c.acordado():
			c.medir()
	_refazer_encontros()  # quem ainda não foi visto passa a ter o tamanho desta
	(frade as Frade).contar_pocoes()


func em_luta_de_chefe() -> bool:
	return camponeses.any(func(c: Campones) -> bool: return c.ficha.get("chefe", false) and c.na_luta()) \
		or conquistas.values().any(func(c: Conquista) -> bool: return c.etapa == Conquista.Etapa.CHEFE and c.chefes != null and c.chefes.fase == Bando.Fase.ACORDADO)


## Conta a queda neste lugar. À segunda no mesmo, devolve a dificuldade mais leve que vale a pena oferecer ("" = nada): uma vez por lugar.
func _contar_queda() -> String:
	var c := conquista_em_luta()
	var a := atividades.aqui()
	_caiu_em = c.planta.id if c else (a.id if a else "")
	if _caiu_em == "":
		return ""
	quedas_em[_caiu_em] = int(quedas_em.get(_caiu_em, 0)) + 1
	var leve := Dificuldade.mais_leve(dificuldade)
	if leve == "" or _caiu_em in ofertas or quedas_em[_caiu_em] < int(Dados.tabela("dificuldade")["oferece_com_quedas"]):
		return ""
	ofertas.append(_caiu_em)
	return leve


func _nome_do_lugar(id: String) -> String:
	var l := regiao.lugar(id)
	if l:
		return l.nome
	for a in atividades.todas:
		if a.id == id:
			return a.local["nome"]
	return ""


# --- guardar ---

func pode_guardar() -> bool:
	return sem_luta > 2.0 and not acabou()


func to_dict() -> Dictionary:
	var tapados: Array[Dictionary] = []  # os lacaios de quem a Besta tomou o lugar também são dele
	if meu.besta:
		tapados.assign(meu.besta.guardados)
	var c := {}
	for id: String in conquistas:
		c[id] = (conquistas[id] as Conquista).to_dict()
	var dele := heroi.to_dict()
	for item: Dictionary in despojos.a_salvar():  # se o jogo fechar agora, o que está no chão espera por ele no baú
		(dele["bau"] as Array).append(item.duplicate(true))
	dele["recarga_da_ultimate"] = snappedf((frade as Frade).ultimate_a_salvar(), 0.1)
	return {"semente": regiao.semente, "heroi": dele, "foram_ao_bau": despojos.a_salvar().size(), "mundo": mundo.to_dict(), "conquistas": c, "marco": ultimo_marco, "destino": destino,
		"tempo": tempo, "mortes": mortes, "dificuldade": dificuldade_pedida if dificuldade_pedida != "" else dificuldade, "quedas_em": quedas_em.duplicate(), "ofertas": ofertas.duplicate(), "usados": usados.duplicate(), "lugares": atividades.to_dict(), "gume": [gume_pct, snappedf(gume_s, 0.1)], "escudo": roundi((frade as Frade).escudo),
		"elites": lacaios.filter(func(l: Lacaio) -> bool: return l.elite and not l.emprestado).size() + tapados.filter(func(g: Dictionary) -> bool: return g["elite"] and not g["emprestado"]).size(), "comecou": comecou, "quedas": quedas,
		"lacaios": lacaios.size() + tapados.size(), "emprestados": lacaios.filter(func(l: Lacaio) -> bool: return l.emprestado).size() + tapados.filter(func(g: Dictionary) -> bool: return g["emprestado"]).size(), "noticias": noticias.to_dict(), "pendente": despojos.pendente.duplicate(true)}.merged(regente.to_dict()).merged(mosteiro.to_dict())


func _repor(d: Dictionary) -> void:
	heroi.from_dict(d["heroi"])
	mundo.from_dict(d["mundo"])
	ultimo_marco = d.get("marco", MOSTEIRO)
	var p := ultimo_marco.split("/")
	if ultimo_marco != MOSTEIRO and (regiao.lugar(p[0]) == null or p.size() < 2 or int(p[1]) >= regiao.lugar(p[0]).quarteiroes.size()):
		ultimo_marco = MOSTEIRO
	destino = d.get("destino", "")
	tempo = float(d.get("tempo", 0.0))
	mortes = int(d.get("mortes", 0))
	dificuldade = Dificuldade.que_vale(d.get("dificuldade"), heroi.degrau_aberto())  # save de antes: Normal; Tormento por abrir: Difícil
	quedas_em = d.get("quedas_em", {})
	ofertas = d.get("ofertas", [])
	usados = d.get("usados", [])
	atividades.from_dict(d.get("lugares", {}), usados)
	for a in atividades.todas:
		if a is AtividadeAnta and (a as AtividadeAnta).aberta:
			terreno.abrir((a as AtividadeAnta).porta())
	var gume: Array = d.get("gume", [0.0, 0.0])
	gume_pct = float(gume[0])
	gume_s = float(gume[1])
	heroi.fio_pct = 0.0 if _fio_nos_ajudantes() else gume_pct
	_escudo_salvo = int(d.get("escudo", 0))
	_ultimate_salva = clampf(float((d["heroi"] as Dictionary).get("recarga_da_ultimate", 0.0)), 0.0, float(heroi.habilidades()[heroi.ultimate() if heroi.ultimate() != "" else heroi.da_classe()["ultimate"]["habilidade"]]["recarga_s"]))
	comecou = d.get("comecou", false)
	quedas = int(d.get("quedas", 0))
	_exercito_salvo = clampi(int(d.get("lacaios", 0)), 0, heroi.contas())
	_emprestados_salvos = clampi(int(d.get("emprestados", 0)), 0, _exercito_salvo)
	_elites_salvos = clampi(int(d.get("elites", 0)), 0, _exercito_salvo - _emprestados_salvos)
	noticias.from_dict(d.get("noticias", {}))
	despojos.pendente = d.get("pendente", {})
	despojos.ensinar_a_quem_ja_passou()
	if int(d.get("foram_ao_bau", 0)) > 0:
		despojos.contar_no_bau(int(d["foram_ao_bau"]))
	regente.from_dict({"evento": d.get("evento", {}), "rasto": d.get("rasto", {}), "saco": d.get("saco", {})})
	for l in regiao.lugares:
		var c := _nova_conquista(l)
		c.from_dict(d.get("conquistas", {}).get(l.id, {}))
		if mundo.tomado(l.id):
			_abrir_tudo(c)
	if destino == EventoDoMapa.ID and regente.agora == null:
		destino = ""
