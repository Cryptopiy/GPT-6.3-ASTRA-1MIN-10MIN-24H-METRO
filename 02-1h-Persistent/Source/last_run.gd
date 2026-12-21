extends Node3D
# The last train. All motion is world-space. The player retains control throughout.
var g
var a
var coach
var rescue
var trailer
var lamp
var birds=[]
var droplet_data=[]
var spray=[]
var beams=[]
var splash_mesh
var sparks_mesh
var lamp_flare
var impact=Vector3(26.72,4.96,-150.)
var elapsed=-1.
var impact_time=-1.
var called=false
var broken=false
var crushed=false
var wave_t=0.
var cloud
var dark
var smoke
var bird_base
var sound_played=false
var flop=0.
var lifter:Node3D
var torch
var wagon_lights=[]
var buoy
var base=Vector3(20.64,24.51,-156.12)

func block(k,p,d,n,r=Vector3.ZERO):
	return a.box(k,p,d,false,r,n)
func tube(k,p,q,d,n,kind="c"):
	return a.beam(k,p,q,d,n,kind)
func ball(k,p,d,n,r=Vector3.ZERO):
	return a.orb(k,p,d,r,n)
func init(game):
	g=game
	a=g.level
	a.make_material("railcar","4d7475",.87,.29,"rust",2.4)
	a.make_material("railtrim","a89f89",.92,.17,"rust",1.24)
	a.make_material("shutter","8e3126",.78,.24,"rust",1.71)
	a.make_material("wake","e1e4dc",.5,.15)
	var m=a.mat["mist"].duplicate()
	m.albedo_color=Color("dfd6c6")
	m.albedo_color.a=.77
	m.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
	m.blend_mode=BaseMaterial3D.BLEND_MODE_MIX
	a.mat["plume"]=m
	wagon()
	boat()
	splash()
	horizon()
	gulls()
	a.flush()

func wagon():
	coach=a.node(base,self)
	coach.rotation=Vector3(.028,.046,-.108)
	block("dark",Vector3(3.21,.38,0),Vector3(14.86,.47,3.019),coach)
	block("railcar",Vector3(3.21,1.97,0),Vector3(14.88,2.88,3.072),coach)
	block("ash",Vector3(3.21,3.48,0),Vector3(14.99,.23,3.21),coach)
	block("railtrim",Vector3(3.21,3.66,0),Vector3(14.72,.24,2.721),coach)
	block("rust",Vector3(3.21,3.818,0),Vector3(14.46,.14,2.139),coach)
	for i in 8:
		var x=-3.27+i*1.847
		var m="dusk" if i%3 else "black"
		for s in [-1,1]:
			block("railtrim",Vector3(x,2.31,1.548*s),Vector3(1.59,1.328,.094),coach)
			block(m,Vector3(x,2.31,1.609*s),Vector3(1.44,1.162,.053),coach)
			block("dark",Vector3(x,2.59,1.647*s),Vector3(1.48,.06,.073),coach)
			if i in [1,6]:
				block("shutter",Vector3(x,1.37,1.619*s),Vector3(1.41,1.35,.105),coach)
				block("railtrim",Vector3(x,1.812,1.687*s),Vector3(.069,2.48,.073),coach)
		if i%2==0:
			block("iron",Vector3(x,4.02,0),Vector3(.818,.31,1.56),coach)
	for s in [-1,1]:
		block("yellow",Vector3(3.21,1.399,1.559*s),Vector3(14.83,.18,.065),coach)
		for j in 3:
			block("iron",Vector3(3.21,.784+j*.124,1.569*s),Vector3(14.83,.05,.064),coach)
		block("dark",Vector3(10.68,2.29,.733*s),Vector3(.09,1.34,1.236),coach)
		var glow=ball("off",Vector3(10.741,1.256,s*.944),Vector3(.154,.307,.307),coach)
		wagon_lights.append(glow)
	for x in [-2.4,-1.2,7.77,8.97]:
		tube("rubber",Vector3(x,.311,-1.45),Vector3(x,.311,1.45),.882,coach)
		tube("iron",Vector3(x,.311,1.4),Vector3(x,.311,1.489),.514,coach)
	for j in range(13):
		var pos=Vector3(a.rr(21.3,25.9),a.rr(22.7,24.5),a.rr(-158.,-154.))
		var e=a.piece("r","ash" if j%2 else "iron",pos,Vector3(a.rr(.28,1.54),a.rr(.23,.82),a.rr(.35,1.3)),Basis.from_euler(Vector3(0,a.rr(-2.2,2.2),0)),self)
		beams.append([e,pos,Vector3(a.rr(-1.,3.2),a.rr(-2.,1.4),a.rr(.4,3.2)),a.rr(.1,.84)])
	sparks_mesh=multi("hot",a.geo["t"],127)
	sparks_mesh.visible=false

