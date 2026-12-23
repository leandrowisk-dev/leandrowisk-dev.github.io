class_name Cortejo
extends RefCounted
## O exército atrás do Venâncio. Ele deixa um rasto; cada um segue um ponto do rasto, em filas de três,
## e em fila única onde não cabe. Quem pisa no rasto não encalha: o Venâncio já passou por ali.

const PASSO := 0.35
const GUARDA := 60

var terreno: TerrenoMundo
var _rasto := PackedVector3Array()  # do mais novo ao mais velho
var _r: Dictionary = Dados.tabela("mundo")["cortejo"]


func _init(o_terreno: TerrenoMundo) -> void:
	terreno = o_terreno


func recomecar(onde: Vector3, frente: Vector3) -> void:
	_rasto.clear()
	# atrás dele pode haver parede: sai para o lado mais aberto
	var melhor := frente
	var livre := -1.0
	for g: float in [0.0, 0.5, -0.5, 1.0, -1.0, 1.6, -1.6, 2.3, -2.3, PI]:
		var d := frente.rotated(Vector3.UP, g)
		var ate := 0.0
		while ate < 4.0 and terreno.livre(onde - d * (ate + 0.4), 0.45):
			ate += 0.4
		if ate > livre + 0.1:
			livre = ate
			melhor = d
	frente = melhor
	for i in GUARDA:
		var p := onde - frente * PASSO * i
		_rasto.append(p if i == 0 or terreno.livre(p, 0.4) and terreno.em_reta(onde, p) else _rasto[-1])


func andar(onde: Vector3) -> void:
	if _rasto.is_empty() or onde.distance_to(_rasto[0]) > 6.0:
		recomecar(onde, Vector3.BACK)
	if onde.distance_to(_rasto[0]) >= PASSO:
		_rasto.insert(0, onde)
		if _rasto.size() > GUARDA:
			_rasto.resize(GUARDA)


## Lugar do lacaio número `i` (0 = o primeiro).
func lugar(i: int) -> Vector3:
	var por_fila := int(_r["por_fila"])
	var fila := i / por_fila
	var coluna := i % por_fila - (por_fila - 1) / 2.0
	var p := _no_rasto(float(_r["comeca_m"]) + fila * float(_r["entre_filas_m"]))
	var fora: Vector3 = p[1].cross(Vector3.UP) * coluna * float(_r["entre_colunas_m"])
	if coluna == 0.0 or terreno.folga(p[0]) > fora.length() + 0.4 or terreno.livre(p[0] + fora, 0.4) and terreno.em_reta(p[0], p[0] + fora):
		return p[0] + fora
	return _no_rasto(float(_r["comeca_m"]) + i * float(_r["fila_unica_m"]))[0]


func _no_rasto(s: float) -> Array[Vector3]:
	var i := clampi(roundi(s / PASSO), 0, _rasto.size() - 1)
	var a := _rasto[maxi(i - 2, 0)]
	var b := _rasto[mini(i + 2, _rasto.size() - 1)]
	var d := a - b
	return [_rasto[i], d.normalized() if d.length() > 0.05 else Vector3.BACK]
