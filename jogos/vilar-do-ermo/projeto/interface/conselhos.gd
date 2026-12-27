class_name Conselhos
extends Node
## Ensina jogando: um aviso curto na primeira vez de cada coisa, sem parar o jogo. O que já foi visto fica salvo.

const DURA := 4.5
## [toque, teclado]
const TEXTOS := {
	"andar": ["Arraste o dedo na esquerda para andar", "Setas ou WASD andam"],
	"atacar": ["Segure Atacar", "Segure Espaço para atacar"],
	"erguer": ["Quem cai se levanta do seu lado"],
	"seta": ["Estes são seus. Siga a seta até a cidade mais fácil"],
	"colher": ["Exército cheio: passe por cima do corpo e ganhe mana"],
	"estilhaco": ["Bater enche a mana, e o Estilhaço a gasta", "Bater enche a mana, e o Estilhaço (1) a gasta"],
	"beber": ["Vida baixa: toque em Poção", "Vida baixa: Q bebe uma poção"],
	"sem_pocao": ["Sem poção: volta uma a cada 30 s, ou todas num Santuário"],
	"esquivar": ["Golpe no chão: toque em Esquiva para sair", "Golpe no chão: Shift esquiva"],
	"tranqueira": ["Só os lacaios derrubam a lenha. Fique por perto"],
	"sino": ["O sino chamou mais gente"],
	"capataz": ["O Capataz dá ordem: derrube-o no grito"],
	"rezadeira": ["Ela chama seus mortos pelo nome. Bata nela"],
	"garca": ["A arqueira atira de longe. Saia da risca e toque em Avançar", "A arqueira atira de longe. Saia da risca e mande avançar"],
	"investida": ["Ele vai correr até você. Saia da risca ou toque em Esquiva", "Ele vai correr até você. Saia da risca ou esquive com Shift"],
	"da_pa": ["Bater de perto dá Guarda: 15% menos dano por 3 s"],
	"vara": ["O forcado alcança longe, mas não perto. Cole nele"],
	"fornada": ["A padeira joga longe. Saia, e bata enquanto ela volta"],
	"dobre": ["Vá ao meio da praça e toque em Dobre", "Vá ao meio da praça e aperte F"],
	"dobrando": ["Segure a praça: os lacaios no círculo fazem o dobre andar"],
	"marco": ["Este Santuário é seu: enche as poções e devolve os mortos"],
	"da_guarda": ["No Santuário você deixa um lacaio de guarda, ou o leva de volta"],
	"fogo_deles": ["Ninguém guarda o fogo: chegue perto e apague-o"],
	"mapa": ["No Mapa você escolhe a próxima e viaja entre as suas"],
	"item": ["Peça nova: abra a Bolsa para vestir", "Peça nova: I abre a bolsa"],
	"lendaria": ["Lendária. O poder dela muda uma habilidade."],
	"trevas": ["Sete segundos. Esteja no meio deles no último."],
	"tenebrario": ["Sete golpes, sete velas. O oitavo apaga-as."],
	"gelo": ["No gelo ele não se mexe. Estale ao lado: o gelo parte"],
	"ponto": ["Você tem um ponto: abra a Bolsa e toque em Árvore"],
	"sozinho": ["Sem exército a vila perde o medo. Volte a um Santuário"],
	"emprestado": ["O sino só ouve quem você ergueu"],
	"faixa": ["Chão aceso: saia. Depois as lâminas prendem: bata"],
	"guarda": ["Linha fechada aguenta. Bata na lâmina presa, estale, ou derrube quem grita"],
}

