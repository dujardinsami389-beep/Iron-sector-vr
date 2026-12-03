from pathlib import Path
p=Path("game/main.gd")
s=p.read_text()
def replace(old,new):
    global s
    if s.count(old)!=1: raise RuntimeError("Game modes anchor: "+repr(old[:110]))
    s=s.replace(old,new,1)
replace("var menu_choice := 0","""var menu_choice := 0
# Original story/network mode remains 0; new modes are local-only.
var gameplay_mode := 0
const DRIVE_GATES := [-840.0,-900.0,-975.0,-1050.0,-1125.0,-1200.0]
var drive_gate := 0
var drive_running := false
var drive_time := 0.0
var drive_start_ms := 0
var drive_best := 0.0
var drive_marker: Node3D
var drive_label: Label3D
var drive_notice := ""
var mode_exit_hold := 0.0""")
replace("const ROW_Y := [0.54,0.32,0.10,-0.12,-0.34,-0.56]","const ROW_Y := [0.58,0.40,0.22,0.04,-0.14,-0.32,-0.50,-0.68]")
for constant,extra in [("MENU_TITLES",'\"MONDE OUVERT\",\"MODE VOITURE\"'),("MENU_SUBTITLES",'\"Exploration libre de Nova City\",\"Course et conduite libre\"'),("MENU_DETAIL",'\"Explore sans mission imposee.\\\\nVoitures, mechas et avion.\",\"Deux voitures et une course.\\\\nBats ton meilleur temps.\"'),("MODE_NAMES",'\"MONDE OUVERT\",\"MODE VOITURE\"')]:
    start=s.index("const "+constant+" := [")
    end=s.index("]\n",start)
    s=s[:end]+","+extra+s[end:]
# The original arrays for desktop status and the six-card menu used literal 6.
start=s.index("func update_vr_menu(delta: float) -> void:")
end=s.index("func menu_confirm()",start)
part=s[start:end].replace("range(6)","range(MENU_TITLES.size())").replace("< 0.087","< 0.080")
s=s[:start]+part+s[end:]
s=s.replace("posmod(menu_choice - int(signf(axis)),6)","posmod(menu_choice - int(signf(axis)),MENU_TITLES.size())")
s=s.replace("posmod(menu_choice+1,6)","posmod(menu_choice+1,MENU_TITLES.size())").replace("posmod(menu_choice-1,6)","posmod(menu_choice-1,MENU_TITLES.size())")
replace("Vector3(1.24,0.186,0.021)","Vector3(1.24,0.160,0.021)")
replace("Vector3(0.015,0.14,0.01)","Vector3(0.015,0.126,0.01)")
replace('"BUILD 0.46  |  TEST"','"BUILD 0.59  |  TEST"')
replace("\t\t\tif event.keycode == KEY_6: choose_mode(5)","\t\t\tif event.keycode == KEY_6: choose_mode(5)\n\t\t\tif event.keycode == KEY_7: choose_mode(6)\n\t\t\tif event.keycode == KEY_8: choose_mode(7)")
# Desktop menu derives from the same titles, including the new entries.
start=s.index("func update_hud() -> void:")
end=s.index('\tvar objective :=',start)
part=s[start:end]
line_start=part.index("\t\tvar choices :=")
line_end=part.index("\n",line_start)
part=part[:line_start]+"\t\tvar choices := MENU_TITLES"+part[line_end:]
part=part.replace("range(6)","range(MENU_TITLES.size())").replace("PC : 1-6","PC : 1-8")
s=s[:start]+part+s[end:]
replace("func choose_mode(choice: int) -> void:\n\tif not lobby: return","""func choose_mode(choice: int) -> void:
	if not lobby: return
	if choice==6 or choice==7:
		gameplay_mode = choice-5
		choice = 0""")
