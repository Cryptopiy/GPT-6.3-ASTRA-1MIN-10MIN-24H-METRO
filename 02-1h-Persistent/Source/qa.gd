extends Node
# Deterministic local playtest. Commands enter the same gameplay paths as live input.
var g
var input=Vector2.ZERO
var sprint=false
var t=0.
var frame=0
var step=0
var view=false
var root_dir=""
var snapshots=[]
var recorded=[]
var local_time=0.
var actions={}
var first_life=true
var checkpoint=0.
var points=[Vector3(0,0,-13.22),Vector3(7,0,-13.22),Vector3(14.86,0,-13.65),Vector3(15,0,-14.91),Vector3(15,0,-39.84),Vector3(15,0,-43.1),Vector3(15,6,-55.92),Vector3(16.,6,-62.6),Vector3(16.,6,-69.8),Vector3(15.62,6,-76.55),Vector3(13.16,6,-81.64),Vector3(14.47,6,-87.),Vector3(15.68,6,-96.),Vector3(15.,6,-104.),Vector3(15.,6,-109.6)]

func start():
	view="--view" in g.params
	for s in g.params:
		if s.begins_with("out="):root_dir=s.right(-4).replace("\\","/")+"/"
	if root_dir=="":root_dir=OS.get_executable_path().get_base_dir()+"/"
	first_life=not get_tree().has_meta("qa_second_life") and not "--live" in g.params
	print("QA START death=",first_life," out=",root_dir)
	if "--end" in g.params:
		first_life=false
		step=points.size()
		g.player.position=Vector3(14.98,6.03,-109.6)
		g.stage=6
		g.gate_time=3.
		g.intro_done=true
		g.hud.current=22.
		t=11.
	if view:
		first_life=false
		setup_view(0)

func key(k):
	var e=InputEventKey.new()
	e.physical_keycode=k
	e.pressed=true
	g._input(e)
	e.pressed=false
	g._input(e)

func click(f):
	var e=InputEventMouseButton.new()
	e.button_index=MOUSE_BUTTON_LEFT
	e.pressed=f
	g._input(e)

func snapshot(name):
	if recorded.has(name) or "--benchmark" in g.params:return
	recorded.append(name)
	if DisplayServer.get_name()=="headless":return
	await RenderingServer.frame_post_draw
	var img=get_viewport().get_texture().get_image()
	var result=img.save_png(root_dir+name+".png")
	print("CAPTURE ",name," err=",result," fps ",Engine.get_frames_per_second()," draw calls ",Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))

func aim(p):
	var v=p-g.cam.global_position
	g.pitch=atan2(v.y,Vector2(v.x,v.z).length())
	g.yaw=atan2(-v.x,-v.z)

func setup_view(i):
	var data=[
		[Vector3(0,.039,13.43),Vector3(0,1.17,-2.),0],
		[Vector3(1,.039,-12.9),Vector3(10.,1.43,-13.75),1],
		[Vector3(14.44,.012,-13.89),Vector3(15.84,1.54,-18.96),2],
		[Vector3(15.16,.012,-15.31),Vector3(15,1.09,-21.5),0],
		[Vector3(15.,6.02,-56.1),Vector3(16.,6.86,-69.6),2],
		[Vector3(15.8,6.02,-70.11),Vector3(13.,6.98,-81.5),1],
		[Vector3(15.,6.02,-99.),Vector3(25.,9.12,-135.),2],
		[Vector3(14.21,6.02,-109.6),Vector3(25.,10.4,-144.),0],
		[Vector3(15.,.03,-15.33),Vector3(15,1.01,-20.4),1],
		[Vector3(0,.03,-8.32),Vector3(0,1.34,-15.1),0],
		[Vector3(.3,.03,-1.99),Vector3(0,1.65,-7.),2]]
	if i>=data.size():
		get_tree().quit()
		return
	var v=data[i]
	g.player.position=v[0]
	aim(v[1])
	g.choose(v[2])
	g.hands.equip=.0
	if i==3 or i==8:
		g.showcase=g.monster(Vector3(15,.02,-19.32),300,3.,true)
		for a in g.level.rail_lights:
			a[0].material_override=g.level.mat["lamp"]
			a[1].light_energy=5.1
		g.lamp.visible=i==8
	elif i==4:
		if is_instance_valid(g.showcase):g.showcase.visible=false
		g.lamp.visible=false
	g.stage=-1
	g.hud.current=18.
	g.intro_done=true
	g.hud.time_left=0.
	g.objective=""
	g.hud.note=""
	g.age=10.

func once(k):
	if actions.has(k):return false
	actions[k]=true
	return true

