from pathlib import Path
p=Path("game/main.gd")
s=p.read_text()
def replace(old,new):
    global s
    if s.count(old)!=1: raise RuntimeError("Large world anchor: "+repr(old[:100]))
    s=s.replace(old,new,1)
replace("const WORLD_WIDTH := 600.0","const WORLD_WIDTH := 10000.0")
replace("const WORLD_DEPTH := 745.0","const WORLD_DEPTH := 100000.0")
replace("const WORLD_NORTH := -725.0","const WORLD_NORTH := -99980.0")
replace("const WORLD_SOUTH := WORLD_NORTH+WORLD_DEPTH","""const WORLD_SOUTH := WORLD_NORTH+WORLD_DEPTH
const REGION_TILE := 1000.0
const REGION_COLS := 10
const REGION_ROWS := 100
const REGION_RADIUS := 2
const REGION_NAMES := ["VALLEE AURORA","DISTRICT ORION","HAUTS PLATEAUX","COTE NORD","TERMINAL POLARIS"]
const REGION_Z := [-10000.0,-25000.0,-50000.0,-75000.0,-95000.0]
var region_chunks: Dictionary = {}
var region_center := Vector2i(-999,-999)
var region_ground_materials: Array[StandardMaterial3D] = []
var region_road_material: StandardMaterial3D
var region_building_material: StandardMaterial3D
var region_trim_material: StandardMaterial3D
var region_tree_material: StandardMaterial3D
var region_mark_material: StandardMaterial3D
var region_clock := 0.0""")
# Keep the original local road network and replace its ground with streamed tiles.
replace("\tsolid(Vector3(0,-0.36,(WORLD_NORTH+WORLD_SOUTH)*0.5),Vector3(WORLD_WIDTH,0.60,WORLD_DEPTH),earth)","\tregion_initialize(earth,asphalt,concrete,paint)")
replace("\tvar marks: Array[Transform3D] = []","\tvar marks: Array[Transform3D] = []") if False else None
replace("\teye.far = 1050.0","\tregion_refresh(true)\n\teye.far = 1050.0")
replace("func story_refresh() -> void:","""func region_initialize(earth: StandardMaterial3D, road: StandardMaterial3D, concrete: StandardMaterial3D, paint: StandardMaterial3D) -> void:
	region_ground_materials.clear()
	for color in ["737d64","80856b","6d7667","888374","687a68"]:
		var m := earth.duplicate() as StandardMaterial3D
		m.albedo_color = Color(color)
		region_ground_materials.append(m)
	region_road_material = road
	region_building_material = concrete
	region_trim_material = material(Color("485b66"),0.25)
	region_tree_material = material(Color("354b3c"))
	region_mark_material = paint

func region_cell(p: Vector3) -> Vector2i:
	return Vector2i(clampi(int(floor((p.x+WORLD_WIDTH*0.5)/REGION_TILE)),0,REGION_COLS-1),clampi(int(floor((WORLD_SOUTH-p.z)/REGION_TILE)),0,REGION_ROWS-1))

func region_box(parent: Node3D, pos: Vector3, dimensions: Vector3, mat: Material, collision: bool = false) -> MeshInstance3D:
	var part := MeshInstance3D.new()
	var shape := BoxMesh.new()
	shape.size = dimensions
	part.mesh = shape
	part.material_override = mat
	part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(part)
	part.position = pos
	if collision:
		var body := StaticBody3D.new()
		part.add_child(body)
		var collider := CollisionShape3D.new()
		var bounds := BoxShape3D.new()
		bounds.size = dimensions
		collider.shape = bounds
		body.add_child(collider)
	return part

func region_make(cell: Vector2i) -> void:
	var chunk := Node3D.new()
	chunk.name = "Region_%02d_%03d" % [cell.x,cell.y]
	add_child(chunk)
	chunk.position = Vector3(-WORLD_WIDTH*0.5+(float(cell.x)+0.5)*REGION_TILE,0,WORLD_SOUTH-(float(cell.y)+0.5)*REGION_TILE)
	var rng := RandomNumberGenerator.new()
	rng.seed = 20481201+cell.x*100003+cell.y*101
	var biome := mini(4,int(cell.y/20.0))
	region_box(chunk,Vector3(0,-0.36,0),Vector3(REGION_TILE,0.60,REGION_TILE),region_ground_materials[biome],true)
	# The north-south road straddles the center tile boundary. Avoid overlapping the original city road.
	if cell.x==4 or cell.x==5:
		var edge := 496.0 if cell.x==4 else -496.0
		if cell.y==0:
			region_box(chunk,Vector3(edge,-0.08,-360.0),Vector3(8,0.16,280),region_road_material,true)
		else:
			region_box(chunk,Vector3(edge,-0.08,0),Vector3(8,0.16,REGION_TILE),region_road_material,true)
			for k in range(10):
				region_box(chunk,Vector3(edge,0.013,-450.0+float(k)*100.0),Vector3(0.13,0.018,7),region_mark_material)
	# Branch roads every fifth row, with deterministic scenery clear of road corridors.
	if cell.y>0 and cell.y%5==0:
		region_box(chunk,Vector3(0,-0.08,0),Vector3(REGION_TILE,0.16,12),region_road_material,true)
	if cell.y>0 or (cell.x!=4 and cell.x!=5):
		for i in range(7):
			var x := rng.randf_range(-400.0,400.0)
			var z := rng.randf_range(-410.0,410.0)
			if absf(z)<45.0: z = 75.0 if z>=0.0 else -75.0
			var h := rng.randf_range(3.0,12.0)
			if i<3 and cell.y%5==0:
				region_box(chunk,Vector3(x,h*0.5,z),Vector3(rng.randf_range(12,28),h,18),region_building_material,true)
				region_box(chunk,Vector3(x,h+0.12,z),Vector3(16,0.24,19),region_trim_material)
			else:
				var tree := rounded_visual(chunk,Vector3(x,h*0.5,z),Vector3(h*0.5,h,h*0.5),region_tree_material)
				tree.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	# Named roadside settlements, represented by lightweight collidable buildings.
	for i in range(REGION_Z.size()):
		var target := Vector3(0,0,float(REGION_Z[i]))
		if cell==region_cell(target):
			var local := target-chunk.position
			var sign := sign3d(chunk,local+Vector3(11,3.8,0),REGION_NAMES[i],0.008)
			sign.billboard = BaseMaterial3D.BILLBOARD_ENABLED
			for j in range(3):
				var center := local+Vector3(30+float(j)*24,0,-18)
				region_box(chunk,center+Vector3(0,4,0),Vector3(18,8,18),region_building_material,true)
				region_box(chunk,center+Vector3(0,8.2,0),Vector3(19,0.4,19),region_trim_material)
	region_chunks[cell] = chunk

func region_refresh(force: bool = false) -> void:
	if region_ground_materials.is_empty(): return
	var cell := region_cell(rig.global_position)
	if not force and cell==region_center: return
	region_center = cell
	var wanted: Dictionary = {}
	for y in range(maxi(0,cell.y-REGION_RADIUS),mini(REGION_ROWS-1,cell.y+REGION_RADIUS)+1):
		for x in range(maxi(0,cell.x-REGION_RADIUS),mini(REGION_COLS-1,cell.x+REGION_RADIUS)+1):
			var key := Vector2i(x,y)
			wanted[key] = true
			if not region_chunks.has(key): region_make(key)
	for key in region_chunks.keys():
		if not wanted.has(key):
			var node: Node3D = region_chunks[key]
			node.hide()
			node.queue_free()
			region_chunks.erase(key)

func region_update(delta: float) -> void:
	region_clock += delta
	if region_clock<0.25: return
	region_clock = 0.0
	region_refresh()

func region_hud() -> String:
	var distance := maxf(0.0,(WORLD_SOUTH-rig.global_position.z)/1000.0)
	return "MONDE 10 x 100 KM | AXE NORD %.1f KM" % distance

func story_refresh() -> void:""")
replace("\tap_poll()\n","\tregion_update(delta)\n\tap_poll()\n")
# Extend the existing road graph in 100-metre steps; retain original city routes.
replace('const AP_NAMES := ["NOVA CITY","INDUSTRIE","AERODROME","CENTRE DE RECHERCHE","OBSERVATOIRE","PARC GENESIS"]','const AP_NAMES := ["NOVA CITY","INDUSTRIE","AERODROME","CENTRE DE RECHERCHE","OBSERVATOIRE","PARC GENESIS","AURORA","ORION","HAUTS PLATEAUX","COTE NORD","POLARIS"]')
replace('Vector3(-65,0,-665)]\nvar ap_enabled','Vector3(-65,0,-665),Vector3(0,0,-10000),Vector3(0,0,-25000),Vector3(0,0,-50000),Vector3(0,0,-75000),Vector3(0,0,-95000)]\nvar ap_enabled')
replace("\tfor target in AP_TARGETS:\n","\tvar previous: int = trunk.back()\n\tfor z in range(-700,-99901,-100):\n\t\tvar id := ap_node(Vector3(0,0,float(z)))\n\t\tap_graph.connect_points(previous,id)\n\t\tprevious = id\n\tfor target in AP_TARGETS:\n")
replace('\t\tt += "\\nPORTEFEUILLE : %d CR" % pay_balance','\t\tt += "\\n"+region_hud()\n\t\tt += "\\nPORTEFEUILLE : %d CR" % pay_balance')
p.write_text(s)
test=Path("game/check_startup.gd")
t=test.read_text()
anchor='\tprint("STARTUP TEST OK: world, player, network, locker and starter inventory")'
assert t.count(anchor)==1
t=t.replace(anchor,'''	var chunks: Dictionary = world.get("region_chunks")
	if chunks.is_empty() or chunks.size()>25:
		push_error("REGION TEST: chunk budget")
		quit(1)
		return
	if world.call("region_cell",Vector3(-4999,0,19))!=Vector2i(0,0) or world.call("region_cell",Vector3(4999,0,-99979))!=Vector2i(9,99):
		push_error("REGION TEST: map bounds")
		quit(1)
		return
	var long_graph = world.get("ap_graph")
	if long_graph.get_point_count()<990:
		push_error("REGION TEST: missing long-distance road graph")
		quit(1)
		return
	print("REGION TEST OK: 1000 logical tiles, bounded active chunks and extended road graph")
'''+anchor,1)
test.write_text(t)
print("WORLD EXPANSION: 10,000 x 100,000 metres, 1,000 deterministic tiles, at most 25 active, five regional destinations")
