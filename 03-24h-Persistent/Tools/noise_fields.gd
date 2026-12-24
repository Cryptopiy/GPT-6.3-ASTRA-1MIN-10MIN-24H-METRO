extends SceneTree
# Offline scalar fields for the material shaders: corrosion, patchiness, turbulence, ripples.
func noise_map(seed:int, frequency:float, octaves:int, gain:float, type:int) -> Image:
	var noise:=FastNoiseLite.new()
	noise.seed=seed
	noise.frequency=frequency
	noise.noise_type=type
	noise.fractal_octaves=octaves
	noise.fractal_gain=gain
	noise.fractal_lacunarity=2.04
	noise.fractal_type=FastNoiseLite.FRACTAL_FBM
	return noise.get_seamless_image(1024,1024,false,false,.164,true)

func _initialize():
	var fields:=[
		noise_map(9214,.0042,7,.55,FastNoiseLite.TYPE_SIMPLEX_SMOOTH),
		noise_map(9843,.011,5,.65,FastNoiseLite.TYPE_PERLIN),
		noise_map(4628,.032,5,.48,FastNoiseLite.TYPE_SIMPLEX),
		noise_map(7103,.0033,6,.45,FastNoiseLite.TYPE_PERLIN)
	]
	var im:=Image.create(1024,1024,false,Image.FORMAT_RGBA8)
	for y in 1024:
		for x in 1024:
			im.set_pixel(x,y,Color(fields[0].get_pixel(x,y).r,fields[1].get_pixel(x,y).r,fields[2].get_pixel(x,y).r,fields[3].get_pixel(x,y).r))
	var err:=im.save_png("res://materials/fields.png")
	print("fields ",err)
	quit(err)
