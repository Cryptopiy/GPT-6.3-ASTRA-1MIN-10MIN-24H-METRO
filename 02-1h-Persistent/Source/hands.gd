extends "res://hardware.gd"
var art
var guns=[]
var muzzles=[]
var muzzle:Node3D
var index=0
var slide
var pivot
var drum
var lamp
var active_root:Node3D
var frame:Node3D
var barrel
var holder
var kick=0.
var kick_timer=0.
var equip=0.
var sway=Vector2.ZERO
var loading=0.
var tilt=0.
var recoil_shift=0.
var flash_time=0.
var bright
var armmotion=[]
var low=0.
var p_mag
var forearm_home=[]
var goal_timer=0.
var cycle_started=false
var chamber_visible=false
var sightmodel
var round_count=0
var fire_mode=0

func cube(k,p,d,n,r=Vector3.ZERO):
	return art.box(k,p,d,false,r,n)
func ball(k,p,d,n,r=Vector3.ZERO):
	return art.orb(k,p,d,r,n)
func tube(k,p,q,d,n,t="p"):
	return art.beam(k,p,q,d,n,t)
func make(owner_art):
	art=owner_art
	scale=Vector3.ONE*.286
	frame=art.node(Vector3.ZERO,self)
	for i in 3:
		var root=art.node(Vector3.ZERO,frame)
		guns.append(root)
		if i==0:pistol(root)
		if i==1:shotgun(root)
		if i==2:carbine(root)
		glove(root,true,Vector3(.013,-.106,.054))
		glove(root,false,[Vector3(-.059,-.111,-.024),Vector3(-.041,-.057,-.327),Vector3(-.039,-.068,-.341)][i])
		if i==0:p_mag=small_details(art,slide,root)
		elif i==1:scatter_details(art,barrel,root)
		else:auto_details(art,root)
		var z=[-.268,-.778,-.738][i]
		muzzles.append(Vector3(0,.01,z))
		set_no_shadow(root)
	muzzle=art.node(muzzles[0],frame)
	for i in 7:
		var t=i*TAU/7.
		var v=Vector3(cos(t)*.077,sin(t)*.077,-art.rr(.094,.22))
		tube("hot",Vector3.ZERO,v,.035,muzzle,"t")
	ball("lamp",Vector3(0,0,-.041),Vector3(.064,.062,.183),muzzle)
	set_no_shadow(muzzle)
	muzzle.visible=false
	lamp=art.light(Vector3(.03,0,-2.14),"ffad51",0.,4.83,false,self)
	lamp.light_volumetric_fog_energy=.3
	bright=art.light(Vector3(-.12,.14,-.27),"c1d5e0",.044,.522,false,self)
	bright.light_volumetric_fog_energy=.0
	select(0)

func set_no_shadow(n):
	if n is GeometryInstance3D:n.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for sub in n.get_children():set_no_shadow(sub)

func glove(root,right:bool,p:Vector3):
	var n=art.node(p,root)
	if not right:
		armmotion.append(n)
		forearm_home.append(p)
	var s=1. if right else -1.
	if not right:n.rotation=Vector3(.4,.055,-.49)
	ball("leather",Vector3.ZERO,Vector3(.119,.148,.156),n)
	ball("leather",Vector3(s*.024,-.009,.041),Vector3(.117,.109,.147),n)
	for i in 4:
		var a=Vector3(s*.034,.047-.026*i,-.063+.005*i)
		var b=Vector3(-s*.044,.043-.026*i,-.07+.006*i)
		tube("leather",a,b,.034,n,"c")
		ball("leather",a,Vector3(.041,.045,.054),n)
		ball("leather",b,Vector3(.041,.045,.047),n)
		tube("bark",a+Vector3(s*.018,.006,.003),a+Vector3(s*.018,.006,.018),.005,n)
	tube("leather",Vector3(s*.037,.023,.052),Vector3(.035*s,.058,-.064),.058,n,"s")
	var wrist=Vector3(s*.046,-.036,.1)
	var arm=Vector3(s*.176,-.116,.38)
	if not right:arm=Vector3(-.289,-.25,.389)
	tube("cloth",wrist,arm,.143,n,"c")
	tube("leather",wrist.lerp(arm,-.139),wrist.lerp(arm,.084),.155,n)
	tube("walnut",wrist.lerp(arm,-.032),wrist.lerp(arm,.031),.157,n)
	for f in [.21,.27,.39,.61]:
		tube("cloth",wrist.lerp(arm,f),wrist.lerp(arm,f+.034),.161,n)
	ball("gold",wrist+Vector3(-.027,.058,.013),Vector3.ONE*.027,n)
	if not right and guns.size()>1:
		tube("leather",wrist.lerp(arm,.33),wrist.lerp(arm,.48),.17,n)
		wristwatch(art,n)