func boat():
	rescue=a.node(Vector3(44.,4.96,-191.),self)
	rescue.rotation.y=-.419
	ball("shutter",Vector3(0,-.061,0),Vector3(3.62,2.16,8.62),rescue)
	block("dark",Vector3(0,.41,-.5),Vector3(3.21,.82,6.45),rescue)
	block("railtrim",Vector3(0,.904,-.74),Vector3(3.22,.19,5.75),rescue)
	block("railcar",Vector3(0,1.47,-.38),Vector3(2.42,1.357,3.59),rescue)
	block("dusk",Vector3(0,2.21,-.439),Vector3(2.37,1.12,3.406),rescue)
	block("white",Vector3(0,2.82,-.424),Vector3(2.71,.211,3.86),rescue)
	for s in [-1,1]:
		tube("railtrim",Vector3(1.48*s,1.29,-3.12),Vector3(1.45*s,1.29,1.98),.066,rescue)
		for j in range(5):
			tube("railtrim",Vector3(1.47*s,.796,-3.12+j*1.25),Vector3(1.47*s,1.29,-3.12+j*1.25),.069,rescue)
		for j in [-1,0,1]:
			block("railtrim",Vector3(1.194*s,2.19,-.4+1.661*j),Vector3(.116,1.19,.114),rescue)
			tube("rubber",Vector3(s*1.546,.689,j*1.31),Vector3(s*1.78,.689,j*1.31),.693,rescue)
		tube("dark",Vector3(s*1.38,.85,1.83),Vector3(s*.31,.81,4.08),.177,rescue)
		ball("hot",Vector3(s*.89,1.19,1.454),Vector3(.27,.29,.26),rescue)
		a.piece("q","flare",Vector3(s*.89,1.16,1.716),Vector3(2.61,2.61,1),Basis.IDENTITY,rescue)
	block("railtrim",Vector3(.0,2.19,1.262),Vector3(.092,1.21,.087),rescue)
	tube("dark",Vector3(0,2.94,-.63),Vector3(0,5.757,-.63),.071,rescue)
	tube("iron",Vector3(-.72,4.,-.63),Vector3(.72,4.,-.63),.061,rescue)
	ball("off",Vector3(.0,5.78,-.63),Vector3.ONE*.142,rescue)
	tube("dark",Vector3(.0,3.21,.689),Vector3(0,3.21,1.23),.58,rescue)
	ball("lamp",Vector3(.0,3.21,1.264),Vector3(.428,.428,.19),rescue)
	lamp_flare=a.piece("q","flare",Vector3(.0,3.21,1.43),Vector3(4.6,4.6,1),Basis.IDENTITY,rescue)
	torch=SpotLight3D.new()
	rescue.add_child(torch)
	torch.position=Vector3(0,3.24,1.44)
	torch.rotation=Vector3(-.217,PI,0.)
	torch.spot_range=23.
	torch.spot_angle=19.
	torch.light_energy=24.
	torch.light_volumetric_fog_energy=2.
	torch.light_color=Color("ffe2aa")
	rescue.visible=false

func multi(k,mesh,total):
	var mm=MultiMesh.new()
	mm.transform_format=MultiMesh.TRANSFORM_3D
	mm.mesh=mesh
	mm.instance_count=total
	var n=MultiMeshInstance3D.new()
	n.multimesh=mm
	n.material_override=a.mat[k]
	n.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(n)
	return n

func splash():
	splash_mesh=multi("wake",a.geo["r"],420)
	splash_mesh.visible=false
	for i in 420:
		var theta=a.rr(-PI,PI)
		var v=a.rr(1.47,11.02)
		var dir=Vector3(v*sin(theta),a.rr(5.96,17.1),v*cos(theta))
		droplet_data.append([Vector3(a.rr(-2.38,2.38),.05,a.rr(-1.9,1.9)),dir,a.rr(.046,.289),a.rr(.012,.524)])
	for j in 51:
		var p=a.piece("q","plume",impact,Vector3(1,1,1),Basis.IDENTITY,self)
		p.visible=false
		var radial=a.rr(-PI,PI)
		var speed=a.rr(2.,6.1)
		spray.append([p,Vector3(cos(radial)*speed,a.rr(5.4,11.74),sin(radial)*speed),a.rr(.0,.68),a.rr(4.2,10.6)])

