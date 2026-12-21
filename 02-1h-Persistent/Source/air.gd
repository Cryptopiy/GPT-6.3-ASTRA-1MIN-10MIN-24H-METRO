extends Node3D
var g
var a
var indoor=[]
var outdoor=[]
var sources=[]
var effects=[]
var rain
var surface:ShaderMaterial
var impulses=PackedVector3Array()
var strike=0
var vapor
var dying
var smoke=preload("res://steam.gdshader")
var fields=preload("res://weather.gdshader")
var enabled=true
var can_see=true
var low_quality=false

func emit(mesh:Mesh,count:int,m:Material,bounds:AABB):
	var mm=MultiMesh.new()
	mm.transform_format=MultiMesh.TRANSFORM_3D
	mm.use_custom_data=true
	mm.mesh=mesh
	mm.instance_count=count
	var n=MultiMeshInstance3D.new()
	n.multimesh=mm
	n.material_override=m
	n.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.custom_aabb=bounds
	add_child(n)
	for i in count:
		mm.set_instance_custom_data(i,Color(a.rr(.0,1.),a.rr(.82,1.18),a.rr(.73,1.31),a.rr(0.,1.)))
	return n

func volume(p:Vector3,extent:Vector3,total:int,effect:int,tint:String,dim:Vector3):
	var m=ShaderMaterial.new()
	m.shader=fields
	m.set_shader_parameter("effect_type",effect)
	m.set_shader_parameter("tint",Color(tint))
	var n=emit(a.geo["r" if effect==1 or effect==0 else "b"],total,m,AABB(p-extent-Vector3.ONE*4.,extent*2.+Vector3.ONE*19.))
	for i in total:
		var b=Basis.IDENTITY
		if effect==1 or effect==0:
			b=Basis.from_euler(Vector3(a.rr(-2.,2.),a.rr(-2.,2.),a.rr(-2.,2.)))
		elif effect==2:
			b=Basis(Vector3.BACK,.126)
		var d=dim*a.rr(.47,1.29)
		var center=p+Vector3(a.rr(-1.,1.),a.rr(-1.,1.),a.rr(-1.,1.))*extent
		n.multimesh.set_instance_transform(i,Transform3D(b.scaled_local(d),center))
	return n

func steam(p:Vector3,flow:Vector3,size:float,alpha:float,rate:float,tint:String,count=14):
	var m=ShaderMaterial.new()
	m.shader=smoke
	m.set_shader_parameter("cloud",load("res://tex/mist.png"))
	m.set_shader_parameter("direction",flow)
	m.set_shader_parameter("width",size)
	m.set_shader_parameter("rate",rate)
	m.set_shader_parameter("tint",Color(tint))
	m.set_shader_parameter("opacity",alpha)
	var n=emit(a.geo["q"],count,m,AABB(p-Vector3.ONE*(size+2.),flow.abs()+Vector3.ONE*2.*(size+2.)))
	for i in count:
		var pos=p+Vector3(a.rr(-.058,.061),a.rr(-.058,.058),a.rr(-.061,.06))
		n.multimesh.set_instance_transform(i,Transform3D(Basis.IDENTITY,pos))
	return n

