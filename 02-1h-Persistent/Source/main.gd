extends Node3D
const Level=preload("res://level.gd")
const Resonator=preload("res://resonator.gd")
const Hands=preload("res://hands.gd")
const Hud=preload("res://hud.gd")

var level
var acoustics
var sens=1.
var volume=90
var economy=false
var startup_finished=false
var damage_hits=0
var air
var field
var radio
var damage_direction=0.
var hit_shots=0
var last_interaction=-1.
var stats=false
var ending
var anatomy
var player:CharacterBody3D
var cam:Camera3D
var lamp:SpotLight3D
var hands
var hud
var environment:Environment
var sun:DirectionalLight3D
var state="play"
var health=100.
var kills=0
var enemies=[]
var actor_pool=[]
var showcase
var age=0.
var walk=0.
var movement=0.
var pitch=-.034
var yaw=0.
var sway=0.
var roll=0.
var ads=0.
var mouse_down=false
var wants_fire=false
var aiming=false
var cooldown=0.
var reload=0.
var mag=[10,2,30]
var reserve=[32,12,65]
var capacities=[10,2,30]
var load_times=[1.29,1.81,1.59]
var weapon=0
var recoil=0.
var stage=0
var stage_clock=0.
var objective=MetroText.t("Найти щит в ремонтной","Find the switch in the workshop")
var intro_done=false
var echo_done=false
var glance=true
var look_delay=.0
var look_intent=.0
var first_warning=false
var footsteps=0
var ignition=0.
var next_light=0
var step_phase=0.
var exit_time=0.
var gate_time=0.
var music={}
var pending=[]
var bullets=[]
var effects=[]
var debris=[]
var grid=AStarGrid2D.new()
var qa
var probe
var bench
var status_age=0.
var shot_count=[0,0,0]
var load_count=[0,0,0]
var params=OS.get_cmdline_user_args()
var paused_before=false
var exposure=1.
var filter_fx:ShaderMaterial
var sky_mat:ShaderMaterial
var silent=false
var last_dusk=-1.
var night_cut=.0

func _ready():
	process_mode=Node.PROCESS_MODE_ALWAYS
	silent=DisplayServer.get_name()=="headless"
	if not silent and not ("--qa" in params or "--view" in params):
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN)
	if not silent:
		get_viewport().scaling_3d_scale=minf(1.,1920./float(max(1,DisplayServer.window_get_size().x)))
	if "--qa" in params or "--view" in params:
		qa=load("res://qa.gd").new()
		add_child(qa)
		qa.g=self
		Input.mouse_mode=Input.MOUSE_MODE_VISIBLE
	else:Input.mouse_mode=Input.MOUSE_MODE_CAPTURED
	acoustics=preload("res://soundscape.gd").new()
	add_child(acoustics)
	acoustics.init(self)
	set_up_light()
	level=Level.new()
	add_child(level)
	level.build()
	ending=preload("res://last_run.gd").new()
	add_child(ending)
	ending.init(self)
	anatomy=preload("res://anatomy.gd").new(level)
	air=preload("res://air.gd").new()
	add_child(air)
	air.init(self)
	field=preload("res://field.gd").new()
	add_child(field)
	field.make(self)
	make_grid()
	spawn_player()
	# Prepare geometry before the first relay pulse, including the detailed organic meshes.
	for j in 5:
		var actor=Resonator.new()
		add_child(actor)
		actor.form(self,Vector3(0,-29.-j*4.,0),99.,4.)
		actor.visible=false
		actor.collision_layer=0
		actor_pool.append(actor)
	hands=Hands.new()
	cam.add_child(hands)
	hands.make(level)
	var post_layer=CanvasLayer.new()
	add_child(post_layer)
	post_layer.layer=2
	var finish=ColorRect.new()
	post_layer.add_child(finish)
	finish.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	finish.mouse_filter=Control.MOUSE_FILTER_IGNORE
	filter_fx=ShaderMaterial.new()
	filter_fx.shader=load("res://finish.gdshader")
	finish.material=filter_fx
	var layer=CanvasLayer.new()
	layer.layer=3
	add_child(layer)
	hud=Hud.new()
	layer.add_child(hud)
	hud.bind(self)
	for key in ["tunnel","wind","shore","hunt","calm","home"]:
		var a=AudioStreamPlayer.new()
		a.stream=load("res://sfx/"+key+".wav")
		a.stream.loop_mode=AudioStreamWAV.LOOP_FORWARD
		a.stream.loop_end=int(a.stream.get_length()*a.stream.mix_rate)
		a.volume_db=-69.
		add_child(a)
		if not silent:a.play()
		music[key]=a
	sens=get_tree().get_meta("sens",1.)
	volume=get_tree().get_meta("volume",90)
	economy=get_tree().get_meta("economy",false)
	apply_preferences()
	startup_finished=true
	get_viewport().size_changed.connect(update_scale)
	print("OTLIV READY ",Time.get_ticks_msec()," ms / ",DisplayServer.window_get_size()," / ",RenderingServer.get_rendering_device()!=null)
	if qa:qa.start()
	if "--keys" in params:
		probe=preload("res://controls_test.gd").new()
		add_child(probe)
		probe.g=self
	if "--benchmark" in params:
		bench=preload("res://bench.gd").new()
		bench.g=self
		add_child(bench)

