extends Node3D
# Profiled edges for close-up geometry. The outer ring is rolled into the end caps.
var blanks={}
var cartridges=[]
var smoke_fx=[]
var shells_ui=[]
var reload_arm
var spent=false
var open=false
var mouse_sway=Vector2.ZERO

func bevel_mesh(d:Vector3,rad:float):
	var key=str(d)+"_"+str(rad)
	if blanks.has(key):return blanks[key]
	var out=SurfaceTool.new()
	out.begin(Mesh.PRIMITIVE_TRIANGLES)
	var arrays=[]
	for axis in 3:
		for sign_value in [-1,1]:
			var normal=Vector3.ZERO
			normal[axis]=sign_value
			var u=(axis+1)%3
			var v=(axis+2)%3
			var xs=[-d[u]*.5,-d[u]*.5+rad*.2929,-d[u]*.5+rad,d[u]*.5-rad,d[u]*.5-rad*.2929,d[u]*.5]
			var ys=[-d[v]*.5,-d[v]*.5+rad*.2929,-d[v]*.5+rad,d[v]*.5-rad,d[v]*.5-rad*.2929,d[v]*.5]
			var vertices=[]
			for y in range(6):
				for x in range(6):
					var pt=normal*d*.5
					pt[u]=xs[x]
					pt[v]=ys[y]
					var hi=d*.5-Vector3.ONE*rad
					var anchor=pt.clamp(-hi,hi)
					var n=(pt-anchor).normalized()
					vertices.append([anchor+n*rad,n,Vector2(xs[x]/d[u]+.5,ys[y]/d[v]+.5)])
			for j in 5:
				for i in 5:
					var f=j*6+i
					for idx in ([f,f+6,f+7,f,f+7,f+1] if sign_value>0 else [f,f+7,f+6,f,f+1,f+7]):
						var row=vertices[idx]
						out.set_normal(row[1])
						out.set_uv(row[2])
						out.add_vertex(row[0])
	out.index()
	out.generate_tangents()
	blanks[key]=out.commit()
	return blanks[key]

func softbox(art,k,p,d,rad,n,rot=Vector3.ZERO):
	var m=MeshInstance3D.new()
	m.mesh=bevel_mesh(d,rad)
	m.material_override=art.mat[k]
	n.add_child(m)
	m.position=p
	m.rotation=rot
	m.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return m

func fastener(art,where,n,r=.007,metal="trim"):
	var h=art.beam(metal,where,where+Vector3.BACK*r*.464,r*2.,n,"p")
	art.box("black",where+Vector3.BACK*r*.48,Vector3(r*1.35,r*.26,.00049),false,Vector3(0,0,randf_range(-1.6,1.6)),n)

func emboss(art,n,msg,p,yaw,size):
	var l=art.label(msg,p,size,yaw,"baafa0",false,n)
	l.outline_size=0
	l.modulate.a=.79
	l.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return l

func small_details(art,slide,root):
	softbox(art,"gun",Vector3(0,.01,.068),Vector3(.072,.067,.017),.006,slide)
	softbox(art,"gun2",Vector3(0,.016,.076),Vector3(.048,.032,.008),.003,slide)
	for i in 6:
		art.box("trim",Vector3(0,.029-i*.0046,.08),Vector3(.029,.001,.001),false,Vector3.ZERO,slide)
	for s in [-1,1]:
		fastener(art,Vector3(.025*s,-.013,.077),slide,.0046)
		softbox(art,"trim",Vector3(.04*s,.031,-.103),Vector3(.002,.003,.239),.00065,slide)
		softbox(art,"gun",Vector3(.044*s,-.033,-.011),Vector3(.012,.017,.087),.004,root)
		art.beam("trim",Vector3(.041*s,-.018,.034),Vector3(.044*s,-.018,.034),.014,root)
	art.box("black",Vector3(0,.064,-.117),Vector3(.045,.004,.046),false,Vector3.ZERO,slide)
	softbox(art,"trim",Vector3(-.004,.066,-.116),Vector3(.031,.004,.034),.0014,slide)
	emboss(art,slide,MetroText.t("07  /  Л","07  /  L"),Vector3(-.044,.009,-.15),-PI/2.,.000276)
	var stem=art.node(Vector3(0,-.074,.039),root)
	softbox(art,"gun2",Vector3(0,-.083,0),Vector3(.065,.204,.085),.007,stem)
	softbox(art,"trim",Vector3(0,-.182,0),Vector3(.072,.016,.093),.004,stem)
	return stem

func scatter_details(art,barrel,root):
	# A dark steel spine, hinge pin, two firing pins and checkered walnut.
	softbox(art,"gun2",Vector3(0,.034,.058),Vector3(.093,.069,.17),.019,root)
	softbox(art,"gun",Vector3(0,.064,.043),Vector3(.064,.017,.164),.006,root)
	softbox(art,"gold",Vector3(.003,.071,.036),Vector3(.022,.009,.124),.0037,root)
	softbox(art,"dark",Vector3(0,.082,.043),Vector3(.018,.012,.054),.004,root)
	for j in 5:
		art.box("trim",Vector3(0,.088,.028+j*.008),Vector3(.017,.0018,.003),false,Vector3.ZERO,root)
	for s in [-1,1]:
		var pt=Vector3(s*.033,.056,.046)
		art.beam("trim",pt,pt+Vector3.BACK*.003,.011,barrel)
		fastener(art,Vector3(.029*s,.031,.144),root,.006,"gold")
		art.beam("trim",Vector3(.055*s,.004,-.05),Vector3(.063*s,.004,-.05),.023,root)
		for j in 9:
			art.beam("walnut",Vector3(.051*s,.016,-.029+j*.012),Vector3(.051*s,-.023,-.01+j*.012),.002,root)
	for j in 2:
		var z=.019-.046*j
		art.beam("trim",Vector3(-.071,.0317,z),Vector3(-.071,.0328,z),.015,root)
		art.beam("dark",Vector3(-.071,.0327,z),Vector3(-.071,.0332,z),.006,root)

