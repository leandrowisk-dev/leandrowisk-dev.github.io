class_name Conselhos
extends Node
## Ensina jogando: um aviso curto na primeira vez de cada coisa, sem parar o jogo. O que já foi visto fica salvo.

const DURA := 4.5
## [toque, teclado]
const TEXTOS := {
	"andar": ["Arraste o dedo na esquerda para andar", "Setas ou WASD andam"],
	"atacar": ["Segure Atacar", "Segure Espaço para atacar"],
	"erguer": ["Toque em Corpo: ele se ergue por você", "E ergue quem caiu"],
	"seta": ["Estes são seus. Siga a seta até a cidade mais fácil"],
	"colher": ["Calor baixo? Segure Corpo para colher", "Calor baixo? Segure Q para colher"],
	"tranqueira": ["Só os lacaios derrubam a lenha. Fique por perto"],
	"sino": ["O sino chamou mais gente"],
	"capataz": ["O Capataz dá ordem: derrube-o no grito"],
	"rezadeira": ["Ela chama seus mortos pelo nome. Bata nela"],
	"garca": ["A arqueira atira de longe. Saia da risca e toque em Avançar", "A arqueira atira de longe. Saia da risca e mande avançar"],
	"vara": ["O forcado alcança longe, mas não perto. Cole nele"],
	"fornada": ["A padeira joga longe. Saia, e bata enquanto ela volta"],
	"dobre": ["Vá ao meio da praça e toque em Dobre", "Vá ao meio da praça e aperte F"],
	"dobrando": ["Segure a praça: os lacaios no círculo fazem o dobre andar"],
	"marco": ["Este marco é seu: aqui os mortos voltam, e você também"],
	"da_guarda": ["Segure Corpo no marco: um lacaio fica de guarda. Levar o traz de volta", "Segure Q no marco: um lacaio fica de guarda. F o traz de volta"],
	"apagar": ["Ninguém guarda o fogo: chegue perto e apague-o"],
	"mapa": ["No Mapa você escolhe a próxima e viaja entre as suas"],
	"item": ["Peça nova: abra a Bolsa para vestir", "Peça nova: I abre a bolsa"],
	"ponto": ["Você tem um ponto: abra a Bolsa e toque em Árvore"],
	"sozinho": ["Sem exército a vila perde o medo. Volte a um marco"],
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
## Prefixo do conselho de cada tipo de lugar do campo.
const LUGAR := "lugar_"
const RECADO_S := 7.0
## Vai começar uma luta grande aqui perto e ele está com pouco calor.
const FRIO := "Você tem pouco calor. Aqueça-se num marco antes de ir"

var jornada: Jornada
var vistos: Array = []
var _fila: Array[String] = []
var _livre := 0.0
## A tela, para o recado grande.
var hud: Hud
## Notícias à espera de lugar na tela.
var _recados: Array[String] = []
## Só valem na hora: atrasados, esperam a próxima vez.
const DA_HORA: Array[String] = ["andar", "atacar", "sino", "capataz", "rezadeira", "garca", "vara", "fornada", "dobre", "dobrando", "sozinho", "colher", "emprestado", "guarda"]
const VENCE_S := 5.0
## Ensinam a sair do aperto de agora: falam como perigo, no meio da luta. Os outros esperam o sossego.
const NA_LUTA: Array[String] = ["atacar", "erguer", "sino", "capataz", "rezadeira", "garca", "vara", "fornada", "dobrando", "colher", "emprestado", "guarda", "faixa"]
var _pedido_em: Dictionary = {}
## O conselho do frio está à espera ou na tela.
var _do_frio := false


func _ready() -> void:
	Eventos.lugar_usado.connect(func(_n: String, _p: String) -> void: _livre = maxf(_livre, 4.5))  # o prêmio primeiro
	Eventos.opcoes_mudaram.connect(func(erguer: bool, _c: bool) -> void:
		if erguer:
			dizer("erguer"))
	Eventos.primeiro_erguido.connect(func() -> void:
		_livre = minf(_livre, 0.3)
		dizer("seta"))
	Eventos.tranqueira_resistiu.connect(func(_o: Vector3) -> void: _lembrar("tranqueira"))
	Eventos.sino_tocou.connect(func(_o: Vector3) -> void: dizer("sino"))
	Eventos.ordem_anunciada.connect(func(_q: Node3D, _r: float, _s: float) -> void: dizer("capataz"))
	Eventos.nome_anunciado.connect(func(_q: Node3D, _r: float, _s: float) -> void: dizer("rezadeira"))
	Eventos.risco_anunciado.connect(func(q: Node3D, _de: float, _ate: float, _m: float, _t: float, _s: float) -> void: _do_tipo(q))
	Eventos.golpe_anunciado.connect(func(q: Node3D, _a: float, _c: float, _s: float) -> void: _do_tipo(q))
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
	Eventos.item_pego.connect(func(_i: Dictionary, _c: bool) -> void: dizer("item"))
	Eventos.nivel_subiu.connect(func(n: int) -> void:
		for h in Classe.a_mostra(Classe.atual()):
			if int(_habilidades()[h]["nivel"]) == n:
				dizer(h)
		dizer("ponto"))
	Eventos.lugar_caiu.connect(func(_l: String) -> void: dizer("mapa"))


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
			_ver_o_frio(jornada.regente.agora.centro().distance_to(jornada.frade.position)))
	Eventos.trama_comecou.connect(func(_p: String, _n: int) -> void:
		if jornada and jornada.guerra.fogo.aceso():
			_ver_o_frio(jornada.guerra.fogo.centro.distance_to(jornada.frade.position)))
	Eventos.evento_andou.connect(_o_evento_andou)
	Eventos.evento_acabou.connect(_o_evento_acabou)
	Eventos.evento_pedido.connect(func(_i: String) -> void: _linha_do_evento(TextosDosEventos.PEDIDO))
	Eventos.fome_encheu.connect(func() -> void: _recados.append(TextosDosEventos.FOME))