func set_up_light():
	var w=WorldEnvironment.new()
	add_child(w)
	environment=Environment.new()
	w.environment=environment
	var e=environment
	e.background_mode=Environment.BG_SKY
	e.sky=Sky.new()
	sky_mat=ShaderMaterial.new()
	sky_mat.shader=load("res://sky.gdshader")
	sky_mat.set_shader_parameter("clouds",load("res://tex/sky.png"))
	e.sky.sky_material=sky_mat
	e.sky.process_mode=Sky.PROCESS_MODE_REALTIME
	e.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color=Color("83a1bc")
	e.ambient_light_energy=.42
	e.ambient_light_sky_contribution=0.
	e.tonemap_mode=Environment.TONE_MAPPER_FILMIC
	e.tonemap_exposure=1.09
	e.glow_enabled=true
	e.glow_intensity=.61
	e.glow_strength=1.
	e.glow_bloom=.022
	e.ssao_enabled=true
	e.ssao_radius=1.09
	e.ssao_intensity=1.92
	e.ssr_enabled=true
	e.ssr_max_steps=32
	e.volumetric_fog_enabled=true
	e.volumetric_fog_density=.028
	e.volumetric_fog_albedo=Color("bdd9ec")
	e.volumetric_fog_ambient_inject=.48
	e.volumetric_fog_length=39.
	e.volumetric_fog_sky_affect=.0
	e.fog_enabled=true
	e.fog_light_color=Color("6d8491")
	e.fog_density=.008
	e.fog_light_energy=.6
	e.fog_sky_affect=.07
	sun=DirectionalLight3D.new()
	add_child(sun)
	sun.rotation=Vector3(-.44,2.88,0)
	sun.light_energy=0.
	sun.light_color=Color("ffdcaf")
	sun.shadow_enabled=true
	sun.directional_shadow_max_distance=93.
	sun.shadow_blur=1.5
	sun.light_volumetric_fog_energy=.26

func spawn_player():
	player=CharacterBody3D.new()
	add_child(player)
	player.collision_layer=4
	player.collision_mask=3
	player.position=Vector3(0,.17,13.43)
	player.floor_snap_length=.36
	player.floor_max_angle=deg_to_rad(50.)
	var s=CollisionShape3D.new()
	var capsule=CapsuleShape3D.new()
	capsule.radius=.337
	capsule.height=1.78
	s.shape=capsule
	s.position.y=.9
	player.add_child(s)
	cam=Camera3D.new()
	player.add_child(cam)
	cam.current=true
	cam.fov=71.
	cam.position.y=1.626
	cam.near=.009
	cam.far=315.
	lamp=SpotLight3D.new()
	cam.add_child(lamp)
	lamp.position=Vector3(.126,-.128,-.091)
	lamp.light_color=Color("e2f0ff")
	lamp.spot_range=23.
	lamp.spot_attenuation=1.13
	lamp.spot_angle=25.
	lamp.spot_angle_attenuation=2.74
	lamp.light_energy=6.9
	lamp.shadow_enabled=true
	lamp.shadow_bias=.046
	lamp.light_volumetric_fog_energy=.76
	lamp.visible=false

