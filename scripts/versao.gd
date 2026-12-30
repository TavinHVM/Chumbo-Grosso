extends Node
## Versao do jogo (o numero mora so em config/version, no project.godot), rostos da turma e o instalador.
## Fica em primeiro nos autoloads: o pacote dos rostos tem que entrar antes de qualquer personagem ser carregado.

const LANCADOR := "Chumbo Grosso.exe"
const ROSTOS := "rostos.pck"

var com_rostos := false

func _init() -> void:
	# no editor o executavel e o do Godot, e os rostos ja estao na pasta do projeto
	if not OS.has_feature("template") or OS.has_feature("web"):
		return
	var pacote := OS.get_executable_path().get_base_dir().path_join(ROSTOS)
	if FileAccess.file_exists(pacote):
		com_rostos = ProjectSettings.load_resource_pack(pacote)
		if not com_rostos:
			push_warning("rostos.pck nao abriu, o jogo segue com os figurantes")

func texto() -> String:
	return ProjectSettings.get_setting("application/config/version", "")

## O instalador mora uma pasta acima do jogo. Vazio se o jogo nao foi instalado por ele
func instalador() -> String:
	if not OS.has_feature("windows") or not OS.has_feature("template"):
		return ""
	var pasta := OS.get_executable_path().get_base_dir()
	var exe := pasta.get_base_dir().path_join(LANCADOR)
	return exe if FileAccess.file_exists(pasta.path_join("manifesto.json")) and FileAccess.file_exists(exe) else ""

## Abre o instalador, que espera este processo sair pra poder trocar os arquivos
func procurar_atualizacao() -> void:
	if OS.create_process(instalador(), ["--procurar", "--esperar", str(OS.get_process_id())]) > 0:
		Ajustes.fechar()
