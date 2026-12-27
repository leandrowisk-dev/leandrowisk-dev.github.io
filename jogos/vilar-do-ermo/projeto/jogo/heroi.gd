class_name Heroi
extends RefCounted
## O que o herói tem e é, fora da luta: nível, pontos, o que escreveu na árvore, peças vestidas e bolsa.
## Todo número que cresce sai daqui; a luta só pergunta. Números em rpg.json; o que é da classe, em classes/<id>.json; a conta, em `Conta`.

signal mudou
signal subiu(nivel: int)

const FATIA := 2
## Campos que a passiva diz sem gaveta (os outros vêm em `arvore` ou `soma`).
const SOLTOS: Array[String] = ["critico_chance_pct", "critico_dano_pct"]

var nivel := 1
var xp := 0
var pontos := 0
## O que está escrito na árvore: {nó: grau}. O grau que vem de graça com o nível não se escreve, mas conta: {avancar: 2} custou 1.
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
## Bônus que vêm da luta e mudam a toda hora: {campo: pontos percentuais}, da parte da árvore. Quem cuida da luta os põe.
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
	if da_peca == "" and do_tipo != "" and regra_do_caminho().has("atravessa"):  # Mão Fria: até o Tenebrário sopra gelo
		return "frio"
	return da_peca if da_peca != "" else do_tipo


# --- números ---

## Tudo o que soma num campo, cada coisa com a sua parte da conta e o seu tipo.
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
	for id: String in nos:
		var i := Arvore.item(id)
		if i.has("regra"):
			_do_caminho(saida, campo, i["regra"])
		var e: Dictionary = i.get("efeito", {})
		_por(saida, "arvore", (float((e.get("arvore", {}) as Dictionary).get(campo, 0.0)) + float((e.get("soma", {}) as Dictionary).get(campo, 0.0)) + float(e.get(campo, 0.0) if campo in SOLTOS else 0.0)) * int(nos[id]))
	_por(saida, "arvore", float(do_momento.get(campo, 0.0)))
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


## O Caminho muda a base: o golpe da Procissão vale 65%, e assim por diante.
func _do_caminho(em: Array[Dictionary], campo: String, regra: Dictionary) -> void:
	match campo:
		"lacaio_dano_pct":
			_por(em, "caminho", (float(regra.get("lacaio_dano_vezes", 1.0)) - 1.0) * 100.0)
		"dano_pct":
			_por(em, "caminho", (float(regra.get("golpe_vezes", 1.0)) - 1.0) * 100.0)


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
	return float(arma()["mana"]) * float(regra_do_caminho().get("golpe_gera_vezes", 1.0)) * vezes("geracao_de_mana_pct")


## O que ele soma aos estados que põe: linhas de Duração e as passivas de cada um.
func nos_estados(id: String) -> Dictionary:
	var fere := id in ["queimadura", "sangramento"]
	var mais := {"dura_vezes": vezes("duracao_pct")}
	if fere:
		mais["vezes"] = 1.0 + da_passiva("lume_que_dura" if id == "queimadura" else "lasca_fina", id + "_pct") / 100.0
	if id == "sangramento" and cheio("lasca_fina"):
		mais["pilha"] = int(Arvore.item("lasca_fina")["efeito"]["no_ultimo"]["pilha"])
	if id == "congelamento":
		mais["mais_s"] = da_passiva("gelo_grosso", "congelamento_s")
	return mais


# --- experiência ---

func xp_para_subir() -> int:
	var c: Dictionary = _r["nivel"]["xp_para_subir"]
	return roundi(float(c["base"]) * pow(nivel, float(c["expoente"])))


func no_topo() -> bool:
	return nivel >= int(_r["nivel"]["maximo_fatia_2"])


## O que sobrou do arredondar: quarenta quedas pequenas não podem perder quarenta metades.
var _resto_de_xp := 0.0


## Devolve o que entrou, já com os bônus.
func ganhar_xp(quanto: float) -> int:
	if no_topo():
		return 0
	var certo := quanto * vezes("xp_e_ouro_pct") + _resto_de_xp
	var ganho := floori(certo + 0.001)
	_resto_de_xp = maxf(certo - ganho, 0.0)
	xp += ganho
	var antes := nivel
	while not no_topo() and xp >= xp_para_subir():
		xp -= xp_para_subir()
		nivel += 1
		pontos += int(_r["nivel"]["por_nivel"]["pontos"])
		subiu.emit(nivel)
	if no_topo():
		xp = 0
	if nivel != antes:  # só a experiência não muda número nenhum: vestir tudo outra vez a cada queda pesava
		mudou.emit()
	return ganho


