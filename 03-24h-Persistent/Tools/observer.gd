extends SceneTree
var root_scene
var connected:=false
func _initialize():
	root_scene=load("res://main.tscn").instantiate()
	root.add_child.call_deferred(root_scene)
	physics_frame.connect(bind_trial)
func bind_trial():
	if not root_scene.delivered or connected:return
	var d=root_scene.session.qa
	d.mode="pack"
	d.berthing=self
	connected=true
	physics_frame.disconnect(bind_trial)

# START


## Offline district reflection survey. Capture the street without the
## object whose glazing will receive it. All matrices are in world space.
const LOOK:=[Vector3.RIGHT,Vector3.LEFT,Vector3.UP,Vector3.DOWN,Vector3.BACK,Vector3.FORWARD]
const NORTH:=[Vector3.UP,Vector3.UP,Vector3.FORWARD,Vector3.BACK,Vector3.UP,Vector3.UP]
const RES:=384
var eyes:=[]
var lens:Camera3D
var cube:SubViewport
var count:=0
var view:=0
var step:=0
var done:=false
var records:=[]
var cars:=0

func create(t):
	var w=t.game.world
	var g=t.game
	g.wave=4
	g.set_stage(g.COURT)
	g.hud.visible=false
	t.p.arms.visible=false
	for car in w.wrecks.fleet:
		eyes.append(car.to_global(Vector3(0,1.161,.0)))
	cars=eyes.size()
	for bus in w.transit.fleet:
		eyes.append(bus.to_global(Vector3(.0,2.273,.163)))
	if t.trace_preset=="debug":
		eyes=[eyes[1],eyes[4]]
	cube=SubViewport.new()
	cube.size=Vector2i(RES,RES)
	cube.render_target_update_mode=SubViewport.UPDATE_ALWAYS
	cube.disable_3d=false
	g.add_child(cube)
	lens=Camera3D.new()
	cube.add_child(lens)
	lens.cull_mask=3
	lens.fov=90.
	lens.near=.042
	lens.far=318.
	lens.current=true
	DirAccess.make_dir_recursive_absolute(t.out)

func tick(t):
	if done:return
	if t.frame==1:create(t)
	if count>=eyes.size():
		var file=FileAccess.open(t.out+"/survey.json",FileAccess.WRITE)
		file.store_string(JSON.stringify(records))
		file.close()
		done=true
		t.done(true,"district observer")
		return
	var w=t.game.world
	var pt:Vector3=eyes[count]
	t.p.position=Vector3(pt.x,7.757,pt.z)
	t.p.velocity=Vector3.ZERO
	w.wrecks.visible=count>=cars
	w.transit.visible=count<cars
	if step==0:
		lens.look_at_from_position(pt,pt+LOOK[view],NORTH[view])
		if view==0:
			records.append([pt.x,pt.y,pt.z])
			print("SITE ",count," / ",eyes.size()," ",pt)
	step+=1
	if step< (17 if view==0 else 5):return
	var id:="oct%02d_%d"%[count,view]
	step=0
	view+=1
	if view==6:
		count+=1
		view=0
	await RenderingServer.frame_post_draw
	var img:=cube.get_texture().get_image()
	if img==null or img.save_png(t.out+"/"+id+".png")!=OK:
		t.done(false,"image "+id)
