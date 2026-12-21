extends Node
var fx={}
var hall
var radio
var limiter
var ambient
var heartbeat=.0
var step_cool=.0
var metal_timer=3.1
var rustle=2.1
var rng=RandomNumberGenerator.new()
var g

func init(game):
	g=game
	rng.seed=417
	var j=AudioServer.get_bus_index(MetroText.t("Окружение","Ambience"))
	if j<0:
		AudioServer.add_bus()
		j=AudioServer.bus_count-1
		AudioServer.set_bus_name(j,MetroText.t("Окружение","Ambience"))
		AudioServer.set_bus_send(j,"Master")
		hall=AudioEffectReverb.new()
		hall.room_size=.779
		hall.predelay_msec=61.
		hall.damping=.413
		hall.spread=.824
		hall.dry=1.
		hall.wet=.142
		AudioServer.add_bus_effect(j,hall)
		limiter=AudioEffectLimiter.new()
		limiter.ceiling_db=-.85
		limiter.threshold_db=-2.41
		limiter.soft_clip_db=.0
		limiter.soft_clip_ratio=4.
		AudioServer.add_bus_effect(0,limiter)
	else:
		hall=AudioServer.get_bus_effect(j,0)
	for key in ["shot0","shot1","shot2","load0","load1","load2","foot0","foot1","foot2","foot3","foot4","click","snarl","growl","fall","hurt","horn","first","dive","diary","echo","pier","end","after","gate","switch","relay","smack","impact","brass","tear","crash","power"]:
		fx[key]=load("res://sfx/"+key+".wav")

func tick(dt:float,day:float):
	if g.silent:return
	hall.wet=lerp(.176,.028,day)
	hall.room_size=lerp(.79,.481,day)
	heartbeat-=dt
	metal_timer-=dt
	rustle-=dt
	if g.health<=39. and heartbeat<=0. and g.stage<7:
		heartbeat=.69+g.health*.004
		g.sound("smack",-15.,Vector3.ZERO,.523)
	if metal_timer<=0. and g.stage<2:
		metal_timer=rng.randf_range(6.6,14.4)
		g.sound("brass",-16.,g.player.position+Vector3(rng.randf_range(-4.,4.),.2,-4.),rng.randf_range(.36,.79))
	if rustle<=0. and g.stage>=3 and g.stage<6:
		rustle=rng.randf_range(2.4,6.1)
		g.sound("foot4",-22.,g.player.position+Vector3(-5.,.3,-4.66),rng.randf_range(.54,.91))

