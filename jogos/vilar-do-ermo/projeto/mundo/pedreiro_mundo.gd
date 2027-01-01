class_name PedreiroMundo
extends Pedreiro
## O `Pedreiro` para o mundo aberto: tudo o que é sólido de um bloco vira UMA malha (as texturas são
## as camadas de `Relevo`) e toda a folhagem vira outra. Dois desenhos por bloco, mais as sombras.
##
## UV2 = (camada da textura, de `marca_de`; número da peça alta). O número deixa o sombreador baixar a casa que tapa a câmera.

const LUZ := 10
const VIDRO := 12
const ROSACEA := 14
## Os nomes de material das peças de sempre: a camada de `Relevo` que usam e quanto a cor delas baixa. "r_rocha" vai direto à camada
## "rocha", e é a peça que traz o escuro do pé.
const DE_SEMPRE := {"terra": ["rocha", 0.72], "calcada": ["calcada", 0.8], "muro": ["alvenaria", 0.8], "madeira": ["madeira", 0.92], "palha": ["colmo", 0.86],
	"telha": ["telha", 0.84], "cal": ["cal", 0.74], "lousa": ["lousa", 0.86], "cantaria": ["cantaria", 0.74], "casca": ["casca", 0.8], "pano": ["pano", 0.8]}
const METROS_MUNDO := {"terra": 1.3, "calcada": 2.7, "muro": 1.9, "madeira": 0.8, "palha": 1.8, "recorte": 1.0, "luz": 1.0,
	"telha": 2.2, "cal": 3.0, "lousa": 2.1, "cantaria": 2.4, "casca": 1.3, "pano": 1.4,
	"r_terra": 1.6, "r_erva": 1.6, "r_folhas": 1.6, "r_seixo": 1.6, "r_rocha": 1.15, "r_alvenaria": 1.9, "r_madeira": 0.8, "r_casca": 1.3,
	"r_cantaria": 2.4, "r_telha": 2.2, "r_lousa": 2.1, "r_colmo": 1.8, "r_cal": 3.0, "r_pano": 1.4, "r_laje": 2.7}
## Para onde fica a câmera e de onde vem o sol. Face que não olha para nenhum dos dois não é feita.
const VISTA := Vector3(0.5255, 0.669, 0.5255)
const SOL := Vector3(-0.42, 0.731, 0.537)

static var _marcas: Dictionary = {}

var pedra := Massa.new()
var folha := Massa.new()
## Peça alta sendo feita (0 = nenhuma): vai em toda ponta da malha.
var quem := 0
## Faz também as faces que a câmera não veria (moldes, que ainda vão girar).
var tudo := false


class Massa:
	var pontos := PackedVector3Array()
	var normais := PackedVector3Array()
	var cores := PackedColorArray()
	var uv := PackedVector2Array()
	var uv2 := PackedVector2Array()

	func juntar(outra: Massa, t: Transform3D, quem: int) -> void:
		pontos.append_array(t * outra.pontos)
		normais.append_array(Transform3D(t.basis.orthonormalized(), Vector3.ZERO) * outra.normais)
		cores.append_array(outra.cores)
		uv.append_array(outra.uv)
		uv2.append_array(Transform2D(0.0, Vector2(0, quem)) * outra.uv2)

	func malha() -> ArrayMesh:
		if pontos.is_empty():
			return null
		var a := []
		a.resize(Mesh.ARRAY_MAX)
		a[Mesh.ARRAY_VERTEX] = pontos
		a[Mesh.ARRAY_NORMAL] = normais
		a[Mesh.ARRAY_COLOR] = cores
		a[Mesh.ARRAY_TEX_UV] = uv
		a[Mesh.ARRAY_TEX_UV2] = uv2
		var m := ArrayMesh.new()
		m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
		return m


## O número que o sombreador `casario` espera em UV2.x, e quanto baixar a cor.
static func marca_de(mat: String) -> Vector2:
	if not _marcas.has(mat):
		if mat == "luz":
			_marcas[mat] = Vector2(LUZ, 1.0)
		elif mat == "vidro":  # UV de 0 a 1 na janela inteira
			_marcas[mat] = Vector2(VIDRO, 1.0)
		elif mat == "rosacea":  # UV de -1 a 1
			_marcas[mat] = Vector2(ROSACEA, 1.0)
		elif mat == "recorte":
			_marcas[mat] = Vector2(0, 1.0)
		elif mat.begins_with("r_"):
			_marcas[mat] = Vector2(20 + Relevo.CAMADAS.find(mat.substr(2)), 1.0)
		else:
			var d: Array = DE_SEMPRE.get(mat, ["rocha", 1.0])
			_marcas[mat] = Vector2(40 + Relevo.CAMADAS.find(d[0]), d[1])
	return _marcas[mat]


