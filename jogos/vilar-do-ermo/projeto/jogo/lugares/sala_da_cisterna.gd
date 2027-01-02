class_name SalaDaCisterna
extends SalaDaAdega
## O Almotacé e o Cravo na sua cisterna. O ferro atola: quem dos dois ficar num raso cheio fica descoberto, e tanto vale levá-lo à água como
## levar-lhe a água. Ferido, o Almotacé também manda nela: de tempos a tempos ergue o braço e ela vem para o tanque onde o herói está. Caindo o Almotacé, a água só muda pela mão dele.

var _falta := 0.0
## Há quanto tempo tem o braço no alto. Abaixo de zero = não está a mandar na água.
var _braco := -1.0
## Para medir: vezes que mandou a água; e o que os dois perderam, ao todo e a mais por estarem atolados.
var mandadas := 0
var tirado := 0.0
var a_mais := 0.0
var _vidas: Dictionary = {}


func o_par() -> Campones:
	var tipo: String = Dados.tabela("rpg")["inimigos"][regra["chefe"]["quem"]]["junto"]["tipo"]
	for c: Campones in luta.camponeses:
		if c.tipo == tipo and c.vivo():
			return c
	return null


func passo(delta: float, sem_luta: float) -> void:
	_contar_o_dano()
	super(delta, sem_luta)
	var c := chefe()
	if m.fase != Masmorra.Fase.SALA or c == null or not c.na_luta():
		return
	var r: Dictionary = regra["ordem_de_agua"]
	var vida := float(c.vida) / c.vida_maxima
	c.ficha["ordem_da_sala"] = vida <= float(r["desde_vida"])  # daqui para baixo é a sala que o faz ordenar, mesmo sem guarda
	if not c.ficha["ordem_da_sala"]:
		return
	if _braco >= 0.0:
		_erguer_o_braco(c, r, vida, delta)
		return
	_falta = minf(_falta - delta, float(r["no_fim_a_cada_s"])) if vida <= float(r["no_fim_com_vida"]) else _falta - delta
	if _falta <= 0.0 and _pode_mandar(c):
		_braco = 0.0
		c.mandar()


func _contar_o_dano() -> void:
	var vezes := float(agua.r["atola"]["expoe_vezes"])
	for c: Campones in luta.camponeses:
		if c.tipo not in agua.r["atola"]["quem"]:
			continue
		var antes: int = _vidas.get(c.get_instance_id(), c.vida)
		_vidas[c.get_instance_id()] = c.vida
		if c.vida < antes:
			tirado += antes - c.vida
			a_mais += (antes - c.vida) * (1.0 - 1.0 / vezes) if c.exposto() else 0.0


func _pode_mandar(c: Campones) -> bool:
	return agua.pares[0]["como"] == AguaDaMasmorra.Roda.PARADA and not c.exposto() and not c.estados.parado() and not c.golpeando() \
			and c.estado in [Campones.Estado.CERCA, Campones.Estado.CHEGA, Campones.Estado.HESITA, Campones.Estado.AVANCA, Campones.Estado.OLHA, Campones.Estado.RECUA]


## A ordem vale quando o gesto vale. Quem o corta a meio (gelo, atordoamento) fica sem ela por uns segundos.
func _erguer_o_braco(c: Campones, r: Dictionary, vida: float, delta: float) -> void:
	if c.estado != Campones.Estado.ORDENA:
		_braco = -1.0
		_falta = float(r["cortada_s"])
		return
	_braco += delta
	if _braco < float(c.ficha["ordem"]["vale_anim_s"]):
		return
	_braco = -1.0
	_falta = float(r["no_fim_a_cada_s"] if vida <= float(r["no_fim_com_vida"]) else r["a_cada_s"])
	if not agua.vai_para(0, _para_onde()):  # se ele já está com os pés na água, a ordem é só ordem
		mandadas += 1
		agua.girar(0, true)


## A água vem para o raso onde o herói está. Se ele está no seco cá fora, muda de lado na mesma: quem se encosta à beira de um tanque
## cheio perde o muro que tinha à frente.
func _para_onde() -> int:
	var nele := agua.raso_de(luta.heroi_perto(planta["centro"]).position)
	return nele if nele >= 0 else (1 if agua.vai_para(0, 0) else 0)


## Está no seco de um tanque e a água, chegando lá, atolava-o. Nulo = nenhum dos dois.
func no_seco() -> Campones:
	for c: Campones in [chefe(), o_par()]:
		if c and c.na_luta() and agua.pode_atolar(c) and agua.raso_de(c.position) >= 0 and not agua.molha(c.position):
			return c
	return null


func convida_a_roda(qual: int) -> bool:
	return agua.pode(qual) and no_seco() != null


func _cai_pedra() -> bool:
	return luta.camponeses.any(func(c: Campones) -> bool: return c.na_luta())


func frase() -> String:
	var c := chefe()
	if c == null and o_par() == null:
		return "Acabe com os que ficaram: %d" % restam()
	if _braco >= 0.0 or agua.sozinha_vem():
		return "A água vem para aqui: saia" if agua.raso_de(luta.heroi_perto(planta["centro"]).position) >= 0 else "Ele manda a água mudar"
	for q: Campones in [c, o_par()]:
		if q and q.exposto():
			return "%s atolou: bata!" % ("O Almotacé" if q == c else "O Cravo")
	if agua.pode(0) and no_seco():
		return "%s está no seco: gire a roda" % ("Ele" if c else "O Cravo")
	return "Falta o Cravo" if c == null else regra["diz"]


func alvo() -> Vector3:
	if agua.pode(0) and no_seco():
		return roda_mais_perto()
	return o_par().position if chefe() == null and o_par() else super()


func roda_mais_perto() -> Vector3:
	var p := luta.heroi_perto(planta["centro"]).position
	var onde := agua.rodas.map(func(q: Dictionary) -> Vector3: return Regiao.em3(q["c"]))
	return onde.reduce(func(a: Vector3, b: Vector3) -> Vector3: return b if b.distance_to(p) < a.distance_to(p) else a)


func marcas() -> Array[Dictionary]:
	var saida := super()
	var par := o_par()
	if par and par.exposto():
		saida.append({"c": (par.position * 10.0).round() / 10.0, "raio": 1.1, "cor": Atividade.CERTO, "alto": 0.0})
	saida.append_array(agua.marcas())
	return saida
