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
var cortejo: Cortejo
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
## Lugares do campo que já deram o prêmio.
var usados: Array = []
var atividades: Atividades
var tributos: Dictionary = {}
var gume_pct := 0.0
var gume_s := 0.0
## Já ergueu o primeiro lacaio? O começo ensina até aqui.
var comecou := false
var no_chao_frio := false
var _na_estrada := 1.0
var _nasce := 0.0
var _apos_morte := false
var destino_da_viagem := ""
var _gesto := ""
var _brasa_salva := 0
var _fim := 0.0
var _uso := ""
var _resposta_da_lenha := 0.0
var _primeiro: Bando
var _exercito_salvo := 0
## Quantos dos salvos eram emprestados do ossário.
var _emprestados_salvos := 0
var _elites_salvos := 0
var noticias: Noticias
var coluna: Coluna
var sinais: SinaisDaDefesa
var luzes: SinaisDosLugares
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
	atividades = Atividades.new(self, mundo)
	atividades.feita.connect(_lugar_feito)
	for l in regiao.locais.lista:
		for t: Dictionary in l["passagens"]:
			terreno.fechar(t["id"])
	noticias = Noticias.new(conquistas, mundo)
	coluna = Coluna.new(self, regiao, mundo, conquistas)
	coluna.acabou.connect(_coluna_acabou)
	if not salvo.is_empty():
		_repor(salvo)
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
		var pendao := Estandarte.new()
		pendao.coluna = coluna
		add_child(pendao)
		ritmo = RitmoDeAnimacao.new()
		add_child(ritmo)
	var onde := lugar_do_marco(ultimo_marco) if comecou else Regiao.em3(regiao.inicio)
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
		blocos.preparar(onde)
	Eventos.partida_comecou.emit(frade.vida, frade.vida_maxima)
	aplicar_heroi()
	(frade as Frade).aquecer(_brasa_salva, _brasa_salva)
	for i in maxi(com_lacaios, _exercito_salvo):
		nascer_do_marco(cortejo.lugar(i), i < _elites_salvos, i >= maxi(com_lacaios, _exercito_salvo) - _emprestados_salvos)
	if not em_paz:
		_povoar()
		_por_a_coluna_a_vista()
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


func _novo_encontro(e: Dictionary) -> Bando:
	var d: Dictionary = e["dados"]
	var n := mundo.conquistas()
	var aperto := Defesa.aperto("campo")
	var b := Bando.novo(self, d["id"], d["c"], n + int(Defesa.por_n(aperto["forca_mais_por_n"], n)))
	var membros: Array = d["membros"]
	var tipos := Bando.compor(sorte, membros.size(), b.forca, e["tipo"].get("capataz", false), e["tipo"].get("so_tipos", []), quer_especiais())
	for i in membros.size():
		b.por(tipos[i], membros[i]["c"])
	# a ronda não anda só: os de trás ouvem a luta e chegam enquanto ela dura
	for t in Bando.compor(sorte, int(Defesa.por_n(aperto["chegam_depois_por_n"], n)), b.forca, false, e["tipo"].get("so_tipos", []), quer_especiais()):
		b.por(t, d["c"], true)
	b.entram_com = int(aperto["entram_com"])
	b.rota = d["rota"]
	b.acorda_a = float(_m["encontros"]["acorda_a_m"])
	b.vencido.connect(_encontro_vencido)
	return b


# --- o passo ---

func _physics_process(delta: float) -> void:
	if estado == Estado.PERDENDO:
		_passo_da_morte(delta)
		return
	if not frade.vivo():
		_morreu()
		return
	tempo += delta
	_resposta_da_lenha -= delta
	var c := Vector2(frade.position.x, frade.position.z)
	if camponeses.any(func(q: Campones) -> bool: return q.na_luta() and q.distancia(frade) < 16.0):
		sem_luta = 0.0
	else:
		sem_luta += delta
	cortejo.andar(frade.position)
	mundo.andar(frade.position)
	corrupcao.passo(delta)
	for id: String in conquistas:
		(conquistas[id] as Conquista).passo(delta, sem_luta)
	for e in encontros:
		_passo_do_encontro(e, delta)
	_passo_da_coluna(delta)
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
	_tributar(delta)
	if gume_s > 0.0:
		gume_s -= delta
		if gume_s <= 0.0:
			gume_pct = 0.0
			_vestir_lacaios()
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

