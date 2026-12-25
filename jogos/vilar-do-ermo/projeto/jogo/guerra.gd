class_name Guerra
extends RefCounted
## A vila que não se rende (resistencia.md): quantos são, quando tramam, contra que cidade vão e o que lhe acontece.
## Só o tempo jogado conta. Não há sorte no desfecho: a conta do mapa é a que decide.
## Quem anda na estrada é a `Coluna`, quem se junta no campo é o `FogoDeReuniao`; o que ele ganha ou perde é com a `Jornada`.

## A cidade voltou a ser deles: já saiu do mundo dele quando isto toca.
signal perdeu(cidade: String)
## `que`: "fogo", "marcha", "praca" ou "ultima". O prêmio cai em `onde`.
signal premiou(que: String, onde: Vector3)

enum Fase { QUIETA, JUNTAM, ARMAM, MARCHAM, TOMAM, TREGUA }

## O que aconteceu à gente desta guerra. Somado ao que resta, dá sempre os que entraram: é o cartão do fim.
const FINS: Array[String] = ["estrada", "fogo", "praca", "casa"]

var luta: Luta
var regiao: Regiao
var mundo: EstadoDoMundo
var conquistas: Dictionary
var coluna: Coluna
var fogo: FogoDeReuniao
## Um recado grande de cada vez: a trama e a leva pedem a vez a ele, e os eventos também.
var recado := VezDoRecado.new()

# quantos e como
## Quem está no mato, contando os que tramam agora.
var gente := 0
var ferro := 0
var conta := {"entraram": 0, "estrada": 0, "fogo": 0, "praca": 0, "casa": 0}

# a trama de agora
var fase := Fase.QUIETA
## Segundos até a fase mudar; quieta, até a próxima trama.
var falta := 0.0
## Segundos em que o tempo deles espera (jogo reaberto, ou folga de quem morreu duas vezes).
var segura := 0.0
var alvo := ""
var quantos := 0
var feitio := ""
var ultima := false
## Apagou o fogo com eles já na estrada.
var fogo_apagado := false
## Ele sabe o sítio certo do fogo, e não só o círculo.
var revelado := false
## De onde sairá a próxima, se ele já o descobriu.
var proximo := ""

# a memória
var tramas := 0
var alvo_anterior := ""
var feitio_anterior := ""
var pontos_anteriores: Array = []
## Já teve as três ao mesmo tempo alguma vez.
var vale := false
var leva := 0
var resolvidas := 0
var forte := ""
var guardas: Dictionary = {}
## Cidade perdida -> {ha, nivel, cabo, n, forte, moram}
var retomadas: Dictionary = {}
## Cidade -> quantas vezes já caiu; que lenha ele abriu primeiro; com que preparo ela o esperou.
var vezes: Dictionary = {}
var entradas: Dictionary = {}
var preparos: Dictionary = {}
## Cidade sem nomes -> última leva em que fica fora da guerra.
var fora_ate: Dictionary = {}
var _marcha_s := 0.0
var _armados := false
var _vazio_s := 0.0
var _mortes: Array = []
var _menos := 0
var _t := {}
var _sorte := RandomNumberGenerator.new()
var _r: Dictionary = Dados.tabela("resistencia")


func _init(da_luta: Luta, da_regiao: Regiao, o_mundo: EstadoDoMundo, as_conquistas: Dictionary) -> void:
	luta = da_luta
	regiao = da_regiao
	mundo = o_mundo
	conquistas = as_conquistas
	_sorte.seed = hash(["guerra", luta.sorte.seed])  # sorteio próprio: não mexe no das lutas
	coluna = Coluna.new(luta, regiao)
	coluna.recado = recado
	coluna.perderam.connect(_cairam)
	coluna.acabou.connect(_coluna_acabou)
	fogo = FogoDeReuniao.new(luta, regiao)
	fogo.perderam.connect(_cairam_no_fogo)
	fogo.apagado.connect(_apagaram)


# --- o que se pergunta ---

func ligada() -> bool:
	return _r["ligada"] and mundo.conquistas() > 0


## Há gente a caminho de uma cidade dele (ou a juntar-se para isso)?
func tramando() -> bool:
	return fase in [Fase.JUNTAM, Fase.ARMAM, Fase.MARCHAM, Fase.TOMAM]


func tregua() -> bool:
	return fase == Fase.TREGUA


func guarda(cidade: String) -> Guarnicao:
	return guardas.get(cidade)


## Lutam agora na praça desta cidade: nada rende lá.
func ocupa(cidade: String) -> bool:
	return fase == Fase.TOMAM and alvo == cidade


## A cidade sem nomes fica fora da guerra.
func fora(cidade: String) -> bool:
	return mundo.escolha.get(cidade, "") == "arrancar"


## Quantos vão (ou já lá estão), dos que restam.
func vao() -> int:
	if fase in [Fase.MARCHAM, Fase.TOMAM]:
		return coluna.restam()
	return mini(quantos, gente if ultima else fogo.restam())


