class_name RitmoDaHorda
extends RefCounted
## Mede os quadros por segundo de verdade e diz quantos inimigos cabem em cena. Não sabe de mais nada: serve à prova e ao jogo.
##
## Quem usa: `quadro(us, vivos)` uma vez por quadro desenhado; `entre_bandos()` na hora de chamar o bando seguinte, que é o único
## momento em que o teto muda. Entre uma coisa e outra, `teto()` fica igual: nada some nem entra a meio da luta.
## Não vai e volta: subir pede bem mais folga e mais tempo do que descer, e cada subida que falhou dobra a espera da seguinte.

var _r: Dictionary
var _tetos: Array[int] = []
var _i := 0
var _pedido := 0
var _janela := 0
var _quadros := 0
var _maus := 0
var _bons := 0
## Quantas janelas ainda não contam: a cena acabou de mudar, ou de abrir.
var _descanso := 0
## Segundos que ainda faltam para se poder subir, e quanto será a próxima espera.
var _espera := 0.0
var _proxima := 0.0
var _subiu := false
## Desde a última mudança, em segundos medidos.
var _desde := 0.0
## Quadros por segundo da última janela fechada (0 = ainda nenhuma).
var por_segundo := 0.0


## `regras` = {tetos: do maior ao menor, janela_s, cai_abaixo, cai_janelas, sobe_acima, sobe_janelas, descansa_janelas, espera_s, espera_maxima_s, firme_s, cheio, pausa_s}.
func _init(regras: Dictionary, comeca := 0) -> void:
	_r = regras
	_tetos.assign((regras["tetos"] as Array).map(func(v: float) -> int: return int(v)))
	_i = clampi(comeca, 0, _tetos.size() - 1)
	_pedido = _i
	_descanso = int(_r["descansa_janelas"])
	_proxima = float(_r["espera_s"])


func teto() -> int:
	return _tetos[_i]


## Há mudança à espera do fim do bando?
func quer_mudar() -> bool:
	return _pedido != _i


## `us` = microssegundos de relógio desde o quadro anterior; `vivos` = inimigos de pé em cena.
func quadro(us: int, vivos: int) -> void:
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
	if _maus >= int(_r["cai_janelas"]) and _i < _tetos.size() - 1:
		_pedido = _i + 1
	elif _bons >= int(_r["sobe_janelas"]) and _i > 0 and _espera <= 0.0:
		_pedido = _i - 1
	elif _pedido < _i and por_segundo < float(_r["sobe_acima"]):
		_pedido = _i  # ia subir e a folga acabou antes de o bando chegar


## Chamar só entre dois bandos. Verdadeiro se o teto mudou agora.
func entre_bandos() -> bool:
	if _pedido == _i:
		return false
	var desceu := _pedido > _i
	_i = _pedido
	if desceu:
		if _subiu:  # subir foi engano: da próxima espera o dobro
			_proxima = minf(_proxima * 2.0, float(_r["espera_maxima_s"]))
		_espera = _proxima
	_subiu = not desceu
	_desde = 0.0
	_maus = 0
	_bons = 0
	_descanso = int(_r["descansa_janelas"])
	return true


func _limpar_janela() -> void:
	_janela = 0
	_quadros = 0
