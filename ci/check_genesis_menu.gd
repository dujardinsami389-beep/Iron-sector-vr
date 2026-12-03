extends SceneTree

var failed := false

func _initialize() -> void:
	call_deferred("_run")

func require(condition: bool, message: String) -> void:
	if not condition:
		failed = true
		push_error("GENESIS MENU TEST: " + message)

func _run() -> void:
	var world := load("res://main.tscn").instantiate() as Node
	root.add_child(world)
	await process_frame
	world.set_physics_process(false)
	world.call("make_vr_menu")
	var rows: Array = world.get("menu_rows")
	var labels := PackedStringArray()
	for row in rows:
		if row.is_visible_in_tree():
			labels.append(row.text)
	require(labels == PackedStringArray(["SOLO", "MONDE OUVERT", "VOITURE", "MULTIJOUEUR"]), "wrong startup cards: " + str(labels))
	if failed:
		quit(1)
		return
	require(world.call("menu_modes") == [0, 6, 7, -1], "the home cards must map to the existing modes")
	world.call("menu_activate_slot", 3)
	require(world.call("menu_modes") == [1, 2, 3, 5, 4, -1], "secondary page lost an existing choice")
	rows = world.get("menu_rows")
	require(rows[0].text == "CREER UN SALON" and rows[5].text == "RETOUR" and rows[5].is_visible_in_tree(), "secondary cards did not refresh")
	require(world.get("menu_choice") == 0 and not world.get("gaze_armed"), "page switch kept stale focus")
	world.call("menu_activate_slot", 5)
	require(world.call("menu_modes") == [0, 6, 7, -1], "return did not restore home")
	require(not rows[4].is_visible_in_tree() and not rows[5].is_visible_in_tree(), "secondary cards stayed visible")
	world.call("menu_activate_slot", 1)
	require(world.get("gameplay_mode") == 1 and not world.get("lobby"), "world card did not start open world")
	if not failed:
		print("GENESIS MENU TEST OK: startup cards, submenu, return and open-world launch")
	quit(1 if failed else 0)