## Quantos sobram à guarda, se ele não for.
func vai_cair() -> bool:
	return tramando() and alvo != "" and _sobram() and not _e_a_ultima()


func _sobram() -> bool:
	return guardas.has(alvo) and vao() > guarda(alvo).aguenta_ate()


## A última cidade dele nunca cai: só perde a guarda.
func _e_a_ultima() -> bool:
	return mundo.quantos_dele() <= 1 and not _r["trama"]["ultima_cidade_cai"]


## Segundos até a cidade se decidir sem ele. INF = não há cidade em jogo.
func prazo() -> float:
	if not tramando() or alvo == "":
		return INF
	var t: Dictionary = _r["trama"]
	match fase:
		Fase.JUNTAM:
			return segura + falta + float(t["arma_s"]) + _marcha_s + float(t["toma_s"])
		Fase.ARMAM:
			return segura + falta + _marcha_s + float(t["toma_s"])
		Fase.MARCHAM:
			return segura + coluna.falta_s() + float(t["toma_s"])
	return segura + falta


## F de quem trama: a maior que ele já venceu. Nunca o "+1" das cidades.
func forca() -> int:
	return mundo.maior_forca()


func peso() -> Vector2:
	var l: Dictionary = _r["leva"]
	var k := clampi(leva - int(l["pesa_desde_a"]) + 1, 0, int(l["passos_sem_inverno"]))
	return Vector2(pow(float(l["vida_vezes"]), k), pow(float(l["dano_vezes"]), k))


## O tributo rende isto agora.
func tributo_vezes() -> float:
	return float(_r["leva"]["tributo_vezes"]) if tregua() else 1.0


func bandos() -> Array[Bando]:
	var saida: Array[Bando] = []
	if coluna.ativa():
		saida.append(coluna.bando)
	if fogo.aceso():
		saida.append(fogo.bando)
	return saida


## O meio do círculo do mapa: perto do fogo, nunca em cima.
func circulo() -> Vector3:
	var d := Vector3(float(_r["fogo"]["desvio_do_circulo_m"]), 0, 0).rotated(Vector3.UP, hash([fogo.id, tramas]) % 628 / 100.0)
	var c := fogo.centro + d
	var beira := float(_r["fogo"]["circulo_m"]) * 0.75  # o círculo cabe na folha, e o fogo continua dentro dele
	return Vector3(clampf(c.x, beira, regiao.tamanho.x - beira), 0, clampf(c.z, beira - regiao.tamanho.y, -beira))


## Para onde a seta o leva: o círculo; achado o fogo, o lume.
func onde_e_o_fogo(de: Vector3) -> Vector3:
	return fogo.centro if revelado or de.distance_to(fogo.centro) < float(_r["fogo"]["achado_a_m"]) else circulo()


# --- o passo ---

## `preso` = chefe de pé, dobre, atividade ou escolha por fazer: o tempo deles anda, mas nada começa nem cai.
func passo(delta: float, sem_luta: float, preso: bool) -> void:
	recado.passo(delta)
	for id: String in guardas:
		if not (tramando() and alvo == id):  # com gente a caminho, só cresce o que ele lá deixar: a conta do mapa não muda sozinha
			(guardas[id] as Guarnicao).passo(delta, mundo.escolha.get(id, "") == "tributo", tributo_vezes())
	if not ligada():
		return
	_crescer(delta)
	_reforcar(delta)
	var parados := segura > 0.0
	segura = maxf(segura - delta, 0.0)
	coluna.parada = parados
	fogo.passo(delta, sem_luta)
	coluna.passo(delta, sem_luta)
	if fogo.aceso() and not revelado and fogo.distancia() < float(_r["fogo"]["achado_a_m"]) * 0.6:
		revelado = true
	if parados:
		return
	match fase:
		Fase.QUIETA:
			_esperar(delta, sem_luta > 1.0 and not preso)
		Fase.JUNTAM, Fase.ARMAM:
			_no_fogo(delta)
		Fase.MARCHAM:
			if coluna.fase == Coluna.Fase.CHEGOU:
				fase = Fase.TOMAM
				falta = float(_r["trama"]["toma_s"])
		Fase.TOMAM:
			_na_praca(delta, preso)
		Fase.TREGUA:
			falta = maxf(falta - delta, 0.0)
			if falta <= 0.0 and recado.pode():
				chegar_leva()


func _a_cada(chave: String, delta: float, segundos: float) -> bool:
	_t[chave] = float(_t.get(chave, 0.0)) + delta
	if _t[chave] < segundos:
		return false
	_t[chave] = 0.0
	return true


