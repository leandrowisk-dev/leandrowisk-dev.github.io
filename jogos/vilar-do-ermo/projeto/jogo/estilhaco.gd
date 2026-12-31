class_name Estilhaco
extends LaminaFria
## A habilidade principal: uma lasca de osso que corre em linha reta e atravessa alguns. Anda como a lâmina da Mão Fria, com
## outro desenho e a força de habilidade.

var _desenho: Node3D
## Já é a que volta: não volta outra vez.
var _volta := false


static func novo(palco: Palco, quem: Frade, regra: Dictionary, critico: bool) -> Estilhaco:
	var l := Estilhaco.new()
	l._preparar(palco, quem, regra, float(regra["dano_vezes"]), critico)
	l._elemento = regra["elemento"]
	l._desenho = LaminaFria.desenho() if l._elemento == "frio" else desenho_da_lasca()
	l._desenho.scale.z = 0.3
	l.add_child(l._desenho)
	return l


## A ponta de osso comprida, as farpas e o rasto de alma são do `ElementosAVista`.
static func desenho_da_lasca() -> Node3D:
	return desenho("lasca", 2.0)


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
