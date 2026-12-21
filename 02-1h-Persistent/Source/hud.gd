extends Control
var g
var current=0.
var line=""
var note=""
var time_left=0.
var detail=""
var wound=0.
var hit=0.
var cross=0.
var critical=false
var font:=SystemFont.new()
var heavy:=SystemFont.new()
var ink=Color("f1e7d4")
var amber=Color("ffc267")
var shade=Color("111515")
var mint=Color("9cc3c2")

func bind(game):
	g=game
	font.font_names=PackedStringArray(["Bahnschrift","Arial"])
	heavy.font_names=font.font_names
	heavy.font_weight=680
	mouse_filter=Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)

func caption(s:String,duration:float=4.8,small:String=""):
	line=s
	detail=small
	time_left=duration

func update(dt):
	current+=dt
	time_left=max(0.,time_left-dt)
	wound=max(0.,wound-dt*1.14)
	hit=max(0.,hit-dt)
	cross=max(0.,cross-dt*49.)
	queue_redraw()

func txt(s:String,x:float,y:float,pt:int,c:Color,center:bool=false,bold:bool=false):
	var f=heavy if bold else font
	var offset=f.get_string_size(s,HORIZONTAL_ALIGNMENT_LEFT,-1,pt).x*.5 if center else 0.
	var p=Vector2(x-offset,y)
	draw_string_outline(f,p+Vector2(1,2),s,HORIZONTAL_ALIGNMENT_LEFT,-1,pt,4,Color(.02,.028,.03,c.a*.66))
	draw_string(f,p,s,HORIZONTAL_ALIGNMENT_LEFT,-1,pt,c)

func bar(x,y,w,h,c):
	draw_rect(Rect2(x,y,w,h),c)

