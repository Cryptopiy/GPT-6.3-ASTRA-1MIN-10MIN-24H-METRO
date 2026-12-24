extends SceneTree
func _initialize():
	for x in [AudioEffectReverb.new(),AudioEffectLimiter.new()]:
		for item in x.get_property_list():
			if item.usage & PROPERTY_USAGE_STORAGE:print(item.name)
	quit()
