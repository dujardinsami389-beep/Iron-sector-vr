from pathlib import Path
import math, random, struct, zlib
base=Path("game")
dest=base/"ultra_art"
dest.mkdir(exist_ok=True)
# Original seamless procedural surface textures, no network dependencies.
size=1024
rng=random.Random(28)
def png(path,raw):
    def chunk(tag,data):
        return struct.pack(">I",len(data))+tag+data+struct.pack(">I",zlib.crc32(tag+data)&0xffffffff)
    rows=b"".join(b"\0"+raw[y*size*3:(y+1)*size*3] for y in range(size))
    path.write_bytes(b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",size,size,8,2,0,0,0))+chunk(b"IDAT",zlib.compress(rows,7))+chunk(b"IEND",b""))
def grid_noise(grid,x,y):
    n=len(grid)
    u=x*n/size;v=y*n/size
    i=int(u);j=int(v);a=u-i;b=v-j
    a=a*a*(3-2*a);b=b*b*(3-2*b)
    return (grid[j%n][i%n]*(1-a)+grid[j%n][(i+1)%n]*a)*(1-b)+(grid[(j+1)%n][i%n]*(1-a)+grid[(j+1)%n][(i+1)%n]*a)*b
def byte(v): return max(0,min(255,round(v)))
for kind,basecolor,rough in [("asphalt",(65,68,70),215),("concrete",(137,132,124),225),("brick",(113,76,62),224)]:
    grids=[[[rng.random() for _ in range(n)] for _ in range(n)] for n in (4,16,64)]
    height=[]
    colors=bytearray();roughness=bytearray()
    for y in range(size):
        for x in range(size):
            coarse,medium,fine=[grid_noise(g,x,y) for g in grids]
            grain=rng.random()
            value=0.36*coarse+0.27*medium+0.24*fine+0.13*grain
            h=0.45*medium+0.35*fine+0.20*grain
            mortar=False
            if kind=="brick":
                row=y//(size//8)
                px=(x+(row%2)*(size//8))%(size//4)
                py=y%(size//8)
                mortar=min(px,size//4-px,py,size//8-py)<size//170
                if mortar: h*=0.25
            elif kind=="asphalt":
                if grain>0.95: value+=0.12
            height.append(h)
            rgb=(113,110,101) if mortar else basecolor
            shade=(value-0.5)*(55 if kind=="asphalt" else 85)
            colors.extend(byte(c+shade) for c in rgb)
            rv=byte(rough+(value-0.5)*35)
            roughness.extend((rv,rv,rv))
    normals=bytearray()
    for y in range(size):
        for x in range(size):
            dx=(height[y*size+(x+1)%size]-height[y*size+(x-1)%size])*0.65
            dy=(height[((y+1)%size)*size+x]-height[((y-1)%size)*size+x])*0.65
            mag=math.sqrt(dx*dx+dy*dy+1)
            normals.extend((byte(127.5-127.5*dx/mag),byte(127.5+127.5*dy/mag),byte(127.5+127.5/mag)))
    for channel,data in [("color",colors),("normal",normals),("roughness",roughness)]:
        png(dest/(kind+"_"+channel+".png"),data)
p=base/"main.gd"
s=p.read_text()
def replace(old,new):
    global s
    if s.count(old)!=1: raise RuntimeError("Unexpected source: "+repr(old[:100]))
    s=s.replace(old,new,1)
# Use local normal and roughness maps if external PBR channels failed.
replace('\treturn null\n\nfunc textured(c: Color, path: String, tile: float) -> StandardMaterial3D:', '''	var local_path := "res://ultra_art/"+name+"_"+channel+".png"
	if ResourceLoader.exists(local_path):
		return load(local_path) as Texture2D
	return null

func textured(c: Color, path: String, tile: float) -> StandardMaterial3D:''')
replace("func build_world() -> void:",'''# Instanced architectural details: shared mesh/material, no extra collision bodies.
func ultra_batch(parts: Array[Transform3D], m: Material) -> void:
	if parts.is_empty(): return
	var mesh := BoxMesh.new()
	mesh.size = Vector3.ONE
	mesh.material = m
	var batch := MultiMesh.new()
	batch.transform_format = MultiMesh.TRANSFORM_3D
	batch.mesh = mesh
	batch.instance_count = parts.size()
	for i in range(parts.size()):
		batch.set_instance_transform(i,parts[i])
	var display := MultiMeshInstance3D.new()
	display.multimesh = batch
	display.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(display)

func ultra_piece(parts: Array[Transform3D], pos: Vector3, dims: Vector3) -> void:
	parts.append(Transform3D(Basis.IDENTITY.scaled(dims),pos))

func build_ultra_city() -> void:
	var steel := material(Color("44494d"),0.48)
	steel.roughness = 0.62
	var stone := material(Color("96928a"),0.0)
	stone.roughness = 0.94
	var dark := material(Color("252c30"),0.10)
	dark.roughness = 0.86
	var amber := material(Color("c3a675"),0.08)
	amber.roughness = 0.8
	var facade: Array[Transform3D] = []
	var trim: Array[Transform3D] = []
	var vents: Array[Transform3D] = []
	var markings: Array[Transform3D] = []
	# Sills, expansion joints, vent grilles and service-panel frames.
	for side in [-1,1]:
		var x := float(side)*10.36
		for i in range(6):
			var z := 5.0-float(i)*11.0
			for floor_id in range(1,3):
				var y := float(floor_id)*2.45
				for w in [-2.7,0.0,2.7]:
					ultra_piece(facade,Vector3(x,y-0.77,z+w),Vector3(0.26,0.09,1.76))
					ultra_piece(trim,Vector3(x,y+0.77,z+w),Vector3(0.14,0.08,1.64))
			ultra_piece(facade,Vector3(x,0.18,z),Vector3(0.16,0.32,8.0))
			ultra_piece(trim,Vector3(x,1.0,z+4.0),Vector3(0.19,0.78,0.68))
			for j in range(5):
				ultra_piece(vents,Vector3(x-float(side)*0.11,0.72+float(j)*0.12,z+4.0),Vector3(0.045,0.045,0.54))
		for i in range(12):
			var z := 5.0-float(i)*5.0
			ultra_piece(markings,Vector3(float(side)*6.0,0.036,z),Vector3(0.12,0.008,1.25))
	ultra_batch(facade,stone)
	ultra_batch(trim,steel)
	ultra_batch(vents,dark)
	ultra_batch(markings,amber)

func build_world() -> void:''')
replace('\tdetail_street(concrete,dark,glass,paint,rust)','\tdetail_street(concrete,dark,glass,paint,rust)\n\tbuild_ultra_city()')
replace('env.ambient_light_energy = 0.52','env.ambient_light_energy = 0.46\n\tenv.ambient_light_color = Color("c2d0e0")')
replace('sun.light_energy = 0.70','sun.light_energy = 0.95\n\tsun.light_color = Color("fff0d6")')
# Maintain visibility rather than heavy volumetric fog or post-processing on mobile VR.
replace('env.fog_density = 0.006','env.fog_density = 0.0045')
p.write_text(s)
print("ULTRA REALISM: nine local PBR textures, instanced architecture, natural warm/cool lighting, no additional shadow casters")
