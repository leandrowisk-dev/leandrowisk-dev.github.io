class_name Masmorra
extends Atividade
## Uma partida de masmorra (`dados/masmorras.json`): salas em fila, cada uma com o seu objetivo, portas que abrem quando ele se cumpre, e
## o que fica ganho ao cair. Só a regra. O terreno, a queda dele e o exército são da `Jornada`; o que se faz em cada sala é da
## `SalaDaMasmorra`; o que se vê é do HUD. O que fica escrito no herói (`Heroi.masmorras`) basta para continuar na mesma sala.

enum Fase { FORA, SALA, PASSAGEM, VITORIA }

const ID := "masmorra"

var fase := Fase.FORA
## Qual delas: a chave em masmorras.json. Um só objeto serve todas: `escolher` troca-a, e só fora de uma partida.
var qual := "galeria"
## A regra e o prêmio de todas, com o que esta tem de seu por cima.
var _premio: Dictionary = {}
## O lugar do vale onde fica a boca de cada uma.
var _lugares: Dictionary = {}
var galeria: Galeria
## A sala em que se luta, ou a que vem a seguir a esta passagem (a primeira é 0).
var sala := 0
var agora: SalaDaMasmorra
var semente := 0
var quedas := 0
var quedas_por_sala: Array[int] = []
## Quanto tempo se levou em cada sala, para medir.
var tempos: Array[float] = []
var lacaios_ao_entrar := 0
var elites_ao_entrar := 0
## Quantas pipas soltas já saíram nesta partida: a primeira avisa mais tempo.
var soltas := 0
## O que ficou de fardos na sala que ele acabou de vencer: cinza e troços por acender, à vista até ao fim da passagem.
var _coisas_de_tras: Array[Dictionary] = []
var fardos_de_tras: FardosDaMasmorra
var agua_de_tras: AguaDaMasmorra
## Quem já pagou experiência nesta sala: repeti-la só paga os outros.
var pagos: Dictionary = {}
## Só para medir: a força que teria com outro número de cidades.
var forca_de_prova := 0
## A porta que espera que ele entre para se fechar. "" = nenhuma.
var por_fechar := ""
var _t := 0.0
var _respiro := 0.0


func _init(da_luta: Luta, o_mundo: EstadoDoMundo, o_local: Dictionary) -> void:
	super(da_luta, o_mundo, o_local)
	id = ID
	_ler()


## Todas as que há, pela ordem da tabela. Uma `escondida` ainda está por acabar: para quem joga, não existe.
static func todas() -> Array[String]:
	var saida: Array[String] = []
	var t := Dados.tabela("masmorras")
	for k: String in t:
		if t[k] is Dictionary and (t[k] as Dictionary).has("planta") and not t[k].get("escondida", false):
			saida.append(k)
	return saida


func dela(de := qual) -> Dictionary:
	return Dados.tabela("masmorras")[de]


## Passa a ser esta. Lá dentro não troca. O que a outra tinha a meio fica onde estava, e um baú por fechar também.
func escolher(outra: String) -> void:
	if outra == qual or andando() or outra not in todas():
		return
	qual = outra
	_ler()


func _ler() -> void:
	_r = _com_o_dela("regra", qual)
	_premio = premio(qual)
	local = lugar_de(qual)
	centro = Regiao.em3(local["c"])
	raio = float(local["raio"])


func _com_o_dela(campo: String, de: String) -> Dictionary:
	return (Dados.tabela("masmorras")[campo] as Dictionary).merged(dela(de).get(campo, {}), true)


## O lugar do vale onde fica a boca desta.
func lugar_de(de: String) -> Dictionary:
	if not _lugares.has(de):
		for q in todas():
			for l in mundo.regiao.locais.lista:
				if l["id"] == dela(q)["lugar"]:
					_lugares[q] = l
	return _lugares[de]


## O que se escreve num botão que leva a esta: o sinal de sempre para a primeira, e com o nome para as outras.
static func sinal_de(de: String) -> String:
	return ID if de == todas()[0] else "%s:%s" % [ID, de]


## De que masmorra fala este sinal. "" = de nenhuma.
static func do_sinal(sinal: String) -> String:
	for q in todas():
		if sinal == sinal_de(q):
			return q
	return ""