replace("\tnet.start(0 if choice == 4 else choice)\n","\tnet.start(0 if choice == 4 else choice)\n\tif gameplay_mode!=0: enter_extra_mode()\n")
replace("func restart_mission() -> void:","""func mode_title() -> String:
	return "MONDE OUVERT" if gameplay_mode==1 else ("MODE VOITURE" if gameplay_mode==2 else "IRON SECTOR")

func enter_extra_mode() -> void:
	if gameplay_mode==0: return
	for enemy in enemies:
		if is_instance_valid(enemy): enemy.queue_free()
	enemies.clear()
	enemy_total = 0
	score = 0
	hp = 100
	finished = false
	ap_stop("MANUEL")
	for beacon in story_beacons: beacon.hide()
	if gameplay_mode==1:
		rig.global_position = Vector3(0,0.12,-141)
	else:
		rig.global_position = Vector3(-3.0,0.12,-820.8)
		for i in range(city_cars.size()):
			city_cars[i].global_position = Vector3(-3.0-float(i)*4.0,0.12,-824.0)
			city_cars[i].rotation.y = 0.0
			city_cars[i].show()
			car_energy[i] = 100.0
		car_charge_points.append(Vector3(-3,0,-824))
		car_charge_points.append(Vector3(-7,0,-824))
		car_charge_points.append(Vector3(-6,0,-1210))
		var charger := material(Color("60dddf"),0.0,0.7)
		for point in [Vector3(-3,0,-824),Vector3(-7,0,-824),Vector3(-6,0,-1210)]:
			box(self,Vector3(point)+Vector3(0,0.04,0),Vector3(3.0,0.035,5.0),charger)
			var tag := sign3d(self,Vector3(point)+Vector3(0,2.4,0),"RECHARGE AUTO",0.0040)
			tag.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		gun.hide()
		var cfg := ConfigFile.new()
		if cfg.load("user://drive_records.cfg")==OK:
			drive_best = maxf(0.0,float(cfg.get_value("race","best_seconds",0.0)))
		drive_gate = 0
		drive_running = false
		drive_time = 0.0
		drive_notice = "CHOISIS UNE VOITURE | A"
		build_drive_marker()
	rig.velocity = Vector3.ZERO
	rig.rotation.y = 0.0
	region_refresh(true)

func build_drive_marker() -> void:
	if is_instance_valid(drive_marker): return
	drive_marker = Node3D.new()
	drive_marker.name = "DriveCheckpoint"
	add_child(drive_marker)
	var cyan_gate := material(Color("5eeaff"),0.0,0.7)
	for side in [-1,1]:
		box(drive_marker,Vector3(float(side)*7.5,2.1,0),Vector3(0.18,4.2,0.18),cyan_gate)
	box(drive_marker,Vector3(0,4.15,0),Vector3(15.2,0.18,0.18),cyan_gate)
	drive_label = sign3d(drive_marker,Vector3(0,3.8,0.12),"DEPART",0.0065)
	drive_label.modulate = Color("7fe8ff")
	drive_label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	refresh_drive_marker()

func refresh_drive_marker() -> void:
	if not is_instance_valid(drive_marker): return
	drive_marker.position = Vector3(0,0.10,float(DRIVE_GATES[clampi(drive_gate,0,DRIVE_GATES.size()-1)]))
	drive_label.text = "DEPART" if drive_gate==0 else ("ARRIVEE" if drive_gate==DRIVE_GATES.size()-1 else "CHECKPOINT %d" % drive_gate)

func drive_status() -> String:
	if drive_running:
		return "COURSE %d/%d | %.1f s" % [drive_gate,DRIVE_GATES.size()-1,drive_time]
	var record := "RECORD %.1f s" % drive_best if drive_best>0.0 else "AUCUN RECORD"
	return drive_notice+" | "+record

func drive_tick(delta: float) -> void:
	if gameplay_mode!=2: return
	gun.hide()
	if drive_running: drive_time = float(Time.get_ticks_msec()-drive_start_ms)*0.001
	if car_id<0:
		if drive_running:
			drive_running = false
			drive_gate = 0
			drive_notice = "COURSE ANNULEE | RETOUR DEPART"
			refresh_drive_marker()
		return
	if absf(rig.global_position.x)>8.0: return
	if absf(rig.global_position.z-float(DRIVE_GATES[drive_gate]))>5.0: return
	if drive_gate==0:
		drive_running = true
		drive_start_ms = Time.get_ticks_msec()
		drive_time = 0.0
		drive_gate = 1
		drive_notice = ""
	elif drive_running and drive_gate==DRIVE_GATES.size()-1:
		drive_running = false
		drive_gate = 0
		drive_notice = "ARRIVEE %.1f s" % drive_time
		if drive_time>0.0 and (drive_best<=0.0 or drive_time<drive_best):
			drive_best = drive_time
			var cfg := ConfigFile.new()
			cfg.set_value("race","best_seconds",drive_best)
			cfg.save("user://drive_records.cfg")
			drive_notice += " | RECORD"
	else:
		drive_gate += 1
	refresh_drive_marker()

func mode_exit_tick(delta: float) -> bool:
	if gameplay_mode==0 or lobby: return false
	var request: bool = Input.is_physical_key_pressed(KEY_F10)
	if xr_mode:
		request = left.get_float(&"grip")>0.8 and right.get_float(&"grip")>0.8
	mode_exit_hold = mode_exit_hold+delta if request else 0.0
	if mode_exit_hold>=2.0:
		restart_mission()
		return true
	return false

func restart_mission() -> void:""")
replace("func story_update(delta: float) -> void:\n","func story_update(delta: float) -> void:\n\tif gameplay_mode!=0: return\n")
replace("func update_city_contract(delta: float) -> void:\n","func update_city_contract(delta: float) -> void:\n\tif gameplay_mode==2: return\n")
# Keep the racing mode restricted to driving; the existing solo campaign and multiplayer are unchanged.
replace("func update_flight(delta: float) -> bool:\n","func update_flight(delta: float) -> bool:\n\tif gameplay_mode==2: return false\n")
replace("\tif car_id < 0: mech_input(delta)","\tif car_id < 0 and gameplay_mode!=2: mech_input(delta)")
replace("\tupdate_city_car(delta)\n","\tupdate_city_car(delta)\n\tdrive_tick(delta)\n")
replace("func _physics_process(delta: float) -> void:\n","func _physics_process(delta: float) -> void:\n\tif mode_exit_tick(delta): return\n")
# No floating racing HUD: use the existing dashboard and watch.
replace("\tif car_id>=0: refresh_car_interior()", """	if car_id>=0:
		refresh_car_interior()
		if gameplay_mode==2: car_status.text = drive_status().left(40)""")