func custo_de_erguer() -> int:
	if no_chao_frio:
		return 0
	return roundi(super() * (1.0 - float(_m["corrupcao"]["mundo"]["erguer_custo_perde_no_maximo"]) * mundo.corrupcao_do_mundo()))


func calor_de(corpo: Corpo, para: Lutador = null) -> int:
	var v := corpo.calor * comando_de(para).heroi.vezes("calor_colhido_pct") * (1.0 - float(_m["corrupcao"]["mundo"]["calor_colhido_perde_no_maximo"]) * mundo.corrupcao_do_mundo())
	return maxi(roundi(v * (float(_m["corrupcao"]["chao_frio"]["colher_vezes"]) if no_chao_frio else 1.0)), 1)


func queda_na_vila(c: Lutador) -> void:
	super(c)
	despojos.queda(c as Campones)


func chamar_reforco(quem: Lutador) -> void:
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


## Um lacaio de graça, saído da terra. Do ossário é emprestado; do tributo é dele.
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


func _observar() -> void:
	if blocos:
		blocos.observados = [frade] as Array[Node3D]
		for l in lacaios:
			blocos.observados.append(l)


func aplicar_heroi() -> void:
	(frade as Frade).aplicar_heroi()
	var f := frade as Frade
	f.habilidades = heroi.abertas()
	f.graus = heroi.graus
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
	_vestir_lacaios()


func bencao_do_lacaio() -> float:
	return gume_pct


func _subiu(n: int) -> void:
	(frade as Frade).mudar_calor(roundi(frade.vida_maxima * float(_rpg["nivel"]["ao_subir_cura_pct"]) / 100.0))
	Eventos.nivel_subiu.emit(n)


# --- marcos, ossário e tributo ---

func lugar_do_marco(id: String) -> Vector3:
	if id == MOSTEIRO:
		return Regiao.em3(regiao.inicio)
	var p := id.split("/")
	return Regiao.em3(regiao.lugar(p[0]).quarteiroes[int(p[1])]["bau"])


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
	if frade.vida < frade.vida_maxima and Engine.get_physics_frames() % 15 == 0:
		(frade as Frade).mudar_calor(ceili(float(o["calor_por_s"]) / 4.0))
	var completo := lacaios.size() >= mini(int(o["completa_ate"]), contas_maximas)
	if completo:
		_apos_morte = false
		_nasce = 0.0
	else:
		_nasce += delta
		if _nasce >= float(o["apos_morte_um_a_cada_s" if _apos_morte else "um_a_cada_s"]):
			_nasce = 0.0
			nascer_do_marco(terreno.limitar(frade.position, cortejo.lugar(lacaios.size()), 0.3), false, true)
	_recolher_tributo(m)


func _tributar(delta: float) -> void:
	var t: Dictionary = _m["conquista"]["escolha"]["tributo"]
	for id: String in tributos:
		if coluna.ocupa(id):
			continue
		var g: Dictionary = tributos[id]
		for par: Array in [["lacaios", "lacaio_a_cada_s", "lacaios_guardados"], ["itens", "item_a_cada_s", "itens_guardados"]]:
			if int(g[par[0]]) < int(t[par[2]]):
				g[par[0] + "_t"] = float(g[par[0] + "_t"]) + delta
				if g[par[0] + "_t"] >= float(t[par[1]]):
					g[par[0] + "_t"] = 0.0
					g[par[0]] = int(g[par[0]]) + 1


func _recolher_tributo(marco: String) -> void:
	var g: Dictionary = tributos.get(marco.get_slice("/", 0), {})
	if g.is_empty():
		return
	while int(g["lacaios"]) > 0 and contas() < contas_maximas:
		g["lacaios"] = int(g["lacaios"]) - 1
		nascer_do_marco(terreno.limitar(frade.position, cortejo.lugar(lacaios.size()), 0.3))
	while int(g["itens"]) > 0:
		g["itens"] = int(g["itens"]) - 1
		despojos.largar(Itens.sortear(sorte, despojos.nivel()), frade.position)


# --- encontros do campo ---

func _passo_do_encontro(e: Dictionary, delta: float) -> void:
	var b: Bando = e["bando"]
	b.passo(delta, sem_luta)
	if e["volta"] > 0.0:
		e["volta"] -= delta
		if e["volta"] <= 0.0:
			if frade.position.distance_to(b.posto) < float(_m["encontros"]["volta_longe_m"]) or mundo.vale_inteiro():
				e["volta"] = 5.0
			else:
				e["bando"] = _novo_encontro(e)


