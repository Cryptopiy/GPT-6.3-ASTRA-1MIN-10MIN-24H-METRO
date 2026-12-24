extends SceneTree
# Slow independent reference. Recreate every triangle from the current
# bone transforms and the actual imported mesh's skin bindings.
const Tracer=preload("res://skin_tree.gd")
const Rig=preload("res://anatomy.gd")
const Creature=preload("res://creature.gd")
var r:=RandomNumberGenerator.new()
var count:=0
var mismatches:=0
var warnings:=0
var max_error:=.0
var check_now:=true
var long_test:=false
var began:=0

func _initialize():
	begin.call_deferred()

func reference(rig)->Array:
	var all:=PackedVector3Array()
	var rest:=PackedVector3Array()
	var index:=PackedByteArray()
	var names:=[]
	for node in rig.skeleton.get_children():
		if not node is MeshInstance3D:continue
		var m:Mesh=node.mesh
		var skin:Skin=node.skin
		var mats:Array[Transform3D]=[]
		for i in skin.get_bind_count():
			var key:=skin.get_bind_name(i)
			var mat:Transform3D=rig.pose[key]
			mats.append(mat*skin.get_bind_pose(i))
		for j in m.get_surface_count():
			var data=m.surface_get_arrays(j)
			var p:PackedVector3Array=data[0]
			var b:PackedInt32Array=data[Mesh.ARRAY_BONES]
			var w:PackedFloat32Array=data[Mesh.ARRAY_WEIGHTS]
			var idx:PackedInt32Array=data[Mesh.ARRAY_INDEX]
			var deformed:=p.duplicate()
			for i in p.size():
				var v:=Vector3.ZERO
				var total:=.0
				for z in range(i*4,i*4+4):
					v+=mats[b[z]]*p[i]*w[z]
					total+=w[z]
				deformed[i]=v/total
			var key:String=m.surface_get_material(j).resource_name
			var slot:=names.find(key)
			if slot==-1:
				slot=names.size()
				names.append(key)
			var ids:=PackedByteArray()
			ids.resize(idx.size()/3)
			ids.fill(slot)
			index.append_array(ids)
			for i in idx:
				all.append(deformed[i])
				rest.append(p[i])
	var tree:=TriangleMesh.new()
	var ok:=tree.create_from_faces(Tracer.HIGH*all)
	assert(ok)
	return [tree,all,rest,index,names]

func compare(geo:Array,a:Vector3,b:Vector3,got:Dictionary):
	var hit:Dictionary=geo[0].intersect_segment(a*Tracer.SCALE,b*Tracer.SCALE)
	if hit:hit.position/=Tracer.SCALE
	if not hit.is_empty():count+=1
	if hit.is_empty() and got.is_empty():return
	if hit.is_empty()!=got.is_empty():
		mismatches+=1
		if mismatches<=4:print("DIFFERENT ",a," ",b," FULL ",hit," subset ",got.get("position","-"))
		return
	var f:int=hit.face_index
	var key:String=geo[4][geo[3][f]]
	var distance:float=hit.position.distance_to(got.position)
	max_error=maxf(max_error,distance)
	var pos:PackedVector3Array=geo[1]
	var original:PackedVector3Array=geo[2]
	var j:=f*3
	var alpha:=Geometry3D.get_triangle_barycentric_coords(hit.position,pos[j],pos[j+1],pos[j+2])
	var contact:=original[j]*alpha.x+original[j+1]*alpha.y+original[j+2]*alpha.z
	var error:float=got.rest.distance_to(contact)
	if distance>.003 or error>.008 or key!=String(got.tissue):
		warnings+=1
		if warnings<=6:print("DEVIATION at ",hit.position," tissue ",key,"/",got.tissue," distance ",snappedf(distance,.000001)," drift ",snappedf(error,.000001)," part ",got.part," flex ",got.blend)

