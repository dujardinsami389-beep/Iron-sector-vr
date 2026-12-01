from pathlib import Path
p=Path("game/main.gd")
s=p.read_text()
def replace(old,new):
    global s
    if s.count(old)!=1: raise RuntimeError("Unexpected source: "+old[:100])
    s=s.replace(old,new,1)
replace("var city_reward := 0","""var city_reward := 0
const COS_NAMES := ["Urban Steel","Desert Sand","Arctic Blue","Crimson Circuit","Emerald Core","Violet Pulse","Titan Carbon","Solar Gold"]
const COS_COLORS := ["697981","c4a572","81c5e8","b94048","2fae88","9565d9","343942","e6bc58"]
const COS_RARITY := ["COMMUN","COMMUN","RARE","RARE","RARE","EPIQUE","EPIQUE","LEGENDAIRE"]
const COS_WEIGHT := [30,30,9,9,9,5,5,3]
const COS_FILE := "user://cosmetics_v1.cfg"
var cos_owned: Array[int] = [0]
var cos_crates := 1
var cos_launch_claimed := false
var cos_weapon := 0
var cos_mech := 0
var cos_shell: StandardMaterial3D
var cos_mech_materials: Array[StandardMaterial3D] = []
var cos_panel: Node3D
var cos_title: Label3D
var cos_details: Label3D
var cos_footer: Label3D
var cos_swatch: StandardMaterial3D
var cos_case_label: Label3D
var cos_open := false
var cos_toggle_held := true
var cos_confirm_held := true
var cos_nav_held := false
var cos_selected := 0
var cos_target := 0
var cos_notice := ""
var cos_location := Vector3(0,0,7.1)""")
replace('\tvar shell := material(Color("363e42"),0.55)','\tvar shell := material(Color("363e42"),0.55)\n\tcos_shell = shell')
replace('\tvar panels := material(Color("759197") if idx==0 else Color("9c9076"),0.46)','\tvar panels := material(Color("759197") if idx==0 else Color("9c9076"),0.46)\n\tcos_mech_materials.append(panels)')
replace("\tbuild_city_contracts()\n","\tbuild_city_contracts()\n\tbuild_cosmetics()\n")
replace("\t\t\t\tcity_contract_score += 1","\t\t\t\tcity_contract_score += 1\n\t\t\t\tcos_crates += 1\n\t\t\t\tcos_save()\n\t\t\t\tcos_notice = \"+1 CAISSE DE MISSION\"")
replace("\tif update_dev_mode(delta): return","\tif update_dev_mode(delta): return\n\tif update_cosmetics(): return")
replace("func make_dev_panel() -> void:","""func cos_save() -> void:
	var cfg := ConfigFile.new()
	cfg.set_value("inventory","owned",cos_owned)
	cfg.set_value("inventory","crates",cos_crates)
	cfg.set_value("inventory","launch_bonus_v1",cos_launch_claimed)
	cfg.set_value("inventory","weapon",cos_weapon)
	cfg.set_value("inventory","mech",cos_mech)
	cfg.save(COS_FILE)

func cos_load() -> void:
	var cfg := ConfigFile.new()
	if cfg.load(COS_FILE) != OK: return
	var saved: Variant = cfg.get_value("inventory","owned",[0])
	cos_owned = [0]
	if saved is Array:
		for id in saved:
			if id is int and id >= 0 and id < COS_NAMES.size() and not cos_owned.has(id):
				cos_owned.append(id)
	cos_crates = clampi(int(cfg.get_value("inventory","crates",1)),0,10000)
	cos_launch_claimed = bool(cfg.get_value("inventory","launch_bonus_v1",false))
	var weapon := int(cfg.get_value("inventory","weapon",0))
	var mech := int(cfg.get_value("inventory","mech",0))
	cos_weapon = weapon if cos_owned.has(weapon) else 0
	cos_mech = mech if cos_owned.has(mech) else 0

func cos_apply() -> void:
	if cos_shell != null:
		cos_shell.albedo_color = Color(COS_COLORS[cos_weapon])
	for panel in cos_mech_materials:
		panel.albedo_color = Color(COS_COLORS[cos_mech])

func cos_unlock() -> void:
	if cos_owned.size() >= COS_NAMES.size():
		cos_notice = "COLLECTION COMPLETE"
		return
	if cos_crates <= 0:
		cos_notice = "TERMINE UN CONTRAT POUR GAGNER UNE CAISSE"
		return
	var total := 0
	for i in range(COS_NAMES.size()):
		if not cos_owned.has(i): total += COS_WEIGHT[i]
	var roll := randi_range(1,total)
	for i in range(COS_NAMES.size()):
		if cos_owned.has(i): continue
		roll -= COS_WEIGHT[i]
		if roll <= 0:
			cos_owned.append(i)
			cos_crates -= 1
			cos_selected = i+1
			cos_notice = "DEBLOQUE : "+COS_NAMES[i]
			cos_save()
			return

func cos_odds(id: int) -> String:
	if cos_owned.has(id): return "DEJA DEBLOQUE"
	var total := 0
	for i in range(COS_NAMES.size()):
		if not cos_owned.has(i): total += COS_WEIGHT[i]
	return "%.1f%% par caisse (objets restants)" % (100.0*float(COS_WEIGHT[id])/float(maxi(total,1)))

func build_cosmetics() -> void:
	cos_load()
	if not cos_launch_claimed:
		cos_crates += 5
		cos_launch_claimed = true
		cos_notice = "BONUS DE LANCEMENT : +5 CAISSES"
		cos_save()
	cos_apply()
	var metal := material(Color("253540"),0.5)
	var trim := material(Color("e6bc58"),0.4)
	var neon := material(Color("60e0d9"),0.1,1.0)
	box(self,cos_location+Vector3(0,0.44,0),Vector3(1.05,0.88,0.65),metal)
	box(self,cos_location+Vector3(0,0.91,0),Vector3(1.12,0.13,0.72),trim)
	for x in [-0.39,0.39]:
		box(self,cos_location+Vector3(x,0.5,-0.34),Vector3(0.10,0.65,0.025),trim)
	box(self,cos_location+Vector3(0,0.52,-0.35),Vector3(0.36,0.19,0.03),neon)
	cos_case_label = sign3d(self,cos_location+Vector3(0,1.55,0),"LOCKER | X : OUVRIR",0.0030)
	cos_case_label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	cos_panel = Node3D.new()
	add_child(cos_panel)
	var bg := material(Color("101d2c"))
	bg.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	box(cos_panel,Vector3(0,0,-0.045),Vector3(2.7,1.9,0.06),bg)
	cos_title = sign3d(cos_panel,Vector3(0,0.73,0.01),"CASIER COSMETIQUE",0.0035)
	cos_title.modulate = Color("7fe8ff")
	cos_details = sign3d(cos_panel,Vector3(0,0.25,0.01),"",0.0024)
	cos_footer = sign3d(cos_panel,Vector3(0,-0.66,0.01),"",0.0019)
	cos_swatch = material(Color("697981"),0.45)
	box(cos_panel,Vector3(0,-0.21,0.03),Vector3(0.72,0.23,0.06),cos_swatch)
	cos_panel.hide()

func update_cosmetics() -> bool:
	if not is_instance_valid(cos_panel): return false
	var toggle := left.is_button_pressed(&"ax_button") if xr_mode else Input.is_physical_key_pressed(KEY_L)
	var confirm := right.is_button_pressed(&"ax_button") if xr_mode else Input.is_physical_key_pressed(KEY_ENTER)
	if lobby or net == null or net.mode != 0 or car_id >= 0 or mech_id >= 0 or finished:
		cos_open = false
		cos_panel.hide()
		cos_toggle_held = toggle
		return false
	cos_case_label.text = "LOCKER | %d CAISSE(S) | X" % cos_crates
	if toggle and not cos_toggle_held:
		if cos_open or mech_distance(rig.global_position,cos_location)<2.5:
			cos_open = not cos_open
			cos_confirm_held = true
			cos_nav_held = true
			if cos_open:
				cos_panel.global_transform = eye.global_transform.orthonormalized()
				cos_panel.global_position -= eye.global_basis.z*2.35
	cos_toggle_held = toggle
	cos_panel.visible = cos_open
	if not cos_open: return false
	var nav := left.get_vector2(&"primary") if xr_mode else Vector2(float(Input.is_physical_key_pressed(KEY_RIGHT))-float(Input.is_physical_key_pressed(KEY_LEFT)),float(Input.is_physical_key_pressed(KEY_UP))-float(Input.is_physical_key_pressed(KEY_DOWN)))
	if nav.length()>0.6:
		if not cos_nav_held:
			if absf(nav.x)>absf(nav.y): cos_target = 1-cos_target
			else: cos_selected = posmod(cos_selected+(-1 if nav.y>0 else 1),COS_NAMES.size()+1)
		cos_nav_held = true
	else: cos_nav_held = false
	if confirm and not cos_confirm_held:
		if cos_selected == 0: cos_unlock()
		else:
			var id := cos_selected-1
			if cos_owned.has(id):
				if cos_target==0: cos_weapon = id
				else: cos_mech = id
				cos_apply()
				cos_save()
				cos_notice = "SKIN EQUIPE"
			else: cos_notice = "OBJET NON DEBLOQUE"
	cos_confirm_held = confirm
	cos_title.text = "CASIER | %d/%d | %d CAISSE(S)" % [cos_owned.size(),COS_NAMES.size(),cos_crates]
	if cos_selected == 0:
		cos_details.text = "CAISSE GRATUITE DE MISSION\\nA : DEBLOQUER UN OBJET SANS DOUBLON\\nAucun achat ni echange"
		cos_swatch.albedo_color = Color("e6bc58")
	else:
		var id := cos_selected-1
		cos_details.text = "%s | %s\\n%s\\nA : EQUIPER %s" % [COS_NAMES[id],COS_RARITY[id],cos_odds(id),"BLASTER" if cos_target==0 else "MECHA"]
		cos_swatch.albedo_color = Color(COS_COLORS[id])
	cos_footer.text = cos_notice+"\\nJoystick haut/bas : objet | gauche/droite : cible\\nX : fermer"
	rig.velocity = Vector3.ZERO
	mech_a_held = true
	car_button_held = true
	return true

func make_dev_panel() -> void:""")
p.write_text(s)
print("COSMETICS: mission-only crates, weighted no-duplicate unlocks, odds, saved inventory, blaster and mech paint, local solo")