func _encontro_vencido(b: Bando) -> void:
	for e in encontros:
		if e["bando"] == b:
			e["volta"] = float(_m["encontros"]["volta_s"])
			if e["tipo"]["bau"]:
				despojos.bau("bau_de_campo", b.posto)
	Eventos.grupo_vencido.emit(b.id)
	_contar_noticia(b.id, b.posto)


# --- a coluna na estrada ---

func _passo_da_coluna(delta: float) -> void:
	if em_paz:
		return
	var calmo := sem_luta > 3.0 and despojos.pendente.is_empty() and not conquistas.values().any(func(c: Conquista) -> bool:
		return c.etapa == Conquista.Etapa.DOBRANDO or c.etapa == Conquista.Etapa.CHEFE and c.em_luta())
	if coluna.falta_lugar() > 0:  # quem dorme longe dali volta para casa: a coluna entra inteira
		for b in _todos_os_bandos():
			if b != coluna.bando and b.fase == Bando.Fase.DORMINDO and b.posto.distance_to(frade.position) > 9.0:
				b.dormir_de_novo()
	coluna.passo(delta, sem_luta, calmo)


func _coluna_acabou(como: String, onde: Vector3) -> void:
	if destino == Coluna.ID:
		destino = ""
	if como == "caiu":
		var r: Dictionary = Dados.tabela("defesas")["coluna"]
		for i in int(r["itens"]):
			despojos.largar(Itens.sortear(sorte, despojos.nivel(), r["raridade_minima"]), onde)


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


func estouro_pegou(quem: Array[Lutador]) -> void:
	var c := conquista_em_luta()
	if c:
		c.defesa.estouro(quem)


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


func ferir_tranqueira(id: String, quanto: int) -> void:
	atividades.ferir(id, quanto)
	for l: String in conquistas:
		(conquistas[l] as Conquista).ferir_tranqueira(id, quanto)


func golpe_no_vazio(onde: Vector3) -> void:
	if _resposta_da_lenha <= 0.0 and not tranqueira_perto(onde, 1.8).is_empty():
		_resposta_da_lenha = 3.0
		Eventos.tranqueira_resistiu.emit(onde)


func _abrir_tranqueira(id: String) -> void:
	Eventos.tranqueira_abriu.emit(id)
	abrir_passagem(id)


func abrir_passagem(id: String) -> void:
	if blocos:
		blocos.abrir_tranqueira(id)
	terreno.abrir(id)


func _quarteirao_caiu(c: Conquista, qual: int) -> void:
	ultimo_marco = "%s/%d" % [c.planta.id, qual]
	(frade as Frade).mudar_calor(roundi(frade.vida_maxima * float(_m["conquista"]["quarteirao"]["devolve_calor_pct"]) / 100.0))
	despojos.bau("bau_de_quarteirao", Regiao.em3(c.planta.quarteiroes[qual]["bau"]))
	Eventos.quarteirao_caiu.emit(c.planta.id, qual)


func _tomar(c: Conquista) -> void:
	var id := c.planta.id
	var x: Dictionary = _m["conquista"]["xp_por_conquista"]
	heroi.ganhar_xp(float(c.planta.regra["peso_corrupcao"]) * float(x["valor"]) * (1.0 + float(_m["dificuldade"]["xp_por_forca"]) * c.forca))
	despojos.premiar(id, mundo.conquistas())
	mundo.habito = Habito.de(c.golpes)
	mundo.tomar(id)
	if coluna.origem == id:
		coluna.debandar(float(_m["conquista"]["sobreviventes_fogem_s"]))
	tributos[id] = {"lacaios": 0, "lacaios_t": 0.0, "itens": 0, "itens_t": 0.0}
	heroi.ganhar_conta_de(id)
	heroi.mudou.emit()
	ultimo_marco = "%s/0" % id
	if destino == id:
		destino = ""
	_o_mundo_mudou()
	Eventos.lugar_caiu.emit(id)


func _o_mundo_mudou() -> void:
	for id: String in conquistas:
		(conquistas[id] as Conquista).refazer()
	_refazer_encontros()
	_mostrar_sinais()


