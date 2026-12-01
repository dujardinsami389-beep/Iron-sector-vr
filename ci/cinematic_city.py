from pathlib import Path
p=Path("game/main.gd")
s=p.read_text()
def replace(old,new):
    global s
    if s.count(old)!=1: raise RuntimeError("Cinematic city anchor: "+repr(old[:100]))
    s=s.replace(old,new,1)
replace("var graphics_quality := 2","""var graphics_quality := 2
var cinematic_root: Node3D
var cinematic_wet_surfaces: Array[MeshInstance3D] = []
var cinematic_lights: Array[OmniLight3D] = []
var cinematic_prop_count := 0""")
replace("func graphics_setup() -> void:","""func cinematic_prop(slug: String, at: Vector3, yaw: float, height: float) -> void:
	var path := "res://environment_assets/"+slug+"/model.gltf"
	if not ResourceLoader.exists(path): return
	var asset := load(path) as PackedScene
	if asset == null: return
	var model := asset.instantiate() as Node3D
	if model == null: return
	var container := Node3D.new()
	cinematic_root.add_child(container)
	container.position = at
	container.rotation.y = yaw
	container.add_child(model)
	var bounds := AABB()
	var first := true
	for item in model.find_children("*","MeshInstance3D",true,false):
		var mi := item as MeshInstance3D
		if mi.mesh == null: continue
		var b := container.global_transform.affine_inverse()*mi.global_transform*mi.get_aabb()
		bounds = b if first else bounds.merge(b)
		first = false
	if first or bounds.size.y<0.001:
		container.queue_free()
		return
	var factor := clampf(height/bounds.size.y,0.02,20.0)
	model.scale *= factor
	model.position -= Vector3(bounds.get_center().x,bounds.position.y,bounds.get_center().z)*factor
	cinematic_prop_count += 1

func cinematic_build() -> void:
	cinematic_root = Node3D.new()
	cinematic_root.name = "CinematicCity"
	add_child(cinematic_root)
	var facade := textured(Color("a2a19a"),"res://textures/concrete.png",1.3)
	var glass := material(Color("364753"),0.54)
	glass.roughness = 0.19
	var dark := material(Color("292f34"),0.40)
	dark.roughness = 0.55
	var warm := material(Color("e5c7a0"),0.0,0.7)
	var cyan := material(Color("68d5e0"),0.0,0.9)
	var trim := material(Color("747a7c"),0.55)
	trim.roughness = 0.43
	var wet := material(Color("252c31"),0.08)
	wet.roughness = 0.12
	# Distant city silhouette and additional architectural layers, outside the play area.
	var skyline: Array[Transform3D] = []
	var bands: Array[Transform3D] = []
	var windows: Array[Transform3D] = []
	var lights: Array[Transform3D] = []
	var frames: Array[Transform3D] = []
	var local_rng := RandomNumberGenerator.new()
	local_rng.seed = 3201
	for side in [-1,1]:
		var x := float(side)*39.0
		for i in range(8):
			var z := -31.0-float(i)*13.0
			var h := local_rng.randf_range(15.0,31.0)
			ultra_piece(skyline,Vector3(x,h*0.5,z),Vector3(9.0,h,9.0))
			for j in range(1,int(h/3.0)):
				ultra_piece(bands,Vector3(x-float(side)*4.52,float(j)*3.0,z),Vector3(0.06,0.17,8.0))
				for off in [-2.7,0.0,2.7]:
					var pos := Vector3(x-float(side)*4.57,float(j)*3.0+0.9,z+off)
					ultra_piece(lights if local_rng.randf()<0.14 else windows,pos,Vector3(0.045,1.3,1.9))
		for i in range(5):
			var z := -69.0-float(i)*11.0
			var h := 9.0+float((i+1)%3)*4.0
			for floor_id in range(1,int(h/2.5)):
				ultra_piece(frames,Vector3(float(side)*16.88,float(floor_id)*2.5-0.8,z),Vector3(0.20,0.12,8.0))
				for off in [-2.5,0.0,2.5]:
					ultra_piece(frames,Vector3(float(side)*16.89,float(floor_id)*2.5,z+off-0.82),Vector3(0.12,1.55,0.08))
			ultra_piece(frames,Vector3(float(side)*16.89,0.20,z),Vector3(0.20,0.35,8.0))
		for z in [-10.0,-32.0,-54.0,-96.0]:
			cinematic_prop("street_lamp_01",Vector3(float(side)*9.4,0.12,z),0.0,3.8)
		for z in [-16.0,-40.0,-88.0]:
			cinematic_prop("utility_box_02",Vector3(float(side)*9.7,0.12,z),-float(side)*PI/2.0,0.95)
		cinematic_prop("painted_wooden_bench",Vector3(float(side)*12.1,0.12,-80),float(side)*PI/2.0,0.85)
		cinematic_prop("planter_box_01",Vector3(float(side)*12.1,0.12,-92),0.0,0.48)
		cinematic_prop("industrial_wall_sconce",Vector3(float(side)*16.75,2.8,-73),-float(side)*PI/2.0,0.35)
	ultra_batch(skyline,facade)
	ultra_batch(bands,dark)
	ultra_batch(windows,glass)
	ultra_batch(lights,warm)
	ultra_batch(frames,trim)
	# Thin, non-colliding wet patches with environment reflections, not fake planar mirrors.
	for i in range(22):
		var x := local_rng.randf_range(-4.8,4.8)
		var z := local_rng.randf_range(-118.0,-64.0)
		var patch := rounded_visual(cinematic_root,Vector3(x,0.024,z),Vector3(local_rng.randf_range(0.45,1.8),0.012,local_rng.randf_range(0.6,2.0)),wet)
		patch.rotation.y = local_rng.randf_range(0.0,TAU)
		patch.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		cinematic_wet_surfaces.append(patch)
	# Exhibition lighting above each parked vehicle, open access preserved.
	for x in [-4.0,4.0]:
		for z in [-79.4,-74.6]:
			box(cinematic_root,Vector3(x,3.45,z),Vector3(2.8,0.12,0.10),trim)
			box(cinematic_root,Vector3(x,3.36,z),Vector3(2.55,0.035,0.06),cyan)
		var lamp := OmniLight3D.new()
		cinematic_root.add_child(lamp)
		lamp.position = Vector3(x,3.25,-77)
		lamp.light_color = Color("e1e9ff")
		lamp.light_energy = 1.65
		lamp.omni_range = 5.0
		lamp.shadow_enabled = false
		cinematic_lights.append(lamp)
	print("CINEMATIC CITY: ",cinematic_prop_count," imported prop instances")

func graphics_setup() -> void:""")
replace('\tgraphics_apply(false)\n\nfunc build_world()','\tcinematic_build()\n\tgraphics_apply(false)\n\nfunc build_world()')
replace('\tfor probe in graphics_probes:\n\t\tprobe.visible = graphics_quality>=1','''	for probe in graphics_probes:
		probe.visible = graphics_quality>=1
	for patch in cinematic_wet_surfaces:
		patch.visible = graphics_quality==2
	for lamp in cinematic_lights:
		lamp.visible = graphics_quality>=1''')
p.write_text(s)
test=Path("game/check_startup.gd")
t=test.read_text()
anchor='\tprint("STARTUP TEST OK: world, player, network, locker and starter inventory")'
assert t.count(anchor)==1
t=t.replace(anchor,'''	var city = world.get("cinematic_root")
	var wet = world.get("cinematic_wet_surfaces")
	if not is_instance_valid(city) or wet.size()!=22:
		push_error("CINEMATIC TEST: missing environment")
		quit(1)
		return
	world.set("graphics_quality",0)
	world.call("graphics_apply",false)
	if wet[0].visible:
		push_error("CINEMATIC TEST: low quality effects still visible")
		quit(1)
		return
	world.set("graphics_quality",2)
	world.call("graphics_apply",false)
	if not wet[0].visible:
		push_error("CINEMATIC TEST: missing Ultra wet surface")
		quit(1)
		return
	print("CINEMATIC TEST OK: city detail, showroom lights, profile-specific wet surfaces")
'''+anchor,1)
test.write_text(t)
print("CINEMATIC CITY: skyline, architectural layers, wet materials, showroom lighting and optional high-detail CC0 props")