func sound(k:String,db:float=0.,pos:Vector3=Vector3.ZERO,rate:float=1.):
	if silent or not acoustics.fx.has(k):return
	var n
	if pos==Vector3.ZERO:n=AudioStreamPlayer.new()
	else:
		n=AudioStreamPlayer3D.new()
		n.position=pos
		n.unit_size=8.5
		n.max_distance=66.
		n.max_db=1.
	n.volume_db=db
	n.pitch_scale=rate
	n.stream=acoustics.fx[k]
	if k not in ["first","after","diary","pier","dive","end","power"]:n.bus=MetroText.t("Окружение","Ambience")
	add_child(n)
	n.finished.connect(n.queue_free)
	n.play()
	return n

func say(key,words,duration=5.1,sender=""):
	if sender=="":sender=MetroText.t("КАТЕР   /   71.4","BOAT   /   71.4")
	stop_radio()
	radio=sound(key,-2.)
	hud.caption(words,duration,sender)

func stop_radio():
	if is_instance_valid(radio):
		radio.stop()
		radio.queue_free()
	radio=null

func make_grid():
	grid.region=Rect2i(3,-104,26,52)
	grid.cell_size=Vector2.ONE
	grid.diagonal_mode=AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	grid.update()
	for x in range(3,29):
		for z in range(-104,-52):
			for rect in level.obstacles:
				if rect.grow(.62).has_point(Vector2(x,z)):
					grid.set_point_solid(Vector2i(x,z),true)
					break

func closest_grid(p:Vector3):
	var id=Vector2i(roundi(p.x),roundi(p.z))
	if grid.is_in_boundsv(id) and not grid.is_point_solid(id):return id
	for j in range(1,5):
		for x in range(-j,j+1):
			for z in range(-j,j+1):
				var t=id+Vector2i(x,z)
				if grid.is_in_boundsv(t) and not grid.is_point_solid(t):return t
	return Vector2i(15,-60)

func find_path(a,b):
	var route=grid.get_id_path(closest_grid(a),closest_grid(b))
	var p=PackedVector3Array()
	for i in range(1,route.size()):
		p.append(Vector3(route[i].x,6.,route[i].y))
	return p

func monster(p:Vector3,hp=98.,vel=3.98,frozen=false):
	var e
	if not actor_pool.is_empty():
		e=actor_pool.pop_front()
		e.hp=hp
		e.speed=vel
		e.position=p
		e.collision_layer=2
		e.visible=true
	else:
		e=Resonator.new()
		add_child(e)
		e.form(self,p,hp,vel)
	e.active=not frozen
	enemies.append(e)
	return e

func _input(event):
	if not is_instance_valid(player):return
	if event is InputEventKey and event.pressed and not event.echo:
		var k=event.physical_keycode if event.physical_keycode!=0 else event.keycode
		if k==KEY_F11:
			DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED if DisplayServer.window_get_mode()==DisplayServer.WINDOW_MODE_FULLSCREEN else DisplayServer.WINDOW_MODE_FULLSCREEN)
		if k==KEY_ESCAPE:
			if state=="play":change_state("pause")
			elif state=="pause":change_state("play")
			else:get_tree().quit()
			return
		if state!="play":
			if state=="pause":
				if k in [KEY_LEFT,KEY_RIGHT]:
					sens=clampf(sens+(.1 if k==KEY_RIGHT else -.1),.3,2.4)
					apply_preferences()
				if k in [KEY_UP,KEY_DOWN]:
					volume=clampi(volume+(5 if k==KEY_UP else -5),0,100)
					apply_preferences()
				if k==KEY_G:
					economy=not economy
					apply_preferences()
			if k in [KEY_ENTER,KEY_KP_ENTER]:
				restart()
			elif k==KEY_Q:get_tree().quit()
			return
		if k==KEY_F3:stats=not stats
		if k==KEY_F:
			lamp.visible=not lamp.visible
			sound("click",-16.)
		if k==KEY_E:interact()
		if k in [KEY_1,KEY_2,KEY_3]:choose(k-KEY_1)
		if k==KEY_R:start_reload()
	if state!="play":return
	if event is InputEventMouseMotion and not qa:
		if event.screen_relative.length()>1.3:glance=false
		yaw-=event.screen_relative.x*.00198*sens*(1.-ads*.242)
		pitch=clamp(pitch-event.screen_relative.y*.00198*sens*(1.-ads*.242),-1.42,1.44)
		hands.sway=Vector2(clamp(event.screen_relative.x*.001,-.082,.082),clamp(event.screen_relative.y*.001,-.081,.081))
	if event is InputEventMouseButton:
		if event.button_index==MOUSE_BUTTON_LEFT:
			mouse_down=event.pressed
			if event.pressed:wants_fire=true
		if event.button_index==MOUSE_BUTTON_RIGHT:aiming=event.pressed
		if event.pressed and event.button_index==MOUSE_BUTTON_WHEEL_UP:choose((weapon+1)%3)
		if event.pressed and event.button_index==MOUSE_BUTTON_WHEEL_DOWN:choose((weapon+2)%3)