## Morrer custa parte do que já andou neste nível; nunca desce de nível.
func perder_xp_da_morte() -> int:
	var perda := floori(xp * float(_r["morte"]["perde_xp_do_nivel_atual_pct"]) / 100.0)
	xp -= perda
	mudou.emit()
	return perda


# --- a árvore ---

## Dá para usar: o nível abriu e, se não vem de graça, está escrita (ou emprestada no marco).
func aberta(habilidade: String) -> bool:
	var h: Dictionary = habilidades()[habilidade]
	return int(h["fatia"]) <= FATIA and nivel >= int(h["nivel"]) and (habilidade == provando or not Arvore.existe(habilidade) or grau(habilidade) > 0)


## As da barra que já se usam, na ordem.
func abertas() -> Array[String]:
	var saida: Array[String] = []
	for h in espacos:
		if h != "" and aberta(h):
			saida.append(h)
	return saida


## A Ultimate que ele já pode usar. "" = ainda nenhuma.
func ultimate() -> String:
	var u: String = _c["ultimate"]["habilidade"]
	return u if u != "" and aberta(u) else ""


## O grau de um nó, contando o que vem de graça com o nível.
func grau(id: String) -> int:
	if nos.has(id):
		return int(nos[id])
	return Arvore.de_graca(id) if Arvore.existe(id) and nivel >= Arvore.nivel(id) else 0


func cheio(id: String) -> bool:
	return nos.has(id) and int(nos[id]) >= int(Arvore.item(id)["graus"])


## O número de uma passiva, já vezes o grau. 0 = não está escrita.
func da_passiva(id: String, campo: String) -> float:
	return float(Arvore.item(id)["efeito"].get(campo, 0.0)) * int(nos[id]) if nos.has(id) else 0.0


## O que a passiva dá a mais no último grau: o que está em `muda` (ou no `faz` pedido). Vazio = ainda não.
func do_ultimo_grau(id: String, faz := "muda") -> Dictionary:
	return Arvore.item(id)["efeito"]["no_ultimo"]["faz"][0][faz] if cheio(id) else {}


## "" = nenhum.
func caminho() -> String:
	for id: String in nos:
		if Arvore.item(id)["tipo"] == "caminho":
			return id
	return ""


func regra_do_caminho() -> Dictionary:
	var c := caminho()
	return Arvore.item(c)["regra"] if c != "" else {}


## A variação escrita desta habilidade. "" = nenhuma.
func variacao(habilidade: String) -> String:
	for id: String in nos:
		if Arvore.item(id).get("de", "") == habilidade:
			return id
	return ""


func custo(id: String) -> int:
	return int(Arvore.item(id)["custo"])


## Pontos postos na árvore, sem contar `fora`.
func gastos(fora := "") -> int:
	var n := 0
	for id: String in nos:
		if id != fora:
			n += custo(id) * (int(nos[id]) - Arvore.de_graca(id))
	return n


## O que está escrito no lugar que este nó pede: o outro Caminho, ou a outra variação da mesma habilidade. "" = nada.
func no_lugar_de(id: String) -> String:
	var i := Arvore.item(id)
	var outro := caminho() if i["tipo"] == "caminho" else (variacao(i["de"]) if i["tipo"] == "variacao" else "")
	return outro if outro != id else ""


## O que falta para escrever mais um grau, em palavras. "" = pode. `pode_refazer`: só fora da luta se troca o que já está escrito.
func falta_para(id: String, pode_refazer := true) -> String:
	var i := Arvore.item(id)
	if cheio(id):
		return "Já está completo"
	if nivel < Arvore.nivel(id):
		return "Abre no nível %d" % Arvore.nivel(id)
	for outro: String in i["pede"]:
		if grau(outro) < int(i["pede"][outro]):
			return "Escreva antes: %s" % Arvore.item(outro)["nome"]
	var sai := no_lugar_de(id)
	var postos := gastos() - (custo(sai) if sai != "" else 0)
	if postos < int(i["gastos"]):
		var n := int(i["gastos"]) - postos
		return "Gaste antes mais %d %s na árvore" % [n, "pontos" if n > 1 else "ponto"]
	if sai != "" and not pode_refazer:
		return "Para trocar por este, saia da luta"
	if pontos + (custo(sai) if sai != "" else 0) < custo(id):
		return "Você não tem ponto: suba de nível"
	return ""


## Escreve um grau. Caminho e variação tomam o lugar do que havia, e o ponto dele volta.
func escrever(id: String, pode_refazer := true) -> bool:
	if not Arvore.existe(id) or falta_para(id, pode_refazer) != "":
		return false
	var sai := no_lugar_de(id)
	if sai != "":
		pontos += custo(sai) * int(nos[sai])
		nos.erase(sai)
	pontos -= custo(id)
	nos[id] = grau(id) + 1
	if provando == id:
		provando = ""
	_por_na_barra_se_couber(id)
	mudou.emit()
	return true


