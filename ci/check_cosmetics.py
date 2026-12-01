from pathlib import Path
import json,re,struct,hashlib
game=Path("game")
source=(game/"main.gd").read_text()
def arr(name):
    match=re.search(r"^const "+name+r" := (\[[^\n]*\])$",source,re.M)
    if not match: raise AssertionError("Missing "+name)
    return json.loads(match[1])
names,colors,rarities,weights=map(arr,["COS_NAMES","COS_COLORS","COS_RARITY","COS_WEIGHT"])
assert len(names)==len(colors)==len(rarities)==len(weights)==108
assert len(set(names))==108
assert all(re.fullmatch(r"[a-fA-F0-9]{6}",c) for c in colors)
assert all(isinstance(w,int) and w>0 for w in weights)
assert set(rarities)<={"COMMUN","RARE","EPIQUE","LEGENDAIRE"}
for key in ["COS_FLOW_BASE","COS_FLOW_PATTERNS","COS_FLOW_SPEEDS","COS_FLOW_SCALES","COS_FLOW_ANGLES"]:
    assert len(arr(key))==100,key
assert all(0<=p<=15 for p in arr("COS_FLOW_PATTERNS"))
assert all(0<s<=1.5 for s in arr("COS_FLOW_SPEEDS"))
assert all(s>0 for s in arr("COS_FLOW_SCALES"))
# Check weights for all unowned items (starter skin ID 0 excluded).
odds={}
for event in ["CLASSIQUE","GOLD RUSH","NEON FESTIVAL"]:
    w=[0]+weights[1:]
    if event=="GOLD RUSH":
        w=[v*(4 if rarities[i]=="LEGENDAIRE" else 2 if rarities[i]=="EPIQUE" else 1) for i,v in enumerate(w)]
    elif event=="NEON FESTIVAL":
        w=[v*(3 if i>=8 else 1) for i,v in enumerate(w)]
    total=sum(w)
    assert total>0
    odds[event]={"animated_pct":round(sum(w[8:])*100/total,2),"legendary_pct":round(sum(v for i,v in enumerate(w) if rarities[i]=="LEGENDAIRE")*100/total,2)}
assert odds["NEON FESTIVAL"]["animated_pct"]>=odds["CLASSIQUE"]["animated_pct"]
assert odds["GOLD RUSH"]["legendary_pct"]>=odds["CLASSIQUE"]["legendary_pct"]
report=json.loads((game/"gun_assets/import_report.json").read_text())
models=report["models"]
assert len(models)==report["count"]<=50
assert len({m["name"] for m in models})==len(models)
assert len({m["source_sha256"] for m in models})==len(models)
for model in models:
    assert 0<model["triangles_after"]<=model["triangles_before"]
    f=game/"gun_assets"/f'{model["id"]:03d}_{model["name"]}.glb'
    assert f.is_file() and f.stat().st_size==model["bytes"]
    with f.open("rb") as stream:
        magic,version,size=struct.unpack("<4sII",stream.read(12))
        assert magic==b"glTF" and version==2 and size==f.stat().st_size
report.update({"skin_count":len(names),"animated_count":100,"rarity_counts":{r:rarities.count(r) for r in sorted(set(rarities))},"initial_odds_pct":odds,
"triangles_total_before":sum(m["triangles_before"] for m in models),"triangles_total_after":sum(m["triangles_after"] for m in models)})
Path("arsenal-report.json").write_text(json.dumps(report,indent=2))
# Godot headless scene instantiation verifies every staged GLB can load, before exporting.
(game/"check_arsenal.gd").write_text('''extends SceneTree

func _initialize() -> void:
	var catalog = load("res://gun_asset_manifest.gd")
	if catalog == null:
		push_error("Missing asset manifest")
		quit(1)
		return
	var count := 0
	for path in catalog.MODELS:
		var scene := load(path) as PackedScene
		if scene == null:
			push_error("Cannot load "+str(path))
			quit(1)
			return
		var node := scene.instantiate()
		if node == null:
			push_error("Cannot instantiate "+str(path))
			quit(1)
			return
		var meshes := node.find_children("*","MeshInstance3D",true,false)
		if meshes.is_empty() and not node is MeshInstance3D:
			node.free()
			push_error("No mesh in "+str(path))
			quit(1)
			return
		node.free()
		count += 1
	print("ARSENAL SMOKE TEST: ",count," imported scenes")
	quit(0)
''')
print("COSMETIC CHECK: 108 unique skins, 100 animation profiles, event odds, "+str(len(models))+" GLBs verified")
