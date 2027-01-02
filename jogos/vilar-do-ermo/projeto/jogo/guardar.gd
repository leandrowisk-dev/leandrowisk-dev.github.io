class_name Guardar
extends RefCounted
## O save (user://mundo.json, a versão está em rpg.json): heróis de um lado, mundos do outro. Grava ao lado e troca, guarda o anterior,
## migra os antigos em fila e nunca apaga o que não entende.
##
## O resto do jogo só conhece a partida: o dicionário de `Jornada.to_dict()`, mais `conselhos` e `venceu`.
## `arrumar` põe a partida no formato do arquivo; `da_partida` faz o caminho de volta.

enum Situacao { VAZIO, ABERTO, MIGRADO, RECUPERADO, ESTRAGADO, MAIS_NOVO }

const H1 := "h1"
## Os lugares de herói na tela de início, e o nome de quem nasce em cada um.
const LUGARES: Array[String] = ["h1", "h2", "h3"]
const DO_CODIGO := "ERMO1-"
## Um código não abre nada maior do que isto.
const MAIOR_CODIGO := 8 * 1024 * 1024
## O que anda com o herói de um mundo para outro.
const DO_EXERCITO: Array[String] = ["lacaios", "emprestados", "elites"]
## O que é do mundo inteiro, e não de uma região.
const DO_MUNDO: Array[String] = ["tempo", "mortes", "evento", "rasto", "saco", "dificuldade", "banca", "mosteiro"]
## O tipo de cada campo da partida. Valor de outro tipo é jogado fora e vale o padrão de quem lê.
const TIPOS := {"semente": 0, "marco": "", "destino": "", "tempo": 0, "mortes": 0, "usados": [], "lugares": {}, "gume": [], "escudo": 0, "elites": 0,
	"comecou": false, "quedas": 0, "lacaios": 0, "emprestados": 0, "noticias": {}, "pendente": {}, "conquistas": {},
	"conselhos": [], "venceu": false, "evento": {}, "rasto": {}, "saco": {}, "dificuldade": "", "quedas_em": {}, "ofertas": [], "banca": {}, "mosteiro": {}, "foram_ao_bau": 0}
const TIPOS_DO_HEROI := {"nivel": 0, "xp": 0, "pontos": 0, "nos": {}, "equipado": {}, "bolsa": [], "vida_fixa": 0, "contas_ganhas": 0,
	"ja_tomou": [], "atributos": {}, "classe": "", "espacos": [], "guardadas": [], "fome": 0, "recordes": {}, "bau": [], "ouro": 0, "ferro": 0,
	"livro": {}, "livro_ensinado": false, "arvore_nova": false, "a_escolher": [], "recarga_da_ultimate": 0, "armas_vistas": [], "ondas": {}, "masmorras": {}, "tormento_aberto": 0,
	"builds": [], "build_de_agora": 0, "marca_mais_alta": 0}
const TIPOS_DO_MUNDO := {"quarteiroes": {}, "habito": "", "forcas": {}, "visitas": {}, "nevoa": "", "abertas": []}

## Como foi a última leitura: a abertura conta para o jogador.
static var situacao := Situacao.VAZIO
## O arquivo é de um jogo mais novo que este: nada é gravado por cima.
static var trancado := false
## O arquivo como foi lido: campo que este jogo não conhece volta para ele ao gravar.
static var _lido: Dictionary = {}


static func existe() -> bool:
	return FileAccess.file_exists(_r()["arquivo"]) or FileAccess.file_exists(_r()["anterior"])


static func gravar(partida: Dictionary) -> void:
	if trancado:
		return
	_escrever(arrumar(partida, _lido))
	Eventos.jogo_salvo.emit()


static func _escrever(d: Dictionary) -> void:
	var arquivo: String = _r()["arquivo"]
	var arq := FileAccess.open(arquivo + ".novo", FileAccess.WRITE)
	if arq == null:
		push_error("Não consegui salvar: %s" % error_string(FileAccess.get_open_error()))
		return
	arq.store_string(JSON.stringify(d))
	arq.close()
	if FileAccess.file_exists(arquivo):
		DirAccess.rename_absolute(arquivo, _r()["anterior"])
	DirAccess.rename_absolute(arquivo + ".novo", arquivo)
	_lido = d


