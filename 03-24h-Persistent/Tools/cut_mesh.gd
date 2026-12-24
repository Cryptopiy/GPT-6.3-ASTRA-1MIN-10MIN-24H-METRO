extends SceneTree
# Extract the exact, imported level-zero vertex and skin data. All rigid
# and blended parts of each creature share one armature.
func _initialize():
	for p in ["zvonar","strizh"]:
		var bundle=load("res://art/"+p+".glb")
		var obj=bundle.instantiate()
		var skeleton:Skeleton3D=obj.find_children("*","Skeleton3D",true,false)[0]
		var names:=[]
		var pages:=[]
		var path:=ProjectSettings.globalize_path("res://../QA/"+p+"_shape")
		var dest:=FileAccess.open(path+".dat",FileAccess.WRITE)
		for item in skeleton.get_children():
			if not item is MeshInstance3D:continue
			var skin:Skin=item.skin
			var joints:=[]
			for i in skin.get_bind_count():
				assert(skin.get_bind_pose(i).basis.is_equal_approx(Basis.IDENTITY))
				joints.append(String(skin.get_bind_name(i)))
			if names.is_empty():names=joints
			assert(joints==names and item.transform.is_equal_approx(Transform3D.IDENTITY))
			var mesh:Mesh=item.mesh
			for i in mesh.get_surface_count():
				var data:=mesh.surface_get_arrays(i)
				var vertices:PackedVector3Array=data[Mesh.ARRAY_VERTEX]
				var bones:PackedInt32Array=data[Mesh.ARRAY_BONES]
				var weights:PackedFloat32Array=data[Mesh.ARRAY_WEIGHTS]
				var indices:PackedInt32Array=data[Mesh.ARRAY_INDEX]
				assert(bones.size()==4*vertices.size() and weights.size()==bones.size())
				for list in [vertices,bones,weights,indices]:dest.store_buffer(list.to_byte_array())
				pages.append([mesh.surface_get_material(i).resource_name,vertices.size(),indices.size()])
		dest.close()
		var book:=FileAccess.open(path+".json",FileAccess.WRITE)
		book.store_string(JSON.stringify({"bones":names,"surfaces":pages},"\t"))
		book.close()
		print("SKIN ",p," surfaces ",pages.size()," joints ",names.size())
		obj.free()
	quit()
