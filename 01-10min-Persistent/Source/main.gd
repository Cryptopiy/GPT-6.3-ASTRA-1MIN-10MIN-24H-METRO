extends Node3D

const ST = "60666a"
const IR = "323d45"
const RU = "994b2b"
const TN = "b9ac92"
const WD = "764831"
const DK = "1b2127"
const AM = "!ffad51"
const BL = "!a7eaff"
const RD = "!ff3912"
const GN = "!71ffb4"
var geo={}
var mats={}
var batches={}
var cam:Camera3D
var torch:SpotLight3D
var sun:DirectionalLight3D
var env:Environment
var gun:Node3D
var weapons=[]
var shots=[]
var flash:OmniLight3D
var lamps=[]
var lever
var door
var herd=[]
var debris=[]
var birds=[]
var blocks=[]
var sounds={}
var ui
var hpbar
var ammo_ui
var obj
var hint
var mid
var shade
var hurt_screen
var health=100
var gun_id=0
var mag=[10,4,27]
var reserve=[80,40,162]
var cap=[10,4,27]
var cd=0.0
var reload_t=0.0
var kick=0.0
var aim=0.0
var burst=0
var hit_t=0.0
var harm=0.0
var step_t=0.0
var time=0.0
var walk=0.0
var shift_t=0.0
var state=0
var power=-1.0
var lit=0
var opened=false
var gate_y=0.0
var wave=0
var kills=0
var finale=-1.0
var pos=Vector3(0,0,0)
var yaw=0.0
var pitch=-.05
var notice=""
var notice_t=0.0
var testing=false
var test_t=0.0
var test_phase=0
var root_dir=""
func material(c):
	if mats.has(c): return mats[c]
	var m=StandardMaterial3D.new()
	if c.begins_with("!"):
		m.albedo_color=Color(c.substr(1))
		m.emission_enabled=true
		m.emission=m.albedo_color
		m.emission_energy_multiplier=4.0
		m.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
	else:
		var texture_name="stone"
		if c in [ST,IR,DK,RU,"94a0a4","ba8c4a","43544e","404e5d","ab4824"]:
			texture_name="steel"
			m.metallic=.59
			m.roughness=.49
		elif c in [WD,"4c3021","a45a2e"]:
			texture_name="wood"
		else: m.roughness=.76
		m.albedo_color=Color(c)
		m.albedo_texture=load("res://"+texture_name+".png")
		m.normal_enabled=true
		m.normal_texture=load("res://"+texture_name+"_n.png")
		m.normal_scale=.62
		m.uv1_triplanar=true
		m.uv1_world_triplanar=true
		m.uv1_scale=Vector3.ONE*.53
		if c=="283942":
			m.metallic=.56
			m.roughness=.15
			m.normal_scale=.1
	mats[c]=m
	return m

func node(parent,p=Vector3.ZERO):
	var n=Node3D.new()
	parent.add_child(n)
	n.position=p
	return n

func b(p,s,c,parent=null,r=Vector3.ZERO,k=0):
	var key=c+str(k)
	if not geo.has(key):
		var g
		if k==0: g=BoxMesh.new()
		if k==1 or k==3:
			g=CylinderMesh.new()
			g.radial_segments=12
			g.height=1
			g.top_radius=.5 if k==1 else 0
		if k==2:
			g=SphereMesh.new()
			g.radial_segments=16
			g.rings=9
		g.material=material(c)
		geo[key]=g
	var tr=Transform3D(Basis.from_euler(r).scaled_local(s),p)
	if parent==null:
		if not batches.has(key): batches[key]=[]
		batches[key].append(tr)
		return
	var n=MeshInstance3D.new()
	n.mesh=geo[key]
	parent.add_child(n)
	n.transform=tr
	return n

func flush():
	for key in batches:
		var n=MultiMeshInstance3D.new()
		var mm=MultiMesh.new()
		mm.transform_format=MultiMesh.TRANSFORM_3D
		mm.mesh=geo[key]
		mm.instance_count=batches[key].size()
		for i in mm.instance_count: mm.set_instance_transform(i,batches[key][i])
		n.multimesh=mm
		add_child(n)
	batches.clear()

func line(a,d,w,c,parent=null,k=1):
	var v=d-a
	var q=Quaternion(Vector3.UP,v.normalized())
	return b((a+d)*.5,Vector3(w,v.length(),w),c,parent,q.get_euler(),k)

func light(p,c,e,rad,parent=null):
	var l=OmniLight3D.new()
	if parent==null: add_child(l)
	else: parent.add_child(l)
	l.position=p
	l.light_color=Color(c)
	l.light_energy=e
	l.omni_range=rad
	l.omni_attenuation=1.28
	return l

func sign3(t,p,size,col="f5d69c",angle=0.0):
	var n=Label3D.new()
	add_child(n)
	n.text=t
	n.position=p
	n.rotation.y=angle
	n.font_size=90
	n.pixel_size=size*.01
	n.outline_size=5
	n.modulate=Color(col)
	return n

func sfx(key,db=-6.0,rate=1.0):
	var a=AudioStreamPlayer.new()
	add_child(a)
	a.stream=sounds[key]
	a.pitch_scale=rate
	a.volume_db=db
	a.finished.connect(a.queue_free)
	if key=="air": a.stream.loop_mode=AudioStreamWAV.LOOP_FORWARD
	a.play()

func _ready():
	seed(1988)
	testing=OS.get_cmdline_user_args().has("qa")
	root_dir=OS.get_executable_path().get_base_dir()+"/../QA/"
	for n in ["air","fire0","fire1","fire2","step","relay","click","horn","beast","hurt"]:
		sounds[n]=load("res://"+n+".wav")
	sfx("air",-4)
	cam=Camera3D.new()
	add_child(cam)
	cam.current=true
	cam.fov=73
	cam.near=.023
	torch=SpotLight3D.new()
	cam.add_child(torch)
	torch.position=Vector3(-.14,-.12,-.35)
	torch.light_color=Color("f9edcc")
	torch.light_energy=8
	torch.spot_range=23
	torch.spot_angle=26
	torch.spot_angle_attenuation=1.6
	torch.spot_attenuation=.66
	torch.shadow_enabled=true
	torch.visible=false
	light(Vector3(0,.35,-.3),"adc6da",.42,3.8,cam)
	env=Environment.new()
	cam.environment=env
	env.background_mode=Environment.BG_SKY
	env.sky=Sky.new()
	var sk=ProceduralSkyMaterial.new()
	sk.sky_top_color=Color("45627b")
	sk.sky_horizon_color=Color("ffb377")
	sk.ground_horizon_color=Color("dda57b")
	sk.sun_angle_max=8
	env.sky.sky_material=sk
	env.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color=Color("8ca8bd")
	env.ambient_light_energy=.42
	env.tonemap_mode=Environment.TONE_MAPPER_FILMIC
	env.tonemap_exposure=1.04
	env.adjustment_enabled=true
	env.adjustment_contrast=1.12
	env.adjustment_saturation=.91
	env.ssao_enabled=true
	env.ssao_radius=1.18
	env.ssao_intensity=2.7
	env.fog_enabled=true
	env.fog_sky_affect=.25
	env.glow_enabled=true
	env.glow_intensity=.85
	env.glow_bloom=.021
	sun=DirectionalLight3D.new()
	add_child(sun)
	sun.rotation_degrees=Vector3(-17,164,0)
	sun.light_color=Color("ffbc7a")
	sun.light_angular_distance=2
	sun.light_energy=2.2
	sun.shadow_enabled=true
	sun.directional_shadow_max_distance=110
	station()
	yard()
	flush()
	guns()
	hud()
	vignette()
	Input.mouse_mode=Input.MOUSE_MODE_CAPTURED
	say(MetroText.t("З А Т О Н    /    06:12        •        Последняя смена","Z A T O N    /    06:12        •        Last Shift"),4)
	print("READY")


