class_name Quebravel
extends StaticBody3D
## Coisa que quebra com tiro: garrafa, lampada, vidraca, estufa de salgado.

signal quebrou

var cor := Color(0.4, 0.6, 0.35)
var segura_bala := false
var cacos := 1            ## quantos estouros de caco espalhar pela area
var area := Vector3.ZERO
var luz: Light3D
var _foi := false

func levar_bala(pos: Vector3, dir: Vector3) -> bool:
	estourar(pos, dir)
	return segura_bala

func estourar(pos: Vector3, dir: Vector3) -> void:
	if _foi:
		return
	_foi = true
	quebrou.emit()
	Efeitos.vidro(pos, dir, cor)
	for i in cacos - 1:
		var p := global_position + global_basis * (Vector3(randf() - 0.5, randf() - 0.5, randf() - 0.5) * area)
		Efeitos.vidro(p, dir, cor)
	if luz:
		luz.queue_free()
	queue_free()
