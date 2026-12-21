extends Node3D
# Small story and supply interactions. They never suspend movement or aiming.
var game
var a
var tape_point=Vector3(-.743,.757,-11.194)
var recorder
var tape_lamp
var played=false
var timer=0.
var boxes=[]
var phase=0.
var selected=-1
var use_time=.0
var emergency=false
var emergency_use=false
var supply_sound=0.
var notice=""
var notice_time=0.
var map_hint

func make(game_root):
	game=game_root
	a=game.level
	recorder=a.node(tape_point,self)
	recorder.rotation.y=.432
	a.box("iron",Vector3.ZERO,Vector3(.32,.204,.156),false,Vector3.ZERO,recorder)
	a.box("dark",Vector3(0,.0,.082),Vector3(.278,.158,.031),false,Vector3.ZERO,recorder)
	for s in [-1,1]:
		var p=Vector3(.069*s,.018,.112)
		a.beam("trim",p,p+Vector3.BACK*.015,.091,recorder,"p")
		a.beam("black",p+Vector3.BACK*.012,p+Vector3.BACK*.021,.049,recorder,"p")
	for i in 5:
		a.box("trim" if i!=0 else "red",Vector3(-.112+i*.055,.112,.031),Vector3(.042,.027,.049),false,Vector3.ZERO,recorder)
	tape_lamp=a.orb("hot",Vector3(-.118,.079,.105),Vector3(.031,.029,.018),Vector3.ZERO,recorder)
	a.beam("steel",Vector3(-.14,.079,0),Vector3(-.178,.349,-.084),.009,recorder)
	a.label(MetroText.t("ДЕЖУРНАЯ  /  04:17","OPERATOR  /  04:17"),Vector3(0,-.055,.099),.00036,0.,"fff1cb",true,recorder)
	a.light(tape_point+Vector3.UP*.326,"ff9952",.41,1.71,false,self)
	a.box("card",Vector3(9.651,1.557,-15.537),Vector3(1.02,1.27,.047))
	a.label(MetroText.t("ВНИМАНИЕ","WARNING"),Vector3(9.651,1.972,-15.497),.00186,0.,"641b13")
	a.box("sienna",Vector3(9.65,1.848,-15.496),Vector3(.879,.039,.037))
	a.label(MetroText.t("ПРИ ПАВОДКЕ\nОБЕСТОЧИТЬ\nОБА ПУТИ","IN A FLOOD\nCUT POWER TO\nBOTH TRACKS"),Vector3(9.651,1.529,-15.496),.00158,0.,"302923")
	a.label(MetroText.t("ГИДРОУЗЕЛ   Б-7","FLOODGATE   B-7"),Vector3(9.651,1.126,-15.497),.00122,0.,"342820")
	a.box("blue",Vector3(17.9,1.486,-40.978),Vector3(1.351,.79,.087))
	a.label(MetroText.t("НАБЕРЕЖНАЯ\n↑","RIVERSIDE\n↑"),Vector3(17.9,1.459,-40.921),.0026,0.,"e8e2c6")
	# A wall clock that stopped at the same time as the recorder.
	var hub=Vector3(11.942,2.38,-9.027)
	a.beam("dark",hub,hub-Vector3.BACK*.142,.863,null,"p")
	a.beam("card",hub,hub+Vector3.BACK*.018,.783,null,"p")
	for i in 12:
		var v=Vector3(sin(PI*i/6.),cos(PI*i/6.),0)
		a.beam("black",hub+v*.283+Vector3.BACK*.028,hub+v*.356+Vector3.BACK*.028,.018)
	a.beam("black",hub+Vector3.BACK*.04,hub+Vector3(.303,-.061,.041),.029)
	a.beam("red",hub+Vector3.BACK*.05,hub+Vector3(.174,-.135,.051),.043)
	for item in [[Vector3(13.127,.0,-16.327),0],[Vector3(16.344,.0,-38.67),1],[Vector3(13.067,6.01,-58.72),2],[Vector3(18.813,6.01,-78.912),1],[Vector3(13.305,6.01,-91.756),2]]:
		supply(item[0],item[1])
	a.flush()

