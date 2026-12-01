from pathlib import Path
import urllib.request, zipfile, io, json
base=Path("game")
dest=base/"ambient_materials"
dest.mkdir(exist_ok=True)
report={}
for name,asset in [("asphalt","Asphalt025A"),("concrete","Concrete034"),("brick","Bricks101")]:
    try:
        req=urllib.request.Request("https://ambientcg.com/get?file="+asset+"_1K-JPG.zip",headers={"User-Agent":"IronSectorVR asset importer"})
        with urllib.request.urlopen(req,timeout=45) as f:
            raw=f.read(24*1024*1024+1)
        if len(raw)>24*1024*1024: raise ValueError("archive too large")
        maps={}
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            for info in z.infolist():
                for suffix,channel in [("_Color.jpg","color"),("_NormalGL.jpg","normal"),("_Roughness.jpg","roughness")]:
                    if info.filename.endswith(suffix) and info.file_size<8*1024*1024:
                        data=z.read(info)
                        if data.startswith(b"\xff\xd8"): maps[channel]=data
        if set(maps)!={"color","normal","roughness"}: raise ValueError("missing PBR channels")
        for channel,data in maps.items():
            (dest/(name+"_"+channel+".jpg")).write_bytes(data)
        report[name]=asset
        print("AMBIENT PBR READY:",asset)
    except Exception as e:
        print("::warning::AmbientCG material unavailable "+asset+": "+str(e))
(dest/"CREDITS.txt").write_text("\n".join("CC0 ambientCG: https://ambientcg.com/view?id="+x for x in report.values()))
(base/"ambient_report.json").write_text(json.dumps(report,indent=2))
p=base/"main.gd"
s=p.read_text()
def replace(old,new):
    global s
    if s.count(old)!=1: raise RuntimeError("City assets anchor: "+repr(old[:100]))
    s=s.replace(old,new,1)
replace("func pbr_texture(name: String, channel: String) -> Texture2D:","""func pbr_texture(name: String, channel: String) -> Texture2D:
	var scan_path := "res://ambient_materials/"+name+"_"+channel+".jpg"
	if ResourceLoader.exists(scan_path): return load(scan_path) as Texture2D""")
replace("func cinematic_build() -> void:","""const ALLEY_CATALOG = preload("res://hidden_alley_catalog.gd")

func place_alley_collection() -> void:
	var index := 0
	for slug in ALLEY_CATALOG.MODELS:
		var side := -1.0 if index%2==0 else 1.0
		var pos := Vector3(side*12.7,0.12,-67.0-float(int(index/2))*8.0)
		var height := 1.1
		if "lamp" in slug: height = 3.2
		elif "door" in slug or "shutter" in slug or "fence" in slug: height = 2.3
		elif "bench" in slug: height = 0.9
		elif "planter" in slug: height = 0.65
		cinematic_prop(slug,pos,-side*PI/2.0,height)
		index += 1
	print("ALLEY PLACEMENTS: ",index)

func cinematic_build() -> void:""")
replace('\tprint("CINEMATIC CITY: ",cinematic_prop_count," imported prop instances")','\tplace_alley_collection()\n\tprint("CINEMATIC CITY: ",cinematic_prop_count," imported prop instances")')
p.write_text(s)
print("CITY ASSETS EXPANSION: three scanned-style PBR materials, Hidden Alley placements, local fallback retained")