## Página em branco: todos os pontos voltam, sem custo.
func raspar() -> int:
	var n := gastos()
	pontos += n
	nos.clear()
	provando = ""
	_barra_da_classe()
	mudou.emit()
	return n


## Usar uma habilidade que o nível já abriu, antes de gastar o ponto. "" = acabou a prova.
func provar(habilidade: String) -> void:
	if habilidade == provando or habilidade != "" and (grau(habilidade) > 0 or nivel < Arvore.nivel(habilidade)):
		return
	if not _emprestou.is_empty() and espacos[_emprestou[0]] == provando:  # devolve o lugar a quem estava nele
		espacos[_emprestou[0]] = _emprestou[1]
	_emprestou = []
	provando = habilidade
	if habilidade == "":
		_barra_da_classe()
	else:
		_por_na_barra_se_couber(habilidade)
		if habilidade not in espacos:  # barra cheia: o último espaço à mostra
			var ultimo := Arvore.espacos(nivel) - 1
			_emprestou = [ultimo, espacos[ultimo]]
			espacos[ultimo] = habilidade
	mudou.emit()


## Leva uma habilidade num espaço da barra. Se já estava noutro, os dois trocam.
func levar(habilidade: String, i: int) -> bool:
	if i < 0 or i >= Arvore.espacos(nivel) or not habilidades().has(habilidade) or not aberta(habilidade):
		return false
	var antes := espacos.find(habilidade)
	if antes >= 0:
		espacos[antes] = espacos[i]
	espacos[i] = habilidade
	mudou.emit()
	return true


## Quantas habilidades de ferir ele leva: com muitas, cada uma demora mais a voltar.
func quantas_de_ferir() -> int:
	return abertas().filter(de_ferir).size()


static func de_ferir(habilidade: String) -> bool:
	return Arvore.existe(habilidade) and Arvore.item(habilidade)["tipo"] == "habilidade" and "fere" in Arvore.item(habilidade).get("papel", [])


func demora_a_mais(habilidade: String) -> float:
	var v: Array = Dados.tabela("combate")["muitas_de_ferir"]["recarga_vezes"]
	return float(v[mini(quantas_de_ferir(), v.size() - 1)]) if de_ferir(habilidade) else 1.0


## Com muitas de ferir na barra, a principal, que não tem recarga, custa mais mana.
func principal_custa_vezes() -> float:
	var v: Array = Dados.tabela("combate")["muitas_de_ferir"]["principal_mana_vezes"]
	return float(v[mini(quantas_de_ferir(), v.size() - 1)])


## A barra sem habilidade que ele já não tem.
func _barra_da_classe() -> void:
	var da_classe_: Array = (_c["espacos"] as Array).map(func(e: Dictionary) -> String: return e["habilidade"])
	for i in espacos.size():
		if espacos[i] != "" and nivel >= int(habilidades()[espacos[i]]["nivel"]) and not aberta(espacos[i]):
			espacos[i] = ""
			for h: String in da_classe_:
				if h not in espacos:
					espacos[i] = h
					break


## Habilidade nova entra sozinha num espaço vazio, ou no de uma que o nível ainda não abriu. Barra cheia: ele escolhe.
func _por_na_barra_se_couber(id: String) -> void:
	if Arvore.item(id)["tipo"] != "habilidade" or id in espacos:
		return
	for i in Arvore.espacos(nivel):
		if espacos[i] == "" or not aberta(espacos[i]):
			espacos[i] = id
			return


## O próximo nó de uma build pronta que os pontos de agora escrevem. "" = nenhum.
func proximo_da_build(build: String, pode_refazer := true) -> String:
	var quer := {}
	for id: String in Arvore.builds()[build]["arvore"]:
		quer[id] = int(quer.get(id, Arvore.de_graca(id))) + 1
		if grau(id) < int(quer[id]) and falta_para(id, pode_refazer) == "":
			return id
	return ""


## Escreve de uma build pronta tudo o que os pontos alcançam e leva as habilidades dela. Devolve quantos pontos pôs.
func escrever_build(build: String, pode_refazer := true) -> int:
	var antes := pontos
	var id := proximo_da_build(build, pode_refazer)
	while id != "" and pontos > 0:
		escrever(id, pode_refazer)
		id = proximo_da_build(build, pode_refazer)
	var barra: Array = Arvore.builds()[build]["barra"]
	for i in barra.size():
		if aberta(barra[i]):
			levar(barra[i], i)
	return antes - pontos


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
	return not _da_habilidade(id) or nivel >= int(habilidades()[Poderes.de(id)["muda"]]["nivel"])


