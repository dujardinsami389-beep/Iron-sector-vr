from pathlib import Path
p=Path("game/main.gd")
s=p.read_text()
def replace(old,new):
    global s
    if s.count(old)!=1: raise RuntimeError("Open world anchor: "+repr(old[:100]))
    s=s.replace(old,new,1)
replace("var mech_screen_phase := 0.0","""var mech_screen_phase := 0.0
const WORLD_WIDTH := 600.0
const WORLD_DEPTH := 745.0
const WORLD_LIMIT := WORLD_WIDTH/2.0-0.5
const WORLD_NORTH := -725.0
const WORLD_SOUTH := WORLD_NORTH+WORLD_DEPTH
const AIRFIELD := Vector3(100,0,-445)
const AIR_PARK := Vector3(100,0.12,-330)
const STORY_POINTS := [Vector3(0,0,-141),Vector3(-100,0,-245),Vector3(100,0,-330),Vector3(0,55,-620),Vector3(100,0,-330)]
const STORY_TITLES := ["01 | CONTACT ECHO","02 | RELAIS INDUSTRIEL","03 | AERODROME","04 | SURVOL GENESIS","05 | RETOUR A LA BASE","GENESIS | EXPLORATION LIBRE"]
var story_stage := 0
var story_beacons: Array[Node3D] = []
var story_notice := ""
var story_clock := 0.0
var flight_model: Node3D
var flight_cockpit: Node3D
var flight_display: Label3D
var flight_propeller: Node3D
var flight_active := false
var flight_speed := 0.0
var flight_a_held := true
var flight_saved_origin := 0.0
var flight_saved_mask := 1
var flight_status := ""
var flight_exit_ready := false""")
# Connect the existing city to the new region, retaining the walls on either side.
replace('\tsolid(Vector3(0,1.5,-126),Vector3(58,3,0.3),concrete)','''	for edge in [-19.0,19.0]:
		solid(Vector3(edge,1.5,-126),Vector3(20,3,0.3),concrete)''')
