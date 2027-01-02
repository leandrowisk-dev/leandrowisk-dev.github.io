class_name Despojos
extends Node3D
## O que a luta deixa: experiência, ouro, peças no chão, baús, prêmio da conquista e dos lugares do campo.

var luta: Luta
## Peças no chão: [{item, onde, resta, no}]
var no_chao: Array[Dictionary] = []
## Prêmio à espera de escolha: {lugar, itens, ouro, armas?, vale?}. Vazio = nada.
var pendente: Dictionary = {}
var _r: Dictionary = Dados.tabela("rpg")["quedas"]
## A parte do prêmio dos comuns que espera pelo fim do bando.
var _no_fim: Dictionary = Dados.tabela("horda")["premio"]["no_fim"]
var _cheia := 0.0
## De quanto em quanto tempo a tela diz "Bolsa cheia".
const AVISA_CHEIA_S := 60.0
## Quantas peças boas foram do chão para o baú desde o último recado, e quanto falta para o dizer.
var _foram := 0
var _dizer_em := 0.0


func _init(da_luta: Luta) -> void:
	name = "Despojos"
	luta = da_luta


## Uma peça como as que o vale dá agora. `como` = a dificuldade que a paga, se não é a do mundo.
func sortear(minima := "comum", encaixe := "", como := luta.dificuldade) -> Dictionary:
	return Premios.dar(Itens.sortear(luta.sorte, poder(como), minima, encaixe, luta.heroi.ja_tomou.size(), como), luta.sorte, luta.heroi)


## Ouro que cai direto na bolsa. `calado` = sem número na tela.
func pagar(o_que: String, forca: int, onde: Vector3, calado := false) -> void:
	_dar_ouro(Precos.da_queda(o_que, forca, luta.medida(), luta.heroi), onde, calado)


func poder(como := luta.dificuldade) -> int:
	return Itens.poder_da_queda(luta.sorte, luta.heroi.nivel, como)


## Alguém da vila caiu.
func queda(c: Campones) -> void:
	if not c.sem_premio:
		var guarda: Dictionary = _no_fim if not c.de_elite() and not c.conta.is_empty() else {"xp": 0.0, "ouro": 0.0, "peca": 0.0}
		var xp := c.xp()
		var ouro := Precos.da_queda("chefe" if c.ficha.get("chefe", false) else ("elite" if c.de_elite() else "comum"), c.forca, luta.medida(), luta.heroi) * c.premio_vezes
		var peca := float(_r["chance_elite" if c.de_elite() else "chance_inimigo"]) * c.premio_vezes
		for par: Array in [["xp", xp], ["ouro", ouro], ["peca", peca]]:
			if float(guarda[par[0]]) > 0.0:
				c.conta[par[0]] = float(c.conta[par[0]]) + float(par[1]) * float(guarda[par[0]])
		_dar_xp(xp * (1.0 - float(guarda["xp"])), c.global_position)
		_dar_ouro(ouro * (1.0 - float(guarda["ouro"])), c.global_position, not c.de_elite())
		if c.poderes.is_empty():
			_talvez_largar(peca * (1.0 - float(guarda["peca"])), c.position)
		else:
			var dela: Dictionary = Dados.tabela("elites")["chefia"]["peca"]
			_talvez_largar(float(dela["chance"]), c.position, dela["raridade_minima"])
	if c.conta.get("fim", false):
		_fechar_a_conta(c)


## Nas Ondas a queda ensina, e mais nada: sem conta de bando, sem ouro e sem peça.
func pagar_so_xp(c: Campones) -> void:
	_dar_xp(c.xp(), c.global_position)


## O que um baú das Ondas dá, pago pela faixa do degrau. Peça e Lendária ficam à espera da escolha dele.
func bau_das_ondas(qual: String, regra: Dictionary, forca: int, degrau: int) -> void:
	var como := Dificuldade.do_degrau(degrau)
	if regra.has("eventos"):
		luta.heroi.ganhar_ouro(Precos.da_queda("evento", forca, Dificuldade.de(como), luta.heroi) * float(regra["eventos"]))
	if regra.has("ferro"):
		luta.heroi.ganhar_ferro(int(regra["ferro"]))
	if regra.has("outra"):
		_entregar(sortear(regra["outra"], "", como))
	if regra.has("escolhe"):
		pendente = {"evento": Ondas.ID, "raridade": regra["escolhe"], "como": como}
	if qual == "lendario":
		pendente = {"ondas": true, "itens": Premios.do_bau(luta.sorte, luta.heroi, Itens.poder_do_premio(luta.heroi.nivel, como), luta.heroi.ja_tomou.size())}
	luta.heroi.mudou.emit()