func _draw():
	if not g:return
	var center=Vector2(960,540)
	if wound>0:
		bar(0,0,1920,1080,Color(.72,.04,.021,.17*wound))
		draw_arc(center,182.,g.damage_direction-.39,g.damage_direction+.39,19,Color(.92,.146,.039,wound),5.,true)
	if is_instance_valid(g.field) and g.field.notice_time>0.:
		txt(g.field.notice,960,765,23,Color(amber,min(1.,g.field.notice_time*2.7)),true,true)
	if g.stats:txt(str(Engine.get_frames_per_second())+" FPS",1754,82,24,ink)
	if g.state!="play":
		bar(0,0,1920,1080,Color(.017,.027,.032,.58))
		var dead=g.state=="dead"
		var won=g.state=="won"
		txt(MetroText.t("Б А К Е Н     /     0 7","B E A C O N     /     0 7"),960,392,24,amber,true,true)
		txt(MetroText.t("СИГНАЛ ПРИНЯТ","SIGNAL RECEIVED") if won else (MetroText.t("СВЯЗЬ ПОТЕРЯНА","SIGNAL LOST") if dead else MetroText.t("ПАУЗА","PAUSED")),960,503,83,ink,true,true)
		bar(892,543,136,3,amber)
		if dead or won:
			var s=(MetroText.t("Катер забрал вас с причала.","The boat picked you up at the pier.") if won else MetroText.t("Вы погибли.","You died."))+MetroText.t("    Уничтожено тварей    ","    Creatures killed     ")+str(g.kills)
			txt(s,960,611,29,ink,true)
			var all=g.shot_count[0]+g.shot_count[1]+g.shot_count[2]
			var percent=roundi(100.*g.hit_shots/max(1.,all))
			txt(MetroText.t("%02d:%02d      /      %d выстрелов      /      %d%% попаданий","%02d:%02d      /      %d shots      /      %d%% accuracy") % [int(g.age)/60,int(g.age)%60,all,percent],960,665,24,mint,true)
			txt(MetroText.t("ENTER    /    Пройти снова           ESC    /    Выйти","ENTER    /    Play again           ESC    /    Quit"),960,732,25,ink,true)
		else:
			txt(MetroText.t("WASD   Ходьба       SHIFT   Бег       ЛКМ   Огонь       ПКМ   Прицел       1 / 2 / 3   Оружие","WASD   Move       SHIFT   Run       LMB   Fire       RMB   Aim       1 / 2 / 3   Weapons"),960,614,27,ink,true)
			txt(MetroText.t("R   Перезарядить       F   Фонарь       E   Действие       F11   Полный экран","R   Reload       F   Flashlight       E   Use       F11   Fullscreen"),960,666,25,ink,true)
			txt(MetroText.t("←  →   Мышь  %.1f       ↑  ↓   Громкость  %d%%       G   Графика   %s","←  →   Mouse  %.1f       ↑  ↓   Volume  %d%%       G   Graphics   %s") % [g.sens,g.volume,MetroText.t("Быстро","Fast") if g.economy else MetroText.t("Высоко","High")],960,739,25,mint,true)
			txt(MetroText.t("ESC    Продолжить           ENTER    Сначала           Q    Выйти","ESC    Resume           ENTER    Restart           Q    Quit"),960,826,25,amber,true)
		return
	if current<5.4:
		var alpha=smoothstep(.04,.75,current)*(1.-smoothstep(4.,5.4,current))
		txt(MetroText.t("О Т Л И В","L O W   T I D E"),88,125,54,Color(ink,alpha),false,true)
		txt(MetroText.t("БАКЕН  07   /   ПЕРВЫЙ ПУТЬ","BEACON  07   /   TRACK ONE"),91,163,22,Color(amber,alpha))
	if current>5.1 and g.stage<7:
		var a=min(1.,(current-5.1)*2.)
		if g.objective!="":
			bar(69,70,4,23,Color(amber,a))
			txt(g.objective,89,91,25,Color(ink,a*.91))
	if time_left>0.:
		var alpha=min(time_left*3.,1.)
		var width1=font.get_string_size(line,HORIZONTAL_ALIGNMENT_LEFT,-1,29).x+51.
		bar(960-width1*.5,867,width1,46,Color(.018,.021,.024,.386*alpha))
		if detail!="":txt(detail,960,857,22,Color(amber,alpha),true,true)
		txt(line,960,901,29,Color(ink,alpha),true)
	if current>6. and current<16. and g.player.position.z> -7. and not g.lamp.visible:
		txt(MetroText.t("F    Фонарь        1  2  3    Оружие        SHIFT    Бег","F    Flashlight        1  2  3    Weapons        SHIFT    Run"),960,1012,22,Color(ink,.76),true)
	if note!="":
		txt(note,960,686,29,amber,true,true)
	if g.stage==7:return
	var low=g.health<37.
	var danger=Color("fa693e") if low else ink
	bar(65,980,203,7,Color(.03,.033,.036,.86))
	bar(65,980,203*g.health/100.,7,danger)
	bar(66,944,22,6,danger)
	bar(74,936,6,22,danger)
	txt(str(int(g.health)),102,961,35,danger,false,true)
	if g.lamp.visible:txt(MetroText.t("ФОНАРЬ","LIGHT"),65,1024,17,amber,false,true)
	var mag=g.mag[g.weapon]
	var ammo_c=amber if mag>0 else Color("ff6745")
	txt("%02d" % mag,1722,991,60,ammo_c,false,true)
	txt("/  %02d" % g.reserve[g.weapon],1804,987,27,ink)
	txt([MetroText.t("ПИСТОЛЕТ","PISTOL"),MetroText.t("ДВУСТВОЛКА","SHOTGUN"),MetroText.t("АВТОМАТ","RIFLE")][g.weapon],1724,929,18,ink,false,true)
	if g.reload>0:
		bar(1724,1007,138*(1.-g.reload/g.load_times[g.weapon]),4,amber)
	elif mag==0:txt(MetroText.t("R    Перезарядить","R    Reload"),960,794,24,amber,true)
	var spread=5.+cross+([0.,11.,3.][g.weapon])*(1.-g.ads)
	if g.ads<.81:
		for i in 4:
			var v=Vector2.RIGHT.rotated(i*PI*.5)
			draw_line(center+v*spread,center+v*(spread+6.),Color(0,0,0,.62),4)
			draw_line(center+v*spread,center+v*(spread+6.),Color(ink,.85),2.)
	draw_circle(center,2.,ink)
	if hit>0.:
		for i in 4:
			var v=Vector2.RIGHT.rotated(PI*.25+i*PI*.5)
			draw_line(center+v*9.,center+v*18.,Color("ff8050") if critical else ink,3.)