func change_state(new_state):
	state=new_state
	get_tree().paused=state=="pause"
	for child in get_children():
		if child is AudioStreamPlayer or child is AudioStreamPlayer3D:child.stream_paused=state=="pause"
	mouse_down=false
	wants_fire=false
	aiming=false
	Input.mouse_mode=Input.MOUSE_MODE_CAPTURED if state=="play" and not qa else Input.MOUSE_MODE_VISIBLE
	hud.queue_redraw()
	print("STATE ",state," kills ",kills," shots ",shot_count," loads ",load_count," HP ",health," at ",player.position)

func restart():
	get_tree().paused=false
	get_tree().reload_current_scene()

func choose(i):
	if weapon==i:return
	weapon=i
	hands.select(i)
	reload=0.
	cooldown=.24
	sound("click",-12.,Vector3.ZERO,.76)

func start_reload():
	if reload>0 or mag[weapon]>=capacities[weapon] or reserve[weapon]<=0:return
	reload=load_times[weapon]
	sound("load"+str(weapon),-7.)

func query(a:Vector3,b:Vector3):
	var r=PhysicsRayQueryParameters3D.create(a,b,1)
	return get_world_3d().direct_space_state.intersect_ray(r)

func burst(point:Vector3,is_blood:bool):
	var root=level.node(point,self)
	for j in (7 if is_blood else 4):
		var dir=Vector3(randf_range(-1.,1.),randf_range(-.4,1.3),randf_range(-1.,1.)).normalized()
		var p=level.beam("flesh" if is_blood else "hot",Vector3.ZERO,dir*.137,.038 if is_blood else .015,root,"t")
		effects.append([p,dir*randf_range(.73,3.46),.25])
	pending.append([root,.28])

func cast_bullet(dir,damage):
	var start=cam.global_position
	var ray=query(start,start+dir*80.)
	var near=80. if ray.is_empty() else start.distance_to(ray.position)
	var hit=null
	var critical=false
	for e in enemies:
		if e.corpse or not e.visible:continue
		for pair in [[e.head.global_position,.508,true],[e.chest.global_position,.846,false],[e.position+Vector3.UP*.56,.635,false]]:
			var v=pair[0]-start
			var proj=v.dot(dir)
			var per=v.length_squared()-proj*proj
			if per>pair[1]*pair[1] or proj<.05:continue
			var dist=max(.06,proj-sqrt(pair[1]*pair[1]-per))
			if dist<near:
				near=dist
				hit=e
				critical=pair[2]
	var p=start+near*dir
	if hit:
		if weapon==1:damage*=1.-.88*smoothstep(5.2,17.,near)
		hit.hurt(damage*(1.73 if critical else 1.),p)
		hud.hit=.153
		hud.critical=critical or hit.corpse
		if weapon!=1 or randf()<.35:air.puff(p,true)
		burst(p,true)
		return true
	if not ray.is_empty():
		if air.disturb(p,true):return false
		if weapon!=1 or randf()<.35:air.puff(p)
		burst(p,false)
		var d=level.orb("black",p,Vector3.ONE*.064,Vector3.ZERO,self)
		pending.append([d,13.])
	return false

