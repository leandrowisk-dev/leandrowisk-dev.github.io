class_name PontaDaFlecha
extends AlvoDeFora
## Alguém mira de fora da vista (tela em pé, ou canto coberto): uma ponta vermelha diz de que lado vem a flecha.


func _ready() -> void:
	super()
	cor = AvisoNoChao.COR
	tamanho = 26.0
	longe = 0.24


func _escutar() -> void:
	Eventos.risco_anunciado.connect(func(q: Node3D, _de: float, _ate: float, _m: float, _t: float, _s: float) -> void:
		if (q as Lutador).ator.ficha.has("soltos"):
			_quem = weakref(q))


func _alvo() -> Vector3:
	var quem: Lutador = _quem.get_ref() if _quem else null
	return super() if quem and quem.vivo() and quem.ator.acao == "attack" else Vector3.INF
