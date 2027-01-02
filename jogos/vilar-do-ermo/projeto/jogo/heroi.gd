class_name Heroi
extends RefCounted
## O que o herói tem e é, fora da luta: nível, pontos, o que escreveu na árvore, peças vestidas e bolsa.
## Todo número que cresce sai daqui; a luta só pergunta. Números em rpg.json; o que é da classe, em classes/<id>.json; a conta, em `Conta`.

signal mudou
signal subiu(nivel: int)

const FATIA := 2
const NADA: Dictionary = {}

var nivel := 1
var xp := 0
var pontos := 0
## O que está escrito na árvore: {nó: grau comprado}. O 1º grau que vem de graça não se escreve, mas conta: {estilhaco: 2} custou 1.
var nos: Dictionary = {}
## Habilidade emprestada no marco, antes de gastar o ponto. "" = nenhuma.
var provando := ""
## [espaço, habilidade] que saiu da barra para dar lugar à que ele prova.
var _emprestou: Array = []
var equipado: Dictionary = {}
var bolsa: Array[Dictionary] = []
## O baú do mosteiro: só se abre lá.
var bau: Array[Dictionary] = []
var ouro := 0
var ferro := 0
## O Livro de poderes: {poder: a melhor sorte já vista}. Entra ao desmanchar uma Lendária ou ao gravar por cima dela, e nunca se gasta.
var livro: Dictionary = {}
## O primeiro prêmio de cidade já lhe ensinou os dois poderes recusados. Save de antes da regra não tem a marca: ensina no próximo prêmio.
var livro_ensinado := false
## A árvore mudou com ele já feito: o jogo diz-lho uma vez, e abre-lha.
var arvore_nova := false
## Os tipos de arma que já lhe passaram pelas mãos.
var armas_vistas: Array[String] = []
## Cidades que já eram dele antes de haver Lendárias: cada uma ainda lhe deve uma escolha, no Santuário do mosteiro.
var a_escolher: Array[String] = []
## Fração de moeda que ainda não fez uma: 2 x 1,3 por queda acaba por dar a conta certa.
var _troco := 0.0
## Peças que entraram na bolsa desde a última vez que ele a abriu.
var novas := 0
## Vida máxima que não vem de nível nem de peça: vilas expulsas, velas da ermida.
var vida_fixa := 0
## Contas que as cidades deram. Só sobe: cidade perdida não leva a conta embora.
## De um save antigo: quantas contas a mais ele já tinha. Nunca perde nenhuma.
var contas_ganhas := 0
## Cidades que já pagaram a conta dele. Tomar de novo a mesma não paga outra vez.
var ja_tomou: Array[String] = []
var classe := Classe.inicial():
	set(v):
		classe = v
		_c = Classe.de(v)
## A habilidade de cada espaço da barra, na ordem da classe. "" = vazio.
var espacos: Array[String] = []
## Parados no valor inicial até o Inverno.
var atributos: Dictionary = {}
## Quedas longe de chão frio: cheia, ele pode soltar o Transbordo. Não se perde.
var fome := 0
## O melhor que já fez de cada coisa ("nomes" = num Transbordo só).
var recordes: Dictionary = {}
## As Ondas, por herói: o degrau que pode jogar, a partida que ainda lhe deve prêmio ({} = nenhuma) e o último chefe.
var ondas: Dictionary = ondas_de_novo()
## Vitórias em cada masmorra, os pontos de Firmar por gastar e a partida que ficou por acabar.
var masmorras: Dictionary = masmorras_de_novo()
## Quantos Tormentos o jogo já lhe disse que se abriram. Quais estão abertos diz o degrau: isto só serve para avisar uma vez.
var tormento_aberto := 0
## As builds que ele guardou (`Builds`), a última que usou (-1 = nenhuma) e a marca mais alta que já se deu a uma peça.
var builds: Array[Dictionary] = []
var build_de_agora := -1
var marca_mais_alta := 0
## Bônus que vêm da luta e mudam a toda hora: {campo: pontos percentuais}. Quem cuida da luta os põe.
var do_momento: Dictionary = {}
## Efeitos das peças, da árvore e das joias.
var registro := Registro.new()
## Peças que este jogo não sabe ler (nome mudou, versão mais nova): esperam aqui, nunca somem.
var guardadas: Array = []
var _r: Dictionary = Dados.tabela("rpg")
var _o: Dictionary = Dados.tabela("ouro")
var _c: Dictionary = Classe.atual()
var _atributos: Dictionary = Dados.tabela("combate")["atributos"]


func _init() -> void:
	for e: Dictionary in _c["espacos"]:
		espacos.append(e["habilidade"])
	for a: String in _atributos["lista"]:
		atributos[a] = int(_atributos["comeca_em"])
	mudou.connect(ligar_poderes)


# --- classe ---

## A ficha da classe: modelo, corpo, recurso, arma e habilidades.
func da_classe() -> Dictionary:
	return _c


func habilidades() -> Dictionary:
	return _c["habilidades"]


## A habilidade do espaço `i`, ou "" se ele está vazio.
func no_espaco(i: int) -> String:
	return espacos[i] if i >= 0 and i < espacos.size() else ""


## Como ele bate: a ficha do tipo de arma vestida. Sem tipo na peça, a da classe.
func arma() -> Dictionary:
	var tipo := Itens.tipo(equipado["arma"]) if equipado.has("arma") else ""
	return Dados.tabela("armas").get(tipo, Dados.tabela("armas")[_c["arma"]])


## O elemento do golpe: o da peça, senão o do tipo de arma. Vazio = osso.
func elemento_da_arma() -> String:
	var da_peca: String = equipado["arma"].get("elemento", "") if equipado.has("arma") else ""
	var do_tipo: String = arma()["elemento"]
	if da_peca == "" and do_tipo != "" and not mao_fria().is_empty():  # Mão Fria: até o Tenebrário sopra gelo
		return "frio"
	return da_peca if da_peca != "" else do_tipo