func _crescer(delta: float) -> void:
	if tregua():
		return
	var g: Dictionary = _r["gente"]
	for id: String in mundo.escolha:
		if mundo.escolha[id] == "tributo" and _a_cada(id, delta, float(g["mais_1_s_por_tributo"])):
			_entrar(1)
	for id: String in retomadas:
		if _a_cada(id + "*", delta, float(g["mais_1_s_por_retomada"])):
			_entrar(1)
	if ferro < int(_r["ferro"]["teto"]) and _a_cada("ferro", delta, float(_r["ferro"]["mais_1_a_cada_s"])):
		ferro += 1


func _entrar(n: int) -> void:
	n = clampi(n, 0, maxi(int(_r["gente"]["teto"]) - gente, 0))
	gente += n
	conta["entraram"] += n


func _sair(como: String, n: int) -> void:
	gente -= n
	conta[como] += n


# --- quieta: quem vai, a quem ---

func _esperar(delta: float, calmo: bool) -> void:
	if _todas_fora():
		if calmo:
			if leva == 0:
				calar("nomes")
			else:  # nada têm para tomar: a última reunião espera por ele
				falta = maxf(falta - delta, 0.0)
				if falta <= 0.0 and recado.pode():
					_comecar(true)
		return
	if not _podem_tramar():
		return
	falta = maxf(falta - delta, 0.0)
	if falta <= 0.0 and calmo and recado.pode():
		_comecar(e_a_ultima_reuniao())


func _todas_fora() -> bool:
	return mundo.vale_inteiro() and mundo.forcas_tomadas.keys().all(fora)


func _podem_tramar() -> bool:
	var perdidas := retomadas.size()
	if perdidas > 0 and mundo.quantos_dele() <= 1 or not vale and perdidas >= int(_r["trama"]["perdidas_ate_o_vale"]):
		return false
	return not guardas.is_empty()


## A próxima é a de todos juntos? Na campanha, sempre que as três são dele; nas levas, depois de duas tramas.
func e_a_ultima_reuniao() -> bool:
	return mundo.vale_inteiro() and (leva == 0 or resolvidas >= int(_r["leva"]["tramas_ate_a_casa"]))


func _querem(cidade: String) -> int:
	var t: Dictionary = _r["trama"]
	return mini(int(t["vao"][regiao.lugar(cidade).tipo]) + int(_r["ferro"]["trama_mais"]) * ferro, int(t["teto"]))


## A cidade em que mais lhes sobra gente; a mesma duas vezes seguidas, só se não houver outra. Na leva, primeiro a que querem.
func _escolher_alvo(ensina := false) -> String:
	var melhor := ""
	var nota := -INF
	for id: String in guardas:
		var n := float(_querem(id) - (guardas[id] as Guarnicao).segura())
		if ensina:  # a primeira ensina: vão à cidade dele que melhor aguenta
			n = -n
		elif id == alvo_anterior:
			n -= 1000.0
		elif id == forte:
			n += 500.0
		if n > nota:
			nota = n
			melhor = id
	return melhor


func _comecar(de_todos: bool) -> void:
	var t: Dictionary = _r["trama"]
	alvo = _escolher_alvo(tramas == 0 and not de_todos)
	ultima = de_todos
	var no_fogo := 0
	if ultima:
		quantos = _marcham_da_ultima() if alvo != "" else 0
		no_fogo = mini(gente, int(_r["ultima_reuniao"]["lutam_no_fogo"]))
	else:
		var querem := mini(_querem(alvo), int(t["primeira_gente"])) if tramas == 0 else _querem(alvo)
		if gente < querem:
			_pedir_a_livre(alvo, querem - gente)
		quantos = mini(querem, gente)
		no_fogo = quantos
	if ultima and no_fogo < int(_r["guarda"]["cai_se_sobram"]):  # já não há quem venha
		calar("poucos")
		return
	if not ultima and no_fogo < int(t["minimo"]):
		falta = float(t["sem_gente_tenta_em_s"])
		if mundo.vale_inteiro():  # poucos para outra cidade: juntam-se todos uma última vez
			resolvidas = int(_r["leva"]["tramas_ate_a_casa"])
		return
	if fogo.aceso():  # o da última vez, que ele não apagou
		fogo.debandar(0.0)
	if _menos > 0 and not ultima:
		quantos = maxi(quantos - _menos, int(_r["guarda"]["cai_se_sobram"]))
		no_fogo = quantos
		_menos = 0
	tramas += 1
	fase = Fase.JUNTAM
	falta = float(t["junta_s"])
	_armados = false
	_vazio_s = 0.0
	fogo_apagado = false
	revelado = proximo != ""
	feitio = _sortear_feitio() if leva == 0 or feitio == "" else feitio
	var ponto := proximo if proximo != "" and _longe_dele(proximo) else _sortear_ponto()
	proximo = ""
	pontos_anteriores.push_front(ponto)
	pontos_anteriores.resize(mini(pontos_anteriores.size(), int(_r["sorteio"]["repete_depois_de"])))
	fogo.acender(ponto, _gente_de(_r["fogo"]["desarmados"], no_fogo, 0), forca(), peso())
	_marcha_s = coluna.tempo_ate(fogo.centro, alvo) if alvo != "" else 0.0
	recado.falou()
	Eventos.trama_comecou.emit(alvo, quantos if alvo != "" else no_fogo)