## Ditos toda vez que acontecem: é o que mudou na luta agora.
const NA_HORA := {
	"corre": "Ela vai chamar os outros", "caiu": "O ferro não tocou", "ferro": "O ferro tocou: vêm mais",
	"estalar": "A linha abriu!", "capataz": "Sem o Capataz, ninguém dá o grito", "costas": "Pegos de costas: a linha se desfez", "recuou": "Correm para a segunda linha",
	"cercado": "Saíram das casas. A frente está livre", "de_costas": "Saíram de costas para você: bata!", "carro": "Fecharam a rua atrás de você",
}
## Dito por Rui, uma vez, a quem lhe traz a primeira.
const DO_LIVRO := "Desmanche-a e o poder fica no Livro. Depois, grave onde quiser."
## Dito por Rui quando a bancada abre já em Gravar, com a peça e o poder escolhidos. Uma vez só.
const DE_GRAVAR := "Este poder já está no seu Livro. Toque em Gravar e ele passa para esta peça. O Livro não gasta."
## Prefixo do conselho de cada tipo de lugar do campo.
const LUGAR := "lugar_"
const RECADO_S := 7.0
## Vai começar uma luta grande aqui perto e ele está fraco.
const FRACO := "Você tem pouca vida. Beba uma poção antes de ir"
const NO_BAU := ["Uma peça foi para o baú", "%d peças foram para o baú"]
## Os que mudam quando o botão Corpo existe (regras.json, erguer.modo).
const NO_BOTAO := {
	"erguer": ["Toque em Corpo: ele se ergue por você", "E ergue quem caiu"],
	"colher": ["Mana baixa? Segure Corpo para recolher", "Mana baixa? Segure C para recolher"],
}

var jornada: Jornada
var vistos: Array = []
var _fila: Array[String] = []
var _livre := 0.0
## A tela, para o recado grande.
var hud: Hud
## Notícias à espera de lugar na tela.
var _recados: Array[String] = []
## Só valem na hora: atrasados, esperam a próxima vez.
const DA_HORA: Array[String] = ["andar", "atacar", "sino", "capataz", "rezadeira", "garca", "investida", "vara", "fornada", "dobre", "dobrando", "sozinho", "colher", "emprestado", "guarda", "beber", "sem_pocao", "esquivar"]
const VENCE_S := 5.0
## Ensinam a sair do aperto de agora: falam como perigo, no meio da luta. Os outros esperam o sossego.
const NA_LUTA: Array[String] = ["atacar", "erguer", "sino", "capataz", "rezadeira", "garca", "investida", "vara", "fornada", "dobrando", "emprestado", "guarda", "faixa", "beber", "sem_pocao", "esquivar", "estilhaco"]
var _pedido_em: Dictionary = {}
## O conselho na tela ({qual, texto}), para o calar quando a hora é do Ofício.
var _dito: Dictionary = {}
var _depois_do_estrondo := 0.0
var _calado := false
## O conselho da vida baixa está à espera ou na tela.
var _da_vida := false


