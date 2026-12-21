shader_type spatial;
render_mode world_vertex_coords, cull_disabled;
uniform int effect_type=0;
uniform vec3 tint : source_color=vec3(1.);
varying float strength;
void vertex(){
	float seed=INSTANCE_CUSTOM.x;
	float speed=INSTANCE_CUSTOM.y;
	float phase=seed*6.2831853+TIME*speed;
	strength=1.;
	if(effect_type==0) {
		VERTEX.x+=sin(phase)*.31;
		VERTEX.z+=.24*cos(phase*1.482);
		VERTEX.y+=sin(.606*phase)*.26;
		strength=.45+.53*sin(phase);
	} else if(effect_type==1) {
		float f=fract(seed+.105*TIME*speed);
		VERTEX.x+=sin(phase*1.42)*.99+f*6.84;
		VERTEX.z+=cos(phase)*1.12;
		VERTEX.y+=7.76*(1.-f)+.52*sin(phase);
		strength=smoothstep(.01,.14,f)*(1.-smoothstep(.88,.995,f));
	} else if(effect_type==2){
		float f=fract(seed+.96*TIME*speed);
		VERTEX.y+=11.7*(1.-f);
		VERTEX.x+=1.46*f;
		strength=.67*(1.-smoothstep(.94,.999,f));
	} else if(effect_type==3){
		float f=fract(seed+1.23*TIME*speed);
		VERTEX.y-=f*f*2.47;
		VERTEX.x+=f*.16;
		strength=.87;
	}
}
void fragment(){
	ALBEDO=tint;
	METALLIC=.09;
	ROUGHNESS=.34;
	ALPHA=clamp(strength,0.,1.);
	if(effect_type==0){
		EMISSION=tint*.42;
		ALPHA*=.71;
	} else if(effect_type==2){
		ALPHA*=.29;
	} else if(effect_type==3){
		ALPHA*=.66;
	}
}
