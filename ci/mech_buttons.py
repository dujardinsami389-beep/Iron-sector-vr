from pathlib import Path
p=Path("game/main.gd")
s=p.read_text()
def replace(old,new):
    global s
    if s.count(old)!=1: raise RuntimeError("Cockpit buttons anchor: "+repr(old[:100]))
    s=s.replace(old,new,1)
replace("var mech_control_labels: Array[Label3D] = []","""var mech_control_labels: Array[Label3D] = []
var mech_switches: Array[MeshInstance3D] = []
var mech_switch_mats: Array[StandardMaterial3D] = []
var mech_switch_idle: Array[float] = []
var mech_switch_screen: Node3D
var mech_switch_status: Label3D
var mech_switch_meter: MeshInstance3D
var mech_switch_scan: MeshInstance3D
var mech_headlamp: SpotLight3D
var mech_lights_on := false
var mech_x_held := true
var mech_screen_phase := 0.0""")
replace("\tbuild_mech_interior()\n\tbuild_mech_media()","\tbuild_mech_interior()\n\tbuild_mech_buttons()\n\tbuild_mech_media()")
replace("func refresh_mech_interior() -> void:","""func build_mech_buttons() -> void:
	var frame := material(Color("36434a"),0.45)
	var panel := material(Color("0b171d"),0.08)
	var cyan := material(Color("58d8d0"),0.0,0.8)
	var metal := material(Color("72848b"),0.5)
	mech_switch_screen = Node3D.new()
	mech_switch_screen.name = "SystemsDisplay"
	mech_cockpit.add_child(mech_switch_screen)
	mech_switch_screen.position = Vector3(-0.49,1.48,-0.77)
	mech_switch_screen.rotation.y = 0.22
	box(mech_switch_screen,Vector3.ZERO,Vector3(0.56,0.35,0.048),frame)
	box(mech_switch_screen,Vector3(0,0,0.03),Vector3(0.52,0.31,0.012),panel)
	var heading := sign3d(mech_switch_screen,Vector3(0,0.127,0.043),"SYSTEMES | LIVE",0.001)
	heading.modulate = Color("9ce9e3")
	mech_switch_status = sign3d(mech_switch_screen,Vector3(0,0.065,0.045),"PHARES OFF",0.0011)
	mech_switch_status.font_size = 30
	box(mech_switch_screen,Vector3(0,0.006,0.043),Vector3(0.44,0.025,0.008),metal)
	mech_switch_meter = box(mech_switch_screen,Vector3(-0.21,0.006,0.052),Vector3(0.42,0.018,0.008),cyan)
	mech_switch_meter.scale.x = 0.001
	mech_switch_scan = box(mech_switch_screen,Vector3(0,-0.025,0.052),Vector3(0.015,0.007,0.005),cyan)
	for i in range(3):
		var x := -0.16+float(i)*0.16
		box(mech_switch_screen,Vector3(x,-0.085,0.048),Vector3(0.116,0.075,0.026),metal)
		var m := material(Color("24444a"),0.1,0.5)
		var cap := box(mech_switch_screen,Vector3(x,-0.085,0.073),Vector3(0.103,0.061,0.027),m)
		mech_switches.append(cap)
		mech_switch_mats.append(m)
		mech_switch_idle.append(cap.position.z)
		var label := sign3d(mech_switch_screen,Vector3(x,-0.136,0.055),["X PHARES","Y MEDIA","A ACTION"][i],0.00072)
		label.font_size = 24
	mech_headlamp = SpotLight3D.new()
	mech_cockpit.add_child(mech_headlamp)
	mech_headlamp.position = Vector3(0,1.2,-1.2)
	mech_headlamp.light_color = Color("e1efff")
	mech_headlamp.light_energy = 2.2
	mech_headlamp.spot_range = 22.0
	mech_headlamp.spot_angle = 33.0
	mech_headlamp.shadow_enabled = false
	mech_headlamp.hide()

func animate_mech_buttons(delta: float, x: bool, y: bool, a: bool, active: bool) -> void:
	if mech_switches.size()!=3: return
	var pressed: Array[bool] = [x and active,y and active,a and active]
	for i in range(3):
		var target := mech_switch_idle[i]-(0.018 if pressed[i] else 0.0)
		mech_switches[i].position.z = move_toward(mech_switches[i].position.z,target,delta*0.16)
		var latched := (i==0 and mech_lights_on) or (i==1 and media_open)
		var tint := Color("78ffbb") if pressed[i] or (active and latched) else Color("24444a")
		mech_switch_mats[i].albedo_color = tint
		mech_switch_mats[i].emission = tint

func update_mech_buttons(delta: float) -> void:
	var x := left.is_button_pressed(&"ax_button") if xr_mode else Input.is_physical_key_pressed(KEY_H)
	var y := left.is_button_pressed(&"by_button") if xr_mode else Input.is_physical_key_pressed(KEY_M)
	var a := right.is_button_pressed(&"ax_button") if xr_mode else Input.is_physical_key_pressed(KEY_ENTER)
	var active: bool = mech_id>=0 and not lobby and not finished and net!=null and net.mode==0
	if active and x and not mech_x_held and not media_open and mech_charge[mech_id]>0.0:
		mech_lights_on = not mech_lights_on
	mech_x_held = x
	if not active: mech_lights_on = false
	var powered: bool = active and mech_charge[mech_id]>0.0
	mech_headlamp.visible = powered and mech_lights_on
	animate_mech_buttons(delta,x,y,a,active)
	if not active: return
	var velocity_ratio := clampf(rig.velocity.length()/4.1,0.0,1.0)
	mech_switch_meter.scale.x = maxf(0.001,velocity_ratio)
	mech_switch_meter.position.x = -0.21+0.21*velocity_ratio
	mech_switch_meter.visible = velocity_ratio>0.01
	mech_screen_phase = fmod(mech_screen_phase+delta*0.7,1.0)
	mech_switch_scan.position.x = -0.21+0.42*mech_screen_phase
	mech_switch_status.text = ("PHARES ON" if mech_headlamp.visible else "PHARES OFF")+" | %02d KM/H" % int(rig.velocity.length()*3.6)
	if mech_charge[mech_id]<20.0:
		mech_switch_status.modulate = Color("ff8c56") if sin(mech_screen_phase*TAU)>0.0 else Color("ffdd9b")
	else:
		mech_switch_status.modulate = Color("9ce9e3")

func refresh_mech_interior() -> void:""")
replace("\tif update_mech_media():\n","\tupdate_mech_buttons(delta)\n\tif update_mech_media():\n")
replace("\tmech_cockpit.hide()\n\tanimate_mech_controls","\tmech_cockpit.hide()\n\tmech_lights_on = false\n\tmech_headlamp.hide()\n\tanimate_mech_controls")
p.write_text(s)
test=Path("game/check_startup.gd")
t=test.read_text()
anchor='\tprint("STARTUP TEST OK: world, player, network, locker and starter inventory")'
assert t.count(anchor)==1
t=t.replace(anchor,'''	var switches = world.get("mech_switches")
	var idle_positions = world.get("mech_switch_idle")
	if switches.size()!=3 or not is_instance_valid(world.get("mech_headlamp")):
		push_error("BUTTON TEST: missing controls")
		quit(1)
		return
	world.call("animate_mech_buttons",1.0,true,false,false,true)
	if switches[0].position.z>=idle_positions[0]-0.01:
		push_error("BUTTON TEST: press animation failed")
		quit(1)
		return
	world.call("animate_mech_buttons",1.0,false,false,false,false)
	if absf(switches[0].position.z-idle_positions[0])>0.001:
		push_error("BUTTON TEST: release animation failed")
		quit(1)
		return
	print("BUTTON TEST OK: cockpit buttons press and release; systems screen and headlamp exist")
'''+anchor,1)
test.write_text(t)
print("MECH BUTTONS: animated physical caps, live system screen, functional headlights and media/action indicators")
