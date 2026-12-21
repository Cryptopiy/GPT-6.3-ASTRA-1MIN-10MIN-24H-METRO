extends "res://kit.gd"

func clump(p:Vector3,w:float,h:float,heading:float):
	piece("grass","weeds",p+Vector3.UP*(h*.421),Vector3(w,h,1.),Basis(Vector3.UP,heading))

func brush(p:Vector3,r:float,count:int):
	for i in count:
		var s=rr(.36,1.31)
		clump(p+Vector3(rr(-r,r),-.018,rr(-r,r)),s*rr(1.47,2.1),s,rr(0,PI))

func ring(k:String,p:Vector3,normal:Vector3,rad:float,width:float,n:int=14):
	var b=along(normal)
	var last=p+b*Vector3(rad,0,0)
	for j in range(1,n+1):
		var theta=TAU*float(j)/n
		var point=p+b*Vector3(rad*cos(theta),0,rad*sin(theta))
		beam(k,last,point,width)
		last=point

func bent_shell(k:String,p:Vector3,b:Basis,sections:Array):
	# Ring loft with folded bevels around shoulders, flanks and lower sills.
	var mesh=SurfaceTool.new()
	mesh.begin(Mesh.PRIMITIVE_TRIANGLES)
	var prev=[]
	for row in sections:
		var z=row[0]
		var y=row[1]
		var w=row[2]
		var bot=row[3]
		var c=row[4] if row.size()>4 else 0.
		var profile=[Vector3(-.84*w,y+c,z),Vector3(.84*w,y,z),Vector3(w,y-.096,z),Vector3(w,bot+.12,z),Vector3(.91*w,bot,z),Vector3(-.92*w,bot,z),Vector3(-w,bot+.107,z),Vector3(-w,y+c-.096,z)]
		if prev.size()>0:
			for j in profile.size():
				var j2=(j+1)%profile.size()
				for pt in [prev[j],prev[j2],profile[j2],prev[j],profile[j2],profile[j]]:
					mesh.set_uv(Vector2(pt.x+pt.z,pt.y))
					mesh.add_vertex(pt)
		prev=profile
	mesh.generate_normals()
	mesh.generate_tangents()
	var m=MeshInstance3D.new()
	m.mesh=mesh.commit()
	m.material_override=mat[k]
	add_child(m)
	m.transform=Transform3D(b,p)
	return m