func _marcham_da_ultima() -> int:
	return mini(roundi(gente * float(_r["ultima_reuniao"]["marcham_parte"])), int(_r["trama"]["teto"]))


## O mato não chega: vem gente da cidade livre mais perto, e falta lá.
func _pedir_a_livre(perto_de: String, faltam: int) -> void:
	var melhor := ""
	for id: String in conquistas:
		if mundo.dono_de(id) == "livre" and (conquistas[id] as Conquista).etapa == Conquista.Etapa.QUARTEIROES \
				and (melhor == "" or _entre(id, perto_de) < _entre(melhor, perto_de)):
			melhor = id
	if melhor == "":
		return
	for i in mini(faltam, int(_r["gente"]["emprestam_da_livre"])):
		if (conquistas[melhor] as Conquista).perder_um_na_estrada():
			_entrar(1)


func _entre(a: String, b: String) -> float:
	return regiao.lugar(a).centro.distance_to(regiao.lugar(b).centro)


func _sortear_feitio() -> String:
	var quais := (_r["feitios"] as Dictionary).keys().filter(func(f: String) -> bool: return _r["feitios"][f]["ligada"])
	var outros := quais.filter(func(f: String) -> bool: return f != feitio_anterior)
	feitio_anterior = (outros if not outros.is_empty() else quais)[_sorte.randi() % maxi((outros if not outros.is_empty() else quais).size(), 1)]
	return feitio_anterior


func _longe_dele(ponto: String) -> bool:
	var c := fogo.lugar_de(ponto)
	return luta.heroi_perto(c).position.distance_to(c) >= float(_r["sorteio"]["longe_dele_m"])


## Longe dele, e nunca onde estiveram há pouco, se houver outro sítio.
func _sortear_ponto() -> String:
	var todos := (_r["localidades"] as Dictionary).keys().filter(func(p: String) -> bool: return _r["localidades"][p]["ligada"] and _r["localidades"][p]["regiao"] == regiao.id)
	var novos := todos.filter(func(p: String) -> bool: return p not in pontos_anteriores)
	for quais: Array in [novos.filter(_longe_dele), todos.filter(_longe_dele), todos]:
		if not quais.is_empty():
			return quais[_sorte.randi() % quais.size()]
	return ""


func _gente_de(pesos: Dictionary, n: int, capatazes: int) -> Array[String]:
	var saida: Array[String] = []
	for i in mini(capatazes, n):
		saida.append("capataz")
	while saida.size() < n:
		saida.append(Bando.sortear_de(_sorte, pesos))
	return saida


func _armada(n: int) -> Array[String]:
	return _gente_de(_r["feitios"][feitio]["tipos"], n, int(_r["fogo"]["capatazes"]))


# --- à volta do fogo ---

func _no_fogo(delta: float) -> void:
	if fogo.restam() == 0:  # caíram todos: falta ele apagar; se for embora, o lume morre sozinho
		_vazio_s += delta
		if _vazio_s > float(_r["fogo"]["morre_sozinho_s"]) and fogo.distancia() > float(_r["fogo"]["achado_a_m"]):
			_resolver("desistiu")
		return
	if not _armados and fase == Fase.ARMAM and fogo.bando.fase == Bando.Fase.LONGE:
		_armados = true
		fogo.juntar(_armada(fogo.restam()), forca(), peso())
	if alvo == "":
		if fase == Fase.JUNTAM:
			fase = Fase.ARMAM
		return  # não têm o que tomar: esperam por ele
	falta = maxf(falta - delta, 0.0)
	if falta > 0.0 or fogo.bando.fase == Bando.Fase.ACORDADO:
		return
	if fase == Fase.JUNTAM:
		fase = Fase.ARMAM
		falta = float(_r["trama"]["arma_s"])
		Eventos.trama_armou.emit(alvo)
	elif fogo.bando.fase == Bando.Fase.DORMINDO:
		fogo.bando.perceber()  # vão sair, e dão com ele a espreitar
	else:
		_marchar()


func _marchar() -> void:
	var ficam := 0
	if ultima:
		quantos = mini(quantos, gente)
		ficam = mini(gente - quantos, int(_r["ultima_reuniao"]["lutam_no_fogo"]))
	else:
		quantos = mini(quantos, fogo.restam())
		ficam = mini(gente - quantos, int(_r["trama"]["ficam_no_fogo"]))
	if quantos < int(_r["guarda"]["cai_se_sobram"]):
		_resolver("desistiu")
		return
	fase = Fase.MARCHAM
	revelado = true
	var de := fogo.centro
	if ficam > 0:
		fogo.juntar(_armada(ficam), forca(), peso())
	else:
		fogo.desfazer()
	coluna.sair(de, alvo, _armada(quantos), forca(), peso())