# --- números ---

## Tudo o que soma num campo, cada coisa com a sua parte da conta e o seu tipo.
## Dano a mais por uns minutos, ganho num lugar do campo. Quem o conta é a `Jornada`.
var fio_pct := 0.0


func fontes(campo: String) -> Array[Dictionary]:
	return (Conta.uma_vez([self, campo], _fontes.bind(campo)) as Array[Dictionary]).duplicate()


func _fontes(campo: String) -> Array[Dictionary]:
	var saida: Array[Dictionary] = []
	_por(saida, "nivel", float(_r["nivel"]["por_nivel"].get(campo, 0.0)) * (nivel - 1))
	_por(saida, "conta_alem", float(_r["exercito"]["conta_alem_do_teto"].get(campo, 0.0)) * contas_alem())
	for e: String in equipado:
		_por(saida, "peca", Itens.valor(equipado[e], campo))
	for a: String in atributos:
		var alem := atributo(a) - int(_atributos["comeca_em"])
		_por(saida, "atributo", float((_atributos["lista"][a]["ponto"] as Dictionary).get(campo, 0.0)) * alem)
	_da_arvore(saida, campo)
	_por(saida, "poder", float(do_momento.get(campo, 0.0)))
	if campo == "dano_pct":
		_por(saida, "bencao", fio_pct)
	_teto_das_passivas(saida, campo)
	saida.append_array(registro.fontes(campo))
	return saida


## Um dos quatro primários, com o que o principal da classe sobe sozinho.
func atributo(a: String) -> int:
	var sobe: Dictionary = _atributos["principal_sobe"]
	var do_nivel := nivel / int(sobe["a_cada_niveis"]) * int(sobe["soma"]) if a == _c["atributo_principal"] else 0
	return mini(int(atributos[a]) + do_nivel, int(_atributos["teto"]))


## Alguns campos têm um teto só para o que vem da árvore e das peças: o que passa dele sai das últimas fontes.
func _teto_das_passivas(em: Array[Dictionary], campo: String) -> void:
	var resta := float((Dados.tabela("combate")["tetos"]["passivas"] as Dictionary).get(campo, INF))
	for f in em:
		if f["de"] in ["arvore", "peca"]:
			f["pct"] = minf(float(f["pct"]), resta)
			resta -= float(f["pct"])


## Os graus do Golpe e as Especializações mudam a base; os graus de Os mortos se erguem entram na parte da árvore.
func _da_arvore(em: Array[Dictionary], campo: String) -> void:
	match campo:
		"dano_pct":
			_por(em, "caminho", Arvore.valor("golpe", "golpe_dano_pct", grau("golpe")) + float(muda("golpe_forte").get("golpe_dano_pct", 0.0)) - dos_caminhos("golpe_menos_pct"))
		"lacaio_dano_pct":
			_por(em, "arvore", Arvore.valor("erguer", campo, grau("erguer")))
			_por(em, "caminho", dos_caminhos(campo))
		"lacaio_vida_pct":
			_por(em, "arvore", Arvore.valor("erguer", campo, grau("erguer")))
			_por(em, "caminho", -float(muda("mortos_depressa").get("lacaio_vida_menos_pct", 0.0)))
		"critico_chance_pct":
			_por(em, "arvore", float(muda("golpe_critico").get(campo, 0.0)))


## O que faz crescer as habilidades: nível e peças como no golpe; na árvore, só o que é delas.
func fontes_de_habilidade() -> Array[Dictionary]:
	var saida := fontes("dano_pct").filter(func(f: Dictionary) -> bool: return f["de"] not in ["arvore", "caminho", "atributo"])
	saida.append_array(fontes("habilidade_pct"))
	return saida


func _por(em: Array[Dictionary], de: String, quanto: float) -> void:
	if quanto != 0.0:
		em.append(Conta.fonte(de, quanto))


## Quanto se soma num campo, já com o teto dele.
func soma(campo: String) -> float:
	return Conta.uma_vez([self, campo, "soma"], func() -> float: return Conta.campo(campo, fontes(campo)))


func vezes(campo: String) -> float:
	return 1.0 + soma(campo) / 100.0


## Contas acima das iniciais: as que o nível dá, ou as que ele já tinha num save de quando as cidades as davam.
func contas_a_mais() -> int:
	var n := 0
	for q: float in _r["exercito"]["conta_no_nivel"]:
		n += int(nivel >= int(q))
	return maxi(n, contas_ganhas)


func contas() -> int:
	return mini(int(_r["exercito"]["contas_iniciais"]) + contas_a_mais(), int(_r["exercito"]["teto_contas"]))


func contas_alem() -> int:
	return maxi(int(_r["exercito"]["contas_iniciais"]) + contas_a_mais() - int(_r["exercito"]["teto_contas"]), 0)


## A cidade caiu nas mãos dele.
func anotar_a_cidade(lugar: String) -> void:
	if lugar not in ja_tomou:
		ja_tomou.append(lugar)


func vida_maxima() -> int:
	return roundi((int(_c["vida"]) + vida_fixa + roundi(soma("vida_maxima"))) * vezes("vida_maxima_pct"))


func mana_maxima() -> int:
	return int(_c["recurso"]["maximo"]) + roundi(soma("mana_maxima"))


func dano() -> int:
	return roundi(Conta.fechar(float(_c["dano_base"]), fontes("dano_pct")))


func chance_de_critico() -> float:
	var c: Dictionary = Dados.tabela("combate")["critico"]
	return minf(float(c["chance_base_pct"]) + soma("critico_chance_pct"), float(c["chance_teto_pct"]))


## A do golpe da arma: a Varinha soma a dela.
func chance_no_golpe() -> float:
	return minf(chance_de_critico() + float(arma().get("critico_chance_pct", 0.0)), float(Dados.tabela("combate")["critico"]["chance_teto_pct"]))


