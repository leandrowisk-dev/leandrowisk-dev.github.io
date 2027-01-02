class_name Atividades
extends RefCounted
## Todas as atividades da região: dá o passo, responde pelo botão e guarda o que falta esperar.

signal feita(qual: Atividade)

## A menos disto do lugar de uma masmorra, é dela que se trata.
const BOCA_A_VISTA := 32.0

var todas: Array[Atividade] = []
## As Ondas não são um lugar por fazer: não contam em `todas`, e enquanto se jogam o resto espera.
var ondas: Ondas
## Como as Ondas: fora de `todas`. Lá dentro o vale inteiro espera.
var masmorra: Masmorra
var _fazendo: Atividade


func _init(luta: Luta, mundo: EstadoDoMundo) -> void:
	var tipos := {"cemiterio": AtividadeCovas, "carvoaria": AtividadeCarvoaria, "anta": AtividadeAnta, "ermida": AtividadeErmida,
		"arraial": AtividadeArraial, "pedreira": AtividadePedreira, "moinho": AtividadeMoinho}
	for l in mundo.regiao.locais.lista:
		if tipos.has(l["tipo"]):
			var a: Atividade = (tipos[l["tipo"]] as GDScript).new(luta, mundo, l)
			a.feita.connect(_acabou)  # função e não lambda: a lambda seguraria este objeto para sempre
			todas.append(a)
		if l["id"] == Dados.tabela("ondas")["lugar"]:
			ondas = Ondas.new(luta, mundo, l)
		if l["id"] == Dados.tabela("masmorras")["galeria"]["lugar"]:
			masmorra = Masmorra.new(luta, mundo, l)  # uma para todas: `escolher` diz qual


func _acabou(qual: Atividade) -> void:
	feita.emit(qual)


func passo(delta: float, sem_luta: float) -> void:
	if masmorra.andando():
		masmorra.passo(delta, sem_luta)
		return
	masmorra.a_da_boca(BOCA_A_VISTA)
	ondas.passo(delta, sem_luta)
	if ondas.andando():
		return
	for a in todas:
		a.passo(delta, sem_luta)


func de(id: String) -> Atividade:
	for a in todas:
		if a.id == id:
			return a
	return null


## A do lugar em que ele está ou a que está chegando.
func aqui() -> Atividade:
	if masmorra.andando():
		return masmorra
	if ondas.perto():
		return ondas
	for a in todas:
		if a.perto():
			return a
	return null


## A mais perto que ainda dá para fazer, dentro de `ate` metros.
func convidando(ate: float) -> Atividade:
	var melhor: Atividade = null
	for a in todas:
		if a.estado == Atividade.Estado.LIVRE and a.distancia() < ate:
			ate = a.distancia()
			melhor = a
	return melhor


func rotulo() -> String:
	if masmorra.na_boca():
		return masmorra.rotulo()
	var a := aqui()
	return a.rotulo() if a else ""


## Aperta o botão. Devolve o gesto a fazer; vazio = já valeu.
func usar() -> Dictionary:
	_fazendo = masmorra if masmorra.na_boca() else aqui()
	if _fazendo == null:
		return {}
	var g := _fazendo.gesto()
	if g.is_empty():
		valer()
	return g


func valer() -> void:
	if _fazendo:
		_fazendo.valer()
	_fazendo = null


func cerca() -> Dictionary:
	var a := aqui()
	return a.cerca() if a else {}


func tranqueira_perto(onde: Vector3, ate: float) -> Dictionary:
	if masmorra.andando():
		return masmorra.tranqueira(onde, ate)
	for a in todas:
		var t := a.tranqueira(onde, ate)
		if not t.is_empty():
			return t
	return {}


func ferir(id: String, quanto: int) -> void:
	masmorra.ferir(id, quanto)
	for a in todas:
		a.ferir(id, quanto)


func bandos() -> Array[Bando]:
	var saida: Array[Bando] = ondas.bandos().duplicate()
	saida.append_array(masmorra.bandos())
	for a in todas:
		saida.append_array(a.bandos())
	return saida


func largar() -> void:
	_fazendo = null
	ondas.largar()
	for a in todas:
		a.largar()


# --- guardar ---

## Só o que está fechado e por quanto tempo. O que estava no meio recomeça.
func to_dict() -> Dictionary:
	var d := {}
	for a in todas:
		if a.estado == Atividade.Estado.FECHADA:
			d[a.id] = snappedf(a.espera, 0.1)
	return d


## `feitos` = lugares que já deram o prêmio (nos saves antigos, os que foram usados).
func from_dict(d: Dictionary, feitos: Array) -> void:
	for a in todas:
		if a.id in feitos:
			a.ja_deu = true
			if float(a.regra()["repete_s"]) <= 0.0:
				a.estado = Atividade.Estado.FEITA
				if a is AtividadeAnta:
					(a as AtividadeAnta).aberta = true
		if d.has(a.id) and a.estado != Atividade.Estado.FEITA:
			a.estado = Atividade.Estado.FECHADA
			a.espera = float(d[a.id])
