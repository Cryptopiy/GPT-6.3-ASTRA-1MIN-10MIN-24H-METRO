shader_type sky;
uniform sampler2D clouds : source_color, filter_linear_mipmap, repeat_enable;
uniform float hour=0.;
void sky() {
	vec3 d=EYEDIR;
	float az=atan(d.x,-d.z);
	float elev=asin(clamp(d.y,-1.,1.));
	float u=.5+(az-.307)/3.14159265;
	u=1.-abs(1.-mod(u,2.));
	vec2 uv=vec2(u,clamp(.936-elev*.924,.009,.99));
	vec3 painted=texture(clouds,uv).rgb;
	vec3 sunlight=normalize(vec3(.302,.143,-.94));
	float angle=distance(d,sunlight);
	float luma=dot(painted,vec3(.299,.587,.114));
	vec3 storm=mix(vec3(.081,.121,.156),vec3(.613,.681,.731),pow(luma,.66));
	vec3 warm=painted*1.07+vec3(.039,.017,.024);
	vec3 base=mix(storm,warm,hour);
	float haze=1.-smoothstep(-.017,.18,elev);
	base=mix(base,mix(vec3(.52,.56,.58),vec3(.89,.46,.217),hour),haze*.42);
	vec3 flare=vec3(1.,.447,.134)*(.019/(.018+angle*angle*3.5)+.011/(.044+angle*angle*14.));
	float sun=1.-smoothstep(.0175,.021,angle);
	base+=hour*(flare+sun*vec3(5.4,3.98,2.45));
	if(elev<-.025)base*=mix(.12,1.,smoothstep(-.25,-.025,elev));
	COLOR=base;
}
