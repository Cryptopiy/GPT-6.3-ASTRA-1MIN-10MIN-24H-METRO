extends RefCounted
# Small organic modelling library. Cross sections follow a continuous frame along each limb.
var art
var cache={}

func _init(kit):
	art=kit
	for item in [
		["hide","665967",.91,.56],["muscle","775454",.83,.74],
		["mucosa","962e28",.74,.61],["palate","42131a",.64,.64],
		["horn","e6cd9d",.86,.51],["pad","494049",.98,.49],
		["marrow","331f27",.84,.5],["socket","38242a",.94,.76]
	]:
		var mat=art.make_material(item[0],item[1],item[2],.034,"skin",.62,item[3])
		mat.cull_mode=BaseMaterial3D.CULL_DISABLED
		mat.uv1_world_triplanar=false
		mat.uv1_scale=Vector3.ONE*1.61
		mat.vertex_color_use_as_albedo=true
		mat.vertex_color_is_srgb=true
		mat.rim_enabled=true
		mat.rim=.067
		mat.rim_tint=.81
		mat.clearcoat_enabled=true
		mat.clearcoat=.21
		mat.clearcoat_roughness=.57
	var saliva=art.make_material("saliva","baa18d",.098,.23)
	saliva.albedo_color.a=.47
	saliva.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
	art.make_material("pupil","ff8f14",.26,.11,"",1.,1.,2.46)
	art.make_material("glint","ffdb8d",.25,.04,"",1.,1.,4.7)

func instance(key:String,m:String,parent:Node3D):
	var n=MeshInstance3D.new()
	n.mesh=cache[key]
	n.material_override=art.mat[m]
	parent.add_child(n)
	return n

func store_mesh(id:String,rows:Array,corners:int,tint:float,flip:bool=false):
	var st=SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in rows.size():
		var a=rows[i]
		var pre=rows[maxi(i-1,0)]
		var post=rows[mini(i+1,rows.size()-1)]
		for j in corners:
			var tangent=(a[(j+1)%corners]-a[(j+corners-1)%corners]).normalized()
			var axis=(post[j]-pre[j]).normalized()
			var norm=tangent.cross(axis).normalized()*( -1. if flip else 1.)
			var f=float(i)/max(1.,rows.size()-1)
			var g=.89+tint*(sin(j*3.2+i*.729)*.091+sin(j*7.4-i*.19)*.129-.22*pow(1.-f,2))
			st.set_color(Color(g,g,g))
			st.set_normal(norm)
			st.set_uv(Vector2(float(j)/corners,f))
			st.add_vertex(a[j])
	for i in range(rows.size()-1):
		for j in corners:
			var a=i*corners+j
			var b=i*corners+(j+1)%corners
			var c=a+corners
			var d=b+corners
			for idx in ([a,d,c,a,b,d] if flip else [a,c,d,a,d,b]):
				st.add_index(idx)
	st.generate_tangents()
	cache[id]=st.commit()

func cord(id:String,m:String,parent:Node3D,pts:Array,radii:Array,ridging:float=.026,corners:int=12,flat:float=1.):
	if cache.has(id):return instance(id,m,parent)
	var dense=[]
	var rad=[]
	for i in range(pts.size()-1):
		var p0=pts[max(0,i-1)]
		var p1=pts[i]
		var p2=pts[i+1]
		var p3=pts[min(pts.size()-1,i+2)]
		for j in 3:
			var f=j/3.
			dense.append(p1.cubic_interpolate(p2,p0,p3,f))
			rad.append(lerpf(radii[i],radii[i+1],f))
	dense.append(pts[-1])
	rad.append(radii[-1])
	var rows=[]
	var ref=Vector3.UP
	var initial=(pts[1]-pts[0]).normalized()
	if abs(initial.dot(ref))>.81:ref=Vector3.BACK
	for i in dense.size():
		var line=(dense[mini(i+1,dense.size()-1)]-dense[maxi(i-1,0)]).normalized()
		var right=ref.cross(line).normalized()
		var up=line.cross(right).normalized()
		ref=up
		var row=[]
		for j in corners:
			var t=TAU*float(j)/corners
			var detail=1.+ridging*(.66*sin(t*5.+i*.24)+.34*sin(t*7.-i*.31)+.16*cos(t*3.+i*.713))
			var loc=right*cos(t)+flat*up*sin(t)
			row.append(dense[i]+loc*rad[i]*detail)
		rows.append(row)
	store_mesh(id,rows,corners,.69)
	return instance(id,m,parent)

