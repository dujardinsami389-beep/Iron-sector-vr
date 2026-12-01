from pathlib import Path
base=Path("game")
p=base/"main.gd"
s=p.read_text()
def replace(old,new):
    global s
    if s.count(old)!=1: raise RuntimeError("AI phone anchor: "+repr(old[:100]))
    s=s.replace(old,new,1)
replace("var copilot_clock := 0.0","""const PHONE_STATIONS := [Vector3(0,0,6),Vector3(12,0,-260),Vector3(100,0,-330)]
const PHONE_QUESTIONS := ["Objectif actuel","Bilan des systemes","Conseil d'exploration","Installer Gemma"]
const PHONE_PROMPTS := ["Quel est mon objectif actuel dans Genesis ?","Fais un bilan des donnees disponibles et explique ce que je dois surveiller.","Donne un conseil utile pour explorer la region, sans inventer de lieux."]
var phone_battery := 100.0
var phone_open := false
var phone_toggle_held := true
var phone_confirm_held := true
var phone_nav_held := false
var phone_contact := 0
var phone_question := 0
var phone_save_clock := 0.0
var phone_ui_clock := 0.0
var phone_charging := false
var phone_busy := false
var phone_notice := "Choisis ton assistant."
var phone_device: Node3D
var phone_battery_label: Label3D
var phone_battery_fill: MeshInstance3D
var phone_battery_mat: StandardMaterial3D
var phone_contact_label: Label3D
var phone_question_label: Label3D
var phone_reply_label: Label3D
var copilot_clock := 0.0""")
replace("\tbuild_vehicle_ai()\n\teye.far","\tbuild_vehicle_ai()\n\tbuild_ai_phone()\n\teye.far")
replace("func story_refresh() -> void:","""func phone_load() -> void:
	var cfg := ConfigFile.new()
	if cfg.load("user://ai_phone_v1.cfg")==OK:
		phone_battery = clampf(float(cfg.get_value("phone","battery",100.0)),0.0,100.0)
		phone_contact = clampi(int(cfg.get_value("phone","contact",0)),0,COPILOT_NAMES.size()-1)

func phone_save() -> void:
	var cfg := ConfigFile.new()
	cfg.set_value("phone","battery",phone_battery)
	cfg.set_value("phone","contact",phone_contact)
	cfg.save("user://ai_phone_v1.cfg")

func build_ai_phone() -> void:
	phone_load()
	var body := material(Color("2e3945"),0.6)
	var glass := material(Color("09131c"),0.1)
	var blue := material(Color("60ddff"),0.0,0.65)
	var muted := material(Color("283944"))
	var station_mat := material(Color("6bd8b8"),0.0,0.7)
	phone_device = Node3D.new()
	phone_device.name = "GenesisPhone"
	add_child(phone_device)
	box(phone_device,Vector3.ZERO,Vector3(0.245,0.445,0.024),body)
	box(phone_device,Vector3(0,0,0.014),Vector3(0.222,0.416,0.005),glass)
	box(phone_device,Vector3(0.126,0.092,0),Vector3(0.009,0.054,0.013),blue)
	box(phone_device,Vector3(0.126,0.015,0),Vector3(0.009,0.044,0.013),body)
	phone_battery_label = sign3d(phone_device,Vector3(0,0.184,0.024),"GENESIS | 100%",0.00055)
	phone_battery_label.font_size = 30
	box(phone_device,Vector3(0,0.155,0.021),Vector3(0.183,0.012,0.005),muted)
	phone_battery_mat = material(Color("6cffb6"),0.0,0.6)
	phone_battery_fill = box(phone_device,Vector3(0,0.155,0.025),Vector3(0.18,0.009,0.005),phone_battery_mat)
	var heading := sign3d(phone_device,Vector3(0,0.119,0.025),"AI CORE | CONTACTS",0.00056)
	heading.font_size = 30
	heading.modulate = Color("7bd9ff")
	phone_contact_label = sign3d(phone_device,Vector3(0,0.075,0.025),"ECHO",0.00095)
	phone_contact_label.font_size = 34
	phone_question_label = sign3d(phone_device,Vector3(0,0.030,0.025),"OBJECTIF ACTUEL",0.00055)
	phone_question_label.font_size = 28
	phone_reply_label = sign3d(phone_device,Vector3(0,-0.063,0.025),"",0.00048)
	phone_reply_label.font_size = 26
	phone_reply_label.outline_size = 3
	var footer := sign3d(phone_device,Vector3(0,-0.176,0.025),"Stick H/V | A : demander\\nX+Y : fermer",0.00048)
	footer.font_size = 26
	footer.modulate = Color("a6c4d2")
	phone_device.hide()
	for i in range(PHONE_STATIONS.size()):
		var pos: Vector3 = PHONE_STATIONS[i]+Vector3(2.5,0,2.0)
		box(self,pos+Vector3(0,0.46,0),Vector3(0.36,0.92,0.36),body)
		box(self,pos+Vector3(0,0.94,0),Vector3(0.38,0.05,0.38),station_mat)
		var tag := sign3d(self,pos+Vector3(0,1.3,0),"RECHARGE TELEPHONE",0.0015)
		tag.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	phone_refresh()

func phone_wrap(value: String) -> String:
	var clean := value.replace("\\n"," ").left(144)
	var lines := PackedStringArray()
	while not clean.is_empty() and lines.size()<6:
		var take := mini(25,clean.length())
		if take<clean.length():
			var cut := clean.substr(0,take).rfind(" ")
			if cut>6: take = cut
		lines.append(clean.left(take))
		clean = clean.substr(take).strip_edges()
	return "\\n".join(lines)

func phone_refresh() -> void:
	if not is_instance_valid(phone_device): return
	var ratio := clampf(phone_battery/100.0,0.0,1.0)
	var tint := Color("71ffb4") if phone_battery>=20.0 else Color("ffaf61")
	phone_battery_label.text = ("CHARGE " if phone_charging else "GENESIS | ")+str(int(ceil(phone_battery)))+"%"
	phone_battery_label.modulate = tint
	phone_battery_fill.scale.x = maxf(0.001,ratio)
	phone_battery_fill.position.x = -0.09+0.09*ratio
	phone_battery_fill.visible = ratio>0.0
	phone_battery_mat.albedo_color = tint
	phone_battery_mat.emission = tint
	phone_contact_label.text = COPILOT_NAMES[phone_contact]
	phone_question_label.text = PHONE_QUESTIONS[phone_question]
	phone_reply_label.text = phone_wrap("Batterie vide. Approche une borne." if phone_battery<=0.0 else phone_notice)

func phone_receive(text: String, role: int) -> void:
	phone_busy = false
	phone_notice = COPILOT_NAMES[clampi(role,0,5)]+": "+text
	phone_refresh()

func phone_request() -> void:
	if phone_battery<=0.0 or phone_busy: return
	if phone_question==3:
		if voice_bridge!=null and voice_bridge.phone_install():
			phone_notice = "Choisis le fichier Gemma 3 1B LiteRT."
		else:
			phone_notice = "Import indisponible sur cet appareil."
		phone_refresh()
		return
	phone_battery = maxf(0.0,phone_battery-1.0)
	# If the local model is absent, give explicit game-state facts instead of simulating a generative response.
	if voice_bridge!=null and voice_bridge.ask_phone(PHONE_PROMPTS[phone_question],phone_contact):
		phone_busy = true
		phone_notice = "AI CORE : analyse locale..."
	else:
		var active_id := vehicle_ai_id()
		if phone_question==0: phone_notice = "Bilan local : "+STORY_TITLES[story_stage]
		elif phone_question==1: phone_notice = "Bilan local : "+vehicle_ai_tip(active_id)
		else: phone_notice = "Bilan local : %d/8 lieux, %d/6 archives. Installe Gemma pour dialoguer." % [world_discovered.size(),world_archives.size()]
	phone_refresh()
	phone_save()

func phone_update(delta: float) -> bool:
	if not is_instance_valid(phone_device): return false
	var toggle: bool = left.is_button_pressed(&"ax_button") and left.is_button_pressed(&"by_button") if xr_mode else Input.is_physical_key_pressed(KEY_P)
	var confirm: bool = right.is_button_pressed(&"ax_button") if xr_mode else Input.is_physical_key_pressed(KEY_ENTER)
	var allowed: bool = net!=null and net.mode==0 and not lobby and not finished
	var stopped: bool = rig.velocity.length()<0.5 and (not flight_active or flight_exit_ready)
	if not allowed:
		phone_open = false
		phone_device.hide()
		phone_toggle_held = toggle
		phone_confirm_held = confirm
		return false
	phone_charging = false
	if not flight_active and car_id<0 and mech_id<0:
		for pos in PHONE_STATIONS:
			if rig.global_position.distance_to(Vector3(pos)+Vector3(2.5,0,2.0))<3.0:
				phone_charging = true
				break
	phone_battery = clampf(phone_battery+delta*(4.0 if phone_charging else (-0.12 if phone_open else -0.006)),0.0,100.0)
	phone_save_clock += delta
	if phone_save_clock>=15.0:
		phone_save_clock = 0.0
		phone_save()
	if toggle and not phone_toggle_held:
		if phone_open or stopped:
			phone_open = not phone_open
			phone_device.visible = phone_open
			phone_nav_held = true
			phone_confirm_held = confirm
			if phone_open:
				phone_device.global_transform = eye.global_transform.orthonormalized()
				phone_device.global_position += eye.global_basis * Vector3(-0.15,-0.08,-0.67)
				if ally!=null: ally.menu = false
			phone_refresh()
			phone_save()
	phone_toggle_held = toggle
	if not phone_open:
		phone_confirm_held = confirm
		return false
	rig.velocity = Vector3.ZERO
	var axis: Vector2 = left.get_vector2(&"primary") if xr_mode else Vector2(float(Input.is_physical_key_pressed(KEY_RIGHT))-float(Input.is_physical_key_pressed(KEY_LEFT)),float(Input.is_physical_key_pressed(KEY_UP))-float(Input.is_physical_key_pressed(KEY_DOWN)))
	if not phone_busy and phone_battery>0.0 and axis.length()>0.6 and not phone_nav_held:
		if absf(axis.x)>absf(axis.y):
			phone_contact = posmod(phone_contact+int(signf(axis.x)),COPILOT_NAMES.size())
		else:
			phone_question = posmod(phone_question-int(signf(axis.y)),PHONE_QUESTIONS.size())
		phone_nav_held = true
		phone_refresh()
	elif axis.length()<0.25: phone_nav_held = false
	if confirm and not phone_confirm_held: phone_request()
	phone_confirm_held = confirm
	mech_a_held = confirm
	car_button_held = confirm
	flight_a_held = confirm
	phone_ui_clock += delta
	if phone_ui_clock>=0.2:
		phone_ui_clock = 0.0
		phone_refresh()
	return true

func story_refresh() -> void:""")
replace("\tvehicle_ai_tick(delta)\n","\tif phone_update(delta): return\n\tvehicle_ai_tick(delta)\n")
replace("\tif choice == 4:\n\t\tvoice_bridge = preload","\tif choice in [0,4]:\n\t\tvoice_bridge = preload")
p.write_text(s)
# Dedicated, user-triggered text queries share the existing single worker and local model.
java=base/"native_voice/src/main/java/com/ironsector/echo/EchoVoice.java"
j=java.read_text()
anchor="    @UsedByGodot public boolean coreImporting() { return importing; }"
assert j.count(anchor)==1
j=j.replace(anchor,anchor+'''
    @UsedByGodot public synchronized boolean askText(String question, String gameContext) {
        if (busy || importing || question == null || question.isEmpty() || question.length()>500 || gameContext == null) return false;
        busy = true;
        final String ctx = gameContext.substring(0, Math.min(350, gameContext.length()));
        worker.execute(() -> {
            String answer;
            try { answer = brain().answer(question,ctx); }
            catch (Exception | LinkageError e) { answer = "AI CORE indisponible."; }
            result.set("phone:"+answer);
            busy = false;
        });
        return true;
    }
    @UsedByGodot public synchronized boolean phoneInstall() {
        if (busy || importing) return false;
        chooseCoreModel();
        return true;
    }
''',1)
java.write_text(j)
bridge=base/"voice_bridge.gd"
b=bridge.read_text()
anchor="func _process(_delta: float) -> void:"
assert b.count(anchor)==1
b=b.replace(anchor,'''func ask_phone(question: String, role: int) -> bool:
	if engine == null or busy or engine.coreImporting(): return false
	var actual: String = game.vehicle_ai_context()
	# The selected persona receives actual vehicle context, never a fictional remote vehicle state.
	var context := "ROLE=%d| Telephone, vehicule actif : " % role + actual
	request_role = role
	busy = engine.askText(question,context)
	return busy

func phone_install() -> bool:
	return engine != null and not busy and not engine.coreImporting() and engine.phoneInstall()

'''+anchor,1)
anchor='if result.begins_with("chat:"):'
assert b.count(anchor)==1
b=b.replace(anchor,'''if result.begins_with("phone:"):
				game.phone_receive(result.substr(6),request_role)
			elif result.begins_with("chat:"):''',1)