## O baú de uma masmorra, menos os pontos de Firmar, que são da `Masmorra`. A Lendária fica à espera da escolha dele.
func bau_da_masmorra(regra: Dictionary, forca: int, com_lendaria: bool) -> void:
	var h := luta.heroi
	var onde := luta.frade.global_position
	_dar_xp(float(regra["xp"]) * (1.0 + float(Dados.tabela("mundo")["dificuldade"]["xp_por_forca"]) * forca) * float(luta.medida()["experiencia"]), onde)
	_dar_ouro(Precos.da_queda("evento", forca, luta.medida(), h) * float(regra["eventos"]), onde, false)
	h.ganhar_ferro(int(regra["ferro"]))
	var lado: String = regra["lendaria"].get("lado", "gume")
	var dele: Array = Dados.tabela("poderes")["vai_em"][lado]
	match regra.get("peca_em", ""):
		"mais_fraco":
			dele = [Premios.mais_fraco(h)]
		"sem_poder":
			dele = [Premios.sem_poder(h)]
	_entregar(sortear(regra["peca"], dele[luta.sorte.randi() % dele.size()]))  # do lado do chefe, como a Lendária, ou de onde ele está pior
	if com_lendaria:
		var poder := Itens.poder_do_premio(h.nivel, luta.dificuldade)
		if regra["lendaria"].get("encaixe", "") == "escolhe":  # guarda-se o Poder de agora: a escolha pode ficar para outro dia
			pendente = {"encaixe": true, "poder": poder, "quantas": int(regra["lendaria"]["escolhe_1_de"])}
		elif regra["lendaria"].get("poder", "") == "falta":
			if Premios.tudo_no_maximo(h):
				h.ganhar_ferro(int(regra["lendaria"]["tudo_no_maximo_ferro"]))
			pendente = {"do_que_falta": true, "mais": int(regra["lendaria"]["repetido_mais"]), "itens": Premios.do_que_falta(luta.sorte, h, poder, h.ja_tomou.size(), regra["lendaria"])}
		else:
			pendente = {"ondas": true, "itens": Premios.do_lado(luta.sorte, h, poder, h.ja_tomou.size(), lado)}
	h.mudou.emit()


## Firmou um dos que estão à escolha: o da tela continua tantos pontos acima do que ele agora tem.
func acertar_os_repetidos() -> void:
	if not pendente.has("do_que_falta"):
		return
	for i: Dictionary in pendente["itens"]:
		var tem := Premios.melhor_sorte(luta.heroi, Poderes.da_peca(i))
		if tem >= 0.0:
			i["poder_lendario"]["sorte"] = maxf(Poderes.sorte_da_peca(i), minf(tem + float(pendente["mais"]) / 100.0, 1.0))


## Ele disse para onde vai a Lendária: sorteiam-se as peças, e já não muda.
func lendaria_para(encaixe: String) -> void:
	if not pendente.has("encaixe") or encaixe not in Itens.ENCAIXES:
		return
	pendente = {"do_encaixe": encaixe, "itens": Premios.do_encaixe(luta.sorte, luta.heroi, int(pendente["poder"]), luta.heroi.ja_tomou.size(), encaixe, int(pendente["quantas"]))}


## Direto para ele: na bolsa ou, cheia, no baú.
func _entregar(item: Dictionary) -> void:
	if luta.heroi.guardar(item):
		Eventos.item_pego.emit(item, true)
	else:
		luta.heroi.receber_no_bau(item, Precos.desmancha(item))
		contar_no_bau(1)


