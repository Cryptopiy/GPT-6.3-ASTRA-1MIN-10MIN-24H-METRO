extends "res://underground.gd"
var gate:StaticBody3D
var switch_handle:Node3D
var switch_red:MeshInstance3D
var switch_green:MeshInstance3D
var rail_lights=[]
var switch_point=Vector3(16.68,1.36,-16.46)
var end_point=Vector3(13.46,7.13,-111.55)
var water_node:MeshInstance3D
var lighthouse:Node3D
var beacon
var flocks=[]
var pickups=[]
var dead_lamp
var gate_lamp
var drizzle
var router
var amber
var rr_count=0

func build():
	init()
	station()
	rng.seed=860617
	maintenance()
	relay_hall()
	rng.seed=194567
	outside()
	river()
	flush()

func arch(x:float,z:float,r:float,h:float,span:float,trim:bool):
	var n=20
	for a in n:
		if a<2 and not trim:
			# Leave the maintenance door cut through the barrel vault.
			for ends in [[-24.5,-15.58],[-11.47,20.5]]:
				var ta=(a+.5)*PI/n
				var pa=Vector3(x+cos(ta)*(r+.11),h+sin(ta)*(r+.11),(ends[0]+ends[1])*.5)
				var ds=Vector3(.32,2.*(r+.35)*tan(PI/(2.*n)),ends[1]-ends[0])
				box("wall",pa,ds,false,Vector3(0,0,ta))
			continue
		if trim and z==-12 and a<2:continue
		var t=(a+.5)*PI/n
		var point=Vector3(x+cos(t)*(r+.11),h+sin(t)*(r+.11),z)
		var rot=Vector3(0,0,t)
		var size=Vector3(.32,2.*(r+.35)*tan(PI/(2.*n)),span)
		if trim:
			size.x=.22
			point-=Vector3(cos(t),sin(t),0)*.26
		box("iron" if trim else "wall",point,size,false,rot)
		if trim:
			box("rust",point-Vector3(cos(t),sin(t),0)*.08,Vector3(.09,size.y,.33),false,rot)
			if a%2==0:
				orb("steel",point+Vector3(0,0,.18),Vector3.ONE*.083)

func cage(pos:Vector3,warm:bool=true,bright:bool=true,angle:float=0.):
	var k="hot" if warm else "lamp"
	beam("iron",pos+Vector3.UP*.2,pos+Vector3.UP*.32,.32)
	beam("iron",pos-Vector3.UP*.22,pos-Vector3.UP*.255,.24)
	orb(k if bright else "steel",pos,Vector3(.202,.47,.202))
	for i in 6:
		var off=Vector3(cos(i*PI/3),0,sin(i*PI/3))*.145
		beam("dark",pos+off-Vector3.UP*.22,pos+off+Vector3.UP*.23,.017)
	for h in [-.135,.045,.16]:
		var last=pos+Vector3(.147,h,0)
		for j in range(1,9):
			var cur=pos+Vector3(.147*cos(j*PI/4),h,.147*sin(j*PI/4))
			beam("dark",last,cur,.015)
			last=cur
	if bright:
		piece("q","flare",pos,Vector3(1.48,1.48,1))
		light(pos+Vector3(sin(angle),0,cos(angle))*.24,"ff983e" if warm else "9cdcff",4.33,7.5,true)

func crate(p:Vector3,d:float=1.,yaw:float=0.,block:bool=true):
	var a=Vector3(0,yaw,0)
	var base=Basis(Vector3.UP,yaw)
	box("wood",p+Vector3.UP*d*.5,Vector3(d,d,d)*.972,block,a)
	for s in [-1,1]:
		for t in [-1,1]:
			box("iron",p+base*Vector3(s*.47,.5,t*.47)*d,Vector3(.099,1.018,.099)*d,false,a)
			box("bark",p+base*Vector3(0,.5+s*.38,.49*t)*d,Vector3(1.015,.104,.054)*d,false,a)
			box("bark",p+base*Vector3(.49*t,.5+s*.38,0)*d,Vector3(.054,.104,1.015)*d,false,a)
		piece("b","sand",p+base*Vector3(0,.5,.5*s)*d,Vector3(1.2,.09,.052)*d,base*Basis(Vector3.BACK,.704))

func rubble(p:Vector3,num:int,r:Vector2,kind:String="stone"):
	for i in num:
		var s=rr(.043,.245)
		var a=p+Vector3(rr(-r.x,r.x),s*.062,rr(-r.y,r.y))
		piece("r",kind if rng.randf()>.33 else "ash",a,Vector3(s,s*rr(.35,1.05),s*rr(.35,2.1)),Basis.from_euler(Vector3(rr(-.33,.33),rr(-3,3),rr(-.31,.31))))

