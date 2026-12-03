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
# Use actual API metadata, not guessed CDN URLs. Keep the original local art if unavailable.
from shutil import copyfile
for name,asset in [("asphalt","aerial_asphalt_01"),("brick","brick_wall_001"),("concrete","concrete_floor_01")]:
    try:
        meta=json.loads(get("https://api.polyhaven.com/files/"+asset))
    except Exception as exc:
        meta={}
        print("PBR metadata unavailable for "+name+": "+str(exc))
    for keys,out in [(("diff","diffuse","Diffuse","basecolor","albedo"),"color"),(("nor_gl","normal_gl","NormalGL"),"normal"),(("rough","roughness","Roughness"),"roughness")]:
        loaded=False
        for resolution in ("2k","1k"):
            for key in keys:
                formats=meta.get(key,{}).get(resolution,{})
                for ext,magic in [("jpg",b"\xff\xd8"),("png",b"\x89PNG")]:
                    candidate=formats.get(ext,{})
                    if not isinstance(candidate,dict) or not candidate.get("url"): continue
                    try:
                        save(candidate["url"],dest/(name+"_"+out+"."+ext),magic)
                        print("PBR RESOLUTION:",name,out,resolution)
                        loaded=True
                        break
                    except Exception as exc:
                        print("PBR candidate unavailable:",name,out,str(exc))
                if loaded: break
            if loaded: break
        if not loaded and out=="color":
            original=base/"textures"/(name+".png")
            if not original.is_file(): raise RuntimeError("Missing original fallback "+str(original))
            copyfile(original,dest/(name+"_color.png"))
            print("PBR FALLBACK:",name,"original bundled color map")
        elif loaded:
            credits.append("Poly Haven (CC0): https://polyhaven.com/a/"+asset+" "+out)
            print("PBR READY:",name,out)
        else:
            print("PBR OPTIONAL:",name,out,"not available; use default surface properties")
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
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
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