## Quanto um crítico dele, ou dos lacaios, bate a mais.
func dano_de_critico() -> float:
	var c: Dictionary = Dados.tabela("combate")["critico"]
	return minf(float(c["dano_base_pct"]) + soma("critico_dano_pct"), float(c["dano_teto_pct"]))


## Quanto do dano recebido não chega: armadura, passivas e, se `guarda`, a Guarda. Multiplicam entre si, com um teto só.
func menos_dano(guarda := false) -> float:
	var passa := 1.0 - soma("reducao_dano_pct") / 100.0
	var a := soma("armadura")
	passa *= 1.0 - a / (a + float(Dados.tabela("combate")["armadura_meio"]))
	if guarda:
		passa *= 1.0 - float(Dados.tabela("regras")["vida"]["guarda"]["menos_dano_pct"]) / 100.0
	return minf((1.0 - passa) * 100.0, float(Dados.tabela("combate")["tetos"]["campos"]["reducao_dano_pct"]))


## A arma na mão dá Guarda ao acertar de perto?
func tem_guarda() -> bool:
	return float(arma()["golpe"]["alcance"]) <= float(Dados.tabela("regras")["vida"]["guarda"]["arma_ate_m"])


## Quanta mana o golpe que acerta enche.
func mana_do_golpe() -> float:
	var da_arvore := 100.0 + float(muda("golpe_mana").get("mana_golpe_pct", 0.0)) - dos_caminhos("mana_menos_pct")
	return float(arma()["mana"]) * maxf(da_arvore, float(Arvore.regras()["mana_do_golpe_minima_pct"])) / 100.0 * vezes("geracao_de_mana_pct")


## O que ele soma aos estados que põe: as linhas de Duração.
func nos_estados(_id: String) -> Dictionary:
	return {"dura_vezes": vezes("duracao_pct")}


# --- experiência ---

func xp_para_subir() -> int:
	var c: Dictionary = _r["nivel"]["xp_para_subir"]
	return roundi(float(c["base"]) * pow(nivel, float(c["expoente"])))


func no_topo() -> bool:
	return nivel >= int(_r["nivel"]["maximo"])


## O que sobrou do arredondar: quarenta quedas pequenas não podem perder quarenta metades.
var _resto_de_xp := 0.0


## Devolve o que entrou, já com os bônus. No topo não há onde a pôr: vira ouro.
func ganhar_xp(quanto: float) -> int:
	if no_topo():
		_virar_ouro(quanto * vezes("xp_e_ouro_pct"))
		return 0
	var certo := quanto * vezes("xp_e_ouro_pct") + _resto_de_xp
	var ganho := floori(certo + 0.001)
	_resto_de_xp = maxf(certo - ganho, 0.0)
	xp += ganho
	var antes := nivel
	while not no_topo() and xp >= xp_para_subir():
		xp -= xp_para_subir()
		nivel += 1
		pontos += Arvore.pontos_no(nivel) - Arvore.pontos_no(nivel - 1)
		subiu.emit(nivel)
	if no_topo():
		_virar_ouro(xp)
		xp = 0
	if nivel != antes:  # só a experiência não muda número nenhum: vestir tudo outra vez a cada queda pesava
		mudou.emit()
	return ganho


func _virar_ouro(experiencia: float) -> void:
	ganhar_ouro(experiencia / float(_r["nivel"]["no_topo_exp_por_ouro"]))


## Morrer custa parte do que já andou neste nível; nunca desce de nível.
func perder_xp_da_morte() -> int:
	var perda := floori(xp * float(_r["morte"]["perde_xp_do_nivel_atual_pct"]) / 100.0)
	xp -= perda
	mudou.emit()
	return perda


# --- a árvore ---

## Dá para usar: está aprendida (com ponto, de graça ou por uma peça), ou emprestada para provar.
func aberta(habilidade: String) -> bool:
	return int(habilidades()[habilidade]["fatia"]) <= FATIA and (habilidade == provando or not Arvore.existe(habilidade) or grau(habilidade) > 0)


## As da barra que já se usam, na ordem.
func abertas() -> Array[String]:
	var saida: Array[String] = []
	for h in espacos:
		if h != "" and aberta(h):
			saida.append(h)
	return saida


## A Suprema que ele já pode usar. "" = ainda nenhuma.
func ultimate() -> String:
	for u in Classe.supremas(_c):
		if u != "" and aberta(u):
			return u
	return ""


## O grau com que ele a usa: o comprado e o que uma peça soma. A peça também abre a que ele não aprendeu, se o nível dela já abriu.
func grau(id: String) -> int:
	return comprado(id) + de_peca(id)


## O grau que é dele, sem peça: o que os pontos pagaram e o que vem de graça.
func comprado(id: String) -> int:
	return int(nos[id]) if nos.has(id) else (Arvore.de_graca(id) if Arvore.existe(id) else 0)


## O que as peças vestidas somam a uma habilidade (linha "grau_<habilidade>"), até ao teto dela. A Suprema não tem.
func de_peca(id: String) -> int:
	if equipado.is_empty() or not Arvore.existe(id):
		return 0
	var teto := int(Arvore.item(id).get("de_peca", 0))
	if teto == 0 or nivel < Arvore.nivel(id):
		return 0
	var n := 0.0
	for e: String in equipado:
		n += Itens.valor(equipado[e], "grau_" + id)
	return mini(roundi(n), teto)


## Está comprado até onde os pontos chegam.
func cheio(id: String) -> bool:
	return comprado(id) >= int(Arvore.item(id)["graus"])


func tem(id: String) -> bool:
	return nos.has(id)


## Os números de uma escolha ou Especialização escrita. {} = não a tem.
func muda(id: String) -> Dictionary:
	return Arvore.item(id)["muda"] if nos.has(id) else NADA


## As escolhas escritas de uma habilidade, na ordem dos ramos: os ajustes primeiro, a transformação por fim.
func escolhas_de(habilidade: String) -> Array[String]:
	return Arvore.escolhas(habilidade).filter(tem)


