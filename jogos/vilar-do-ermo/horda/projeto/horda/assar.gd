extends SceneTree
## Transforma os modelos leves aprovados em gente de multidão. Não modela nada: só reduz a malha e grava a animação.
##   godot --headless --path projeto --script res://horda/assar.gd
## Em duas idas: com `-- --malhas` reduz e abre a costura nova (xatlas); `cozer.py` passa a pintura para ela; sem nada, junta tudo.
## Reduzir com a costura antiga parava em 2.000 a 3.200 triângulos: as emendas da pintura travam a redução.
## Sai em `assado/`, por personagem: malha para o MultiMesh (pesos em CUSTOM0), malha com ossos para o caminho dos esqueletos,
## imagem com os ossos (uma linha por quadro, três pontos por osso) e uma imagem de cor já com a sombra das dobras.

const GENTE := ["estevao-gil", "constanca-gil", "martim-peres", "maria-afonso", "sancha-rodrigues", "domingos-vasques",
	"afonso-pires", "catarina-esteves", "guiomar-nunes", "pero-anes", "lobo",
	"lacaio-do-ermo:comum", "lacaio-do-ermo:rala", "lacaio-do-ermo:remendada", "lacaio-do-ermo:elite"]
## Triângulos pedidos por figura. O primeiro é o da horda; os outros, para comparar.
const ALVOS := [1500, 1000, 2000]
const POR_S := 20.0
## Onde o olho procura primeiro: a redução gasta mais triângulos aqui. [pedaço do nome do osso, quanto vale a mais]
const VALE_MAIS := [["Head", 2.2], ["Foot", 1.8], ["Toe", 1.8], ["sec_arma", 1.6], ["cabeca", 1.6], ["queixo", 1.6], ["orelha", 1.6]]
const LADO := 512
const CLIPES := ["idle", "walk", "run", "attack", "attack_2", "hit", "death", "alert", "walk_back", "spawn"]
const CICLOS := ["idle", "walk", "run", "walk_back"]

var _indice := {}


func _initialize() -> void:
	DirAccess.make_dir_recursive_absolute("res://assado/bruto")
	await process_frame  # antes disto nada está na árvore, e as ações não mexem nos ossos
	var so_malhas := "--malhas" in OS.get_cmdline_user_args()
	for slug: String in GENTE:
		if so_malhas:
			_abrir_malhas(slug)
		else:
			_assar(slug)
	if so_malhas:
		quit()
		return
	var f := FileAccess.open("res://assado/assado.json", FileAccess.WRITE)
	f.store_string(JSON.stringify(_indice, "\t"))
	f.close()
	quit()


