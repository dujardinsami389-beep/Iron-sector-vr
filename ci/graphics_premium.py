from pathlib import Path
import math, struct, zlib, random
base=Path("game")
art=base/"premium_art"
art.mkdir(exist_ok=True)
# Original seamless close-up material maps, deterministic and self-contained.
n=1024
def write_png(path,data):
    def chunk(tag,body):
        return struct.pack(">I",len(body))+tag+body+struct.pack(">I",zlib.crc32(tag+body)&0xffffffff)
    rows=b"".join(b"\0"+data[i*n*3:(i+1)*n*3] for i in range(n))
    path.write_bytes(b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",n,n,8,2,0,0,0))+chunk(b"IDAT",zlib.compress(rows,6))+chunk(b"IEND",b""))
rng=random.Random(310)
for kind in ["leather","carbon","brushed"]:
    color=bytearray();normal=bytearray()
    for y in range(n):
        for x in range(n):
            u=x*math.tau/n;v=y*math.tau/n
            if kind=="carbon":
                stripe=math.sin(64*u if (x//(n//32)+y//(n//32))%2 else 64*v)
                g=0.76+0.12*stripe+0.04*math.sin(32*(u+v))
                dx=0.10*math.cos(64*u);dy=0.10*math.cos(64*v)
            elif kind=="leather":
                g=0.85+0.07*math.sin(37*u+math.sin(17*v))*math.sin(41*v+math.cos(23*u))+0.03*rng.random()
                dx=0.12*math.sin(37*u+math.sin(17*v));dy=0.12*math.cos(41*v+math.cos(23*u))
            else:
                g=0.88+0.07*math.sin(128*v)+0.02*rng.random()
                dx=0.0;dy=0.09*math.cos(128*v)
            c=int(max(0,min(255,g*255)))
            color.extend((c,c,c))
            mag=math.sqrt(dx*dx+dy*dy+1)
            normal.extend((int(127.5+127.5*dx/mag),int(127.5+127.5*dy/mag),int(127.5+127.5/mag)))
    write_png(art/(kind+"_color.png"),color)
    write_png(art/(kind+"_normal.png"),normal)
p=base/"main.gd"
s=p.read_text()
def replace(old,new):
    global s
    if s.count(old)!=1: raise RuntimeError("Graphics anchor: "+repr(old[:100]))
    s=s.replace(old,new,1)
replace("var car_recharging := false","""var car_recharging := false
var graphics_quality := 2
const GRAPHICS_NAMES := ["FLUIDE","HAUT","ULTRA"]
var graphics_probes: Array[ReflectionProbe] = []
var graphics_environment: Environment
var graphics_sun: DirectionalLight3D
var graphics_sky: Sky""")
replace("func build_world() -> void:","""func premium_material(m: StandardMaterial3D, kind: String, tile: float, strength: float) -> void:
	m.albedo_texture = load("res://premium_art/"+kind+"_color.png") as Texture2D
	m.normal_enabled = true
	m.normal_texture = load("res://premium_art/"+kind+"_normal.png") as Texture2D
	m.normal_scale = strength
	m.uv1_scale = Vector3(tile,tile,tile)
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC

func premium_probe(pos: Vector3, dimensions: Vector3) -> void:
	var probe := ReflectionProbe.new()
	probe.size = dimensions
	probe.update_mode = ReflectionProbe.UPDATE_ONCE
	probe.intensity = 0.8
	probe.enable_shadows = false
	probe.box_projection = true
	add_child(probe)
	probe.position = pos
	graphics_probes.append(probe)

func graphics_apply(save: bool = true) -> void:
	graphics_quality = clampi(graphics_quality,0,2)
	get_viewport().msaa_3d = Viewport.MSAA_4X if graphics_quality==2 else (Viewport.MSAA_2X if graphics_quality==1 else Viewport.MSAA_DISABLED)
	for probe in graphics_probes:
		probe.visible = graphics_quality>=1
	if is_instance_valid(graphics_sun):
		graphics_sun.shadow_enabled = graphics_quality>=1
		graphics_sun.directional_shadow_max_distance = 55.0 if graphics_quality==2 else 28.0
	if graphics_environment != null:
		graphics_environment.tonemap_mode = Environment.TONE_MAPPER_FILMIC if graphics_quality==2 else Environment.TONE_MAPPER_LINEAR
	if save:
		var cfg := ConfigFile.new()
		cfg.set_value("video","quality",graphics_quality)
		cfg.save("user://graphics_v1.cfg")

func graphics_setup() -> void:
	var cfg := ConfigFile.new()
	if cfg.load("user://graphics_v1.cfg")==OK:
		graphics_quality = clampi(int(cfg.get_value("video","quality",2)),0,2)
	premium_probe(Vector3(0,2.1,5.9),Vector3(12,5,9))
	premium_probe(Vector3(0,3,-77),Vector3(21,8,18))
	graphics_apply(false)

func build_world() -> void:""")
replace('\tbuild_ultra_city()','''	build_ultra_city()
	graphics_environment = env
	graphics_sun = sun
	var sky_mat := ProceduralSkyMaterial.new()
	sky_mat.sky_top_color = Color("426483")
	sky_mat.sky_horizon_color = Color("c2d0db")
	sky_mat.ground_bottom_color = Color("343a40")
	sky_mat.ground_horizon_color = Color("a9a39a")
	graphics_sky = Sky.new()
	graphics_sky.sky_material = sky_mat
	env.sky = graphics_sky
	env.background_mode = Environment.BG_SKY
	env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR''')
replace('\tbuild_city_contracts()\n','\tbuild_city_contracts()\n\tgraphics_setup()\n')
replace('\tleather.roughness = 0.95','\tleather.roughness = 0.89\n\tpremium_material(leather,"leather",3.0,0.65)')
replace('\tcar_trim_mat.roughness = 0.38','\tcar_trim_mat.roughness = 0.38\n\tpremium_material(car_trim_mat,"carbon",2.0,0.45)')
replace('\tframe.roughness = 0.62','\tframe.roughness = 0.62\n\tpremium_material(frame,"brushed",2.0,0.45)')
replace('\tpadding.roughness = 0.96','\tpadding.roughness = 0.96\n\tpremium_material(padding,"leather",3.0,0.6)')
# Expose the quality selector in the existing locker; preserve all inventory IDs.
assert s.count("COS_NAMES.size()+6)")>=2
s=s.replace("COS_NAMES.size()+6)","COS_NAMES.size()+7)")
replace('\t\tif cos_selected == 0: cos_unlock()\n\t\telif cos_selected == COS_NAMES.size()+5:','''		if cos_selected == 0: cos_unlock()
		elif cos_selected == COS_NAMES.size()+6:
			graphics_quality = posmod(graphics_quality+1,3)
			graphics_apply()
		elif cos_selected == COS_NAMES.size()+5:''')
replace('\telif cos_selected == COS_NAMES.size()+5:\n\t\tcos_details.text =','''	elif cos_selected == COS_NAMES.size()+6:
		cos_details.text = "GRAPHISMES : "+GRAPHICS_NAMES[graphics_quality]+"\\nA : CHANGER | FLUIDE / HAUT / ULTRA"
		cos_preview(-1)
	elif cos_selected == COS_NAMES.size()+5:
		cos_details.text =''')
p.write_text(s)
test=base/"check_startup.gd"
t=test.read_text()
anchor='\tprint("STARTUP TEST OK: world, player, network, locker and starter inventory")'
assert t.count(anchor)==1
t=t.replace(anchor,'''	for quality in [0,1,2]:
		world.set("graphics_quality",quality)
		world.call("graphics_apply",false)
		if world.get("graphics_quality")!=quality:
			push_error("GRAPHICS TEST: profile mismatch")
			quit(1)
			return
	print("GRAPHICS TEST OK: FLUIDE, HAUT, ULTRA")
'''+anchor,1)
test.write_text(t)
print("PREMIUM GRAPHICS: procedural sky, local reflection probes, textured cockpit surfaces and three saved graphics profiles")
