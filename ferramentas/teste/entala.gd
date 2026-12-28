extends SceneTree
# mergulha pra dentro de vaos apertados e ve se levanta sozinho. LUGARES="x,y,z,guinada;..."
var q=0; var i=0; var L=[]; var j; var presa=0; var ruim=0; var tot=0
func _initialize(): var F=load("res://scripts/fase.gd"); F.pular_menu=true; F.marco=int(OS.get_environment("MARCO")); change_scene_to_file("res://cenas/%s.tscn"%OS.get_environment("CENA"))
func caixa(p,t): var b=StaticBody3D.new(); var c=CollisionShape3D.new(); var s=BoxShape3D.new(); s.size=t; c.shape=s; b.add_child(c); b.position=p; current_scene.add_child(b)
func _process(_d)->bool:
	q+=1
	if q<40: return false
	j=current_scene.jogador; j.ativo=true; j.vida=100
	if q==40:
		if OS.get_environment("CENA")=="boteco":   # vao de 35 a 70 cm entre "sofa" e "parede" no meio da rua
			for k in 5: var v=.35+.09*k; var x=-30.0+k*4; caixa(Vector3(x,.45,11-.5-v/2-.0),Vector3(2.4,.9,1)); caixa(Vector3(x,1.5,11+.5+v/2),Vector3(2.4,3,1)); 
		for t in OS.get_environment("LUGARES").split(";",false): L.append(t.split_floats(","))
	if i>=L.size(): print("total ",tot," presos ",ruim); return true
	var k=(q-41)%260; var t=L[i]
	if k==0: j.position=Vector3(t[0],t[1],t[2]); j.velocity=Vector3.ZERO; j.guinada=deg_to_rad(t[3]); j.estado=0; j._espera_mergulho=0
	if k==20: Input.action_press("frente")
	if k==24: Input.action_press("mergulhar")
	if k==28: Input.action_release("mergulhar")
	if k==30: Input.action_release("frente")
	if k in [40,90,140,200]: print("  ",i," quadro ",k," estado ",j.estado," em ",j.position.snapped(Vector3.ONE*.01))
	if k==258:
		tot+=1
		if j.estado!=0: ruim+=1; print("PRESO ",t," estado ",j.estado," ",j.position)
		i+=1
	return false
