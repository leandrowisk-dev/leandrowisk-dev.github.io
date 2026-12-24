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
	"usar": ["Há algo aqui: toque em Usar", "Há algo aqui: aperte F"],
}

var jornada: Jornada
var vistos: Array = []
var _fila: Array[String] = []
var _livre := 0.0
## Só valem na hora: atrasados, esperam a próxima vez.
const DA_HORA: Array[String] = ["andar", "atacar", "sino", "capataz", "rezadeira", "dobre", "dobrando", "sozinho", "colher"]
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
