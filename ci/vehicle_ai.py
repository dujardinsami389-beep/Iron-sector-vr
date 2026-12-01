from pathlib import Path
base=Path("game")
p=base/"main.gd"
s=p.read_text()
def replace(old,new):
    global s
    if s.count(old)!=1: raise RuntimeError("Vehicle AI anchor: "+repr(old[:100]))
    s=s.replace(old,new,1)
replace("var story_stage := 0","""const COPILOT_NAMES := ["ECHO","NOVA","ATLAS","APEX","VEGA","SKY"]
const COPILOT_ROLES := ["ASSISTANT","SCOUT","TITAN","SPORT","GT","AVIATION"]
var copilots: Array[Label3D] = []
var copilot_clock := 0.0
var copilot_last_reply := ""
var copilot_reply_role := 0
var copilot_reply_time := 0.0
var story_stage := 0""")
replace("\tbuild_world_content()\n\teye.far","\tbuild_world_content()\n\tbuild_vehicle_ai()\n\teye.far")
replace("func story_refresh() -> void:","""func vehicle_ai_id() -> int:
	if flight_active: return 5
	if mech_id>=0: return 1+clampi(mech_id,0,1)
	if car_id>=0:
		return 4 if car_names[car_id].to_lower().contains("lamborghini") else 3
	return 0

func vehicle_ai_context() -> String:
	var id := vehicle_ai_id()
	var energy := 100
	if mech_id>=0: energy = int(mech_charge[mech_id])
	elif car_id>=0: energy = int(car_energy[car_id])
	var altitude := int(rig.global_position.y)
	var speed := int(flight_speed*3.6) if flight_active else int(rig.velocity.length()*3.6)
	var objective: String = STORY_TITLES[story_stage]
	return "ROLE=%d|%s | Vitesse %d km/h | Energie %s | Altitude %d m | Objectif %s | Archives %d/6" % [id,COPILOT_NAMES[id],speed,"non mesuree" if flight_active else str(energy)+"%",altitude,objective,world_archives.size()]

func vehicle_ai_tip(id: int) -> String:
	if id==1 or id==2:
		if mech_id<0: return "SYSTEMES EN VEILLE"
		if mech_charge[mech_id]<=5: return "ENERGIE CRITIQUE | RECHARGE"
		if mech_charge[mech_id]<20: return "BATTERIE FAIBLE | BORNE"
		return "MOBILITE ACTIVE" if rig.velocity.length()>0.2 else "SYSTEMES OPERATIONNELS"
	if id==3 or id==4:
		if car_id<0: return "SYSTEMES EN VEILLE"
		if car_energy[car_id]<20: return "RECHARGE CONSEILLEE"
		if world_delivery_id>=0: return "LIVRAISON | %ds" % int(ceil(world_delivery_left))
		return "CONDUITE LIBRE"
	if id==5:
		if not flight_active: return "PREVOL | EN VEILLE"
		if flight_exit_ready: return "ARRET | SORTIE AUTORISEE"
		if rig.global_position.y<2.0: return "PISTE | DECOLLAGE"
		if rig.global_position.y>130.0: return "ALTITUDE MAX PROCHE"
		return "CAP GENESIS | VOL LIBRE"
	return "OBJECTIF : "+STORY_TITLES[story_stage]

func build_vehicle_ai() -> void:
	var mech_label := sign3d(mech_cockpit,Vector3(0,1.28,-1.03),"NOVA / ATLAS",0.00105)
	var car_label_ai := sign3d(car_dash,Vector3(0,1.23,-0.75),"APEX / VEGA",0.00105)
	var sky_label := sign3d(flight_cockpit,Vector3(0,1.24,-0.73),"SKY",0.0011)
	copilots = [mech_label,car_label_ai,sky_label]
	for label in copilots:
		label.modulate = Color("82e7e0")

func vehicle_ai_receive(reply: String, role: int) -> void:
	copilot_last_reply = reply.left(180)
	copilot_reply_role = clampi(role,0,5)
	copilot_reply_time = 15.0

func vehicle_ai_tick(delta: float) -> void:
	if copilots.size()!=3: return
	copilot_reply_time = maxf(0.0,copilot_reply_time-delta)
	copilot_clock += delta
	if copilot_clock<0.25: return
	copilot_clock = 0.0
	var id := vehicle_ai_id()
	if id==0: return
	var index := 0 if id<=2 else (1 if id<=4 else 2)
	var message := vehicle_ai_tip(id)
	if copilot_reply_role==id and copilot_reply_time>0.0:
		message = copilot_last_reply.left(72)
	copilots[index].text = COPILOT_NAMES[id]+" | "+COPILOT_ROLES[id]+"\\n"+message

func story_refresh() -> void:""")
replace("\tif update_flight(delta): return","\tvehicle_ai_tick(delta)\n\tif update_flight(delta): return")
p.write_text(s)
# The role is an internal numeric selector, never a free-form instruction.
brain=base/"native_voice/src/main/java/com/ironsector/echo/CoreBrain.kt"
k=brain.read_text()
def kreplace(old,new):
    global k
    if k.count(old)!=1: raise RuntimeError("Brain anchor: "+repr(old[:100]))
    k=k.replace(old,new,1)
