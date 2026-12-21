extends Node
# In-engine event test independent of the route driver. No global OS input injection.
var g
var n=0
var finished=false
var initial=Vector3.ZERO
var results=[]
var old_yaw=0.
var wave_idx=0
var saved=false

func emit_key(k,pressed):
	var e=InputEventKey.new()
	e.keycode=k
	e.physical_keycode=k
	e.pressed=pressed
	Input.parse_input_event(e)
	Input.flush_buffered_events()

func key(k):
	emit_key(k,true)
	emit_key(k,false)

func mouse(btn,pressed):
	var e=InputEventMouseButton.new()
	e.pressed=pressed
	e.button_index=btn
	Input.parse_input_event(e)
	Input.flush_buffered_events()

func check(tag,ok):
	print("CONTROL ",tag," ", "OK" if ok else "FAILED")
	if not ok:results.append(tag)

func capture(name):
	if DisplayServer.get_name()=="headless":return
	for p in g.params:
		if p.begins_with("out="):
			var dest=p.right(-4).replace("\\","/")+"/"+name+".png"
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png(dest)

func tick():
	n+=1
	match n:
		35:
			initial=g.player.position
			old_yaw=g.yaw
			emit_key(KEY_W,true)
		69:
			check("W",g.player.position.z<initial.z-1.)
			emit_key(KEY_W,false)
			emit_key(KEY_D,true)
		91:
			check("D",g.player.position.x>initial.x+.5)
			emit_key(KEY_D,false)
			emit_key(KEY_A,true)
		126:
			check("A",g.player.position.x<initial.x+.17)
			emit_key(KEY_A,false)
			emit_key(KEY_S,true)
		170:
			check("S",g.player.position.z>initial.z-.27)
			emit_key(KEY_S,false)
			var m=InputEventMouseMotion.new()
			m.relative=Vector2(122,-28)
			m.screen_relative=m.relative
			Input.parse_input_event(m)
			Input.flush_buffered_events()
			key(KEY_F)
		182:
			check("LOOK",absf(g.yaw-old_yaw)>.14)
			check("F",g.lamp.visible)
			key(KEY_F)
			key(KEY_2)
		223:
			check("2",g.weapon==1)
			mouse(MOUSE_BUTTON_RIGHT,true)
		239:
			check("RMB",g.ads>.7)
			capture("aim_shotgun")
		244:
			mouse(MOUSE_BUTTON_LEFT,true)
		246:capture("fire")
		252:
			mouse(MOUSE_BUTTON_LEFT,false)
			mouse(MOUSE_BUTTON_RIGHT,false)
			check("SHOTGUN",g.mag[1]==1)
			key(KEY_R)
		271:check("R",g.reload>0.)
		385:
			check("RELOAD",g.mag[1]==2 and g.load_count[1]>0)
			key(KEY_3)
		419:
			check("3",g.weapon==2)
			mouse(MOUSE_BUTTON_LEFT,true)
		458:
			mouse(MOUSE_BUTTON_LEFT,false)
			check("BURST",g.shot_count[2]>=4)
			key(KEY_1)
		484:
			check("1",g.weapon==0)
			mouse(MOUSE_BUTTON_LEFT,true)
		522:
			mouse(MOUSE_BUTTON_LEFT,false)
			check("SEMI",g.shot_count[0]==1)
			key(KEY_ESCAPE)
		531:
			check("ESC",g.state=="pause")
			capture("pause")
		535:
			key(KEY_RIGHT)
			key(KEY_DOWN)
			key(KEY_G)
		540:
			check("PREFERENCES",g.economy and g.sens>1. and g.volume<90)
			key(KEY_LEFT)
			key(KEY_UP)
			key(KEY_G)
		547:
			key(KEY_ESCAPE)
		553:
			check("RESUME",g.state=="play")
			g.player.position=Vector3(0.,.35,-10.16)
			g.pitch=-.431
			g.yaw=.378
		569:key(KEY_E)
		575:
			check("RECORDER",g.field.played)
			capture("tape")
		580:
			g.player.position=Vector3(14.20,.04,-14.873)
			g.yaw=.686
			g.pitch=-.51
		601:key(KEY_E)
		613:
			check("SUPPLY",g.field.boxes[0][4])
			g.yaw=-.73
			g.pitch=-.15
			g.player.position=Vector3(15.,.021,-14.841)
		626:key(KEY_E)
		693:
			check("E",g.stage==1)
			check("AUTO_GLANCE",absf(g.yaw)<.211)
			capture("switch")
		728:
			g.health=25.
			g.player.position=Vector3(15.09,.025,-37.3)
			g.pitch=-.59
			g.yaw=-.73
		742:key(KEY_E)
		758:
			check("MEDKIT",g.health>25.)
			g.mag=[0,0,0]
			g.reserve=[0,0,0]
		803:key(KEY_E)
		819:
			check("EMERGENCY",g.reload>0.)
			mouse(MOUSE_BUTTON_WHEEL_UP,true)
			mouse(MOUSE_BUTTON_WHEEL_UP,false)
		824:
			check("WHEEL",g.weapon==1)
			key(KEY_F11)
		849:
			check("WINDOW",DisplayServer.window_get_mode()==DisplayServer.WINDOW_MODE_WINDOWED)
			key(KEY_F11)
		907:
			check("FULLSCREEN",DisplayServer.window_get_mode()==DisplayServer.WINDOW_MODE_FULLSCREEN)
			g.player.position=initial
			g.yaw=0.
			g.pitch=-.63
			g.choose(0)
			g.mag[0]=10
			g.reload=0.
		948:
			wave_idx=g.air.strike
			mouse(MOUSE_BUTTON_LEFT,true)
		954:
			mouse(MOUSE_BUTTON_LEFT,false)
			check("WATER",wave_idx!=g.air.strike)
		962:
			capture("splash_test")
		980:
			g.stage=6
			g.player.position=Vector3(14.98,6.03,-109.6)
			g.pitch=-.23
			g.yaw=.664
		994:key(KEY_E)
		1090:
			check("SIGNAL",g.stage==7)
			check("BRIDGE",absf(g.yaw+.294)<.054)
			capture("bridge_turn")
		1101:
			print("CONTROL TEST END ",results)
			get_tree().quit(0 if results.is_empty() else 11)