func _ready() -> void:
	Eventos.lugar_usado.connect(func(_n: String, _p: String) -> void: _livre = maxf(_livre, 4.5))  # o prêmio primeiro
	Eventos.opcoes_mudaram.connect(func(erguer: bool, _c: bool) -> void:
		if erguer:
			dizer("erguer"))
	Eventos.lacaio_erguido.connect(func(_o: Vector3) -> void: dizer("erguer"))
	Eventos.golpe_anunciado.connect(func(_q: Node3D, _a: float, _c: float, _s: float) -> void: dizer("esquivar"))
	Eventos.golpe_acertou.connect(func(q: Node3D, _a: Node3D, _d: int) -> void:
		if jornada != null and q == jornada.frade:
			dizer("estilhaco"))
	Eventos.primeiro_erguido.connect(func() -> void:
		_livre = minf(_livre, 0.3)
		dizer("seta"))
	Eventos.tranqueira_resistiu.connect(func(_o: Vector3) -> void: _lembrar("tranqueira"))
	Eventos.sino_tocou.connect(func(_o: Vector3) -> void: dizer("sino"))
	Eventos.ordem_anunciada.connect(func(_q: Node3D, _r: float, _s: float) -> void: dizer("capataz"))
	Eventos.nome_anunciado.connect(func(_q: Node3D, _r: float, _s: float) -> void: dizer("rezadeira"))
	Eventos.risco_anunciado.connect(func(q: Node3D, _de: float, _ate: float, _m: float, _t: float, _s: float) -> void: _do_tipo(q))
	Eventos.golpe_anunciado.connect(func(q: Node3D, _a: float, _c: float, _s: float) -> void: _do_tipo(q))
	Eventos.guarda_ligou.connect(func(s: float) -> void:
		if s > 0.0:
			dizer("da_pa"))
	Eventos.investida_anunciada.connect(func(_q: Node3D) -> void: dizer("investida"))
	Eventos.dobre_andou.connect(func(_p: float, _l: int, _q: int) -> void: dizer("dobrando"))
	Eventos.dobre_andou.connect(func(_p: float, l: int, _q: int) -> void:
		if l == 0 and jornada != null and not jornada.lacaios.is_empty():
			dizer("emprestado"))
	Eventos.noticia.connect(func(texto: String) -> void: _recados.append(texto))
	Eventos.faixa_acesa.connect(func(_f: Dictionary, _s: float) -> void:
		if "faixa" not in vistos:
			vistos.append("faixa")
			_ja("", TEXTOS["faixa"][0]))
	Eventos.golpe_na_guarda.connect(func(_o: Vector3) -> void: dizer("guarda"))
	Eventos.mensageira_correu.connect(func(_q: Node3D) -> void: _ja("corre"))
	Eventos.mensageira_parou.connect(func(morreu: bool) -> void:
		if morreu:
			_ja("caiu"))
	Eventos.ferro_tocou.connect(func(_o: Vector3) -> void: _ja("ferro"))
	Eventos.linha_abriu.connect(func(por: String, _o: Vector3) -> void: _ja(por))
	Eventos.linha_recuou.connect(func(_o: Vector3) -> void: _ja("recuou"))
	Eventos.emboscada_saiu.connect(func(costas: bool, _o: Vector3) -> void: _ja("de_costas" if costas else "cercado"))
	Eventos.carro_caiu.connect(func(_o: Vector3) -> void: _ja("carro"))
	Eventos.trama_comecou.connect(func(para: String, n: int) -> void:
		var ultima := jornada != null and jornada.guerra.ultima
		_da_guerra("esperam" if para == "" else ("ultima" if ultima else "juntam"), para, n, 9.0))
	Eventos.trama_armou.connect(func(_p: String) -> void: _linha_da_guerra(TextosDaGuerra.ARMARAM))
	Eventos.coluna_saiu.connect(func(para: String, n: int) -> void: _da_guerra("saiu", para, n, 8.0))
	Eventos.coluna_perto.connect(func(n: int) -> void: _da_guerra("perto", "", n, 5.0))
	Eventos.coluna_chegou.connect(func(para: String, n: int) -> void: _da_guerra("chegou", para, n))
	Eventos.trama_acabou.connect(func(como: String, para: String) -> void:
		if como == "desistiu":
			_linha_da_guerra(TextosDaGuerra.DESISTIRAM)
		elif como in ["marcha", "defendida"] and jornada and jornada.guerra.ultima and jornada.guerra.fogo.aceso():
			_da_guerra("fica_o_fogo", para, 0, 9.0)
		elif como == "aguentou" and jornada and jornada.guerra.guarda(para) and jornada.guerra.guarda(para).lacaios == 0 and jornada.mundo.quantos_dele() == 1:
			_da_guerra("sozinha", para, 0)
		else:
			_da_guerra(como, para, 0))
	Eventos.leva_chegou.connect(func(_q: int) -> void:
		if hud and jornada:
			_alto(TextosDaGuerra.LEVA[0], String(TextosDaGuerra.LEVA[1]).format({"n": jornada.guerra.gente}), PontaDaColuna.VERMELHO, 8.0))
	Eventos.guarda_mudou.connect(func(cidade: String, n: int) -> void:
		if jornada and jornada.guerra.guarda(cidade):
			_linha_da_guerra(TextosDaGuerra.DEIXOU % [n, jornada.guerra.guarda(cidade).aguenta_ate()]))
	_escutar_eventos()
	Eventos.foram_para_o_bau.connect(func(n: int) -> void: _recados.append(NO_BAU[0] if n == 1 else NO_BAU[1] % n))
	Eventos.item_pego.connect(func(_i: Dictionary, _c: bool) -> void: dizer("item"))
	Eventos.item_caiu.connect(func(i: Dictionary, _o: Vector3) -> void:
		if Poderes.da_peca(i) != "":
			dizer("lendaria"))
	Eventos.heroi_mudou.connect(func() -> void:
		if jornada and jornada.heroi.ultimate() != "":
			dizer("trevas"))
	Eventos.velas_da_arma.connect(func(_q: Node3D, acesas: int) -> void:
		if acesas > 0:
			dizer("tenebrario"))
	Eventos.estado_pegou.connect(func(_a: Node3D, e: String) -> void:
		if e == "congelamento":
			dizer("gelo"))
	Eventos.trevas_estrondo.connect(func(_o: Vector3, _r: float) -> void: _depois_do_estrondo = 1.0)
	Eventos.nivel_subiu.connect(func(n: int) -> void:
		for h in Classe.a_mostra(Classe.atual()):
			if int(_habilidades()[h]["nivel"]) == n:
				dizer(h)
		dizer("ponto"))
	Eventos.lugar_caiu.connect(func(_l: String) -> void: dizer("mapa"))