## Fora de uma partida, é a da boca que ele tem à vista.
func a_da_boca(ate_m: float) -> void:
	var dele := luta.heroi_perto(centro).position
	for q: String in _lugares:
		if q != qual and dele.distance_to(Regiao.em3(_lugares[q]["c"])) < ate_m:
			escolher(q)
			return


## A que se mostra em Missões: a da Lendária mais perto; empatadas, a que ele deixou a meio, e depois a que não fez por último.
## "" = nenhuma aberta ainda.
func a_melhor() -> String:
	var melhor := ""
	var nota := INF
	for q in todas():
		var n := faltam_para_a_lendaria(q) * 10.0 - (2.0 if int(partida(q).get("sala", 0)) > 0 else 0.0) + (1.0 if _heroi().masmorras["ultima"] == q else 0.0)
		if premio(q)["lendaria"].get("poder", "") == "falta":  # no empate ganha a que dá o poder que lhe falta; sem nenhum a faltar, perde-o
			n += 0.5 if Premios.que_faltam(_heroi()).is_empty() else -0.5
		if aberta(q) and n < nota:
			nota = n
			melhor = q
	return melhor


func regra() -> Dictionary:
	return _r


func quantas(de := qual) -> int:
	return (dela(de)["salas"] as Array).size()


func _heroi() -> Heroi:
	return luta.comando_de(luta.heroi_perto(centro)).heroi


## A partida a meio nesta. Vazia = nenhuma.
func partida(de := qual) -> Dictionary:
	var h := _heroi().masmorras
	return h["partida"] if (h["partida"] as Dictionary).get("qual", "") == de else (h["guardadas"] as Dictionary).get(de, {})


## A partida em uso passa a ser a desta; a da outra espera guardada, na sala em que ficou.
func _trocar_a_partida() -> void:
	var h := _heroi().masmorras
	var em_uso: Dictionary = h["partida"]
	if em_uso.get("qual", "") == qual:
		return
	h["partida"] = partida()
	(h["guardadas"] as Dictionary).erase(qual)
	if not em_uso.is_empty():
		h["guardadas"][em_uso["qual"]] = em_uso


# --- a boca, no vale ---

func aberta(de := qual) -> bool:
	return Dados.tabela("masmorras")["ligado"] and (_heroi().nivel >= int(dela(de)["nivel"]) or not partida(de).is_empty())


func boca() -> Vector3:
	var c: Array = dela()["boca"]["c"]
	return Regiao.em3(Planta.para_fora(local, Vector2(float(c[0]), float(c[1]))))


func giro_da_boca() -> float:
	return float(dela()["boca"]["giro"]) + float(local["giro"])


## Nas Adegas, o forno a aquecer vem primeiro: entrar perdia-o.
func lugar_a_andar() -> bool:
	if not dela().get("espera_pelo_lugar", false):
		return false
	var a := (luta as Jornada).atividades.de(local["id"]) if luta is Jornada else null
	return a != null and a.andando()


## Onde ele fica ao sair: diante da boca.
func frente() -> Vector3:
	return boca() + Vector3.BACK.rotated(Vector3.UP, giro_da_boca()) * float(dela()["boca"]["frente_m"])


func na_boca() -> bool:
	return not andando() and aberta() and not lugar_a_andar() and luta.heroi_perto(frente()).position.distance_to(frente()) <= float(dela()["boca"]["alcance_m"])


func rotulo() -> String:
	return dela()["botao"] if na_boca() else ""


func valer() -> void:
	Eventos.masmorra_abriu.emit()


func perto() -> bool:
	return andando()


func convite_da_boca() -> Array[Dictionary]:
	return [{"c": frente(), "raio": 1.2, "cor": CERTO, "alto": 7.0}] if aberta() and not andando() else ([] as Array[Dictionary])


# --- a força ---

func forca() -> int:
	var f: Dictionary = _r["forca"]
	return clampi(mundo.conquistas() + int(f["mais"]) if forca_de_prova == 0 else forca_de_prova, int(f["de"]), int(f["ate"]))


## Quantos cabem de pé, sem contar com o teto do aparelho.
## Quem dorme atrás de uma fila de fardos por abrir, ou de um tanque fundo, vê-se, mas não luta: não tira o lugar a ninguém.
func em_cena() -> int:
	return int(da_faixa(_r["em_cena"])) + (agora.tapa.presos() if agora and agora.tapa else 0)


