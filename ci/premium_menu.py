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
	box(menu_panel,Vector3(0,0,-0.055),Vector3(2.46,2.0,0.045),edge)
	box(menu_panel,Vector3(0,0,-0.024),Vector3(2.42,1.96,0.020),bg)
	box(menu_panel,Vector3(0,0.975,-0.005),Vector3(2.42,0.012,0.01),aqua)
	box(menu_panel,Vector3(-0.74,0.73,0),Vector3(0.82,0.008,0.01),accent)
	menu_text(menu_panel,Vector3(0,0.86,0.015),"IRON SECTOR // VR",0.0026,52,Color("dceef6"))
	menu_text(menu_panel,Vector3(0,0.755,0.015),"PROJECT GENESIS   |   MENU PRINCIPAL",0.00165,34,Color("6fd9e0"))
	for i in range(MENU_TITLES.size()):
		var y: float = ROW_Y[i]
		var tile_mat := menu_flat(Color("142333"))
		var tile := box(menu_panel,Vector3(-0.52,y,0.001),Vector3(1.24,0.186,0.021),tile_mat)
		menu_tile_mats.append(tile_mat)
		menu_tile_meshes.append(tile)
		var marker := box(menu_panel,Vector3(-1.11,y,0.018),Vector3(0.015,0.14,0.01),aqua)
		menu_markers.append(marker)
		menu_text(menu_panel,Vector3(-1.03,y+0.009,0.024),"%02d" % (i+1),0.0012,29,Color("82abb7"))
		var row := menu_text(menu_panel,Vector3(-0.43,y+0.032,0.025),MENU_TITLES[i],0.00155,36,Color.WHITE)
		menu_rows.append(row)
		var sub := menu_text(menu_panel,Vector3(-0.43,y-0.037,0.025),MENU_SUBTITLES[i],0.00120,30,Color("9fb5c8"))
		menu_subtitles.append(sub)
	box(menu_panel,Vector3(0.66,-0.01,0),Vector3(1.0,1.26,0.026),dim)
	box(menu_panel,Vector3(0.66,-0.01,0.015),Vector3(0.974,1.234,0.008),bg)
	menu_text(menu_panel,Vector3(0.66,0.555,0.031),"GENESIS // TERMINAL",0.00125,32,Color("68dbe2"))
	menu_hologram = Node3D.new()
	menu_panel.add_child(menu_hologram)
	menu_hologram.position = Vector3(0.66,0.255,0.12)
	var sphere := MeshInstance3D.new()
	var globe := SphereMesh.new()
	globe.radius = 0.15
	globe.height = 0.30
	globe.radial_segments = 24
	globe.rings = 12
	sphere.mesh = globe
	sphere.material_override = menu_flat(Color("16435a"))
	sphere.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	menu_hologram.add_child(sphere)
	for i in range(3):
		var ring := MeshInstance3D.new()
		var mesh := TorusMesh.new()
		mesh.inner_radius = 0.196
		mesh.outer_radius = 0.201
		mesh.rings = 24
		mesh.ring_segments = 8
		ring.mesh = mesh
		ring.material_override = aqua
		ring.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		menu_hologram.add_child(ring)
		ring.rotation = Vector3(0.45+float(i)*0.7,float(i)*0.85,0.35+float(i)*0.45)
	menu_detail_title = menu_text(menu_panel,Vector3(0.66,-0.095,0.035),"JOUER SOLO",0.00145,36,Color.WHITE)
	menu_detail_text = menu_text(menu_panel,Vector3(0.66,-0.235,0.035),"",0.00128,32,Color("b8cedc"))
	menu_text(menu_panel,Vector3(0.66,-0.48,0.035),"BUILD 0.46  |  TEST",0.00118,30,Color("8da5b5"))
	box(menu_panel,Vector3(0.66,-0.56,0.03),Vector3(0.76,0.012,0.008),dim)
	menu_progress = box(menu_panel,Vector3(0.28,-0.56,0.035),Vector3(0.76,0.012,0.008),aqua)
	menu_progress.hide()
	menu_footer = menu_text(menu_panel,Vector3(0,-0.82,0.025),"A / gachette : valider | B : suivant | X : precedent",0.0015,32,Color("a7c7d7"))
	hud.hide()
	gaze_armed = false

''' + s[end:]
replace("if absf(hit.x) < 1.08:","if hit.x>=-1.14 and hit.x<=0.10:")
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
	menu_hologram.position.y = 0.255+0.012*sin(menu_clock*1.6)
	var fraction := clampf(gaze_time/2.5,0.0,1.0) if gaze_row>=0 else 0.0
	menu_progress.visible = fraction>0.0
	menu_progress.scale.x = maxf(0.001,fraction)
	menu_progress.position.x = 0.28+0.38*fraction
	menu_footer.text = "A / gachette : valider | B : suivant | X : precedent"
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