## A escolha escrita neste ramo. "" = nenhuma.
func no_ramo(habilidade: String, ramo: String) -> String:
	for id in Arvore.escolhas(habilidade, ramo):
		if nos.has(id):
			return id
	return ""


## As Especializações, pela ordem em que as escolheu.
func caminhos() -> Array[String]:
	var saida: Array[String] = []
	for id: String in nos:
		if Arvore.item(id)["tipo"] == "caminho":
			saida.append(id)
	return saida


## O que as Especializações somam juntas neste campo.
func dos_caminhos(campo: String) -> float:
	var soma_deles := 0.0
	for id in caminhos():
		soma_deles += float(Arvore.item(id)["muda"].get(campo, 0.0))
	return soma_deles


## Mão Fria: como corre a lâmina. {} = golpe comum.
func mao_fria() -> Dictionary:
	var dela := muda("voto_mao_fria")
	return (_c["mao_fria"] as Dictionary).merged(dela, true) if not dela.is_empty() else NADA


func custo(id: String) -> int:
	return int(Arvore.item(id)["custo"])


## Pontos postos na árvore, sem contar `fora`.
func gastos(fora := "") -> int:
	var n := 0
	for id: String in nos:
		if id != fora:
			n += custo(id) * (int(nos[id]) - Arvore.de_graca(id))
	return n


## Os pontos que estão neste nó e, se é uma habilidade, nas escolhas dela.
func vale(id: String) -> int:
	var n := custo(id) * (int(nos[id]) - Arvore.de_graca(id))
	for e in escolhas_de(id):
		n += custo(e)
	return n


## O que está escrito no lugar que este nó pede: a outra escolha do mesmo ramo, a Especialização da mesma família, ou a última
## escolhida quando já não cabe outra; a outra Suprema. "" = nada.
func no_lugar_de(id: String) -> String:
	var i := Arvore.item(id)
	var outro := ""
	if i.has("ramo"):
		outro = no_ramo(i["de"], i["ramo"])
	elif i["tipo"] == "caminho" and not nos.has(id):
		var tenho := caminhos()
		for c in tenho:
			if Arvore.item(c)["familia"] == i["familia"]:
				outro = c
		if outro == "" and not tenho.is_empty() and tenho.size() >= Arvore.especializacoes_no(nivel):
			outro = tenho[-1]
	elif i["tipo"] == "ultimate" and not nos.has(id):  # só se leva uma Suprema
		for u in Classe.supremas(_c):
			if nos.has(u):
				outro = u
	return outro if outro != id else ""


## O que falta para escrever mais um grau, em palavras. "" = pode. `pode_refazer`: só fora da luta se troca o que já está escrito.
func falta_para(id: String, pode_refazer := true) -> String:
	var i := Arvore.item(id)
	if cheio(id):
		return "Já está completo"
	if nivel < Arvore.nivel(id):
		return "Abre no nível %d" % Arvore.nivel(id)
	if i.has("de") and comprado(i["de"]) < 1:
		return "Aprenda antes: %s" % Arvore.item(i["de"])["nome"]
	var sai := no_lugar_de(id)
	if sai != "" and not pode_refazer:
		return "Para trocar por este, saia da luta"
	if pontos + (vale(sai) if sai != "" else 0) < custo(id):
		return "Você não tem ponto: suba de nível"
	return ""


## Escreve um grau. A escolha do mesmo ramo e a Especialização que saem do lugar devolvem o ponto.
func escrever(id: String, pode_refazer := true) -> bool:
	if not Arvore.existe(id) or falta_para(id, pode_refazer) != "":
		return false
	var sai := no_lugar_de(id)
	if sai != "":
		pontos += vale(sai)
		for e in escolhas_de(sai):
			nos.erase(e)
		nos.erase(sai)
	pontos -= custo(id)
	nos[id] = comprado(id) + 1
	if provando == id:
		provando = ""
	_por_na_barra_se_couber(id)
	mudou.emit()
	return true


## O que falta para devolver um ponto deste nó. "" = pode.
func falta_para_tirar(id: String, pode_refazer := true) -> String:
	if not nos.has(id):
		return "Não há ponto seu aqui"
	return "" if pode_refazer else "Para tirar, saia da luta"


## Devolve um grau. Tirar o de aprender leva com ele as escolhas da habilidade, e ela sai da barra.
func tirar_grau(id: String, pode_refazer := true) -> bool:
	if falta_para_tirar(id, pode_refazer) != "":
		return false
	var fica := int(nos[id]) - 1
	pontos += custo(id)
	if fica > Arvore.de_graca(id):
		nos[id] = fica
	else:
		nos.erase(id)
	if comprado(id) < 1:
		for e in escolhas_de(id):
			pontos += custo(e)
			nos.erase(e)
	_arrumar_a_barra()
	mudou.emit()
	return true


## Página em branco: todos os pontos voltam, sem custo.
func raspar() -> int:
	var n := gastos()
	pontos += n
	nos.clear()
	provando = ""
	_arrumar_a_barra()
	mudou.emit()
	return n


## A árvore e a barra de uma build no lugar das de agora. Os pontos são os mesmos: o que não cabe no nível dele volta para a mão.
func trocar_a_arvore(quais: Dictionary, barra: Array) -> void:
	provar("")
	var total := pontos + gastos()
	pontos = 0
	_repor_nos(quais)
	for id: String in nos.keys().slice(0).filter(func(x: String) -> bool: return Arvore.item(x).has("de")) + nos.keys():  # custo que subiu desde então: saem primeiro as escolhas
		if gastos() > total:
			nos.erase(id)
	pontos = total - gastos()
	for i in espacos.size():
		var h: String = barra[i] if i < barra.size() else ""
		espacos[i] = h if h != "" and i < Arvore.espacos(nivel) and habilidades().has(h) and aberta(h) and not Classe.e_suprema(h) and h not in espacos.slice(0, i) else ""
	_arrumar_a_barra()


