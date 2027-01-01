class_name SalaDaForja
extends SalaDaMasmorra
## O chefe na sua forja. Ele chama gente pelas bocas quando está ferido, e a rocha larga uma pedra onde o jogador está: se ela apanhar o
## chefe, ele fica descoberto e leva mais, uma vez de tempos a tempos. Qualquer classe o consegue só com os pés.

## A pedra que vem: {c, t}. Vazio = nenhuma.
var pedra: Dictionary = {}
var acertos := 0
var _falta := 0.0
var _descanso := 0.0
var _levas := 0
var _chefe := 0


func preparar() -> void:
	var r: Dictionary = regra["chefe"]
	var h: Dictionary = Dados.tabela("horda")
	var gente := Bando.de_receita(h["receitas"][r["ajudantes"][0]], sorte, m.forca(), m.gente(int(r["ajudantes"][1])))
	_poucas_a_atirar(gente)
	var em := m.galeria.na_sala(n, r["em"][0], r["em"][1])
	var b := novo_bando("chefe", em)
	b.formar(gente, sorte)
	b.repartir_o_premio(float(r["ajudantes"][1]))
	_so_metade(b)
	b.por(r["quem"], em)
	_chefe = b.membros.size() - 1
	b.membros[_chefe]["vida_vezes"] = float(r["vida_vezes"])
	grupos.append(b)
	_falta = float(regra["pedra"]["a_cada_s"])
	_por_a_dormir()


func chefe() -> Campones:
	for c: Campones in luta.camponeses:
		if c.tipo == regra["chefe"]["quem"] and c.vivo():
			return c
	return null


func passo(delta: float, sem_luta: float) -> void:
	super(delta, sem_luta)
	_descanso = maxf(_descanso - delta, 0.0)
	if m.fase != Masmorra.Fase.SALA:
		return
	var r: Dictionary = regra["pedra"]
	if not pedra.is_empty():
		pedra["t"] = float(pedra["t"]) + delta
		if float(pedra["t"]) >= float(r["aviso_s"]):
			_cair()
		return
	var c := chefe()
	if c == null or not c.na_luta():
		return
	_falta -= delta
	if _falta <= 0.0:
		_falta = float(r["a_cada_s"]) - float(r["aviso_s"])
		var onde := luta.heroi_perto(planta["centro"]).position
		pedra = {"c": Vector3(onde.x, 0, onde.z), "t": 0.0}
		luta.perigo = {"c": pedra["c"], "raio": float(r["raio_m"])}
		Eventos.no_lugar.emit("pedra_avisa", pedra["c"])


func _cair() -> void:
	var r: Dictionary = regra["pedra"]
	var onde: Vector3 = pedra["c"]
	var ate := float(r["raio_m"])
	pedra = {}
	luta.perigo = {}
	Eventos.no_lugar.emit("pedra_cai", onde)
	var forte := 1.0 + float(Dados.tabela("mundo")["dificuldade"]["dano_por_forca"]) * (m.forca() - 1)
	for c: Campones in luta.camponeses.duplicate():
		if not c.vivo() or c.position.distance_to(onde) > ate + float(c.ficha.get("raio", 0.0)):
			continue
		if c.tipo == regra["chefe"]["quem"]:
			if _descanso > 0.0:
				continue
			_descanso = float(r["outra_vez_s"])
			acertos += 1
			c.expor(float(r["expoe_s"]), float(r["expoe_vezes"]))
			Eventos.no_lugar.emit("veio_racha", c.position)
		c.apanhar(roundi(float(r["dano_em_inimigo"]) * forte), null)
	for l: Lacaio in luta.lacaios.duplicate():
		if l.pronto and l.position.distance_to(onde) <= ate:
			l.apanhar(roundi(float(r["dano_em_lacaio"])), null)
	var f := luta.heroi_perto(planta["centro"]) as Frade
	if f.vivo() and f.position.distance_to(onde) <= ate:
		f.ultimo_agressor = "a pedra"
		f.apanhar(roundi(float(r["dano"]) * forte), null)


## Ele chamou: quatro pelas bocas, e só enquanto está de pé.
func reforcar(quem: Lutador) -> bool:
	if quem != chefe():
		return false
	_levas += 1
	var b := novo_grupo("chama%d" % _levas, regra["chefe"]["chama"][0], int(regra["chefe"]["chama"][1]), Vector2(planta["centro"].x, planta["centro"].z), false)
	if _faltam_elites > 0 and trazer_elite(b):
		_faltam_elites -= 1
	grupos.append(b)
	b.despertar(true)
	return true


func feita() -> bool:
	return restam() == 0


func frase() -> String:
	var c := chefe()
	if c == null:
		return "Acabe com os que ficaram: %d" % restam()
	return "Está aberto: bata!" if c.exposto() else regra["diz"]


func alvo() -> Vector3:
	var c := chefe()
	return c.position if c else super()


func marcas() -> Array[Dictionary]:
	var c := chefe()
	var saida: Array[Dictionary] = []
	if c and c.exposto():
		saida.append({"c": (c.position * 10.0).round() / 10.0, "raio": 1.3, "cor": Atividade.CERTO, "alto": 0.0})
	return saida


func largar() -> void:
	super()
	pedra = {}
	luta.perigo = {}
