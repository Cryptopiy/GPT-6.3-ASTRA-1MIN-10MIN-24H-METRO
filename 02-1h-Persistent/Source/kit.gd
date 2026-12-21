extends Node3D
# Common mesh kit. Static geometry is grouped by material, primitive and sector.
var mat := {}
var geo := {}
var groups := {}
var solid:StaticBody3D
var obstacles := []
var world_root:Node3D
var texts := []
var rng := RandomNumberGenerator.new()
var max_sector = 0

func make_material(key:String, tint:String, rough:float=.7, metal:float=0., tex:String="", tile:float=1., strength:float=.6, glow:float=0.):
	var m=StandardMaterial3D.new()
	m.albedo_color=Color(tint)
	m.metallic=metal
	m.roughness=rough
	if tex!="":
		m.albedo_texture=load("res://tex/"+tex+".png")
		m.normal_enabled=true
		m.normal_texture=load("res://tex/"+tex+"_n.png")
		m.normal_scale=strength
		m.roughness_texture=load("res://tex/"+tex+"_r.png")
		m.uv1_scale=Vector3.ONE/tile
		m.uv1_triplanar=true
		m.uv1_world_triplanar=true
		m.uv1_triplanar_sharpness=4.
		m.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	if glow>0:
		m.emission_enabled=true
		m.emission=Color(tint)
		m.emission_energy_multiplier=glow
	if tex=="cement" and key in ["cement","wall","ash","stone","sand"]:
		m.albedo_texture=load("res://tex/masonry.png")
		m.normal_scale=.41
	if tex=="grit" and key=="grit":
		m.albedo_texture=load("res://tex/asphalt.png")
		m.uv1_scale=Vector3.ONE/4.5
		m.normal_scale=.33
	if key in ["skin","sinew","ridge","leather","cloth","gun","gun2","trim","walnut","gold"]:
		m.uv1_world_triplanar=false
		m.uv1_scale=Vector3.ONE*.92
	mat[key]=m
	return m