func station():
	b(Vector3(0,-.2,-19),Vector3(11,.34,56),"4c5355")
	b(Vector3(0,3,-19),Vector3(12,.6,56),IR,null,Vector3.ZERO,0) if false else null
	b(Vector3(0,7,-19),Vector3(11,.7,56),"4a4b49")
	b(Vector3(0,3,7),Vector3(11,8,.6),ST)
	for s in [-1,1]:
		b(Vector3(s*5,3,-19),Vector3(.4,8,56),"777268")
		b(Vector3(s*3.2,.12,-19),Vector3(3.2,.47,56),"6e706d")
		b(Vector3(s*1.65,.365,-19),Vector3(.13,.02,56),"f9b555")
		b(Vector3(s*.77,.057,-19),Vector3(.115,.13,56),RU)
		b(Vector3(s*.77,.131,-19),Vector3(.09,.025,56),"94a0a4")
		b(Vector3(s*4.77,1.63,-19),Vector3(.07,.25,56),RU)
		for j in 4:
			line(Vector3(s*4.45,2+j*.25,7),Vector3(s*4.45,2+j*.25,-46),.14 if j else .29,[ST,RU,IR,ST][j])
		for z in range(-46,7,3):
			b(Vector3(s*4.51,1.63,z),Vector3(.48,4.6,.31),IR)
			b(Vector3(s*4.51,.67,z),Vector3(.75,.82,.6),ST)
			for i in 9:
				var ang=(i+.5)*PI/18
				var p=Vector3(s*4.48*cos(ang),3.12+3.33*sin(ang),z)
				b(p,Vector3(.42,.82,.34),IR,null,Vector3(0,0,s*ang))
				b(p+Vector3(0,0,.18),Vector3(.19,.19,.09),RU,null,Vector3(PI*.5,0,0),1)
			if z > -16 and (z+46)%6==0:
				var p=Vector3(s*4,2.77,z)
				b(p,Vector3(.22,.53,.22),AM if s==1 else BL,null,Vector3.ZERO,1)
				for j in [-1,1]: b(p+Vector3.UP*j*.27,Vector3(.34,.08,.34),DK,null,Vector3.ZERO,1)
				light(p+Vector3(-s*.36,0,0),"ff9d46" if s==1 else "63bdeb",5,8)
		b(Vector3(s*3.36,3,-16.3),Vector3(3.9,6.6,6),"6f6b62")
		b(Vector3(s*1.41,1.5,-16.3),Vector3(.1,.25,6.2),RU)
		for i in 3:
			line(Vector3(s*1.29,.35+i*.23,-19.3),Vector3(s*1.29,.35+i*.23,-13.3),.15,ST)
		b(Vector3(s*3.55,3,-46),Vector3(3.2,7,.55),ST)
	for i in 81: b(Vector3(0,-.045,6-i*.65),Vector3(2.42,.14,.24),WD)
	for i in 120:
		b(Vector3(randf_range(-1.5,1.5),-.04,randf_range(-46,6)),Vector3(randf_range(.04,.31),.12,.18),"606061",null,Vector3(randf(),randf(),randf()),2)
	for i in 22: b(Vector3(randf_range(-1,1),.012,randf_range(-45,4)),Vector3(randf_range(.5,2.4),.012,randf_range(.65,4)),"283942",null,Vector3.ZERO,2)
	b(Vector3(-3.31,1.94,-4),Vector3(2.25,2.96,15),"425965")
	b(Vector3(-3.31,3.54,-4),Vector3(2.38,.29,15.2),ST)
	for z in range(-10,4,2):
		b(Vector3(-2.16,2.44,z),Vector3(.09,1.09,1.58),DK)
		b(Vector3(-2.1,2.44,z),Vector3(.03,1.02,1.46),"283942")
		b(Vector3(-2.07,2.44,z),Vector3(.06,1.02,.08),ST)
		b(Vector3(-2.16,.83,z),Vector3(.1,.21,1.98),RU)
	b(Vector3(0,4.55,-13.4),Vector3(10,4,.5),IR)
	sign3(MetroText.t("З А Т О Н    /    07","Z A T O N    /    07"),Vector3(0,3.54,-13.12),.55)
	sign3(MetroText.t("↑   ЩИТОВАЯ","↑   POWER ROOM"),Vector3(0,2.89,-13.1),.29,"ffbf64")
	sign3(MetroText.t("КЕССОН  02","CAISSON  02"),Vector3(3.04,1.85,-13.21),.34)
	light(Vector3(.1,2.55,-11.3),"82d9ff",4,7)
	light(Vector3(0,2.2,-16),"fea84d",2.4,6)
	light(Vector3(.2,2.6,-21),"93bfed",2.8,7)
	b(Vector3(0,2.78,-16.3),Vector3(3.1,.38,6.1),IR)
	for z in [-14,-16,-18]: b(Vector3(0,2.56,z),Vector3(1,.05,.14),AM)
	var panel=Vector3(1.29,1.44,-20.3)
	b(panel,Vector3(1.03,1.99,.43),"43544e")
	b(panel+Vector3(0,0,.23),Vector3(.78,1.5,.04),DK)
	sign3(MetroText.t("ПУСК","START"),panel+Vector3(0,.57,.27),.22)
	lever=node(self,panel+Vector3(0,-.09,.32))
	for s in [-1,1]: b(Vector3(s*.19,.22,0),Vector3(.046,.45,.05),ST,lever)
	b(Vector3(0,.45,0),Vector3(.53,.113,.11),"ab4824",lever)
	b(panel+Vector3(0,-.51,.28),Vector3(.38,.09,.04),AM)
	light(panel+Vector3(-.32,.29,.88),"ffa344",1.75,3.7)
	b(Vector3(0,5,-46),Vector3(5,3.8,.65),ST)
	door=node(self,Vector3(0,0,-46))
	b(Vector3(0,1.6,0),Vector3(4.2,3.4,.4),IR,door)
	for i in 11: b(Vector3(0,i*.3,.24),Vector3(4.1,.095,.1),ST,door)
	sign3(MetroText.t("ВЫХОД    ↑","EXIT    ↑"),Vector3(0,3.74,-45.63),.43,"afffce")
	for i in 5:
		var p=Vector3(0,3.88,-42+4*i)
		line(p+Vector3.UP*2.7,p,.06,IR)
		var bulb=b(p,Vector3(1.26,.11,.21),BL,self)
		var l=light(p-Vector3.UP*.28,"a1dcff",7,7)
		bulb.visible=false
		l.visible=false
		lamps.append([l,bulb])
	light(Vector3(0,2.5,-44.75),"63aedd",1.1,5)