## A partida salva, já no formato de hoje, ou vazio. Se o arquivo não abre, vale o anterior, de instantes antes.
static func ler() -> Dictionary:
	situacao = Situacao.VAZIO
	trancado = false
	_lido = {}
	for caminho: String in [_r()["arquivo"], _r()["anterior"]]:
		if not FileAccess.file_exists(caminho):
			continue
		var j := JSON.new()
		var cru: Dictionary = j.data if j.parse(FileAccess.get_file_as_string(caminho)) == OK and j.data is Dictionary else {}
		var versao := _inteiro(cru.get("versao"), 0)
		if versao > int(_r()["versao"]):
			situacao = Situacao.MAIS_NOVO
			trancado = true
			return {}
		var d := migrar(cru)
		if not d.is_empty():
			if versao < int(_r()["versao"]):
				DirAccess.copy_absolute(caminho, String(_r()["copia_da_versao"]) % versao)
			situacao = Situacao.RECUPERADO if situacao == Situacao.ESTRAGADO else (Situacao.MIGRADO if versao < int(_r()["versao"]) else Situacao.ABERTO)
			_lido = d
			return da_partida(d)
		if caminho == _r()["arquivo"]:
			DirAccess.rename_absolute(caminho, _r()["copia_do_ilegivel"])
		situacao = Situacao.ESTRAGADO
	return {}


static func apagar() -> void:
	for caminho: String in [_r()["arquivo"], _r()["anterior"]]:
		if FileAccess.file_exists(caminho):
			DirAccess.remove_absolute(caminho)
	trancado = false
	_lido = {}


# --- três heróis no mesmo arquivo ---

## Como se chama o herói de um lugar que ainda não tem nome gravado: quem a classe diz que é.
static func nome_de(id: String) -> String:
	var nomes: Array = Classe.atual()["cara"]["nomes"]
	return nomes[clampi(LUGARES.find(id), 0, nomes.size() - 1)]


## O herói da vez: o último que se jogou.
static func atual() -> String:
	return _lido.get("heroi", H1)


## Quem há, para a tela de início: {id: {nome, nivel, onde, tempo, dificuldade, vencidas, heroi}}. Lugar sem herói não aparece.
static func resumos() -> Dictionary:
	var saida := {}
	for id in LUGARES:
		if not _tem(_lido, id):
			continue
		var h: Dictionary = _lido["herois"][id]
		var m: Dictionary = _lido["mundos"][id]
		var regiao: Dictionary = m["regioes"][m["regiao"]]
		var marco := String(regiao.get("marco", "")) if regiao.get("marco") is String else ""
		var forcas: Variant = regiao["mundo"].get("forcas")
		saida[id] = {"nome": h["nome"] if h.get("nome") is String else nome_de(id), "nivel": _inteiro(h.get("nivel"), 1), "onde": _nome_do_lugar(marco.get_slice("/", 0)), "tempo": float(_inteiro(m.get("tempo"), 0)),
			"dificuldade": Dificuldade.que_vale(m.get("dificuldade"), _inteiro((h.get("ondas") as Dictionary).get("degrau_aberto"), 1) if h.get("ondas") is Dictionary else 1), "vencidas": (forcas as Dictionary).size() if forcas is Dictionary else 0,
			"heroi": _so(h.duplicate(true), TIPOS_DO_HEROI)}
	return saida


static func _nome_do_lugar(id: String) -> String:
	for r: Dictionary in Dados.tabela("mundo")["regioes"]:
		for l: Dictionary in r.get("lugares", []):
			if l["id"] == id:
				return l["nome"]
	return "São Romão"


static func _tem(d: Dictionary, id: String) -> bool:
	return _serve(d.merged({"heroi": id}, true))


## Passa a jogar com este. Devolve a partida dele, ou vazio se o lugar está livre: a próxima gravação escreve ali.
static func trocar_para(id: String) -> Dictionary:
	_lido["heroi"] = id
	return da_partida(_lido) if _tem(_lido, id) else {}