func pistol(root):
	cube("gun2",Vector3(0,-.042,-.067),Vector3(.075,.054,.269),root)
	cube("gun",Vector3(0,-.111,.025),Vector3(.077,.16,.098),root,Vector3(-.182,0,0))
	cube("dark",Vector3(0,-.182,.041),Vector3(.086,.042,.11),root)
	slide=art.node(Vector3.ZERO,root)
	softbox(art,"gun",Vector3(0,.016,-.095),Vector3(.086,.078,.304),.008,slide)
	cube("trim",Vector3(0,.054,-.112),Vector3(.066,.009,.265),slide)
	cube("gun2",Vector3(0,.059,-.107),Vector3(.052,.008,.241),slide)
	cube("gun2",Vector3(0,.015,.059),Vector3(.072,.063,.014),slide)
	cube("gun",Vector3(0,.028,.065),Vector3(.06,.029,.009),slide)
	for s in [-1,1]:
		cube("white",Vector3(s*.043,.017,-.149),Vector3(.003,.019,.191),slide)
		cube("white",Vector3(s*.043,.029,-.043),Vector3(.003,.018,.041),slide,Vector3(-.6,0,0))
		cube("white",Vector3(s*.043,.038,.001),Vector3(.003,.018,.064),slide)
		for j in 3:
			ball("gold",Vector3(s*.044,.009,.038-.017*j),Vector3.ONE*.013,slide)
		for j in 5:
			cube("gun2",Vector3(s*.043,.006,-.047-.009*j),Vector3(.005,.041,.004),slide,Vector3(-.358,0,0))
		cube("gun2",Vector3(s*.023,.068,.018),Vector3(.024,.022,.031),slide)
		ball("paint",Vector3(s*.021,.071,.036),Vector3.ONE*.006,slide)
	tube("gold",Vector3(0,.016,-.248),Vector3(0,.016,-.262),.059,root)
	cube("dark",Vector3(0,.068,-.212),Vector3(.013,.018,.021),slide)
	ball("signal",Vector3(0,.07,-.2),Vector3.ONE*.008,slide)
	for j in range(5):
		cube("gun",Vector3(0,.001-j*.007,.067),Vector3(.048,.003,.004),slide)

