from pathlib import Path
p=Path("game/main.gd")
s=p.read_text()
def replace(old,new):
    global s
    if s.count(old)!=1: raise RuntimeError("Mech control anchor: "+repr(old[:100]))
    s=s.replace(old,new,1)
replace("var mech_warning_label: Label3D","""var mech_warning_label: Label3D
var mech_control_pivots: Array[Node3D] = []
var mech_control_lamps: Array[MeshInstance3D] = []
var mech_control_mats: Array[StandardMaterial3D] = []
var mech_control_labels: Array[Label3D] = []""")
replace('''		var stick := mech_cylinder(mech_cockpit,Vector3(float(side)*0.64,1.28,-0.23),0.028,0.19,frame)
		stick.rotation_degrees.x = -12.0
		rounded_visual(mech_cockpit,Vector3(float(side)*0.64,1.38,-0.25),Vector3(0.075,0.075,0.075),padding)''','''		build_mech_control(float(side),frame,padding,bolt)''')
replace("func refresh_mech_interior() -> void:","""func build_mech_control(side: float, frame: StandardMaterial3D, rubber: StandardMaterial3D, bolt: StandardMaterial3D) -> void:
	var base_pos := Vector3(side*0.64,1.235,-0.23)
	mech_cylinder(mech_cockpit,base_pos,0.085,0.035,frame)
	for j in range(3):
		mech_cylinder(mech_cockpit,base_pos+Vector3(0,0.025+float(j)*0.018,0),0.071-float(j)*0.008,0.021,rubber)
	var pivot := Node3D.new()
	pivot.name = "DriveJoystick" if side<0.0 else "TurnJoystick"
	mech_cockpit.add_child(pivot)
	pivot.position = base_pos+Vector3(0,0.05,0)
	mech_cylinder(pivot,Vector3(0,0.075,0),0.025,0.15,bolt)
	var grip := box(pivot,Vector3(0,0.153,0),Vector3(0.084,0.115,0.072),rubber)
	grip.rotation_degrees.x = -8.0
	for j in range(4):
		box(pivot,Vector3(0,0.115+float(j)*0.019,0.040),Vector3(0.075,0.006,0.008),frame)
	rounded_visual(pivot,Vector3(0,0.213,0),Vector3(0.08,0.045,0.073),frame)
	var button_mat := material(Color("2e7770"),0.08,0.5)
	var button := mech_cylinder(pivot,Vector3(0,0.235,0),0.024,0.012,button_mat)
	mech_control_pivots.append(pivot)
	mech_control_lamps.append(button)
	mech_control_mats.append(button_mat)
	var label := sign3d(mech_cockpit,base_pos+Vector3(0,0.005,0.17),"MARCHE" if side<0.0 else "ROTATION",0.00072)
	label.rotation_degrees.x = -50.0
	mech_control_labels.append(label)

func animate_mech_controls(move_input: Vector2, turn_input: float, delta: float, active: bool) -> void:
	if mech_control_pivots.size()!=2: return
	var axes := move_input.limit_length(1.0) if active else Vector2.ZERO
	if axes.length()<0.18: axes = Vector2.ZERO
	var turn := clampf(turn_input,-1.0,1.0) if active else 0.0
	if absf(turn)<0.3: turn = 0.0
	var blend := 1.0-exp(-maxf(delta,0.0)*15.0)
	var drive_target := Vector3(-axes.y*0.43,0,-axes.x*0.43)
	var turn_target := Vector3(0,0,-turn*0.40)
	mech_control_pivots[0].rotation = mech_control_pivots[0].rotation.lerp(drive_target,blend)
	mech_control_pivots[1].rotation = mech_control_pivots[1].rotation.lerp(turn_target,blend)
	var walking := axes.length()>0.0
	var turning := absf(turn)>0.0
	for i in range(2):
		var lit := walking if i==0 else turning
		var tint := Color("71ffb4") if lit else Color("28544f")
		mech_control_mats[i].albedo_color = tint
		mech_control_mats[i].emission = tint

func refresh_mech_interior() -> void:""")
# Use the actual locomotion input after deadzone, not head motion. No camera shake.
replace("\trig.move_and_slide()\n","\trig.move_and_slide()\n\tvar mech_turn_input := right.get_vector2(&\"primary\").x if xr_mode else 0.0\n\tanimate_mech_controls(move,mech_turn_input,delta,mech_id>=0 and not finished and mech_charge[mech_id]>0.0)\n")
replace("\tif update_mech_media(): return","\tif update_mech_media():\n\t\tanimate_mech_controls(Vector2.ZERO,0.0,delta,false)\n\t\treturn")
replace("\tmech_cockpit.hide()\n\tmech_id = -1","\tmech_cockpit.hide()\n\tanimate_mech_controls(Vector2.ZERO,0.0,1.0,false)\n\tmech_id = -1")
p.write_text(s)
test=Path("game/check_startup.gd")
t=test.read_text()
anchor='\tprint("STARTUP TEST OK: world, player, network, locker and starter inventory")'
assert t.count(anchor)==1
t=t.replace(anchor,'''	var pivots = world.get("mech_control_pivots")
	if pivots.size()!=2:
		push_error("CONTROLS TEST: missing joysticks")
		quit(1)
		return
	world.call("animate_mech_controls",Vector2(0,1),1.0,1.0,true)
	if pivots[0].rotation.x > -0.3 or pivots[1].rotation.z > -0.3:
		push_error("CONTROLS TEST: input animation failed")
		quit(1)
		return
	world.call("animate_mech_controls",Vector2.ZERO,0.0,1.0,false)
	if pivots[0].rotation.length()>0.01 or pivots[1].rotation.length()>0.01:
		push_error("CONTROLS TEST: centering failed")
		quit(1)
		return
	print("CONTROLS TEST OK: walk, turn, automatic centering")
'''+anchor,1)
test.write_text(t)
print("MECH CONTROLS: animated 3D drive and turn joysticks, indicators and input-state test")