bridge.write_text(b)
ally=base/"ally.gd"
b=ally.read_text()
anchor="\tif game.xr_mode:\n\t\tvar button: bool"
assert b.count(anchor)==1
b=b.replace(anchor,'''	if game.phone_open:
		menu = false
		if game.xr_mode: last_grip = game.right.is_button_pressed(&"ax_button")
		return
'''+anchor,1)
ally.write_text(b)
test=base/"check_startup.gd"
t=test.read_text()
anchor='\tprint("STARTUP TEST OK: world, player, network, locker and starter inventory")'
assert t.count(anchor)==1
t=t.replace(anchor,'''	var device = world.get("phone_device")
	var battery_label = world.get("phone_battery_label")
	if not is_instance_valid(device) or not is_instance_valid(battery_label) or device.visible:
		push_error("PHONE TEST: missing phone or initial state")
		quit(1)
		return
	world.set("phone_battery",37.0)
	world.call("phone_refresh")
	if not battery_label.text.contains("37%"):
		push_error("PHONE TEST: percentage mismatch")
		quit(1)
		return
	world.set("phone_battery",0.0)
	world.call("phone_refresh")
	if world.get("phone_battery_fill").visible:
		push_error("PHONE TEST: empty battery bar visible")
		quit(1)
		return
	world.set("phone_battery",100.0)
	world.call("phone_refresh")
	print("PHONE TEST OK: 3D phone, contact UI, 37% and empty battery display")
'''+anchor,1)
test.write_text(t)
print("AI PHONE: six contacts, preset text questions via local Gemma, 3 charging stations, saved battery and 3D display")
