class_name BolaDoCajado
extends LaminaFria
## O golpe do Cajado: uma bola de luz que sai da cabeça dele, corre reta e rebenta na primeira pessoa, na parede ou no fim do alcance.
## Só quem ela atinge é empurrado e interrompido; os que estão à volta levam uma parte.

const ENTRA_NA_LINHA_S := 0.12
const COR := Color("#2fe8b4")
var cor := COR
var _desenho: Node3D
var _ponta := Vector3.ZERO
var _t := 0.0


static func atirar(palco: Palco, quem: Frade, golpe: Dictionary, vezes: float, critico: bool) -> BolaDoCajado:
	var b := BolaDoCajado.new()
	b._preparar(palco, quem, golpe["tiro"].merged({"alvos": golpe["alvos"], "empurra_m": golpe["empurra_m"], "empurra_na_queda_m": golpe["empurra_na_queda_m"]}), vezes, critico)
	b._elemento = quem.comando.heroi.elemento_da_arma()
	b.cor = Color(String(golpe["tiro"]["cor"])) if b._elemento == "" else Color(String(Dados.tabela("elementos")["elementos"][b._elemento]["borda"]))
	b._desenho = desenho("bola", float(ArcoDoGolpe.tinta_de(golpe, b._elemento)["de_que"]))
	b.add_child(b._desenho)
	return b


## Já na cena: quem está entre ele e a ponta do cajado também é atingido.
func sair() -> void:
	_ponta = global_transform.affine_inverse() * de.ponto("cajado")
	_correr(minf(float(_regra["sai_a_m"]), _resta))
	_ponta -= Vector3(0, 0, float(_regra["sai_a_m"]))
	_desenho.position = _ponta


## Só o desenho: sai da ponta de verdade e em dois ou três quadros está na linha da regra.
func _process(delta: float) -> void:
	_t += delta
	_desenho.position = _ponta * clampf(1.0 - _t / ENTRA_NA_LINHA_S, 0.0, 1.0)
	_desenho.scale = Vector3(1, 1, clampf(_t * 6.0, 0.15, 1.0))


func _pegar(c: Campones) -> bool:
	var onde := c.position
	_ferir(c, onde)
	c.empurrar(rumo * float(_regra["empurra_m"] if c.vivo() else _regra["empurra_na_queda_m"]) * float(c.ficha["empurrao"]))
	Eventos.bola_rebentou.emit(onde + Vector3(0, ALTURA, 0), float(_regra["raio"]), cor)
	return true


## `c` = o atingido, ou null se ela rebentou no chão ou na parede: aí só há quem está em volta.
func _ferir(c: Campones, onde: Vector3) -> void:
	de.comando.golpe = _golpe
	var todos := _em_volta(c, onde)
	if todos.is_empty():
		return
	de.golpe_pegou(todos[0])
	_palco.mirar_em(todos[0], de)
	pegos.append_array(todos)
	if c:
		de.ferir_a_todos([c], _forca(1.0), _elemento, "golpe", _critico)
		todos.erase(c)
	de.ferir_a_todos(todos, _forca(float(_regra["em_volta_vezes"])), _elemento, "golpe_em_volta", _critico)


func _forca(parte: float) -> Callable:
	return func(quem: Campones, saiu: bool) -> int: return de.comando.golpe_em(quem, _vezes * parte, saiu, _elemento)


## Quem o estouro pega: o atingido e os mais perto dele, sem atravessar parede.
func _em_volta(c: Campones, onde: Vector3) -> Array[Campones]:
	var saida: Array[Campones] = []
	if c:
		saida.append(c)
	var perto: Array[Campones] = []
	for outro: Campones in _palco.camponeses:
		if outro != c and de.rival(outro) and outro.is_in_group(Lutador.GRUPO) and outro.estado not in [Campones.Estado.ENTRA, Campones.Estado.FOGE] \
				and outro.position.distance_to(onde) <= float(_regra["raio"]) and (_palco.terreno == null or _palco.terreno.em_reta(onde, outro.position)):
			perto.append(outro)
	perto.sort_custom(func(a: Campones, b: Campones) -> bool: return a.position.distance_to(onde) < b.position.distance_to(onde))
	saida.append_array(perto.slice(0, int(_regra["alvos"]) - saida.size()))
	return saida


func _acabar(onde: Vector3) -> void:
	_ferir(null, onde)
	super(onde)
	Eventos.bola_rebentou.emit(onde + Vector3(0, ALTURA, 0), 0.0 if pegos.is_empty() else float(_regra["raio"]), cor)