func car(x,z,c,angle):
	var a=node(self,Vector3(x,0,z))
	a.rotation.y=angle
	blocks.append(Vector4(x,z,1.58,2.68))
	b(Vector3(0,.59,0),Vector3(1.9,.61,4.15),c,a)
	b(Vector3(0,.86,-.18),Vector3(1.78,.14,3.3),RU,a)
	b(Vector3(0,1.49,-.13),Vector3(1.65,.1,1.89),c,a,Vector3(.05,0,.05))
	b(Vector3(0,1.14,-.12),Vector3(1.59,.58,1.84),"283942",a)
	for s in [-1,1]:
		for t in [-1,1]:
			b(Vector3(s*.91,.38,t*1.36),Vector3(.76,.27,.76),DK,a,Vector3(0,0,PI/2),1)
			b(Vector3(s*1.05,.38,t*1.36),Vector3(.43,.06,.43),ST,a,Vector3(0,0,PI/2),1)
			line(Vector3(.84*s,.81,1.31*t),Vector3(.78*s,1.49,t*.86-.12),.094,c,a)
		b(Vector3(.615*s,.68,2.11),Vector3(.32,.08,.32),TN,a,Vector3(PI/2,0,0),1)
		b(Vector3(0,.34,s*2.14),Vector3(2,.15,.15),ST,a)
	for i in 5: b(Vector3(0,.54+i*.058,2.092),Vector3(.8,.032,.03),DK,a)

func yard():
	b(Vector3(0,-.27,-68),Vector3(30,.48,44),"817969")
	for s in [-1,1]:
		b(Vector3(s*9,8,-46),Vector3(14,17,1),"887b70")
		b(Vector3(s*11,8,-61),Vector3(4,17,32),"a9a495")
		b(Vector3(s*6.8,.06,-64),Vector3(4,.18,36),"99958b")
		for j in 6:
			for i in 12:
				var p=Vector3(s*8.92,1.45+j*2.75,-47.6-i*2.43)
				b(p,Vector3(.19,1.66,1.58),IR)
				b(p+Vector3(-s*.11,0,0),Vector3(.06,1.54,1.42),"283942" if randf()>.065 else AM)
				b(p+Vector3(-s*.17,0,.21),Vector3(.07,1.56,.066),TN)
				b(p+Vector3(-s*.1,-1.37,0),Vector3(.13,.08,2.43),ST)
				if i%4==0:
					b(p+Vector3(-s*.69,-.94,0),Vector3(1.45,.9,2.41),"7d817c")
		for j in 2:
			line(Vector3(s*7,2.6+j*.61,-46),Vector3(s*7,2.6+j*.61,-80),.48,ST)
			for z in range(-80,-46,3):
				line(Vector3(s*7,2.6+j*.61,z),Vector3(s*7,2.6+j*.61,z+.15),.59,RU)
				if j==0: b(Vector3(s*7,1.34,z),Vector3(.24,2.7,.3),IR)
		for z in range(-83,-48,5):
			var p=Vector3(s*randf_range(5.1,6.55),0,z)
			var top=p+Vector3(randf_range(-1,1),randf_range(5,10),0)
			line(p,top,.28,"afa798",null,3)
			for j in 14:
				var base=p.lerp(top,randf_range(.27,.96))
				var end=base+Vector3(randf_range(-2.6,2.6),randf_range(.6,2.95),randf_range(-2.2,2.2))
				line(base,end,.09,WD,null,3)
				for k in 12:
					var d=end+Vector3(randf_range(-.74,.74),randf_range(-.43,.57),randf_range(-.72,.72))
					line(end,d,.028,WD,null,3)
					b(d,Vector3(.36,.086,.34),["bc6621","965224","b98b38","745632"].pick_random(),null,Vector3(randf(),randf(),randf()),2)
		for j in 2:
			var p=Vector3(s*4.6,0,-54-j*18)
			line(p,p+Vector3(s*.4,5.5,0),.125,IR)
			line(p+Vector3(s*.4,5.5,0),p+Vector3(-s*1.4,5.85,0),.08,IR)
			b(p+Vector3(-s*1.4,5.8,0),Vector3(.66,.13,.3),AM)
	car(-3.5,-53,"43544e",.21)
	car(3.3,-60,RU,-.33)
	car(-3.48,-70,"404e5d",-.31)
	car(3.7,-76,"ab4824",.23)
	for i in 550:
		var p=Vector3(randf_range(-5,5),.008,randf_range(-88,-46))
		b(p,Vector3(.14,.02,.08),[WD,"bc6621","b98b38",ST].pick_random(),null,Vector3(randf()*.3,randf()*6,randf()*.2))
	for i in 19: b(Vector3(randf_range(-5,5),-.022,randf_range(-89,-46)),Vector3(randf_range(1,3),.017,randf_range(1.2,5)),"283942",null,Vector3.ZERO,2)
	bridge()

func bridge():
	details()
	for i in range(-6,7):
		var x=i*14
		var z=-125-x*.24
		var p=Vector3(x,0,z)
		b(p+Vector3(0,4,0),Vector3(2.75,12,4),ST)
		for j in [1,8,10]: b(p+Vector3.UP*j,Vector3(3.35,.55,4.8),IR)
		if i==0: continue
		var a=p+Vector3(0,12,0)
		var e=a+Vector3(14,0,-3.36)
		b((a+e)/2,Vector3(14.55,1.1,4.8),"6e6153",null,Vector3(0,.236,0))
		for j in 48:
			var q=(j+.5)/48
			var h=5.1-4.87*sqrt(1-pow(2*q-1,2))
			b(a.lerp(e,q)-Vector3.UP*(.52+h*.5),Vector3(.349,h,4.1),"675f53",null,Vector3(0,.236,0))
			if j%3==0: line(a.lerp(e,q),a.lerp(e,q)+Vector3.UP*1.5,.055,IR)
		line(a+Vector3.UP*1.5,e+Vector3.UP*1.5,.085,IR)
	for s in [-1,1]:
		var a=Vector3(7+7*s,11.8,-126.68-1.68*s)
		for j in 13: line(a+Vector3(0,0,randf_range(-2,2)),a+Vector3(-s*randf_range(.5,4),randf_range(-4,-.3),0),randf_range(.04,.18),IR)
	for i in 58: b(Vector3(randf_range(-120,120),1,-randf_range(177,208)),Vector3(randf_range(3,10),randf_range(4,21),8),"565259")
	for s in [-1,1]:
		b(Vector3(s*1.91,1.36,-87.5),Vector3(.21,2.74,.21),RU)
		b(Vector3(s*1.91,2.88,-87.5),Vector3(.16,.44,.16),GN)
	b(Vector3(0,3.42,-87.62),Vector3(4.14,.86,.21),IR)
	sign3(MetroText.t("↑   ПРИЧАЛ    07","↑   PIER    07"),Vector3(0,3.41,-87.47),.43,"a5ffce")
	for i in 45:
		var n=node(self,Vector3(randf_range(-20,5),randf_range(1,4),randf_range(-112,-96)))
		for s in [-1,1]: b(Vector3(s*.24,0,0),Vector3(.56,.064,.21),DK,n,Vector3(0,0,s*.3))
		birds.append(n)


