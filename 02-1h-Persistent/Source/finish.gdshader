shader_type canvas_item;
render_mode unshaded;
uniform sampler2D screen : hint_screen_texture, filter_linear, repeat_disable;
uniform float hurt = 0.;
uniform float darken = 0.;
uniform float fade = 0.;
uniform float mood = 0.;
uniform float amount = 0.085;
float hash12(vec2 p) {
	vec3 q=fract(vec3(p.xyx)*.1031);
	q+=dot(q,q.yzx+33.33);
	return fract((q.x+q.y)*q.z);
}
void fragment() {
	vec2 p=SCREEN_UV;
	vec2 o=(p-.5)*2.;
	float r=dot(o,o);
	vec2 pixel=SCREEN_PIXEL_SIZE;
	vec3 c=textureLod(screen,p,0.).rgb;
	vec3 detail=textureLod(screen,p+vec2(pixel.x,0.),0.).rgb+textureLod(screen,p-vec2(pixel.x,0.),0.).rgb+textureLod(screen,p+vec2(0.,pixel.y),0.).rgb+textureLod(screen,p-vec2(0.,pixel.y),0.).rgb;
	c+=clamp((c*4.-detail)*amount,vec3(-.044),vec3(.044));
	c=max(c,vec3(0.));
	float light=dot(c,vec3(.299,.587,.114));
	c=mix(vec3(light),c,.89+.07*mood);
	c=(c-.43)*1.088+.414;
	c += (1.-smoothstep(.03,.54,light))*vec3(.005,.012,.017);
	float vignette=1.-smoothstep(.145,2.37,r)*(.41+.17*darken);
	c*=vignette;
	float grain=hash12(FRAGCOORD.xy+fract(TIME)*1783.)-.5;
	c+=grain*.024;
	c=mix(c,vec3(.39,.034,.021),hurt*smoothstep(.04,1.43,r)*.6);
	COLOR=vec4(max(c,vec3(.003))*(1.-fade),1.);
}