replace('\tvar gate := solid(Vector3(0,1.9,-61.5),Vector3(5,3.8,0.35),dark)','\tvar gate := solid(Vector3(11.5,1.9,-61.5),Vector3(5,3.8,0.35),dark)')
replace('\tbuild_city_contracts()\n\tgraphics_setup()','\tbuild_city_contracts()\n\tbuild_open_world()\n\tgraphics_setup()')
replace('elif enemies.is_empty() and rig.position.z < -120.0 and absf(rig.position.x) < 3.0:', 'elif net.mode != 0 and enemies.is_empty() and rig.position.z < -120.0 and absf(rig.position.x) < 3.0:')
replace('func refresh_mech_interior() -> void:','''func build_open_world() -> void:
	var earth := textured(Color("777c62"),"res://textures/concrete.png",0.30)
	var asphalt := textured(Color("676e73"),"res://textures/asphalt.png",0.65)
	var concrete := textured(Color("969d9e"),"res://textures/concrete.png",0.45)
	var paint := material(Color("d4d3bb"))
	var steel_world := material(Color("546169"),0.35)
	var glass := material(Color("405c6a"),0.5)
	var glow := material(Color("70e8dc"),0.0,0.8)
	# Connected planar terrain with scenic hills outside roads; no terrain streaming yet.
	solid(Vector3(0,-0.36,(WORLD_NORTH+WORLD_SOUTH)*0.5),Vector3(WORLD_WIDTH,0.60,WORLD_DEPTH),earth)
	solid(Vector3(0,-0.09,-425),Vector3(15,0.18,598),asphalt)
	for x in [-100.0,90.0]:
		solid(Vector3(x,-0.09,-345),Vector3(14,0.18,230),asphalt)
		solid(Vector3(x*0.5,-0.09,-245),Vector3(absf(x)+15,0.18,14),asphalt)
		solid(Vector3(x*0.5,-0.09,-445),Vector3(absf(x)+15,0.18,14),asphalt)
	var marks: Array[Transform3D] = []
	for z in range(-130,-720,-12):
		ultra_piece(marks,Vector3(0,0.013,float(z)),Vector3(0.15,0.015,5.0))
	ultra_batch(marks,paint)
	# Industrial district with collision and architectural roof details.
	for i in range(6):
		var x := -127.0 if i%2==0 else -73.0
		var z := -190.0-float(int(i/2))*37.0
		var h := 7.0+float(i%3)*3.0
		var b := solid(Vector3(x,h*0.5,z),Vector3(29,h,24),concrete)
		for j in range(4):
			box(b,Vector3(-signf(x+100.0)*14.57,1.2-h*0.5,float(j)*5.5-8.25),Vector3(0.09,2.1,3.9),glass)
		box(b,Vector3(0,h*0.5+0.18,0),Vector3(30,0.36,25),steel_world)
	# Airfield, 240 metre arcade runway, connected taxiway and open hangars.
	solid(Vector3(100,-0.08,-445),Vector3(27,0.16,240),asphalt)
	box(self,Vector3(85,0.015,-445),Vector3(24,0.028,14),concrete)
	solid(Vector3(50,-0.09,-330),Vector3(100,0.18,12),asphalt)
	var runway_marks: Array[Transform3D] = []
	for z in range(-555,-326,10):
		ultra_piece(runway_marks,Vector3(100,0.015,float(z)),Vector3(0.3,0.018,5.0))
	for x in [88.0,112.0]:
		ultra_piece(runway_marks,Vector3(x,0.015,-445),Vector3(0.23,0.018,235.0))
	ultra_batch(runway_marks,paint)
	for z in [-360.0,-480.0,-525.0]:
		for x in [65.0,132.0]:
			solid(Vector3(x,5,z),Vector3(0.35,10,19),concrete)
			box(self,Vector3(x-7,10,z),Vector3(14.5,0.5,20),steel_world)
	# Scenic landscape: low-poly ridges, trees outside the roadway; instanced geometry.
	var landscape_rng := RandomNumberGenerator.new()
	landscape_rng.seed = 2048
	var hill_mat := material(Color("526050"))
	var tree_mat := material(Color("394c3e"))
	var trunk_mat := material(Color("5b5141"))
	var trunks: Array[Transform3D] = []
	var crowns: Array[Transform3D] = []
	for side in [-1,1]:
		for i in range(9):
			var x := float(side)*landscape_rng.randf_range(180.0,268.0)
			var z := -155.0-float(i)*61.0
			var hill := rounded_visual(self,Vector3(x,-2,z),Vector3(landscape_rng.randf_range(60,100),landscape_rng.randf_range(30,55),72),hill_mat)
			hill.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		for i in range(45):
			var x := float(side)*landscape_rng.randf_range(150.0,280.0)
			var z := landscape_rng.randf_range(-690.0,-150.0)
			ultra_piece(trunks,Vector3(x,1.1,z),Vector3(0.35,2.2,0.35))
			ultra_piece(crowns,Vector3(x,3.0,z),Vector3(2.2,3.0,2.2))
	ultra_batch(trunks,trunk_mat)
	ultra_batch(crowns,tree_mat)
	for item in [[Vector3(0,3,-143),"NOVA CITY | ROUTE GENESIS"],[Vector3(-100,3,-245),"ZONE INDUSTRIELLE"],[Vector3(100,3,-324),"AERODROME | A : PILOTER"],[Vector3(0,3,-600),"VALLEE GENESIS"]]:
		var tag := sign3d(self,Vector3(item[0]),str(item[1]),0.007)
		tag.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	for i in range(STORY_POINTS.size()):
		var beacon := Node3D.new()
		add_child(beacon)
		beacon.position = STORY_POINTS[i]
		var ring := mech_cylinder(beacon,Vector3(0,0.3,0),1.2 if i!=3 else 3.5,0.14,glow)
		ring.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var label := sign3d(beacon,Vector3(0,2.0,0),STORY_TITLES[i],0.0045)
		label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		story_beacons.append(beacon)
	var cfg := ConfigFile.new()
	if cfg.load("user://genesis_story.cfg")==OK:
		story_stage = clampi(int(cfg.get_value("story","stage",0)),0,5)
	story_refresh()
	build_flight_vehicle()
	eye.far = 1050.0

func story_refresh() -> void:
	for i in range(story_beacons.size()):
		story_beacons[i].visible = i==story_stage

func story_step() -> void:
	if story_stage>=STORY_POINTS.size(): return
	story_stage += 1
	story_notice = ["ECHO : Le relais a perdu le signal. Rejoins la zone industrielle.","ECHO : Le journal pointe vers Genesis. Rejoins l'aerodrome.","ECHO : Survole la vallee, a 55 metres environ.","ECHO : Signal recupere. Retourne au parking de l'aerodrome.","GENESIS : Chapitre 1 termine. Explore librement."][story_stage-1]
	story_refresh()
	var cfg := ConfigFile.new()
	cfg.set_value("story","stage",story_stage)
	cfg.save("user://genesis_story.cfg")
	update_hud()

func story_update(delta: float) -> void:
	if net==null or net.mode!=0 or lobby or finished: return
	if story_stage<STORY_POINTS.size():
		var p: Vector3 = STORY_POINTS[story_stage]
		var close := mech_distance(rig.global_position,p)<7.0
		if story_stage==3:
			close = flight_active and rig.global_position.distance_to(p)<25.0
		elif story_stage==4:
			close = close and not flight_active
		else:
			close = close and not flight_active
		if close: story_step()
	story_clock += delta
	if story_clock>0.6:
		story_clock = 0.0
		update_hud()

func build_flight_vehicle() -> void:
	var shell := material(Color("c2d0d5"),0.45)
	shell.roughness = 0.35
	var trim := material(Color("324955"),0.36)
	var glass := material(Color("294657"),0.40)
	var dark := material(Color("20282c"),0.18)
	flight_model = Node3D.new()
	add_child(flight_model)
	flight_model.position = AIR_PARK
	rounded_visual(flight_model,Vector3(0,1.12,0),Vector3(1.35,1.15,6.1),shell)
	rounded_visual(flight_model,Vector3(0,1.62,-0.35),Vector3(1.10,0.90,1.85),glass)
	box(flight_model,Vector3(0,1.05,0.14),Vector3(9.8,0.17,1.62),shell)
	box(flight_model,Vector3(0,1.12,2.38),Vector3(3.0,0.14,0.82),trim)
	box(flight_model,Vector3(0,1.78,2.38),Vector3(0.18,1.35,0.85),trim)
	for x in [-1.25,1.25]:
		mech_cylinder(flight_model,Vector3(x,0.27,0.38),0.29,0.19,dark,Vector3(0,0,90))
		box(flight_model,Vector3(x,0.66,0.38),Vector3(0.08,0.62,0.12),trim)
	flight_propeller = Node3D.new()
	flight_model.add_child(flight_propeller)
	flight_propeller.position = Vector3(0,1.12,-3.15)
	box(flight_propeller,Vector3.ZERO,Vector3(0.13,1.9,0.075),dark)
	box(flight_propeller,Vector3.ZERO,Vector3(0.11,0.11,0.15),trim)
	flight_cockpit = Node3D.new()
	rig.add_child(flight_cockpit)
	for x in [-0.68,0.68]:
		box(flight_cockpit,Vector3(x,1.15,0),Vector3(0.12,0.44,1.55),trim)
		box(flight_cockpit,Vector3(x,1.67,-0.69),Vector3(0.07,0.83,0.08),shell)
	box(flight_cockpit,Vector3(0,2.06,-0.69),Vector3(1.42,0.07,0.1),shell)
	box(flight_cockpit,Vector3(0,1.02,-0.85),Vector3(1.32,0.34,0.20),dark)
	flight_display = sign3d(flight_cockpit,Vector3(0,1.09,-0.73),"AVION | 0 KM/H",0.0016)
	flight_display.modulate = Color("7dffb7")
	flight_cockpit.hide()

func flight_enter() -> void:
	flight_active = true
	flight_speed = 0.0
	flight_saved_origin = origin.position.y
	flight_saved_mask = rig.collision_mask
	# Arcade flight moves in a bounded volume; no collision-free ground travel.
	rig.collision_mask = 0
	rig.global_position = flight_model.global_position
	rig.rotation.y = flight_model.rotation.y
	flight_model.hide()
	flight_cockpit.show()
	gun.hide()
	origin.position.y = -0.15
	rig.velocity = Vector3.ZERO

func flight_leave() -> void:
	flight_active = false
	flight_speed = 0.0
	flight_model.global_position = AIR_PARK
	flight_model.rotation.y = rig.rotation.y
	flight_model.show()
	flight_cockpit.hide()
	gun.show()
	origin.position.y = flight_saved_origin
	rig.collision_mask = flight_saved_mask
	rig.global_position = AIR_PARK+Vector3(-3,0.12,0)
	rig.velocity = Vector3.ZERO

func flight_step(delta: float, throttle: float, yaw: float, lift: float) -> void:
	var dt := clampf(delta,0.0,0.1)
	flight_speed = move_toward(flight_speed,clampf(throttle,0.0,1.0)*28.0,dt*9.0)
	rig.rotate_y(-yaw*dt*0.7)
	var p := rig.global_position
	var airborne := p.y>0.25
	var v := -rig.global_basis.z*flight_speed
	# Deliberately arcade controls; head remains level for VR comfort.
	var climb := lift*7.5 if flight_speed>6.0 or airborne else 0.0
	p += Vector3(v.x,climb,v.z)*dt
	p.x = clampf(p.x,-WORLD_LIMIT,WORLD_LIMIT)
	p.z = clampf(p.z,WORLD_NORTH+0.5,WORLD_SOUTH-0.5)
	var runway := absf(p.x-100.0)<13.0 and absf(p.z+445.0)<119.0
	var taxi := absf(p.x-85.0)<14.0 and absf(p.z+445.0)<7.0
	var min_alt := 0.12 if runway or taxi else 36.0
	# Only allow departure from the runway corridor and landing in the airfield.
	if not runway and not taxi and p.y<36.0:
		p.x = rig.global_position.x
		p.z = rig.global_position.z
		min_alt = 0.12 if rig.global_position.y<36.0 else 36.0
	p.y = clampf(p.y,min_alt,145.0)
	rig.global_position = p
	rig.velocity = Vector3.ZERO
	flight_exit_ready = p.y<0.5 and flight_speed<1.0 and (runway or taxi)
	flight_display.text = "%03d KM/H | ALT %03d M\\n%s" % [int(flight_speed*3.6),int(p.y),"A : PARKING / SORTIR" if flight_exit_ready else "STICK D : ALTITUDE"]
	flight_status = "AVION | %d km/h | ALT %d m" % [int(flight_speed*3.6),int(p.y)]
	flight_propeller.rotation.z += dt*flight_speed*2.0

func update_flight(delta: float) -> bool:
	var a := right.is_button_pressed(&"ax_button") if xr_mode else Input.is_physical_key_pressed(KEY_E)
	if net==null or net.mode!=0 or lobby or finished:
		flight_a_held = a
		return false
	if not flight_active:
		if mech_id<0 and car_id<0 and a and not flight_a_held and mech_distance(rig.global_position,flight_model.global_position)<3.5:
			flight_enter()
		flight_a_held = a
		if not flight_active: return false
	var throttle := left.get_vector2(&"primary").y if xr_mode else float(Input.is_physical_key_pressed(KEY_W))
	var yaw := left.get_vector2(&"primary").x if xr_mode else float(Input.is_physical_key_pressed(KEY_D))-float(Input.is_physical_key_pressed(KEY_A))
	var lift := right.get_vector2(&"primary").y if xr_mode else float(Input.is_physical_key_pressed(KEY_UP))-float(Input.is_physical_key_pressed(KEY_DOWN))
	if a and not flight_a_held and flight_exit_ready:
		flight_leave()
		flight_a_held = a
		mech_a_held = a
		car_button_held = a
		return true
	flight_a_held = a
	flight_step(delta,throttle,yaw,lift)
	story_update(delta)
	return true

func refresh_mech_interior() -> void:""")
replace("\tif update_dev_mode(delta): return","\tif update_flight(delta): return\n\tif update_dev_mode(delta): return")
replace("\tupdate_city_contract(delta)\n","\tupdate_city_contract(delta)\n\tstory_update(delta)\n")
replace('\tif not city_hint.is_empty(): t += "\\n" + city_hint','''	if net!=null and net.mode==0:
		t += "\\nGENESIS : "+STORY_TITLES[story_stage]
		if not story_notice.is_empty(): t += "\\n"+story_notice
		if flight_active: t += "\\n"+flight_status
	if not city_hint.is_empty() and not flight_active: t += "\\n" + city_hint''')
# Keep player on the terrain, without altering flight mode.
replace("\trig.move_and_slide()\n","\trig.move_and_slide()\n\tif net.mode==0:\n\t\trig.global_position.x = clampf(rig.global_position.x,-WORLD_LIMIT,WORLD_LIMIT)\n\t\trig.global_position.z = clampf(rig.global_position.z,WORLD_NORTH+0.5,WORLD_SOUTH-0.5)\n")
p.write_text(s)
test=Path("game/check_startup.gd")
t=test.read_text()
anchor='\tprint("STARTUP TEST OK: world, player, network, locker and starter inventory")'
assert t.count(anchor)==1
t=t.replace(anchor,'''	var aircraft = world.get("flight_model")
	var cabin = world.get("flight_cockpit")
	if not is_instance_valid(aircraft) or not is_instance_valid(cabin) or world.get("story_beacons").size()!=5:
		push_error("OPEN WORLD TEST: missing aircraft or story markers")
		quit(1)
		return
	print("OPEN WORLD TEST OK: aircraft, cockpit, 5 story checkpoints")
'''+anchor,1)
test.write_text(t)
print("OPEN WORLD: connected 600 x 745 m region, industrial district, airfield, arcade aircraft and persistent chapter progression")