func handrail(a:Vector3,b:Vector3,parts:int=4,k:String="yellow"):
	for i in range(parts+1):
		var p=a.lerp(b,float(i)/parts)
		beam(k,p,p+Vector3.UP*1.03,.065)
		beam("dark",p,p+Vector3.UP*.096,.14)
	for h in [.49,1.03]:
		beam(k,a+Vector3.UP*h,b+Vector3.UP*h,.058)

func station():
	# Pump platform over a flooded sleeper bed. Walkable track follows local -Z.
	box("grit",Vector3(0,-.28,-2),Vector3(10,.4,46))
	collider(Vector3(0,-.23,-2),Vector3(9.8,.52,44))
	arch(0,-2,4.8,1.6,45,false)
	box("wall",Vector3(0,3.4,18.35),Vector3(10.3,7,.6),true)
	box("ash",Vector3(0,3.4,-23.25),Vector3(10.3,7,.6),true)
	box("wall",Vector3(-4.99,.99,-2),Vector3(.59,3.4,45),true)
	for z in [-22,-17,-12,-7,-2,3,8,13,18]:
		arch(0,z,4.8,1.6,.24,true)
		for s in [-1,1]:
			if s==1 and z==-12:continue
			box("iron",Vector3(s*4.53,.96,z),Vector3(.32,2.08,.35))
			box("rust",Vector3(s*4.53,.16,z),Vector3(.53,.56,.58))
	for i in range(63):
		var z=17.8-i*.66
		box("wood",Vector3(0,-.034,z),Vector3(2.84,.165,.265),false,Vector3(0,rr(-.012,.012),0))
		for s in [-1,1]:
			var x=s*.808
			box("iron",Vector3(x,.049,z),Vector3(.27,.066,.235))
			for j in [-1,1]:
				beam("steel",Vector3(x+j*.097,.081,z),Vector3(x+j*.097,.118,z),.053)
	for s in [-1,1]:
		box("rust",Vector3(.808*s,.126,-2),Vector3(.085,.15,41))
		box("rails",Vector3(.808*s,.204,-2),Vector3(.132,.043,41))
		box("cement",Vector3(3.28*s,-.165,-2),Vector3(2.95,.49,42))
		box("paint",Vector3(2.04*s,.085,-2),Vector3(.113,.012,42))
		for z in range(-22,18,2):
			box("dark",Vector3(s*3.3,.081,z),Vector3(2.9,.011,.035))
		rubble(Vector3(s*1.53,.012,-2),310,Vector2(.42,20.2))
		for i in range(4):
			var x=(2.25+i*.27)*s
			var h=1.6+sqrt(4.7*4.7-x*x)-.25
			beam("dark" if i%2 else "iron",Vector3(x,h,18),Vector3(x,h,-23),.068+i*.015)
		for z in range(-22,18,5):
			cable("rubber",Vector3(s*3.46,4.44,z),Vector3(s*3.46,4.44,z+5),rr(.41,1.48),.052)
	for j in 17:
		puddle(Vector3(rr(-1.5,1.5),-.014,rr(-22,7)),Vector2(rr(1,6),rr(1.2,4.6)))
	for i in 3:
		var x=-4.31+i*.041
		var h=.54+.451*i
		beam("rust",Vector3(x,h,17.9),Vector3(x,h,-23),.29+.044*i,null,"p")
		for z in range(-21,19,3):
			beam("iron",Vector3(x,h,z),Vector3(x,h,z+.095),.401+.044*i,null,"p")
	box("iron",Vector3(4.779,2.964,-13.49),Vector3(.697,.354,4.52))
	box("wall",Vector3(4.913,3.35,-13.49),Vector3(.49,.914,4.52))
	for z in [-11.56,-15.48]:
		box("rust",Vector3(4.592,1.43,z),Vector3(.282,2.93,.246))
		box("yellow",Vector3(4.427,1.16,z),Vector3(.059,.541,.243))
	box("wall",Vector3(4.99,.84,3.55),Vector3(.59,3.4,30.2),true)
	box("wall",Vector3(4.99,.84,-19.8),Vector3(.59,3.4,8.4),true)
	for z in [-3.1,-19.8,7.31,16.3]:
		cage(Vector3(-3.88,2.32,z),true,true,PI/2)
		box("iron",Vector3(-4.23,2.62,z),Vector3(.91,.093,.1))
		cable("rubber",Vector3(-3.98,2.61,z),Vector3(-3.9,4.13,z-2.1),.47)
	for z in [-7,-17.4,1.54]:
		cage(Vector3(4.06,2.19,z),false,true,-PI/2)
	for z in [-10.2,-17.6,-2.16]:
		light(Vector3(0,3.38,z),"80c1eb",5.1,10.4)
	light(Vector3(-.2,2.1,12.5),"a9c7d2",1.94,8.)
	light(Vector3(4.19,1.9,-13.7),"ffc161",3.9,6.1)
	box("blue",Vector3(-2.961,1.38,1.75),Vector3(2.66,.78,.08))
	label(MetroText.t("БАКЕН  •  7","BEACON  •  7"),Vector3(-2.961,1.42,1.81),.0061,0.,"fff1c8")
	for x in [-4.06,-1.86]:
		beam("iron",Vector3(x,.08,1.75),Vector3(x,1.87,1.75),.082)
	box("yellow",Vector3(3.49,1.57,-15.53),Vector3(2.39,.74,.12))
	label(MetroText.t("ЩИТ   →","POWER   →"),Vector3(3.5,1.61,-15.449),.0064,0.,"241e18")
	for x in [2.41,4.45]:
		beam("rust",Vector3(x,.08,-15.54),Vector3(x,1.51,-15.54),.069)
	for z in range(-22,-18):
		crate(Vector3(rr(-1.26,1.21),.06,z),rr(.95,1.72),rr(-.46,.46))
	for x in [-3.3,2.89,3.87]:
		crate(Vector3(x,.09,rr(-3.8,-1.1)),rr(.69,1.2),rr(-.5,.5))
	handrail(Vector3(-1.942,.08,-13.6),Vector3(-1.94,.08,-9.),3)
	for i in 7:
		piece("b","wood",Vector3(2.33,.139,-15.02+i*.5),Vector3(4.49,.102,.41),Basis(Vector3.UP,rr(-.026,.026)))
	coach_interior()
	drainage()
	# Protective barrier at the dead end.
	for s in [-1,1]:
		beam("red",Vector3(s*.756,.162,-17.05),Vector3(s*.756,1.43,-18.54),.22,null,"b")
	box("red",Vector3(0,1.26,-18.44),Vector3(3.8,.43,.33),true)
	for j in 7:
		box("white",Vector3(-1.65+j*.55,1.26,-18.26),Vector3(.21,.435,.048),false,Vector3(0,0,-.34))