func _apagaram(onde: Vector3) -> void:
	ferro = maxi(ferro - int(_r["ferro"]["fogo_apagado_tira"]), 0)
	if ultima:
		premiou.emit("ultima", onde)
		calar("fogo")
		return
	premiou.emit("fogo", onde)
	if fase in [Fase.JUNTAM, Fase.ARMAM]:
		_resolver("fogo")
	else:
		fogo_apagado = true  # já marcham: a cidade decide-se sem ele


func _cairam_no_fogo(n: int) -> void:
	_sair("fogo", n)


func _cairam(onde: String, n: int) -> void:
	_sair(onde, n)


func _coluna_acabou(como: String, onde: Vector3) -> void:
	if como == "caiu":
		premiou.emit("marcha", onde)
		_resolver("marcha")
	elif como == "praca":
		if ele_defende():
			premiou.emit("praca", onde)
		_resolver("defendida")


# --- na praça ---

## Há quanto tempo ele anda pela cidade que estão a tomar.
var _por_ali_s := 0.0


func ele_defende() -> bool:
	var caixa := regiao.lugar(alvo).retangulo().grow(4.0)
	var p := luta.heroi_perto(coluna.onde()).position
	return caixa.has_point(Vector2(p.x, p.z))


## De 0 a 1: quanto falta para a cidade se decidir.
func barra() -> float:
	return 1.0 - falta / float(_r["trama"]["toma_s"]) if fase == Fase.TOMAM else 0.0


func _na_praca(delta: float, preso: bool) -> void:
	var perto := regiao.lugar(alvo).retangulo().grow(float(_r["retomada"]["refaz_longe_m"]))
	var p := luta.heroi_perto(coluna.onde()).position
	# sem isto, quem ficasse parado noutra rua segurava a cidade para sempre
	if not perto.has_point(Vector2(p.x, p.z)):
		_por_ali_s = 0.0
		coluna.voltar_a_praca()
	elif not preso:
		_por_ali_s += delta
		if _por_ali_s > float(_r["trama"]["vao_a_ele_s"]):
			coluna.ir_a_ele(delta)
	if ele_defende():
		return
	falta = maxf(falta - delta, 0.0)
	# com ele à porta ninguém muda de dono à vista: decide-se quando ele entra ou se afasta
	if falta <= 0.0 and not preso and not perto.has_point(Vector2(p.x, p.z)) and coluna.bando.fase != Bando.Fase.ACORDADO:
		_decidir()


func _decidir() -> void:
	var g := guarda(alvo)
	var la := coluna.restam()
	var caem := mini(g.segura(), la)
	_sair("praca", caem)
	if vai_cair():
		_sair("casa", la - caem)
		_tomar_de_volta(la - caem)
		return
	if _sobram():
		g.lacaios = 0
	else:
		g.depois_da_luta()
	_resolver("aguentou")


func _tomar_de_volta(moram: int) -> void:
	var cidade := alvo
	var c: Conquista = conquistas[cidade]
	guardas.erase(cidade)
	vezes[cidade] = int(vezes.get(cidade, 0)) + 1
	var inteira := leva > 0 and cidade == forte
	retomadas[cidade] = {"ha": 0.0, "nivel": 2 if inteira else 0, "cabo": _sorte.randi() % (_r["retomada"]["cabos"] as Array).size(),
		"n": int(preparos.get(cidade, mini(mundo.conquistas() - 1, 2))), "forte": inteira, "moram": moram}
	mundo.perder(cidade, _forca_da_retomada(cidade))
	c.retomar(preparo_de(cidade))
	_resolver("caiu")
	Eventos.cidade_perdida.emit(cidade)
	perdeu.emit(cidade)


# --- a cidade que é deles outra vez ---

func _forca_da_retomada(cidade: String) -> int:
	var d: Dictionary = retomadas[cidade]
	return maxi(int(mundo.ja_tomou[cidade]) + int(_r["retomada"]["forca_mais"][int(d["nivel"])]), mundo.maior_forca() - 1)


## Como ela o espera: o que muda numa `Conquista` que já foi dele.
func preparo_de(cidade: String) -> Dictionary:
	var d: Dictionary = retomadas[cidade]
	var r: Dictionary = _r["retomada"]
	var nivel := int(d["nivel"])
	var total := regiao.lugar(cidade).quarteiroes.size()
	var quais := range(total)
	quais.sort_custom(func(a: int, b: int) -> bool: return hash([cidade, vezes[cidade], a]) < hash([cidade, vezes[cidade], b]))
	return {"quarteiroes": quais.slice(0, total if nivel >= 2 else mini(ceili(total * float(r["quarteiroes_parte"])) + nivel, total)),
		"n": mini(int(d["n"]) + int(r["por_n_mais"][nivel]), 2), "nivel": nivel, "cabos": r["cabos"][int(d["cabo"])], "cabo_na_folga": r["cabo_na_folga"], "entrada": entradas.get(cidade, ""),
		"xp_vezes": float(r["xp_metade_vezes"]) if int(vezes[cidade]) >= int(r["xp_metade_desde_a"]) else 1.0, "peso": peso()}


