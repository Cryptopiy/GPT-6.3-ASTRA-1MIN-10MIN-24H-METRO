extends "res://yard_art.gd"
var service_light
var car_bulb
var drip_source=[]
var station_fog=[]
var wiring_lights=[]
var hints=[]
var speaker_center=Vector3(-1.1,2.1,-13.6)

func coach_interior():
	# Accessible derailed car, the side portal faces the service tunnel.
	make_material("enamel_b","45717a",.87,.29,"rust",2.4,.51)
	make_material("trim_c","c8c0a3",.96,.14,"rust",1.58,.44)
	make_material("vinyl","634331",.86,.07,"skin",.84,.49)
	make_material("card","c1b196",1.,.04,"cement",.63,.37)
	make_material("paper","d9d4c3",.93,.02,"cement",.41,.2)
	make_material("stripe","d2a954",.84,.18,"rust",1.26,.39)
	make_material("interior","bac7af",.99,.11,"cement",1.48,.57)
	make_material("dimlight","f9d192",.7,.17,"",1.,1.,1.61)
	var center=-12.44
	var front=-6.531
	var back=-18.319
	box("dark",Vector3(0,.176,center),Vector3(3.21,.221,11.86))
	box("iron",Vector3(0,.263,center),Vector3(3.071,.102,11.864))
	box("rubber",Vector3(0,.319,center),Vector3(2.94,.014,11.864))
	for x in range(-5,6):
		box("dark",Vector3(.171*x,.329,center),Vector3(.031,.011,11.81))
	# Walkable collision has shallow threshold ramps at each end.
	collider(Vector3(0,.174,-12.616),Vector3(2.998,.311,11.422))
	collider(Vector3(0,.074,-6.29),Vector3(3.039,.266,1.671),Basis(Vector3.RIGHT,.194))
	collider(Vector3(2.183,.074,-13.489),Vector3(1.462,.254,3.54),Basis(Vector3.BACK,-.166))
	box("steel",Vector3(0,.199,-6.29),Vector3(3.076,.071,1.671),false,Vector3(.194,0,0))
	box("steel",Vector3(2.183,.239,-13.489),Vector3(1.462,.067,3.54),false,Vector3(0,0,-.166))
	for i in 12:
		box("stripe" if i%2==0 else "dark",Vector3(-1.39+i*.25,.239,-6.213),Vector3(.119,.027,.594),false,Vector3(.194,.4,.059))
	box("iron",Vector3(0,2.871,center),Vector3(3.21,.291,11.913))
	box("interior",Vector3(0,2.761,center),Vector3(2.94,.107,11.842))
	box("enamel_b",Vector3(0,3.016,center),Vector3(2.97,.176,11.78))
	box("iron",Vector3(0,3.139,center),Vector3(2.521,.142,11.69))
	for s in [-1,1]:
		var x=s*1.52
		# Divider with an intentionally open central aisle.
		box("enamel_b",Vector3(s*1.261,1.481,front),Vector3(.614,2.58,.221),true)
		box("dark",Vector3(s*1.26,1.861,front+.136),Vector3(.441,.984,.046))
		box("dusk",Vector3(s*1.26,1.861,front+.162),Vector3(.382,.912,.029))
		box("stripe",Vector3(s*1.261,1.209,front+.138),Vector3(.61,.102,.056))
		box("iron",Vector3(s*.938,1.477,front+.198),Vector3(.108,2.442,.159))
		for y in [.528,2.39]:
			box("yellow",Vector3(s*.912,y,front+.282),Vector3(.093,.233,.035))
		orb("off" if s<0 else "red",Vector3(s*1.231,.923,front+.156),Vector3(.159,.153,.104))
		ring("iron",Vector3(s*1.231,.923,front+.181),Vector3.BACK,.092,.032)
		for j in 3:
			box("dark",Vector3(s*1.256,.43+j*.076,front+.14),Vector3(.32,.021,.036))
		for i in range(7):
			var z=front-.866-i*1.676
			if s==1 and i in [3,4]:continue
			box("enamel_b",Vector3(x,.816,z),Vector3(.166,1.19,1.684),true)
			box("interior",Vector3(x-s*.091,1.162,z),Vector3(.059,.391,1.657))
			box("stripe",Vector3(x+s*.092,1.219,z),Vector3(.038,.106,1.682))
			for j in 3:
				box("iron",Vector3(x+s*.094,.536+j*.127,z),Vector3(.046,.044,1.681))
			box("interior",Vector3(x,2.533,z),Vector3(.166,.479,1.679))
			box("iron",Vector3(x,1.857,z+.748),Vector3(.177,1.12,.238))
			box("rubber",Vector3(x-.04*s,1.856,z),Vector3(.158,1.083,1.39))
			box("dusk",Vector3(x-.053*s,1.858,z),Vector3(.173,.971,1.274))
			box("glass",Vector3(x-.142*s,1.859,z),Vector3(.014,.914,1.21))
			box("steel",Vector3(x-.146*s,2.116,z),Vector3(.053,.046,1.254))
			# Bench shell, individual cushions and tubular seat ends.
			box("dark",Vector3(1.247*s,.501,z),Vector3(.468,.343,1.653),true)
			for j in 3:
				var pz=z-.547+j*.545
				box("vinyl",Vector3(1.199*s,.715,pz),Vector3(.552,.159,.524),false,Vector3(0,0,.043*s))
				box("vinyl",Vector3(1.389*s,1.036,pz),Vector3(.131,.611,.521),false,Vector3(0,0,-.096*s))
				box("leather",Vector3(1.319*s,.967,pz),Vector3(.021,.017,.493))
			beam("steel",Vector3(.921*s,.794,z+.819),Vector3(.921*s,1.258,z+.819),.038)
			beam("steel",Vector3(.921*s,1.258,z+.819),Vector3(1.342*s,1.312,z+.819),.038)
			if i%2==0:
				beam("steel",Vector3(.911*s,.414,z+.821),Vector3(.911*s,2.559,z+.821),.045)
				beam("rubber",Vector3(.911*s,1.096,z+.821),Vector3(.911*s,1.65,z+.821),.049)
		beam("steel",Vector3(s*.914,2.526,front),Vector3(s*.914,2.526,back),.045)
		for i in 12:
			var z=front-.418-i*.946
			beam("rubber",Vector3(.911*s,2.517,z),Vector3(.839*s,2.363,z),.023)
			ring("trim_c",Vector3(.829*s,2.283,z),Vector3.BACK,.088,.022,10)
		cable("rubber",Vector3(1.42*s,2.66,-7.2),Vector3(1.39*s,2.7,-10.51),.58,.024)
	box("enamel_b",Vector3(0,2.694,front),Vector3(3.173,.413,.225),true)
	box("black",Vector3(0,2.708,front+.13),Vector3(1.79,.321,.071))
	label(MetroText.t("07   БАКЕН","07   BEACON"),Vector3(0,2.713,front+.174),.00332,0.,"ffc681",true)
	label("713",Vector3(-1.265,.683,front+.166),.00158,0.,"f6ebd4",true)
	for z in [-11.599,-14.971]:
		box("trim_c",Vector3(1.484,1.526,z),Vector3(.183,2.431,.143))
		beam("yellow",Vector3(1.319,.345,z),Vector3(1.319,2.592,z),.062)
	box("enamel_b",Vector3(1.489,2.59,-13.316),Vector3(.179,.382,3.36))
	label(MetroText.t("ВЫХОД","EXIT"),Vector3(1.387,2.598,-13.451),.00343,-PI/2.,"eff7d4",true)
	box("blue",Vector3(0,1.507,-18.136),Vector3(3.12,2.761,.161),true)
	box("iron",Vector3(0,1.541,-18.033),Vector3(1.457,2.331,.076))
	box("dusk",Vector3(0,1.881,-17.968),Vector3(1.193,.92,.07))
	for z in [-8.54,-12.83,-16.47]:
		box("dark",Vector3(0,2.657,z),Vector3(.67,.101,1.242))
		var lit=z!=-8.54
		box("dimlight" if lit else "steel",Vector3(0,2.596,z),Vector3(.544,.047,1.104))
		if lit:
			var l=light(Vector3(0,2.339,z),"ebbd87" if z>-14. else "aac5c5",1.475,4.54,true)
			if z> -14.:service_light=l
	box("yellow",Vector3(.071,1.611,-16.891),Vector3(2.09,.592,.089))
	label(MetroText.t("ЩИТ   →","POWER   →"),Vector3(.069,1.629,-16.83),.00536,0.,"221c11")
	for s in [-1,1]:
		beam("iron",Vector3(.78*s,.331,-16.913),Vector3(.78*s,1.82,-16.913),.044)
	# Dropped suitcase and old route diagram with powerless station lamps.
	box("leather",Vector3(-.72,.476,-11.22),Vector3(.54,.276,.735),false,Vector3(0,.563,0))
	for x in [-.84,-.61]:
		box("bark",Vector3(x,.621,-11.22),Vector3(.041,.026,.612),false,Vector3(0,.56,0))
	box("card",Vector3(-1.334,1.823,-12.56),Vector3(.081,.729,1.369))
	label(MetroText.t("СХЕМА    04","MAP    04"),Vector3(-1.286,2.061,-12.59),.00175,PI/2.,"2c2420")
	box("red",Vector3(-1.286,1.842,-12.58),Vector3(.023,.026,1.17))
	for i in 7:
		var z=-12.06-i*.172
		orb("dark",Vector3(-1.273,1.843,z),Vector3(.027,.059,.059))
		box("blue",Vector3(-1.271,1.727,z),Vector3(.032,.114,.019))
	for i in 27:
		var z=rr(-17.48,-7.13)
		box("card" if i%3 else "paper",Vector3(rr(-.85,.88),.34,z),Vector3(rr(.082,.213),.006,rr(.154,.291)),false,Vector3(0,rr(-PI,PI),0))

