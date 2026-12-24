extends SceneTree

func _initialize():
	for name in ["zvonar","strizh"]:
		var model=load("res://art/"+name+".glb").instantiate()
		root.add_child(model)
		print(name)
		model.print_tree()
		var skel:Skeleton3D=model.find_children("*","Skeleton3D",true,false)[0]
		for idx in skel.get_bone_count():
			print(skel.get_bone_name(idx)," ",skel.get_bone_global_rest(idx))
		for node in model.find_children("*","MeshInstance3D",true,false):
			print(node.name," skin ",node.skin.resource_name)
			for i in node.mesh.get_surface_count():
				var a=node.mesh.surface_get_arrays(i)
				if i<1:
					var v0:Vector3=a[Mesh.ARRAY_VERTEX][0]
					print("Vertex ",v0," uv ",a[Mesh.ARRAY_TEX_UV][0]," 2 ",a[Mesh.ARRAY_TEX_UV2][0]," color ",a[Mesh.ARRAY_COLOR][0])
					var c:PackedColorArray=a[Mesh.ARRAY_COLOR]
					var mean=0.
					for j in c: mean+=j.g
					print("AO mean ",mean/c.size())
		model.free()
	quit()
