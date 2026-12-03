from pathlib import Path
import urllib.request, json, shutil, hashlib
from urllib.parse import urlparse
base=Path("game")
dest=base/"environment_assets"
dest.mkdir(exist_ok=True)
credits=[]
def get(url,limit=24*1024*1024):
    if urlparse(url).hostname not in ("api.polyhaven.com","dl.polyhaven.org","cdn.polyhaven.com"):
        raise ValueError("Unexpected download host")
    req=urllib.request.Request(url,headers={"User-Agent":"IronSectorVR/0.12 asset importer"})
    with urllib.request.urlopen(req,timeout=45) as f:
        data=f.read(limit+1)
    if len(data)>limit: raise ValueError("File too large")
    return data
def save(entry,path):
    data=get(entry["url"])
    if entry.get("md5") and hashlib.md5(data).hexdigest()!=entry["md5"]:
        raise ValueError("Checksum mismatch")
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_bytes(data)
def model(slug):
    folder=dest/slug
    try:
        meta=json.loads(get("https://api.polyhaven.com/files/"+slug))
        entry=meta["gltf"]["1k"]["gltf"]
        save(entry,folder/"model.gltf")
        doc=json.loads((folder/"model.gltf").read_bytes())
        if set(doc.get("extensionsRequired",[])) & {"KHR_mesh_quantization","EXT_meshopt_compression","KHR_draco_mesh_compression","KHR_texture_basisu"}:
            raise ValueError("Unsupported glTF extension")
        deps=entry.get("include",{})
        for name,info in deps.items():
            path=Path(name)
            if path.is_absolute() or ".." in path.parts: raise ValueError("Unsafe path")
            save(info,folder/path)
        for obj in doc.get("buffers",[])+doc.get("images",[]):
            uri=obj.get("uri","")
            if uri and not uri.startswith("data:") and not (folder/uri).is_file():
                raise ValueError("Missing dependency "+uri)
        credits.append("Poly Haven, CC0: https://polyhaven.com/a/"+slug)
        print("ENV MODEL READY:",slug)
    except Exception as e:
        shutil.rmtree(folder,ignore_errors=True)
        print("::warning::Environment model unavailable "+slug+": "+str(e))
for slug in ["wooden_military_crate","old_military_crate","industrial_plastic_container","portable_generator","medical_box","portable_searchlight","barrel_03","metal_tool_chest","hand_truck","street_lamp_01","utility_box_02","painted_wooden_bench","planter_box_01","industrial_wall_sconce"]:
    model(slug)
# Hidden Alley official collection: import a curated subset, preserving a bounded APK size.
try:
    collection=json.loads(get("https://api.polyhaven.com/assets?type=models&collection=hidden_alley"))
    tags=["bench","planter","trash","bin","shutter","door","lamp","utility","fence","air_condition","vent"]
    eligible=[slug for slug in sorted(collection) if any(tag in slug for tag in tags)]
    imported=[]
    total=0
    for slug in eligible:
        if len(imported)>=12 or total>=55*1024*1024: break
        if not (dest/slug/"model.gltf").exists(): model(slug)
        folder=dest/slug
        if (folder/"model.gltf").is_file():
            cost=sum(f.stat().st_size for f in folder.rglob("*") if f.is_file())
            if total+cost>55*1024*1024:
                continue
            imported.append(slug)
            total+=cost
    print("HIDDEN ALLEY READY:",len(imported),"models",total,"bytes")
except Exception as e:
    imported=[]
    print("::warning::Hidden Alley catalog unavailable:",str(e))
(base/"hidden_alley_catalog.gd").write_text("extends RefCounted\nconst MODELS := "+json.dumps(imported)+"\n")
# Curated photoreal additions: bounded per-model and total storage.
detail_slugs=["fire_hydrant","water_manhole_cover","utility_box_01","industrial_storage_cart","modular_fire_escape","modular_urban_apartments_facade","modular_factory_facade","concrete_road_barrier_02"]
detail_ready=[]
detail_bytes=0
for slug in detail_slugs:
    if detail_bytes>=65*1024*1024: break
    if not (dest/slug/"model.gltf").is_file(): model(slug)
    folder=dest/slug
    if (folder/"model.gltf").is_file():
        cost=sum(f.stat().st_size for f in folder.rglob("*") if f.is_file())
        if cost>24*1024*1024 or detail_bytes+cost>65*1024*1024:
            shutil.rmtree(folder,ignore_errors=True)
            print("::warning::Asset over VR storage budget: "+slug)
            continue
        detail_bytes+=cost
        detail_ready.append(slug)
