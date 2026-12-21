shader_type spatial;
render_mode cull_disabled;
uniform sampler2D noise_tex : repeat_enable,filter_linear_mipmap;
uniform vec3 disturbances[6];
uniform float age;
varying vec3 world;
void vertex(){
	world=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
}
float path(vec3 ray, vec3 point){
	vec3 d=point-world;
	float facing=max(0.,dot(ray,normalize(d)));
	return (pow(facing,210.)*2.7+pow(facing,25.)*.39)/(1.+dot(d,d)*.031);
}
void fragment(){
	vec2 uv=world.xz;
	vec3 f=texture(noise_tex,uv*vec2(.34,.18)+vec2(.0,.038)*TIME).rgb-.5;
	vec3 g=texture(noise_tex,uv*vec2(.13,.74)+vec2(.04,-.054)*TIME).rgb-.5;
	float ring=distance(fract(uv*.78+.12),vec2(.52));
	float pulse=fract(TIME*.87+floor(uv.x*.78)*.42+floor(uv.y*.78)*.73);
	float rip=sin((ring-.52*pulse)*94.)*exp(-abs(ring-.52*pulse)*39.)*(1.-pulse);
	vec3 norm=normalize(vec3(f.x*.13+g.x*.144+.033*rip,1.,g.z*.08+f.y*.103+.041*rip));
	float froth=0.;
	for(int i=0;i<6;i++) {
		float t=age-disturbances[i].z;
		if(t>0. && t<1.17){
			vec2 local=uv-disturbances[i].xy;
			float len=length(local);
			float front=len-.07-t*1.42;
			float pulse_strength=exp(-abs(front)*14.)*(1.-smoothstep(.02,1.17,t));
			norm.xz+=local/max(.03,len)*sin(front*94.)*.49*pulse_strength;
			froth+=pulse_strength*(.17+.28*abs(g.x));
		}
	}
	norm=normalize(norm);
	NORMAL=(VIEW_MATRIX*vec4(norm,0.)).xyz;
	vec3 eye=normalize(CAMERA_POSITION_WORLD-world);
	vec3 refl=reflect(-eye,norm);
	float orange=path(refl,vec3(-3.88,2.32,7.31))+path(refl,vec3(-3.88,2.32,-3.1));
	float blue=path(refl,vec3(4.06,2.19,1.54))+path(refl,vec3(0.,3.38,-2.16));
	ALBEDO=vec3(.009,.021,.022)+f.xxx*.006;
	ROUGHNESS=.12+.08*f.b;
	METALLIC=.37;
	SPECULAR=.28;
	EMISSION=vec3(.84,.317,.043)*orange+vec3(.13,.298,.49)*blue+vec3(.26,.41,.62)*froth;
}