## Tributo ou arrancar os nomes; uma vez por lugar.
func decidir(arrancar: bool) -> void:
	var id: String = despojos.pendente.get("lugar", "")
	if id == "" or despojos.pendente.has("itens"):
		return
	despojos.pendente = {}
	if arrancar:
		var r: Dictionary = _m["conquista"]["escolha"]["arrancar_nomes"]
		mundo.escolha[id] = "arrancar"
		mundo.arrancados += int(r["arrancados"])
		tributos.erase(id)
		heroi.calor_fixo += int(r["calor_maximo"])
		heroi.pontos += int(r["pontos"])
		heroi.mudou.emit()
		_o_mundo_mudou()
	if mundo.vale_inteiro():
		Eventos.vale_tomado.emit()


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
	var aqui := conquista_aqui()
	if aqui and aqui.defesa is DefesaDoCasal and is_instance_valid((aqui.defesa as DefesaDoCasal).mensageira):
		return (aqui.defesa as DefesaDoCasal).mensageira.position  # quem corre é o que importa agora
	# sem destino marcado e fora de uma cidade por tomar, o que importa agora é quem marcha atrás dele
	if destino == "" and coluna.marcha() and (aqui == null or aqui.etapa == Conquista.Etapa.TOMADA):
		return onde_fica(Coluna.ID)
	var id := destino if destino != "" else mais_facil()
	if id == "":
		return Vector3.INF
	if not conquistas.has(id) or mundo.tomado(id):
		return onde_fica(id)
	return falta_em(id)


func onde_fica(id: String) -> Vector3:
	if id == Coluna.ID:
		return coluna.encontro(frade.position) if coluna.ativa() else Vector3.INF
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
	var c := conquista_aqui()
	if c and c.pode_dobrar(frade.position) and sem_luta > 1.0:
		return "Dobre"
	return atividades.rotulo() if comecou and not em_paz else ""


func usar_aqui() -> bool:
	var d: Dictionary = _m["conquista"]["dobre"]
	match uso_aqui():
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
		"viagem":
			_chegar(destino_da_viagem)
	_gesto = ""


func _lugar_feito(a: Atividade) -> void:
	Eventos.xp_ganha.emit(heroi.ganhar_xp(float(Dados.tabela("locais")["uso"]["xp_do_lugar"])) if not a.ja_deu else 0, frade.position)
	var premio := despojos.dar(a.regra()["premio"], not a.ja_deu)
	if a.id not in usados:
		usados.append(a.id)
	Eventos.lugar_usado.emit(a.local["nome"], premio)


# --- viagem ---

## Por que não dá para viajar agora ("" = dá).
func sem_viagem() -> String:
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
	levar_para(mundo.destino_de_viagem(id))
	ultimo_marco = MOSTEIRO if id == MOSTEIRO else "%s/0" % id
	Eventos.viajou.emit(id)


## Leva o Venâncio e o exército para um ponto. Quem ficou para trás volta a dormir.
func levar_para(onde: Vector3) -> void:
	for b in _todos_os_bandos():
		if b.fase in [Bando.Fase.DORMINDO, Bando.Fase.ACORDADO] and b.posto.distance_to(onde) > 24.0:
			b.dormir_de_novo()
	frade.position = terreno.limitar(onde, onde, 0.4)
	cortejo.recomecar(frade.position, frade.global_basis.z)
	cerca = atividades.cerca() if not em_paz else {}
	for i in lacaios.size():
		lacaios[i].position = terreno.limitar(frade.position, cortejo.lugar(i), 0.3) if not dentro_da_cerca(frade.position) else na_borda(i)
	if blocos:
		blocos.preparar(frade.position)
	sem_luta = 99.0
	_por_a_coluna_a_vista()


## Já está ali quando a tela clareia (viagem, morte, jogo aberto): não sai do nada em cima dele.
func _por_a_coluna_a_vista() -> void:
	if coluna.ativa() and coluna.bando.fase == Bando.Fase.LONGE and coluna.bando.posto.distance_to(frade.position) < float(_m["conquista"]["bando"]["monta_a"]) \
			and camponeses.size() + coluna.restam() <= int(regras["limites"]["inimigos_vivos"]):
		coluna.bando.montar()


func _todos_os_bandos() -> Array[Bando]:
	var saida: Array[Bando] = []
	for id: String in conquistas:
		saida.append_array((conquistas[id] as Conquista).todos())
	for e in encontros:
		saida.append(e["bando"])
	if coluna.ativa():
		saida.append(coluna.bando)
	saida.append_array(atividades.bandos())
	return saida


# --- morte ---

## Quem já caiu algumas vezes no vale encontra a gente de antes, na estrada e nas cidades.
func quer_especiais() -> bool:
	return mortes < int(Dados.tabela("defesas")["folga"]["sem_especiais_no_vale_com"])


