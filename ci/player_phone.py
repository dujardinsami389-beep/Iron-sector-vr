from pathlib import Path
base=Path("game")
p=base/"coop.gd"
s=p.read_text()
def replace(old,new):
    global s
    if s.count(old)!=1: raise RuntimeError("Player phone anchor: "+repr(old[:100]))
    s=s.replace(old,new,1)
replace("var hit_times := {}","""var hit_times := {}
var phone_directory: Dictionary = {}
var phone_counter := 0
var phone_pairs: Dictionary = {}
var phone_pending: Dictionary = {}
var phone_deadline: Dictionary = {}
var phone_limits: Dictionary = {}
var phone_inbox: Array[String] = []
var phone_remote := 0
var phone_call_state := "LIBRE"
var phone_feedback := ""
var phone_unread := 0

func phone_join(id: int) -> void:
	if not multiplayer.is_server() or not connected: return
	if not phone_directory.has(id):
		phone_counter += 1
		phone_directory[id] = "IS-%06d" % phone_counter
	phone_publish()

func phone_publish() -> void:
	if not multiplayer.is_server(): return
	for id in multiplayer.get_peers():
		phone_book.rpc_id(id,phone_directory)

@rpc("authority","call_remote","reliable")
func phone_book(book: Dictionary) -> void:
	phone_directory = book.duplicate()

func phone_number(id: int) -> String:
	return str(phone_directory.get(id,"---"))

func phone_contacts() -> Array[int]:
	var out: Array[int] = []
	for id in phone_directory.keys():
		if int(id)!=multiplayer.get_unique_id(): out.append(int(id))
	out.sort()
	return out

func phone_event(id: int, kind: String, other: int, body: String) -> void:
	if id==1: phone_receive(kind,other,body)
	elif multiplayer.get_peers().has(id): phone_notify.rpc_id(id,kind,other,body)

@rpc("authority","call_remote","reliable")
func phone_notify(kind: String, other: int, body: String) -> void:
	phone_receive(kind,other,body)

func phone_receive(kind: String, other: int, body: String) -> void:
	match kind:
		"sms":
			phone_inbox.append(phone_number(other)+": "+body)
			if phone_inbox.size()>30: phone_inbox.pop_front()
			phone_unread += 1
			phone_feedback = "Nouveau SMS de "+phone_number(other)
		"ring":
			phone_remote = other
			phone_call_state = "ENTRANT"
			phone_feedback = "Appel de "+phone_number(other)
		"dial":
			phone_remote = other
			phone_call_state = "SORTANT"
			phone_feedback = "Appel vers "+phone_number(other)
		"active":
			phone_remote = other
			phone_call_state = "EN LIGNE"
			phone_feedback = "Maintiens Y pour parler"
		"end":
			phone_remote = 0
			phone_call_state = "LIBRE"
			phone_feedback = body
		"info": phone_feedback = body

func phone_busy_peer(id: int) -> bool:
	return phone_pairs.has(id) or phone_pending.has(id)

func phone_end(id: int, reason: String) -> void:
	var other := int(phone_pairs.get(id,phone_pending.get(id,0)))
	phone_pairs.erase(id)
	phone_pending.erase(id)
	phone_deadline.erase(id)
	if other!=0:
		phone_pairs.erase(other)
		phone_pending.erase(other)
		phone_deadline.erase(other)
		phone_event(other,"end",id,reason)
	phone_event(id,"end",other,reason)

func phone_command(action: String, target: int, body: String = "") -> void:
	if not connected: return
	if multiplayer.is_server(): phone_handle(1,action,target,body)
	else: phone_request.rpc_id(1,action,target,body)

@rpc("any_peer","call_remote","reliable")
func phone_request(action: String, target: int, body: String) -> void:
	if not multiplayer.is_server(): return
	phone_handle(multiplayer.get_remote_sender_id(),action,target,body)

func phone_handle(sender: int, action: String, target: int, body: String) -> void:
	if not multiplayer.is_server() or not connected or not phone_directory.has(sender): return
	var now := Time.get_ticks_msec()
	if now-int(phone_limits.get(sender,-1000))<400: return
	phone_limits[sender] = now
	if action=="hangup":
		phone_end(sender,"Appel termine")
		return
	if action=="accept":
		var caller := int(phone_pending.get(sender,0))
		# Only the callee can accept; its deadline is marked negative.
		if caller==0 or int(phone_deadline.get(sender,0))>=0: return
		phone_pending.erase(sender)
		phone_pending.erase(caller)
		phone_deadline.erase(sender)
		phone_deadline.erase(caller)
		phone_pairs[sender] = caller
		phone_pairs[caller] = sender
		phone_event(sender,"active",caller,"")
		phone_event(caller,"active",sender,"")
		return
	if sender==target or not phone_directory.has(target): return
	if action=="sms":
		var clean := body.strip_edges().left(160).replace("\\n"," ")
		if clean.is_empty(): return
		phone_event(target,"sms",sender,clean)
		phone_event(sender,"info",target,"SMS remis a "+phone_number(target))
	elif action=="call":
		if phone_busy_peer(sender) or phone_busy_peer(target):
			phone_event(sender,"info",target,"Correspondant occupe")
			return
		phone_pending[sender] = target
		phone_pending[target] = sender
		phone_deadline[sender] = now+30000
		phone_deadline[target] = -(now+30000)
		phone_event(sender,"dial",target,"")
		phone_event(target,"ring",sender,"")

func phone_timeouts() -> void:
	if not multiplayer.is_server(): return
	var now := Time.get_ticks_msec()
	for id in phone_deadline.keys():
		if int(phone_deadline.get(id,0))>0 and now>int(phone_deadline[id]):
			phone_end(int(id),"Sans reponse")

func phone_send_audio(pcm: PackedByteArray) -> void:
	if multiplayer.is_server(): phone_relay_audio(1,pcm)
	else: phone_audio_up.rpc_id(1,pcm)

@rpc("any_peer","call_remote","unreliable",3)
func phone_audio_up(pcm: PackedByteArray) -> void:
	if multiplayer.is_server(): phone_relay_audio(multiplayer.get_remote_sender_id(),pcm)

func phone_relay_audio(sender: int, pcm: PackedByteArray) -> void:
	if pcm.size()>1920 or pcm.size()%2!=0: return
	var target := int(phone_pairs.get(sender,0))
	if target==0 or int(phone_pairs.get(target,0))!=sender: return
	if target==1: phone_audio_play(sender,pcm)
	elif multiplayer.get_peers().has(target): phone_audio_down.rpc_id(target,sender,pcm)

@rpc("authority","call_remote","unreliable",3)
func phone_audio_down(sender: int, pcm: PackedByteArray) -> void:
	phone_audio_play(sender,pcm)

func phone_audio_play(sender: int, pcm: PackedByteArray) -> void:
	if phone_call_state!="EN LIGNE" or phone_remote!=sender: return
	play_peer_audio(sender,pcm)

func phone_reset() -> void:
	phone_directory.clear()
	phone_pairs.clear()
	phone_pending.clear()
	phone_deadline.clear()
	phone_limits.clear()
	phone_inbox.clear()
	phone_counter = 0
	phone_unread = 0
	phone_remote = 0
	phone_call_state = "LIBRE"
	phone_feedback = String()""")