func horizon():
	for i in 156:
		var p=Vector3(a.rr(-149.,180.),a.rr(-.5,2.4),a.rr(-226.,-206.))
		var height=a.rr(6.3,16.)
		a.piece("r","ash" if i%2 else "bark",p,Vector3(a.rr(17.,41.),height,a.rr(12.,29.)),Basis.from_euler(Vector3(0.,a.rr(-2.3,2.3),0.)))
		if i%3==0:
			var x=p.x
			var z=p.z-13.
			var y=a.rr(12.1,21.5)
			a.box("wall",Vector3(x,y*.5,z),Vector3(5.3,y,6.15))
			for j in 6:
				a.box("ash",Vector3(x,y-j*2.7,z),Vector3(6.06,.36,7.68))
				for s in [-1,1]:
					a.box("dark",Vector3(x+s*1.21,y-j*2.7-1.42,z+3.156),Vector3(.91,1.65,.18))
		if i%14==0:
			var m=a.rr(18.,31.)
			a.beam("ash",p,p+Vector3.UP*m,1.71)
			a.beam("iron",p+Vector3.UP*(m-3.),p+Vector3.UP*(m-.5),1.9)
	for i in 42:
		var x=a.rr(-85.,90.)
		var p=Vector3(x,4.23,a.rr(-134.,-117.))
		if abs(x-15.)<13.:continue
		a.piece("r","stone",p,Vector3(a.rr(3.2,10.4),a.rr(2.2,5.3),a.rr(3.,6.3)),Basis.from_euler(Vector3(a.rr(-.28,.24),a.rr(-2.,2.),a.rr(-.54,.56))))
	for i in range(-4,5):
		for j in range(7):
			a.box("iron",Vector3(12.+i*37.6,8.67+j*.21,-154.622),Vector3(1.2,.063,.17))
		for s in [-1,1]:
			var x=12.+i*37.6+s*2.26
			a.beam("iron",Vector3(x,5.,-154.66),Vector3(x,18.,-154.66),.227)
	for x in [-12.,41.8,58.4]:
		var y=4.86
		var z=a.rr(-145.,-128.)
		a.beam("iron",Vector3(x,3.88,z),Vector3(x+.68,11.58,z),.204)
		a.beam("dark",Vector3(x-.49,10.93,z),Vector3(x+1.89,10.93,z),.114)
		a.cable("rubber",Vector3(x-.49,10.93,z),Vector3(x-9.,3.2,z-3.),1.8,.079)
	# a few fragments of a second, ruined dock
	for i in range(22):
		var x=7.+a.rr(-1.48,1.48)
		var z=-104.-i*.76
		a.beam("bark",Vector3(x,3.4,z),Vector3(x+a.rr(-.31,.38),a.rr(5.44,7.68),z),a.rr(.19,.38))
		if i%2==0:
			a.box("wood",Vector3(x,5.16,z),Vector3(1.7,.18,2.68),false,Vector3(a.rr(-.51,.64),a.rr(-.22,.17),a.rr(-.26,.28)))

func gulls():
	var bird_mesh=a.geo["r"]
	bird_base=multi("rubber",bird_mesh,54*5)
	for i in range(54):
		var c=Vector3(a.rr(-4.,11.25),a.rr(25.6,26.64),a.rr(-157.,-151.))
		birds.append([c,a.rr(.01,2.9),Vector3(a.rr(6.4,11.64),a.rr(1.4,4.58),a.rr(-.38,4.91)),a.rr(.51,.91),a.rr(.5,1.5)])
	bird_base.visible=false

func update_flock(t):
	var mm=bird_base.multimesh
	bird_base.visible=true
	for i in birds.size():
		var b=birds[i]
		var f=max(0.,t-b[1])
		var p=b[0]+b[2]*f+Vector3(0,1.36*sin(f*2.51+b[4])+2.2*sqrt(f),0.)
		var angle=sin(f*9.67*b[4])*.66
		var dim=b[3]
		mm.set_instance_transform(i*5,Transform3D(Basis.IDENTITY.scaled_local(Vector3(.598,.17,.22)*dim),p))
		for j in 2:
			var s=j*2-1
			var pivot=p+Vector3(0,.15,s*.38)*dim
			var end=pivot+Vector3(-.19,.46*angle,.55*s)*dim
			pivot.y+=.36*dim*angle
			mm.set_instance_transform(i*5+j*2+1,Transform3D(a.along(pivot-p).scaled_local(Vector3(.36,.7,.109)*dim),(pivot+p)*.5))
			mm.set_instance_transform(i*5+j*2+2,Transform3D(a.along(end-pivot).scaled_local(Vector3(.239,.64,.081)*dim),(end+pivot)*.5))