## Usar uma habilidade que o nível já abriu, antes de gastar o ponto. "" = acabou a prova.
func provar(habilidade: String) -> void:
	if habilidade == provando or habilidade != "" and (grau(habilidade) > 0 or nivel < Arvore.nivel(habilidade)):
		return
	if not _emprestou.is_empty() and espacos[_emprestou[0]] == provando:  # devolve o lugar a quem estava nele
		espacos[_emprestou[0]] = _emprestou[1]
	_emprestou = []
	provando = habilidade
	if habilidade == "":
		_arrumar_a_barra()
	else:
		_por_na_barra_se_couber(habilidade)
		if habilidade not in espacos:  # barra cheia: o último espaço à mostra
			var ultimo := Arvore.espacos(nivel) - 1
			_emprestou = [ultimo, espacos[ultimo]]
			espacos[ultimo] = habilidade
	mudou.emit()


## Leva uma habilidade num espaço da barra. Se já estava noutro, os dois trocam.
func levar(habilidade: String, i: int) -> bool:
	if i < 0 or i >= Arvore.espacos(nivel) or not habilidades().has(habilidade) or not aberta(habilidade) or Classe.e_suprema(habilidade):
		return false
	var antes := espacos.find(habilidade)
	if antes >= 0:
		espacos[antes] = espacos[i]
	espacos[i] = habilidade
	mudou.emit()
	return true


## Quantas habilidades de ferir ele leva: com muitas, cada uma demora mais a voltar.
func quantas_de_ferir() -> int:
	return Conta.uma_vez([self, "de_ferir"], func() -> int: return abertas().filter(de_ferir).size())


static func de_ferir(habilidade: String) -> bool:
	return Arvore.existe(habilidade) and Arvore.item(habilidade)["tipo"] == "habilidade" and "fere" in Arvore.item(habilidade)["papel"]


func demora_a_mais(habilidade: String) -> float:
	var v: Array = Dados.tabela("combate")["muitas_de_ferir"]["recarga_vezes"]
	return float(v[mini(quantas_de_ferir(), v.size() - 1)]) if de_ferir(habilidade) else 1.0


## Com muitas de ferir na barra, a principal, que não tem recarga, custa mais mana.
func principal_custa_vezes() -> float:
	var n := quantas_de_ferir()
	var v: Array = Dados.tabela("combate")["muitas_de_ferir"]["principal_mana_vezes"]
	var cara: Dictionary = Arvore.regras()["principal_mais_cara"]
	return maxf(float(v[mini(n, v.size() - 1)]), float(cara["mana_vezes"]) if n >= int(cara["com_quantas_de_ferir"]) else 1.0)


## Sai da barra o que ele já não tem; o que é da classe volta ao seu espaço, se estiver vazio.
func _arrumar_a_barra() -> void:
	for i in espacos.size():
		if espacos[i] != "" and not aberta(espacos[i]):
			espacos[i] = ""
	for i in espacos.size():
		var dela: String = _c["espacos"][i]["habilidade"]
		if espacos[i] == "" and dela != "" and dela not in espacos and aberta(dela):
			espacos[i] = dela


## Habilidade nova entra sozinha num espaço vazio. Barra cheia: ele escolhe.
func _por_na_barra_se_couber(id: String) -> void:
	if Arvore.item(id)["tipo"] != "habilidade" or id in espacos:
		return
	for i in Arvore.espacos(nivel):
		if espacos[i] == "" or not aberta(espacos[i]):
			espacos[i] = id
			return


# --- peças ---

func poder_vestido(encaixe: String) -> int:
	return int(equipado[encaixe]["poder"]) if equipado.has(encaixe) else 0


# --- poderes lendários ---

## O poder mexe numa habilidade? Os outros mexem no golpe ou nos corpos, que todos têm.
func _da_habilidade(id: String) -> bool:
	return habilidades().has(Poderes.de(id)["muda"])


## Ou mexe num tipo de arma, e só trabalha com ela na mão?
func _da_arma(id: String) -> bool:
	return Dados.tabela("armas").has(Poderes.de(id)["muda"])


## Já lhe passou pelas mãos uma arma deste tipo?
func ja_viu_arma(tipo: String) -> bool:
	return tipo in armas_vistas


## O nível dele já abre o que o poder muda.
func abre_o_poder(id: String) -> bool:
	if _da_arma(id):
		return ja_viu_arma(Poderes.de(id)["muda"])
	return not _da_habilidade(id) or nivel >= Arvore.nivel(Poderes.de(id)["muda"])


## O poder trabalha agora: o que ele muda está na barra.
func serve_o_poder(id: String) -> bool:
	if _da_arma(id):
		return equipado.has("arma") and Itens.tipo(equipado["arma"]) == Poderes.de(id)["muda"]
	return not _da_habilidade(id) or Poderes.de(id)["muda"] in abertas()


## O que falta para o poder trabalhar, em palavras. "" = nada.
func porque_dorme(id: String) -> String:
	if _da_arma(id) and not serve_o_poder(id):
		return "Dorme: só com um %s na mão" % Dados.tabela("armas")[Poderes.de(id)["muda"]]["nome"]
	return "" if serve_o_poder(id) else "Dorme sem %s na barra" % habilidades()[Poderes.de(id)["muda"]]["nome"]


## Já o tem: no Livro, no corpo, na bolsa ou no baú.
func ja_tem_o_poder(id: String) -> bool:
	return livro.has(id) or (equipado.values() + bolsa + bau).any(func(i: Dictionary) -> bool: return Poderes.da_peca(i) == id)


## {poder: a melhor sorte entre as peças vestidas}. O mesmo em duas peças vale uma vez, pelo melhor número.
func poderes_vestidos() -> Dictionary:
	var saida := {}
	for item: Dictionary in equipado.values():
		var id := Poderes.da_peca(item)
		if id != "":
			saida[id] = maxf(float(saida.get(id, 0.0)), Poderes.sorte_da_peca(item))
	return saida


