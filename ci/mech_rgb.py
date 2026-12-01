from pathlib import Path
p=Path("game/main.gd")
s=p.read_text()
def replace(old,new):
    global s
    if s.count(old)!=1: raise RuntimeError("RGB anchor: "+repr(old[:100]))
    s=s.replace(old,new,1)
replace("var mech_screen_phase := 0.0","""var mech_screen_phase := 0.0
const LED_COLORS := ["CYAN","BLEU","VIOLET","ROSE","ROUGE","ORANGE","VERT","BLANC"]
const LED_VALUES := ["56e8df","387cff","a36aff","ff75c7","ff5454","ffad52","69f77e","e9f4ff"]
const LED_MODES := ["FIXE","RESPIRATION","ARC-EN-CIEL","ETEINT"]
var led_color_ids: Array[int] = [0,2]
var led_mode_ids: Array[int] = [0,0]
var led_levels: Array[int] = [3,3]
var led_menu := false
var led_choice := 0
var led_phase := 0.0
var led_materials: Array[StandardMaterial3D] = []
var led_lights: Array[OmniLight3D] = []""")
replace("\tbuild_mech_buttons()\n\tbuild_mech_media()","\tbuild_mech_buttons()\n\tbuild_mech_rgb()\n\tbuild_mech_media()")
replace('\t\tbox(mech_cockpit,Vector3(x,1.26,-0.15),Vector3(0.11,0.04,0.65),accent)\n','')
replace("func refresh_mech_interior() -> void:","""func led_load() -> void:
	var cfg := ConfigFile.new()
	if cfg.load("user://mech_rgb_v1.cfg")!=OK: return
	for i in range(2):
		var section := "mech_%d" % i
		led_color_ids[i] = clampi(int(cfg.get_value(section,"color",led_color_ids[i])),0,LED_COLORS.size()-1)
		led_mode_ids[i] = clampi(int(cfg.get_value(section,"mode",0)),0,LED_MODES.size()-1)
		led_levels[i] = clampi(int(cfg.get_value(section,"brightness",3)),1,4)

func led_save() -> void:
	var cfg := ConfigFile.new()
	for i in range(2):
		var section := "mech_%d" % i
		cfg.set_value(section,"color",led_color_ids[i])
		cfg.set_value(section,"mode",led_mode_ids[i])
		cfg.set_value(section,"brightness",led_levels[i])
	cfg.save("user://mech_rgb_v1.cfg")

func build_mech_rgb() -> void:
	led_load()
	var housing := material(Color("182125"),0.45)
	for side in [-1,1]:
		var x := float(side)*0.82
		var m := material(Color("56e8df"),0.0,0.8)
		led_materials.append(m)
		# Diffused light channels in existing armrest and roof geometry.
		box(mech_cockpit,Vector3(x,1.263,-0.15),Vector3(0.11,0.028,0.68),housing)
		box(mech_cockpit,Vector3(x,1.282,-0.15),Vector3(0.064,0.012,0.64),m)
		box(mech_cockpit,Vector3(x-float(side)*0.067,2.214,0.13),Vector3(0.024,0.018,1.36),m)
		box(mech_cockpit,Vector3(x-float(side)*0.105,0.53,0.14),Vector3(0.025,0.022,1.08),m)
		var light := OmniLight3D.new()
		mech_cockpit.add_child(light)
		light.position = Vector3(x-float(side)*0.20,1.34,0.12)
		light.omni_range = 1.15
		light.light_energy = 0.18
		light.shadow_enabled = false
		light.hide()
		led_lights.append(light)
	var center := material(Color("56e8df"),0.0,0.8)
	led_materials.append(center)
	box(mech_cockpit,Vector3(0,1.148,-1.0),Vector3(1.02,0.012,0.021),center)

func led_update(delta: float) -> void:
	if led_materials.is_empty(): return
	led_phase = fmod(led_phase+maxf(delta,0.0),48.0)
	var powered := mech_id>=0 and mech_charge[mech_id]>0.0
	var idx := maxi(mech_id,0)
	var mode := led_mode_ids[idx]
	var tint := Color(LED_VALUES[led_color_ids[idx]])
	var brightness := float(led_levels[idx])/4.0 if powered and mode!=3 else 0.0
	if mode==1:
		brightness *= 0.55+0.45*(0.5+0.5*sin(led_phase*TAU/4.0))
	elif mode==2:
		tint = Color.from_hsv(fmod(led_phase/12.0,1.0),0.72,1.0)
	for m in led_materials:
		m.albedo_color = tint*brightness if brightness>0.0 else Color("172125")
		m.emission = tint
		m.emission_energy_multiplier = brightness*1.6
		m.emission_enabled = brightness>0.0
	for light in led_lights:
		light.light_color = tint
		light.light_energy = brightness*0.25
		light.visible = brightness>0.0 and graphics_quality>=1

func led_adjust() -> void:
	if mech_id<0: return
	match led_choice:
		0: led_color_ids[mech_id] = posmod(led_color_ids[mech_id]+1,LED_COLORS.size())
		1: led_levels[mech_id] = posmod(led_levels[mech_id],4)+1
		2: led_mode_ids[mech_id] = posmod(led_mode_ids[mech_id]+1,LED_MODES.size())
		3: led_menu = false
	led_save()
	led_update(0.0)
	refresh_media_screen()

func refresh_mech_interior() -> void:""")
replace('const MEDIA_NAMES := ["YouTube","Spotify","Video locale"]','const MEDIA_NAMES := ["YouTube","Spotify","Video locale","LED RGB"]')
replace('Vector3(0.012,0.075-float(i)*0.061,0.044)','Vector3(0.012,0.082-float(i)*0.052,0.044)')
replace('\tmedia_heading.text = "MEDIA | MECHA STATION" if media_open else "IRON MEDIA"','''	if led_menu and mech_id>=0:
		media_heading.text = "PERSONNALISATION RGB"
		var values := ["Couleur : "+LED_COLORS[led_color_ids[mech_id]],"Intensite : %d%%" % (led_levels[mech_id]*25),"Effet : "+LED_MODES[led_mode_ids[mech_id]],"Retour"]
		for i in range(media_rows.size()):
			media_rows[i].text = ("> " if led_choice==i else "")+values[i]
			media_rows[i].modulate = Color("81eeff") if led_choice==i else Color.WHITE
		media_status.text = "Stick G | A : modifier | Y : retour"
		return
	media_heading.text = "MEDIA | MECHA STATION" if media_open else "IRON MEDIA"''')