## Só este sai; os outros ficam como estão.
static func apagar_heroi(id: String) -> void:
	if trancado or not _tem(_lido, id):
		return
	var d := _lido.duplicate(true)
	for monte: String in ["herois", "mundos"]:
		d[monte].erase(id)
	var ficam := LUGARES.filter(func(l: String) -> bool: return _tem(d, l))
	if ficam.is_empty():
		apagar()
		_lido = {"heroi": id}
		return
	d["heroi"] = ficam[0]
	_escrever(d)


## O herói inteiro, e o mundo dele, num texto que se copia. As letras do fim conferem se veio inteiro.
static func codigo_de(id: String) -> String:
	if not _tem(_lido, id):
		return ""
	var so := {"versao": _lido.get("versao", int(_r()["versao"])), "heroi": H1, "herois": {H1: (_lido["herois"][id] as Dictionary).merged({"nome": resumos()[id]["nome"]}, true)}, "mundos": {H1: _lido["mundos"][id]}, "conselhos": _lido.get("conselhos", [])}
	var texto := Marshalls.raw_to_base64(JSON.stringify(so).to_utf8_buffer().compress(FileAccess.COMPRESSION_GZIP))
	return DO_CODIGO + texto + "-" + texto.md5_text().left(6)


## Põe o herói de um código neste lugar, se estiver livre. "" = feito; se não, o que correu mal, para se ler.
static func trazer(codigo: String, id: String) -> String:
	if trancado:
		return "O salvo deste aparelho é de um jogo mais novo. Atualize primeiro."
	if _tem(_lido, id):
		return "Este lugar já tem um herói."
	var limpo := ""
	for parte in codigo.split(" ", false):  # a mensagem por onde passou pode tê-lo partido em linhas
		limpo += parte.strip_edges().replace("\n", "").replace("\r", "").replace("\t", "")
	if limpo == "":
		return "Copie primeiro o código e toque aqui outra vez."
	var partes := limpo.trim_prefix(DO_CODIGO).split("-")
	if not limpo.begins_with(DO_CODIGO) or partes.size() != 2 or partes[0].md5_text().left(6) != partes[1]:
		return "O código não veio inteiro. Copie-o do começo ao fim."
	var cru: Variant = JSON.parse_string(Marshalls.base64_to_raw(partes[0]).decompress_dynamic(MAIOR_CODIGO, FileAccess.COMPRESSION_GZIP).get_string_from_utf8())
	if not cru is Dictionary:
		return "O código não veio inteiro. Copie-o do começo ao fim."
	if _inteiro(cru.get("versao"), 0) > int(_r()["versao"]):
		return "O código é de um jogo mais novo. Atualize este primeiro."
	var d := migrar(cru)
	if d.is_empty():
		return "Este código não tem um herói que eu conheça."
	var novo := _lido.duplicate(true)
	for monte: String in ["herois", "mundos"]:
		if not novo.get(monte) is Dictionary:
			novo[monte] = {}
		novo[monte][id] = d[monte][d["heroi"]]
	novo["heroi"] = id
	novo["versao"] = int(_r()["versao"])
	if not novo.get("conselhos") is Array:
		novo["conselhos"] = d.get("conselhos", [])
	_escrever(novo)
	return ""


# --- migração: uma função por salto, em fila ---

## O save de qualquer versão no formato de hoje, ou vazio se não dá para entender.
static func migrar(cru: Dictionary) -> Dictionary:
	var d := cru.duplicate(true)
	if _inteiro(d.get("versao"), 0) < 3:
		d = _de_2_para_3(d)
	if _inteiro(d.get("versao"), 0) == 3 and d.get("herois") is Dictionary:
		_de_3_para_4(d)
	if _inteiro(d.get("versao"), 0) == 4 and d.get("herois") is Dictionary:
		_de_4_para_5(d)
	if _inteiro(d.get("versao"), 0) == 5 and d.get("herois") is Dictionary:
		_de_5_para_6(d)
	if _inteiro(d.get("versao"), 0) == 6 and d.get("herois") is Dictionary:
		_de_6_para_7(d)
	if _inteiro(d.get("versao"), 0) == 7 and d.get("herois") is Dictionary:
		_de_7_para_8(d)
	if _inteiro(d.get("versao"), 0) == 8 and d.get("herois") is Dictionary:
		_de_8_para_9(d)
	if _inteiro(d.get("versao"), 0) == 9 and d.get("herois") is Dictionary:
		_de_9_para_10(d)
	if _inteiro(d.get("versao"), 0) == 10 and d.get("herois") is Dictionary:
		_de_10_para_11(d)
	if _inteiro(d.get("versao"), 0) == 11 and d.get("herois") is Dictionary:
		_de_11_para_12(d)
	if _inteiro(d.get("versao"), 0) == 12 and d.get("herois") is Dictionary:
		_de_12_para_13(d)
	if _inteiro(d.get("versao"), 0) == 13 and d.get("herois") is Dictionary:
		_de_13_para_14(d)
	if _inteiro(d.get("versao"), 0) == 14 and d.get("herois") is Dictionary:
		_de_14_para_15(d)
	return d if _serve(d) else {}