func _assar(quem: String) -> void:
	var slug := quem.replace(":", "-")
	var par := _cena(quem)
	var cena: Node3D = par[0]
	var malha: MeshInstance3D = par[1]
	var esq: Skeleton3D = cena.find_children("*", "Skeleton3D", true, false)[0]
	var toca: AnimationPlayer = cena.find_children("*", "AnimationPlayer", true, false)[0]
	var dados := malha.mesh.surface_get_arrays(0)
	var ficha := {"triangulos_antes": (dados[Mesh.ARRAY_INDEX] as PackedInt32Array).size() / 3, "ossos_antes": esq.get_bone_count(), "malhas": {}, "clipes": {}, "duas_faces": _duas_faces(slug)}

	var reduzidas := {}
	for alvo: int in ALVOS:
		reduzidas[alvo] = _ler_pronta(slug, alvo)
		_cor(slug, alvo)
	# só os ossos que a malha maior das reduzidas usa
	var usados: Array[int] = []
	for alvo: int in ALVOS:
		for v: Array in _dois_pesos(reduzidas[alvo]):
			for b: int in [v[0], v[1]]:
				if b not in usados:
					usados.append(b)
	usados.sort()
	for alvo: int in ALVOS:
		var a: Array = reduzidas[alvo]
		var pele := ArrayMesh.new()
		pele.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
		ResourceSaver.save(pele, "res://assado/%s_%d_pele.res" % [slug, alvo], ResourceSaver.FLAG_COMPRESS)
		ResourceSaver.save(_de_multidao(a, usados), "res://assado/%s_%d.res" % [slug, alvo], ResourceSaver.FLAG_COMPRESS)
		ficha["malhas"][str(alvo)] = {"triangulos": (a[Mesh.ARRAY_INDEX] as PackedInt32Array).size() / 3, "vertices": (a[Mesh.ARRAY_VERTEX] as PackedVector3Array).size()}

	# os ossos, quadro a quadro
	toca.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	var linhas: Array[PackedFloat32Array] = []
	for nome: String in CLIPES:
		if not toca.has_animation(nome):
			continue
		var anim := toca.get_animation(nome)
		var n := maxi(1, roundi(anim.length * POR_S))
		ficha["clipes"][nome] = {"linha": linhas.size(), "quadros": n, "dura": anim.length, "ciclo": nome in CICLOS}
		toca.play(nome, 0.0)
		for q in n + 1:  # o último repete o primeiro nos ciclos: a mistura entre quadros nunca sai do clipe
			var t := anim.length * q / n
			toca.seek(0.0 if nome in CICLOS and q == n else minf(t, anim.length - 0.0001), true)
			esq.force_update_all_bone_transforms()
			linhas.append(_ossos(esq, malha.skin, usados, malha))
	var queda: Dictionary = ficha["clipes"]["death"]
	if linhas[queda["linha"]] == linhas[int(queda["linha"]) + int(queda["quadros"])]:
		push_error("%s: a queda não mexeu os ossos" % slug)
	var larg := usados.size() * 3
	var img := Image.create(larg, linhas.size(), false, Image.FORMAT_RGBAF)
	for y in linhas.size():
		for x in larg:
			img.set_pixel(x, y, Color(linhas[y][x * 4], linhas[y][x * 4 + 1], linhas[y][x * 4 + 2], linhas[y][x * 4 + 3]))
	img.convert(Image.FORMAT_RGBAH)
	ResourceSaver.save(ImageTexture.create_from_image(img), "res://assado/%s_ossos.res" % slug)
	ficha["ossos"] = usados.size()
	ficha["linhas"] = linhas.size()
	ficha["kb_ossos"] = snappedf(img.get_data().size() / 1024.0, 0.1)
	var verts: int = ficha["malhas"][str(ALVOS[0])]["vertices"]
	ficha["kb_se_fosse_posicoes"] = snappedf(verts * linhas.size() * 12 / 1024.0, 1.0)  # posição em 4 meios-números e normal em 4 bytes
	_indice[slug] = ficha
	print("ASSADO %s: %s -> %s; ossos %d -> %d; %d quadros; %.0f KB de ossos (em posições seriam %.0f KB)" % [slug, ficha["triangulos_antes"], ficha["malhas"], ficha["ossos_antes"], usados.size(), linhas.size(), ficha["kb_ossos"], ficha["kb_se_fosse_posicoes"]])
	cena.queue_free()


func _cena(quem: String) -> Array:
	var pasta := quem.get_slice(":", 0)
	var qual := quem.get_slice(":", 1) if ":" in quem else ""
	var cena: Node3D = (load("res://elenco/%s/%s%s_leve.glb" % [pasta, pasta, "_variantes" if qual else ""]) as PackedScene).instantiate()
	root.add_child(cena)
	return [cena, cena.find_children(qual if qual else "*", "MeshInstance3D", true, false)[0]]


