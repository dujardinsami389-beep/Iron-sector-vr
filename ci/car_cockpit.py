from pathlib import Path
p=Path("game/main.gd")
s=p.read_text()
def replace(old,new):
    global s
    if s.count(old)!=1: raise RuntimeError("Unexpected car cockpit source: "+repr(old[:100]))
    s=s.replace(old,new,1)
replace("var car_label: Label3D","""var car_label: Label3D
var car_energy: Array[float] = []
var car_charge_points: Array[Vector3] = [Vector3(-4,0,-77),Vector3(4,0,-77),Vector3(0,0,-109)]
var car_percent: Label3D
var car_status: Label3D
var car_model_label: Label3D
var car_mode_label: Label3D
var car_energy_bar: MeshInstance3D
var car_energy_mat: StandardMaterial3D
var car_trim_mat: StandardMaterial3D
var car_wheel: Node3D
var car_steering := 0.0
var car_recharging := false""")
replace("\tcar_names.append(name_text)","\tcar_names.append(name_text)\n\tcar_energy.append(100.0)")
replace('\tbox(car_dash,Vector3(0,0.88,-0.52),Vector3(1.02,0.22,0.38),metal)\n\tcar_label = sign3d(car_dash,Vector3(0,1.04,-0.56),"0 km/h",0.0025)\n\tcar_label.modulate = Color("7fe8ff")','\tbuild_car_interior()\n\tbuild_car_charge_points()')
replace("func leave_city_car() -> void:","""func build_car_charge_points() -> void:
	var pad := material(Color("24343b"),0.25)
	var glow := material(Color("65e9ce"),0.0,0.9)
	for pos in car_charge_points:
		box(self,pos+Vector3(0,0.065,0),Vector3(3.1,0.025,5.1),pad)
		for x in [-1.4,1.4]:
			box(self,pos+Vector3(x,0.09,0),Vector3(0.08,0.035,4.7),glow)
		var tag := sign3d(self,pos+Vector3(0,2.4,2.6),"RECHARGE AUTO",0.0025)
		tag.billboard = BaseMaterial3D.BILLBOARD_ENABLED

func car_at_charge_point(pos: Vector3) -> bool:
	for point in car_charge_points:
		if mech_distance(pos,point)<2.1: return true
	return false

func build_car_interior() -> void:
	var leather := material(Color("202326"),0.03)
	leather.roughness = 0.95
	var frame := material(Color("353c43"),0.36)
	frame.roughness = 0.54
	var panel := material(Color("101d24"),0.12)
	car_trim_mat = material(Color("bdc5cc"),0.42)
	car_trim_mat.roughness = 0.38
	var chrome := material(Color("86949a"),0.5)
	var glass_dark := material(Color("29343a"),0.24)
	# Cabin geometry is fixed to the vehicle, not to the moving XR camera.
	box(car_dash,Vector3(0,0.45,0.02),Vector3(1.62,0.1,2.15),leather)
	for side in [-1,1]:
		var x := float(side)*0.82
		box(car_dash,Vector3(x,0.77,0.02),Vector3(0.13,0.48,1.95),frame)
		box(car_dash,Vector3(x,1.02,0.1),Vector3(0.14,0.07,1.45),leather)
		box(car_dash,Vector3(x,1.075,0.1),Vector3(0.06,0.025,1.34),car_trim_mat)
		var post := box(car_dash,Vector3(x,1.43,-0.82),Vector3(0.085,0.93,0.095),frame)
		post.rotation_degrees.x = -28.0
		box(car_dash,Vector3(x,1.87,0.18),Vector3(0.1,0.11,1.45),frame)
		box(car_dash,Vector3(x,1.45,0.85),Vector3(0.12,0.82,0.15),frame)
		box(car_dash,Vector3(x,0.85,-0.30),Vector3(0.09,0.035,0.22),chrome)
	# Roof, rear panel and empty passenger seat, no opaque geometry across the windshield.
	box(car_dash,Vector3(0,1.90,0.35),Vector3(1.66,0.10,1.13),leather)
	box(car_dash,Vector3(0,1.87,-0.56),Vector3(1.72,0.10,0.14),frame)
	box(car_dash,Vector3(0,1.0,1.02),Vector3(1.57,0.95,0.12),leather)
	box(car_dash,Vector3(0.46,0.60,0.16),Vector3(0.43,0.18,0.55),leather)
	var seat := box(car_dash,Vector3(0.46,0.95,0.47),Vector3(0.43,0.65,0.16),leather)
	seat.rotation_degrees.x = -12.0
	box(car_dash,Vector3(0.46,1.32,0.52),Vector3(0.24,0.20,0.13),leather)
	box(car_dash,Vector3(0,0.83,-0.91),Vector3(1.60,0.25,0.31),frame)
	box(car_dash,Vector3(0,0.96,-0.89),Vector3(1.44,0.025,0.19),car_trim_mat)
	box(car_dash,Vector3(0.38,0.69,-0.24),Vector3(0.24,0.19,0.69),frame)
	for i in range(3):
		box(car_dash,Vector3(0.38,0.80,-0.42+float(i)*0.11),Vector3(0.08,0.025,0.045),chrome)
	# Stylized rearview mirror housing (no costly extra stereo camera).
	box(car_dash,Vector3(0,1.74,-0.66),Vector3(0.28,0.12,0.06),frame)
	box(car_dash,Vector3(0,1.74,-0.625),Vector3(0.25,0.09,0.012),glass_dark)
	car_wheel = Node3D.new()
	car_dash.add_child(car_wheel)
	car_wheel.position = Vector3(-0.15,0.93,-0.47)
	car_wheel.rotation_degrees.x = -12.0
	var rim := TorusMesh.new()
	rim.inner_radius = 0.135
	rim.outer_radius = 0.165
	rim.rings = 24
	rim.ring_segments = 8
	var rim_visual := MeshInstance3D.new()
	rim_visual.mesh = rim
	rim_visual.material_override = leather
	car_wheel.add_child(rim_visual)
	rim_visual.rotation_degrees.x = 90.0
	box(car_wheel,Vector3.ZERO,Vector3(0.16,0.09,0.045),frame)
	for x in [-0.105,0.105]:
		box(car_wheel,Vector3(x,0,0),Vector3(0.12,0.033,0.025),chrome)
	box(car_wheel,Vector3(0,-0.095,0),Vector3(0.04,0.105,0.025),chrome)
	# Digital instrument cluster; placed to the right of the wheel to avoid occlusion.
	box(car_dash,Vector3(0.37,1.08,-1.03),Vector3(0.70,0.40,0.08),frame)
	box(car_dash,Vector3(0.37,1.08,-0.98),Vector3(0.64,0.34,0.018),panel)
	car_model_label = sign3d(car_dash,Vector3(0.37,1.215,-0.96),"AUTO | ENERGIE",0.0010)
	car_percent = sign3d(car_dash,Vector3(0.37,1.13,-0.96),"100 %",0.0024)
	car_percent.font_size = 60
	car_label = sign3d(car_dash,Vector3(0.19,0.985,-0.96),"0 km/h",0.0013)
	car_mode_label = sign3d(car_dash,Vector3(0.53,0.985,-0.96),"P",0.0015)
	car_status = sign3d(car_dash,Vector3(0.37,0.945,-0.96),"PRET | A : SORTIR",0.0010)
	box(car_dash,Vector3(0.37,1.045,-0.957),Vector3(0.51,0.034,0.012),leather)
	car_energy_mat = material(Color("7dffb7"),0.0,0.7)
	car_energy_bar = box(car_dash,Vector3(0.37,1.045,-0.945),Vector3(0.49,0.023,0.012),car_energy_mat)

func refresh_car_interior() -> void:
	if car_id<0 or car_id>=car_energy.size(): return
	var energy: float = clampf(car_energy[car_id],0.0,100.0)
	var ratio := energy/100.0
	var tint := Color("7dffb7") if energy>=20.0 else (Color("ffc65d") if energy>5.0 else Color("ff6262"))
	car_percent.text = "%d %%" % int(ceil(energy))
	car_percent.modulate = tint
	car_energy_mat.albedo_color = tint
	car_energy_mat.emission = tint
	car_energy_bar.scale.x = maxf(0.001,ratio)
	car_energy_bar.position.x = 0.37-0.245+0.245*ratio
	car_energy_bar.visible = energy>0.0
	car_label.text = "%d KM/H" % int(round(rig.velocity.length()*3.6))
	car_mode_label.text = "P" if absf(car_speed)<0.15 else ("R" if car_speed<0.0 else "D")
	car_status.text = ("RECHARGE" if car_recharging else ("BATTERIE VIDE" if energy<=0.0 else ("BATTERIE FAIBLE" if energy<20.0 else "PRET")))+" | A : SORTIR"
	car_status.modulate = tint
	var sport := car_names[car_id].contains("Lamborghini")
	car_model_label.text = "HURACAN | ENERGIE" if sport else "911 | ENERGIE"
	car_trim_mat.albedo_color = Color("ba7950") if sport else Color("b7c3ca")
	car_wheel.rotation.z = -car_steering*0.85

func car_energy_tick(delta: float) -> void:
	car_recharging = false
	for i in range(car_energy.size()):
		var pos := rig.global_position if i==car_id else city_cars[i].global_position
		var stopped := i!=car_id or absf(car_speed)<0.15
		if car_at_charge_point(pos) and stopped:
			car_energy[i] = minf(100.0,car_energy[i]+10.0*delta)
			if i==car_id: car_recharging = true
		elif i==car_id:
			car_energy[i] = maxf(0.0,car_energy[i]-absf(car_speed)*0.14*delta)

func leave_city_car() -> void:""")
replace('\tcar_speed = 0.0\n\nfunc update_city_car','\tcar_speed = 0.0\n\tcar_steering = 0.0\n\tcar_recharging = false\n\nfunc update_city_car')
replace('\t\tcar_label.text = "%d km/h" % int(absf(car_speed)*3.6)\n\t\tcity_hint = "A : DESCENDRE | JOYSTICK : CONDUIRE"','\t\trefresh_car_interior()\n\t\tcity_hint = "A : DESCENDRE | ENERGIE %d%%" % int(ceil(car_energy[car_id]))')
replace('\t\tcar_speed = move_toward(car_speed,move.y*9.0,delta*5.0)\n\t\tif absf(car_speed)>0.3: rig.rotate_y(-move.x*delta*0.85)\n\t\trig.velocity = -rig.global_basis.z * car_speed','''		var target_speed := move.y*9.0 if car_energy[car_id]>0.0 else 0.0
		car_speed = move_toward(car_speed,target_speed,delta*5.0)
		car_steering = move_toward(car_steering,move.x,delta*5.0)
		if absf(car_speed)>0.3: rig.rotate_y(-move.x*delta*0.85)
		rig.velocity = -rig.global_basis.z * car_speed''')