## O conteúdo de um save de qualquer versão, já como partida (testes e ferramentas; o jogo usa `ler`).
static func entender(cru: Dictionary) -> Dictionary:
	var d := migrar(cru)
	return {} if d.is_empty() else da_partida(d)


## Tudo num monte só vira herói de um lado e mundo do outro.
static func _de_2_para_3(d: Dictionary) -> Dictionary:
	if not d.get("heroi") is Dictionary or not d.get("mundo") is Dictionary:
		return {}
	var heroi: Dictionary = d["heroi"]
	var mundo: Dictionary = d["mundo"]
	var forcas: Dictionary = mundo["forcas"] if mundo.get("forcas") is Dictionary else {}
	# até aqui, "conquistas" queria dizer três coisas: contas ganhas, cidades que já pagaram e cidades dele
	heroi["contas_ganhas"] = maxi(_inteiro(heroi.get("conquistas"), 0), forcas.size())
	heroi["ja_tomou"] = forcas.keys()
	heroi.erase("conquistas")
	mundo["ja_tomou"] = forcas.duplicate()
	d.erase("versao")
	d = arrumar(d, {})
	d["versao"] = 3
	return d


## Graus e treinos viraram a árvore: tudo o que ele gastou volta para a mão, e a página abre em branco.
static func _de_3_para_4(d: Dictionary) -> void:
	for id: String in d["herois"]:
		var h: Variant = d["herois"][id]
		if not h is Dictionary:
			continue
		var volta := 0
		for g: Variant in (h["graus"] as Dictionary).values() if h.get("graus") is Dictionary else []:
			volta += maxi(_inteiro(g, 1) - 1, 0)
		for g: Variant in (h["treinos"] as Dictionary).values() if h.get("treinos") is Dictionary else []:
			volta += maxi(_inteiro(g, 0), 0)
		h["pontos"] = _inteiro(h.get("pontos"), 0) + volta
		h["nos"] = {}
		h.erase("graus")
		h.erase("treinos")
	d["versao"] = 4


const CAMPOS_DE_5 := {"calor_maximo": "vida_maxima", "dizimo_calor": "vida_por_abate", "calor_colhido_pct": "mana_do_corpo_pct"}


## O calor virou vida e mana: os mesmos números, com os nomes novos. A barra ganha o Estilhaço no primeiro espaço.
static func _de_4_para_5(d: Dictionary) -> void:
	for id: String in d["herois"]:
		var h: Variant = d["herois"][id]
		if not h is Dictionary:
			continue
		for par: Array in [["calor_fixo", "vida_fixa"], ["brasa", "escudo"]]:
			if h.has(par[0]):
				h[par[1]] = h[par[0]]
				h.erase(par[0])
		h["escudo"] = mini(_inteiro(h.get("escudo"), 0), int(Dados.tabela("locais")["tipos"]["carvoaria"]["escudo_maximo"]))
		var barra: Variant = h.get("espacos")
		if barra is Array and not (barra as Array).is_empty() and "estilhaco" not in barra:
			var cabem := (barra as Array).size()
			(barra as Array).push_front("estilhaco")
			(barra as Array).resize(cabem)
	_em_cada_peca(d, _peca_de_5)
	d["versao"] = 5