## O poder trabalha agora: o que ele muda está na barra.
func serve_o_poder(id: String) -> bool:
	if _da_arma(id):
		return equipado.has("arma") and Itens.tipo(equipado["arma"]) == Poderes.de(id)["muda"]
	return not _da_habilidade(id) or Poderes.de(id)["muda"] in abertas()


## O que falta para o poder trabalhar, em palavras. "" = nada.
func porque_dorme(id: String) -> String:
	if _da_arma(id) and not serve_o_poder(id):
		return "Dorme: só com um %s na mão" % Dados.tabela("armas")[Poderes.de(id)["muda"]]["nome"]
	return "" if serve_o_poder(id) else "Dorme: %s não está na barra" % habilidades()[Poderes.de(id)["muda"]]["nome"]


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


## As que os botões de muitas levam: da bolsa, até esta raridade, sem as trancadas.
func soltas_ate(raridade: String) -> Array[Dictionary]:
	var ordem: Array = (Dados.tabela("pecas")["raridades"] as Dictionary).keys()
	return bolsa.filter(func(i: Dictionary) -> bool: return not Itens.trancada(i) and ordem.find(i["raridade"]) <= ordem.find(raridade))


func trancar(item: Dictionary, sim: bool) -> void:
	if sim:
		item["trancada"] = true
	else:
		item.erase("trancada")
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
		"ja_tomou": ja_tomou.duplicate(), "classe": classe, "espacos": espacos.duplicate(), "atributos": atributos.duplicate(), "guardadas": guardadas.duplicate(true), "fome": fome, "recordes": recordes.duplicate(), "livro": livro.duplicate(), "livro_ensinado": livro_ensinado, "armas_vistas": armas_vistas.duplicate(), "a_escolher": a_escolher.duplicate()}


func from_dict(d: Dictionary) -> void:
	if Classe.existe(d.get("classe", "")):
		classe = d["classe"]
	var salvos: Array = d.get("espacos", [])
	for i in mini(salvos.size(), espacos.size()):
		if habilidades().has(salvos[i]) and (salvos[i] == espacos[i] or salvos[i] not in espacos.slice(0, i)):  # nome que não existe mais: o espaço volta ao da classe
			espacos[i] = salvos[i]
	for a: String in d.get("atributos", {}):
		if atributos.has(a) and (d["atributos"][a] is float or d["atributos"][a] is int):
			atributos[a] = clampi(int(d["atributos"][a]), int(_atributos["comeca_em"]), int(_atributos["teto"]))
	nivel = clampi(int(d.get("nivel", 1)), 1, int(_r["nivel"]["maximo_fatia_2"]))
	xp = maxi(int(d.get("xp", 0)), 0)
	pontos = maxi(int(d.get("pontos", 0)), 0)
	vida_fixa = int(d.get("vida_fixa", 0))
	contas_ganhas = maxi(int(d.get("contas_ganhas", 0)), 0)
	fome = clampi(int(d.get("fome", 0)), 0, int(Dados.tabela("eventos")["fome"]["cheia"]))
	recordes = (d.get("recordes", {}) as Dictionary).duplicate()
	ja_tomou.assign((d.get("ja_tomou", []) as Array).map(func(x: Variant) -> String: return str(x)))
	livro = {}
	for id: Variant in d.get("livro", {}):
		if Poderes.existe(id) and (d["livro"][id] is float or d["livro"][id] is int):
			livro[id] = clampf(float(d["livro"][id]), 0.0, 1.0)
	livro_ensinado = bool(d.get("livro_ensinado", false))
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


## Ponto gasto no que não existe mais, acima do máximo ou que não cabe (segundo Caminho, segunda variação) volta para a mão.
func _repor_nos(salvos: Dictionary) -> void:
	nos = {}
	provando = ""
	for id: String in salvos:
		if not (salvos[id] is int or salvos[id] is float):
			continue
		var n := maxi(int(salvos[id]), 0)
		var cabe := Arvore.existe(id) and no_lugar_de(id) == "" and nivel >= Arvore.nivel(id)
		var fica := mini(n, int(Arvore.item(id)["graus"])) if cabe else (Arvore.de_graca(id) if Arvore.existe(id) else 0)
		if cabe and fica > Arvore.de_graca(id):
			nos[id] = fica
		pontos += maxi(n - fica, 0) * (custo(id) if Arvore.existe(id) else 1)
	_barra_da_classe()