## Só a forma: solda por posição, reduz (meshoptimizer, o da própria Godot) e abre uma costura nova (xatlas).
func _abrir_malhas(quem: String) -> void:
	var par := _cena(quem)
	var dados := (par[1] as MeshInstance3D).mesh.surface_get_arrays(0)
	var pos: PackedVector3Array = dados[Mesh.ARRAY_VERTEX]
	var inchada := _inchar(dados, (par[1] as MeshInstance3D).skin)
	var solda := {}
	var unicos := PackedVector3Array()
	var medida := PackedVector3Array()
	var ind := PackedInt32Array()
	for i: int in dados[Mesh.ARRAY_INDEX]:
		if not solda.has(pos[i]):
			solda[pos[i]] = unicos.size()
			unicos.append(pos[i])
			medida.append(inchada[i])
		ind.append(solda[pos[i]])
	var limpo := []
	limpo.resize(Mesh.ARRAY_MAX)
	limpo[Mesh.ARRAY_VERTEX] = medida
	limpo[Mesh.ARRAY_INDEX] = ind
	for alvo: int in ALVOS:
		var st := SurfaceTool.new()
		st.create_from_arrays(limpo)
		var menos := st.generate_lod(1.0, alvo * 3)
		var b := SurfaceTool.new()
		b.begin(Mesh.PRIMITIVE_TRIANGLES)
		for i in menos:
			b.add_vertex(unicos[i])
		b.index()
		b.generate_normals()
		var m := b.commit()
		var erro := m.lightmap_unwrap(Transform3D.IDENTITY, 0.01)
		var a := m.surface_get_arrays(0)
		var f := FileAccess.open("res://assado/bruto/%s_%d.json" % [quem.replace(":", "-"), alvo], FileAccess.WRITE)
		f.store_string(JSON.stringify({"p": _chato(a[Mesh.ARRAY_VERTEX]), "uv": _chato(a[Mesh.ARRAY_TEX_UV2]), "i": Array(a[Mesh.ARRAY_INDEX])}, "", true, true))
		f.close()
		print("ASSADO malha %s %d: %d triângulos, %d vértices (erro %d)" % [quem, alvo, menos.size() / 3, (a[Mesh.ARRAY_VERTEX] as PackedVector3Array).size(), erro])
	(par[0] as Node).queue_free()


## A redução decide pelo tamanho do erro. Com a cabeça e os pés inchados só para essa conta, o erro ali pesa mais e eles ficam.
## Os vértices que sobram são os originais: nada muda de lugar.
func _inchar(dados: Array, pele: Skin) -> PackedVector3Array:
	var pos: PackedVector3Array = dados[Mesh.ARRAY_VERTEX]
	var o: PackedInt32Array = dados[Mesh.ARRAY_BONES]
	var p: PackedFloat32Array = dados[Mesh.ARRAY_WEIGHTS]
	var k: int = o.size() / pos.size()
	var vezes := {}
	var centro := {}
	for b in pele.get_bind_count():
		for v: Array in VALE_MAIS:
			if String(v[0]) in String(pele.get_bind_name(b)):
				vezes[b] = float(v[1]) - 1.0
				centro[b] = pele.get_bind_pose(b).affine_inverse().origin
	var saida := pos.duplicate()
	for i in pos.size():
		for j in k:
			var b := o[i * k + j]
			if vezes.has(b):
				saida[i] += (pos[i] - (centro[b] as Vector3)) * float(vezes[b]) * p[i * k + j]
	return saida


func _chato(v: Variant) -> Array:
	var s := []
	for p: Variant in v:
		if p is Vector3:
			s.append_array([p.x, p.y, p.z])
		else:
			s.append_array([p.x, p.y])
	return s


## A malha veio feita à mão, com panos de uma folha só: desenham-se as duas faces.
func _duas_faces(slug: String) -> bool:
	return (JSON.parse_string(FileAccess.get_file_as_string("res://assado/bruto/%s_%d_pronta.json" % [slug, ALVOS[0]])) as Dictionary).get("duas_faces", false)


