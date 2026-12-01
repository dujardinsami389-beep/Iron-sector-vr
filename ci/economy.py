from pathlib import Path
p=Path("game/main.gd")
s=p.read_text()
def replace(old,new):
    global s
    if s.count(old)!=1: raise RuntimeError("Economy anchor: "+repr(old[:100]))
    s=s.replace(old,new,1)
replace("var phone_question := 0","""var phone_question := 0
const PAY_START := 1000
const PAY_CAP := 100000000
const PAY_PRICES := [250,150,50]
const PAY_NAMES := ["Recharge mecha","Recharge voiture","Recharge telephone"]
const PAY_STATION := Vector3(12,0,-260)
var pay_balance := PAY_START
var pay_history: Array[String] = []
var pay_card_locked := false
var pay_choice := 0
var pay_history_index := 0
var pay_card_visual: Node3D
var pay_notice := "GENESIS PAY"
var pay_portrait: Node3D
var pay_loaded := false""")
replace('const PHONE_QUESTIONS := ["Objectif actuel","Bilan des systemes","Conseil d\'exploration","Installer Gemma"]','const PHONE_QUESTIONS := ["Objectif actuel","Bilan des systemes","Conseil d\'exploration","Installer Gemma","Genesis Pay"]')
replace("func story_refresh() -> void:","""func pay_save() -> void:
	var cfg := ConfigFile.new()
	cfg.set_value("wallet","balance",pay_balance)
	cfg.set_value("wallet","locked",pay_card_locked)
	cfg.set_value("wallet","history",pay_history)
	cfg.save("user://genesis_wallet_v1.cfg")

func pay_load() -> void:
	if pay_loaded: return
	pay_loaded = true
	var cfg := ConfigFile.new()
	if cfg.load("user://genesis_wallet_v1.cfg")==OK:
		pay_balance = clampi(int(cfg.get_value("wallet","balance",PAY_START)),0,PAY_CAP)
		pay_card_locked = bool(cfg.get_value("wallet","locked",false))
		var saved: Variant = cfg.get_value("wallet","history",[])
		if saved is Array:
			for item in saved:
				if item is String and pay_history.size()<12: pay_history.append(item.left(64))
	else:
		pay_balance = PAY_START+world_bonus
		pay_history.append("+1000 | CAPITAL INITIAL")
		if world_bonus>0: pay_history.append("+%d | EXPLORATION" % world_bonus)
		pay_save()

func pay_transaction(amount: int, reason: String) -> bool:
	if not pay_loaded: pay_load()
	if amount==0 or abs(amount)>PAY_CAP: return false
	if amount<0 and (pay_card_locked or pay_balance+amount<0): return false
	var next := clampi(pay_balance+amount,0,PAY_CAP)
	if next==pay_balance: return false
	var actual := next-pay_balance
	pay_balance = next
	pay_history.push_front(("%+d" % actual)+" | "+reason)
	while pay_history.size()>12: pay_history.pop_back()
	pay_save()
	return true

func pay_build() -> void:
	pay_load()
	pay_portrait = Node3D.new()
	pay_portrait.name = "WalletAvatarPortrait"
	phone_device.add_child(pay_portrait)
	pay_portrait.position = Vector3(-0.078,0.076,0.039)
	# A stylized in-game avatar, not a photograph or biometric identifier.
	var face := MeshInstance3D.new()
	var shape := SphereMesh.new()
	shape.radius = 0.015
	shape.height = 0.030
	shape.radial_segments = 12
	shape.rings = 6
	face.mesh = shape
	face.material_override = material(Color("8eb4c9"),0.15)
	face.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	pay_portrait.add_child(face)
	var visor := box(pay_portrait,Vector3(0,0.003,0.013),Vector3(0.026,0.008,0.004),material(Color("223547")))
	box(pay_portrait,Vector3(0,-0.024,0),Vector3(0.040,0.014,0.016),material(Color("40596b")))
	pay_portrait.hide()
	pay_card_visual = Node3D.new()
	pay_card_visual.name = "GenesisVirtualCard"
	phone_device.add_child(pay_card_visual)
	box(pay_card_visual,Vector3(0,0.055,0.018),Vector3(0.208,0.086,0.003),material(Color("173b50"),0.30))
	box(pay_card_visual,Vector3(0.081,0.078,0.021),Vector3(0.019,0.013,0.002),material(Color("c6aa64"),0.55))
	pay_card_visual.hide()
	var tag := sign3d(self,PAY_STATION+Vector3(0,2.7,0),"GENESIS PAY | SERVICES",0.002)
	tag.billboard = BaseMaterial3D.BILLBOARD_ENABLED

func pay_screen() -> bool:
	return phone_question==4 and net!=null and net.mode==0

func pay_refresh() -> void:
	phone_contact_label.text = "%d CR" % pay_balance
	phone_contact_label.modulate = Color("7dffb7")
	phone_question_label.text = "CARTE GENESIS | "+("BLOQUEE" if pay_card_locked else "ACTIVE")
	var actions: Array[String] = ["A : transaction suivante","A : verrouiller / deverrouiller","A : "+PAY_NAMES[0]+" 250 CR","A : "+PAY_NAMES[1]+" 150 CR","A : "+PAY_NAMES[2]+" 50 CR"]
	var history: String = pay_history[posmod(pay_history_index,pay_history.size())] if not pay_history.is_empty() else "Aucune transaction"
	phone_reply_label.text = phone_wrap(actions[pay_choice]+"\\n"+pay_notice+"\\n"+history)
	if phone_battery<=0.0: phone_reply_label.text = "Batterie vide."
	pay_portrait.visible = phone_battery>0.0
	pay_card_visual.visible = phone_battery>0.0

func pay_action() -> void:
	if phone_battery<=0.0: return
	if pay_choice==0:
		pay_history_index = posmod(pay_history_index+1,maxi(1,pay_history.size()))
		pay_refresh()
		return
	if pay_choice==1:
		pay_card_locked = not pay_card_locked
		pay_notice = "Carte verrouillee" if pay_card_locked else "Carte deverrouillee"
		pay_save()
		pay_refresh()
		return
	if net.mode!=0:
		pay_notice = "Services solo uniquement"
	elif rig.global_position.distance_to(PAY_STATION)>8.0:
		pay_notice = "Rejoins la station service"
	else:
		var item := pay_choice-2
		var valid := false
		if item==0 and mech_id>=0: valid = mech_charge[mech_id]<100.0
		elif item==1 and car_id>=0: valid = car_energy[car_id]<100.0
		elif item==2: valid = phone_battery<100.0
		if not valid: pay_notice = "Aucun besoin de recharge"
		elif pay_transaction(-PAY_PRICES[item],PAY_NAMES[item]):
			if item==0: mech_charge[mech_id] = 100.0
			elif item==1: car_energy[car_id] = 100.0
			else:
				phone_battery = 100.0
				phone_save()
			pay_notice = "Paiement accepte"
		else: pay_notice = "Carte bloquee ou solde insuffisant"
	pay_refresh()

func story_refresh() -> void:""")
replace("\tbuild_ai_phone()\n","\tbuild_ai_phone()\n\tpay_build()\n")
replace("\tphone_battery_fill.visible = ratio>0.0","\tphone_battery_fill.visible = ratio>0.0\n\tif is_instance_valid(pay_portrait):\n\t\tpay_portrait.hide()\n\t\tpay_card_visual.hide()\n\t\tphone_contact_label.modulate = Color.WHITE\n\t\tif pay_screen():\n\t\t\tpay_refresh()\n\t\t\treturn")
replace("\tif phone_question==3:","\tif phone_question==4:\n\t\tpay_action()\n\t\treturn\n\tif phone_question==3:")
replace("\t\t\tphone_contact = posmod(phone_contact+int(signf(axis.x)),COPILOT_NAMES.size())","\t\t\tif pay_screen(): pay_choice = posmod(pay_choice+int(signf(axis.x)),5)\n\t\t\telse: phone_contact = posmod(phone_contact+int(signf(axis.x)),COPILOT_NAMES.size())")
for amount,reason in [(500,"LIVRAISON"),(750,"CONTRAT")]:
    old="city_reward += "+str(amount)
    assert s.count(old)==1
    i=s.index(old)
    indent=s[s.rfind("\n",0,i)+1:i]
    s=s.replace(old,old+"\n"+indent+"pay_transaction("+str(amount)+',"'+reason+'")',1)
