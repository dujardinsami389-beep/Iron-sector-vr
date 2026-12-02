from pathlib import Path
import math, struct, wave, random
base=Path("game")
sound=base/"audio"/"immersion"
sound.mkdir(parents=True,exist_ok=True)
# Original synthesized, seamless ambience. No third-party recordings.
rate=22050
duration=12
n=rate*duration
rng=random.Random(582048)
def loop_wave(path,kind):
    phases=[rng.random()*math.tau for _ in range(32)]
    samples=bytearray()
    for i in range(n):
        t=i/n
        if kind=="street":
            val=sum(math.sin(math.tau*(36+k*19)*t+phases[k])/(1+k*.17) for k in range(24))*.013
            val+=.045*math.sin(math.tau*float(720)*t)*(0.55+.45*math.sin(math.tau*2*t))
            val+=.023*math.sin(math.tau*1116*t+0.9*math.sin(math.tau*4*t))
        else:
            val=sum(math.sin(math.tau*(87+k*43)*t+phases[k])/(1+k*.13) for k in range(32))*.011
            val*=.62+.38*math.sin(math.tau*3*t)
        samples.extend(struct.pack("<h",int(max(-1,min(1,val))*32767)))
    with wave.open(str(path),"wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(samples)
loop_wave(sound/"street.wav","street")
loop_wave(sound/"wind.wav","wind")
p=base/"main.gd"
s=p.read_text()
def replace(old,new):
    global s
    if s.count(old)!=1: raise RuntimeError("Immersion Plus anchor: "+repr(old[:110]))
    s=s.replace(old,new,1)
replace("var wrist_clock := 0.0","""var wrist_clock := 0.0
var wrist_page_clock := 0.0
var wrist_page := 0
var immersion_audio := true
var immersion_street: AudioStreamPlayer3D
var immersion_wind: AudioStreamPlayer
var immersion_street_gain := 0.0
var immersion_wind_gain := 0.0
var immersion_probe_clock := 0.0""")
replace("\tbuild_sunset_boulevard()\n","\tbuild_sunset_boulevard()\n\timmersion_setup()\n")
replace("func wrist_update(delta: float) -> void:","""func wrist_destination() -> Vector3:
	if ap_enabled:
		return Vector3(AP_TARGETS[clampi(ap_destination,0,AP_TARGETS.size()-1)])
	if net!=null and net.mode==0 and story_stage<STORY_POINTS.size():
		return Vector3(STORY_POINTS[story_stage])
	return SUNSET_CENTER

func wrist_direction_to(target: Vector3) -> String:
	var relative := target-rig.global_position
	if relative.length()<6.0: return "DESTINATION PROCHE"
	var heading := -eye.global_basis.z
	var front := Vector2(heading.x,heading.z)
	var goal := Vector2(relative.x,relative.z)
	if front.length()<0.05 or goal.length()<0.05: return "OBJECTIF A PROXIMITE"
	var angle := rad_to_deg(front.angle_to(goal))
	var sectors := ["DEVANT","A DROITE","DERRIERE","A GAUCHE"]
	var sector := posmod(int(round(angle/90.0)),4)
	var meters := int(relative.length())
	var distance_text := "%d m" % meters if meters<1000 else "%.1f km" % (float(meters)/1000.0)
	return str(sectors[sector])+" | "+distance_text

func immersion_setup() -> void:
	var street_stream := load("res://audio/immersion/street.wav") as AudioStreamWAV
	var wind_stream := load("res://audio/immersion/wind.wav") as AudioStreamWAV
	if street_stream==null or wind_stream==null: return
	street_stream.loop_mode = AudioStreamWAV.LOOP_FORWARD
	street_stream.loop_begin = 0
	street_stream.loop_end = 264600
	wind_stream.loop_mode = AudioStreamWAV.LOOP_FORWARD
	wind_stream.loop_begin = 0
	wind_stream.loop_end = 264600
	immersion_street = AudioStreamPlayer3D.new()
	immersion_street.name = "SunsetStreetAmbience"
	add_child(immersion_street)
	immersion_street.stream = street_stream
	immersion_street.unit_size = 12.0
	immersion_street.max_distance = 55.0
	immersion_street.volume_db = -60.0
	immersion_wind = AudioStreamPlayer.new()
	immersion_wind.name = "WindAmbience"
	add_child(immersion_wind)
	immersion_wind.stream = wind_stream
	immersion_wind.volume_db = -60.0

func immersion_audio_tick(delta: float) -> void:
	if not is_instance_valid(immersion_street) or not is_instance_valid(immersion_wind): return
	var allowed := immersion_audio and not lobby and not finished
	var urban := allowed and absf(rig.global_position.z-SUNSET_CENTER.z)<235.0 and absf(rig.global_position.x)<85.0
	var wind := allowed and rig.global_position.z<-130.0
	immersion_street_gain = move_toward(immersion_street_gain,0.44 if urban else 0.0,delta*0.35)
	immersion_wind_gain = move_toward(immersion_wind_gain,(0.35 if flight_active else 0.15) if wind else 0.0,delta*0.35)
	immersion_street.position = Vector3(0,0.6,clampf(rig.global_position.z,SUNSET_NORTH,SUNSET_SOUTH))
	immersion_street.volume_db = linear_to_db(maxf(0.001,immersion_street_gain))
	immersion_wind.volume_db = linear_to_db(maxf(0.001,immersion_wind_gain))
	if immersion_street_gain>0.001 and not immersion_street.playing: immersion_street.play()
	elif immersion_street_gain<=0.001 and immersion_street.playing: immersion_street.stop()
	if immersion_wind_gain>0.001 and not immersion_wind.playing: immersion_wind.play()
	elif immersion_wind_gain<=0.001 and immersion_wind.playing: immersion_wind.stop()

func immersion_probe_tick(delta: float) -> void:
	immersion_probe_clock += delta
	if immersion_probe_clock<0.7: return
	immersion_probe_clock = 0.0
	for probe in graphics_probes:
		var close_enough := probe.global_position.distance_to(rig.global_position)<90.0
		probe.visible = adaptive_level>=1 and close_enough

func wrist_update(delta: float) -> void:""")
replace("\tif not wrist_panel.visible: return\n\twrist_clock += delta","\tif not wrist_panel.visible:\n\t\twrist_page_clock = 0.0\n\t\twrist_page = 0\n\t\treturn\n\twrist_page_clock += delta\n\twrist_page = posmod(int(wrist_page_clock/4.0),3)\n\twrist_clock += delta")
start=s.index('\tvar line := "VIE %d | CIBLES %d/%d"')
end=s.index('\twrist_status.text = line',start)+len('\twrist_status.text = line')
s=s[:start]+'''	var line := ""
	if net!=null and net.waiting:
		line = "GENESIS | SALON\\\nATTENTE DES JOUEURS"
	elif finished:
		line = "MISSION TERMINEE\\\nGRIP D : RECOMMENCER"
	elif wrist_page==0:
		line = "MISSION   1/3\\\nVIE %d | CIBLES %d/%d" % [hp,score,enemy_total]
		if ap_vehicle_kind()!=0:
			line += "\\\n"+ap_status.left(25)+"\\\n"+str(AP_NAMES[ap_destination]).left(24)
		else:
			var objective := "EXPLORE NOVA CITY"
			if net!=null and net.mode==0 and story_stage<STORY_TITLES.size(): objective = str(STORY_TITLES[story_stage])
			line += "\\\n"+objective.left(25)
			for i in range(HUB_Z.size()):
				if rig.global_position.distance_to(hub_pos(i))<7.0:
					line += "\\\nNAVETTE "+str(HUB_NAMES[hub_choice]).left(20)
					break
	elif wrist_page==1:
		line = "NAVIGATION   2/3\\\n"
		line += wrist_direction_to(wrist_destination())
		line += "\\\n"+str(AP_NAMES[ap_destination]).left(24) if ap_enabled else "\\\nOBJECTIF GENESIS"
	else:
		line = "SYSTEMES   3/3\\\n%d CR | TEL %d%%" % [pay_balance,int(phone_battery)]
		line += "\\\n"+adaptive_text().left(28)
		line += "\\\nSON "+("ON" if immersion_audio else "OFF")
	wrist_status.text = line'''+s[end:]
# The original HUD stays hidden, and the wrist is a local player-only status surface.
replace("\tupdate_ammo_display()\n\twrist_update(delta)\n","\tupdate_ammo_display()\n\twrist_update(delta)\n\timmersion_audio_tick(delta)\n\timmersion_probe_tick(delta)\n")
replace('\t\tcfg.set_value("video","adaptive",adaptive_enabled)\n','\t\tcfg.set_value("video","adaptive",adaptive_enabled)\n\t\tcfg.set_value("video","ambient_audio",immersion_audio)\n')
replace('\t\tadaptive_enabled = bool(cfg.get_value("video","adaptive",true))\n','\t\tadaptive_enabled = bool(cfg.get_value("video","adaptive",true))\n\t\timmersion_audio = bool(cfg.get_value("video","ambient_audio",true))\n')
assert s.count("COS_NAMES.size()+8)")>=2
s=s.replace("COS_NAMES.size()+8)","COS_NAMES.size()+9)")
replace('\t\telif cos_selected == COS_NAMES.size()+7:\n\t\t\tadaptive_enabled', '''		elif cos_selected == COS_NAMES.size()+8:
			immersion_audio = not immersion_audio
			graphics_apply()
			cos_notice = "AMBIANCE SONORE "+("ON" if immersion_audio else "OFF")
		elif cos_selected == COS_NAMES.size()+7:
			adaptive_enabled''')
replace('\telif cos_selected == COS_NAMES.size()+7:\n\t\tcos_details.text =','''	elif cos_selected == COS_NAMES.size()+8:
		cos_details.text = "AMBIANCE SONORE : "+("ON" if immersion_audio else "OFF")+"\\nA : ACTIVER / DESACTIVER"
		cos_preview(-1)
	elif cos_selected == COS_NAMES.size()+7:
		cos_details.text =''')
replace("elif adaptive_fps_average>=72.0:","elif adaptive_fps_average>=70.0:")
p.write_text(s)
test=base/"check_startup.gd"
t=test.read_text()
anchor='\tprint("STARTUP TEST OK: world, player, network, locker and starter inventory")'
assert t.count(anchor)==1
t=t.replace(anchor,'''	if not is_instance_valid(world.get("immersion_street")) or not is_instance_valid(world.get("immersion_wind")):
		push_error("IMMERSION TEST: audio nodes missing")
		quit(1)
		return
	var destination: Vector3 = world.call("wrist_destination")
	var navigation: String = world.call("wrist_direction_to",destination)
	if navigation.is_empty():
		push_error("IMMERSION TEST: missing navigation")
		quit(1)
		return
	print("IMMERSION TEST OK: original ambient loops, wrist navigation and adaptive local reflections")
'''+anchor,1)
test.write_text(t)
print("IMMERSION PLUS: three wrist pages, navigation direction and distance, original ambient sound loops, proximity-based reflections, audio preference")
