from pathlib import Path
import math, random, struct, zlib
base=Path("game")
tex=base/"textures"/"sunset"
tex.mkdir(parents=True,exist_ok=True)
def png(path,w,h,pixels):
    def chunk(tag,data):
        return struct.pack(">I",len(data))+tag+data+struct.pack(">I",zlib.crc32(tag+data)&0xffffffff)
    rows=b"".join(b"\0"+bytes(pixels[y*w*3:(y+1)*w*3]) for y in range(h))
    path.write_bytes(b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">2I5B",w,h,8,2,0,0,0))+chunk(b"IDAT",zlib.compress(rows,6))+chunk(b"IEND",b""))
def u8(x): return max(0,min(255,round(x)))
def lerp(a,b,t): return a+(b-a)*t
def smooth(t): return t*t*(3-2*t)
def field(w,h,seed):
    rng=random.Random(seed)
    grid=[[rng.random() for _ in range(w)] for _ in range(h)]
    def sample(x,y):
        ix=math.floor(x); iy=math.floor(y)
        tx=smooth(x-ix); ty=smooth(y-iy)
        return lerp(lerp(grid[iy%h][ix%w],grid[iy%h][(ix+1)%w],tx),lerp(grid[(iy+1)%h][ix%w],grid[(iy+1)%h][(ix+1)%w],tx),ty)
    return sample