replace("\tmultiplayer.peer_disconnected.connect(_remove_peer)","\tmultiplayer.peer_disconnected.connect(_remove_peer)\n\tmultiplayer.peer_connected.connect(phone_join)")
replace('\t\tmessage = "COOP / HOTE"','\t\tmessage = "COOP / HOTE"\n\t\tphone_join(1)')
replace("\tconnected = false\n\twaiting = false\n\tfor id in avatars.keys()","\tconnected = false\n\twaiting = false\n\tphone_reset()\n\tfor id in avatars.keys()")
replace("\t_voice_tick(delta)\n","\tphone_timeouts()\n\t_voice_tick(delta)\n")
replace("\towner_badges.erase(id)","\tif connected and multiplayer.is_server():\n\t\tif phone_busy_peer(id): phone_end(id,\"Joueur deconnecte\")\n\t\tphone_directory.erase(id)\n\t\tphone_limits.erase(id)\n\t\tphone_publish()\n\towner_badges.erase(id)")
replace('\tif mute_key and not last_mute: voice_muted = not voice_muted','\tif game.phone_open or (mute_key and pressed):\n\t\tpressed = phone_call_state=="EN LIGNE" and pressed and not mute_key and game.phone_battery>0.0\n\t\tmute_key = false\n\tif mute_key and not last_mute: voice_muted = not voice_muted')
replace('\tif connected and n > 0 and not multiplayer.get_peers().is_empty(): voice.rpc(pcm)','''	if connected and n > 0 and not multiplayer.get_peers().is_empty():
		if phone_call_state=="EN LIGNE":
			if game.phone_battery>0.0: phone_send_audio(pcm)
		elif not game.phone_open and phone_call_state=="LIBRE": voice.rpc(pcm)''')