func fire():
	if cooldown>0 or reload>0 or hands.equip>.107:return
	wants_fire=false
	if mag[weapon]==0:
		start_reload()
		sound("click",-12.)
		cooldown=.3
		return
	mag[weapon]-=1
	shot_count[weapon]+=1
	cooldown=[.261,.68,.106][weapon]
	sound("shot"+str(weapon),[-2.,0.,-4.][weapon],Vector3.ZERO,randf_range(.95,1.04))
	hands.shot()
	air.puff(cam.global_position+cam.global_basis*Vector3(.09,-.077,-.574))
	var spread=[.002,.073,.018][weapon]*(1.-ads*.57)
	var count=11 if weapon==1 else 1
	var blood=false
	for i in count:
		var delta=Vector3(randf_range(-spread,spread),randf_range(-spread,spread),0)
		var dir=(cam.global_basis*(Vector3.FORWARD+delta)).normalized()
		var dmg=[35.,16.,21.][weapon]
		if cast_bullet(dir,dmg):blood=true
	if blood:
		sound("smack",-9.)
		hit_shots+=1
	recoil+=[.035,.089,.023][weapon]
	hud.cross=[7.,19.,8.][weapon]

func injury(dmg:float,p:Vector3):
	if state!="play" or stage>=7:return
	health=max(0.,health-dmg)
	damage_hits+=1
	hud.wound=1.
	var local=cam.global_basis.inverse()*(p-cam.global_position)
	damage_direction=atan2(local.z,local.x)
	recoil=.083
	roll=randf_range(-.135,.135)
	sound("smack",-1.,Vector3.ZERO,.74)
	if health<=0.:
		change_state("dead")

func killed(e):
	kills+=1
	sound("fall",-4.,e.position)
	if e==showcase:
		hud.caption(MetroText.t("Шлюз разблокирован","Gate unlocked"),2.4,MetroText.t("РЕМОНТНАЯ","WORKSHOP"))


func near(p:Vector3):
	var offset=p-cam.global_position
	return offset.length()<3.35 and offset.normalized().dot(-cam.global_basis.z)>.19

func interact():
	if stage==0 and near(level.switch_point):
		field.timer=0.
		stop_radio()
		set_stage(1,MetroText.t("Питание подано   /   Проверить тоннель","Power on   /   Check the tunnel"))
		sound("relay",-1.)
		glance=true
		look_delay=.16
		ignition=.42
		for j in 4:burst(level.switch_point+Vector3(.34,.32,.13),false)
		level.switch_red.visible=false
		level.switch_green.visible=true
		var anim=create_tween()
		anim.tween_property(level.switch_handle,"rotation:x",2.28,.19).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		hud.caption(MetroText.t("Что-то движется в конце тоннеля…","Something is moving at the far end of the tunnel…"),2.78)
		showcase=monster(Vector3(15,0,-39.55),145.,4.18,true)
		showcase.visible=false
	elif stage==6 and near(level.end_point):
		stop_radio()
		set_stage(7,"")
		glance=true
		sound("horn",-4.)
		level.beacon.material_override=level.mat["on"]
		hud.caption(MetroText.t("Сигнал передан","Signal sent"),3.3,MetroText.t("ПРИЧАЛ    /    07","PIER    /    07"))
	elif stage<7:field.use()

func set_stage(i,msg):
	stage=i
	stage_clock=0.
	objective=msg
	print("STAGE ",stage," t=",snapped(age,.1)," pos=",player.position," HP=",health)