func shotgun(root):
	tube("walnut",Vector3(0,-.033,-.156),Vector3(0,-.055,.23),.136,root)
	tube("gold",Vector3(0,-.013,-.124),Vector3(0,-.013,-.063),.147,root)
	tube("walnut",Vector3(0,-.014,-.066),Vector3(0,-.021,.151),.142,root)
	softbox(art,"gun",Vector3(0,.022,-.011),Vector3(.078,.06,.231),.012,root)
	cube("gold",Vector3(0,.057,-.023),Vector3(.023,.011,.154),root)
	barrel=art.node(Vector3(0,-.039,-.12),root)
	for s in [-1,1]:
		tube("gun",Vector3(s*.034,.056,.039),Vector3(s*.034,.056,-.654),.068,barrel)
		tube("dark",Vector3(s*.034,.056,.016),Vector3(s*.034,.056,.043),.069,barrel)
		tube("gold",Vector3(s*.034,.056,.042),Vector3(s*.034,.056,.045),.055,barrel)
		for z in [-.615,-.063]:
			tube("gold",Vector3(s*.034,.056,z),Vector3(s*.034,.056,z+.015),.071,barrel)
		tube("gold",Vector3(.062*s,-.013,-.094),Vector3(.078*s,-.013,-.094),.069,root)
		tube("iron",Vector3(.078*s,-.013,-.094),Vector3(.081*s,-.013,-.094),.045,root)
	cube("gun",Vector3(0,.085,-.313),Vector3(.034,.009,.662),barrel)
	ball("hot",Vector3(0,.094,-.623),Vector3.ONE*.014,barrel)
	ball("walnut",Vector3(0,.008,-.214),Vector3(.152,.136,.389),barrel)
	for j in 11:
		cube("bark",Vector3(-.069,.006,-.253+j*.013),Vector3(.01,.048,.006),barrel,Vector3(.56,0,0))
	for j in 2:
		var z=.019-.046*j
		tube("shell",Vector3(-.071,-.081,z),Vector3(-.071,.029,z),.039,root)
		tube("gold",Vector3(-.071,.008,z),Vector3(-.071,.032,z),.041,root)

func carbine(root):
	softbox(art,"gun",Vector3(0,.009,-.071),Vector3(.101,.125,.318),.0093,root)
	tube("gun",Vector3(0,.053,.063),Vector3(0,.053,-.251),.089,root)
	cube("gun2",Vector3(0,.026,.097),Vector3(.087,.087,.033),root)
	cube("gun",Vector3(0,.027,.118),Vector3(.071,.064,.023),root)
	cube("trim",Vector3(0,.024,.134),Vector3(.038,.027,.005),root)
	tube("dark",Vector3(0,-.015,.084),Vector3(0,-.055,.234),.104,root)
	tube("gun",Vector3(0,.014,-.175),Vector3(0,.014,-.694),.069,root)
	tube("dark",Vector3(0,.014,-.607),Vector3(0,.014,-.738),.087,root)
	for j in 4:
		tube("gun",Vector3(0,.014,-.627-j*.026),Vector3(0,.014,-.639-j*.026),.089,root)
	tube("gun",Vector3(0,.072,-.192),Vector3(0,.072,-.57),.031,root)
	tube("walnut",Vector3(0,.016,-.191),Vector3(0,.016,-.459),.116,root)
	for j in 11:
		var z=-.231-j*.0195
		tube("paint" if j%4 else "yellow",Vector3(0,.016,z),Vector3(0,.016,z-.027),.124+art.rr(0.,.005),root)
	for s in [-1,1]:
		cube("gun2",Vector3(.051*s,.006,-.092),Vector3(.008,.08,.223),root)
		for j in 3:
			cube("black",Vector3(s*.057,.026-.017*j,-.107),Vector3(.006,.009,.103),root)
		for z in [-.176,-.013,.064]:
			ball("trim",Vector3(s*.057,.027,z),Vector3.ONE*.012,root)
		tube("trim",Vector3(.041*s,.052,.054),Vector3(.041*s,.052,-.188),.006,root)
	cube("dark",Vector3(0,.096,-.092),Vector3(.056,.026,.095),root)
	var prev=Vector3(.046,.145,-.101)
	for j in range(1,21):
		var next=Vector3(.046*cos(j*PI*.1),.145+.046*sin(j*PI*.1),-.101)
		tube("gold",prev,next,.008,root,"c")
		prev=next
	cube("dark",Vector3(0,.126,-.099),Vector3(.004,.045,.004),root)
	ball("signal",Vector3(0,.146,-.099),Vector3.ONE*.006,root)
	cube("gun",Vector3(0,.093,-.57),Vector3(.015,.085,.023),root)
	drum=art.node(Vector3(0,-.046,-.197),root)
	for i in 5:
		cube("gun",Vector3(0,-i*.046,-.004*i*i),Vector3(.077,.065,.132),drum,Vector3(.102*i,0,0))
		cube("gun2",Vector3(-.039,-i*.046,-.004*i*i),Vector3(.004,.068,.092),drum,Vector3(.102*i,0,0))

