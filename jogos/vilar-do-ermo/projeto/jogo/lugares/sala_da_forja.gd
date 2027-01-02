class_name SalaDaForja
extends SalaDaMasmorra
## O chefe na sua forja. Ele chama gente pelas bocas quando está ferido, e a rocha larga uma pedra onde o jogador está: se ela apanhar o
## chefe, ele fica descoberto e leva mais, uma vez de tempos a tempos. Qualquer classe o consegue só com os pés.

var acertos := 0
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
	_chefe = b.membros.size()
	_por_os_chefes(b, em)
	for q in b.membros.slice(_chefe):
		q["vida_vezes"] = float(r["vida_vezes"].get(m.luta.dificuldade, r["vida_vezes"]["normal"]))  # nos Tormentos a vida dele já sobe com o grau
	grupos.append(b)
	_por_a_dormir()


func _por_os_chefes(b: Bando, em: Vector2) -> void:
	b.por(regra["chefe"]["quem"], em)


func chefe() -> Campones:
	for c: Campones in luta.camponeses:
		if c.tipo == regra["chefe"]["quem"] and c.vivo():
			return c
	return null


func da_pedra() -> Dictionary:
	var r: Dictionary = regra["pedra"]
	return r.merged({"a_cada_s": m.da_regra("pedra_solta")["na_forja_a_cada_s"]}, true) if "pedra_solta" in m.regras() else r


func _cai_pedra() -> bool:
	var c := chefe()
	return c != null and c.na_luta()


func passo(delta: float, sem_luta: float) -> void:
	_descanso = maxf(_descanso - delta, 0.0)
	super(delta, sem_luta)


func _apanha_com_a_pedra(c: Campones) -> bool:
	if c.tipo != regra["chefe"]["quem"]:
		return true
	if _descanso > 0.0:
		return false
	_descanso = float(regra["pedra"]["outra_vez_s"])
	acertos += 1
	c.expor(float(regra["pedra"]["expoe_s"]), float(regra["pedra"]["expoe_vezes"]))
	Eventos.no_lugar.emit("veio_racha", c.position)
	return true


## Ele chamou: vem gente pelas bocas, e só enquanto está de pé.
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
