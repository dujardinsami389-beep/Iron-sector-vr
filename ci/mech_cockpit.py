from pathlib import Path
p=Path("game/main.gd")
s=p.read_text()
def replace(old,new):
    global s
    if s.count(old)!=1: raise RuntimeError("Unexpected cockpit source: "+repr(old[:100]))
    s=s.replace(old,new,1)
# Remove obsolete dashboard blocks so the new screen is not occluded.
replace('\tbox(mech_cockpit,Vector3(0,0.92,-0.72),Vector3(1.10,0.19,0.48),black)\n','')
replace('\tbox(mech_cockpit,Vector3(0,1.02,-0.92),Vector3(0.95,0.31,0.055),screen_mat)\n','')
replace("var mech_status_label: Label3D","""var mech_status_label: Label3D
var mech_percent_label: Label3D
var mech_charge_fill: MeshInstance3D
var mech_charge_mat: StandardMaterial3D
var mech_cockpit_type: Label3D
var mech_range_label: Label3D
var mech_warning_label: Label3D""")
replace("\tmech_cockpit.hide()\n\nfunc mech_distance","""	build_mech_interior()
	mech_cockpit.hide()

func build_mech_interior() -> void:
	var frame := material(Color("343f45"),0.54)
	frame.roughness = 0.62
	var padding := material(Color("151d21"),0.03)
	padding.roughness = 0.96
	var panel := material(Color("14232b"),0.22)
	panel.roughness = 0.72
	var bolt := material(Color("849399"),0.50)
	var stripe := material(Color("cc9c4b"),0.10)
	var accent := material(Color("62d9c8"),0.0,0.8)
	# Vehicle-fixed 3D cabin; the XR head remains independent, with clear forward view.
	for side in [-1,1]:
		var x := float(side)*0.82
		box(mech_cockpit,Vector3(x,0.92,0.16),Vector3(0.20,0.46,1.64),frame)
		box(mech_cockpit,Vector3(x,1.20,0.25),Vector3(0.23,0.10,1.25),padding)
		var post := box(mech_cockpit,Vector3(x,1.72,-0.83),Vector3(0.085,1.22,0.13),frame)
		post.rotation_degrees.x = -12.0
		box(mech_cockpit,Vector3(x,2.29,0.13),Vector3(0.12,0.14,1.72),frame)
		box(mech_cockpit,Vector3(x,1.73,0.81),Vector3(0.12,1.22,0.14),frame)
		box(mech_cockpit,Vector3(x,1.26,-0.15),Vector3(0.11,0.04,0.65),accent)
		for j in range(4):
			mech_cylinder(mech_cockpit,Vector3(x,1.267,0.38-float(j)*0.17),0.025,0.025,bolt)
		var console := box(mech_cockpit,Vector3(float(side)*0.59,1.10,-0.39),Vector3(0.28,0.18,0.43),panel)
		console.rotation_degrees.z = float(side)*-12.0
		var stick := mech_cylinder(mech_cockpit,Vector3(float(side)*0.64,1.28,-0.23),0.028,0.19,frame)
		stick.rotation_degrees.x = -12.0
		rounded_visual(mech_cockpit,Vector3(float(side)*0.64,1.38,-0.25),Vector3(0.075,0.075,0.075),padding)
		for j in range(3):
			box(mech_cockpit,Vector3(float(side)*0.55,1.21,-0.43+float(j)*0.08),Vector3(0.045,0.024,0.045),accent if j==0 else stripe)
	box(mech_cockpit,Vector3(0,2.31,-0.72),Vector3(1.75,0.12,0.21),frame)
	box(mech_cockpit,Vector3(0,2.31,0.74),Vector3(1.75,0.12,0.22),frame)
	box(mech_cockpit,Vector3(0,0.40,0.12),Vector3(1.75,0.12,1.68),frame)
	box(mech_cockpit,Vector3(0,0.47,0.14),Vector3(1.48,0.03,1.42),padding)
	# Larger dashboard, separate numeric percentage and continuous battery bar.
	box(mech_cockpit,Vector3(0,0.84,-1.02),Vector3(1.22,0.57,0.13),frame)
	box(mech_cockpit,Vector3(0,0.84,-0.94),Vector3(1.12,0.49,0.028),panel)
	mech_display.hide()
	mech_speed_label.position = Vector3(-0.31,0.69,-0.917)
	mech_speed_label.pixel_size = 0.0016
	mech_status_label.position = Vector3(0.30,0.69,-0.917)
	mech_status_label.pixel_size = 0.0016
	for segment in mech_energy_bars: segment.hide()
	mech_cockpit_type = sign3d(mech_cockpit,Vector3(0,1.04,-0.917),"SCOUT X1 | ENERGIE",0.0015)
	mech_percent_label = sign3d(mech_cockpit,Vector3(0,0.93,-0.917),"100 %",0.0030)
	mech_percent_label.font_size = 72
	mech_percent_label.modulate = Color("7dffb7")
	box(mech_cockpit,Vector3(0,0.81,-0.915),Vector3(0.91,0.045,0.02),padding)
	mech_charge_mat = material(Color("7dffb7"),0.0,0.7)
	mech_charge_fill = box(mech_cockpit,Vector3(0,0.81,-0.90),Vector3(0.89,0.031,0.014),mech_charge_mat)
	mech_range_label = sign3d(mech_cockpit,Vector3(0,0.58,-0.917),"AUTONOMIE EN MOUVEMENT",0.0012)
	mech_warning_label = sign3d(mech_cockpit,Vector3(0,1.16,-0.94),"A : DESCENDRE",0.0015)
	mech_warning_label.modulate = Color("ffd481")

func refresh_mech_interior() -> void:
	if mech_id < 0: return
	var energy: float = clampf(mech_charge[mech_id],0.0,100.0)
	var ratio := energy/100.0
	var charging := mech_at_station(rig.global_position) and rig.velocity.length()<0.15
	var tint := Color("7dffb7") if energy>=20.0 else (Color("ffc65d") if energy>5.0 else Color("ff6262"))
	mech_percent_label.text = "%d %%" % int(ceil(energy))
	mech_percent_label.modulate = tint
	mech_charge_mat.albedo_color = tint
	mech_charge_mat.emission = tint
	mech_charge_fill.scale.x = maxf(0.001,ratio)
	mech_charge_fill.position.x = -0.445+0.445*ratio
	mech_charge_fill.visible = energy>0.0
	mech_cockpit_type.text = mech_types[mech_id]+" | ENERGIE"
	mech_status_label.text = "RECHARGE" if charging else ("PANNE" if energy<=0.0 else ("FAIBLE" if energy<20.0 else "PRET"))
	mech_status_label.modulate = tint
	var drain := 1.4 if mech_id==0 else 0.85
	mech_range_label.text = "AUTONOMIE EN MOUVEMENT : %ds" % int(energy/drain)
	mech_warning_label.text = "BATTERIE VIDE | A : DESCENDRE" if energy<=0.0 else ("BATTERIE FAIBLE | A : DESCENDRE" if energy<20.0 and not charging else "A : DESCENDRE")

func mech_distance""")
replace('\t\t\tmech_energy_bars[n].visible = mech_charge[mech_id] > float(n)*10.0','\t\t\tmech_energy_bars[n].visible = false\n\t\trefresh_mech_interior()')
p.write_text(s)
# Extend the existing headless smoke test to exercise the cockpit state at three charge levels.
test=Path("game/check_startup.gd")
t=test.read_text()
anchor='\tprint("STARTUP TEST OK: world, player, network, locker and starter inventory")'
assert t.count(anchor)==1
t=t.replace(anchor,'''	var cockpit = world.get("mech_cockpit")
	var percent = world.get("mech_percent_label")
	var meter = world.get("mech_charge_fill")
	if not is_instance_valid(cockpit) or not is_instance_valid(percent) or not is_instance_valid(meter):
		push_error("COCKPIT TEST: missing interior")
		quit(1)
		return
	var charge = world.get("mech_charge")
	world.set("mech_id",0)
	for value in [100.0,37.0,0.0]:
		charge[0] = value
		world.call("refresh_mech_interior")
		if percent.text != "%d %%" % int(value) or meter.visible != (value>0.0):
			push_error("COCKPIT TEST: display mismatch")
			quit(1)
			return
	charge[0] = 100.0
	world.set("mech_id",-1)
	print("COCKPIT TEST OK: 100%, 37%, 0% battery display")
'''+anchor,1)
test.write_text(t)
print("MECH COCKPIT: vehicle-fixed interior, physical controls, continuous battery meter and live status for both mechs")
