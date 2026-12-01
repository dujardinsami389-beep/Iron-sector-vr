from pathlib import Path
import re
base=Path("game")
project=base/"project.godot"
s=project.read_text()
icon='''<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
<rect width="512" height="512" rx="72" fill="#101b29"/>
<path d="M256 49 434 149 434 363 256 463 78 363 78 149Z" fill="#202e3e" stroke="#62e7d8" stroke-width="14"/>
<path d="M142 174 256 109 370 174 370 216 256 151 142 216Z" fill="#62e7d8"/>
<path d="M164 232H348V280H164Z M164 303H348V351H164Z" fill="#e1e9ed"/>
<path d="M236 232H276V351H236Z" fill="#101b29"/>
<path d="M142 368 256 433 370 368" stroke="#62e7d8" stroke-width="13" fill="none"/>
</svg>'''
(base/"icon.svg").write_text(icon)
if re.search(r'^config/icon=',s,re.M):
    s=re.sub(r'^config/icon=.*$', 'config/icon="res://icon.svg"',s,flags=re.M)
else:
    s=s.replace("[application]\n",'[application]\nconfig/icon="res://icon.svg"\n',1)
s=re.sub(r'^config/name=.*$', 'config/name="IRON SECTOR VR - Stability Update"',s,flags=re.M)
project.write_text(s)
# Avoid parsing/instantiating optional assets without checking their imported resource.
p=base/"main.gd"
s=p.read_text()
anchor="\tvar scene := load(path) as PackedScene\n\tif scene == null: return\n\tvar imported := scene.instantiate() as Node3D"
if s.count(anchor)!=1:
    raise RuntimeError("Unexpected preview source")
s=s.replace(anchor,"\tif not ResourceLoader.exists(path):\n\t\tcos_gun_label = \"MODELE NON DISPONIBLE\"\n\t\treturn\n"+anchor,1)
p.write_text(s)
# Test the actual scene startup and inventory initialization without XR hardware.
(base/"check_startup.gd").write_text('''extends SceneTree

func _initialize() -> void:
	call_deferred("_test_startup")

func _test_startup() -> void:
	var scene := load("res://main.tscn") as PackedScene
	if scene == null:
		push_error("STARTUP TEST: scene absent")
		quit(1)
		return
	var world := scene.instantiate()
	root.add_child(world)
	for i in range(12):
		await process_frame
	if not is_instance_valid(world):
		push_error("STARTUP TEST: world unavailable")
		quit(1)
		return
	for key in ["rig","eye","gun","net","cos_panel"]:
		if not is_instance_valid(world.get(key)):
			push_error("STARTUP TEST: missing "+key)
			quit(1)
			return
	var owned = world.get("cos_owned")
	if not owned is Array or not owned.has(0):
		push_error("STARTUP TEST: invalid inventory")
		quit(1)
		return
	print("STARTUP TEST OK: world, player, network, locker and starter inventory")
	world.queue_free()
	await process_frame
	quit(0)
''')
print("STABILITY: icon, safe resource lookup, startup smoke test")