## Caiu o último do bando: sai aqui, de uma vez e à vista, o que faltava pagar.
func _fechar_a_conta(ultimo: Campones) -> void:
	var conta := ultimo.conta
	_dar_xp(conta["xp"], ultimo.global_position)
	_dar_ouro(conta["ouro"], ultimo.global_position, false)
	_talvez_largar(conta["peca"], ultimo.position)
	conta.merge({"xp": 0.0, "ouro": 0.0, "peca": 0.0, "fim": false}, true)


func _dar_xp(quanto: float, onde: Vector3) -> void:
	if quanto > 0.0:
		Eventos.xp_ganha.emit(luta.heroi.ganhar_xp(quanto), onde)


func _dar_ouro(quanto: float, onde: Vector3, calado: bool) -> void:
	if quanto > 0.0:
		luta.heroi.ganhar_ouro(quanto)
		Eventos.ouro_ganho.emit(roundi(quanto), onde, calado)


## Uma chance maior que 1 dá mais de uma.
func _talvez_largar(chance: float, onde: Vector3, minima := "comum") -> void:
	while chance > 0.0:
		if luta.sorte.randf() < chance:
			largar(sortear(minima), onde)
		chance -= 1.0


func bau(tipo: String, onde: Vector3, forca: int) -> void:
	pagar(tipo, forca, onde)
	for i in int(_r[tipo]["itens"]):
		largar(sortear(_r[tipo]["raridade_minima"]), onde)


func largar(item: Dictionary, onde: Vector3) -> void:
	if no_chao.size() >= int(_r["no_chao_maximo"]):
		sair_do_chao(_o_menos_querido())
	var lado := Vector3(0.9, 0, 0).rotated(Vector3.UP, luta.sorte.randf_range(0, TAU))
	var no := desenhar(item["raridade"], item)
	no.position = luta.terreno.limitar(onde, onde + lado, 0.4) + Vector3(0, 0.45, 0)
	add_child(no)
	no_chao.append({"item": item, "onde": Vector3(no.position.x, 0, no.position.z), "resta": float(_r["no_chao_dura_s"]), "no": no})
	Eventos.item_caiu.emit(item, no.position)


## O mais antigo entre os de menor raridade.
func _o_menos_querido() -> int:
	var ordem: Array = (Dados.tabela("pecas")["raridades"] as Dictionary).keys()
	var qual := 0
	for i in no_chao.size():
		if ordem.find(no_chao[i]["item"]["raridade"]) < ordem.find(no_chao[qual]["item"]["raridade"]):
			qual = i
	return qual


## A peça sai do chão sem ele a apanhar: a Rara e a Lendária vão para o baú, as outras perdem-se.
func sair_do_chao(i: int) -> void:
	var item: Dictionary = no_chao[i]["item"]
	_tirar(i)
	if item["raridade"] in _r["para_o_bau"]:
		luta.heroi.receber_no_bau(item, Precos.desmancha(item))
		contar_no_bau(1)


## Cidade tomada, viagem, queda dele: nada de bom fica para trás. As outras esperam o tempo delas.
func recolher_o_chao() -> void:
	for i in range(no_chao.size() - 1, -1, -1):
		if no_chao[i]["item"]["raridade"] in _r["para_o_bau"]:
			sair_do_chao(i)


## O que ficou caído numa masmorra, qualquer que seja: lá não se volta.
func recolher_tudo_a_leste(x: float) -> void:
	for i in range(no_chao.size() - 1, -1, -1):
		if (no_chao[i]["onde"] as Vector3).x > x:
			var item: Dictionary = no_chao[i]["item"]
			_tirar(i)
			luta.heroi.receber_no_bau(item, Precos.desmancha(item))
			contar_no_bau(1)


## As que iriam para o baú se o jogo fechasse agora.
func a_salvar() -> Array:
	return no_chao.map(func(n: Dictionary) -> Dictionary: return n["item"]).filter(func(i: Dictionary) -> bool: return i["raridade"] in _r["para_o_bau"])


## Um recado só, quando acabarem de entrar.
func contar_no_bau(quantas: int) -> void:
	_foram += quantas
	_dizer_em = float(_r["recado_do_bau_s"])


func _passo_do_recado(delta: float) -> void:
	if _foram == 0:
		return
	_dizer_em -= delta
	if _dizer_em <= 0.0:
		Eventos.foram_para_o_bau.emit(_foram)
		_foram = 0