func guns():
	gun=node(cam)
	flash=light(Vector3(.11,-.1,-.79),"ffb555",0,6,cam)
	for i in 3:
		var g=node(gun)
		weapons.append(g)
		g.visible=i==0
		var lng=[.32,.82,.68][i]
		var z=-lng*.5
		var p=Vector3(0,0,-lng)
		var d=.058 if not i else .093
		b(Vector3(0,-.071,.015),Vector3(.059,.16,.085),WD,g,Vector3(-.22,0,0))
		b(Vector3(0,-.105,.02),Vector3(.112,.13,.15),"4c3021",g,Vector3.ZERO,2)
		line(Vector3(.012,-.11,.07),Vector3(.13,-.36,.33),.15,"485047",g)
		for j in 4: b(Vector3(-.033,-.061-.022*j,-.025),Vector3(.081,.025,.049),WD,g,Vector3.ZERO,2)
		var hand=Vector3(-.047,-.066,-lng*.5)
		line(hand,Vector3(-.29,-.38,.22),.145,"414639",g)
		line(hand,hand.lerp(Vector3(-.29,-.38,.22),.33),.143,"4c3021",g)
		b(hand,Vector3(.125,.14,.19),WD,g,Vector3.ZERO,2)
		for j in 4: b(hand+Vector3(.041,.02,-.067+j*.036),Vector3(.117,.069,.042),"4c3021",g,Vector3.ZERO,2)
		b(hand+Vector3(-.027,.049,0),Vector3(.055,.058,.154),WD,g,Vector3(.16,0,0),2)
		if i==0:
			b(Vector3(0,0,z+.059),Vector3(d,.073,lng),IR,g)
			b(Vector3(0,.039,z+.059),Vector3(.052,.015,lng),ST,g)
			for j in 9: b(Vector3(0,0,.03-j*.009),Vector3(.062,.066,.004),DK,g)
			for s in [-1,1]:
				b(Vector3(s*.019,.054,.03),Vector3(.018,.021,.022),DK,g)
				b(Vector3(s*.019,.055,.043),Vector3(.006,.006,.003),AM,g)
			b(Vector3(0,.055,-.24),Vector3(.009,.025,.018),AM,g)
		if i==1:
			b(Vector3(0,-.035,-.22),Vector3(.1,.085,.48),"a45a2e",g)
			b(Vector3(0,-.01,.058),Vector3(.1,.115,.26),WD,g,Vector3(.24,0,0))
			for s in [-1,1]:
				line(Vector3(.025*s,.012,0),p+Vector3(.025*s,.012,0),.049,ST,g)
				line(Vector3(.025*s,.012,0),Vector3(.025*s,.012,-.19),.055,IR,g)
			for j in [-.16,-.21,-.51,-.78]: b(Vector3(0,.008,j),Vector3(.106,.06,.018),IR,g)
			b(p+Vector3(0,.047,.03),Vector3(.013,.026,.016),RD,g)
		if i==2:
			b(Vector3(0,-.014,-.079),Vector3(.094,.117,.37),IR,g)
			line(Vector3(0,.031,.105),Vector3(0,.031,-.445),.083,IR,g)
			line(Vector3(0,-.009,-.32),p,.051,DK,g)
			b(Vector3(0,-.022,-.36),Vector3(.09,.093,.239),WD,g)
			b(Vector3(0,-.19,-.135),Vector3(.071,.274,.108),DK,g,Vector3(.23,0,0))
			for j in range(13): b(Vector3(0,.076,-.26+j*.024),Vector3(.068,.021,.012),ST,g)
			for j in [-.431,-.397,.062,.024]: b(Vector3(0,.002,j),Vector3(.1,.139,.032),"c79028",g)
			for j in range(16):
				var t=j*TAU/16
				b(Vector3(.052*cos(t),.145+.052*sin(t),-.095),Vector3(.02,.023,.067),DK,g,Vector3(0,0,t))
			b(Vector3(0,.145,-.097),Vector3.ONE*.006,RD,g,Vector3.ZERO,2)
			b(p+Vector3(0,.04,.05),Vector3(.013,.117,.013),IR,g)
		var flame=b(p,Vector3(.12,.12,.32),AM,g,Vector3(PI*-.5,0,0),3)
		flame.visible=false
		shots.append(flame)

