class_name RitmoDaHorda
extends RefCounted
## Mede os quadros por segundo de verdade e diz quantos inimigos cabem em cena e com que nitidez (`horda.json`, `tetos` e `ritmo_automatico`).
##
## Antes de tirar inimigos baixa a nitidez da imagem 3D (`escalas`): essa muda logo, a meio da luta, porque nada some; as telas e as
## letras não entram na conta. A subir é ao contrário: primeiro voltam os inimigos, depois a nitidez.
##
## `quadro(us, vivos)` uma vez por quadro desenhado; `entre_bandos()` quando ninguém luta, que é o único momento em que o teto
## muda: nada some nem entra a meio da luta. Não vai e volta: cada subida que falhou dobra a espera da seguinte.

var _r: Dictionary
var _tetos: Array[int] = []
var _escalas: Array[float] = []
var _i := 0
var _nitidez := 0
var _pedido := 0
var _janela := 0
var _quadros := 0
var _maus := 0
var _bons := 0
## Janelas seguidas com a cena cheia e o ritmo pregado no limite do aparelho.
var _presas := 0
## Quantas janelas ainda não contam: a cena acabou de mudar, ou de abrir.
var _descanso := 0
## Segundos que ainda faltam para se poder subir, e quanto será a próxima espera.
var _espera := 0.0
var _proxima := 0.0
var _subiu := false
## Desde a última mudança, em segundos medidos.
var _desde := 0.0
## A parte do ecrã que cabe em `pontos_maximos`, de 0 a 1.
var _cabe := 1.0
## A parte do ecrã que dá `pontos_minimos`. Num ecrã pequeno não conta: aí mandam só os degraus.
var _minima := 0.0
## A nitidez que o jogador escolheu nas Opções; 0 = automática. Escolhida, só os inimigos mudam.
var escala_escolhida := 0.0
## Nas medidas do robô nada desce nem sobe sozinho: o número não pode depender da carga da máquina.
static var travado := false
## Quadros por segundo da última janela fechada (0 = ainda nenhuma).
var por_segundo := 0.0


func _init(regras: Dictionary, tetos: Array, comeca_com: int) -> void:
	_r = regras
	_tetos.assign(tetos.map(func(v: float) -> int: return int(v)))
	_escalas.assign(_r["escalas"])
	_i = maxi(_tetos.find(comeca_com), 0)
	_pedido = _i
	_descanso = int(_r["descansa_janelas"])
	_proxima = float(_r["espera_s"])


func teto() -> int:
	return _tetos[_i]


## Que parte da largura e da altura do ecrã se desenha em 3D, de 0 a 1.
func escala() -> float:
	return escala_escolhida if escala_escolhida > 0.0 else maxf(_escalas[_nitidez] * _cabe, _minima)


## Num ecrã denso, a nitidez automática não desenha o mundo com mais de `pontos_maximos`: a memória de vídeo crescia com o quadrado.
func por_ecra(tamanho: Vector2i) -> void:
	var pontos := maxf(float(tamanho.x) * tamanho.y, 1.0)
	_cabe = minf(1.0, sqrt(float(_r["pontos_maximos"]) / pontos))
	var m := sqrt(float(_r["pontos_minimos"]) / pontos)
	_minima = m if m < _cabe else 0.0


## Para as provas: o teto que elas pedem.
func por_teto(quantos: int) -> void:
	_i = maxi(_tetos.find(quantos), 0)
	_pedido = _i


## Há mudança à espera do fim da luta?
func quer_mudar() -> bool:
	return _pedido != _i


## `us` = microssegundos de relógio desde o quadro anterior; `vivos` = inimigos de pé em cena.
func quadro(us: int, vivos: int) -> void:
	if travado:
		return
	if us > float(_r["pausa_s"]) * 1e6:  # trocou de aba, atendeu o telefone: não é lentidão
		_limpar_janela()
		return
	_janela += us
	_quadros += 1
	if _janela < float(_r["janela_s"]) * 1e6:
		return
	var s := _janela / 1e6
	por_segundo = _quadros / s
	_limpar_janela()
	_espera = maxf(_espera - s, 0.0)
	_desde += s
	if _subiu and _desde > float(_r["firme_s"]):  # aguentou lá em cima: o que falhou antes está perdoado
		_subiu = false
		_proxima = float(_r["espera_s"])
	if _descanso > 0:
		_descanso -= 1
		return
	# acima do teto ainda está a cena velha; quase vazia, qualquer celular parece rápido
	_maus = _maus + 1 if por_segundo < float(_r["cai_abaixo"]) and vivos <= teto() else 0
	if vivos >= teto() * float(_r["cheio"]):
		_bons = _bons + 1 if por_segundo >= float(_r["sobe_acima"]) else 0
		_presas = _presas + 1 if absf(por_segundo - float(_r["presa_a"])) <= float(_r["presa_folga"]) else 0
	var folga := _bons >= int(_r["sobe_janelas"]) or _presas >= int(_r["presa_janelas"])
	var automatica := escala_escolhida <= 0.0
	if _maus >= int(_r["cai_janelas"]) and automatica and _nitidez < _escalas.size() - 1:
		_nitidez += 1
		_pedido = _i  # nesta altura já não vêm mais inimigos
		_mudou(true)
	elif _maus >= int(_r["cai_janelas"]) and _i < _tetos.size() - 1:
		_pedido = _i + 1
	elif folga and _i > 0 and _espera <= 0.0:
		_pedido = _i - 1
	elif folga and automatica and _nitidez > 0 and _espera <= 0.0:
		_nitidez -= 1
		_mudou(false)
	elif _pedido < _i and not folga and por_segundo < float(_r["sobe_acima"]):
		_pedido = _i  # ia subir e a folga acabou antes de o bando chegar


## Chamar só entre dois bandos. Verdadeiro se o teto mudou agora.
func entre_bandos() -> bool:
	if _pedido == _i:
		return false
	var desceu := _pedido > _i
	_i = _pedido
	_mudou(desceu)
	return true


func _mudou(desceu: bool) -> void:
	if desceu:
		if _subiu:  # subir foi engano: da próxima espera o dobro
			_proxima = minf(_proxima * 2.0, float(_r["espera_maxima_s"]))
		_espera = _proxima
	_subiu = not desceu
	_desde = 0.0
	_maus = 0
	_bons = 0
	_presas = 0
	_descanso = int(_r["descansa_janelas"])


func _limpar_janela() -> void:
	_janela = 0
	_quadros = 0
