from pathlib import Path
import urllib.request, json, re, html
from urllib.parse import urlparse

base=Path("game")
dest=base/"realistic_assets"
dest.mkdir(exist_ok=True)
credits=[]
def get(url):
    req=urllib.request.Request(url,headers={"User-Agent":"IronSectorVR asset importer (GitHub Actions)"})
    with urllib.request.urlopen(req,timeout=45) as r:
        return r.read(30*1024*1024+1)
def save(url,path,magic):
    data=get(url)
    if len(data)>30*1024*1024 or not data.startswith(magic): raise ValueError("Invalid asset "+url)
    path.write_bytes(data)
for name,asset in [("asphalt","aerial_asphalt_01"),("brick","brick_wall_001"),("concrete","concrete_floor_01")]:
    try:
        meta=json.loads(get("https://api.polyhaven.com/files/"+asset))
        for key,out in [("diff","color"),("nor_gl","normal"),("rough","roughness")]:
            formats=meta.get(key,meta.get("diffuse" if key=="diff" else key,{})).get("1k",{})
            f=formats.get("jpg") or formats.get("png") or {"url":f"https://dl.polyhaven.org/file/ph-assets/Textures/jpg/1k/{asset}/{asset}_{'diffuse' if key=='diff' else key}_1k.jpg"}
            ext="png" if "png" in formats and "jpg" not in formats else "jpg"
            save(f["url"],dest/(name+"_"+out+"."+ext),b"\xff\xd8" if ext=="jpg" else b"\x89PNG")
        credits.append("Poly Haven (CC0): https://polyhaven.com/a/"+asset)
        print("PBR imported:",asset)
    except Exception as exc:
        print("::warning::PBR download failed for "+asset+": "+str(exc))
page="https://mint.gg/free-3d-models/bipedal-mech-walker"
try:
    raw=html.unescape(get(page).decode()).replace("\\/","/")
    urls=re.findall(r'https://cdn\.mint\.gg/[^"\'<>\s]+',raw)
    urls=[u.split("\\")[0] for u in urls]
    urls=[u for u in urls if ".glb" in u.lower()]
    if not urls: raise ValueError("No direct GLB link found")
    for url in dict.fromkeys(urls):
        try:
            save(url,dest/"mech.glb",b"glTF")
            credits.append("Bipedal Mech Walker, Mint (CC0): "+page)
            print("Realistic mech downloaded:",url)
            break
        except Exception as exc:
            print("GLB candidate failed:",str(exc))
    else: raise ValueError("No valid GLB downloaded")
except Exception as exc:
    print("::warning::Realistic mech unavailable; previous model retained: "+str(exc))
(dest/"CREDITS.txt").write_text("Powered by Poly Haven\n"+"\n".join(credits))
p=base/"main.gd"
s=p.read_text()
old="func textured(c: Color, path: String, tile: float) -> StandardMaterial3D:"
assert old in s
s=s.replace(old,"""func pbr_texture(name: String, channel: String) -> Texture2D:
	for ext in ["jpg","png"]:
		var path: String = "res://realistic_assets/"+name+"_"+channel+"."+str(ext)
		if ResourceLoader.exists(path):
			return load(path) as Texture2D
	return null

"""+old,1)
old="	m.albedo_texture = load(path) as Texture2D"
assert old in s
s=s.replace(old,old+"""
	var asset_name := path.get_file().get_basename()
	var color_map := pbr_texture(asset_name,"color")
	if color_map != null:
		m.albedo_texture = color_map
		m.albedo_color = Color.WHITE.lerp(c,0.22)
	var normal_map := pbr_texture(asset_name,"normal")
	if normal_map != null:
		m.normal_enabled = true
		m.normal_texture = normal_map
		m.normal_scale = 0.8
	var rough_map := pbr_texture(asset_name,"roughness")
	if rough_map != null:
		m.roughness_texture = rough_map
		m.roughness = 1.0""",1)
old='		var label := sign3d(hull,Vector3(0,2.9,0),"MECHA %02d | A : MONTER" % (i+1),0.0038)'
assert old in s
s=s.replace(old,"""		if ResourceLoader.exists("res://realistic_assets/mech.glb"):
			var scene := load("res://realistic_assets/mech.glb") as PackedScene
			if scene != null:
				var imported := scene.instantiate() as Node3D
				if imported != null:
					for part in hull.get_children():
						if part is Node3D: part.hide()
					hull.add_child(imported)
					imported.scale = Vector3.ONE * 1.5
"""+old,1)
p.write_text(s)