func beast(x,z):
	var m=node(self,Vector3(x,0,z))
	var body=node(m,Vector3(0,1.05,0))
	var fur="554341"
	b(Vector3(0,.035,-.13),Vector3(.78,.89,1.73),fur,body,Vector3(-.13,0,0),2)
	b(Vector3(0,.22,.37),Vector3(1.02,1.04,1.02),"483939",body,Vector3.ZERO,2)
	b(Vector3(0,-.025,-.83),Vector3(.72,.72,.84),fur,body,Vector3.ZERO,2)
	var head=node(body,Vector3(0,.18,.79))
	b(Vector3.ZERO,Vector3(.536,.63,.866),fur,head,Vector3.ZERO,2)
	b(Vector3(0,-.075,.32),Vector3(.385,.23,.49),"694b43",head,Vector3.ZERO,2)
	b(Vector3(0,-.129,.54),Vector3(.23,.144,.13),DK,head,Vector3.ZERO,2)
	for s in [-1,1]:
		b(Vector3(s*.163,.114,.31),Vector3(.232,.081,.152),"332a2a",head,Vector3(0,0,s*.394),2)
		for j in 4:
			var horn=Vector3(s*(.29+j*.046),.536-j*.027,.61-j*.21)
			line(horn,horn+Vector3(s*.222,.344,-.224),.145,"b09c78",body,3)
		b(Vector3(s*.121,-.126,.488),Vector3(.23,.092,.218),"812d23",head,Vector3.ZERO,2)
		for j in 4:
			var tooth=Vector3(s*(.036+j*.036),-.15,.556)
			line(tooth,tooth+Vector3(0,-.116-.021*j,.04),.04,"fff1c8",head,3)
	var jaw=node(head,Vector3(0,-.16,.056))
	b(Vector3(0,-.065,.228),Vector3(.33,.145,.61),"92362c",jaw,Vector3.ZERO,2)
	b(Vector3(0,-.218,.08),Vector3(.35,.44,.28),"641c1c",head,Vector3.ZERO,2)
	for s in [-1,1]:
		b(Vector3(.164*s,.043,.298),Vector3(.095,.065,.09),AM,head,Vector3(0,0,s*.32),2)
		b(Vector3(.25*s,.227,.058),Vector3(.169,.49,.21),fur,head,Vector3(-.41,0,-s*1.12),3)
		for j in 7:
			var p=Vector3(s*(.139-.006*j),-.16,.18+j*.049)
			line(p,p-Vector3.UP*(.108 if j!=4 else .21),.05,TN,head,3)
			line(p+Vector3(0,.099,-.057),p+Vector3(0,.215,-.057),.038,TN,jaw,3)
	for j in 11:
		var p=Vector3(0,.65-j*.046,.56-j*.133)
		line(p,p+Vector3(0,randf_range(.15,.43),-.16),.142,"e2cc9c",body,3)
	var legs=[]
	for s in [-1,1]:
		for t in [-1,1]:
			var leg=node(body,Vector3(s*.36,.15 if t==1 else -.04,t*.59))
			var elbow=Vector3(s*.28,-.45,-t*.269)
			var foot=Vector3(s*.14,-1.13 if t==1 else -.965,t*.226)
			b(Vector3.ZERO,Vector3(.437,.563,.526),fur,leg,Vector3.ZERO,2)
			line(Vector3.ZERO,elbow,.306,"664a44",leg)
			b(elbow,Vector3.ONE*.317,fur,leg,Vector3.ZERO,2)
			line(elbow,foot,.189,fur,leg)
			b(foot,Vector3(.264,.167,.395),fur,leg,Vector3.ZERO,2)
			for f in [-1,0,1]:
				var toe=foot+Vector3(f*.075,0,.135)
				line(toe,toe+Vector3(0,-.075,.136),.068,TN,leg,3)
			legs.append(leg)
	b(Vector3(0,.017,0),Vector3(1.65,.018,2.38),"18191b",m,Vector3.ZERO,2)
	var a={"root":m,"body":body,"head":head,"jaw":jaw,"legs":legs,"hp":92,"hit":0.0,"attack":0.0,"speed":randf_range(3.2,4.35),"phase":randf()*5,"warn":false}
	herd.append(a)
	return a

func update_beasts(dt):
	for a in herd:
		var m=a.root
		var to=pos-m.position
		var dist=to.length()
		var speed=a.speed
		if power<4.2:
			speed=0 if power<1.32 else 2.92
		if dist<8 and not a.warn:
			sfx("beast",-3,randf_range(.79,1.27))
			a.warn=true
		var dir=to.normalized()
		m.rotation.y=atan2(dir.x,dir.z)
		a.hit=max(0,a.hit-dt)
		a.attack-=dt
		if dist>2.16:
			for other in herd:
				if a==other: continue
				var diff=m.position-other.root.position
				if diff.length()<1.39: dir+=diff.normalized()*.58
			m.position+=dir*speed*dt*(.31 if a.hit>0 else 1.0)
		elif a.attack<=0:
			a.attack=1.28
			health=max(0,health-17)
			harm=.68
			sfx("hurt",-2)
			if health==0: finish(2)
		var lunge=max(0.0,(a.attack-.87)*2.46)
		a.phase+=dt*(11 if speed and dist>1.9 else 4)
		var cycle=a.phase
		a.body.position=Vector3(0,1.07+abs(sin(cycle))*.123+lunge*.25,lunge*.41-a.hit)
		a.body.rotation.x=.086*sin(cycle*2)-a.hit*1.35-lunge*.31
		a.head.rotation.z=.12*cos(cycle)+a.hit*2
		a.jaw.rotation.x=.75+sin(cycle)*.23+lunge*.49
		for j in 4: a.legs[j].rotation.x=sin(cycle)*[1,-1,-1,1][j]*(.55 if dist>1.9 else .12)


func splinter(p,c):
	for i in 9:
		var n=b(p,Vector3.ONE*randf_range(.022,.082),c,self)
		debris.append([n,Vector3(randf_range(-2,2),randf_range(.25,3),randf_range(-2,2)),randf_range(.21,.56)])

func fire():
	if state or cd>0 or reload_t>0: return
	if mag[gun_id]<=0:
		reload()
		return
	mag[gun_id]-=1
	cd=[.227,.67,.085][gun_id]
	kick=[.65,1.35,.39][gun_id]
	sfx("fire"+str(gun_id),-4,randf_range(.94,1.065))
	if gun_id==2: burst=max(0,burst-1)
	shots[gun_id].visible=true
	flash.light_energy=5.8
	for j in (11 if gun_id==1 else 1):
		var spread=[0,.091,.014][gun_id]*(1-.52*aim)
		var ray=cam.global_basis*Vector3(randf_range(-spread,spread),randf_range(-spread,spread),-1).normalized()
		var target=null
		var distance=60
		var headshot=false
		for a in herd:
			for center in [a.head.global_position+Vector3.UP*.034,a.body.global_position,a.root.position+Vector3.UP*.64]:
				var diff=center-cam.global_position
				var t=diff.dot(ray)
				var h=center==a.head.global_position+Vector3.UP*.034
				if t<0 or t>distance: continue
				if (diff-ray*t).length() < (.435 if h else .682):
					target=a
					distance=t
					headshot=h
		if target!=null:
			target.hp-=[37,19 if distance<11 else 7,25][gun_id]*(1.55 if headshot else 1.0)
			target.hit=.196
			hit_t=.159
			if j<3: splinter(cam.global_position+ray*distance,"a81f16")
			if target.hp<=0:
				kills+=1
				herd.erase(target)
				var m=target.root
				var tw=create_tween().set_parallel(true)
				tw.tween_property(target.body,"rotation:z",1.56,.42)
				tw.tween_property(target.body,"position:y",.21,.38)
				tw.tween_property(m,"position",m.position+ray*.43,.35)
				sfx("beast",-9,.58)
		elif j==0:
			var end=cam.global_position+ray*30
			var d=30.0
			for axis in [0,1,2]:
				if abs(ray[axis])<.001: continue
				var walls=[[-4.7,4.7] if pos.z>-46 else [-8.9,8.9],[0,6.6] if pos.z>-46 else [0],[-45.66,6] if not opened else [6]]
				for plane in walls[axis]:
					var length=(plane-cam.global_position[axis])/ray[axis]
					if length>0 and length<d: d=length
			if d<30: splinter(cam.global_position+ray*d,AM)

func reload():
	if reload_t>0 or reserve[gun_id]==0 or cap[gun_id]==mag[gun_id]: return
	burst=0
	reload_t=[1.11,1.82,1.46][gun_id]
	sfx("click",-5,[1.34,.73,1.0][gun_id])

func select_gun(i):
	if i==gun_id: return
	weapons[gun_id].visible=false
	shots[gun_id].visible=false
	gun_id=i
	weapons[i].visible=true
	reload_t=0
	burst=0
	shift_t=.29
	cd=.21
	sfx("click",-9,1.22)