func tick(dt):
	t+=dt
	frame+=1
	local_time+=dt
	if get_tree().has_meta("won_restart"):
		if frame>52:
			var reset=g.health==100. and g.stage==0 and g.kills==0 and g.weapon==0 and g.mag==[10,2,30] and g.player.position.z>12.
			print("VICTORY REPLAY ", "OK" if reset else "FAILED")
			get_tree().quit(0 if reset else 12)
		return
	if view:
		if local_time>.88:
			snapshot("view"+str(step))
		if local_time>1.18:
			step+=1
			setup_view(step)
			local_time=0.
		return
	if t>124.:
		print("QA FAIL timeout ",g.stage," p ",g.player.position," waypoint ",step)
		get_tree().quit(4)
		return
	if frame%300==0:print("QA t ",snapped(t,.1)," pos ",g.player.position," wp ",step," HP ",g.health," FPS ",Engine.get_frames_per_second())
	if g.state=="dead":
		if first_life:
			snapshot("death")
			if once("death"):checkpoint=t
			if t-checkpoint>.75 and once("restart"):
				get_tree().set_meta("qa_second_life",true)
				key(KEY_ENTER)
			return
		print("QA FAIL unintended death")
		get_tree().quit(5)
		return
	if g.state=="won":
		snapshot("won")
		if once("won"):checkpoint=t
		if t-checkpoint>.7:
			print("QA FINISH kills ",g.kills," shots ",g.shot_count," loads ",g.load_count," pos ",g.player.position)
			if "--replay" in g.params:
				get_tree().set_meta("won_restart",true)
				key(KEY_ENTER)
			else:get_tree().quit()
		return
	if first_life and t<1.6:
		if t>.4 and once("F"):
			key(KEY_F)
			print("QA flashlight ",g.lamp.visible)
		if t>.6 and once("P"):
			key(KEY_ESCAPE)
			print("QA pause ",g.state)
		if t>.9 and once("R"):
			key(KEY_ESCAPE)
			print("QA unpause ",g.state)
		return
	if t<1.4:
		if t>.89:snapshot("origin")
		return
	if not first_life and t<8.9:
		var j=clampi(int((t-1.4)/2.46),0,2)
		if g.weapon!=j:key(KEY_1+j)
		if g.reload>0 and g.reload/g.load_times[j]<.5:snapshot("reload"+str(j))
		g.aiming=g.load_count[j]>0
		if g.ads>.94 and g.aiming:snapshot("sight"+str(j))
		if g.mag[j]==g.capacities[j] and g.load_count[j]==0 and g.cooldown==0. and g.hands.equip<.08:
			click(true)
			click(false)
		elif g.mag[j]<g.capacities[j] and g.cooldown<.19 and g.reload<=0.:
			key(KEY_R)
		return
	g.aiming=false
	input=Vector2.ZERO
	sprint=true
	if step==4 and g.stage==0:
		aim(g.level.switch_point)
		if local_time>.32:key(KEY_E)
		return
	if g.stage==1 or (g.stage==2 and g.gate_time<1.97):
		aim(Vector3(15,1.06,-30))
		if g.stage_clock>1.31 and g.stage==1:snapshot("sequence")
		if g.stage_clock>3.73 and g.stage==1:snapshot("approach")
		if first_life:return
		if g.stage==1 and not g.showcase.corpse and g.showcase.visible:
			aim(g.showcase.head.global_position)
			if g.stage_clock>5.46 and g.showcase.position.z> -21.2:
				snapshot("rush")
				if g.weapon!=0:key(KEY_1)
				if g.cooldown<=.001 and g.reload<=0.:
					click(true)
					click(false)
		return
	if g.stage in [3,4,5,6]:
		var foe=null
		var distance=18.
		for e in g.enemies:
			if e.corpse:continue
			var d=g.cam.global_position.distance_to(e.head.global_position)
			if d<distance and g.query(g.cam.global_position,e.head.global_position).is_empty():
				foe=e
				distance=d
		if foe:
			aim(foe.head.global_position)
			var k=1 if g.kills in [1,3] else 2
			if g.weapon!=k:key(KEY_1+k)
			if distance<(7.3 if k==1 else 14.6) and g.cooldown<=.001 and g.reload<=0.:
				snapshot("combat"+str(g.kills))
				click(true)
				click(false)
			return
	if step>=points.size():
		if g.stage==6:
			aim(g.level.end_point)
			if local_time>.33:key(KEY_E)
		elif g.stage==7:
			aim(Vector3(26.,10.6,-146.))
			if g.stage_clock>1.91:snapshot("falling")
			if g.stage_clock>3.84:snapshot("splash")
			if g.stage_clock>11.94:snapshot("last")
		return
	var destination=points[step]
	var delta=destination-g.player.position
	delta.y=0
	if delta.length()<.338:
		step+=1
		local_time=0.
		return
	aim(destination+Vector3.UP*1.54)
	input=Vector2(0,-1)
	if step==7:snapshot("yard")
	if step==13:snapshot("bridge")

