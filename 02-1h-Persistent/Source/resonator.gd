extends CharacterBody3D
# The resonator faces its local +Z, the head leads a sinuous gait.
var art
var game
var chest:Node3D
var head:Node3D
var tail=[]
var legs=[]
var hp=100.
var active=false
var corpse=false
var age=0.
var anim=0.
var speed=3.92
var stagger=0.
var timer=0.
var cool=1.5
var lunge=0.
var call_time=0.
var death_time=0.
var offset=0.
var alerted=false
var target:Vector3
var path=PackedVector3Array()
var attack_vector:=Vector3.ZERO
var path_time=0.
var pool
var rush=false
var strike=false
var voice_time=1.
var claw_timer=.2

func ell(k,p,d,n,r=Vector3.ZERO):
	return art.orb(k,p,d,r,n)
func rod(k,p,q,d,n,t="s",z=0.):
	return art.beam(k,p,q,d,n,t,z)
func pivot(p,n):
	return art.node(p,n)

func form(owner_game,p:Vector3,vitality:float,vel:float):
	game=owner_game
	art=game.level
	hp=vitality
	speed=vel
	position=p
	collision_layer=2
	collision_mask=1
	floor_snap_length=.45
	var s=CollisionShape3D.new()
	var shape=CapsuleShape3D.new()
	shape.radius=.51
	shape.height=1.69
	s.shape=shape
	s.position.y=.87
	add_child(s)
	offset=art.rr(-2.,2.)
	anim=offset
	chest=pivot(Vector3(0,1.02,0),self)
	ell("skin",Vector3(0,.026,-.049),Vector3(1.13,.97,1.88),chest)
	ell("sinew",Vector3(0,-.116,.132),Vector3(.746,.741,1.42),chest)
	ell("ridge",Vector3(0,.22,-.27),Vector3(.72,.633,1.56),chest)
	ell("skin",Vector3(0,-.13,-.85),Vector3(.87,.75,.93),chest)
	for i in 7:
		var j=i/7.
		var size=sin(j*3.1)
		ell("ridge",Vector3(0,.052-.07*j,.24-1.11*j),Vector3(1.052+.127*size,.982+.069*size,.188),chest,Vector3(-.25,0,0))
		ell("sinew",Vector3(0,.05,.22-1.11*j),Vector3(1.018+.12*size,.943+.102*size,.134),chest,Vector3(-.19,0,0))
	# Horizontal tendons and the paired high scapulae.
	for t in [-1,1]:
		ell("skin",Vector3(.452*t,.116,.269),Vector3(.61,.819,.83),chest,Vector3(.25,0,.53*t))
		ell("ridge",Vector3(.47*t,.324,.254),Vector3(.383,.614,.646),chest,Vector3(.42,.12*t,.72*t))
		rod("skin",Vector3(.58*t,.26,.602),Vector3(.27*t,.11,-.72),.342,chest)
	# Collar, the oval throat and its alternating teeth.
	head=pivot(Vector3(0,.14,.735),chest)
	game.anatomy.skull(head,chest)
	# Forearms and heels form separate hinge chains.
	for front in [true,false]:
		for t in [-1,1]:
			var shoulder=pivot(Vector3(t*(.492 if front else .329),.142 if front else -.031,.339 if front else -.732),chest)
			var elbow_p=Vector3(t*.363,-.445,.13) if front else Vector3(t*.144,-.388,.282)
			var elbow=pivot(elbow_p,shoulder)
			var wrist_p=Vector3(t*.104,-.591,.536) if front else Vector3(t*.038,-.479,-.209)
			var wrist=pivot(wrist_p,elbow)
			var w=.49 if front else .428
			ell("skin",Vector3.ZERO,Vector3(w,w,w),shoulder)
			ell("ridge",Vector3.ZERO,Vector3(w*.74,w*.77,w*.75),elbow)
			ell("skin",Vector3(0,.005,.087),Vector3(w*.778,.219,w*.839),wrist)
			game.anatomy.arm(t,front,shoulder,elbow,wrist,elbow_p,wrist_p)
			legs.append([shoulder,elbow,wrist,t,front])
	var joint=chest
	for j in 11:
		joint=pivot(Vector3(0,-.105,-.948) if j==0 else Vector3(0,0,-.222),joint)
		var d=.43*(1.-j/11.)+.026
		ell("skin",Vector3(0,0,-.123),Vector3(d,d,.49 if j<9 else .334),joint)
		tail.append(joint)
	game.anatomy.merge_parts(chest,"torso")

func aim_at(p:Vector3,speed_factor:float):
	var diff=p-global_position
	var desired=atan2(diff.x,diff.z)
	rotation.y=lerp_angle(rotation.y,desired,speed_factor)