replace('\t\tif media_video_mode: media_close_video()\n\t\tmedia_open = false','\t\tif media_video_mode: media_close_video()\n\t\tled_menu = false\n\t\tmedia_open = false')
replace('\t\tif media_video_mode: media_close_video()\n\t\tmedia_open = not media_open','\t\tif media_video_mode: media_close_video()\n\t\tled_menu = false\n\t\tmedia_open = not media_open')
replace('\tif media_video_mode:\n\t\tif absf(axis.y)>0.55 and not media_nav_held:','''	if led_menu:
		if absf(axis.y)>0.55 and not media_nav_held:
			led_choice = posmod(led_choice+(-1 if axis.y>0.0 else 1),4)
			media_nav_held = true
			refresh_media_screen()
		elif absf(axis.y)<0.25:
			media_nav_held = false
		if confirm and not media_confirm_held: led_adjust()
		media_confirm_held = confirm
		mech_a_held = confirm
		car_button_held = confirm
		return true
	if media_video_mode:
		if absf(axis.y)>0.55 and not media_nav_held:''')
replace('\t\tif media_choice==2:\n\t\t\tmedia_start_video()','''		if media_choice==3:
			led_menu = true
			led_choice = 0
			refresh_media_screen()
		elif media_choice==2:
			media_start_video()''')
replace("\tupdate_mech_buttons(delta)\n","\tupdate_mech_buttons(delta)\n\tled_update(delta)\n")
p.write_text(s)
test=Path("game/check_startup.gd")
t=test.read_text()
assert t.count("rows.size()!=3")==1
t=t.replace("rows.size()!=3","rows.size()!=4")
anchor='\tprint("STARTUP TEST OK: world, player, network, locker and starter inventory")'
assert t.count(anchor)==1
t=t.replace(anchor,'''	var led_mats = world.get("led_materials")
	var led_modes = world.get("led_mode_ids")
	if led_mats.size()!=3 or world.get("led_lights").size()!=2:
		push_error("RGB TEST: missing lighting channels")
		quit(1)
		return
	world.set("mech_id",0)
	led_modes[0] = 0
	world.call("led_update",0.0)
	if not led_mats[0].emission_enabled:
		push_error("RGB TEST: fixed effect failed")
		quit(1)
		return
	led_modes[0] = 3
	world.call("led_update",0.0)
	if led_mats[0].emission_enabled:
		push_error("RGB TEST: off effect failed")
		quit(1)
		return
	led_modes[0] = 0
	world.set("led_menu",true)
	world.call("refresh_media_screen")
	if not rows[0].text.contains("Couleur"):
		push_error("RGB TEST: settings screen missing")
		quit(1)
		return
	world.set("led_menu",false)
	world.set("mech_id",-1)
	world.call("led_update",0.0)
	world.call("refresh_media_screen")
	print("RGB TEST OK: fixed/off lighting, two interior lights and RGB settings")
'''+anchor,1)
test.write_text(t)
print("MECH RGB: eight colors, four brightness levels, slow effects, independent saved settings for both mechs")
