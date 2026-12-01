from pathlib import Path
p=Path("game/main.gd")
s=p.read_text()
def replace(old,new):
    global s
    if s.count(old)!=1: raise RuntimeError("Media anchor: "+repr(old[:100]))
    s=s.replace(old,new,1)
replace("var mech_warning_label: Label3D","""var mech_warning_label: Label3D
var media_screen: Node3D
var media_rows: Array[Label3D] = []
var media_status: Label3D
var media_heading: Label3D
var media_open := false
var media_toggle_held := true
var media_confirm_held := true
var media_nav_held := false
var media_choice := 0
const MEDIA_NAMES := ["YouTube","Spotify"]
const MEDIA_URLS := ["https://www.youtube.com/","https://open.spotify.com/"]""")
replace("\tbuild_mech_interior()\n\tmech_cockpit.hide()","\tbuild_mech_interior()\n\tbuild_mech_media()\n\tmech_cockpit.hide()")
replace("func refresh_mech_interior() -> void:","""func build_mech_media() -> void:
	media_screen = Node3D.new()
	media_screen.name = "MediaConsole"
	mech_cockpit.add_child(media_screen)
	media_screen.position = Vector3(0.52,1.48,-0.77)
	media_screen.rotation.y = -0.22
	var frame := material(Color("2e393f"),0.55)
	var black := material(Color("090e15"),0.05)
	var red := material(Color("ed343d"),0.0,0.65)
	var green := material(Color("1ed760"),0.0,0.65)
	box(media_screen,Vector3.ZERO,Vector3(0.60,0.37,0.045),frame)
	box(media_screen,Vector3(0,0,0.028),Vector3(0.56,0.33,0.012),black)
	media_heading = sign3d(media_screen,Vector3(0,0.126,0.04),"IRON MEDIA",0.00115)
	media_heading.modulate = Color("a9c5d6")
	box(media_screen,Vector3(-0.219,0.053,0.045),Vector3(0.040,0.046,0.012),red)
	box(media_screen,Vector3(-0.219,-0.033,0.045),Vector3(0.040,0.046,0.012),green)
	for i in range(2):
		var row := sign3d(media_screen,Vector3(0.012,0.053-float(i)*0.086,0.044),MEDIA_NAMES[i],0.00125)
		row.font_size = 30
		media_rows.append(row)
	media_status = sign3d(media_screen,Vector3(0,-0.119,0.044),"Y : MEDIA",0.00092)
	media_status.font_size = 28
	refresh_media_screen()

func media_url(index: int) -> String:
	if index<0 or index>=MEDIA_URLS.size(): return ""
	return MEDIA_URLS[index]

func refresh_media_screen() -> void:
	if not is_instance_valid(media_screen): return
	media_heading.text = "MEDIA | MECHA STATION" if media_open else "IRON MEDIA"
	for i in range(media_rows.size()):
		media_rows[i].text = ("> " if media_open and i==media_choice else "")+MEDIA_NAMES[i]
		media_rows[i].modulate = Color("81eeff") if media_open and i==media_choice else Color.WHITE
	media_status.text = "Stick G | A : ouvrir | Y : retour" if media_open else "Y : MEDIA"

func update_mech_media() -> bool:
	var toggle := left.is_button_pressed(&"by_button") if xr_mode else Input.is_physical_key_pressed(KEY_M)
	var confirm := right.is_button_pressed(&"ax_button") if xr_mode else Input.is_physical_key_pressed(KEY_ENTER)
	if mech_id<0 or car_id>=0 or lobby or finished or net==null or net.mode!=0:
		media_open = false
		media_toggle_held = toggle
		media_confirm_held = confirm
		media_nav_held = false
		return false
	if toggle and not media_toggle_held:
		media_open = not media_open
		media_nav_held = true
		media_confirm_held = confirm
		refresh_media_screen()
	media_toggle_held = toggle
	if not media_open:
		media_confirm_held = confirm
		return false
	# Stop vehicle locomotion and gameplay controls while selecting a media service.
	rig.velocity = Vector3.ZERO
	var axis := left.get_vector2(&"primary") if xr_mode else Vector2(0,float(Input.is_physical_key_pressed(KEY_UP))-float(Input.is_physical_key_pressed(KEY_DOWN)))
	if absf(axis.y)>0.55 and not media_nav_held:
		media_choice = posmod(media_choice+1,MEDIA_NAMES.size())
		media_nav_held = true
		refresh_media_screen()
	elif absf(axis.y)<0.25:
		media_nav_held = false
	if confirm and not media_confirm_held:
		var url := media_url(media_choice)
		if not url.is_empty():
			var result := OS.shell_open(url)
			media_status.text = "Navigateur externe | Y : retour" if result==OK else "Ouverture impossible | A : reessayer"
	media_confirm_held = confirm
	mech_a_held = confirm
	car_button_held = confirm
	return true

func refresh_mech_interior() -> void:""")
replace("\tif update_cosmetics(): return","\tif update_mech_media(): return\n\tif update_cosmetics(): return")
p.write_text(s)
test=Path("game/check_startup.gd")
t=test.read_text()
anchor='\tprint("STARTUP TEST OK: world, player, network, locker and starter inventory")'
assert t.count(anchor)==1
t=t.replace(anchor,'''	var media = world.get("media_screen")
	var rows = world.get("media_rows")
	if not is_instance_valid(media) or rows.size()!=2:
		push_error("MEDIA TEST: console missing")
		quit(1)
		return
	if world.call("media_url",0)!="https://www.youtube.com/" or world.call("media_url",1)!="https://open.spotify.com/" or world.call("media_url",-1)!="":
		push_error("MEDIA TEST: unexpected service link")
		quit(1)
		return
	world.set("media_open",true)
	world.set("media_choice",1)
	world.call("refresh_media_screen")
	if rows[1].text!="> Spotify":
		push_error("MEDIA TEST: selector failed")
		quit(1)
		return
	world.set("media_open",false)
	world.call("refresh_media_screen")
	print("MEDIA TEST OK: cockpit console, selection and official URLs (external browser not launched in headless mode)")
'''+anchor,1)
test.write_text(t)
print("MECH MEDIA: interactive vehicle-fixed console, official external YouTube and Spotify links; no embedded playback")