func animate(dt:float,running:float):
	anim+=dt*(2.15+running*8.74)
	var a=sin(anim)
	var flinch=clamp(stagger*5.,0.,1.)
	var wind=sin(clamp(lunge/.85,0.,1.)*PI)
	var charge=sin(clamp((.85-lunge)/.31,0.,1.)*PI) if lunge>0. else 0.
	chest.position.y=1.038+.037*sin(age*4.)+.086*abs(a)*running+.431*wind-.136*flinch-.263*charge
	chest.rotation.x=-.344*wind+.079*a*running+.28*charge-.32*flinch
	chest.rotation.y=.087*a*running+.28*flinch
	chest.rotation.z=.074*cos(anim)*running+.14*flinch
	head.rotation.z=.069*cos(age*4.83)+flinch*.24
	head.rotation.x=.066*sin(age*4.8)-.115*wind
	head.scale.y=.935+.121*sin(age*4.)+.183*wind-.09*charge
	head.rotation.y=.27*flinch+.046*cos(age*3.86)
	head.position.z=.74+wind*.134-.073*charge
	for j in legs:
		var t=j[3]*(1 if j[4] else -1)
		var phase=sin(anim)*t
		var b=cos(anim)*t
		j[0].rotation.x=phase*running*.49+(.59*wind if j[4] else -.26*wind)
		j[0].rotation.z=j[3]*(.09*sin(age*2.7)+(.63*wind if j[4] else 0.))
		j[1].rotation.x=-max(0.,b)*.65*running-.79*wind if j[4] else max(0.,b)*.65*running
		j[2].rotation.x=.055+max(0.,b)*.236-.19*wind-j[0].rotation.x*.5
		j[2].position.y=(-.591 if j[4] else -.479)+running*.111*max(0.,b)
	for i in tail.size():
		tail[i].rotation.y=.119*sin(age*4.1-.58*i)+.052
		tail[i].rotation.x=-.23 if i==0 else .055+.046*sin(age*3.3-.67*i)

func hurt(amount:float,point:Vector3):
	if corpse:return
	hp-=amount
	if stagger<=.018:stagger=.17
	if hp<=0:
		corpse=true
		collision_layer=0
		velocity=Vector3.ZERO
		game.killed(self)
		pool=art.piece("q","gore",Vector3(0,.025,0),Vector3(.36,.36,1.),Basis(Vector3.RIGHT,-PI/2.),self)
	elif voice_time<0:
		game.sound("hurt",-6.,global_position)
		voice_time=.51

func update(dt:float):
	if corpse:
		if death_time<2.8:
			death_time+=dt
			var a=1.-pow(max(0.,1.-death_time*1.69),3.)
			chest.position.y=lerp(chest.position.y,.364,dt*9.)
			chest.rotation.z=lerp(chest.rotation.z,1.56,a*.33)
			chest.rotation.x=lerp(chest.rotation.x,.186,dt*6.)
			chest.position.z=lerp(chest.position.z,-.37,dt*8.)
			if pool:pool.scale=Vector3(1.34+.54*death_time,1.4+.49*death_time,1.)
		return
	age+=dt
	stagger=max(0.,stagger-dt)
	voice_time-=dt
	if not active:
		animate(dt,.94 if rush else 0.)
		return
	timer+=dt
	cool-=dt
	aim_at(game.player.position,min(1.,dt*10.4))
	var d=game.player.position-position
	var dist=Vector2(d.x,d.z).length()
	var dir=Vector3(d.x,0,d.z).normalized()
	var goal=dir*speed
	if dist<1.53:goal=-dir*min(3.2,(1.53-dist)*5.3)
	if game.player.position.x<10.75 and position.x>10. and position.z> -42.:
		var steer=Vector3(14.26,0.,-13.53) if position.z< -14.35 else Vector3(6.,0.,-13.49)
		goal=Vector3(steer.x-position.x,0.,steer.z-position.z).normalized()*speed
	if game.player.position.x<4.2 and position.x>4. and position.x<10.:
		goal=Vector3(1.-position.x,0.,-13.49-position.z).normalized()*speed
	if dist<3.36 and lunge<=0. and cool<=0. and abs(d.y)<1.9:
		lunge=.85
		attack_vector=dir
		cool=2.15
		strike=false
		game.sound("snarl",-3.,position)
	if lunge>0:
		lunge-=dt
		goal=Vector3.ZERO
		if lunge<.56 and lunge>.26:
			goal=attack_vector*min(8.7,max(0.,dist-1.21)*10.)
			if not strike and dist<2.48 and abs(d.y)<1.45 and game.query(head.global_position,game.cam.global_position).is_empty():
				game.injury(19. if speed<4.2 else 23.,position)
				strike=true
		elif lunge<.21:
			goal=-dir*1.61
	else:
		if dist>3.64 and position.z< -56. and game.player.position.z< -55.:
			path_time-=dt
			if path_time<0.:
				path=game.find_path(position,game.player.position)
				path_time=.45
			while path.size()>0 and path[0].distance_to(position)<.94:
				path.remove_at(0)
			if path.size()>0:
				var delta=path[0]-position
				goal=Vector3(delta.x,0,delta.z).normalized()*speed
		for other in game.enemies:
			if other==self or other.corpse:continue
			var sep=position-other.position
			if sep.length()<1.77:
				goal+=sep.normalized()*(1.77-sep.length())*3.86
	if stagger>.083:goal*=.17
	velocity.x=goal.x
	velocity.z=goal.z
	velocity.y=velocity.y-21.*dt if not is_on_floor() else -.91
	move_and_slide()
	animate(dt,min(1.,goal.length()/3.5))
	claw_timer-=dt
	if goal.length()>1.4 and claw_timer<=0. and dist<18.:
		claw_timer=.28+art.rr(-.047,.031)
		game.sound("foot"+str(art.rng.randi_range(0,2)),-10.,position,art.rr(.57,.84))
	call_time-=dt
	if call_time<=0 and dist>3:
		call_time=art.rr(1.8,3.8)
		game.sound("growl",-2.,position)