## Os dois ossos que mais mandam em cada vértice: [osso, osso, peso do primeiro].
func _dois_pesos(a: Array) -> Array:
	var saida := []
	var o: PackedInt32Array = a[Mesh.ARRAY_BONES]
	var p: PackedFloat32Array = a[Mesh.ARRAY_WEIGHTS]
	var k: int = o.size() / (a[Mesh.ARRAY_VERTEX] as PackedVector3Array).size()
	for i in o.size() / k:
		var m1 := 0
		var m2 := -1
		for j in range(1, k):
			if p[i * k + j] > p[i * k + m1]:
				m2 = m1
				m1 = j
			elif m2 < 0 or p[i * k + j] > p[i * k + m2]:
				m2 = j
		var soma := p[i * k + m1] + p[i * k + m2]
		saida.append([o[i * k + m1], o[i * k + m2] if p[i * k + m2] > 0.0 else o[i * k + m1], p[i * k + m1] / soma])
	return saida


func _de_multidao(a: Array, usados: Array[int]) -> ArrayMesh:
	var pares := PackedFloat32Array()
	for v: Array in _dois_pesos(a):
		pares.append_array([usados.find(v[0]), usados.find(v[1]), v[2], 0.0])
	var b := a.duplicate()
	b[Mesh.ARRAY_BONES] = null
	b[Mesh.ARRAY_WEIGHTS] = null
	b[Mesh.ARRAY_CUSTOM0] = pares
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, b, [], {}, Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
	return m


func _ossos(esq: Skeleton3D, pele: Skin, usados: Array[int], malha: MeshInstance3D) -> PackedFloat32Array:
	var linha := PackedFloat32Array()
	var ate_cena := Transform3D.IDENTITY
	var no: Node = esq
	while no is Node3D and no.get_parent() != root:
		ate_cena = (no as Node3D).transform * ate_cena
		no = no.get_parent()
	for b in usados:
		var nome := pele.get_bind_name(b)
		var osso := esq.find_bone(nome) if nome != &"" else pele.get_bind_bone(b)
		var t := ate_cena * esq.get_bone_global_pose(osso) * pele.get_bind_pose(b)
		linha.append_array([t.basis.x.x, t.basis.y.x, t.basis.z.x, t.origin.x, t.basis.x.y, t.basis.y.y, t.basis.z.y, t.origin.y, t.basis.x.z, t.basis.y.z, t.basis.z.z, t.origin.z])
	return linha


## A malha reduzida, já com a costura nova, os pesos e a luz de cada canto (feita por `cozer.py`).
func _ler_pronta(slug: String, alvo: int) -> Array:
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assado/bruto/%s_%d_pronta.json" % [slug, alvo]))
	var saida := []
	saida.resize(Mesh.ARRAY_MAX)
	saida[Mesh.ARRAY_VERTEX] = _em3(d["p"])
	saida[Mesh.ARRAY_NORMAL] = _em3(d["n"])
	var uv := PackedVector2Array()
	for i in range(0, (d["uv"] as Array).size(), 2):
		uv.append(Vector2(d["uv"][i], d["uv"][i + 1]))
	saida[Mesh.ARRAY_TEX_UV] = uv
	saida[Mesh.ARRAY_BONES] = PackedInt32Array(d["o"])
	saida[Mesh.ARRAY_WEIGHTS] = PackedFloat32Array(d["w"])
	saida[Mesh.ARRAY_INDEX] = PackedInt32Array(d["i"])
	return saida


func _em3(a: Array) -> PackedVector3Array:
	var v := PackedVector3Array()
	for i in range(0, a.size(), 3):
		v.append(Vector3(a[i], a[i + 1], a[i + 2]))
	return v


## Um material só, com uma imagem: a cor já escurecida nas dobras.
func _cor(slug: String, alvo: int) -> void:
	var cor := Image.load_from_file(ProjectSettings.globalize_path("res://assado/bruto/%s_%d.png" % [slug, alvo]))
	cor.generate_mipmaps()
	var final := PortableCompressedTexture2D.new()
	final.keep_compressed_buffer = true
	final.create_from_image(cor, PortableCompressedTexture2D.COMPRESSION_MODE_LOSSY, false, 0.85)
	ResourceSaver.save(final, "res://assado/%s_%d_cor.res" % [slug, alvo])