func shells(id:String,m:String,parent:Node3D,profile:Array,wrinkle:float,speed:float):
	if cache.has(id):return instance(id,m,parent)
	var rows=[]
	var corners=46
	for i in profile.size():
		var v=profile[i]
		var row=[]
		for j in corners:
			var a=TAU*float(j)/corners
			var small=sin(a*16.+i*.2)*.31+sin(a*7.+i*.31)*.39+sin(a*4.-i*.19)*.24
			var power=1.+small*wrinkle
			var x=cos(a)*v[1]*power*(1.+.11*sin(a))
			var y=v[3]+sin(a)*v[2]*power
			var z=v[0]+abs(cos(a))*.016+cos(a*3.+i*.121)*speed
			row.append(Vector3(x,y,z))
		rows.append(row)
	store_mesh(id,rows,corners,.69)
	return instance(id,m,parent)

func skull(h:Node3D,body:Node3D):
	shells("skull","hide",h,[
		[-.48,.06,.12,-.014],[-.32,.236,.241,.021],[-.13,.321,.362,.024],
		[.081,.411,.436,.017],[.153,.437,.461,.012],[.269,.418,.459,.021],
		[.342,.395,.463,.026],[.448,.347,.476,.017],[.513,.296,.456,.013],
		[.568,.284,.45,.013],[.584,.254,.446,.013]
	],.067,.016)
	shells("lips","muscle",h,[
		[.494,.312,.466,.015],[.529,.317,.473,.016],[.561,.298,.471,.018],
		[.593,.285,.464,.018],[.609,.264,.441,.012]
	],.059,.015)
	shells("mouth","mucosa",h,[
		[.574,.286,.457,.015],[.599,.287,.453,.012],[.628,.256,.429,.016],
		[.642,.244,.421,.009],[.64,.223,.412,.009],[.619,.216,.398,.008],
		[.564,.213,.385,.012],[.54,.21,.36,.006]
	],.081,.009)
	shells("inside","palate",h,[
		[.597,.224,.4,.004],[.512,.217,.364,0.],[.442,.19,.319,0.],
		[.416,.172,.252,.005],[.372,.164,.198,.006],[.294,.126,.156,.016],
		[.236,.091,.097,.012],[.162,.012,.018,.026]
	],.17,.003)
	cord("tongue","mucosa",h,[Vector3(0,-.116,.287),Vector3(-.011,-.239,.456),Vector3(.013,-.27,.553),Vector3(.046,-.279,.614),Vector3(.02,-.251,.65)],[.028,.105,.093,.076,.013],.149,14,.61)
	for i in 23:
		var t=TAU*i/23.
		var side=sin(t)
		var upper=cos(t)
		var reach=.094+.063*pow(abs(upper),1.6)+.024*sin(i*7.61)
		var p=Vector3(.219*side*(1.+.092*upper),.376*upper+.005,.597+.018*sin(3.*t))
		var dir=Vector3(-side*.91,-upper,0.).normalized()
		var v=Vector3(.004*cos(i*7.),.004*sin(i*3.),.045)
		var r=.032+.009*abs(upper)+.003*cos(i*9.36)
		var end=p+dir*reach+Vector3(.015*sin(5.*t),0.,.042)
		cord("fang"+str(i),"horn",h,[p-v*.6,p,p+v+dir*reach*.33,end.lerp(p,.24)+Vector3(0,0,.032),end],[r*.67,r,r*.79,r*.408,.0019],.056,9)
		var a=p-Vector3(0.,0.,.098)
		art.beam("horn",a,a+dir*.074+Vector3(0,0,.028),.039,h,"t")
	for t in [-1,1]:
		var sid=str(t)
		for j in 5:
			var p=Vector3(t*(.226+.046*j),.235-.113*j,.212)
			var q=Vector3(t*(.213+.027*j),.308-.119*j,.527)
			cord("fold"+sid+str(j),"muscle" if j%2 else "hide",h,[
				Vector3(t*.208,.119-j*.039,-.24),p*.93,p.lerp(q,.49)+Vector3(t*.043,.0,.01),q
			],[.045,.066,.049,.008],.131,10)
		for i in 4:
			var p=Vector3(t*(.341+.022*sin(i*.91)),.181-i*.103,.399)
			art.orb("socket",p,Vector3(.093,.116,.129),Vector3.ZERO,h)
			var spot=art.orb("pupil",p+Vector3(t*.009,.0,.052),Vector3(.054,.064,.043),Vector3.ZERO,h)
			var glint=art.orb("glint",p+Vector3(t*.008,.005,.071),Vector3(.023,.037,.019),Vector3.ZERO,h)
		for j in 3:
			var x=(.092+j*.045)*t
			var p=Vector3(x,.26-j*.042,.578)
			var q=Vector3(x*.92,-.27+j*.058,.563)
			art.beam("saliva",p,q,.004,h,"c")
	# The crest grows in a slight spiral above the head and back.
	for i in 6:
		var side=(i-2.5)*.064
		var p=Vector3(side,.432,i*-.194+.927)
		var q=p+Vector3(side*.4,.216+sin(i*.67)*.073,-.03)
		var r=q+Vector3(side*.59,.14,-.138)
		var tip=r+Vector3(side*.31,.016,-.198)
		cord("spine"+str(i),"horn",body,[p,q,r,tip],[.088,.063,.029,.003],.054,12)
		cord("socket"+str(i),"muscle",body,[p-Vector3.UP*.1,p.lerp(q,.24),q],[.098,.103,.057],.117,12)