func maintenance():
	# Side service corridor.
	box("grit",Vector3(8.02,-.16,-13.54),Vector3(7,.47,4.2),true)
	for z in [-11.23,-15.86]:
		box("tile",Vector3(8.01,1.58,z),Vector3(7,3.54,.56),true)
		box("blue",Vector3(8.01,.76,z-.3 if z> -14 else z+.3),Vector3(7,.19,.04))
	box("wall",Vector3(8.,3.04,-13.57),Vector3(7.7,.45,4.7),true)
	for x in [5.14,8.13,10.8]:
		box("iron",Vector3(x,2.77,-13.55),Vector3(.185,.16,4.04))
		for z in [-11.66,-15.45]:
			box("iron",Vector3(x,1.49,z),Vector3(.162,2.87,.17))
	for i in 3:
		beam("iron",Vector3(4.5,2.51,-12.1-i*.25),Vector3(11.8,2.51,-12.1-i*.25),.166)
	cage(Vector3(7.9,2.34,-15.15),true)
	label(MetroText.t("РЕМОНТНАЯ   /   07","WORKSHOP   /   07"),Vector3(8.21,1.63,-15.54),.0042,0.,"202826")
	rubble(Vector3(7.84,.086,-12.37),67,Vector2(3.12,.73))
	# Transformer hall.
	box("grit",Vector3(15,-.18,-25.5),Vector3(8.4,.36,34.4),true)
	box("wall",Vector3(10.73,1.85,-29.46),Vector3(.66,4.34,27.76),true)
	box("wall",Vector3(10.73,1.85,-9.93),Vector3(.66,4.34,3.06),true)
	box("wall",Vector3(19.2,1.85,-25.5),Vector3(.56,4.34,34.7),true)
	box("wall",Vector3(15,1.91,-8.25),Vector3(9.23,5.75,.55),true)
	box("wall",Vector3(15,4.38,-25.72),Vector3(8.84,.83,35.14),true)
	light(Vector3(14,2.8,-11.57),"91c1dd",2.4,8.75)
	for j in 3:
		beam("iron",Vector3(11.49+j*.36,3.47,-9),Vector3(11.49+j*.36,3.47,-42),.236)
	for i in 6:
		var z=-40.+i*4.12
		box("iron",Vector3(15,3.82,z),Vector3(8,.32,.28))
		for s in [-1,1]:
			box("rust",Vector3(15+s*3.68,1.88,z),Vector3(.23,3.84,.31))
			box("paint",Vector3(15+s*3.65,1.18,z),Vector3(.251,.22,.337))
			if i<5:
				cable("rubber",Vector3(15+s*3.58,3.68,z),Vector3(15+s*3.58,3.68,z+4.12),rr(.25,1.11),.058)
			beam("dark",Vector3(15+s*.77,3.8,z),Vector3(15+s*.77,3.32,z),.055)
		box("iron",Vector3(15,3.39,z),Vector3(1.84,.159,.64))
		var bulb=box("steel",Vector3(15,3.27,z),Vector3(1.67,.083,.32),false,Vector3.ZERO,self)
		var k=light(Vector3(15,3.08,z),"c0efff",0.,6.4,i%2==0)
		k.light_volumetric_fog_energy=.84
		rail_lights.append([bulb,k,z])
		puddle(Vector3(rr(12.04,17.92),.006,z),Vector2(rr(1.4,3.4),rr(1.5,4.82)))
	for s in [-1,1]:
		box("paint",Vector3(15+s*1.65,.007,-27.65),Vector3(.105,.015,28.71))
		rubble(Vector3(15+s*2.9,.016,-26),126,Vector2(.94,15.6))
		for z in [-37.6,-29.42,-20.71]:
			var x=15+s*3.43
			box("blue",Vector3(x,1.28,z),Vector3(.89,2.56,2.6),true)
			for j in 12:
				box("dark",Vector3(x-s*.459,1.93-j*.053,z),Vector3(.05,.024,1.76))
	# Power switch remains visible when looking down the hall.
	var p=switch_point
	box("iron",p+Vector3(0,-.18,-.34),Vector3(1.13,2.36,.63),true)
	box("blue",p+Vector3(0,.01,0),Vector3(1.03,1.46,.092))
	box("yellow",p+Vector3(0,.05,.058),Vector3(.7,.82,.055))
	box("black",p+Vector3(0,.01,.088),Vector3(.24,.76,.045))
	label(MetroText.t("ШЛЮЗ  07","GATE  07"),p+Vector3(0,.589,.059),.00218,0.,"fff4d5",true)
	label(MetroText.t("380 В","380 V"),p+Vector3(0,-.52,.059),.002,0.,"ffd273",true)
	switch_red=orb("off",p+Vector3(-.232,.814,0),Vector3(.19,.168,.182),Vector3.ZERO,self)
	switch_green=orb("on",p+Vector3(.232,.814,0),Vector3(.19,.168,.182),Vector3.ZERO,self)
	switch_green.visible=false
	switch_handle=node(p+Vector3(0,0,.112))
	for s in [-1,1]:
		beam("steel",Vector3(s*.1,0,0),Vector3(s*.1,.38,.175),.065,switch_handle)
	beam("red",Vector3(-.26,.38,.175),Vector3(.26,.38,.175),.132,switch_handle)
	for i in 3:
		cable("rubber",p+Vector3(.19*i,1.,-.35),p+Vector3(.19*i+.62,2.4,-1.2),.46,.065)
	cage(p+Vector3(.24,1.26,.17),true)
	label(MetroText.t("ВЫХОД","EXIT"),Vector3(15,3.28,-41.37),.0068,0.,"faf1d1",true)
	for s in [-1,1]:
		box("cement",Vector3(15+3.1*s,1.9,-41.97),Vector3(2.42,4.29,1.29),true)
		box("yellow",Vector3(15+2.06*s,1.55,-41.3),Vector3(.28,3.14,.36))
	box("wall",Vector3(15,3.66,-41.99),Vector3(4.72,1.56,1.2),true)
	gate=StaticBody3D.new()
	add_child(gate)
	gate.position=Vector3(15,0,-41.97)
	collider(Vector3(0,1.53,0),Vector3(4.17,3.19,.44),Basis.IDENTITY,gate)
	box("blue",Vector3(0,1.53,0),Vector3(4.17,3.11,.41),false,Vector3.ZERO,gate)
	for j in 14:
		box("iron",Vector3(0,.16+j*.209,.222),Vector3(4.14,.064,.06),false,Vector3.ZERO,gate)
	gate_lamp=box("off",Vector3(15,3.71,-41.15),Vector3(.64,.12,.19),false,Vector3.ZERO,self)
	# Ramp and non-colliding ridges.
	var theta=atan(.5)
	var rise=Vector3(theta,0,0)
	box("cement",Vector3(15,2.8,-48.3),Vector3(4.12,.4,13.853),true,rise)
	for j in 42:
		var z=-42.05-j*.295
		box("ash",Vector3(15,(-z-42.3)*.5+.029,z),Vector3(4.08,.089,.092))
	for s in [-1,1]:
		box("tile",Vector3(15+s*2.27,4.66,-48.4),Vector3(.6,4.58,14.61),true,rise)
		handrail(Vector3(15+s*1.85,.04,-42.33),Vector3(15+s*1.85,6.08,-54.4),6)
	box("wall",Vector3(15,6.42,-48.),Vector3(5.12,.57,13.8),false,rise)
	for j in [0,1]:
		cage(Vector3(13.45,3.28+3*j,-44.5-6*j),false,true,PI/2)


