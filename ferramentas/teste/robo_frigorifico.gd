extends SceneTree
# robo do Frigorifico: ROTA="x,z[,y][,E]". Com E, aperta a tecla de usar quando chega
var demora := 0
var F; var q=0; var j; var cena; var rota=[]; var usa=[]; var k=0; var preso=0; var ult=Vector3.ZERO; var cap=0; var espera=0; var pagos=0; var apertou=0; var dorme=0; var pausa=0
func _initialize(): 
	node_added.connect(vigia_nasce); process_frame.connect(vigia_olha)
	for p in OS.get_environment("ROTA").split(";",false):
		var b=p.split(",",false); var e=0; if b[-1]=="E": e=1; b.remove_at(b.size()-1)
		elif b[-1].begins_with("W"): e=int(b[-1].substr(1))*60; b.remove_at(b.size()-1)
		rota.append(Vector3(float(b[0]),float(b[2]) if b.size()>2 else 0.1,float(b[1]))); usa.append(e)
	F=load("res://scripts/fase.gd"); F.pular_menu=true; F.marco=int(OS.get_environment("MARCO"))
	change_scene_to_file(OS.get_environment("CENA") if OS.get_environment("CENA")!="" else "res://cenas/frigorifico.tscn")
func _process(_d)->bool:
	q+=1
	if q>5 and typeof(j)==TYPE_OBJECT and not is_instance_valid(j): print("SAIU DA FASE quadro ",q," quadrinho ",load("res://scripts/quadrinho.gd").qual); return true
	if current_scene==null: return false
	if cena!=current_scene:
		if cena!=null: print("TROCOU DE CENA pra ",current_scene.scene_file_path); return true
		cena=current_scene; j=cena.jogador
	if q<30: return false
	if j.estado==4: print("MORREU em ",j.global_position); return true
	if j.vida<45: j.vida=100; pagos+=1
	if paused:
		cena.tela._fechar_papel() if cena.tela._lendo else null; return false
	if apertou>0:
		apertou-=1
		if apertou == 11:
			if cena._perto.is_empty():
				# O ofício só entra em cena no fim da fala do doutor.
				if demora < 180:
					_olhar_para_uso(k-1)
					demora += 1
					apertou = 12
					return false
				print("FALHA sem interação no ponto ", k-1, " ", j.global_position)
				return true
			demora = 0
			print("USOU ", cena._perto.texto, " no ponto ", k-1)
			Input.action_press("usar")
		if apertou == 8:
			Input.action_release("usar")
		return false
	var m=null; var dm=60.0
	for c in get_nodes_in_group("capangas"):
		var d=c.global_position.distance_to(j.global_position)
		if c.visible and not c.aguarda_entrada and d<dm and c._enxerga() and not c.de_paz: dm=d; m=c
	if m:
		var p=m.boneco.posicao("Chest" if espera%180<90 else "Head"); var d=(p-j.camera.global_position).normalized()
		j.guinada=lerp_angle(j.guinada,atan2(-d.x,-d.z),0.5); j.inclinacao=lerpf(j.inclinacao,asin(d.y),0.5); Input.action_release("frente")
		if q%7<3: Input.action_press("atirar")
		else: Input.action_release("atirar")
		espera+=1
		if espera % 180 > 130:
			Input.action_press("frente")
		if espera>1500: print("FALHA no tiroteio com ",m.global_position," eu ",j.global_position," parte vida ",m.vida," balas ",j.balas); return true
		preso=0
	else:
		Input.action_release("atirar"); espera=0
		if k>=rota.size():
			dorme+=1
			if dorme%600==0: print("fim da rota ",j.global_position," contas ",cena._conta_de)
			if dorme>2400: return true
			Input.action_release("frente"); return false
		if pausa>0: pausa-=1; Input.action_release("frente"); return false
		var vivos=get_nodes_in_group("capangas").filter(func(c): return not c.de_paz and not c.aguarda_entrada and c.global_position.distance_to(j.global_position)<26 and absf(c.global_position.y-j.global_position.y)<1.5)
		var fim=rota[k]
		if cap == 0:
			var menor := 15.0
			for c in vivos:
				var dist: float = c.global_position.distance_to(j.global_position)
				if c.visible and dist < menor:
					menor = dist
					fim = c.global_position
		var cam=NavigationServer3D.map_get_path(cena.get_world_3d().navigation_map,j.global_position,fim,true)
		if cam.size()>1:
			var alvo=cam[1]
			if Vector2(alvo.x-j.global_position.x,alvo.z-j.global_position.z).length()<0.25 and cam.size()>2: alvo=cam[2]
			var d=alvo-j.global_position; j.guinada=atan2(-d.x,-d.z); j.inclinacao=0; Input.action_press("frente")
		else: Input.action_release("frente")
		var o=rota[k]-j.global_position
		if Vector2(o.x,o.z).length() < (0.27 if usa[k] == 1 else 0.8) and absf(o.y)<1.6:
			print("ponto ",k," ",rota[k]," s ",q/60," contas ",cena._conta_de," marco ",F.marco," vida paga ",pagos); 
			if usa[k]>1: pausa=usa[k]
			elif usa[k] == 1:
				Input.action_release("frente")
				_olhar_para_uso(k)
				apertou = 16
			k+=1; preso=0; cap=0
		if j.global_position.distance_to(ult)<0.02: preso+=1
		if preso>200:
			preso=0; cap+=1; print("preso em ",j.global_position," indo pra ",fim," caminho ",cam.size()," fim do caminho ",cam[-1] if cam.size() else null); Input.action_release("frente"); pausa=15
		if cap>3: print("FALHA no ponto ",k," ",rota[k]); return true
	ult=j.global_position
	if j.global_position.y<-1.5: print("CAIU ",j.global_position); return true
	if q>60*600: print("tempo esgotado ",j.global_position," k ",k); return true
	return false

func _olhar_para_uso(indice: int) -> void:
	# A posição da rota é o lugar para ficar. Olha para o objeto antes de usar.
	var distancia := 2.5
	var alvo: Vector3 = rota[indice]
	for u: Dictionary in cena._usaveis:
		var p: Vector3 = u.pos
		var d := p.distance_to(rota[indice] + Vector3.UP * 1.2)
		if u.ligado and d < distancia:
			alvo = p
			distancia = d
	var ate: Vector3 = alvo - j.global_position
	j.guinada = atan2(-ate.x, -ate.z)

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
