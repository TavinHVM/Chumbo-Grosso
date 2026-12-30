extends SceneTree
# joga a fase 1 inteira sozinho, pela historia. MARCO=n comeca de um ponto de volta
var F; var q=0; var j; var cena; var preso=0; var ult=Vector3.ZERO; var et=-1; var pagos=0; var visto={}; var falou=""; var parado_em=0; var usou=0
func _initialize() -> void:
	if OS.get_environment("CAMPANHA") == "1":
		seed(int(OS.get_environment("SEMENTE")) if OS.has_environment("SEMENTE") else 713)
	node_added.connect(vigia_nasce); process_frame.connect(vigia_olha)
	F=load("res://scripts/fase.gd"); F.pular_menu=true; F.marco=int(OS.get_environment("MARCO")) if OS.get_environment("MARCO")!="" else 0
	change_scene_to_file("res://cenas/boteco.tscn")
func ir(fim:Vector3,usa:=false)->void:
	var mapa=cena.get_world_3d().navigation_map
	var cam=NavigationServer3D.map_get_path(mapa,j.global_position,fim,true)
	var dist=j.global_position.distance_to(fim)
	if cam.size()>1 and dist>0.7:
		var alvo=cam[1]
		if Vector2(alvo.x-j.global_position.x,alvo.z-j.global_position.z).length()<0.25 and cam.size()>2: alvo=cam[2]
		var d=alvo-j.global_position; j.guinada=atan2(-d.x,-d.z); j.inclinacao=0; Input.action_press("frente")
	else: Input.action_release("frente")
	if usa and dist<1.8:
		var g0=j.guinada
		for a in range(0,12): 
			j.guinada=a*PI/6; cena._procurar_usavel()
			if not cena._perto.is_empty() and usou<=0: print("  usou ",cena._perto["texto"]); cena.usar(); usou=60; return
		j.guinada=g0
func _process(_d)->bool:
	q+=1; usou-=1
	Input.action_release("esquerda")
	Input.action_release("direita")
	if q>5 and typeof(j)==TYPE_OBJECT and not is_instance_valid(j): print("SAIU DA FASE quadro ",q," quadrinho ",load("res://scripts/quadrinho.gd").qual); return true
	if current_scene==null: return false
	if cena==null: cena=current_scene; j=cena.jogador
	if q<30: return false
	if cena.tela._frase.text!=falou: falou=cena.tela._frase.text; print("   \"",falou.replace("\n"," "),"\"")
	if cena.etapa!=et: et=cena.etapa; print("ETAPA ",et," quadro ",q," (",q/60,"s) vida ",int(j.vida)," pagos ",pagos," balas ",j.balas," armas ",j.armas.keys()," marco ",F.marco," vivos ",cena._vivos); parado_em=q
	if q-parado_em>60*150: print("TRAVOU na etapa ",et," em ",j.global_position," vivos ",cena._vivos); for c in get_nodes_in_group("capangas"): print("   vivo ",c.global_position," estado ",c.estado," de_paz ",c.de_paz," ve ",c._enxerga()," vida ",c.vida," mira ",j._mira_mundo," balas ",j.balas," arma ",c.arma)
	if q-parado_em>60*150: return true
	if j.estado==4: print("MORREU ",j.global_position); return true
	if j.vida<45: j.vida=100; pagos+=1
	if j.filmando: return false
	var m=null; var dm=60.0; var perto=null; var dp=99.0
	for c in get_nodes_in_group("capangas"):
		if c.de_paz and c.estado==0 and et!=5: continue
		var d=c.global_position.distance_to(j.global_position)
		if d<dp: dp=d; perto=c
		if d<dm and (c._enxerga() or c._jogador_visivel() if c.has_method("_jogador_visivel") else c._enxerga()): dm=d; m=c
	if m:
		var p=m.boneco.posicao("Chest"); var d=(p-j.camera.global_position).normalized()
		j.guinada=lerp_angle(j.guinada,atan2(-d.x,-d.z),0.5); j.inclinacao=lerpf(j.inclinacao,asin(d.y),0.5); Input.action_release("frente")
		if q%9<4: Input.action_press("atirar")
		else: Input.action_release("atirar")
		preso=0
	else:
		Input.action_release("atirar")
		if perto: ir(perto.global_position)
		else:
			match et:
				0: ir(Vector3(3.75,0,5.0))
				3: ir(Vector3(6.6,0,-3.4),true) if not cena._tem_fusivel else ir(Vector3(-12.0,0,-11.4),true)
				5:
					if not visto.has("t"):
						ir(Vector3(-0.6,0,-12.4)); 
						if j.global_position.distance_to(Vector3(-0.6,0,-12.4))<1.2: visto["t"]=1
					else: ir(Vector3(-9.75,3.4,5.0),true)
				6: 
					if j.global_position.y>2.5: ir(Vector3(-9.75,3.4,5.0),true)
					else: Input.action_release("frente")
				7: ir(Vector3(-40.0,0,13.6))
				_: Input.action_release("frente")
		if j.global_position.distance_to(ult)<0.02 and Input.is_action_pressed("frente"): preso+=1
		if preso > 32 and preso % 60 < 24:
			# Desvia pelos comandos de movimento, respeitando colisões e portas.
			Input.action_press("esquerda" if (preso / 60) % 2 == 0 else "direita")
		if preso > 240:
			print("  preso em ",j.global_position.snappedf(.1)," etapa ",et," perto ",perto.global_position if perto else "-")
			preso=0
		if j.global_position.distance_to(ult) > 0.045 and preso % 60 > 32:
			preso = 0
	ult=j.global_position
	if j.global_position.y<-1.5: print("CAIU ",j.global_position); return true
	return false

# --- vigia: reclama de inimigo que aparece na vista do jogador
var _novos := []
func vigia_nasce(n: Node) -> void:
	if n is CharacterBody3D and n.has_method("levar_tiro") and n.get("estado") != null and n.get("arma") != null: _novos.append([n, 3])
func vigia_olha() -> void:
	for v in _novos.duplicate():
		v[1] -= 1
		if v[1] > 0 or (is_instance_valid(v[0]) and not v[0].visible): continue
		_novos.erase(v)
		var cs = current_scene
		if not is_instance_valid(v[0]) or cs == null or cs.get("jogador") == null or v[0] == cs.jogador or cs.get("quadros_de_cena") != null: continue
		var cam: Camera3D = cs.jogador.camera; var p: Vector3 = v[0].global_position + Vector3.UP * 1.2; var d := cam.global_position.distance_to(p)
		var visto := false
		if d < 45.0 and cam.is_position_in_frustum(p):
			visto = true
			for h in [0.3, 1.0, 1.65]:
				var r := PhysicsRayQueryParameters3D.create(cam.global_position, v[0].global_position + Vector3.UP * h, 1); r.exclude = [cs.jogador.get_rid()]
				if cs.get_world_3d().direct_space_state.intersect_ray(r).is_empty(): visto = true; break
				visto = false
		print("NASCEU ", "NA VISTA a %.1f m" % d if visto else "escondido a %.1f m" % d, " em ", v[0].global_position.snapped(Vector3.ONE * 0.1), " quadro ", Engine.get_process_frames())
