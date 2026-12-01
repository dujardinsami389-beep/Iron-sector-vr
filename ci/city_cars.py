from pathlib import Path
import urllib.request, json, struct, tempfile, subprocess, shutil
base=Path("game")
dest=base/"car_assets"
dest.mkdir(exist_ok=True)
root="https://raw.githubusercontent.com/supercar3d/supercar_3D_asssets/main/basic/"
assets=[
("porsche","porsche/nine11/nine11.glb","porsche/nine11/license.txt","Lionsharp Studios","by-sa/4.0"),
("lamborghini","lamborghini/huracan/huracan.glb","lamborghini/huracan/license.txt","Galaxy Car Showroom","by/4.0")]
credits=["Unofficial fan-made models for private prototype testing. Vehicle trademarks/design rights must be reviewed before store distribution."]
def get(url,limit):
    with urllib.request.urlopen(url,timeout=60) as f: data=f.read(limit+1)
    if len(data)>limit: raise ValueError("Too large")
    return data
for name,path,license_path,author,license_id in assets:
    try:
        license_text=get(root+license_path,10000).decode()
        if author not in license_text or license_id not in license_text: raise ValueError("License metadata changed")
        data=get(root+path,24*1024*1024)
        if data[:4]!=b"glTF" or len(data)<20: raise ValueError("Invalid GLB")
        n=struct.unpack_from("<I",data,12)[0]
        doc=json.loads(data[20:20+n])
        unsupported={"KHR_mesh_quantization","EXT_meshopt_compression","KHR_draco_mesh_compression","KHR_texture_basisu"}
        with tempfile.TemporaryDirectory() as tmp:
            src=Path(tmp)/"source.glb"
            converted=Path(tmp)/"converted.glb"
            src.write_bytes(data)
            if set(doc.get("extensionsUsed",[])+doc.get("extensionsRequired",[])) & unsupported:
                subprocess.run(["gltf-transform","dequantize",str(src),str(converted)],check=True,timeout=120)
                src=converted
            resized=Path(tmp)/"resized.glb"
            if shutil.which("gltf-transform"):
                subprocess.run(["gltf-transform","resize",str(src),str(resized),"--width","1024","--height","1024"],check=True,timeout=120)
                src=resized
            data=src.read_bytes()
            n=struct.unpack_from("<I",data,12)[0]
            doc=json.loads(data[20:20+n])
            if set(doc.get("extensionsUsed",[])+doc.get("extensionsRequired",[])) & unsupported:
                raise ValueError("Unsupported extension remains: "+str(doc.get("extensionsUsed",[])))
            if len(data)>48*1024*1024: raise ValueError("Converted asset exceeds mobile budget")
            (dest/(name+".glb")).write_bytes(data)
            print("CAR CONVERTED:",name,len(data))
        credits.append(license_text+" | Converted geometry and resized textures for VR; original license retained.")
        print("CAR MODEL READY:",name)
    except Exception as e:
        print("::warning::Car model not imported: "+name+": "+str(e))
(dest/"CREDITS.txt").write_text("\n".join(credits))
p=base/"main.gd"
s=p.read_text()
def replace(old,new):
    global s
    if s.count(old)!=1: raise RuntimeError("Unexpected source: "+old[:100])
    s=s.replace(old,new,1)
replace("var rig: CharacterBody3D","""var rig: CharacterBody3D
var city_cars: Array[Node3D] = []
var car_names: Array[String] = []
var car_id := -1
var car_button_held := true
var car_speed := 0.0
var car_original_height := 0.0
var car_dash: Node3D
var car_label: Label3D
var city_hint := ""
var city_reward := 0
var car_challenge := -1
var car_timer := 0.0
var car_goal := Vector3(0,0,-109)
var city_clock := 0.0
""")
replace("	build_mech_garage()\n","	build_mech_garage()\n	build_city_extension()\n")
replace("solid(Vector3(0,2.0,-62),Vector3(38,4,0.5),concrete)","""for edge in [-14.0,14.0]:
		solid(Vector3(edge,2.0,-62),Vector3(9.0,4,0.5),concrete)""")
