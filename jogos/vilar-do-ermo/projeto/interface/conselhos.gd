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
	"dobre": ["Vá ao meio da praça e toque em Dobre", "Vá ao meio da praça e aperte F"],
	"dobrando": ["Segure a praça: os lacaios no círculo fazem o dobre andar"],
	"marco": ["Este marco é seu: aqui os mortos voltam, e você também"],
	"mapa": ["No Mapa você escolhe a próxima e viaja entre as suas"],
	"item": ["Peça nova: abra a Bolsa para vestir", "Peça nova: I abre a bolsa"],
	"ponto": ["Você tem um ponto: abra a Bolsa, aba Nível"],
	"avancar": ["Avançar: o exército corre e bate mais forte"],
	"estalar": ["Estalar: um lacaio estoura no meio deles"],
	"cortejo": ["Cortejo: ergue de uma vez todos os corpos em volta"],
	"sozinho": ["Sem exército a vila perde o medo. Volte a um marco"],
	"emprestado": ["O sino só ouve quem você ergueu"],
	"faixa": ["Chão aceso: saia. Depois as lâminas prendem: bata"],
	"usar": ["Há algo aqui: toque em Usar", "Há algo aqui: aperte F"],
}

## Ditos toda vez que acontecem: é o que mudou na luta agora.
const NA_HORA := {
	"corre": "Ela vai chamar os outros", "caiu": "O ferro não tocou", "ferro": "O ferro tocou: vêm mais",
	"estalar": "A linha abriu!", "capataz": "Sem o Capataz, ninguém dá o grito", "costas": "Pegos de costas: a linha se desfez", "recuou": "Correm para a segunda linha",
	"cercado": "Saíram das casas. A frente está livre", "de_costas": "Saíram de costas para você: bata!", "carro": "Fecharam a rua atrás de você",
}
## A coluna: {de}, {para} e {n} entram na hora.
const COLUNA := {
	"saiu": "Saem {n} de {de} para {para}", "falta": "Quem cair na estrada falta lá. Marque a coluna no Mapa", "chegou": "Chegaram a {para}: o tributo parou",
	"caiu": "A coluna caiu: faltam {n} em {de}", "praca": "{para} está livre: o tributo voltou", "debandou": "A coluna debandou: não têm mais para onde voltar",
}

var jornada: Jornada
var vistos: Array = []
var _fila: Array[String] = []
var _livre := 0.0
## Notícias à espera de lugar na tela.
## O que cortar a coluna rende: passa na frente das lições, porque ela já está andando.
var _o_que_se_ganha := ""
var _recados: Array[String] = []
## Só valem na hora: atrasados, esperam a próxima vez.
const DA_HORA: Array[String] = ["andar", "atacar", "sino", "capataz", "rezadeira", "dobre", "dobrando", "sozinho", "colher", "emprestado"]
const VENCE_S := 5.0
var _pedido_em: Dictionary = {}


func _ready() -> void:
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
	Eventos.dobre_andou.connect(func(_p: float, _l: int, _q: int) -> void: dizer("dobrando"))
	Eventos.dobre_andou.connect(func(_p: float, l: int, _q: int) -> void:
		if l == 0 and jornada != null and not jornada.lacaios.is_empty():
			dizer("emprestado"))
	Eventos.noticia.connect(func(texto: String) -> void: _recados.append(texto))
	Eventos.faixa_acesa.connect(func(_f: Dictionary, _s: float) -> void:
		if "faixa" not in vistos:
			vistos.append("faixa")
			_ja("", TEXTOS["faixa"][0]))
	Eventos.mensageira_correu.connect(func(_q: Node3D) -> void: _ja("corre"))
	Eventos.mensageira_parou.connect(func(morreu: bool) -> void:
		if morreu:
			_ja("caiu"))
	Eventos.ferro_tocou.connect(func(_o: Vector3) -> void: _ja("ferro"))
	Eventos.linha_abriu.connect(func(por: String, _o: Vector3) -> void: _ja(por))
	Eventos.linha_recuou.connect(func(_o: Vector3) -> void: _ja("recuou"))
	Eventos.emboscada_saiu.connect(func(costas: bool, _o: Vector3) -> void: _ja("de_costas" if costas else "cercado"))
	Eventos.carro_caiu.connect(func(_o: Vector3) -> void: _ja("carro"))
	Eventos.coluna_saiu.connect(func(de: String, para: String, n: int) -> void:
		_da_coluna("saiu", de, para, n)
		_o_que_se_ganha = _com_nomes("falta", de, para, n))
	Eventos.coluna_chegou.connect(func(para: String, n: int) -> void:
		_o_que_se_ganha = ""
		_da_coluna("chegou", "", para, n))
	Eventos.coluna_acabou.connect(func(como: String, lugar: String) -> void:
		_o_que_se_ganha = ""
		_da_coluna(como, lugar, lugar, (jornada.conquistas[lugar] as Conquista).na_estrada() if jornada else 0))
	Eventos.item_pego.connect(func(_i: Dictionary, _c: bool) -> void: dizer("item"))
	Eventos.nivel_subiu.connect(func(n: int) -> void:
		for h: String in ["avancar", "estalar", "cortejo"]:
			if int(Dados.tabela("rpg")["habilidades"][h]["nivel"]) == n:
				dizer(h)
		dizer("ponto"))
	Eventos.lugar_caiu.connect(func(_l: String) -> void: dizer("mapa"))
	Eventos.uso_mudou.connect(func(t: String) -> void:
		if t == "Usar":
			dizer("usar"))


