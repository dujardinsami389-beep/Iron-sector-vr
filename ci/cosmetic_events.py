from pathlib import Path
p=Path("game/main.gd")
s=p.read_text()
def replace(old,new):
    global s
    if s.count(old)!=1:
        raise RuntimeError("Unexpected source: "+repr(old[:100])+" count="+str(s.count(old)))
    s=s.replace(old,new,1)

replace("var cos_crates := 1","""var cos_crates := 1
# Permanent, optional events. No purchase, expiry or trading.
const COS_EVENTS := ["CLASSIQUE","GOLD RUSH","NEON FESTIVAL"]
var cos_event_mode := 0
var cos_event_stock: Array[int] = [0,0]
""".rstrip())
replace('\tcfg.set_value("inventory","crates",cos_crates)','''	cfg.set_value("inventory","crates",cos_crates)
	cfg.set_value("inventory","event_mode",cos_event_mode)
	cfg.set_value("inventory","gold_cases",cos_event_stock[0])
	cfg.set_value("inventory","neon_cases",cos_event_stock[1])''')
replace('\tcos_crates = clampi(int(cfg.get_value("inventory","crates",1)),0,10000)','''	cos_crates = clampi(int(cfg.get_value("inventory","crates",1)),0,10000)
	cos_event_mode = clampi(int(cfg.get_value("inventory","event_mode",0)),0,2)
	cos_event_stock[0] = clampi(int(cfg.get_value("inventory","gold_cases",0)),0,10000)
	cos_event_stock[1] = clampi(int(cfg.get_value("inventory","neon_cases",0)),0,10000)''')
replace('\t\t\t\tcos_crates += 1\n\t\t\t\tcos_save()\n\t\t\t\tcos_notice = "+1 CAISSE DE MISSION"','''				if cos_event_mode == 0:
					cos_crates += 1
				else:
					cos_event_stock[cos_event_mode-1] += 1
				cos_save()
				cos_notice = "+1 CAISSE "+COS_EVENTS[cos_event_mode]''')
start=s.index("func cos_unlock() -> void:")
end=s.index("func build_cosmetics() -> void:",start)
s=s[:start]+'''func cos_event_weight(id: int, event: int) -> int:
	var weight: int = COS_WEIGHT[id]
	if event == 1:
		if COS_RARITY[id] == "LEGENDAIRE": weight *= 4
		elif COS_RARITY[id] == "EPIQUE": weight *= 2
	elif event == 2 and id >= 8:
		weight *= 3
	return weight

func cos_available(event: int) -> int:
	return cos_crates if event == 0 else cos_event_stock[event-1]

func cos_total_weight(event: int) -> int:
	var total := 0
	for i in range(COS_NAMES.size()):
		if not cos_owned.has(i): total += cos_event_weight(i,event)
	return total

func cos_unlock(event: int = 0) -> void:
	if event < 0 or event > 2: return
	if cos_owned.size() >= COS_NAMES.size():
		cos_notice = "COLLECTION COMPLETE"
		return
	if cos_available(event) <= 0:
		cos_notice = "CHOISIS CET EVENEMENT PUIS TERMINE UN CONTRAT"
		return
	var total := cos_total_weight(event)
	if total <= 0: return
	var roll := randi_range(1,total)
	for i in range(COS_NAMES.size()):
		if cos_owned.has(i): continue
		roll -= cos_event_weight(i,event)
		if roll <= 0:
			cos_owned.append(i)
			if event == 0: cos_crates -= 1
			else: cos_event_stock[event-1] -= 1
			cos_selected = i+1
			cos_notice = "DEBLOQUE : "+COS_NAMES[i]
			cos_save()
			return

func cos_odds(id: int) -> String:
	if cos_owned.has(id): return "DEJA DEBLOQUE"
	return "CLASSIQUE %.1f%% | GOLD %.1f%% | NEON %.1f%%" % [
		100.0*float(cos_event_weight(id,0))/float(maxi(cos_total_weight(0),1)),
		100.0*float(cos_event_weight(id,1))/float(maxi(cos_total_weight(1),1)),
		100.0*float(cos_event_weight(id,2))/float(maxi(cos_total_weight(2),1))]

func cos_event_rarity_odds(event: int, rarity: String, animated_only: bool = false) -> float:
	var total := cos_total_weight(event)
	if total <= 0: return 0.0
	var sum_weights := 0
	for i in range(COS_NAMES.size()):
		if cos_owned.has(i): continue
		if (animated_only and i>=8) or (not animated_only and COS_RARITY[i]==rarity):
			sum_weights += cos_event_weight(i,event)
	return 100.0*float(sum_weights)/float(total)

'''+s[end:]
replace("COS_NAMES.size()+2)","COS_NAMES.size()+5)")
replace('\t\tif cos_selected == 0: cos_unlock()\n\t\telif cos_selected == COS_NAMES.size()+1:', '''		if cos_selected == 0: cos_unlock()
		elif cos_selected == COS_NAMES.size()+2:
			cos_event_mode = posmod(cos_event_mode+1,3)
			cos_notice = "EVENEMENT : "+COS_EVENTS[cos_event_mode]
			cos_save()
		elif cos_selected == COS_NAMES.size()+3: cos_unlock(1)
		elif cos_selected == COS_NAMES.size()+4: cos_unlock(2)
		elif cos_selected == COS_NAMES.size()+1:''')
replace('\tcos_case_label.text = "LOCKER | %d CAISSE(S) | X" % cos_crates','\tcos_case_label.text = "LOCKER | %d CAISSE(S) | X" % (cos_crates+cos_event_stock[0]+cos_event_stock[1])')
replace('\tcos_title.text = "CASIER | %d/%d | %d CAISSE(S)" % [cos_owned.size(),COS_NAMES.size(),cos_crates]','\tcos_title.text = "CASIER %d/%d | C:%d G:%d N:%d" % [cos_owned.size(),COS_NAMES.size(),cos_crates,cos_event_stock[0],cos_event_stock[1]]')
replace('\t\tcos_preview(-1)\n\telif cos_selected == COS_NAMES.size()+1:', '''		cos_preview(-1)
	elif cos_selected == COS_NAMES.size()+2:
		cos_details.text = "EVENEMENT : %s\\\\nA : CHANGER | CONTRATS = CAISSES DE CET EVENEMENT\\\\nSans limite de temps, sans achat" % COS_EVENTS[cos_event_mode]
		cos_preview(0)
	elif cos_selected == COS_NAMES.size()+3:
		cos_details.text = "GOLD RUSH | %d CAISSE(S)\\\\nPoids x4 legendaire, x2 epique\\\\nLeg. %.1f%% | Epique %.1f%% | A : ouvrir" % [cos_event_stock[0],cos_event_rarity_odds(1,"LEGENDAIRE"),cos_event_rarity_odds(1,"EPIQUE")]
		cos_preview(11)
	elif cos_selected == COS_NAMES.size()+4:
		cos_details.text = "NEON FESTIVAL | %d CAISSE(S)\\\\nPoids x3 des skins animes\\\\nAnimes %.1f%% | A : ouvrir" % [cos_event_stock[1],cos_event_rarity_odds(2,"",true)]
		cos_preview(9)
	elif cos_selected == COS_NAMES.size()+1:'''.replace(r'\\n',r'\n'))
replace('\tcos_footer.text = cos_notice+','\tcos_footer.text = COS_EVENTS[cos_event_mode]+" | "+cos_notice+')
p.write_text(s)
print("COSMETIC EVENTS: permanent Gold Rush and Neon Festival, saved separate reward inventories, exact dynamic odds, free mission rewards, no duplicate unlocks")