func flats(x:float,z:float,signx:int,storeys:int,sections:int):
	var columns=sections*2
	var length=columns*3.1
	var height=3.1*storeys
	box("cement",Vector3(x-signx*4.2,6.+height*.5,z),Vector3(8.4,height,length),true)
	for i in columns:
		var az=z-length*.5+1.55+i*3.1
		box("ash",Vector3(x,6.+height*.5,az-1.55),Vector3(.09,height,.067))
		for j in storeys:
			var by=7.76+j*3.1
			var h=rr(.0,1.)
			var frame=Vector3(x+signx*.092,by,az)
			box("ash",frame,Vector3(.205,1.94,1.72))
			box("dusk" if h>.26 else "black",frame+Vector3(signx*.11,0,0),Vector3(.105,1.69,1.49))
			if h>.14:
				box("wall",frame+Vector3(signx*.19,0,-.211),Vector3(.08,1.81,.082))
				box("wall",frame+Vector3(signx*.19,.39,0),Vector3(.08,.082,1.54))
			box("wall",frame+Vector3(signx*.158,-.96,0),Vector3(.53,.13,1.91))
			if i%4==1 and j>0:
				box("wall",frame+Vector3(.62*signx,-1.32,0),Vector3(1.62,.21,2.86))
				box("blue" if h>.56 else "iron",frame+Vector3(1.34*signx,-.82,0),Vector3(.094,.91,2.81))
				for w in [-1,1]:
					beam("iron",frame+Vector3(.2*signx,-.4,1.35*w),frame+Vector3(1.31*signx,-.4,1.35*w),.05)
	for j in range(storeys+1):
		box("ash",Vector3(x+signx*.041,6.+j*3.1,z),Vector3(.089,.078,length))
	box("wall",Vector3(x-signx*3.96,6.+height,z),Vector3(9.49,.42,length+.44))
	for i in sections:
		var az=z+rr(-length*.49,length*.49)
		beam("dark",Vector3(x,6.+height,az),Vector3(x,6.+height+rr(1.8,5.15),az),.066)
		box("ash",Vector3(x-signx*3.1,6.65+height,az),Vector3(1.52,1.51,1.74))

