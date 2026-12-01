from pathlib import Path
import json
base=Path("game")
p=base/"main.gd"
s=p.read_text()
def replace(old,new):
    global s
    if s.count(old)!=1: raise RuntimeError("Urban detail anchor: "+repr(old[:100]))
    s=s.replace(old,new,1)
replace("func cinematic_build() -> void:","""const URBAN_DETAIL = preload("res://urban_detail_catalog.gd")

func urban_detail_place() -> void:
	var road_objects: Dictionary = {
		"fire_hydrant":[Vector3(-9.0,0.12,-17),Vector3(9.0,0.12,-42),Vector3(-12.2,0.12,-95)],
		"water_manhole_cover":[Vector3(-2.2,0.026,-14),Vector3(2.2,0.026,-43),Vector3(-3.2,0.026,-100)],
		"utility_box_01":[Vector3(-9.7,0.12,-7),Vector3(9.7,0.12,-35)],
		"industrial_storage_cart":[Vector3(-4.9,0.12,8.0),Vector3(4.9,0.12,8.0)],
		"modular_fire_escape":[Vector3(-17.0,0.1,-91)],
		"modular_urban_apartments_facade":[Vector3(22.0,0.12,-138)],
		"modular_factory_facade":[Vector3(-22.0,0.12,-138)],
		"concrete_road_barrier_02":[Vector3(-13.0,0.12,-119),Vector3(13.0,0.12,-119)]
	}
	var heights: Dictionary = {
		"fire_hydrant":0.76,"water_manhole_cover":0.025,"utility_box_01":1.1,
		"industrial_storage_cart":1.0,"modular_fire_escape":4.5,
		"modular_urban_apartments_facade":8.0,"modular_factory_facade":8.0,
		"concrete_road_barrier_02":0.85
	}
	var before := cinematic_prop_count
	for slug in URBAN_DETAIL.MODELS:
		if not road_objects.has(slug): continue
		var placements: Array = road_objects[slug]
		for pos in placements:
			var yaw := 0.0
			if slug=="modular_fire_escape": yaw = PI/2.0
			cinematic_prop(slug,pos,yaw,float(heights[slug]))
	print("URBAN DETAIL PLACED: ",cinematic_prop_count-before," instances")

func cinematic_build() -> void:""")
replace("\tplace_alley_collection()\n","\tplace_alley_collection()\n\turban_detail_place()\n")
# Place modular kits as scenery outside the drivable boundary until their individual modules can be inspected.
p.write_text(s)
catalog=(base/"urban_detail_catalog.gd").read_text()
assert "const MODELS :=" in catalog
print("URBAN DETAIL: catalog linked to street, hangar and distant architectural scenery")
