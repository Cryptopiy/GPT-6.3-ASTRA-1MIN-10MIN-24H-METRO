extends SceneTree
## The crowns have a six-point curved blade on every petiole. At middle
## distances use a four-corner silhouette that retains the base, tip, local
## flutter and season of EVERY leaf, before the importer's remote LODs.
const OUT:="res://canopy/"
const Book=preload("res://paint_bake.gd")
var total:=0
var count:=0
var fine:=.0185

func bake(node:MeshInstance3D)->bool:
	var mesh:ArrayMesh=node.mesh
	if mesh.get_surface_count()!=1:return false
	var a:=mesh.surface_get_arrays(0)
	var pos:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
	var coords:PackedVector2Array=a[Mesh.ARRAY_TEX_UV]
	var season:PackedVector2Array=a[Mesh.ARRAY_TEX_UV2]
	var original:PackedInt32Array=a[Mesh.ARRAY_INDEX]
	if original.size()%12 or pos.size()*2!=original.size():return false
	var mid:=PackedInt32Array()
	var leaves:=0
	for i in range(0,original.size(),12):
		var corners:=[-1,-1,-1,-1]
		var uu:=coords[original[i]].x
		var lo:=uu
		for j in 12:lo=minf(lo,coords[original[i+j]].x)
		var visited:={}
		for j in 12:
			var id:=original[i+j]
			visited[id]=true
			var y:=season[id].x
			if y>.05 and y<.95:continue
			var key:=int(coords[id].x>lo+.02)+(2 if y>.95 else 0)
			corners[key]=id
		if visited.size()!=6 or -1 in corners:return false
		mid.append_array(PackedInt32Array([corners[0],corners[3],corners[2],corners[0],corners[1],corners[3]]))
		leaves+=1
	var lods=Book.lod_list(mesh,0,0)
	var limit:=fine*(.837 if String(node.name).begins_with("R") else 1.)
	for scale in lods:
		if limit>=scale or lods[scale].size()>=mid.size():return false
	lods[limit]=mid
	var media:=ArrayMesh.new()
	media.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a,[],lods)
	media.set_meta("blade_count",leaves)
	media.set_meta("source_shape",mesh.get_aabb())
	media.resource_name=node.name
	var path=OUT+String(node.name)+".res"
	if ResourceSaver.save(media,path,ResourceSaver.FLAG_COMPRESS)!=OK:return false
	print("BLADE ",node.name," curved ",leaves*4," intermediate ",leaves*2," at ",limit)
	total+=leaves
	count+=1
	return true

func _initialize():
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--span="):fine=arg.get_slice("=",1).to_float()
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT))
	for asset in ["sorbus","betula"]:
		var scene=load("res://art/"+asset+".glb").instantiate()
		for o in scene.find_children("*Leaves","MeshInstance3D",true,false):
			if not bake(o):
				push_error("Cannot trace the crown of "+o.name)
				scene.free()
				quit(1)
				return
		scene.free()
	print("BLADE ",count," trees ",total," blades")
	quit(0 if count==7 else 1)