static func _peca_de_5(peca: Dictionary) -> Dictionary:
	if peca.get("extras") is Dictionary:
		var novos := {}
		for campo: Variant in peca["extras"]:
			novos[CAMPOS_DE_5.get(campo, campo)] = peca["extras"][campo]
		peca["extras"] = novos
	return peca


## O nível 1 a 6 virou Poder 10 a 60, e cada peça passou a ter um nome e um visual. Os números são os mesmos.
static func _de_5_para_6(d: Dictionary) -> void:
	_em_cada_peca(d, Itens.de_nivel)
	d["versao"] = 6


## Raridades e linhas com os nomes de agora; a cura por queda virou Roubo de vida.
static func _de_6_para_7(d: Dictionary) -> void:
	_em_cada_peca(d, Itens.de_linhas_velhas)
	d["versao"] = 7


## A tinta, que era só lugar guardado, virou ouro; o Ferro começa em zero. As peças entram como estão: sem melhoria nenhuma.
static func _de_7_para_8(d: Dictionary) -> void:
	for h: Variant in (d["herois"] as Dictionary).values():
		if h is Dictionary:
			h["ouro"] = _inteiro(h.get("ouro"), 0) + maxi(_inteiro(h.get("tinta"), 0), 0)
			h["ferro"] = _inteiro(h.get("ferro"), 0)
			h.erase("tinta")
	d["versao"] = 8


## Chegaram as Lendárias com poder. O Livro começa vazio, a Lendária sem poder fica como está, e cada cidade que já era dele deve-lhe uma escolha.
static func _de_8_para_9(d: Dictionary) -> void:
	for h: Variant in (d["herois"] as Dictionary).values():
		if h is Dictionary:
			h["livro"] = {}
			h["a_escolher"] = (h["ja_tomou"] as Array).duplicate() if h.get("ja_tomou") is Array else []
	d["versao"] = 9


const DA_GUERRA: Array[String] = ["guerra", "coluna", "tributos"]


## Acabou a guerra: a cidade que já foi dele, mesmo perdida ou em trégua, é fortaleza vencida para sempre. O que estava guardado
## nela (ouro, peças, lacaios de guarda) vai para o herói.
static func _de_9_para_10(d: Dictionary) -> void:
	for id: Variant in d["mundos"] if d.get("mundos") is Dictionary else {}:
		var m: Variant = d["mundos"][id]
		var h: Variant = d["herois"].get(id)
		if not m is Dictionary:
			continue
		m.erase("leva")
		m.erase("tregua_ate")
		for r: Variant in (m["regioes"] as Dictionary).values() if m.get("regioes") is Dictionary else []:
			if r is Dictionary:
				if h is Dictionary:
					_entregar_o_guardado(r, h)
				if r.get("mundo") is Dictionary:
					_vencer_de_vez(r)
				for campo in DA_GUERRA:
					r.erase(campo)
				if r.get("destino") in ["coluna", "fogo"]:
					r["destino"] = ""
				var falta: Variant = r.get("pendente")
				if falta is Dictionary and falta.has("lugar") and not falta.has("itens"):  # só faltava decidir entre tributo e nomes
					r["pendente"] = {}
	d["versao"] = 10


## O limite de lacaios passou a vir do nível, e já não de cada cidade: fica escrito quantos a mais ele tinha, um por cidade e um no nível 4.
static func _de_10_para_11(d: Dictionary) -> void:
	for h: Variant in (d["herois"] as Dictionary).values():
		if h is Dictionary:
			h["contas_ganhas"] = maxi(_inteiro(h.get("contas_ganhas"), 0), 0) + int(_inteiro(h.get("nivel"), 1) >= 4)
	d["versao"] = 11


const APRENDIDAS_DE_11: Array[String] = ["estilhaco", "avancar", "estalar", "cortejo"]