func _tirar(i: int) -> void:
	(no_chao[i]["no"] as Node).queue_free()
	no_chao.remove_at(i)


func _physics_process(delta: float) -> void:
	_cheia -= delta
	_passo_do_recado(delta)
	for i in range(no_chao.size() - 1, -1, -1):
		var n := no_chao[i]
		n["resta"] -= delta
		var ele := luta.heroi_perto(n["onde"])
		var ficha := luta.comando_de(ele).heroi
		if ele.vivo() and ele.position.distance_to(n["onde"]) <= float(_r["pega_a"]):
			if ficha.cabe_na_bolsa():
				var item: Dictionary = n["item"]
				_tirar(i)
				ficha.guardar(item)
				Eventos.item_pego.emit(item, true)
				continue
			if _cheia <= 0.0:
				_cheia = AVISA_CHEIA_S
				Eventos.item_pego.emit(n["item"], false)
		if n["resta"] <= 0.0 or n["item"]["raridade"] in _r["para_o_bau"] and ele.position.distance_to(n["onde"]) > float(_r["longe_m"]):
			sair_do_chao(i)


# --- prêmio da conquista ---

## `ordem` = quantas conquistas já havia antes desta.
func premiar(lugar: String, ordem: int, ouro := 0) -> void:
	pendente = {"lugar": lugar, "itens": Premios.da_cidade(luta.sorte, luta.heroi, Itens.poder_do_premio(luta.heroi.nivel, luta.dificuldade), ordem, ordem == 0), "ouro": ouro}
	if ordem == 0:
		pendente["armas"] = Itens.de_elemento(luta.sorte, int(pendente["itens"][0]["poder"]))


## A escolha que uma cidade tomada antes das Lendárias ainda lhe deve, com o Poder da peça mais forte que ele veste.
func escolha_devida() -> void:
	if luta.heroi.a_escolher.is_empty() or not pendente.is_empty():
		return
	var primeira := luta.heroi.a_escolher.size() == luta.heroi.ja_tomou.size()
	var poder_dele := 10
	for item: Dictionary in luta.heroi.equipado.values():
		poder_dele = maxi(poder_dele, int(item["poder"]))
	pendente = {"devida": luta.heroi.a_escolher.pop_front(), "itens": Premios.da_cidade(luta.sorte, luta.heroi, poder_dele, luta.heroi.ja_tomou.size(), primeira)}


## O prêmio à espera é o que ensina: vale uma vez por herói, no primeiro que ele escolher, e só se as peças trazem poder.
func ensina() -> bool:
	return Dados.tabela("poderes")["cidade"]["primeira_ensina_as_outras"] and not luta.heroi.livro_ensinado \
			and (pendente.get("itens", []) as Array).any(func(i: Dictionary) -> bool: return Poderes.da_peca(i) != "")


## Os poderes das peças recusadas vão para o Livro, com a sorte que a tela mostrou.
func _ensinar(menos: Dictionary) -> void:
	for outra: Dictionary in pendente["itens"]:
		if not is_same(outra, menos) and Poderes.da_peca(outra) != "":
			luta.heroi.aprender(Poderes.da_peca(outra), Poderes.sorte_da_peca(outra))
	luta.heroi.livro_ensinado = true


## Save de antes das Lendárias ou do Livro, com o vale todo vencido e nenhum prêmio por dar: os poderes que o primeiro prêmio
## teria ensinado vão já para o Livro.
func ensinar_a_quem_ja_passou() -> void:
	var h := luta.heroi
	if h.livro_ensinado or not h.a_escolher.is_empty() or not pendente.is_empty() or not (luta as Jornada).mundo.vale_inteiro() \
			or not Dados.tabela("poderes")["cidade"]["primeira_ensina_as_outras"]:
		return
	var r: Dictionary = Dados.tabela("rpg")["salvar"]["vale_sem_premio_ensina"]
	var faltam := (Dados.tabela("poderes")["cidade"]["primeira_oferta"][h.classe] as Array).filter(func(id: String) -> bool: return not h.livro.has(id))
	for id: String in faltam.slice(0, int(r["poderes"])):
		h.aprender(id, float(r["sorte"]))
	h.livro_ensinado = true