func automobile(p:Vector3,yaw:float,k:String,idx:int):
	var b=Basis(Vector3.UP,yaw)
	var crashed=idx%3==0
	var old=idx%2!=1
	var lean=rr(-.089,.079)
	p.y-=.07
	if k=="red":k="sienna"
	if k=="white":k="enamel"
	b=b*Basis(Vector3.BACK,lean)
	collider(p+Vector3.UP*.74,Vector3(1.947,1.52,4.244),Basis(Vector3.UP,yaw))
	var style=1. if old else .81
	var scale_y=rr(.95,1.09)
	var roof_h=1.69*scale_y
	var tail=rr(.97,1.16)
	var bend=rr(.08,.26) if crashed else 0.
	var contours=[[-2.15,.84,.83,.44,bend],[-2.04,.91,.951,.34,bend*.9],[-1.53,.967,.988,.32,bend*.4],[-1.06,1.029,.997,.34,bend*.16],[-.49,1.049,.996,.323],[.21,1.055,.988,.319],[1.23,1.094,.98,.354],[1.75,1.051,.961,.348],[2.04,.979,.913,.42],[2.12,.933,.837,.47]]
	bent_shell(k,p,b,contours)
	var roof_start=-.744*style
	var roof_end=tail if not old else 1.36
	var back=1.584 if not old else 1.849
	var roof_shape=[[roof_start-.093,roof_h-.049,.772,roof_h-.128],[roof_start,roof_h,.814,roof_h-.116],[.14,roof_h+.038,.83,roof_h-.112,lean*.71],[roof_end-.23,roof_h,.837,roof_h-.094],[roof_end,roof_h-.047,.786,roof_h-.133]]
	bent_shell(k,p,b,roof_shape)
	piece("b","dark",p+b*Vector3(0,.84,.0),Vector3(1.658,.36,2.489),b)
	piece("b","seat",p+b*Vector3(0,1.09,.927),Vector3(1.512,.343,.383),b*Basis(Vector3.RIGHT,.16))
	for s in [-1,1]:
		var shoulder=p+b*Vector3(.974*s,1.021,0)
		var lower=p+b*Vector3(.948*s,.366,0)
		var front_top=p+b*Vector3(.775*s,roof_h-.051,roof_start)
		var back_top=p+b*Vector3(.778*s,roof_h-.058,roof_end)
		beam(k,front_top,shoulder+b*Vector3(0,-.01,-1.267),.093,null,"b")
		beam("iron",front_top+b*Vector3(0,-.057,0),shoulder+b*Vector3(0,-.059,-1.199),.037)
		beam(k,back_top,shoulder+b*Vector3(0,0,back),.168,null,"b")
		beam(k,shoulder+b*Vector3(0,0,.316),p+b*Vector3(.797*s,roof_h-.065,.265),.089,null,"b")
		beam("iron",front_top,back_top,.045)
		beam("steel",shoulder+b*Vector3(0,0,-1.271),shoulder+b*Vector3(0,.015,back),.035)
		beam("dark",lower+b*Vector3(.023*s,.036,-1.048),lower+b*Vector3(.023*s,.036,1.15),.056)
		if idx%3==1:
			piece("b","pane",p+b*Vector3(.876*s,1.324,.737),Vector3(.027,.555,.79),b*Basis(Vector3.BACK,.29*s))
		for z in [-.54,.56]:
			var seat_offset=Vector3(s*.416,1.134,z*.362)
			if z<0:
				piece("b","seat",p+b*seat_offset,Vector3(.544,.573,.195),b*Basis(Vector3.RIGHT,.166))
				piece("s","seat",p+b*(seat_offset+Vector3(0,.304,.071)),Vector3(.338,.176,.183),b)
			piece("b","dark",p+b*Vector3(.996*s,.906,z+.193),Vector3(.035,.047,.19),b)
			piece("b","steel",p+b*Vector3(1.014*s,.916,z+.193),Vector3(.024,.024,.166),b)
		for z in [-.88,.141,1.132]:
			beam("dark",p+b*Vector3(.998*s,.416,z),p+b*Vector3(1.004*s,1.026,z+rr(-.026,.028)),.019)
		if idx%4!=3:
			beam("iron",shoulder+b*Vector3(0,0,-.897),shoulder+b*Vector3(.19*s,.136,-.864),.062)
			piece("b","dark",shoulder+b*Vector3(.183*s,.145,-.844),Vector3(.203,.124,.069),b*Basis(Vector3.UP,.27*s))
		for j in [-1,1]:
			var z=1.318*j
			var wheel=p+b*Vector3(.975*s,.396,z)
			var axle=b*Vector3(s,0,0)
			if idx%3==2 and j<0:axle.y=.14
			beam("rubber",wheel-axle*.122,wheel+axle*.152,.817,null,"p")
			beam("iron",wheel+axle*.148,wheel+axle*.174,.498,null,"p")
			beam("dark",wheel+axle*.17,wheel+axle*.19,.366,null,"p")
			beam("iron",wheel+axle*.188,wheel+axle*.204,.178)
			ring("rubber",wheel+axle*.126,axle,.339,.099,18)
			for i in 7:
				var ang=TAU*i/7.
				var kpt=wheel+b*Vector3(.188*s,.177*sin(ang),.177*cos(ang))
				beam("rubber",kpt,kpt+axle*.012,.065)
			var last=wheel+b*Vector3(.04*s,0.,-.424)
			for i in range(1,11):
				var t=PI*i*.1
				var now=wheel+b*Vector3(.04*s,.425*sin(t),-.424*cos(t))
				beam(k,last,now,.057)
				last=now
	# Split hood, dented lid and headlamps.
	piece("b",k,p+b*Vector3(0,.691,-2.116),Vector3(1.701,.49,.084),b)
	piece("b",k,p+b*Vector3(0,.697,2.087),Vector3(1.704,.449,.101),b)
	piece("b","dark",p+b*Vector3(0,.773,-2.178),Vector3(1.069,.21,.057),b)
	piece("b","dark",p+b*Vector3(0,.715,2.157),Vector3(1.668,.211,.039),b)
	for i in 6:
		piece("b","steel" if i%2 else "iron",p+b*Vector3(0,.679+i*.039,-2.211),Vector3(1.036,.013,.022),b)
	for s in [-1,1]:
		var lamp=p+b*Vector3(.723*s,.786,-2.161)
		beam("iron",lamp,lamp+b*Vector3(0,0,-.1),.291,null,"p")
		beam("glass" if old else "steel",lamp+b*Vector3(0,0,-.1),lamp+b*Vector3(0,0,-.119),.233,null,"p")
		piece("b","shell",p+b*Vector3(s*.647,.752,2.201),Vector3(.355,.168,.064),b)
		piece("b","gold",p+b*Vector3(s*.823,.75,2.217),Vector3(.087,.156,.064),b)
		piece("b","dark",p+b*Vector3(0,.453,2.122*s),Vector3(1.87,.161,.183),b*Basis(Vector3.BACK,rr(-.06,.06)))
		piece("b","iron",p+b*Vector3(0,.446,2.203*s),Vector3(1.819,.066,.094),b)
	var rear=p+b*Vector3(0,.697,2.194)
	piece("b","white",rear,Vector3(.658,.14,.037),b)
	var plate=label([MetroText.t("А 07 СК","A 07 SK"),MetroText.t("К 312 ОК","K 312 OK"),MetroText.t("М 197 ЕВ","M 197 EV"),MetroText.t("Т 14 НС","T 14 NS")][idx%4],rear+b*Vector3(0,0,.024),.0014,yaw,"201f1d")
	plate.rotation.z=lean
	var ws_top=p+b*Vector3(0,roof_h-.058,roof_start)
	var ws_bottom=p+b*Vector3(0,1.0,-1.262)
	var cs=(ws_bottom+ws_top)*.5
	if idx%3!=0:
		piece("b","pane",cs,Vector3(1.606,ws_bottom.distance_to(ws_top),.011),b*Basis(Vector3.RIGHT,atan2(-1.262-roof_start,1.0-roof_h+.058)+PI))
		for j in 8:
			var dotp=cs+b*Vector3(.23,0,0)
			var dv=Vector3(rr(-.33,.33),rr(-.26,.26),0)
			dv.z=dv.y*.84
			beam("steel",dotp,dotp+b*dv,.005)
	for i in 2:
		var nrm=b*Vector3(0,.14,-1.)
		var st=p+b*Vector3(-.31+i*.674,1.087,-1.204)
		beam("rubber",st,st+b*Vector3(-.493,.071,.052),.017)
	if crashed:
		piece("b",k,p+b*Vector3(0,1.312,-1.485),Vector3(1.642,.101,1.13),b*Basis(Vector3.RIGHT,.777)*Basis(Vector3.BACK,lean))
		piece("b","dark",p+b*Vector3(.0,.981,-1.76),Vector3(1.47,.139,.551),b)
		for i in range(8):
			var x=rr(-.61,.62)
			beam("iron",p+b*Vector3(x,1.056,-1.751),p+b*Vector3(x,1.153,-1.911),.087)
	var steering=p+b*Vector3(-.417,1.226,-.794)
	ring("rubber",steering,b*Vector3(0,.36,1.),.199,.035)
	beam("dark",steering,steering+b*Vector3(0,-.219,-.29),.076)
	brush(p+Vector3.UP*.07,2.14,14)
	for i in 25:
		var q=p+Vector3(rr(-2.01,2.01),.071,rr(-2.52,2.52))
		piece("r","glass" if i%3 else "rubber",q,Vector3(rr(.03,.134),rr(.015,.039),rr(.046,.195)),Basis(Vector3.UP,rr(-2.,2.)))


