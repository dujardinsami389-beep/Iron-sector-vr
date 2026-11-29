from pathlib import Path
p=Path("game/main.gd")
s=p.read_text()
def replace(old,new):
    global s
    if s.count(old)!=1:
        raise RuntimeError("Unexpected source: "+old[:100])
    s=s.replace(old,new,1)
replace("var rig: CharacterBody3D", """var rig: CharacterBody3D
var mechs: Array[Node3D] = []
var mech_charge: Array[float] = [100.0,100.0]
var mech_stations: Array[Vector3] = [Vector3(-3.5,0,-1),Vector3(3.5,0,-21),Vector3(-3.5,0,-43)]
var mech_id := -1
var mech_a_held := true
var mech_cockpit: Node3D
var mech_display: Label3D
var mech_origin_y := 0.0
var mech_reserve: Array[bool] = [false,false]
var mech_hud_clock := 0.0
var mech_hint := ""
var mech_panel_labels: Array[Label3D] = []
""")
replace("	build_player()\n", "	build_player()\n	build_mech_garage()\n")
replace("func build_player() -> void:", """func add_mech_asset(parent: Node3D, path: String, offset: Vector3) -> bool:
	if not ResourceLoader.exists(path):
		return false
	var asset := load(path) as PackedScene
	if asset == null: return false
	var item := asset.instantiate() as Node3D
	if item == null: return false
	parent.add_child(item)
	item.position = offset
	return true

func build_mech_garage() -> void:
	var armor := material(Color("5b6764"),0.5)
	var yellow := material(Color("d99b37"),0.25)
	var black := material(Color("20282b"),0.2)
	var lamp := material(Color("42ffa8"),0.0,1.3)
	for i in range(2):
		var mech := Node3D.new()
		add_child(mech)
		mech.position = Vector3(-3.5 if i==0 else 3.5,0.03,4.0)
		var hull := Node3D.new()
		mech.add_child(hull)
		hull.name = "Hull"
		if not add_mech_asset(hull,"res://mech_assets/legs.glb",Vector3.ZERO):
			for x in [-0.48,0.48]:
				box(hull,Vector3(x,0.17,0),Vector3(0.65,0.34,1.05),black)
				box(hull,Vector3(x,0.86,0),Vector3(0.42,1.18,0.55),armor)
				box(hull,Vector3(x,0.70,-0.30),Vector3(0.43,0.4,0.15),yellow)
		if not add_mech_asset(hull,"res://mech_assets/torso.glb",Vector3(0,1.4,0)):
			box(hull,Vector3(0,1.9,0.27),Vector3(1.48,1.0,0.53),armor)
			box(hull,Vector3(0,1.47,0),Vector3(1.35,0.23,1.10),black)
			for x in [-0.72,0.72]:
				box(hull,Vector3(x,2.1,0),Vector3(0.18,0.8,0.98),yellow)
			box(hull,Vector3(0,2.56,0),Vector3(1.64,0.16,1.15),armor)
		for x in [-1.0,1.0]:
			box(hull,Vector3(x,1.90,0),Vector3(0.42,0.68,0.54),armor)
			box(hull,Vector3(x,1.35,-0.20),Vector3(0.39,0.64,0.60),black)
		var label := sign3d(hull,Vector3(0,2.9,0),"MECHA %02d | A : MONTER" % (i+1),0.0038)
		label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		mech_panel_labels.append(label)
		mechs.append(mech)
	for station in mech_stations:
		box(self,station+Vector3(0,0.045,0),Vector3(2.65,0.09,2.65),black)
		for x in [-1.14,1.14]:
			box(self,station+Vector3(x,0.10,0),Vector3(0.12,0.08,2.35),lamp)
		for z in [-1.14,1.14]:
			box(self,station+Vector3(0,0.10,z),Vector3(2.35,0.08,0.12),lamp)
		box(self,station+Vector3(1.65,0.75,0),Vector3(0.42,1.5,0.47),armor)
		box(self,station+Vector3(1.65,1.27,0.25),Vector3(0.27,0.21,0.035),lamp)
		var tag := sign3d(self,station+Vector3(0,2.15,0),"BORNE DE RECHARGE",0.0036)
		tag.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	mech_cockpit = Node3D.new()
	rig.add_child(mech_cockpit)
	mech_cockpit.position.y = 1.45
	box(mech_cockpit,Vector3(0,0.92,-0.72),Vector3(1.10,0.19,0.48),black)
	for x in [-0.67,0.67]:
		box(mech_cockpit,Vector3(x,1.2,-0.12),Vector3(0.12,0.52,0.95),armor)
		box(mech_cockpit,Vector3(x,1.55,-0.55),Vector3(0.09,0.90,0.09),yellow)
		box(mech_cockpit,Vector3(x,1.00,-0.15),Vector3(0.18,0.05,0.24),lamp)
	mech_display = sign3d(mech_cockpit,Vector3(0,1.11,-0.78),"BATTERIE",0.0022)
	mech_display.modulate = Color("7dffb7")
	mech_cockpit.hide()

func mech_distance(a: Vector3,b: Vector3) -> float:
	return Vector2(a.x-b.x,a.z-b.z).length()

func mech_at_station(p: Vector3) -> bool:
	for station in mech_stations:
		if mech_distance(p,station) < 1.65: return true
	return false

func exit_mech() -> void:
	if mech_id < 0: return
	var old := mechs[mech_id]
	old.get_node("Hull").show()
	var offset := rig.global_basis.x*1.25
	rig.global_position += Vector3(offset.x,0,offset.z)
	origin.position.y = mech_origin_y
	mech_cockpit.hide()
	mech_id = -1
	update_hud()

func mech_input(delta: float) -> void:
	if net.mode != 0:
		if mech_id >= 0: exit_mech()
		return
	var pressed := right.is_button_pressed(&"ax_button") if xr_mode else Input.is_physical_key_pressed(KEY_E)
	var near := -1
	for i in range(mechs.size()):
		if mech_distance(rig.global_position,mechs[i].global_position) < 2.2:
			near = i
			break
	if pressed and not mech_a_held:
		if mech_id >= 0:
			exit_mech()
		elif near >= 0 and not finished:
			mech_id = near
			rig.global_position = mechs[near].global_position
			mech_origin_y = origin.position.y
			origin.position.y += 1.45
			mechs[near].get_node("Hull").hide()
			mech_cockpit.show()
	mech_a_held = pressed
	if mech_id >= 0:
		mech_hint = "MECHA %d | BATTERIE %d%% | A : DESCENDRE" % [mech_id+1,int(ceil(mech_charge[mech_id]))]
		if mech_at_station(rig.global_position):
			mech_hint += " | RECHARGE"
		elif mech_charge[mech_id] <= 0.0:
			mech_hint += " | PANNE - DESCENDS"
		elif mech_charge[mech_id] < 20.0:
			mech_hint += " | BATTERIE FAIBLE"
		mech_display.text = "%d%%  %s" % [int(ceil(mech_charge[mech_id])),"RECHARGE" if mech_at_station(rig.global_position) else "ENERGIE"]
		mech_display.modulate = Color("ff8555") if mech_charge[mech_id] < 20.0 else Color("7dffb7")
	else:
		mech_hint = "A : MONTER DANS LE MECHA" if near >= 0 else "MECHAS : A pour monter / bornes vertes pour recharger"
	mech_hud_clock += delta
	if mech_hud_clock >= 0.35:
		mech_hud_clock = 0.0
		for i in range(mechs.size()):
			mech_panel_labels[i].text = "MECHA %02d | %d%% | A : MONTER" % [i+1,int(ceil(mech_charge[i]))]
		update_hud()

func mech_drive(delta: float, direction: Vector3) -> float:
	if net.mode != 0: return 2.15
	for i in range(mechs.size()):
		var pos := rig.global_position if mech_id == i else mechs[i].global_position
		if mech_at_station(pos) and (mech_id != i or direction.length() < 0.15):
			mech_charge[i] = minf(100.0,mech_charge[i]+12.0*delta)
			mech_reserve[i] = false
		elif mech_id == i:
			if direction.length() > 0.15:
				mech_charge[i] = maxf(0.0,mech_charge[i]-1.15*delta)
			if mech_charge[i] <= 0.0: mech_reserve[i] = true
		elif mech_reserve[i]:
			mech_charge[i] = minf(15.0,mech_charge[i]+3.0*delta)
			if mech_charge[i] >= 15.0: mech_reserve[i] = false
	if mech_id < 0: return 2.15
	return 0.0 if mech_charge[mech_id] <= 0.0 else 3.3

func build_player() -> void:""")
replace("	elapsed += delta\n", "	mech_input(delta)\n	elapsed += delta\n")
replace("	rig.velocity = direction*2.15\n", "	rig.velocity = direction*mech_drive(delta,direction)\n")
replace("	rig.move_and_slide()\n", """	rig.move_and_slide()
	if mech_id >= 0:
		mechs[mech_id].global_position = rig.global_position
		mechs[mech_id].rotation.y = rig.rotation.y
""")
replace("	if net != null:\n		t += ", "	if not mech_hint.is_empty() and not finished:\n		t += \"\\n\" + mech_hint\n	if net != null:\n		t += ")
p.write_text(s)