## A árvore livre: os pontos voltam todos, pelo nível (ou o que ele tinha, se era mais). O que estava na barra, e a Suprema se a tinha, volta
## aprendido no grau 1, um ponto cada, pela ordem da barra; a Especialização volta de graça. O resto fica solto, e o jogo avisa uma vez.
static func _de_11_para_12(d: Dictionary) -> void:
	for h: Variant in (d["herois"] as Dictionary).values():
		if not h is Dictionary:
			continue
		var tinha := _nos_de_11(h.get("nos"))
		var nivel := clampi(_inteiro(h.get("nivel"), 1), 1, int(Dados.tabela("rpg")["nivel"]["maximo"]))
		var gastos := 0
		for id: String in tinha:  # as três da barra de começo tinham o 1º grau de graça
			gastos += maxi(int(tinha[id]) - int(id in APRENDIDAS_DE_11), 0)
		var pontos := maxi(Arvore.pontos_no(nivel), maxi(_inteiro(h.get("pontos"), 0), 0) + gastos)
		var barra: Array = (h["espacos"] as Array).duplicate() if h.get("espacos") is Array else APRENDIDAS_DE_11.duplicate()
		var fica: Array = barra.map(func(q: Variant) -> String: return q if q is String and Arvore.existe(q) and nivel >= Arvore.nivel(q) and (tinha.has(q) or q in APRENDIDAS_DE_11) else "")
		var suprema: String = Classe.atual()["ultimate"]["habilidade"]
		var nos := {}
		for q: String in fica + ([suprema] if tinha.has(suprema) else []):
			if q != "" and not nos.has(q) and Arvore.de_graca(q) == 0 and pontos > 0:
				nos[q] = 1
				pontos -= 1
		for id: String in tinha:
			if Arvore.existe(id) and Arvore.item(id)["tipo"] == "caminho" and nivel >= Arvore.nivel(id):
				nos[id] = 1
		h["nos"] = nos
		h["pontos"] = pontos
		h["espacos"] = fica.map(func(q: String) -> String: return q if q != "" and (nos.has(q) or Arvore.de_graca(q) > 0) else "")
		h["arvore_nova"] = true
	d["versao"] = 12


## Chegam as Ondas e os Tormentos: só campos novos. Nada do que ele tem muda.
static func _de_12_para_13(d: Dictionary) -> void:
	for h: Variant in (d["herois"] as Dictionary).values():
		if not h is Dictionary:
			continue
		if not h.get("ondas") is Dictionary:
			h["ondas"] = Heroi.ondas_de_novo()
		if not h.get("recordes") is Dictionary:
			h["recordes"] = {}
		(h["recordes"] as Dictionary).merge({"ondas_degrau": 0, "ondas_almas": 0})
		h["tormento_aberto"] = maxi(_inteiro(h.get("tormento_aberto"), 0), 0)
	d["versao"] = 13


## Chega a masmorra: um campo novo, vazio. Quem a jogou numa versão de prova, ainda na 13, fica com o que lá tinha.
static func _de_13_para_14(d: Dictionary) -> void:
	for h: Variant in (d["herois"] as Dictionary).values():
		if h is Dictionary:
			h["masmorras"] = Heroi._masmorras_de(h.get("masmorras"))
	d["versao"] = 14


## Chega a segunda masmorra: a partida a meio da que não está em uso (`guardadas`), e qual foi a última vencida.
static func _de_14_para_15(d: Dictionary) -> void:
	for h: Variant in (d["herois"] as Dictionary).values():
		if h is Dictionary:
			h["masmorras"] = Heroi._masmorras_de(h.get("masmorras"))
	d["versao"] = 15


static func _nos_de_11(nos: Variant) -> Dictionary:
	var saida := {}
	for id: Variant in nos if nos is Dictionary else {}:
		if id is String and _inteiro(nos[id], 0) > 0:
			saida[id] = _inteiro(nos[id], 0)
	return saida


static func _vencer_de_vez(r: Dictionary) -> void:
	var mundo: Dictionary = r["mundo"]
	var forcas: Dictionary = mundo["forcas"] if mundo.get("forcas") is Dictionary else {}
	for id: Variant in mundo["ja_tomou"] if mundo.get("ja_tomou") is Dictionary else {}:
		if forcas.has(id):
			continue
		forcas[id] = mundo["ja_tomou"][id]
		if mundo.get("quarteiroes") is Dictionary and mundo["quarteiroes"].get(id) is Array:
			(mundo["quarteiroes"][id] as Array).fill(true)
	mundo["forcas"] = forcas
	for campo: String in ["ja_tomou", "escolha", "arrancados"]:
		mundo.erase(campo)
	for c: Variant in (r["conquistas"] as Dictionary).values() if r.get("conquistas") is Dictionary else []:
		if c is Dictionary:
			c.erase("baixas")