## Quantas elites traz a sala deste lugar.
func elites_em(n: int) -> int:
	return int(da_faixa(_r["elites_por_lugar"])[n]) + int(soma("elites"))


## O que vale na dificuldade de agora, de uma tabela {normal, dificil, tormento_1, ...}: a que não está lá usa a de baixo, e o Fácil a do Normal.
func da_faixa(d: Dictionary) -> Variant:
	var t := Dificuldade.todas()
	for i in range(t.find(luta.dificuldade), -1, -1):
		if d.has(t[i]):
			return d[t[i]]
	return d["normal"]


func gente(no_normal: int) -> int:
	return roundi(no_normal * float(luta.medida().get("gente_no_campo", 1.0)))


# --- a regra da vez ---

## Os ids das que valem nesta partida ou, por começar, na próxima.
func regras(de := "") -> Array:
	if de == "":
		de = qual
	var p := partida(de)
	return p["regras"] if andando() or (not p.is_empty() and not p.get("bau", false)) \
		else SorteDaMasmorra.regras_da_vez(de, _heroi().masmorras, mundo.regiao.semente, int(da_faixa(_r["regras_da_vez"])))


func da_regra(id_dela: String) -> Dictionary:
	return Dados.tabela("masmorras")["regras"][id_dela]


func soma(campo: String) -> float:
	return regras().reduce(func(t: float, r: String) -> float: return t + float(da_regra(r).get(campo, 0.0)), 0.0) if andando() else 0.0


func vezes(campo: String) -> float:
	return regras().reduce(func(t: float, r: String) -> float: return t * float(da_regra(r).get(campo, 1.0)), 1.0) if andando() else 1.0


## Caiu muitas vezes na mesma sala: pode seguir sem a regra da vez. Pergunta-se uma vez por partida.
func oferece() -> bool:
	return andando() and not regras().is_empty() and not partida().get("ofereceu", false) and int(partida().get("quedas_aqui", 0)) >= int(_r["oferece_com_quedas"])


func largar_a_regra() -> void:
	partida()["regras"] = []
	preparar_sala()


# --- uma partida ---

## Começa, ou continua onde ficou. `onde` = o terreno já cavado, com ele já lá dentro.
func comecar_em(onde: Galeria) -> void:
	largar()
	galeria = onde
	estado = Estado.ANDANDO
	sala = clampi(int(partida().get("sala", 0)), 0, quantas() - 1)
	quedas = int(partida().get("quedas", 0))
	semente = int(partida().get("semente", 0))
	pagos.clear()
	for k: String in partida().get("pagos", []):
		pagos[k] = true
	quedas_por_sala.clear()
	tempos.clear()
	soltas = 0
	for i in quantas():
		quedas_por_sala.append(0)
		tempos.append(0.0)
	for i in range(1, sala + 1):  # as vencidas ficam abertas
		luta.abrir_passagem("norte_%d" % (i - 1))
		luta.abrir_passagem("sul_%d" % i)
	_escrever()
	preparar_sala()


## O terreno para esta partida; a semente é a da que ficou por acabar, se há uma.
func cavar() -> Galeria:
	_trocar_a_partida()
	if partida().is_empty() or partida().get("bau", false):
		_heroi().masmorras["partida"] = SorteDaMasmorra.nova(qual, _heroi().masmorras, regras(), luta.sorte)
	return Galeria.cavar(qual, mundo.regiao.tamanho, int(partida()["semente"]), partida())


func _escrever() -> void:
	partida().merge({"sala": sala, "quedas": quedas, "pagos": pagos.keys()}, true)


## Onde ele recomeça: a porta sul desta sala.
func entra() -> Vector3:
	return galeria.salas[sala]["entra"]


func centro_da_sala() -> Vector3:
	return galeria.salas[sala]["centro"]


## A gente desta sala toma os seus lugares. Chamada com ele à porta, ou ainda longe, na anterior.
func preparar_sala() -> void:
	if agora:
		agora.largar()
	agora = SalaDaMasmorra.de(self, sala)
	centro = centro_da_sala()
	fase = Fase.PASSAGEM
	por_fechar = ""
	_t = 0.0
	agora.preparar()


