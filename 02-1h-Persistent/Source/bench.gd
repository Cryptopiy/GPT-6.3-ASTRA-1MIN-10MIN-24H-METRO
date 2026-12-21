extends Node
var prev=0
var drawn=0
var draws=0
var active_frames=0
func _ready():
	RenderingServer.frame_post_draw.connect(count_render)
func count_render():
	var count=RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)
	drawn+=1
	draws+=count
	if count>0:active_frames+=1
var elapsed=[]
var bystage={}
var g
var frame_idx=0
var summaries=false

func _process(dt):
	frame_idx+=1
	var now=Time.get_ticks_usec()
	if frame_idx>71 and prev>0 and not summaries:
		var frame_ms=(now-prev)*.001
		elapsed.append(frame_ms)
		if not bystage.has(g.stage):bystage[g.stage]=[]
		bystage[g.stage].append(frame_ms)
	prev=now
	if g.state=="won" and not summaries:
		summaries=true
		for k in bystage:
			stats(bystage[k],str(k))
		stats(elapsed,"whole")
		print("BENCH GPU submitted=",drawn," active=",active_frames," mean_draw_calls=",int(draws/max(1,drawn))," viewport=",get_viewport().get_texture().get_size()," scale=",get_viewport().scaling_3d_scale)

func stats(times,name):
	var count=times.size()
	if count<2:return
	times.sort()
	var sum=0.
	var slow=0
	for v in times:
		sum+=v
		if v>16.667:slow+=1
	print("BENCH ",name," frames=",count," t=",snappedf(sum*.001,.1)," avg_fps=",snappedf(1000.*count/sum,.1)," med_ms=",snappedf(times[int(count*.5)],.01)," p95_ms=",snappedf(times[int(count*.95)],.01)," p99_ms=",snappedf(times[int(count*.99)],.01)," over_16.67ms=",slow)

