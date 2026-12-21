shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, unshaded;
uniform sampler2D cloud : repeat_disable, filter_linear_mipmap;
uniform vec3 tint : source_color=vec3(.62,.67,.67);
uniform vec3 direction=vec3(1.7,1.,0.);
uniform float opacity=.29;
uniform float wind=.34;
uniform float width=1.6;
uniform float rate=.3;
varying float fade;
void vertex(){
	float f=fract(INSTANCE_CUSTOM.x+TIME*rate*INSTANCE_CUSTOM.y);
	vec3 pos=MODEL_MATRIX[3].xyz+direction*f;
	pos.x+=wind*sin(14.*f+INSTANCE_CUSTOM.x*6.28)*f;
	pos.z+=wind*cos(8.*f+INSTANCE_CUSTOM.w*6.28)*f;
	float span=width*(.19+1.28*f)*INSTANCE_CUSTOM.z;
	float r=INSTANCE_CUSTOM.w*6.28+f*.947;
	mat2 rot=mat2(vec2(cos(r),-sin(r)),vec2(sin(r),cos(r)));
	vec2 xy=rot*VERTEX.xy*span;
	vec3 world=pos+INV_VIEW_MATRIX[0].xyz*xy.x+INV_VIEW_MATRIX[1].xyz*xy.y;
	POSITION=PROJECTION_MATRIX*VIEW_MATRIX*vec4(world,1.);
	fade=smoothstep(.0,.21,f)*(1.-smoothstep(.36,1.,f));
}
void fragment(){
	float a=texture(cloud,UV).a;
	ALBEDO=tint;
	ALPHA=a*fade*opacity;
}