func label_at(p,sz,fs,col):
	var l=Label.new()
	ui.add_child(l)
	l.position=p
	l.size=sz
	l.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	l.vertical_alignment=VERTICAL_ALIGNMENT_CENTER
	l.add_theme_font_size_override("font_size",fs)
	l.add_theme_color_override("font_color",Color(col))
	l.add_theme_color_override("font_shadow_color",Color("000000df"))
	l.add_theme_constant_override("shadow_offset_x",2)
	l.add_theme_constant_override("shadow_offset_y",2)
	l.add_theme_constant_override("shadow_outline_size",5)
	return l

func hud():
	ui=CanvasLayer.new()
	add_child(ui)
	hurt_screen=ColorRect.new()
	hurt_screen.size=Vector2(1920,1080)
	ui.add_child(hurt_screen)
	hurt_screen.color=Color(1,0,0,0)
	hpbar=label_at(Vector2(50,963),Vector2(196,66),34,"efe4cb")
	ammo_ui=label_at(Vector2(1420,963),Vector2(450,66),29,"efe4cb")
	obj=label_at(Vector2(55,51),Vector2(1100,56),25,"ffcf87")
	obj.horizontal_alignment=HORIZONTAL_ALIGNMENT_LEFT
	hint=label_at(Vector2(0,753),Vector2(1920,92),29,"ffdeb3")
	mid=label_at(Vector2(920,500),Vector2(80,80),26,"fff3da")
	shade=ColorRect.new()
	shade.size=Vector2(1920,1080)
	shade.color=Color(.012,.024,.036,.82)
	ui.add_child(shade)
	shade.visible=false
	var menu=label_at(Vector2(0,278),Vector2(1920,487),43,"ffdd9e")
	menu.name="menu"
	menu.visible=false

func say(t,d=3.0):
	notice=t
	notice_t=d

func finish(code):
	state=code
	shade.visible=code!=0
	var menu=ui.get_node("menu")
	menu.visible=code!=0
	if code==1: menu.text=MetroText.t("З А Т О Н     /     ПАУЗА\n\nEsc   продолжить       Enter   сначала       Q   выйти\n\nWASD   движение    •    ЛКМ   огонь    •    1  2  3   оружие\nR   перезарядка    •    F   фонарь    •    E   действие","Z A T O N     /     PAUSED\n\nEsc   resume       Enter   restart       Q   quit\n\nWASD   move    •    LMB   fire    •    1  2  3   weapons\nR   reload    •    F   flashlight    •    E   interact")
	if code==2: menu.text=MetroText.t("СИГНАЛ  ПОТЕРЯН\n\nСмена не вернулась.\n\nEnter   повторить       Q   выйти","SIGNAL LOST\n\nThe shift never returned.\n\nEnter   retry       Q   quit")
	if code==3: menu.text=MetroText.t("З А Т О Н     /     07\n\nВы зажгли огни причала. Паром вернулся за выжившими.\n\nТварей уничтожено   %d        •        Время   %d:%02d\n\nEnter   сыграть снова       Q   выйти","Z A T O N     /     07\n\nThe pier lights are on. The ferry came back for the survivors.\n\nCreatures killed   %d        •        Time   %d:%02d\n\nEnter   play again       Q   quit") % [kills,int(time/60),int(time)%60]
	Input.mouse_mode=Input.MOUSE_MODE_VISIBLE if code else Input.MOUSE_MODE_CAPTURED
	print("STATE ",state," HP ",health," KILLS ",kills)

func interact():
	if power<0 and pos.distance_to(Vector3(1.29,0,-20.3))<3.45:
		power=0
		sfx("relay",-1)
		say(MetroText.t("Реле замкнуто. Что-то движется в тоннеле…","Relay engaged. Something is moving in the tunnel…"),2.5)
		print("RELAY")
	elif pos.z< -84 and opened and herd.is_empty(): finish(3)

func _input(e):
	if e is InputEventKey and e.pressed and not e.echo:
		if e.keycode==KEY_ESCAPE:
			if state<=1: finish(1-state)
			return
		if state:
			if e.keycode==KEY_Q: get_tree().quit()
			if e.keycode==KEY_ENTER: get_tree().reload_current_scene()
			return
		match e.keycode:
			KEY_1: select_gun(0)
			KEY_2: select_gun(1)
			KEY_3: select_gun(2)
			KEY_E: interact()
			KEY_F: # Flashlight / Фонарь
				torch.visible=not torch.visible
				sfx("click",-16,1.52)
			KEY_R: reload()
	if state: return
	if e is InputEventMouseMotion and (not testing or e.get_meta("qa",false)):
		yaw-=e.relative.x*.0022*(1.0-.44*aim)
		pitch=clamp(pitch-e.relative.y*.0022*(1.0-.44*aim),-1.34,1.34)
	if e is InputEventMouseButton and e.button_index==MOUSE_BUTTON_LEFT and e.pressed and cd<=0:
		if gun_id==2: burst=3
		fire()

func story(dt):
	if power>=0:
		power+=dt
		lever.rotation.x=min(2.94,power*6)
		if lit<5 and power>.69+lit*.92:
			for n in lamps[lit]: n.visible=true
			sfx("relay",-11,1.77-lit*.1)
			if lit==0:
				beast(0,-41.8)
				sfx("beast",-7,.75)
			lit+=1
		if lit==5 and herd.is_empty() and not opened:
			opened=true
			sfx("relay",-2,.68)
			say(MetroText.t("Шлюз открыт    /    Доберитесь до причала","Gate open    /    Reach the pier"),3)
		if opened:
			gate_y=min(3.72,gate_y+dt*1.95)
			door.position.y=gate_y
	if pos.z< -45.4 and wave==0:
		wave=1
		beast(-1.51,-60)
		beast(2.25,-67)
		sfx("beast",-5,1.18)
		say(MetroText.t("Радио   /   «Седьмой, мы слышим тебя. Иди на гудок!»","Radio   /   “Seven, we hear you. Follow the horn!”"),3.3)
	if pos.z< -64 and wave==1:
		wave=2
		beast(1.47,-76)
		beast(-2.44,-80)
		sfx("beast",-3,.84)
	if pos.z< -76 and finale<0:
		finale=0
		sfx("horn",-4)
		say(MetroText.t("Паром «Смена»    /    Последний рейс","Ferry Smena    /    Last crossing"),4.2)
	if finale>=0:
		finale+=dt
		ferry.position.x=lerp(-21.0,-4.0,1.0-exp(-finale*.38))
		ferry.position.y=-1.24+.085*sin(time*1.89)
		ferry.rotation.z=.019*sin(time*1.65)
		for i in birds.size():
			var n=birds[i]
			n.position+=Vector3(2.9+cos(i),1.65+.78*sin(i),-.86)*dt
			n.get_child(0).rotation.z=sin(time*12+i)*.76
			n.get_child(1).rotation.z=-sin(time*12+i)*.76
	var out=smoothstep(35,51,-pos.z)
	var amber=smoothstep(65,85,-pos.z)
	env.fog_light_color=Color("365e78").lerp(Color("acac9e"),out).lerp(Color("e99156"),amber)
	env.fog_density=lerp(.044,.009,out)
	env.fog_light_energy=.46+out*.24
	env.ambient_light_energy=.39+.46*out
	sun.light_energy=.16+out*1.89
	sun.rotation_degrees=Vector3(-19+amber*11,166+amber*3,0)