func valve(p:Vector3,r:float):
	beam("iron",p-Vector3(.406,0,0),p,.128)
	beam("steel",p-Vector3(.07,0,0),p+Vector3(.098,0,0),.128)
	ring("red",p,Vector3.RIGHT,r,.052,18)
	for j in 5:
		var t=TAU*j/5.
		beam("red",p,p+Vector3(0,cos(t),sin(t))*r,.034)

func drainage():
	# Flooded track with service drains and maintenance fittings.
	for i in 4:
		valve(Vector3(-3.677,1.26,10.43-i*6.66),rr(.264,.368))
	for s in [-1,1]:
		for z in range(-22,19,5):
			for h in [.59,1.02,1.56,2.07]:
				beam("steel",Vector3(s*4.391,h,z),Vector3(s*4.26,h,z),.071)
			for i in range(3):
				var x=s*(.38+i*.186)
				var h=5.978-abs(x)*.114
				cable("rubber",Vector3(x,h,z),Vector3(x,h,z+5),rr(.21,1.43),rr(.027,.064))
		for z in [-18.34,-10.82,2.43,6.43,12.41]:
			if s==1 and z<-7:continue
			var x=s*3.873
			var start=Vector3(x,3.893,z)
			beam("iron",start,Vector3(x,4.06,z-1.6),.089)
			beam("rust",Vector3(x,4.06,z-1.6),Vector3(x,2.633,z-1.8),.089)
			drip_source.append(Vector3(x,2.61,z-1.8))
			puddle(Vector3(x,.097,z-1.8),Vector2(rr(1.26,2.07),rr(1.9,2.3)))
	# Drain grates and numbered distribution boxes.
	for z in [4.57,10.62,16.59]:
		box("blue",Vector3(4.451,1.474,z),Vector3(.334,1.453,1.093))
		box("iron",Vector3(4.268,1.446,z),Vector3(.064,1.387,1.019))
		label(MetroText.t("ВН   /   07","VN   /   07"),Vector3(4.221,1.897,z),.00191,-PI/2.,"dfc586")
		for i in 6:
			box("dark",Vector3(4.225,1.621-i*.074,z),Vector3(.023,.033,.69))
		for s in [-1,1]:
			cable("rubber",Vector3(4.49,2.109,z+.279*s),Vector3(3.99,3.871,z+.46*s),.16,.065)
		box("ash",Vector3(3.294,.112,z),Vector3(1.209,.057,1.573))
		for i in 11:
			box("black",Vector3(3.293,.145,z-.61+i*.12),Vector3(1.034,.028,.081))
	for z in [5.1,8.4,11.62,14.8]:
		# Wet channels inside and along the rails.
		for x in [-1.56,0.,1.56]:
			puddle(Vector3(x,.026,z),Vector2(1.442,5.396))
	for q in [Vector3(-2.87,.089,5.3),Vector3(3.08,.089,8.75),Vector3(3.66,.089,9.87)]:
		for i in 2:
			var p=q+Vector3(rr(-.19,.39),0,rr(-.21,.41))
			beam("rust",p,p+Vector3.UP*.96,.571,null,"p")
			for h in [.03,.29,.71,.917]:
				beam("iron",p+Vector3.UP*h,p+Vector3.UP*(h+.029),.604,null,"p")
			collider(p+Vector3.UP*.463,Vector3(.541,.942,.543))
	for z in [4.34,11.68]:
		for s in [-1,1]:
			for i in 18:
				var p=Vector3(rr(2.4,4.1)*s,.101,z+rr(-2.41,2.367))
				box("card" if i%2 else "bark",p,Vector3(rr(.09,.27),.017,rr(.15,.43)),false,Vector3(0,rr(-2.9,2.9),0))
	# S-shapes of loose cable across the sleepers.
	for s in [-1,1]:
		var start=Vector3(2.41*s,.107,1.95)
		for i in 30:
			var v=float(i)/30.
			var p=Vector3(s*(2.43-.084*i),.128+.13*smoothstep(.81,1.,v),1.96-4.11*v+.54*sin(8.61*v))
			beam("rubber",start,p,.042)
			start=p


func puddle(pos:Vector3,siz:Vector2):
	piece("q","oil",pos,Vector3(siz.x,siz.y,1.),Basis(Vector3.UP,rr(-PI,PI))*Basis(Vector3.RIGHT,-PI/2))