func select(i:int):
	index=i
	cycle_started=false
	for j in 3:guns[j].visible=i==j
	muzzle.position=muzzles[i]
	equip=.31
	kick=0.
	flash_time=0.

func shot():
	kick=[.135,.268,.096][index]
	recoil_shift=randf_range(-.047,.047)
	flash_time=.052 if index==1 else .043
	if index!=1:
		var b=get_parent().global_basis
		var point=get_parent().global_position+b*Vector3(.096,-.095,-.23)
		case_launch(art,index,point,b*Vector3(randf_range(1.11,1.66),randf_range(1.33,2.14),randf_range(-.686,.89)),Vector3(randf(),randf(),randf()))
	muzzle.rotation.z=randf_range(0,TAU)

func update(dt:float,age:float,walk:float,movement:float,reload_fraction:float,ads:float):
	equip=max(0.,equip-dt)
	kick=lerp(kick,0.,min(1.,dt*14.))
	flash_time-=dt
	muzzle.visible=flash_time>0
	lamp.light_energy=clamp(flash_time*43.,0.,1.62 if index==1 else 1.16)
	var f=sin(reload_fraction*PI)
	var cycle=pow(max(0.,f),.68)
	if reload_fraction<=0:cycle_started=false
	if reload_fraction>.235 and index==1 and not cycle_started:
		cycle_started=true
		for i in 2:
			var b=get_parent().global_basis
			var point=get_parent().global_position+b*Vector3(.055,-.142,-.211)
			case_launch(art,index,point,b*Vector3(randf_range(-.94,-.44),randf_range(1.24,2.04),randf_range(.33,.884)),Vector3(0,0,i*1.6))
	var bob=movement*.014
	var base=[Vector3(.154,-.148,-.383),Vector3(.157,-.171,-.367),Vector3(.166,-.193,-.415)][index]
	var aim_p=[Vector3(0,-.071,-.43),Vector3(0,-.091,-.44),Vector3(0,-.144,-.49)][index]
	base=base.lerp(aim_p,ads)
	var motion=Vector3(sin(walk)*bob,sin(walk*2.)*bob*.67+sin(age*2.7)*.0034,0)
	var bounce=Vector3(.014*kick,-.024*kick,kick*.41)
	var rest=Vector3(-.056*f,-.039*cycle-equip*.669-low*.229,-.031*f)
	frame.position=base+motion+bounce+rest
	frame.rotation=Vector3(.024+kick-equip*.77+(.087 if index==1 else .199)*cycle+sway.y,.153+.436*f+sway.x,-.053+(.289 if index==1 else .72)*cycle+sin(walk)*bob).lerp(Vector3(kick,0,0),ads)
	slide.position.z=kick*.361+.049*max(0.,1.-abs(reload_fraction-.846)*16.) if index==0 else .0
	barrel.rotation.x=-.738*cycle
	var change=smoothstep(.11,.43,reload_fraction)*(1.-smoothstep(.59,.813,reload_fraction))
	drum.position.y=-.046-.274*change
	drum.position.z=-.197-.067*change
	p_mag.position.y=-.074-.191*change
	for j in 3:
		var n=armmotion[j]
		n.rotation.z=-.49-f*.51
		var target=[Vector3(-.031,-.252,.024),Vector3(-.075,.022,-.073),Vector3(-.017,-.163,-.193)][j]
		target.y-=change*(.176 if j!=1 else .118)
		n.position=forearm_home[j].lerp(target,cycle)

	sway=sway.lerp(Vector2.ZERO,min(1.,dt*11.2))