func init(game):
	g=game
	a=g.level
	a.rng.seed=70741
	var wet=ShaderMaterial.new()
	surface=wet
	for j in 6:impulses.append(Vector3(0.,0.,-50.))
	a.make_material("water_bead","b5d8e4",.093,.27,"",1.,.04,.35)
	wet.shader=load("res://drain.gdshader")
	wet.set_shader_parameter("noise_tex",load("res://tex/waves.png"))
	wet.set_shader_parameter("disturbances",impulses)
	var patch=PlaneMesh.new()
	patch.size=Vector2(3.64,23.08)
	var water=MeshInstance3D.new()
	water.mesh=patch
	water.material_override=wet
	add_child(water)
	water.position=Vector3(0,.026,6.43)
	water.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	indoor.append(water)
	for p in a.drip_source:
		indoor.append(volume(p,Vector3(.048,.038,.045),6,3,"c8e8f7",Vector3(.008,.137,.008)))
	indoor.append(volume(Vector3(0,2.1,1.),Vector3(4.,1.69,18.),683,0,"c4bb95",Vector3(.013,.015,.013)))
	indoor.append(volume(Vector3(15,1.97,-26.),Vector3(3.36,1.55,15.),476,0,"b9bdbe",Vector3(.012,.012,.012)))
	indoor.append(steam(Vector3(-3.76,1.36,4.14),Vector3(2.12,1.74,-.49),1.81,.32,.334,"bfc9c8",14))
	indoor.append(steam(Vector3(4.09,.49,-1.62),Vector3(-3.12,.52,-1.71),2.71,.19,.317,"9abfd0",12))
	indoor.append(steam(Vector3(12.1,3.54,-28.54),Vector3(.78,-2.62,-.52),1.67,.31,.423,"a4b7c8",13))
	indoor.append(steam(Vector3(18.14,.18,-36.33),Vector3(-2.01,.54,1.4),2.22,.24,.218,"9eb7bc",12))
	outdoor.append(volume(Vector3(12.1,6.14,-78.76),Vector3(10.49,.1,24.49),251,1,"bc7b31",Vector3(.099,.024,.183)))
	outdoor.append(volume(Vector3(12.1,6.24,-80.),Vector3(10.43,.11,24.4),149,1,"80522e",Vector3(.117,.027,.161)))
	rain=volume(Vector3(15,6.1,-74.7),Vector3(10.,.15,20.72),3366,2,"c0d2df",Vector3(.005,.144,.005))
	outdoor.append(rain)
	outdoor.append(steam(Vector3(8.884,7.61,-67.12),Vector3(3.41,1.513,.472),2.16,.39,.413,"a9b5b5",22))
	outdoor.append(steam(Vector3(9.017,10.474,-83.774),Vector3(3.94,1.21,.717),2.87,.41,.337,"b1b8b8",16))
	outdoor.append(steam(Vector3(21.3,6.35,-67.34),Vector3(1.33,2.05,.947),1.48,.41,.317,"4a5050",17))
	outdoor.append(steam(Vector3(23.,6.1,-89.14),Vector3(-4.64,.77,.24),3.08,.32,.207,"b3b0a5",16))
	var sm=a.mat["mist"].duplicate()
	sm.blend_mode=BaseMaterial3D.BLEND_MODE_MIX
	sm.albedo_color=Color(.741,.762,.791,.29)
	a.mat["smokepuff"]=sm

func puff(p:Vector3,blood:bool=false):
	if low_quality:return
	var n=a.piece("q","smokepuff",p,Vector3.ONE*.235,Basis.IDENTITY,self)
	if blood:
		var red=a.mat["smokepuff"].duplicate()
		red.albedo_color=Color(.384,.039,.037,.79)
		n.material_override=red
	effects.append([n,Vector3(a.rr(-.31,.29),a.rr(.31,.53),a.rr(-.26,.23)),.43,.35])

func roll(dt:float):
	var camera=g.player.position
	var outside=camera.z< -51.6
	if camera.z> -13. and abs(camera.x)<8.:surface.set_shader_parameter("age",g.age)
	if can_see!=outside:
		can_see=outside
		for n in outdoor:n.visible=outside
		for n in indoor:n.visible=not outside
	if rain:rain.visible=outside and not low_quality
	for i in range(effects.size()-1,-1,-1):
		var data=effects[i]
		var n=data[0]
		data[2]-=dt
		n.position+=data[1]*dt
		n.scale=Vector3.ONE*(.31+max(0.,.43-data[2])*1.75)
		n.transparency=clampf(1.-data[2]*2.33,0.,1.)
		if data[2]<=0:
			n.queue_free()
			effects.remove_at(i)


func disturb(p:Vector3,shot:bool):
	if absf(p.x)>1.796 or p.z< -5.04 or p.z>17.9 or p.y>.08:return false
	impulses[strike]=Vector3(p.x,p.z,g.age)
	strike=(strike+1)%6
	surface.set_shader_parameter("disturbances",impulses)
	if not low_quality:
		var root=a.node(Vector3(p.x,.056,p.z),self)
		for j in (10 if shot else 4):
			var speed=Vector3(a.rr(-.91,.91),a.rr(1.48,3.98) if shot else a.rr(.78,1.62),a.rr(-.88,.89))
			var d=a.orb("water_bead",Vector3.ZERO,Vector3(.022,.061,.022),Vector3.ZERO,root)
			g.effects.append([d,speed,.47 if shot else .25])
		g.pending.append([root,.5])
	return true