func movement(v,dt):
	var delta=Basis(Vector3.UP,yaw)*v.normalized()*dt*4.32
	var next=pos+delta
	var width=1.16 if next.z> -19.77 and next.z< -12.78 else 1.49
	if next.z< -46.6: width=4.98
	elif next.z> -12.78: width=1.49
	next.x=clamp(next.x,-width,width)
	next.z=clamp(next.z,-88.4 if gate_y>2.25 else (-45.3 if opened else -21.52),4.3)
	for rect in blocks:
		if abs(next.x-rect.x)<rect.z and abs(next.z-rect.y)<rect.w:
			if abs(pos.x-rect.x)>=rect.z: next.x=pos.x
			else: next.z=pos.z
	if next.z> -20.95 and next.z< -19.64 and next.x>.52: next.x=.52
	pos=next
	if v.length()>.1:
		walk+=dt*10.4
		step_t-=dt
		if step_t<0:
			sfx("step",-7,randf_range(.85,1.16))
			step_t=.36
	cam.position=pos+Vector3(0,1.63+.032*sin(walk),0)
	cam.rotation=Vector3(pitch+kick*.027+harm*.03,yaw,.009*sin(walk*.5)+harm*.041)

func _process(dt):
	if testing:
		dt=.07
		qa(dt)
	if state: return
	time+=dt
	var v=Vector3(float(Input.is_key_pressed(KEY_D))-float(Input.is_key_pressed(KEY_A)),0,float(Input.is_key_pressed(KEY_S))-float(Input.is_key_pressed(KEY_W)))
	if testing: v=test_move
	movement(v,dt)
	story(dt)
	update_beasts(dt)
	for part in debris.duplicate():
		part[2]-=dt
		part[1].y-=dt*9.8
		part[0].position+=part[1]*dt
		if part[2]<0:
			part[0].queue_free()
			debris.erase(part)
	cd-=dt
	shift_t=max(0,shift_t-dt)
	kick=max(0,kick-dt*4.3)
	harm=max(0,harm-dt*1.11)
	flash.light_energy=max(0,flash.light_energy-dt*86)
	shots[gun_id].visible=flash.light_energy>0
	if reload_t>0:
		reload_t-=dt
		if reload_t<=0:
			var n=min(cap[gun_id]-mag[gun_id],reserve[gun_id])
			mag[gun_id]+=n
			reserve[gun_id]-=n
			sfx("click",-6,.94)
	elif cd<=0:
		if gun_id==2 and (burst>0 or (Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT) and not testing)):
			if burst==0: burst=3
			fire()
		elif mag[gun_id]==0: reload()
	var scoped=Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT) and reload_t<=0 and shift_t<=0 and not testing
	aim=move_toward(aim,1.0 if scoped else 0.0,dt*5.6)
	cam.fov=73-aim*19
	var r=sin(PI*max(0.0,reload_t)/[1.11,1.82,1.46][gun_id])
	gun.position=Vector3(.224+.012*sin(walk*.5),-.217-.012*cos(walk)+.005*sin(time*2)-.18*r-shift_t,-.423 if gun_id==0 else -.325)
	gun.position.z+=kick*.081
	gun.rotation=Vector3(.039+kick*.171-.41*r,.184+.33*r,-.051-r*.96)
	gun.position=gun.position.lerp(Vector3(0,[-.058,-.053,-.145][gun_id]-.001,-.41+kick*.069),aim)
	gun.rotation=gun.rotation.lerp(Vector3(kick*.118,0,0),aim)
	notice_t-=dt
	hit_t-=dt
	mid.text="×" if hit_t>0 else "·"
	mid.modulate=Color("ff663a") if hit_t>0 else Color.WHITE
	hurt_screen.color=Color(.62,.031,.013,harm*.57)
	hpbar.text="✚   "+str(health)
	ammo_ui.text=[MetroText.t("ПМ–7","PM–7"),MetroText.t("ДУПЛЕТ","DOUBLE"),MetroText.t("АК–19","AK–19")][gun_id]+"     %02d   /   %02d"%[mag[gun_id],reserve[gun_id]]
	obj.text=MetroText.t("01    /    Включить питание шлюза","01    /    Power the gate")
	if power>=0: obj.text=MetroText.t("02    /    Удержать тоннель","02    /    Hold the tunnel")
	if opened: obj.text=MetroText.t("03    /    Выйти к причалу 07","03    /    Reach Pier 07")
	if wave>0 and herd.size()>0: obj.text=MetroText.t("03    /    Очистить двор","03    /    Clear the yard")
	hint.text=notice if notice_t>0 else ""
	if power<0 and pos.distance_to(Vector3(1.29,0,-20.3))<3.45: hint.text=MetroText.t("[ E ]     Замкнуть рубильник","[ E ]     Throw the switch")
	if pos.z< -84 and herd.is_empty(): hint.text=MetroText.t("[ E ]     Подать сигнал парому","[ E ]     Signal the ferry")
	if reload_t>0: hint.text=MetroText.t("Перезарядка","Reloading")
	if time>4.0 and time<7.5 and pos.z> -14: hint.text=MetroText.t("1 / 2 / 3    Оружие     •     ПКМ    Прицел     •     F    Фонарь","1 / 2 / 3    Weapons     •     RMB    Aim     •     F    Flashlight")


var test_move=Vector3.ZERO

func test_key(k):
	var e=InputEventKey.new()
	e.keycode=k
	e.pressed=true
	_input(e)
func snap(id):
	if DisplayServer.get_name()!="headless":
		im_capture(id)
	print("QA ",id," ",pos," hp=",health," kills=",kills," mag=",mag)
var captures={}
func once(id):
	if not captures.has(id):
		captures[id]=true
		snap(id)
