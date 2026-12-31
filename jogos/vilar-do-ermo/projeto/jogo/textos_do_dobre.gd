class_name TextosDoDobre
extends RefCounted
## O que se lê no alto da tela enquanto ele dobra o sino da praça.


static func na_praca(ajudantes: int, ele: bool) -> String:
	if ajudantes > 0:
		return "Os seus seguram a praça"
	return "Você segura a praça" if ele else "Volte ao meio da praça"


static func frases() -> Array[String]:
	return [na_praca(1, true), na_praca(0, true), na_praca(0, false)]
