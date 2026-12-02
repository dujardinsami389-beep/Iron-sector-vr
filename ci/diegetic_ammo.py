from pathlib import Path
p=Path("game/main.gd")
s=p.read_text()
def replace(old,new):
    global s
    if s.count(old)!=1: raise RuntimeError("Diegetic HUD anchor: "+repr(old[:110]))
    s=s.replace(old,new,1)
replace("var gun: Node3D","""var gun: Node3D
var ammo_display: Node3D
var ammo_digits: Label3D
var ammo_state: Label3D
var ammo_ticks: Array[MeshInstance3D] = []
var ammo_tick_material: StandardMaterial3D
var ammo_empty_material: StandardMaterial3D
var wrist_status: Label3D
var wrist_panel: Node3D
var ammo_last_count := -1
var ammo_last_state := -1
var wrist_clock := 0.0""")
replace("\tmake_detailed_blaster()\n","\tmake_detailed_blaster()\n\tbuild_ammo_display()\n")
replace("\thud.no_depth_test = true","\thud.no_depth_test = true\n\tif xr_mode: build_wrist_status()")
replace("func _physics_process(delta: float) -> void:","""func build_ammo_display() -> void:
	ammo_display = Node3D.new()
	ammo_display.name = "IntegratedAmmoDisplay"
	gun_visual.add_child(ammo_display)
	ammo_display.position = Vector3(0,0.090,0.075)
	ammo_display.rotation_degrees.x = -42.0
	var casing := material(Color("2c3944"),0.54)
	var screen := material(Color("05151d"),0.10)
	screen.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	box(ammo_display,Vector3(0,0,-0.006),Vector3(0.103,0.080,0.018),casing)
	box(ammo_display,Vector3(0,0,0.005),Vector3(0.091,0.068,0.004),screen)
	ammo_digits = sign3d(ammo_display,Vector3(0,0.008,0.009),"12",0.00052)
	ammo_digits.font_size = 70
	ammo_digits.outline_size = 0
	ammo_digits.no_depth_test = false
	ammo_digits.modulate = Color("75eaff")
	ammo_state = sign3d(ammo_display,Vector3(0,-0.018,0.009),"ENERGIE",0.00020)
	ammo_state.font_size = 30
	ammo_state.outline_size = 0
	ammo_state.modulate = Color("90b8cc")
	ammo_tick_material = material(Color("75eaff"),0.0,0.8)
	ammo_empty_material = material(Color("23323a"))
	ammo_tick_material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	ammo_empty_material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	for i in range(12):
		var tick := box(ammo_display,Vector3(-0.0385+float(i)*0.007,-0.027,0.010),Vector3(0.0052,0.005,0.001),ammo_tick_material)
		tick.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		ammo_ticks.append(tick)
	update_ammo_display(true)

func update_ammo_display(force: bool = false) -> void:
	if not is_instance_valid(ammo_digits): return
	var state := 2 if reload_timer>0.0 else (1 if cell_held else 0)
	var rounds := clampi(ammo,0,12)
	if not force and rounds==ammo_last_count and state==ammo_last_state: return
	ammo_last_count = rounds
	ammo_last_state = state
	var tint := Color("75eaff")
	if state!=0: tint = Color("ffc56b")
	elif rounds==0: tint = Color("ff514d")
	elif rounds<=3: tint = Color("ffb55b")
	ammo_digits.text = "%02d" % rounds
	ammo_digits.modulate = tint
	ammo_tick_material.albedo_color = tint
	ammo_tick_material.emission = tint
	ammo_state.text = "RECHARGE" if state==2 else ("CELLULE" if state==1 else ("VIDE" if rounds==0 else "MUNITIONS"))
	ammo_state.modulate = tint
	for i in range(ammo_ticks.size()):
		ammo_ticks[i].material_override = ammo_tick_material if i<rounds else ammo_empty_material

func build_wrist_status() -> void:
	wrist_panel = Node3D.new()
	wrist_panel.name = "WristMissionStatus"
	left.add_child(wrist_panel)
	wrist_panel.position = Vector3(0,0.035,0.13)
	wrist_panel.rotation_degrees.x = -65.0
	var frame := material(Color("253441"),0.25)
	var screen := material(Color("07141c"))
	screen.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	box(wrist_panel,Vector3(0,0,-0.006),Vector3(0.175,0.104,0.014),frame)
	box(wrist_panel,Vector3(0,0,0.003),Vector3(0.163,0.092,0.004),screen)
	wrist_status = sign3d(wrist_panel,Vector3(0,0,0.007),"",0.00026)
	wrist_status.font_size = 32
	wrist_status.outline_size = 0
	wrist_status.modulate = Color("a6eaff")
	wrist_panel.hide()

func wrist_update(delta: float) -> void:
	if not xr_mode or not is_instance_valid(wrist_panel): return
	if lobby:
		wrist_panel.hide()
		return
	# Original full-screen gameplay HUD is no longer visible. Keep menu and address editor intact.
	hud.hide()
	var offset := wrist_panel.global_position-eye.global_position
	var looking := left.get_is_active() and offset.length()>0.12 and offset.length()<0.85 and (-eye.global_basis.z).dot(offset.normalized())>0.94
	wrist_panel.visible = looking and not phone_open and not cos_open and not armory_open and not media_open
	if not wrist_panel.visible: return
	wrist_clock += delta
	if wrist_clock<0.15 and not wrist_status.text.is_empty(): return
	wrist_clock = 0.0
	var line := "VIE %d | CIBLES %d/%d" % [hp,score,enemy_total]
	if net!=null and net.waiting: line += "\\nATTENTE DU SALON"
	elif finished: line += "\\nMISSION TERMINEE\\nGRIP D : RECOMMENCER"
	elif ap_vehicle_kind()!=0:
		line += "\\n"+ap_status.left(26)+"\\n"+AP_NAMES[ap_destination].left(26)
	else:
		var objective := "EXPLORE NOVA CITY"
		if net!=null and net.mode==0 and story_stage<STORY_TITLES.size(): objective = str(STORY_TITLES[story_stage])
		line += "\\n"+objective.left(28)
		for i in range(HUB_Z.size()):
			if rig.global_position.distance_to(hub_pos(i))<7.0:
				line += "\\nNAVETTE "+str(HUB_NAMES[hub_choice]).left(20)
				break
	line += "\\n%d CR" % pay_balance
	wrist_status.text = line

func _physics_process(delta: float) -> void:
	update_ammo_display()
	wrist_update(delta)""")
