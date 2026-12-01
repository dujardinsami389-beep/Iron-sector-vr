from pathlib import Path
p=Path("game/main.gd")
s=p.read_text()
def replace(old,new):
    global s
    if s.count(old)!=1: raise RuntimeError("Armory anchor: "+repr(old[:100]))
    s=s.replace(old,new,1)
replace("var hub_choice := 1","""const ARMORY_POS := Vector3(30,0,-210)
const ARMORY_SKINS := [1,2,3,4,5,6,7,8]
const ARMORY_PRICES := [250,300,450,450,500,600,900,1200]
var armory_panel: Node3D
var armory_sign: Label3D
var armory_title: Label3D
var armory_detail: Label3D
var armory_footer: Label3D
var armory_preview: Node3D
var armory_color: StandardMaterial3D
var armory_open := false
var armory_selected := 0
var armory_toggle_held := true
var armory_confirm_held := true
var armory_nav_held := true
var armory_notice := "Choisis une finition"
var hub_choice := 1""")
replace("\tregional_load()\n","\tregional_load()\n\tbuild_armory_shop()\n")
replace("func story_refresh() -> void:","""func armory_model(parent: Node3D, at: Vector3, finish: Material, trim: Material, glow: Material, style: int) -> Node3D:
	# Decorative fictional energy blaster geometry; not a real-world firearm model.
	var model := Node3D.new()
	parent.add_child(model)
	model.position = at
	var length := 0.60+float(style)*0.14
	armor_plate(model,Vector3.ZERO,Vector3(0.17,0.19,length),finish)
	armor_plate(model,Vector3(0,-0.13,0.13),Vector3(0.13,0.18,0.16),trim,Vector3(-12,0,0))
	armor_plate(model,Vector3(0,0.04,-length*0.52),Vector3(0.21,0.16,0.17),trim)
	for side in [-1,1]:
		box(model,Vector3(float(side)*0.09,0.025,0),Vector3(0.013,0.045,length*0.67),glow)
	return model

func build_armory_shop() -> void:
	var shop := Node3D.new()
	shop.name = "GenesisArmory"
	add_child(shop)
	shop.position = ARMORY_POS
	var wall := material(Color("253340"),0.35)
	var steel_shop := material(Color("758898"),0.48)
	var dark_shop := material(Color("111c27"),0.20)
	var glow_shop := material(Color("63e8ff"),0.0,1.0)
	var glass_shop := glass_mech_material()
	var gold_shop := material(Color("e6bc58"),0.46)
	# Fully open entrance, collidable shell, floor, counters and side displays.
	solid(ARMORY_POS+Vector3(-14,-0.09,4),Vector3(32,0.18,7),region_road_material)
	region_box(shop,Vector3(0,-0.08,0),Vector3(12,0.16,10),steel_shop,true)
	region_box(shop,Vector3(0,2.4,-5),Vector3(12,4.8,0.3),wall,true)
	for side in [-1,1]:
		region_box(shop,Vector3(float(side)*6,2.4,0),Vector3(0.3,4.8,10),wall,true)
		region_box(shop,Vector3(float(side)*4.5,2.4,4.9),Vector3(2.8,4.8,0.3),steel_shop,true)
		region_box(shop,Vector3(float(side)*3.6,1.45,5.08),Vector3(1.2,1.8,0.04),glass_shop)
		region_box(shop,Vector3(float(side)*5.5,2.0,5.1),Vector3(0.08,3.8,0.1),glow_shop)
	region_box(shop,Vector3(0,4.8,0),Vector3(12.4,0.35,10.4),dark_shop,true)
	region_box(shop,Vector3(0,4.55,5.14),Vector3(12,0.08,0.10),glow_shop)
	var title := sign3d(shop,Vector3(0,4.1,5.20),"GENESIS ARMORY",0.010)
	title.modulate = Color("86efff")
	var subtitle := sign3d(shop,Vector3(0,3.5,5.20),"EQUIPEMENTS | SKINS | GENESIS PAY",0.0040)
	subtitle.modulate = Color("dce6ee")
	region_box(shop,Vector3(0,0.58,-2.5),Vector3(4.4,1.16,1.05),dark_shop,true)
	region_box(shop,Vector3(0,1.19,-2.5),Vector3(4.55,0.10,1.18),steel_shop)
	region_box(shop,Vector3(0,0.75,-1.96),Vector3(3.5,0.05,0.035),glow_shop)
	for i in range(3):
		var x := -3.8+float(i)*3.8
		region_box(shop,Vector3(x,0.65,-4.10),Vector3(2.65,1.3,1.0),dark_shop,true)
		region_box(shop,Vector3(x,1.65,-4.08),Vector3(2.65,0.045,1.0),glass_shop)
		for j in [-1,1]:
			region_box(shop,Vector3(x+float(j)*1.28,1.49,-4.08),Vector3(0.045,0.38,1.0),glass_shop)
		var model := armory_model(shop,Vector3(x,1.45,-4.08),[steel_shop,dark_shop,gold_shop][i],wall,glow_shop,i)
		model.rotation_degrees.y = 90
		var label := sign3d(shop,Vector3(x,1.85,-3.55),["PULSE","NOVA","TITAN"][i]+" | VITRINE",0.0025)
		label.modulate = Color("b7d6e5")
	armory_sign = sign3d(shop,Vector3(0,2.1,-1.75),"X : OUVRIR LE CATALOGUE",0.0038)
	armory_sign.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	armory_panel = Node3D.new()
	armory_panel.name = "ArmoryCatalog"
	add_child(armory_panel)
	box(armory_panel,Vector3(0,0,-0.02),Vector3(1.84,1.42,0.04),dark_shop)
	box(armory_panel,Vector3(0,0.70,0.01),Vector3(1.84,0.012,0.012),glow_shop)
	armory_title = sign3d(armory_panel,Vector3(0,0.52,0.018),"GENESIS ARMORY",0.0032)
	armory_title.modulate = Color("86efff")
	armory_detail = sign3d(armory_panel,Vector3(0,-0.26,0.018),"",0.0026)
	armory_footer = sign3d(armory_panel,Vector3(0,-0.53,0.018),"",0.0020)
	armory_color = material(Color("697981"),0.40)
	armory_preview = armory_model(armory_panel,Vector3(0,0.15,0.22),armory_color,wall,glow_shop,1)
	armory_preview.rotation_degrees.y = 90
	armory_panel.hide()

func armory_buy() -> void:
	var id: int = ARMORY_SKINS[armory_selected]
	if not cos_owned.has(id):
		var price: int = ARMORY_PRICES[armory_selected]
		if not pay_transaction(-price,"SKIN "+str(COS_NAMES[id])):
			armory_notice = "CARTE BLOQUEE OU SOLDE INSUFFISANT"
			return
		cos_owned.append(id)
		armory_notice = "ACHAT VALIDE"
	else:
		armory_notice = "SKIN EQUIPE"
	cos_weapon = id
	cos_apply()
	cos_save()

func armory_tick(delta: float) -> bool:
	if not is_instance_valid(armory_panel): return false
	var toggle: bool = left.is_button_pressed(&"ax_button") if xr_mode else Input.is_physical_key_pressed(KEY_L)
	var confirm: bool = right.is_button_pressed(&"ax_button") if xr_mode else Input.is_physical_key_pressed(KEY_ENTER)
	var near := rig.global_position.distance_to(ARMORY_POS+Vector3(0,0,-0.2))<5.0
	var allowed: bool = net!=null and net.mode==0 and not lobby and not finished and not flight_active and car_id<0 and mech_id<0 and not phone_open and not cos_open
	if not allowed or not near:
		armory_open = false
		armory_panel.hide()
		armory_toggle_held = toggle
		armory_confirm_held = confirm
		return false
	if toggle and not armory_toggle_held:
		armory_open = not armory_open
		armory_confirm_held = true
		armory_nav_held = true
		if armory_open:
			armory_panel.global_transform = eye.global_transform.orthonormalized()
			armory_panel.global_position -= eye.global_basis.z*1.8
			if ally!=null: ally.menu = false
	armory_toggle_held = toggle
	armory_panel.visible = armory_open
	if not armory_open:
		armory_confirm_held = confirm
		return false
	var nav := left.get_vector2(&"primary") if xr_mode else Vector2(float(Input.is_physical_key_pressed(KEY_RIGHT))-float(Input.is_physical_key_pressed(KEY_LEFT)),float(Input.is_physical_key_pressed(KEY_UP))-float(Input.is_physical_key_pressed(KEY_DOWN)))
	if nav.length()>0.6:
		if not armory_nav_held:
			var step := int(signf(nav.x)) if absf(nav.x)>absf(nav.y) else -int(signf(nav.y))
			armory_selected = posmod(armory_selected+step,ARMORY_SKINS.size())
		armory_nav_held = true
	elif nav.length()<0.25: armory_nav_held = false
	if confirm and not armory_confirm_held: armory_buy()
	armory_confirm_held = confirm
	var id: int = ARMORY_SKINS[armory_selected]
	var owned := cos_owned.has(id)
	armory_color.albedo_color = Color(COS_COLORS[id])
	armory_preview.rotate_y(delta*0.35)
	armory_title.text = "ARMORY | %d CR" % pay_balance
	armory_detail.text = str(COS_NAMES[id])+"\\n"+("POSSEDE | A : EQUIPER" if owned else "%d CR | A : ACHETER" % ARMORY_PRICES[armory_selected])
	armory_footer.text = armory_notice+"\\nSTICK : CHOISIR | X : FERMER"
	rig.velocity = Vector3.ZERO
	mech_a_held = true
	car_button_held = true
	return true

func story_refresh() -> void:""")
replace("\tif phone_update(delta): return","\tif phone_update(delta): return\n\tif armory_tick(delta): return")
# Make the existing companion menu ignore the shop confirm button.
p.write_text(s)
ally=Path("game/ally.gd")
b=ally.read_text()
if "\tif game.phone_open:" in b:
    b=b.replace("\tif game.phone_open:","\tif game.phone_open or game.armory_open:",1)
    ally.write_text(b)
test=Path("game/check_startup.gd")
t=test.read_text()
anchor='\tprint("STARTUP TEST OK: world, player, network, locker and starter inventory")'
assert t.count(anchor)==1
t=t.replace(anchor,'''	var shop = world.get_node_or_null("GenesisArmory")
	if not is_instance_valid(shop) or not is_instance_valid(world.get("armory_panel")):
		push_error("ARMORY TEST: missing shop")
		quit(1)
		return
	print("ARMORY TEST OK: walkable shop, display models and catalog")
'''+anchor,1)
test.write_text(t)
print("ARMORY: walkable Nova City shop, three decorative blaster displays, eight fixed-price cosmetic purchases and existing equipped-skin integration")
