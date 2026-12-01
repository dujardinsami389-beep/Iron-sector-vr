from pathlib import Path
p=Path("game/main.gd")
s=p.read_text()
def replace(old,new):
    global s
    if s.count(old)!=1: raise RuntimeError("Autopilot anchor: "+repr(old[:100]))
    s=s.replace(old,new,1)
replace("var copilot_clock := 0.0","""const AP_NAMES := ["NOVA CITY","INDUSTRIE","AERODROME","CENTRE DE RECHERCHE","OBSERVATOIRE","PARC GENESIS"]
const AP_TARGETS := [Vector3(0,0,-141),Vector3(-100,0,-245),Vector3(100,0,-330),Vector3(55,0,-640),Vector3(-110,0,-560),Vector3(-65,0,-665)]
var ap_enabled := false
var ap_destination := 2
var ap_vehicle := 0
var ap_toggle_held := true
var ap_dest_held := true
var ap_graph := AStar3D.new()
var ap_route := PackedVector3Array()
var ap_index := 0
var ap_direction := Vector3.ZERO
var ap_status := "MANUEL"
var ap_phase := 0
var ap_stall := 0.0
var ap_last_pos := Vector3.ZERO
var copilot_clock := 0.0""")
replace("\tbuild_vehicle_ai()\n","\tbuild_vehicle_ai()\n\tbuild_autopilot_graph()\n")
replace("func story_refresh() -> void:","""func ap_node(point: Vector3) -> int:
	var id := ap_graph.get_available_point_id()
	ap_graph.add_point(id,point)
	return id

func build_autopilot_graph() -> void:
	ap_graph.clear()
	var zs := [-141.0,-156.0,-166.0,-245.0,-260.0,-305.0,-330.0,-415.0,-445.0,-560.0,-640.0,-665.0]
	var trunk: Array[int] = []
	for z in zs:
		var id := ap_node(Vector3(0,0,float(z)))
		if not trunk.is_empty(): ap_graph.connect_points(trunk.back(),id)
		trunk.append(id)
	for target in AP_TARGETS:
		var point: Vector3 = target
		if absf(point.x)<0.1: continue
		var ix := zs.find(point.z)
		if ix>=0:
			var id := ap_node(point)
			ap_graph.connect_points(trunk[ix],id)

func ap_vehicle_kind() -> int:
	if flight_active: return 5
	if mech_id>=0: return mech_id+1
	if car_id>=0: return car_id+3
	return 0

func ap_stop(reason: String) -> void:
	ap_enabled = false
	ap_route = PackedVector3Array()
	ap_direction = Vector3.ZERO
	ap_status = reason
	ap_stall = 0.0

func ap_begin() -> void:
	ap_vehicle = ap_vehicle_kind()
	if ap_vehicle==0: return
	if mech_id>=0 and mech_charge[mech_id]<=5.0:
		ap_stop("ENERGIE FAIBLE")
		return
	if car_id>=0 and car_energy[car_id]<=5.0:
		ap_stop("ENERGIE FAIBLE")
		return
	ap_index = 0
	ap_stall = 0.0
	ap_last_pos = rig.global_position
	if flight_active:
		ap_phase = 0 if rig.global_position.y<35.0 else 1
		ap_enabled = true
		ap_status = "SKY | VOL AUTO"
		return
	var current := Vector3(rig.global_position.x,0,rig.global_position.z)
	var from_id := ap_graph.get_closest_point(current)
	var target: Vector3 = AP_TARGETS[ap_destination]
	var to_id := ap_graph.get_closest_point(target)
	if from_id<0 or to_id<0 or current.distance_to(ap_graph.get_point_position(from_id))>55.0:
		ap_stop("REJOINS UNE ROUTE")
		return
	ap_route = ap_graph.get_point_path(from_id,to_id)
	if ap_route.is_empty():
		ap_stop("ITINERAIRE INDISPONIBLE")
		return
	ap_enabled = true
	ap_status = "ROUTE AUTO"

func ap_poll() -> void:
	var toggle: bool = right.is_button_pressed(&"primary_click") if xr_mode else Input.is_physical_key_pressed(KEY_F7)
	var dest: bool = left.is_button_pressed(&"primary_click") if xr_mode else Input.is_physical_key_pressed(KEY_F6)
	var allowed: bool = net!=null and net.mode==0 and not lobby and not finished and ap_vehicle_kind()!=0 and not phone_open and not media_open
	if not allowed:
		if ap_enabled: ap_stop("MANUEL")
	else:
		if ap_enabled and ap_vehicle_kind()!=ap_vehicle: ap_stop("VEHICULE CHANGE")
		if dest and not ap_dest_held and not ap_enabled:
			ap_destination = posmod(ap_destination+1,AP_NAMES.size())
			ap_status = "DESTINATION CHOISIE"
		if toggle and not ap_toggle_held:
			if ap_enabled: ap_stop("REPRISE MANUELLE")
			else: ap_begin()
	ap_toggle_held = toggle
	ap_dest_held = dest

func ap_manual_input(move: Vector2) -> bool:
	var turn := right.get_vector2(&"primary") if xr_mode else Vector2.ZERO
	return move.length()>0.25 or turn.length()>0.25

func ap_ground_input(move: Vector2, delta: float) -> Vector2:
	ap_direction = Vector3.ZERO
	if not ap_enabled or flight_active: return move
	if ap_manual_input(move):
		ap_stop("REPRISE MANUELLE")
		return move
	if (mech_id>=0 and mech_charge[mech_id]<=5.0) or (car_id>=0 and car_energy[car_id]<=5.0):
		ap_stop("ENERGIE FAIBLE")
		car_speed = 0.0
		return Vector2.ZERO
	if ap_vehicle_kind()!=ap_vehicle:
		ap_stop("VEHICULE CHANGE")
		return move
	var pos := Vector3(rig.global_position.x,0,rig.global_position.z)
	while ap_index<ap_route.size() and pos.distance_to(ap_route[ap_index])<2.1:
		ap_index += 1
	if ap_index>=ap_route.size():
		ap_stop("ARRIVEE")
		car_speed = 0.0
		return Vector2.ZERO
	var goal: Vector3 = ap_route[ap_index]
	var offset := goal-pos
	var direction := offset.normalized()
	# Stop before static obstacles; never steer through scenery or teleport.
	if rig.test_move(rig.global_transform,direction*0.8):
		ap_stop("OBSTACLE | REPRISE MANUELLE")
		car_speed = 0.0
		return Vector2.ZERO
	if rig.global_position.distance_to(ap_last_pos)<0.015 and absf(wrapf(atan2(-direction.x,-direction.z)-rig.rotation.y,-PI,PI))<0.7:
		ap_stall += delta
	else:
		ap_stall = 0.0
	ap_last_pos = rig.global_position
	if ap_stall>2.5:
		ap_stop("TRAJET BLOQUE")
		car_speed = 0.0
		return Vector2.ZERO
	var desired := atan2(-direction.x,-direction.z)
	var error := wrapf(desired-rig.rotation.y,-PI,PI)
	# Limited yaw rate and reduced speed on corners for headset comfort.
	rig.rotate_y(clampf(error,-delta*0.75,delta*0.75))
	var scale := clampf(1.0-absf(error)/1.2,0.0,1.0)
	var speed := minf(0.65,offset.length()/6.0)*scale
	ap_direction = direction*speed
	ap_status = "ROUTE | %dm" % int(pos.distance_to(AP_TARGETS[ap_destination]))
	return Vector2(0,speed)

func ap_air_input(throttle: float, yaw: float, lift: float) -> Vector3:
	if not ap_enabled: return Vector3(throttle,yaw,lift)
	if absf(throttle)>0.25 or absf(yaw)>0.25 or absf(lift)>0.25:
		ap_stop("REPRISE MANUELLE")
		return Vector3(throttle,yaw,lift)
	var pos := rig.global_position
	var goal: Vector3 = AP_TARGETS[ap_destination]
	if ap_phase==0:
		# Climb vertically over the clear runway before leaving its corridor.
		if pos.y>=38.0: ap_phase = 1
		else:
			var heading := wrapf(0.0-rig.rotation.y,-PI,PI)
			ap_status = "DECOLLAGE AUTO"
			return Vector3(0.42 if absf(heading)<0.25 else 0.0,clampf(-heading*2.0,-0.65,0.65),1.0 if absf(heading)<0.25 else 0.0)
	if ap_destination==2: goal = Vector3(100,55,-385)
	var flat := Vector3(goal.x-pos.x,0,goal.z-pos.z)
	var distance := flat.length()
	if ap_destination==2 and (ap_phase==2 or (distance<4.0 and absf(pos.y-55.0)<3.0 and flight_speed<1.0)):
		ap_phase = 2
		if absf(pos.x-100.0)>10.0 or absf(pos.z+445.0)>110.0:
			ap_stop("HORS PISTE | REPRISE MANUELLE")
			return Vector3.ZERO
		if pos.y<0.5 and flight_speed<1.0:
			ap_stop("ATTERRISSAGE TERMINE")
			return Vector3.ZERO
		ap_status = "SKY | ATTERRISSAGE AUTO"
		return Vector3(0,0,-0.65)
	if ap_destination!=2 and distance<10.0 and absf(pos.y-55.0)<3.0 and flight_speed<1.0:
		ap_stop("ARRIVEE | VOL STATIONNAIRE")
		return Vector3.ZERO
	var angle := atan2(-flat.x,-flat.z) if distance>2.0 else rig.rotation.y
	var error := wrapf(angle-rig.rotation.y,-PI,PI)
	var drive := clampf(distance/45.0,0.0,0.65)*clampf(1.0-absf(error)/0.85,0.0,1.0)
	if distance<(3.0 if ap_destination==2 else 10.0): drive = 0.0
	ap_status = "SKY | CAP %s | %dm" % [AP_NAMES[ap_destination],int(distance)]
	return Vector3(drive,clampf(-error*1.6,-0.8,0.8),clampf((55.0-pos.y)/10.0,-1.0,1.0))

func ap_hud() -> String:
	if ap_vehicle_kind()==0: return ""
	return "AUTO "+("ON" if ap_enabled else "OFF")+" | "+AP_NAMES[ap_destination]+" | "+ap_status+"\\nClic stick G : destination | clic stick D : auto"

func story_refresh() -> void:""")
replace("\tif phone_update(delta): return\n","\tap_poll()\n\tif phone_update(delta): return\n")
replace("\tvar forward := -eye.global_basis.z","\tmove = ap_ground_input(move,delta)\n\tvar forward := -eye.global_basis.z")
replace("\tvar direction := (forward*move.y+side*move.x).limit_length(1.0)","\tvar direction := (forward*move.y+side*move.x).limit_length(1.0)\n\tif ap_enabled and mech_id>=0: direction = ap_direction")
replace("\tflight_step(delta,throttle,yaw,lift)","\tvar autopilot_axes := ap_air_input(throttle,yaw,lift)\n\tflight_step(delta,autopilot_axes.x,autopilot_axes.y,autopilot_axes.z)")
replace("func vehicle_ai_tip(id: int) -> String:\n","func vehicle_ai_tip(id: int) -> String:\n\tif ap_enabled and id==vehicle_ai_id(): return ap_status\n")
replace('\t\tif flight_active: t += "\\n"+flight_status','\t\tif flight_active: t += "\\n"+flight_status\n\t\tif ap_vehicle_kind()!=0: t += "\\n"+ap_hud()')
p.write_text(s)
test=Path("game/check_startup.gd")
t=test.read_text()
anchor='\tprint("STARTUP TEST OK: world, player, network, locker and starter inventory")'
assert t.count(anchor)==1
t=t.replace(anchor,'''	var graph = world.get("ap_graph")
	if graph.get_point_count()<15:
		push_error("AUTOPILOT TEST: missing connected road graph")
		quit(1)
		return
	var start_id = graph.get_closest_point(Vector3(0,0,-141))
	var end_id = graph.get_closest_point(Vector3(100,0,-330))
	var route = graph.get_point_path(start_id,end_id)
	if route.size()<2 or route[route.size()-1].distance_to(Vector3(100,0,-330))>0.01:
		push_error("AUTOPILOT TEST: route not connected to airfield")
		quit(1)
		return
	print("AUTOPILOT TEST OK: connected road graph and route to airfield; manual and headset flight tests required")
'''+anchor,1)
test.write_text(t)
print("AUTOPILOT: five vehicles, selectable destinations, deterministic AStar road routing, obstacle stop, energy safeguard, arcade flight guidance, manual override")