func init():
	rng.seed=74311
	solid=StaticBody3D.new()
	add_child(solid)
	world_root=self
	geo["b"]=BoxMesh.new()
	var cy=CylinderMesh.new()
	cy.height=1.
	cy.radial_segments=12
	cy.rings=1
	geo["c"]=cy
	var pipe=cy.duplicate()
	pipe.radial_segments=24
	geo["p"]=pipe
	var tip=cy.duplicate()
	tip.top_radius=.012
	tip.radial_segments=8
	geo["t"]=tip
	var trunk=cy.duplicate()
	trunk.top_radius=.302
	trunk.radial_segments=7
	geo["branch"]=trunk
	var sphere=SphereMesh.new()
	sphere.radial_segments=14
	sphere.rings=8
	geo["s"]=sphere
	var rock=sphere.duplicate()
	rock.radial_segments=5
	rock.rings=3
	geo["r"]=rock
	var q=QuadMesh.new()
	geo["q"]=q
	make_material("cement","fff6f1",1.,0.,"cement",3.1)
	make_material("wall","c6ccd4",1.,0.,"cement",4.2,.92)
	make_material("ash","7c8189",1.,.04,"cement",2.4,.85)
	make_material("tile","acd3c6",1.,.02,"tile",2.4)
	make_material("stone","afa698",1.,0.,"cement",.85)
	make_material("grit","f2f4f6",1.,.09,"grit",3.7)
	make_material("mud","a9977f",1.,0.,"grit",1.7)
	make_material("iron","aaa8a1",1.,.57,"rust",1.55)
	make_material("rust","f7cead",1.,.38,"rust",1.26)
	make_material("steel","c5cdcf",.83,.77,"steel",.74)
	make_material("rails","e6e5d7",.52,.83,"steel",1.05)
	make_material("dark","40484d",1.,.48,"steel",.72)
	make_material("blue","447072",1.,.42,"rust",2.)
	make_material("red","c15133",1.,.21,"rust",1.2)
	make_material("yellow","ffca56",.92,.17,"rust",1.2)
	make_material("paint","fac65b",1.,.02,"cement",.61)
	make_material("white","f2eada",.95,.07,"cement",.93)
	make_material("wood","d7cec4",1.,0.,"wood",1.6)
	make_material("bark","74695f",1.,0.,"wood",1.85)
	make_material("rubber","1c2023",.96)
	make_material("black","0d1013",.83)
	make_material("dusk","3a494e",.21,.56)
	make_material("sand","b09672",1.,0.,"cement",1.64)
	make_material("gold","cd8431",.74,.61,"steel",.36)
	make_material("hot","ffac51",.28,.15,"",1.,1.,6.)
	make_material("lamp","b6eafa",.45,.2,"",1.,1.,6.)
	make_material("on","82ffad",.5,.1,"",1.,1.,3.1)
	make_material("off","ff3421",.4,.1,"",1.,1.,3.5)
	make_material("signal","ff900d",.45,.08,"",1.,1.,4.5)
	make_material("leather","543626",.87,.08,"skin",.135,.5)
	make_material("cloth","53513c",.92,.02,"cement",.165,.65)
	make_material("gun","606874",.8,.61,"steel",.184,.33)
	make_material("gun2","2d333b",.95,.46,"steel",.184,.39)
	make_material("trim","9ca0a6",.72,.72,"steel",.181,.27)
	make_material("walnut","bf8257",.91,.1,"wood",.35)
	make_material("shell","a92a1d",.64,.15)
	make_material("skin","536079",.96,.14,"skin",.89)
	make_material("sinew","967064",.94,.09,"skin",.52)
	make_material("ridge","343748",.87,.14,"skin",.41)
	make_material("bone","f9d79c",.94,.03,"skin",.6)
	make_material("flesh","b12d28",.68,.02,"skin",.36)
	make_material("blood","530e10",.32)
	make_material("brine","596266",.12,.54)
	make_material("birch","d6ccc0",.98,0.,"cement",1.77,.67).albedo_texture=load("res://tex/masonry.png")
	make_material("umber","94512b",.98,.0,"wood",.62,.26)
	make_material("honey","cc9136",.98,.0,"cement",.39,.24)
	make_material("tan","b9a375",.96,.0,"cement",.41,.2)
	make_material("seat","46433c",.96,.0,"skin",.54,.29)
	make_material("glass","58717d",.186,.562)
	make_material("enamel","eacda9",.81,.23,"rust",1.43,.5)
	make_material("sienna","963523",.83,.24,"rust",1.64,.47)
	var weeds=make_material("weeds","dab38b",.97)
	weeds.albedo_texture=load("res://tex/weeds.png")
	weeds.cull_mode=BaseMaterial3D.CULL_DISABLED
	weeds.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
	weeds.alpha_scissor_threshold=.43
	weeds.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	weeds.backlight_enabled=true
	weeds.backlight=Color("4b3822")
	geo["grass"]=QuadMesh.new()
	var coat=make_material("pane","608590",.26,.24)
	coat.albedo_color.a=.47
	coat.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
	coat.cull_mode=BaseMaterial3D.CULL_DISABLED
	for k in ["oil","gore","flare","mist"]:
		var m=make_material(k,{"oil":"222425","gore":"520e0c","flare":"ffaf5d","mist":"bed3de"}[k],.38)
		m.albedo_texture=load("res://tex/"+k+".png")
		m.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
		m.cull_mode=BaseMaterial3D.CULL_DISABLED
		if k=="flare" or k=="mist":
			m.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
			m.blend_mode=BaseMaterial3D.BLEND_MODE_ADD
			m.billboard_mode=BaseMaterial3D.BILLBOARD_ENABLED
			m.billboard_keep_scale=true
			m.albedo_color.a=.12 if k=="mist" else .45

func sector(z:float):
	if z> -35.:return 0
	if z> -59.:return 1
	if z> -89.:return 2
	return 3

func node(p:Vector3,parent:Node3D=null):
	var n=Node3D.new()
	(parent if parent!=null else self).add_child(n)
	n.position=p
	return n

