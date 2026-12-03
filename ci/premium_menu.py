from pathlib import Path
p=Path("game/main.gd")
s=p.read_text()
def replace(old,new):
    global s
    if s.count(old)!=1: raise RuntimeError("Premium menu anchor: "+repr(old[:100]))
    s=s.replace(old,new,1)
replace("const ROW_Y := [0.62,0.40,0.18,-0.18,-0.40,-0.62]","""const ROW_Y := [0.54,0.32,0.10,-0.12,-0.34,-0.56]
const MENU_TITLES := ["JOUER SOLO","CREER UN SALON","REJOINDRE EN WI-FI","CONNEXION PAR IP","SOLO AVEC MICRO","REGLER LE RESEAU"]
const MENU_SUBTITLES := ["Histoire et exploration","Heberger une partie privee","Trouver une partie locale","Saisir l'adresse du serveur","ECHO et reconnaissance vocale","Modifier l'adresse du serveur"]
const MENU_DETAIL := ["Explore Nova City.\\nDecouvre Project Genesis.","Invite tes amis.\\nSalon de test LAN.","Recherche sur ton\\nreseau local.","Connexion directe.\\nServeur de confiance.","Discute avec ECHO.\\nMicro local.","Configure ton\\nadresse reseau."]
var menu_tile_mats: Array[StandardMaterial3D] = []
var menu_tile_meshes: Array[MeshInstance3D] = []
var menu_subtitles: Array[Label3D] = []
var menu_markers: Array[MeshInstance3D] = []
var menu_detail_title: Label3D
var menu_detail_text: Label3D
var menu_progress: MeshInstance3D
var menu_hologram: Node3D
var menu_clock := 0.0""")
start=s.index("func make_vr_menu() -> void:")
end=s.index("func update_vr_menu(delta: float) -> void:",start)
s=s[:start]+'''func menu_flat(c: Color) -> StandardMaterial3D:
	var m := material(c)
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	return m

func menu_text(parent: Node3D, at: Vector3, words: String, px: float, font: int, color: Color) -> Label3D:
	var label := sign3d(parent,at,words,px)
	label.font_size = font
	label.outline_size = 0
	label.modulate = color
	label.no_depth_test = false
	return label

func make_vr_menu() -> void:
	menu_panel = Node3D.new()
	menu_panel.name = "GenesisMainMenu"
	add_child(menu_panel)
	menu_panel.global_transform = eye.global_transform.orthonormalized()
	menu_panel.global_position -= eye.global_basis.z * 2.4
	menu_rows.clear()
	menu_subtitles.clear()
	menu_tile_mats.clear()
	menu_tile_meshes.clear()
	menu_markers.clear()
	var bg := menu_flat(Color("09121d"))
	var edge := menu_flat(Color("344454"))
	var aqua := menu_flat(Color("60dddf"))
	var dim := menu_flat(Color("243343"))
	var accent := menu_flat(Color("13788a"))
	box(menu_panel,Vector3(0,0,-0.055),Vector3(1.76,2.0,0.045),edge)
	box(menu_panel,Vector3(0,0,-0.024),Vector3(1.72,1.96,0.020),bg)
	box(menu_panel,Vector3(0,0.975,-0.005),Vector3(1.72,0.012,0.01),aqua)
	box(menu_panel,Vector3(0,0.685,0),Vector3(1.42,0.006,0.01),accent)
	menu_text(menu_panel,Vector3(0,0.86,0.015),"IRON SECTOR VR",0.0023,48,Color("dceef6"))
	menu_text(menu_panel,Vector3(0,0.755,0.015),"PROJECT GENESIS",0.00165,34,Color("6fd9e0"))
	for i in range(MENU_TITLES.size()):
		var y: float = ROW_Y[i]
		var tile_mat := menu_flat(Color("142333"))
		var tile := box(menu_panel,Vector3(0,y,0.001),Vector3(1.24,0.186,0.021),tile_mat)
		menu_tile_mats.append(tile_mat)
		menu_tile_meshes.append(tile)
		var marker := box(menu_panel,Vector3(-0.60,y,0.018),Vector3(0.015,0.14,0.01),aqua)
		menu_markers.append(marker)
		menu_text(menu_panel,Vector3(-0.51,y,0.024),"%02d" % (i+1),0.0012,29,Color("82abb7"))
		var row := menu_text(menu_panel,Vector3(0.06,y,0.025),MENU_TITLES[i],0.00185,38,Color.WHITE)
		menu_rows.append(row)
		var sub := menu_text(menu_panel,Vector3(0,y,0.025),MENU_SUBTITLES[i],0.00120,30,Color("9fb5c8"))
		menu_subtitles.append(sub)
		sub.hide()
	# Compact Genesis emblem; no secondary information panel.
	menu_hologram = Node3D.new()
	menu_panel.add_child(menu_hologram)
	menu_hologram.position = Vector3(-0.69,0.86,0.07)
	var ring := MeshInstance3D.new()
	var mesh := TorusMesh.new()
	mesh.inner_radius = 0.037
	mesh.outer_radius = 0.045
	mesh.rings = 20
	mesh.ring_segments = 8
	ring.mesh = mesh
	ring.material_override = aqua
	ring.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	menu_hologram.add_child(ring)
	ring.rotation.x = PI * 0.5
	menu_detail_title = menu_text(menu_panel,Vector3.ZERO,"",0.00145,36,Color.WHITE)
	menu_detail_title.hide()
	menu_detail_text = menu_text(menu_panel,Vector3.ZERO,"",0.00128,32,Color.WHITE)
	menu_detail_text.hide()
	menu_text(menu_panel,Vector3(0.65,0.75,0.025),"BUILD 0.46  |  TEST",0.00072,25,Color("8da5b5"))
	box(menu_panel,Vector3(0,-0.94,0.03),Vector3(0.76,0.009,0.008),dim)
	menu_progress = box(menu_panel,Vector3(-0.38,-0.94,0.035),Vector3(0.76,0.009,0.008),aqua)
	menu_progress.hide()
	menu_footer = menu_text(menu_panel,Vector3(0,-0.84,0.025),"A / gachette : OK   B / X : naviguer",0.00135,32,Color("a7c7d7"))
	hud.hide()
	gaze_armed = false

''' + s[end:]
replace("if absf(hit.x) < 1.08:","if absf(hit.x)<=0.62:")
start=s.index("\tfor i in range(6):\n\t\tmenu_rows[i].modulate")
end=s.index("\nfunc menu_confirm()",start)
s=s[:start]+'''	menu_clock += delta
	var selected := gaze_row if gaze_row>=0 else menu_choice
	for i in range(MENU_TITLES.size()):
		var active := i==selected
		var pulse := 0.035*sin(menu_clock*3.0) if active else 0.0
		var target := Color(0.10,0.30+pulse,0.38,1.0) if active else Color("142333")
		menu_tile_mats[i].albedo_color = menu_tile_mats[i].albedo_color.lerp(target,minf(delta*9.0,1.0))
		menu_markers[i].visible = active
		menu_rows[i].modulate = Color("e6ffff") if active else Color("d2dde8")
		menu_subtitles[i].modulate = Color("b8edf2") if active else Color("91aabc")
	menu_detail_title.text = MENU_TITLES[selected]
	menu_detail_text.text = MENU_DETAIL[selected]
	menu_hologram.rotate_y(delta*0.25)
	menu_hologram.position.y = 0.86+0.004*sin(menu_clock*1.6)
	var fraction := clampf(gaze_time/2.5,0.0,1.0) if gaze_row>=0 else 0.0
	menu_progress.visible = fraction>0.0
	menu_progress.scale.x = maxf(0.001,fraction)
	menu_progress.position.x = -0.38+0.38*fraction
	menu_footer.text = "A / gachette : OK   B / X : naviguer"
	if gaze_row>=0:
		menu_footer.text = "Selection au regard : %d%%" % int(fraction*100.0)
''' + s[end:]
p.write_text(s)
test=Path("game/check_startup.gd")
if test.exists():
    t=test.read_text()
    anchor='\tprint("STARTUP TEST OK: world, player, network, locker and starter inventory")'
    assert t.count(anchor)==1
    t=t.replace(anchor,'''	world.call("make_vr_menu")
	var tiles = world.get("menu_tile_meshes")
	var labels = world.get("menu_rows")
	if tiles.size()!=6 or labels.size()!=6 or not is_instance_valid(world.get("menu_hologram")):
		push_error("MENU TEST: missing navigation cards or hologram")
		quit(1)
		return
	world.get("menu_panel").hide()
	print("MENU TEST OK: six navigation cards and holographic terminal")
'''+anchor,1)
    test.write_text(t)
print("PREMIUM MENU: six navigation cards, animated hologram, selected mode preview, gaze progress, existing input preserved")