func run_pose(rig,tree:Tracer,t:int):
	var target:Vector3=rig.pose.Spine.origin
	var radius:float=1.311 if rig.heavy else .755
	var start:=Time.get_ticks_usec()
	var geo:=reference(rig) if check_now else []
	var total:=(1800 if long_test else 320)
	var stats:=PackedFloat32Array()
	var times:=PackedFloat32Array()
	var hits:=0
	var flex:=0
	print("REF ",t," dt ",(Time.get_ticks_usec()-start)*.001)
	tree.transformed=0
	tree.traversed=0
	tree.tested=0
	for j in total:
		var theta:=r.randf_range(-PI,PI)
		var origin:=target+Vector3(sin(theta)*5.,r.randf_range(-.27,1.81),cos(theta)*5.)
		var point:=target+Vector3(r.randf_range(-radius,radius),r.randf_range(-.796,.789)*radius,r.randf_range(-radius,radius))
		var d:=origin.direction_to(point)
		var before:=Time.get_ticks_usec()
		var report:=tree.contact(rig,origin,d,12.,j+t*10000)
		var cost:=Time.get_ticks_usec()-before
		if report:
			hits+=1
			if report.blend:flex+=1
			stats.append(cost*.001)
		if check_now:compare(geo,origin,origin+d*12.,report)
		if j%4==0:
			var first:=Time.get_ticks_usec()
			for i in 10:
				var spread:Vector3=d+Vector3(r.randf_range(-.059,.059),r.randf_range(-.059,.059),r.randf_range(-.059,.059))
				tree.contact(rig,origin,spread.normalized(),12.,j+t*10000)
			times.append((cost+Time.get_ticks_usec()-first)*.001)
	stats.sort()
	times.sort()
	print("BENCH ",t," hits ",hits," flex ",flex," tested ",floori(tree.tested/(total*3.5))," traversed ",floori(tree.traversed/(total*3.5))," new ",floori(tree.transformed/(total*3.5))," one p50/95/max ",stats[stats.size()/2]," ",stats[floori(stats.size()*.95)]," ",stats[-1]," pump p50/95/max ",times[times.size()/2]," ",times[floori(times.size()*.95)]," ",times[-1])

func begin():
	began=Time.get_ticks_usec()
	var argv:=OS.get_cmdline_user_args()
	check_now=not argv.has("--speed")
	long_test=argv.has("--deep")
	r.seed=9601
	for i in 2:
		var c:=Creature.new()
		c.kind=i
		root.add_child(c)
		var rig:=Rig.new()
		c.add_child(rig)
		rig.init(c)
		var tree:=Tracer.new()
		var start:=Time.get_ticks_usec()
		if not tree.open(i):
			print("INDEX FAILURE")
			quit(1)
			return
		print("OPEN ",i," ",tree.data.first_pass,"/",tree.data.face_count," time ",(Time.get_ticks_usec()-start)*.001)
		for j in 3:
			c.phase=1.749
			c.pace=6.
			c.state=[c.CHASE,c.WINDUP,c.RECOVER][j]
			c.timer=[.0,.186,.942][j]
			rig.gait=.93 if j==0 else .19
			rig.move(.016)
			run_pose(rig,tree,i*3+j)
		if long_test:
			# Test posed geometry at the end of the actual attack arc,
			# when a wall a step behind us stops all backward motion.
			var toward:=Vector3(.0,.0,-1.558 if i==1 else -1.781)
			c.game={"loading":true,"player":{"global_position":toward,"cam":{"global_position":toward+Vector3.UP*1.624}}}
			c.attack_count=0
			c.maul.open=true
			c.maul.attempts=1
			c.maul.key=&"HandL" if i==0 else &"Jaw"
			c.state=c.WINDUP
			c.timer=.056 if i==0 else .0
			rig.gait=.0
			rig.breath=4.147
			rig.move(.016)
			run_pose(rig,tree,6+i)
			if not i:
				c.maul.open=false
				c.state=c.CHASE
				for stage in 2:
					c.hood.fold=[.463,1.][stage]
					c.rush=.824
					c.dip=-.628
					rig.move(.016)
					run_pose(rig,tree,8+stage)
		c.free()
	print("SKIN TRACE ",count," contacts. missing ",mismatches," varied ",warnings," peak ",max_error," total ",(Time.get_ticks_usec()-began)*.000001)
	quit(0 if mismatches==0 and warnings==0 and (count>500 or not check_now) and max_error<.0005 else 1)
