class_name AvisoDasMetas
extends RefCounted
## Diz quando uma meta de Missões se cumpre e qual entrou no lugar. Espera pelo sossego o tempo que for preciso: nunca fala por cima da
## luta, das Ondas, de um prêmio por escolher ou de outro texto. Ao abrir o jogo só toma nota: o que já estava feito não se anuncia.

const CUMPRIDA := "Meta cumprida: %s"
const VARIAS := "%d metas cumpridas"
const AGORA := "Agora: %s"

var _de: Jornada
var _tem: Array[Dictionary] = []
var _feitas: Array[String] = []
var _falta := 0.0


func passo(delta: float, j: Jornada, hud: Hud) -> void:
	_falta -= delta
	if j == _de and _falta > 0.0:
		return
	_falta = float(Dados.tabela("metas")["aviso"]["confere_a_cada_s"])
	var antes := _tem
	_tem = Metas.do_vale(j)
	if j != _de:
		_de = j
		_feitas.clear()
		_ids_ditos = _ids(_tem)
		return
	for m in antes:
		if Metas.cumprida(j, m):
			_feitas.append(m["nome"])
			if j.destino != "" and j.destino == m["leva"]:
				j.destino = ""
	if _feitas.is_empty():
		_ids_ditos = _ids(_tem)
	elif pode_falar(j, hud):
		hud.voz.pedir(Voz.Ordem.CONSELHO, frase(), Estilo.DESTAQUE.lightened(0.3), float(Dados.tabela("metas")["aviso"]["dura_s"]), Hud.ESPERA_S)
		_feitas.clear()
		_ids_ditos = _ids(_tem)


## As metas que ele já conhecia antes do que está por dizer.
var _ids_ditos: Array = []


static func _ids(de: Array[Dictionary]) -> Array:
	return de.map(func(m: Dictionary) -> String: return m["id"])


func frase() -> String:
	var linhas := PackedStringArray([CUMPRIDA % _feitas[0] if _feitas.size() == 1 else VARIAS % _feitas.size()])
	for m in _tem:
		if m["id"] not in _ids_ditos:
			linhas.append(AGORA % m["nome"])
			break
	return "\n".join(linhas)


static func pode_falar(j: Jornada, hud: Hud) -> bool:
	var o := j.atividades.ondas
	var m := j.atividades.masmorra
	return j.pode_guardar() and not o.andando() and not o.deve() and not m.andando() and not m.deve() and j.despojos.pendente.is_empty() and hud.calado()


## As letras que estes avisos usam, para a tela de carregamento.
static func frases() -> Array[String]:
	return [CUMPRIDA, VARIAS, AGORA] as Array[String]