## Escolheu uma das três. Bolsa cheia: a peça vai para o baú.
func ficar_com(i: int) -> void:
	if not pendente.has("itens"):
		return
	var item: Dictionary = pendente["itens"][clampi(i, 0, (pendente["itens"] as Array).size() - 1)]
	if ensina():
		_ensinar(item)
	if pendente.has("do_que_falta") and Poderes.da_peca(item) != "":  # o poder entra logo no Livro, com a força da peça, que fica inteira
		luta.heroi.aprender(Poderes.da_peca(item), Poderes.sorte_da_peca(item))
	var era := pendente
	pendente = {}
	if era.has("armas"):  # depois da peça, o cajado de brasa ou de geada
		pendente = era.merged({"itens": era["armas"]}, true)
		pendente.erase("armas")
	_entregar(item)
	if pendente.is_empty() and era.get("vale", false):  # era o último prêmio do vale
		Eventos.vale_tomado.emit()


## Os nomes que deu à cova pagam uma peça do encaixe que ele disser.
func escolher_encaixe(encaixe: String) -> void:
	if not pendente.has("evento") or encaixe not in Itens.ENCAIXES:
		return
	var como: String = pendente.get("como", luta.dificuldade)
	var item := sortear(pendente["raridade"], encaixe, como if Dificuldade.existe(como) else luta.dificuldade)
	var das_ondas: bool = pendente["evento"] == Ondas.ID
	pendente = {}
	if das_ondas:  # bolsa cheia: ali não há chão onde a deixar
		_entregar(item)
		return
	if luta.heroi.guardar(item):
		Eventos.item_pego.emit(item, true)
	else:
		largar(item, luta.frade.position)


# --- lugares do campo ---

## `regra`: o campo `premio` do lugar. `uma_vez` = o que só sai na primeira vez ainda vale. Devolve o que dizer na tela.
const NO_FEMININO := {"comum": "comum", "magico": "mágica", "raro": "rara", "lendario": "lendária"}


func dar(regra: Dictionary, uma_vez: bool) -> String:
	if regra.has("reforco"):
		var dele: Dictionary = Classe.atual()["reforco"]
		if dele["faz"] == "fio":
			luta.dar_gume(float(dele["pct"]), float(dele["dura_s"]))
			return dele["ganhou"]
		if luta.pode_ter_elite():
			if luta.contas() >= luta.contas_maximas:
				_dar_lugar()
			var l := luta.nascer_lacaio(luta.frade.position + luta.frade.global_basis.z * 1.4, luta.frade.position, true)
			luta.lacaios.append(l)
			Eventos.contas_mudaram.emit(luta.contas())
			Eventos.lacaio_erguido.emit(l.position)
			return dele["ganhou"]
		regra = regra["se_ja_ha_dois"]
	if regra.has("se_esgotar") and not uma_vez:
		return "você sai com o escudo cheio"
	if regra.has("se_esgotar"):
		regra = regra["se_esgotar"]
	if regra.has("fio"):
		luta.dar_gume(float(regra["fio"]["pct"]), float(regra["fio"]["dura_s"]))
		return TextosDosLugares.do_fio("ganhou")
	if regra.has("vida_maxima"):
		luta.heroi.vida_fixa += int(regra["vida_maxima"])
		luta.heroi.mudou.emit()
		return "+%d de vida máxima para sempre" % int(regra["vida_maxima"])
	var item := sortear(regra["raridade_minima"], regra.get("encaixe", ""))
	largar(item, luta.frade.position)
	return "peça %s: %s" % [NO_FEMININO[item["raridade"]], Itens.nome(item)]


## Contas cheias: o emprestado sai; sem emprestado, o comum de menos vida.
func _dar_lugar() -> void:
	if luta.dispensar_emprestado():
		return
	var fora: Lacaio = null
	for l: Lacaio in luta.lacaios:
		if not l.elite and (fora == null or l.vida < fora.vida):
			fora = l
	if fora:
		luta.perder_lacaio(fora)
		fora.remove_from_group(Lutador.GRUPO)
		fora.desistir(0.6)


# --- desenho ---

## O que se vê de uma peça caída. Sem peça, serve de ensaio.
static func desenhar(raridade: String, item := {}) -> Node3D:
	return PecaNoChao.new(raridade, item)