func quadro(mat: String, p: Array[Vector3], uv: Array[Vector2], n: Vector3, cores: Array[Color], normais: Array[Vector3] = []) -> void:
	var m := folha if mat == "recorte" else pedra
	if m == pedra and not tudo and n.dot(VISTA) < -0.04 and n.dot(SOL) < 0.02:
		return
	var de := marca_de(mat)
	var marca := Vector2(de.x, quem)
	var ordem: Array = [0, 2, 1, 0, 3, 2] if (p[1] - p[0]).cross(p[2] - p[0]).dot(n) > 0.0 else [0, 1, 2, 0, 2, 3]
	if p[3] == p[2] or p[3] == p[0]:
		ordem = ordem.slice(0, 3)
	for i: int in ordem:
		m.pontos.append(p[i])
		m.normais.append(normais[i] if not normais.is_empty() else n)
		var c := cores[i % cores.size()]
		m.cores.append(Color(c.r * de.y, c.g * de.y, c.b * de.y, c.a))
		m.uv.append(uv[i])
		m.uv2.append(marca)


func face(mat: String, a: Vector3, b: Vector3, c: Vector3, d: Vector3, n: Vector3, cor: Color) -> void:
	var m: float = METROS_MUNDO[mat]
	var larg := a.distance_to(b) / m
	var alto := b.distance_to(c) / m
	var o := Vector2(sorte.randf(), sorte.randf())
	quadro(mat, [a, b, c, d], [o + Vector2(0, alto), o + Vector2(larg, alto), o + Vector2(larg, 0), o], n, [cor])


## Parede de pé entre dois pontos, com o pé mais escuro que o topo.
func parede(mat: String, a: Vector3, b: Vector3, alto: float, n: Vector3, cor: Color, pe := 0.8) -> void:
	var m: float = METROS_MUNDO[mat]
	var o := sorte.randf()
	var l := a.distance_to(b) / m
	var h := Vector3(0, alto, 0)
	quadro(mat, [a, b, b + h, a + h], [Vector2(o, alto / m), Vector2(o + l, alto / m), Vector2(o + l, 0), Vector2(o, 0)], n, [cor * pe, cor * pe, cor, cor])


## Quatro paredes de uma caixa (sem tampa), nos eixos de `t`.
func paredes(mat: String, t: Transform3D, meia: Vector2, alto: float, cor: Color, pe := 0.8) -> void:
	var c: Array[Vector3] = []
	for q: Array in [[-1, 1], [1, 1], [1, -1], [-1, -1]]:
		c.append(t * Vector3(float(q[0]) * meia.x, 0, float(q[1]) * meia.y))
	var ns: Array[Vector3] = [t.basis.z, t.basis.x, -t.basis.z, -t.basis.x]
	for i in 4:
		parede(mat, c[i], c[(i + 1) % 4], alto, ns[i].normalized(), cor * (0.92 + 0.08 * (i % 2)), pe)


## O tronco da base, com as medidas de textura daqui.
func tronco(mat: String, de: Vector3, ate: Vector3, r1: float, r2: float, cor: Color, lados := 7, ponta := Color.TRANSPARENT) -> void:
	var eixo := (ate - de).normalized()
	var u := eixo.cross(Vector3.RIGHT if absf(eixo.x) < 0.8 else Vector3.UP).normalized()
	var v := eixo.cross(u)
	var comp := de.distance_to(ate) / float(METROS_MUNDO[mat])
	var n0 := u
	for i in lados:
		var a := TAU * (i + 1) / lados
		var n1 := u * cos(a) + v * sin(a)
		var x0 := float(i) / lados
		var x1 := float(i + 1) / lados
		quadro(mat, [de + n0 * r1, de + n1 * r1, ate + n1 * r2, ate + n0 * r2],
			[Vector2(x0, comp), Vector2(x1, comp), Vector2(x1, 0), Vector2(x0, 0)], (n0 + n1).normalized(), [cor], [n0, n1, n1, n0])
		if ponta.a > 0.0:
			for lado: Array in [[de, r1, -eixo], [ate, r2, eixo]]:
				quadro(mat, [lado[0], lado[0] + n0 * lado[1], lado[0] + n1 * lado[1], lado[0]],
					[Vector2(0.1, 0.1), Vector2(0.14, 0.1), Vector2(0.14, 0.13), Vector2(0.1, 0.13)], lado[2], [ponta])
		n0 = n1