for amount,reason in [(100,"DECOUVERTE"),(150,"ARCHIVE"),(400,"LIVRAISON"),(600,"VOL")]:
    old="world_bonus += "+str(amount)
    assert s.count(old)==1
    # Match the actual indentation, preserving the existing reward block.
    i=s.index(old)
    indent=s[s.rfind("\n",0,i)+1:i]
    s=s.replace(old,old+"\n"+indent+"pay_transaction("+str(amount)+',\"'+reason+'\")',1)
replace('\t\tt += "\\nGENESIS : "+STORY_TITLES[story_stage]+"\\n"+world_activity_hud()','\t\tt += "\\nPORTEFEUILLE : %d CR" % pay_balance\n\t\tt += "\\nGENESIS : "+STORY_TITLES[story_stage]+"\\n"+world_activity_hud()')
p.write_text(s)
test=Path("game/check_startup.gd")
t=test.read_text()
anchor='\tprint("STARTUP TEST OK: world, player, network, locker and starter inventory")'
assert t.count(anchor)==1
t=t.replace(anchor,'''	var wallet_before: int = world.get("pay_balance")
	world.set("pay_card_locked",false)
	if not world.call("pay_transaction",100,"TEST"):
		push_error("WALLET TEST: credit rejected")
		quit(1)
		return
	if not world.call("pay_transaction",-50,"TEST") or world.get("pay_balance")!=wallet_before+50:
		push_error("WALLET TEST: incorrect balance")
		quit(1)
		return
	world.set("pay_card_locked",true)
	if world.call("pay_transaction",-1,"TEST"):
		push_error("WALLET TEST: locked card accepted")
		quit(1)
		return
	world.set("pay_card_locked",false)
	world.set("pay_balance",wallet_before)
	world.call("pay_save")
	print("WALLET TEST OK: credit, debit and card lock; synthetic avatar portrait")
'''+anchor,1)
test.write_text(t)
print("GENESIS PAY: persistent solo credits, portrait, virtual debit card, lock, bounded transaction history and fixed-price recharge services")