replace("\tif ap_enabled:\n\t\treturn Vector3(AP_TARGETS[clampi(ap_destination,0,AP_TARGETS.size()-1)])","\tif gameplay_mode==2: return Vector3(0,0,float(DRIVE_GATES[drive_gate]))\n\tif ap_enabled:\n\t\treturn Vector3(AP_TARGETS[clampi(ap_destination,0,AP_TARGETS.size()-1)])")
replace("\telif wrist_page==0:\n",'''	elif gameplay_mode==2 and wrist_page==0:
		line = "MODE VOITURE  1/3\\n"+drive_status().left(45)+"\\n2 GRIPS 2s : MENU"
	elif gameplay_mode==1 and wrist_page==0:
		line = "MONDE OUVERT  1/3\\nEXPLORATION LIBRE\\n2 GRIPS 2s : MENU"
	elif wrist_page==0:
''')
# Ensure generated GDScript strings remain single-line, and block autopilot during timed races.
replace("func ap_poll() -> void:\n","func ap_poll() -> void:\n\tif gameplay_mode==2: return\n")
# Local achievements and progression: no purchases, no timed streaks, no online dependency.
replace("var mode_exit_hold := 0.0", """var mode_exit_hold := 0.0
const ACH_NAMES := ["RECRUE GENESIS","PILOTE ROUTIER","PILOTE MECHA","AS DU CIEL","EXPLORATEUR","CHRONOMETRE","VETERAN ROUTIER","CITOYEN NOVA","ARCHIVISTE","COURSIER EXPERT","MAITRE DU CIEL","GRAND VOYAGEUR","CARTOGRAPHE","PILOTE EXPERT","FLECHE GENESIS","MAITRE DU MONDE","LEGENDE GENESIS"]
const ACH_GOALS := ["Lance une partie solo","Conduis une voiture","Pilote un mecha","Pilote un avion","500 bonus exploration","Termine une course","Course en 90 s max","Visite les 8 sites Nova","Trouve les 6 archives","Reussis les 3 livraisons","Termine le circuit aerien","Visite les 5 regions","Explore les 5 sites regionaux","Course en 60 s max","Course en 45 s max","Explore tout le monde","Obtiens les 16 autres succes"]
const ACH_XP := [100,150,200,250,300,350,400,600,750,900,700,1100,1200,850,1200,2000,2500]
var ach_earned: Array[int] = []
var ach_loaded := false
var ach_clock := 0.0
var ach_toast := ""
var ach_toast_time := 0.0""")
replace("func mode_title() -> String:", """func ach_load() -> void:
	if ach_loaded: return
	ach_loaded = true
	var cfg := ConfigFile.new()
	if cfg.load("user://genesis_achievements_v1.cfg")!=OK: return
	var saved: Variant = cfg.get_value("profile","earned",[])
	if saved is Array:
		for item in saved:
			if item is int and item>=0 and item<ACH_NAMES.size() and not ach_earned.has(item):
				ach_earned.append(item)

func ach_points() -> int:
	var total := 0
	for id in ach_earned:
		if id>=0 and id<ACH_XP.size(): total += int(ACH_XP[id])
	return total

func ach_rank() -> String:
	var total := ach_points()
	if total>=13550: return "LEGENDE"
	if total>=10000: return "COMMANDANT"
	if total>=6000: return "MAITRE"
	if total>=3000: return "EXPERT"
	if total>=1500: return "ELITE"
	if total>=900: return "VETERAN"
	if total>=400: return "SPECIALISTE"
	if total>=100: return "RECRUE"
	return "CADET"

func ach_unlock(id: int) -> bool:
	ach_load()
	if id<0 or id>=ACH_NAMES.size() or ach_earned.has(id): return false
	ach_earned.append(id)
	var cfg := ConfigFile.new()
	cfg.set_value("profile","earned",ach_earned)
	if cfg.save("user://genesis_achievements_v1.cfg")!=OK:
		ach_earned.erase(id)
		push_warning("Genesis achievement save failed")
		return false
	ach_toast = str(ACH_NAMES[id])
	ach_toast_time = 12.0
	return true

func ach_tick(delta: float) -> void:
	if lobby or net==null or net.mode!=0: return
	ach_load()
	ach_toast_time = maxf(0.0,ach_toast_time-delta)
	ach_clock += delta
	if ach_clock<0.5: return
	ach_clock = 0.0
	ach_unlock(0)
	if car_id>=0: ach_unlock(1)
	if mech_id>=0: ach_unlock(2)
	if flight_active: ach_unlock(3)
	if world_bonus>=500: ach_unlock(4)
	if drive_best>0.0: ach_unlock(5)
	if drive_best>0.0 and drive_best<=90.0: ach_unlock(6)
	if world_discovered.size()>=SITE_POS.size(): ach_unlock(7)
	if world_archives.size()>=CACHE_POS.size(): ach_unlock(8)
	if world_delivered.size()>=DELIVERY_FROM.size(): ach_unlock(9)
	if world_tour_done: ach_unlock(10)
	if hub_discovered.size()>=5: ach_unlock(11)
	if hub_explored.size()>=LANDMARK_NAMES.size(): ach_unlock(12)
	if drive_best>0.0 and drive_best<=60.0: ach_unlock(13)
	if drive_best>0.0 and drive_best<=45.0: ach_unlock(14)
	if ach_earned.has(7) and ach_earned.has(8) and ach_earned.has(9) and ach_earned.has(10) and ach_earned.has(11) and ach_earned.has(12): ach_unlock(15)
	if ach_earned.size()==ACH_NAMES.size()-1 and not ach_earned.has(16): ach_unlock(16)

func ach_next_goal() -> String:
	ach_load()
	for id in range(ACH_NAMES.size()):
		if not ach_earned.has(id):
			return str(ACH_NAMES[id])+"\\n"+str(ACH_GOALS[id])
	return "TOUS LES SUCCES\\nLEGENDE GENESIS"

func ach_status() -> String:
	ach_load()
	if ach_toast_time>0.0: return "SUCCES: "+ach_toast
	return "%s %d XP | %d/%d" % [ach_rank(),ach_points(),ach_earned.size(),ACH_NAMES.size()]

func mode_title() -> String:""")
replace("	if mode_exit_tick(delta): return\n","	if mode_exit_tick(delta): return\n	ach_tick(delta)\n")
# Accept the previous wrist script's escaped or continued newline form.
sound_tail = 'SON "+("ON" if immersion_audio else "OFF")'
assert s.count(sound_tail)==1
sound_end = s.index(sound_tail)+len(sound_tail)
sound_start = s.rfind('\t\tline += ',0,sound_end)
assert sound_start>=0
s=s[:sound_start]+'\t\tline += "\\n"+ach_status()'+s[sound_end:]
# Add a fourth wrist page for the next achievement objective, keeping the other pages.
replace("wrist_page = posmod(int(wrist_page_clock/4.0),3)","wrist_page = posmod(int(wrist_page_clock/4.0),4)")
wrist_start=s.index("func wrist_update(delta: float) -> void:")
wrist_end=s.index("\nfunc ",wrist_start+1)
wrist=s[wrist_start:wrist_end]
for a,b in [("1/3","1/4"),("2/3","2/4"),("3/3","3/4")]:
    wrist=wrist.replace(a,b)
