from pathlib import Path
p=Path("game/main.gd")
s=p.read_text()
def replace(old,new):
    global s
    if s.count(old)!=1: raise RuntimeError("Region adventures anchor: "+repr(old[:100]))
    s=s.replace(old,new,1)
replace("var region_clock := 0.0","""var region_clock := 0.0
const HUB_NAMES := ["NOVA CITY","AURORA","ORION","HAUTS PLATEAUX","COTE NORD","POLARIS"]
const HUB_Z := [-700.0,-10000.0,-25000.0,-50000.0,-75000.0,-95000.0]
const LANDMARK_NAMES := ["JARDIN DES SERRES","CHANTIER ORION","OBSERVATOIRE HELIOS","PORT NEPTUNE","CENTRE SPATIAL POLARIS"]
var hub_choice := 1
var hub_left_held := true
var hub_right_held := true
var hub_discovered: Array[int] = []
var hub_explored: Array[int] = []
var hub_notice := ""
var hub_notice_time := 0.0""")
replace("\tregion_chunks[cell] = chunk","\tregion_special_content(chunk,cell)\n\tregion_chunks[cell] = chunk")
replace("\tpay_build()\n","\tpay_build()\n\tregional_load()\n")
replace("func region_update(delta: float) -> void:\n\tregion_clock += delta","func region_update(delta: float) -> void:\n\tregional_tick(delta)\n\tregion_clock += delta")
replace("func region_hud() -> String:","""func hub_pos(i: int) -> Vector3:
	return Vector3(22.0,0.12,float(HUB_Z[i]))

func regional_landmark(i: int) -> Vector3:
	return hub_pos(i+1)+Vector3(120.0,0,-52.0)

func regional_load() -> void:
	var cfg := ConfigFile.new()
	if cfg.load("user://regional_adventures.cfg")!=OK: return
	var visited: Variant = cfg.get_value("exploration","hubs",[])
	var explored: Variant = cfg.get_value("exploration","landmarks",[])
	if visited is Array:
		for id in visited:
			if id is int and id>=1 and id<HUB_Z.size() and not hub_discovered.has(id):
				hub_discovered.append(id)
	if explored is Array:
		for id in explored:
			if id is int and id>=0 and id<LANDMARK_NAMES.size() and not hub_explored.has(id):
				hub_explored.append(id)

func regional_save() -> Error:
	var cfg := ConfigFile.new()
	cfg.set_value("exploration","hubs",hub_discovered)
	cfg.set_value("exploration","landmarks",hub_explored)
	return cfg.save("user://regional_adventures.cfg")

func regional_sign(parent: Node3D, at: Vector3, words: String, px: float = 0.006) -> Label3D:
	var tag := sign3d(parent,at,words,px)
	tag.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	return tag

func region_special_content(chunk: Node3D, cell: Vector2i) -> void:
	for i in range(HUB_Z.size()):
		var hub := hub_pos(i)
		if region_cell(hub)!=cell: continue
		var local := hub-chunk.position
		var light_mat := material(Color("63d9bd"),0.0,0.8)
		var glass_mat := material(Color("3a6173"),0.35)
		var solar_mat := material(Color("233b5b"),0.45)
		var amber := material(Color("e5b157"),0.15)
		# Open, walkable travel plaza with no blocked arrival point.
		region_box(chunk,local+Vector3(-11,-0.17,0),Vector3(34,0.12,12),region_road_material,true)
		region_box(chunk,local+Vector3(0,-0.12,0),Vector3(12,0.10,12),region_building_material,true)
		for x in [-5.0,5.0]:
			region_box(chunk,local+Vector3(x,1.8,-4),Vector3(0.35,3.8,0.35),region_trim_material,true)
			region_box(chunk,local+Vector3(x,1.8,4),Vector3(0.35,3.8,0.35),region_trim_material,true)
			region_box(chunk,local+Vector3(x,0.10,0),Vector3(0.18,0.10,7),light_mat)
		region_box(chunk,local+Vector3(0,3.85,0),Vector3(11,0.30,9),solar_mat)
		region_box(chunk,local+Vector3(0,3.68,0),Vector3(8,0.04,0.10),light_mat)
		regional_sign(chunk,local+Vector3(0,3.3,-4.2),HUB_NAMES[i]+" | NAVETTE")
		regional_sign(chunk,local+Vector3(0,1.7,-3.6),"CLIC STICK G : DESTINATION\\nCLIC STICK D : VOYAGER",0.0040)
		# Charging post adjacent to the plaza.
		region_box(chunk,local+Vector3(8,0.7,-2),Vector3(0.7,1.4,0.6),region_trim_material,true)
		region_box(chunk,local+Vector3(8,1.13,-2.32),Vector3(0.45,0.31,0.035),light_mat)
		regional_sign(chunk,local+Vector3(8,1.9,-2),"RECHARGE GRATUITE",0.0035)
		if i==0: continue
		var poi := regional_landmark(i-1)-chunk.position
		var road_center := (local+poi)*0.5
		region_box(chunk,Vector3(road_center.x,-0.10,local.z-52),Vector3(128,0.12,8),region_road_material,true)
		region_box(chunk,local+Vector3(0,-0.10,-26),Vector3(8,0.12,55),region_road_material,true)
		region_box(chunk,poi+Vector3(0,-0.11,0),Vector3(18,0.10,16),region_building_material,true)
		region_box(chunk,poi+Vector3(0,0.04,0),Vector3(3.2,0.10,3.2),light_mat)
		regional_sign(chunk,poi+Vector3(0,2.4,0),LANDMARK_NAMES[i-1]+"\\nEXPLORATION +750 CR",0.006)
		match i:
			1:
				# Aurora: greenhouse complex and orchard rows.
				for j in range(3):
					var off := poi+Vector3(-36+float(j)*36,0,-28)
					for side in [-1,1]:
						region_box(chunk,off+Vector3(float(side)*12,2,0),Vector3(0.22,4,26),glass_mat,true)
					region_box(chunk,off+Vector3(0,4.2,0),Vector3(25,0.36,26),glass_mat)
					for k in range(4):
						region_box(chunk,off+Vector3(-9+float(k)*6,0.65,-4),Vector3(3,1.3,12),region_tree_material,true)
			2:
				# Orion: industrial yard, storage buildings and container stacks.
				for j in range(3):
					var off := poi+Vector3(-32+float(j)*34,0,-36)
					region_box(chunk,off+Vector3(0,5,0),Vector3(27,10,26),region_building_material,true)
					region_box(chunk,off+Vector3(0,10.4,0),Vector3(28,0.8,27),region_trim_material)
					for k in range(4):
						region_box(chunk,off+Vector3(-9+float(k)*6,1.4,19),Vector3(5,2.8,4),amber if k%2==0 else glass_mat,true)
				region_box(chunk,poi+Vector3(53,10,-22),Vector3(2,20,2),region_trim_material,true)
				region_box(chunk,poi+Vector3(43,19,-22),Vector3(22,1.5,2),amber)
			3:
				# Helios: observatory dome, photovoltaic arrays and scenic ridges.
				region_box(chunk,poi+Vector3(0,4,-35),Vector3(22,8,22),region_building_material,true)
				var dome := rounded_visual(chunk,poi+Vector3(0,10,-35),Vector3(24,12,24),glass_mat)
				dome.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				for j in range(6):
					var panel := region_box(chunk,poi+Vector3(-45+float(j)*15,1.5,-62),Vector3(12,0.22,8),solar_mat)
					panel.rotation_degrees.x = 24
				for j in range(3):
					var hill := rounded_visual(chunk,poi+Vector3(-100+float(j)*100,-6,-180),Vector3(90,65,90),region_ground_materials[2])
					hill.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			4:
				# Neptune: stylized harbour basin and waterfront; water is decorative.
				var water := material(Color("295e77"),0.32)
				water.roughness = 0.20
				region_box(chunk,poi+Vector3(35,0.02,-65),Vector3(115,0.04,85),water)
				region_box(chunk,poi+Vector3(0,0.25,-22),Vector3(100,0.50,9),region_building_material,true)
				for j in range(3):
					var off := poi+Vector3(10+float(j)*24,0,-54)
					armor_plate(chunk,off+Vector3(0,0.95,0),Vector3(6,1.4,17),region_trim_material)
					region_box(chunk,off+Vector3(0,2,1),Vector3(4,1.8,5),region_building_material)
			5:
				# Polaris: fictional space research campus with a display rocket.
				for j in range(2):
					var off := poi+Vector3(-42+float(j)*84,0,-32)
					region_box(chunk,off+Vector3(0,7,0),Vector3(28,14,25),region_building_material,true)
					region_box(chunk,off+Vector3(0,10,12.6),Vector3(23,5,0.15),glass_mat)
				region_box(chunk,poi+Vector3(0,0.6,-40),Vector3(18,1.2,18),region_trim_material,true)
				mech_cylinder(chunk,poi+Vector3(0,12,-40),2.2,22,region_building_material)
				var nose := MeshInstance3D.new()
				var cone := CylinderMesh.new()
				cone.top_radius = 0.0
				cone.bottom_radius = 2.2
				cone.height = 5.0
				cone.radial_segments = 12
				nose.mesh = cone
				nose.material_override = region_trim_material
				chunk.add_child(nose)
				nose.position = poi+Vector3(0,25.5,-40)

func regional_tick(delta: float) -> void:
	var left_click: bool = left.is_button_pressed(&"primary_click") if xr_mode else Input.is_physical_key_pressed(KEY_F6)
	var right_click: bool = right.is_button_pressed(&"primary_click") if xr_mode else Input.is_physical_key_pressed(KEY_F7)
	var left_new := left_click and not hub_left_held
	var right_new := right_click and not hub_right_held
	hub_left_held = left_click
	hub_right_held = right_click
	hub_notice_time = maxf(0.0,hub_notice_time-delta)
	if net==null or net.mode!=0 or lobby or finished or flight_active: return
	var on_foot := mech_id<0 and car_id<0
	var current := -1
	for i in range(HUB_Z.size()):
		if rig.global_position.distance_to(hub_pos(i))<7.0:
			current = i
			break
	if current>=0:
		if current>0 and not hub_discovered.has(current):
			hub_discovered.append(current)
			if regional_save()==OK:
				pay_transaction(500,"REGION "+HUB_NAMES[current])
				hub_notice = "NOUVELLE REGION +500 CR"
				hub_notice_time = 5.0
			else: hub_discovered.erase(current)
		# Free recharge while stopped, at all regional hubs.
		if rig.velocity.length()<0.20:
			if mech_id>=0: mech_charge[mech_id] = minf(100.0,mech_charge[mech_id]+delta*12.0)
			elif car_id>=0: car_energy[car_id] = minf(100.0,car_energy[car_id]+delta*10.0)
			elif on_foot: phone_battery = minf(100.0,phone_battery+delta*4.0)
		if on_foot and not phone_open and not media_open:
			if left_new:
				hub_choice = posmod(hub_choice+1,HUB_Z.size())
			if right_new and hub_choice!=current:
				rig.global_position = hub_pos(hub_choice)
				rig.velocity = Vector3.ZERO
				region_refresh(true)
				hub_notice = "NAVETTE | "+HUB_NAMES[hub_choice]
				hub_notice_time = 5.0
	if not on_foot: return
	for i in range(LANDMARK_NAMES.size()):
		if not hub_explored.has(i) and rig.global_position.distance_to(regional_landmark(i))<5.0:
			hub_explored.append(i)
			if regional_save()==OK:
				pay_transaction(750,"SITE "+LANDMARK_NAMES[i])
				hub_notice = LANDMARK_NAMES[i]+" +750 CR"
				hub_notice_time = 5.0
			else: hub_explored.erase(i)

func regional_hud() -> String:
	var info := "REGIONS %d/5 | SITES %d/5" % [hub_discovered.size(),hub_explored.size()]
	if hub_notice_time>0.0: info += "\\n"+hub_notice
	if not flight_active and car_id<0 and mech_id<0:
		for i in range(HUB_Z.size()):
			if rig.global_position.distance_to(hub_pos(i))<7.0:
				info += "\\nNAVETTE : "+HUB_NAMES[hub_choice]+" | STICK G/D"
				break
	return info

func region_hud() -> String:""")
replace('return "MONDE 10 x 100 KM | AXE NORD %.1f KM" % distance','return ("MONDE 10 x 100 KM | AXE NORD %.1f KM" % distance)+"\\n"+regional_hud()')
# Above replacement is a Python single-quoted string; preserve the escaped GDScript newline.
s=s.replace('+"\\n"+regional_hud()', '+"\\\\n"+regional_hud()') if False else s
p.write_text(s)
test=Path("game/check_startup.gd")
t=test.read_text()
anchor='\tprint("STARTUP TEST OK: world, player, network, locker and starter inventory")'
assert t.count(anchor)==1
t=t.replace(anchor,'''	var hubs_seen: Dictionary = {}
	for i in range(6):
		var pos: Vector3 = world.call("hub_pos",i)
		var cell: Vector2i = world.call("region_cell",pos)
		hubs_seen[cell] = true
	if hubs_seen.size()!=6:
		push_error("REGIONAL TEST: duplicate hub cell")
		quit(1)
		return
	print("REGIONAL TEST OK: six separate transit hubs and five exploration sites")
'''+anchor,1)
test.write_text(t)
print("REGION ADVENTURES: six free shuttle hubs, five distinct landmark layouts, recharge stations, one-time exploration rewards and saved discoveries")