func do_sparks(t):
	sparks_mesh.visible=true
	for i in 127:
		var q=droplet_data[i]
		var f=max(0.,t-q[3]*1.45)
		var p=base+q[0]+Vector3(1.9,-1.12,0)+Vector3(q[1].x*.62,q[1].y*.17,q[1].z*.56)*f+Vector3.DOWN*f*f*6.8
		var d=Vector3(.036,.246,.036)*max(.001,1.-f*.59)
		sparks_mesh.multimesh.set_instance_transform(i,Transform3D(Basis(Vector3.BACK,sin(i*3.1)*.52).scaled_local(d),p))

func do_splash(t):
	splash_mesh.visible=t<4.2
	for i in 420:
		var q=droplet_data[i]
		var f=max(0.,t-q[3])
		var p=impact+q[0]+q[1]*f+Vector3.DOWN*f*f*5.8
		var d=Vector3.ONE*q[2]*max(.01,1.-f*.33)
		d.y*=1.83
		splash_mesh.multimesh.set_instance_transform(i,Transform3D(a.along(q[1]+Vector3.DOWN*11.6*f).scaled_local(d),p))
	for s in spray:
		var f=max(.0,t-s[2])
		var pos=impact+s[1]*f+Vector3.DOWN*4.08*f*f
		s[0].visible=f>0 and f<3.96 and pos.y>2.
		s[0].position=pos
		s[0].scale=Vector3(1.,1.41,1.)*s[3]*(.1+.92*smoothstep(.04,.51,f))
	a.mat["plume"].albedo_color.a=.82*(1.-smoothstep(1.03,3.25,t))

func run(dt):
	if g.stage<7:return
	var target=Vector3(24.,17.9,-155.)
	var visible_fraction=(-g.cam.global_basis.z).dot((target-g.cam.global_position).normalized())
	if elapsed<0:
		if visible_fraction>.89 or g.stage_clock>5.3:
			elapsed=0.
			g.sound("tear",-4.)
			rescue.visible=true
		else:
			g.hud.note=MetroText.t("Взгляните на мост","Look at the bridge")
			return
	elapsed+=dt
	var t=elapsed
	if t<2.66:
		do_sparks(t)
		for i in wagon_lights:
			i.visible=sin(t*27.)>.2
	else:sparks_mesh.visible=false
	update_flock(t)
	var d=max(0.,t-1.21)
	var arc=smoothstep(.41,2.62,t)
	coach.rotation.z=-.108-arc*1.31-.16*max(.0,t-2.41)
	coach.rotation.x=.021+.41*arc
	coach.rotation.y=.041+.147*arc
	coach.position=base+Vector3(2.94*d,-4.75*d*d,2.81*d)
	if not broken and t>.91:
		broken=true
		g.roll=.041
		g.recoil=.035
	for b in beams:
		var f=max(0.,t-b[3])
		b[0].position=b[1]+b[2]*f+Vector3.DOWN*5.1*f*f
		b[0].rotation=Vector3(f*1.61,f*.91,f*2.53)
		b[0].visible=f<2.62
	if not crushed and t>=2.59:
		impact_time=t
		crushed=true
		g.sound("crash",-1.)
		g.roll=.067
		g.recoil=.061
	if crushed:
		var f=t-impact_time
		if f<4.27:do_splash(f)
		if f>1.17:coach.visible=false
		a.water_node.material_override.set_shader_parameter("shock",f)
	var travel=smoothstep(.91,12.41,t)
	rescue.position=Vector3(53.,4.96,-178.).lerp(Vector3(19.8,4.96,-119.27),travel)
	rescue.position.y+=sin(t*2.72)*.103
	rescue.rotation.z=.048*sin(t*2.3)
	rescue.rotation.y=-.48-.37*smoothstep(8.,13.,t)
	torch.rotation.y=PI+sin(t*.72)*.63
	if t>6.36 and not called:
		called=true
		g.say("end",MetroText.t("Вижу огонь, седьмой. Иду к тебе. Держись.","I see the light, Seven. Coming to get you. Hold on."),4.46)
	if t>13.12:g.change_state("won")

