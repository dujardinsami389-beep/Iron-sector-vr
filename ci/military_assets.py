from pathlib import Path
import urllib.request, json, struct
base=Path("game")
dest=base/"military_assets"
dest.mkdir(exist_ok=True)
credits=[]
assets=[
("soldier","https://vinish-models.pages.dev/soldiers/infantry-soldier.glb","Infantry Soldier by vinish.dev, CC BY 4.0, https://vinish.dev/free-3d-models/soldiers"),
("medic","https://vinish-models.pages.dev/soldiers/combat-medic.glb","Combat Medic by vinish.dev, CC BY 4.0, https://vinish.dev/free-3d-models/soldiers"),
("vehicle","https://tevy.dev/models/military-utility-vehicle/v1/lod1.glb","Military Utility Vehicle by tevy, CC0 1.0, https://tevy.dev/models/military-utility-vehicle")
]
def compatible(data):
    if data[:4]!=b"glTF" or len(data)<20: return False
    n=struct.unpack_from("<I",data,12)[0]
    doc=json.loads(data[20:20+n])
    return not any(x in doc.get("extensionsRequired",[]) for x in ["KHR_mesh_quantization","EXT_meshopt_compression","KHR_draco_mesh_compression","KHR_texture_basisu"])
for name,url,credit in assets:
    try:
        req=urllib.request.Request(url,headers={"User-Agent":"IronSectorVR asset importer"})
        with urllib.request.urlopen(req,timeout=60) as f: data=f.read(25*1024*1024+1)
        if len(data)>25*1024*1024 or not compatible(data): raise ValueError("Unsupported or oversized GLB")
        (dest/(name+".glb")).write_bytes(data)
        credits.append(credit)
        print("Military asset downloaded:",name)
    except Exception as e: print("::warning::Military asset unavailable "+name+": "+str(e))
for folder in [base/"mech_assets",base/"realistic_assets"]:
    for file in folder.glob("*.glb"):
        try:
            if not compatible(file.read_bytes()):
                file.unlink()
                print("::warning::Removed unsupported GLB "+str(file))
        except Exception:
            file.unlink(missing_ok=True)
(dest/"CREDITS.txt").write_text("\n".join(credits))
p=base/"main.gd"
s=p.read_text()
old="func build_world() -> void:"
assert s.count(old)==1
s=s.replace(old,"""func military_model(path: String, location: Vector3, yaw: float, idle: bool = false) -> bool:
	if not ResourceLoader.exists(path): return false
	var scene := load(path) as PackedScene
	if scene == null: return false
	var obj := scene.instantiate() as Node3D
	if obj == null: return false
	add_child(obj)
	obj.position = location
	obj.rotation.y = yaw
	if idle:
		for node in obj.find_children("*","AnimationPlayer",true,false):
			var player := node as AnimationPlayer
			for animation_name in player.get_animation_list():
				if "idle" in animation_name.to_lower():
					player.get_animation(animation_name).loop_mode = Animation.LOOP_LINEAR
					player.play(animation_name)
					break
	return true

func build_military_post() -> void:
	var olive := material(Color("596452"),0.15)
	var black := material(Color("252c30"))
	var canvas := material(Color("777c61"))
	var light := material(Color("9de8d1"),0.0,0.8)
	for side in [-1,1]:
		var x := float(side)*6.8
		for z in [-6.0,-27.0,-47.0]:
			box(self,Vector3(x,0.35,z),Vector3(0.85,0.70,0.65),olive)
			for y in [0.12,0.54]:
				box(self,Vector3(x,y,z),Vector3(0.90,0.055,0.70),black)
		var post := Node3D.new()
		add_child(post)
		post.position = Vector3(x,0,6.0)
		for a in [-0.95,0.95]:
			for b in [-0.95,0.95]:
				box(post,Vector3(a,1.3,b),Vector3(0.09,2.6,0.09),black)
		box(post,Vector3(0,2.65,0),Vector3(2.2,0.12,2.2),canvas)
		box(post,Vector3(0,1.04,0.6),Vector3(1.7,0.09,0.5),olive)
		box(post,Vector3(0,1.3,0.6),Vector3(0.4,0.32,0.07),light)
	military_model("res://military_assets/soldier.glb",Vector3(-6.0,0.10,7.8),0.7,true)
	military_model("res://military_assets/medic.glb",Vector3(6.0,0.10,7.8),-0.7,true)
	military_model("res://military_assets/soldier.glb",Vector3(-8.1,0.10,-24.0),1.2,true)
	military_model("res://military_assets/vehicle.glb",Vector3(6.4,0.10,-12.0),PI)
	military_model("res://military_assets/vehicle.glb",Vector3(-6.5,0.10,-43.0),0.0)
	var credits_text := sign3d(self,Vector3(0,2.0,8.5),"MODELES : VINISH.DEV (CC BY 4.0) / TEVY (CC0)\\nTextures : Poly Haven (CC0)",0.0025)
	credits_text.rotation.y = PI

func build_world() -> void:""",1)
old="\tbuild_world()\n"
assert s.count(old)==1
s=s.replace(old,old+"\tbuild_military_post()\n",1)
p.write_text(s)