## O que Rui diz ao abrir: a primeira vez com uma Lendária na bolsa, ensina o Livro.
func do_livro(fala: String) -> String:
	if "livro" in vistos or not jornada.heroi.bolsa.any(func(i: Dictionary) -> bool: return Poderes.da_peca(i) != ""):
		return fala
	vistos.append("livro")
	return DO_LIVRO



## A primeira vez que dá para gravar: [peça, poder] já escolhidos. [] = ainda não dá, ou já o sabe fazer.
func de_gravar() -> Array:
	var h := jornada.heroi
	var pecas := h.equipado.values() + h.bolsa + h.bau
	if "gravar" in vistos or pecas.any(func(i: Dictionary) -> bool: return not Oficina.a_escolher(i).is_empty()):
		return []
	if pecas.any(func(i: Dictionary) -> bool: return i.has("nasceu")):  # já gravou sozinho
		return []
	var par := Oficina.primeira_gravacao(h)
	if not par.is_empty():
		vistos.append("gravar")
	return par


func _escutar_eventos() -> void:
	Eventos.evento_avisou.connect(func(_i: String) -> void:
		if hud and jornada and jornada.regente.agora:
			var t := TextosDosEventos.aviso(jornada.regente.agora)
			_alto(t[0], t[1], Estilo.VERDE, 7.0))
	Eventos.evento_comecou.connect(func(id: String) -> void:
		if id == "transbordo":
			_linha_do_evento(TextosDosEventos.COMECOU)
		dizer(id)
		if jornada and jornada.regente.agora:
			_ver_se_esta_fraco(jornada.regente.agora.centro().distance_to(jornada.frade.position)))
	Eventos.trama_comecou.connect(func(_p: String, _n: int) -> void:
		if jornada and jornada.guerra.fogo.aceso():
			_ver_se_esta_fraco(jornada.guerra.fogo.centro.distance_to(jornada.frade.position)))
	Eventos.evento_andou.connect(_o_evento_andou)
	Eventos.evento_acabou.connect(_o_evento_acabou)
	Eventos.evento_pedido.connect(func(_i: String) -> void: _linha_do_evento(TextosDosEventos.PEDIDO))
	Eventos.fome_encheu.connect(func() -> void: _recados.append(TextosDosEventos.FOME))


## Uma vez por evento ou fogo, quando começa: com pouca vida, melhor beber antes de ir.
func _ver_se_esta_fraco(a_m: float) -> void:
	var r: Dictionary = Dados.tabela("eventos")["regente"]["aviso_de_fraco"]
	if hud == null or a_m > float(r["ate_m"]) or not _esta_fraco():
		return
	_da_vida = true
	hud.voz.pedir(Voz.Ordem.CONSELHO, FRACO, Estilo.CALOR.lightened(0.45), DURA, float(r["espera_s"]))


func _esta_fraco() -> bool:
	return jornada.frade.vida < jornada.frade.vida_maxima * float(Dados.tabela("eventos")["regente"]["aviso_de_fraco"]["vida_abaixo_de"])


func _o_evento_andou(id: String, que: String) -> void:
	match que:
		"onda":
			_ja("", TextosDosEventos.ONDA)
		"cacada":
			_ja("", TextosDosEventos.CACADA)
		"cacada_caiu":
			_linha_do_evento(TextosDosEventos.CACADA_CAIU % int(Dados.tabela("eventos")["eventos"][id]["espanto"]["cacada_vale"]))
		"fim_perto":
			_linha_do_evento(TextosDosEventos.FIM_PERTO)
		"largou":
			_recados.append(TextosDosEventos.LARGOU)


func _o_evento_acabou(id: String, como: String) -> void:
	if id == "transbordo":
		_linha_do_evento(TextosDosEventos.ACABOU)
	elif id == "nevoeiro" and como != "feito":
		Eventos.aviso.emit(TextosDosEventos.CALOU, 3.0)
	elif id == "lumes" and como != "feito":
		Eventos.aviso.emit(TextosDosEventos.FICARAM, 4.0)
	elif id == "lumes" and jornada:
		var onde := jornada.guerra.pista()
		_linha_do_evento(TextosDosEventos.PISTA % onde if onde != "" else TextosDosEventos.PISTA_JA)