func outside():
	# Ground begins beyond the upper landing.
	box("grit",Vector3(15,5.68,-78.79),Vector3(50,.64,49.12),true)
	for s in [-1,1]:
		box("wall",Vector3(15+s*10.8,7.4,-54.4),Vector3(17.25,4.9,1.24),true)
	box("wall",Vector3(15,10.05,-54.6),Vector3(8.2,1.12,2.2),true)
	flats(3.21,-77.98,1,7,8)
	flats(27.5,-81.52,-1,9,9)
	for s in [-1,1]:
		box("wall",Vector3(15+s*10.12,6.2,-79.64),Vector3(.36,.5,45.21))
		for j in range(13):
			var z=rr(-101,-56)
			var p=Vector3(15+s*rr(6.26,10.61),6.,z)
			rubble(p,26,Vector2(2.17,3.63))
			if j%3==0:birch(p,rr(.84,1.54))
		for z in [-60,-72,-84,-96]:
			var foot=Vector3(15.+s*7.64,6.,z)
			beam("ash",foot,foot+Vector3.UP*7.14,.28)
			for j in [0,1]:
				cable("rubber",foot+Vector3(j*.29,6.9,0),foot+Vector3(j*.29,6.9,-12),rr(.97,2.3),.038)
			cable("rubber",foot+Vector3.UP*6.86,foot+Vector3(-s*15.28,6.86,0),rr(1.,3.2))
	# Hot water main arches over the road and follows it down to the shore.
	for i in 2:
		var x=8.24+i*.728
		var m="rust" if i else "yellow"
		for pair in [[-55.,-67.],[-68.5,-83.],[-84.5,-101.28]]:
			beam(m,Vector3(x,7.66,pair[0]),Vector3(x,7.66,pair[1]),.645,null,"p")
			collider(Vector3(x,6.96,(pair[0]+pair[1])*.5),Vector3(.648,2.082,abs(pair[1]-pair[0])))
			for j in range(1,5):
				var z=lerp(pair[0],pair[1],j*.21)
				beam("iron",Vector3(x,7.66,z),Vector3(x,7.66,z-.135),.782)
		for z in [-67.,-68.5,-83.,-84.5]:
			beam(m,Vector3(x,7.66,z),Vector3(x,10.39,z),.645,null,"p")
			orb(m,Vector3(x,7.66,z),Vector3.ONE*.69)
			orb(m,Vector3(x,10.39,z),Vector3.ONE*.69)
		for z in [-67.,-83.]:
			beam(m,Vector3(x,10.39,z),Vector3(x,10.39,z-1.5),.645,null,"p")
		beam(m,Vector3(x,10.39,-67.-i*.75),Vector3(28.,10.39,-67.-i*.75),.576,null,"p")
	for z in range(-57,-102,-4):
		box("wall",Vector3(8.58,6.65,z),Vector3(1.58,1.32,.37))
		if z%3==0: puddle(Vector3(rr(12,21),6.013,z),Vector2(rr(3.,7.),rr(2.,6.)))
	var car_index=0
	for a in [[12.2,-62,.67,"red"],[21.,-66,-.91,"white"],[23.75,-72,.22,"iron"],[11.33,-76,-.22,"blue"],[17.45,-82,1.09,"white"],[22.73,-89,-.58,"red"],[11.74,-93.83,-.82,"iron"],[6.15,-91,.14,"blue"]]:
		automobile(Vector3(a[0],6.03,a[1]),a[2],a[3],car_index)
		car_index+=1
	for a in [[19.94,-61.1],[12.52,-71.24],[21.21,-79.23],[10.23,-84.22],[19.9,-95.42]]:
		birch(Vector3(a[0],6.,a[1]),rr(.79,1.21))
	for i in 52:
		rubble(Vector3(rr(9.2,22.),6.01,rr(-101,-57)),9,Vector2(2.,1.5))
	for i in 1300:
		var p=Vector3(rr(5.1,25.),6.016,rr(-102,-55))
		var r=rr(.041,.122)
		piece("r",["paint","rust","wood","sand"][i%4],p,Vector3(r,.016,1.45*r),Basis(Vector3.UP,rr(-3.,3.)))
	courtyard_detail()
	# Boardwalk and containment fences.
	for s in [-1,1]:
		box("wall",Vector3(15+s*9.3,6.76,-102.45),Vector3(14.14,1.52,.62),true)
		box("wall",Vector3(15+s*13.4,6.67,-100.23),Vector3(.79,1.63,8.4),true)
		handrail(Vector3(15+s*2.05,6.04,-102.9),Vector3(15+s*2.05,6.04,-114.12),6)
		collider(Vector3(15+s*2.15,6.83,-108.55),Vector3(.21,1.67,11.44))
	collider(Vector3(15,6.8,-114.12),Vector3(4.32,1.75,.28))
	handrail(Vector3(12.96,6.04,-114.12),Vector3(17.04,6.04,-114.12),3)
	collider(Vector3(15,5.78,-108.3),Vector3(4.29,.49,12.41))
	for j in 35:
		box("wood",Vector3(15,5.925,-102.94-j*.325),Vector3(4.38,.191,.307),false,Vector3(0,rr(-.005,.005),rr(-.004,.004)))
	for x in [13.1,16.9]:
		for z in range(-104,-115,-2):
			beam("iron",Vector3(x,2.,z),Vector3(x,6.26,z),.32)
	label(MetroText.t("ПРИЧАЛ    ↓","PIER    ↓"),Vector3(15,9.37,-101.1),.0062,0.,"ffebc5",true)
	box("blue",Vector3(15,9.32,-101.16),Vector3(4.09,.81,.101))
	for x in [13.03,16.97]:
		beam("iron",Vector3(x,6.,-101.17),Vector3(x,9.84,-101.17),.161)
	cage(Vector3(13.13,8.51,-100.98))
	box("yellow",end_point+Vector3(0,-.57,-.2),Vector3(.774,1.38,.616),true)
	box("iron",end_point+Vector3(0,.29,-.23),Vector3(.834,.24,.782))
	orb("off",end_point+Vector3(0,0,.14),Vector3(.232,.232,.119))
	label(MetroText.t("ГУДОК","HORN"),end_point+Vector3(0,-.39,.16),.0025,0.,"291e10")
	lighthouse=node(end_point+Vector3(0,.408,-.3))
	beam("dark",Vector3.ZERO,Vector3.UP*.54,.144,lighthouse)
	beacon=orb("signal",Vector3.UP*.67,Vector3(.224,.286,.224),Vector3.ZERO,lighthouse)
	light(lighthouse.position+Vector3.UP*.61,"ff8f22",1.84,4.6)


