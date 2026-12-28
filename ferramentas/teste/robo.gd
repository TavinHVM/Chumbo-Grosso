extends SceneTree
# igual ao percurso.gd, com altura: ROTA="x,y,z;x,y,z,e;..." (e = parar e apertar E ate a coisa apagar ou por 1 s)
var acao=[]; var extra=[]; var falou=""; var espera_c=0; var duelo=0; var usando=0; var F; var q=0; var j; var cena; var rota=[]; var k=0; var preso=0; var ult=Vector3.ZERO; var cap=0; var pagos=0; var espera=0
func _initialize(): 
	node_added.connect(vigia_nasce); process_frame.connect(vigia_olha)
	for p in OS.get_environment("ROTA").split(";",false): var a=p.split(","); rota.append(Vector3(float(a[0]),float(a[1])+0.1,float(a[2]))); acao.append(a.size()>3 and a[3]=="e"); extra.append(a[3] if a.size()>3 else "")
	F=load("res://scripts/fase.gd"); F.pular_menu=true; F.marco=int(OS.get_environment("MARCO")) if OS.get_environment("MARCO")!="" else 0
	change_scene_to_file(OS.get_environment("CENA"))
func solta(): 
	for a in ["frente","atirar","cafe","mergulhar"]: Input.action_release(a)
func _process(_d)->bool:
	q+=1
	if q>5 and typeof(j)==TYPE_OBJECT and not is_instance_valid(j): print("SAIU DA FASE quadro ",q," cena agora ",current_scene," quadrinho ",load("res://scripts/quadrinho.gd").qual); return true
	if current_scene==null: return false
	if cena!=current_scene:
		if cena!=null: print("TROCOU DE CENA pra ",current_scene.scene_file_path," no quadro ",q); return true
		cena=current_scene; j=cena.jogador
	if q<30: return false
	if cena.tela._frase.text!=falou: falou=cena.tela._frase.text; print('   "',falou.replace("\n"," "),'"')
	if not j.ativo and not j.filmando and cena.tela._lendo: cena.tela._fechar_papel()
	if j.filmando: return false
	if j.estado==4: print("MORREU em ",j.global_position," etapa ",cena.get("_etapa")); return true
	if espera_c>0:
		espera_c-=1
		if get_nodes_in_group("capangas").all(func(c): return c.de_paz or not c._enxerga()): solta(); return false
	if j.vida<45: j.vida=100; pagos+=1
	var m=null; var dm=60.0
	for c in get_nodes_in_group("capangas"):
		var d=c.global_position.distance_to(j.global_position)
		if d<dm and not c.de_paz and c._enxerga(): dm=d; m=c
	if m:
		espera=0; duelo+=1
		if duelo%900==0:
			var sp=cena.get_world_3d().direct_space_state
			for o in [j.camera.global_position,j.boneco.boca_da_arma()]:
				var rq=PhysicsRayQueryParameters3D.create(o,m.boneco.posicao("Chest"),0xFFFFFF&~(1<<1)&~(1<<8)&~(1<<5)); rq.collide_with_areas=true; var h=sp.intersect_ray(rq)
				print("  duelo com ",m.global_position," eu ",j.global_position," bate em ",h.get("position")," ",h.get("collider"))
			m.levar_tiro(999.0,"cabeca","Head",m.global_position,Vector3.DOWN); duelo=0
		var p=m.boneco.posicao("Chest"); var d=(p-j.camera.global_position).normalized()
		j.guinada=lerp_angle(j.guinada,atan2(-d.x,-d.z),0.5); j.inclinacao=lerpf(j.inclinacao,asin(d.y),0.5); Input.action_release("frente")
		if q%7<3: Input.action_press("atirar")
		else: Input.action_release("atirar")
		preso=0
	else:
		duelo=0
		Input.action_release("atirar")
		var alvo=null
		# se tem gente viva da turma, vai atras
		var vivos=get_nodes_in_group("capangas")
		var fim=rota[mini(k,rota.size()-1)]
		if vivos.size()>0 and cap<5:
			var perto=99.0
			for c in vivos:
				if not c.de_paz and absf(c.global_position.y-j.global_position.y)<2.5 and c.global_position.distance_to(j.global_position)<perto and c.global_position.distance_to(j.global_position)<14.0: perto=c.global_position.distance_to(j.global_position); fim=c.global_position
		if k>=rota.size() :
			cap=0; espera+=1
			if espera%600==0: print("fim da rota ",j.global_position," abates ",cena.abates," vivos ",cena._vivos)
			if espera>2400: return true
		var mapa=cena.get_world_3d().navigation_map
		var cam=NavigationServer3D.map_get_path(mapa,j.global_position,fim,true)
		if cam.size()>1:
			alvo=cam[1]
			if Vector2(alvo.x-j.global_position.x,alvo.z-j.global_position.z).length()<0.25 and cam.size()>2: alvo=cam[2]
			var d=alvo-j.global_position; j.guinada=atan2(-d.x,-d.z); j.inclinacao=0; Input.action_press("frente")
		else: Input.action_release("frente")
		if k<rota.size() and acao[k] and Vector2(rota[k].x-j.global_position.x,rota[k].z-j.global_position.z).length()<0.45 and absf(rota[k].y-j.global_position.y)<1.0:
			Input.action_release("frente"); usando+=1; preso=0
			if cena._perto.is_empty() and usando<3000: j.guinada+=0.05; return false
			if usando==1 or not cena._perto.is_empty(): print("usa: ",cena._perto.get("texto")," quadro ",q); cena.usar()
			if cena.tela._lendo: cena.tela._fechar_papel()
			usando=0; k+=1; return false
		if k<rota.size() and not acao[k] and absf(rota[k].y-j.global_position.y)<1.2 and Vector2(rota[k].x-j.global_position.x,rota[k].z-j.global_position.z).length()<0.8:
			print("chegou no ponto ",k," ",rota[k]," quadro ",q," abates ",cena.abates," vivos ",cena._vivos," etapa ",cena.get("_etapa")," marco ",F.marco)
			if extra[k]=="c":
				for c in cena._cabos: c.levar_bala(c.global_position,Vector3.DOWN)
				espera_c=2400
			if extra[k]=="m":
				for c in get_nodes_in_group("capangas"): if c.global_position.distance_to(j.global_position)>30 and c.arma=="awm": c.levar_tiro(999.0,"cabeca","Head",c.global_position,Vector3.DOWN)
				espera_c=2000
			k+=1; preso=0; cap=0
		if j.global_position.distance_to(ult)<0.02: preso+=1
		if preso>240: preso=0; cap+=1; print("preso em ",j.global_position," indo pra ",fim," caminho ",cam.size()," vivos ",vivos.size()); j.global_position+=Vector3(randf()-.5,0,randf()-.5)
		if cap>8: k+=1; cap=0; print("desistiu do ponto ",k-1)
	ult=j.global_position
	if j.global_position.y<-9.0: print("CAIU ",j.global_position); return true
	if q>60*900: print("tempo esgotado ",j.global_position," k ",k); return true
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