func progression(dt):
	stage_clock+=dt
	var p=player.position
	hud.note=""
	if not intro_done and age>1.91:
		intro_done=true
		say("first",MetroText.t("Бакен семь, я катер. До прилива один рейс. Щит в ремонтной, за вагоном.","Beacon Seven, this is the boat. One trip before high tide. The switch is past the train in the workshop."),7.7)
	if stage==0:
		if p.z< -6.94 and p.z> -14.9 and abs(p.x)<1.76 and not echo_done:
			echo_done=true
			if age>8.6:
				stop_radio()
				radio=sound("echo",-14.,level.speaker_center,.875)
				hud.caption(MetroText.t("Последняя электричка отправляется с первого пути.","The last train is leaving from track one."),4.01,MetroText.t("АРХИВ   /   04:17","ARCHIVE   /   04:17"))
			else:
				sound("click",-16.,level.speaker_center)
		if p.z< -6.31 and p.x< -1.6:
			objective=MetroText.t("Вернуться ко входу в вагон","Return to the train entrance")
		elif p.z< -8.6 and p.x<4.2:
			objective=MetroText.t("В ремонтную   /   Проход справа","Workshop   /   Passage on the right")
		elif p.x>4.2:
			objective=MetroText.t("Подать питание на шлюз","Power the gate")
		else:objective=MetroText.t("Найти щит за вагоном","Find the switch past the train")
		if near(level.switch_point):hud.note=MetroText.t("[ E ]   Дёрнуть рубильник","[ E ]   Throw the switch")
		elif p.x>10.9 and p.z< -15.44:hud.note=MetroText.t("Рубильник справа у ворот","The switch is to the right of the gate")
	if stage==1:
		if next_light<6 and stage_clock>.93+next_light*.88:
			var a=level.rail_lights[next_light]
			a[0].material_override=level.mat["lamp"]
			a[1].light_energy=5.1
			level.load_indicators[next_light].material_override=level.mat["on"]
			burst(a[1].position+Vector3(.662,.158,.147),false)
			sound("switch",-4.,a[1].position,1.+next_light*.025)
			if not showcase.corpse:
				if next_light==0:
					showcase.visible=true
					sound("growl",1.,showcase.position,.82)
				if next_light in [1,2,3]:
					showcase.aim_at(player.position,1.)
					sound("foot0",-3.,showcase.position,.72)
				if next_light==4:
					showcase.active=true
					sound("snarl",1.,showcase.position,.91)
					objective=MetroText.t("Остановить тварь","Stop the creature")
			next_light+=1
		level.sequence(stage_clock,next_light)
		if next_light>0 and next_light<=4 and not showcase.corpse:
			var u=clampf((stage_clock-.93)/.88,0.,3.9999)
			var n=floori(u)
			var s=smoothstep(.367,.995,u-n)
			var zs=[-39.55,-35.13,-31.0,-26.91,-22.79]
			var xs=[15.,14.31,15.46,14.33,15.24]
			showcase.position=Vector3(lerpf(xs[n],xs[n+1],s),0.,lerpf(zs[n],zs[n+1],s))
			showcase.rush=s>.08 and s<.97
			showcase.aim_at(player.position,.41)
		if stage_clock>3.32 and not first_warning:
			first_warning=true
			sound("relay",-8.,level.barrier.position,.81)
		if next_light==6 and showcase.corpse:
			set_stage(2,MetroText.t("Через шлюз во двор","Go through the gate into the yard"))
			level.gate_lamp.material_override=level.mat["on"]
			level.sequence(7.,6)
			level.barrier.visible=false
			level.barrier.collision_layer=0
			sound("gate",-4.,level.gate.position)
			gate_time=0.
	if stage>=2 and gate_time<2.6:
		gate_time+=dt
		level.gate.position.y=smoothstep(.04,2.4,gate_time)*3.49
		if gate_time>=2.6 and stage==2:say("after",MetroText.t("Во двор, живо! Вдоль жёлтой трубы до воды.","Into the yard, quick! Follow the yellow pipe to the river."),6.5)
	if stage==2 and p.z< -55.9:
		set_stage(3,MetroText.t("Вдоль жёлтых труб к воде","Follow the yellow pipes to the river"))
		if health<100.:
			health=min(100.,health+16.)
			field.notify(MetroText.t("Передышка   +16","Breather   +16"))
		monster(Vector3(15.95,6.12,-76.4),99.,4.43)
	if stage==3 and p.z< -65.2:
		set_stage(4,MetroText.t("Пройти через двор","Cross the yard"))
		monster(Vector3(11.9,6.12,-86.34),92.,3.84)
		monster(Vector3(21.54,6.12,-81.4),108.,4.09)
		say("dive",MetroText.t("Они внизу! Не стой на месте!","They’re below you! Keep moving!"),2.84)
	if stage==4 and p.z< -82.6:
		set_stage(5,MetroText.t("К причалу   /   Бакен 07","To the pier   /   Beacon 07"))
		monster(Vector3(17.92,6.12,-98.6),128.,4.56)
	if stage==5 and p.z< -95.3:
		set_stage(6,MetroText.t("Дать гудок на причале","Sound the horn on the pier"))
		say("pier",MetroText.t("Я у моста. Дай гудок с причала.","I’m at the bridge. Sound the horn on the pier."),3.9)
	if stage==6 and near(level.end_point):
		hud.note=MetroText.t("[ E ]   Подать сигнал катеру","[ E ]   Signal the boat")
	if stage==6 and p.z< -108. and not near(level.end_point):hud.note=MetroText.t("Кнопка гудка   /   Слева у перил","Horn button   /   Left railing")
	if stage==7:
		ending.run(dt)