## Uma vez por evento ou fogo, quando começa: com pouco calor, melhor se aquecer antes de ir.
func _ver_o_frio(a_m: float) -> void:
	var r: Dictionary = Dados.tabela("eventos")["regente"]["aviso_do_frio"]
	if hud == null or a_m > float(r["ate_m"]) or not _com_frio():
		return
	_do_frio = true
	hud.voz.pedir(Voz.Ordem.CONSELHO, FRIO, Estilo.CALOR.lightened(0.45), DURA, float(r["espera_s"]))


func _com_frio() -> bool:
	return jornada.frade.vida < jornada.frade.vida_maxima * float(Dados.tabela("eventos")["regente"]["aviso_do_frio"]["calor_abaixo_de"])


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
	for t: Array in TEXTOS.values():
		for f: String in t:
			saida.append(f)
	for tabela: Dictionary in [NA_HORA, Noticias.PISTAS, Noticias.DE_LONGE, Noticias.SURPRESAS, Habito.FRASES]:
		for f: String in tabela.values():
			saida.append(f)
	saida.append(FRIO)
	saida.append_array(TextosDaGuerra.frases())
	saida.append_array(TextosDosEventos.frases())
	saida.append_array(TextosDosLugares.frases())
	saida.append("Acharam que você acabou: foram para casa")
	saida.append("O morto contou: Quem manda em é")
	return saida


## Repete, porque ele está fazendo de novo o que não adianta.
func _lembrar(o_que: String) -> void:
	if o_que not in _fila:
		_fila.append(o_que)


func _physics_process(delta: float) -> void:
	if jornada == null or jornada.acabou():
		return
	_livre -= delta
	if _do_frio and not _com_frio():  # já se aqueceu
		_do_frio = false
		hud.voz.esquecer(Voz.Ordem.CONSELHO, FRIO)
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
		var t: Array = TEXTOS[qual] if TEXTOS.has(qual) else [TextosDosEventos.PRIMEIRA[qual]] if TextosDosEventos.PRIMEIRA.has(qual) else [_habilidades()[qual]["dica"]] if _habilidades().has(qual) else [TextosDosLugares.TEXTOS[qual.trim_prefix(LUGAR)]["primeira"]]
		(Eventos.perigo if qual in NA_LUTA else Eventos.aviso).emit(t[0] if t.size() == 1 or DisplayServer.is_touchscreen_available() or Robo.is_processing() else t[1], DURA)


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
	if f.vida < f.vida_maxima * 0.5 and f.pode_colher():
		dizer("colher")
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
	if c and c.etapa == Conquista.Etapa.TOMADA and jornada.pode_segurar_aqui():
		dizer("da_guarda")
	if jornada.guerra.fogo.aceso() and jornada.guerra.fogo.restam() == 0 and jornada.guerra.fogo.distancia() < 14.0:
		dizer("apagar")
	var a := jornada.atividades.aqui()
	if a and jornada.comecou and a.estado in [Atividade.Estado.LIVRE, Atividade.Estado.ANDANDO]:
		dizer(LUGAR + String(a.local["tipo"]))
