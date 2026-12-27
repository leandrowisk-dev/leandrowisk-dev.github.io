class_name EventoDoMapa
extends RefCounted
## O que muda a cara do mapa por uns minutos (eventos.md). A base cuida do que é igual em todos: aviso, relógio, a gente que
## vem, o fim e o que o save guarda. Cada evento é uma classe que herda daqui. Só regra: a cor é com `CoresDoEvento`,
## os objetos com `SinaisDoEvento`, os textos com `TextosDosEventos`. Quem manda começar é o `Regente`.

## `como`: "feito" (conseguiu o prêmio), "passou" (o tempo acabou) ou "largou".
signal acabou(como: String)
## Prêmio como o dos lugares do campo (`Despojos.dar`).
signal premiou(regra: Dictionary)
## Ele escolhe o encaixe de uma peça desta raridade.
signal escolhe_encaixe(raridade: String)
signal ganhou_xp(quanto: float)

enum Fase { ESPERA, AVISO, CORRE, ACABOU }

## O nome dele onde se marca destino.
const ID := "evento"

var id := ""
var luta: Luta
var mundo: EstadoDoMundo
var regiao: Regiao
var regra: Dictionary = {}
var fase := Fase.ESPERA
## Segundos até a fase mudar.
var falta := 0.0
## Paga o prêmio todo, ou o de quem o repetiu cedo demais.
var inteiro := true
## Foi ele quem o soltou.
var soltou := false
## Sobe quando muda a parte do mapa que ele pinta.
var versao := 0
var chamados: Array[Bando] = []
var sorte := RandomNumberGenerator.new()


func _init(da_luta: Luta, o_mundo: EstadoDoMundo, qual: String) -> void:
	luta = da_luta
	mundo = o_mundo
	regiao = o_mundo.regiao
	id = qual
	regra = Dados.tabela("eventos")["eventos"][qual]


func grande() -> bool:
	return regra["tamanho"] == "grande"


func nome() -> String:
	return regra["nome"]


func ele() -> Lutador:
	return luta.heroi_perto(centro())


func correndo() -> bool:
	return fase == Fase.CORRE


func comecar() -> void:
	falta = float(regra.get("aviso_s", 0.0))
	fase = Fase.AVISO if falta > 0.0 else Fase.CORRE
	if fase == Fase.CORRE:
		falta = float(regra["dura_s"])


## `preso` = chefe, dobre, atividade ou escolha por fazer: o tempo dele espera.
func passo(delta: float, sem_luta: float, preso: bool) -> void:
	for b: Bando in chamados.duplicate():
		if b.fase == Bando.Fase.ACORDADO:
			b.passo(delta, sem_luta)
		if b.fase != Bando.Fase.ACORDADO:  # caíram, ou ficaram para trás: não voltam
			chamados.erase(b)
			_foram_se(b)
	if preso or fase == Fase.ACABOU:
		return
	falta -= delta
	if fase == Fase.AVISO:
		if falta <= 0.0:
			fase = Fase.CORRE
			falta = float(regra["dura_s"])
			Eventos.evento_comecou.emit(id)
	elif falta <= 0.0:
		acabar("passou")
	else:
		_correr(delta, sem_luta)


func acabar(como: String) -> void:
	if fase == Fase.ACABOU:
		return
	fase = Fase.ACABOU
	for b in chamados:  # quem ainda luta larga tudo e vai-se embora
		for c in b.vivos:
			c.fugir(float(Dados.tabela("mundo")["conquista"]["sobreviventes_fogem_s"]))
		b.vivos.clear()
		b.dar_por_vencido()
	chamados.clear()
	acabou.emit(como)


## Gente que vem de `de_m` metros, já à procura dele.
## `premio_de`: valem todos juntos o mesmo que tantos. 0 = cada um por si.
func chamar(tipos: Array[String], de_m: float, premio_de := 0) -> Bando:
	var b := Bando.vindo_de(luta, id, ele().position, mundo.conquistas(), tipos, de_m, sorte)
	b.xp_vezes = xp_vezes()
	if premio_de > 0:
		b.repartir_o_premio(premio_de)
	chamados.append(b)
	b.despertar(true)
	return b


func xp_vezes() -> float:
	return 1.0 if inteiro else float(regra["xp_repetido_vezes"])


func _tipos(quantos: int) -> Array[String]:
	return Bando.compor(sorte, quantos, mundo.conquistas(), false)


## Um ponto livre a `de_m` metros de `onde`, a que se chega andando.
func _chao_livre(onde: Vector3, de_m: Array, raio: float, serve: Callable) -> Vector3:
	var t := luta.terreno as TerrenoMundo
	for i in 60:
		var q := onde + Vector3(sorte.randf_range(de_m[0], de_m[1]), 0, 0).rotated(Vector3.UP, sorte.randf_range(0, TAU))
		if t.livre(q, raio) and t.folga(q) >= raio and serve.call(q):
			return q
	return Vector3.INF


# --- o que cada evento responde ---

## Cabe agora? Se couber, já fica com o lugar escolhido.
func procurar() -> bool:
	return false


func centro() -> Vector3:
	return Vector3.ZERO


## Está na zona dele?
func dentro(_onde: Vector3) -> bool:
	return false


## Metros até ele começar a sentir-se (0 = está dentro).
func distancia(onde: Vector3) -> float:
	return 0.0 if dentro(onde) else maxf(onde.distance_to(centro()) - float(regra["raio_m"]), 0.0)


## Onde a cor pinta: [{dentro: Rect2, alem: metros}].
func formas() -> Array[Dictionary]:
	return []


## Até onde a cor já chegou (0 a 1), e com que força tinge.
func cresceu() -> float:
	return 1.0


func tinge() -> float:
	return 1.0


## Para onde a seta aponta, com ele na zona. INF = nada.
func alvo() -> Vector3:
	return Vector3.INF


func rotulo() -> String:
	return ""


func gesto() -> Dictionary:
	return {}


func valer() -> void:
	pass


## Alguém caiu. Verdadeiro se a queda é do evento (e não enche a Fome).
func queda(_onde: Vector3, _vale := 1.0) -> bool:
	return false


func ele_morreu() -> void:
	for b in chamados:
		b.dormir_de_novo()
	chamados.clear()


## O que acende no chão, como nas atividades: [{c, raio, cor, alto}].
func marcas() -> Array[Dictionary]:
	return []


func bandos() -> Array[Bando]:
	return chamados


func _correr(_delta: float, _sem_luta: float) -> void:
	pass


func _foram_se(_b: Bando) -> void:
	pass


## O gesto de mão espalmada, a caber em `segundos`.
func _mao(segundos: float) -> Dictionary:
	var c := float(ele().ator.ficha["impactos"]["cast"])
	return {"anim": "cast", "ritmo": c / segundos, "efeito": c}


# --- guardar ---

func to_dict() -> Dictionary:
	return {"id": id, "fase": fase, "falta": snappedf(falta, 0.1), "inteiro": inteiro, "soltou": soltou}.merged(_guardar())


## Falso = não dá para entender: este evento não volta.
func from_dict(d: Dictionary) -> bool:
	fase = clampi(int(d.get("fase", Fase.CORRE)), Fase.AVISO, Fase.CORRE) as Fase
	falta = maxf(float(d.get("falta", 0.0)), float(Dados.tabela("eventos")["regente"]["reabre_com_s"]) if fase == Fase.CORRE else 0.0)
	inteiro = d.get("inteiro", true)
	soltou = d.get("soltou", false)
	return _repor(d)


func _guardar() -> Dictionary:
	return {}


func _repor(_d: Dictionary) -> bool:
	return false