func twig(p:Vector3,v:Vector3,d:float,depth:int,k:String,leaves:float):
	var q=p+v
	beam(k,p,q,d,null,"branch")
	if depth==0:
		if rng.randf()<leaves:
			var leaf_count=rng.randi_range(3,10)
			for i in leaf_count:
				var tip=p.lerp(q,rng.randf())+Vector3(rr(-.14,.14),rr(-.121,.16),rr(-.14,.14))
				var r=rr(.053,.184)
				piece("r",["umber","honey","tan"][i%3],tip,Vector3(r,r*.25,1.53*r),Basis.from_euler(Vector3(rr(-1.5,1.5),rr(-3,3),rr(-1.,1.))))
		return
	var count=3 if depth>2 else 2
	for i in count:
		var theta=rr(-PI,PI)
		var offset=Vector3(cos(theta),rr(-.48,1.12),sin(theta))
		var delta=(v.normalized()*(1.12 if i==0 else .63)+offset).normalized()
		var length=v.length()*rr(.49,.84)
		var start=p.lerp(q,rr(.64,.99)) if i>0 else q
		twig(start,delta*length,d*rr(.48,.75),depth-1,"bark" if depth<3 else k,leaves)

func birch(p:Vector3,height:float):
	var pale=rng.randf()>.42
	var k="birch" if pale else "bark"
	var leaves=rr(.09,.86)
	var lean=Vector3(rr(-.26,.26),1.,rr(-.26,.26))
	var step=1.27*height
	var st=p
	var r=.482*height
	collider(p+Vector3.UP*1.561,Vector3(.533,3.126,.537))
	for i in 6:
		var dir=lean+Vector3(rr(-.22,.22),0.,rr(-.22,.22))
		var q=st+dir*step
		var diam=r*(1.-i*.119)
		beam(k,st,q,diam,null,"branch")
		if pale:
			for j in 9:
				var frac=rr(.031,.93)
				var h=st.lerp(q,frac)
				var offset=Vector3(rr(-.024,.027),0,rr(-.03,.026))
				var sc=diam*(1.-frac*.386)
				beam("bark",h+offset,h+offset+dir*rr(.009,.058),sc)
		if i>=1:
			var n=rng.randi_range(1,3)
			for j in n:
				var ang=rr(-PI,PI)
				var length=rr(1.18,2.964)*height
				var offset=Vector3(cos(ang),rr(.41,2.256),sin(ang)).normalized()
				twig(st.lerp(q,rr(.13,1.)),offset*length,diam*rr(.24,.56),4,k,leaves)
		st=q
	twig(st,lean*1.86*height,.099,4,k,leaves)
	for j in 6:
		var theta=j*PI/3.+rr(-.28,.28)
		var root=p+Vector3(cos(theta)*rr(.28,.92),-.038,sin(theta)*rr(.28,.92))
		beam(k,p+Vector3.UP*.326,root,.179,null,"branch")
	brush(p,1.21,17)