func _linha_do_evento(texto: String) -> void:
	if hud:
		hud.dizer_da_guerra(texto, DURA, Estilo.VERDE.lightened(0.3))


## O cartaz, se já é hora de outro; senão, uma linha.
func _alto(titulo: String, linha: String, cor: Color, segundos: float) -> void:
	if jornada.guerra.recado.grande:
		hud.recado(titulo, linha, cor, segundos)
	else:
		hud.dizer_da_guerra(titulo, DURA, cor.lightened(0.3))


## O primeiro golpe de cada um que luta diferente.
func _do_tipo(quem: Node3D) -> void:
	if TEXTOS.has(quem.get("tipo")):
		dizer(quem.get("tipo"))


static func _habilidades() -> Dictionary:
	return Classe.atual()["habilidades"]


func dizer(o_que: String) -> void:
	if o_que in vistos or jornada == null:
		return
	vistos.append(o_que)
	_fila.append(o_que)
	_pedido_em[o_que] = jornada.tempo


## Passa na frente da fila: atrasado não serve.
func _ja(qual: String, texto := "") -> void:
	_livre = maxf(_livre, 2.6)
	Eventos.perigo.emit(NA_HORA[qual] if texto == "" else texto, 2.4 if texto == "" else DURA)


func _linha_da_guerra(texto: String) -> void:
	if hud:
		hud.dizer_da_guerra(texto, DURA)


func _da_guerra(qual: String, para: String, n: int, segundos := RECADO_S) -> void:
	if hud == null or jornada == null:
		return
	var com := {"para": TextosDaGuerra.nome(jornada.guerra, para), "n": n, "conta": TextosDaGuerra.conta(jornada.guerra), "falta": TextosDaGuerra.relogio(jornada.guerra.prazo()) if jornada.guerra.prazo() != INF else ""}
	var t: Array = TextosDaGuerra.RECADOS[qual]
	_alto(String(t[0]).format(com), String(t[1]).format(com), Estilo.VERDE if qual in TextosDaGuerra.BONS else PontaDaColuna.VERMELHO, segundos)


## Tudo o que pode aparecer escrito no meio da luta, para a tela de carregamento montar as letras.
static func frases() -> Array[String]:
	var saida: Array[String] = []
	for h in Classe.do_jogo(Classe.atual()):
		saida.append(_habilidades()[h]["dica"])
	saida.append_array(TextosDoSantuario.frases())
	for t: Array in TEXTOS.values() + NO_BOTAO.values():
		for f: String in t:
			saida.append(f)
	for tabela: Dictionary in [NA_HORA, Noticias.PISTAS, Noticias.DE_LONGE, Noticias.SURPRESAS, Habito.FRASES]:
		for f: String in tabela.values():
			saida.append(f)
	saida.append(FRACO)
	saida.append(NO_BAU[0])
	saida.append(NO_BAU[1] % 1234567890)
	saida.append_array(TextosDaGuerra.frases())
	saida.append_array(TextosDosEventos.frases())
	saida.append_array(TextosDosLugares.frases())
	saida.append("O morto contou: Quem manda em é")
	return saida


## Repete, porque ele está fazendo de novo o que não adianta.
func _lembrar(o_que: String) -> void:
	if o_que not in _fila:
		_fila.append(o_que)


## Do toque no Ofício de trevas até o fogo do estrondo baixar, a tela é dele: nenhum conselho fala.
func _e_a_hora_grande(delta: float) -> bool:
	_depois_do_estrondo = maxf(_depois_do_estrondo - delta, 0.0)
	var f := jornada.frade as Frade
	return f != null and (f.faz_o_oficio() or _depois_do_estrondo > 0.0)


## Tira o que estava na tela. Se mal se leu, volta à fila.
func _calar() -> void:
	if hud and not _dito.is_empty():
		for ordem: Voz.Ordem in [Voz.Ordem.PERIGO, Voz.Ordem.CONSELHO]:
			hud.voz.esquecer(ordem, _dito["texto"])
		if _livre > DURA * 0.6:
			_fila.push_front(_dito["qual"])
			_pedido_em[_dito["qual"]] = jornada.tempo
	_dito = {}
	_livre = 0.0