## O tempo joga por eles. Só se mexem com ele longe.
func _reforcar(delta: float) -> void:
	for id: String in retomadas:
		var d: Dictionary = retomadas[id]
		d["ha"] = float(d["ha"]) + delta
		var nivel := 2 if d["forte"] else mini(floori(float(d["ha"]) / float(_r["retomada"]["reforca_a_cada_s"])), 2)
		if nivel <= int(d["nivel"]):
			continue
		var caixa := regiao.lugar(id).retangulo().grow(float(_r["retomada"]["refaz_longe_m"]))
		var p := luta.heroi_perto(Regiao.em3(caixa.get_center())).position
		var c: Conquista = conquistas[id]
		if not caixa.has_point(Vector2(p.x, p.z)) and c.etapa == Conquista.Etapa.QUARTEIROES:
			d["nivel"] = nivel
			mundo.forcas_da_retomada[id] = _forca_da_retomada(id)
			c.retomar(preparo_de(id), false)


# --- o que ele faz às cidades ---

## Tomou pela primeira vez: parte da gente foge para o mato. A outra parte, só se ele não arrancar os nomes.
func conquistou(cidade: String, preparo: int) -> void:
	preparos[cidade] = preparo
	guardas[cidade] = Guarnicao.new()
	if mundo.conquistas() == 1 and tramas == 0:
		falta = float(_r["trama"]["primeira_s"])
	_entrar(int(floorf(_da_cidade(cidade) * float(_r["gente"]["arrancada_vezes"]))))
	_ver_o_vale()


func _da_cidade(cidade: String) -> int:
	return int(_r["gente"]["por_tipo"].get(regiao.lugar(cidade).tipo, 0))


## Tomou outra vez. Devolve há quanto tempo era deles (0, 1 ou 2). Alguns fogem de volta, e o fogo seguinte fica à vista.
func reconquistou(cidade: String) -> int:
	var d: Dictionary = retomadas[cidade]
	retomadas.erase(cidade)
	_t.erase(cidade + "*")
	guardas[cidade] = Guarnicao.new()
	var voltam := mini(int(_r["gente"]["volta_na_reconquista"]), int(d["moram"]))
	gente += voltam
	conta["casa"] -= voltam
	if fogo.aceso():
		revelado = true
	else:
		proximo = _sortear_ponto()
	_ver_o_vale()
	return int(d["nivel"])


## Tem as três: a próxima é a de todos juntos, e vem mais depressa.
func _ver_o_vale() -> void:
	if not mundo.vale_inteiro():
		return
	vale = true
	if fase == Fase.QUIETA and e_a_ultima_reuniao():
		falta = float(_r["ultima_reuniao"]["depois_de_s"])


## Tributo ou nomes. `primeira` = primeira vez que ele toma esta cidade.
func escolheu(cidade: String, arrancar: bool, primeira: bool) -> void:
	if arrancar:
		guardas.erase(cidade)
		fora_ate[cidade] = maxi(leva, 1) + int(_r["leva"]["nomes_valem_levas"]) - 1
	elif primeira:
		_entrar(_da_cidade(cidade) - int(floorf(_da_cidade(cidade) * float(_r["gente"]["arrancada_vezes"]))))


## Duas mortes em pouco tempo: eles esperam um pouco mais e vão menos.
func ele_morreu(quando: float) -> void:
	var a: Dictionary = _r["trama"]["alivio"]
	_mortes = _mortes.filter(func(t: float) -> bool: return quando - t < float(a["em_s"]))
	_mortes.append(quando)
	coluna.largar_a_luta()
	if fogo.aceso():
		fogo.bando.dormir_de_novo()
	if _mortes.size() < int(a["mortes"]) or tregua() or not ligada():
		return
	_mortes.clear()
	if tramando():
		segura += float(a["espera_s"])
		var fica := int(_r["guarda"]["cai_se_sobram"])
		if fase in [Fase.MARCHAM, Fase.TOMAM]:
			coluna.deixar_ir(mini(int(a["menos"]), maxi(coluna.restam() - fica, 0)))
		else:
			quantos = maxi(quantos - int(a["menos"]), mini(quantos, fica))
	else:
		falta += float(a["espera_s"])
		_menos = int(a["menos"])


# --- o que os eventos lhe mudam ---

## Alguém contou de onde sai a próxima trama; se já há uma, onde está o fogo.
func dar_pista() -> void:
	if fogo.aceso():
		revelado = true
	else:
		proximo = _sortear_ponto()