func bench(p:Vector3,yaw:float):
	var b=Basis(Vector3.UP,yaw)
	for i in 4:
		piece("b","wood",p+b*Vector3(0,.525,.225-.151*i),Vector3(2.46,.052,.129),b)
	for i in 3:
		piece("b","wood",p+b*Vector3(.0,.705+.139*i,-.277-.024*i),Vector3(2.46,.12,.038),b*Basis(Vector3.RIGHT,-.21))
	for s in [-1,1]:
		var a=p+b*Vector3(.929*s,0,0.)
		beam("iron",a+b*Vector3(0,0,.209),a+b*Vector3(0,.491,.149),.081)
		beam("iron",a+b*Vector3(0,0,-.229),a+b*Vector3(0,1.063,-.385),.073)
		beam("iron",a+b*Vector3(0,.462,-.293),a+b*Vector3(0,.462,.29),.076)
		beam("iron",a+b*Vector3(0,.481,.21),a+b*Vector3(0,.687,.211),.053)
		beam("iron",a+b*Vector3(0,.688,.211),a+b*Vector3(0,.688,-.321),.051)
	collider(p+Vector3.UP*.49,Vector3(2.43,.97,.649),b)
	brush(p,1.12,8)

func courtyard_detail():
	for side in [-1,1]:
		for i in 44:
			var pos=Vector3(15+side*rr(6.7,10.83),6.,rr(-102.,-56.))
			brush(pos,1.43,7)
		for j in range(13):
			var z=-56.62-j*3.47
			var x=15.+side*9.83
			piece("b","ash",Vector3(x,6.055,z),Vector3(1.731,.101,3.417),Basis(Vector3.UP,rr(-.019,.016)))
		for j in 9:
			var z=-58.1-j*5.01
			var x=15.+side*11.42
			if j%3==0:
				var sx=1 if side<0 else -1
				box("wall",Vector3(x,6.1,z),Vector3(2.326,.28,2.31))
				box("blue",Vector3(x+sx*.19,7.27,z),Vector3(.241,2.54,1.884))
				box("ash",Vector3(x+sx*.43,8.73,z),Vector3(2.672,.168,3.11),false,Vector3(0,0,rr(-.16,.09)))
				for s in [-1,1]:
					beam("rust",Vector3(x+sx*1.4,6.16,z+.95*s),Vector3(x+sx*1.43,8.66,z+1.123*s),.113)
					beam("iron",Vector3(x+sx*.34,7.7,z+.19*s),Vector3(x+sx*.34,7.1,z+.19*s),.079)
				label(MetroText.t("ПОДЪЕЗД  ","ENTRY  ")+str(j+1),Vector3(x+sx*.387,8.21,z),.0025,sx*PI/2.,"e2cd9e")
			else:
				var w=rr(8.,13.4)
				beam("iron",Vector3(x,6.22,z),Vector3(x,6.22+w,z),.21)
				for s in range(5):beam("rust",Vector3(x,6.81+s*2.08,z),Vector3(x,6.99+s*2.08,z),.272)
	for j in 18:
		var p=Vector3(16.+rr(-6.,6.),6.01,rr(-101.,-59.))
		brush(p,rr(.22,1.),rng.randi_range(4,9))
	for z in [-66.7,-83.3]:
		for x in [9.,11.5,16.,19.5,22.,25.5]:
			beam("iron",Vector3(x,10.377,z-.3),Vector3(x+.14,10.377,z-.3),.87)
			for i in 8:
				var off=Vector3(0,.385*sin(i*.7854),.385*cos(i*.7854))
				beam("dark",Vector3(x-.04,10.377,z-.3)+off,Vector3(x+.17,10.377,z-.3)+off,.057)
	for z in [-58.2,-74.7,-93.3]:
		var x=23.23 if z!=-74.7 else 9.91
		var s=1 if x<16. else -1
		var top=Vector3(x+.67*s,12.41,z)
		beam("iron",Vector3(x,6.,z),top,.176)
		beam("dark",Vector3(x,6.,z),Vector3(x+.109*s,7.12,z),.31)
		beam("iron",top,top+Vector3(s*1.68,.613,.016),.109)
		box("dark",top+Vector3(s*1.93,.587,0),Vector3(.93,.186,.388),false,Vector3(.03,0,.143*s))
		box("steel",top+Vector3(s*1.93,.486,0),Vector3(.867,.082,.338),false,Vector3(.03,0,.143*s))
		cable("rubber",top,top+Vector3(.24, -4.7,1.88),.51,.037)
		brush(Vector3(x,6.,z),.39,7)
	for z in [-64.91,-85.5,-95.12]:
		bench(Vector3(21.3,6.02,z),-1.6+rr(-.18,.18))
	for z in [-64.8,-73.3,-86.6,-95.7]:
		for i in 9:
			var x=21.14+rr(-.47,.47)
			var p=Vector3(x,5.931,z+i*.79)
			ring("rubber",p,Vector3(1.,rr(-.18,.18),0),rr(.311,.43),.158,13)
	# A bent fence and rusted utility boxes.
	for j in range(10):
		var z=-57.03-j*4.68
		var x=6.7
		var pt=Vector3(x,6.,z)
		beam("iron",pt,pt+Vector3(rr(-.261,.24),2.511,0),.128)
		for i in range(7):
			var y=.32+i*.331
			beam("dark",pt+Vector3(0,y,0),pt+Vector3(0,y,-4.68),.022)
		for k in range(16):
			beam("iron",pt+Vector3(0,.214,-k*.303),pt+Vector3(0,2.32,-k*.303),.021)