func movement_step(dt):
	if stage==1 and glance and stage_clock<.856 and not qa:
		look_delay-=dt
		if look_delay<0.:
			var toward=Vector3(15,1.116,-31.)-cam.global_position
			var turn=smoothstep(.16,.71,stage_clock)
			yaw=lerp_angle(yaw,atan2(-toward.x,-toward.z),turn*dt*14.)
			pitch=lerp(pitch,atan2(toward.y,Vector2(toward.x,toward.z).length()),turn*dt*14.)
	if stage==7 and glance and stage_clock>.29 and stage_clock<1.52 and not qa:
		var toward=Vector3(26.,10.6,-146.)-cam.global_position
		var amount=smoothstep(.29,1.12,stage_clock)*dt*7.9
		yaw=lerp_angle(yaw,atan2(-toward.x,-toward.z),amount)
		pitch=lerp(pitch,atan2(toward.y,Vector2(toward.x,toward.z).length()),amount)
	var input=Vector2(float(Input.is_physical_key_pressed(KEY_D))-float(Input.is_physical_key_pressed(KEY_A)),float(Input.is_physical_key_pressed(KEY_S))-float(Input.is_physical_key_pressed(KEY_W)))
	var sprint=Input.is_physical_key_pressed(KEY_SHIFT)
	if qa:
		input=qa.input
		sprint=qa.sprint
	var spd=3.96 if not sprint else 6.23
	var dir=Basis(Vector3.UP,yaw)*Vector3(input.x,0,input.y).normalized()
	var goal=dir*spd*(1.-ads*.41)
	if stage==7:goal*=.29
	player.velocity.x=move_toward(player.velocity.x,goal.x,dt*32.)
	player.velocity.z=move_toward(player.velocity.z,goal.z,dt*32.)
	player.velocity.y=player.velocity.y-24.*dt if not player.is_on_floor() else -.79
	player.move_and_slide()
	var v=Vector2(player.velocity.x,player.velocity.z).length()
	movement=lerp(movement,min(1.,v*.25),dt*8.)
	walk+=v*dt*2.08
	step_phase+=v*dt*2.08
	if step_phase>PI and player.is_on_floor():
		step_phase=0.
		footsteps+=1
		air.disturb(player.position+cam.global_basis.x*(.192 if footsteps%2==0 else -.192),false)
		var j=randi_range(0,1) if player.position.z> -55 else randi_range(2,4)
		sound("foot"+str(j),-10. if sprint else -14.,Vector3.ZERO,randf_range(.92,1.08))
	ads=lerp(ads,1. if aiming and reload<=0. and stage<7 else 0.,min(1.,dt*12.))
	recoil=lerp(recoil,0.,min(1.,dt*9.))
	roll=lerp(roll,0.,min(1.,dt*7.7))
	cam.position.y=1.626+movement*sin(walk*2.)*.026+sin(age*2.7)*.004
	cam.rotation=Vector3(pitch+recoil,yaw,roll+cos(walk)*.0057*movement)
	cam.fov=71.-ads*13.
	if player.position.y< -6:
		health=0
		change_state("dead")