## Onde se vão juntar, se ele já o sabe. "" = não sabe.
func pista() -> String:
	return _r["localidades"][proximo]["nome"] if proximo != "" else ""


## Voltaram a acender lume nas casas: a guarda dali perde o que ganhou com o tempo.
func soltar_raiz(cidade: String) -> void:
	var g := guarda(cidade)
	if g:
		g.raiz = 0
		g.raiz_t = 0.0


# --- como acaba ---

func _resolver(como: String) -> void:
	var t: Dictionary = _r["trama"]
	var cidade := alvo
	var sossego := float(t["sossego_s"].get(como, t["sossego_s"]["fogo"]))
	if como == "caiu":
		sossego *= float(t["caiu_vezes_com"].get(str(mundo.quantos_dele()), 1.0))
	if fogo_apagado:
		sossego = maxf(sossego, float(t["sossego_s"]["fogo"]))
	var fugir_s := float(Dados.tabela("mundo")["conquista"]["sobreviventes_fogem_s"])
	# na última, o fogo de todos fica aceso à espera dele até se juntarem outra vez
	var fica := ultima and como in ["marcha", "defendida", "aguentou"] and fogo.aceso() and (fogo.restam() > 0 or fogo.distancia() < float(_r["fogo"]["achado_a_m"]))
	if not fica:
		fogo.debandar(fugir_s)
	alvo_anterior = alvo
	alvo = ""
	quantos = 0
	fogo_apagado = false
	revelado = fica
	segura = 0.0
	fase = Fase.QUIETA
	falta = sossego
	resolvidas += int(not ultima)
	var foi_a_ultima := ultima
	ultima = fica
	if leva > 0 and not foi_a_ultima and e_a_ultima_reuniao():
		falta = float(_r["ultima_reuniao"]["depois_de_s"])
	if como in ["aguentou", "desistiu"]:
		coluna.debandar(fugir_s)
	elif como == "caiu":
		coluna.debandar(0.0)
	if como != "desistiu":
		recado.falou()
	Eventos.trama_acabou.emit(como, cidade)


## O vale fica calado: `como` = "fogo" (ele apagou o último) ou "nomes" (já ninguém se lembra de que a casa era sua).
func calar(como: String) -> void:
	fase = Fase.TREGUA
	falta = float(_r["leva"]["tregua_s"])
	segura = 0.0
	vale = true
	alvo = ""
	ultima = false
	var s := float(Dados.tabela("mundo")["conquista"]["sobreviventes_fogem_s"])
	coluna.debandar(s)
	fogo.debandar(s)
	var cartao := TextosDaGuerra.cartao(conta, gente, falta)
	gente = 0
	_mortes.clear()
	recado.falou()
	Eventos.vale_calou.emit(cartao if como == "fogo" else TextosDaGuerra.SEM_NOMES + " " + cartao)


## Acabou a trégua (ou ele chamou no mosteiro): vem gente de fora, por outro sítio e contra outra cidade.
func chegar_leva() -> void:
	var l: Dictionary = _r["leva"]
	leva += 1
	conta = {"entraram": 0, "estrada": 0, "fogo": 0, "praca": 0, "casa": 0}
	gente = 0
	_t.erase("ferro")
	_entrar(int(l["gente"]) + int(l["gente_por_leva"]) * leva)
	ferro = int(l["ferro"])
	resolvidas = 0
	for id: String in fora_ate.keys():
		if leva > int(fora_ate[id]):  # gente nova entra nas casas vazias: não tem o que esquecer
			fora_ate.erase(id)
			mundo.soltar_nomes(id)
			if mundo.tomado(id):
				guardas[id] = Guarnicao.new()
	var outras := regiao.lugares.map(func(p: Planta) -> String: return p.id).filter(func(id: String) -> bool: return id != forte)
	forte = outras[_sorte.randi() % outras.size()]
	feitio = _sortear_feitio()
	alvo_anterior = ""
	fase = Fase.QUIETA
	falta = float(l["primeira_trama_s"])
	recado.falou()
	Eventos.leva_chegou.emit(leva)


# --- guardar ---

func to_dict() -> Dictionary:
	var g := {}
	for id: String in guardas:
		g[id] = (guardas[id] as Guarnicao).to_dict()
	return {"gente": gente, "ferro": ferro, "conta": conta.duplicate(), "fase": fase, "falta": snappedf(falta, 0.1), "segura": snappedf(segura, 0.1), "alvo": alvo, "quantos": quantos,
		"feitio": feitio, "ultima": ultima, "fogo_apagado": fogo_apagado, "revelado": revelado, "proximo": proximo, "tramas": tramas, "alvo_anterior": alvo_anterior,
		"feitio_anterior": feitio_anterior, "pontos_anteriores": pontos_anteriores.duplicate(), "vale": vale, "leva": leva, "resolvidas": resolvidas, "forte": forte, "guardas": g,
		"retomadas": retomadas.duplicate(true), "vezes": vezes.duplicate(), "entradas": entradas.duplicate(), "preparos": preparos.duplicate(), "fora_ate": fora_ate.duplicate(),
		"marcha_s": snappedf(_marcha_s, 0.1), "armados": _armados, "mortes": _mortes.duplicate(), "menos": _menos, "tempos": _t.duplicate(), "sorte": str(_sorte.state),
		"coluna": coluna.to_dict(), "fogo": fogo.to_dict()}