## O contrário da folga: quem toma cidade sem cair nenhuma vez os encontra mais duros. A primeira morte desfaz.
func dureza_dos_especiais() -> float:
	var a: Dictionary = Dados.tabela("defesas")["aperto"]["sem_cair"]
	return float(a["especiais_vezes"]) if mortes == 0 and mundo != null and mundo.conquistas() >= int(a["desde_n"]) else 1.0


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


func _voltar() -> void:
	heroi.perder_xp_da_morte()
	for c in corpos.duplicate():
		c.afundar(0.05)
	for l in lacaios.duplicate():
		perder_lacaio(l)
		l.queue_free()
	for filho in get_children():
		if filho is Lacaio:
			filho.queue_free()
	var foram := _venceram_dele()
	for id: String in conquistas:
		(conquistas[id] as Conquista).repovoar()
	for e in encontros:
		if (e["bando"] as Bando).fase == Bando.Fase.ACORDADO:
			(e["bando"] as Bando).relaxar(99)  # os de trás já não vêm
		if (e["bando"] as Bando).fase != Bando.Fase.VENCIDO:
			(e["bando"] as Bando).repovoar()
	if _primeiro and _primeiro.fase != Bando.Fase.VENCIDO:
		_primeiro.repovoar()
	coluna.largar_a_luta()
	atividades.largar()
	perigo = {}
	for c in camponeses.duplicate():  # quem fugia
		c.queue_free()
	camponeses.clear()
	vez = Vez.new()
	ordem["resta"] = 0.0
	estado = Estado.JOGANDO
	(frade as Frade).reviver()
	levar_para(lugar_do_marco(ultimo_marco))
	_apos_morte = comecou
	Eventos.voltou.emit()
	if foram > 0:
		Eventos.noticia.emit("Acharam que você acabou: %d %s para casa" % [foram, "foram" if foram > 1 else "foi"])


## Quantos se dão por vencedores e vão para casa no quarteirão em que ele caiu.
func _venceram_dele() -> int:
	var c := conquista_em_luta()
	return c.venceram(c.planta.quarteirao_em(Vector2(frade.position.x, frade.position.z))) if c else 0


# --- guardar ---

func pode_guardar() -> bool:
	return sem_luta > 2.0 and not acabou()


func to_dict() -> Dictionary:
	var c := {}
	for id: String in conquistas:
		c[id] = (conquistas[id] as Conquista).to_dict()
	return {"semente": regiao.semente, "heroi": heroi.to_dict(), "mundo": mundo.to_dict(), "conquistas": c, "marco": ultimo_marco, "destino": destino,
		"tempo": tempo, "mortes": mortes, "usados": usados.duplicate(), "lugares": atividades.to_dict(), "gume": [gume_pct, snappedf(gume_s, 0.1)], "brasa": (frade as Frade).brasa(),
		"elites": lacaios.filter(func(l: Lacaio) -> bool: return l.elite and not l.emprestado).size(), "tributos": tributos.duplicate(true), "comecou": comecou, "quedas": quedas,
		"lacaios": lacaios.size(), "emprestados": lacaios.filter(func(l: Lacaio) -> bool: return l.emprestado).size(), "noticias": noticias.to_dict(), "coluna": coluna.to_dict(), "pendente": despojos.pendente.duplicate(true)}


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
	usados = d.get("usados", [])
	atividades.from_dict(d.get("lugares", {}), usados)
	for a in atividades.todas:
		if a is AtividadeAnta and (a as AtividadeAnta).aberta:
			terreno.abrir((a as AtividadeAnta).porta())
	var gume: Array = d.get("gume", [0.0, 0.0])
	gume_pct = float(gume[0])
	gume_s = float(gume[1])
	_brasa_salva = int(d.get("brasa", 0))
	tributos = d.get("tributos", {})
	comecou = d.get("comecou", false)
	quedas = int(d.get("quedas", 0))
	_exercito_salvo = clampi(int(d.get("lacaios", 0)), 0, heroi.contas())
	_emprestados_salvos = clampi(int(d.get("emprestados", 0)), 0, _exercito_salvo)
	_elites_salvos = clampi(int(d.get("elites", 0)), 0, _exercito_salvo - _emprestados_salvos)
	noticias.from_dict(d.get("noticias", {}))
	despojos.pendente = d.get("pendente", {})
	for l in regiao.lugares:
		_nova_conquista(l).from_dict(d.get("conquistas", {}).get(l.id, {}))
	coluna.from_dict(d.get("coluna", {}))
	if destino == Coluna.ID and not coluna.ativa():
		destino = ""
