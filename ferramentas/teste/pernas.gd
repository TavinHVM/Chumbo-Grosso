extends SceneTree
# prova das pernas: simula teclas e mede em todo quadro. pe torto = bico fora do quadril; cruzou; tornozelo solto; e tira foto de tras e de frente
var q=0; var j; var L=[["parado",[]],["W",["frente"]],["W+D",["frente","direita"]],["D",["direita"]],["A",["esquerda"]],["S",["tras"]],["S+A",["tras","esquerda"]],["A-D-A-D",["alterna"]],["WD-WA",["diagonal"]],["W-S",["vaivem"]],["D-SD",["quina"]]]
var n=0; var k=0; var r={}; var cam; var im: Image; const S=190; const N=9; const DUR=130
const T=["frente","tras","esquerda","direita"]
func aperta(l): 
	for t in T: 
		if t in l: Input.action_press(t)
		else: Input.action_release(t)
func _initialize(): load("res://scripts/fase.gd").pular_menu=true; change_scene_to_file("res://cenas/boteco.tscn")
func _process(_d)->bool:
	q+=1
	if q==1: root.get_node("Ajustes").pacote(0); root.get_node("Efeitos").quente=true
	if q==14:
		j=current_scene.jogador; current_scene.tela.hide()
		for c in get_nodes_in_group("capangas"): c.sumir()
		cam=Camera3D.new(); cam.fov=34; current_scene.add_child(cam); var o=OmniLight3D.new(); o.omni_range=12; o.light_energy=2.4; cam.add_child(o); o.position=Vector3(1.0,1.6,0)
		im=Image.create(N*S,L.size()*S,false,Image.FORMAT_RGB8)
	if q<20: return false
	if n>=L.size():
		im.save_png(OS.get_environment("SAIDA")+"/pernas.png"); OS.kill(OS.get_process_id()); return true
	var a=L[n][1]
	if k==0: j.position=Vector3(-8,0.05,9.0); j.guinada=PI*0.5; j.velocity=Vector3.ZERO; j.estado=0; j.agachado=false; aperta([]); r={"torto":0.0,"cruza":0,"solto":0.0,"min":9.0,"torcao":0.0}
	if k>=12:
		var f=k-12
		if "alterna" in a: aperta([["direita"],["esquerda"]][(f/14)%2])
		elif "diagonal" in a: aperta([["frente","direita"],["frente","esquerda"]][(f/14)%2])
		elif "vaivem" in a: aperta([["frente"],["tras"]][(f/18)%2])
		elif "quina" in a: aperta([["direita"],["direita","tras"]][(f/14)%2])
		else: aperta(a)
	# medir no quadro anterior ja modificado
	if k>20:
		var sk=j.boneco.esqueleto; var h=sk.get_bone_global_pose(sk.find_bone("Hips")); var fr=h.basis.x.cross(Vector3.UP).normalized(); var la=Vector3.UP.cross(fr); var p={}
		for s in ["L","R"]:
			var t=sk.get_bone_global_pose(sk.find_bone("Foot."+s)); p[s]=t.origin; var b=t.basis.y
			if Vector2(b.x,b.z).length()>.6:
				var g=rad_to_deg(atan2(b.dot(la),b.dot(fr)))
				if absf(g)<150: r.torto=maxf(r.torto,absf(g))
			var c=sk.get_bone_global_pose(sk.find_bone("LowerLeg."+s)); var len=sk.get_bone_global_rest(sk.find_bone("LowerLeg."+s)).origin.distance_to(sk.get_bone_global_rest(sk.find_bone("Foot."+s)).origin)
			r.solto=maxf(r.solto,(c.origin+c.basis.y.normalized()*len).distance_to(t.origin))
		var vao=(p.L-p.R).dot(la); r.min=minf(r.min,vao); r.cruza+=int(vao<0)
	var passo=3; var f0=48
	RenderingServer.render_loop_enabled = k>=f0 and (k-f0)%passo==0 and (k-f0)/passo<N
	cam.make_current(); var pp=j.global_position; cam.global_position=pp+Vector3(-1.2,1.3,3.7); cam.look_at(pp+Vector3(0,.85,0))
	if k>f0 and (k-f0)%passo==1 and (k-f0)/passo<N:
		var i=root.get_texture().get_image(); i.convert(Image.FORMAT_RGB8); im.blit_rect(i,Rect2i(0,0,S,S),Vector2i((k-f0)/passo*S,n*S))
	k+=1
	if k>DUR: print("%-8s pe torto max %3d graus | menor vao entre pes %.2f m | cruzou %d quadros | tornozelo solto %.3f m"%[L[n][0],r.torto,r.min,r.cruza,r.solto]); n+=1; k=0
	return false