## Depois do mundo e antes das conquistas: elas perguntam como a cidade retomada as espera.
func from_dict(d: Dictionary) -> void:
	for campo: String in ["gente", "ferro", "tramas", "leva", "resolvidas", "quantos"]:
		set(campo, int(d.get(campo, 0)))
	for campo: String in ["feitio", "alvo_anterior", "feitio_anterior", "forte", "proximo", "alvo"]:
		set(campo, String(d.get(campo, "")))
	for campo: String in ["vale", "ultima", "fogo_apagado", "revelado"]:
		set(campo, bool(d.get(campo, false)))
	for fim: String in conta:
		conta[fim] = int(d.get("conta", {}).get(fim, 0))
	pontos_anteriores = d.get("pontos_anteriores", [])
	falta = float(d.get("falta", 0.0))
	segura = float(d.get("segura", 0.0))
	_marcha_s = float(d.get("marcha_s", 0.0))
	_armados = bool(d.get("armados", false))
	_mortes = d.get("mortes", [])
	_menos = int(d.get("menos", 0))
	_t = d.get("tempos", {})
	if d.has("sorte"):
		_sorte.state = String(d["sorte"]).to_int()
	if not (_r["feitios"] as Dictionary).has(feitio):
		feitio = _sortear_feitio()
	for par: Array in [["vezes", vezes], ["entradas", entradas], ["preparos", preparos], ["fora_ate", fora_ate], ["retomadas", retomadas]]:
		for id: String in d.get(par[0], {}):
			if mundo.quarteiroes.has(id):
				par[1][id] = d[par[0]][id]
	for id: String in mundo.forcas_tomadas:
		retomadas.erase(id)
		if not fora(id):
			guardas[id] = Guarnicao.new()
			(guardas[id] as Guarnicao).from_dict(d.get("guardas", {}).get(id, {}))
	for id: String in mundo.ja_tomou:
		if not mundo.tomado(id):
			if not retomadas.has(id):
				retomadas[id] = {"ha": 0.0, "nivel": 0, "cabo": 0, "n": 0, "forte": false, "moram": 0}
			if not vezes.has(id):
				vezes[id] = 1
			mundo.forcas_da_retomada[id] = _forca_da_retomada(id)
	_repor_a_trama(d)


func _repor_a_trama(d: Dictionary) -> void:
	fase = clampi(int(d.get("fase", 0)), 0, Fase.TREGUA) as Fase
	if not tramando():
		alvo = ""
		ultima = ultima and fogo.from_dict(d.get("fogo", {}))
		return
	var no_campo := fogo.from_dict(d.get("fogo", {}))
	var marcha := coluna.from_dict(d.get("coluna", {}))
	var serve := no_campo if fase in [Fase.JUNTAM, Fase.ARMAM] else marcha
	if not serve or alvo != "" and not guardas.has(alvo):  # não dá para entender esta trama: começa outra depois
		fogo.desfazer()
		if marcha:
			coluna.debandar(0.0)
		alvo = ""
		ultima = false
		fase = Fase.QUIETA
		falta = float(_r["trama"]["sossego_s"]["marcha"])
		return
	if fase == Fase.TOMAM and not coluna.fase == Coluna.Fase.CHEGOU:
		fase = Fase.MARCHAM
	if alvo != "":  # quem abre o jogo tem sempre um minuto
		segura = maxf(segura, segura + float(_r["trama"]["prazo_ao_reabrir_s"]) - prazo())


## Save de antes da guerra: a gente que já teria fugido, a guarda que o tributo juntou, e o relógio a contar.
func herdar(tributos: Dictionary) -> void:
	for id: String in mundo.ja_tomou:
		preparos[id] = mini(maxi(mundo.conquistas() - 1, 0), 2)
		_entrar(roundi(_da_cidade(id) * (float(_r["gente"]["arrancada_vezes"]) if fora(id) else 1.0)))
		if fora(id):
			fora_ate[id] = int(_r["leva"]["nomes_valem_levas"])
		else:
			var g := Guarnicao.new()
			g.lacaios = clampi(int((tributos.get(id, {}) as Dictionary).get("lacaios", 0)), 0, int(_r["guarda"]["tributo_ate"]))
			guardas[id] = g
	falta = float(_r["trama"]["primeira_s"])
	if mundo.vale_inteiro():
		vale = true
		falta = float(_r["ultima_reuniao"]["save_zerado_s"])
		for g: Guarnicao in guardas.values():
			g.encher()
