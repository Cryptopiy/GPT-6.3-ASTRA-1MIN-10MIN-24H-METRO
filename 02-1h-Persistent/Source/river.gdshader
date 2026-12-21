shader_type spatial;
render_mode cull_disabled, depth_draw_opaque;

uniform sampler2D wave_noise : repeat_enable, filter_linear_mipmap;
uniform float hour = 0.0;
uniform float shock = -1.;
varying vec3 world;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.)).xyz;
	float a = sin(dot(world.xz, vec2(.37, .98))+TIME*1.17);
	float b = sin(dot(world.xz, vec2(.89, -.412))-TIME*1.73);
	float c = sin(dot(world.xz, vec2(1.43, 2.61))+TIME*1.55);
	float height = a*.074+b*.037+c*.022;
	float dist=distance(world.xz,vec2(26.72,-150.));
	if (shock>0.) height+=.55*sin(dist*1.35-shock*7.)*exp(-abs(dist-shock*6.)*.37)*exp(-shock*.17);
	VERTEX.y += height;
	world.y += height;
}

void fragment() {
	vec2 xz=world.xz;
	vec3 a=texture(wave_noise, xz*vec2(.031,.084)+TIME*vec2(.005,.031)).rgb-.5;
	vec3 b=texture(wave_noise, xz*vec2(.11,.29)+TIME*vec2(.023,-.026)).rgb-.5;
	vec3 c=texture(wave_noise, xz*vec2(.018,.021)-TIME*vec2(.01,.012)).rgb-.5;
	float dx=.047*cos(dot(xz,vec2(.37,.98))+TIME*1.17)+.029*cos(dot(xz,vec2(.89,-.412))-TIME*1.73);
	vec3 n=normalize(vec3(a.x*.45+b.x*.416+c.y*.24+dx,1.,a.y*.98+b.y*.71+c.x*.381+b.z*.431));
	NORMAL = (VIEW_MATRIX * vec4(n,0.)).xyz;
	vec3 eye=normalize(CAMERA_POSITION_WORLD-world);
	vec3 reflect_dir=reflect(-eye,n);
	vec3 sun=normalize(vec3(.302,.143,-.94));
	float facing=max(0.,dot(reflect_dir,sun));
	float fres=pow(1.-clamp(dot(n,eye),0.,1.),4.);
	float sparkle=pow(facing,610.)*3.1+pow(facing,110.)*.36;
	float band=exp(-abs(reflect_dir.x-.302)*8.6);
	vec3 dusk=mix(vec3(.041,.059,.067),vec3(.39,.182,.062),hour);
	ALBEDO=mix(vec3(.012,.036,.039),vec3(.046,.044,.036),hour);
	METALLIC=.28;
	ROUGHNESS=.17+clamp(.021+b.z*.165,0.,.21);
	SPECULAR=.31;
	EMISSION=(vec3(.032,.05,.058)+fres*dusk*(.13+.47*band))*.65 + vec3(1.,.47,.118)*sparkle*hour*.62;
}