func passo(delta: float, sem_luta: float) -> void:
	if not andando():
		return
	var h := luta.heroi_perto(centro)
	match fase:
		Fase.PASSAGEM:
			agora.passo(delta, sem_luta)
			# quem lhes atira da porta já os tem em cima: a sala começa, com tudo o que ela faz
			if h.position.z <= Regiao.em3(galeria.salas[sala]["sul"]).z - 1.2 or agora.grupos.any(func(b: Bando) -> bool: return b.fase == Bando.Fase.ACORDADO):
				_entrou()
		Fase.SALA:
			_t += delta
			tempos[sala] += delta
			if por_fechar != "":
				fechar_porta(por_fechar)
			agora.passo(delta, sem_luta)
			if agora.feita() and h.vivo():
				_venceu_a_sala()
		Fase.VITORIA:
			_respiro -= delta
			if _respiro <= 0.0:
				_acabou()


func _entrou() -> void:
	fase = Fase.SALA
	contar_o_exercito()
	agora.comecar()
	_escrever()
	Eventos.masmorra_sala.emit(sala + 1, quantas())


func contar_o_exercito() -> void:
	lacaios_ao_entrar = luta.lacaios.size()
	elites_ao_entrar = luta.lacaios.filter(func(l: Lacaio) -> bool: return l.elite).size()


func _venceu_a_sala() -> void:
	var onde := luta.heroi_perto(centro).global_position
	fardos_de_tras = agora.fardos
	agua_de_tras = agora.agua
	_coisas_de_tras = agora.que_fica()
	agora.largar()
	luta.elites.limpar()
	(luta.heroi_perto(centro) as Frade).ganhar_pocoes(int(_r["pocoes_por_sala"]))
	pagos.clear()
	if sala + 1 >= quantas():
		fase = Fase.VITORIA
		_respiro = float(_r["vitoria_s"])
		_escrever()
		Eventos.masmorra_venceu.emit(onde)
		return
	abrir_porta("norte_%d" % sala)
	abrir_porta("sul_%d" % (sala + 1))
	Eventos.masmorra_sala_vencida.emit(sala + 1, quantas(), onde)
	sala += 1
	partida()["quedas_aqui"] = 0
	if sala + 1 == quantas():  # a última passagem: o que aí vem pede tudo
		(luta.heroi_perto(centro) as Frade).ficar_inteiro()
	_escrever()
	preparar_sala()


func abrir_porta(qual_porta: String) -> void:
	if luta.terreno.fechadas.has(qual_porta):
		luta.abrir_passagem(qual_porta)
		for p in galeria.portas:
			if p["id"] == qual_porta:
				Eventos.no_lugar.emit("porta_abre", Regiao.em3(p["c"]))


## Fecha-se com ele e os dele do lado de dentro. A sala pode começar com ele ainda na passagem, a atirar da porta: então espera por ele,
## senão ficava de fora e a partida não acabava. Também espera por quem o foi buscar à passagem: fechado lá fora, a sala não se vencia.
func fechar_porta(qual_porta: String) -> void:
	var s: Vector2 = galeria.salas[sala]["sul"]
	var h := luta.heroi_perto(centro)
	var de_fora := luta.camponeses.any(func(c: Campones) -> bool: return c.vivo() and c.position.z > s.y - 0.8)
	por_fechar = qual_porta if de_fora or h.position.z > s.y - 1.2 else ""
	if por_fechar != "":
		return
	for l in luta.lacaios:
		if l.position.z > s.y - 0.8:
			l.position = luta.terreno.limitar(h.position, h.position + Vector3(luta.sorte.randf_range(-1.5, 1.5), 0, luta.sorte.randf_range(-1.5, 0.0)), 0.35)
	if not luta.terreno.fechadas.has(qual_porta):
		luta.fechar_passagem(qual_porta)
		Eventos.no_lugar.emit("porta_fecha", Regiao.em3(s))


## A última sala está limpa e ele já respirou: acabou a partida.
func _acabou() -> void:
	var f := forca()
	var usou := regras()
	largar()
	var h := _heroi()
	h.masmorras["vitorias"][qual] = vitorias() + 1
	h.masmorras["ultima"] = qual
	h.masmorras["ultima_regra"] = "+".join(PackedStringArray(usou))
	h.masmorras["partida"] = {"qual": qual, "semente": semente, "regras": [], "sala": 0, "quedas": quedas, "bau": true, "pagos": [], "pontos": int(premio()["firmar"].get(luta.dificuldade, 10))}
	luta.despojos_da_masmorra(premio(), f, (vitorias() - 1) % int(premio()["lendaria"]["a_cada"]) == 0)
	Eventos.masmorra_acabou.emit("venceu")


