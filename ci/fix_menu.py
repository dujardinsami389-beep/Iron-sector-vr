from pathlib import Path
p=Path("game/main.gd")
s=p.read_text()
def replace(old,new):
    global s
    if s.count(old)!=1:
        raise RuntimeError("Unexpected source: "+old[:100])
    s=s.replace(old,new,1)
replace("var menu_axis := false", """var menu_axis := false
var menu_next_held := false
var menu_prev_held := false
var menu_panel: Node3D
var menu_rows: Array[Label3D] = []
var menu_footer: Label3D
var menu_delay := 0.0
var gaze_row := -1
var gaze_time := 0.0
var gaze_armed := false
const ROW_Y := [0.62,0.40,0.18,-0.18,-0.40,-0.62]
const MODE_NAMES := ["SOLO / ECHO", "CREER COOP", "REJOINDRE WI-FI", "REJOINDRE PAR IP", "SOLO / ECHO MICRO LOCAL", "REGLER ADRESSE IP"]""")
replace("func _physics_process(delta: float) -> void:", """func make_vr_menu() -> void:
	menu_panel = Node3D.new()
	add_child(menu_panel)
	menu_panel.global_transform = eye.global_transform.orthonormalized()
	menu_panel.global_position -= eye.global_basis.z * 2.4
	var bg := material(Color("101d2c"))
	bg.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	box(menu_panel,Vector3(0,0,-0.045),Vector3(2.40,1.98,0.06),bg)
	var title := sign3d(menu_panel,Vector3(0,0.87,0.01),"IRON SECTOR VR",0.0038)
	title.modulate = Color("7fe8ff")
	for i in range(6):
		var row := sign3d(menu_panel,Vector3(0,ROW_Y[i],0.015),MODE_NAMES[i],0.0032)
		menu_rows.append(row)
	menu_footer = sign3d(menu_panel,Vector3(0,-0.87,0.01),"A / gachette : valider | B : suivant",0.0019)
	hud.hide()
	gaze_armed = false

func update_vr_menu(delta: float) -> void:
	if not xr_mode or not lobby or edit_address:
		if is_instance_valid(menu_panel): menu_panel.hide()
		return
	menu_delay += delta
	if menu_delay < 1.0: return
	if not is_instance_valid(menu_panel):
		make_vr_menu()
	menu_panel.show()
	hud.hide()
	var origin_local := menu_panel.to_local(eye.global_position)
	var direction := menu_panel.global_basis.inverse() * (-eye.global_basis.z)
	var row_hit := -1
	if direction.z < -0.01:
		var t := -origin_local.z / direction.z
		if t > 0.0:
			var hit := origin_local + direction*t
			if absf(hit.x) < 1.08:
				for i in range(6):
					if absf(hit.y-ROW_Y[i]) < 0.087: row_hit = i
	if row_hit == -1:
		gaze_armed = true
		gaze_row = -1
		gaze_time = 0.0
	elif gaze_armed:
		if row_hit != gaze_row:
			gaze_row = row_hit
			gaze_time = 0.0
		else:
			gaze_time += delta
		if gaze_time >= 2.5:
			gaze_time = 0.0
			gaze_armed = false
			choose_mode(row_hit)
			return
	for i in range(6):
		menu_rows[i].modulate = Color("77e7ff") if i == menu_choice or i == gaze_row else Color.WHITE
		menu_rows[i].text = ("> " if i == menu_choice else "") + MODE_NAMES[i]
	menu_footer.text = "Regarde un mode 2,5 s ou utilise A / B"
	if gaze_row >= 0:
		menu_footer.text = "Selection au regard : %d%%" % int(clampf(gaze_time/2.5,0.0,1.0)*100.0)

func menu_confirm() -> bool:
	return right.get_float(&"trigger") > 0.35 or right.is_button_pressed(&"trigger_click") or right.is_button_pressed(&"ax_button") or left.get_float(&"trigger") > 0.35 or left.is_button_pressed(&"trigger_click")

func _physics_process(delta: float) -> void:""")
replace("""	if lobby:
		if xr_mode:
			var stick := left.get_vector2(&"primary")""","""	if lobby:
		if xr_mode:
			update_vr_menu(delta)
			if not lobby: return
			var stick := left.get_vector2(&"primary")
			if stick.length() < 0.25: stick = right.get_vector2(&"primary")""")
replace('var confirm := right.get_float(&"trigger")>0.65','var confirm := menu_confirm()')
replace("""			var press := right.get_float(&"trigger") > 0.65
			if press and not last_menu:
				choose_mode(menu_choice)
			last_menu = press""","""			var next_pressed := right.is_button_pressed(&"by_button") or left.is_button_pressed(&"by_button")
			var prev_pressed := left.is_button_pressed(&"ax_button")
			if next_pressed and not menu_next_held:
				menu_choice = posmod(menu_choice+1,6)
				update_hud()
			if prev_pressed and not menu_prev_held:
				menu_choice = posmod(menu_choice-1,6)
				update_hud()
			menu_next_held = next_pressed
			menu_prev_held = prev_pressed
			var press := menu_confirm()
			if press and not last_menu:
				choose_mode(menu_choice)
			last_menu = press""")
replace("""	if choice == 5:
		edit_address = true""","""	if choice == 5:
		if is_instance_valid(menu_panel): menu_panel.hide()
		if xr_mode: hud.show()
		edit_address = true""")
replace("""	lobby = false
	last_trigger = true""","""	lobby = false
	if is_instance_valid(menu_panel): menu_panel.hide()
	if xr_mode: hud.show()
	last_trigger = true""")
replace("""	edit_address = false
	var config := ConfigFile.new()""","""	edit_address = false
	gaze_armed = false
	gaze_row = -1
	gaze_time = 0.0
	var config := ConfigFile.new()""")
replace("Joystick gauche + gachette / PC : 1-6","A / gachette : valider - B : suivant / PC : 1-6")
p.write_text(s)