func qa(dt):
	test_t+=dt
	var replay=get_tree().has_meta("replay")
	if state==2:
		once("dead")
		get_tree().set_meta("replay",true)
		test_key(KEY_ENTER)
		return
	if state==3:
		snap("win")
		get_tree().quit()
		return
	if test_t>65:
		snap("timeout")
		get_tree().quit(4)
		return
	if test_t<.4: return
	if test_phase==0:
		once("station")
		test_key(KEY_ESCAPE)
		test_key(KEY_ESCAPE)
		test_key(KEY_F)
		test_key(KEY_F)
		var mouse=InputEventMouseMotion.new()
		mouse.relative=Vector2(12,5)
		mouse.set_meta("qa",true)
		_input(mouse)
		print("QA mouse ",yaw," ",pitch," torch ",torch.visible)
		yaw=0
		pitch=-.04
		var mbutton=InputEventMouseButton.new()
		mbutton.button_index=MOUSE_BUTTON_LEFT
		mbutton.pressed=true
		_input(mbutton)
		print("QA LMB ",mag)
		test_key(KEY_R)
		test_phase=1
	test_move=Vector3.FORWARD
	if pos.z< -17.8 and power<0:
		once("switch")
		test_key(KEY_E)
	if power>=0 and not opened:
		test_move=Vector3.ZERO
		if power>1: once("first")
		if power>4.7: once("attack")
		if not replay and power>6.9: once("close")
	if replay and not herd.is_empty() and power>5.3:
		var a=herd[0]
		var diff=a.head.global_position-cam.position
		yaw=atan2(-diff.x,-diff.z)
		pitch=atan2(diff.y,Vector2(diff.x,diff.z).length())
		test_move=Vector3.ZERO
		if wave==1: test_key(KEY_2)
		if wave==2: test_key(KEY_3)
		if gun_id!=1 or diff.length()<6: fire()
	else:
		yaw=0
		pitch=-.04
	if pos.z< -48: once("yard")
	if pos.z< -68: once("rifle")
	if pos.z< -82: once("bridge")
	if pos.z< -86: test_key(KEY_E)


var ferry
func details():
	ferry=node(self,Vector3(-21,-1.25,-105))
	b(Vector3(0,.41,0),Vector3(10,1.3,3.8),"43544e",ferry)
	b(Vector3(0,.92,0),Vector3(10.3,.16,3.93),RU,ferry)
	b(Vector3(0,1.86,0),Vector3(6,1.72,3.25),"97917d",ferry)
	b(Vector3(0,2.77,0),Vector3(6.6,.24,3.54),IR,ferry)
	b(Vector3(.9,3.44,0),Vector3(2.5,1.25,2.8),"97917d",ferry)
	b(Vector3(.9,4.14,0),Vector3(2.95,.18,3.1),IR,ferry)
	for i in 7: b(Vector3(-2.51+.827*i,2,1.65),Vector3(.68,.75,.084),AM,ferry)
	for i in 3: b(Vector3(.13+.77*i,3.57,1.46),Vector3(.62,.67,.085),BL,ferry)
	line(Vector3(-1.78,2,0),Vector3(-1.78,4.52,0),.81,RU,ferry)
	line(Vector3(-1.78,4.3,0),Vector3(-1.78,4.72,0),.88,DK,ferry)
	line(Vector3(.8,4,0),Vector3(.8,6.45,0),.085,IR,ferry)
	line(Vector3(-.2,5.87,0),Vector3(1.8,5.87,0),.069,IR,ferry)
	b(Vector3(.8,6.51,0),Vector3.ONE*.2,RD,ferry,Vector3.ZERO,2)
	for i in 12:
		line(Vector3(i*.83-4.58,1,1.9),Vector3(i*.83-4.58,1.66,1.9),.048,IR,ferry)
	line(Vector3(-4.58,1.66,1.9),Vector3(4.58,1.66,1.9),.06,IR,ferry)
	for i in 7: b(Vector3(i*1.35-4,.59,1.97),Vector3(.75,.16,.75),DK,ferry,Vector3(PI/2,0,0),1)
	for s in [-1,1]:
		for i in 14:
			var p=Vector3(s*(2.15+i*.79),0,-89.45)
			b(p+Vector3.UP*.56,Vector3(.102,1.12,.1),RU)
			for j in 2: line(p+Vector3.UP*(.61+j*.47),p+Vector3(s*.79,.61+j*.47,0),.067,IR)
		for j in 9:
			var p=Vector3(s*randf_range(2.2,3.72),.34,randf_range(-43,-24))
			var h=randf_range(.49,1.19)
			b(p+Vector3.UP*h*.5,Vector3(.86,h,.94),WD)
			for l in [-1,1]: b(p+Vector3(.32*l,h*.5,0),Vector3(.065,h+.04,.97),IR)
		for j in range(0,50,5):
			var a=Vector3(s*2.7,5.41,6-j)
			for i in 10:
				var p=a+Vector3(0,-sin(i*PI*.1)*.86,-.5*i)
				var q=a+Vector3(0,-sin((i+1)*PI*.1)*.86,-.5*(i+1))
				line(p,q,.064,DK)
		for i in 180:
			var p=Vector3(s*randf_range(3.96,5.07),0,randf_range(-88,-46))
			for j in 4:
				line(p,p+Vector3(randf_range(-.18,.18),randf_range(.095,.63),randf_range(-.15,.15)),.044,["806635","795533","4d4a2d"].pick_random(),null,3)
		for j in 45:
			var p=Vector3(s*randf_range(1.84,3.9),.365,randf_range(-12,3))
			b(p,Vector3(.28,.023,.34),[TN,WD,IR].pick_random(),null,Vector3(0,randf()*3,.05))
	for i in 9:
		var p=Vector3(3.07,.38,-10+i*.18)
		b(p+Vector3.UP*.44,Vector3(1.3,.081,.16),WD)
		if i%4==0:
			for s in [-1,1]: b(p+Vector3(s*.54,.22,0),Vector3(.09,.44,.11),IR)
	var w=ShaderMaterial.new()
	w.shader=Shader.new()
	w.shader.code="""shader_type spatial;
	varying vec3 world;
	void vertex(){ world=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz; }
	void fragment(){
		vec2 p=world.xz;
		float a=sin(p.x*3.1+p.y*14.3+TIME*2.0+sin(p.x*4.+p.y*9.));
		float b=sin(p.x*1.6+p.y*5.2+TIME*1.35+sin(p.x*.79+p.y*2.1));
		float c=sin(p.x*8.1+p.y*29.-TIME*3.7);
		float v=a*.48+b*.38+c*.14;
		NORMAL=normalize(mat3(VIEW_MATRIX)*vec3(.038*a,1.,v*.18));
		ALBEDO=vec3(.039,.077,.085)+vec3(.021,.017,.007)*v;
		METALLIC=.48;
		ROUGHNESS=.21+.08*v;
	}"""
	var water=b(Vector3(0,-1.52,-151),Vector3(300,.32,130),"283942",self)
	water.material_override=w

func vignette():
	var n=ColorRect.new()
	n.size=Vector2(1920,1080)
	ui.add_child(n)
	ui.move_child(n,0)
	var mat=ShaderMaterial.new()
	mat.shader=Shader.new()
	mat.shader.code="""shader_type canvas_item;
	void fragment(){
	vec2 d=UV-.5;
	float edges=smoothstep(.04,.55,dot(d,d));
	COLOR=vec4(.008,.015,.023,edges*.54);
	}"""
	n.material=mat


func im_capture(id):
	var im=get_viewport().get_texture().get_image()
	im.resize(768,432,Image.INTERPOLATE_LANCZOS)
	im.save_jpg(root_dir+id+".jpg",.92)