func dizer(o_que: String) -> void:
	if o_que in vistos or jornada == null:
		return
	vistos.append(o_que)
	_fila.append(o_que)
	_pedido_em[o_que] = jornada.tempo


## Passa na frente da fila: atrasado não serve.
func _ja(qual: String, texto := "") -> void:
	_livre = maxf(_livre, 2.6)
	Eventos.aviso.emit(NA_HORA[qual] if texto == "" else texto, 2.4 if texto == "" else DURA)


func _com_nomes(qual: String, de: String, para: String, n: int) -> String:
	var nome := func(id: String) -> String: return jornada.regiao.lugar(id).nome if jornada and jornada.regiao.lugar(id) else ""
	return (COLUNA[qual] as String).format({"de": nome.call(de), "para": nome.call(para), "n": n})


func _da_coluna(qual: String, de: String, para: String, n: int) -> void:
	_livre = maxf(_livre, DURA + 0.3)
	Eventos.aviso.emit(_com_nomes(qual, de, para, n), DURA)


## Tudo o que pode aparecer escrito no meio da luta, para a tela de carregamento montar as letras.
static func frases() -> Array[String]:
	var saida: Array[String] = []
	for t: Array in TEXTOS.values():
		for f: String in t:
			saida.append(f)
	for tabela: Dictionary in [NA_HORA, Noticias.PISTAS, Noticias.DE_LONGE, Noticias.SURPRESAS, Habito.FRASES, COLUNA]:
		for f: String in tabela.values():
			saida.append(f)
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
	if Engine.get_physics_frames() % 12 == 0:
		_reparar()
	if _livre <= 0.0 and _o_que_se_ganha != "" and jornada.sem_luta > 0.8:
		_livre = DURA + 0.3
		Eventos.aviso.emit(_o_que_se_ganha, DURA)
		_o_que_se_ganha = ""
	if _livre <= 0.0 and _fila.is_empty() and not _recados.is_empty() and jornada.sem_luta > 0.8:
		var dura := float(Dados.tabela("defesas")["noticia"]["linha_s"])
		_livre = dura + 0.3
		Eventos.aviso.emit(_recados.pop_front(), dura)
	if _livre <= 0.0 and not _fila.is_empty():
		var qual: String = _fila.pop_front()
		var c := jornada.conquista_aqui()
		if qual == "dobre" and (c == null or c.etapa != Conquista.Etapa.DOBRE):
			return
		if qual in DA_HORA and jornada.tempo - float(_pedido_em[qual]) > VENCE_S:
			vistos.erase(qual)
			return
		_livre = DURA + 0.3
		var t: Array = TEXTOS[qual]
		Eventos.aviso.emit(t[0] if t.size() == 1 or DisplayServer.is_touchscreen_available() or Robo.is_processing() else t[1], DURA)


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
	if not jornada.tranqueira_perto(f.position, 7.0).is_empty():
		dizer("tranqueira")
	if jornada.sem_luta > 2.0 and jornada.ultimo_marco != Jornada.MOSTEIRO and jornada.marco_perto(f.position, 6.0) != "":
		dizer("marco")
	var c := jornada.conquista_aqui()
	if c and c.etapa == Conquista.Etapa.DOBRE:
		dizer("dobre")