# Seamless original material maps. Generated locally; no external licenses or network requests.
N=1024
for kind,seed,col in [("asphalt",11,(66,68,71)),("pavers",29,(179,172,160)),("stone",43,(189,176,160)),("bark",55,(119,86,60))]:
    rng=random.Random(seed)
    coarse=field(8,8,seed); fine=field(64,64,seed+7)
    values=[]; colors=[]; rough=[]
    for y in range(N):
        for x in range(N):
            a=coarse(x/N*8,y/N*8); b=fine(x/N*64,y/N*64)
            grit=rng.uniform(-1,1)
            g=(a-.5)*18+(b-.5)*20+grit*(12 if kind=="asphalt" else 4)
            depth=a*.24+b*.32+grit*.08
            if kind=="pavers":
                xx=(x+(N//4 if (y//(N//4))%2 else 0))%(N//2); yy=y%(N//4)
                joint=min(xx,N//2-xx,yy,N//4-yy)
                if joint<N//170: g-=37; depth-=.30
                elif joint<N//73: g+=7; depth+=.07
            elif kind=="stone":
                g+=math.sin((y/N*10+coarse(x/N*8,y/N*8)*2)*math.tau)*3
            elif kind=="bark":
                grain=math.sin(x/N*math.tau*19+2*math.sin(y/N*math.tau*3))
                g+=grain*21; depth+=grain*.15
                if y%(N//8)<N//170: g-=20; depth-=.15
            colors.extend(u8(v+g) for v in col)
            values.append(depth)
            r=u8((130 if kind=="asphalt" else 190)+(b-.5)*50)
            rough.extend((r,r,r))
    normals=[]
    for y in range(N):
        for x in range(N):
            dx=(values[y*N+(x+1)%N]-values[y*N+(x-1)%N])*1.15
            dy=(values[((y+1)%N)*N+x]-values[((y-1)%N)*N+x])*1.15
            norm=math.sqrt(dx*dx+dy*dy+1)
            normals.extend((u8(127.5-dx/norm*127.5),u8(127.5+dy/norm*127.5),u8(127.5+127.5/norm)))
    png(tex/(kind+"_color.png"),N,N,colors)
    png(tex/(kind+"_normal.png"),N,N,normals)
    png(tex/(kind+"_rough.png"),N,N,rough)
# Equirectangular cloud panorama with seamless horizontal noise, dusk glow and haze.
W,H=2048,1024
noise1=field(12,6,104); noise2=field(36,18,207); noise3=field(84,42,518)
sky=[]
for y in range(H):
    elev=math.pi*(.5-y/(H-1))
    top=max(0,math.sin(elev))
    for x in range(W):
        u=x/W
        az=math.tau*u
        if elev<0:
            t=min(1,-elev*2.7)
            rgb=[lerp(a,b,t) for a,b in zip((176,140,130),(65,67,80))]
        else:
            t=top**.65
            rgb=[lerp(a,b,t) for a,b in zip((244,168,126),(53,76,122))]
            facing=max(0,math.cos(az-2.0))**5
            glow=math.exp(-((elev-.13)/.24)**2)*facing
            rgb=[v+g*glow for v,g in zip(rgb,(26,12,-16))]
            n=.52*noise1(u*12,y/H*6)+.30*noise2(u*36,y/H*18)+.18*noise3(u*84,y/H*42)
            cloud=max(0,min(1,(n-.49)*4.3))*min(1,top*8)*max(0,1-top*.4)
            tint=[lerp(a,b,top) for a,b in zip((255,178,132),(148,142,170))]
            rgb=[lerp(v,c,cloud*.86) for v,c in zip(rgb,tint)]
        sky.extend(u8(v) for v in rgb)
png(tex/"cloudscape.png",W,H,sky)
p=base/"main.gd"
s=p.read_text()
def replace(old,new):
    global s
    if s.count(old)!=1: raise RuntimeError("Sunset Ultra anchor: "+repr(old[:110]))
    s=s.replace(old,new,1)
replace("var sunset_is_near := false","""var sunset_is_near := false
var sunset_ultra_detail: Node3D
var sunset_signals: Array[Node3D] = []
const SUNSET_JUNCTIONS := [-900.0,-1020.0,-1140.0]
var sunset_signal_time := 0.0
var sunset_signal_red := false""")
replace("func sunset_palm_mesh() -> ArrayMesh:","""func sunset_pbr(m: StandardMaterial3D, kind: String, tile: float, normal_strength: float) -> void:
	var prefix := "res://textures/sunset/"+kind
	m.albedo_color = Color.WHITE
	m.albedo_texture = load(prefix+"_color.png") as Texture2D
	m.normal_enabled = true
	m.normal_texture = load(prefix+"_normal.png") as Texture2D
	m.normal_scale = normal_strength
	m.roughness_texture = load(prefix+"_rough.png") as Texture2D
	m.uv1_triplanar = true
	m.uv1_scale = Vector3.ONE*tile
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC

func sunset_palm_mesh() -> ArrayMesh:""")
replace("\tvar asphalt := textured(Color(\"383b40\"),\"res://textures/asphalt.png\",1.3)\n\tasphalt.roughness = 0.36","\tvar asphalt := textured(Color(\"383b40\"),\"res://textures/asphalt.png\",1.3)\n\tasphalt.roughness = 0.36\n\tsunset_pbr(asphalt,\"asphalt\",0.55,0.65)")
replace("\tvar pavement := textured(Color(\"c2b9ab\"),\"res://textures/concrete.png\",0.9)\n\tpavement.roughness = 0.44","\tvar pavement := textured(Color(\"c2b9ab\"),\"res://textures/concrete.png\",0.9)\n\tpavement.roughness = 0.44\n\tsunset_pbr(pavement,\"pavers\",0.65,0.7)")
replace("\tvar cream := textured(Color(\"b8a99a\"),\"res://textures/concrete.png\",1.0)","\tvar cream := textured(Color(\"b8a99a\"),\"res://textures/concrete.png\",1.0)\n\tsunset_pbr(cream,\"stone\",0.24,0.35)")
replace('\tvar trunk := material(Color("766453"))','\tvar trunk := material(Color("766453"))\n\tsunset_pbr(trunk,"bark",1.3,0.9)')
replace("\tsunset_root.hide()\n\nfunc sunset_tick", """	var panorama := PanoramaSkyMaterial.new()
	panorama.panorama = load("res://textures/sunset/cloudscape.png") as Texture2D
	if graphics_sky!=null: graphics_sky.sky_material = panorama
	build_sunset_ultra_detail()
	sunset_root.hide()

func build_sunset_ultra_detail() -> void:
	sunset_ultra_detail = Node3D.new()
	sunset_ultra_detail.name = "UltraStreetFurniture"
	sunset_details.add_child(sunset_ultra_detail)
	var dark := material(Color("343942"),0.35)
	var steel := material(Color("8b929b"),0.55)
	var white := material(Color("e6e2d4"))
	var curb_red := material(Color("9e4036"))
	var planter := material(Color("82766a"))
	var leaf := material(Color("52613d"))
	var yellow := material(Color("e3b34d"))
	var glass := material(Color("344c60"),0.45)
	var stripes: Array[Transform3D] = []
	var curbs: Array[Transform3D] = []
	var red_curbs: Array[Transform3D] = []
	var rails: Array[Transform3D] = []
	var balcony: Array[Transform3D] = []
	var awnings: Array[Transform3D] = []
	var frames: Array[Transform3D] = []
	var shrub: Array[Transform3D] = []
	var dark_glass: Array[Transform3D] = []
	for z in SUNSET_JUNCTIONS:
		for i in range(13):
			ultra_piece(stripes,Vector3(-8.1+float(i)*1.35,0.047,float(z)),Vector3(0.65,0.008,3.8))
		for side in [-1,1]:
			var x := float(side)*9.1
			ultra_piece(stripes,Vector3(float(side)*4.3,0.048,float(z)+float(side)*5.8),Vector3(8.1,0.01,0.27))
			var traffic_signal := Node3D.new()
			traffic_signal.name = "Signal_%d_%d" % [int(z),side]
			sunset_ultra_detail.add_child(traffic_signal)
			traffic_signal.position = Vector3(x,0.15,float(z)+float(side)*6.7)
			box(traffic_signal,Vector3(0,2.1,0),Vector3(0.12,4.2,0.12),steel)
			box(traffic_signal,Vector3(-float(side)*2.1,4.1,0),Vector3(4.2,0.12,0.12),steel)
			box(traffic_signal,Vector3(-float(side)*4.0,3.67,0),Vector3(0.36,0.92,0.30),dark)
			for k in range(3):
				var lamp_mat := material([Color("ff3725"),Color("f7c440"),Color("39f19b")][k],0.0,0.0)
				lamp_mat.emission_enabled = true
				lamp_mat.emission = lamp_mat.albedo_color
				lamp_mat.emission_energy_multiplier = 0.05
				var light := rounded_visual(traffic_signal,Vector3(-float(side)*4.0,3.97-float(k)*0.29,0.17),Vector3(0.23,0.23,0.065),lamp_mat)
				light.name = ["Red","Amber","Green"][k]
			if side>0: traffic_signal.rotation.y = PI
			sunset_signals.append(traffic_signal)
	for side in [-1,1]:
		for z in range(-820,-1230,-8):
			var x := float(side)*9.62
			ultra_piece(red_curbs if posmod(z,16)==0 else curbs,Vector3(x,0.18,float(z)),Vector3(0.22,0.025,7.8))
		for i in range(10):
			var z := -823.0-float(i)*42
			var x := float(side)*14.9
			ultra_piece(awnings,Vector3(x,3.7,z),Vector3(1.7,0.22,16))
			ultra_piece(balcony,Vector3(float(side)*15.2,5.25,z),Vector3(1.3,0.18,14))
			ultra_piece(rails,Vector3(float(side)*14.65,5.82,z),Vector3(0.05,0.08,14))
			for j in range(8):
				ultra_piece(rails,Vector3(float(side)*14.65,5.55,z-6.1+float(j)*1.75),Vector3(0.055,0.65,0.055))
			for j in range(6):
				ultra_piece(frames,Vector3(float(side)*15.37,2.2,z-11+float(j)*4.4),Vector3(0.18,4,0.12))
			ultra_piece(dark_glass,Vector3(float(side)*15.40,5.7,z),Vector3(0.08,1.1,8.0))
			var at := Vector3(float(side)*13.1,0.10,z+9.0)
			box(sunset_ultra_detail,at+Vector3(0,0.29,0),Vector3(0.9,0.58,2.8),planter)
			ultra_piece(shrub,at+Vector3(0,0.86,0),Vector3(0.93,0.85,2.6))
			# Bench seats, backrests, and supports remain off the road.
			var bench := at+Vector3(0,0,-5.5)
			box(sunset_ultra_detail,bench+Vector3(0,0.52,0),Vector3(0.6,0.12,1.65),steel)
			box(sunset_ultra_detail,bench+Vector3(float(side)*0.29,0.87,0),Vector3(0.10,0.58,1.65),dark)
			for j in [-1,1]:
				box(sunset_ultra_detail,bench+Vector3(0,0.27,float(j)*0.65),Vector3(0.42,0.5,0.12),dark)
	var bush_mesh := SphereMesh.new()
	bush_mesh.radial_segments = 8
	bush_mesh.rings = 4
	sunset_batch(sunset_ultra_detail,stripes,white)
	sunset_batch(sunset_ultra_detail,curbs,white)
	sunset_batch(sunset_ultra_detail,red_curbs,curb_red)
	sunset_batch(sunset_ultra_detail,rails,steel)
	sunset_batch(sunset_ultra_detail,balcony,planter)
	sunset_batch(sunset_ultra_detail,awnings,yellow)
	sunset_batch(sunset_ultra_detail,frames,dark)
	sunset_batch(sunset_ultra_detail,dark_glass,glass)
	sunset_batch(sunset_ultra_detail,shrub,leaf,bush_mesh)
	# Existing baked/reflection probe system; one localized additional probe, never real-time mirrors.
	premium_probe(Vector3(0,3,-1020),Vector3(32,12,65))

func sunset_signal_update(delta: float) -> void:
	sunset_signal_time = fposmod(sunset_signal_time+delta,26.0)
	var red := sunset_signal_time>=16.0
	var amber := sunset_signal_time>=13.0 and not red
	if sunset_signal_red!=red or amber or sunset_signal_time<delta*2:
		for traffic_signal in sunset_signals:
			for name in ["Red","Amber","Green"]:
				var mesh := traffic_signal.get_node(name) as MeshInstance3D
				var mat := mesh.material_override as StandardMaterial3D
				if mat==null: continue
				var active := (name=="Red" and red) or (name=="Amber" and amber) or (name=="Green" and not red and not amber)
				mat.emission_energy_multiplier = 2.0 if active else 0.05
	sunset_signal_red = red

func sunset_tick""")
replace("\tsunset_details.visible = graphics_quality>=1\n\tif graphics_quality<1: return","\tsunset_details.visible = graphics_quality>=1\n\tif is_instance_valid(sunset_ultra_detail): sunset_ultra_detail.visible = graphics_quality==2\n\tif graphics_quality<1: return\n\tsunset_signal_update(delta)")
replace("\t\tif not blocked:\n\t\t\tcar.position.z += direction*delta*(5.0+float(i%3))","\t\tfor junction in SUNSET_JUNCTIONS:\n\t\t\tvar distance: float = (float(junction)-car.position.z)*direction\n\t\t\tif sunset_signal_red and distance>3.0 and distance<12.0: blocked = true\n\t\tif not blocked:\n\t\t\tcar.position.z += direction*delta*(5.0+float(i%3))")
# V0.55 final quality pass: increase palm silhouettes, add distance budgets and traffic spacing.
replace("\tfor leaf in range(10):\n\t\tvar angle := TAU*float(leaf)/10.0","\tfor leaf in range(18):\n\t\tvar angle := TAU*float(leaf)/18.0")
replace("\t\tfor seg in range(7):\n\t\t\tvar t0 := float(seg)/7.0\n\t\t\tvar t1 := float(seg+1)/7.0","\t\tfor seg in range(12):\n\t\t\tvar t0 := float(seg)/12.0\n\t\t\tvar t1 := float(seg+1)/12.0")
replace("\t\t\tvar w0 := sin(t0*PI)*0.42\n\t\t\tvar w1 := sin(t1*PI)*0.42","\t\t\tvar w0 := sin(t0*PI)*0.34\n\t\t\tvar w1 := sin(t1*PI)*0.34")
replace("\t\tvar car := sunset_cars[i]\n\t\tvar direction", "\t\tvar car := sunset_cars[i]\n\t\tcar.visible = car.global_position.distance_to(rig.global_position)<(230.0 if graphics_quality==2 else 115.0)\n\t\tvar direction")
replace("\t\tfor junction in SUNSET_JUNCTIONS:\n", """		for other_index in range(sunset_cars.size()):
			if other_index==i or other_index%2!=i%2: continue
			var other: Node3D = sunset_cars[other_index]
			var gap: float = fposmod((other.position.z-car.position.z)*direction, SUNSET_SOUTH-SUNSET_NORTH-6.0)
			if gap>0.0 and gap<8.5: blocked = true
		for junction in SUNSET_JUNCTIONS:
""")
replace("\t\tperson.visible = person.position.distance_to(rig.global_position)<100.0","\t\tperson.visible = person.position.distance_to(rig.global_position)<(120.0 if graphics_quality==2 else 65.0)")
replace("\t\t\t\tvar active := (name=="," \t\t\t\tvar active: bool = (name==".lstrip(" "))
# Enable local close-range street props in High as well as Ultra, with fewer distant actors.
replace("sunset_ultra_detail.visible = graphics_quality==2","sunset_ultra_detail.visible = graphics_quality>=1")
p.write_text(s)
test=base/"check_startup.gd"
t=test.read_text()
anchor='\tprint("STARTUP TEST OK: world, player, network, locker and starter inventory")'
assert t.count(anchor)==1
t=t.replace(anchor,'''	if world.get("sunset_signals").size()!=6 or not is_instance_valid(world.get("sunset_ultra_detail")):
		push_error("SUNSET ULTRA TEST: missing street details")
		quit(1)
		return
	for kind in ["asphalt","pavers","stone","bark"]:
		for channel in ["color","normal","rough"]:
			if not ResourceLoader.exists("res://textures/sunset/"+kind+"_"+channel+".png"):
				push_error("SUNSET ULTRA TEST: missing material texture")
				quit(1)
				return
	if not ResourceLoader.exists("res://textures/sunset/cloudscape.png"):
		push_error("SUNSET ULTRA TEST: missing cloud panorama")
		quit(1)
		return
	print("SUNSET ULTRA TEST OK: PBR texture maps, cloud panorama, six traffic_signal models, batched detail meshes")
'''+anchor,1)
test.write_text(t)
print("SUNSET ULTRA: original tiled PBR maps, cloud panorama, facade details, six traffic lights, crossings, planters and benches")