## Liga no registro os poderes vestidos que servem à barra e desliga os outros. O que não mudou fica como está: o relógio dele não recomeça.
func ligar_poderes() -> void:
	for i: Dictionary in equipado.values() + bolsa + bau:
		if i["encaixe"] == "arma" and Itens.tipo(i) not in armas_vistas:
			armas_vistas.append(Itens.tipo(i))
	var quer := {}
	var tem := poderes_vestidos()
	for id: String in tem:
		if serve_o_poder(id):
			quer[Poderes.LIGADO + id] = Poderes.efeito(id, tem[id])
	for l: Dictionary in registro.ligados.duplicate():
		if String(l["id"]).begins_with(Poderes.LIGADO) and quer.get(l["id"], {}) != l["efeito"]:
			registro.desligar(l["id"])
	for id: String in quer:
		if not registro.ligado(id):
			registro.ligar(id, quer[id])
	Conta.esquecer()


## Escreve um poder no Livro. Devolve se ele ganhou com isso: era novo, ou melhor do que o que lá estava.
func aprender(id: String, sorte: float) -> bool:
	if livro.has(id) and float(livro[id]) >= sorte:
		return false
	livro[id] = sorte
	return true


func cabe_na_bolsa() -> bool:
	return bolsa.size() < int(_o["bolsa"])


func cabe_no_bau() -> bool:
	return bau.size() < int(_o["bau"])


func guardar(item: Dictionary) -> bool:
	if not cabe_na_bolsa():
		return false
	bolsa.append(item)
	novas += 1
	mudou.emit()
	return true


## Ele abriu a bolsa: já não há peça nova.
func ver_a_bolsa() -> void:
	novas = 0
	mudou.emit()


## Veste a peça da bolsa; a que estava no corpo vai para o lugar dela.
func vestir(i: int) -> void:
	if i < 0 or i >= bolsa.size():
		return
	var novo := bolsa[i]
	var encaixe: String = novo["encaixe"]
	if equipado.has(encaixe):
		bolsa[i] = equipado[encaixe]
	else:
		bolsa.remove_at(i)
	novo.erase("sucata")
	equipado[encaixe] = novo
	novas = maxi(novas - 1, 0)
	mudou.emit()


## Onde a peça está num monte, pela própria e não por uma igual. -1 = não está.
static func onde_esta(item: Dictionary, monte: Array[Dictionary]) -> int:
	for i in monte.size():
		if is_same(monte[i], item):
			return i
	return -1


## Quantas peças desta armadura ele veste.
func do_conjunto(familia: String) -> int:
	return equipado.values().filter(func(q: Dictionary) -> bool: return q["encaixe"] != "arma" and q["familia"] == familia).size()


## O efeito das três peças desta armadura. {} = não veste três.
func com_3(familia: String) -> Dictionary:
	var r := Dados.tabela("conjuntos")
	return r["da"][familia] if do_conjunto(familia) >= int(r["pecas"]) else {}


func vestida(item: Dictionary) -> bool:
	return equipado.values().any(func(q: Dictionary) -> bool: return is_same(q, item))


## Pode sair para sempre (vender, desmanchar)? Só a que está na bolsa e não está trancada.
func pode_sair(item: Dictionary) -> bool:
	return onde_esta(item, bolsa) >= 0 and not Itens.trancada(item)


## Tira da bolsa uma peça que pode sair.
func tirar(item: Dictionary) -> bool:
	if not pode_sair(item):
		return false
	bolsa.remove_at(onde_esta(item, bolsa))
	novas = mini(novas, bolsa.size())
	mudou.emit()
	return true


## As que os botões de muitas levam: da bolsa, até esta raridade, sem as trancadas nem as de uma build guardada. `sucata`: e as que ele marcou, seja qual for a raridade.
func soltas_ate(raridade: String, sucata := false) -> Array[Dictionary]:
	var ordem: Array = (Dados.tabela("pecas")["raridades"] as Dictionary).keys()
	return bolsa.filter(func(i: Dictionary) -> bool: return not Itens.trancada(i) and Builds.com_a_peca(self, i).is_empty() and ((sucata and Itens.e_sucata(i)) or ordem.find(i["raridade"]) <= ordem.find(raridade)))


func trancar(item: Dictionary, sim: bool) -> void:
	if sim:
		item["trancada"] = true
		item.erase("sucata")
	else:
		item.erase("trancada")
	mudou.emit()


## Marca ou desmarca para o malho. A que era de guardar deixa de estar trancada.
func marcar_sucata(item: Dictionary, sim: bool) -> void:
	if sim:
		item["sucata"] = true
		item.erase("trancada")
	else:
		item.erase("sucata")
	mudou.emit()


## Da bolsa para o baú, ou do baú para a bolsa.
func mudar_de_monte(item: Dictionary) -> bool:
	var i := onde_esta(item, bolsa)
	if i >= 0 and cabe_no_bau():
		bolsa.remove_at(i)
		bau.append(item)
		novas = mini(novas, bolsa.size())
	else:
		i = onde_esta(item, bau)
		if i < 0 or not cabe_na_bolsa():
			return false
		bau.remove_at(i)
		bolsa.append(item)
	mudou.emit()
	return true


## Do chão para o baú, sem passar pela bolsa. Baú cheio: a Lendária entra na mesma, e a Rara vira `rende` de Ferro, o de a desmanchar.
func receber_no_bau(item: Dictionary, rende: int) -> void:
	if cabe_no_bau() or item["raridade"] == "lendario":
		bau.append(item)
	else:
		ganhar_ferro(rende)
	mudou.emit()


## Por encaixe; dentro dele, a mais rara e a de mais Poder primeiro.
func ordenar(monte: Array[Dictionary]) -> void:
	monte.sort_custom(func(a: Dictionary, b: Dictionary) -> bool:
		var nota := func(i: Dictionary) -> int: return Itens.ENCAIXES.find(i["encaixe"]) * 10000 - Itens.pontos(i) * 1000 - int(i["poder"])
		return nota.call(a) < nota.call(b))
	mudou.emit()