static func _entregar_o_guardado(r: Dictionary, h: Dictionary) -> void:
	var sorte := RandomNumberGenerator.new()
	sorte.seed = hash([r.get("semente"), h.get("xp")])
	var cidades := (h["ja_tomou"] as Array).size() if h.get("ja_tomou") is Array else 0
	for g: Variant in (r["tributos"] as Dictionary).values() if r.get("tributos") is Dictionary else []:
		if not g is Dictionary:
			continue
		var moedas: Variant = g.get("ouro")
		h["ouro"] = _inteiro(h.get("ouro"), 0) + maxi(_inteiro(moedas, 0), 0)
		if not h.get("bau") is Array:
			h["bau"] = []
		for i in clampi(_inteiro(g.get("itens"), 0), 0, 20):
			var peca := Itens.sortear(sorte, Itens.poder_da_queda(sorte, _inteiro(h.get("nivel"), 1), r["dificuldade"] if r.get("dificuldade") is String else ""), "comum", "", cidades)
			if peca["raridade"] == "lendario":  # sem o poder dela não vale: sai uma Rara
				peca = Itens.de_raridade(sorte, peca["encaixe"], int(peca["poder"]), "raro", "", cidades)
			(h["bau"] as Array).append(peca)
	var guerra: Variant = r.get("guerra")
	for q: Variant in (guerra["guardas"] as Dictionary).values() if guerra is Dictionary and guerra.get("guardas") is Dictionary else []:
		if q is Dictionary:
			if not h.get("exercito") is Dictionary:
				h["exercito"] = {}
			h["exercito"]["lacaios"] = _inteiro(h["exercito"].get("lacaios"), 0) + maxi(_inteiro(q.get("lacaios"), 0), 0)


## Toda peça do arquivo (vestida, na bolsa, no baú, na banca, guardada, prêmio à espera) passa por `troca`.
static func _em_cada_peca(d: Dictionary, troca: Callable) -> void:
	var montes: Array = []
	for h: Variant in (d["herois"] as Dictionary).values():
		if h is Dictionary:
			montes.append_array([h.get("equipado"), h.get("bolsa"), h.get("bau"), h.get("guardadas")])
	for m: Variant in (d["mundos"] as Dictionary).values() if d.get("mundos") is Dictionary else []:
		if m is Dictionary and m.get("banca") is Dictionary:
			montes.append(m["banca"].get("pecas"))
		for r: Variant in (m["regioes"] as Dictionary).values() if m is Dictionary and m.get("regioes") is Dictionary else []:
			if r is Dictionary and r.get("pendente") is Dictionary:
				montes.append_array([r["pendente"].get("itens"), r["pendente"].get("armas")])
	for monte: Variant in montes:
		if monte is Dictionary or monte is Array:
			for i: Variant in (monte as Dictionary).keys() if monte is Dictionary else range((monte as Array).size()):
				if monte[i] is Dictionary:
					monte[i] = troca.call(monte[i])


static func _serve(d: Dictionary) -> bool:
	if not (d.get("heroi") is String and d.get("herois") is Dictionary and d.get("mundos") is Dictionary):
		return false
	var m: Variant = d["mundos"].get(d["heroi"])
	return d["herois"].get(d["heroi"]) is Dictionary and m is Dictionary and m.get("regioes") is Dictionary \
		and m["regioes"].get(m.get("regiao")) is Dictionary and m["regioes"][m["regiao"]].get("mundo") is Dictionary


# --- os dois formatos ---

