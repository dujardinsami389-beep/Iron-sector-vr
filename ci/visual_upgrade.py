from pathlib import Path
p=Path("game/main.gd")
s=p.read_text()
def replace(old,new):
    global s
    if s.count(old)!=1:
        raise RuntimeError("Unexpected source: "+old[:100])
    s=s.replace(old,new,1)
replace("var gun: Node3D", """var gun: Node3D
var gun_visual: Node3D
var pulse_flash: MeshInstance3D
var pulse_time := 0.0
var cosmetic_recoil := 0.0""")
replace("func build_world() -> void:", """func cylinder_visual(parent: Node3D, p: Vector3, radius: float, length: float, m: Material, axis: int = 0) -> MeshInstance3D:
	var mesh := CylinderMesh.new()
	mesh.top_radius = radius
	mesh.bottom_radius = radius
	mesh.height = length
	mesh.radial_segments = 12
	mesh.rings = 1
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.material_override = m
	parent.add_child(mi)
	mi.position = p
	if axis == 1: mi.rotation.z = PI/2.0
	elif axis == 2: mi.rotation.x = PI/2.0
	return mi

func rounded_visual(parent: Node3D, p: Vector3, scale_value: Vector3, m: Material) -> MeshInstance3D:
	var mesh := SphereMesh.new()
	mesh.radial_segments = 12
	mesh.rings = 6
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.material_override = m
	parent.add_child(mi)
	mi.position = p
	mi.scale = scale_value
	return mi

func make_detailed_blaster() -> void:
	gun_visual = Node3D.new()
	gun.add_child(gun_visual)
	var shell := material(Color("363e42"),0.55)
	shell.roughness = 0.43
	var polymer := material(Color("22272b"),0.05)
	polymer.roughness = 0.88
	var trim := material(Color("78828a"),0.50)
	trim.roughness = 0.38
	var accents := material(Color("798470"),0.12)
	var glow := material(Color("52bdce"),0.1,1.15)
	box(gun_visual,Vector3(0,0,-0.13),Vector3(0.096,0.109,0.29),shell)
	box(gun_visual,Vector3(0,0.060,-0.14),Vector3(0.075,0.025,0.29),trim)
	box(gun_visual,Vector3(0,-0.063,0.025),Vector3(0.060,0.112,0.074),polymer).rotation.x = -0.22
	box(gun_visual,Vector3(0,0.006,0.12),Vector3(0.078,0.077,0.18),polymer)
	box(gun_visual,Vector3(0,0.006,0.213),Vector3(0.088,0.105,0.025),accents)
	box(gun_visual,Vector3(0,0,-0.33),Vector3(0.078,0.084,0.19),polymer)
	cylinder_visual(gun_visual,Vector3(0,0,-0.455),0.025,0.16,trim,2)
	cylinder_visual(gun_visual,Vector3(0,0,-0.535),0.036,0.068,shell,2)
	cylinder_visual(gun_visual,Vector3(0,0,-0.571),0.018,0.004,polymer,2)
	for side in [-1,1]:
		var x := float(side)*0.050
		box(gun_visual,Vector3(x,0,-0.15),Vector3(0.008,0.058,0.16),accents)
		for j in range(5):
			box(gun_visual,Vector3(float(side)*0.041,0.006,-0.27-j*0.026),Vector3(0.007,0.055,0.012),trim)
		for z in [-0.06,-0.20]:
			cylinder_visual(gun_visual,Vector3(x,0.027,z),0.006,0.009,trim,1)
		box(gun_visual,Vector3(x,0.018,-0.083),Vector3(0.009,0.012,0.033),glow)
	for j in range(6):
		box(gun_visual,Vector3(0,-0.058-j*0.010,0.065),Vector3(0.058,0.004,0.004),trim)
	box(gun_visual,Vector3(0,0.082,-0.11),Vector3(0.066,0.025,0.083),polymer)
	for x in [-0.027,0.027]:
		box(gun_visual,Vector3(x,0.125,-0.11),Vector3(0.013,0.066,0.052),shell)
	box(gun_visual,Vector3(0,0.158,-0.11),Vector3(0.067,0.013,0.052),shell)
	var lens := material(Color(0.28,0.7,0.7,0.18),0.0)
	lens.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	box(gun_visual,Vector3(0,0.125,-0.11),Vector3(0.04,0.045,0.004),lens)
	rounded_visual(gun_visual,Vector3(0,0.125,-0.106),Vector3(0.006,0.006,0.006),glow)
	var flash_mat := material(Color("ffe4a3"),0.0,5.0)
	pulse_flash = rounded_visual(gun_visual,Vector3(0,0,-0.61),Vector3(0.075,0.075,0.19),flash_mat)
	pulse_flash.hide()

func detail_street(concrete: Material, dark: Material, glass: Material, paint: Material, rust: Material) -> void:
	var iron := material(Color("4a4b49"),0.45)
	var warm := material(Color("ffce91"),0.0,1.1)
	var paper := material(Color("b1a99a"))
	for side in [-1,1]:
		var x := float(side)
		for k in range(6):
			var z := 5.0-k*11.0
			for floor_id in range(1,3):
				var y := floor_id*2.45
				for w in [-2.7,0.0,2.7]:
					for edge in [-0.77,0.77]:
						box(self,Vector3(x*10.48,y,z+w+edge),Vector3(0.10,1.40,0.075),iron)
					box(self,Vector3(x*10.48,y,z+w),Vector3(0.09,0.045,1.45),iron)
			if k != 1 and k != 4:
				box(self,Vector3(x*10.44,2.70,z),Vector3(0.55,0.12,3.8),iron)
				var label := sign3d(self,Vector3(x*10.15,2.96,z),["GARAGE","ATELIER","SECTEUR 02","METRO","DEPOT","SORTIE"][k],0.0028)
				label.rotation.y = -x*PI/2.0
			cylinder_visual(self,Vector3(x*10.25,2.1,z+4.0),0.05,4.2,rust)
			for offset in [-1.0,1.0]:
				box(self,Vector3(x*8.15,0.11,z+offset),Vector3(0.5,0.16,0.14),concrete)
		for z in [-2.0,-18.0,-34.0,-50.0]:
			box(self,Vector3(x*7.25,4.74,z),Vector3(0.30,0.035,0.19),warm)
			if z == -18.0 or z == -50.0:
				var lamp := OmniLight3D.new()
				add_child(lamp)
				lamp.position = Vector3(x*7.25,4.55,z)
				lamp.light_color = Color("ffd2a0")
				lamp.light_energy = 1.8
				lamp.omni_range = 9.0
				lamp.shadow_enabled = false
	for z in [-9.0,-22.0,-37.0,-52.0]:
		cylinder_visual(self,Vector3(-2.8,0.021,z),0.30,0.022,iron)
	for i in range(32):
		var side := -1.0 if i%2==0 else 1.0
		var stain := box(self,Vector3(side*rng.randf_range(6.7,9.3),0.068,rng.randf_range(-56.0,7.0)),Vector3(rng.randf_range(0.18,0.42),0.006,rng.randf_range(0.32,0.78)),paper)
		stain.rotation.y = rng.randf_range(0,TAU)

func build_world() -> void:""")
replace('env.ambient_light_energy = 0.43','env.ambient_light_energy = 0.52')
replace('sun.light_energy = 0.48','sun.light_energy = 0.70')
replace('env.fog_density = 0.009','env.fog_density = 0.006')
replace('var rubber := material(Color("202225"))','''var rubber := material(Color("202225"))
	concrete.roughness = 0.90
	asphalt.roughness = 0.93
	brick.roughness = 0.91
	glass.roughness = 0.28
	glass.metallic = 0.35''')