func river():
	var span=37.6
	var z=-158.
	for i in [-5,-4,-3,-2,-1,0,1,2,3,4,5]:
		if abs(i)>2:
			box("wall",Vector3(12.+i*span,23.8,z),Vector3(span,1.39,8.35))
			box("wall",Vector3(12.+i*span,11.93,z),Vector3(4.1,24.,6.72))
			continue
		var x=12.+i*span
		var footing=Vector3(x,10.15,z)
		box("wall",footing,Vector3(4.5,20.47,6.54))
		box("ash",Vector3(x,7.36,z),Vector3(5.1,1.21,7.05))
		box("wall",Vector3(x,14.57,z),Vector3(5.4,1.15,7.44))
		for s in [-1,1]:
			var broken=(i==0 and s==1) or (i==1 and s==-1)
			var n=(6 if i==0 else 8) if broken else 12
			for j in n:
				var a=float(j)/12.
				var b=(j+1.)/12.
				var start=Vector3(x+s*a*span*.5,13.63+9.4*sqrt(1.-(1.-a)*(1.-a)),z)
				var finish=Vector3(x+s*b*span*.5,13.63+9.4*sqrt(1.-(1.-b)*(1.-b)),z)
				for depth in [-2.56,2.56]:
					var offset=Vector3(0,0,depth)
					beam("cement",start+offset,finish+offset,1.61,null,"b",1.77)
					if j%2==0:
						beam("wall",start+offset,Vector3(start.x,23.93,z)+offset,.7,null,"b")
				var len1=span/24.
				box("wall",Vector3((start.x+finish.x)*.5,23.82,z),Vector3(len1+.06,1.21,8.35))
				beam("iron",Vector3(start.x,24.34,z+4),Vector3(start.x,25.69,z+4),.088)
				beam("iron",Vector3(start.x,25.61,z+4),Vector3(finish.x,25.61,z+4),.077)
			if broken:
				for k in 27:
					var f=Vector3(x+s*n*span/24.,rr(22.91,24.6),z+rr(-4,4))
					beam("iron",f,f+Vector3(rr(.3,2.8)*s,rr(-4.,.4),rr(-1.,1.)),rr(.047,.14))
					piece("r","ash",f,Vector3(rr(.37,2.28),rr(.41,2.26),rr(.52,1.79)),Basis.from_euler(Vector3(rr(-2,2),rr(-3,3),0)))
		beam("iron",Vector3(x,24.2,z+2),Vector3(x,30.74,z+2),.185)
		if i<2:
			for k in range(2):
				cable("dark",Vector3(x,30.-k,z+2),Vector3(x+span,30.-k,z+2),4.6 if i==0 else 1.15,.048,19)
	for j in 71:
		var x=rr(-164,197)
		var altitude=rr(5.8,17.)
		box("ash",Vector3(x,altitude*.5,-242.+rr(-38.,26.)),Vector3(rr(5.,17.),altitude,rr(7.,23.)))
	water_node=MeshInstance3D.new()
	var plane=PlaneMesh.new()
	plane.size=Vector2(470.,214.)
	water_node.mesh=plane
	water_node.position=Vector3(15,4.92,-208.53)
	water_node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	plane.subdivide_depth=184
	plane.subdivide_width=210
	var m=ShaderMaterial.new()
	m.shader=load("res://river.gdshader")
	m.set_shader_parameter("wave_noise",load("res://tex/waves.png"))
	water_node.material_override=m
	add_child(water_node)


