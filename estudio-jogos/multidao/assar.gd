extends SceneTree
## Transforma um modelo leve aprovado em gente de multidão. Não modela nada: só reduz a malha e grava a animação.
## Chamado por `multidao.py`, em duas idas, com `cozer.py` no meio:
##   godot --headless --path <projeto> --script <isto> -- --malhas --bruto=<pasta> --gente=<slug>:<triângulos>,...
##   godot --headless --path <projeto> --script <isto> -- --bruto=<pasta> --gente=...
## A 1ª reduz e abre uma costura nova (reduzir com a antiga para em 2.000 a 3.200 triângulos: as emendas da pintura travam).
## A 2ª junta tudo em res://multidao/: <slug>.res (malha para o MultiMesh, dois ossos por canto em CUSTOM0), <slug>_ossos.res
## (uma linha por quadro, três pontos por osso), <slug>_cor.res (cor já com a sombra das dobras) e <slug>.json (as ações).

const POR_S := 20.0
const PASTA := "res://multidao"
## Onde o olho procura primeiro: a redução gasta mais triângulos aqui. [pedaço do nome do osso, quanto vale a mais]
const VALE_MAIS := [["Head", 2.2], ["Foot", 1.8], ["Toe", 1.8], ["sec_arma", 1.6], ["cabeca", 1.6], ["queixo", 1.6], ["orelha", 1.6]]

var _bruto := ""


func _initialize() -> void:
	await process_frame  # antes disto nada está na árvore, e as ações não mexem nos ossos
	var gente: PackedStringArray = []
	var so_malhas := false
	for a in OS.get_cmdline_user_args():
		if a == "--malhas":
			so_malhas = true
		elif a.begins_with("--bruto="):
			_bruto = a.trim_prefix("--bruto=")
		elif a.begins_with("--gente="):
			gente = a.trim_prefix("--gente=").split(",")
	DirAccess.make_dir_recursive_absolute(PASTA)
	for quem in gente:
		if so_malhas:
			_abrir_malha(quem.get_slice(":", 0), int(quem.get_slice(":", 1)))
		else:
			_assar(quem.get_slice(":", 0))
	quit()


func _assar(slug: String) -> void:
	var par := _cena(slug)
	var cena: Node3D = par[0]
	var malha: MeshInstance3D = par[1]
	var esq: Skeleton3D = cena.find_children("*", "Skeleton3D", true, false)[0]
	var toca: AnimationPlayer = cena.find_children("*", "AnimationPlayer", true, false)[0]
	var pronta: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("%s/%s_pronta.json" % [_bruto, slug]))
	var a := _malha_pronta(pronta)
	var usados: Array[int] = []
	for v: Array in _dois_pesos(a):
		for b: int in [v[0], v[1]]:
			if b not in usados:
				usados.append(b)
	usados.sort()
	ResourceSaver.save(_de_multidao(a, usados), "%s/%s.res" % [PASTA, slug], ResourceSaver.FLAG_COMPRESS)
	_cor(slug)

	var ficha := {"triangulos": (a[Mesh.ARRAY_INDEX] as PackedInt32Array).size() / 3, "duas_faces": pronta.get("duas_faces", false), "clipes": {}, "pontos": {}}
	for osso: String in pronta.get("pontos", []):
		ficha["pontos"][osso] = []
	toca.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	var linhas: Array[PackedFloat32Array] = []
	for nome in toca.get_animation_list():
		var anim := toca.get_animation(nome)
		var ciclo := anim.loop_mode != Animation.LOOP_NONE
		var n := maxi(1, roundi(anim.length * POR_S))
		ficha["clipes"][nome] = {"linha": linhas.size(), "quadros": n, "dura": anim.length, "ciclo": ciclo}
		toca.play(nome, 0.0)
		for q in n + 1:  # nos ciclos o último repete o primeiro: a mistura entre quadros nunca sai da ação
			toca.seek(0.0 if ciclo and q == n else minf(anim.length * q / n, anim.length - 0.0001), true)
			esq.force_update_all_bone_transforms()
			linhas.append(_ossos(esq, malha.skin, usados))
			for osso: String in ficha["pontos"]:
				(ficha["pontos"][osso] as Array).append(_ponto(esq, osso))
	var queda: Dictionary = ficha["clipes"]["death"]
	if linhas[queda["linha"]] == linhas[int(queda["linha"]) + int(queda["quadros"])]:
		push_error("%s: a queda não mexeu os ossos" % slug)
	var larg := usados.size() * 3
	var img := Image.create_from_data(larg, linhas.size(), false, Image.FORMAT_RGBAF, _juntar(linhas).to_byte_array())
	img.convert(Image.FORMAT_RGBAH)
	ResourceSaver.save(ImageTexture.create_from_image(img), "%s/%s_ossos.res" % [PASTA, slug], ResourceSaver.FLAG_COMPRESS)
	var f := FileAccess.open("%s/%s.json" % [PASTA, slug], FileAccess.WRITE)
	f.store_string(JSON.stringify(ficha, "", true, true))
	f.close()
	print("ASSADO %s: %d triângulos, %d ossos, %d quadros" % [slug, ficha["triangulos"], usados.size(), linhas.size()])
	cena.queue_free()