replace('box(car,Vector3(x,-0.31,z),Vector3(0.23,0.65,0.65),rubber)','''cylinder_visual(car,Vector3(x,-0.31,z),0.32,0.24,rubber,1)
				cylinder_visual(car,Vector3(x+signf(x)*0.13,-0.31,z),0.19,0.025,steel,1)''')
replace('sign3d(self,Vector3(0,3.0,-0.5),"ZONE 02  /  VILLE EVACUEE",0.006)','''sign3d(self,Vector3(0,3.0,-0.5),"ZONE 02  /  VILLE EVACUEE",0.006)
	detail_street(concrete,dark,glass,paint,rust)''')
replace('''	box(gun,Vector3(0,0,-0.12),Vector3(0.12,0.14,0.32),steel)
	box(gun,Vector3(0,-0.07,0.015),Vector3(0.085,0.16,0.09),material(Color("1c2226")))
	box(gun,Vector3(0,0,-0.31),Vector3(0.085,0.08,0.15),material(Color("22292d"),0.4))
	box(gun,Vector3(0,0.077,-0.17),Vector3(0.035,0.018,0.19),cyan)''','''	make_detailed_blaster()''')
replace('torch.position = Vector3(0,0.06,-0.36)','torch.position = Vector3(0,0.06,-0.54)')
replace('''	box(d,Vector3.ZERO,Vector3(0.65,0.38,0.5),steel)''','''	var armor := material(Color("42494e"),0.55)
	armor.roughness = 0.48
	rounded_visual(d,Vector3.ZERO,Vector3(0.68,0.39,0.50),armor)
	box(d,Vector3(0,0.10,0),Vector3(0.50,0.12,0.41),steel)''')
replace('box(d,Vector3(x,0,0),Vector3(0.32,0.15,0.42),steel)','''rounded_visual(d,Vector3(x,0,0),Vector3(0.32,0.18,0.42),armor)
		cylinder_visual(d,Vector3(x,-0.06,0),0.12,0.08,steel)''')
replace('''	elapsed += delta''','''	elapsed += delta
	if is_instance_valid(gun_visual):
		cosmetic_recoil = move_toward(cosmetic_recoil,0.0,delta*0.30)
		gun_visual.position.z = cosmetic_recoil
		pulse_time = maxf(0.0,pulse_time-delta)
		pulse_flash.visible = pulse_time > 0.0''')
replace('''	ammo -= 1
	cooldown = 0.2''','''	ammo -= 1
	cooldown = 0.2
	cosmetic_recoil = 0.035
	pulse_time = 0.045
	if is_instance_valid(pulse_flash): pulse_flash.show()''')
replace('beam(from+direction*0.22,end,cyan)','beam(from+direction*0.60,end,cyan)')
p.write_text(s)