## Da partida para o arquivo. `velho`: o que estava no arquivo; campo dele que este jogo não conhece fica.
static func arrumar(partida: Dictionary, velho: Dictionary) -> Dictionary:
	var p := partida.duplicate(true)
	var quem: String = velho.get("heroi", H1)
	var heroi: Dictionary = p["heroi"]
	heroi["vale_tomado"] = p.get("venceu", false)
	heroi["escudo"] = p.get("escudo", 0)
	heroi["exercito"] = {}
	for campo in DO_EXERCITO:
		heroi["exercito"][campo] = p.get(campo, 0)
	var regiao: String = p["mundo"].get("regiao", _r()["regiao_padrao"])
	var mundo := {"regiao": regiao, "regioes": {}}
	for campo in DO_MUNDO:
		mundo[campo] = p.get(campo, TIPOS[campo])
	var conselhos: Variant = p.get("conselhos", [])
	for campo: String in ["heroi", "venceu", "escudo", "conselhos"] + DO_EXERCITO + DO_MUNDO:
		p.erase(campo)
	mundo["regioes"][regiao] = p
	var d := {"versao": int(_r()["versao"]), "heroi": quem, "herois": {quem: heroi}, "mundos": {quem: mundo}, "conselhos": conselhos}
	_devolver(d, velho, quem, regiao)
	heroi.merge({"nome": nome_de(quem)})
	heroi.merge((_r()["reservado"]["heroi"] as Dictionary).duplicate(true))
	return d


## Do arquivo para a partida.
static func da_partida(d: Dictionary) -> Dictionary:
	var heroi: Dictionary = d["herois"][d["heroi"]].duplicate(true)
	var mundo: Dictionary = d["mundos"][d["heroi"]]
	var p: Dictionary = mundo["regioes"][mundo["regiao"]].duplicate(true)
	var exercito: Dictionary = heroi["exercito"] if heroi.get("exercito") is Dictionary else {}
	for campo in DO_EXERCITO:
		p[campo] = exercito.get(campo, 0)
	for campo in DO_MUNDO:
		p[campo] = mundo.get(campo, TIPOS[campo])
	p["venceu"] = heroi.get("vale_tomado", false)
	p["escudo"] = heroi.get("escudo", 0)
	p["conselhos"] = d.get("conselhos", [])
	p["heroi"] = _so(heroi, TIPOS_DO_HEROI)
	p["mundo"] = _so(p["mundo"], TIPOS_DO_MUNDO)
	p = _so(p, TIPOS)
	for id: String in (p.get("conquistas", {}) as Dictionary).keys():
		if not p["conquistas"][id] is Dictionary:
			p["conquistas"].erase(id)
	return p


## Campo que este jogo não conhece volta para o arquivo, no mesmo lugar. Outros heróis, mundos e regiões também.
static func _devolver(novo: Dictionary, velho: Dictionary, quem: String, regiao: String) -> void:
	var caminhos: Array[Array] = [[], ["herois"], ["herois", quem], ["mundos"], ["mundos", quem], ["mundos", quem, "regioes"], ["mundos", quem, "regioes", regiao],
		["mundos", quem, "regioes", regiao, "mundo"], ["mundos", quem, "regioes", regiao, "conquistas"]]
	for id: String in novo["mundos"][quem]["regioes"][regiao].get("conquistas", {}):
		caminhos.append(["mundos", quem, "regioes", regiao, "conquistas", id])
	for caminho in caminhos:
		var a: Variant = novo
		var b: Variant = velho
		for passo: String in caminho:
			a = a.get(passo) if a is Dictionary else null
			b = b.get(passo) if b is Dictionary else null
		if a is Dictionary and b is Dictionary:
			(a as Dictionary).merge(b)


## O mesmo dicionário, sem os valores de tipo errado nos campos conhecidos.
static func _so(d: Dictionary, tipos: Dictionary) -> Dictionary:
	for campo: String in tipos:
		if d.has(campo) and not _do_tipo(d[campo], tipos[campo]):
			d.erase(campo)
	return d


static func _do_tipo(v: Variant, modelo: Variant) -> bool:
	return v is int or v is float if modelo is int else typeof(v) == typeof(modelo)


static func _inteiro(v: Variant, se_nao: int) -> int:
	return int(v) if v is int or v is float else se_nao


## Quem tomou o largo na versão da ponte (a primeira, em `user://progresso.json`) leva a peça de couro que ganhou.
static func heranca() -> Dictionary:
	if _inteiro(Dados.progresso.get("kit"), 0) < 1:
		return {}
	var antiga: Dictionary = _r()["progresso_antigo"]["se_kit_1"]
	return Itens.feita(antiga["encaixe"], int(antiga["poder"]), antiga["familia"])


static func _r() -> Dictionary:
	return Dados.tabela("rpg")["salvar"]
