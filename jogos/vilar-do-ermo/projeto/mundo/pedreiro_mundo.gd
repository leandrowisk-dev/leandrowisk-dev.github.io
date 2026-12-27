class_name PedreiroMundo
extends Pedreiro
## O `Pedreiro` para o mundo aberto: tudo o que é sólido de um bloco vira UMA malha (as texturas são
## camadas de uma textura só) e toda a folhagem vira outra. Dois desenhos por bloco, mais as sombras.
##
## UV2 = (camada da textura, número da peça alta). O número deixa o sombreador baixar a casa que tapa a câmera.

const CAMADAS: Array[String] = ["terra", "calcada", "muro", "madeira", "palha", "telha", "cal", "lousa", "lavoura", "cantaria", "luz"]
const DO_MUNDO: Array[String] = ["telha", "cal", "lousa", "lavoura", "cantaria"]
const METROS_MUNDO := {"terra": 3.2, "calcada": 2.6, "muro": 2.4, "madeira": 0.9, "palha": 1.6, "recorte": 1.0, "luz": 1.0,
	"r_terra": 1.6, "r_erva": 1.6, "r_folhas": 1.6, "r_seixo": 1.6, "r_rocha": 1.15, "r_alvenaria": 1.9, "r_madeira": 0.8, "r_casca": 1.3,
	"telha": 2.4, "cal": 3.4, "lousa": 2.4, "lavoura": 3.0, "cantaria": 2.6}
## Para onde fica a câmera e de onde vem o sol. Face que não olha para nenhum dos dois não é feita.
const VISTA := Vector3(0.5255, 0.669, 0.5255)
const SOL := Vector3(-0.42, 0.731, 0.537)

static var _camadas: WeakRef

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


## Todas as texturas do mundo numa só, uma por camada.
static func camadas() -> Texture2DArray:
	if _camadas != null and _camadas.get_ref() != null:
		return _camadas.get_ref()
	var fotos: Array[Image] = []
	for c in CAMADAS:
		var img: Image
		if c == "luz":
			img = Image.create(256, 256, false, Image.FORMAT_L8)
			img.fill(Color.WHITE)
		else:
			img = (load(("res://mundo/texturas/" if c in DO_MUNDO else PASTA) + c + ".png") as Texture2D).get_image()
			img.clear_mipmaps()
			if img.is_compressed():
				img.decompress()
			img.convert(Image.FORMAT_L8)
			if img.get_size() != Vector2i(256, 256):
				img.resize(256, 256)
		img.generate_mipmaps()
		fotos.append(img)
	var t := Texture2DArray.new()
	t.create_from_images(fotos)
	_camadas = weakref(t)
	return t


func quadro(mat: String, p: Array[Vector3], uv: Array[Vector2], n: Vector3, cores: Array[Color], normais: Array[Vector3] = []) -> void:
	var m := folha if mat == "recorte" else pedra
	if m == pedra and not tudo and n.dot(VISTA) < -0.04 and n.dot(SOL) < 0.02:
		return
	# "r_rocha" = a camada "rocha" de `Relevo`, que o sombreador lê a partir da 20
	var marca := Vector2(20 + Relevo.CAMADAS.find(mat.substr(2)) if mat.begins_with("r_") else maxi(CAMADAS.find(mat), 0), quem)
	var ordem: Array = [0, 2, 1, 0, 3, 2] if (p[1] - p[0]).cross(p[2] - p[0]).dot(n) > 0.0 else [0, 1, 2, 0, 2, 3]
	if p[3] == p[2] or p[3] == p[0]:
		ordem = ordem.slice(0, 3)
	for i: int in ordem:
		m.pontos.append(p[i])
		m.normais.append(normais[i] if not normais.is_empty() else n)
		m.cores.append(cores[i % cores.size()])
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