var barrier:StaticBody3D
var rail_lock
var voltage
var load_indicators=[]
var bulb_fringe=[]
var contactors=[]
var count_meter

func relay_hall():
	var p=switch_point
	barrier=StaticBody3D.new()
	add_child(barrier)
	barrier.position=Vector3(15,0,-18.68)
	collider(Vector3(0,.52,0),Vector3(7.84,1.076,.248),Basis.IDENTITY,barrier)
	for s in [-1,1]:
		var x=s*2.35
		box("rust",Vector3(15+x,.596,-18.68),Vector3(.269,1.28,.462))
		box("blue",Vector3(15+x,1.143,-18.68),Vector3(.353,.527,.511))
		orb("off",Vector3(15+x,1.421,-18.68),Vector3(.184,.164,.174))
		beam("iron",Vector3(15+x,.42,-18.69),Vector3(15+s*3.76,.42,-18.69),.056)
		beam("yellow",Vector3(15+x,1.11,-18.69),Vector3(15+s*3.76,1.11,-18.69),.065)
	for h in [.316,.84]:
		box("dark",Vector3(0,h,0),Vector3(4.79,.154,.174),false,Vector3.ZERO,barrier)
		for j in 17:
			box("yellow",Vector3(-2.187+j*.272,h,.089),Vector3(.121,.148,.014),false,Vector3(0,0,-.441),barrier)
	for s in [-1,1]:
		beam("iron",Vector3(s*1.53,.152,0),Vector3(s*1.53,.91,0),.079,barrier)
	box("red",Vector3(0,.631,.123),Vector3(.91,.427,.037),false,Vector3.ZERO,barrier)
	label(MetroText.t("СТОП","STOP"),Vector3(0,.631,.15),.00343,0.,"fff4e3",false,barrier)
	rail_lock=box("off",Vector3(0,.943,.084),Vector3(.791,.048,.045),false,Vector3.ZERO,barrier)
	# Electromechanical gauge, load contacts and cabling.
	box("iron",p+Vector3(.842,-.022,-.114),Vector3(.561,1.238,.413),true)
	box("dark",p+Vector3(.839,.163,.098),Vector3(.491,.733,.045))
	orb("trim_c",p+Vector3(.849,.274,.14),Vector3(.413,.41,.054))
	ring("iron",p+Vector3(.849,.274,.169),Vector3.BACK,.209,.029,22)
	for j in range(13):
		var angle=PI*.152+j*PI*.061
		var off=Vector3(cos(angle),sin(angle),0)
		beam("black",p+Vector3(.849,.274,.18)+off*.146,p+Vector3(.849,.274,.18)+off*.17,.01)
	voltage=node(p+Vector3(.849,.274,.194))
	beam("red",Vector3.ZERO,Vector3(-.14,.073,0),.014,voltage)
	orb("dark",Vector3.ZERO,Vector3.ONE*.044,Vector3.ZERO,voltage)
	label("V",p+Vector3(.849,.191,.188),.00116,0.,"342c28")
	for i in 6:
		var offset=Vector3(.647+.077*i,-.309,.119)
		box("rubber",p+offset,Vector3(.063,.172,.037))
		load_indicators.append(orb("dark",p+offset+Vector3(0,.018,.024),Vector3(.05,.101,.027),Vector3.ZERO,self))
		cable("rubber",p+offset+Vector3(0,-.303,-.136),p+Vector3(1.266,-1.24,-1.4-i*.38),.284,.034)
	for xx in [-.42,.42]:
		for yy in [-.649,.668]:
			beam("steel",p+Vector3(xx,yy,.046),p+Vector3(xx,yy,.073),.033)
	for i in 5:
		for s in [-1,1]:
			var q=Vector3(15+s*3.594,1.328,-39.96+i*4.12)
			contactors.append(q)
			box("dark",q,Vector3(.137,.74,.49))
			orb("steel",q+Vector3(-.084*s,.17,0),Vector3(.083,.218,.221))
			beam("dark",q+Vector3(0,.31,0),q+Vector3(-.112*s,2.48,0),.047)
			beam("iron",q-Vector3.UP*.28,q-Vector3.UP*1.26,.064)
		var z=-40.+i*4.12
		for j in 5:
			var x=11.571+.153*j
			beam("rust",Vector3(x,3.407,z-.22),Vector3(x,3.407,z-.167),.326)
		box("rubber",Vector3(15,.018,z+1.57),Vector3(3.2,.026,.419))
		for j in 32:
			box("iron",Vector3(13.45+.101*j,.035,z+1.57),Vector3(.044,.014,.409))
	var tint=mat["flare"].duplicate()
	tint.albedo_color=Color(.62,.84,1.,.34)
	mat["ice"]=tint
	for l in rail_lights:
		var glow=piece("q","ice",l[1].position+Vector3(0,.047,.03),Vector3(3.44,1.08,1.),Basis.IDENTITY,self)
		glow.visible=false
		bulb_fringe.append(glow)

func sequence(t:float,number:int):
	for i in number:
		var a=rail_lights[i]
		var x=t-.93-.88*i
		var f=1.
		if x<.235:
			f=clampf(.62+.48*sin(94.*x)+.18*sin(137.*x),.046,1.)
		elif i+1==number and i<5 and x>.54:
			f=clampf(1.-(x-.54)*2.5,.28,1.)
		elif i+1<number:
			f=.693+.032*sin(t*12.89+i*2.1)
		a[1].light_energy=5.56*f
		bulb_fringe[i].visible=f>.33
		a[0].material_override=mat["lamp" if f>.23 else "steel"]
	voltage.rotation.z=-2.21*clampf(t*1.41,0,1)+sin(t*38.)*exp(-t*.72)*.209
	if t>3.32:
		barrier.position.y=-1.24*smoothstep(3.32,4.231,t)
		rail_lock.material_override=mat["on"]