func supply(p:Vector3,kind:int):
	var main=a.node(p+Vector3.UP*.402,self)
	main.rotation.y=a.rr(-.45,.38)
	var k="blue" if kind!=1 else "trim_c"
	a.box("wood",Vector3(0,-.227,0),Vector3(.847,.373,.537),false,Vector3.ZERO,main)
	a.box("iron",Vector3(0,-.047,0),Vector3(.88,.054,.559),false,Vector3.ZERO,main)
	for s in [-1,1]:
		a.box("iron",Vector3(.321*s,-.223,.012),Vector3(.062,.336,.557),false,Vector3.ZERO,main)
	var cap=a.node(Vector3(0,.139,.0),main)
	a.box(k,Vector3.ZERO,Vector3(.579,.271,.458),false,Vector3.ZERO,cap)
	a.box("dark",Vector3(0,.056,0),Vector3(.616,.043,.481),false,Vector3.ZERO,cap)
	a.box(k,Vector3(0,.091,0),Vector3(.606,.061,.46),false,Vector3.ZERO,cap)
	for s in [-1,1]:
		a.box("steel",Vector3(s*.183,.032,.243),Vector3(.041,.114,.021),false,Vector3.ZERO,cap)
		a.box("steel",Vector3(s*.103,.145,.0),Vector3(.031,.052,.044),false,Vector3.ZERO,cap)
	a.box("rubber",Vector3(0,.17,.0),Vector3(.237,.039,.043),false,Vector3.ZERO,cap)
	if kind!=0:
		a.box("shell",Vector3(0,-.037,.236),Vector3(.161,.052,.014),false,Vector3.ZERO,cap)
		a.box("shell",Vector3(0,-.037,.236),Vector3(.053,.151,.014),false,Vector3.ZERO,cap)
	if kind!=1:
		for i in 3:
			a.beam("gold",Vector3(-.279,.13,.099+i*.039),Vector3(-.137,.13,.099+i*.039),.031,cap)
	var led=a.orb("on",Vector3(.249,.126,.213),Vector3(.053,.045,.045),Vector3.ZERO,cap)
	a.light(Vector3(0,.44,.03),"9dd7b0",.42,1.92,false,main)
	a.collider(p+Vector3.UP*.337,Vector3(.837,.678,.571),main.basis)
	a.label([MetroText.t("ЗАПАС","AMMO"),MetroText.t("АПТЕЧКА","MEDKIT"),MetroText.t("СНАБЖЕНИЕ","SUPPLIES")][kind],Vector3(0,-.229,.286),.00152,0.,"f5e6ae",true,main)
	boxes.append([main,cap,led,kind,false])

func available(q,dist):
	var delta=q-game.cam.global_position
	return delta.length()<dist and delta.normalized().dot(-game.cam.global_basis.z)>.22

func process(dt):
	timer=maxf(0.,timer-dt)
	use_time=maxf(0.,use_time-dt)
	notice_time=maxf(0.,notice_time-dt)
	supply_sound=maxf(0.,supply_sound-dt)
	if game.stage==7:return
	var p=game.player.position
	selected=-1
	emergency=false
	if game.stage==0 and not played and abs(p.x)<1.86 and p.z< -8.13 and p.z> -13.46:
		game.hud.note=MetroText.t("[ E ]   Прослушать запись диспетчера","[ E ]   Play the operator’s recording")
		selected=-2
		tape_lamp.visible=sin(game.age*7.7)>.0
	if timer>0 and timer<5.4 and phase==1:
		phase=2
		game.hud.caption(MetroText.t("Я отключила Бакен. Резонаторы идут на гул.","I shut down the beacon. The resonators follow the hum."),5.1,MetroText.t("ДЕЖУРНАЯ   /   04:17","OPERATOR   /   04:17"))
	var total=0
	for i in 3:total+=game.mag[i]+game.reserve[i]
	for i in boxes.size():
		var b=boxes[i]
		var openbox=b[4]
		var shared=b[3]==0 and total<6 and use_time<=0.
		if openbox and not shared:continue
		# During the relay sequence keep the sightline to the creature clear.
		var facing=(b[0].position-game.cam.global_position).normalized().dot(-game.cam.global_basis.z)
		var clear=game.stage!=1 or facing>.78 or total<6
		if clear and available(b[0].position,2.81) and game.hud.note=="":
			game.hud.note="[ E ]   "+[MetroText.t("Взять патроны","Take ammo"),MetroText.t("Перевязать раны","Dress wounds"),MetroText.t("Взять припасы","Take supplies")][b[3]]
			selected=i
			emergency=shared
		b[2].visible=sin(game.age*4.86)>.0
	if total<1 and selected<0:
		game.hud.note=MetroText.t("[ E ]   Аварийный магазин","[ E ]   Emergency magazine")
		emergency=true
		selected=-3

func use():
	if use_time>0:return false
	if selected==-2 and not played:
		game.say("diary",MetroText.t("Состав 713 повис над рекой.","Train 713 is hanging over the river."),4.41,MetroText.t("ДЕЖУРНАЯ   /   04:17","OPERATOR   /   04:17"))
		timer=9.81
		phase=1
		played=true
		tape_lamp.visible=true
		return true
	if selected==-3:
		game.reserve[0]=10
		game.choose(0)
		game.start_reload()
		notify(MetroText.t("Аварийный запас   +10","Emergency ammo   +10"))
		use_time=1.5
		emergency_use=true
		return true
	if selected<0:return false
	var b=boxes[selected]
	if b[4] and not emergency:return false
	var kind=b[3]
	if kind==1 and game.health>=100.:
		notify(MetroText.t("Раны не требуют перевязки","No wounds to dress"))
		return true
	if kind!=1:
		game.reserve[0]+=10
		game.reserve[1]+=4
		game.reserve[2]+=22
	if kind!=0:
		game.health=minf(100.,game.health+41.)
		game.hud.wound=0.
	b[4]=true
	b[1].visible=false
	use_time=.76
	game.sound("load0",-8.,Vector3.ZERO,1.38)
	notify([MetroText.t("Патроны   +10   /   +4   /   +22","Ammo   +10   /   +4   /   +22"),MetroText.t("Раны перевязаны","Wounds dressed"),MetroText.t("Перевязка и патроны","First aid and ammo")][kind])
	print("SUPPLY ",selected," HP ",game.health," reserve ",game.reserve)
	selected=-1
	return true

func notify(s):
	notice=s
	notice_time=2.58

