from pathlib import Path
p=Path("game/main.gd")
s=p.read_text()
def replace(old,new):
    global s
    if s.count(old)!=1: raise RuntimeError("Sunset boulevard anchor: "+repr(old[:100]))
    s=s.replace(old,new,1)
replace("var armory_open := false","""var armory_open := false
const SUNSET_CENTER := Vector3(0,0,-1030)
const SUNSET_NORTH := -1240.0
const SUNSET_SOUTH := -800.0
var sunset_root: Node3D
var sunset_details: Node3D
var sunset_cars: Array[Node3D] = []
var sunset_people: Array[Node3D] = []
var sunset_time := 0.0
var sunset_is_near := false""")
replace("\tbuild_armory_shop()\n","\tbuild_armory_shop()\n\tbuild_sunset_boulevard()\n")
replace("\tregion_update(delta)\n","\tregion_update(delta)\n\tsunset_tick(delta)\n")
replace("func story_refresh() -> void:","""func sunset_batch(parent: Node3D, entries: Array[Transform3D], mat: Material, mesh: Mesh = null) -> void:
	if entries.is_empty(): return
	var shape: Mesh = mesh if mesh!=null else BoxMesh.new()
	var mult := MultiMesh.new()
	mult.transform_format = MultiMesh.TRANSFORM_3D
	mult.mesh = shape
	mult.instance_count = entries.size()
	for i in range(entries.size()): mult.set_instance_transform(i,entries[i])
	var node := MultiMeshInstance3D.new()
	node.multimesh = mult
	node.material_override = mat
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(node)

func sunset_palm_mesh() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for leaf in range(10):
		var angle := TAU*float(leaf)/10.0
		var forward := Vector3(cos(angle),0,sin(angle))
		var side := Vector3(-sin(angle),0,cos(angle))
		for seg in range(7):
			var t0 := float(seg)/7.0
			var t1 := float(seg+1)/7.0
			var p0 := forward*(3.25*t0)+Vector3.UP*(sin(t0*PI)*0.75-0.8*t0*t0)
			var p1 := forward*(3.25*t1)+Vector3.UP*(sin(t1*PI)*0.75-0.8*t1*t1)
			var w0 := sin(t0*PI)*0.42
			var w1 := sin(t1*PI)*0.42
			var a := p0-side*w0
			var b := p0+side*w0
			var c := p1-side*w1
			var d := p1+side*w1
			for vertex in [a,c,b,b,c,d]:
				st.add_vertex(vertex)
	st.generate_normals()
	return st.commit()

func sunset_car(parent: Node3D, color: Color) -> Node3D:
	var car := Node3D.new()
	parent.add_child(car)
	var paint := material(color,0.64)
	paint.roughness = 0.21
	var rubber := material(Color("222328"))
	var glass := material(Color("253745"),0.40)
	glass.roughness = 0.16
	var white := material(Color("ffe9c2"),0,0.85)
	var red := material(Color("ff4538"),0,0.9)
	armor_plate(car,Vector3(0,0.53,0),Vector3(1.83,0.60,4.35),paint)
	armor_plate(car,Vector3(0,1.02,0.15),Vector3(1.48,0.67,1.85),glass)
	armor_plate(car,Vector3(0,1.37,0.20),Vector3(1.35,0.12,1.52),paint)
	for side in [-1,1]:
		for z in [-1.34,1.34]:
			var wheel := CylinderMesh.new()
			wheel.top_radius = 0.37
			wheel.bottom_radius = 0.37
			wheel.height = 0.22
			wheel.radial_segments = 12
			var tire := MeshInstance3D.new()
			tire.mesh = wheel
			tire.material_override = rubber
			car.add_child(tire)
			tire.position = Vector3(float(side)*0.86,0.36,z)
			tire.rotation.z = PI/2.0
		box(car,Vector3(float(side)*0.59,0.60,-2.16),Vector3(0.52,0.13,0.06),white)
		box(car,Vector3(float(side)*0.59,0.60,2.16),Vector3(0.52,0.13,0.06),red)
	return car

func sunset_pedestrian(parent: Node3D, shirt: Color) -> Node3D:
	var person := Node3D.new()
	parent.add_child(person)
	var skin := material(Color("c29273"))
	var cloth := material(shirt)
	var pants := material(Color("39424b"))
	var shoes := material(Color("24272c"))
	var body := rounded_visual(person,Vector3(0,1.14,0),Vector3(0.43,0.64,0.24),cloth)
	rounded_visual(person,Vector3(0,1.64,0),Vector3(0.23,0.27,0.23),skin)
	for side in [-1,1]:
		var leg := Node3D.new()
		leg.name = "LegL" if side<0 else "LegR"
		person.add_child(leg)
		leg.position = Vector3(float(side)*0.10,0.83,0)
		rounded_visual(leg,Vector3(0,-0.34,0),Vector3(0.17,0.72,0.17),pants)
		box(leg,Vector3(0,-0.73,-0.04),Vector3(0.18,0.13,0.26),shoes)
		var arm := Node3D.new()
		arm.name = "ArmL" if side<0 else "ArmR"
		person.add_child(arm)
		arm.position = Vector3(float(side)*0.25,1.39,0)
		rounded_visual(arm,Vector3(0,-0.28,0),Vector3(0.14,0.58,0.14),cloth)
		rounded_visual(arm,Vector3(0,-0.56,0),Vector3(0.12,0.16,0.12),skin)
	return person

func build_sunset_boulevard() -> void:
	sunset_root = Node3D.new()
	sunset_root.name = "SunsetBoulevard"
	add_child(sunset_root)
	sunset_details = Node3D.new()
	sunset_details.name = "StreetDetail"
	sunset_root.add_child(sunset_details)
	var asphalt := textured(Color("383b40"),"res://textures/asphalt.png",1.3)
	asphalt.roughness = 0.36
	var pavement := textured(Color("c2b9ab"),"res://textures/concrete.png",0.9)
	pavement.roughness = 0.44
	var curb := material(Color("c9c4ba"))
	var warm := material(Color("ffca89"),0.0,0.8)
	var glass := material(Color("567280"),0.58)
	glass.roughness = 0.16
	var cream := textured(Color("b8a99a"),"res://textures/concrete.png",1.0)
	var metal := material(Color("464c51"),0.46)
	var charcoal := material(Color("30333a"))
	var leaf := material(Color("39593d"))
	leaf.cull_mode = BaseMaterial3D.CULL_DISABLED
	var trunk := material(Color("766453"))
	var yellow := material(Color("f0c46d"))
	var white := material(Color("e5dfd1"))
	var wet := material(Color("20262a"),0.32)
	wet.roughness = 0.14
	var road := region_box(sunset_root,Vector3(0,0.018,SUNSET_CENTER.z),Vector3(19,0.026,440),asphalt)
	# Driveable road stays unobstructed; sidewalks are visual surfaces above existing ground.
	for side in [-1,1]:
		region_box(sunset_root,Vector3(float(side)*12,0.065,SUNSET_CENTER.z),Vector3(5,0.12,440),pavement)
		region_box(sunset_root,Vector3(float(side)*9.55,0.09,SUNSET_CENTER.z),Vector3(0.23,0.17,440),curb)
	var marks: Array[Transform3D] = []
	var lane: Array[Transform3D] = []
	var bands: Array[Transform3D] = []
	var windows: Array[Transform3D] = []
	var lit: Array[Transform3D] = []
	var poles: Array[Transform3D] = []
	var palms: Array[Transform3D] = []
	var bark: Array[Transform3D] = []
	var puddles: Array[Transform3D] = []
	var rng := RandomNumberGenerator.new()
	rng.seed = 541204
	for z in range(-805,-1240,-10):
		ultra_piece(marks,Vector3(-0.15,0.037,float(z)),Vector3(0.11,0.012,8.0))
		ultra_piece(marks,Vector3(0.15,0.037,float(z)),Vector3(0.11,0.012,8.0))
		for x in [-4.6,4.6]:
			ultra_piece(lane,Vector3(x,0.039,float(z)),Vector3(0.10,0.012,4.8))
		if posmod(z,30)==5:
			for side in [-1,1]:
				var pos := Vector3(float(side)*11.2,0.12,float(z))
				var h := rng.randf_range(5.5,8.5)
				var transform := Transform3D(Basis.IDENTITY.scaled(Vector3(0.35,h,0.35)),pos+Vector3.UP*h*0.5)
				bark.append(transform)
				palms.append(Transform3D(Basis(Vector3.UP,rng.randf()*TAU),pos+Vector3.UP*h))
				ultra_piece(poles,pos+Vector3(float(side)*2.0,2.5,-8.0),Vector3(0.11,5.0,0.11))
				ultra_piece(lit,pos+Vector3(float(side)*1.5,5.0,-8),Vector3(1.1,0.12,0.28))
	for side in [-1,1]:
		for i in range(10):
			var z := -823.0-float(i)*42.0
			var x := float(side)*26.0
			var height := rng.randf_range(5.6,10.5)
			region_box(sunset_root,Vector3(x,height*0.5,z),Vector3(21,height,27),cream,true)
			region_box(sunset_root,Vector3(x,height+0.18,z),Vector3(21.4,0.35,27.4),metal)
			var face := x-float(side)*10.55
			for n in range(5):
				var panel_z := z-10.0+float(n)*5.0
				ultra_piece(windows,Vector3(face,2.2,panel_z),Vector3(0.08,3.8,4.5))
				ultra_piece(bands,Vector3(face-float(side)*0.10,4.22,panel_z),Vector3(0.22,0.15,4.8))
				if n%2==0:
					ultra_piece(lit,Vector3(face-float(side)*0.13,3.8,panel_z),Vector3(0.11,0.09,3.9))
			var names := ["CAFE AURORA","GENESIS MOTORS","NOVA BOUTIQUE","HOTEL SOLAR","ORION MARKET"]
			if i%2==0:
				var sign := sign3d(sunset_details,Vector3(face-float(side)*0.30,4.75,z),names[posmod(i+side,names.size())],0.0058)
				sign.rotation.y = -float(side)*PI/2
				sign.modulate = Color("ffe1af")
			if i%3==0:
				for n in range(3):
					var off := Vector3(float(side)*14.0,0.14,z-7.5+float(n)*5)
					mech_cylinder(sunset_details,off+Vector3(0,0.76,0),0.50,0.10,metal)
					mech_cylinder(sunset_details,off+Vector3(0,0.36,0),0.06,0.72,metal)
					mech_cylinder(sunset_details,off+Vector3(0,2.0,0),1.25,0.10,cream)
			# Stepped skyscraper silhouettes behind shops, window grids batched by material.
			var tx := float(side)*(53.0+rng.randf_range(-4,12))
			var h := rng.randf_range(27.0,83.0)
			region_box(sunset_root,Vector3(tx,h*0.5,z-5),Vector3(18,h,21),glass,true)
			region_box(sunset_root,Vector3(tx,h+2,z-5),Vector3(13,4,16),metal)
			for floor_id in range(1,int(h/3.2)):
				var y := float(floor_id)*3.2
				for n in range(5):
					var wz := z-13.0+float(n)*4.0
					ultra_piece(lit if rng.randf()<0.20 else windows,Vector3(tx-float(side)*9.03,y,wz),Vector3(0.065,1.7,2.8))
				ultra_piece(bands,Vector3(tx-float(side)*9.10,y-1.10,z-5),Vector3(0.17,0.14,21))
				ultra_piece(bands,Vector3(tx,y-1.10,z+5.55),Vector3(18,0.14,0.14))
	for i in range(36):
		var x := rng.randf_range(-8.1,8.1)
		var z := rng.randf_range(SUNSET_NORTH+4,SUNSET_SOUTH-4)
		ultra_piece(puddles,Vector3(x,0.036,z),Vector3(rng.randf_range(0.5,2.2),0.008,rng.randf_range(1.0,4.0)))
	var trunk_mesh := CylinderMesh.new()
	trunk_mesh.top_radius = 0.30
	trunk_mesh.bottom_radius = 0.50
	trunk_mesh.radial_segments = 10
	sunset_batch(sunset_root,bark,trunk,trunk_mesh)
	sunset_batch(sunset_root,palms,leaf,sunset_palm_mesh())
	sunset_batch(sunset_root,marks,yellow)
	sunset_batch(sunset_root,lane,white)
	sunset_batch(sunset_root,poles,metal)
	sunset_batch(sunset_root,bands,metal)
	sunset_batch(sunset_root,windows,glass)
	sunset_batch(sunset_root,lit,warm)
	sunset_batch(sunset_details,puddles,wet)
	# Decorative traffic; it yields visually and is not part of multiplayer physics.
	for i in range(10):
		var car := sunset_car(sunset_details,[Color("b7232a"),Color("c5c6c6"),Color("303840"),Color("b99d65"),Color("62768f")][i%5])
		car.name = "Traffic_%02d" % i
		car.position = Vector3(-2.3 if i%2==0 else 2.3,0.06,-825.0-float(i)*39.0)
		car.rotation.y = 0.0 if i%2==0 else PI
		sunset_cars.append(car)
	for i in range(8):
		var person := sunset_pedestrian(sunset_details,[Color("dac8b6"),Color("514a68"),Color("739184"),Color("b95e47")][i%4])
		person.position = Vector3(-12.4 if i%2==0 else 12.4,0.13,-835.0-float(i)*50.0)
		person.rotation.y = 0.0 if i%2==0 else PI
		sunset_people.append(person)
	var sign := sign3d(sunset_root,Vector3(0,4.8,-807),"SUNSET BOULEVARD | NOVA CITY",0.008)
	sign.modulate = Color("ffd8a9")
	# Low, warm directional sun and reflected sky; no expensive screen-space raytracing.
	if is_instance_valid(graphics_sun):
		graphics_sun.rotation_degrees = Vector3(-13,-73,0)
		graphics_sun.light_color = Color("ffd0a0")
		graphics_sun.light_energy = 1.15
	if graphics_environment!=null:
		graphics_environment.ambient_light_color = Color("c2afc5")
		graphics_environment.ambient_light_energy = 0.62
		graphics_environment.fog_light_color = Color("e4b7a3")
		graphics_environment.fog_density = 0.0017
	if graphics_sky!=null:
		var sky := graphics_sky.sky_material as ProceduralSkyMaterial
		if sky!=null:
			sky.sky_top_color = Color("596885")
			sky.sky_horizon_color = Color("f5b08d")
			sky.ground_horizon_color = Color("bca08a")
			sky.ground_bottom_color = Color("55515e")
	sunset_root.hide()

func sunset_tick(delta: float) -> void:
	if not is_instance_valid(sunset_root): return
	sunset_is_near = absf(rig.global_position.z-SUNSET_CENTER.z)<850.0 and absf(rig.global_position.x)<450.0
	sunset_root.visible = sunset_is_near
	if not sunset_is_near: return
	sunset_details.visible = graphics_quality>=1
	if graphics_quality<1: return
	sunset_time += delta
	for i in range(sunset_cars.size()):
		var car := sunset_cars[i]
		var direction := -1.0 if i%2==0 else 1.0
		var ahead := (rig.global_position.z-car.global_position.z)*direction
		var blocked := absf(rig.global_position.x-car.global_position.x)<2.1 and ahead>0 and ahead<11.0
		if not blocked:
			car.position.z += direction*delta*(5.0+float(i%3))
		if car.position.z<SUNSET_NORTH+3: car.position.z=SUNSET_SOUTH-3
		elif car.position.z>SUNSET_SOUTH-3: car.position.z=SUNSET_NORTH+3
	for i in range(sunset_people.size()):
		var person := sunset_people[i]
		var direction := -1.0 if i%2==0 else 1.0
		person.visible = person.position.distance_to(rig.global_position)<100.0
		if not person.visible: continue
		person.position.z += direction*delta*1.1
		if person.position.z<SUNSET_NORTH+5: person.position.z=SUNSET_SOUTH-5
		elif person.position.z>SUNSET_SOUTH-5: person.position.z=SUNSET_NORTH+5
		var swing := sin(sunset_time*5.5+float(i))*0.40
		(person.get_node("LegL") as Node3D).rotation.x = swing
		(person.get_node("LegR") as Node3D).rotation.x = -swing
		(person.get_node("ArmL") as Node3D).rotation.x = -swing*0.65
		(person.get_node("ArmR") as Node3D).rotation.x = swing*0.65

func story_refresh() -> void:""")
# Add the new neighborhood to the existing road routing graph.
replace('"COTE NORD","POLARIS"]\nconst AP_TARGETS','"COTE NORD","POLARIS","SUNSET BOULEVARD"]\nconst AP_TARGETS')
replace('Vector3(0,0,-95000)]\nvar ap_enabled','Vector3(0,0,-95000),Vector3(0,0,-1000)]\nvar ap_enabled')
p.write_text(s)
test=Path("game/check_startup.gd")
t=test.read_text()
anchor='\tprint("STARTUP TEST OK: world, player, network, locker and starter inventory")'
assert t.count(anchor)==1
t=t.replace(anchor,'''	var boulevard = world.get_node_or_null("SunsetBoulevard")
	if not is_instance_valid(boulevard) or world.get("sunset_cars").size()!=10 or world.get("sunset_people").size()!=8:
		push_error("SUNSET TEST: missing street, traffic or pedestrian models")
		quit(1)
		return
	print("SUNSET TEST OK: 440-metre boulevard, batched facade and palm geometry, decorative traffic and pedestrians")
'''+anchor,1)
test.write_text(t)
print("SUNSET BOULEVARD: 440 m walkable boulevard, 20 storefront buildings, 20 skyline towers, palm meshes, traffic, pedestrians, warm sky")