replace('elif enemies.is_empty() and rig.position.z < -59.0 and absf(rig.position.x) < 3.0:', 'elif enemies.is_empty() and rig.position.z < -120.0 and absf(rig.position.x) < 3.0:')
replace("func build_world() -> void:","""func add_city_car(path: String, name_text: String, at: Vector3) -> void:
	if not ResourceLoader.exists(path): return
	var scene := load(path) as PackedScene
	if scene == null: return
	var car := Node3D.new()
	add_child(car)
	car.position = at
	var model := scene.instantiate() as Node3D
	if model == null:
		car.queue_free()
		return
	car.add_child(model)
	# Fit the model into a roughly five metre long parking bay.
	var bounds := AABB()
	var first := true
	for item in model.find_children("*","MeshInstance3D",true,false):
		var mi := item as MeshInstance3D
		if mi.mesh == null: continue
		var b := car.global_transform.affine_inverse() * mi.global_transform * mi.get_aabb()
		bounds = b if first else bounds.merge(b)
		first = false
	if not first:
		var factor := 4.65/maxf(bounds.size.z,maxf(bounds.size.x,0.01))
		model.scale *= factor
		model.position -= Vector3(bounds.get_center().x,bounds.position.y,bounds.get_center().z)*factor
	var tag := sign3d(car,Vector3(0,2.05,0),name_text+" | A : CONDUIRE",0.0032)
	tag.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	city_cars.append(car)
	car_names.append(name_text)

func build_city_extension() -> void:
	var road := textured(Color("777d82"),"res://textures/asphalt.png",0.8)
	var concrete := textured(Color("a7aaa6"),"res://textures/concrete.png",0.7)
	var glass := material(Color("465b68"),0.35)
	var metal := material(Color("28343d"),0.3)
	var white := material(Color("d9d4c7"))
	var light := material(Color("77d9fc"),0.0,1.3)
	solid(Vector3(0,-0.25,-94.5),Vector3(58,0.5,63),road)
	for x in [-28.8,28.8]:
		solid(Vector3(x,1.5,-94.5),Vector3(0.3,3,63),concrete)
	solid(Vector3(0,1.5,-126),Vector3(58,3,0.3),concrete)
	for z in range(-65,-123,-5):
		box(self,Vector3(0,0.01,z),Vector3(0.12,0.018,2.5),white)
	for side in [-1,1]:
		var x := float(side)
		for index in range(5):
			var z := -69.0-index*11.0
			var h := 9.0+float((index+1)%3)*4.0
			var tower := solid(Vector3(x*22.0,h*0.5,z),Vector3(10,h,9),concrete)
			for floor_id in range(1,int(h/2.5)):
				for w in [-2.5,0.0,2.5]:
					box(tower,Vector3(-x*5.03,floor_id*2.5-h*0.5,w),Vector3(0.06,1.4,1.6),glass)
			box(self,Vector3(x*10.4,0.06,z),Vector3(2.6,0.12,9.0),concrete)
		for z in [-72.0,-92.0,-112.0]:
			box(self,Vector3(x*9.0,2.3,z),Vector3(0.12,4.6,0.12),metal)
			box(self,Vector3(x*8.6,4.5,z),Vector3(0.9,0.08,0.22),light)
	var showroom := sign3d(self,Vector3(0,3.8,-73),"DISTRICT LUXE | EXPO AUTOMOBILE",0.0040)
	box(self,Vector3(0,0.012,-77),Vector3(14,0.025,10),metal)
	for x in [-4.0,4.0]:
		box(self,Vector3(x,0.032,-77),Vector3(4.0,0.04,6.0),concrete)
	add_city_car("res://car_assets/porsche.glb","Porsche 911 Carrera 4S",Vector3(-4,0.07,-77))
	add_city_car("res://car_assets/lamborghini.glb","Lamborghini Huracan EVO",Vector3(4,0.07,-77))
	box(self,car_goal+Vector3(0,0.02,0),Vector3(6,0.04,6),light)
	sign3d(self,car_goal+Vector3(0,2.6,0),"ZONE DE LIVRAISON | DEFI AUTO",0.0040)
	sign3d(self,Vector3(0,3.8,-123),"EXTRACTION FINALE",0.005)
	var credit := sign3d(self,Vector3(0,2.2,-79),"911 : Lionsharp Studios (CC BY-SA 4.0)\\nHuracan : Galaxy Car Showroom (CC BY 4.0)\\nPrototype non officiel",0.0019)
	credit.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	car_dash = Node3D.new()
	rig.add_child(car_dash)
	box(car_dash,Vector3(0,0.88,-0.52),Vector3(1.02,0.22,0.38),metal)
	car_label = sign3d(car_dash,Vector3(0,1.04,-0.56),"0 km/h",0.0025)
	car_label.modulate = Color("7fe8ff")
	car_dash.hide()

func leave_city_car() -> void:
	if car_id < 0: return
	city_cars[car_id].show()
	rig.global_position += rig.global_basis.x*1.6
	origin.position.y = car_original_height
	car_dash.hide()
	car_id = -1
	car_speed = 0.0

func update_city_car(delta: float) -> void:
	var pressed := right.is_button_pressed(&"ax_button") if xr_mode else Input.is_physical_key_pressed(KEY_E)
	if net.mode != 0 or mech_id >= 0 or finished:
		car_button_held = pressed
		return
	var near := -1
	for i in range(city_cars.size()):
		if mech_distance(rig.global_position,city_cars[i].global_position) < 3.0:
			near = i
			break
	if pressed and not car_button_held:
		if car_id >= 0:
			leave_city_car()
			mech_a_held = true
		elif near >= 0:
			car_id = near
			car_original_height = origin.position.y
			origin.position.y -= 0.35
			rig.global_position = city_cars[near].global_position
			rig.rotation.y = city_cars[near].rotation.y
			city_cars[near].hide()
			car_dash.show()
			if car_challenge != near:
				car_challenge = near
				car_timer = 60.0
	car_button_held = pressed
	if car_challenge >= 0:
		car_timer = maxf(0.0,car_timer-delta)
		if car_timer <= 0.0:
			car_challenge = -1
		elif car_id == car_challenge and mech_distance(rig.global_position,car_goal) < 3.0:
			city_reward += 500
			car_challenge = -1
			car_timer = 0.0
	city_hint = ""
	if car_id >= 0:
		car_label.text = "%d km/h" % int(absf(car_speed)*3.6)
		city_hint = "A : DESCENDRE | JOYSTICK : CONDUIRE"
	elif near >= 0:
		city_hint = "A : CONDUIRE "+car_names[near]
	if car_challenge >= 0:
		city_hint += " | DEFI LIVRAISON %ds" % int(ceil(car_timer))
	city_hint += " | CREDITS %d" % city_reward
	city_clock += delta
	if city_clock >= 0.35:
		city_clock = 0.0
		update_hud()

func build_world() -> void:""")
replace("	mech_input(delta)\n","	update_city_car(delta)\n	if car_id < 0: mech_input(delta)\n\telse: mech_a_held = car_button_held\n")
replace("	rig.velocity = direction*mech_drive(delta,direction)\n","""	if car_id >= 0:
		car_speed = move_toward(car_speed,move.y*9.0,delta*5.0)
		if absf(car_speed)>0.3: rig.rotate_y(-move.x*delta*0.85)
		rig.velocity = -rig.global_basis.z * car_speed
	else:
		rig.velocity = direction*mech_drive(delta,direction)
""")
replace("	rig.move_and_slide()\n","""	rig.move_and_slide()
	if car_id >= 0:
		city_cars[car_id].global_position = rig.global_position
		city_cars[car_id].rotation.y = rig.rotation.y
""")
replace("	if not mech_hint.is_empty() and not finished:","	if not city_hint.is_empty(): t += \"\\n\" + city_hint\n	if not mech_hint.is_empty() and not finished:")
p.write_text(s)