replace("func update_hud() -> void:\n","func update_hud() -> void:\n\tupdate_ammo_display()\n\tif xr_mode and not lobby and is_instance_valid(hud): hud.hide()\n")
p.write_text(s)
test=Path("game/check_startup.gd")
t=test.read_text()
anchor='\tprint("STARTUP TEST OK: world, player, network, locker and starter inventory")'
assert t.count(anchor)==1
t=t.replace(anchor,'''	var ammo_label = world.get("ammo_digits")
	var ammo_state_label = world.get("ammo_state")
	var ammo_display_node = world.get("ammo_display")
	if not is_instance_valid(ammo_label) or not is_instance_valid(ammo_display_node) or world.get("ammo_ticks").size()!=12:
		push_error("AMMO DISPLAY TEST: missing weapon-mounted display")
		quit(1)
		return
	var initial_ammo: int = world.get("ammo")
	var initial_reload: float = world.get("reload_timer")
	world.set("ammo",3)
	world.call("update_ammo_display",true)
	if ammo_label.text!="03":
		push_error("AMMO DISPLAY TEST: count mismatch")
		quit(1)
		return
	world.set("ammo",0)
	world.call("update_ammo_display",true)
	if ammo_label.text!="00" or ammo_state_label.text!="VIDE":
		push_error("AMMO DISPLAY TEST: empty state")
		quit(1)
		return
	world.set("reload_timer",0.5)
	world.call("update_ammo_display",true)
	if ammo_state_label.text!="RECHARGE":
		push_error("AMMO DISPLAY TEST: missing reload state")
		quit(1)
		return
	world.set("ammo",initial_ammo)
	world.set("reload_timer",initial_reload)
	world.call("update_ammo_display",true)
	print("AMMO DISPLAY TEST OK: weapon attachment, exact rounds, empty and reload states")
'''+anchor,1)
test.write_text(t)
print("DIEGETIC HUD: integrated blaster ammo count and 12-segment bar, VR HUD hidden in gameplay, wrist mission status on glance")