replace('\t\tcity_cars[car_id].rotation.y = rig.rotation.y','\t\tcity_cars[car_id].rotation.y = rig.rotation.y\n\tcar_energy_tick(delta)\n\tif car_id>=0: refresh_car_interior()')
p.write_text(s)
test=Path("game/check_startup.gd")
t=test.read_text()
anchor='\tprint("STARTUP TEST OK: world, player, network, locker and starter inventory")'
assert t.count(anchor)==1
t=t.replace(anchor,'''	var car_panel = world.get("car_dash")
	var car_percent = world.get("car_percent")
	var car_energy = world.get("car_energy")
	var car_meter = world.get("car_energy_bar")
	if not is_instance_valid(car_panel) or not is_instance_valid(car_percent) or not is_instance_valid(car_meter):
		push_error("CAR COCKPIT TEST: missing interior")
		quit(1)
		return
	if car_energy.is_empty():
		print("CAR COCKPIT TEST: interior exists; no imported exterior available")
	else:
		world.set("car_id",0)
		for value in [100.0,37.0,0.0]:
			car_energy[0] = value
			world.call("refresh_car_interior")
			if car_percent.text != "%d %%" % int(value) or car_meter.visible != (value>0.0):
				push_error("CAR COCKPIT TEST: incorrect gauge")
				quit(1)
				return
		car_energy[0] = 100.0
		world.set("car_id",-1)
		print("CAR COCKPIT TEST OK: 100%, 37%, 0% | ",car_energy.size()," cars")
'''+anchor,1)
test.write_text(t)
print("CAR COCKPIT: vehicle-fixed cabin, animated wheel, real energy drain/recharge, dashboard and smoke tests")