func premio(de := "") -> Dictionary:
	return _premio if de == "" else _com_o_dela("premio", de)


func vitorias(de := qual) -> int:
	return int((_heroi().masmorras["vitorias"] as Dictionary).get(de, 0))


## Quantas faltam, com esta, para a próxima Lendária certa. 1 = é nesta.
func faltam_para_a_lendaria(de := qual) -> int:
	var cada := int(premio(de)["lendaria"]["a_cada"])
	return 1 if vitorias(de) == 0 else cada - (vitorias(de) - 1) % cada


## O que a Lendária desta traz, para quem joga agora. O poder que falta acaba-se: aí é um dele, mais forte.
func que_da(de := qual) -> String:
	return dela(de)["da"] if not dela(de).has("da_sem_falta") or not Premios.que_faltam(_heroi()).is_empty() else dela(de)["da_sem_falta"]


func que_promete(de := qual) -> String:
	return dela(de)["promete"] if not dela(de).has("da_sem_falta") or not Premios.que_faltam(_heroi()).is_empty() else "1 Lendária: %s" % dela(de)["da_sem_falta"]


## Venceu, numa qualquer, e ainda não disse que poder firmar.
func deve() -> bool:
	return not andando() and _heroi().masmorras["partida"].get("bau", false)


## Os pontos deste baú e os que ele tinha guardado.
func pontos() -> int:
	return int(_heroi().masmorras["partida"].get("pontos", 0)) + int(_heroi().masmorras["firmeza"])


## Escolheu o poder ("" = guardar). Fecha o baú, uma vez só. Com todos cheios, o baú paga em Ferro. Devolve o que dizer.
func firmar(id: String) -> String:
	if not deve():
		return ""
	var h := _heroi()
	var tinha := pontos()
	var diz := "Pontos guardados: %d" % tinha
	h.masmorras["partida"] = {}
	if Firmar.tudo_cheio(h):
		h.ganhar_ferro(int(premio()["tudo_cheio_ferro"]))
		h.mudou.emit()
		return "+%d de ferro" % int(premio()["tudo_cheio_ferro"])
	h.masmorras["firmeza"] = Firmar.firmar(h, id, tinha) if id != "" else tinha
	if id != "" and int(h.masmorras["firmeza"]) < tinha:
		diz = "%s ficou mais forte" % Poderes.nome(id)
		(luta as Jornada).despojos.acertar_os_repetidos()
	return diz


## Caiu: a sala volta ao começo, as vencidas ficam vencidas.
func caiu() -> void:
	quedas += 1
	quedas_por_sala[sala] += 1
	partida()["quedas_aqui"] = int(partida().get("quedas_aqui", 0)) + 1
	_escrever()


# --- quem cai ---

## Esta queda ainda paga? Cada pessoa de uma sala paga uma vez, mesmo que ele a repita.
func paga(c: Campones) -> bool:
	var chave := "%s:%d" % [c.get_meta("do_bando", ""), int(c.get_meta("lugar_no_bando", 0))]
	if agora == null or pagos.has(chave) or not agora.ainda_paga(pagos.size()):
		return false
	pagos[chave] = true
	partida().get_or_add("pagos", []).append(chave)
	return true


func queda(c: Campones) -> void:
	if agora:
		agora.queda(c)


func reforcar(quem: Lutador) -> bool:
	return agora != null and agora.reforcar(quem)


func tranqueira(de: Vector3, ate: float) -> Dictionary:
	return agora.tranqueira(de, ate) if agora and fase == Fase.SALA else {}


## Um golpe ou uma habilidade dele passou aqui: a pipa parada que lá estiver põe-se a andar.
func tocar_pipa(onde: Vector3, raio: float) -> void:
	if andando() and agora and agora.pipas:
		agora.pipas.tocar(onde, raio)


## Um golpe ou um tiro dele que não apanhou ninguém, daqui até ali: se passou pela candeia de uma fila, ela acende-se; se passou por uma roda, ela gira.
func tocar_sinal(de: Vector3, ate: Vector3, raio: float) -> void:
	if andando() and agora and agora.tapa:
		agora.tapa.tocar(de, ate, raio)