func collider(p:Vector3,d:Vector3,basis_in:=Basis.IDENTITY,parent:Node3D=null):
	var b=BoxShape3D.new()
	b.size=d
	var n=CollisionShape3D.new()
	n.shape=b
	(parent if parent!=null else solid).add_child(n)
	n.transform=Transform3D(basis_in,p)
	if parent==null and p.y+d.y*.5>6.28 and p.y-d.y*.5<7.5 and p.z< -55:
		var ext=(basis_in.x.abs()*d.x+basis_in.z.abs()*d.z)*.5
		obstacles.append(Rect2(p.x-ext.x,p.z-ext.z,ext.x*2,ext.z*2))
	return n

func piece(kind:String,k:String,p:Vector3,d:Vector3,b:=Basis.IDENTITY,parent:Node3D=null):
	var tr=Transform3D(b.scaled_local(d),p)
	if parent!=null:
		var n=MeshInstance3D.new()
		n.mesh=geo[kind]
		n.material_override=mat[k]
		parent.add_child(n)
		n.transform=tr
		if kind=="q": n.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		return n
	var id=str(sector(p.z))+":"+kind+":"+k
	if not groups.has(id):groups[id]=[]
	groups[id].append(tr)
	return null

func flush():
	for id in groups:
		var a=id.split(":")
		var mm=MultiMesh.new()
		mm.transform_format=MultiMesh.TRANSFORM_3D
		mm.mesh=geo[a[1]]
		mm.instance_count=groups[id].size()
		for i in mm.instance_count: mm.set_instance_transform(i,groups[id][i])
		var n=MultiMeshInstance3D.new()
		n.multimesh=mm
		n.material_override=mat[a[2]]
		n.name="S"+a[0]+"_"+a[1]+"_"+a[2]
		if a[1]=="q": n.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(n)
	groups.clear()

func box(k:String,p:Vector3,d:Vector3,col:bool=false,rot:=Vector3.ZERO,parent:Node3D=null):
	var b=Basis.from_euler(rot)
	if col:collider(p,d,b)
	return piece("b",k,p,d,b,parent)

func orb(k:String,p:Vector3,d:Vector3,rot:=Vector3.ZERO,parent:Node3D=null):
	return piece("s",k,p,d,Basis.from_euler(rot),parent)

func along(delta:Vector3):
	var v=delta.normalized()
	if abs(v.y)>.99999:
		return Basis.IDENTITY if v.y>0 else Basis(Vector3.RIGHT,PI)
	return Basis(Quaternion(Vector3.UP,v))

func beam(k:String,p:Vector3,q:Vector3,d:float,parent:Node3D=null,kind:String="c",width:float=0.):
	return piece(kind,k,(p+q)*.5,Vector3(d,p.distance_to(q),d if width==0. else width),along(q-p),parent)

func cable(k:String,p:Vector3,q:Vector3,sag:float,d:float=.034,n:int=9):
	var a=p
	for i in range(1,n+1):
		var v=float(i)/n
		var b=p.lerp(q,v)+Vector3.DOWN*sag*4.*v*(1.-v)
		beam(k,a,b,d)
		a=b

func label(msg:String,p:Vector3,scale_in:float=.006,yaw:float=0.,ink:String="eee3c5",lit:bool=false,parent:Node3D=null):
	var l=Label3D.new()
	(parent if parent else self).add_child(l)
	l.text=msg
	l.position=p
	l.rotation.y=yaw
	l.font_size=64
	l.pixel_size=scale_in
	l.modulate=Color(ink)
	l.outline_size=0
	l.shaded=not lit
	l.double_sided=false
	texts.append(l)
	return l

func light(p:Vector3,tint:String,power:float,radius:float,shadow:bool=false,parent:Node3D=null):
	var l=OmniLight3D.new()
	(parent if parent else self).add_child(l)
	l.position=p
	l.light_color=Color(tint)
	l.light_energy=power
	l.omni_range=radius
	l.omni_attenuation=1.35
	l.shadow_enabled=shadow
	l.shadow_bias=.075
	l.light_volumetric_fog_energy=.8
	return l

func rr(a:float,b:float):
	return rng.randf_range(a,b)