(base/"urban_detail_catalog.gd").write_text("extends RefCounted\nconst MODELS := "+json.dumps(detail_ready)+"\n")
print("URBAN DETAIL READY:",len(detail_ready),"of",len(detail_slugs),"models",detail_bytes,"bytes")
for name,slug in [("asphalt","asphalt_01"),("concrete","concrete_pavement")]:
    try:
        meta=json.loads(get("https://api.polyhaven.com/files/"+slug))
        for keys,channel in [(["diff","diffuse"],"color"),(["nor_gl"],"normal"),(["rough"],"roughness")]:
            entry=None
            for resolution in ("2k","1k"):
                for key in keys:
                    formats=meta.get(key,{}).get(resolution,{})
                    for ext in ["jpg","png"]:
                        if ext not in formats: continue
                        target=base/"realistic_assets"/(name+"_"+channel+"."+ext)
                        try:
                            save(formats[ext],target)
                        except Exception as exc:
                            print("PBR candidate unavailable:",slug,channel,resolution,str(exc))
                            continue
                        entry=formats[ext]
                        # Avoid an old JPG taking precedence over a new PNG.
                        alternate=target.with_suffix(".png" if ext=="jpg" else ".jpg")
                        alternate.unlink(missing_ok=True)
                        print("ENV PBR RESOLUTION:",slug,channel,resolution)
                        break
                    if entry: break
                if entry: break
            if entry is None:
                for key in keys:
                    url=f"https://dl.polyhaven.org/file/ph-assets/Textures/jpg/1k/{slug}/{slug}_{'diffuse' if key in ['diff','diffuse'] else key}_1k.jpg"
                    try:
                        data=get(url)
                        if not data.startswith(b"\xff\xd8"): continue
                        (base/"realistic_assets"/(name+"_"+channel+".jpg")).write_bytes(data)
                        entry=True
                        break
                    except Exception: pass
            if entry: print("ENV TEXTURE READY:",slug,channel)
            else: print("::warning::Missing texture channel "+slug+" "+channel)
        credits.append("Poly Haven, CC0: https://polyhaven.com/a/"+slug)
    except Exception as e: print("::warning::Texture unavailable "+slug+": "+str(e))
(dest/"CREDITS.txt").write_text("Powered by Poly Haven\n"+"\n".join(credits))
p=base/"main.gd"
s=p.read_text()
old="func build_military_post() -> void:"
assert s.count(old)==1
s=s.replace(old,"""func build_environment_assets() -> void:
	var locations: Array[Vector3] = [Vector3(-6.0,0.12,2.0),Vector3(-6.5,0.12,0.7),Vector3(6.1,0.12,-6.5),Vector3(-6.2,0.12,-27.5),Vector3(6.5,0.12,-47.5)]
	for i in range(locations.size()):
		var slug: String = "wooden_military_crate" if i%2==0 else "old_military_crate"
		var path: String = "res://environment_assets/"+slug+"/model.gltf"
		military_model(path,locations[i],float(i)*0.43)
	for pos in [Vector3(-7.4,0.1,-13),Vector3(7.4,0.1,-35)]:
		military_model("res://environment_assets/industrial_plastic_container/model.gltf",pos,0.0)

func build_maintenance_hangar() -> void:
	var concrete := textured(Color("929894"),"res://textures/concrete.png",0.9)
	var metal := material(Color("485257"),0.55)
	var dark := material(Color("232a2d"),0.25)
	var strip := material(Color("e8b451"),0.1)
	var luminous := material(Color("d4e9ff"),0.0,1.4)
	# Open front, accessible on foot and in a mech.
	solid(Vector3(0,4.35,5.9),Vector3(11.9,0.22,8.0),metal)
	for side in [-1,1]:
		var x := float(side)*5.85
		solid(Vector3(x,2.1,5.9),Vector3(0.20,4.2,8.0),concrete)
		for z in [2.0,5.8,9.7]:
			box(self,Vector3(x-float(side)*0.18,2.1,z),Vector3(0.22,4.2,0.22),metal)
		for z in [3.0,6.0,9.0]:
			box(self,Vector3(float(side)*3.3,4.20,z),Vector3(0.18,0.06,1.30),luminous)
		for z in [3.0,7.0]:
			var lamp := OmniLight3D.new()
			add_child(lamp)
			lamp.position = Vector3(float(side)*3.0,3.8,z)
			lamp.light_color = Color("d4e9ff")
			lamp.light_energy = 1.6
			lamp.omni_range = 5.0
			lamp.shadow_enabled = false
	solid(Vector3(0,2.1,9.85),Vector3(11.9,4.2,0.20),concrete)
	box(self,Vector3(0,4.02,1.9),Vector3(11.9,0.42,0.20),metal)
	var nameplate := sign3d(self,Vector3(0,3.95,1.75),"HANGAR 01 | MAINTENANCE",0.0040)
	nameplate.rotation.y = PI
	for x in [-4.6,-2.4,2.4,4.6]:
		box(self,Vector3(x,0.014,5.9),Vector3(0.075,0.015,6.6),strip)
	for x in [-4.0,4.0]:
		box(self,Vector3(x,0.85,8.45),Vector3(1.7,0.12,0.65),metal)
		for off in [-0.70,0.70]:
			box(self,Vector3(x+off,0.43,8.45),Vector3(0.12,0.86,0.56),dark)
	military_model("res://environment_assets/metal_tool_chest/model.gltf",Vector3(-4.0,0.91,8.45),PI)
	military_model("res://environment_assets/barrel_03/model.gltf",Vector3(5.0,0.10,8.7),0.0)
	military_model("res://environment_assets/hand_truck/model.gltf",Vector3(-5.0,0.10,7.2),0.2)
	var service := sign3d(self,Vector3(0,2.8,9.65),"ATELIER | RECHARGE MECHA",0.0030)
	service.rotation.y = PI

func build_support_equipment() -> void:
	var model_root := "res://environment_assets/"
	for station in mech_stations:
		var generator_position := station + Vector3(2.15,0.12,0.7)
		military_model(model_root+"portable_generator/model.gltf",generator_position,PI/2.0)
	military_model(model_root+"medical_box/model.gltf",Vector3(6.8,1.12,6.6),PI)
	military_model(model_root+"portable_searchlight/model.gltf",Vector3(-6.8,1.12,6.6),0.0)

"""+old,1)
old="\tbuild_military_post()\n"
assert s.count(old)==1
s=s.replace(old,old+"\tbuild_environment_assets()\n\tbuild_support_equipment()\n\tbuild_maintenance_hangar()\n",1)
p.write_text(s)
