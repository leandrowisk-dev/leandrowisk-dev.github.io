class_name NomesDoChao
extends Control
## O nome das peças Raras e Lendárias caídas perto dele, com os losangos da raridade. Com mais de três por perto, só o da melhor.

const PERTO_M := 6.0
const DE := {"raro": 22, "lendario": 26}

var despojos: Despojos
var frade: Node3D
var _tinha := false


func _init() -> void:
	name = "Nomes do chão"
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _process(_delta: float) -> void:
	var ha := is_instance_valid(despojos) and not despojos.no_chao.is_empty()
	if ha or _tinha:
		_tinha = ha
		queue_redraw()


## As que se nomeiam agora: [{item, no}].
func quais() -> Array:
	if not is_instance_valid(despojos) or not is_instance_valid(frade):
		return []
	var perto := despojos.no_chao.filter(func(n: Dictionary) -> bool: return DE.has(n["item"]["raridade"]) and frade.position.distance_to(n["onde"]) <= PERTO_M)
	if perto.size() <= 3:
		return perto
	perto.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return _valor(a["item"]) > _valor(b["item"]))
	return perto.slice(0, 1)


static func _valor(item: Dictionary) -> int:
	return int(item["poder"]) + (1000 if item["raridade"] == "lendario" else 0)


func _draw() -> void:
	var camera := get_viewport().get_camera_3d()
	if camera == null:
		return
	var ditos: Array[Array] = []
	for n: Dictionary in quais():
		var item: Dictionary = n["item"]
		var tam := mini(Estilo.corpo(DE[item["raridade"]]), 30)
		var larg := Estilo.titulo().get_string_size(Itens.nome(item), HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x
		var pontos := Itens.pontos(item) * 15.0 + 6.0
		var c := camera.unproject_position((n["onde"] as Vector3) + Vector3(0, 0, 0.55))
		var o := Vector2(clampf(c.x - (larg + pontos) / 2.0, 8.0, size.x - larg - pontos - 8.0), c.y + tam)
		ditos.append([item, tam, larg, pontos, o])
	for d in ditos:
		Folhas.por(self, "luta", "halo", Rect2((d[4] as Vector2) + Vector2(-26.0, -float(d[1]) * 1.2), Vector2(float(d[2]) + float(d[3]) + 52.0, float(d[1]) * 1.9)), Color(0, 0, 0, 0.75))
		for i in Itens.pontos(d[0]):
			Folhas.no_meio(self, "luta", "s_losango", (d[4] as Vector2) + Vector2(6.0 + i * 15.0, -float(d[1]) * 0.33), 14.0, Itens.cor(d[0]))
	for d in ditos:
		var o: Vector2 = d[4] + Vector2(d[3], 0)
		draw_string(Estilo.titulo(), o + Vector2(0, 2), Itens.nome(d[0]), HORIZONTAL_ALIGNMENT_LEFT, -1, d[1], Color(0, 0, 0, 0.9))
		draw_string(Estilo.titulo(), o, Itens.nome(d[0]), HORIZONTAL_ALIGNMENT_LEFT, -1, d[1], Itens.cor(d[0]).lightened(0.15))