func _juntar(linhas: Array[PackedFloat32Array]) -> PackedFloat32Array:
	var tudo := PackedFloat32Array()
	for l in linhas:
		tudo.append_array(l)
	return tudo


func _cena(slug: String) -> Array:
	var elenco: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://dados/elenco.json"))
	var cena: Node3D = (load(elenco[slug]["cena"]) as PackedScene).instantiate()
	root.add_child(cena)
	return [cena, cena.find_children("*", "MeshInstance3D", true, false)[0]]


## Só a forma: solda por posição, reduz (meshoptimizer, o da própria Godot) e abre uma costura nova (xatlas).
func _abrir_malha(slug: String, alvo: int) -> void:
	var par := _cena(slug)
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
	var st := SurfaceTool.new()
	st.create_from_arrays(limpo)
	var b := SurfaceTool.new()
	b.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in st.generate_lod(1.0, alvo * 3):
		b.add_vertex(unicos[i])
	b.index()
	b.generate_normals()
	var m := b.commit()
	if m.lightmap_unwrap(Transform3D.IDENTITY, 0.01) != OK:
		push_error("%s: não consegui abrir a costura" % slug)
	var a := m.surface_get_arrays(0)
	var f := FileAccess.open("%s/%s.json" % [_bruto, slug], FileAccess.WRITE)
	f.store_string(JSON.stringify({"p": _chato(a[Mesh.ARRAY_VERTEX]), "uv": _chato(a[Mesh.ARRAY_TEX_UV2]), "i": Array(a[Mesh.ARRAY_INDEX])}, "", true, true))
	f.close()
	(par[0] as Node).queue_free()


## A redução decide pelo tamanho do erro. Com a cabeça e os pés inchados só para essa conta, o erro ali pesa mais e eles ficam.
## Os cantos que sobram são os originais: nada muda de lugar.
func _inchar(dados: Array, pele: Skin) -> PackedVector3Array:
	var pos: PackedVector3Array = dados[Mesh.ARRAY_VERTEX]
	var o: PackedInt32Array = dados[Mesh.ARRAY_BONES]
	var p: PackedFloat32Array = dados[Mesh.ARRAY_WEIGHTS]
	var k := o.size() / pos.size()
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
		s.append_array([p.x, p.y, p.z] if p is Vector3 else [p.x, p.y])
	return s


## Os dois ossos que mais mandam em cada canto: [osso, osso, peso do primeiro].
func _dois_pesos(a: Array) -> Array:
	var saida := []
	var o: PackedInt32Array = a[Mesh.ARRAY_BONES]
	var p: PackedFloat32Array = a[Mesh.ARRAY_WEIGHTS]
	var k := o.size() / (a[Mesh.ARRAY_VERTEX] as PackedVector3Array).size()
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


## Do esqueleto até a raiz da cena.
func _ate_a_cena(esq: Skeleton3D) -> Transform3D:
	var t := Transform3D.IDENTITY
	var no: Node = esq
	while no is Node3D and no.get_parent() != root:
		t = (no as Node3D).transform * t
		no = no.get_parent()
	return t


func _ossos(esq: Skeleton3D, pele: Skin, usados: Array[int]) -> PackedFloat32Array:
	var linha := PackedFloat32Array()
	var ate := _ate_a_cena(esq)
	for b in usados:
		var nome := pele.get_bind_name(b)
		var osso := esq.find_bone(nome) if nome != &"" else pele.get_bind_bone(b)
		var t := ate * esq.get_bone_global_pose(osso) * pele.get_bind_pose(b)
		linha.append_array([t.basis.x.x, t.basis.y.x, t.basis.z.x, t.origin.x, t.basis.x.y, t.basis.y.y, t.basis.z.y, t.origin.y, t.basis.x.z, t.basis.y.z, t.basis.z.z, t.origin.z])
	return linha


## Onde está um osso e para onde olha, sem a escala: [giro x, y, z, w, lugar x, y, z]. É a conta de `Ator.osso_em`.
func _ponto(esq: Skeleton3D, nome: String) -> Array:
	var osso := esq.find_bone(nome)
	if osso < 0:
		push_error("não há o osso %s" % nome)
		return [0, 0, 0, 1, 0, 0, 0]
	var pai := _ate_a_cena(esq) * esq.get_bone_global_pose(esq.get_bone_parent(osso))
	var g := (pai.basis.orthonormalized() * Basis(esq.get_bone_pose_rotation(osso))).get_rotation_quaternion()
	var p := pai * esq.get_bone_pose_position(osso)
	return [g.x, g.y, g.z, g.w, p.x, p.y, p.z].map(func(x: float) -> float: return snappedf(x, 0.0001))


## A malha já com a costura nova, os pesos e a luz de cada canto (feita por `cozer.py`).
func _malha_pronta(d: Dictionary) -> Array:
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


func _cor(slug: String) -> void:
	var cor := Image.load_from_file("%s/%s.png" % [_bruto, slug])
	cor.generate_mipmaps()
	var final := PortableCompressedTexture2D.new()
	final.keep_compressed_buffer = true  # sem isto a imagem sai vazia
	final.create_from_image(cor, PortableCompressedTexture2D.COMPRESSION_MODE_LOSSY, false, 0.85)
	ResourceSaver.save(final, "%s/%s_cor.res" % [PASTA, slug])
