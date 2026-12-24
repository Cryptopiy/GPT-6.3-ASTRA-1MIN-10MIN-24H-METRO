extends SceneTree
func _initialize():
	for name in OS.get_cmdline_user_args():
		print("[",name,"]")
		var n:=ClassDB.instantiate(name) as Object
		if n:
			for prop in n.get_property_list():
				if prop.usage&PROPERTY_USAGE_STORAGE and prop.name!=&"script":
					print(prop.name," = ",n.get(prop.name))
			if n is Node: n.free()
	quit()