func arm(side:int,front:bool,shoulder,elbow,wrist,ep:Vector3,wp:Vector3):
	var id=str(side)+str(front)
	var s=1. if front else .86
	var bow=Vector3(.084*side,.019,-.036)
	cord("upper"+id,"hide",shoulder,[ep*-.32,ep*.11,ep*.41+bow*.52,ep*.71+bow*.13,ep,ep*1.16],[.09*s,.262*s,.227*s,.192*s,.157*s,.092*s],.105,18)
	cord("lower"+id,"hide",elbow,[wp*-.11,wp*.12,wp*.28+bow*.52,wp*.48+bow*.34,wp*.76,wp,wp*1.085],[.137*s,.179*s,.169*s,.158*s,.112*s,.104*s,.029],.098,18)
	for j in 4:
		var t=j/3.
		var v=Vector3(side*(-.081+.062*j),.033,.099)
		cord("tendon"+id+str(j),"muscle" if j%2==0 else "pad",shoulder,[v+Vector3(0,.098,.039),ep*.35+v*1.46,ep*.64+v*1.38,ep+v*.78],[.023,.079*s,.061*s,.018],.126,9)
		cord("flex"+id+str(j),"muscle" if j%3==0 else "pad",elbow,[v*.39,wp*.25+v*1.16,wp*.619+v*1.19,wp+v*.71],[.036,.063*s,.039*s,.012],.11,9)
	for i in 4:
		var tx=(i-1.5)*.091*s
		var a=Vector3(tx*.74,.035,.043)
		var b=Vector3(tx*1.42,.006,.311-abs(tx)*.44)
		var c=b+Vector3(tx*.31,-.057,.059)
		var tip=c+Vector3(tx*.07,-.096,.061)
		cord("finger"+id+str(i),"hide",wrist,[a,a.lerp(b,.31)+Vector3(0,.039,.037),b,c],[.063*s,.056*s,.052*s,.037*s],.124,10)
		cord("claw"+id+str(i),"horn",wrist,[c-Vector3(0,.002,.023),c+Vector3(0,-.017,.041),tip],[.036*s,.032*s,.0023],.069,8)


func merge_parts(n:Node3D,path:String):
	# Collapse the rigid details belonging to each joint into one surface per material.
	var groups={}
	var order=0
	for child in n.get_children():
		if child is MeshInstance3D:
			var k=child.material_override
			if not groups.has(k):groups[k]=[]
			groups[k].append(child)
		elif child is Node3D:
			merge_parts(child,path+"_"+str(order))
			order+=1
	for k in groups:
		var list=groups[k]
		if list.size()<2:continue
		var token=path+str(k.get_instance_id())
		if not cache.has(token):
			var st=SurfaceTool.new()
			st.begin(Mesh.PRIMITIVE_TRIANGLES)
			for mesh in list:
				st.append_from(mesh.mesh,0,mesh.transform)
			cache[token]=st.commit()
		var result=MeshInstance3D.new()
		result.mesh=cache[token]
		result.material_override=k
		n.add_child(result)
		for mesh in list:mesh.free()

