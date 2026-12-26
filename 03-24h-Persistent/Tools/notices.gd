extends SceneTree

# The metadata comes from the same Godot installation as the export.
func _initialize():
	var args:=OS.get_cmdline_user_args()
	if args.size()!=1 or not args[0].is_absolute_path() or not DirAccess.dir_exists_absolute(args[0]):
		quit(2)
		return
	var path:=args[0].path_join("Godot-LICENSE.txt")
	var target:=FileAccess.open(path,FileAccess.WRITE)
	if not target:
		quit(1)
		return
	target.store_line("ЗАТОН · Последний рейс / Zaton · Last Ferry")
	target.store_line("Godot Engine "+str(Engine.get_version_info().string))
	target.store_line("https://godotengine.org/license/\n")
	target.store_line(Engine.get_license_text())
	var records:=Engine.get_copyright_info()
	target.store_line("\nGODOT ENGINE COMPONENTS\n")
	for component in records:
		target.store_line(component.name)
		for subset in component.parts:
			target.store_line("  "+", ".join(subset.files))
			for line in subset.copyright:target.store_line("  Copyright "+line)
			target.store_line("  License: "+str(subset.license))
		target.store_line("")
	var licenses:=Engine.get_license_info()
	for key in licenses:
		target.store_line("=============================================================")
		target.store_line(str(key)+"\n")
		target.store_line(licenses[key]+"\n")
	target.flush()
	var ok:=target.get_error()==OK and target.get_length()>10000 and licenses.size()>0 and records.size()>0
	print("NOTICES ",records.size()," components, ",licenses.size()," licenses, ",target.get_length()," bytes")
	target.close()
	quit(0 if ok else 1)