# --- ouro e Ferro ---

func ganhar_ouro(quanto: float) -> void:
	_troco += quanto
	var inteiro := floori(_troco + 0.001)
	_troco -= inteiro
	ouro = clampi(ouro + inteiro, 0, int(_o["maximo"]))


func ganhar_ferro(quanto: int) -> void:
	ferro = clampi(ferro + quanto, 0, int(_o["maximo"]))


func pode_pagar(o: int, f := 0) -> bool:
	return ouro >= o and ferro >= f


func pagar(o: int, f := 0) -> bool:
	if not pode_pagar(o, f):
		return false
	ouro -= o
	ferro -= f
	return true


# --- guardar ---

func to_dict() -> Dictionary:
	return {"nivel": nivel, "xp": xp, "pontos": pontos, "nos": nos.duplicate(),
		"equipado": equipado.duplicate(true), "bolsa": bolsa.duplicate(true), "bau": bau.duplicate(true), "ouro": ouro, "ferro": ferro, "vida_fixa": vida_fixa, "contas_ganhas": contas_ganhas,
		"ja_tomou": ja_tomou.duplicate(), "classe": classe, "espacos": espacos.duplicate(), "atributos": atributos.duplicate(), "guardadas": guardadas.duplicate(true), "fome": fome, "recordes": recordes.duplicate(), "livro": livro.duplicate(), "livro_ensinado": livro_ensinado, "arvore_nova": arvore_nova, "armas_vistas": armas_vistas.duplicate(), "a_escolher": a_escolher.duplicate(), "ondas": ondas.duplicate(true), "masmorras": masmorras.duplicate(true), "tormento_aberto": tormento_aberto,
		"builds": builds.duplicate(true), "build_de_agora": build_de_agora, "marca_mais_alta": marca_mais_alta}


## O degrau mais alto que ele pode jogar: os de baixo contam como vencidos, e são eles que abrem os Tormentos.
func degrau_aberto() -> int:
	return maxi(int(ondas.get("degrau_aberto", 1)), 1)


static func ondas_de_novo() -> Dictionary:
	return {"degrau_aberto": 1, "partida": {}, "ultimo_chefe": "", "apresentado": false}


## O que veio do save, campo a campo: o que não serve fica no padrão, e uma partida torta não paga nada.
static func _ondas_de(d: Variant) -> Dictionary:
	var saida := ondas_de_novo()
	if not d is Dictionary:
		return saida
	saida.merge(d, true)
	saida["degrau_aberto"] = maxi(int(d["degrau_aberto"]), 1) if d.get("degrau_aberto") is float or d.get("degrau_aberto") is int else 1
	saida["ultimo_chefe"] = d["ultimo_chefe"] if d.get("ultimo_chefe") is String else ""
	saida["apresentado"] = d["apresentado"] if d.get("apresentado") is bool else false
	var p: Dictionary = d["partida"] if d.get("partida") is Dictionary else {}
	var certa := ["degrau", "onda", "almas"].all(func(k: String) -> bool: return p.get(k) is float or p.get(k) is int)
	saida["partida"] = {}
	if certa:
		saida["partida"] = {"degrau": maxi(int(p["degrau"]), 1), "onda": maxi(int(p["onda"]), 1), "almas": clampi(int(p["almas"]), 0, 999)}
		if p.get("baus") is bool and p["baus"]:
			(saida["partida"] as Dictionary).merge({"abriu": _inteiro_de(p.get("abriu")), "chefe_s": _inteiro_de(p.get("chefe_s")), "baus": true, "venceu": p.get("venceu") is bool and p["venceu"], "abertos": (p["abertos"] as Array).duplicate() if p.get("abertos") is Array else []})
	return saida


static func masmorras_de_novo() -> Dictionary:
	return {"vitorias": {}, "firmeza": 0, "ultima_regra": "", "ultima_ordem": -1, "ultima": "", "partida": {}, "guardadas": {}}


## Save de antes não o tem; torto, uma partida a mais não abre nem paga nada.
static func _masmorras_de(d: Variant) -> Dictionary:
	var saida := masmorras_de_novo()
	if not d is Dictionary:
		return saida
	saida.merge(d, true)
	saida["vitorias"] = {}
	for k: Variant in d["vitorias"] if d.get("vitorias") is Dictionary else {}:
		if k is String:
			saida["vitorias"][k] = _inteiro_de(d["vitorias"][k])
	saida["firmeza"] = _inteiro_de(d.get("firmeza"))
	saida["ultima_ordem"] = clampi(int(d["ultima_ordem"]), -1, SorteDaMasmorra.ORDENS.size() - 1) if d.get("ultima_ordem") is float or d.get("ultima_ordem") is int else -1
	saida["ultima_regra"] = d["ultima_regra"] if d.get("ultima_regra") is String else ""
	saida["ultima"] = d["ultima"] if d.get("ultima") is String else ""
	saida["partida"] = _partida_de(d.get("partida"))
	saida["guardadas"] = {}
	for k: Variant in d["guardadas"] if d.get("guardadas") is Dictionary else {}:
		var outra := _partida_de(d["guardadas"][k])
		if k is String and outra.get("qual", "") == k and k != saida["partida"].get("qual", "") and not outra["bau"]:
			saida["guardadas"][k] = outra
	return saida