replace('\tvar id := multiplayer.get_remote_sender_id()\n\tif not speakers.has(id):','''	var id := multiplayer.get_remote_sender_id()
	if phone_call_state=="EN LIGNE": return
	play_peer_audio(id,pcm)

func play_peer_audio(id: int, pcm: PackedByteArray) -> void:
	if voice_muted or pcm.size()>1920 or pcm.size()%2!=0: return
	if not speakers.has(id):''')
p.write_text(s)
# Extend the existing phone in LAN mode without changing the AI app in solo.
p=base/"main.gd"
s=p.read_text()
replace("var phone_contact := 0","""const SOCIAL_ACTIONS := ["APPELER","ACCEPTER","RACCROCHER / REFUSER","SMS : SALUT","SMS : REJOINS-MOI","SMS : BESOIN D'AIDE","SMS : BIEN RECU","SMS RECUS","ECRIRE SMS"]
const SMS_CHARS := " ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789.,!?-"
var sms_edit := false
var sms_draft := ""
var sms_key := 0
var sms_inbox_index := 0
var phone_social_index := 0
var phone_social_action := 0
var phone_contact := 0""")
replace('var allowed: bool = net!=null and net.mode==0 and not lobby and not finished','var allowed: bool = net!=null and (net.mode==0 or net.connected) and not lobby and not finished')
replace('\tphone_contact_label.text = COPILOT_NAMES[phone_contact]','''	if net!=null and net.connected:
		var contacts: Array[int] = net.phone_contacts()
		var target := contacts[posmod(phone_social_index,contacts.size())] if not contacts.is_empty() else 0
		phone_contact_label.text = "MOI "+net.phone_number(multiplayer.get_unique_id())
		phone_question_label.text = SOCIAL_ACTIONS[phone_social_action]
		if sms_edit:
			phone_question_label.text = "SMS | "+net.phone_number(target)
			var key: String = SMS_CHARS.substr(sms_key,1) if sms_key<SMS_CHARS.length() else ["EFFACER","ENVOYER","ANNULER"][sms_key-SMS_CHARS.length()]
			phone_reply_label.text = phone_wrap(sms_draft.left(100)+"\\n["+key+"] A : valider")
			return
		var info: String = "Vers "+net.phone_number(target)+" | "+net.phone_call_state
		if net.phone_call_state!="LIBRE": info = net.phone_call_state+" "+net.phone_number(net.phone_remote)
		if phone_social_action==7 and not net.phone_inbox.is_empty(): info += "\\n"+str(net.phone_inbox[clampi(net.phone_inbox.size()-1-sms_inbox_index,0,net.phone_inbox.size()-1)])
		else: info += "\\n"+net.phone_feedback
		info += "\\nSMS non lus : "+str(net.phone_unread)
		phone_reply_label.text = phone_wrap("Batterie vide. Recharge." if phone_battery<=0.0 else info)
		return
	phone_contact_label.text = COPILOT_NAMES[phone_contact]''')