kreplace("    private var turns = 0","""    private var turns = 0
    private var activeRole = -1
    private val roles = listOf(
        "ECHO, assistant general, calme et cooperatif",
        "NOVA, copilote Scout X1, rapide, conseille la mobilite et la recharge",
        "ATLAS, copilote Titan X2, protecteur, surveille les systemes",
        "APEX, assistant Porsche, precis, conseille les trajets et l'energie",
        "VEGA, assistant Lamborghini, dynamique, conseille la conduite et les livraisons",
        "SKY, copilote avion, methodique, explique altitude, piste et exploration"
    )""")
kreplace("            if (conversation == null || turns >= 5) {","""            val role = Regex("^ROLE=([0-5])\\\\|").find(context)?.groupValues?.get(1)?.toIntOrNull() ?: 0
            if (conversation == null || turns >= 5 || activeRole != role) {
                activeRole = role""")
kreplace("Tu es ECHO, robot allie du jeu fictif IRON SECTOR VR, propulse par AI CORE JARVIS 2.0.","Tu es \"+roles[role]+\", dans le jeu fictif IRON SECTOR VR, propulse par AI CORE JARVIS 2.0.")
brain.write_text(k)
bridge=base/"voice_bridge.gd"
b=bridge.read_text()
old='engine.setGameContext("Vie %d | Energie %d | Credits %d | Mecha %d" % [game.hp,game.ammo,game.city_reward,game.mech_id])'
assert b.count(old)==1
b=b.replace("var busy := false","var busy := false\nvar request_role := 0",1)
b=b.replace(old,"request_role = game.vehicle_ai_id()\n\tengine.setGameContext(game.vehicle_ai_context())",1)
old='game.ally.reply = "AI CORE / ECHO : " + result.substr(5)'
assert b.count(old)==1
b=b.replace(old,'game.ally.reply = game.COPILOT_NAMES[request_role]+" : "+result.substr(5)\n\t\t\t\tgame.vehicle_ai_receive(result.substr(5),request_role)',1)
bridge.write_text(b)
test=base/"check_startup.gd"
t=test.read_text()
anchor='\tprint("STARTUP TEST OK: world, player, network, locker and starter inventory")'
assert t.count(anchor)==1
t=t.replace(anchor,'''	if world.get("copilots").size()!=3 or world.call("vehicle_ai_id")!=0:
		push_error("VEHICLE AI TEST: cockpit displays missing")
		quit(1)
		return
	for i in [0,1]:
		world.set("mech_id",i)
		if world.call("vehicle_ai_id")!=i+1:
			push_error("VEHICLE AI TEST: mech identity mismatch")
			quit(1)
			return
	world.set("mech_id",-1)
	world.set("flight_active",true)
	if world.call("vehicle_ai_id")!=5:
		push_error("VEHICLE AI TEST: aircraft identity mismatch")
		quit(1)
		return
	world.set("flight_active",false)
	print("VEHICLE AI TEST OK: contextual copilots and identity switching")
'''+anchor,1)
test.write_text(t)
print("VEHICLE AI: NOVA, ATLAS, APEX, VEGA, SKY; shared local Gemma with role-specific conversations and offline telemetry")
