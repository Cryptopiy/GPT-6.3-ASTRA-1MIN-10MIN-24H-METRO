extends SceneTree

# Convert a capture from street level into an octahedral map with the sky
# at the centre. This is a build tool, run once for each change of scenery.
const LOOK:=[Vector3.RIGHT,Vector3.LEFT,Vector3.UP,Vector3.DOWN,Vector3.BACK,Vector3.FORWARD]
const NORTH:=[Vector3.UP,Vector3.UP,Vector3.FORWARD,Vector3.BACK,Vector3.UP,Vector3.UP]
const SIZE:=640
var lookup:=PackedVector3Array()

func pick(d:Vector3)->int:
	var m:=d.abs()
	if m.x>=m.y and m.x>=m.z:return 0 if d.x>=.0 else 1
	if m.y>=m.z:return 2 if d.y>=.0 else 3
	return 4 if d.z>=.0 else 5

func build_table():
	lookup.resize(SIZE*SIZE)
	for j in SIZE:
		for i in SIZE:
			var u:=(float(i)+.5)*2./float(SIZE)-1.
			var v:=(float(j)+.5)*2./float(SIZE)-1.
			var d:=Vector3(u,1.-absf(u)-absf(v),v)
			if d.y<.0:
				d.x=signf(u)*(1.-absf(v))
				d.z=signf(v)*(1.-absf(u))
			var f:=pick(d)
			var tangent:Vector3=LOOK[f].cross(NORTH[f])
			var normal:float=d.dot(LOOK[f])
			lookup[j*SIZE+i]=Vector3(.5+.5*d.dot(tangent)/normal,.5-.5*d.dot(NORTH[f])/normal,f)

func project(source:String,index:int,at:Array)->int:
	var sides:Array[Image]=[]
	for k in 6:
		var frame:=Image.load_from_file(source+"/oct%02d_%d.png"%[index,k])
		if not frame or frame.is_empty():return ERR_FILE_NOT_FOUND
		sides.append(frame)
	var face:=float(sides[0].get_width())
	var result:=Image.create(SIZE,SIZE,false,Image.FORMAT_RGB8)
	for y in SIZE:
		for x in SIZE:
			var loc:=lookup[y*SIZE+x]
			var screen:=sides[int(loc.z)]
			var s:=clampf(loc.x*face-.5,.0,face-1.0001)
			var t:=clampf(loc.y*face-.5,.0,face-1.0001)
			var u:=int(s)
			var v:=int(t)
			var a:=screen.get_pixel(u,v).lerp(screen.get_pixel(u+1,v),s-u)
			var b:=screen.get_pixel(u,v+1).lerp(screen.get_pixel(u+1,v+1),s-u)
			result.set_pixel(x,y,a.lerp(b,t-v))
	var dest:=source+"/angle%02d.webp"%index
	var code:=result.save_webp(dest,true,.94)
	print("OCTAHEDRON ",index," ",at," ",dest," ",error_string(code))
	return code

func _initialize():
	var args:=OS.get_cmdline_user_args()
	if args.is_empty() or not FileAccess.file_exists(args[0]+"/survey.json"):
		printerr("Pass the street survey directory after --")
		quit(2)
		return
	var sites=JSON.parse_string(FileAccess.get_file_as_string(args[0]+"/survey.json"))
	build_table()
	for i in sites.size():
		if project(args[0],i,sites[i])!=OK:
			quit(1)
			return
	quit(0)
