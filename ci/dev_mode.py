from pathlib import Path
p=Path("game/main.gd")
s=p.read_text()
def replace(old,new):
    global s
    if s.count(old)!=1: raise RuntimeError("Unexpected source: "+old[:100])
    s=s.replace(old,new,1)
replace("var city_reward := 0","""var city_reward := 0
var dev_panel: Node3D
var dev_rows: Array[Label3D] = []
var dev_info: Label3D
var dev_open := false
var dev_verified_role := "player"
var dev_hold := 0.0
var dev_toggle_latched := false
var dev_confirm_held := true
var dev_nav_held := false
var dev_selected := 0
var dev_notice := ""
const DEV_OPTIONS := ["TELEPORTER : HANGAR","TELEPORTER : VILLE","RECHARGER LES MECHAS","AJOUTER 1000 CREDITS TEST","REINITIALISER LE CONTRAT","TESTER LE CIRCUIT","FERMER"]""")
replace("func build_city_contracts() -> void:","""func make_dev_panel() -> void:
	dev_panel = Node3D.new()
	add_child(dev_panel)
	var bg := material(Color("101d2c"))
	bg.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	box(dev_panel,Vector3(0,0,-0.05),Vector3(2.6,2.1,0.07),bg)
	var title := sign3d(dev_panel,Vector3(0,0.90,0.012),"IRON SECTOR | MODE DEV",0.0038)
	title.modulate = Color("7fe8ff")
	for i in range(DEV_OPTIONS.size()):
		var label := sign3d(dev_panel,Vector3(0,0.63-float(i)*0.20,0.012),DEV_OPTIONS[i],0.0029)
		dev_rows.append(label)
	dev_info = sign3d(dev_panel,Vector3(0,-0.88,0.012),"",0.0018)
	dev_panel.hide()

func dev_relocate(target: Vector3) -> void:
	if car_id >= 0: leave_city_car()
	if mech_id >= 0: exit_mech()
	rig.global_position = target
	rig.velocity = Vector3.ZERO
	mech_a_held = true
	car_button_held = true

func dev_action(choice: int) -> void:
	if dev_verified_role not in ["founder", "developer"]: return
	match choice:
		0:
			dev_relocate(Vector3(0,0.03,4.0))
			dev_notice = "HANGAR"
		1:
			dev_relocate(Vector3(0,0.03,-76.0))
			dev_notice = "VILLE"
		2:
			mech_charge.fill(100.0)
			mech_reserve.fill(false)
			dev_notice = "BATTERIES 100%"
		3:
			city_reward += 1000
			dev_notice = "+1000 CREDITS TEST"
		4:
			reset_city_contract()
			city_contract_notice_time = 0.0
			dev_notice = "CONTRAT REINITIALISE"
		5:
			reset_city_contract()
			dev_relocate(city_contract_start+Vector3(0,0.03,0))
			dev_open = false
		6:
			dev_open = false
	if choice < 2:
		dev_open = false
	update_hud()

func update_dev_mode(delta: float) -> bool:
	# Never allow test commands in release exports or a network game.
	if dev_verified_role not in ["founder", "developer"] or not OS.is_debug_build() or lobby or net == null or net.mode != 0:
		dev_open = false
		if is_instance_valid(dev_panel): dev_panel.hide()
		return false
	var toggle := right.is_button_pressed(&"by_button") if xr_mode else Input.is_physical_key_pressed(KEY_F1)
	var confirm := right.is_button_pressed(&"ax_button") if xr_mode else Input.is_physical_key_pressed(KEY_ENTER)
	if toggle:
		dev_hold += delta
		if dev_hold >= 0.8 and not dev_toggle_latched:
			dev_toggle_latched = true
			dev_open = not dev_open
			dev_confirm_held = true
			dev_nav_held = true
			if dev_open:
				if not is_instance_valid(dev_panel): make_dev_panel()
				dev_panel.global_transform = eye.global_transform.orthonormalized()
				dev_panel.global_position -= eye.global_basis.z * 2.4
				dev_panel.show()
	else:
		dev_hold = 0.0
		dev_toggle_latched = false
	if not dev_open:
		if is_instance_valid(dev_panel): dev_panel.hide()
		return false
	var axis := 0.0
	if xr_mode:
		axis = left.get_vector2(&"primary").y
	else:
		axis = float(Input.is_physical_key_pressed(KEY_UP))-float(Input.is_physical_key_pressed(KEY_DOWN))
	if absf(axis)>0.55:
		if not dev_nav_held:
			dev_selected = posmod(dev_selected+(-1 if axis>0 else 1),DEV_OPTIONS.size())
		dev_nav_held = true
	else:
		dev_nav_held = false
	if confirm and not dev_confirm_held:
		dev_action(dev_selected)
	dev_confirm_held = confirm
	for i in range(dev_rows.size()):
		dev_rows[i].text = ("> " if i==dev_selected else "")+DEV_OPTIONS[i]
		dev_rows[i].modulate = Color("7fe8ff") if i==dev_selected else Color.WHITE
	dev_info.text = "FPS %d | AUTOS %d | MECHAS %d | %s" % [Engine.get_frames_per_second(),city_cars.size(),mechs.size(),dev_notice]
	if not dev_open: dev_panel.hide()
	rig.velocity = Vector3.ZERO
	mech_a_held = true
	car_button_held = true
	return true

func build_city_contracts() -> void:""")
replace("\tupdate_city_car(delta)\n","\tif update_dev_mode(delta): return\n\tupdate_city_car(delta)\n")
p.write_text(s)
print("DEV MODE: debug-only solo menu, teleports, battery reset, credits, contract testing and performance diagnostics")
