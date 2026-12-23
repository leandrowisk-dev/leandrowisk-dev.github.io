class_name LacaioDoMundo
extends Lacaio
## Lacaio que sabe andar em cortejo pelo mundo aberto. A luta é a do `Lacaio`, sem mudança.

var cortejo: Cortejo
var _c: Dictionary = Dados.tabela("mundo")["cortejo"]
var _passo: float = Dados.tabela("mundo")["andar"]["lacaio_velocidade_estrada"]


static func novo_no_mundo(da_partida: Palco, onde: Vector3, o_cortejo: Cortejo) -> LacaioDoMundo:
	var l := LacaioDoMundo.new()
	l.name = "Lacaio"
	l.partida = da_partida
	l.terreno = da_partida.terreno
	l.cortejo = o_cortejo
	l.position = onde
	l.equipe = "frade"
	l.max_atacantes = int(da_partida.regras["medo"]["atacantes_por_lacaio"])
	l.ator.slug = l._r["slug"]
	l.vida_maxima = int(l._r["vida"])
	l.velocidade = l._passo
	l.dano = int(l._r["dano"])
	l.alcance = float(l._r["alcance"])
	l.cone = float(l._r["cone"])
	l.ritmo_ataque = float(l._r["ritmo_ataque"])
	return l


func _seguir() -> void:
	var onde := cortejo.lugar(partida.lacaios.find(self))
	var d := Vector2(onde.x - position.x, onde.z - position.z).length()
	velocidade = _passo * (float(_c["apressa_vezes"]) if d > float(_c["apressa_alem_de_m"]) else 1.0)
	if d < 0.3:
		return
	_andar_ate(onde)
	# chega macio no lugar, em vez de tremer entre dois passos
	direcao *= clampf(d / 0.9, 0.35, 1.0)