func auto_details(art,n):
	softbox(art,"gun2",Vector3(0,.037,.119),Vector3(.084,.088,.051),.015,n)
	softbox(art,"gun",Vector3(0,.036,.14),Vector3(.069,.067,.02),.007,n)
	softbox(art,"gun2",Vector3(0,.044,.154),Vector3(.04,.032,.011),.004,n)
	for s in [-1,1]:
		fastener(art,Vector3(.022*s,.016,.15),n,.0053)
		softbox(art,"gun",Vector3(.054*s,.022,.015),Vector3(.015,.083,.086),.006,n)
		for j in 3:
			art.beam("trim",Vector3(.059*s,.039,.037*j-.028),Vector3(.067*s,.039,.037*j-.028),.012,n)
	for j in 5:
		softbox(art,"trim",Vector3(0,.054-j*.005,.16),Vector3(.031,.0014,.002),.00049,n)
	art.beam("gun2",Vector3(-.048,.02,.031),Vector3(-.101,.027,.014),.018,n)
	art.beam("walnut",Vector3(-.097,.03,.021),Vector3(-.111,.03,.021),.039,n)
	art.beam("gold",Vector3(-.028,.105,-.084),Vector3(-.054,.105,-.084),.043,n)
	art.beam("trim",Vector3(-.054,.105,-.084),Vector3(-.061,.105,-.084),.021,n)
	emboss(art,n,MetroText.t("БК – 44","BK – 44"),Vector3(-.062,.019,.017),-PI/2.,.000265)
	var buckle=art.node(Vector3(-.063,.009,-.283),n)
	for s in [-1,1]:
		art.beam("gold",Vector3(0,.024*s,-.023),Vector3(0,.024*s,.023),.006,buckle)
		art.beam("gold",Vector3(0,-.024,.023*s),Vector3(0,.024,.023*s),.006,buckle)
	art.beam("gold",Vector3(0,0,-.019),Vector3(0,0,.027),.005,buckle)

func wristwatch(a,n):
	var root=a.node(Vector3(-.136,-.056,.221),n)
	root.rotation=Vector3(.51,.101,-.12)
	a.beam("rubber",Vector3(0,-.041,0),Vector3(0,.008,0),.111,root,"p")
	a.beam("iron",Vector3(0,.008,0),Vector3(0,.018,0),.103,root,"p")
	a.beam("black",Vector3(0,.018,0),Vector3(0,.02,0),.084,root,"p")
	for i in 12:
		var t=TAU*i/12.
		var v=Vector3(cos(t),0,sin(t))
		a.beam("on" if i%3==0 else "steel",v*.029+Vector3.UP*.021,v*.039+Vector3.UP*.021,.0029,root)
	a.beam("white",Vector3.UP*.023,Vector3(.021,.023,-.017),.0031,root)
	a.beam("signal",Vector3.UP*.024,Vector3(-.029,.024,-.008),.0021,root)
	a.beam("gold",Vector3(.049,.003,0),Vector3(.061,.003,0),.018,root)
	return root

func case_launch(a,index,origin,direction,rotation_base):
	var r=a.node(origin,a)
	r.rotation=rotation_base
	var len1=[.037,.067,.043][index]
	var d=[.013,.023,.013][index]
	a.beam("shell" if index==1 else "gold",Vector3.ZERO,Vector3.UP*len1,d,r,"c")
	a.beam("gold",Vector3(0,-.004,0),Vector3(0,.004,0),d*1.18,r,"c")
	a.beam("dark",Vector3(0,len1,0),Vector3(0,len1+.001,0),d*.84,r,"c")
	for c in r.get_children():c.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	cartridges.append([r,direction,0.,0,Vector3(randf_range(4.,15.),randf_range(5.,18.),randf_range(4.,12.))])

func simulate_cases(g,dt):
	for entry in cartridges:
		var r=entry[0]
		entry[2]+=dt
		if entry[3]>=3:continue
		entry[1].y-=dt*10.4
		var goal=r.position+entry[1]*dt
		var ray=g.query(r.position,goal)
		if not ray.is_empty():
			r.position=ray.position+ray.normal*.017
			if entry[3]==0:g.sound("brass",-19.,r.position,randf_range(.85,1.26))
			entry[1]=entry[1].bounce(ray.normal)*.38
			entry[3]+=1
		else:r.position=goal
		r.rotation+=entry[4]*dt/(entry[3]+1.)
		if entry[3]==3:r.rotation.z=PI*.5
	for i in range(cartridges.size()-1,-1,-1):
		if cartridges[i][2]>7.:
			cartridges[i][0].queue_free()
			cartridges.remove_at(i)

