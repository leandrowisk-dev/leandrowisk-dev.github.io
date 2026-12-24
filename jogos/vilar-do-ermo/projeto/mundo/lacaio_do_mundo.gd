class_name LacaioDoMundo
extends Lacaio
## Lacaio que sabe andar em cortejo pelo mundo aberto. A luta é a do `Lacaio`, sem mudança.

var cortejo: Cortejo
var _c: Dictionary = Dados.tabela("mundo")["cortejo"]
var _passo: float = Dados.tabela("mundo")["andar"]["lacaio_velocidade_estrada"]


static func novo_no_mundo(da_partida: Palco, onde: Vector3, o_cortejo: Cortejo, de_elite := false, de: Comando = null) -> LacaioDoMundo:
	var l := LacaioDoMundo.new()
	l.cortejo = o_cortejo
	l.preparar(da_partida, onde, de_elite, de)
	return l


func _seguir() -> void:
	var i := partida.lacaios_de(dono).find(self)
	var onde := partida.na_borda(i) if partida.dentro_da_cerca(dono.position) else cortejo.lugar(i)
	if partida.dentro_da_cerca(onde):  # o rasto passa por dentro
		onde = partida.na_borda(i)
	var d := Vector2(onde.x - position.x, onde.z - position.z).length()
	velocidade = _passo * (float(_c["apressa_vezes"]) if d > float(_c["apressa_alem_de_m"]) else 1.0)
	if d < 0.3:
		return
	_andar_ate(onde)
	# chega macio no lugar, em vez de tremer entre dois passos
	direcao *= clampf(d / 0.9, 0.35, 1.0)