func update_world(dt):
	var z=player.position.z
	var day=smoothstep(42.,55.,-z)
	var dusk=smoothstep(81.,104.,-z)
	if abs(last_dusk-dusk)>.002:
		last_dusk=dusk
		sky_mat.set_shader_parameter("hour",dusk)
		level.water_node.material_override.set_shader_parameter("hour",dusk)
	filter_fx.set_shader_parameter("hurt",maxf(hud.wound,.224 if health<35. else 0.))
	filter_fx.set_shader_parameter("mood",dusk)
	filter_fx.set_shader_parameter("darken",1.-day)
	filter_fx.set_shader_parameter("fade",1.-smoothstep(.0,.63,age))
	night_cut=lerp(night_cut,1. if z< -9. and player.position.x>10.9 else 0.,dt*2.7)
	environment.ambient_light_color=Color("82a4bc").lerp(Color("b4c6cf"),day).lerp(Color("d7bca9"),dusk)
	environment.ambient_light_energy=lerp(.319-.166*night_cut,.61,day)
	environment.volumetric_fog_density=lerp(.022-.007*night_cut,.00183,day)
	environment.fog_density=lerp(.0042,.008,day)-.0042*dusk
	environment.fog_light_color=Color("83a4b8").lerp(Color("b3c1ca"),day).lerp(Color("e5b68f"),dusk)
	sun.light_energy=day*(.865+.42*dusk)
	sun.light_color=Color("cfdeee").lerp(Color("ffc481"),dusk)
	sun.rotation.x=-.58+.439*dusk
	sun.rotation.y=2.834
	acoustics.tick(dt,day)
	var alert=(stage in [1,3,4,5])
	var levels={"tunnel":-14.-40*day,"wind":-60.+43*day,"shore":-57.+41*dusk,"hunt":-13. if alert else -61.,"calm":-56. if alert or stage>=5 else -17.,"home":-13. if stage>=5 else -61.}
	for key in levels:
		music[key].volume_db=lerp(music[key].volume_db,levels[key],min(1.,dt*1.35))

func _physics_process(dt):
	if not is_instance_valid(player):return
	if probe:probe.tick()
	if qa:qa.tick(dt)
	if state!="play":return
	age+=dt
	cooldown=max(0.,cooldown-dt)
	if reload>0:
		reload=max(0.,reload-dt)
		if reload<=0:
			var amount=min(capacities[weapon]-mag[weapon],reserve[weapon])
			mag[weapon]+=amount
			reserve[weapon]-=amount
			load_count[weapon]+=1
	movement_step(dt)
	progression(dt)
	field.process(dt)
	if (wants_fire or (mouse_down and weapon==2)) and stage<7:fire()
	if stage<7:
		for e in enemies:
			e.update(dt)
	for fx in effects:
		if is_instance_valid(fx[0]):
			fx[0].position+=fx[1]*dt
			fx[1].y-=dt*12.
			fx[2]-=dt
			fx[0].visible=fx[2]>0
	effects=effects.filter(func(e):return e[2]>0.)
	for b in pending:
		b[1]-=dt
		if b[1]<=0. and is_instance_valid(b[0]):b[0].queue_free()
	pending=pending.filter(func(b):return b[1]>0.)
	ignition=max(0.,ignition-dt)
	hands.low=lerp(hands.low,1.7 if stage==7 else (1. if ignition>.1 else 0.),min(1.,dt*11.))
	if level.service_light:
		level.service_light.light_energy=1.28+sin(age*10.)*.049 if sin(age*2.7)+sin(age*1.163)<1.86 else .174
	hands.simulate_cases(self,dt)
	hands.update(dt,age,walk,movement,0. if reload<=0 else reload/load_times[weapon],ads)
	air.roll(dt)
	update_world(dt)
	hud.update(dt)


func apply_preferences():
	get_tree().set_meta("volume",volume)
	get_tree().set_meta("sens",sens)
	get_tree().set_meta("economy",economy)
	if not silent:
		AudioServer.set_bus_volume_db(0,linear_to_db(max(.001,volume/100.)))
		update_scale()
	environment.ssr_enabled=not economy
	environment.ssao_enabled=not economy
	environment.volumetric_fog_enabled=not economy
	air.low_quality=economy
	sun.directional_shadow_max_distance=56. if economy else 93.
	if hud:hud.queue_redraw()

func _notification(what):
	if what==NOTIFICATION_APPLICATION_FOCUS_OUT and startup_finished and not qa and not probe and not silent and state=="play":
		change_state("pause")


func update_scale():
	if silent:return
	var w=maxi(1,DisplayServer.window_get_size().x)
	var target=minf(1.,(1440. if economy else 1920.)/float(w))
	if abs(get_viewport().scaling_3d_scale-target)>.0001:get_viewport().scaling_3d_scale=target