replace('\tif phone_battery<=0.0 or phone_busy: return','''	if net!=null and net.connected:
		if phone_social_action==2: net.phone_command("hangup",0)
		if phone_battery<=0.0: return
		var contacts: Array[int] = net.phone_contacts()
		var target := contacts[posmod(phone_social_index,contacts.size())] if not contacts.is_empty() else 0
		if sms_edit:
			if sms_key<SMS_CHARS.length():
				if sms_draft.length()<120: sms_draft += SMS_CHARS.substr(sms_key,1)
			elif sms_key==SMS_CHARS.length():
				sms_draft = sms_draft.left(maxi(0,sms_draft.length()-1))
			elif sms_key==SMS_CHARS.length()+1:
				if target!=0 and not sms_draft.strip_edges().is_empty():
					net.phone_command("sms",target,sms_draft)
					sms_draft = ""
					sms_edit = false
					phone_battery = maxf(0.0,phone_battery-0.2)
			else: sms_edit = false
			phone_refresh()
			return
		match phone_social_action:
			0: net.phone_command("call",target)
			1: net.phone_command("accept",0)
			3,4,5,6:
				net.phone_command("sms",target,["Salut !","Rejoins-moi.","J'ai besoin d'aide.","Bien recu."][phone_social_action-3])
				phone_battery = maxf(0.0,phone_battery-0.2)
			7: net.phone_unread = 0
			8:
				sms_edit = true
				sms_key = 0
		phone_refresh()
		return
	if phone_battery<=0.0 or phone_busy: return''')
replace('\t\tif absf(axis.x)>absf(axis.y):\n\t\t\tphone_contact =','''		if net.connected:
			var contacts: Array[int] = net.phone_contacts()
			if sms_edit:
				var step := int(signf(axis.x)) if absf(axis.x)>absf(axis.y) else -8*int(signf(axis.y))
				sms_key = posmod(sms_key+step,SMS_CHARS.length()+3)
			elif phone_social_action==7 and absf(axis.x)>absf(axis.y):
				sms_inbox_index = clampi(sms_inbox_index+int(signf(axis.x)),0,maxi(0,net.phone_inbox.size()-1))
			elif absf(axis.x)>absf(axis.y): phone_social_index = posmod(phone_social_index+int(signf(axis.x)),maxi(1,contacts.size()))
			else: phone_social_action = posmod(phone_social_action-int(signf(axis.y)),SOCIAL_ACTIONS.size())
		elif absf(axis.x)>absf(axis.y):
			phone_contact =''')
replace('\tphone_save_clock += delta','''	if net.connected and net.phone_call_state=="EN LIGNE":
		phone_battery = maxf(0.0,phone_battery-delta*0.08)
		if phone_battery<=0.0: net.phone_command("hangup",0)
	phone_save_clock += delta''')
replace('\tif not phone_open:\n\t\tphone_confirm_held = confirm','''	if not phone_open:
		phone_confirm_held = confirm''')
# Use existing HUD for incoming notifications when the handset is closed.
replace('\tif not city_hint.is_empty() and not flight_active: t += "\\n" + city_hint','''	if net!=null and net.connected:
		t += "\\nTEL "+net.phone_number(multiplayer.get_unique_id())+" | SMS "+str(net.phone_unread)
		if net.phone_call_state!="LIBRE": t += " | "+net.phone_call_state
	if not city_hint.is_empty() and not flight_active: t += "\\n" + city_hint''')
p.write_text(s)
test=base/"check_startup.gd"
t=test.read_text()
anchor='\tprint("STARTUP TEST OK: world, player, network, locker and starter inventory")'
assert t.count(anchor)==1
t=t.replace(anchor,'''	var network = world.get("net")
	if not network.has_method("phone_command") or not network.has_method("phone_relay_audio"):
		push_error("SOCIAL PHONE TEST: network service missing")
		quit(1)
		return
	if network.call("phone_number",999)!="---":
		push_error("SOCIAL PHONE TEST: unknown number")
		quit(1)
		return
	print("SOCIAL PHONE TEST OK: phone network API exists; multi-peer test required")
'''+anchor,1)
test.write_text(t)
print("PLAYER PHONE: host-assigned session numbers, 4 preset SMS and custom text composer, call consent, targeted audio relay and bounded inbox; trusted LAN only")
