class_name LaminaFria
extends Node3D
## O golpe da Mão Fria: uma lâmina de gelo que corre em linha reta, atravessa alguns e se quebra na linha fechada.

const ALTURA := 1.0
const CORPO := 0.3

var de: Frade
var rumo := Vector3.FORWARD
## Quem ela já pegou, para não ferir duas vezes.
var pegos: Array[Lutador] = []
var _furou := 0
var _regra: Dictionary = {}
var _vezes := 1.0
var _critico := false
var _resta := 0.0
var _elemento := ""
var _palco: Palco
## O número do golpe de que ela nasceu.
var _golpe := 0
static var _malha: ArrayMesh
static var _tinta: StandardMaterial3D


static func nova(palco: Palco, quem: Frade, regra: Dictionary, vezes: float, critico: bool) -> LaminaFria:
	var l := LaminaFria.new()
	l._preparar(palco, quem, regra, vezes, critico)
	# no golpe manda a arma; depois o Caminho
	l._elemento = quem.comando.heroi.elemento_da_arma()
	if l._elemento == "":
		l._elemento = "frio"
	l.add_child(desenho())
	return l


func _preparar(palco: Palco, quem: Frade, regra: Dictionary, vezes: float, critico: bool) -> void:
	_palco = palco
	de = quem
	_golpe = quem.comando.golpe
	rumo = quem.global_basis.z
	_regra = regra
	_vezes = vezes
	_critico = critico
	_resta = float(regra["alcance"])
	position = quem.position + Vector3(0, ALTURA, 0)
	rotation.y = quem.rotation.y


## Uma de várias em leque: sai virada, e quem uma já pegou as outras deixam.
func em_leque(virada: float, ja: Array[Lutador]) -> void:
	rumo = rumo.rotated(Vector3.UP, virada)
	rotation.y += virada
	pegos = ja


## Três cristais deitados, de ponta para a frente: forma própria, que se lê sem cor. 24 triângulos.
static func desenho() -> MeshInstance3D:
	if _malha == null:
		var s := SurfaceTool.new()
		s.begin(Mesh.PRIMITIVE_TRIANGLES)
		for c: Array in [[0.0, 0.95, 0.13], [-0.26, 0.6, 0.09], [0.26, 0.6, 0.09]]:
			var ponta := Vector3(c[0], 0, c[1])
			var cauda := Vector3(float(c[0]) * 1.5, 0, -0.35)
			for i in 4:
				var a := Vector3(cos(i * PI / 2.0), sin(i * PI / 2.0) * 0.6, 0) * float(c[2]) + Vector3(c[0], 0, 0.1)
				var b := Vector3(cos((i + 1) * PI / 2.0), sin((i + 1) * PI / 2.0) * 0.6, 0) * float(c[2]) + Vector3(c[0], 0, 0.1)
				for v: Array in [[ponta, Color(1, 1, 1, 0.95)], [a, Color(0.75, 0.88, 1.0, 0.85)], [b, Color(0.56, 0.76, 1.0, 0.85)], [cauda, Color(0.56, 0.76, 1.0, 0.0)], [b, Color(0.75, 0.88, 1.0, 0.85)], [a, Color(0.56, 0.76, 1.0, 0.85)]]:
					s.set_color(v[1])
					s.add_vertex(v[0])
		_malha = s.commit()
		_tinta = StandardMaterial3D.new()
		_tinta.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		_tinta.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		_tinta.vertex_color_use_as_albedo = true
		_tinta.cull_mode = BaseMaterial3D.CULL_DISABLED
	var no := MeshInstance3D.new()
	no.mesh = _malha
	no.material_override = _tinta
	no.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return no


func _physics_process(delta: float) -> void:
	if not is_instance_valid(de):
		queue_free()
		return
	_correr(minf(float(_regra["velocidade"]) * delta, _resta))


## Anda este tanto, fere quem está no caminho e acaba no fim do alcance ou na parede.
func _correr(passo: float) -> void:
	var daqui := Vector3(position.x, 0, position.z)
	for c in _no_caminho(daqui, passo):
		if _pegar(c):
			_ao_parar()
			queue_free()
			return
	_resta -= passo
	position += rumo * passo
	var ate := daqui + rumo * passo
	var parou := _palco.terreno.limitar(daqui, ate, 0.05) if _palco.terreno else ate
	if _resta <= 0.0 or parou.distance_to(ate) > 0.02:
		_acabar(parou)
		_ao_parar()
		queue_free()


## Chegou ao fim sem parar em ninguém.
func _acabar(onde: Vector3) -> void:
	if pegos.is_empty():
		_palco.golpe_no_vazio(onde)


## Vai sair de cena.
func _ao_parar() -> void:
	pass


## Quem ela toca neste passo, do mais perto ao mais longe.
func _no_caminho(daqui: Vector3, passo: float) -> Array[Lutador]:
	var saida: Array[Lutador] = []
	for c: Campones in _palco.camponeses:
		if c in pegos or not de.rival(c) or not c.is_in_group(Lutador.GRUPO) or c.estado in [Campones.Estado.ENTRA, Campones.Estado.FOGE]:
			continue
		var v := c.position - daqui
		v.y = 0.0
		var frente := v.dot(rumo)
		if frente > -CORPO and frente < passo + CORPO and (v - rumo * frente).length() <= float(_regra["largura"]) / 2.0 + CORPO:
			saida.append(c)
	saida.sort_custom(func(a: Lutador, b: Lutador) -> bool: return a.position.distance_to(daqui) < b.position.distance_to(daqui))
	return saida


## Fere um. Devolve se ela acaba aqui: já atravessou os que podia, ou bateu na linha fechada.
func _pegar(c: Campones) -> bool:
	de.comando.golpe = _golpe
	if pegos.is_empty():
		de.golpe_pegou(c)
		_palco.mirar_em(c, de)
	pegos.append(c)
	var na_linha := c.coberto()
	var vezes := _vezes / float(_regra["dano_vezes"]) * float(_regra["linha_fechada"]["dano_vezes"]) if na_linha else _vezes
	var saiu := de.comando.critico_em(c, _critico)
	de.ferir_com(c, de.comando.golpe_em(c, vezes, saiu, _elemento), _elemento, "lamina_fria", saiu)
	_furou += 1
	return _furou >= (int(_regra["linha_fechada"]["atravessa"]) if na_linha else int(_regra["atravessa"]))