func _physics_process(delta: float) -> void:
	if jornada == null or jornada.acabou():
		return
	var antes := _calado
	_calado = _e_a_hora_grande(delta)
	if _calado:
		if not antes:
			_calar()
		return
	_livre -= delta
	if _da_vida and not _esta_fraco():  # já bebeu
		_da_vida = false
		hud.voz.esquecer(Voz.Ordem.CONSELHO, FRACO)
	var calma := jornada.sem_luta > 0.8 and (hud == null or hud.calado())
	if Engine.get_physics_frames() % 12 == 0:
		_reparar()
	if _livre <= 0.0 and _fila.is_empty() and not _recados.is_empty() and calma:
		var dura := float(Dados.tabela("defesas")["noticia"]["linha_s"])
		_livre = dura + 0.3
		Eventos.aviso.emit(_recados.pop_front(), dura)
	if _livre <= 0.0 and not _fila.is_empty():
		var qual := _proximo(calma)
		if qual == "":
			return
		var c := jornada.conquista_aqui()
		if qual == "dobre" and (c == null or c.etapa != Conquista.Etapa.DOBRE):
			return
		_livre = DURA + 0.3
		var t: Array = NO_BOTAO[qual] if Frade.corpo_no_botao() and NO_BOTAO.has(qual) else TEXTOS[qual] if TEXTOS.has(qual) else [TextosDosEventos.PRIMEIRA[qual]] if TextosDosEventos.PRIMEIRA.has(qual) else [_habilidades()[qual]["dica"]] if _habilidades().has(qual) else [TextosDosLugares.TEXTOS[qual.trim_prefix(LUGAR)]["primeira"]]
		var no_toque := t.size() == 1 or DisplayServer.is_touchscreen_available() or Robo.is_processing()
		var frase: String = t[0] if no_toque else t[1]
		if qual == "andar" and no_toque and AlvoDeFora.lado_livre < 0.0:
			frase = frase.replace("na esquerda", "na direita")
		_dito = {"qual": qual, "texto": frase}
		(Eventos.perigo if qual in NA_LUTA else Eventos.aviso).emit(frase, DURA)


## O primeiro que se pode dizer agora: no aperto, só os que ajudam a sair dele. Os da hora que venceram saem da fila e voltam noutra vez.
func _proximo(calma: bool) -> String:
	for qual: String in _fila.duplicate():
		if (qual in DA_HORA or qual.begins_with(LUGAR)) and jornada.tempo - float(_pedido_em[qual]) > VENCE_S:
			_fila.erase(qual)
			vistos.erase(qual)
		elif calma or qual in NA_LUTA:
			_fila.erase(qual)
			return qual
	return ""


func _reparar() -> void:
	var f := jornada.frade as Frade
	if jornada.tempo > 0.4 and not jornada.comecou:
		dizer("andar")
	if jornada.inimigo_perto(6.0):
		dizer("atacar")
	if f.pode_colher() and f.mana < 25.0 or not Frade.corpo_no_botao() and jornada.contas() >= jornada.contas_maximas and not jornada.corpos.is_empty() and f.mana < f.mana_maxima * 0.6:
		dizer("colher")
	if f.vida < f.vida_maxima * 0.5:
		dizer("beber" if f.pocoes > 0 else "sem_pocao")
	if jornada.comecou and jornada.lacaios.is_empty() and jornada.tempo > 40.0:
		dizer("sozinho")
	var lenha := jornada.tranqueira_perto(f.position, 7.0)
	if not lenha.is_empty() and jornada.atividades.de(String(lenha["id"])) == null:  # a comporta do moinho tem a frase dela
		dizer("tranqueira")
	if jornada.sem_luta > 2.0 and jornada.ultimo_marco != Jornada.MOSTEIRO and jornada.marco_perto(f.position, 6.0) != "":
		dizer("marco")
	var c := jornada.conquista_aqui()
	if c and c.etapa == Conquista.Etapa.DOBRE:
		dizer("dobre")
	if c and c.etapa == Conquista.Etapa.TOMADA and "deixar" in jornada.no_santuario():
		dizer("da_guarda")
	if jornada.guerra.fogo.aceso() and jornada.guerra.fogo.restam() == 0 and jornada.guerra.fogo.distancia() < 14.0:
		dizer("fogo_deles")
	var a := jornada.atividades.aqui()
	if a and jornada.comecou and a.estado in [Atividade.Estado.LIVRE, Atividade.Estado.ANDANDO]:
		dizer(LUGAR + String(a.local["tipo"]))