## De que ponto de uma fila a arder é preciso fugir aqui. INF = de nenhum.
func fogo_em(onde: Vector3, folga: float) -> Vector3:
	return agora.fardos.perigo_em(onde, folga).get("onde", Vector3.INF) if andando() and agora and agora.fardos else Vector3.INF


## As filas que se veem: as desta sala e o que ficou da anterior.
func fardos() -> Array[FardosDaMasmorra]:
	var saida: Array[FardosDaMasmorra] = []
	if andando():
		for f: FardosDaMasmorra in [fardos_de_tras, agora.fardos if agora else null]:
			if f:
				saida.append(f)
	return saida


## As águas que se veem: a desta sala e a da que ele acabou de vencer.
func aguas() -> Array[AguaDaMasmorra]:
	var saida: Array[AguaDaMasmorra] = []
	if andando():
		for a: AguaDaMasmorra in [agua_de_tras, agora.agua if agora else null]:
			if a:
				saida.append(a)
	return saida


## Que parte do passo deixa o chão aqui, a ele e aos dele.
func passada_em(onde: Vector3, e_ele: bool) -> float:
	return aguas().reduce(func(t: float, a: AguaDaMasmorra) -> float: return minf(t, a.passada_em(onde, e_ele)), 1.0) if andando() else 1.0


## A altura da água do raso em que se está. 0 = seco.
func agua_em(onde: Vector3) -> float:
	return aguas().reduce(func(t: float, a: AguaDaMasmorra) -> float: return maxf(t, a.altura_em(onde)), 0.0)


## Uma habilidade que pega à volta também parte o que está no chão.
func abalar(onde: Vector3, raio: float, dano: int) -> void:
	tocar_pipa(onde, raio)
	var t := tranqueira(onde, raio)
	if not t.is_empty():
		ferir(t["id"], dano)


func ferir(qual_coisa: String, quanto: int) -> void:
	if agora and fase == Fase.SALA:
		agora.ferir(qual_coisa, quanto)


# --- o que se lê e se vê ---

func nome_da_sala() -> String:
	return galeria.salas[sala]["nome"]


func frase() -> String:
	if not andando():
		return ""
	match fase:
		Fase.PASSAGEM:
			return "Siga para a sala %d" % (sala + 1)
		Fase.SALA:
			return agora.frase()
	return dela()["venceu"]


## Para onde a seta aponta: a porta aberta ou, na sala, o que falta.
func alvo() -> Vector3:
	match fase:
		Fase.PASSAGEM:
			return entra() + Vector3(0, 0, -1.0)
		Fase.SALA:
			return agora.alvo()
	return Vector3.INF


func marcas() -> Array[Dictionary]:
	return agora.marcas() if andando() and agora and fase == Fase.SALA else ([] as Array[Dictionary])


## A pedra que vem, com o raio e o aviso dela: {c, t, raio, aviso}. Vazio = nenhuma.
func pedra() -> Dictionary:
	if agora == null or agora.pedra.is_empty():
		return {}
	var r := agora.da_pedra()
	return {"c": agora.pedra["c"], "t": agora.pedra["t"], "raio": r["raio_m"], "aviso": r["aviso_s"]}


func rotulos() -> Array[Dictionary]:
	return agora.rotulos() if andando() and agora else ([] as Array[Dictionary])


func coisas() -> Array[Dictionary]:
	return agora.coisas() + _coisas_de_tras if andando() and agora else ([] as Array[Dictionary])


func bandos() -> Array[Bando]:
	return agora.grupos if agora else chamados


## A jornada acabou: a sala e isto apontam um para o outro, e ficariam na memória.
func soltar() -> void:
	if agora:
		agora.grupos.clear()
		if agora.tapa:
			agora.tapa.filas.clear()
	agora = null
	fardos_de_tras = null
	agua_de_tras = null
	_coisas_de_tras = []


## Ninguém fica. A partida escrita no herói não se toca.
func largar() -> void:
	if agora:
		agora.largar()
	agora = null
	fardos_de_tras = null
	agua_de_tras = null
	_coisas_de_tras = []
	luta.elites.limpar()
	luta.perigo = {}
	galeria = null
	estado = Estado.LIVRE
	fase = Fase.FORA
	centro = Regiao.em3(local["c"])
