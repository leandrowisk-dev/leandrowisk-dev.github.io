class_name Estilhaco
extends LaminaFria
## A habilidade principal: uma lasca de osso que corre em linha reta e atravessa alguns. Anda como a lâmina da Mão Fria, com
## outro desenho e a força de habilidade.

const OSSO := Color(0.97, 0.94, 0.82)
const LUZ := Color(0.36, 1.0, 0.76)
var _desenho: MeshInstance3D
## Já é a que volta: não volta outra vez.
var _volta := false
static var _lasca: ArrayMesh
static var _cor: StandardMaterial3D


static func novo(palco: Palco, quem: Frade, regra: Dictionary, critico: bool) -> Estilhaco:
	var l := Estilhaco.new()
	l._preparar(palco, quem, regra, float(regra["dano_vezes"]), critico)
	l._elemento = regra["elemento"]
	l._desenho = LaminaFria.desenho() if l._elemento == "frio" else desenho_da_lasca()
	l._desenho.scale.z = 0.3
	l.add_child(l._desenho)
	return l


## Uma ponta de osso comprida, duas farpas e o rasto de luz atrás: 7 m se lêem de cima, a 14 m. Um desenho só.
static func desenho_da_lasca() -> MeshInstance3D:
	if _lasca == null:
		var s := SurfaceTool.new()
		s.begin(Mesh.PRIMITIVE_TRIANGLES)
		for c: Array in [[0.0, 0.85, 0.15, 0.0], [-0.2, 0.42, 0.08, -0.15], [0.2, 0.42, 0.08, -0.15]]:
			var ponta := Vector3(float(c[0]) * 0.4, 0, c[1])
			var cauda := Vector3(float(c[0]) * 1.4, 0, -0.55 + float(c[3]))
			for i in 4:
				var a := _no_anel(i, c)
				var b := _no_anel(i + 1, c)
				for v: Array in [[ponta, Color.WHITE], [a, OSSO], [b, OSSO * 0.86], [cauda, OSSO * 0.7], [b, OSSO * 0.86], [a, OSSO]]:
					s.set_color(Color(v[1], 1.0))
					s.add_vertex(v[0])
		# rasto: duas fitas cruzadas que somem para trás
		for lado: Vector3 in [Vector3(0.24, 0, 0), Vector3(0, 0.2, 0)]:
			var perto := Vector3(0, 0, 0.1)
			var fim := Vector3(0, 0, -2.3)
			for v: Array in [[perto - lado, 0.85], [perto + lado, 0.85], [fim, 0.0]]:
				s.set_color(Color(LUZ, v[1]))
				s.add_vertex(v[0])
		_lasca = s.commit()
		_cor = StandardMaterial3D.new()
		_cor.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		_cor.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		_cor.vertex_color_use_as_albedo = true
		_cor.cull_mode = BaseMaterial3D.CULL_DISABLED
	var no := MeshInstance3D.new()
	no.mesh = _lasca
	no.material_override = _cor
	no.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return no


## Vai e volta: do fim do caminho corre para ele e fere outra vez, com menos força.
func _ao_parar() -> void:
	if _volta or not _regra.has("volta_dano_vezes") or not is_instance_valid(de) or not de.vivo():
		return
	var d := de.position - position
	d.y = 0.0
	if d.length() < 0.8:
		return
	var l := Estilhaco.novo(_palco, de, _regra.merged({"dano_vezes": _vezes * float(_regra["volta_dano_vezes"]), "alcance": d.length()}, true), _critico)
	l._volta = true
	l._golpe = _golpe
	l.rumo = d.normalized()
	l.position = position
	l.rotation.y = atan2(d.x, d.z)
	_palco.add_child(l)


## O rasto cresce com o caminho andado: ao sair da mão não aparece às costas dele.
func _physics_process(delta: float) -> void:
	super(delta)
	_desenho.scale.z = minf(_desenho.scale.z + delta * 5.0, 1.0)


static func _no_anel(i: int, c: Array) -> Vector3:
	return Vector3(cos(i * PI / 2.0), sin(i * PI / 2.0) * 0.7, 0) * float(c[2]) + Vector3(c[0], 0, c[3])


func _pegar(c: Campones) -> bool:
	de.comando.golpe = _golpe
	if pegos.is_empty():
		_palco.mirar_em(c, de)
	pegos.append(c)
	var na_linha := c.coberto()
	var parte := float(_regra["linha_fechada"]["dano_vezes"]) if na_linha else 1.0
	var base := float(de.comando.heroi.da_classe()["dano_base"]) * _vezes * parte * c.cede_vezes()
	Eventos.estilhaco_pegou.emit(c.global_position + Vector3(0, ALTURA, 0), rumo)
	var antes := c.vida
	var saiu := de.comando.critico_em(c, _critico, _regra["id"])
	if _regra.has("sangramento_pct"):  # Lasca funda
		de.comando.no_estado = {"sangramento": {"vezes": 1.0 + float(_regra["sangramento_pct"]) / 100.0}, "lentidao": {"mais_s": float(_regra["lentidao_mais_s"])}}
	de.ferir_com(c, de.comando.habilidade_em(c, base, saiu, _elemento), _elemento, _regra["id"], saiu)
	de.comando.no_estado = {}
	if _regra.has("cravada_s") and c.vivo() and not _volta:
		c.cravar(roundi((antes - c.vida) * float(_regra["detona_parte"])), float(_regra["cravada_s"]))
	return pegos.size() >= (int(_regra["linha_fechada"]["atravessa"]) if na_linha else int(_regra["atravessa"]))