## Uma partida a meio, com tudo o que tem de ter; torta, vazia.
static func _partida_de(d: Variant) -> Dictionary:
	var p: Dictionary = d if d is Dictionary else {}
	if p.get("qual") is String and Dados.tabela("masmorras").get(p["qual"]) is Dictionary:
		var salas: Array = Dados.tabela("masmorras")[p["qual"]].get("salas", [])
		if not salas.is_empty():
			return {"qual": p["qual"], "semente": _inteiro_de(p.get("semente")), "regras": (p["regras"] as Array).filter(func(r: Variant) -> bool: return r is String and Dados.tabela("masmorras")["regras"].has(r)) if p.get("regras") is Array else [], "sala": mini(_inteiro_de(p.get("sala")), salas.size() - 1),
				"ordem": mini(_inteiro_de(p.get("ordem")), SorteDaMasmorra.ORDENS.size() - 1), "espelho": p.get("espelho") is bool and p["espelho"], "listas": _inteiro_de(p.get("listas")), "quedas_aqui": _inteiro_de(p.get("quedas_aqui")), "ofereceu": p.get("ofereceu") is bool and p["ofereceu"],
				"quedas": _inteiro_de(p.get("quedas")), "bau": p.get("bau") is bool and p["bau"], "pontos": mini(_inteiro_de(p.get("pontos")), 100), "pagos": (p["pagos"] as Array).filter(func(k: Variant) -> bool: return k is String) if p.get("pagos") is Array else []}
	return {}


static func _inteiro_de(v: Variant) -> int:
	return maxi(int(v), 0) if v is float or v is int else 0


func from_dict(d: Dictionary) -> void:
	if Classe.existe(d.get("classe", "")):
		classe = d["classe"]
	var salvos: Array = d.get("espacos", [])
	for i in mini(salvos.size(), espacos.size()):  # nome que não existe mais: o espaço fica vazio
		espacos[i] = salvos[i] if habilidades().has(salvos[i]) and salvos[i] not in espacos.slice(0, i) and not Classe.e_suprema(salvos[i]) else ""
	for a: String in d.get("atributos", {}):
		if atributos.has(a) and (d["atributos"][a] is float or d["atributos"][a] is int):
			atributos[a] = clampi(int(d["atributos"][a]), int(_atributos["comeca_em"]), int(_atributos["teto"]))
	nivel = clampi(int(d.get("nivel", 1)), 1, int(_r["nivel"]["maximo"]))
	xp = maxi(int(d.get("xp", 0)), 0)
	pontos = maxi(int(d.get("pontos", 0)), 0)
	vida_fixa = int(d.get("vida_fixa", 0))
	contas_ganhas = maxi(int(d.get("contas_ganhas", 0)), 0)
	fome = clampi(int(d.get("fome", 0)), 0, int(Dados.tabela("eventos")["fome"]["cheia"]))
	recordes = (d.get("recordes", {}) as Dictionary).duplicate()
	ondas = _ondas_de(d.get("ondas"))
	masmorras = _masmorras_de(d.get("masmorras"))
	tormento_aberto = maxi(int(d.get("tormento_aberto", 0)), 0)
	builds = Builds.do_save(d.get("builds"))
	build_de_agora = clampi(int(d.get("build_de_agora", -1)), -1, builds.size() - 1)
	marca_mais_alta = maxi(int(d.get("marca_mais_alta", 0)), 0)
	ja_tomou.assign((d.get("ja_tomou", []) as Array).map(func(x: Variant) -> String: return str(x)))
	livro = {}
	for id: Variant in d.get("livro", {}):
		if Poderes.existe(id) and (d["livro"][id] is float or d["livro"][id] is int):
			livro[id] = clampf(float(d["livro"][id]), 0.0, 1.0)
	livro_ensinado = bool(d.get("livro_ensinado", false))
	arvore_nova = bool(d.get("arvore_nova", false))
	armas_vistas.assign((d.get("armas_vistas", []) as Array).filter(func(x: Variant) -> bool: return x is String and Dados.tabela("armas").has(x)))
	a_escolher.assign((d.get("a_escolher", []) as Array).map(func(x: Variant) -> String: return str(x)))
	_repor_nos(d.get("nos", {}))
	ouro = clampi(int(d.get("ouro", 0)), 0, int(_o["maximo"]))
	ferro = clampi(int(d.get("ferro", 0)), 0, int(_o["maximo"]))
	equipado = {}
	bolsa = []
	bau = []
	guardadas = []
	for e: String in d.get("equipado", {}):
		var peca: Variant = d["equipado"][e]
		if Itens.serve(peca) and peca["encaixe"] == e:
			equipado[e] = peca
		else:
			guardadas.append(peca)
	for item: Variant in d.get("bolsa", []):
		if Itens.serve(item):
			bolsa.append(item)
		else:
			guardadas.append(item)
	for item: Variant in d.get("bau", []):
		if Itens.serve(item):
			bau.append(item)
		else:
			guardadas.append(item)
	for item: Variant in d.get("guardadas", []):  # a que voltou a ter nome volta para a bolsa
		if Itens.serve(item) and cabe_na_bolsa():
			bolsa.append(item)
		else:
			guardadas.append(item)
	mudou.emit()


## Ponto gasto acima do máximo ou no que não cabe (fechado pelo nível, segunda escolha do ramo) volta para a mão, e o que não existe
## apaga-se. Quem tinha menos do que o nível dá fica com o que o nível dá: ponto perdido por um nome que mudou aparece outra vez.
func _repor_nos(salvos: Dictionary) -> void:
	nos = {}
	provando = ""
	var ids := salvos.keys().filter(func(id: Variant) -> bool: return Arvore.existe(id) and (salvos[id] is int or salvos[id] is float))
	ids.sort_custom(func(a: String, b: String) -> bool: return not Arvore.item(a).has("de") and Arvore.item(b).has("de"))  # primeiro as habilidades, depois as escolhas delas
	for id: String in ids:
		var n := maxi(int(salvos[id]), 0)
		var i := Arvore.item(id)
		var cabe := nivel >= Arvore.nivel(id) and no_lugar_de(id) == "" and (not i.has("de") or comprado(i["de"]) > 0)
		var fica := mini(n, int(i["graus"])) if cabe else Arvore.de_graca(id)
		if cabe and fica > Arvore.de_graca(id):
			nos[id] = fica
		pontos += maxi(n - fica, 0) * custo(id)
	pontos = maxi(pontos, Arvore.pontos_no(nivel) - gastos())
	_arrumar_a_barra()