system_start=wrist.index("SYSTEMES   3/4")
old_else=wrist.rfind("\telse:\n",0,system_start)
assert old_else>=0
wrist=wrist[:old_else]+wrist[old_else:].replace("\telse:\n","\telif wrist_page==2:\n",1)
assert wrist.count("\twrist_status.text = line")==1
wrist=wrist.replace("\twrist_status.text = line",'\telse:\n\t\tline = "SUCCES 4/4\\n"+ach_next_goal()\n\twrist_status.text = line',1)
s=s[:wrist_start]+wrist+s[wrist_end:]
p.write_text(s)
test=Path("game/check_startup.gd")
t=test.read_text()
t=t.replace("tiles.size()!=6 or labels.size()!=6","tiles.size()!=8 or labels.size()!=8")
t=t.replace("six navigation cards and holographic terminal","eight navigation cards and holographic terminal")
anchor='\tprint("STARTUP TEST OK: world, player, network, locker and starter inventory")'
assert t.count(anchor)==1
t=t.replace(anchor,'''	if world.call("mode_title")!="IRON SECTOR":
		push_error("MODES TEST: default campaign changed")
		quit(1)
		return
	world.set("gameplay_mode",2)
	world.call("build_drive_marker")
	if not is_instance_valid(world.get("drive_marker")) or world.call("mode_title")!="MODE VOITURE":
		push_error("MODES TEST: racing checkpoint missing")
		quit(1)
		return
	world.set("gameplay_mode",0)
	world.get("drive_marker").hide()
	print("MODES TEST OK: eight menu cards, original mode and racing checkpoint")
'''+anchor,1)
# Verify pure XP and rank logic without altering persistent achievement data.
t=t.replace(anchor,'''	var old_earned: Array[int] = world.get("ach_earned").duplicate()
	var sample: Array[int] = [0,1,2]
	world.set("ach_earned",sample)
	if world.call("ach_points")!=450 or world.call("ach_rank")!="SPECIALISTE":
		push_error("ACHIEVEMENTS TEST: XP or rank mismatch")
		quit(1)
		return
	var all_earned: Array[int] = []
	for id in range(17): all_earned.append(id)
	world.set("ach_earned",all_earned)
	if world.call("ach_points")!=13550 or world.call("ach_rank")!="LEGENDE":
		push_error("ACHIEVEMENTS TEST: legendary rank mismatch")
		quit(1)
		return
	world.set("ach_earned",old_earned)
	print("ACHIEVEMENTS TEST OK: 17 achievements, local XP and legendary ranks")
'''+anchor,1)
test.write_text(t)
print("GAME MODES: original mode unchanged, local free roam, local driving time trial, best time persistence and return-to-menu controls")
